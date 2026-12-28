"""flat.py sheet OUT t… | part I N | part FROM TO STEP : photographs and paper on a wall, seen by a camera as in After Effects: depth, lens blur, whips, tears"""
import os,sys,json,math,numpy as np,cv2,moderngl;from pathlib import Path
PV=os.environ.get('PV');H=Path(__file__).resolve().parent;AR=H/'out/art';Q=json.load(open(H/'out/cue2.json'));c=Q['cue'];END=Q['end'];FPS=24;W,HH=1920,1080
def bez(p,x1=.65,x2=.35):
    if p<=0:return 0.
    if p>=1:return 1.
    lo,hi=0.,1.
    for _ in range(26):
        s=(lo+hi)/2;x=3*(1-s)**2*s*x1+3*(1-s)*s*s*x2+s**3
        if x<p:lo=s
        else:hi=s
    return 3*(1-s)*s*s+s**3
E=lambda t,a,b,i=.65,o=.65:bez((t-a)/(b-a),i,1-o)
VS="#version 330\nin vec2 p;out vec2 u;out vec3 w;uniform mat4 VP;uniform vec3 X,Y,C;uniform vec4 uv;void main(){w=C+X*(p.x-.5)+Y*(p.y-.5);u=vec2(mix(uv.x,uv.z,p.x),mix(uv.w,uv.y,p.y));gl_Position=VP*vec4(w,1);}"
FS="""#version 330
in vec2 u;in vec3 w;uniform sampler2D tex;uniform vec2 sz;uniform float blur,al,lit,shade;uniform vec2 L;uniform vec3 tint;out vec4 o;
const float G=2.399963;
vec4 S(vec2 q,float l){vec4 k=textureLod(tex,q,l);k.rgb*=k.a;return k;}
void main(){vec4 k;float pix=length(vec2(dFdx(u.x)*sz.x,dFdx(u.y)*sz.y));float base=max(0.,log2(max(pix,1e-4)));float R=blur*pix;
 if(R<.8*max(pix,.2)){k=S(u,max(0.,base-.35));}else{k=vec4(0);float l=max(base,log2(max(R/2.5,1.)));for(int i=0;i<16;i++){float r=sqrt((float(i)+.5)/16.)*R;float a=float(i)*G;k+=S(u+vec2(cos(a),sin(a))*r/sz,l);}k/=16.;}
 float d=length((w.xy-L)*vec2(1.,1.15));float e=mix(1.,.16+1.02*exp(-d*d/2.1),lit);if(shade>0.)k=vec4(0,0,0,k.a*shade);o=vec4(k.rgb*e*tint,k.a)*al;}"""
class Flat:
    def __init__(s):
        x=s.c=moderngl.create_standalone_context(**({} if __import__('os').name=='nt' else dict(backend='egl')));s.p=x.program(vertex_shader=VS,fragment_shader=FS);b=x.buffer(np.array([0,0,1,0,0,1,1,1],'f4').tobytes());s.v=x.vertex_array(s.p,[(b,'2f','p')]);s.q=2 if PV else 1 if len(sys.argv)<2 or sys.argv[1]!='sheet' else 3;s.w,s.h=W//s.q,HH//s.q;s.fb=x.framebuffer([x.texture((s.w,s.h),4,dtype='f2')]);s.T={};s.dry=0
        r=np.random.default_rng(1);wl=cv2.imread(str(H.parent/'intro/assets/t/plastered_wall_04_Diffuse.jpg'));g=np.float32(cv2.cvtColor(wl,cv2.COLOR_BGR2GRAY));g=(g-g.mean())/g.std();g=np.vstack([np.hstack([g,g[:,::-1]]),np.hstack([g,g[:,::-1]])[::-1]]);g=cv2.resize(g,(3072,3072),interpolation=cv2.INTER_AREA);s.put('wall',np.dstack([34+g*4.6,33+g*4.5,33+g*4.4,np.full_like(g,255)]).clip(0,255).astype('u1'))
        yy,xx=np.mgrid[-32:32,-32:32]+.5;s.put('dot',np.dstack([np.full((64,64),v,'u1') for v in(196,20,14)]+[(np.clip(31-np.hypot(xx,yy),0,1)*255).astype('u1')]));s.put('red',np.dstack([np.full((8,8),v,'u1') for v in(196,20,14,255)]));s.put('white',np.full((8,8,4),255,'u1'))
    def put(s,n,a):
        a=np.ascontiguousarray(a)
        if n in s.T and s.T[n][0].size==(a.shape[1],a.shape[0]): t=s.T[n][0];t.write(a.tobytes());t.build_mipmaps();return
        t=s.c.texture((a.shape[1],a.shape[0]),4,a.tobytes(),alignment=1);t.build_mipmaps();t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR);t.repeat_x=t.repeat_y=False;s.T[n]=(t,a.shape[1],a.shape[0])
    def get(s,n):
        if n not in s.T:
            f=AR/f'{n}.png';a=cv2.imread(str(f if f.exists() else AR/f'{n}.jpg'),-1);a=np.dstack([a,np.full(a.shape[:2],255,'u1')]) if a.shape[2]==3 else a;a=cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA)
            if not f.exists(): a=cv2.copyMakeBorder(a,24,24,24,24,cv2.BORDER_REPLICATE);a[:24,:,3]=a[-24:,:,3]=0;a[:,:24,3]=a[:,-24:,3]=0
            s.put(n,a)
        return s.T[n]
    def cam(s,x,y,z,roll=0,yaw=0,pit=0,foc=None,ap=30.):
        """one unit is half a picture height at distance 2.4"""
        r,a,b=map(math.radians,(roll,yaw,pit));R=lambda m:np.array(m,float);Rz=R([[math.cos(r),math.sin(r),0],[-math.sin(r),math.cos(r),0],[0,0,1]]);Ry=R([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]);Rx=R([[1,0,0],[0,math.cos(b),-math.sin(b)],[0,math.sin(b),math.cos(b)]]);V=np.eye(4);V[:3,:3]=Rz@Rx@Ry;V[:3,3]=-V[:3,:3]@R([x,y,z]);n,f=.02,60;k=2.4;P=np.zeros((4,4));P[0,0]=k*HH/W;P[1,1]=k;P[2,2]=(f+n)/(n-f);P[2,3]=2*f*n/(n-f);P[3,2]=-1;s.VP=P@V;s.eye=(x,y,z);s.V=V;s.foc=foc or z;s.ap=ap;s.L=(x,y+.12)
    def quad(s,n,x,y,z,w,rot=0,al=1.,lit=1.,sh=0.,h=None,uv=(0,0,1,1),tint=(1,1,1),tx=0.,ty=0.):
        if s.dry: return
        t,tw,th=s.get(n);p=s.p;h=h or w*th*(uv[3]-uv[1])/(tw*(uv[2]-uv[0]));r=math.radians(rot);X=np.array([math.cos(r)*math.cos(ty),math.sin(r),math.sin(ty)])*w;Y=np.array([-math.sin(r),math.cos(r)*math.cos(tx),math.sin(tx)])*h;C=np.array([x,y,z]);t.use(0);p['VP'].write(np.asarray(s.VP.T,'f4').tobytes());p['uv'].value=uv;p['sz'].value=(tw,th);p['L'].value=s.L
        def d(C,X,Y,extra,shade,al):
            v=np.array([[*(C+X*a_+Y*b_),1.] for a_ in(-.5,.5) for b_ in(-.5,.5)])@s.VP.T;ww=v[:,3]
            if (ww<.02).all(): return
            if (ww>.02).all():
                e=v[:,:2]/ww[:,None]
                if e[:,0].min()>1.12 or e[:,0].max()<-1.12 or e[:,1].min()>1.16 or e[:,1].max()<-1.16: return
            q=max(.05,-(s.V@np.array([*C,1.]))[2]);b=s.ap*abs(1/q-1/s.foc)*s.foc+extra/q;b=b/s.q if n!='wall' else 0;p['X'].value=tuple(X);p['Y'].value=tuple(Y);p['C'].value=tuple(C);p['blur'].value=b;p['shade'].value=shade;p['al'].value=al;p['lit'].value=lit;p['tint'].value=tint;s.v.render(moderngl.TRIANGLE_STRIP)
        if sh>0: d(C+np.array([.35*sh+.006,-.55*sh-.010,-z+.0005 if z<.3 else -.05]),X,Y,14+sh*150,.62*al/(1+sh*2),1.)
        d(C,X,Y,0,0.,al)
    def line(s,a,b,w,z=.02,n='red',sh=.012,al=1.):
        a,b=np.array(a,float),np.array(b,float);m=(a+b)/2;L=np.linalg.norm(b-a)
        if L>1e-4: s.quad(n,m[0],m[1],z,L,rot=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),h=w,sh=sh,al=al)
    def frame(s,f,t,dt=.5/FPS,n=None):
        """f(t) draws; several moments of the open shutter are laid over each other"""
        if n is None:
            V=[]
            for u in(t-dt/2,t+dt/2): s.dry=1;f(u);V.append((s.VP@np.array([s.eye[0],s.eye[1],0,1]))[:3]);V[-1]=np.array([*s.eye])
            v=np.linalg.norm(V[1]-V[0])/max(.3,s.eye[2])*HH;n=int(np.clip(v/(4.5 if s.q==1 else 9),7,24));s.dry=0
        o=np.zeros((s.h,s.w,3),'f4');s.c.enable(moderngl.BLEND);s.c.blend_func=(moderngl.ONE,moderngl.ONE_MINUS_SRC_ALPHA)
        for i in range(n): s.fb.use();s.fb.clear(0,0,0,1);f(t+((i+.5)/n-.5)*dt);o+=np.frombuffer(s.fb.read(components=3,dtype='f2'),'f2').reshape(s.h,s.w,3)[::-1]
        o=np.array(o/n);return o if s.q==1 else cv2.resize(o,(W,HH))
# ---------- the wall: where everything hangs (one unit = half a frame height)
F=None
PH=[('ph_rooms',0,0,.02,2.10,-2.2),('ph_out',-2.75,.55,.0,1.5,3.5),('ph_door',-2.35,-1.25,.03,1.55,-4),('ph_chest',3.85,.35,.02,1.95,2.4),('ph_torch',4.75,-1.62,.05,1.95,-3.2),('ph_bridge',2.2,2.1,.0,1.5,-3),('ph_house',5.9,1.75,.0,1.5,4)]
IMG=(114/1828,114/1128)                                                                      # where the picture begins inside its paper
MAPX,MAPY,MAPW,MAPR=9.2,-.55,4.0,1.6
def on_map(wx,wy):
    k=62/2000;u=((wx-39)/k)/1860;v=((wy-63)/k);r=math.radians(MAPR);s_=MAPW/1860;a,b=u*1860*s_,v*s_;return MAPX+a*math.cos(r)-b*math.sin(r),MAPY+a*math.sin(r)+b*math.cos(r)
def tag(n,x,y,w,rot,on,t,z=.05):
    if t<on-.10: return
    k=E(t,on-.10,on+.06,.2,.9);F.quad(n,x,y,z+.5*(1-k),w*(1+.18*(1-k)),rot+5*(1-k),al=min(1,(t-on+.10)/.05),sh=.02+.35*(1-k))
def photo(i,t,al=1.):
    n,x,y,z,w,r=PH[i];F.quad(n,x,y,z,w,r,sh=.03);h=w*1128/1828;a=math.radians(r);tx,ty=x-math.sin(a)*(h/2-.055),y+math.cos(a)*(h/2-.055);F.quad('tape',tx,ty,z+.012,.30,r+3+i*1.7,al=.86,sh=.004)
CARD=(.18,-1.30);BOARD_=[]
def wall(t):
    for i in range(-1,3): F.quad('wall',i*6.2,0,0,6.2,uv=(0,0,1,1) if i%2 else (1,0,0,1))
    r=np.random.default_rng(12)
    for k in range(16): x,y=-3+k*.95+r.uniform(-.3,.3),(2.3 if k%2 else -2.75)+r.uniform(-.3,.3);F.quad(['ph_out','ph_door','ph_bridge','ph_house','ph_torch','ph_chest'][k%6],x,y,.001,1.1,r.uniform(-14,14),tint=(.34,.33,.33),sh=.01)
def rooms(t):
    """from the recording back to a photograph on the wall, then along the wall"""
    th,h0=c['he'],c['port'];ho,wo,wi=c['chests'],c['torches'],c['and'];n,x,y,z,w,r=PH[0];zf=2.4*(w*1600/1828)*9/16/2                               # the picture fills the frame
    K=[(h0,0,0,zf,r,0,0),(c['back'],0,0,zf,r,0,0),(min(c['back']+.85,th+.04),.10,-.38,3.05,-1.0,-5,2),(max(min(c['back']+.85,th+.04)+.16,th-.05),.12,-.44,2.98,-.7,-4.5,2),(th+.88,CARD[0]+.05,CARD[1]+.12,1.42,1.8,3,-3),(ho-.36,CARD[0]+.10,CARD[1]+.13,1.34,2.2,3.5,-3),
       (ho+.03,3.85,.30,2.02,-1.2,-3,0),(wo-.22,3.90,.31,1.92,-1.5,-3.5,0),(wo+.10,4.75,-1.55,2.02,1.6,3,2),(wi-.20,4.78,-1.56,1.90,1.9,3.5,2),(wi+.35,*on_map(39,51),2.05,-7,-4,4)]
    P=on_map(39,59.4);D=on_map(39,79.6);p,h=c['pointing'],c['house'];K+=[(p-.12,P[0]+.03,P[1]-.08,1.72,-6.4,-4,4),(h+.05,D[0]+.05,D[1]-.20,1.78,3.2,3,-3),(c['people']+.1,D[0]+.06,D[1]-.16,1.62,3.8,3.4,-3)]
    assert all(p_[0]<q_[0] for p_,q_ in zip(K,K[1:])),[round(k_[0],2) for k_ in K]
    a=K[0];b=K[-1]
    for i in range(len(K)-1):
        if K[i][0]<=t<K[i+1][0]: a,b=K[i],K[i+1]
    if t>=K[-1][0]: a=b=K[-1]
    d=b[0]-a[0];hold=d>0 and math.hypot(b[1]-a[1],b[2]-a[2])<.12 and abs(b[3]-a[3])<.25;q=0 if d<=0 else (t-a[0])/d if hold else E(t,a[0],b[0],.62,.72);v=[m+(n_-m)*q for m,n_ in zip(a[1:],b[1:])];far=math.hypot(b[1]-a[1],b[2]-a[2]);z_=v[2]+(0 if hold else .55*min(1.6,far/3)*math.sin(math.pi*q)**2)      # long ways swing out a little
    F.cam(v[0],v[1],z_,v[3],v[4],v[5],foc=z_-.02,ap=0 if t<c['back'] else 26*E(t,c['back'],c['back']+.4))
    wall(t);[photo(i,t) for i in range(1,len(PH))]
    F.quad('map',MAPX,MAPY,.01,MAPW,MAPR,sh=.03);[F.quad('tape',*on_map(*q),.02,.34,a_,al=.86,sh=.004) for q,a_ in(((8.5,94),45),((69,94),-42),((8.5,32),-46),((69,32),44))]
    if t>p-.05:
        k=E(t,p-.05,h+.02,.45,.8);n_=int(26*k)+1;r=np.random.default_rng(2);L=[on_map(39+r.normal(0,.07),59.4+(79.6-59.4)*i/26) for i in range(27)];e=59.4+20.2*k
        for i in range(n_):
            A=L[i];B=L[i+1] if i<n_-1 and i<26 else on_map(39,e);F.line((A[0]+.012,A[1]-.016),(B[0]+.012,B[1]-.016),.034,.0215,n='black',sh=0,al=.45)
        for i in range(n_):
            A=L[i];B=L[i+1] if i<n_-1 and i<26 else on_map(39,e)
            F.line(A,B,.026,.022,sh=0);F.quad('dot',B[0],B[1],.022,.026)
    tag('bridge',*on_map(46.2,52.5),.52,-3,c['bridge'],t);tag('house',*on_map(48.5,83.2),.56,2.5,h,t)
    photo(0,t)
    if t>th-.08: tag('built',*CARD,1.30,1.6,th+.02,t,.04);F.quad('tape',CARD[0]-.60,CARD[1]+.17,.06,.26,48,al=.86*min(1,max(0,(t-th-.045)/.04)),sh=.004)
    tag('chests',3.85+.62,.35-.60,.50,-3,ho,t);tag('torches',4.75-.60,-1.62-.58,.54,2.5,wo,t)
    # paper close to the lens: it is never sharp, and it makes the way visible
    for q in((1.75,.55,.95,1.0,14),(6.9,-1.55,.9,1.1,-17),(-1.9,1.15,.8,1.0,9),(2.6,-1.9,.7,.9,-24)): F.quad('black',*q[:3],q[3],q[4],lit=0.,al=.96)
def wipe(t):
    """a sheet passes in front of the lens"""
    k=(t-c['people']+.20)/.40
    if 0<k<1: F.cam(0,0,2.4,0,foc=2.4,ap=30);F.quad('ph_house',4.6-9.2*k,.1,1.35,3.3,-9,lit=0.,tint=(.55,.54,.53))
def pair(t):
    """two photographs, one place: thread goes from chest to chest"""
    a=c['then'];d=c['diff'];k=E(t,a-.1,a+1.0,.2,.8);q=E(t,d-.35,c['dark'],.7,.2);x=.15*(1-k)+.05*math.sin(t*.7);F.cam(x,-.02,3.16-.22*k-.035*max(0,t-a)-1.0*q,.9*(1-k)-1.2+.6*(t-a),4*(1-k),0,foc=2.92-.035*max(0,t-a)-1.0*q,ap=24)
    for i in range(-1,2): F.quad('wall',i*6.2+1.4,.4,0,6.2,uv=(0,0,1,1) if i%2 else (1,0,0,1))
    A=(-1.03,.10,.02,1.92,-1.6);b=E(t,c['another']-.30,c['another']+.22,.3,.9);B=(1.05+1.9*(1-b),.06-.35*(1-b),.02+.5*(1-b),1.92,1.9+16*(1-b));F.quad('live_a',*A[:4],A[4],sh=.03);F.quad('tape',A[0]-.02,A[1]+.56,.035,.30,2,al=.86,sh=.004)
    if t>c['another']-.32: F.quad('live_b',*B[:4],B[4],sh=.03+.45*(1-b));F.quad('tape',B[0]+.0,B[1]+.56,B[2]+.015,.30,-3,al=.86,sh=.004)
    tag('hisworld',A[0]-.42,A[1]-.72,.56,-2,a+.35,t);tag('otherworld',B[0]-.10,B[1]-.74,.98,1.5,c['another']+.42,t)
    def pt(P,u,v): w=P[3];h=w*1128/1828;r=math.radians(P[4]);X,Y=(u-.5)*w,(.5-v)*h;return P[0]+X*math.cos(r)-Y*math.sin(r),P[1]+X*math.sin(r)+Y*math.cos(r)
    for j,(u,v) in enumerate(PTS):
        o=c['link']+j*.20;g=E(t,o,o+.26,.4,.8)
        if t>o-.04:
            p,q_=pt(A,u,v),pt(B,u,v);m=(p[0]+(q_[0]-p[0])*g,p[1]+(q_[1]-p[1])*g);F.line(p,m,.012,.05,sh=.02);F.quad('pin',*p,.06,.075,sh=.02)
            if g>.97: F.quad('pin',*q_,.06,.075,sh=.02)
PTS=((.285,.655),(.415,.55),(.69,.55))
def torn(last,t):
    """the picture before is paper too: it rips down the middle and shows what lies behind it"""
    k=E(t,c['then']-.12,c['then']+.40,.5,.6)
    if k>=1: return None
    r=np.random.default_rng(5);y=np.arange(HH);z=np.cumsum(r.normal(0,1.,HH));z-=np.linspace(0,z[-1],HH);n=lambda s_:cv2.GaussianBlur(r.normal(0,1,(HH,1)).astype('f4'),(0,0),s_)[:,0];e=W*.52+z*2.0+n(1.2)*7+n(9)*50;fib=9+np.abs(n(2)*30)+np.abs(n(.8))*8;prog=np.clip((E(t,c['then']-.12,c['then']+.16,.4,.6)*1.25-y/HH)*6,0,1)
    g=k*k*W*.66;o=np.zeros((HH,W,4),'f4');xx=np.arange(W)[None];sh=np.zeros((HH,W),'f4')
    for sg in(-1,1):
        im=np.zeros((HH,W,4),'f4');m=(xx<e[:,None]) if sg<0 else (xx>=e[:,None]);im[...,:3]=last;im[...,3]=m
        lip=((xx>=e[:,None]-fib[:,None]*.2)&(xx<e[:,None]+fib[:,None])) if sg<0 else ((xx<e[:,None]+fib[:,None]*.2)&(xx>=e[:,None]-fib[:,None]*.35));pg=(prog[:,None]>.02);im[lip&pg]=(.90,.88,.84,1.);im[...,:3]*=im[...,3:]
        M=cv2.getRotationMatrix2D((W/2+sg*W*.5,HH*1.05),-sg*k*7,1);M[0,2]+=sg*g;q=cv2.warpAffine(im,M,(W,HH));s_=cv2.GaussianBlur(cv2.warpAffine(im[...,3],M+np.array([[0,0,14*sg*-1],[0,0,20]]),(W,HH)),(0,0),16);o=o*(1-q[...,3:])+q;sh=np.maximum(sh,s_)
    return o,sh
def finish(o,t):
    y,x=np.mgrid[-1:1:HH*1j,-1:1:W*1j];o=o*(1-.26*np.clip(np.hypot(x*.86,y*.8),0,1.3)**2.6)[...,None];n=np.random.default_rng(int(t*FPS)).normal(0,.011,(HH//2,W//2,1)).astype('f4');return (np.clip(o+cv2.resize(n,(W,HH))[...,None]*(.5+o.mean()),0,1)*255+.5).astype('u1')
_g={};FONT=str(H.parent/'intro/assets/fonts/oswald-600.ttf')
def footage(name,k):
    """pictures that move inside their paper"""
    if name not in _g: _g[name]=cv2.cvtColor(cv2.imread(str(AR/'ph_rooms.png'),-1),cv2.COLOR_BGRA2RGBA)
    a=_g[name];f=cv2.imread(str(H/f'out/mov/{name}{k:04d}.jpg'))
    if f is not None: a[114:114+900,114:114+1600,:3]=cv2.cvtColor(cv2.resize(f,(1600,900),interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB);F.put(name,a)
def three(f):
    a=cv2.imread(str(H/(f'out/pv/{f:04d}.png' if PV else f'out/r3/{f:04d}.png')))
    if a is None and PV: a=cv2.imread(str(H/f'out/pv/{f-1:04d}.png'))
    return None if a is None else np.float32(cv2.cvtColor(cv2.resize(a,(W,HH),interpolation=cv2.INTER_LANCZOS4).clip(0,255) if a.shape[1]!=W else a,cv2.COLOR_BGR2RGB))/255
def picture(t):
    global F
    if F is None: F=Flat()
    f=round(t*FPS)
    if t>=c['title']-1e-6:                                                                  # the title: one sharp picture, the lamps strike, the camera leans in
        if 'T' not in _g: _g['T']=np.float32(cv2.resize(cv2.cvtColor(cv2.imread(str(H/('out/pv/title.png' if PV else 'out/title.png'))),cv2.COLOR_BGR2RGB),(W,HH),interpolation=cv2.INTER_CUBIC))/255
        u=t-c['title'];z=1+.035*(1-math.exp(-u*.9));b=.62 if u<.02 else 1+.16*math.exp(-(u-.04)*9);M=cv2.getRotationMatrix2D((W/2,HH*.40),0,z);h_=np.zeros((HH,W,3),'f4');i=cv2.warpAffine(_g['T'],M,(W,HH),flags=cv2.INTER_CUBIC);return np.clip(i*b,0,1)*(1 if u<END-c['title']-.45 else max(0,(END-c['title']-1/FPS-u)/.42))
    if t<c['port']-1e-6 or t>=c['dark']-1e-6: o=three(f);return np.zeros((HH,W,3),'f4') if o is None else o
    if t<c['people']-1e-6:
        if t<c['back']+1.: footage('ph_rooms',min(f-round(c['port']*FPS),int((c['back']-c['port'])*FPS)+2))
        o=F.frame(rooms,t)
    elif t<c['then']-.13: o=three(f);o=np.zeros((HH,W,3),'f4') if o is None else o
    else:
        for n in('live_a','live_b'): footage(n,max(0,f-round((c['then']-.2)*FPS)))
        o=F.frame(pair,t);last=three(round((c['then']-.13)*FPS)-1);q=torn(last,t) if last is not None else None
        if q: o=o*(1-.55*q[1][...,None]*(1-q[0][...,3:]));o=o*(1-q[0][...,3:])+q[0][...,:3]
    if abs(t-c['people'])<.25:
        s=np.zeros((F.h,F.w,4),'f4');n=7
        F.c.enable(moderngl.BLEND);F.c.blend_func=(moderngl.ONE,moderngl.ONE_MINUS_SRC_ALPHA)
        for i in range(n): F.fb.use();F.fb.clear(0,0,0,0);wipe(t+((i+.5)/n-.5)*.5/FPS);s+=np.frombuffer(F.fb.read(components=4,dtype='f2'),'f2').reshape(F.h,F.w,4)[::-1]
        s=cv2.resize(s/n,(W,HH));o=o*(1-s[...,3:])+s[...,:3]
    a=min(1,max(0,(t-c['rec'])/.2),max(0,(c['back']+.1-t)/.2))
    if a>0:
        if 'rec' not in _g:
            from PIL import Image,ImageDraw,ImageFont;im=Image.new('L',(W,HH));ImageDraw.Draw(im).text((70,HH-70),'RECREATION',font=ImageFont.truetype(FONT,30),fill=255,anchor='ls');_g['rec']=np.float32(im)[...,None]/255
        m=_g['rec']*a*.8;o=o*(1-m)+m*.92
    return o
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        L=[cv2.resize(finish(picture(round(float(t)*FPS)/FPS),float(t)),(640,360),interpolation=cv2.INTER_AREA) for t in sys.argv[3:]]
        while len(L)%3: L.append(L[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(L[i:i+3]) for i in range(0,len(L),3)])[...,::-1])
    else:
        i,n=int(sys.argv[2]),int(sys.argv[3]);O=H/('out/flp' if PV else 'out/fl');O.mkdir(exist_ok=True)
        for f in(range(i,round(END*FPS),n) if len(sys.argv)<5 else range(i,n,int(sys.argv[4]))): cv2.imwrite(str(O/f'{f:05d}.jpg'),finish(picture(f/FPS),f/FPS)[...,::-1],[1,96])
