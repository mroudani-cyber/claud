"""Shots that flow into each other: one camera that never stops, in real block worlds.
A world can be seen on a screen or through a portal of another one, words stand between the trees, and things grow until they are the picture."""
import os,sys,math,functools
from pathlib import Path
H_=Path(__file__).resolve().parent;R_=H_.parent;[sys.path.insert(0,str(R_/d)) for d in('dream','film','film3d')]
import numpy as np,cv2,r3d as R3,actors as AC
from PIL import Image,ImageDraw,ImageFont
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
FPS=24;MC=R_/'dream/assets/mc';FONT=R_/'intro/assets/fonts'
clamp=lambda x,a=0.,b=1.:max(a,min(b,x));lerp=lambda a,b,t:a+(b-a)*t
seg=lambda t,a,b:clamp((t-a)/(b-a))
def smooth(x): x=clamp(x);return x*x*x*(x*(x*6-15)+10)
def out(x,k=4): return 1-(1-clamp(x))**k
def inn(x,k=3): return clamp(x)**k
# ───────────── worlds
FOG=dict(day=((.55,.62,.70),150.,.8),snow=((.55,.62,.70),150.,.8),desert=((.70,.62,.48),150.,.8),mesa=((.62,.36,.20),150.,.8),night=((.012,.02,.045),150.,.8),theend=((.05,.03,.08),150.,.8),pent=((.78,.62,.46),230.,.75),den=((0,0,0),40.,0.),nether=((.22,.03,.02),150.,.8))
EXP=dict(desert=.74,snow=.70,mesa=.74,nether=.9,theend=.8,night=1.5,day=.70,pent=.66,den=1.1)
SUN=dict(nether=((.4,-.5,.7),(1.,.52,.30),(.50,.26,.20)),day=((.48,-.62,.62),(1.,.95,.86),(.42,.50,.62)),snow=((-.35,-.60,.70),(1.,.95,.90),(.50,.57,.66)),mesa=((.5,-.6,.6),(1.,.78,.54),(.50,.42,.40)),desert=((.5,-.55,.65),(1.,.90,.72),(.52,.52,.50)),night=((.3,-.5,.8),(.10,.13,.22),(.05,.06,.09)),pent=((.62,-.60,.50),(1.,.80,.56),(.40,.42,.50)),den=((.3,-.5,.8),(.30,.19,.10),(.035,.03,.03)))
class Path3:
    """camera keys (t, eye, target, roll, lens) → one smooth ride"""
    def __init__(s,K,soft=.10):
        K=[(k+(0.,1.)[len(k)-3:]) if len(k)<5 else k for k in K];T=np.array([k[0] for k in K],float);A=np.array([[*k[1],*k[2],k[3],k[4]] for k in K],float);s.t0,s.dt=T[0]-.5,1/240;t=np.arange(s.t0,T[-1]+.5,s.dt);f=PchipInterpolator(T,A,axis=0);v0=f.derivative()(T[0]);v1=f.derivative()(T[-1]);X=f(np.clip(t,T[0],T[-1]))
        X+=np.where(t<T[0],t-T[0],0)[:,None]*v0+np.where(t>T[-1],t-T[-1],0)[:,None]*v1;s.X=gaussian_filter1d(X,soft/s.dt,axis=0,mode='nearest')
    def at(s,t): i=clamp((t-s.t0)/s.dt,0,len(s.X)-1.001);k=int(i);return lerp(s.X[k],s.X[k+1],i-k)
    def view(s,t): a=s.at(t);return R3.look(a[:3],a[3:6],math.radians(a[6])),a[:3].copy(),a[7]
class Follow:
    """the same ride, but for a while the camera keeps its eye on something that moves: (from, fully, until, gone)"""
    def __init__(s,p,f,w,most=1.): s.p,s.f,s.w,s.m=p,f,w,most
    def at(s,t): a=s.p.at(t).copy();b,c,d,e=s.w;k=s.m*smooth(seg(t,b,c))*(1-smooth(seg(t,d,e)));a[3:6]=lerp(a[3:6],np.asarray(s.f(t),float),k) if k>0 else a[3:6];return a
    view=Path3.view
# ───────────── words in the world
FACE=dict(serif='playfair-display-900',display='dm-serif-display-400',caps='bebas-neue-400',italic='instrument-serif-400-italic',ui='space-grotesk-600',tall='league-gothic-400',news='abril-fatface-400')
_tx={}
def glyphs(g,txt,face,col=(255,255,255)):
    k=(id(g),txt,face,col)
    if k not in _tx:
        S=300;f=ImageFont.truetype(str(FONT/f'{FACE[face]}.ttf'),S);A,D=f.getmetrics();L=[]
        for i,c in enumerate(txt):
            if c==' ': continue
            x=f.getlength(txt[:i+1])-f.getlength(c);w=int(f.getlength(c))+80;im=Image.new('L',(w,A+D+40),0);ImageDraw.Draw(im).text((40,20),c,font=f,fill=255);a=np.array(im);q=np.dstack([np.full(a.shape,v,np.uint8) for v in col]+[a]);L.append((g.tex(q),x-40,w,A+D+40))
        _tx[k]=(L,f.getlength(txt),A,f.getbbox('H')[1]-0)
    return _tx[k]
def words(g,txt,at,size,t=9.,face='serif',yaw=0.,gap=.045,dur=.7,mode='rise',a=1.,bright=1.,expo=.7,flat=False,align=0.,col=(255,255,255)):
    """size = height of a capital letter in blocks; `at` = middle of the baseline.  rise: every letter comes up from behind what stands in front of it"""
    L,W,A,_=glyphs(g,txt,face,col);u=size/210.;I=[];cx,sx=math.cos(yaw),math.sin(yaw);ux=np.array([cx,sx,0.]);uy=np.array([-sx,cx,0.]) if flat else np.array([0,0,1.])
    for i,(tx,x,w,h) in enumerate(L):
        q=out((t-i*gap)/dur,4)
        if q<=0: continue
        X=(x+w/2-W*(.5+align))*u;Y=(A+20-h/2)*u;dy=dz=0.;al=a
        if mode=='rise': dy=-(1-q)*size*1.25
        elif mode=='fall': dy=(1-q)*size*1.1;al*=clamp(q*1.6)
        elif mode=='near': al*=clamp(q*1.4)
        o=np.array(at,float)+ux*X+uy*(Y+dy)+(np.array([sx,-cx,0])*(1-q)*size*1.6 if mode=='near' else 0)
        I.append(dict(kind=0,o=o,x=ux*w*u/2,y=uy*h*u/2,tex=tx,a=al,gain=0.,back=2.1*bright/expo,nomirror=True,dw=int(al>.95)))
    return I
def ink(I,eye,room,c=(.012,.016,.024),expo=.7):
    """dark letters far away stay dark: takes back what the haze adds"""
    F,d,k0=FOG[room]
    for q in I: k=k0*(1-math.exp(-(np.linalg.norm(q['o']-eye)/d)**1.5));q['back']=1.;q['mul']=tuple(float((c[i]/expo-F[i]*k)/(1-k)) for i in range(3))
    return I
def soft(g):
    k=(id(g),'soft')
    if k not in _tx: y,x=np.mgrid[-1:1:128j,-1:1:128j];a=np.clip(1-np.hypot(x,y),0,1)**1.4;_tx[k]=g.tex(np.dstack([np.zeros((128,128,3),np.uint8),(a*255).astype(np.uint8)]))
    return _tx[k]
def shade(g,x,y,z,r=.55,a=.55,sx=1.,sy=1.): return dict(kind=3,o=(x,y,z+.012),x=(r*sx,0,0),y=(0,r*sy,0),tex=soft(g),a=a,dw=0,pr=.3)
# ───────────── things made of blocks.  a part = (texture, n×10 vertices, light per vertex)
DIR=[((0,0,1),[(0,0,1),(1,0,1),(1,1,1),(0,1,1)]),((0,0,-1),[(0,1,0),(1,1,0),(1,0,0),(0,0,0)]),((0,-1,0),[(0,0,0),(1,0,0),(1,0,1),(0,0,1)]),((0,1,0),[(1,1,0),(0,1,0),(0,1,1),(1,1,1)]),((-1,0,0),[(0,1,0),(0,0,0),(0,0,1),(0,1,1)]),((1,0,0),[(1,0,0),(1,1,0),(1,1,1),(1,0,1)])]
def blocks(B,tex=lambda k,n:MC/f'block/{k}.png'):
    """{(x,y,z): name} → parts around the origin, with the corners a little darker where blocks meet"""
    P={}
    for (x,y,z),k in B.items():
        for n,q in DIR:
            if (x+n[0],y+n[1],z+n[2]) in B: continue
            v=[]
            for c in q:
                o=[2*c[i]-1 if n[i]==0 else 0 for i in range(3)];ax=[i for i in range(3) if n[i]==0];e=[0,0,0];e[ax[0]]=o[ax[0]];f=[0,0,0];f[ax[1]]=o[ax[1]];b=(x+n[0],y+n[1],z+n[2]);s1=(b[0]+e[0],b[1]+e[1],b[2]+e[2]) in B;s2=(b[0]+f[0],b[1]+f[1],b[2]+f[2]) in B;s3=(b[0]+o[0],b[1]+o[1],b[2]+o[2]) in B;ao=1-.17*(3 if s1 and s2 else s1+s2+s3);v.append(((x+c[0],y+c[1],z+c[2]),ao))
            U=[(.01,.01),(.99,.01),(.99,.99),(.01,.99)];L=P.setdefault(str(tex(k,n)),[])
            for i in(0,1,2,0,2,3): L.append((*v[i][0],*n,*U[i],v[i][1],0))
    return [(p,np.float32(v)) for p,v in P.items()]
def item(png):
    """an item the way the game shows it: its picture, one pixel thick.  stands in the x-z plane, one block tall"""
    a=cv2.imread(str(png),-1)[:16];B={(i-8,0,7-j):(i,j) for j in range(16) for i in range(16) if a[j,i,3]>100};V=[]
    for (x,y,z),(i,j) in B.items():
        for n,q in DIR:
            if (x+n[0],y+n[1],z+n[2]) in B: continue
            for k in(0,1,2,0,2,3): c=q[k];V.append((x+c[0],y+c[1]-.5,z+c[2],*n,(i+.5)/16,1-(j+.5)/16,1,0))
    v=np.float32(V);v[:,:3]/=16;return [(str(png),v)]
def turn(P,B=np.eye(3),at=(0,0,0),k=1.,c=(0,0,0)):
    o=[]
    for p,v in P: w=v.copy();w[:,:3]=(v[:,:3]-np.float32(c))@np.float32(B).T*k+np.float32(at);w[:,3:6]=v[:,3:6]@np.float32(B).T;o.append((p,w))
    return o
def _ramps(g):
    k=(id(g),'r2')
    if k not in _tx:
        x=np.linspace(0,1,256)*3;a=np.zeros((256,256,4),np.float32);a[...,:3]=np.tile(x[None,:,None],(256,1,3));b=np.zeros_like(a);b[...,:3]=np.tile(x[:,None,None],(1,256,3));_tx[k]=[g.tex(q.astype(np.float16),False,f2=True) for q in(a,b)]
    return _tx[k]
def emit(g,parts,L,glow=0.):
    """two lights: L = [(direction, colour, ambient share), …]; the second one is the sky or a screen"""
    x=g.x;P=g.P;f=lambda k,v:P.__setitem__(k,v) if k in P else None;a,b=_ramps(g);a.use(1);b.use(2);f('g0',tuple(L[0][1]));f('g1',tuple(L[1][1]));f('asat',1.);f('hasT',1);f('cut',1);f('tint',(1,1,1));f('emit',(glow,)*3);f('scale',(1,1));f('amin',0.);f('rough',.8);f('metal',0.);f('wet',0.);by={}
    for p,v in parts: by.setdefault(str(p),[]).append(v)
    for p,V in by.items():
        v=np.concatenate(V).astype(np.float32);ao=np.where(v[:,8]>0,v[:,8],1.)
        for i,(d,c,am) in enumerate(L): d=np.float32(d)/np.linalg.norm(d);v[:,8+i]=np.clip((np.clip(v[:,3:6]@d,0,1)*(1-am)+am*(.72+.28*v[:,5]))*ao/3*(2.2 if i==0 else 1.),.002,.998)
        b_=x.buffer(v.tobytes());AC.tex(g,p).use(0);q=x.vertex_array(P,[(b_,'3f 3f 2f 2f','p','n','u','l')]);q.render();q.release();b_.release()
def lights(room): d,c,a=SUN[room];return [(d,c,.10),((0,0,1),a,.80)]
def player(name,at,yaw,J={},tilt=(0,0),k=AC.PX):
    P=[]
    for p,v in AC.pose(name,at,yaw,J,k,tilt): v=v.copy();v[:,8]=1.;P.append((p,v))
    return P
def hand(at,yaw,J,side='ra',k=AC.PX,down=12.):
    """where the fist of a posed player is"""
    j={'ra':(-6,0,22),'la':(6,0,22)}[side];q=AC.rot(*J.get(side,(0,0,0)))@np.array([0,0,-down])+np.array(j);return AC.rot(0,0,yaw)@q*k+np.array(at,float)
# ───────────── one world, one moment
class World:
    def __init__(s,g,name): s.g,s.n=g,name;s.R=g.room(name);s.fog=FOG[name];s.x=EXP[name];s.L=lights(name)
    def shot(s,path,t,items=(),parts=(),focus=None,ap=0.,over=(),shutter=.5,g0=(1,1,1),g1=(1,1,1),L=None,expo=None,overL=None,depth=False,vis=None):
        """→ linear picture.  parts move with the world, `over` are things the camera travels with (no camera blur on them)"""
        g=s.g;V,e,z=path.view(t);V1,_,_=path.view(t+1/FPS);R3.FOV=2*math.atan(18/28/z);act=(lambda g_,sc,M,eye,mi:emit(g_,parts,L or s.L)) if len(parts) else None
        sc=R3.Scene(s.R,(V,e),list(items),g0,g1,s.fog,expo or s.x,focus or 8.,ap,0.,act);a=R3.render(g,sc,V1,shutter);M=R3.persp(R3.FOV,g.w/g.h,g.near,g.far)@V;s.M,s.e,s.V=M,e,V;D=None
        if over or depth: D=np.frombuffer(g.dt.read(),np.float32).reshape(g.h,g.w)[::-1].copy();s.D=D
        if over:
            for q in over: a=s.lay(a,q,M,e,overL or L or s.L,D if vis is None else vis)
        return a
    def lay(s,a,q,M,e,L,D=None):
        g=s.g;x=g.x;P,LL,front=q if isinstance(q,tuple) else (q,L,False);g.fb.use();x.disable(R3.mg.BLEND);g.fb.clear(0,0,0,0,depth=1.);x.enable(R3.mg.DEPTH_TEST);x.depth_func='<=';f=lambda k,v:g.P.__setitem__(k,v) if k in g.P else None
        f('M',tuple(M.T.ravel()));f('eye',tuple(e));f('fogk',0.);f('expo',s.x);f('flip',0.);f('T',0);f('A',1);f('B',2);f('E',3);f('R',4);emit(g,P,LL or L)
        b=np.frombuffer(g.ct.read(),np.float16).reshape(g.h,g.w,4)[::-1].astype(np.float32);m=b[...,3]>.5
        if D is not None and not front: d=np.frombuffer(g.dt.read(),np.float32).reshape(g.h,g.w)[::-1];m&=d<=D+1e-6
        a=a.copy();a[m]=b[m][:,:3];return a
def project(M,p,w,h): q=M@np.array([*p,1.]);return None if q[3]<.02 else ((q[0]/q[3]*.5+.5)*w,(.5-q[1]/q[3]*.5)*h)
def window(M,c,hw,hh,w,h):
    """how much of every pixel looks through an opening in the plane y=c.y (clipped where it passes the camera)"""
    P=[np.array([c[0]+sx*hw,c[1],c[2]+sz*hh,1.]) for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1))];Q=[M@p for p in P];o=[];n=.03
    for i in range(4):
        a,b=Q[i],Q[(i+1)%4]
        if a[3]>=n: o.append(a)
        if (a[3]>=n)!=(b[3]>=n): u=(n-a[3])/(b[3]-a[3]);o.append(a+(b-a)*u)
    m=np.zeros((h,w),np.uint8)
    if len(o)>2: p=np.array([((q[0]/q[3]*.5+.5)*w,(.5-q[1]/q[3]*.5)*h) for q in o]);cv2.fillConvexPoly(m,(np.clip(p,-60000,60000)*16).astype(np.int32),255,cv2.LINE_AA,4)
    return m.astype(np.float32)[...,None]/255
def film(a,n,w=1920,h=1080,grade=(1,1,1),glow=.09,sat=1.04):
    if a.shape[1]!=w: a=cv2.resize(np.minimum(a,14),(w,h),interpolation=cv2.INTER_AREA)
    return R3.finish(a,n,grade,glow,sat)
# ───────────── models
@functools.lru_cache(None)
def jet():
    """a fighter, 1 cell = a quarter block, nose to +y"""
    B={};G,D,K='gray_concrete','light_gray_concrete','black_concrete'
    for y in range(-26,30):
        w=0 if y>25 else 1 if y>17 else 2 if y>-24 else 1;hh=0 if y>25 else 1 if y>14 else 2
        for x in range(-w,w+1):
            for z in range(-(hh>0),hh+(1 if -8<y<14 and abs(x)<2 else 0)):
                if abs(x)==2 and z==hh-0: continue
                B[x,y,z]=G if z>=0 else D
        if 4<y<13:
            for x in(-1,0,1): B[x,y,3 if 6<y<12 else 2]='blue_stained_glass' if 0 else K
        if -14<=y<=6:                                                      # swept wings
            q=int((6-y)*.95)
            for x in range(3,min(3+q,19)):
                if y<-14+ (x-3)*.12: continue
                for s in(-1,1): B[s*x,y,0]=G if (x%6 or 1) else D
        if -26<=y<-18:
            q=int((-17-y)*1.0)
            for x in range(3,min(3+q,10)):
                for s in(-1,1): B[s*x,y,0]=D
            for z in range(1,min(2+int((-17-y)*1.05),9)):
                for s in(-1,1): B[s*3,y,z]=G
        if -26<=y<6:
            for s in(-1,1): B[s*3,y,-1]=D;B[s*3,y,0]=G
    for s in(-2,2):
        for x in(-1,0,1):
            for z in(-1,0,1): B[s+x,-27,z]=K
    P=blocks(B);F=blocks({(s+x,-28,z):'glowstone' for s in(-2,2) for x in(0,) for z in(0,)});return [(p,np.hstack([v[:,:3]*.25,v[:,3:]])) for p,v in P],[(p,np.hstack([v[:,:3]*.25,v[:,3:]])) for p,v in F]
def chest(open_,at,yaw=0.,k=1/16):
    p=MC/'entity/chest/normal.png';sz=(64,64);b=AC.boxv((0,19),(14,10,14),(0,0,5),0,sz);l=AC.boxv((0,0),(14,5,14),(0,-7,2.5),0,sz);t=AC.boxv((0,0),(2,4,1),(0,-14.5,-.5),0,sz);R=AC.rot(-open_,0,0).astype(np.float32);o=[(p,b)]
    for v in(l,t): v=v.copy();v[:,:3]=v[:,:3]@R.T+np.float32([0,7,10]);v[:,3:6]=v[:,3:6]@R.T;o.append((p,v))
    for _,v in o: v[:,8]=1.
    return turn(o,AC.rot(0,0,yaw),at,k)
def gate(h=5,w=4):
    """a portal frame of obsidian: opening 2×3 blocks, middle of the opening at the origin"""
    B={(x,0,z):'obsidian' for x in range(w) for z in range(h) if x in(0,w-1) or z in(0,h-1)};return [(p,np.hstack([v[:,:3]-np.float32([w/2,.5,h/2]),v[:,3:]])) for p,v in blocks(B)]
def swirl(g,t):
    k=(id(g),'swirl')
    if k not in _tx: a=cv2.imread(str(MC/'block/nether_portal.png'),-1);n=a.shape[0]//16;_tx[k]=[g.tex(cv2.cvtColor(np.tile(cv2.resize(a[i*16:i*16+16],None,fx=8,fy=8,interpolation=cv2.INTER_NEAREST),(3,2,1)),cv2.COLOR_BGRA2RGBA)) for i in range(n)]
    L=_tx[k];return L[int(t*20)%len(L)]
