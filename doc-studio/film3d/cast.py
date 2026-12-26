"""Dream's hands in the baked rooms: they take something and hold it up."""
import json,math,os,sys,subprocess,hashlib,numpy as np,cv2
from pathlib import Path
import r3d as R3
from kit import clamp,lerp,out
H=Path(__file__).parent;OUT=H/'out/cast';VO=H.parent/'dream/assets/vo';FPS=24;PRE,POST=1.25,.6;BV=os.environ.get('BLENDER_PY','/tmp/claude-0/s/926879003119/scratchpad/bv/bin/python')
ACT=dict(talk=(0,0),walk=(0,1.25),run=(0,-4.2))                         # metres a second, along y
class H_:
    """a shot with an actor. kind: host | hands"""
    def __init__(s,kind,place,item='',gest=''): s.kind,s.place,s.item,s.gest,s.mv=kind,place,item,gest,'';s.sfx=''
H_.__name__='H'
# ───────────── where the actors are: room, position, camera offset, key light (from, colour), rim (from, colour), ambient
W=(1.,.86,.70)
PL=dict(cork=dict(room='evidence',at=(-.62,-1.28,.72),key=((-1.1,-1.3,1.5),W,3.4),rim=((.9,.8,1.25),(1.,.50,.22),3.2),amb=.9,expo=1.3),
 desk=dict(room='desk',at=(-.10,-1.02,.52),key=((-1.1,-1.2,1.45),W,2.9),rim=((.9,.7,1.2),(.35,1.,.35),3.4),amb=.9,expo=1.6),
 desk2=dict(room='desk',at=(.25,-1.05,.55),key=((1.1,-1.2,1.4),W,2.9),rim=((-1.,.7,1.2),(.35,.6,1.),3.4),amb=.9,expo=1.6,side=-1),
 study=dict(room='study',at=(.0,-.6,.60),key=((-1.1,-1.3,1.5),W,3.4),rim=((.9,.8,1.25),(1.,.55,.25),3.2),amb=.9,expo=1.05),
 night=dict(room='night',at=(.4,6.,.55),key=((-1.1,-1.3,1.5),(1.,.72,.42),3.),rim=((.9,.9,1.4),(.45,.65,1.),3.6),amb=1.,expo=1.5),
 nether=dict(room='nether',at=(.5,6.,.55),key=((-1.1,-1.3,1.5),(1.,.80,.62),3.4),rim=((.9,.9,1.4),(1.,.30,.12),4.),amb=.9,expo=1.),
 snow=dict(room='snow',at=(.4,6.,.55),key=((-1.1,-1.3,1.5),(1.,.93,.84),3.6),rim=((.9,.9,1.4),(.75,.88,1.),4.),amb=1.2,expo=.7),
 desert=dict(room='desert',at=(.4,6.,.55),key=((-1.1,-1.3,1.5),(1.,.86,.66),4.6),rim=((.9,.9,1.4),(1.,.80,.5),4.),amb=1.3,expo=.74))
DF=None                                                              # the first film's module (reads the voice); set by film.py
def drive(VC,a,n,seed,gest):
    """mouth, stress and gestures from the word times and the loudness"""
    pcm=DF.pcm;SR=48000;o=np.zeros(n);w=np.zeros(n);r=np.zeros(n);em=[];T=lambda i:a+i/FPS;env=np.zeros(n);ws=[]
    for t,k,b,e in VC:
        if t+e-b<a-.1 or t>a+n/FPS: continue
        x=pcm(VO/f'{k}.mp3');x=x if x.ndim==1 else x.mean(1);js=json.load(open(VO/f'{k}.json'))['words'];sr=getattr(DF,'SR',SR)
        for i in range(n):
            u=T(i)-t+b
            if b<=u<e: j=int(u*sr);q=x[max(0,j-int(.02*sr)):j+int(.02*sr)];env[i]=float(np.sqrt((q**2).mean())) if len(q) else 0
        for q in js:
            if q['end']>b and q['start']<e: ws.append((q['start']-b+t-a,q['end']-b+t-a,q['word']))
    env/=np.percentile(env[env>0],92) if (env>0).any() else 1;env=np.clip(env,0,1.15);VS=dict(a=(.85,.15,.0),e=(.50,.65,.0),i=(.42,.70,.0),y=(.35,.7,0),o=(.62,-.35,.85),u=(.35,-.6,1.),w=(.22,-.7,1.),m=(0,.1,.1),b=(0,.1,.1),p=(0,.1,.1),f=(.10,.25,0),v=(.10,.25,0),l=(.38,.3,0),t=(.22,.4,0),d=(.24,.4,0),s=(.14,.55,0),z=(.14,.55,0),r=(.3,-.2,.45),h=(.4,.2,0))
    for x,y,t in ws:
        L=[c for c in t.lower() if c.isalpha()]
        if not L: L=['a']
        y=max(y,x+.09)
        for i in range(max(0,int(x*FPS)-1),min(n,int(y*FPS)+2)):
            u=(i/FPS-x+.02)/(y-x)*len(L);c=L[int(clamp(u,0,len(L)-1e-3))]
            if 0<=u<=len(L): o[i],w[i],r[i]=VS.get(c,(.26,.3,.0))
    g=lambda v,k: np.convolve(np.pad(v,2,'edge'),k,'valid');K=np.array([.06,.24,.40,.24,.06]);o=g(o*np.clip(.35+env,0,1.1)*(env>.03),K);w=g(w,K);r=g(r,K)
    big=sorted(ws,key=lambda q:-(len(q[2])*(q[1]-q[0])))[:max(1,int(n/FPS/1.6))];em=sorted(max(0,q[0]) for q in big);G=gest.split() or ['open','chop','one'];gs=[]
    for i,e in enumerate(em):
        if not gs or e-gs[-1][0]>1.1: gs.append((e-.12,G[len(gs)%len(G)]))
    if gs: gs.append((max(gs[-1][0]+1.5,ws[-1][1] if ws else 0),'rest'))
    return dict(fps=FPS,o=o.round(3).tolist(),w=w.round(3).tolist(),r=r.round(3).tolist(),emph=em,gest=gs,seed=seed)
IDS=json.loads((OUT/'ids.json').read_text()) if os.environ.get('CAST_READY') else {}      # on another computer: the figures come ready made
def jobs(Q,VC):
    J=[]
    for q in Q:
        if q['room']!='cast': continue
        x=q['S'][0];o=x['o'];a=x['a']-PRE;n=int(math.ceil((x['e']-x['a']+PRE+POST)*FPS))+2;d=dict(kind=o.kind,n=n,item=o.item,cache=str(OUT),lag=int(PRE*FPS*.55),top=dict(nether='nether_bricks',snow='spruce_planks',desert='acacia_planks').get(o.place,'dark_oak_planks'))
        if o.kind=='host' or o.item in ACT: d['drive']=drive(VC,a,n,int(x['a']*7)%997,o.gest)
        k=hashlib.md5((json.dumps(dict(d,cache=''),sort_keys=True)+''.join((H.parent/'cine'/f).read_text() for f in('tools.py','hands.py','export.py'))).encode()).hexdigest()[:12];k=IDS.get(str(int(x['a']*FPS)),k);d['id']=k;d['out']=str(OUT/f'{k}.npz');q['cast']=k;J.append(d)
    return J
def prepare(Q,VC):
    OUT.mkdir(parents=True,exist_ok=True);J=[j for j in jobs(Q,VC)];M=[j for j in J if not Path(j['out']).exists()]
    if M:
        p=OUT/'jobs.json';p.write_text(json.dumps(M));r=subprocess.run([BV,str(H.parent/'cine/export.py'),str(p)],capture_output=True,text=True)
        if any(not Path(j['out']).exists() for j in M): raise SystemExit(r.stdout[-600:]+r.stderr[-2500:])
VS='''#version 330
in vec3 p;in vec3 n;in vec2 u;in vec3 q;in float ao;out vec3 P;out vec3 N;out vec2 U;out vec3 O;out float A;uniform mat4 M;
void main(){P=p;N=n;U=u;O=q;A=ao;gl_Position=M*vec4(p,1);}'''
FS='''#version 330
in vec3 P;in vec3 N;in vec2 U;in vec3 O;in float A;out vec4 c;
uniform sampler2D T;uniform sampler2D E;uniform sampler2D Z;uniform mat4 L;uniform vec3 col,eye,kp,kc,rp,rc,fp,fc,fogc;uniform float rough,spec,sss,ns,amb,expo,fogd,fogk,cloth;uniform int hasT;
vec3 env(vec3 d,float r){vec2 q=vec2(atan(d.x,d.y)/6.2831853+.5,.5-asin(clamp(d.z,-1.,1.))/3.1415927);return min(textureLod(E,q,r).rgb,vec3(3.));}
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float ns3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p){return ns3(p)*.55+ns3(p*2.1)*.3+ns3(p*4.3)*.15;}
float sh(vec3 p,vec3 n){vec4 q=L*vec4(p+n*.006,1);vec3 s=q.xyz/q.w*.5+.5;if(s.x<0.||s.x>1.||s.y<0.||s.y>1.)return 1.;float r=0.,a=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*6.283;
 float b=0.,k=0.;for(int i=0;i<10;i++){float t=float(i)*2.4+a,e=sqrt((float(i)+.5)/10.)*.022;float z=texture(Z,s.xy+vec2(cos(t),sin(t))*e).r;if(z<s.z-.0012){b+=z;k+=1.;}}
 if(k<.5)return 1.;float w=clamp((s.z-b/k)*2.6,.0016,.020);for(int i=0;i<22;i++){float t=float(i)*2.4+a,e=sqrt((float(i)+.5)/22.)*w;r+=step(s.z-.0010-w*.10,texture(Z,s.xy+vec2(cos(t),sin(t))*e).r);}return r/22.;}
vec3 lit(vec3 n,vec3 v,vec3 lp,vec3 lc,vec3 a,float s,float soft){vec3 l=lp-P;float d2=dot(l,l);l/=sqrt(d2);float nl=dot(n,l);vec3 w=vec3(soft)+sss*vec3(.42,.16,.08);vec3 df=clamp((vec3(nl)+w)/((1.+w)*(1.+w)),0.,1.);df*=mix(vec3(s),mix(vec3(s),vec3(1.),vec3(.30,.05,.02)),sss);
 vec3 h=normalize(l+v);float r=max(rough,.09);r*=r;float nh=max(dot(n,h),0.),q=nh*nh*(r*r-1.)+1.;float D=r*r/(3.14159*q*q);float f=.04*spec*2.+(1.-.04)*pow(1.-max(dot(h,v),0.),5.)*spec;float k=r*.5+.06,nv=max(dot(n,v),.02);float g=1./((max(nl,0.)*(1.-k)+k)*(nv*(1.-k)+k)*4.);
 return lc/d2*(a*df/3.14159*1.6+vec3(D*f*g*max(nl,0.)*s));}
void main(){vec4 t=hasT==1?texture(T,U):vec4(1);if(hasT==1&&t.a<.5)discard;vec3 a=t.rgb*(hasT==1?vec3(1):col);vec3 v=normalize(eye-P),n=normalize(N);if(dot(n,v)<0.)n=-n;
 if(ns>0.){vec3 p=O*ns;float e=.35,b=fb(p);vec3 g=vec3(fb(p+vec3(e,0,0))-b,fb(p+vec3(0,e,0))-b,fb(p+vec3(0,0,e))-b)/e;float k=cloth>.5?.42:.08;g-=n*dot(g,n);n=normalize(n-g*k);if(cloth>.5)a*=.88+.22*b;}
 float s=sh(P,normalize(N));vec3 o=lit(n,v,kp,kc,a,s,.12)+lit(n,v,rp,rc,a,.35+.65*A,.05)+lit(n,v,fp,fc,a,1.,.4)*A;
 vec3 am=env(n,6.5)*.55+env(vec3(0,0,1),8.)*.25+vec3(.012);vec3 bnc=mix(vec3(1),a*1.35,.35*(1.-A));o+=a*am*amb*A*bnc;float fr=.04+.96*pow(1.-max(dot(n,v),0.),5.);o+=env(reflect(-v,n),rough*7.)*fr*spec*(1.-rough*.7)*A*amb;
 if(cloth>.5)o+=a*pow(1.-max(dot(n,v),0.),3.)*.35*(kc*.05+rc*.05);
 float d=length(P-eye);o=mix(o,fogc,fogk*(1.-exp(-pow(d/fogd,1.5))));c=vec4(o*expo,1);}'''
class Actor:
    def __init__(s,g,id_):
        z=np.load(OUT/f'{id_}.npz');s.g=g;s.z={k:z[k] for k in('p','n','u','m','o','ao','F','Y','cam')};s.mats=json.loads(str(z['mats']));s.dm=json.loads(str(z['dm']));k=np.argsort(s.z['m'],kind='stable')
        for q in('p','n','u','m','o','ao'): s.z[q]=s.z[q][k]
        s.R=[(i,int(np.searchsorted(s.z['m'],i)),int((s.z['m']==i).sum())) for i in range(len(s.mats))]
        if not hasattr(g,'cast'):
            x=g.x;g.cast=x.program(vertex_shader=VS,fragment_shader=FS);g.shp=x.program(vertex_shader='#version 330\nin vec3 p;uniform mat4 M;void main(){gl_Position=M*vec4(p,1);}',fragment_shader='#version 330\nvoid main(){}');g.sht=x.depth_texture((1536,1536));g.sht.compare_func='';g.sht.repeat_x=g.sht.repeat_y=False;g.shf=x.framebuffer([],g.sht);g.ctex={}
        s.vb=None
    def tex(s,p):
        T=s.g.ctex
        if p not in T:
            a=cv2.imread(p,-1);a=cv2.cvtColor(a,cv2.COLOR_BGR2BGRA) if a.shape[2]==3 else a;a=a[:a.shape[1]] if a.shape[0]>a.shape[1]*3 else a;a=cv2.resize(a,None,fx=16,fy=16,interpolation=cv2.INTER_NEAREST) if a.shape[1]<=64 else a;t=s.g.x.texture((a.shape[1],a.shape[0]),4,np.ascontiguousarray(a[::-1]).tobytes(),internal_format=0x8C43);t.swizzle='BGRA';t.build_mipmaps();t.filter=(R3.mg.LINEAR_MIPMAP_LINEAR,R3.mg.LINEAR);t.anisotropy=8.;T[p]=t
        return T[p]
    def verts(s,f,at,yaw,k):
        z=s.z;f=int(clamp(f,0,len(z['F'])-1));c,q=math.cos(yaw),math.sin(yaw);B=np.float32([[c,-q,0],[q,c,0],[0,0,1]]);F=z['F'][f];R=np.einsum('ij,njk->nik',B,F[:,:3,:3]);N=np.linalg.inv(F[:,:3,:3]+np.eye(3,dtype=np.float32)*1e-9).transpose(0,2,1);N=np.einsum('ij,njk->nik',B,N);t=F[:,:3,3]@B.T*k+np.float32(at);o=z['o']
        p=np.einsum('nij,nj->ni',R[o]*k,z['p'])+t[o];n=np.einsum('nij,nj->ni',N[o],z['n']);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;v=np.hstack([p,n,z['u'],z['p']*np.linalg.norm(F[:,:3,:3],axis=1)[o],z['ao'][:,None]]).astype(np.float32);rg=[(s.mats[i],a,c_) for i,a,c_ in s.R]
        if len(s.dm):
            y=z['Y'][f];yv=np.hstack([y[:,:3]@B.T*k+np.float32(at),y[:,3:]@B.T,np.zeros((len(y),2)),y[:,:3],np.full((len(y),1),.92)]).astype(np.float32);a=len(v);v=np.concatenate([v,yv])
            for m in s.dm: rg.append((m,a,m['count']));a+=m['count']
        return v,rg
    def draw(s,sc,M,eye,f,P0):
        """P0: at, yaw, k, lights"""
        g=s.g;x=g.x;mg=R3.mg;at=np.float32(P0['at']);v,rg=s.verts(f,at,P0.get('yaw',0.),P0.get('k',1.));b=x.buffer(v.tobytes());kp=at+np.float32(P0['key'][0]);c=at+np.float32([0,-.25,P0.get('cz',.45)]);L=R3.persp(math.radians(P0.get('sf',50)),1.,.4,7.)@R3.look(kp,c)
        va=x.vertex_array(g.shp,[(b,'3f 36x','p')]);g.shf.use();g.shf.clear(depth=1.);x.enable(mg.DEPTH_TEST);g.shp['M']=tuple(L.T.ravel());va.render();va.release();g.fb.use()
        C=g.cast;S=lambda k,q:C.__setitem__(k,q) if k in C else None;S('M',tuple(M.T.ravel()));S('L',tuple(L.T.ravel()));S('eye',tuple(map(float,eye)));ex=sc.expo;kc=np.float32(P0['key'][1])*P0['key'][2]*2.2/ex;rc=np.float32(P0['rim'][1])*P0['rim'][2]*2.2/ex
        S('kp',tuple(map(float,kp)));S('kc',tuple(map(float,kc)));S('rp',tuple(map(float,at+np.float32(P0['rim'][0]))));S('rc',tuple(map(float,rc)));S('fp',tuple(map(float,at+np.float32([-P0['key'][0][0]*.9,-1.6,.8]))));S('fc',tuple(map(float,kc*np.float32([.75,.9,1.1])*.16)));S('fogc',tuple(sc.fog[0]));S('fogd',sc.fog[1]);S('fogk',sc.fog[2]);S('expo',ex);S('amb',P0['amb'])
        sc.room.env.use(1);g.sht.use(2);S('T',0);S('E',1);S('Z',2);va=x.vertex_array(C,[(b,'3f 3f 2f 3f 1f','p','n','u','q','ao')]);x.enable(mg.DEPTH_TEST);x.disable(mg.BLEND)
        for m,a,n in rg:
            if not n: continue
            t=m['tex'];S('hasT',int(bool(t)));t and s.tex(t).use(0);S('col',tuple(m['col']));S('rough',m['rough']);S('spec',m['spec']*(1. if m['name']!='flo' else .4));S('sss',min(1.,m['sss']*2.));S('ns',float(m['ns']));S('cloth',float(m['name'] in('hcloth','hrib')));va.render(mg.TRIANGLES,vertices=n,first=a)
        va.release();b.release()
class CastScene:
    name='cast'
    def __init__(s,g,q):
        s.g,s.q=g,q;x=q['S'][0];s.o=o=x['o'];s.a,s.e=q['a'],q['e'];s.P=dict(PL[o.place]);s.room=g.room(s.P['room']);s.A=Actor(g,q['cast']);s.fr=lambda t:(t-s.a+PRE)*FPS;at=np.array(s.P['at'],float);s.sd=-1 if q['seed']%2 else 1
        s.act=o.item in ACT
        if s.act:
            if s.room.hm is None: at[2]=0.
            s.P['key']=((-1.3,-1.5,2.5),)+tuple(s.P['key'][1:]);s.P['key']=(s.P['key'][0],s.P['key'][1],s.P['key'][2]*1.7);s.P['rim']=((1.1,1.1,2.2),s.P['rim'][1],s.P['rim'][2]*1.5);s.P['sf']=62;s.P['cz']=.95
            if o.item=='run': at[1]=16.+4.2*(s.e-s.a)*.5
        elif s.room.hm is not None: at[2]+=s.room.ground(at[0],at[1])+(0 if o.kind=='host' else .15)
        elif o.kind!='host': at=at+np.array([0,-.1,.35])
        s.at0=at.copy();s.P['at']=at;s.P['yaw']=math.radians(s.sd*8) if o.kind=='host' else 0.;sk=s.room.meta.get('sky');s.fog=(tuple(sk[1]),75.,.5) if sk else ((.01,.012,.015),20.,.0)
    def pos(s,t):
        if not s.act: return s.at0
        a=s.at0.copy();a[1]+=ACT[s.o.item][1]*(t-s.a);g=(lambda y:s.room.ground(a[0],y)) if s.room.hm is not None else None
        if g: a[2]=np.mean([g(a[1]+q) for q in np.linspace(-.6,.6,13)])
        return a
    def view(s,t,whip=None):
        at=s.pos(t);u=clamp((t-s.a+PRE)/(s.e-s.a+PRE+POST));sg=s.sd
        if s.o.kind=='host': d=1.36-.10*u;an=math.radians(sg*(13-4*u));e=at+np.array([math.sin(an)*d,-math.cos(an)*d,.72]);p=at+np.array([sg*.05,0,.575])
        else: c=s.A.z['cam'][int(clamp(s.fr(t),0,len(s.A.z['cam'])-1))];fq=clamp(s.fr(t),0,len(s.A.z['cam'])-1.001);i=int(fq);c=s.A.z['cam'][i]*(1-fq+i)+s.A.z['cam'][min(i+1,len(s.A.z['cam'])-1)]*(fq-i);D=1.75;p=at+c[:3]+c[3:]*D;e=p-c[3:]*D*1.28;p=p+np.array([0,0,.17])
        if whip: q=math.radians(whip(t));v=p-e;p=e+np.array([v[0]*math.cos(q)-v[1]*math.sin(q),v[0]*math.sin(q)+v[1]*math.cos(q),v[2]])
        return R3.look(e,p),e,float(np.linalg.norm(at+np.array([0,-.12 if s.o.kind=='host' or s.act else -.55,1.5 if s.act else .7 if s.o.kind=='host' else .45])-e))
    def frame(s,t,win=None,wina=1.,wini=-1,**kw):
        w=kw.get('whip');s.P['at']=s.pos(t);V,e,f=s.view(t,w);V1,_,_=s.view(t+1/FPS,w);act=lambda g,sc,M,eye,mir:s.A.draw(sc,M,eye,s.fr(t),s.P);sk=s.room.meta.get('sky');g1=[1.,1.,1.] if sk else [1.35*.8,1.25*.8,1.2*.8]
        return R3.render(s.g,R3.Scene(s.room,(V,e),s.shadow(s.P['at']) if s.act else [],g1,g1,s.fog,s.P['expo'],f,14.,0.,act),V1)
    def shadow(s,at):
        import stage as ST;return [dict(tex=ST.shade(s.g).t,o=at+np.array([.05,.10,.02]),x=np.array([.62,0,0]),y=np.array([0,.55,0]),kind=3,a=.62,dw=0,pr=0.)]
    def src(s,t): return '',0
    def free(s): pass
