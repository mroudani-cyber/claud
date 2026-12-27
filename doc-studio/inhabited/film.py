"""the opening.   film.py still T… | sheet FROM TO STEP OUT | part I N   (24 pictures a second)"""
import numpy as np,math,random,sys,os,json,time,subprocess as sp,gl,world as W,cast3d as C,studio as Z,pics;from pathlib import Path;from PIL import Image
from mix import FPS
H=Path(__file__).resolve().parent;J=json.load(open(H/'out/times.json'));HIT,END,Tn,Wd=J['HIT'],J['END'],J['T'],J['W'];T=dict(n3=(14.72,22.357));A_=np.load(H/'out/talk.npz');A=np.array
sm=lambda x:(lambda x:x*x*(3-2*x))(min(1.,max(0.,x)));sg=lambda t,a,b:sm((t-a)/(b-a));lp=lambda a,b,k:A(a,float)*(1-k)+A(b,float)*k
def K(t,P):
    """a smooth way through keys (time, value…); rests at both ends"""
    ts=[p[0] for p in P];V=A([p[1] for p in P],float)
    if t<=ts[0]: return V[0]
    if t>=ts[-1]: return V[-1]
    i=max(j for j in range(len(ts)) if ts[j]<=t);h=ts[i+1]-ts[i];u=(t-ts[i])/h
    def m(j):
        if j in(0,len(ts)-1): return V[0]*0
        a,b=(V[j]-V[j-1])/(ts[j]-ts[j-1]),(V[j+1]-V[j])/(ts[j+1]-ts[j]);return np.where(a*b>0,2*a*b/np.where(np.abs(a+b)<1e-9,1,a+b),0)
    return V[i]*(2*u**3-3*u*u+1)+h*m(i)*(u**3-2*u*u+u)+V[i+1]*(3*u*u-2*u**3)+h*m(i+1)*(u**3-u*u)
_a=lambda i:next(w[1] for w in Wd['pa'] if w[0].lower().startswith('every'))
_N=[(-6.,-6.),(0,0),(_a(0),6.62),(Tn['pb'][0],14.72),(Tn['pb'][1],22.357),(Tn['e1'][0],22.95),(Tn['e1'][1],25.296),(Tn['o1'][0],25.5),(Tn['o1'][1],26.46),(Tn['e2'][0],26.75),(Tn['e2'][1],31.233),(Tn['o2'][0],31.45),(Tn['o2'][1],34.808),(Tn['pc'][0],35.05),(Tn['pc'][1],36.867),(Tn['w1'][0],37.25),(Tn['w1'][1],40.317),(HIT,40.95),(HIT+6,47.)]
def old(t): return float(K(t,[(a,(b,)) for a,b in _N])[0])                      # the moves were drawn for the first voice; this carries them over to the new one
def new(o): return _bis(o,-1.,HIT+3)
def _bis(o,a,b):
    for _ in range(40): m=(a+b)/2;a,b=(m,b) if old(m)<o else (a,m)
    return (a+b)/2
def hand(t,s,a): return a*A([sum(math.sin(t*f+s*7+k*2.1+c)/f for c,f in enumerate((1.1,1.9,3.1))) for k in range(3)])
def talk(w,t):
    if w not in A_: return 0.,0.
    q=A_[w];x=getattr(S_,'now',t)*FPS*4;i=int(x);return tuple((q[i]*(1-x+i)+q[min(i+1,len(q)-1)]*(x-i)).tolist()) if 0<=i<len(q) else (0.,0.)
def lid(t,B):
    v=0.
    for b in B: d=t-b;v=max(v,sm((d+.09)/.09) if d<0 else 1-sm((d-.03)/.15)) if -.09<d<.18 else v
    return v
def shape(w,t): m,q=talk(w,t);return dict(mouth=m*.95,wide=q)
TICKS=6942672000
# ------------------------------------------------------------------ the map that becomes the land
CH=(6,7);CX,CY=CH[0]*16+8.,192-(CH[1]*16+8.)
def land(s):
    h,w,_=pics.land();Zt=np.clip(((h-.45)*22+22).round(),10,42).astype(int);r=random.Random(5);SZ=60;v=np.zeros((192,192,SZ),'u1');sea=21
    for i in range(192):
        for j in range(192):
            a=191-j;z=Zt[a,i];q=h[a,i];lo=max(0,min(Zt[max(0,a-1):a+2,max(0,i-1):i+2].min()-2,z-3));v[i,j,lo:z]=3 if q>.8 else 2;v[i,j,z]=3 if q>=.8 else 1 if q>=.45 else 13
    x0,y0=CH[0]*16,192-(CH[1]+1)*16;y0r=CH[1]*16
    for i in range(192):
        for j in range(192):
            a=191-j;inside=x0<=i<x0+16 and y0<=j<y0+16;mid=x0+3<=i<=x0+12 and y0+3<=j<=y0+12
            if .47<h[a,i]<.78 and r.random()<(.05 if w[a,i]>.56 else .004) and not mid and 3<i<188 and 3<j<188 and not(inside and not(x0+3<=i<=x0+12 and y0+3<=j<=y0+12)): W.oak(v,i,j,Zt[a,i]+1,r)
    ch=np.zeros((16,16,SZ),'u1');rr=np.random.default_rng(3)
    for i in range(16):
        for j in range(16):
            z=Zt[191-(y0+j),x0+i];ch[i,j,z+1:]=v[x0+i,y0+j,z+1:]*0;ch[i,j,1:z-3]=3;ch[i,j,z-3:z]=2;ch[i,j,z]=1;ch[i,j,0]=12;q=rr.random(z)
            for k,(b,p,m) in enumerate(((8,.055,99),(9,.05,99),(10,.035,16),(17,.04,14),(11,.03,14))): u=(rr.random(z)<p)&(np.arange(z)<min(m,z-4))&(np.arange(z)>0);ch[i,j,:z][u]=b
    v[x0:x0+16,y0:y0+16]=0
    for b,n,top in((8,70,40),(9,60,40),(10,26,16),(17,26,16),(11,20,14)):
        for _ in range(n):
            i,j,z=int(rr.integers(0,16)),int(rr.integers(0,16)),int(rr.integers(2,top))
            for _ in range(int(rr.integers(3,8))):
                if ch[i,j,z]==3: ch[i,j,z]=b
                q=int(rr.integers(0,3));d=int(rr.integers(0,2))*2-1;i,j,z=(min(15,max(0,i+d*(q==0))),min(15,max(0,j+d*(q==1))),min(SZ-1,max(1,z+d*(q==2))))
    s.static('land',W.mesh(v));s.static('chunk',W.mesh(ch,(x0,y0,0)));water=[]
    for a in range(12):
        for b in range(12): water+=gl.quad((a*16+8,b*16+8,sea+.0),(8,0,0),(0,8,0),col=(.012,.05,.12,.86),l=0)
    s.water=np.array(water,'f4');zc=int(Zt[191-int(CY),int(CX)]);s.zc=zc+1;s.zt=int(Zt[y0r:y0r+16,x0:x0+16].max())+1
    g=[(x0+r.uniform(.5,15.5),y0+r.uniform(.5,15.5),1,.85,r.random(),'grass',(.45,.70,.34)) for _ in range(46)];s.static('chg',W.plants([(x,y,int(Zt[191-int(y),int(x)])+1,q,t,n,c) for x,y,_,q,t,n,c in g]))
# ------------------------------------------------------------------ the wood
PATH=[(24.2,3.3),(25.6,3.5)]
def wood(s):
    for name in('wood2','wood'):
        r=random.Random(11);v=np.zeros((60,84,27),'u1');v[...,0]=2;v[...,1]=1;spots=[]
        for _ in range(4000):
            x,y=r.randint(3,56),r.randint(3,80)
            if abs(x-24.7)<(4.2 if name=='wood' or y>45 else 14) and y<72 or any((x-a)**2+(y-b)**2<14 for a,b in spots): continue
            spots.append((x,y))
        for x,y in spots: W.spruce(v,x,y,2,r,r.randint(17,23),r.randint(9,12))
        for _ in range(70):
            x,y=r.randint(1,58),r.randint(1,82)
            if v[x,y,2]==0: v[x,y,1]=21 if r.random()<.7 else 18
        s.static(name,W.mesh(v))
    G=[]
    for _ in range(2100):
        x,y=r.uniform(1,59),r.uniform(1,83);tr=abs(x-24.7)<1.5
        if v[int(x),int(y),2]==0 and v[int(x),int(y),1]==1 and not(tr and r.random()<.8): G.append((x,y,2,r.uniform(.45,.8) if abs(x-24.7)<3 else r.uniform(.7,.95),r.random(),r.choice(('grass','grass','fern')),(.36,.60,.34)))
    s.static('fern',W.plants(G));t=np.zeros((1,1,26),'u1')+6;s.static('trunk',W.mesh(t,(-.5,-.5,-4)));w=.17;s.static('lamp',np.concatenate([W.box((0,0,.0),(w,w,.02),(.05,.045,.04)),W.box((0,0,-.36),(w,w,.02),(.05,.045,.04))]+[W.box((a*w*.92,b*w*.92,-.18),(.018,.018,.18),(.05,.045,.04)) for a in(-1,1) for b in(-1,1)]+[W.box((0,0,.06),(.02,.02,.05),(.05,.045,.04))]))
NIGHT=dict(amb=(.040,.058,.092),ambg=(.012,.018,.022),fogc=(.017,.031,.054),fog=(.043,1.7,.045,3.4),sky=dict(top=(.003,.006,.016),hor=(.018,.032,.056),moon=(.30,.93,.42),moonc=(.7,.9,1.25),stars=.3),dens=.0105,rim=(.7,1.05,1.6),expo=1.35,far=48.)
MOON=dict(p=(36,72,30),at=(24.5,36,2),c=(4.4,5.9,8.6),cone=(33,28),near=8,far=95,shaft=.62)
def lampat(p): return dict(p=tuple(p),at=(p[0],p[1]-1.5,p[2]-1.2),c=(5.2,2.9,1.25),cone=(180,179),fall=.42,shaft=.045)
S_=None
def lampglow(p): x=gl.quad(A(p)+[0,0,-.18],(.09,0,0),(0,0,.13),col=(9,5.2,2.1,1));return x+gl.quad(A(p)+[0,0,-.18],(0,.09,0),(0,0,.13),col=(9,5.2,2.1,1))
def halo(p,cam,sz,c): _,r,u,_=gl.look(cam,p);return gl.quad(p,r*sz,u*sz,col=(*c,1),l=3)
def sign(c,h,n,cam_right=(1,0,0),col=(1,1,1),head=True,up=(0,0,1)):
    """the counter: small name, big number.  c: middle, h: height of the number"""
    r=A(cam_right,float);u=A(up,float);a=S_.sg(0,n);x=gl.quad(c,r*h*a/2,u*h/2,col=(*col,1),l=1)
    if head: b=S_.sg(1,'InhabitedTime');k=h*.42;x+=gl.quad(A(c)+u*h*1.12,r*k*b/2,u*k/2,col=(*[v*.55 for v in col],1),l=2)
    return x
RED=(3.4,.42,.22);WHI=(1.7,1.8,1.95)
def number(t):
    t=getattr(S_,'ft',t)
    """zero, as it should be; then it runs up"""
    a=T['n3'][1]-.02
    if t<a: return '0',WHI
    k=min(1,(t-a)/.75);k=1-(1-k)**3;n=int(TICKS*k)+(int((t-a-.75)*20) if t>a+.75 else 0);return f'{n:,}',tuple(lp(WHI,RED,min(1,k*1.2)))
NP=A([24.95,31.2,4.42])
def nlamp(t,k=1.): n,c=number(t);f=.9 if n=='0' else 1.;return dict(p=tuple(NP+[0,.15,.0]),at=tuple(NP+[0,3,.0]),c=tuple((A(c)*.45+A([.62,.55,.5])*(n!='0'))*.42*k*f),cone=(180,179),fall=.34)
def walkers(t):
    v=1.55;y=lambda q:34.2+v*max(0,q);st=20.35;d=st-t;D=v*(d if d>.45 else .45*(max(0,(d+.45))/.9)**2) if d<.45 else v*d;D=max(0,D);am=min(1,max(0,(d+.35)/.7));o={}
    for i,(k,(x,z)) in enumerate(zip(('eli','noah'),PATH)):
        ph=-(D*3.55)+i*1.25;w=C.walk(ph,.52*am,.42*am);bob=.02*math.sin(t*1.7+i);o[k]=dict(pos=(x+(.10 if i else 0),34.2+D+i*.22,2),yaw=0.,head=(.02+bob,.10*math.sin(t*.7+i*2),0),look=(.3*math.sin(t*.9+i*3),0),brow=.1,**w)
    o['noah']['ra']=(.55+.05*math.sin(t*3),.10,0,.45);return o
def lantern(o): p=S_.act['noah'][0].build(o['noah']);return S_.act['noah'][0].at['ra']+A([0,-.02,-.16])
def up(v): return (v[0],-v[1]*.9)
def talkers(t):
    """the two at the number"""
    o=walkers(99.);e,n=o['eli'],o['noah'];br=.012*math.sin(t*1.9)
    lk=K(t,[(20.3,(0,0,0)),(20.9,(.16,.04,0)),(22.3,(.16,.02,0)),(22.8,(-.02,.0,0)),(23.2,(.12,.03,.05)),(24.3,(.10,-.03,.03)),(25.3,(.13,.05,0)),(26.5,(.14,.04,0)),(27.6,(.10,-.08,.02)),(29.0,(.12,.10,0)),(30.2,(.02,.02,.0)),(31.2,(.0,.02,0)),(31.8,(-.02,.42,.0)),(33.2,(-.02,.45,.02)),(35,(.1,.05,0)),(38.5,(.1,.03,0)),(40,(.04,.10,0))]);e.update(head=(lk[0]*.6-.13+br,lk[1],lk[2]),bend=.03+br,brow=float(K(t,[(20.5,.1),(21,.3),(22.5,.3),(22.8,1.),(24.4,.5),(26.6,.3),(28.8,.4),(29.9,1.1),(31.2,1.2),(33.8,.8),(34.6,1.3)])),tilt=-.35*sg(t,22.6,23.4),look=up(K(t,[(20.5,(0,-.4)),(22.9,(0,-.3)),(23.6,(.2,-.4)),(24.4,(-.1,-.35)),(25.4,(.3,-.3)),(26.7,(-.6,-.35)),(28.2,(.55,-.35)),(28.5,(-.5,-.4)),(29.7,(.4,-.35)),(30.3,(0,.1)),(31.4,(.1,.1)),(31.8,(.7,0)),(34.8,(.4,-.2))])),lid=lid(t,(21.6,24.0,25.0,26.6,28.35,31.6,33.4,36.4)),**shape('E',t))
    lk=K(t,[(20.3,(0,0,0)),(20.9,(.15,-.05,0)),(22.9,(.15,-.03,0)),(23.5,(.03,-.42,0)),(25.3,(.02,-.45,0)),(26.0,(.0,-.50,.03)),(26.7,(.10,-.15,0)),(29.6,(.13,-.05,0)),(31.4,(.14,-.03,0)),(31.9,(.04,-.40,.02)),(32.8,(.06,-.34,0)),(33.6,(.02,-.12,.0)),(34.4,(.0,-.03,.0)),(36.,(.05,-.05,0)),(38.5,(.06,-.02,0)),(39.8,(-.02,.10,0))]);n.update(head=(lk[0]*.6-.10-br,lk[1],lk[2]),bend=.02-br,brow=float(K(t,[(20.5,.1),(23,.4),(25.3,.4),(25.8,.9),(27,.4),(31.3,.4),(32.0,.6),(33.0,.7),(34.0,1.3)])),tilt=-.35*sg(t,31.4,32.4)+.12*sg(t,25.2,25.7)*(1-sg(t,26.6,27.4)),look=up(K(t,[(20.5,(0,-.4)),(23.4,(-.5,0)),(26.4,(-.5,0)),(27,(0,-.4)),(31.4,(0,-.35)),(31.8,(-.6,0)),(33.0,(-.5,.0)),(33.8,(0,-.1)),(34.6,(0,.05))])),lid=lid(t,(22.0,25.35,27.3,29.4,31.6,33.35,35.6)),**shape('O',t));n['ra']=(.55+.015*math.sin(t*1.6),.10,0,.45);e['ra']=(.05+br,.05,0,.18);e['la']=(.03-br,.05,0,.2)
    a=sg(t,29.3,30.1)*(1-sg(t,33,34)*.4);e['ra']=tuple(lp(e['ra'],(.75,.12,.2,.95),a));return o
def it(t,y=52.,x=24.9,g=1.): m,_=talk('W',t);return dict(pos=(x,y,2),yaw=0.,head=(.02,0,.0),glow=g*(1+.5*m),lid=0.,ra=(.0,.03,0,.05),la=(.0,.03,0,.05))
def trunk(sc,k):
    """a tree close to the lens goes by, from right to left; k 0…1, .5: everything behind it"""
    _,r,u,f=gl.look(sc['eye'],sc['at']);f=A([f[0],f[1],0]);f/=np.linalg.norm(f);p=A(sc['eye'],float)+f*1.12+r*((.5-k)*3.6);sc['static']=sc['static']+['trunk'];sc['off']=dict(sc.get('off',{}),trunk=(p[0],p[1],2));return sc
WIPE=(17.62,.36);DIVE=6.40;IN=14.62
SHOTS=[(0,DIVE,'desk'),(DIVE,IN,'land'),(IN,WIPE[0],'behind'),(WIPE[0],20.62,'front'),(20.62,22.86,'over'),(22.86,25.42,'eli'),(25.42,26.62,'noah'),(26.62,31.34,'eli2'),(31.34,34.98,'noah2'),(34.98,36.95,'num'),(36.95,40.95,'two')]
OPEN=HIT-.50;PD,PE,PF=Tn['pd'][0]-.35,Tn['pe'][0]-.22,Tn['pf'][0]-.22
CUTS=[(new(a) if a else -1.,min(new(b),OPEN),k) for a,b,k in SHOTS]+[(OPEN,PD,'title'),(PD,PE,'ex1'),(PE,PF,'ex2'),(PF,END+1,'ex3')];CUTS[10]=(CUTS[10][0],OPEN,'two');AT={k:a for a,b,k in CUTS}
import explain as X_
TURN=[(AT['eli'],1),(AT['noah'],1),(AT['eli2'],-1),(AT['noah2'],1)];PUNCH=[AT['over'],AT['num'],AT['two'],PE,PF]
WIDE={};WK=[1.]                                                                # upright pictures see more above and below: shot → how much
def scene(t,force=None):
    k=force or next(n for a,b,n in CUTS if a<=t<b);s=S_;X_.F=sys.modules[__name__];s.now=t;WK[0]=WIDE.get(k,1.)*(1.36 if WIDE and k=='ex2' and t>=next(w[1] for w in Wd['pe'] if w[0].lower().startswith('but'))-.08 else 1)
    if k in('ex1','ex2','ex3'): sc=getattr(X_,k)(t,dict(ex1=PD,ex2=PE,ex3=PF)[k],dict(ex1=PE,ex2=PF,ex3=END)[k])
    elif k=='title': sc=draw(t,k)
    else: o=old(t);s.ft=o;sc=draw(o,k);depth(t,k,sc)
    sc['fov']=2*math.degrees(math.atan(math.tan(math.radians(sc['fov'])/2)*WK[0]))
    for c in PUNCH:
        if 0<=t-c<.7: sc['fov']*=1+.16*math.exp(-(t-c)*8)
    return X_.whip(t,sc,TURN+([(X_.t_('pe','enchanted')-.42,1)] if k=='ex2' else []))
def depth(t,k,sc):
    """words standing in the wood behind the people, and the two zooms"""
    e,a=A(sc['eye'],float),A(sc['at'],float);x=[]
    if k in('front','behind'):
        w=X_.t_('pb','forty') if any(q[0].lower().startswith('forty') for q in Wd['pb']) else next(q[1] for q in Wd['pb'] if q[0][0] in '4')
        if k=='front': y=sc['actors']['eli']['pos'][1];sc['at']=tuple(a+A([0,0,.34]));x=X_.on(sc,'40,000 BLOCKS',t,max(w,AT['front']+.12),y+1.9-e[1],0,.62,.21,.86,fly=5.)
    if k=='eli2':
        w=next(q[1] for q in Wd['e2'] if q[0].lower()[:3] in('ele','11'));z=1-(1-min(1,max(0,(t-w+.05)/.22)))**3;sc['fov']*=1-.17*z-.02*max(0,t-w);_,r,u,f=gl.look(e,a);l=float(np.linalg.norm(a-e));sc['at']=tuple(a-r*.30*z*l*math.tan(math.radians(sc['fov'])/2)*S_.w/S_.h);R_=(2.0,.34,.2);x=X_.on(sc,'11',t,w-.04,8.,-.62,.56,.32,fly=3.5,col=R_)+X_.on(sc,'YEARS',t,w+.16,8.,-.62,.10,.20,fly=3.5,col=R_)
    if k=='noah2':
        w=next(q[1] for q in Wd['o2'] if q[0].lower()[:3] in('nin','9')or q[0][0]=='9');z=sm((t-w+.25)/1.5);_,r,u,f=gl.look(e,a);l=float(np.linalg.norm(a-e));g=1+.95*z;e=a-f*l*g;sc['eye']=tuple(e);sc['fov']=2*math.degrees(math.atan(math.tan(math.radians(sc['fov'])/2)/g));sc['focus']=sc['focus']+l*(g-1);sc['at']=tuple(a+u*.30*z*l*g*math.tan(math.radians(sc['fov'])/2));x=X_.on(sc,'9 YEARS OLD',t,w-.04,l*g+5.4,0,.56,.24,fly=3.)
    if x: sc['extra']=np.concatenate([np.asarray(sc['extra'],'f4').reshape(-1,10),np.array(x,'f4')])
def draw(t,k):
    s=S_
    if k=='desk':
        # nobody here: close along the wall, then back, then along the trail on the wall, square after square, into the last one
        P=lambda a,b: A([-2.5+5*(a+.5)/12,3.10,3.36-((b+.5)/12-.38)*5]);c=P(*CH);X0,Z0=c[0],c[2]
        e=K(t,[(0,(-2.55,2.30,.98)),(1.2,(-2.15,1.95,1.06)),(2.7,(-1.30,.75,1.45)),(3.8,(-.95,1.0,1.55)),(5.0,(-.45,1.30,1.76)),(5.8,(X0-.10,1.28,Z0-.05)),(6.70,(X0,2.05,Z0))]);a=K(t,[(0,(-1.45,3.05,1.10)),(1.2,(-1.25,3.1,1.25)),(2.7,(-.80,3.1,1.52)),(3.8,(-.70,3.1,1.62)),(5.0,(-.08,3.1,1.90)),(5.8,(X0,3.1,Z0)),(6.70,(X0,3.12,Z0))])
        o,x,L,z=s.room;x=list(x)
        for i,(a_,b_) in enumerate(pics.TRAIL[:6]):
            u=t-(.85+i*.78)
            if u<=0: continue
            g=sm(u/.10)*(.55+1.3*math.exp(-u*4));p=P(a_,b_);h=5/24
            for w_ in((-1,0),(1,0),(0,-1),(0,1)): x+=gl.quad(p+A([w_[0]*h,0,w_[1]*h]),A([w_[1],0,w_[0]])*(h+.008),A([w_[0],0,w_[1]])*.008,col=(2.6*g,.40*g,.20*g,1),l=0)
            x+=gl.quad(p,(.62,0,0),(0,0,.62),col=(.55*g,.07*g,.035*g,1),l=3)
        r_=sg(t,2.6,3.2);L=[dict(p=(-.6,.6,3.1),at=(-.4,3.1,1.7),c=(1.7,1.45,1.15),cone=(62,30),fall=.12,near=.2,far=20)]+L[1:]
        return dict(eye=tuple(e+hand(t,1,.006)),at=tuple(a),fov=31,static=['room_map'],actors={},lights=L,extra=np.array(x,'f4'),focus=float(K(t,[(0,.95),(1.2,1.0),(2.7,2.4),(3.8,2.1),(5.0,1.85),(5.8,1.82),(6.7,1.07)])),ap=.03,expo=1.3,**z)
    if k=='land':
        z=s.zc;c=A([CX,CY,z]);q=sg(t,7.4,9.6)*(1-0);dz=K(t,[(7.0,0),(8.2,1.2),(11.8,12.),(14.7,13.5)]);H0=61.;e=K(t,[(6.0,(CX,CY-.4,z+H0+26)),(6.75,(CX,CY-1.2,z+H0-10)),(8.6,(CX-26,CY-44,z+27)),(11.6,(CX+4,CY-55,z+21)),(13.9,(CX+20,CY-49,z+18.)),(14.75,(CX+27,CY-12,z+5))]);a=K(t,[(6.0,(CX,CY,z)),(6.75,(CX,CY,z)),(8.6,(CX,CY,z+6)),(11.6,(CX,CY,z+13)),(13.9,(CX+2,CY,z+14.5)),(14.75,(CX+33,CY+12,z+2.5))])
        T0=int((s.ft-7.)*20);n=f'{max(0,T0)+71280:,}' if t>7. else '71,280';_,r,u,f=gl.look(e,a);x=[]
        o=dict(chunk=(0,0,float(dz)),chg=(0,0,float(dz)));g=sg(t,8.6,9.5)*(1-sg(t,13.9,14.4));dr=sg(t,6.6,7.6)
        if g>0:
            y=A([CX,CY,s.zt+dz+4.0]);d=A([e[0]-y[0],e[1]-y[1],0]);d/=np.linalg.norm(d);x+=sign(y,2.3,n,(-d[1],d[0],0),tuple(A(WHI)*g))
        for (a_,b_) in pics.TRAIL:
            cx,cy=a_*16+8,192-(b_*16+8)
            for w_ in((-1,0),(1,0),(0,-1),(0,1)):
                if (a_,b_)==CH: zz=z+dz+.05
                else: continue
                p0=A([cx+w_[0]*7.93,cy+w_[1]*7.93,zz]);al=A([w_[1],w_[0],0.])*8;x+=gl.quad(p0,al,A([-w_[0],-w_[1],0.])*.09,col=(2.6,.4,.2,dr),l=0)
        x=np.array(x,'f4').reshape(-1,10)
        return dict(eye=tuple(e+hand(t,2,.05)),at=tuple(a),fov=31,static=['land','chunk','chg'],off=o,actors={},lights=[dict(p=(CX-60,CY-48,z+62),at=(CX,CY,z),c=(3.5,2.3,1.35),cone=(44,40),near=20,far=230),dict(p=(CX,CY,z+1.5),at=(CX,CY,z-3),c=tuple(A((2.4,.5,.28))*sg(t,7.2,9.)),cone=(180,179),fall=.02)],extra=x,blend=s.water,amb=(.10,.14,.23),ambg=(.06,.055,.05),fogc=(.15,.15,.19),fog=(.0045,2.1,0,1),grid=.9*dr,gridc=(.32,.42,.55),sky=dict(top=(.03,.06,.13),hor=(.24,.20,.21)),dens=0.,ap=.10,focus=float(np.linalg.norm(e-c-A([0,0,dz*.6]))),expo=1.18,far=60.)
    b=dict(NIGHT,fov=34,static=['wood','fern'],ap=.035)
    if k in('behind','front'): o=walkers(t)
    elif k!='title': o=talkers(t)
    if k!='title': L=lantern(o);ll=lampat(L+[0,0,-.18]);b['static']=b['static']+['lamp'];b['off']=dict(lamp=tuple(L))
    if k=='behind':
        y=o['eli']['pos'][1];q=t-IN;e=(21.9+.62*q,y+5.6-.35*q,3.05+.03*q);b.update(eye=tuple(A(e)+hand(t,3,.03)),at=(24.9,y-3.4,3.35),fov=38,actors=o,lights=[dict(MOON,p=(30,8,28),at=(24.5,38,2),c=(4.8,6.4,9.4)),ll],focus=5.8,sky=dict(NIGHT['sky'],moon=(.22,-.93,.44)));x=lampglow(L)+halo(L+[0,0,-.18],b['eye'],.75,(.9,.45,.16));b['extra']=np.array(x,'f4');kk=(t-WIPE[0])/WIPE[1]*.5+.5;j=(t-(IN+.02))/.42
        if kk>0: trunk(b,kk)
        elif j<1: trunk(b,max(.5,.5+.5*j))
        return b
    if k=='front':
        y=o['eli']['pos'][1];q=t-WIPE[0];b.update(eye=tuple(A([25.7-.30*q,y-4.9+.25*q,2.75])+hand(t,4,.02)),at=(24.95,y,3.12),fov=33,actors=o,lights=[MOON,ll,dict(p=(21.5,y-3.5,5.5),at=(24.8,y,3.2),c=(.9,1.15,1.6),cone=(40,25))],focus=4.75);b['extra']=np.array(lampglow(L)+halo(L+[0,0,-.18],b['eye'],.7,(.9,.45,.16)),'f4');kk=.5+q/WIPE[1]*.5
        if kk<1: trunk(b,kk)
        return b
    if k=='title':
        q=t-HIT;aw=PD-HIT-1.05;v=K(q,[(-.6,0),(0,.1),(.6,.7),(aw,2.2),(aw+1.05,17.5)]);zz=K(q,[(-.6,0),(aw,.15),(aw+1.05,5.3)]);e=A([24.9,29.3+v,2.55+zz]);a=A([24.9,44+v*1.2,4.72+zz*.75]);f=1.+1.9*math.exp(-max(0,q)*7)*(q>=0);on=1. if q>=0 else .16;cu=1-sm((q-aw-.62)/.40);I=f*on*cu
        x=X_.title(t,(24.9,43.5,7.9),1.72,HIT,HIT+aw+.10,max(I,.5*cu));b.update(eye=tuple(e+hand(t,6,.012)+A([.10,0,.05])*(math.exp(-q*5)*math.sin(q*70) if q>=0 else 0)),at=tuple(a),fov=44+6*math.exp(-max(0,q)*6)*(q>=0),static=['wood2','fern'],actors=dict(it=it(t,37.4,24.9,cu)) if q>=0 and q<aw+.35 else {},extra=np.array(x,'f4').reshape(-1,10),lights=[dict(p=(24.9,45.5,9.2),at=(24.9,30,1.5),c=(3.6*I,3.0*I,2.4*I),cone=(62,34),near=1.5,far=60,shaft=.045,fall=.006),dict(MOON,c=tuple(A(MOON['c'])*.35*cu*on))],focus=9.5+4*max(0,1-abs(q)),ap=.03,rim=tuple(A((1.6,1.35,1.1))*I),amb=tuple(A(NIGHT['amb'])*cu*on),fogc=tuple(A(NIGHT['fogc'])*cu*on),expo=1.25);b['sky']={k_:tuple(A(v_)*cu*on) if k_!='stars' and k_!='moon' else (v_*cu*on if k_=='stars' else v_) for k_,v_ in b['sky'].items()};return b
    n,col=number(t);RIM=dict(MOON);fill=lambda x,c=1.:dict(p=(x,30.6,3.0),at=(x,34.2,3.4),c=(.42*c,.5*c,.68*c),cone=(50,30))
    if k=='over': b.update(eye=tuple(A([25.35-.14*(t-20.6),38.1-.24*(t-20.6),3.72])+hand(t,5,.015)),at=(24.95,31.4,4.06),fov=35,actors=o,lights=[dict(MOON,p=(30,8,28),at=(24.5,36,2)),nlamp(t),ll],focus=6.6,sky=dict(NIGHT['sky'],moon=(.22,-.93,.44)));b['extra']=np.array(sign(NP,.34,n,(-1,0,0),col)+lampglow(L)+halo(NP,b['eye'],1.5,A(col)*.10),'f4');return b
    if k in('eli','eli2'):
        u=t-(22.86 if k=='eli' else 26.62);h=S_.act['eli'][0];h.build(o['eli']);e=A([23.35,31.75,3.30]) if k=='eli' else A([24.95,31.75+.13*u,3.18]);b.update(eye=tuple(e+A([.03*u,.05*u,0])+hand(t,7,.012)),at=(24.28 if k=='eli' else 24.30,34.1,3.42),fov=30-(.75*u if k=='eli2' else .4*u),actors=o,lights=[RIM,ll,nlamp(t,1.5),fill(23.2)],focus=float(np.linalg.norm(h.at['eye']-e-A([.03*u,.05*u,0]))),ap=.03);b['extra']=np.array(lampglow(L)+halo(L+[0,0,-.18],b['eye'],.6,(.8,.4,.14)),'f4');return b
    if k in('noah','noah2'):
        u=t-(25.42 if k=='noah' else 31.34);h=S_.act['noah'][0];h.build(o['noah']);e=A([26.35,31.9,3.36]) if k=='noah' else A([26.05,31.75,3.25]);e=e+A([-.05*u,.03*u,0]);b.update(eye=tuple(e+hand(t,8,.012)),at=(25.60 if k=='noah' else 25.42,34.4,3.46),fov=30-.6*u,actors=o,lights=[RIM,ll,nlamp(t,1.5),fill(26.6)],focus=float(np.linalg.norm(h.at['eye']-e)),ap=.03);b['extra']=np.array(lampglow(L)+halo(L+[0,0,-.18],b['eye'],.6,(.8,.4,.14)),'f4')
        if k=='noah2': g=sg(t,33.55,33.95);b['actors']=dict(o,it=it(t,50.,24.92,1.1*g))
        return b
    if k=='num': u=t-34.98;b.update(eye=tuple(NP+A([-.80+.24*u,2.05-.10*u,.12])+hand(t,9,.01)),at=tuple(NP+A([.02,0,.05])),fov=36,actors={},static=['wood','fern'],off={},lights=[dict(MOON,p=(30,8,28),at=(24.5,36,2)),nlamp(t)],focus=2.0,ap=.03,sky=dict(NIGHT['sky'],moon=(.22,-.93,.44)));b['extra']=np.array(sign(NP,.20,n,(-1,0,0),col)+halo(NP,b['eye'],.9,A(col)*.07),'f4');return b
    if k=='two': u=t-36.95;dk=1-.72*sg(t,38.9,40.3);ll['c']=tuple(A(ll['c'])*dk);y=50-1.2*sg(t,37,40.4)*0;b.update(eye=tuple(A([24.92,30.7+.42*u,3.36])+hand(t,10,.012)),at=(24.92,44,3.30),fov=30-1.1*u,actors=dict(o,it=it(t,50.,24.92,1.25)),lights=[dict(RIM,c=tuple(A(MOON['c'])*(.55+.45*dk))),ll,nlamp(t,1.1*dk)],focus=float(K(t,[(36.9,3.6),(37.4,3.6),(38.4,17.)])),ap=.028);b['extra']=np.array(lampglow(L)+halo(L+[0,0,-.18],b['eye'],.6,A((.8,.4,.14))*dk),'f4');return b
def setup(w,h):
    global S_;s=S_=gl.Stage(w,h);s._sg={}
    def sg_(i,txt):
        if s._sg.get(i,(None,))[0]!=txt:
            if i in s._sg: s.ax[i].release()
            a=pics.sign(txt,16);s._sg[i]=(txt,a.shape[1]/a.shape[0]);s.ax[i]=s.pic(a)
        return s._sg[i][1]
    s.sg=sg_;s.room=Z.room('map');s.static('room_map',np.concatenate(s.room[0]));s.static('table',np.concatenate(Z.table()));land(s);wood(s)
    s.blocks();s.chart=pics.chart();[s.actor(C.Actor(k)) for k in('eli','noah','it')];X_.F=sys.modules[__name__];X_.build(s);return s
def frame(t,n):
    s=S_;X=[];tr=[];S0={};dv=AT['land']
    if dv<=t<dv+.30: tr=[('desk',1-(t-dv)/.30)]
    a0,cut=next((a,b) for a,b,_ in CUTS if a<=t<b)
    if a0<HIT<cut: a0,cut=(a0,HIT) if t<HIT-1e-3 else (HIT,cut)
    for i in range(n):
        q=t+((i+.5)/n-.5)*.5/FPS;f=tr[0][0] if tr and (i*.618034)%1<tr[0][1] else None
        q=min(max(q,a0),cut-1e-4);sc=scene(q,f);k_=f or 0
        if k_ not in S0: S0[k_]=scene(min(max(t,a0),cut-1e-4),f)
        for l,m in zip(sc['lights'],S0[k_]['lights']): l['p'],l['at']=m['p'],m['at']                      # one shadow for the whole picture
        sc['soff']=S0[k_].get('off',{})
        if 'room_map' in sc['static']:
            w=sc.get('chart','#')
            if s._sg.get(0,('',))[0]!=w: s.ax[0].release();s.ax[0]=s.pic(s.chart2 if w=='##' else s.chart);s._sg[0]=(w,1)
        a=i*2.39996;r=sc['ap']*((((i*7)%n)+.5)/n)**.5;sc.update(lens=(r*math.cos(a),r*math.sin(a)),jx=(i*.618034)%1-.5,jy=(i*.414214)%1-.5,jit=i*.37);yield sc
def picture(t,n):
    if next(k for a,b,k in CUTS if a<=t<b) in('over','two','num'): n=int(n*1.6)
    if any(-.16<t-c<.22 for c,_ in TURN+[(X_.t_('pe','enchanted')-.42,1)]) or HIT-.5<t<HIT+.1 or PD-.6<t<PD: n=int(n*2.2)
    s=S_;c=s.c;import moderngl;s.af.clear();ex=1.;m=n
    for sc in frame(t,n):
        s.shot(sc);ex=sc['expo'];s.af.use();c.disable(moderngl.DEPTH_TEST);c.enable(moderngl.BLEND);c.blend_func=(moderngl.ONE,moderngl.ONE);s.col.use(1);s.p['d']['a'].value=1;s.p['d']['k'].value=1/m;s.q['d'].render(moderngl.TRIANGLE_STRIP);c.disable(moderngl.BLEND)
    x=np.frombuffer(s.at.read(),'f4').reshape(s.h,s.w,4)[::-1,:,:3].copy();ex*=sm(t/.45) if t<.45 else 1;ex*=1-sg(t,END-.30,END-.05);return gl.grade(x,seed=int(round(t*FPS)),expo=ex)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='sheet':
        a,b,d=map(float,sys.argv[2:5]);setup(640,360);o=[]
        for t in np.arange(a,b,d): t0=time.time();o.append(picture(round(t*FPS)/FPS,8));print(round(t,2),round(time.time()-t0,1),flush=True)
        while len(o)%4: o.append(o[-1]*0)
        Image.fromarray(np.vstack([np.hstack(o[i:i+4]) for i in range(0,len(o),4)])).save(sys.argv[5])
    if m=='still': setup(1920,1080);[Image.fromarray(picture(float(t),int(os.environ.get('N',24)))).save(f"{sys.argv[2]}_{float(t):05.2f}.png") for t in sys.argv[3:]]
    if m=='part':
        i,n=int(sys.argv[2]),int(sys.argv[3]);setup(1920,1080);tot=int(END*FPS);O=H/'out/fr';O.mkdir(exist_ok=True)
        for k in range(i,tot,n):
            p=O/f'{k:05d}.jpg'
            if not p.exists(): t0=time.time();Image.fromarray(picture(k/FPS,int(os.environ.get('N',16)))).save(H/f'out/t{i}.jpg',quality=97,subsampling=0);os.replace(H/f'out/t{i}.jpg',p);print(k,round(time.time()-t0,1),flush=True)
