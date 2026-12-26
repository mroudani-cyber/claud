"""Moves between two shots, made with real things: prints on a table, cut-out figures, a sheet of paper, a wall, ink.
Every one takes the last picture A and the next one B (linear rgb, the size of the film) and is drawn by one small camera."""
import cv2,math,numpy as np,functools
from pathlib import Path
from kit import clamp,lerp,out,ss
H=Path(__file__).parent;IA=H.parent/'intro/assets'
PRE=dict(table=.62,desk=.62,cuts=.80,sheet=.46,wall=.40,ink=.10);POST=dict(table=1.10,desk=1.14,cuts=.90,sheet=.52,wall=.50,ink=1.05)
def E(u,a=2.2,b=2.7): u=clamp(u);return 0. if u<=0 else 1. if u>=1 else u**a/(u**a+(1-u)**b)
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(np.float32)
def rd(p,w=None):
    a=cv2.imread(str(p),-1)
    if w: a=cv2.resize(a,(w,int(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_AREA)
    a=a.astype(np.float32)/(65535. if a.dtype==np.uint16 else 255.);al=a[...,3] if a.shape[2]==4 else np.ones(a.shape[:2],np.float32);return np.dstack([lin(a[...,2::-1])*al[...,None],al]).astype(np.float32)
@functools.lru_cache(None)
def wood(n): a=rd(IA/f't/{n}_Diffuse.jpg',1024);a=np.vstack([np.hstack([a,a[:,::-1]]),np.hstack([a[::-1],a[::-1,::-1]])]);return a
@functools.lru_cache(None)
def page(k): a=rd(IA/f'art/{k}.jpg',900);return a
FIG=(['book','torch','Dream_6','jungle','mask'],['GeorgeNotFound_6','group','Sapnap_2','BadBoyHalo_6'],['furnace','carrot','Dream_2'])      # Dream, the hunters, things
def who(n,k): L=FIG[k%3];return L[(n+(k//3)*2)%len(L)]
@functools.lru_cache(None)
def fig(n):
    p=H/f'assets/cuts/{n}.png'
    if p.exists(): return rd(p,520 if n!='group' else 620)
    a=cv2.imread(str(IA/f'spr/{n}.png'),-1);y,x=np.where(a[...,3]>40);a=a[y.min():y.max()+1,x.min():x.max()+1].astype(np.float32)/255;f=560/a.shape[0];a[...,:3]*=a[...,3:];a=cv2.resize(a,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC);a=cv2.copyMakeBorder(a,16,16,16,16,cv2.BORDER_CONSTANT)
    m=np.clip(a[...,3:],0,1);o=np.clip(cv2.GaussianBlur((cv2.GaussianBlur(cv2.dilate(m[...,0],cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21))),(0,0),3)>.5).astype(np.float32),(0,0),1.)[...,None],m,1);c=np.clip(a[...,2::-1]/np.maximum(m,1e-3),0,1);return np.dstack([(lin(c)*m+np.float32([.88,.86,.80])*(1-m))*o,o]).astype(np.float32)
@functools.lru_cache(None)
def soft(n,b): a=fig(n);p=int(b*3);a=cv2.copyMakeBorder(a,p,p,p,p,cv2.BORDER_CONSTANT);return cv2.GaussianBlur(a,(0,0),b),p
def noise(h,w,seed,b=3,o=6,p=.52):
    r=np.random.default_rng(seed);z=np.zeros((h,w),np.float32);a=1
    for k in range(o): n=b*2**k;z+=a*cv2.resize(r.random((n+2,int(n*w/h)+2),np.float32),(w,h),interpolation=cv2.INTER_CUBIC);a*=p
    return (z-z.min())/(z.max()-z.min())
def over(d,s): d*=1-s[...,3:];d+=s[...,:3]
def expo(a): return a
class Cam:
    """eye, a direction, an up; focal length so that a print 1.6 wide at distance D0 fills the frame exactly"""
    def __init__(s,W,Hh,eye,fw,up): f=np.asarray(fw,float);f/=np.linalg.norm(f);r=np.cross(f,up);r/=np.linalg.norm(r);s.M=np.stack([r,-np.cross(r,f),f]);s.e=np.asarray(eye,float);s.F=W/1.6*D0;s.W,s.H=W,Hh
    def pj(s,P): q=(np.asarray(P,float)-s.e)@s.M.T;z=np.maximum(q[:,2],1e-3);return np.stack([s.W/2+s.F*q[:,0]/z,s.H/2+s.F*q[:,1]/z],1).astype(np.float32),q[:,2].min()
    def quad(s,d,im,P,gain=1.,soft_=0.,edge=0):
        """im on the four corners P (tl,tr,br,bl)"""
        P=np.asarray(P,float);zz=(P-s.e)@s.M[2]
        if zz.min()<.12:                                                       # part of it is behind the lens: keep the far part
            if min(zz[0],zz[1])<.2: return
            f=min(1.,min((zz[0]-.12)/max(1e-6,zz[0]-zz[3]),(zz[1]-.12)/max(1e-6,zz[1]-zz[2])));P=np.stack([P[0],P[1],P[1]+(P[2]-P[1])*f,P[0]+(P[3]-P[0])*f]);im=im[:max(2,int(im.shape[0]*f))]
        q,z=s.pj(P)
        x0,y0=q.min(0);x1,y1=q.max(0)
        if x1<0 or y1<0 or x0>s.W or y0>s.H: return
        h,w=im.shape[:2];k=max(1,min(w/max(1,x1-x0),h/max(1,y1-y0)))
        if k>1.25: im=cv2.resize(im,(int(w/k),int(h/k)),interpolation=cv2.INTER_AREA);h,w=im.shape[:2]
        M=cv2.getPerspectiveTransform(np.float32([[-.5,-.5],[w-.5,-.5],[w-.5,h-.5],[-.5,h-.5]]),q-.5);X0,Y0,X1,Y1=int(max(0,x0-2)),int(max(0,y0-2)),int(min(s.W,x1+3)),int(min(s.H,y1+3));M=np.float64([[1,0,-X0],[0,1,-Y0],[0,0,1]])@M
        o=cv2.warpPerspective(im,M,(X1-X0,Y1-Y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if edge else cv2.BORDER_CONSTANT);o=o*gain if gain!=1 else o
        if edge: d[Y0:Y1,X0:X1]=o[...,:3];return
        if gain!=1: o[...,3]/=gain
        over(d[Y0:Y1,X0:X1],o)
D0=2.0
def flat(c,w,h,rot=0,z=0.):
    a=math.radians(rot);u,v=np.array([math.cos(a),math.sin(a),0]),np.array([-math.sin(a),math.cos(a),0]);c=np.array([c[0],c[1],z]);return [c-u*w/2+v*h/2,c+u*w/2+v*h/2,c+u*w/2-v*h/2,c-u*w/2-v*h/2]
def up_(c,w,h): c=np.asarray(c,float);x,z=np.array([1.,0,0]),np.array([0,0,1.]);return [c-x*w/2+z*h/2,c+x*w/2+z*h/2,c+x*w/2-z*h/2,c-x*w/2-z*h/2]
@functools.lru_cache(None)
def shadow(): a=np.zeros((160,220,4),np.float32);a[30:-30,30:-30,3]=1;return cv2.GaussianBlur(a,(0,0),11)
def rgba(f): return np.dstack([f,np.ones(f.shape[:2],np.float32)])
def print_(f):
    """a photo with its paper border"""
    b=int(f.shape[1]*.028);return cv2.copyMakeBorder(rgba(f),b,b,b,b,cv2.BORDER_CONSTANT,value=(.70,.68,.62,1.))
BW=1.6*(1+.056);BH=.9+1.6*.056
def lamp(d,W,Hh,k):
    if k<=0: return
    y,x=_yx(W,Hh);v=1.12-.62*np.clip(np.hypot((x/W-.5)*1.05,y/Hh-.5)*1.5,0,1)**1.6;d*=(1+(v-1)*k)[...,None]
@functools.lru_cache(None)
def _yx(W,Hh): y,x=np.mgrid[0:Hh,0:W].astype(np.float32);return y,x
def lv(f):
    """the surroundings are lit to the level of the picture, so nothing flashes"""
    return float(np.clip(np.percentile(f[::8,::8].mean(2),70)*1.9,.34,.75))
def _shad(C,d,c,w,h,rot,z,a=.6): C.quad(d,shadow()*np.float32([1,1,1,a]),flat((c[0]+.03+z*.25,c[1]-.04-z*.3),w*1.42,h*1.62,rot,.002))
def _fig(C,d,n,c,s,rot,z,g):
    a=fig(n);w=s*a.shape[1]/a.shape[0] if a.shape[0]>a.shape[1] else s;h=w*a.shape[0]/a.shape[1];k=np.zeros((a.shape[0],a.shape[1],4),np.float32);sh=soft(n,9.)[0].copy();sh[...,:3]=0;sh[...,3]*=.55;q=1+54/a.shape[1];C.quad(d,sh,flat((c[0]+.03+z*.3,c[1]-.04-z*.35),w*q,h*(1+54/a.shape[0]),rot,.004));C.quad(d,a,flat(c,w,h,rot,z),g)
def table(A,B,u,seed,g,fg=0):
    """A is a print among cut-outs and papers; out, across, and into B"""
    Hh,W=A.shape[:2];sg=1 if seed%2 else -1;rB=-6*sg;cb=np.array([2.55*sg,-.30]);e=E(u,2.0,2.3);m=math.sin(math.pi*clamp(u))**1.3;x=cb*E(clamp((u-.10)/.80),2.,2.2);h=D0+1.75*m;rl=math.radians(rB*E(clamp((u-.3)/.7),1.8,2.));ti=.34*m
    C=Cam(W,Hh,(x[0],x[1]-ti*h*.55,h),(0,ti*.55,-1),(-math.sin(rl),math.cos(rl),0));d=np.zeros((Hh,W,3),np.float32);C.quad(d,wood('wood_table_worn'),flat((1.2*sg,0),11,11,0),.95*g,edge=0)
    r=seed%3;P=[(('rep1','crit','reb')[r],(1.28*sg,.55),1.25,11*sg),(('rep3','rep22','rep10')[r],(3.75*sg,.75),1.3,-14*sg),(('rep10','rep1','crit')[r],(-1.15*sg,-.65),1.3,8*sg),(('crit','rep3','rep1')[r],(1.5*sg,-1.35),1.3,-5*sg)]
    for n,c,w,ro in P:
        a=page(n);h_=w*a.shape[0]/a.shape[1];_shad(C,d,c,w,h_,ro,0.);C.quad(d,a,flat(c,w,h_,ro,.004),.80*g)
    _shad(C,d,(0,0),BW,BH,0,0.);C.quad(d,print_(A),flat((0,0),BW,BH,0,.01));_shad(C,d,cb,BW,BH,rB,0.);C.quad(d,print_(B),flat(cb,BW,BH,rB,.01))
    F=[who(fg,1),who(fg,0),who(fg,3+2*(fg%2))];lf=ss(clamp(u/.3))*ss(clamp((1-u)/.3))
    for n,c,s,ro,z in zip(F,((1.27*sg,-.42),(-.98*sg,.62),(3.62*sg,-.62)),(.98,.80,.86),(-7*sg,9*sg,6*sg),(.16,.10,.12)): _fig(C,d,n,c,s,ro,.02+z*lf,1.)
    lamp(d,W,Hh,ss(clamp(u/.25))*ss(clamp((1-u)/.25))*.8);return d
def desk(A,B,u,seed,g,fg=0):
    """down from the wall to the table, and into the picture that lies there"""
    Hh,W=A.shape[:2];z0=1.02;d=np.zeros((Hh,W,3),np.float32);e=E(u,2.0,2.2);th=math.pi/2*E(clamp((u-.04)/.82),2.0,2.0);cb=np.array([.0,-1.02]);m=math.sin(math.pi*clamp(u))
    ey=np.array([0,-D0-.55*m*1.0,z0])*(1-e)+np.array([cb[0],cb[1]-.35*m,D0+.35*m])*e;f=np.array([0,math.cos(th),-math.sin(th)]);C=Cam(W,Hh,ey,f,(0,math.sin(th),math.cos(th)))
    C.quad(d,wood('dark_paneled_wood'),up_((0,.02,2.),10,4.),1.1*g);C.quad(d,shadow()*np.float32([1,1,1,.5]),up_((.03,.012,z0-.05),BW*1.42,BH*1.62));C.quad(d,print_(A),up_((0,0,z0),BW,BH))
    C.quad(d,wood('wood_table_worn'),flat((0,-1.5),9,3.1),1.15*g);r=seed%3;P=[(('rep1','rep22','reb')[r],(-1.32,-.66),1.2,9),(('crit','rep3','rep10')[r],(1.36,-.78),1.2,-10)]
    for n,c,w,ro in P:
        a=page(n);h_=w*a.shape[0]/a.shape[1];_shad(C,d,c,w,h_,ro,0.);C.quad(d,a,flat(c,w,h_,ro,.004),.80*g)
    _shad(C,d,cb,BW,BH,0,0.);C.quad(d,print_(B),flat(cb,BW,BH,0,.01))
    for n,c,s,ro in ((who(fg,2),(-1.12,-1.42),.72,-8),(who(fg,1),(1.15,-1.50),.66,8)): _fig(C,d,n,c,s,ro,.09*(.3+.7*ss(clamp((1-u)/.4))),1.)
    lamp(d,W,Hh,ss(clamp(u/.25))*ss(clamp((1-u)/.25))*.8);return d
def put(d,im,cx,cy,h,rot,g=1.):
    Hh,W=d.shape[:2];k=h*Hh/im.shape[0]
    if k<.7: im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);k=h*Hh/im.shape[0]
    M=cv2.getRotationMatrix2D((im.shape[1]/2,im.shape[0]/2),rot,k);M[0,2]+=cx*W-im.shape[1]/2;M[1,2]+=cy*Hh-im.shape[0]/2;o=cv2.warpAffine(im,M,(W,Hh),flags=cv2.INTER_AREA if k<1 else cv2.INTER_LINEAR);o[...,:3]*=g;over(d,o)
def zoom(f,k,dx=0,dy=0): Hh,W=f.shape[:2];return cv2.warpAffine(f,np.float32([[k,0,W/2*(1-k)+dx*W],[0,k,Hh/2*(1-k)+dy*Hh]]),(W,Hh),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def bl(f,s):
    if s<.4: return f
    if s>6: Hh,W=f.shape[:2];return cv2.resize(cv2.GaussianBlur(cv2.resize(f,(W//4,Hh//4),interpolation=cv2.INTER_AREA),(0,0),s/4),(W,Hh),interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(f,(0,0),s)
def cuts(A,B,u,seed,g,fg=0):
    """the shot goes out of focus, cut-out figures come up in front of it; the camera goes on between them, and the next shot is behind"""
    W=A.shape[1];i=ss(clamp(u/.32));o=E(clamp((u-.44)/.56),2.4,1.7);c=ss(clamp((u-.46)/.24));d=zoom(A,1+.10*E(clamp(u/.7),1.6,2.)) if c<1 else None;b=W/960*(9*i*(1-ss(clamp((u-.62)/.38))))
    if c>0: q=zoom(B,1.07-.07*E(clamp((u-.4)/.6),1.6,2.4));d=q if d is None else d*(1-c)+q*c
    d=bl(d,b)*(1-.38*i*(1-ss(clamp((u-.60)/.40))));F=[who(fg,0),who(fg,1),who(fg,2)]
    for k,(n,x,y,s,ro,dl,z) in enumerate(zip(F,(.70,.27,.50),(.52,.55,.60),(.62,.68,.74),(7,-6,3),(.02,.07,.0),(1.5,2.0,2.7))):
        if k==2 and seed%2: continue
        a=out(clamp((u-dl)/.36),3)
        if a<=0: continue
        kk=1+(z*1.25)*o;xx=.5+(x-.5)*(1+(z*2.6)*o)+(.0 if k<2 else -.9*o*(1 if seed%4<2 else -1));yy=.5+(y-.5)*kk+(1-a)*1.05+.25*o*(k==2);r=ro*(1-.35*u)+(1-a)*14*(1 if k%2 else -1);sf=W/960*(16*o*z/2);im,_=soft(n,round(max(1.,min(24.,sf*.7)))) if sf>1.5 else (fig(n),0);h_=s*kk*im.shape[0]/fig(n).shape[0]*(1 if fig(n).shape[0]>=fig(n).shape[1] else .72)
        sh=soft(n,14.)[0];q=sh.copy();q[...,:3]=0;q[...,3]*=.42*(1-o);put(d,q,xx+.014,yy+.03,s*kk*sh.shape[0]/fig(n).shape[0]*(1 if fig(n).shape[0]>=fig(n).shape[1] else .72),r);put(d,im,xx,yy,h_,r,.92)
    return d
@functools.lru_cache(None)
def _sheet(k,W,Hh):
    a=page(k)[...,:3];w,h=int(W*1.30),int(Hh*1.55);a=a[int(a.shape[0]*.06):];s=max(w/a.shape[1],h/a.shape[0]);a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)[:h,:w];n=noise(h,w,5,7,6,.6);x=np.minimum(np.arange(w),w-1-np.arange(w))[None,:]/W;e=x-.012-.035*n;al=np.clip(e*W/1.6,0,1);rim=np.clip(1-(e*W)/(W*.012),0,1);a=a*(1-rim[...,None])+np.float32([.80,.78,.72])*rim[...,None];m=np.dstack([a*.80*al[...,None],al]).astype(np.float32);p=int(W*.05);m=cv2.copyMakeBorder(m,p,p,p,p,cv2.BORDER_CONSTANT);s_=np.zeros_like(m);s_[...,3]=cv2.GaussianBlur(m[...,3],(0,0),W*.016)*.6;return m,s_
def sheet(A,B,u,seed,g,fg=0):
    """a page of the documents goes across, close to the lens"""
    Hh,W=A.shape[:2];sg=1 if seed%2 else -1;e=E(u,1.7,1.7);x=(1.32-2.64*e)*sg;m,s_=_sheet(('rep3','crit','rep22','reb')[seed%4],W,Hh);d=zoom(A,1.0+.05*e,-.06*sg*e) if x*sg>.0 else zoom(B,1.05-.05*e,.06*sg*(1-e));d=d.copy()
    lx=x;put(d,s_,.5+lx+.012*sg,.52,s_.shape[0]/Hh,-5*sg);put(d,m,.5+lx,.5,m.shape[0]/Hh,-5*sg,clamp(g*1.25,.35,1.));return d
@functools.lru_cache(None)
def _wall(W,Hh):
    w=int(W*.62);a=rd(IA/'t/dark_wooden_planks_Diffuse.jpg',1024)[...,:3];s=max(w/a.shape[1],Hh*1.1/a.shape[0]);a=cv2.resize(a,None,fx=s,fy=s)[:int(Hh*1.1),:w];x=np.linspace(-1,1,w)[None,:];l=.05+.36*np.clip(1-np.abs(x),0,1)**.7;a=cv2.GaussianBlur(a,(0,0),W/300)*l[...,None];al=np.clip((1-np.abs(x))*w/2/(W*.02),0,1)*np.ones((a.shape[0],1),np.float32);return np.dstack([a*al[...,None],al]).astype(np.float32)
def wall(A,B,u,seed,g,fg=0):
    """the camera moves sideways past the end of a wall into the next place"""
    Hh,W=A.shape[:2];sg=1 if seed%2 else -1;e=E(u,1.8,1.8);x=(.86-1.72*e)*sg;w=_wall(W,Hh);a=zoom(A,1.+.14*e,-.07*sg*e);b=zoom(B,1.14-.14*e,.07*sg*(1-e));c=int(clamp(.5+x)*W);d=np.empty_like(a)
    if sg>0: d[:,:c]=a[:,:c];d[:,c:]=b[:,c:]
    else: d[:,c:]=a[:,c:];d[:,:c]=b[:,:c]
    put(d,w,.5+x,.5,w.shape[0]/Hh,0,clamp(g*1.7,.4,1.3));return d
@functools.lru_cache(None)
def _ink(W,Hh,k): y,x=_yx(W,Hh);n=cv2.GaussianBlur(noise(Hh,W,40+k,3,6,.50),(0,0),W/700);r=np.hypot((x/W-.5)*1.25,(y/Hh-.5)*.95)/.80;return (r*.80+(n-.5)*.72).astype(np.float32)
def ink(A,B,u,seed,g,fg=0):
    """the next picture soaks through"""
    Hh,W=A.shape[:2];f=_ink(W,Hh,seed%4);lo,hi=np.percentile(f[::9,::9],(0,100));q=lerp(lo-.12,hi+.14,E(u,1.35,1.5));m=np.clip((q-f)/.075,0,1);m=m*m*(3-2*m);rim=np.exp(-((f-q+.0)/.055)**2)*(1-ss(clamp((u-.8)/.2)));a=zoom(A,1+.03*u)*(1-.72*rim[...,None]);b=zoom(B,1.05-.05*E(u,1.3,2.4));return a*(1-m[...,None])+b*m[...,None]*(1-.35*rim[...,None])
FN=dict(table=table,desk=desk,cuts=cuts,sheet=sheet,wall=wall,ink=ink)
def draw(tr,A,B,t,c,seed,n,dt,fg=0):
    """n moments inside one frame: real motion blur"""
    n=max(n,7) if tr in('sheet','wall') else max(n,6) if tr in('table','desk') else n;T=PRE[tr]+POST[tr];U=[(t+j/n*dt*.6-c+PRE[tr])/T for j in range(n)];w=ss(clamp(U[0]));g=lv(A)*(1-w)+lv(B)*w;return sum(FN[tr](A,B,clamp(u),seed,g,fg) for u in U)/n
