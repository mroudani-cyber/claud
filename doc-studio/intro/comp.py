"""Joins the passes: portal dive, tree wipe, ink, television, then lens and film finish.  python comp.py [p|f] outdir [frame ...]"""
import cv2,sys,math,numpy as np,cam as C
from pathlib import Path
H=Path(__file__).parent;E=C.E
def lin(a): return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(np.float32)
def srgb(a): a=np.clip(a,0,1);return np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
def load(q,n,f):
    p=H/'out'/q/n/f'{f:04d}.png';i=cv2.imread(str(p),-1)
    if i is None:raise FileNotFoundError(p)
    i=i.astype(np.float32)/65535
    if q=='f' and i.shape[1]!=1920:i=np.clip(cv2.resize(i,(1920,1080),interpolation=cv2.INTER_CUBIC),0,1)
    return lin(i[:,:,:3]),i[:,:,3:]
def quad(cam,c,w,h,s):
    P=[C.project(cam,(c[0]+a*w/2,c[1],c[2]+b*h/2)) for a,b in((-1,1),(1,1),(1,-1),(-1,-1))]
    return None if any(p is None for p in P) else np.float32(P)*s
def noise(h,w,seed,oct=6,b=3):
    r=np.random.default_rng(seed);o=np.zeros((h,w),np.float32);a=1
    for k in range(oct):n=b*2**k;o+=a*cv2.resize(r.random((n+2,int(n*1.78)+2),np.float32),(w,h),interpolation=cv2.INTER_CUBIC);a*=.52
    return (o-o.min())/(o.max()-o.min())
_I={}
def inkfield(h,w):
    if (h,w) not in _I:
        y,x=np.mgrid[0:h,0:w].astype(np.float32);x/=w;y=(y/h-.5)*.5625
        d=np.full((h,w),9,np.float32)
        for a,b,o in((1.02,-.16,0),(.98,.17,.05),(.80,-.02,.13),(.13,-.20,.30),(.06,.13,.36)): d=np.minimum(d,np.hypot(x-a,y-b)+o)
        n=noise(h,w,5);m=noise(h,w,8,4,9);d=d+.26*(n-.5)+.10*(m-.5);_I[h,w]=(d-d.min())/(np.percentile(d,99.9)-d.min())
    return _I[h,w]
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
def wall(q,f):
    """the last push is over a flat wall: warp between sharp keys with the real camera"""
    a=f//4*4;b=min(a+4,368);o=[]
    P=[(C.PRINT[0]+u,.066,C.PRINT[2]+v) for u,v in((-.12,.07),(.12,.07),(.12,-.07),(-.12,-.07))];pr=lambda k,s:np.float32([C.project(C.room2(k/C.FPS),p) for p in P])*s
    for k in {a,b}:
        i=load(q,'room2',k)[0];h,w=i.shape[:2];s=w/1920;o.append((cv2.warpPerspective(i,cv2.getPerspectiveTransform(pr(k,s),pr(f,s)),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),1-abs(f-k)/4 if a!=b else 1))
    t=sum(k for _,k in o);return sum(i*k for i,k in o)/t,np.ones((h,w,1),np.float32)
def frame(q,f):
    t=f/C.FPS
    if 75<f<=156: img=load(q,'day',f)[0]
    elif 156<f<=203: img=load(q,'dusk',f)[0]
    if f<=75:
        img,_=load(q,'room1',f);h,w=img.shape[:2]
        if t>=2.34:
            Q=quad(C.room1(t),C.P1,C.P1w,C.P1h,w/1920);D,_=load(q,'day',f);src=np.float32([[0,0],[1600,0],[1600,900],[0,900]]);m=np.zeros((900,1600),np.float32);R=46
            cv2.rectangle(m,(R,0),(1599-R,899),1,-1);cv2.rectangle(m,(0,R),(1599,899-R),1,-1);[cv2.circle(m,c,R,1,-1,16) for c in((R,R),(1599-R,R),(R,899-R),(1599-R,899-R))]
            m=cv2.warpPerspective(m,cv2.getPerspectiveTransform(src,Q),(w,h),flags=cv2.INTER_AREA)[:,:,None]*E(t,2.34,2.78,.4,.4)
            img=img*(1-m)+D*m
    if f<=203:h,w=img.shape[:2]
    if 141<=f<=159:                              # the tree carries the join
        T,a=load(q,'trunk',f);p=C.project(C.world(t),(3.45+.56,4.71,2));sx=p[0]*w/1920 if p else w*9
        if sx<w and 144<=f<=156:
            D,_=load(q,'dusk',f);k=ss(-6,6,np.arange(w,dtype=np.float32)-sx)[None,:,None];img=img*(1-k)+D*k
        img=img*(1-a)+T*a
    if 173<=f<=203:
        N,_=load(q,'nether',f);h,w=N.shape[:2];F=inkfield(h,w);g=C.L(-.12,1.16,E(t,7.2,8.42,.5,.45));m=ss(-.012,.012,g-F)[:,:,None];e=np.exp(-((g-F)/.030)**2)[:,:,None];wet=np.exp(-(np.maximum(0,F-g)/.05))[:,:,None]*(F>g)[:,:,None]
        img=img*(1-m)+N*m;img=img*(1-.82*wet)*(1-.9*e)+e*np.float32([.004,.03,.12])*.9
    if f>203:
        fn=min(f,243);N,_=load(q,'nether',fn);h,w=N.shape[:2];img=N
        if t>=8.45:
            c=C.TVc;Qd=quad(C.room2(t),c,C.TVw,C.TVh,w/1920);Qs=quad(C.world(fn/C.FPS),(C.W2[0],C.W2[1],C.W2[2]),C.TVw*C.K2,C.TVh*C.K2,w/1920)
            if Qd is not None and Qs is not None:
                on=E(t,8.5,9.5,.4,.4);S=np.linalg.norm(Qd[1]-Qd[0]);sq=np.float32([[0,0],[1024,0],[1024,768],[0,768]])
                v,u=np.mgrid[0:768,0:1024].astype(np.float32);u=u/512-1;v=v/384-1;vg=(1-.55*np.clip(u*u*.5+v*v*.5,0,1)**1.6)*(1-.13*(np.sin(v*math.pi*120)>0)*min(1,S/700));gl=.028*np.exp(-((u+.45)**2+(v+.55)**2)/.10)
                k=np.dstack([1+(vg-1)*on,gl*on,np.ones_like(u)]).astype(np.float32);k=cv2.warpPerspective(k,cv2.getPerspectiveTransform(sq,Qd),(w,h),flags=cv2.INTER_AREA)
                if t>9.7:img=cv2.warpPerspective(N,cv2.getPerspectiveTransform(Qs,Qd),(w,h),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
                img=img*np.where(k[:,:,2:]>.5,k[:,:,:1],1)*(1+.35*on)+k[:,:,1:2]
            if C.room2(t)[1]>c[1]-.015:return finish(img,t,f)
            r2,a=wall(q,f) if f>=320 else load(q,'room2',f)
            glow=cv2.GaussianBlur(img*(1-a),(0,0),w*.012)*.55*E(t,8.6,9.6)      # the picture spills on to the set
            img=img*(1-a)+r2*a+glow*a if t<11.4 else r2
    return finish(img,t,f)
def finish(img,t,f):
    h,w=img.shape[:2];s=w/1920
    hi=np.maximum(0,img-.55)*np.float32([.85,.95,1.1]);sm=cv2.resize(hi,(w//4,h//4),interpolation=cv2.INTER_AREA);b=sum(k*cv2.GaussianBlur(sm,(0,0),g*s) for k,g in((.30,5),(.22,16),(.16,46)))
    img=img+cv2.resize(b,(w,h),interpolation=cv2.INTER_LINEAR)*.8
    y,x=np.mgrid[0:h,0:w].astype(np.float32);u=(x/w-.5)*2;v=(y/h-.5)*2;r2=u*u*.8+v*v*.45;k=.0011
    ch=[cv2.remap(img[:,:,c],((u*(1+z*r2)/2+.5)*w).astype(np.float32),((v*(1+z*r2)/2+.5)*h).astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE) if z else img[:,:,c] for c,z in((0,-k),(1,0),(2,k))]
    o=srgb(np.dstack(ch)*(1-.34*np.clip(r2/1.25,0,1)**1.5)[:,:,None])
    L=o.mean(2,keepdims=True);o=L+(o-L)*1.10;o=o+.045*np.sin((o-.5)*math.pi)*np.cos((o-.5)*math.pi)*1.0          # gentle S curve, a touch more colour
    g=np.random.default_rng(f).normal(0,1,(h,w,1)).astype(np.float32);o=o+cv2.GaussianBlur(g,(0,0),.7*max(s,.5))[:,:,None]*.0095*(1-.5*L)
    fade=1-.0*t;return np.clip(o*255*fade+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    q=sys.argv[1];O=Path(sys.argv[2]);O.mkdir(parents=True,exist_ok=True)
    for f in [int(x) for x in sys.argv[3:]] or range(C.N):
        try:cv2.imwrite(str(O/f'{f:04d}.jpg'),frame(q,f),[1,96])
        except FileNotFoundError as e:
            if len(sys.argv)>3:print('missing',e)
