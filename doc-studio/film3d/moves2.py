"""more moves between two shots, each made with one real thing and each used once in a film (the list is in trans.PLAN).
f(A,B,u,seed,g,fg): A the last picture, B the next one, linear rgb; u 0..1"""
import sys;from pathlib import Path;sys.path.append(str(Path(__file__).parent.parent/'film'))
from moves import *
import moves as M1,thread as TH
_shad,_fig,_sheet=M1._shad,M1._fig,M1._sheet
MC=H.parent/'dream/assets/mc'
PRE.update(slide=.40,burn=.45,torch=.50,whip=.20,calendar=.35,blocks=.30,portal=.70,thread=.55,copier=.30,grid=.55,water=.62,tear=.22,slap=.30,strip=.35,stack=.40,loupe=.70,doors=.42,prism=.35,dig=.45,focus=.40,hotbar=.55,fold=.45)
POST.update(slide=.60,burn=.75,torch=1.15,whip=.30,calendar=.75,blocks=1.10,portal=.80,thread=1.25,copier=.90,grid=1.15,water=.85,tear=.80,slap=.95,strip=1.05,stack=.80,loupe=.70,doors=.75,prism=.85,dig=.85,focus=.70,hotbar=1.05,fold=.80)
BLUR=dict(whip=9,strip=9,thread=7,slide=6,dig=8,grid=6,hotbar=5,calendar=4,stack=4,slap=4,doors=5,prism=4,tear=4,loupe=4,blocks=2,fold=4,copier=2)
G=lambda u,a,b:ss(clamp((u-a)/(b-a)))
@functools.lru_cache(None)
def tex(n,k=16): a=cv2.imread(str(MC/f'{n}.png'),-1);a=cv2.cvtColor(a,cv2.COLOR_GRAY2BGR) if a.ndim==2 else a;a=a[:a.shape[1]];a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST).astype(np.float32)/255;al=a[...,3] if a.shape[2]==4 else np.ones(a.shape[:2],np.float32);return np.dstack([lin(a[...,2::-1])*al[...,None],al]).astype(np.float32)
@functools.lru_cache(None)
def pic(k,w=640): a=rd(H/f'assets/web/{k:03d}.jpg');h_=int(a.shape[1]*9/16);y=max(0,(a.shape[0]-h_)//2);return cv2.resize(a[y:y+h_],(w,w*9//16),interpolation=cv2.INTER_AREA)
soft_=lambda u,a=.30:ss(clamp(u/a))*ss(clamp((1-u)/a))
def shade(d,m,k): d*=1-k*m[...,None];return d
def slide(A,B,u,seed,g,fg):
    """a slide projector: this one goes out to the side, the lamp shows the edge of the frame, the next one drops in and settles"""
    Hh,W=A.shape[:2];d=np.zeros_like(A)+np.float32([.010,.008,.006]);o=E(clamp(u/.46),2.4,1.6);i=clamp((u-.44)/.56);e=1-math.exp(-7*i)*math.cos(11*i) if i>0 else 0;z=1-.06*G(u,0,.25)*(1-G(u,.72,1))
    def im(f,x,r): a=rgba(f).copy();s=int(W*.022);a=cv2.copyMakeBorder(a,s,s,s,s,cv2.BORDER_CONSTANT,value=(.012,.011,.010,1));put(d,a,.5+x,.5,z*(Hh+2*s)/Hh,r)
    if u<.5: im(A,-1.14*o,-1.2*o)
    if i>0: im(B,1.14*(1-e),1.0*(1-e))
    return d*(1-.25*math.sin(math.pi*u)**2)
def _edge(m,w): return np.clip(m/w,0,1)
def burn(A,B,u,seed,g,fg):
    """the film catches fire in the projector"""
    Hh,W=A.shape[:2];y,x=M1._yx(W,Hh);n=noise(Hh,W,91,3,6,.55);r=np.hypot((x/W-.42)*1.5,y/Hh-.55);f=r*.75+(n-.5)*.62;lo,hi=float(f.min()),float(f.max());q=lerp(lo-.15,hi+.10,E(u,1.5,1.2));k=q-f;m=np.clip(k/.018,0,1)[...,None];ch=np.exp(-np.clip(-k,0,9)/.055)[...,None]*(k<0)[...,None];gl=np.exp(-((k-.004)/.020)**2)[...,None];a=zoom(A,1+.03*u)*(1-ch*.96)
    o=a*(1-m)+B*m;gw=cv2.GaussianBlur(gl,(0,0),W/90)[...,None];return o*(1-gl)+gl*np.float32([5.,1.5,.22])+gw*np.float32([1.6,.42,.05])
def torch(A,B,u,seed,g,fg):
    """the light goes; somebody looks round with a torch, and finds it"""
    Hh,W=A.shape[:2];y,x=M1._yx(W,Hh);a=A*(1-G(u,.02,.26))**1.5
    if u<.24: return a
    v=clamp((u-.24)/.76);X=[(-.15,.75),(.22,.34),(.74,.60),(.50,.50)];s=v*3/.80;k=min(int(s),2);f=E(clamp(s-k),2,2);px,py=[lerp(X[k][j],X[k+1][j],f) for j in(0,1)];R=lerp(.15,.17,v)+1.5*E(clamp((v-.72)/.28),2.4,1.6)
    r=np.hypot((x/W-px)*16/9,(y/Hh-py)*1.04)/R;l=np.clip(1.25-r,0,1);l=l*l*(3-2*l);l=l*(1+.25*np.exp(-(r*2.2)**2))+.012;l=lerp(l,1.,E(clamp((v-.80)/.20),2,2));return a+B*(l[...,None] if np.ndim(l) else l)*lerp(np.float32([1.06,1.,.86]),np.float32([1,1,1]),G(v,.8,1))
def whip(A,B,u,seed,g,fg):
    """the camera is thrown round"""
    Hh,W=A.shape[:2];e=E(u,2.6,2.6);x=1.7*e;v=math.sin(math.pi*clamp(u))**2;k=max(1,int(W*.20*v)|1);d=zoom(A,1,-x,0) if x<.85 else zoom(B,1,1.7-x,0);d=zoom(d,1.04);return cv2.blur(d,(k,1),borderType=cv2.BORDER_REPLICATE)
def _bend(C,d,im,c,w,h,a,n=22,curl=1.,top=False,g=1.,back=(.62,.58,.50)):
    """a sheet turned by a round its left (or upper) edge; the free end comes later"""
    im=im if im.shape[2]==4 else rgba(im);H0,W0=im.shape[:2];P=np.array([0.,0.]);L=[];step=(h if top else w)/n
    for i in range(n+1): L.append(P.copy());t=clamp(a-curl*(i/n)*math.sin(math.pi*clamp(a/math.pi))) if False else max(0,a-curl*math.sin(clamp(a/math.pi)*math.pi)*(i/n));P=P+step*np.array([math.cos(t),math.sin(t)])
    Q=[]
    for i in range(n):
        p,q=L[i],L[i+1];t=math.atan2(q[1]-p[1],q[0]-p[0])
        if top: R=[(c[0],c[1]-p[0],p[1]),(c[0]+w,c[1]-p[0],p[1]),(c[0]+w,c[1]-q[0],q[1]),(c[0],c[1]-q[0],q[1])];s=im[int(i*H0/n):max(int(i*H0/n)+2,int((i+1)*H0/n)+1)]
        else: R=[(c[0]+p[0],c[1],p[1]),(c[0]+q[0],c[1],q[1]),(c[0]+q[0],c[1]-h,q[1]),(c[0]+p[0],c[1]-h,p[1])];s=im[:,int(i*W0/n):max(int(i*W0/n)+2,int((i+1)*W0/n)+1)]
        Q.append((p[1]+q[1],t,R,s))
    for z,t,R,s in sorted(Q,key=lambda q:q[0]):
        R=np.array(R)
        if t>math.pi/2: s=np.zeros_like(s)+np.float32([*back,1.])
        C.quad(d,s,R,g*(.62+.38*abs(math.cos(t))**.7))
def _down(W,Hh,h,x=0,y=0,ti=0.): return Cam(W,Hh,(x,y-ti*h*.55,h),(0,ti*.55,-1),(0,1,0))
def calendar(A,B,u,seed,g,fg):
    """a leaf of the calendar goes over the top"""
    Hh,W=A.shape[:2];m=math.sin(math.pi*clamp(u))**1.2;C=_down(W,Hh,D0+.55*m,0,.06*m);d=np.zeros((Hh,W,3),np.float32);C.quad(d,wood('plastered_wall_04') if (IA/'t/plastered_wall_04_Diffuse.jpg').exists() else wood('dark_paneled_wood'),flat((0,0),9,9),.7*g);_shad(C,d,(0,-.02),1.78,1.08,0,0.);C.quad(d,np.zeros((8,8,4),np.float32)+np.float32([.60,.57,.50,1]),flat((0,0),1.74,1.06,0,.002),g*1.4);C.quad(d,rgba(B),flat((0,0),1.6,.9,0,.004));t=math.pi*.97*E(clamp((u-.05)/.80),2.0,1.5);sh=np.zeros((20,20,4),np.float32);sh[...,3]=.42*math.sin(t);C.quad(d,sh,flat((0,0),1.6,.9,0,.005))
    if u<.93:
        a=np.zeros((318,522,4),np.float32)+np.float32([.60*g*1.4,.57*g*1.4,.50*g*1.4,1]);a[24:294,21:501]=cv2.resize(rgba(A),(480,270),interpolation=cv2.INTER_AREA)
        if t<.03: C.quad(d,rgba(A),flat((0,0),1.6,.9,0,.01))
        else: _bend(C,d,a,(-.87,.53),1.74,1.06,t,curl=1.1,top=True,g=1-.0*u)
    for i in range(13): x=-.78+i*.13;q=np.zeros((24,8,4),np.float32);cv2.ellipse(q,(4,12),(2,9),0,0,360,(.30*g,.30*g,.32*g,1.),2,cv2.LINE_AA);C.quad(d,q,flat((x,.545),.03,.10,0,.05),1.3)
    return d
def blocks(A,B,u,seed,g,fg):
    """the picture is a wall of blocks, and it is mined away"""
    Hh,W=A.shape[:2];n,m=16,9;s=W/n;d=zoom(B,1.05-.05*E(u,1.3,2.2)).copy();r=np.random.default_rng(8);bw=[];T=1.4
    for j in range(m):
        for i in range(n): D_=math.hypot((i-9.5)/16*1.7,(j-4.2)/9);bw.append((.10+.42*D_+r.uniform(0,.10),i,j,r.uniform(-1,1),r.uniform(-1,1)))
    mk=np.zeros((Hh,W),np.float32)
    for t0,i,j,_,_ in bw:
        if u<t0: mk[int(j*s):int((j+1)*s)+1,int(i*s):int((i+1)*s)+1]=1
    sh=cv2.GaussianBlur(cv2.warpAffine(mk,np.float32([[1,0,s*.12],[0,1,s*.16]]),(W,Hh)),(0,0),s*.12);d*=1-.55*sh[...,None];a=zoom(A,1+.02*u);d=np.where(mk[...,None]>0,a,d)
    e=(mk>0)&(cv2.erode(mk,np.ones((3,3)),iterations=max(1,W//640))==0);d[e]*=.45
    for t0,i,j,vx,ro in bw:
        t=(u-t0)*T
        if t<0 or t>.75: continue
        b=a[int(j*s):int((j+1)*s),int(i*s):int((i+1)*s)];q=rgba(b)*np.float32([.9,.9,.9,1]);x=(i+.5)/n+vx*.10*t;y=(j+.5)/m-.10*t+1.9*t*t;k=(1-.10*t)/m
        put_small(d,q,x*W,y*Hh,s*(1-.45*G(t,.0,.6)),ro*200*t)
    return d
def put_small(d,im,cx,cy,w,rot):
    Hh,W=d.shape[:2];R=int(w*.75)+2;x0,y0=int(cx)-R,int(cy)-R
    if x0+2*R<=0 or y0+2*R<=0 or x0>=W or y0>=Hh: return
    k=w/im.shape[1];M=cv2.getRotationMatrix2D((im.shape[1]/2,im.shape[0]/2),rot,k);M[0,2]+=cx-x0-im.shape[1]/2;M[1,2]+=cy-y0-im.shape[0]/2;o=cv2.warpAffine(im,M,(2*R,2*R),flags=cv2.INTER_AREA);X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+2*R),min(Hh,y0+2*R);over(d[Y0:Y1,X0:X1],o[Y0-y0:Y1-y0,X0-x0:X1-x0])
@functools.lru_cache(None)
def _portal(W,Hh):
    a=cv2.imread(str(MC/'block/nether_portal.png'),-1)
    if a is None: a=(noise(64,64,3,4,4)[...,None]*np.float32([200,40,110])).astype(np.uint8)
    a=a[:a.shape[1],:,:3];t=np.tile(a,(3,5,1));t=cv2.resize(t,(W,int(W*3/5)),interpolation=cv2.INTER_NEAREST)[:Hh];y,x=M1._yx(W,Hh);return cv2.GaussianBlur(lin(t[...,::-1].astype(np.float32)/255),(0,0),W/900)*(1.9-1.5*np.clip(np.hypot(x/W-.5,(y/Hh-.5)*.8)*1.6,0,1))[...,None]
def portal(A,B,u,seed,g,fg):
    """through a Nether portal: the world swims, goes purple, and is another one"""
    Hh,W=A.shape[:2];y,x=M1._yx(W,Hh);k=math.sin(math.pi*clamp(u))**1.4;p=W*.045*k;f=A if u<.5 else B;f=zoom(f,1+.35*k);X=x+p*np.sin(y/Hh*9+u*13)+p*.6*np.sin(x/W*7+u*9);Y=y+p*np.sin(x/W*8+u*11);o=cv2.remap(f,X.astype(np.float32),Y.astype(np.float32),1,borderMode=cv2.BORDER_REFLECT_101);q=cv2.remap(_portal(W,Hh),(x+p*1.6*np.sin(y/Hh*6+u*10)).astype(np.float32),(y+W*.25*u).astype(np.float32)%Hh,1,borderMode=cv2.BORDER_WRAP);w=np.clip(1.5*k**2.0-.12+.35*(noise(Hh,W,31)-.5)*k,0,1)[...,None];return o*(1-w)+(q*.55+np.float32([.055,.010,.14]))*w
@functools.lru_cache(None)
def cork():
    r=np.random.default_rng(4);a=noise(700,1000,6,60,3,.7);b=noise(700,1000,7,14,5,.6);k=np.clip((a*.6+b*.5-.32)*1.5,0,1)[...,None];c=np.float32([.050,.024,.011])*(1-k)+np.float32([.42,.245,.125])*k;s=(noise(700,1000,8,120,2)>.80)[...,None];c=c*np.where(s,.35,1);return rgba(c.astype(np.float32))
def _pin(C,d,p,g,s=.030):
    q,_=C.pj([p,(p[0]+s,p[1],p[2])]);r=float(np.hypot(*(q[1]-q[0])));c=q[0]
    if not(-50<c[0]<d.shape[1]+50 and -50<c[1]<d.shape[0]+50): return
    k=8;o=np.zeros((*d.shape[:2],1),np.float32);X0,Y0,X1,Y1=[int(v) for v in(max(0,c[0]-r*4),max(0,c[1]-r*4),min(d.shape[1],c[0]+r*4),min(d.shape[0],c[1]+r*4))]
    if X1<=X0 or Y1<=Y0: return
    y,x=np.mgrid[Y0:Y1,X0:X1].astype(np.float32);D=np.hypot(x-c[0]-r*.6,y-c[1]-r*.8);R=d[Y0:Y1,X0:X1];R*=(1-.5*np.clip(1.5-D/r,0,1))[...,None];D=np.hypot(x-c[0],y-c[1]);m=np.clip(r-D+.5,0,1)[...,None];l=np.clip(1.1-np.hypot(x-c[0]+r*.35,y-c[1]+r*.4)/r*.8,.15,1)[...,None];R[:]=R*(1-m)+np.float32([.85,.035,.025])*l*g*1.4*m
def thread(A,B,u,seed,g,fg):
    """the board: a red thread runs from this picture to the next one; it is pulled tight, bounces, and the camera follows it"""
    Hh,W=A.shape[:2];e=E(clamp((u-.10)/.80),2.1,2.1);cb=np.array([2.35,-.55]);rb=-3.;m=math.sin(math.pi*clamp(u))**1.1;x=cb*e;C=Cam(W,Hh,(x[0],x[1]-.10*m,D0+1.15*m),(0,.05*m,-1),(-math.sin(math.radians(rb*e)),math.cos(math.radians(rb*e)),0));d=np.zeros((Hh,W,3),np.float32);t=u*1.8
    for i in(-1,0,1,2):
        for j in(-1,0,1): C.quad(d,cork() if (i+j)%2 else cork()[:,::-1],flat((i*2.0+.6,j*1.4),2.004,1.404),1.25*g)
    for n,c,w,ro in((page_('reb',seed),(1.05,1.02),.95,8),(page_('rep3',seed),(1.30,-1.15),.9,-7),(page_('crit',seed),(3.55,.45),.9,5),(page_('rep10',seed),(-1.35,.5),.9,-6)):
        a=M1.page(n);h_=w*a.shape[0]/a.shape[1];_shad(C,d,c,w,h_,ro,0.);C.quad(d,a,flat(c,w,h_,ro,.004),.75*g)
    sw=TH.swing([(t-.42,1.)],2.2)
    def hang(f,c,r): p=np.array([c[0],c[1]+.45]);a=math.radians(r);q=p-np.array([-math.sin(a),math.cos(a)])*.45;_shad(C,d,q,BW,BH,r,0.);C.quad(d,print_(f),flat(q,BW,BH,r,.01));return p
    pa=hang(A,(0,0),-sw*.4*ss(clamp((1-u)*4)) if u>.05 else 0);pb=hang(B,cb+np.array([-math.sin(math.radians(rb))*0,0]),rb+sw*(1-ss(clamp((u-.80)/.2))))
    q=TH.shape((pa[0],-pa[1]),(pb[0],-pb[1]),[(t-.34,1.),(t-.95,.55)],.17,.03,46);P3=np.array([(a,-b,.045) for a,b in q]);S3=P3+np.array([.03,-.05,-.04])
    for P_,col,w_,al in((S3,(0,0,0),.012,.45),(P3,(.62*g*1.5,.022*g,.016*g),.0085,1.)):
        p,_=C.pj(P_);l=np.zeros((Hh,W),np.float32);k=max(1.2,w_*C.F/abs(C.e[2]-.04));cv2.polylines(l,[np.int32(p*16)],False,1.,max(1,round(k)),cv2.LINE_AA,4);l=cv2.GaussianBlur(l,(0,0),max(.5,k*.8)) if al<1 else l;d[:]=d*(1-l[...,None]*al)+np.float32(col)*l[...,None]*al
    for p in(pa,pb): _pin(C,d,(p[0],p[1],.05),g)
    if u<.02: return A*(1-u/.02)+d*(u/.02)
    if u>.98: k=(u-.98)/.02;return d*(1-k)+B*k
    lamp(d,W,Hh,m*.6);return d
def page_(n,seed): return n
def copier(A,B,u,seed,g,fg):
    """a scanner's lamp goes over the picture and leaves the next one"""
    Hh,W=A.shape[:2];y,x=M1._yx(W,Hh);e=-.12+1.24*E(clamp((u-.04)/.92),1.5,1.5);k=x/W-e;m=np.clip(-k*W/4+.5,0,1)[...,None];d=zoom(A,1.0)*(1-m)+B*m;b=np.exp(-(k/.0065)**2)[...,None]*2.6;gl=np.exp(-np.abs(k)/.055)[...,None];return d*(1+1.1*gl)*(1-.35*np.clip(k*6,0,1)[...,None]*math.sin(math.pi*u))+b*np.float32([.80,1.,.92])+gl*np.float32([.030,.055,.045])
WALL=(53,27,40,44,16,59,66,68,78,97,104,131,138,196,204,212,217,227,240,0,9,45,73,94)
def grid(A,B,u,seed,g,fg):
    """out to a wall of screens, across, and into another one"""
    Hh,W=A.shape[:2];e=E(clamp((u-.12)/.76),2.2,2.2);m=soft_(u,.40);cb=np.array([2*1.72,-1.02]);x=cb*e;C=Cam(W,Hh,(x[0]-.25*m,x[1],D0+2.3*m),(.10*m,0,-1),(0,1,0));d=np.zeros((Hh,W,3),np.float32)+np.float32([.006,.006,.007]);k=0
    for j in range(-3,3):
        for i in range(-2,5):
            c=(i*1.72,j*1.02);me=(i,j)==(0,0);mb=(i,j)==(2,-1);im=rgba(A) if me else rgba(B) if mb else pic(WALL[(i*5+j*3)%len(WALL)]);C.quad(d,np.zeros((4,4,4),np.float32)+np.float32([.020,.020,.022,1]),flat(c,1.67,.97),g*1.5);C.quad(d,im,flat(c,1.6,.9,0,.002),1. if me or mb else .55*g*1.6*(.35+.65*m))
    return d
def water(A,B,u,seed,g,fg):
    """the water comes up over the lens; the next shot is what it leaves"""
    Hh,W=A.shape[:2];y,x=M1._yx(W,Hh);v=lerp(1.18,-.30,E(clamp(u/.56),1.7,1.5)) if u<.56 else -.4;s=v+.030*np.sin(x/W*8+u*15)+.016*np.sin(x/W*19-u*22)+.10*(x/W-.5)*math.sin(u*5);k=y/Hh-s;m=np.clip(k*Hh/2.5,0,1)[...,None];q=1-G(u,.56,1.);dep=np.clip(k,0,1);w=W*.012*q
    X,Y=(x+w*np.sin(y/Hh*14+u*20)+w*.7*np.sin(x/W*11+u*16)).astype(np.float32),(y+w*np.sin(x/W*13+u*18)).astype(np.float32);sw=G(u,.40,.70);f=A*(1-sw)+B*sw if 0<sw<1 else B if sw>=1 else A;o=cv2.remap(f,X,Y,1,borderMode=cv2.BORDER_REFLECT_101);tint=np.float32([.06,.26,.42]);kk=(q*(.45+.40*dep*(u<.56)))[...,None] if u<.56 else np.full((Hh,W,1),q*.62,np.float32);wt=o*(1-kk*(1-tint*1.4))+np.float32([.004,.030,.060])*kk*2;d=A*(1-m)+wt*m;l=np.exp(-(np.maximum(k,-k*3)/.016)**2)[...,None];return d*(1-.45*l)+l*.16*np.float32([.8,1.,1.05])
@functools.lru_cache(None)
def _rip(W,Hh):
    r=np.random.default_rng(12);n=Hh;v=np.zeros(n)
    for k,a in((3,.050),(9,.020),(30,.0075),(110,.0030),(300,.0014)): v+=a*np.interp(np.linspace(0,k,n),np.arange(k+1),r.uniform(-1,1,k+1))
    return ((.5+.10*(.5-np.arange(n)/n)+v)*W).astype(np.float32),((.010+.007*np.interp(np.linspace(0,60,n),np.arange(61),r.uniform(-1,1,61))+.003*r.uniform(-1,1,n))*W).astype(np.float32)
def tear(A,B,u,seed,g,fg):
    """the picture is torn from top to bottom and both halves are taken away"""
    Hh,W=A.shape[:2];y,x=M1._yx(W,Hh);c,wd=_rip(W,Hh);rp=clamp(u/.30);d=zoom(B,1.06-.06*E(u,1.4,2.2)).copy();o=E(clamp((u-.10)/.86),1.9,1.5);a=zoom(A,1.0)
    for sd in(-1,1):
        z=(x-c[:,None])*sd;al=np.clip(z+.5,0,1) if sd>0 else np.clip(z+wd[:,None]+.5,0,1);pw=np.clip(1-(z/1.2),0,1) if sd<0 else np.zeros_like(z);f=a*(1-pw[...,None])+np.float32([.80,.77,.70])*min(1.2,g*1.5)*pw[...,None];open_=np.clip((rp*1.25-y/Hh)*6,0,1) if rp<1 else np.ones_like(y);im=np.dstack([f*al[...,None],al]).astype(np.float32);an=math.radians(sd*(1.2*rp+13*o));dx=sd*(.004*rp+.66*o)*W;p=(W*(.5+.25*sd),Hh*1.25);M=cv2.getRotationMatrix2D(p,-math.degrees(an),1);M[0,2]+=dx;s=cv2.warpAffine(im[...,3],M,(W,Hh));s=cv2.GaussianBlur(cv2.warpAffine(s,np.float32([[1,0,W*.006],[0,1,W*.010]]),(W,Hh)),(0,0),W*.010);d*=1-.55*min(1,rp*2)*s[...,None]*(1 if rp>0 else 0);over(d,cv2.warpAffine(im,M,(W,Hh),flags=cv2.INTER_LINEAR))
    return d
def slap(A,B,u,seed,g,fg):
    """an instant photo is put down on the picture; it develops while the camera goes in"""
    Hh,W=A.shape[:2];y=clamp((u-.03)/.22);f=1-E(y,1.6,1.0);k=math.exp(-9*max(0,u-.25))*math.sin(60*max(0,u-.25))*.012;z=E(clamp((u-.40)/.58),2.2,2.2);dv=G(u,.26,.72);a=bl(zoom(A,1.03),W/960*5*G(u,.05,.35))*(1-.40*G(u,.05,.35));d=zoom(a,1+.35*z+k)
    if u<.03: return A*(1-u/.03)+d*(u/.03)
    fr=np.zeros((int(700*1.0),940,4),np.float32)+np.float32([.78*g*1.15,.76*g*1.15,.70*g*1.15,1]);pw,ph=864,486;b=cv2.resize(B,(pw,ph),interpolation=cv2.INTER_AREA);gr=b.mean(2,keepdims=True);b2=(gr*.35+.05)*np.float32([1.1,.85,.70]);b=(b2*(1-dv)+b*dv)*(.25+.75*dv);fr[38:38+ph,38:38+pw,:3]=b
    if z>.995: return B
    s0=.62;s1=1/(ph/700);h_=lerp(s0,s1*1.0,z)*(1+.55*f);off=((38+ph/2)/700-.5);r=-5*(1-z)+18*f;ca=math.radians(r);cx=.5+(0 if z>=1 else .02*(1-z));cy=.5+.02*(1-z)-off*h_*0-off*h_*z;sh=cv2.copyMakeBorder(np.dstack([np.zeros((700,940,3),np.float32),np.full((700,940),.65,np.float32)]),80,80,80,80,cv2.BORDER_CONSTANT);sh[...,3]=cv2.GaussianBlur(sh[...,3],(0,0),22+40*f);put(d,sh,cx+.012+.05*f,cy+.03+.10*f,h_*860/700,r);put(d,fr,cx,cy-1.0*f*.55,h_,r)
    if z>.90: q=ss((z-.90)/.095);d=d*(1-q)+B*q
    return d
def strip(A,B,u,seed,g,fg):
    """out to a strip of film, a few frames run through, and it stops on the next one"""
    Hh,W=A.shape[:2];m=soft_(u);e=E(clamp((u-.10)/.78),2.4,2.0);z=1-.40*m;n=6;y=e*n;d=np.zeros((Hh,W,3),np.float32)+np.float32([.012,.009,.007]);fw,fh=z*W,z*Hh;gap=.05*fh;x0=(W-fw)/2;bw=.13*fw;cv2.rectangle(d,(int(x0-bw),0),(int(x0+fw+bw),Hh),(.022*g*2,.013*g*2,.008*g*2),-1);P=fh+gap;oy=(Hh-fh)/2+y*P
    for i in range(-1,n+2):
        Y=oy-i*P
        if Y>Hh or Y+fh<0: continue
        im=A if i==0 else B if i==n else pic(WALL[(i+7)%len(WALL)])[...,:3]*.8;M=np.float32([[fw/im.shape[1],0,x0],[0,fh/im.shape[0],Y]]);o=cv2.warpAffine(im,M,(W,Hh),flags=cv2.INTER_AREA if fw<im.shape[1] else cv2.INTER_LINEAR);a_,b_=int(max(0,round(Y))),int(min(Hh,round(Y+fh)));c_,e_=int(max(0,round(x0))),int(min(W,round(x0+fw)));d[a_:b_,c_:e_]=o[a_:b_,c_:e_]
    hp=P/6;hs=(bw*.36,hp*.55)
    for k in range(-1,int(Hh/hp)+2):
        yy=(oy%hp)+k*hp-hp*.2
        for xx in(x0-bw*.68,x0+fw+bw*.32): cv2.rectangle(d,(int(xx),int(yy)),(int(xx+hs[0]),int(yy+hs[1])),(.42*g,.40*g,.36*g),-1)
    return d
def stack(A,B,u,seed,g,fg):
    """the top print of the pile is taken off"""
    Hh,W=A.shape[:2];m=math.sin(math.pi*clamp(u))**1.2;C=_down(W,Hh,D0+.95*m,.10*m,-.05*m,.35*m);d=np.zeros((Hh,W,3),np.float32);C.quad(d,wood('wood_table_worn'),flat((0,0),10,10),.9*g);r=np.random.default_rng(5)
    for i,k in enumerate((53,227,212,97)): ro=r.uniform(-9,9)*(1 if m>0 else 1);c=(r.uniform(-.10,.10),r.uniform(-.07,.07));_shad(C,d,c,BW,BH,ro,.0,.35);C.quad(d,print_(pic(k)[...,:3]*.7*g*1.5),flat(c,BW,BH,ro,.002+i*.002))
    _shad(C,d,(0,0),BW,BH,0,0.);C.quad(d,print_(B),flat((0,0),BW,BH,0,.014));e=E(clamp((u-.10)/.70),2.2,1.6);z=.02+.35*math.sin(math.pi*clamp(e))
    if e<.999: c=(-2.5*e,.30*math.sin(math.pi*e*.6));ro=14*e;_shad(C,d,c,BW,BH,ro,z,.5);C.quad(d,print_(A),flat(c,BW,BH,ro,z))
    lamp(d,W,Hh,m*.6);return d
def loupe(A,B,u,seed,g,fg):
    """a magnifying glass comes over the picture; there is something else in it"""
    Hh,W=A.shape[:2];y,x=M1._yx(W,Hh);e=E(clamp(u/.55),1.6,1.9);z=E(clamp((u-.50)/.50),2.4,1.6);cx,cy=lerp(1.25,.5,e)*W,lerp(1.25,.5,e)*Hh;R=(.20+.95*z)*W;D=np.hypot(x-cx,y-cy)/R;d=zoom(A,1+.05*u)*(1-.12*e);s=np.clip(1.35-np.hypot(x-cx-R*.10,y-cy-R*.14)/R,0,.35)/.35;d*=1-.42*s[...,None]*(1-z)
    k=lerp(.36,1.0,z)**-1;r=np.clip(D,0,1);kk=lerp(1.0,1.0,z)*(1+.35*(1-z)*(r**4));sc=max(1.,min(1.55,.40*W/R));X=(W/2+(x-cx)*kk*sc).astype(np.float32);Y=(Hh/2+(y-cy)*kk*sc).astype(np.float32);i=cv2.remap(B,X,Y,1,borderMode=cv2.BORDER_REFLECT_101);m=np.clip((1-D)*R/1.5,0,1)[...,None];d=d*(1-m)+i*m*(1-.25*(1-z)*(r**6))[...,None]
    w=.085;t=(D-1)/w;ring=np.clip((1-np.abs(t-.5)*2)*R*w/3+.5,0,1)[...,None]*(D>1-.01)[...,None];an=np.arctan2(y-cy,x-cx);sh=(.045+.32*np.clip(np.cos(an+2.2),0,1)**6+.10*np.clip(np.cos(an-1.0),0,1)**8)*(1-.55*np.abs(t-.5)*2).clip(0,1);d=d*(1-ring)+ring*(sh[...,None]*np.float32([1.05,.95,.80])*g*2)
    a=math.radians(45);px,py=(x-cx)*math.cos(a)+(y-cy)*math.sin(a),-(x-cx)*math.sin(a)+(y-cy)*math.cos(a);h=np.clip((R*.055*(1+.25*(px>R*1.32))-np.abs(py))/1.5+.5,0,1)*(px>R*1.07)*(px<R*2.3);sh=(.03+.10*np.clip(1-np.abs(py+R*.02)/(R*.05),0,1));return d*(1-h[...,None])+h[...,None]*sh[...,None]*np.float32([.9,.42,.18])*g*2.2
def doors(A,B,u,seed,g,fg):
    """two oak doors close, and open somewhere else"""
    Hh,W=A.shape[:2];a=E(clamp(u/.40),1.8,1.3) if u<.42 else 1-E(clamp((u-.46)/.54),1.7,1.8);f=A if u<.44 else B;d=(zoom(f,1+.06*a)*(1-.35*a)).copy();dr=np.vstack([tex('block/oak_door_top',20),tex('block/oak_door_bottom',20)]);hh=1.0;w=.56;F=1.05
    for sd in(-1,1):
        im=dr if sd<0 else dr[:,::-1];th=math.radians(96*(1-a));hx=-sd*0+sd*.56;P=[]
        for px,py in((0,-1),(1,-1),(1,1),(0,1)): X=hx-sd*px*w*math.cos(th);Z=1.0-px*w*math.sin(th)*.9;P.append((W*.5+X/Z*W*.98,Hh*.5+py*.56/Z*Hh))
        P=np.float32(P) if sd<0 else np.float32([P[1],P[0],P[3],P[2]]);im2=im if sd<0 else im
        if abs(P[1][0]-P[0][0])<2: continue
        M=cv2.getPerspectiveTransform(np.float32([[0,0],[im2.shape[1],0],[im2.shape[1],im2.shape[0]],[0,im2.shape[0]]]),P);o=cv2.warpPerspective(im2,M,(W,Hh),flags=cv2.INTER_LINEAR);gl=o[...,3:]<.5;o[...,:3]*=(.30+.70*a)*g*1.7;over(d,o)
    return d
def prism(A,B,u,seed,g,fg):
    """a turning advertising board: tall slats, one after another"""
    Hh,W=A.shape[:2];n=12;s=W/n;d=np.zeros((Hh,W,3),np.float32)+np.float32([.008,.008,.009])
    for i in range(n):
        v=E(clamp((u-.05-.028*i)/.58),1.9,1.9);t=v*math.pi/2;x0=i*s
        for f,a0 in((A,0.),(B,-math.pi/2)):
            a=t+a0;l,r=(-.5,.5);pts=[(math.cos(a)*q-(-.5)*math.sin(a)*0+math.sin(a)*.5,math.cos(a)*.5-math.sin(a)*q) for q in(l,r)]
            zz=[.5-p[1] for p in pts];sc=[1/(1+.16*q_) for q_ in zz];X=[x0+s/2+p[0]*s*k for p,k in zip(pts,sc)]
            if X[1]-X[0]<1: continue
            src=f[:,int(round(x0)):int(round(x0+s))];h0,h1=[Hh/2*k*(1.0) for k in sc];P=np.float32([[X[0],Hh/2-h0],[X[1],Hh/2-h1],[X[1],Hh/2+h1],[X[0],Hh/2+h0]]);xa,xb=int(max(0,X[0]-1)),int(min(W,X[1]+2));
            if xb<=xa: continue
            M=cv2.getPerspectiveTransform(np.float32([[0,0],[src.shape[1],0],[src.shape[1],Hh],[0,Hh]]),P-np.float32([xa,0]));o=cv2.warpPerspective(rgba(src),M,(xb-xa,Hh),flags=cv2.INTER_LINEAR);o[...,:3]*=.35+.65*max(0,math.cos(a))**.8;over(d[:,xa:xb],o)
    return d if .0<u<1. else (A if u<=0 else B)
@functools.lru_cache(None)
def _strata(W):
    n=16;s=W//n+1;r=np.random.default_rng(3);L=[]
    for j,k in enumerate(['grass_block_side']+['dirt']*3+['stone']*6+['deepslate' if (MC/'block/deepslate.png').exists() else 'stone']*4+['bedrock']):
        row=[]
        for i in range(n):
            q=k
            if k=='stone': q=r.choice(['stone','stone','stone','stone','stone','gravel','coal_ore','iron_ore'])
            if j in(9,13) and i in(4,11): q='diamond_ore'
            row.append(cv2.resize(tex('block/'+q,16)[...,:3]*(.62 if j else .8)*(1-.028*j)*np.float32([1,1,1]),(s,s),interpolation=cv2.INTER_NEAREST))
        L.append(np.hstack(row)[:,:W])
    a=np.vstack(L);return a
def dig(A,B,u,seed,g,fg):
    """straight down: grass, dirt, stone, and out into the next place"""
    Hh,W=A.shape[:2];a=_strata(W)*g*1.9;n=a.shape[0];T=Hh+n+Hh;y=(T-Hh)*E(u,2.2,2.2);d=np.zeros((Hh,W,3),np.float32)
    for im,y0 in((A,0),(a,Hh),(B,Hh+n)):
        s,e=int(max(0,y-y0)),int(min(im.shape[0],y+Hh-y0))
        if e>s: o=int(max(0,y0-y));d[o:o+e-s]=im[s:e][:Hh-o]
    return d
def focus(A,B,u,seed,g,fg):
    """out of focus, and into focus on something else"""
    W=A.shape[1];k=1-abs(2*clamp(u)-1);k=k*k*(3-2*k);s=W/960*17*k;m=G(u,.34,.66);f=lambda i,z:disc(zoom(i,z),s);return f(A,1+.05*u)*(1-m)+f(B,1.05-.05*u)*m if 0<m<1 else f(A,1+.05*u) if m<=0 else f(B,1.05-.05*u)
def disc(f,s):
    if s<.6: return f
    k=2 if s>6 else 1;Hh,W=f.shape[:2];q=cv2.resize(f,(W//k,Hh//k),interpolation=cv2.INTER_AREA) if k>1 else f;r=max(1,int(round(s*1.6/k)));y,x=np.mgrid[-r:r+1,-r:r+1];K=np.clip(r+.5-np.hypot(x,y),0,1).astype(np.float32);q=cv2.filter2D(np.minimum(q,2.5)**1.5,-1,K/K.sum(),borderType=cv2.BORDER_REFLECT_101)**(1/1.5);return cv2.resize(q,(W,Hh),interpolation=cv2.INTER_LINEAR) if k>1 else q
def hotbar(A,B,u,seed,g,fg):
    """the picture was one slot of the hotbar; the selector goes to another"""
    Hh,W=A.shape[:2];m=soft_(u,.34);IDX=(2,6);e=E(clamp((u-.14)/.70),2.1,2.1);sw=1.6+.22;cx=lambda i:(i-IDX[0])*sw;x=lerp(0,cx(IDX[1]),e);C=Cam(W,Hh,(x,0,D0+4.0*m),(0,0,-1),(0,1,0));d=np.zeros((Hh,W,3),np.float32);b=pic(125)[...,:3];d[:]=bl(cv2.resize(b,(W,Hh)),W/70)*.55*g*1.4;p=lambda c,w,h,col,z:C.quad(d,np.zeros((4,4,4),np.float32)+np.float32([*col,1.]),flat(c,w,h,0,z),1.);Lw=9*sw;mid=cx(4);p((mid,0),Lw+.12,1.18,(0,0,0),.001);p((mid,0),Lw+.06,1.12,(.26,.26,.26),.002)
    for i in range(9): p((cx(i),0),1.76,1.06,(.05,.05,.05),.003);im=rgba(A) if i==IDX[0] else rgba(B) if i==IDX[1] else pic(WALL[(i*3+2)%len(WALL)])*np.float32([.65,.65,.65,1]);C.quad(d,im,flat((cx(i),0),1.6,.9,0,.004))
    st=(IDX[1]-IDX[0]);k=clamp((u-.22)/.44)*st;si=IDX[0]+min(st,math.floor(k)+ss(clamp((k-math.floor(k))/.35)) if k>0 else 0);c=cx(si);t=.09
    if .04<u<.97:
        for (ox,oy,w,h) in((0,.59,2.0,t),(0,-.59,2.0,t),(-.955,0,t,1.27),(.955,0,t,1.27)): p((c+ox,oy),w+.03,h+.03,(0,0,0),.005);p((c+ox,oy),w,h,(.80,.80,.80),.006)
    return d
def fold(A,B,u,seed,g,fg):
    """a letter is folded shut; opened again, it says something else"""
    Hh,W=A.shape[:2];sh=u<.48;v=E(clamp(u/.46),1.8,1.4) if sh else 1-E(clamp((u-.50)/.50),1.6,1.9);f=A if sh else B;C=_down(W,Hh,D0+.55*ss(v),0,0);d=np.zeros((Hh,W,3),np.float32);C.quad(d,wood('wood_table_001') if (IA/'t/wood_table_001_Diffuse.jpg').exists() else wood('wood_table_worn'),flat((0,0),8,8),.75*g);h3=.3;t=v*math.pi*.985;im=rgba(f);n=im.shape[0]//3;w=1.6;pp=np.float32([.72*g*1.3,.69*g*1.3,.62*g*1.3,1])
    _shad(C,d,(0,0),w*1.02,h3*(1+2*(1-v))*1.05+.02,0,0.,.6*G(v,0,.15));C.quad(d,im[n:2*n],flat((0,0),w,h3,0,.003),1-.12*v)
    for sd,src,dl in((-1,im[2*n:],0.),(1,im[:n],.14)):
        a=math.pi*.99*clamp((v-dl)/(1-.14)) if v>dl else 0;y0=sd*h3/2;y1=y0+sd*h3*math.cos(a);z=h3*math.sin(a)+.004+(.004 if sd>0 else 0);P=[(-w/2,y1,z),(w/2,y1,z),(w/2,y0,.004),(-w/2,y0,.004)] if sd>0 else [(-w/2,y0,.004),(w/2,y0,.004),(w/2,y1,z),(-w/2,y1,z)]
        if a>math.pi/2: C.quad(d,np.zeros((6,6,4),np.float32)+pp,P,.70+.30*abs(math.cos(a)))
        else: C.quad(d,src,P,.45+.55*math.cos(a)**.7)
    if .0<v<.02: return f*(1-v/.02)+d*(v/.02)
    return f if v<=0 else d
FN.update({k:v for k,v in globals().items() if k in BLUR or k in('burn','torch','portal','water','focus')})
def draw(tr,A,B,t,c,seed,n,dt,fg=0):
    if tr in('table','desk','cuts','sheet','wall','ink'): return M1.draw(tr,A,B,t,c,seed,n,dt,fg)
    n=max(2,round(BLUR.get(tr,1)*(1 if n<8 else 1.6))) if tr in BLUR else 1;T=PRE[tr]+POST[tr];U=[(t+j/n*dt*.6-c+PRE[tr])/T for j in range(n)];w=ss(clamp(U[0]));g=lv(A)*(1-w)+lv(B)*w;return sum(FN[tr](A,B,clamp(u),seed,g,fg) for u in U)/n
if __name__=='__main__':                                                    # moves2.py OUT names… : seven moments of each, between two pictures
    import r3d
    A,B=pic(290,960)[...,:3],pic(229,960)[...,:3];R=[]
    for k in sys.argv[2:]:
        T=PRE[k]+POST[k];r=[]
        for u in(.06,.2,.34,.48,.62,.76,.92): f=draw(k,A,B,u*T-PRE[k],0.,1,4,1/24);f=np.where(f<=.0031308,f*12.92,1.055*np.maximum(f,1e-6)**(1/2.4)-.055);b=(np.clip(f,0,1)*255).astype(np.uint8)[...,::-1];r.append(cv2.resize(b,(366,206),interpolation=cv2.INTER_AREA))
        cv2.putText(r[0],k,(8,22),0,.7,(0,255,255),2);R.append(np.hstack(r))
    cv2.imwrite(sys.argv[1],np.vstack(R),[1,88])
