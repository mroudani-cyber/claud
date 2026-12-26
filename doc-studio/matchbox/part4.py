"""round five, the medic, and the museum.  part4.py at OUT t… | sheet t0 t1 n OUT | render | patch"""
from kit2 import *
from cues2 import Cue
c=Cue('p4');S,E,at,END=c.S,c.E,c.at,c.END
W2='Wifies, Solving the M4TCHB0X Mystery 2';R3_,R5_,R6_='MATCHBOX round three','MATCHBOX round five','MATCHBOX round six'
MG=dict(g0=(1.9,)*3,g1=(1.8,)*3,depth=True)
def man(g,w,skin,p,y,J,name,e,t,t0,t1=1e9,k=.34,thing=None): return player(skin,p,y,J)+(held(IT/thing,p,y,J) if thing else []),[shade(g,*p,.6,.6)]+say(g,w,name,np.array(p,float)+[0,0,2.24],k,t,t0,t1,yaw=toward(p,e))
# ───────────── 1  the maze: two players called North
NA,NB,GM=np.array([-3.4,4.4,0]),np.array([3.6,3.6,0]),np.array([.2,-1.4,0]);T1=S('j8a',-.7);sh=at('j5','crosses',0,.15);SCR=np.array([-3.0,7.6,3.7]);SCL=np.array([3.2,7.6,3.7])
PA=keys((-.3,(.5,-8.8,1.6),(.4,2,1.7)),(S('j1',.4),(.6,-8.0,2.0),(.3,4,2.6)),(E('j1'),(.4,-6.0,2.2),(.2,4.4,2.4)),(S('j2',1.2),(2.0,-3.6,2.3),(-2.4,7,3.0)),(E('j2'),(1.3,-3.0,2.4),(-2.4,7,3.0)),(S('j3',1.4),(-1.6,-3.6,2.3),(2.8,7,3.0)),(E('j3'),(-1.,-2.8,2.4),(2.9,7,3.0)),(S('j4',1.3),(.4,-4.6,2.3),(.1,4.6,1.6)),(E('j4'),(.3,-4.0,2.),(.1,4.6,1.5)),(at('j5','one',0,-.2),(-6.6,-.6,2.3),(.2,4.0,1.3)),(sh+.9,(-4.6,-1.,2.2),(2.0,3.8,1.3)),(E('j5',.2),(.2,-2.2,2.3),(3.3,3.8,1.3)),(S('j6',1.0),(1.4,-2.2,2.2),(-2.6,7,3.1)),(at('j6','spark',0,-.4),(-.6,-1.6,2.2),(-3.0,6.4,2.2)),(E('j6'),(-1.8,.4,2.0),(-3.4,4.6,1.7)),(S('j7',1.2),(-.8,-4.4,2.4),(.2,2,1.2)),(T1,(.2,-7.0,4.6),(.2,2,1.0)))
def maze5(g,t):
    w=W(g,'maze');e=PA.at(t)[:3];I=[];P=[];ld=smooth(seg(t,at('j5','pull',0,-.1),at('j5','pull',0,.6)));dn=smooth(seg(t,sh+.42,sh+1.1))
    I+=say(g,w,'Round five',(.2,6.6,4.9),1.05,t,.9,E('j1',.3),gap=.04,dur=.8)
    arr=t>S('j3',.3) or t<S('j2',.8)
    for n,p,q0 in((0,NA,NB),(1,NB,NA)):
        if n==1 and not arr: continue
        face=toward(p,GM) if ld<=0 else lerp(toward(p,GM),toward(p,q0),ld)
        if n and dn>0:
            P+=fall(player('Steve',p,face,{}),p,dn);I.append(shade(g,*p,.6,.6))
        else:
            J=AIM(ld) if 0<ld and t<S('j6',.6) else IDLE(t,n*3);u=t>S('j6',.6);P+=player('Steve',p,face,J)+(crossbow(p,face,J,ld if not u else 0,t<sh or bool(n)) if ld>0 else held(IT/'oak_sign.png',p,face,J));I.append(shade(g,*p,.6,.6))
        nm=lambda a,b,k=.42,y=None:say(g,w,a,p+[0,0,2.26],k,t,b[0],b[1],yaw=toward(p,e))
        I+=nm('North',(S('j1',1.4)+n*.5,E('j1',.4)));I+=nm('North',(S('j4',.2)+n*.35,at('j5','one',0,-.3)))
        if n: I+=nm('North',(at('j5','name',0,-.2),S('j6',.4)),.36)
        else: I+=nm('The Spark',(at('j6','spark',0,-.2),T1),.36)+say(g,w,'arrow used',p+[1.35,0,1.35],.25,t,at('j6','only',0,-.1),S('j7',.8),yaw=toward(p,e))
    if arr and t<sh: 
        z=out(seg(t,at('j4','spark',0,-.3),at('j4','spark',0,.4)),3)*(1-seg(t,at('j5','one',0,-.4),at('j5','one',0)))
        for p in(NA,NB): I+=bar(g,p+[0,0,.03],1.7*z,1.7*z,ORA,1.2)
    a,b=man(g,w,'Steve',GM,PI,IDLE(t,2),'Gecko',e,t,S('j7',.8),T1,.34,'oak_sign.png')
    if t<S('j2',.6) or t>S('j7',-.2): P+=a if t>S('j7',-.2) else [];I+=b if t>S('j7',-.2) else []
    q=seg(t,sh,sh+.45)
    if 0<q<1: d=NB-NA;P+=arrowat(NA+d*(.1+.9*q)+[0,0,1.42-.12*q],d)
    I+=screenat(g,w,'code5',max(0,(t-S('j2',.6))*2.6),SCR,5.6,PA.at(E('j2'))[:3],t,S('j2',.5),S('j3',.7),R5_+', 4:50, sped up',fps=8,title='The code from round two')
    I+=screenat(g,w,'north2',max(0,(t-S('j3',.5))*4.2),SCL,5.6,PA.at(E('j3'))[:3],t,S('j3',.4),S('j4',.6),R5_+', 6:38, sped up',fps=12,title='A second North')
    I+=screenat(g,w,'died5',max(0,t-S('j6',.2)),SCR,5.6,PA.at(S('j6',1.2))[:3],t,S('j6',.1),at('j6','spark',0,-.2),R5_+', 11:37',fps=12,crop=(.15,.05,.7))
    return w.shot(PA,t,I,P,8,0.,**MG)*(smooth(seg(t,0,.8)))
# ───────────── 2  three players, one question
T2=S('j10',-.7);LF,RT,MD_=np.array([-7.5,6.4,1.]),np.array([8.5,6.4,1.]),np.array([.5,1.6,0])
PB=keys((T1-.2,(.5,-14,6),(.5,3,1.5)),(S('j8a',1.2),(.5,-11.2,3.6),(.5,5,2.6)),(E('j8a'),(.5,-9.4,3.2),(.5,5,2.8)),(S('=arrows',.5),(.3,-8.4,3.2),(.5,5,3.3)),(E('=arrows'),(.5,-8.0,3.2),(.5,5,3.3)),(at('j9','actor',0,0.),(-1.4,-6.6,3.3),(-2.6,5.2,3.3)),(at('j9','plain',0,.2),(-1.6,-6.2,3.3),(-2.6,5.2,3.3)),(at('j9','original',0,.2),(2.0,-5.2,3.3),(3.8,5.2,3.5)),(E('j9'),(2.2,-4.2,3.3),(3.9,5.2,3.5)),(T2,(1.4,-6,4),(1.6,5,3.5)))
def asked(g,t):
    w=W(g,'court');e=PB.at(t)[:3];I=[];P=[];k=S('j9',-.2)
    for s,n,p,t0 in(('mb_Dice','Dice',LF,S('j8a',.2)),('mb_Snake','Snake',RT,S('j8a',.5)),('mb_Gecko','Gecko',MD_-[0,4.,0],S('j8a',-.2))):
        if n=='Gecko': y=PI
        else: y=toward(p,MD_)*.8
        a,b=man(g,w,s,p,y,IDLE(t,p[0]),n,e,t,t0,S('=arrows',-.2) if n!='Gecko' else E('j8a',.2),.55);P+=a if n!='Gecko' or t<E('j8a',.3) else [];I+=b if n!='Gecko' or t<E('j8a',.3) else []
    I+=say(g,w,'Do you still have your arrow?',(.5,5.4,4.75),.62,t,at('j8a','asks',0,-.1),S('=arrows',.1))
    I+=screenat(g,w,'arrows',max(0,1.+t-S('=arrows')) if t<S('j9') else min(3.8,.8+(t-S('j9'))*.45),(-2.7,5.,3.6),6.2,PB.at(at('j9','plain'))[:3],t,S('=arrows',-.4),T2-.1,W2)
    I+=chatat(g,w,'arrow',(4.7,5.,3.7),7.0,PB.at(E('j9'))[:3],t,S('=arrows',-.2),T2+.1,R5_+', the original chat')
    I+=say(g,w,'“Yes.”',(-2.7,4.9,5.85),.62,t,at('j9','plain',0,-.2),at('j9','original',0,.2),yaw=toward((-2.7,4.7),PB.at(at('j9','plain'))[:3]))+say(g,w,'“Yes?”',(4.7,4.9,5.0),.7,t,at('j9','question',0,-.2),T2,yaw=toward((4.7,4.7),PB.at(E('j9'))[:3]))
    f=w.shot(PB,t,I,P,8,0.,g0=(1.9,)*3,g1=(1.8,)*3,depth=True);return f*smooth(seg(t,T1,T1+.35))
# ───────────── 3  the plan, in the museum
T3=S('=medic',-.9);G0,LP,RP=np.array([0,-24.,0]),np.array([-21.,11,0]),np.array([21.,11,0])
PC=keys((T2-.2,(0,-50,3),(0,-10,4)),(at('j10','museum',0,0.),(0,-40,5.),(0,-6,5)),(at('j10','opposite',0,0.),(-1,-31,16),(-.5,0,0)),(E('j10'),(0,-31,17.5),(0,0,0)),(S('q1',1.),(6,-29,15.),(3.,-4,0)),(at('q1','marking',0,0.),(17.0,1.0,3.3),(20.6,11,1.6)),(T3,(18.2,3.6,2.8),(21.0,11,1.5)))
def plan(g,t):
    w=W(g,'museum');e=PC.at(t)[:3];I=[];P=[];ld=smooth(seg(t,at('j10','load',0,-.2),at('j10','load',0,.5)));m=at('q1','marking',0,-.1);q=smooth(seg(t,m-1.6,m))
    I+=say(g,w,'The museum',(0,-14,7.2),1.8,t,at('j10','museum',0,-.6),at('j10','opposite',0,-.3),gap=.04)
    for s,n,p,y in(('mb_Gecko','Gecko',G0,PI),('mb_Dice','Dice',LP,-.35),('mb_Snake','Snake',RP,.3)):
        J=AIM(ld) if ld>0 and n!='Gecko' else IDLE(t,p[0]);P+=player(s,p,y,J)+(crossbow(p,y,J,ld,True) if n!='Gecko' and ld>0 else []);I.append(shade(g,*p,.6,.6));big=t<m-1.6
        I+=say(g,w,n,p+[0,0,2.3 if not big else 2.5],1.5 if big else .42,t,at('j10','stand',0,-.4),m-1.7,yaw=toward(p,e)) if big else say(g,w,n,p+[0,0,2.24],.40,t,m-1.2,T3,yaw=toward(p,e))
    z=out(seg(t,at('j10','corners',0,-.4),at('j10','corners',0,.3)),3)*(1-seg(t,m-2.2,m-1.8))
    for p in(LP,RP): I+=bar(g,p+[0,0,.05],7*z,7*z,ORA,.9)
    I+=bar(g,RP+[0,0,.05],2.4*out(seg(t,m,m+.4),3),2.4*out(seg(t,m,m+.4),3),(235,60,45),1.2)
    p,y=along([(14.0,4.0,0),(18.6,8.4,0),RP+[-1.1,-.9,0]],q)
    if t>m-1.6: J=walk(t) if q<1 else {**IDLE(t),'ra':(-1.25*(1-smooth(seg(t,m+.3,m+.8))),0,.1)};P+=player('Steve',p,y,J);I+=[shade(g,*p,.6,.6)]
    I+=say(g,w,'marked before the test',RP+[.2,.2,3.0],.42,t,m+.1,T3,yaw=toward(RP,PC.at(T3)[:3]))
    f=w.shot(PC,t,I,P,8,0.,g0=(1.35,)*3,g1=(1.25,)*3);return f*smooth(seg(t,T2,T2+.35))
# ───────────── 4  two rounds, side by side, in the library
T4=S('q9a',-.7);A5,A3=np.array([-5.6,3.6,0]),np.array([5.8,3.6,0])
PD=keys((T3-.2,(.2,-8.4,3.2),(-3.8,4,2.6)),(S('=medic',.8),(-2.4,-5.8,2.6),(-4.1,4,2.9)),(at('=medic','x') if 0 else S('=medic',7.),(-3.2,-4.8,2.5),(-4.2,4,2.8)),(E('=medic'),(-3.8,-4.4,2.5),(-4.2,4,2.6)),(at('q4','two',0,-.4),(-2.6,-7.4,3.4),(-3.,4,2.6)),(S('q5',.6),(3.8,-6.2,2.8),(5.8,4,2.4)),(at('q5','dice',0,.2),(4.6,-4.8,2.5),(6.0,4,2.4)),(S('=target',.4),(5.2,-5.4,2.6),(5.6,4,2.9)),(E('=target'),(5.7,-5.0,2.6),(5.6,4,2.9)),(S('q7',1.2),(5.2,-4.2,2.4),(5.6,4,2.6)),(E('q7'),(5.6,-3.8,2.4),(5.6,4,2.6)),(S('q8',1.8),(.1,-10.6,4.0),(.1,3.6,2.0)),(E('q8'),(.1,-9.6,3.8),(.1,3.6,2.0)),(T4,(.1,-9.0,3.7),(.1,3.6,2.0)))
def pages(g,t):
    w=W(g,'library');e=PD.at(t)[:3];I=[];P=[];w8=S('q8',.6)
    e5,e3=PD.at(E('=medic'))[:3],PD.at(E('=target'))[:3];eW=PD.at(E('q8'))[:3];b=smooth(seg(t,w8,w8+1.));e5=lerp(e5,eW,b);e3=lerp(e3,eW,b)
    I+=say(g,w,'Round five',(-4.2,5.0,5.15),.70,t,T3+.5,1e9,yaw=toward((-4.2,5.),e5))+say(g,w,'Round three',(5.8,5.0,5.15),.70,t,at('q4','back',0,-.2),1e9,yaw=toward((5.8,5.),e3))
    I+=screenat(g,w,'medic',max(0,1.+t-S('=medic')),(-4.2,4.4,3.35),5.2,e5,t,S('=medic',-.5),S('q4',.5),W2)
    I+=chatat(g,w,'medic',(-4.2,4.0,1.05),5.2,e5,t,S('=medic',.6),S('q4',.5))
    I+=screenat(g,w,'target',max(0,1.+t-S('=target')),(5.6,4.4,3.35),5.2,e3,t,S('=target',-.5),S('q7',.4),W2)
    I+=chatat(g,w,'target',(5.6,4.0,1.0),5.2,e3,t,S('=target',.3),S('q7',.4))
    for s,n,p,a_,b_ in(('mb_Snake','Snake',(3.9,3.0,0),S('q5',.5),at('q5','dice',0,.3)),('mb_Dice','Dice',(7.0,2.8,0),at('q5','dice',0,-.3),S('=target',-.3))):
        if a_<t<S('=target',-.2): x,y=man(g,w,s,np.array(p,float),toward(p,e)*.8,IDLE(t,p[0]),n,e,t,a_,S('=target',-.3),.36);P+=x;I+=y
    I+=say(g,w,'a medic should not say it',(5.6,3.4,3.72),.36,t,at('q5','never',0,-.8),S('=target',-.4),yaw=toward((5.6,3.4),PD.at(E('q5'))[:3]))
    I+=chatat(g,w,'suspect',(5.6,4.0,2.9),5.6,PD.at(E('q7'))[:3],t,S('q7',.6),S('q8',.8),R3_+', the original chat')
    I+=chatat(g,w,'target',(5.0,3.8,3.0),6.8,eW,t,w8+.7,1e9,R3_+', Dice')+chatat(g,w,'medic',(-4.8,3.8,2.9),6.8,eW,t,w8+.9,1e9,R5_+', Dice')
    I+=say(g,w,'a warning',(5.0,3.7,1.35),.62,t,at('q8','knows',0,-.1),1e9,yaw=toward((5.,3.7),eW))+say(g,w,'genius',(-4.8,3.7,1.0),.62,t,at('q8','genius',0,-.2),1e9,yaw=toward((-4.8,3.7),eW))
    f=w.shot(PD,t,I,P,8,0.,g0=(1.6,)*3,g1=(1.5,)*3,depth=True);return f*smooth(seg(t,T3,T3+.35))
# ───────────── 5  what the plan leaves open
T5=S('k1',-1.2);F3=[np.array([-3.4,1.6,0]),np.array([.5,1.6,0]),np.array([4.4,1.6,0])];gk=at('q11','last',0,-.5)
PE=keys((T4-.2,(-2,-9.,4.),(-5,6,3)),(S('q9a',1.),(-3.6,-5.6,3.0),(-6.4,6.4,2.9)),(E('q9a'),(-3.8,-4.6,3.0),(-6.2,6.4,2.9)),(S('=immortal',.5),(-2.8,-4.4,3.1),(-4.6,6.4,3.1)),(E('=immortal'),(-3.0,-4.0,3.1),(-4.6,6.4,3.1)),(S('q10',1.2),(-2.8,-2.8,3.),(-3.6,6.,3.1)),(E('q10'),(-2.9,-2.2,3.),(-3.6,6.,3.1)),(S('q11',1.4),(.5,-9.6,3.6),(.5,2,1.9)),(E('q11'),(.5,-7.4,2.9),(.5,2,1.7)),(S('q12',1.4),(4.0,-4.6,2.9),(6.6,6.4,2.8)),(at('q12','claim',0,-.6),(4.2,-3.8,2.9),(6.6,6.4,2.8)),(at('q12','gecko',0,.3),(3.4,-3.6,3.),(4.2,6.,3.2)),(E('q12'),(3.7,-2.8,3.),(4.2,6.,3.2)),(S('q13',1.4),(-2.,-7.4,3.4),(-3.,6,2.7)),(E('q13'),(-2.6,-5.2,3.0),(-4.6,6,2.8)),(S('j11',1.3),(.5,-8.2,3.2),(.5,6,3.)),(E('j11'),(.5,-6.2,3.1),(.5,6,3.)),(T5,(.5,-5,3.),(.5,6,3.)))
def open_(g,t):
    w=W(g,'court');e=PE.at(t)[:3];I=[];P=[];tri=S('q11',.2)<t<S('q12',.6)
    for s,n,p,t0 in(('mb_Dice','Dice',LF,T4+.3),('mb_Snake','Snake',RT,S('q12',.2))):
        if not tri: P+=player(s,p,toward(p,e)*.7,IDLE(t,p[0]));I+=[shade(g,*p,.6,.6)]+say(g,w,n,p+[0,0,2.25],.42,t,t0,yaw=toward(p,e))
    I+=say(g,w,'nobody can be marked',(-3.0,6.,2.6),.36,t,at('q9a','plan',0,0.),S('=immortal',-.2),yaw=toward((-3.0,6.),PE.at(E('q9a'))[:3]))
    I+=screenat(g,w,'immortal',max(0,1.+t-S('=immortal')),(-3.2,6.2,3.75),5.4,PE.at(E('=immortal'))[:3],t,S('=immortal',-.4),S('q10',.6),W2)
    I+=chatat(g,w,'safe',(-3.2,6.0,1.45),5.4,PE.at(E('=immortal'))[:3],t,S('=immortal',.4),S('q10',.6))
    I+=chatat(g,w,'safe',(-2.3,5.2,3.5),6.2,PE.at(E('q10'))[:3],t,S('q10',.7),S('q11',.6),R5_+', the original chat')+say(g,w,'except the medic',(-2.3,5.0,1.85),.40,t,at('q10','mark',0,-.2),S('q11',.5),yaw=toward((-2.3,5.),PE.at(E('q10'))[:3]))
    if tri:
        d=smooth(seg(t,gk,gk+.6))
        for i,(s,n) in enumerate((('mb_Dice','Dice'),('mb_Gecko','Gecko'),('mb_Snake','Snake'))):
            p=F3[i];y=toward(p,e)*.6;X_=player(s,p,y,IDLE(t,i) if n!='Gecko' or d<=0 else {});P+=fall(X_,p,d) if n=='Gecko' else X_;I+=[shade(g,*p,.6,.6)]+say(g,w,n,p+[0,0,2.25],.42,t,tri*S('q11',.3)+i*.12,S('q12',.3) if n!='Gecko' else gk-.1,yaw=toward(p,e))
        I+=say(g,w,'3 players left',(.5,-1.6,.04),.70,t,S('q11',.4),gk-.3,flat=True)+say(g,w,'2 left, game over',(.5,-1.6,.04),.70,t,gk+.3,S('q12',.3),flat=True)
        I+=bar(g,F3[1]+[0,0,.03],1.9*out(seg(t,at('q11','medic',0,-.2),at('q11','medic',0,.3)),3),1.9,(235,60,45),1.2)
    I+=say(g,w,'agreed to the same plan',(5.0,6.0,4.5),.42,t,at('q12','agreed',0,-.1),at('q12','gecko',0,-.2),yaw=toward((5.,6.),PE.at(at('q12','claim'))[:3]))
    I+=chatat(g,w,'jjk',(3.6,5.6,3.6),5.0,PE.at(E('q12'))[:3],t,at('q12','gecko',0,-.1),S('q13',.6),R5_+', the original chat')+say(g,w,'just kidding?',(3.6,5.2,2.1),.42,t,at('q12','kidding',0,-.4),S('q13',.5),yaw=toward((3.6,5.2),PE.at(E('q12'))[:3]))
    I+=chatat(g,w,'target',(-2.6,5.6,4.2),5.4,PE.at(E('q13'))[:3],t,at('q13','only',0,-.1),S('j11',.5),R3_)+chatat(g,w,'medic',(-2.6,5.4,2.2),5.4,PE.at(E('q13'))[:3],t,at('q13','reads',0,-.3),S('j11',.5),R5_)
    I+=chatat(g,w,'orido',(.5,5.4,3.7),6.4,PE.at(E('j11'))[:3],t,S('j11',.7),T5+.1,R5_+', the original chat')+say(g,w,'“Or I do”',(.5,5.0,1.9),.75,t,at('j11','or',0,-.1),T5)
    f=w.shot(PE,t,I,P,8,0.,g0=(1.9,)*3,g1=(1.8,)*3,depth=True);return f*smooth(seg(t,T4,T4+.35))
# ───────────── 6  round six: who is standing on the right
RWY=[(1.5,-42,0),(1.6,-30,0),(4,-25,0),(13,-17.,0),(18.5,-3,0),RP];kL,kR=S('k5'),S('k6')
PF=keys((T5-.1,(0,-60,2.),(0,-20,3)),(S('k1',.8),(0,-47,2.4),(0,-16,5)),(E('k1'),(0,-35,4.6),(0,-4,6)),(S('k2',1.4),(13.5,3.4,3.0),(20.6,11.,2.0)),(E('k2'),(16.6,5.4,2.4),(20.9,11.2,2.0)),(S('k3',1.6),(-1.3,-50,2.2),(.3,-40,2.15)),(E('k3'),(-1.2,-48.8,2.2),(.3,-40,2.2)),(S('k4',1.),(-2,-31,13.),(3,-8,0)),(at('k4','right',0,.1),(3,-31,16.5),(2,0,0)),(at('k4','other',0,.2),(-1,-31,17.5),(-.5,0,0)),(E('k4'),(-3,-30.5,16.5),(-2,0,0)),
 (S('k5',1.2),(2.2,-28.4,2.4),(-.4,-20,1.8)),(at('k5','left',0,-.2),(-14.5,-6,3.2),(-20,10,2.2)),(at('k5','left',0,.9),(-17.8,4.4,2.3),(-18.9,12,2.3)),(E('k5'),(-17.5,4.9,2.2),(-18.8,12,2.3)),(at('k6','right',0,-.1),(8,6,3.4),(17,12,2.4)),(at('k6','right',0,1.),(16.9,4.4,2.3),(18.3,12,2.3)),(E('k6'),(17.2,5.0,2.2),(18.2,12,2.3)),
 (S('k7',1.4),(5,-32,3.0),(-5,-10,2.7)),(E('k7'),(3.4,-34,2.6),(-2,-16,2.3)),(S('k8',1.2),(-9.,-4,3.2),(-17,6,3.)),(E('k8'),(-10.,-3,3.),(-17,6,3.)),(S('k9',1.0),(-2.6,-31,2.6),(1.4,-20,2.7)),(E('k9'),(-2.0,-29.6,2.6),(1.4,-20,2.7)),(S('k10',1.6),(0,-32,3.2),(0,-10,3.4)),(END,(0,-44,4.2),(0,-8,3.4)))
def six(g,t):
    w=W(g,'museum');e=PF.at(t)[:3];I=[];P=[];go=at('k4','runs',0,-.4);gq=smooth(seg(t,go,at('k4','right',0,.6)));kc=S('k7')
    I+=say(g,w,'Round six',(0,-8,8.4),2.0,t,S('k1',.3),S('k2',.6),gap=.05,dur=.8)
    # the player from the corridor
    ph3=S('k3',.2)<t<S('k5',.4)
    if ph3: p,y=along(RWY,gq);mv=0<gq<1;J=walk(t) if mv else IDLE(t);y=y if gq>0 else 0.;y=y if gq<1 else .3
    else: p,y,J=RP,.30,IDLE(t*.8,2.)
    P+=player('Steve',p,y,J)+(held(IT/'oak_sign.png',p,y,J) if ph3 else crossbow(p,y,J,0));I.append(shade(g,*p,.6,.6))
    if ph3 and gq>0: I+=trail(g,RWY,gq,ORA,.8,1.2)
    I+=say(g,w,'from the corridor',RP+[-5.3,-1,4.0],1.08,t,at('k4','right',0,.2),S('k5',.2),yaw=0.)
    # the other one
    ld=smooth(seg(t,at('k5','loaded',0,0.),at('k5','loaded',0,.5)));JL=AIM(ld) if ld>0 and t<S('k8') else IDLE(t,1);P+=player('Steve',LP,-.35,JL)+crossbow(LP,-.35,JL,ld if t<S('k8') else 0,ld>0);I.append(shade(g,*LP,.6,.6))
    I+=say(g,w,'already inside',LP+[2,-1,4.2],1.35,t,at('k4','other',0,-.1),S('k5',.2),yaw=0.)
    # Gecko
    gp=G0;run=seg(t,at('k7','ran',0,-.5),E('k7',1.0))
    if t>kc and run>0: gp,gy=along([G0,(1.5,-30,0),(1.2,-46,0)],run)
    else: gy=PI
    if S('k5',-.2)<t<S('k9'): J=walk(t*1.3) if 0<run<1 else IDLE(t,3);P+=player('Steve',gp,gy,J)+held(IT/'oak_sign.png',gp,gy,J);I+=[shade(g,*gp,.6,.6)]+say(g,w,'Gecko',gp+[0,0,2.24],.34,t,S('k5',.4),S('k8',.2),yaw=toward(gp,e))
    I+=say(g,w,'Right',RP+[-.1,0,2.3],.55,t,at('k2','right',0,-.1),S('k3',.3),yaw=toward(RP,PF.at(E('k2'))[:3]))
    I+=screenat(g,w,'corr6',lerp(3.5,11.8,seg(t,S('k3',.4),E('k3'))),(-.1,-38.4,2.5),3.2,PF.at(E('k3'))[:3],t,S('k3',.4),S('k4',.4),R6_+', 4:45',fps=12)
    I+=say(g,w,'“Hey there Gecko”',(-.1,-38.5,3.66),.24,t,at('k3','hey',0,-.2),S('k4',.3),yaw=toward((-.1,-38.5),PF.at(E('k3'))[:3]))
    I+=screenat(g,w,'run6',lerp(0,14,seg(t,S('k4'),E('k4'))),(0,-6,6.4),8.6,PF.at(at('k4','right'))[:3],t,at('k4','museum',0,-.4),S('k5',.3),R6_+', 6:07',fps=12,rim=.10)
    I+=screenat(g,w,'left',4.2+t-at('k5','left'),(-17.5,13.6,2.6),4.6,PF.at(E('k5'))[:3],t,at('k5','left',0,-.3),at('k6','right',0,.1),R6_+', 8:31',title='Left: loaded')
    I+=screenat(g,w,'right',4.5+(t-at('k6','right')),(17.5,13.6,2.6),4.6,PF.at(E('k6'))[:3],t,at('k6','right',0,-.2),S('k7',.5),R6_+', 8:31',title='Right: empty, 15 seconds',tk=.36)
    I+=say(g,w,'the code word goes left',(-7.5,-9,4.6),.95,t,at('k7','code',0,-.1),S('k8',.3),yaw=toward((-7.5,-9),PF.at(E('k7'))[:3]))
    I+=say(g,w,'1:40 with the answer',(-16.2,6.5,3.4),.6,t,S('k8',.4),S('k9',.2),yaw=toward((-15.5,6.5),PF.at(E('k8'))[:3]))
    I+=screenat(g,w,'end',lerp(9.,13.8,seg(t,S('k9',.2),S('k10',1.))),(1.6,-21.,3.0),6.0,PF.at(E('k9'))[:3],t,S('k9',.2),S('k10',1.0),R6_+', 10:12')
    I+=say(g,w,'never got to vote',(0,-12,4.2),1.25,t,at('k10','never',0,-.2),END-1.)
    f=w.shot(PF,t,I,P,8,0.,g0=(1.3,)*3,g1=(1.2,)*3);return f*smooth(seg(t,T5,T5+.5))*(1-smooth(seg(t,END-1.,END-.1)))
SC=[(T1,maze5),(T2,asked),(T3,plan),(T4,pages),(T5,open_),(1e9,six)]
def frame(g,t):
    for i,(b,f) in enumerate(SC):
        if t<b: return f(g,t)*(1-smooth(seg(t,b-.22,b)))
if __name__=='__main__':
    print([round(b,1) for b,_ in SC],END) if len(sys.argv)<2 or sys.argv[1]=='-v' else main(frame,'p4',END)
