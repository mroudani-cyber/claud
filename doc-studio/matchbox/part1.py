"""the opening, about two and a half minutes.  part1.py sheet t0 t1 n OUT [cols] | render ss from to"""
from kitmb import *
from cues import C,END,at
S=lambda k,d=0.:C[k][0]+d
E=lambda k,d=0.:C[k][1]+d
def cap(g,w,txt,c,wd,yaw,t,size=.03):
    """whose recording this is, under the picture"""
    ux=np.array([math.cos(yaw),math.sin(yaw),0]);k=size*wd;n=np.array([math.sin(yaw),-math.cos(yaw),0]);return words(g,txt,np.array(c,float)-np.array([0,0,wd*9/32+k*1.9])-ux*wd/2+n*.02,k,t,'ui',yaw=yaw,expo=w.x,gap=.008,dur=.4,mode='near',align=-.5)
def toward(c,e): return math.atan2(e[0]-c[0],-(e[1]-c[1]))
# ───────────── A  the museum
G=np.array([0,-24.,0]);LP=np.array([-21.,11,0]);RP=np.array([21.,11,0]);PE=(9.,21.,4.6);PEw=9.;a2,a3,a4,a5,a6,a7=[S(k) for k in('a2','a3','a4','a5','a6','a7')]
_ly=toward(PE,(13.5,8,0));_n=np.array([math.sin(_ly),-math.cos(_ly),0]);INP=np.array(PE)+_n*(PEw*9/32/(18/28))
AEND=E('a7',.35)
PA=Path3([(-.5,(0,-63,2.0),(0,-20,2.5),0),(S('a1',2.1),(0,-40,2.),(0,-10,4.5),0),(S('a1',3.7),(-3.4,-27.5,2.7),(-1,4,12.),-2),(a2-.3,(-2.5,-28.,8.),(0,2,13),-1),(a2+1.7,(-3.4,-32,19.5),(-1.5,-8,0),0),(E('a2'),(-2.4,-31.5,18.),(-1.5,-8.5,0),0),
 (a3+.75,(-2.6,-19.6,2.3),(0,-24,1.5),1),(E('a3'),(1.9,-20.4,1.75),(0,-24,1.55),0),(a4+1.0,(3.2,-27.6,2.5),(-.2,-14,1.9),0),(E('a4'),(2.9,-28.4,2.5),(1.2,-10,2.3),0),(a5-.15,(-13.5,-8,3.2),(-20,10,2.),2),(a5+.8,(-18.2,4.4,2.2),(-19.0,12,2.2),0),(E('a5',.55),(-17.8,4.9,2.1),(-18.8,12,2.2),0),
 (a6-.1,(0,13.2,3.2),(14,13,2.4),-3),(a6+.75,(17.0,4.6,2.2),(19.0,12,2.2),0),(E('a6',.35),(17.3,5.0,2.1),(18.9,12,2.2),0),(a7+1.3,(14.,8.6,3.4),PE,0),(AEND-1.9,INP+_n*2.2+[0,0,.05],PE,0),(AEND-.35,INP,PE,0),(AEND+.5,INP,PE,0)],.13)
def museum(g,t):
    w=W(g,'museum');x=w.x;I=[];P=[];e=PA.at(t)[:3]
    if t<a4+2: I+=words(g,'Round six',(2,24,23.),4.6,t-S('a1',2.3),expo=x,gap=.05,dur=1.)
    if a2-.5<t<a3+1: I+=words(g,'3 players left',(-3.2,-13.4,.06),1.7,t-a2-.9,flat=True,expo=x,gap=.03,dur=.7,mode='near')
    if a3-.5<t<a4+1: I+=words(g,'Same skin, no names',(.75,-33.,2.9),.64,t-a3-1.25,yaw=PI,expo=x,gap=.025,dur=.7)
    if a4-.5<t<a5+.5: I+=words(g,'“Whoever has an arrow',(1.9,-17,1.24),.52,t-a4-2.2,expo=x,gap=.02,dur=.6)+words(g,'should load their crossbow”',(1.9,-17,.46),.52,t-a4-2.8,expo=x,gap=.02,dur=.6)+words(g,'Gecko, round five',(1.9,-17,.10),.2,t-a4-3.4,'ui',expo=x,gap=.01,dur=.5)
    JG=IDLE(t);P+=player('Steve',G,PI,JG)+held(IT/'oak_sign.png',G,PI,JG)
    pl=a5-.1;q=smooth(seg(t,pl+1.15,pl+1.5));lp=seg(t,pl,pl+1.15);J=AIM(q) if t>pl else IDLE(t,1);LY=-.35
    if t>pl and q<1: J={**J,'ra':(lerp(J['ra'][0],-.95,smooth(lp*3)*(1-q)),0,J['ra'][2]),'la':(lerp(J['la'][0],-.75,smooth(lp*3)*(1-q)),0,lerp(J['la'][2],-.35,1-q))}
    P+=player('Steve',LP,LY,J)+crossbow(LP,LY,J,q if t>pl else 0,lp>=1,None if lp<=0 or lp>=1 else int(lp*2.99))
    JR=IDLE(t*.8,2.);RY=.30;P+=player('Steve',RP,RY,JR)+crossbow(RP,RY,JR,0)
    I+=[shade(g,*p,.6,.6) for p in(G,LP,RP)]
    for nme,p,k,cx,txt,ct in(('left',LP,a5,(3.5,2.6),'Left: loads','MATCHBOX round six, 8:31'),('right',RP,a6,(-3.5,2.6),'Right: does not load','MATCHBOX round six, 8:31')):
        if k-1.2<t<a7-.1:
            c=np.array([p[0]+cx[0],p[1]+cx[1],2.55]);ee=PA.at(k+1.0)[:3];y=toward(c,ee);z=out(seg(t,k-.35,k+.45),4)*(1-smooth(seg(t,a7-.55,a7-.12)));I+=panel(g,clip(g,nme,3.4+t-a5 if nme=='left' else 5.2+t-a6),c,4.6,y,z)+(cap(g,w,ct,c,4.6,y,t-k-.4) if z>.9 else [])
            I+=words(g,txt,c+np.array([0,0,1.52]),.42,min(t-k-.35,(a7-.1-t)*1.5),yaw=y,expo=x,gap=.02,dur=.6)
    if t>a7-.4: I+=panel(g,clip(g,'end',t-AEND+11.75),PE,PEw,_ly,out(seg(t,a7-.2,a7+.7),4),rim=.07)+(cap(g,w,'MATCHBOX round six, 10:12',PE,PEw,_ly,t-a7-.7) if t<AEND-.6 else [])
    return w.shot(PA,t,I,P,8,0.,g0=(1.25,)*3,g1=(1.15,)*3)
# ───────────── B  the other film, on a screen; then through it to the title
b1,q1,b2,b3=S('b1'),S('q1'),S('b2'),S('b3');Lz=.60;SR=(0,3.434,1.72);YF=SR[1]-.96/(18/28)*Lz;THRU=E('b3',-.25);BEND=S('c1',-.35)
PB_=Path3([(AEND-.4,(0,YF,1.72),SR,0,Lz),(b1-1.1,(0,YF,1.72),SR,0,Lz),(b1+.5,(1.25,.35,2.25),(.0,3.4,2.0),1.5,1.),(b1+4.,(.35,-.35,2.35),(0,3.4,2.02),0,1.),(E('b1'),(-1.35,.55,1.9),(0,3.4,1.98),-1.5,1.),(q1+.8,(-.35,1.42,1.80),(0,3.4,1.75),0,1.),(E('q1',.1),(.28,1.30,1.74),(0,3.4,1.74),0,1.),(b2+1.,(1.05,.75,1.75),(.03,3.4,1.90),1,1.),(E('b2'),(-.75,.55,2.2),(.02,3.4,1.93),-1,1.),(b3+1.5,(-.25,1.15,1.95),(0,3.4,1.86),0,.95),(THRU,(0,YF,1.72),SR,0,Lz),(THRU+.3,(0,YF,1.72),SR,0,Lz)],.10)
TT=np.array([22.6,4.9,0]);PT=Path3([(b2,(4,16,5.5),(18,11,2),0),(b3+.8,(6,17,4.2),(20,11,1.8),0),(THRU,(12.6,17.4,2.3),(21.6,9.6,2.0),0),(THRU+1.6,(16.4,16.0,1.6),(21.2,7.4,2.3),0),(BEND-.35,(17.4,15.3,1.7),(21.6,7.0,2.5),0),(BEND+.2,(17.4,15.4,4.5),(21.6,8.0,9),0)],.12)
def title(g,t):
    w=W(g,'museum');J=IDLE(t,2.);J['head']=(.02,0,.35*smooth(seg(t,THRU+1.,THRU+2.4)));y0=toward(RP,(17.3,15.5,0));P=player('Steve',RP,y0+.25,J)+crossbow(RP,y0+.25,J,0);yw=toward(TT,(17.3,15.8,0))
    d=smooth(seg(t,THRU+.1,THRU+1.2));I=[shade(g,*RP,.6,.6)]+words(g,'The Player',TT+[0,0,3.35],1.0,t-THRU-.35,yaw=yw,expo=w.x,gap=.04,dur=.9)+words(g,'on the Right',TT+[0,0,2.02],1.0,t-THRU-.7,yaw=yw,expo=w.x,gap=.04,dur=.9)+words(g,'Matchbox, season two',TT+[1.15*math.cos(yw),1.15*math.sin(yw),1.45],.27,t-THRU-1.4,'ui',yaw=yw,expo=w.x,gap=.014,dur=.6)
    a=w.shot(PT,t,I,(),8,0.,[(P,[((-.55,.35,.6),(.95,.90,.86),.25),((0,0,1),(.30,.31,.40),.8)],False)],g0=(lerp(1.4,.55,d),)*3,g1=(lerp(1.2,.34,d),)*3);return a*(1-smooth(seg(t,BEND-.35,BEND)))
def den(g,t):
    if t>=THRU: return title(g,t)
    r=W(g,'den');x=r.x
    if t<b1-.75: tx,m=clip(g,'end',t-AEND+11.75),1.
    elif t<q1-5.8: k=3043.85-(q1-t);tx,m=clip(g,'table',max(k,3034.3)-3030),smooth(seg(t,b1-.75,b1-.1))
    elif t<b2-.1: tx,m=clip(g,'missed',5.85+t-q1),1.
    elif t<b3+.15: tx,m=clip(g,'zoom',4.0+(t-b2)*.55),1.
    else: tx,m=screen(g,title(g,t)),smooth(seg(t,b3-.05,b3+.3));r=W(g,'den')
    I=[dict(kind=4,o=SR,x=(.9615,0,0),y=(0,0,.541),tex=tx,mul=(m,)*3)];u=t-b1
    if b1-.5<t<q1+.6: I+=words(g,'51 minutes, 2 suspects',(0,3.92,2.86),.205,u-.7,expo=x,gap=.02,dur=.6)+words(g,'Wifies, Solving the M4TCHB0X Mystery 2',(0,3.90,2.60),.088,u-1.6,'ui',expo=x,gap=.007,dur=.5)
    if b2-.3<t<b3+1: I+=words(g,'The right player is not mentioned',(-.06,3.92,2.60),.145,min(t-at('b2','never'),(b3-.02-t)*2),expo=x,gap=.016,dur=.6)
    if b3-.2<t: I+=words(g,'Back to the original recordings',(-.04,3.92,2.55),.125,t-b3-.1,expo=x,gap=.012,dur=.6)
    if t>b2-.1 and t<b3+1: I=[q for q in I]
    P=[];return r.shot(PB_,t,I,P,2.2,0.,L=[((.35,-.9,.75),(1.15,.74,.42),.20),((0,1,.12),(.75,.98,1.3),.06)],g0=(2.5,2.4,2.3),g1=(2.6,)*3)
# ───────────── C  the rules: seven players on the leaves
c1,c2,c3,c4,d1,d2,d3,e1,e2,e3=[S(k) for k in('c1','c2','c3','c4','d1','d2','d3','e1','e2','e3')]
GX=[-2.7+1.06*i for i in range(7)];GY=[14.+.55*abs(i-3)*.0+(.0 if i%2 else .75) for i in range(7)];ROW=[np.array([x,y,2.]) for x,y in zip(GX,GY)];SPK,VIC,MED,SAV=1,3,5,4
WARM=[((-.4,-.7,.5),(1.6,.62,.20),.45),((0,0,1),(.62,.28,.14),.9)];GRN=[((-.4,-.7,.5),(.45,1.25,.60),.45),((0,0,1),(.22,.52,.30),.9)]
hit=at('c2','touch');dead=at('c2','dead',0,-.35)
s2=at('c4','if',1,-.15);JUMP=s2;EMP=np.array([.5+.42*.5,12.7,4.35])
PC=Path3([(BEND-.3,(.5,12,13.6),(.5,14.4,0),0),(c1+.5,(.5,7.,5.0),(.5,14,3.9),0),(E('c1'),(-.8,7.3,3.2),(.4,14.,3.9),0),(c2+1.6,(-2.9,9.9,3.3),(-1.2,14,3.75),1),(hit-.4,(-1.9,9.4,3.5),(.6,14,3.6),0),(dead,(-.6,9.3,3.2),(.9,13.8,3.3),-1),(E('c2',.2),(.2,9.4,3.3),(1.0,14,3.4),0),(c3+1.2,(5.2,9.6,3.2),(1.9,14.2,3.7),0),(E('c3'),(3.6,9.2,3.4),(1.6,14.2,3.7),0),(c4+1.2,(.4,6.8,3.6),(.5,14,4.0),0),(JUMP-.85,(.55,7.2,3.8),(.5,14,4.1),0),(JUMP-.12,(EMP[0],12.53,4.36),(EMP[0],14,4.36),6),(JUMP+.3,(EMP[0],12.55,4.36),(EMP[0],14,4.36),6)],.12)
def tag(g,w,txt,at,e,t,k=.34,z=2.25): p=np.array(at,float)+[0,0,z];return words(g,txt,p,k,t,yaw=toward(p,e),expo=w.x,gap=.02,dur=.6)
def fall(P,at,q):
    """as in the game: tips over sideways, then is gone"""
    return [(p,v) for p,v in turn(P,AC.rot(0,-math.pi/2*q,0),at,1.,at)] if q>0 else P
def rules(g,t):
    w=W(g,'green');x=w.x;e=PC.at(t)[:3];I=[];P=[];O=[]
    go=smooth(seg(t,hit-2.2,hit-.35))-smooth(seg(t,hit+1.4,hit+3.2));dq=seg(t,dead,dead+.55)
    for i,p in enumerate(ROW):
        p=p.copy();yaw=0.;J=IDLE(t,i*1.7)
        if i==SPK:
            m=go;a=np.array([ROW[VIC][0]-.55,ROW[VIC][1]-1.75,2.]);b=p.copy();mid=np.array([.0,11.7,2.]);p=(1-m)**2*b+2*m*(1-m)*mid+m*m*a;mv=0<m<1;yaw=lerp(0,2.75,smooth(seg(m,.15,.95))) if m>0 else 0
            if mv: J=walk(t)
            k=math.sin(math.pi*seg(t,hit-.10,hit+.28));J={**J,'ra':(lerp(J['ra'][0],-1.5,k),0,.1)}
        if i==VIC and t>dead+1.1: continue
        Q=player('Steve',p,yaw,J)
        if i==VIC and dq>0: Q=fall(Q,p,out(dq,2))
        I.append(shade(g,*p,.5,.55));sp=i==SPK and t>c2+.7;md=i==MED and t>c3+.3
        red=[((0,-1,.4),(1.5,.25,.2),.6),((0,0,1),(.5,.1,.1),1.)]
        if i==VIC and dq>0: O.append((Q,red,False))
        elif sp or md: z=smooth(seg(t,(c2+.7) if sp else (c3+.3),(c2+1.4) if sp else (c3+1.)));T=WARM if sp else GRN;O.append((Q,[(T[j][0],tuple(lerp(np.array(w.L[j][1]),np.array(T[j][1]),z)),lerp(w.L[j][2],T[j][2],z)) for j in(0,1)],False))
        else: P+=Q
        if sp and t<hit-.5: I+=tag(g,w,'The Spark',p,e,t-c2-1.,.30)
    if t<c2+1.: I+=words(g,'Seven players',(.5,18.,5.7),.72,t-c1-.2,expo=x,gap=.03,dur=.8)+words(g,'One prize: $1,000',(.5,18.,4.95),.40,t-c1-1.9,expo=x,gap=.02,dur=.7)
    if hit-.6<t<c3+.6: I+=words(g,'One mark a round',(1.4,18.,5.05),.50,t-hit+.1,expo=x,gap=.025,dur=.7)
    if c3-.2<t<c4+.8: I+=words(g,'Medic: one save a round',(-.2,18.5,5.2),.50,t-c3-.7,yaw=.35,expo=x,gap=.022,dur=.7)
    if c4-.2<t: I+=words(g,'Spark voted out:',(.5,18.,6.55),.46,t-c4-.7,expo=x,gap=.014,dur=.6)+words(g,'everyone left shares it',(.5,18.,5.85),.46,t-c4-1.6,expo=x,gap=.014,dur=.6)
    if t>c4+.6:                                                         # the prize: ten emeralds, two each
        L=[i for i in range(7) if i not in(VIC,SPK)]
        for n in range(10):
            i=L[n//2];home=np.array([.5+(n-4.5)*.42,12.7,4.35]);q1_=smooth(seg(t,c4+2.2+.06*n,c4+3.4+.06*n))-smooth(seg(t,JUMP-1.5+.02*n,JUMP-.7+.02*n));a=ROW[i]+[-.22+.44*(n%2),-.25,2.28];p=lerp(home,a,q1_)+np.array([0,-1.0*math.sin(math.pi*q1_),0]);k=.36*out(seg(t,c4+.6+.05*n,c4+1.1+.05*n),3);sp=(t*1.8+n*.5)*(1-smooth(seg(t,JUMP-1.2,JUMP-.4))) if n!=5 else (t*1.8+n*.5)%(2*math.pi)*(1-smooth(seg(t,JUMP-1.4,JUMP-.4)));P+=turn(item(IT/'emerald.png'),AC.rot(0,0,sp),p,max(k,.001))
    f=smooth(seg(t,c1-.35,c1+.4));a=w.shot(PC,t,I,P,8,0.,O,g0=(1.7,)*3,g1=(1.6,)*3);return a*f
# ───────────── D  the throne room and the maze: one player stands still, the place around them changes
A_=np.array([.5,15.7,2.]);B_=np.array([.5,1.,0.]);SW1=at('d2','trade');SW2=at('d3','becomes');FIRE=E('e1',.25);IN=FIRE+1.15;HITE=at('e2','and',0,.1)
KD=Path3([(JUMP-.2,(.05,-1.27,1.62),(.05,0,1.62),6),(JUMP+.06,(.05,-1.28,1.62),(.05,0,1.62),6),(JUMP+.5,(.05,-2.1,1.64),(.05,0,1.65),5),(JUMP+1.9,(.9,-6.6,1.9),(0,0,2.35),0),(d1-.6,(-2.2,-6.0,1.5),(0,0,2.3),0),(d1+2.4,(-4.4,-4.4,2.6),(.4,0,2.25),1),(E('d1'),(-3.4,-4.6,1.5),(.3,0,2.35),0),(SW1,(-1.7,-4.6,1.6),(.2,0,2.1),0),(SW1+2.2,(.6,-5.2,1.9),(1.5,0,2.05),0),(E('d2'),(3.6,-4.6,1.8),(1.9,0,2.05),0),(SW2,(1.6,-4.9,1.7),(.3,0,1.95),0),(SW2+2.,(.4,-5.3,1.9),(.35,0,2.0),0),(E('d3'),(-1.9,-5.0,1.6),(.3,0,2.05),0),(e1+1.2,(-1.5,-2.6,1.75),(.35,-.35,1.75),0),(FIRE-.1,(-.9,-2.5,1.55),(.45,-.6,1.7),0),(FIRE+.32,(-.5,-3.6,1.5),(0,-10,1.0),0),(IN,(0,-32.65,.3),(0,-37,.3),0),(IN+.3,(0,-32.65,.3),(0,-37,.3),0)],.06)
PEH=np.array([.5,-19.6,2.3])
GOLD=[((-.4,-.7,.5),(1.1,.95,.70),.35),((0,0,1),(.42,.38,.34),.9)]
def arrowat(p,d,k=.9):
    """an arrow that points along d"""
    d=np.array(d,float);d/=np.linalg.norm(d);u=np.array([0,0,1.]);r=np.cross(d,u);r/=np.linalg.norm(r);u=np.cross(r,d);F=np.stack([r,d,u],1);q=AC.rot(0,math.radians(45),0);B=F@np.array([[0,1.,0],[1.,0,0],[0,0,1.]])@q;return turn(item(IT/'arrow.png'),B,p,k)
def shotpos(t): u=(t-FIRE)/(IN-FIRE);return A_+np.array([-.05,-1.1,1.42])+np.array([0,-33.*u,-.1*u])
HC=lambda t:1.84+min(.5,(t-IN))*.8+max(0,t-IN-.5)*.62
def spot(g,t,room,base,who,dim=1.):
    w=W(g,room);x=w.x;o=np.array(base);V=Shift(KD,o);e=V.at(t)[:3];I=[shade(g,*o,.6,.6)];P=[];q=smooth(seg(t,e1-.2,e1+.5));J=AIM(q,t) if t>e1-.2 else IDLE(t)
    if t>FIRE: J=AIM(1.,t);J={**J,'ra':(J['ra'][0]-.12*(1-seg(t,FIRE,FIRE+.3)),0,J['ra'][2])}
    L=[(w.L[0][0],tuple(np.array(WARM[0][1])*.8),.45),((0,0,1),(.5,.24,.13),.9)] if who=='spark' else GOLD;Q=player('Steve',o,0,J)
    if t>e1-.2: Q+=crossbow(o,0,J,q,t<FIRE)
    O=[(Q,L,False)]
    if who=='spark' and t<d1+.6:
        for n in range(10): r=n*2*math.pi/10+t*.55;pp=o+np.array([1.02*math.cos(r),.9*math.sin(r)-.1,1.62+.05*math.sin(t*2+n)]) if n!=5 else None;z=smooth(seg(t,JUMP+.3,JUMP+1.5));n5=o+np.array([.05,-1.1,1.62]);pp=lerp(n5,o+np.array([1.02*math.cos(r),.9*math.sin(r)-.1,1.62+.05*math.sin(t*2+n)]),z) if n==5 else lerp(o+[0,0,1.6],pp,z);P+=turn(item(IT/'emerald.png'),AC.rot(0,0,(t-JUMP)*1.8*z),pp,.36*(1-smooth(seg(t,d1-.2,d1+.5)))+.001)
    if room=='throne' and who=='spark':
        if t<d1+.2: I+=words(g,'Spark in the last two:',(.5,17.4,6.35),.42,t-JUMP-1.1,expo=x,gap=.014,dur=.6)+words(g,'takes it all',(.5,17.4,5.75),.42,t-JUMP-1.8,expo=x,gap=.014,dur=.6)
        else: I+=words(g,'Rule one: the swap',(.7,16.95,5.0),.36,t-d1-1.5,expo=x,gap=.02,dur=.6)
    if room=='maze':
        c=o+np.array([2.6,1.5,2.05]);y=toward(c,V.at(SW1+3)[:3]);z=out(seg(t,SW1+1.0,SW1+1.8),4)*(1-smooth(seg(t,SW2-1.3,SW2-.7)));I+=panel(g,clip(g,'swap',clamp(1.75+(t-SW1-1.)*.9,0,4.9)),c,3.6,y,z)+(cap(g,w,'Wifies, round four: Gecko is swapped',c,3.6,y,t-SW1-1.7,.034) if z>.9 else [])
        I+=words(g,'2 minutes until the next swap',c+np.array([0,0,1.18]),.205,t-at('d2','two',0,-.3),yaw=y,expo=x,gap=.016,dur=.6) if z>.9 else []
    if room=='throne' and who!='spark':
        r=out(seg(t,SW2+.5,SW2+1.0),3);P+=sign(g,['I just got','swapped'],o+np.array([1.25,.35,0]),-.22,1.,r) if t<e1+2 else []
        if t<e1+.3: I+=words(g,'One of these two is the Spark',(1.0,16.95,4.95),.27,t-at('d3','one',0,-.4),expo=x,gap=.014,dur=.6)
        if t>e1: I+=words(g,'One arrow per game',o+np.array([1.15,1.2,2.42]),.17,t-e1-1.3,yaw=-.42,expo=x,gap=.02,dur=.6) if t<FIRE+.3 else []
        if t>FIRE:
            P+=arrowat(shotpos(t),(0,-1,0));I+=panel(g,clip(g,'hit',1.84-(IN-t)*.35 if t<IN else HC(t),60),PEH,6.0,math.pi,1.,rim=.08)
    g0=1.35;return w.shot(V,t,I,P,6,0.,O,g0=(g0,)*3,g1=(g0,)*3,depth=True),w
def around(g,w,t,c):
    """distance of everything in the picture from the player, in whole blocks, so that the edge of the change is made of blocks"""
    k=3;D=w.D[::k,::k];h,wd=D.shape;y,x=np.mgrid[0:h,0:wd].astype(np.float32);n=np.stack([(x*k+.5)/g.w*2-1,1-(y*k+.5)/g.h*2,D*2-1,np.ones_like(D)],-1)@np.linalg.inv(w.M).T.astype(np.float32);p=n[...,:3]/n[...,3:];b=np.floor(p-np.float32(c)+1e-3)+.5;b[...,2]=np.maximum(b[...,2],0);r=np.linalg.norm(b,axis=-1);j=np.sin(b[...,0]*12.9+b[...,1]*78.2+b[...,2]*37.7)*43758.5;return cv2.resize(r+(j-np.floor(j))*1.6,(g.w,g.h),interpolation=cv2.INTER_NEAREST)
def swap(g,t):
    if t<SW1: return spot(g,t,'throne',A_,'spark')[0]
    if t<SW2:
        b,w=spot(g,t,'maze',B_,'spark')
        if t<SW1+.75: a,wa=spot(g,t,'throne',A_,'spark');r=around(g,w,t,B_)[...,None];q=40*inn(seg(t,SW1-.12,SW1+.75),2);b=np.where(r<q,b,a)
        return b
    b,w=spot(g,t,'throne',A_,'gecko')
    if t<SW2+.75: a,_=spot(g,t,'maze',B_,'spark');r=around(g,w,t,A_)[...,None];q=40*inn(seg(t,SW2-.12,SW2+.75),2);b=np.where(r<q,b,a)
    return b
# ───────────── E  the arrow: into the recording and out again in the maze; round five
PM=np.array([.5,10.35,3.35]);PMw=7.;NR=np.array([3.7,2.2,0]);FL=np.array([-5.6,7.6,0]);OFF=S('e3',-.35);SH3=e3+1.55;SHD=1.5;fd=PMw*9/32/(18/28)
KE=Path3([(IN-.2,(.5,PM[1]-fd,PM[2]),PM,0),(HITE,(.5,PM[1]-fd,PM[2]),PM,0),(HITE+1.0,(.8,4.9,2.6),(1.3,10,2.6),0),(HITE+2.0,(1.7,4.6,1.75),(4.1,2.0,1.75),0),(OFF-.3,(1.2,3.6,1.6),(4.1,2.1,1.7),0),(OFF+1.3,(.6,-7.4,1.9),(-.1,6,2.5),0),(SH3+SHD,(-1.6,-6.4,2.2),(-.6,7,2.8),0),(E('e3',.2),(-.2,1.4,3.1),(.45,10,3.6),0),(END,(.2,2.3,3.4),(.5,10,3.65),0)],.13)
def duel(g,t):
    """the shot at a tenth of its speed, then once more from closer"""
    u=t-SH3+.4;return clip(g,'duel',lerp(1.10,1.50,seg(u,-1.2,3.2)),60) if u<3.4 else clip(g,'duel',lerp(1.20,1.47,seg(u,3.6,6.4)),60,(.36,.17,.64))
def arrow(g,t):
    w=W(g,'maze');x=w.x;I=[];P=[];on=t>OFF;L=[(w.L[0][0],tuple(np.array(WARM[0][1])*.8),.45),((0,0,1),(.5,.24,.13),.9)]
    yN=lerp(toward(NR,PM)+.35,toward(NR,FL),smooth(seg(t,OFF-.9,OFF)));yF=toward(FL,NR);z=smooth(seg(t,OFF-.6,OFF+.2));LN=[(w.L[j][0] if j else GOLD[0][0],tuple(lerp(np.array(GOLD[j][1]),np.array(L[j][1]),z)),lerp(GOLD[j][2],L[j][2],z)) for j in(0,1)]
    J=AIM(1.,t);kick=(1-seg(t,SH3,SH3+.35)) if t>SH3 else 0;J={**J,'ra':(J['ra'][0]-.14*kick,0,J['ra'][2])};O=[(player('Steve',NR,yN,J)+crossbow(NR,yN,J,1.,OFF<t<SH3),LN,False)]
    P+=player('Steve',FL,yF,AIM(1.,t))+crossbow(FL,yF,AIM(1.),1.,True);I+=[shade(g,*NR,.6,.6),shade(g,*FL,.6,.6)]
    if t>SH3-.02:
        d=(FL-NR)/np.linalg.norm(FL-NR);a=NR+d*1.1+[0,0,1.42];b=FL-d*.42+[0,0,1.25];u=seg(t,SH3,SH3+SHD);O.append((arrowat(lerp(a,b,u),b-a),GOLD,False))
    if t<OFF: I+=panel(g,clip(g,'hit',HC(t),60),PM,PMw,0,1.,rim=.09)+cap(g,w,'MATCHBOX round two, 13:20',PM,PMw,0,t-HITE-.7,.024)+words(g,'Fired: nothing left to load',NR+np.array([1.0,-1.1,2.4]),.235,t-HITE-2.0,yaw=toward(NR,(1.4,4.2)),expo=x,gap=.018,dur=.6)
    else: I+=panel(g,duel(g,t),PM,PMw,0,1.,rim=.09)+cap(g,w,'MATCHBOX round five, 10:08, slowed down',PM,PMw,0,t-OFF-.9,.024)+words(g,'Round five: the Spark fires',PM+np.array([0,0,2.28]),.44,t-SH3-.1,expo=x,gap=.02,dur=.7)
    a=w.shot(KE,t,I,P,8,0.,O,g0=(1.35,)*3,g1=(1.35,)*3);return a*(1-smooth(seg(t,END-.8,END-.1)))
SC=[(0,AEND,museum),(AEND,BEND,den),(BEND,JUMP,rules),(JUMP,IN,swap),(IN,END,arrow)]
def frame(g,t):
    for a,b,f in SC:
        if a<=t<b: return f(g,t)
    return np.zeros((g.h,g.w,3),np.float32)
def frames(a):
    L,ss=a;g=R3.GL(1920*ss//2,1080*ss//2);O=M_/'out/p1';O.mkdir(parents=True,exist_ok=True)
    for n in L: cv2.imwrite(str(O/f'{n:05d}.jpg'),film(frame(g,n/FPS),n),[1,96])
def one(T):
    g=R3.GL(960,540);o=[]
    for t in T: b=film(frame(g,t),int(t*24),960,540);b=cv2.resize(b,(640,360),interpolation=cv2.INTER_AREA);cv2.putText(b,f'{t:.2f}',(6,20),0,.6,(0,0,255),2);o.append((t,b))
    return o
NW=2
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        t0,t1,n=float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]);T=np.linspace(t0,t1,n)
        with mp.get_context('fork').Pool(NW) as p: I=[b for _,b in sorted(sum(p.map(one,[T[i::NW] for i in range(NW)]),[]),key=lambda q:q[0])]
        while len(I)%4: I.append(I[0]*0)
        cv2.imwrite(sys.argv[5],np.vstack([np.hstack(I[i:i+4]) for i in range(0,len(I),4)]))
    else:
        ss=int(sys.argv[2]);a=int(float(sys.argv[3])*FPS);b=int(float(sys.argv[4])*FPS);N=list(range(a,b))
        with mp.get_context('fork').Pool(4) as p: p.map(frames,[(N[i::4],ss) for i in range(4)])
