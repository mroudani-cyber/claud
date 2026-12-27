"""15,000 hidden bases, standing up: a tall cut of the 2b2t film's first two minutes.   bases.py FILM audio | sheet OUT STEP | make OUT [W]"""
import sys,cv2,numpy as np,importlib.util;import three as M;from three import H,full
OFF=dict(a=0.,b=32.382,e=167.);N=H.parent/'nocom'
def nc():
    sys.path.insert(0,str(N));import cues as c;return c
M.NAME='bases';M.VO=N/'out/vo';M.times=lambda:{k:OFF[k[0]]+v for k,v in nc().T0.items() if k[0] in OFF}
M.TITLE=('15,000 HIDDEN BASES','and how they were found');M.MUS=lambda:('SB_computations',14.)
M.END_=(30.2,.5,1.5,[(30.2,.5,.5,1.0),(31.7,.5,.5,.95)],'Full story soon on the channel')
S=[
 dict(v=(1.55,10.2),gap=.30,see=(3.4,.78),p=full([(3.4,.50,.5,.50),(10.2,.47,.5,.50)]),c=[('On 2b2t',1.6),('players hide',3.48),('The server has no rules',4.94),('so a base survives',6.86),('only as long as nobody knows',7.86),('where it is',9.46)]),
 dict(v=(18.48,26.35),gap=.35,see=(19.3,.92),p=full([(19.3,.5,.5,.52),(23,.5,.5,.50),(27,.5,.5,.50)]),c=[('Between 2018 and 2021',18.52),('about 15,000',21.57),('of those places were found',22.51),('from far away',23.93),('by clicking on blocks',25.33)]),
 dict(v=(33.05,40.55),gap=.35,p=full([(33,.50,.5,.50),(37.3,.50,.5,.56),(37.3,.485,.5,.70),(39.1,.485,.5,.70),(39.7,.48,.5,.95),(40.6,.47,.5,.97)]),c=[('In Minecraft, breaking a block',33.08),('starts with a click',35.18),('Your game tells the server',36.98),('which block you touched',38.14),('and the server answers',39.56)]),
 dict(v=(41.06,48.1),gap=.32,see=(41.4,.96),p=full([(41.4,.36,.52,.42),(44.2,.36,.52,.44),(46,.50,.5,.50),(48.3,.50,.5,.50)]),c=[('In 2018, two players',41.1),('0x22 and Babbaj',43.41),('send that message',44.87),('for blocks they cannot see',45.55),('all over the map',47.27)]),
 dict(v=(48.68,55.3),gap=.40,p=full([(48.6,.5,.5,.50),(55.8,.5,.5,.50)]),c=[('The server has to load',48.72),('every one of those places',49.73),('With thousands at once',51.57),('it slows down',53.27),('and then it crashes',54.55)]),
 dict(v=(70.30,74.45),gap=.35,see=(69.4,.98),p=full([(69.4,.50,.5,.94),(74.2,.50,.5,1.0)]),c=[('The repair is to answer only',70.39),('when that part of the world',72.25),('is already loaded',73.45)]),
 dict(v=(74.80,78.05),gap=.40,see=(75.08,1.),p=full([(75.,.52,.5,.50),(78.8,.52,.5,.50)]),c=[('Part of the world is loaded',74.98),('when a player is near it',76.38)]),
 dict(v=(95.12,99.70),gap=.40,p=full([(95,.50,.5,.50),(98.458,.50,.5,.50),(98.458,.53,.5,.50),(100.2,.52,.5,.50)]),c=[('If nobody is near it',95.2),('the server stays silent',96.5),('If somebody is',98.32),('it answers',99.24)]),
 dict(v=(174.45,179.5),gap=.35,see=(11.25,.80),p=full([(11.2,.62,.5,.50),(13.125,.665,.5,.50),(13.125,.45,.5,.50),(13.875,.46,.5,.50),(13.875,.62,.5,.50),(16.,.58,.5,.50)]),c=[('The new plan: stop searching for bases',174.55),('and follow the people',177.24),('on their way to one',178.56)]),
 dict(v=(220.05,224.85),gap=.55,see=(8.6,.33),p=full([(8.6,.50,.5,.44),(10.5,.47,.5,.50)]),c=[('90 minutes in one place',220.1),('far from the roads',221.7),('and the program',223.24),('calls it a base',223.82)]),
]
FILM=sys.argv[1];C={};V=cv2.VideoCapture(FILM);P=[-9]
R=np.ones(720,'f4');q=np.linspace(0,1,34);R[:34]=q*q*(3-2*q);R[-34:]=R[:34][::-1]
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);YX=np.mgrid[0:720,0:1280].astype('f4')
def raw(n):
    if n not in C:
        if n!=P[0]+1: V.set(0,n/12*1000+1)
        ok,a=V.read();P[0]=n;C[n]=a
        for k in [k for k in C if abs(k-n)>4]: del C[k]
    return C[n]
W_={}
def film(t):
    """the preview has twelve pictures a second: the ones between are made from the movement"""
    x=t*12;n=int(x+1e-6);f=float(x-n);a=raw(n);b=raw(n+1)
    if f>.02:
        if n not in W_:
            W_.clear();g,h=(cv2.cvtColor(i,6) for i in(a,b));s=np.abs(cv2.resize(g,(64,36)).astype('f4')-cv2.resize(h,(64,36))).mean()
            W_[n]=None if s>25 else (D.calc(g,h,None),D.calc(h,g,None))
        w=W_[n]
        if w is None: o=a if f<.5 else b
        else:
            A=cv2.remap(a,YX[1]-w[0][...,0]*np.float32(f),YX[0]-w[0][...,1]*np.float32(f),1,borderMode=1);B=cv2.remap(b,YX[1]-w[1][...,0]*np.float32(1-f),YX[0]-w[1][...,1]*np.float32(1-f),1,borderMode=1);o=cv2.addWeighted(A,1-f,B,f,0)
    else: o=a
    o=cv2.resize(o,(1920,1080),interpolation=cv2.INTER_CUBIC).astype('f4');o+=.55*(o-cv2.GaussianBlur(o,(0,0),2.2))
    r=np.interp(np.arange(1080),np.arange(720)*1.5,R).astype('f4')[:,None,None]
    return np.clip(o*r,0,255).astype('u1')
M.film=film;M.plan(S)
if __name__=='__main__': M.main()
