"""three short pieces in the new style.  demo.py sheet CLIP t0 t1 n | render CLIP | join"""
from flow import *
import subprocess,multiprocessing as mp
PAPER=MC/'item/paper.png';PI=math.pi
def camspace(V,p): B=V[:3,:3];return B.T@(np.array(p,float)-V[:3,3])
def facing(V): B=V[:3,:3].T;return np.stack([B[:,0],-B[:,2]*1.,B[:,1]],1)      # an item's own axes (across, through, up) turned to the camera
_W={}
def W(g,n):
    k=(id(g),n)
    if k not in _W: _W[k]=World(g,n)
    return _W[k]
def screen(g,a):
    k=(id(g),'scr');h,w=a.shape[:2]
    if k not in _W: t=g.x.texture((w,h),4,dtype='f2');t.repeat_x=t.repeat_y=False;_W[k]=t
    t=_W[k];t.write(np.ascontiguousarray(np.dstack([np.clip(a,0,60),np.ones((h,w,1),np.float32)]).astype(np.float16)).tobytes());t.build_mipmaps();t.filter=(R3.mg.LINEAR_MIPMAP_LINEAR,R3.mg.LINEAR);t.anisotropy=8.;return t
# ───────────── 1  the introduction
P1=Path3([(-.4,(-8,-17,1.9),(1,20,4.),2.),(.7,(-4.2,-9.5,2.2),(.6,20,4.8),1.),(2.2,(-1.4,-4,2.7),(.2,22,4.9),0),(4.6,(.6,-1,3.1),(0,22,5.0),0)])
SC=(0,3.434,1.72);Lz=.60;Y0=SC[1]-.96/(18/28)*Lz
P2=Path3([(1.3,(0,Y0,1.72),SC,0,Lz),(1.85,(0,Y0,1.72),SC,0,Lz),(2.45,(.34,1.75,2.32),(.02,3.4,1.78),0,.82),(3.3,(1.25,-1.15,2.62),(-.04,2.7,1.92),0,1.),(5.4,(1.55,-1.75,2.62),(-.06,2.7,1.98),0,1.03)],.09)
P3=Path3([(4.3,(0,-15,92),(0,9.4,0),6),(5.1,(0,-16,86),(0,9.4,0),4),(6.2,(-13,-33,42),(0,10,2),0),(7.3,(-20,-45,20),(2,14,8),-1.),(8.2,(-18.5,-47,16),(2.5,14,11.5),0),(10.2,(-11.5,-50.5,12.5),(5,14,13),0)],.12)
CUT=4.95
def spin(a,b,c): return AC.rot(a,b,c)
def away(z,V,n):
    """from filling the picture to its place in the world, getting smaller by the same share every moment"""
    e=V[:3,:3].T@-V[:3,3];q=np.array(n,float)-e;D=np.linalg.norm(q);f=camspace(V,(0,0,-1.))-e;h=lerp(f,q/D,z);return e+h/np.linalg.norm(h)*math.exp(lerp(math.log(.25),math.log(D),z))
def intro(g,t):
    if t<CUT:
        d=W(g,'day');a=None
        if t<2.9 or True: a=d.shot(P1,t,words(g,'March 4, 2023',(1.0,21,3.55),1.7,t-.15,expo=d.x,gap=.04,dur=.8),focus=20)
        if t<1.75: return a
        r=W(g,'den');tx=screen(g,a);I=[dict(kind=4,o=SC,x=(.9615,0,0),y=(0,0,.541),tex=tx,mul=(lerp(1,.62,smooth(seg(t,1.9,2.9))),)*3)]
        I+=words(g,'Minecraft Earth Map',(0,3.92,2.84),.30,t-2.75,expo=r.x,gap=.03,dur=.7)+words(g,'a Discord server',(0,3.90,2.56),.105,t-3.15,'ui',expo=r.x,gap=.012,dur=.5)
        b=.012*math.sin(t*3);ty=lambda s:-.95+.05*max(0,math.sin(t*17+s));P=player('PlayerOne',(0,2.02,.0),PI+.02,{'rl':(-1.5,0,.08),'ll':(-1.5,0,-.08),'ra':(ty(0),0,-.16),'la':(ty(2),0,.16),'head':(-.04+b,0,-.10*smooth(seg(t,3.2,4.)))})
        V,e,_=P2.view(t);o=[];L=[((.35,-.9,.75),(1.15,.74,.42),.20),((0,1,.12),(.75,.98,1.3),.06)]
        if t>3.35:                                                             # the sheet comes out of the screen and keeps coming
            q=seg(t,3.42,CUT);z=smooth(q/1.13);p0=np.array([.0,3.30,1.74]);p1=camspace(V,(0,0,-.25));m=(p0+p1)/2+np.array([-.75,0,.42]);p=(1-z)**2*p0+2*z*(1-z)*m+z*z*p1;k=lerp(.10,1.,z**1.3);B=facing(V)@spin(1.2*(1-z),(1-z)*2.6,(1-z)*-3.4);o=[(turn(item(PAPER),B,p,k),lerpL(z,r.x*.75),z>.25)]
        return r.shot(P2,t,I,P,2.2,0.,o,L=L,g0=(2.5,2.4,2.3),g1=(2.6,)*3)
    w=W(g,'pent');V,e,_=P3.view(t);u=t-CUT;I=[];O=[];N=[(0,10,4.)]+[(7.*math.cos(i*2*PI/9),10+7.*math.sin(i*2*PI/9),1.6) for i in range(9)]
    for i,n in enumerate(N):
        s=u-.74-.035*i if i else u
        if s<0: continue
        if i==0: z=smooth(seg(s,-.22,1.35));p=away(z,V,n)
        else: z=out(seg(s,0,1.5),3);t0=CUT+.74+.035*i;p=lerp(away(smooth(seg(t0-CUT,-.22,1.35)),P3.view(t0)[0],N[0]),np.array(n),z)
        k=lerp(1.,3.4,z if i==0 else 1.);a=(u*2.1+i)*min(1,u*1.4)*(1-.8*seg(u,1.2,3.));B=facing(V)@spin(a*.5,a*.35,a) if i==0 else spin(-1.2+.35*math.sin(u*2+i),.3*math.cos(u*2.3+i),i+u*.9)
        O+=turn(item(PAPER),B,p,k*(1. if i==0 else lerp(.5,1.,z)))
    I+=ink(words(g,'The Minecraft Leak',(16.5,55,13.2),8.8,t-6.75,yaw=-.34,expo=w.x,gap=.05,dur=1.1),e,'pent')
    return w.shot(P3,t,I,(),60,0.,[(O,lerpL(1-seg(u,0,.6),w.x),False)],vis=None)
def lerpL(z,x):
    """light on the sheet: whatever it flies through, it is plain white when it fills the picture"""
    f=lambda a,b:tuple(lerp(np.array(a),np.array(b),smooth(z)));return [((.35,-.6,.6),f((.85,.70,.55),(0,0,0)),.45),((0,0,1),f((.35,.40,.5),(1.32/x,)*3),lerp(.8,1.,smooth(z)))]
# ───────────── 2  in the middle of a film: a jet, a cloud, a chest
Q1=Path3([(-.4,(-1,-19,2.6),(1,20,5.5),0),(.6,(0,-14,3.0),(1.5,20,8),0),(1.35,(1.5,-6,5.5),(5,24,15),5),(2.05,(5,9,20),(12,46,38),11),(2.9,(13,34,56),(24,80,80),8)],.12)
C0=2.5
Q2=Path3([(2.1,(9,-40,64),(3,-4,16),-9),(2.75,(8,-34,44),(2,2,10),-7),(3.6,(4,-13,14),(0,12,2.6),-4),(4.4,(-1.9,2.2,3.4),(0,14,2.7),0),(5.3,(-1.3,5.0,2.6),(0,14,3.05),0),(7.4,(1.1,6.0,2.3),(.05,14,3.2),0)],.12)
def jetpos(t): y=-58+78*t;return np.array([1.5+3.2*max(0,t-.6)**2,y,9.5+15*max(0,t-.75)**2.0])
Q1=Follow(Q1,lambda t:jetpos(t)+np.array([0,2,-1.5]),(.85,1.45,2.0,2.5),.92)
def cloudy(a,k,c): return a*(1-k)+np.float32(c)*k
_cl={}
def cloud(seed,n=5):
    if seed not in _cl:
        r=np.random.default_rng(seed);B={}
        for _ in range(9): x,y,z=r.integers(-n,n,3)*np.array([1,1,.4]);a,b,c=r.integers(2,5),r.integers(2,5),2;[B.__setitem__((int(x)+i,int(y)+j,int(z)+l),'white_concrete') for i in range(a) for j in range(b) for l in range(c)]
        _cl[seed]=blocks(B)
    return _cl[seed]
def sky(g,t):
    if t<C0:
        w=W(g,'mesa');p=jetpos(t);q=jetpos(t+.03)-p;pit=math.atan2(q[2],q[1]);J,F=jet();bk=.42*smooth(seg(t,.7,1.6));B=AC.rot(pit,0,-math.atan2(q[0],q[1])*.8)@AC.rot(0,bk,0);V,e,_=Q1.view(t);c=Q1.at(C0+.05)
        O=[(turn(J,B,p,1.15),None,False)]
        a=w.shot(Q1,t,words(g,'The war in Ukraine',(1.6,28,4.7),2.0,t-.1,expo=w.x,gap=.03,dur=.8),(),30,0.,O);
        f=w.lay(a,(turn(F,B,p,1.15),[((0,0,1),(3.,1.7,.7),1.),((0,0,1),(0,0,0),1.)],False),w.M,w.e,w.L,w.D)
        
        if t>.9:
            c=Q1.at(2.52);v=Q1.at(2.32);dr=(v[3:6]-v[:3]);dr/=np.linalg.norm(dr);WL=[((.5,-.6,.6),(1.1,.95,.80),.3),((0,0,1),(1.5,1.55,1.7),.95)]
            f=w.lay(f,(turn(cloud(1),np.eye(3),c[:3]+dr*9,3.2)+turn(cloud(2),np.eye(3),c[:3]+dr*30+np.array([-26,4,-4]),3.)+turn(cloud(3),np.eye(3),c[:3]+dr*34+np.array([24,6,3]),3.4),WL,False),w.M,w.e,w.L,w.D)
        return cloudy(f,smooth(seg(t,2.2,2.5)),(2.1,2.15,2.25))
    w=W(g,'night');I=[shade(g,0,14,1,.85,.6)]+words(g,'10 documents',(0,18.5,2.35),1.12,t-4.35,expo=w.x,gap=.05,dur=.8,bright=.85);o=out(seg(t,4.25,4.95),3)*1.75;P=chest(o,(0,14,1.),0.);O=[]
    for i in range(10):
        s=t-4.5-.05*i
        if s<=0: continue
        z=out(s/1.2,4);an=lerp(.16,PI-.16,(i+.5)/10);end=np.array([-3.35*math.cos(an),14.6+.5*math.sin(i*2.1),3.55+1.35*math.sin(an)+.05*math.sin(t*1.6+i)]);st=np.array([0,14,1.5]);mid=np.array([end[0]*.25,14,3.2]);p=(1-z)**2*st+2*z*(1-z)*mid+z*z*end;P+=turn(item(PAPER),AC.rot(.12*math.sin(t+i),.10*math.sin(t*1.3+i*2)+(1-z)*4,.22*math.sin(i*1.7)+(1-z)*6),p,lerp(.2,.62,z))
    L=[((-.4,-.75,.55),(.62,.52,.38),.3),((0,0,1),(.16,.20,.34),.8)]
    a=w.shot(Q2,t,I,P,12,0.,L=L,g0=(1.25,)*3);k=(1-smooth(seg(t,C0+.05,C0+.95)))**2;u=seg(t,C0-.06,C0+.6);return cloudy(a,k,np.exp(lerp(np.log([2.1,2.15,2.25]),np.log([.16,.20,.34]),smooth(u))))
# ───────────── 3  in the middle of a film: one sheet, two players, a portal
GA=np.array([0,24.,3.5]);SH=np.array([0,-30.,0]);TH=1.50;TP=2.95;TC=4.20
P0,PB=np.array([0,6,1.]),np.array([-.15,10,1.])
JT=lambda t:{'ra':(lerp(lerp(.25,1.1,smooth(seg(t,.95,1.34))),-2.5,out(seg(t,1.34,1.54),2))*(1-smooth(seg(t,1.8,2.3))),0,0),'la':(-.18+.05*math.sin(t*2),0,0),'rl':(.20*smooth(seg(t,1.0,1.45)),0,0),'ll':(-.24*smooth(seg(t,1.0,1.45)),0,0),'head':(.05,0,.12*math.sin(t*1.1))}
JC=lambda t:{'ra':(lerp(-.1,-2.25,smooth(seg(t,TC-.66,TC-.1)))+.75*smooth(seg(t,TC+.1,TC+.8)),0,-.1),'la':(-.12,0,0),'rl':(.05,0,0),'ll':(-.05,0,0),'head':(lerp(-.22,.16,smooth(seg(t,TC,TC+.6))),0,-.12*smooth(seg(t,TC+.2,TC+.9)))}
def sheetpos(t):
    """in the first world's own space all the way"""
    if t<TH: return hand(P0,PI,JT(t))+np.array([0,.06,.06])
    a=hand(P0,PI,JT(TH))+np.array([0,.06,.06]);b=GA+np.array([0,.0,.1]);c=hand(PB,0,JC(TC))-SH+np.array([0,-.08,.10])
    if t<TP: q=(t-TH)/(TP-TH);q=.45*q+.55*q**1.6;p=lerp(a,b,q);p[2]+=.75*math.sin(PI*q);return p
    if t<TC: q=(t-TP)/(TC-TP);q=1-(1-q)**1.15;p=lerp(b,c,q);p[2]+=.35*math.sin(PI*q);p[0]+=.25*math.sin(PI*q)**2;return p
    return hand(PB,0,JC(t))-SH+np.array([0,-.08,.10])
def sheet3(t):
    u=(t-TH);k=.52 if t<TH else lerp(.52,.72,smooth(seg(t,TH,TH+.6)))*lerp(1,.80,smooth(seg(t,TC-.56,TC)))
    if t<TH: B=AC.rot(-.2,0,PI)
    elif t<TC: e=smooth(seg(t,TC-.56,TC));B=AC.rot(-.9*(1-e)+.5*math.sin(u*5)*(1-e),(1-e)*u*5.2,(1-e)*.6*math.sin(u*4))
    else: B=AC.rot(-.12,.06,0)
    return turn(item(PAPER),B,sheetpos(t),k)
KA=Path3([(-.4,(.10,7.9,2.62),(0,6,2.42),0),(.30,(.22,8.6,2.62),(0,6,2.46),0),(1.3,(.95,11.2,2.72),(.02,6,2.62),0),(1.9,(1.4,11.8,2.75),(.02,6,2.7),0)],.12)
KB=Path3([(3.4,(.7,32.4,3.0),(.0,40,2.7),0),(4.3,(.75,35.5,2.72),(-.10,40,2.78),0),(5.2,(.38,35.75,2.6),(-.12,40,2.95),0),(7.4,(-.5,36.0,2.45),(-.05,40,3.05),0)],.12)
class Ride:
    """flies with the sheet: beside the player, round the sheet while it leaves the hand, behind it through the portal, then lets it go"""
    def raw(s,t):
        p=sheetpos(t);k=smooth(seg(t,TH-.45,TH+1.0));an=lerp(.18,PI,k);r=lerp(4.6,2.5,smooth(seg(t,TH-.2,TH+.7)));e=p+np.array([r*.72*math.sin(an),r*math.cos(an),lerp(-.2,.12,k)]);A=np.array([*e,*(p+np.array([0,lerp(0,2.2,k),0])),3.5*math.sin(PI*k),1.])
        a,b=KA.at(t),KB.at(t);A=lerp(a,A,smooth(seg(t,TH-.35,TH+.25)));return lerp(A,b,smooth(seg(t,TP+.3,TC+.2)))
    def __init__(s):
        s.t0,s.dt=-.6,1/120;s.X=gaussian_filter1d(np.array([s.raw(s.t0+i*s.dt) for i in range(int(8.4/s.dt))]),.075/s.dt,axis=0,mode='nearest')
    at=Path3.at;view=Path3.view
class Shift:
    def __init__(s,p,d): s.p,s.d=p,d
    def at(s,t): a=s.p.at(t).copy();a[:3]+=s.d;a[3:6]+=s.d;return a
    view=Path3.view
K1=Ride();K2=Shift(K1,SH);CROSS=next(t/480 for t in range(480,4000) if K1.at(t/480)[1]>=GA[1]-.06)
PL=[((.35,-.6,.6),(.75,.70,.62),.45),((0,0,1),(.55,.58,.62),.85)]
def carry(g,t):
    if t<CROSS:
        w=W(g,'nether');sw=dict(kind=0,o=GA,x=(1,0,0),y=(0,0,1.5),tex=swirl(g,t),gain=0.,back=2.2,a=1.,dw=0)
        I=words(g,'WowMao',(-.75,-3.2,2.75),1.35,t-.12,yaw=PI,expo=w.x,gap=.06,dur=.8)+words(g,'March 1, 2023',(1.35,-3.1,2.08),.40,t-.42,'ui',yaw=PI,expo=w.x,gap=.02,dur=.6)+[shade(g,0,6,1,.62,.5)]
        a=w.shot(K1,t,I+([sw] if t>1.5 else []),player('PlayerOne',P0,PI,JT(t))+(turn(gate(),np.eye(3),GA) if t>1.5 else []),6,0.,depth=True);M,e,D=w.M,w.e,w.D
        if t>1.5:
            m=window(M,GA,1.,1.5,g.w,g.h);b=beyond(g,t);vis=lerp(.75,.0,smooth(seg(t,2.1,2.85)));b=lerp(b,a,vis);a=a*(1-m)+b*m
        if t<TP: a=w.lay(a,(sheet3(t),PL,False),M,e,w.L,D)
        return a
    return beyond(g,t)
def beyond(g,t):
    w=W(g,'desert');I=words(g,'Minecraft Earth Map',(-.3,17.5,3.35),.80,t-TC-.05,col=(16,24,34),bright=.2,expo=w.x,gap=.035,dur=.8)+words(g,'March 4, 2023',(-3.55,17.4,2.72),.34,t-TC-.4,'ui',col=(16,24,34),bright=.2,expo=w.x,gap=.02,dur=.6)+[shade(g,PB[0],PB[1],1,.62,.42)];P=player('PlayerTwo',PB,0,JC(t));O=[]
    if t>=TP: s=[(p,np.hstack([v[:,:3]+np.float32(SH),v[:,3:]])) for p,v in sheet3(t)];O=[(s,PL,False)] if t<TC else [];P+=[] if t<TC else s
    return w.shot(K2,t,I,P,6,0.,O)
CL=dict(intro=(intro,9.5),sky=(sky,7.2),carry=(carry,7.2))
def frames(a):
    c,L,ss,crf=a;g=R3.GL(1920*ss//2,1080*ss//2);f,_=CL[c];O=H_/f'out/{c}';O.mkdir(parents=True,exist_ok=True)
    for n in L: cv2.imwrite(str(O/f'{n:04d}.jpg'),film(f(g,n/FPS),n),[1,97])
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        c=sys.argv[2];t0,t1,n=float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]);T=np.linspace(t0,t1,n)
        def one(T):
            g=R3.GL(960,540);o=[]
            for t in T: b=film(CL[c][0](g,t),int(t*24),960,540);b=cv2.resize(b,(640,360),interpolation=cv2.INTER_AREA);cv2.putText(b,f'{t:.2f}',(6,20),0,.6,(0,0,255),2);o.append((t,b))
            return o
        with mp.get_context('fork').Pool(4) as p: I=[b for _,b in sorted(sum(p.map(one,[T[i::4] for i in range(4)]),[]),key=lambda q:q[0])]
        while len(I)%4: I.append(I[0]*0)
        cv2.imwrite(sys.argv[6],np.vstack([np.hstack(I[i:i+4]) for i in range(0,len(I),4)]))
    elif sys.argv[1]=='render':
        c,ss=sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 2;N=list(range(int(sys.argv[4]) if len(sys.argv)>4 else 0,int(sys.argv[5]) if len(sys.argv)>5 else int(CL[c][1]*FPS)))
        with mp.get_context('fork').Pool(4) as p: p.map(frames,[(c,N[i::4],ss,16) for i in range(4)])
