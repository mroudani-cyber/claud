"""faces drawn by hand with a fat marker.   faces.py OUT.png"""
import sys,math,numpy as np,cv2
from pathlib import Path
H=Path(__file__).parent;sys.path[:0]=[str(H.parent/'film'),str(H.parent/'dream')]
import kit as K
N=1080;S=2
def shake(m,seed,a=7.):
    """a shaky hand: the edge of everything wanders a little"""
    r=np.random.default_rng(seed);h,w=m.shape;g=lambda b,k:cv2.GaussianBlur(r.normal(0,1,(h//4,w//4)).astype(np.float32),(0,0),b/4)*b/4*3.5*k
    dx,dy=[cv2.resize(g(26,a)+g(9,a*.34),(w,h),interpolation=cv2.INTER_CUBIC) for _ in(0,1)];y,x=np.mgrid[0:h,0:w].astype(np.float32);m=cv2.remap(m,x+dx,y+dy,1);return np.clip((cv2.GaussianBlur(m,(0,0),3.2)-.5)*2.6+.5,0,1)
class Pen:
    def __init__(s): s.m=np.zeros((N*S,N*S),np.float32)
    def line(s,P,w=58,v=1.,seed=0):
        """through the points, thick, never quite the same width"""
        P=np.float32(P)*S;t=np.linspace(0,len(P)-1,220);n=len(P);Q=[]
        for u in t:
            i=min(int(u),n-2);f=u-i;p0,p1,p2,p3=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,n-1)];Q.append(.5*(2*p1+(p2-p0)*f+(2*p0-5*p1+4*p2-p3)*f*f+(3*p1-p0-3*p2+p3)*f**3))
        for k,q in enumerate(Q): cv2.circle(s.m,tuple(int(x) for x in q),int(w*S/2*(1+.07*math.sin(k*.045+seed))),v,-1,cv2.LINE_AA)
        return s
    def dot(s,x,y,a=46,b=None,v=1.,rot=0): cv2.ellipse(s.m,(int(x*S),int(y*S)),(int(a*S),int((b or a)*S)),rot,0,360,v,-1,cv2.LINE_AA);return s
    def poly(s,P,v=1.): cv2.fillPoly(s.m,[np.int32(np.float32(P)*S)],v,cv2.LINE_AA);return s
    def done(s,seed): return cv2.resize(shake(s.m,seed,8.),(N,N),interpolation=cv2.INTER_AREA)
def hmm(p):      # one brow up, mouth pulled to the side
    p.dot(330,520,50,46).dot(716,540,50,44).line([(610,372),(700,322),(806,352)],44).line([(254,432),(330,424),(404,436)],44).line([(420,742),(520,756),(610,734),(700,676)],54)
def side(p):     # looking at the other tab
    for x in(330,690): p.dot(x,500,118,100).dot(x,500,72,56,0.).dot(x+34,508,42,46)
    p.line([(440,744),(540,736),(650,748)],54)
def wait(p):     # stops the video
    p.dot(318,470,50).dot(742,470,50).dot(530,716,104,122).dot(530,716,54,70,0.).line([(250,338),(318,314),(384,336)],40).line([(676,336),(742,314),(808,338)],40)
def squint(p):   # does not believe a word
    p.line([(238,470),(330,496),(424,540)],56).line([(842,470),(750,496),(656,540)],56).dot(346,574,34,28).dot(734,574,34,28).line([(420,768),(500,734),(580,734),(664,772)],54)
def yap(p):      # mid-sentence: the mouth is a speech bubble
    p.dot(300,416,52).dot(780,416,52).poly([(300,560),(800,548),(824,776),(560,792),(430,900),(446,790),(286,770)]).poly([(356,612),(752,602),(768,728),(366,722)],0.)
    for x in(452,560,668): p.dot(x,666,24)
def loupe(p):    # one eye behind a magnifying glass
    p.dot(316,500,50).dot(690,486,176).dot(690,486,122,122,0.).dot(690,486,74).line([(812,612),(900,716)],70).line([(330,756),(440,790),(560,768)],54)
F=[('hmm',hmm,'hmm.'),('side',side,'other tab'),('wait',wait,'wait, what'),('squint',squint,'doubt'),('yap',yap,'yap'),('loupe',loupe,'looking into it')]
PAL=[((255,255,255),(10,10,10))]*6
def face(i,size=N,flip=False):
    n,f,_=F[i];p=Pen();f(p);a=p.done(i+3);bg,ink=[np.float32(c[::-1]) for c in PAL[i]];im=bg*(1-a[...,None])+ink*a[...,None];return cv2.resize(im,(size,size),interpolation=cv2.INTER_AREA).astype(np.uint8)
def circle(d,im,x,y,s):
    im=cv2.resize(im,(s,s),interpolation=cv2.INTER_AREA);Y,X=np.mgrid[0:s,0:s]-s/2+.5;m=np.clip(s/2-np.hypot(X,Y),0,1)[...,None];r=d[y-s//2:y-s//2+s,x-s//2:x-s//2+s];r[:]=(r*(1-m)+im*m).astype(np.uint8)
if __name__=='__main__':
    d=np.zeros((1500,1800,3),np.uint8);d[:]=(10,9,9);(H/'out').mkdir(exist_ok=True)
    for i,(n,_,name) in enumerate(F):
        im=face(i);cv2.imwrite(str(H/f'out/face_{n}.png'),im);x,y=300+(i%3)*600,270+(i//3)*750;circle(d,im,x,y,440)
        a,ox,oy,ad=K.word(name,'ui',56);h,w=a.shape;X0=int(x-40-w/2);Y0=y+290;d[Y0:Y0+h,X0:X0+w]=np.maximum(d[Y0:Y0+h,X0:X0+w],(a[...,None]*245).astype(np.uint8));circle(d,im,X0+w+60,Y0+h//2,64)
        b,_,_,_=K.word(str(i+1),'ui',36);d[y-230:y-230+b.shape[0],x-250:x-250+b.shape[1]]=(b[...,None]*140).astype(np.uint8)
    cv2.imwrite(sys.argv[1],d)
