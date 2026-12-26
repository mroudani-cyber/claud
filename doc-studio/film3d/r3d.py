"""The film camera: real rooms with computed light, drawn with OpenGL.
one frame = mirror pass (wet floors) → colour+depth → lens (depth of field) → shutter (motion blur from the camera's own path) → film finish"""
import os,sys;os.environ.setdefault('LP_NUM_THREADS','1');os.environ.setdefault('OPENCV_IO_ENABLE_OPENEXR','1')
import moderngl as mg,numpy as np,cv2,json,math,functools
from pathlib import Path
HERE=Path(__file__).parent;W,H=1920,1080;FOV=2*math.atan(18/28);cv2.setNumThreads(1)
def lin(a): return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
VS='''#version 330
in vec3 p;in vec3 n;in vec2 u;in vec2 l;out vec3 P;out vec3 N;out vec2 U;out vec2 L;uniform mat4 M;uniform float flip;
void main(){P=p;N=n;U=u;L=l;gl_Position=M*vec4(p,1);gl_ClipDistance[0]=p.z*flip+.0005;}'''
FS='''#version 330
in vec3 P;in vec3 N;in vec2 U;in vec2 L;out vec4 c;
uniform sampler2D T;uniform sampler2D A;uniform sampler2D B;uniform sampler2D E;uniform sampler2D R;uniform vec3 tint,emit,eye,g0,g1,fogc;uniform vec2 scale;uniform float spec,asat,amin,rough,metal,amax,wet,fogd,fogk,flip,expo;uniform int hasT,cut;
vec3 env(vec3 d,float r){vec2 q=vec2(atan(d.x,d.y)/6.2831853+.5,.5-asin(clamp(d.z,-1.,1.))/3.1415927);return textureLod(E,q,r*6.).rgb;}
void main(){
 vec4 t=hasT==1?texture(T,U*scale):vec4(1);if(cut==1&&t.a<.5)discard;
 vec3 a=t.rgb*tint;vec3 lm=max(texture(A,L).rgb*g0+texture(B,L).rgb*g1,vec3(.13,.10,.08)*amin*(.6+.4*dot(normalize(N),normalize(vec3(.4,-.7,.6)))));
 a=mix(vec3(dot(a,vec3(.3,.5,.2))),a,asat);vec3 col=a*lm*(1.-metal);float gg=dot(g0+g1,vec3(.1667));
 col+=emit*gg*1.3;                                                          // no reflections at all: nothing is computed for them
 float d=length(P-eye);float k=fogk*(1.-exp(-pow(d/fogd,1.5)));col=mix(col,fogc,k);c=vec4(col*expo,1);}'''
VQ='''#version 330
in vec2 q;out vec2 U;out vec3 P;out vec2 S;uniform mat4 M;uniform vec3 o,x,y;uniform vec4 uv;uniform float flip;
void main(){U=vec2(uv.x+(q.x*.5+.5)*uv.z,uv.y+(.5-q.y*.5)*uv.w);S=q*.5+.5;P=o+x*q.x+y*q.y;gl_Position=M*vec4(P,1);gl_ClipDistance[0]=P.z*flip+.0005;}'''
# kind: 0 lit paper / 1 light on a surface (add) / 2 lit screen / 3 shadow / 4 window onto another scene / 5 printed into the surface (multiply)
FQ='''#version 330
in vec2 U;in vec3 P;in vec2 S;out vec4 c;uniform sampler2D T;uniform sampler2D A;uniform sampler2D B;uniform vec3 g0,g1,eye,fogc,mul;uniform vec4 cell;uniform float alpha,gain,fogd,fogk,expo,wipe,back;uniform int kind;uniform vec2 res;
void main(){vec4 t=texture(T,U);vec2 fe=clamp(min(S,1.-S)/max(fwidth(S),1e-6)+.15,0.,1.);float a=t.a*alpha*fe.x*fe.y;if(a<.004)discard;
 vec2 q=cell.xy+vec2(S.x,S.y)*cell.zw;vec3 lm=texture(A,q).rgb*g0+texture(B,q).rgb*g1;vec3 col;
 if(kind==0)col=t.rgb*(lm*gain+back);else if(kind==1||kind==2)col=t.rgb*gain;else if(kind==4)col=t.rgb;else if(kind==5)col=t.rgb*lm*gain;else col=vec3(0);
 col*=mul;float d=length(P-eye);float k=(kind==4||kind==3)?0.:fogk*(1.-exp(-pow(d/fogd,1.5)));col=mix(col,fogc,k);
 if(kind==4)c=vec4(col,a);else c=vec4(col*expo*a,kind==1?0.:a);}'''
VF='#version 330\nin vec2 q;out vec2 U;void main(){U=q*.5+.5;gl_Position=vec4(q,0,1);}'
# lens: a disc of 40 taps, size from the real circle of confusion; near things spill over far ones, far ones never over near ones
FL='''#version 330
in vec2 U;out vec4 c;uniform sampler2D C;uniform sampler2D D;uniform float focus,ap,near,far,mx;uniform vec2 px;
float Z(vec2 u){float d=texture(D,u).r*2.-1.;return 2.*near*far/(far+near-d*(far-near));}
const vec2 O[44]=vec2[44](OFFS);const float R[44]=float[44](RADS);
float K(float z){return clamp(ap*(1./focus-1./z),-mx,mx);}
void main(){float z0=Z(U),k0=abs(K(z0));if(k0<.5){c=vec4(texture(C,U).rgb,0.);return;}                 // already sharp
 vec4 s=vec4(texture(C,U).rgb,1.);float ga=2.39996;
 float r0=mx;for(int i=1;i<44;i++){float r=R[i];vec2 o=O[i]*r0;vec2 u=U+o*px;float z=Z(u);float k=abs(K(z));if(z>z0+.02*z0)k=min(k,k0*1.0);
  float w=smoothstep(r*r0-1.,r*r0+1.,k)/(1.+k*k*.12);vec3 t=texture(C,u).rgb;w*=1.+.35*min(dot(t,vec3(.33)),4.);s+=vec4(t*w,w);}
 c=vec4(s.rgb/s.a,smoothstep(.55,1.7,max(k0,0.)));}'''
FB='''#version 330
in vec2 U;out vec4 c;uniform sampler2D C;uniform sampler2D S;uniform sampler2D D;uniform mat4 Q;uniform float n,amt;uniform vec2 res;
void main(){float d=texture(D,U).r;vec4 h=Q*vec4(U*2.-1.,d*2.-1.,1);vec2 v=(h.xy/h.w*.5+.5-U)*amt;float L=length(v*res);
 vec3 s=vec3(0);float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5;int m=int(clamp(L/3.,1.,n));if(L>res.x*.16)v*=res.x*.16/L;
 for(int i=0;i<m;i++){vec2 u=U+v*((float(i)+.5+(m>1?j:0.))/float(m)-.5);vec4 b=texture(S,u);s+=mix(texture(C,u).rgb,b.rgb,b.a);}c=vec4(s/float(m),1);}'''
_r=[math.sqrt(i/44) for i in range(44)];FL=FL.replace('OFFS',','.join('vec2(%.7f,%.7f)'%(math.cos(i*2.39996)*r,math.sin(i*2.39996)*r) for i,r in enumerate(_r))).replace('RADS',','.join('%.7f'%r for r in _r)).replace('float ga=2.39996;','')
def persp(fov,a,n,f): t=1/math.tan(fov/2);return np.array([[t,0,0,0],[0,t*a,0,0],[0,0,(f+n)/(n-f),2*f*n/(n-f)],[0,0,-1,0]],np.float64)
def look(eye,tgt,roll=0,up=(0,0,1)):
    e,t=np.array(eye,float),np.array(tgt,float);f=t-e;f/=np.linalg.norm(f);u=np.array(up,float)
    if abs(f@u)>.995: u=np.array([0,1.,0])
    r=np.cross(f,u);r/=np.linalg.norm(r);v=np.cross(r,f);c,s=math.cos(roll),math.sin(roll);r,v=c*r+s*v,c*v-s*r;m=np.eye(4);m[0,:3],m[1,:3],m[2,:3]=r,v,-f;m[:3,3]=-m[:3,:3]@e;return m
VS_='#version 330\nin vec2 q;out vec2 u;void main(){u=q;gl_Position=vec4(q,0.,1);}'
FS_='''#version 330
in vec2 u;out vec4 c;uniform mat4 I;uniform vec3 a,b,sun;uniform float ex;
void main(){vec4 p=I*vec4(u,1,1),q=I*vec4(u,-1,1);vec3 d=normalize(p.xyz/p.w-q.xyz/q.w);float h=clamp(d.z,0.,1.);vec3 s=mix(b,a,smoothstep(0.,.55,h));s+=vec3(1.,.85,.6)*pow(max(dot(d,sun),0.),90.)*.5;c=vec4(s*ex,1);}'''
def here(p):                                                                  # the project may live in another folder than the one the rooms were baked in
    p=str(p).replace('\\','/');return str(HERE.parent/p.split('/doc-studio/',1)[1]) if '/doc-studio/' in p else p
WILD=('day','desert','snow','mesa','nether','theend','night')
class GL:
    def __init__(s,w=W,h=H):
        s.w,s.h=w,h;s.x=x=mg.create_context(standalone=True,**({'backend':'egl'} if sys.platform=='linux' else {}));s.P=x.program(vertex_shader=VS,fragment_shader=FS.replace('WETK','vec2(textureSize(R,0))/vec2(%d.,%d.)'%(w,h)));s.Q=x.program(vertex_shader=VQ,fragment_shader=FQ);s.L=x.program(vertex_shader=VF,fragment_shader=FL);s.B=x.program(vertex_shader=VF,fragment_shader=FB)
        s.K=x.program(vertex_shader=VS_,fragment_shader=FS_);q=x.buffer(np.float32([-1,-1,1,-1,-1,1,1,1]).tobytes());s.vk=x.vertex_array(s.K,[(q,'2f','q')]);s.vq=x.vertex_array(s.Q,[(q,'2f','q')]);s.vl=x.vertex_array(s.L,[(q,'2f','q')]);s.vb=x.vertex_array(s.B,[(q,'2f','q')])
        T=lambda a,b,c=4,d='f2':x.texture((a,b),c,dtype=d)
        s.ct,s.dt=T(w,h),x.depth_texture((w,h));s.dt.compare_func='';s.fb=x.framebuffer([s.ct],s.dt);s.mw,s.mh=w//4,h//4;s.mt=T(s.mw,s.mh);s.fm=x.framebuffer([s.mt],x.depth_renderbuffer((s.mw,s.mh)));s.lt=T(w//2,h//2);s.fl=x.framebuffer([s.lt]);s.ot=T(w,h);s.fo=x.framebuffer([s.ot])
        for t in(s.ct,s.lt,s.dt,s.ot): t.repeat_x=t.repeat_y=False
        s.white=x.texture((1,1),4,b'\xff'*4);s.rooms={};s.near,s.far=.02,260.
    def tex(s,a,mip=True,near=False,rep=False,f2=False):
        a=np.ascontiguousarray(a);t=s.x.texture((a.shape[1],a.shape[0]),a.shape[2],a.tobytes(),dtype='f2' if f2 else 'f1',alignment=1)
        if mip: t.build_mipmaps();t.filter=(mg.LINEAR_MIPMAP_LINEAR,mg.NEAREST if near else mg.LINEAR)
        else: t.filter=(mg.LINEAR,mg.LINEAR)
        t.repeat_x=t.repeat_y=rep;return t
    def room(s,name):
        if name in s.rooms: return s.rooms[name]
        if len(s.rooms)>5: s.rooms.pop(next(iter(s.rooms))).free()
        s.rooms[name]=Room(s,name);return s.rooms[name]
class Room:
    def __init__(s,g,name):
        s.g=g;O=HERE/f'assets/rooms/{name}';z=np.load(O/'mesh.npz');J=json.loads((O/'room.json').read_text());s.J=J;s.meta=J['meta'];s.st=J['stations'];[q.update(pos=[.08,q['pos'][1],2.10],w=1.35) for q in s.st if name=='evidence' and q['kind']=='light'];s.mats=J['mats'];[m.__setitem__(k,here(m[k])) for m in s.mats for k in('tex','nor') if m.get(k)];M=z['M'];o=np.argsort(M,kind='stable');V,N,U,L=[z[k].reshape(-1,3,z[k].shape[1])[o].reshape(-1,z[k].shape[1]) for k in('V','N','U','L')];M=M[o];L=L.copy();L[:,1]=1-L[:,1]
        for i in np.unique(M):                                                # things whose light did not bake
            q=np.repeat(M==i,3);l=L[q][::7];x=np.clip((l*z['LM'].shape[1]).astype(int),0,z['LM'].shape[1]-1)
            if max(float(a[x[:,1],x[:,0]].astype(np.float32).mean()) for a in z['LM'])<.0004: s.mats[i]['amin']=1.
        s.hm=None
        if name in WILD:                                                       # how high the ground is, block by block
            t=[i for i,m in enumerate(s.mats) if not any(k in m['name'] for k in('leaves','log','cloud','pl','poppy','dandelion','tall','cactus','stem','wart','basalt','shroom','glow','obsid','chor','lamp','rod','fence','lava','cap','sleaf','slog','dl'))];q=np.isin(np.repeat(M,3),t)&(N[:,2]>.9)&(V[:,2]<14);c=V[q].reshape(-1,3,3).mean(1);s.hm=np.ones((140,140),np.float32);np.maximum.at(s.hm,(np.clip(np.floor(c[:,0]).astype(int)+70,0,139),np.clip(np.floor(c[:,1]).astype(int)+40,0,139)),c[:,2])
        d=np.hstack([V,N,U,L]).astype(np.float32);s.b=g.x.buffer(d.tobytes());s.va=g.x.vertex_array(g.P,[(s.b,'3f 3f 2f 2f','p','n','u','l')]);s.R=[(int(i),int(np.searchsorted(M,i))*3,int((M==i).sum())*3) for i in np.unique(M)]
        def smooth(a): a=a.astype(np.float32);k=a.shape[0]/2048;return cv2.bilateralFilter(np.minimum(a,40),0,.10,1.6*k+.6) if a.shape[0]>=1024 else cv2.GaussianBlur(a,(0,0),.8)
        f=lambda a:g.tex(np.dstack([smooth(a),np.ones(a.shape[:2],np.float32)]).astype(np.float16),True,f2=True)
        s.lm=[f(a) for a in z['LM']];s.pr=[g.tex(np.dstack([cv2.GaussianBlur(a.astype(np.float32),(0,0),2.),np.ones(a.shape[:2],np.float32)]).astype(np.float16),False,f2=True) for a in z['PR']]
        if len(s.lm)<2: s.lm.append(s.lm[0]);s.pr.append(s.pr[0])
        e=np.load(O/'env.npy').astype(np.float32);s.env=g.tex(np.dstack([np.minimum(e,30),np.ones(e.shape[:2],np.float32)]).astype(np.float16),True,f2=True,rep=True);s.env.repeat_y=False;s.T={}
        for i,_,_ in s.R:
            m=s.mats[i]
            if not m['tex']: continue
            k=(m['tex'],m['nor'])
            if k in s.T: m['k']=k;continue
            a=cv2.imread(m['tex'],cv2.IMREAD_UNCHANGED)
            if a is None: m['tex']=None;continue
            if a.ndim==2: a=cv2.cvtColor(a,cv2.COLOR_GRAY2BGR)
            if a.dtype!=np.uint8: a=(a/257).astype(np.uint8)
            al=a[...,3:] if a.shape[2]==4 and m['alpha'] else None;c=lin(a[...,:3][...,::-1].astype(np.float32)/255)
            if m['nor']:
                n=cv2.imread(m['nor']).astype(np.float32)/127.5-1;n=cv2.resize(n,c.shape[1::-1]);c=c*np.clip(1+.9*(-.6*n[...,2]+.8*n[...,1]),.45,1.7)[...,None]
            if c.shape[0]>1024 and not m['near']: c=cv2.resize(c,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) if c.shape[0]>2100 else c
            q=np.sqrt(np.clip(c,0,1));q=(np.clip(c,0,1)**(1/2.2)*255).astype(np.uint8);q=np.dstack([q,al if al is not None and al.shape[:2]==q.shape[:2] else np.full(q.shape[:2],255,np.uint8)]);q=q[::-1]
            t=g.x.texture((q.shape[1],q.shape[0]),4,np.ascontiguousarray(q).tobytes(),internal_format=0x8C43);t.build_mipmaps();t.filter=((mg.NEAREST_MIPMAP_LINEAR if 0 else mg.LINEAR_MIPMAP_LINEAR),mg.NEAREST if m['near'] else mg.LINEAR);t.repeat_x=t.repeat_y=True;s.T[k]=t;m['k']=k
        s.asat=dict(evidence=.46,study=.75,desk=.8,archive=.9).get(name,1.);s.wet=[i for i,_,_ in s.R if s.mats[i]['name'].startswith(('flo','wd','fl','con','waterb'))]
        s.zf=1. if name in WILD else min([float(V[a:a+n][...,2].max()) for i,a,n in s.R if s.mats[i]['name'].startswith(('flo',))] or [0.])
    def ground(s,x,y,r=0):
        if s.hm is None: return 0.
        i,j=int(math.floor(x))+70,int(math.floor(y))+40;return float(s.hm[max(0,i-r):i+r+1,max(0,j-r):j+r+1].max())
    def free(s): [t.release() for t in[*s.T.values(),*s.lm,*s.pr,s.env,s.b]]
class Scene:
    """one moment of one room: light, camera, and the things shown in it"""
    def __init__(s,room,cam,items=(),g0=(1,1,1),g1=(1,1,1),fog=((0,0,0),40.,0.),expo=1.,focus=3.,ap=0.,wet=1.,actors=None): s.room,s.cam,s.items,s.g0,s.g1,s.fog,s.expo,s.focus,s.ap,s.wet,s.actors=room,cam,items,g0,g1,fog,expo,focus,ap,wet,actors
def rm(u): return u.astype('f4').T.tobytes()
def draw(g,sc,M,eye,mirror,back=None):
    x,P,Q=g.x,g.P,g.Q;r=sc.room;fl=1. if mirror else 0.;x.enable(mg.DEPTH_TEST);x.disable(mg.BLEND);x.depth_func='<='
    f=lambda p,k,v:p.__setitem__(k,v) if k in p else None
    for p in(P,Q): f(p,'M',tuple(M.T.ravel()));f(p,'eye',tuple(eye));f(p,'g0',tuple(sc.g0));f(p,'g1',tuple(sc.g1));f(p,'fogc',tuple(sc.fog[0]));f(p,'fogd',sc.fog[1]);f(p,'fogk',sc.fog[2]);f(p,'expo',1. if mirror else sc.expo);f(p,'flip',fl)
    for i,t in enumerate((r.lm[0],r.lm[1],r.env,g.mt)): t.use(i+1)
    f(P,'spec',0.);f(P,'asat',r.asat);f(P,'A',1);f(P,'B',2);f(P,'E',3);f(P,'R',4);f(P,'T',0)
    if mirror: x.enable_direct(0x3000)
    for i,a,n in r.R:
        m=r.mats[i]
        if (mirror and i in r.wet) or 'lens' in m['name'] or m['name'].lower().endswith('_glass') or 'dead_bush' in m['name']: continue        # (dry bushes stood in front of the captions)
        t=r.T.get(m.get('k')) if m.get('tex') else None;(t or g.white).use(0);f(P,'hasT',int(t is not None));f(P,'cut',int(m['alpha'] or m['name'].startswith('oak_leaves')));f(P,'tint',tuple(m['tint'][:3]));f(P,'emit',tuple(m['emit']));f(P,'scale',tuple(m['scale'][:2]));f(P,'rough',m['rough']);f(P,'amin',m.get('amin',0.));f(P,'metal',m['metal']);f(P,'wet',(sc.wet if i in r.wet and not mirror and m['rough']<.5 else 0.));r.va.render(mg.TRIANGLES,vertices=n,first=a)
    if sc.actors: sc.actors(g,sc,M,eye,mirror)
    if sc.items:
        x.enable(mg.BLEND);x.blend_func=(mg.ONE,mg.ONE_MINUS_SRC_ALPHA);g.fb.depth_mask=True;f(Q,'T',0);f(Q,'A',1);f(Q,'B',2);f(Q,'res',(g.mw,g.mh) if mirror else (g.w,g.h))
        for q in sorted(sc.items,key=lambda q:-(np.linalg.norm(np.asarray(q['o'])-eye)-q.get('pr',0))):
            if mirror and q.get('nomirror'): continue
            k=q.get('kind',0);st=q.get('st');(r.pr[0]).use(1);(r.pr[1]).use(2)
            ce=(.5,.5,0.,0.)
            if st: i,j,n=st['cell'];e=.03/n;ce=(i/n+e,1-0-(j/n+e) if 0 else j/n+e,1/n-2*e,1/n-2*e)
            f(Q,'cell',(ce[0],1-ce[1],ce[2],-ce[3]));f(Q,'kind',k);f(Q,'o',tuple(map(float,q['o'])));f(Q,'x',tuple(map(float,q['x'])));f(Q,'y',tuple(map(float,q['y'])));f(Q,'uv',tuple(q.get('uv',(0,0,1,1))));f(Q,'alpha',float(q.get('a',1.)));f(Q,'gain',float(q.get('gain',1.)));f(Q,'back',float(q.get('back',0.)));f(Q,'mul',tuple(q.get('mul',(1,1,1))))
            x.blend_equation=mg.FUNC_ADD;x.blend_func=(mg.DST_COLOR,mg.ONE_MINUS_SRC_ALPHA) if k==5 else (mg.ONE,mg.ONE_MINUS_SRC_ALPHA)
            tw=q.get('dw',1);fb_=g.fm if mirror else g.fb;fb_.depth_mask=bool(tw);x.depth_func='1' if q.get('nz') else '<=';q['tex'].use(0);g.vq.render(mg.TRIANGLE_STRIP);fb_.depth_mask=True;x.depth_func='<='
    if mirror: x.disable_direct(0x3000)
def render(g,sc,cam1=None,shutter=.5,flt=True):
    """→ float32 rgb, linear, h×w×3.  cam = (view matrix, eye)"""
    V,eye=sc.cam;P=persp(FOV,g.w/g.h,g.near,g.far);M=P@V;x=g.x
    if 0 and any(sc.room.mats[i]['rough']<.5 for i in sc.room.wet):
        zf=sc.room.zf;R=np.diag([1.,1,-1,1]);R[2,3]=2*zf;g.fm.use();g.fm.clear(*[c*1. for c in sc.fog[0]],1,depth=1.);x.front_face='ccw';e2=np.array([eye[0],eye[1],2*zf-eye[2]]);draw(g,sc,M@R,e2,True);g.mt.build_mipmaps();g.mt.filter=(mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR);g.mt.repeat_x=g.mt.repeat_y=False
    g.fb.use();g.fb.clear(*sc.fog[0],1,depth=1.);sk=sc.room.meta.get('sky')
    if sk: x.disable(mg.DEPTH_TEST);K=g.K;g.K['I']=tuple(np.linalg.inv(P@np.block([[V[:3,:3],np.zeros((3,1))],[np.zeros((1,3)),np.ones((1,1))]])).T.ravel());K['a'],K['b'],K['sun'],K['ex']=tuple(sk[0]),tuple(sk[1]),(.48,-.62,.62),sc.expo;g.fb.depth_mask=False;g.vk.render(mg.TRIANGLE_STRIP);g.fb.depth_mask=True
    draw(g,sc,M,eye,False);x.disable(mg.DEPTH_TEST);x.disable(mg.BLEND)
    g.ct.use(0);g.dt.use(1);f=lambda p,k,v:p.__setitem__(k,v) if k in p else None
    if sc.ap>0:
        g.fl.use();L=g.L;f(L,'C',0);f(L,'D',1);f(L,'focus',max(.05,sc.focus));f(L,'ap',sc.ap*g.h/1080*.5);f(L,'near',g.near);f(L,'far',g.far);f(L,'mx',15.*g.h/1080);f(L,'px',(2/g.w,2/g.h));g.vl.render(mg.TRIANGLE_STRIP)
    else: g.fl.use();g.fl.clear(0,0,0,0)
    g.fo.use();B=g.B;g.lt.use(2);f(B,'C',0);f(B,'D',1);f(B,'S',2);Q=(P@(cam1 if cam1 is not None else V))@np.linalg.inv(M);f(B,'Q',tuple(Q.T.ravel()));f(B,'n',22.);f(B,'amt',shutter);f(B,'res',(float(g.w),float(g.h)));g.vb.render(mg.TRIANGLE_STRIP)
    a=np.frombuffer(g.fo.read(components=4,dtype='f2'),np.float16).reshape(g.h,g.w,4)[::-1,:,:3].astype(np.float32)
    for k in range(1,40):                                                  # a stray undefined pixel takes the colour of the one above it
        m=~np.isfinite(a)
        if not m.any(): break
        a[m]=np.roll(a,1 if k<20 else -1,0)[m]
    return a if k<39 else np.nan_to_num(a,posinf=8.,neginf=0.)
# ───────────── film
@functools.lru_cache(None)
def _fin(w,h):
    y,x=np.mgrid[0:h,0:w].astype(np.float32);v=1-.50*np.clip((np.hypot((x/w-.5)*1.04,(y/h-.5)*.86)-.26)/.46,0,1)**1.7;G=[]
    for s in range(6): r=np.random.default_rng(s);q=cv2.GaussianBlur(r.normal(0,1,(h//2+1,w//2+1)).astype(np.float32),(0,0),.75)*1.8;G.append(cv2.resize(q,(w,h),interpolation=cv2.INTER_LINEAR)+r.normal(0,.55,(h,w)).astype(np.float32))
    return v[...,None],G
X_=np.linspace(0,1,4096,dtype=np.float32)
def _curve():
    x=(X_**2.2)*8.;a,b,c,d,e=2.51,.03,2.43,.59,.14;y=np.clip(x*.62*(a*x*.62+b)/(x*.62*(c*x*.62+d)+e),0,1);return (np.clip(y,0,1)**(1/2.2))
CUR=_curve()
def finish(a,n,grade=(1,1,1),glow=.10,sat=1.06):
    """linear rgb → bgr8 with halation, a film curve, soft vignette and grain"""
    h,w=a.shape[:2];v,G=_fin(w,h);s=cv2.resize(a,(w//6,h//6),interpolation=cv2.INTER_AREA);s=np.minimum(s,12);b=cv2.GaussianBlur(s,(0,0),w/320)*.6+cv2.GaussianBlur(s,(0,0),w/80)*.4;a=a+cv2.resize(b*np.float32([1.08,.96,.90]),(w,h),interpolation=cv2.INTER_LINEAR)*glow
    a=a*v*np.float32(grade);a=np.clip(a/8.,0,1);i=(cv2.pow(a,1/2.2)*4095).astype(np.int32);o=CUR[i];l=o.mean(2,keepdims=True);o=l+(o-l)*(sat-.30*np.clip(1-l/.15,0,1));o=o+np.float32([-.006,.0,.010])*(1-l)*(l<.5);o=o+G[(n*5+n//6)%6][...,None]*.012*(1.15-l)
    return (np.clip(o,0,1)[...,::-1]*255+.5).astype(np.uint8)
