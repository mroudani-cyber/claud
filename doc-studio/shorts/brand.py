"""the channel's look: a face drawn with a marker, looking into it.   brand.py → out/avatar.png out/banner.png"""
import sys,numpy as np,cv2
from pathlib import Path
H=Path(__file__).parent;sys.path[:0]=[str(H.parent/'film'),str(H.parent/'dream'),str(H)]
import kit as K,faces as F
NAME='MC Case';LINE='Minecraft stories, and the evidence behind them.';INK=np.float32([10,10,10])
def ink(n=1080):
    """the drawing alone, 0..1, a little bigger in its frame so that it still reads at the size of a comment"""
    p=F.Pen();F.loupe(p);a=p.done(8);y,x=np.where(a>.2);cx,cy=(x.min()+x.max())/2,(y.min()+y.max())/2;r=max(x.max()-x.min(),y.max()-y.min())/2;k=n*.345/r
    return cv2.warpAffine(a,np.float32([[k,0,n/2-cx*k],[0,k,n/2-cy*k]]),(n,n),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC).clip(0,1)
def avatar(n=1080): a=ink(n)[...,None];return (255*(1-a)+INK*a).astype(np.uint8)
def badge(n):
    """the round one, with alpha (premultiplied)"""
    a=cv2.resize(avatar(),(n,n),interpolation=cv2.INTER_AREA).astype(np.float32);Y,X=np.mgrid[0:n,0:n]-n/2+.5;m=np.clip(n/2-np.hypot(X,Y),0,1)[...,None];return np.dstack([a*m,m*255])
def lay(d,q,x,y,v=1.): a,ox,oy,_=q;h,w=a.shape;x,y=int(x+ox),int(y+oy);d[y:y+h,x:x+w]=d[y:y+h,x:x+w]*(1-a[...,None]*v)+INK*a[...,None]*v
def hand(txt,size,seed=3):
    a,ox,oy,ad=K.word(txt,'uib',size);p=60;b=np.pad(np.clip(a,0,1),p).astype(np.float32);h,w=b.shape;b=cv2.resize(b,(w//4*4,h//4*4));return F.shake(b,seed,3.2),ox-p,oy-p,ad
def banner():
    W,T=2560,1440;d=np.full((T,W,3),255,np.float32);a=cv2.resize(ink(),(430,430),interpolation=cv2.INTER_AREA);nm=hand(NAME,230);l=K.word(LINE,'ui',46);w=430+50+max(nm[3],l[3]);x=(W-w)/2;y=T//2
    r=d[y-215:y+215,int(x):int(x)+430];r[:]=r*(1-a[...,None])+INK*a[...,None];lay(d,nm,x+480,y+36);lay(d,l,x+490,y+122,.75);return d.clip(0,255).astype(np.uint8)
if __name__=='__main__':
    A,B=avatar(),banner();cv2.imwrite(str(H/'out/avatar.png'),A);cv2.imwrite(str(H/'out/banner.png'),B)
    s=np.full((760,1500,3),24,np.uint8).astype(np.float32)
    for n,x,y in((420,40,60),(98,500,60),(48,630,85)): q=badge(n);r=s[y:y+n,x:x+n];r[:]=r*(1-q[...,3:]/255)+q[...,:3]
    s[250:250+439,500:500+980]=cv2.resize(B[498:942,507:2053],(980,281),interpolation=cv2.INTER_AREA)[:439] if 0 else 24;t=cv2.resize(B,(980,551),interpolation=cv2.INTER_AREA)[60:491];s[250:250+431,500:1480]=t;cv2.imwrite(sys.argv[1],s.astype(np.uint8))
