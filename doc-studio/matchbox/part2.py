"""rounds one and two.  part2.py sheet t0 t1 n OUT | render | patch"""
from kit2 import *
from cues2 import Cue
c=Cue('p2');S,E,at,END=c.S,c.E,c.at,c.END
W2='Wifies, Solving the M4TCHB0X Mystery 2'
# ───────────── 1  the library: an argument on signs
SN=np.array([-1.5,2.4,0]);KN=np.array([1.9,2.2,0]);EA=np.array([1.15,6.4,0]);KP=np.array([5.6,7.6,2.9]);A0=np.array([.5,-3.,2.0]);T2=S('f3a',-.35);T2b=T2+1.0
PL=keys((-.3,(.5,-29,1.8),(.5,0,2.2)),(1.6,(.5,-17,1.9),(.5,6,3.4)),(S('f1',2.4),(-1.8,-11.,2.6),(.5,6,4.9)),(E('f1',.1),(-3.0,-5.4,2.3),(.4,3.2,1.9)),(S('f2',1.8),(-2.6,-2.6,2.25),(.75,2.6,1.95),1),(E('f2',-.6),(-1.4,-3.4,2.1),(.75,2.6,2.0)),
 (S('=knife',.2),(2.2,.2,2.3),(5.2,7.6,2.9),-1),(E('=knife',-.2),(3.0,1.0,2.6),(5.5,7.6,2.9)),(T2+.1,(.2,-6.6,2.1),(.5,-3,2.0)),(T2b+1.2,(4.2,-11.2,2.5),(5.4,-2.4,2.7)),(E('f3a'),(5.6,-12.2,2.7),(6.7,-1.5,2.9)),
 (S('=rules1',.4),(5.6,-8.2,3.2),(6.9,1.,3.8)),(E('=rules1'),(6.2,-7.4,3.3),(7.0,1.,3.8)),(at('f3b','entire'),(6.6,-12.4,2.7),(6.7,-1.5,2.9)),(E('f3b',.4),(6.2,-11.8,2.6),(6.5,-1.5,2.9)),(at('f4','five'),(2.2,-7.6,2.0),(1.9,-3,2.0)),(at('f4','later',0,.6),(9.4,-8.8,2.2),(10.5,-3,2.1)),(E('f4',-.2),(10.0,-8.4,2.4),(10.6,-3,2.2)),(E('f4',.75),(11.4,-6.2,7.),(11.2,2,16)))
def lib(g,t):
    w=W(g,'library');e=PL.at(t)[:3];I=[];P=[];q=smooth(seg(t,S('f2',.3),S('f2',1.2)))*(1-smooth(seg(t,E('f2',.2),E('f2',.9))))
    I+=say(g,w,'Round one',(.5,12.3,8.7),2.0,t,1.3,E('f1',-1.4),gap=.05,dur=.9)
    for p,y,s in((SN,toward(SN,KN),0),(KN,toward(KN,SN),1),(EA,0.,2)):
        J=AIM(q,t) if s==0 else IDLE(t,s*2);P+=player('Steve',p,y,J);I.append(shade(g,*p,.6,.6))
        if s==0: P+=crossbow(p,y,J,q,q>.4)
        if s==1: P+=held(IT/'oak_sign.png',p,y,J)
    P+=sign(g,['dude are you','stupid'],(.75,1.1,0),-.25,1.,out(seg(t,2.6,3.1),3))
    for p,n,k in((SN,'Snake',at('f2','snake')),(KN,'Knife',at('f2','knife')),(EA,'Ears',at('f2','knife',0,.5))): I+=say(g,w,n,p+[0,0,2.2],.27,t,k,E('f2',.15),yaw=toward(p,e))
    I+=say(g,w,'An arrow shows the name',(.75,5.6,3.45),.40,t,at('f2','check',0,-.2),E('f2',-.4),yaw=-.2)
    I+=screenat(g,w,'knife',2.15+t-S('=knife'),KP,5.0,PL.at(S('=knife',2.))[:3],t,S('=knife',-.45),T2-.15,W2)
    if t>T2-1.: P+=arrowat(A0+[0,0,-1.2*(1-out(seg(t,T2-.9,T2-.1),3))],(1,0,0),.95*out(seg(t,T2-1.,T2-.4),3)+.001,(t-T2)*.6)
    f=smooth(seg(t,0,.8));return w.shot(PL,t,I,P,8,0.,g0=(1.75,)*3,g1=(1.7,)*3,depth=True)*f,w
# ───────────── 2  six arrows, then one
CO=np.array([-7.,-2.,0]);SPC=2.5;AR=[A0+[i*SPC,0,0] for i in range(6)];DROP=at('f3b','one',0,-.1)
def six(g,t):
    w=W(g,'court');V=Shift(PL,CO);e=V.at(t)[:3];I=[];P=[];g1=at('f4','five',0,-.2);u=smooth(seg(t,g1,at('f4','later',0,.5)))*4
    for i,a in enumerate(AR):
        a=a+CO;k=.95 if i==0 else .95*out(seg(t,T2b+.35+.16*i,T2b+.9+.16*i),3)
        I+=say(g,w,str(i+1),a+[0,.1,-1.25],.62,t,T2b+.2+.16*i,dur=.5)
        I+=bar(g,a+[0,-.1,-1.985],1.7*out(seg(t,T2b+.3+.1*i,T2b+1.+.1*i),3),.07,ORA if (t>DROP+.4 and abs(u-i)<.5) else WHI,2.2 if (t>DROP+.4 and abs(u-i)<.5) else .8)
        if i==0: P+=arrowat(a+[u*SPC,0,.05*math.sin(t*2)],(1,0,0),.95,(t-T2)*.6)
        elif k>.01:
            f=max(0,t-DROP-.11*i);z=-4.9*f*f;h=1.93
            if z<-h: b=f-math.sqrt(h/4.9);v=2.4;z=-h+max(0,v*b-4.9*b*b)*(b<v/4.9)
            P+=arrowat(a+[.12*min(f,1.),0,z+.05*math.sin(t*2+i)*(f==0)],(1,0,-.25*min(1,f*2)),k*(1-smooth(seg(f,1.1,1.6)))+.001,(min(t,DROP)-T2)*.6)
    I+=say(g,w,'Season one: one arrow a round',(-.4,-1.2,5.35),.60,t,at('f3a','first',0,-.2),S('=rules1',.0),gap=.016)
    I+=screenat(g,w,'rules1',1.75+t-S('=rules1'),(0.,-.6,4.6),4.6,V.at(E('=rules1'))[:3],t,S('=rules1',-.4),S('f3b',.4),'MATCHBOX, rules of season one')
    I+=say(g,w,'Season two: one arrow a game',(-.4,-1.2,5.35),.60,t,at('f3b','one',0,-.1),E('f3b',.2),gap=.016)
    I+=say(g,w,'One arrow, round five',(3.7,-3.4,4.0),.38,t,at('f4','later',0,-.1),gap=.03)
    return w.shot(V,t,I,P,8,0.,g0=(1.9,)*3,g1=(1.8,)*3,depth=True),w
# ───────────── 3  the model of the nine rooms
def R_at(n,x=0,y=0): 
    i,j={'jungle':(-1,1),'greenhouse':(0,1),'throne':(1,1),'library':(-1,0),'museum':(0,0),'maze':(1,0),'cave':(-1,-1),'kitchen':(0,-1),'disco':(1,-1)}[n];return np.array([i*24.+x+.5,j*24.+y+.5,0])
TM=E('f4',.75);dead5=at('f5','dead',0,-.2);DI=np.array([.5,-40.,.2]);T4=S('g1',-1.0)
PM=keys((TM-.3,(.5,-64,16),(.5,-34,34)),(TM+.5,(.5,-62,24),(.5,0,8)),(S('f5',2.4),(3.,12.,6.2),(.5,25,1.6),1),(dead5+.7,(5.2,16.2,3.6),(1.6,24,1.2)),(E('f5',-.5),(4.4,15.4,4.0),(1.4,24,1.2)),(S('f6',.9),(-23.0,-13.6,6.2),(-23.5,0,.9)),(at('f6','library',0,.1),(-23.8,-11.4,4.9),(-23.5,1,1.2)),(at('f6','rose',0,.1),(-23.0,-29,14.),(-23.5,-16,3.)),(at('f6','cave',0,.5),(-22.8,-34.4,5.4),(-23.6,-23,1.2)),(at('f6','north',0,.2),(4,-30,18),(16,-8,0)),(at('f6','maze',0,.7),(24.6,-9.8,7.2),(24.4,-.5,1.0)),(S('f7',.3),(16,-34,14),(8,-12,0)),(at('f7','dice',0,-.5),(3.,-48,3.2),(1.2,-38,2.0)),(E('f7',-.3),(-.6,-47.,2.6),(1.5,-38,2.1)),(T4-.7,(-10,-26,24),(-20,10,0)),(T4+.0,(-22.6,16.5,5.6),(-26.5,24.,1.0),3),(T4+.35,(-23.9,20.4,3.5),(-27.3,26,2.),4))
def model(g,t):
    w=W(g,'rooms9');e=PM.at(t)[:3];I=[];P=[];u=seg(t,S('f5',.4),dead5)
    if t<S('f6',.4):
        G=R_at('greenhouse',lerp(-3.5,1.6,smooth(u)),-1.2);A=R_at('greenhouse',lerp(-1.4,3.4,smooth(u)),-.4);mv=0<u<1;d=out(seg(t,dead5,dead5+.55),2);yg=math.pi/2*(1-.8*smooth(seg(t,dead5+.2,dead5+.8)))+.0
        P+=player('mb_Gecko',G,yg if not mv else math.pi/2,walk(t) if mv else IDLE(t));Q=player('mb_Ears',A,math.pi/2,walk(t+.3) if mv else {})
        P+=fall(Q,A,d);I+=[shade(g,*G,.6,.6),shade(g,*A,.6,.6)];I+=say(g,w,'Gecko',G+[0,0,2.2],.34,t,S('f5',1.),E('f5'),yaw=toward(G,e))+say(g,w,'Ears',A+[0,0,2.2],.34,t,S('f5',.3),dead5+.1,yaw=toward(A,e))
        I+=say(g,w,'The nine rooms, simplified',(.5,-34,-1.95),1.5,t,TM+.3,S('f5',2.3),flat=True,face='ui',mode='near',gap=.012)
    L=[('Knife','library',-2.2,0,0),('Snake','library',2.0,.2,.1),('Ears','library',0,2.8,.2),('Rose','cave',.4,0,0),('North','maze',.2,-.8,0)]
    if t>E('f5',-.6):
        for n,r,x,y,d in L:
            p=R_at(r,x,y);k=at('f6',n.lower(),0,-.1)
            P+=player('mb_'+n,p,toward(p,e)*.6,IDLE(t,x));I.append(shade(g,*p,.6,.6));I+=say(g,w,n,p+[0,0,2.2],.42,t,k,yaw=toward(p,e))
    k=at('f7','dice',0,-.6)
    if t>S('f7',-1): z=out(seg(t,S('f7',-.9),S('f7',-.1)),3);P+=cube('polished_deepslate',DI-[0,0,1.4],1.4);P+=player('mb_Dice',DI,-.15,IDLE(t));I+=[shade(g,*DI,.6,.6)]+say(g,w,'Dice',DI+[0,0,2.25],.34,t,k,yaw=toward(DI,e))+say(g,w,'No room mentioned',DI+[2.75,.3,.95],.31,t,at('f7','never',0,-.2),T4-.8,yaw=toward(DI+[2.5,2.2,0],PM.at(E('f7',-.5))[:3]))
    return w.shot(PM,t,I,P,8,0.,g0=(1.55,)*3,g1=(1.5,)*3)
# ───────────── 4  the jungle: the code, and the wrong answer
GK=np.array([.5,8.2,2.]);RO=np.array([.5,14.6,2.]);WP=np.array([4.9,12.6,4.35]);T5=S('g5',-.55);TG=T4+.35
PG=keys((TG-.3,(-6.6,6.6,3.5),(-8.6,11,3.0),4),(TG+.25,(-5.6,6.2,3.9),(-7,12,3.4),3),(S('g1',1.2),(3.4,2.6,4.4),(.4,13,4.3)),(E('g1'),(3.2,3.8,4.0),(.4,13,4.0)),(at('g2','shows',0,.1),(2.9,5.6,3.9),(.55,10.,3.45)),(at('g2','arrow',0,.3),(2.3,9.6,3.7),(.2,14.4,3.35)),(E('g2',.2),(1.9,8.9,3.8),(.5,14,3.4)),
 (S('g3',1.),(1.7,6.0,3.9),(3.3,13,4.0)),(E('g3',.3),(2.1,6.4,3.85),(3.2,13,4.0)),(at('g4','moves',0,.4),(-.9,9.2,3.6),(.3,14.6,3.5)),(at('g4','killer',0,-.1),(.0,10.2,3.5),(.4,14.6,3.75)),(T5,(.5,10.3,3.5),(.5,14.6,3.5)),(T5+1.2,(.5,11.4,3.6),(.5,20.6,3.2)))
def jungle(g,t,P_=PG):
    w=W(g,'green');e=PG.at(t)[:3];I=[];P=[];O=[]
    sw=at('g3','holds',0,-.2);J=IDLE(t);u=smooth(seg(t,at('g2','shows',0,-.3),at('g2','shows',0,.2)))*(1-smooth(seg(t,E('g2'),E('g2',.6))))+smooth(seg(t,at('g3','shows',0,-.3),at('g3','shows',0,.2)))
    J={**J,'ra':(lerp(J['ra'][0],-1.25,u),0,.1)};P+=player('Steve',GK,PI,J)+held(IT/'iron_axe.png',GK,PI,J)
    v=smooth(seg(t,at('g2','arrow',0,-.4),at('g2','arrow',0,.1)))*(1-smooth(seg(t,E('g2'),E('g2',.6))))+smooth(seg(t,sw,sw+.5));K=IDLE(t,2.);K={**K,'ra':(lerp(K['ra'][0],-1.2,v),0,.1)};wr=t>E('g2',.7);n=int((t-sw)/.9)
    q=smooth(seg(t,at('g4','standing',0,-.4),at('g4','standing',0,.7)));Q=player('Steve',RO,0,K)+held(IT/('arrow.png' if not wr else 'iron_axe.png' if n%2==0 else 'oak_sign.png'),RO,0,K);O.append((Q,mixL(w.L,WARM,q),False));I+=[shade(g,*GK,.6,.6),shade(g,*RO,.6,.6)]
    I+=say(g,w,'Round two',(.5,20,6.0),1.15,t,S('g1',-.2),E('g1',.3),gap=.05,dur=.9)
    I+=say(g,w,'Gecko',GK+[0,0,2.2],.26,t,at('g2','gecko'),S('g3',.4),yaw=toward(GK,e))+say(g,w,'Rose',RO+[0,0,2.2],.30,t,at('g2','rose'),E('g2',.4),yaw=toward(RO,e))
    I+=say(g,w,'Axe',GK+[1.25,-.1,1.15],.36,t,at('g2','shows',0,-.1),S('g3',.0),yaw=toward(GK,PG.at(at('g2','shows'))[:3]))+say(g,w,'Arrow',RO+[-1.7,-.1,1.25],.32,t,at('g2','arrow',0,-.1),E('g2',.5),yaw=toward(RO,PG.at(at('g2','arrow'))[:3]))
    I+=screenat(g,w,'wrong',3.9+(t-S('g3',.6))*.62,WP,3.9,PG.at(E('g3'))[:3],t,S('g3',.1),S('g4',.35),'MATCHBOX round two, 10:07',crop=(.2,.1,.62),title='An axe and a sign. No arrow',tk=.225)
    I+=say(g,w,'10:07',(-1.45,15.6,4.4),.44,t,at('g4','moment',0,-.2),T5+.1)+say(g,w,'The Spark',RO+[.15,0,2.2],.26,t,at('g4','killer',0,-.3),T5+.4,yaw=toward(RO,e))
    return w.shot(P_,t,I,P,8,0.,O,g0=(1.75,)*3,g1=(1.65,)*3,depth=True),w
# ───────────── 5  the corridor is the clock: 10:07 at one end, 13:21 at the other
Y=lambda s:-62.+(s-607)*(22/194.);SP=np.array([.5,Y(607),0]);O5=SP-RO;HS=np.array([.5,Y(801)+1.4,0]);PN=np.array([.5,-35.4,2.62]);T6=S('g12',-1.0)
HY=-29.6;BA,AF=np.array([-1.17,HY,2.62]),np.array([2.17,HY,2.62])
_n=np.array([0,-1.,0]);AFW=3.2;AIN=AF+_n*(AFW*9/32/(18/28))
PC=keys((T5-.2,PG.at(T5-.2)[:3]+O5,PG.at(T5-.2)[3:6]+O5),(T5+.9,PG.at(T5+.9)[:3]+O5+[1.3,.2,0],PG.at(T5+.9)[3:6]+O5),(at('g5','minutes'),(1.2,-52,2.3),(.5,-42,2.0)),(E('g5',-1.),(.7,-42.4,2.4),PN),(E('g5',.4),(.6,-41.0,2.5),PN),(E('g6a'),(.2,-41.6,2.6),PN),(E('=dframe'),(.8,-41.2,2.5),PN),
 (at('g7','swap',0,.2),(.5,-64.6,4.0),(.5,-52,.2)),(E('g7'),(.5,-58.6,4.1),(.5,-46,.2)),(at('g8','watching',0,.4),(1.2,-49,3.3),(.3,-41.4,.6)),(E('g8'),(1.1,-46.8,2.4),(.4,-41,1.78)),(E('g9'),(.1,-46.4,2.2),(.4,-41,1.78)),(S('g10',.7),(.9,HY-6.7,2.5),(.5,HY,2.5)),(E('g10'),(.3,HY-6.0,2.5),(.5,HY,2.5)),
 (S('g11',1.),(.1,HY-6.8,2.6),(.5,HY,2.62)),(E('g11'),(.9,HY-6.2,2.6),(.5,HY,2.72)),(S('g11b',.5),(.6,HY-6.6,2.4),(.5,HY,2.4)),(E('g11b',-.3),(.4,HY-5.9,2.4),(.5,HY,2.4)),(T6-.05,AIN,AF),(T6+.6,AIN,AF),soft=.12)
SWG=at('g11','round',0,-.6)
def corr(g,t):
    w=W(g,'museum');e=PC.at(t)[:3];I=[];P=[];O=[]
    if t<S('g8'): J=IDLE(t,2.);J={**J,'ra':(-1.2,0,.1)};O.append((player('Steve',SP,0,J)+held(IT/'oak_sign.png',SP,0,J),WARM,False));I.append(shade(g,*SP,.6,.6))
    z=out(seg(t,T5+.2,T5+2.2),3)
    I+=bar(g,(2.55,(Y(607)+Y(801))/2,.02),.05,(Y(801)-Y(607))*z,WHI,.8)
    for s in range(630,802,30)[:]: 
        if Y(s)<Y(607)+(Y(801)-Y(607))*z: I+=bar(g,(2.25,Y(s),.021),.6,.05,WHI,.8)
        if t<S('g10'): I+=say(g,w,'%d:%02d'%(s//60,s%60),(.95,Y(s)-.1,.03),.55,t,T5+.4+(s-607)*.008,S('g10',.3),flat=True,face='ui',mode='near',gap=.01)
    I+=say(g,w,'10:07',(1.75,Y(607)+.3,.03),.5,t,T5+.9,S('g8'),flat=True,face='ui',mode='near',gap=.01)
    ny=S('g5',-.3)
    I+=screenat(g,w,'gap',lerp(20.9,25.5,seg(t,at('g5','crossbow',0,-1.),E('g5',.9))),PN,4.6,(.6,-41,2.5),t,S('g5',.5),S('g6a',.5),'MATCHBOX round two, 13:20',yaw=0)
    I+=say(g,w,'13:21  Dice',PN+[0,-.1,1.48],.28,t,at('g5','dice',0,-.5),S('g6a',.4))
    I+=screenat(g,w,'dframe',.35+max(-.3,t-S('=dframe')),PN,4.6,(.6,-41,2.5),t,S('g6a',.55),S('g7',.5),W2,yaw=0,title='The answer in the meeting',tk=.30)
    c0=smooth(seg(t,S('g7',.2),at('g7','clock',0,.6)));c1=smooth(seg(t,at('g7','two',0,-.2),at('g7','two',0,1.1)));c2=smooth(seg(t,at('g7','more',0,-.2),at('g7','more',0,1.)));o=1-smooth(seg(t,S('g8',.6),S('g8',1.4)))
    if o>0:
        a,m,b=Y(607),Y(727),Y(801);I+=bar(g,(-1.0,a+(m-a)*c1/2,.025),1.9*o,(m-a)*c1,ORA,.75)+bar(g,(-1.0,m+(b-m)*c2/2,.025),1.9*o,(b-m)*c2,BLU,.75)
        I+=say(g,w,'2:00  swap reloads',(-1.0,Y(694),.05),.55,t,at('g7','two',0,.3),S('g8',.6),flat=True,yaw=PI/2,face='ui',mode='near',gap=.01,col=(20,20,22),bright=.9)+say(g,w,'1:14  swap possible',(-1.0,Y(764),.05),.58,t,at('g7','more',0,.3),S('g8',.6),flat=True,yaw=PI/2,face='ui',mode='near',gap=.01,col=(20,20,22),bright=.9)
    k=smooth(seg(t,at('g8','once',0,-.6),at('g8','once',0,.3)))*(1-smooth(seg(t,S('g10',.2),S('g10',1.))))
    if k>0: I+=bar(g,(-.6,(Y(782)+Y(800))/2,.03),2.6*k,Y(800)-Y(782),ORA,1.2);I+=say(g,w,'18 seconds',(.35,Y(792),2.55),.42,t,at('g9','eighteen',0,-.2),S('g10',.4))+say(g,w,'13:02 to 13:20',(.35,Y(792),2.27),.19,t,at('g9','eighteen',0,.5),S('g10',.4),face='ui',gap=.01)
    I+=screenat(g,w,'gap',lerp(3.4,21.4,seg(t,S('g9',-.3),E('g9'))),(.35,Y(792)+.05,1.3),2.75,PC.at(E('g9'))[:3],t,at('g8','away',0,-.5),S('g10',.4),'MATCHBOX round two, sped up',yaw=.0)
    for nm,ct,ce,ti,k0 in(('gap',3.0,BA,'13:01  before',at('g10','last',0,-.5)),('gap',22.62,AF,'13:20  after',at('g10','first',0,-.5))):
        up=smooth(seg(t,SWG-.7,SWG))*(1-smooth(seg(t,S('g11b',-1.),S('g11b',-.3))));cc=ce+[(-8 if ce[0]<0 else 8)*up,.8*up,0]
        if t>k0-.05:
            z=out(seg(t,k0,k0+.8),4);I+=panel(g,clip(g,nm,ct,24,(.2,.1,.62)),cc,3.2,0,z)
            if t<T6-.5 and up<.3: I+=say(g,w,ti,cc+[0,0,1.13],.30,t,k0+.4,SWG-.7 if t<SWG-.05 else T6-.8,**({} if t<S('g11b',-.5) else dict(dur=.3)))
            if up<.3 and t<T6-.6: I+=cap(g,w,'MATCHBOX round two',cc,3.2,0,min(t-k0-.7,(T6-.6-t)*2))
    for x in(BA[0],AF[0]): I+=say(g,w,'facing Gecko',(x-.78,HY-.1,1.12),.215,t,at('g11b','faces',0,-.1)+(.3 if x>0 else 0),T6-.7)+say(g,w,'sign in hand',(x+.80,HY-.1,1.12),.215,t,at('g11b','sign',0,-.2)+(.3 if x>0 else 0),T6-.7)
    sw=at('g11','round',0,-.6);u=t-at('g11','moved',0,-.4)
    I+=screenat(g,w,'r4swap',clamp(8.0+u*.5,3.,12.),(.5,HY,2.72),5.0,(.5,HY-7,2.7),t,sw,S('g11b',-.6),'MATCHBOX round four, 16:32: Gecko is swapped',yaw=0,title='New room. Same view, same axe',tk=.30)
    return w.shot(PC,t,I,P,8,0.,O,g0=(1.45,)*3,g1=(1.4,)*3,depth=True),w
# ───────────── 6  the arrow, in the chest
DC=RO.copy();HIT=at('g12','lands',0,.0);EY=np.array([.62,9.6,3.62]);T7=T6+.02
PH=keys((T6-.2,EY,(.58,14.6,2.95)),(T6+.35,EY,(.58,14.6,2.95)),(HIT-.35,(1.7,11.4,3.7),(.5,14.3,3.2)),(HIT+.5,(2.7,11.6,3.6),(.45,14.4,3.45),1),(S('=dback',.1),(1.9,10.2,3.6),(3.7,15.8,3.8)),(E('=dback'),(2.3,10.0,3.6),(3.8,15.8,3.8)),(at('g14','chest',0,.1),(-3.2,12.0,3.5),(.45,14.3,3.25)),(at('g14','already',0,.2),(-4.1,14.4,3.6),(.4,14.3,3.2)),(E('g14'),(-4.0,13.2,3.8),(.4,14.2,3.2)),(at('g15','moved',0,.2),(-2.6,11.0,4.2),(.4,14.0,3.3)),(at('g15','find',0,.3),(-.9,10.0,4.0),(.5,14.4,3.3)),(E('g15'),(.45,9.9,3.7),(.5,14.6,3.3)),(END,(.5,8.4,3.7),(.5,14.6,3.5)))
def chest(g,t):
    w=W(g,'green');e=PH.at(t)[:3];I=[];P=[];O=[];K=IDLE(t*.6,2.);K={**K,'ra':(-.95,0,.1),'head':(0,0,0)}
    k15=S('g15',.9);yaw=0.
    if t>k15: yaw=PI*(1-smooth(seg(t,at('g15','turn',0,-.2),at('g15','find',0,.2)))) if t>at('g15','moved',0,-.2) else 0.
    jolt=math.exp(-6*max(0,t-HIT))*(t>HIT)*.10;Q=turn(player('Steve',DC,yaw,K)+held(IT/'oak_sign.png',DC,yaw,K),AC.rot(-jolt,0,0),DC,1.,DC);red=[((0,-1,.4),(1.5,.25,.2),.6),((0,0,1),(.5,.1,.1),1.)];q=math.exp(-3*max(0,t-HIT))*(t>HIT)
    O.append((Q,mixL(w.L,red,q*.9),False));I.append(shade(g,*DC,.6,.6))
    a=EY+[.1,.9,-.45];b=DC+[-.02,-.42,1.12];u=seg(t,T6+.9,HIT)
    if T6+.85<t<at('g15','moved',0,-.2): P+=arrowat(lerp(a,b,u)+[0,0,.12*math.sin(PI*u)],(b-a)*[1,1,1]+[0,0,(.5-u)*.5],.8,0)
    I+=say(g,w,'Dice',DC+[0,0,2.22],.30,t,HIT+.25,S('g13a',.6),yaw=toward(DC,e))
    I+=screenat(g,w,'dback',max(0,1.05+t-S('=dback')),(4.1,15.9,3.75),4.2,PH.at(E('=dback'))[:3],t,S('g13a',.5),S('g14',.7),W2,title='“shot in the back”',tk=.30)
    I+=say(g,w,'Chest',DC+[-.05,-1.75,1.25],.36,t,at('g14','chest',0,-.1),S('g15',.2),yaw=-PI/2+.35)+say(g,w,'Back',DC+[-.05,1.25,1.25],.36,t,at('g14','chest',0,1.1),S('g15',.2),yaw=-PI/2+.35)
    I+=say(g,w,'Arrive, turn, find Gecko',(.5,17.6,4.6),.46,t,at('g15','find',0,.05),END-1.2)
    return w.shot(PH,t,I,P,8,0.,O,g0=(1.75,)*3,g1=(1.65,)*3)*(1-smooth(seg(t,END-1.,END-.15)))
def frame(g,t):
    if t<T2: return lib(g,t)[0]
    if t<T2b: n,w=six(g,t);q=26*inn(seg(t,T2-.02,T2b),2);n=n.copy();r=near(g,w,A0+CO);o,_=lib(g,t);return np.where(r[...,None]<q,n,o)
    if t<TM: return six(g,t)[0]*(1-smooth(seg(t,TM-.22,TM)))
    if t<TG: return model(g,t)*smooth(seg(t,TM,TM+.3))
    if t<T5: return jungle(g,t)[0]
    if t<T5+.9: n,w=corr(g,t);r=near(g,w,SP);o,_=jungle(g,t,Shift(PC,-O5));return np.where(r[...,None]<34*inn(seg(t,T5-.02,T5+.9),2),n,o)
    if t<T6: return corr(g,t)[0]
    return chest(g,t)
if __name__=='__main__': main(frame,'p2',END)
