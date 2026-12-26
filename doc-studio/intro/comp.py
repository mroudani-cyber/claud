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
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
def wall(q,f):
    """the last push is over a flat wall: warp between sharp keys with the real camera"""
    n=4 if f>=320 else 2;a=f//n*n;b=min(a+n,368);o=[]
    P=[(C.PRINT[0]+u,.066,C.PRINT[2]+v) for u,v in((-.12,.07),(.12,.07),(.12,-.07),(-.12,-.07))];pr=lambda k,s:np.float32([C.project(C.room2(k/C.FPS),p) for p in P])*s
    for k in {a,b}:
        i=load(q,'room2',k)[0];h,w=i.shape[:2];s=w/1920;o.append((cv2.warpPerspective(i,cv2.getPerspectiveTransform(pr(k,s),pr(f,s)),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),1-abs(f-k)/n if a!=b else 1))
    t=sum(k for _,k in o);return sum(i*k for i,k in o)/t,np.ones((h,w,1),np.float32)
def drift(q,f):
    """slow opening drift: odd frames from the real motion between their neighbours"""
    A_,al=load(q,'room1',f-1);B_,_=load(q,'room1',f+1);g=lambda i:cv2.cvtColor((srgb(i)**.7*255).astype(np.uint8),cv2.COLOR_BGR2GRAY);h,w=A_.shape[:2];d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);y,x=np.mgrid[0:h,0:w].astype(np.float32)
    F=d.calc(g(A_),g(B_),None);G=d.calc(g(B_),g(A_),None);m=lambda i,v:cv2.remap(i,x-v[:,:,0]*.5,y-v[:,:,1]*.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);return np.clip((m(A_,F)+m(B_,G))/2,0,None),al
def oncard(cam,c,rot,u,v,y,s):
    """a point on a pinned print (u right, v up, metres from its centre) -> pixels"""
    p=C.project(cam,(c[0]+u*math.cos(rot)+v*math.sin(rot),y,c[1]-u*math.sin(rot)+v*math.cos(rot)));return None if p is None else (p[0]*s,p[1]*s)
def marks(img,t):
    """drawn on the wall by hand, in the plane of the paper: highlighter on the headline, then the red ring"""
    h,w=img.shape[:2];s=w/1920;cam=C.room2(t);z=8
    if 11.0<t<13.4:
        for ln,(x0,x1,yc,t0) in enumerate(((17,357,33.5,11.05),(17,206,47.5,11.55))):
            k=E(t,t0,t0+.55,.35,.5)
            if k<=0:continue
            m=np.zeros((h,w),np.uint8);X=np.linspace(x0,x0+(x1-x0)*k,24);W_=.5;H_=.3174;top=[];bot=[]
            for i,x in enumerate(X):
                for L_,o in((top,-6.6+.5*math.sin(i*.9)),(bot,6.8+.5*math.sin(i*.7+1))):L_.append(oncard(cam,(C.BOARD[0]-.50,C.BOARD[2]+.37),-.035,(x/400-.5)*W_,(.5-(yc+o)/254)*H_,.074,s))
            if any(p is None for p in top+bot):continue
            cv2.fillPoly(m,[np.int32(np.float32(top+bot[::-1])*z)],255,cv2.LINE_AA,3);a=cv2.GaussianBlur(m,(0,0),.8*s)[:,:,None].astype(np.float32)/255;img=img*(1-a)+img*np.float32([.10,.80,1.0])*a
    if t>12.75:
        k=E(t,12.75,13.75,.4,.45);n=max(2,int(110*k));P=[]
        for i in range(n+1):
            a=-2.3+i/110*2*math.pi*1.07;q=1+.03*math.sin(a*2.3)+.055*i/110;P.append(oncard(cam,(C.PRINT[0],C.PRINT[2]),.035,math.cos(a)*.121*q,-math.sin(a)*.0355*q+.001,.0635,s))
        m=np.zeros((h,w),np.float32)
        for i in range(n):
            l=np.zeros((h,w),np.uint8) if i==0 else l;wd=math.dist(P[0],P[1])*0+(15+3.5*math.sin(i*.09+1))*s*(.335/max(.2,abs(cam[1]-C.PRINT[1])));cv2.line(l,tuple(int(c*z) for c in P[i]),tuple(int(c*z) for c in P[i+1]),255,max(1,round(wd)),cv2.LINE_AA,3)
        g=np.random.default_rng(3).random((h//3+1,w//3+1),np.float32);g=cv2.resize(cv2.GaussianBlur(g,(0,0),1.1),(w,h));a=(cv2.GaussianBlur(l,(0,0),.9*s).astype(np.float32)/255*(.95+.5*(g-.5)))[:,:,None];a=np.clip(a,0,.94);img=img*(1-a)+(img*np.float32([.05,.05,.55])+np.float32([.012,.010,.30]))*a
    return img
PULL=((10.95,0),(11.75,1),(11.50,2),(12.0,3),(11.22,4))      # when each thread is pulled tight
_J=[]
def threads(img,t):
    """the red threads of the board: loose, pulled tight one after another, shaken once more when the pen goes round the hunger bar"""
    if t<9.5:return img
    if not _J:
        import json;sys.path.insert(0,str(H.parent/'film'));import thread;_J.extend([json.load(open(H/'threads.json')),thread])
    h,w=img.shape[:2];s=w/1920;cam=C.room2(t);z=16
    def draw(off,y0,rad):
        m=np.zeros((h,w),np.float32)
        for (a,b),(tp,i) in zip(_J[0],PULL):
            ev=[(t-tp,1.)]+([(t-12.82,.45*(1 if i%2 else -1)),(t-13.72,.35)] if i!=4 else [(t-12.05,-.4)]);q=_J[1].shape((a[0],-a[2]),(b[0],-b[2]),ev,.15,.030,60);u=np.linspace(0,1,60);P=[];R=[]
            for (x,v),k in zip(q,u):
                yy=y0 if y0 is not None else a[1]+(b[1]-a[1])*k-.004*4*k*(1-k);p=C.project(cam,(x+off[0]*4*k*(1-k)**.5*.6 if off[0] else x,yy,-v+off[1]*min(1,6*min(k,1-k))));P.append(p);R.append(None if p is None else rad*C.LENS/36*1920/max(.05,abs(yy-cam[1])))
            if any(p is None for p in P):continue
            for p,q_,r in zip(P,P[1:],R):                                 # thin lines keep their weight: drawn at 3x where they need it
                wd=max(1.35,2*r*s);l=max(1,round(wd))
                x0,y0_=int(min(p[0],q_[0])*s)-l-3,int(min(p[1],q_[1])*s)-l-3;x1,y1=int(max(p[0],q_[0])*s)+l+4,int(max(p[1],q_[1])*s)+l+4;x0,y0_=max(0,x0),max(0,y0_);x1,y1=min(w,x1),min(h,y1)
                if x1<=x0 or y1<=y0_:continue
                Y,X=np.mgrid[y0_:y1,x0:x1].astype(np.float32);ax,ay=p[0]*s,p[1]*s;dx,dy=q_[0]*s-ax,q_[1]*s-ay;g=np.clip(((X-ax)*dx+(Y-ay)*dy)/max(1e-6,dx*dx+dy*dy),0,1);D=np.hypot(X-ax-g*dx,Y-ay-g*dy);m[y0_:y1,x0:x1]=np.maximum(m[y0_:y1,x0:x1],np.clip(wd/2+.5-D,0,1)*min(1,wd))
        return m
    lt=cv2.resize(cv2.GaussianBlur(cv2.resize(img,(w//8,h//8),interpolation=cv2.INTER_AREA),(0,0),w/8*.03),(w,h)).mean(2)
    sh=cv2.GaussianBlur(draw((-.012,-.020),.078,.0013),(0,0),max(.6,w/1920*2.2*(.335/max(.2,abs(cam[1]-C.PRINT[1])))))[:,:,None];img=img*(1-.55*sh)
    m=draw((0,0),None,.0013)[:,:,None];return img*(1-m)+np.float32([.035,.035,1.])*np.clip(lt*2.0,.03,.75)[:,:,None]*m
_F=None
_W={}
def walltype(img,t):
    """the date, thrown on to the plaster like light from the window: in the wall's perspective and out of focus with it"""
    k=E(t,.25,1.15,.3,.6)*(1-E(t,1.75,2.3))
    if k<=0:return img
    import typo
    if 'a' not in _W:_W['a']=typo.mask('April 2021','italic',300,.01,.3)
    a=_W['a'];h,w=img.shape[:2];ww=.92;hh=ww*a.shape[0]/a.shape[1];Q=quad(C.room1(t),(.04,.612,1.625),ww,hh,w/1920)
    if Q is None:return img
    m=cv2.warpPerspective(a,cv2.getPerspectiveTransform(np.float32([[0,0],[a.shape[1],0],[a.shape[1],a.shape[0]],[0,a.shape[0]]]),Q),(w,h),flags=cv2.INTER_AREA)
    y=C.room1(t)[1];fd=C.lg(math.dist(C.room1(t)[:3],(.45,-.21,.866)),max(.03,abs(y)),E(t,.75,1.75,.5,.6));coc=28/1.5*28*abs(1/fd-1/(.612-y))/1000/36*w
    m=cv2.GaussianBlur(m,(0,0),max(.6,coc*.33))[:,:,None]*k;tex=.55+.45*np.clip(cv2.GaussianBlur(img.mean(2),(0,0),1.5)[:,:,None]*9,0,1);return img*(1-.35*m)+np.float32([.52,.60,.62])*m*tex*.62
def flat(q,f):
    global _F
    if _F is None:import flat as _f;_F=_f
    i=_F.frame(f,6 if q=='f' else 2);return i if q=='f' else cv2.resize(i,(768,432),interpolation=cv2.INTER_AREA)
def tv(q,f):
    t=f/C.FPS
    r2,a=wall(q,f) if f>=320 or (f>=262 and f%2) else load(q,'room2',f);h,w=r2.shape[:2]
    if t>11.4:return threads(marks(r2,t),t)
    Q=quad(C.room2(t),C.TVc,C.TVw,C.TVh,w/1920);img=np.zeros((h,w,3),np.float32)
    if Q is not None:
        import flat as _f;P=_f.S3[:,166:1114];on=E(t,8.45,9.6,.4,.4);hh,ww=P.shape[:2];v,u=np.mgrid[0:hh,0:ww].astype(np.float32);u=u/ww*2-1;v=v/hh*2-1;S=np.linalg.norm(Q[1]-Q[0])
        vg=(1-.55*np.clip(u*u*.5+v*v*.5,0,1)**1.6)*(1-.16*(np.sin(v*math.pi*120)>0)*min(1,S/700));gl=.022*np.exp(-((u+.45)**2+(v+.55)**2)/.10)
        P=P*(1+(vg-1)*on)[:,:,None]*(1+1.0*on)+(gl*on)[:,:,None]+.010*on*np.float32([1.2,1,.8]);src=np.float32([[0,0],[ww,0],[ww,hh],[0,hh]]);img=cv2.warpPerspective(P.astype(np.float32),cv2.getPerspectiveTransform(src,Q),(w,h),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
    spill=cv2.GaussianBlur(img*(1-a),(0,0),w*.012)*.5*E(t,8.6,9.6);return threads(marks(img*(1-a)+r2*a+spill*a,t),t)
def frame(q,f):
    t=f/C.FPS
    if f<=75:
        img,_=drift(q,f) if f<55 and f%2 else load(q,'room1',f);h,w=img.shape[:2];img=walltype(img,t)
        if f>=56:
            Q=quad(C.room1(t),C.P1,C.P1w,C.P1h,w/1920);D,_=load(q,'day',f);src=np.float32([[0,0],[1600,0],[1600,900],[0,900]]);m=np.zeros((900,1600),np.float32);R=46
            cv2.rectangle(m,(R,0),(1599-R,899),1,-1);cv2.rectangle(m,(0,R),(1599,899-R),1,-1);[cv2.circle(m,c,R,1,-1,16) for c in((R,R),(1599-R,R),(R,899-R),(1599-R,899-R))]
            m=cv2.warpPerspective(m,cv2.getPerspectiveTransform(src,Q),(w,h),flags=cv2.INTER_AREA)[:,:,None]*E(t,2.34,2.78,.4,.4);img=img*(1-m)+D*m
    elif f<=126:
        T=None
        if f>=109:T,a=load(q,'trunk',f)
        sx=9e9 if T is None else C.project(C.world(t),(3.45+.56,4.71,2))[0]*T.shape[1]/1920
        img=load(q,'day',f)[0] if sx>0 else 0
        if f>=85 and sx>0:
            wa=load(q,'word',f)[1];sh=cv2.GaussianBlur(wa,(0,0),wa.shape[1]*.009)[:,:,None];img=img*(1-.28*sh*(1-wa*0));img=img*(1-wa*.97)+np.float32([.80,.90,.93])*wa*.97
        if T is not None:
            w=T.shape[1]
            if sx<w:k=ss(-6,6,np.arange(w,dtype=np.float32)-sx)[None,:,None];img=img*(1-k)+flat(q,f)*k
            img=img*(1-a)+T*a
    elif f<198:img=flat(q,f)
    elif f<205:k=(f-197)/8;img=flat(q,f)*(1-k)+(tv(q,f) if f>=199 else flat(q,f))*k
    else:img=tv(q,f)
    return finish(img.astype(np.float32),t,f)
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
