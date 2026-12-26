"""rounds three and four.  part3.py sheet t0 t1 n OUT | render | patch"""
from kit2 import *
from cues2 import Cue
c=Cue('p3');S,E,at,END=c.S,c.E,c.at,c.END
W2='Wifies, Solving the M4TCHB0X Mystery 2';R3_,R4_='MATCHBOX round three','MATCHBOX round four'
def R_at(n,x=0,y=0,z=0.):
    i,j={'jungle':(-1,1),'greenhouse':(0,1),'throne':(1,1),'library':(-1,0),'museum':(0,0),'maze':(1,0),'cave':(-1,-1),'kitchen':(0,-1),'disco':(1,-1)}[n];return np.array([i*24.+x+.5,j*24.+y+.5,z])
def way(*N): return [R_at(n) for n in N]
def tok(g,w,skin,p,yaw,J,name,e,t,t0,t1=1e9,k=.62): return player(skin,p,yaw,J),[shade(g,*p,.6,.6)]+say(g,w,name,np.array(p)+[0,0,2.25],k,t,t0,t1,yaw=toward(p,e))
# ───────────── 1  the throne room, round three
SPK=np.array([2.65,7.6,0]);GKO=np.array([-5.0,8.4,0]);T1=S('h8',-.7)
CL=np.array([-4.6,9.6,2.7]);EV=np.array([7.4,9.8,3.75])
PT=keys((-.3,(.5,-33,1.9),(.5,0,2.4)),(1.5,(.5,-17,2.2),(.5,12,4.2)),(E('h1',.2),(2.2,-9.,2.4),(.5,14,4.0)),(S('h2',1.6),(3.4,1.6,1.9),(-3.4,10.,2.6),-1),(at('h2','somebody',0,-.3),(3.6,2.0,2.0),(-3.6,10.,2.6)),(at('h2','puts',0,.3),(2.2,.2,2.1),(2.9,7.,1.35)),(at('h2','next',0,.2),(2.7,1.6,1.9),(3.2,7.,1.3)),(S('h3',.6),(-1.8,1.6,2.4),(5.6,10.,3.5)),(E('h3'),(-1.0,2.4,2.5),(5.8,10.,3.6)),(S('h4',1.2),(2.4,2.6,1.7),(3.2,8.,2.1)),(E('h4',-.2),(3.9,2.4,1.8),(3.2,8.,2.1)),
 (S('h5',1.6),(3.0,-1.6,2.4),(2.2,7.0,2.0)),(at('h5','only',0,-.3),(2.6,-.6,2.3),(2.2,7.0,2.0)),(S('h6',1.),(4.0,1.2,1.9),(3.6,6.0,1.15)),(E('h6'),(3.4,2.2,1.6),(3.6,6.0,1.1)),(S('h7',1.4),(1.4,-1.6,3.0),(1.6,9,2.5)),(E('h7'),(.4,-3.2,3.3),(1.6,9,2.6)),(T1,(.5,-5,6.8),(.5,9,1.)))
def throne3(g,t):
    w=W(g,'throne');e=PT.at(t)[:3];I=[];P=[]
    I+=say(g,w,'Round three',(.5,12.4,6.9),1.5,t,1.0,E('h1',.3),gap=.05,dur=.9)
    a=at('h2','walks',0,-.6);q=seg(t,a,a+3.0);p,y=along([(.5,-15,0),(.5,2,0),SPK],smooth(q));J=walk(t) if 0<q<1 else IDLE(t);y=y if q<1 else lerp(y,toward(SPK,GKO),smooth(seg(t,a+3.,a+3.4)))
    if t>a-.2: P+=player('Steve',p,y,J)+held(IT/'oak_sign.png',p,y,J);I.append(shade(g,*p,.6,.6))
    gq=smooth(seg(t,S('h3',.0),S('h3',.1)))
    if t>S('h3',.2): P+=player('Steve',GKO,toward(GKO,SPK),IDLE(t,2));I.append(shade(g,*GKO,.6,.6))
    # what was seen from under the throne
    I+=screenat(g,w,'spark3',lerp(1.,10.5,seg(t,at('h2','somebody',0,-.6),at('h2','spark',0,.6))),CL,5.2,PT.at(at('h2','somebody'))[:3],t,at('h2','hiding',0,-.3),at('h2','puts',0,.2),R3_+', from under the throne',fps=12)
    s1,s2=at('h2','puts',0,.1),at('h2','next',0,.1);s3=at('h5','spark',0,-.1);z=out(seg(t,s3,s3+.6),3)
    for tx,x,t0 in((["I'm the","spark"],1.7,s1),(['Dice'],3.6,s2)): P+=sign(g,tx,(x,6.0,0),0.,1.,out(seg(t,t0,t0+.5),3)) if t>t0 else []
    # the order of the signs
    if t>S('h5',-.3):
        P+=sign(g,['And just so I','know who','actually','are you'],(5.4,6.0,0),0.,1.,z) if z>0 else []
    I+=screenat(g,w,'offer3',lerp(6.,28.,seg(t,S('h3'),E('h3',.5))),EV,5.2,PT.at(E('h3'))[:3],t,S('h3',.2),S('h4',.5),R3_,fps=12,title='Half of the $1,000')
    I+=say(g,w,'Dice',SPK+[0,0,2.22],.34,t,at('h4','name',0,-.2),S('h5',.5),yaw=toward(SPK,PT.at(E('h4'))[:3]))
    y4=toward(SPK,PT.at(E('h4'))[:3]);ux=np.array([math.cos(y4),math.sin(y4),0])
    I+=say(g,w,'honest',SPK-ux*1.35+[0,0,1.35],.30,t,at('h4','honest',0,-.2),S('h5',.5),yaw=y4)+say(g,w,'borrowed',SPK+ux*1.45+[0,0,1.35],.30,t,at('h4','using',0,-.2),S('h5',.5),yaw=y4)
    y5=0.
    for i,x,t0 in((1,1.7,S('h5',.3)),(2,3.6,S('h5',.5)),(3,5.4,s3)): I+=say(g,w,str(i),(x,5.9,1.22),.40,t,t0,S('h7',.6))
    I+=screenat(g,w,'whoare',max(0,t-at('h5','asks',0,-.4)),(-1.5,9.4,3.25),4.6,PT.at(E('h5'))[:3],t,at('h5','smaller',0,.4),S('h6',.7),R3_+', 5:30',fps=12)
    I+=say(g,w,'A point against Snake',(1.6,10.6,3.9),.52,t,at('h7','other',0,-.1),T1-.4)
    return w.shot(PT,t,I,P,8,0.,g0=(1.5,)*3,g1=(1.45,)*3,depth=True)
# ───────────── 2  everybody Rose met
T2=S('h11a',-.6);RW=way('library','museum','maze');SA,DA=R_at('library',-3.4,-3.),R_at('museum',2.6,-6.4);NO,GE=R_at('maze',-3.6,-7.2),R_at('maze',3.4,-7.2)
PB=keys((T1-.2,(-6,-50,40),(0,0,0)),(T1+.4,(-10,-44,34),(-2,0,0)),(at('h8','rose',0,.2),(-22,-15.,6.6),(-23.5,.5,1.)),(E('h8'),(-20,-16.5,8.6),(-20,0,.5)),(at('h9a','museum',0,.2),(-6,-24,14),(-6,0,0)),(E('h9a',.2),(13,-26,16),(13,0,0)),(S('=rooms',1.),(1,-37,20),(.5,-13,8)),(E('=rooms',.3),(.5,-35,19),(.5,-13,8)),(at('h10','so',0,.2),(4,-40,31),(1,-2,0)),(at('h10','two',0,0.),(-6,-27,17),(-9,0,0)),(T2,(-9,-20,11),(-9,1,0)))
MD=dict(g0=(1.55,)*3,g1=(1.5,)*3)
def model3(g,t):
    w=W(g,'rooms9');e=PB.at(t)[:3];I=[];P=[]
    q=lerp(0,.52,smooth(seg(t,S('h9a',.2),at('h9a','museum',0,.2))))+.33*smooth(seg(t,at('h9a','later',0,-.4),at('h9a','north',0,.4)));mv=(S('h9a',.2)<t<at('h9a','museum',0,.2)) or (at('h9a','later',0,-.4)<t<at('h9a','north',0,.4))
    p,y=along(RW,q);y=y if mv else 0.;t0=at('h8','rose',0,-.3);a,b=tok(g,w,'mb_Rose',p,y,walk(t) if mv else IDLE(t),'Rose',e,t,t0,k=.6);P+=a;I+=b+trail(g,RW,q,BLU,.4,1.1)
    k=at('h8','touches',0,-.1);m=at('h8','medic',0,.1)
    if k<t<m+2: I+=bar(g,p+[0,0,.05],4.2*out(seg(t,k,k+.5),3),4.2*out(seg(t,k,k+.5),3),tuple(lerp(np.array((235,60,45.)),np.array((110,215,130.)),smooth(seg(t,m,m+.4))).astype(int)),1.2*(1-smooth(seg(t,m+1.2,m+2))))
    I+=say(g,w,'marked',p+[-2.7,0,1.0],.5,t,k,m)+say(g,w,'saved by the medic',p+[0,3.2,3.6],.62,t,m,E('h8',.3))
    I+=say(g,w,'somebody',SA+[0,0,2.25],.55,t,at('h9a','library',0,-.3),at('=rooms','x') if 0 else S('=rooms',.4),yaw=toward(SA,e))+say(g,w,'somebody',DA+[0,0,2.25],.55,t,at('h9a','museum',0,-.3),S('=rooms',.4),yaw=toward(DA,e))
    for s,n,pp,t0 in(('mb_Snake','Snake',SA,S('=rooms',.9)),('mb_Dice','Dice',DA,S('=rooms',2.1))): a,b=tok(g,w,s if t>t0 else 'Steve',pp,toward(pp,e)*.5,IDLE(t,pp[0]),n,e,t,t0,k=.9 if t>S('h10') else .6);P+=a;I+=b
    for s,n,pp,t0 in(('mb_North','North',NO,at('h9a','north',0,-.1)),('mb_Gecko','Gecko',GE,at('h9a','gecko',0,-.1))):
        a,b=tok(g,w,s,pp,toward(pp,e)*.5,IDLE(t,pp[0]),n,e,t,t0,at('h10','so',0,-.2) if n=='Gecko' else 1e9,k=.9 if t>S('h10') else .6)
        if n!='Gecko' or t<at('h10','so',0,.2): P+=a
        I+=b
    I+=screenat(g,w,'rooms',max(0,1.+t-S('=rooms')),(.5,-13,8.4),11.5,PB.at(E('=rooms'))[:3],t,S('=rooms',-.5),S('h10',.3),W2,rim=.1)
    I+=say(g,w,'saw a swap from the outside',GE+[-1.,-2.2,.2],.62,t,at('h10','watched',0,-.3),at('h10','so',0,-.1),yaw=toward(GE,PB.at(at('h10','outside'))[:3]))
    z=smooth(seg(t,at('h10','two',0,-.3),at('h10','two',0,.4)))
    for pp in(SA,DA): I+=bar(g,pp+[0,0,.05],3.2*z,3.2*z,ORA,1.1)
    return w.shot(PB,t,I,P,8,0.,**MD)
# ───────────── 3  who speaks up for Gecko
T3=S('i1',-1.1);LF,RT=np.array([-7.5,6.4,1.]),np.array([8.5,6.4,1.])
PC=keys((T2-.2,(1,-20,4.6),(.5,6,3)),(S('h11a',1.0),(4.8,-6.2,2.9),(5.8,6.6,2.8)),(at('h11a','one',0,-.2),(4.2,-5.4,2.9),(5.8,6.6,2.8)),(at('h11a','dice',0,.3),(-3.0,-4.6,3.0),(-5.2,6.6,2.9)),(E('=bail'),(-3.8,-3.6,3.),(-5.3,6.6,2.95)),(S('h12',1.4),(.6,-15.5,5.6),(.5,4,1.5)),(at('h12','only',0,.2),(.5,-13.8,5.2),(.5,4,1.4)),(T3,(.5,-11.6,4.6),(.5,4,1.4)))
def court3(g,t):
    w=W(g,'court');e=PC.at(t)[:3];I=[];P=[]
    for s,n,p,t0 in(('mb_Gecko','Gecko',RT,S('h11a',.3)),('mb_Dice','Dice',LF,at('h11a','dice',0,-.2))): P+=player(s,p,toward(p,e)*.8,IDLE(t,p[0]));I+=[shade(g,*p,.6,.6)]+say(g,w,n,p+[0,0,2.25],.5 if t>S('h12',.6) else .34,t,t0,yaw=toward(p,e))
    I+=chatat(g,w,'itsyou',(3.1,4.6,3.2),5.4,PC.at(at('h11a','one'))[:3],t,S('h11a',.6),at('h11a','dice',0,-.5),R3_+', the meeting')
    I+=screenat(g,w,'bail',max(0,1.3+t-S('=bail')),(-3.4,6.4,3.3),4.6,PC.at(E('=bail'))[:3],t,at('h11a','dice',0,.2),S('h12',.7),W2)
    for x,a,b,t0 in((-3.2,'The deal','5 minutes in',at('h12','deal',0,-.2)),(4.2,'The defence','in the meeting',at('h12','round',0,-.1))): I+=say(g,w,a,(x,-1.6,.03),.82,t,t0,T3-.3,flat=True)+say(g,w,b,(x,-2.7,.03),.42,t,t0+.3,T3-.3,face='ui',gap=.012,flat=True)
    q=out(seg(t,at('h12','round',0,.2),at('h12','round',0,1.2)),3)
    I+=bar(g,(-1.35+1.2*q,-1.35,.04),2.4*q,.10,ORA,1.4)
    return cutin(w.shot(PC,t,I,P,8,0.,g0=(1.9,)*3,g1=(1.8,)*3,depth=True),t,T2) if t<T2+1 else w.shot(PC,t,I,P,8,0.,g0=(1.9,)*3,g1=(1.8,)*3,depth=True)
# ───────────── 4  round four: eight minutes in one room, laid out on the carpet
T4=S('i5',-.6);G4=np.array([-1.4,8.6,0]);S4=np.array([1.9,7.4,0]);YC=lambda s:-15.+s*(24./1063);WL=np.array([-6.,4.6,3.0])
PD=keys((T3-.1,(.5,17.0,6.8),(.5,0,2.)),(T3+1.2,(.5,14.2,5.6),(.5,-6,2.6)),(S('i2',.6),(-4.4,13.4,3.9),(.2,1,1.1)),(E('i2'),(-5.4,13.0,3.7),(.4,1,1.1)),(S('i3',1.4),(8.4,-15.4,9.4),(.8,-5.2,0)),(E('i3'),(8.2,-14.0,9.8),(.9,-4.2,0)),(E('i4'),(7.0,-12.6,9.9),(.8,-3.4,0)),(S('i4b',1.2),(2.8,-.6,2.7),(-5.0,7.6,2.7)),(at('i4b','says',0,1.),(2.3,-.2,2.7),(-5.0,7.6,2.7)),(E('i4b'),(1.4,.4,2.7),(-5.0,7.6,2.8)),(S('i4c',1.4),(.9,3.4,2.1),(-.4,8.6,1.9)),(E('i4c'),(-.3,2.2,2.0),(.45,8.4,1.9)),(T4,(.5,1.4,4.2),(.4,9,1.6)))
def throne4(g,t):
    w=W(g,'throne');e=PD.at(t)[:3];I=[];P=[]
    I+=say(g,w,'Round four',(.5,-6.,5.4),1.35,t,T3+.7,E('i1',.2),gap=.05,dur=.9,yaw=PI)
    a=at('i2','spark',0,-1.4);q=seg(t,a,a+3.2);p,y=along([(.5,-18,0),(.5,3,0),S4],smooth(q));J=walk(t) if 0<q<1 else IDLE(t);y=y if q<1 else toward(S4,G4)
    if t>a: P+=player('Steve',p,y,J)+held(IT/'oak_sign.png',p,y,J);I.append(shade(g,*p,.6,.6))
    P+=player('Steve',G4,toward(G4,p),IDLE(t,2))+held(IT/'iron_axe.png',G4,toward(G4,p),IDLE(t,2));I.append(shade(g,*G4,.6,.6))
    I+=say(g,w,'1:28',(.5,-5.2,3.2),.9,t,at('i2','minute',0,-.2),S('i3',.2),yaw=PI)
    z=out(seg(t,S('i3',.2),S('i3',1.6)),3);b=out(seg(t,at('i3','seventeen',0,-.6),at('i3','seventeen',0,.8)),2) if 1 else 0;f=1-smooth(seg(t,S('i4b',.3),S('i4b',1.)))
    if f>0 and z>0:
        I+=bar(g,(3.05,YC(531),.03),.07*f,24*z,WHI,.9)
        for s in range(0,1064,180): I+=bar(g,(3.3,YC(s),.031),.55*f,.06,WHI,.9)+say(g,w,'%d:00'%(s//60),(4.35,YC(s)-.16,.04),.40,t,S('i3',.4)+s*.0008,S('i4b',.5),flat=True,face='ui',mode='near',gap=.01)
        I+=bar(g,(.5,YC(88)+(YC(557)-YC(88))*b/2,.03),2.9*f,(YC(557)-YC(88))*b,ORA,.85)
        I+=say(g,w,'7:49',(.5,YC(330),.08),.92,t,at('i3','almost',0,-.2),S('i4b',.5),flat=True,mode='near',col=(20,20,22),bright=.15,gap=.03)+say(g,w,'the Spark is here',(.5,YC(262),.08),.235,t,at('i3','almost',0,.5),S('i4b',.5),flat=True,face='ui',mode='near',col=(20,20,22),bright=.15,gap=.012)
    r=at('i4b','then',0,-.2);I+=screenat(g,w,'med4',lerp(1.,8.6,seg(t,S('i4b',.3),r)) if t<r else lerp(9.,17.5,seg(t,r,E('i4b',.5))),(-5.0,7.8,3.2),5.6,PD.at(E('i4b'))[:3],t,S('i4b',.3),S('i4c',.6),R4_+', 3:00',fps=12,crop=(.12,.2,.72))
    I+=say(g,w,'Gecko',G4+[0,0,2.25],.30,t,S('i4c',.6),T4,yaw=toward(G4,PD.at(E('i4c'))[:3]))+say(g,w,'“I’m the medic”',(.3,10.4,3.35),.36,t,at('i4c','tells',0,.2),T4-.2)+say(g,w,'The Spark',S4+[.1,0,2.25],.30,t,at('i4c','spark',0,-.1),T4,yaw=toward(S4,PD.at(E('i4c'))[:3]))
    f=w.shot(PD,t,I,P,8,0.,g0=(1.5,)*3,g1=(1.45,)*3,depth=True);return f*smooth(seg(t,T3,T3+.35))
# ───────────── 5  two stories, laid over the map
T5=S('i11',-.7);TR=R_at('throne');SW=[R_at('disco',-3,1),R_at('disco',-3,12),R_at('maze',-3,0),R_at('museum',0,0),R_at('library',2,0),R_at('cave',2,3)] if 0 else None
SNW=[R_at('disco',-1,-1),R_at('disco',-12,0),R_at('kitchen',0,-1.5),R_at('museum',0,-9),R_at('museum',0,-7),R_at('library',1.5,-1.),R_at('library',.5,-12),R_at('cave',.6,2.)]
GKW=[R_at('disco',2.5,1.),R_at('disco',-12,.9),R_at('kitchen',0,-.6),R_at('museum',.9,-9),R_at('museum',.9,-6),R_at('library',3.,0.),R_at('library',1.4,-12),R_at('cave',1.8,1.4)]
PE=keys((T4-.1,(24.5,-6,24),(24.5,22,0)),(S('i5',1.0),(24.0,8.0,9.0),(24.5,24.5,1.)),(E('i5'),(20,4.,12.),(22,22,1.)),(S('i6',.8),(3,-46,34),(1,-2,0)),(E('i6'),(1,-48,32),(0,-6,0)),(S('=snake4',1.),(2,-79,30),(0,-2,12)),(E('=snake4'),(-1,-77,29.5),(0,-2,12)),(S('i8',1.4),(10,-64,36),(5,-10,0)),(at('i8','library',0,.2),(3,-62,36),(1,-10,0)),(at('i8','crosses',0,.6),(-20,-46,18),(-20,-20,0)),(E('i8'),(-24.5,-39.5,8.4),(-23.5,-23,1.)),(E('=cave4'),(-22.5,-38.,7.6),(-23.5,-23,1.)),(S('i9',1.4),(-4,-46,30),(2,-4,0)),(at('i9','never',0,0.),(8,-20,22),(8,12,3)),(S('=dice4',.8),(6,-58,28),(12,14,13)),(E('=dice4'),(9,-56,27.5),(13,14,13)),(T5,(24.5,-16,13),(24.5,0,0)))
def stories(g,t):
    w=W(g,'rooms9');e=PE.at(t)[:3];I=[];P=[]
    A=TR+[2.5,-2.2,0];B=TR+[-2.6,-1.8,0]
    if t<S('i8'):
        a,b=tok(g,w,'Steve',A,0.,IDLE(t),'The Spark',e,t,S('i5',.3),k=.62 if t<S('i6') else 1.1);P+=a;I+=b;a,b=tok(g,w,'mb_Gecko',B,0.,IDLE(t,2),'Gecko',e,t,S('i5',.3),S('i6',-.2),k=.5);P+=a;I+=b
        z=out(seg(t,S('i5',.5),S('i5',1.3)),3);I+=bar(g,TR+[0,-1.4,.05],8*z,6*z,ORA,.55)
    I+=say(g,w,'1:28 to 9:17',TR+[0,-6.0,.10],.8,t,at('i5','know',0,-.2),S('i6',.5),flat=True)
    # Snake: disco, library, cave
    u=seg(t,at('=snake4','x') if 0 else S('=snake4',.9),E('=snake4',.2));k=1-smooth(seg(t,S('i9',.2),S('i9',1.)))
    if u>0 and k>0:
        I+=trail(g,SNW,smooth(u),BLU,.7,1.1*k);p,y=along(SNW,smooth(u))
        if t<S('i9',.6): a,b=tok(g,w,'mb_Snake',p if t<S('i8',.8) else SNW[-1],y if u<1 else 0.,walk(t) if u<1 else IDLE(t),'Snake',e,t,S('=snake4',.2),at('i8','fails',0,-.2),k=1.9);P+=a if t<at('i8','none',0,.3) else [];I+=b
    I+=screenat(g,w,'snake4',max(0,1.2+t-S('=snake4')),(0.,34,24.),42,PE.at(E('=snake4'))[:3],t,S('=snake4',-.5),S('i8',.5),W2,rim=.2)
    v=seg(t,at('i8','goes',0,-.1),at('i8','crosses',0,1.0))
    if v>0 and k>0:
        p,y=along(GKW,smooth(v));I+=trail(g,GKW,smooth(v),GRE,.7,1.1*k);a,b=tok(g,w,'mb_Gecko',p,y if v<1 else 0.,walk(t) if v<1 else IDLE(t),'Gecko',e,t,at('i8','gecko',0,-.1),at('i8','none',0,-.3),k=1.7 if t<at('i8','crosses',0,.3) else .85);P+=a if t<S('i9',.6) else [];I+=b
    for r,tx,wd in(('disco','10:40','disco'),('library','11:08 to 13:25','library')): I+=say(g,w,tx,R_at(r,0,0,8.6),1.9,t,at('i8',wd,0,-.1),at('i8','crosses',0,.5))
    I+=say(g,w,'13:33',R_at('cave',0,-5.6,.10),.95,t,at('i8','cave',0,-.1),S('i9',.3),flat=True)
    I+=say(g,w,'nobody here',R_at('cave',0,-1.,3.9),.8,t,at('i8','none',0,-.2),S('=cave4',-.1),yaw=toward(R_at('cave'),PE.at(E('i8'))[:3]))
    I+=screenat(g,w,'cave4',max(0,1.+t-S('=cave4')),R_at('cave',0,-1.2,3.3),7.6,PE.at(E('=cave4'))[:3],t,S('=cave4',-.4),S('i9',.4),W2,rim=.08)
    # Dice: greenhouse, maze
    DW=[R_at('greenhouse',0,-2),R_at('greenhouse',12,-.5),R_at('throne',-5,-3),R_at('throne',-5,-12) if 0 else R_at('throne',0,-3),R_at('throne',0,-12),R_at('maze',0,2)]
    u=seg(t,S('=dice4',.4),E('=dice4'));m=at('i9','second',0,-.2)
    if t>m: p,y=along(DW,smooth(u));a,b=tok(g,w,'mb_Dice',p,y if 0<u<1 else 0.,walk(t) if 0<u<1 else IDLE(t),'Dice',e,t,m,k=1.5);P+=a;I+=b+trail(g,DW,smooth(u),ORA,.7,1.1)
    I+=say(g,w,'never checked',R_at('greenhouse',0,-3.,6.0),1.1,t,at('i9','never',0,-.2),S('=dice4',.2))
    I+=screenat(g,w,'dice4',max(0,1.+t-S('=dice4')),(12.,40,22.5),34,PE.at(E('=dice4'))[:3],t,S('=dice4',-.4),T5-.1,W2,rim=.16)
    f=w.shot(PE,t,I,P,8,0.,**MD);return f*smooth(seg(t,T4,T4+.35)) if t<T4+.5 else f
# ───────────── 6  the maze: two and a half minutes, nobody passes
T6=S('i13',-.8);GM,RM=np.array([-.5,3.2,0]),np.array([1.7,4.6,0])
PF=keys((T5-.1,(4.2,-9.6,3.2),(.4,-6,1.6)),(S('i11',1.4),(4.6,-6.0,2.4),(.5,-1.6,1.6)),(at('i11','walk',0,0.),(3.2,-3.6,2.0),(.4,4.,1.8)),(at('i11','stand',0,0.),(4.6,-1.6,2.1),(-2.3,6.4,2.9)),(E('i11'),(3.8,-2.6,2.2),(-2.3,6.4,3.0)),(S('i12',1.4),(-1.2,-4.6,2.5),(.6,4,2.6)),(at('i12','library',0,.2),(-.4,-5.8,3.4),(.6,4,2.8)),(E('i12'),(.6,-6.8,4.2),(.6,4,2.8)),(T6,(.5,-7.6,5.2),(.5,4,2.4)))
def maze(g,t):
    w=W(g,'maze');e=PF.at(t)[:3];I=[];P=[];a=S('i11',-.7);q=seg(t,a,a+4.0)
    for n,p1,x,k in(('Gecko',GM,.1,0),('Rose',RM,1.2,.5)):
        p,y=along([(x,-8.4+k*2.4,0),(x,-1,0),p1],smooth(q));J=walk(t+k*.6) if q<1 else IDLE(t,k*4);y=y if q<1 else (toward(GM,RM) if n=='Gecko' else toward(RM,GM));P+=player('Steve',p,y,J)+(held(IT/'oak_sign.png',p,y,J) if n=='Gecko' else []);I+=[shade(g,*p,.6,.6)]+say(g,w,n,p+[0,0,2.22],.30,t,S('i11',1.6)+k,at('i11','walk',0,.2),yaw=toward(p,e))
    I+=screenat(g,w,'maze4',lerp(0,58,seg(t,at('i11','walk',0,0.),E('i11',.6))),(-3.2,6.6,3.6),5.4,PF.at(E('i11'))[:3],t,at('i11','walk',0,0.),S('i12',.6),R4_+', 15:00 to 16:00, sped up',fps=6)
    I+=say(g,w,'2:30 and nobody passes',(.6,5.6,4.45),.46,t,at('i11','nobody',0,-.8),S('i12',.9)) if 0 else []
    I+=say(g,w,'2:32, nobody passes',(-3.2,6.6,5.42),.40,t,at('i11','nobody',0,-.5),S('i12',.5),yaw=toward(np.array([-3.2,6.6,0]),PF.at(E('i11'))[:3]))
    for x,a_,b_,t0 in((-2.4,'Snake’s story','library, cave: not seen',at('i12','library',0,-.3)),(3.6,'Dice’s story','maze: not seen',at('i12','if',0,-.1))): I+=say(g,w,a_,(x,6.2,4.1),.52,t,t0,T6-.2)+say(g,w,b_,(x,6.2,3.62),.25,t,t0+.3,T6-.2,face='ui',gap=.012)
    f=w.shot(PF,t,I,P,8,0.,g0=(1.9,)*3,g1=(1.8,)*3,depth=True);return f*smooth(seg(t,T5,T5+.35))
# ───────────── 7  the two swaps
T7=S('i17',-.9);JU,GH,MZ=R_at('jungle',2.2,-2.6),R_at('greenhouse',-2.,-2.6),R_at('maze',.5,-.5)
PG=keys((T6-.1,(-11,-22,30),(-11,20,0)),(S('i13',1.2),(-22,8.4,8.2),(-22,23,.8)),(at('i13','jungle',0,.4),(-21,9.2,7.6),(-21.4,23,.8)),(at('i13','moved',0,.2),(-11,1.,17),(-11,21,0)),(E('i13'),(-9,.4,17),(-10,21,0)),(E('i14'),(-7,2.,16),(-8,21,0)),(at('i15','gecko',0,.2),(18,-22,20),(18,1,0)),(at('i15','lands',0,.1),(-4,-22,33),(1,12,0)),(E('i15'),(-15,-2,20),(-14,20,0)),(S('i16',1.4),(-6,2,14),(-5,21,0)),(at('i16','only',0,.2),(-1,3.6,10.4),(-.4,22,2.6)),(E('i16'),(-.2,5.,9.2),(-.2,22,2.8)),(T7,(-.2,12,6),(-1.,22,1.)))
def arc(a,b,q): return a+(b-a)*q+np.array([0,0,7.*math.sin(PI*q)])
def swaps(g,t):
    w=W(g,'rooms9');e=PG.at(t)[:3];I=[];P=[];s1=at('i13','suddenly',0,.1);s2=at('i15','swaps',0,.1);q1=smooth(seg(t,s1,s1+1.));q2=smooth(seg(t,s2+.9,s2+2.4))
    back=t>at('i14','spark',0,-.5)
    np_=arc(JU,GH,q1);sp_=arc(GH,JU,q1);sp2=arc(JU,MZ,q2) if q2>0 else sp_;gp=arc(MZ,JU,q2)
    a,b=tok(g,w,'mb_North',np_,0.,IDLE(t),'North',e,t,at('i13','north',0,-.1),k=.72);P+=a;I+=b
    if back or q2>0: a,b=tok(g,w,'Steve',sp2,0.,IDLE(t,3),'The Spark',e,t,at('i14','spark',0,-.2),at('i16','north',0,-.3),k=.72);P+=a;I+=b
    a,b=tok(g,w,'mb_Gecko',gp,0.,IDLE(t,1),'Gecko',e,t,at('i15','gecko',0,-.1),k=.72);P+=a;I+=b
    for A,B,col,t0 in((JU,GH,WHI,s1),(GH,JU,ORA,at('i14','trades',0,-.1)),(MZ,JU,GRE,s2+.9)):
        for i in range(2,15):
            z=out(seg(t,t0+i*.05,t0+i*.05+.3),3)*(1-smooth(seg(t,at('i16','north',0,.2),at('i16','north',0,.8))))
            if z>0: I+=bar(g,arc(A,B,(i+.5)/17)+[0,(.35 if col==ORA else 0),1.],.42*z,.42*z,col,1.5,up=True)
    I+=chatat(g,w,'north',(-11.,13.,5.0),12.5,PG.at(E('i13'))[:3],t,at('i13','greenhouse',0,-.9),S('i14',.6),R4_+', the meeting',yaw=0.)
    z=out(seg(t,at('i14','then',0,0.),at('i14','then',0,.6)),3)*(1-.0);I+=bar(g,R_at('greenhouse',0,-1.5,.05),9*z,7*z,ORA,.5)
    I+=say(g,w,'16:32',R_at('jungle',0,-6.5,.1),1.1,t,at('i15','lands',0,-.2),at('i16','north',0,.2),flat=True)
    I+=chatat(g,w,'green',R_at('greenhouse',-1.0,1.0,5.6),12.,PG.at(E('i16'))[:3],t,at('i16','only',0,-.1),T7+.2,R4_+', the meeting')
    f=w.shot(PG,t,I,P,8,0.,**MD);return f*smooth(seg(t,T6,T6+.35)) if t<T6+.5 else f
# ───────────── 8  Rose, and what the medic did not do
GD,RD=np.array([-.9,3.4,0]),np.array([1.6,4.2,0])
PH=keys((T7-.1,(.6,-1.4,8.4),(.8,4.4,0)),(S('i17',1.4),(2.6,-1.4,3.0),(.8,4.,.6)),(E('i17'),(1.6,-1.9,2.4),(.4,3.8,.9)),(at('i18','saved',0,0.),(-2.3,-.8,2.0),(-.5,3.6,1.5)),(at('i18','touch',0,.2),(-2.0,.2,1.8),(-.8,3.4,1.3)),(at('i18','maze',0,0.),(3.6,-2.6,2.2),(-2.5,6.4,2.95)),(E('i18'),(3.0,-3.,2.3),(-2.5,6.4,2.95)),(END,(1.2,-4.6,3.4),(-1.2,6,2.0)))
def rose(g,t):
    w=W(g,'maze');e=PH.at(t)[:3];I=[];P=[];y=toward(GD,RD);J=IDLE(t);u=smooth(seg(t,at('i18','touch',0,-.6),at('i18','touch',0,0.)))*(1-smooth(seg(t,at('i18','maze',0,-.3),at('i18','maze',0,.3))));J={**J,'ra':(lerp(J['ra'][0],-1.3,u),0,.1)}
    P+=fall(player('Steve',RD,-PI/2,{}),RD,1.);P+=player('Steve',GD,y,J);I+=[shade(g,*GD,.6,.6),shade(g,*(RD+[.0,0,0]),1.,.7)]
    em=at('i18','empty',0,-.2);b=at('i18','sign',0,-.2);c_=at('i18','axe',0,-.2)
    if t<em-.0 or t>at('i18','maze',0,0.): P+=held(IT/('iron_axe.png' if (t<em or t>c_) else 'oak_sign.png'),GD,y,J)
    I+=say(g,w,'Rose',(1.7,4.9,1.15),.34,t,S('i17',.0),S('i18',.2),yaw=toward(RD,e))+say(g,w,'Gecko',GD+[0,0,2.22],.32,t,at('i17','gecko',0,-.1),at('i18','maze',0,-.2),yaw=toward(GD,e))
    I+=say(g,w,'an empty hand',GD+[1.75,.4,1.62],.23,t,em,at('i18','maze',0,-.2),yaw=toward(GD,PH.at(at('i18','hand'))[:3]))
    I+=screenat(g,w,'maze4',lerp(4,56,seg(t,at('i18','maze',0,-.2),E('i18',.8))),(-3.4,6.6,3.6),5.4,PH.at(E('i18'))[:3],t,at('i18','maze',0,-.3),END-.6,R4_+', 15:00 to 16:00, sped up',fps=6,title='A sign or an axe',tk=.40)
    f=w.shot(PH,t,I,P,8,0.,g0=(1.9,)*3,g1=(1.8,)*3,depth=True);return f*smooth(seg(t,T7,T7+.35))*(1-smooth(seg(t,END-.9,END-.1)))
SC=[(T1,throne3),(T2,model3),(T3,court3),(T4,throne4),(T5,stories),(T6,maze),(T7,swaps),(1e9,rose)]
def frame(g,t):
    for i,(b,f) in enumerate(SC):
        if t<b: return f(g,t)*(1-smooth(seg(t,b-.22,b)))
if __name__=='__main__':
    print([round(b,1) for b,_ in SC],END) if len(sys.argv)<2 or sys.argv[1]=='-v' else main(frame,'p3',END)
