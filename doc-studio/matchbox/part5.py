"""the case, the layer under it, the end.  part5.py at OUT t… | sheet t0 t1 n OUT | render | patch"""
from kit2 import *
from cues2 import Cue
c=Cue('p5');S,E,at,END=c.S,c.E,c.at,c.END
W2='Wifies, Solving the M4TCHB0X Mystery 2'
CT=dict(g0=(1.9,)*3,g1=(1.8,)*3,depth=True);LP,RP,G0=np.array([-21.,11,0]),np.array([21.,11,0]),np.array([0,-24.,0]);LF,RT=np.array([-7.5,6.4,1.]),np.array([8.5,6.4,1.])
# ───────────── 1  what the recording shows
T1=S('m4',-.8);RWY=[(1.6,-30,0),(4,-25,0),(13,-17.,0),(18.5,-3,0),RP]
PA=keys((-.3,(8,-6,3.4),(16,8,2.4)),(S('m1',1.6),(12.6,1.0,2.8),(18.8,11,2.2)),(at('m2','corridor',0,-.6),(15.4,3.2,2.5),(20.0,11.4,2.0)),(at('m2','test',0,.2),(17.4,5.4,2.2),(20.8,11.4,1.9)),(E('m2'),(17.9,6.0,2.1),(20.9,11.4,1.85)),(S('m3',1.4),(19.4,7.6,1.95),(20.95,11.2,1.85)),(E('m3'),(19.7,8.1,1.9),(21.0,11.2,1.85)),(T1,(19.0,6.8,2.1),(20.9,11.2,1.9)))
def know(g,t):
    w=W(g,'museum');e=PA.at(t)[:3];I=[];P=[];J=IDLE(t*.8,2.);y=.30
    P+=player('Steve',RP,y,J)+crossbow(RP,y,J,0);I.append(shade(g,*RP,.6,.6))
    I+=trail(g,RWY,seg(t,at('m2','corridor',0,-1.2),at('m2','corridor',0,.4)),ORA,.5,1.1*(1-smooth(seg(t,S('m3'),S('m3',.8)))))
    I+=say(g,w,'The Spark',RP+[0,0,2.24],.42,t,at('m2','spark',0,-.2),S('m3',.4),yaw=toward(RP,PA.at(E('m2'))[:3]))
    I+=say(g,w,'no name shown',RP+[0,0,2.22],.235,t,at('m3','name',0,-.3),T1,yaw=toward(RP,PA.at(E('m3'))[:3]))
    f=w.shot(PA,t,I,P,8,0.,g0=(1.35,)*3,g1=(1.25,)*3);return f*smooth(seg(t,0,.9))
# ───────────── 2  both sides on one wall
T2=S('n1',-1.1);YW=8.6
WD=[('hit',60,'The arrow hit Dice',(-11.4,6.0),at('m5','arrow',0,-.2),(1.,3.4)),('dframe',24,'No second swap seen',(-7.5,6.0),at('m5','nothing',0,-.2),(1.5,3.)),('dback',24,'“Shot in the back”',(-3.6,6.0),at('m5','description',0,-.2),(.4,5.5)),('dice4',24,'The maze: not seen',(-11.4,3.55),at('m6','second',0,-.2),(1.,5.)),('greenhouse',0,'Names the greenhouse',(-3.6,3.55),at('m6','names',0,-.3),None)]
WS=[('snake4',24,'A false story',(4.6,6.0),at('m4','story',0,-.3),(1.,6.)),('rooms',24,'Near Rose in round three',(8.5,6.0),at('m4','near',0,-.3),(.8,4.)),('spark3',12,'The Spark says “Dice”',(12.4,6.0),at('m4','introduced',0,-.3),(25.,33.))]
IT_=((0,'a swap inside those 18 seconds'),(1,'Dice, picked at random'),(2,'already facing Gecko, sign in hand'));tI=(at('m8','eighteen',0,-.6),at('m8','random',0,-.7),at('m8','facing',0,-.6))
PB=keys((T1-.2,(.5,-13,4.6),(.5,8,3.4)),(S('m4',1.6),(4.4,-5.4,4.0),(6.6,8,4.2)),(at('m4','near',0,.2),(6.4,-4.6,4.0),(8.4,8,4.3)),(at('m4','introduced',0,.4),(8.4,-4.0,4.0),(10.2,8,4.4)),(E('m4'),(7.8,-4.4,4.0),(9.6,8,4.4)),(S('m5',1.6),(-7.0,-5.0,4.0),(-9.6,8,4.4)),(at('m5','nothing',0,.4),(-6.4,-4.4,4.0),(-7.6,8,4.4)),(at('m5','description',0,.4),(-5.2,-4.0,4.0),(-5.4,8,4.4)),(at('m6','second',0,.4),(-7.4,-3.6,3.6),(-9.4,8,3.6)),(at('m6','names',0,.5),(-5.8,-3.4,3.5),(-5.6,8,3.5)),(at('m7','one',0,.2),(-2.6,-7.6,3.5),(-4.0,6,3.9)),(E('m7'),(-3.0,-6.4,3.4),(-4.0,6,3.9)),
 (S('m8',1.4),(1.6,-16.2,4.9),(1.2,6,6.1)),(E('m8'),(.9,-14.4,4.8),(.7,6,6.2)),(S('m9',1.0),(.0,-15.2,4.8),(.2,6,6.1)),(E('m9'),(.3,-14.4,4.8),(.4,6,6.2)),(S('m10',1.6),(.5,-16.4,5.0),(.5,6,5.6)),(E('m10'),(.5,-14.8,4.8),(.5,6,5.4)),(S('m11',1.4),(-4.6,-7.4,3.4),(-6.9,6.4,5.0)),(E('m11'),(-5.4,-5.4,3.2),(-7.2,6.4,5.0)),(T2,(-5.2,-6,3.4),(-7.1,6.4,5.0)))
def case(g,t):
    w=W(g,'court');e=PB.at(t)[:3];I=[];P=[]
    for s,n,p,t0 in(('mb_Dice','Dice',LF,T1+.4),('mb_Snake','Snake',RT,T1+.6)): P+=player(s,p,toward(p,(.5,-10))*.7,IDLE(t,p[0]));I+=[shade(g,*p,.6,.6)]+say(g,w,n,p+[0,0,2.25],.46,t,t0,yaw=toward(p,e))
    for nm,fps,ti,(x,z),t0,ct in WD+WS:
        if t<t0-.05: continue
        y=.10*(x-(-7.5 if x<0 else 8.5))/4*-1 if 0 else 0.
        if ct: I+=screenat(g,w,nm,lerp(ct[0],ct[1],(math.sin(-PI/2+(t-t0)*PI/max(4.,ct[1]-ct[0]))+1)/2),(x,YW,z),3.5,e,t,t0,1e9,yaw=0.,fps=fps,title=ti if z>5 else '',tk=.235)+(say(g,w,ti,(x,YW-.1,z-1.32),.235,t,t0+.4,yaw=0.) if z<5 else [])
        else: I+=chatat(g,w,'green',(x,YW,z),3.7,e,t,t0,1e9,yaw=0.)+say(g,w,ti,(x,YW-.02,z-.60),.235,t,t0+.4)
    for nm,x,z,wd,t0 in(('arrow',-4.4,2.75,3.6,at('m7','question',0,-.5)),('medic',-.3 if 0 else -.2,2.75,3.8,at('m7','genius',0,-1.4))): I+=chatat(g,w,nm,(x,5.4,z-.4),wd,e,t,t0,S('m8',.4),yaw=0.)
    z1,z2=S('m9',.1),S('m10',.4)
    I+=say(g,w,'If it is Snake',(.5,8.4,10.1),.62,t,S('m8',.5),z1)+say(g,w,'If it is Dice',(.5,8.4,10.1),.62,t,z1+.4,z2)
    for (i,tx),t0 in zip(IT_,tI): I+=say(g,w,tx,(.5,8.4,9.25-i*.72),.36,t,t0,z1)
    I+=say(g,w,'nothing had to happen',(.5,8.4,9.1),.46,t,at('m9','nothing',0,-.2),z2)
    I+=say(g,w,'Not proof',(.5,8.4,8.6),1.0,t,at('m10','proof',0,-.3),at('m10','one',0,.2))
    I+=say(g,w,'needs a coincidence',(8.5,YW-.1,8.0),.52,t,at('m10','needs',0,-.1),S('m11',.5))+say(g,w,'does not',(-7.5,YW-.1,8.0),.52,t,at('m10','other',0,.1),S('m11',.5))
    I+=say(g,w,'it could be wrong',(-7.5,YW-.1,8.05),.62,t,at('m11','could',0,-.1),T2)
    f=w.shot(PB,t,I,P,8,0.,**CT);return f*smooth(seg(t,T1,T1+.35))
# ───────────── 3  seven items in a hotbar
T3=S('o1',-1.2);TX=lambda i:(i-3)*1.5;A_,B_='AFYPJGC','CHARLIE';sf=at('n2','moved',0,-.1)
PCm=keys((T2-.1,(-3,-12,5.6),(0,6,3.4)),(S('n1',1.5),(-1.4,-6.6,3.7),(0,4,3.7)),(E('n1'),(-.6,-5.6,3.7),(0,4,4.0)),(at('n2','seven',0,0.),(-2.4,-5.8,3.4),(-.6,4,3.4)),(at('n2','letter',0,0.),(-1.6,-5.4,3.3),(-.3,4,3.3)),(sf+1.,(1.4,-5.6,3.3),(.2,4,3.3)),(E('n2'),(.6,-4.6,3.2),(0,4,3.3)),(S('n3',1.4),(-1.8,-6.8,3.5),(-.4,4,3.5)),(at('n3','two',0,-.2),(1.3,-6.2,3.4),(.75,4,3.4)),(at('n3','third',0,0.),(1.6,-5.8,3.4),(.8,4,3.4)),(E('n3'),(2.4,-6.0,3.4),(1.3,4,3.5)),(S('n4',1.4),(0,-7.4,3.6),(0,4,3.7)),(E('n4'),(.8,-6.4,3.5),(0,4,3.7)),(T3,(.4,-8.6,5.4),(0,4,5.8)))
ZH=lambda t:smooth(seg(t,at('n2','seven',0,-.6),at('n2','seven',0,.9)))
def layer(g,t):
    w=W(g,'night');e=PCm.at(t)[:3];I=[];P=[]
    I+=screenat(g,w,'hot',lerp(.7,2.7,seg(t,S('n1'),at('n2','letter'))),(0,4.,4.35),7.4,e,t,T2+.5,at('n2','letter',0,-.6),W2+', 16:33',yaw=0.,crop=(lerp(0,.25,ZH(t)),lerp(0,.5,ZH(t)),lerp(1,.5,ZH(t))))
    for i in range(7):
        t0=at('n2','first',0,-.5)+i*.12;t1=S('n3',.3)+i*.05
        I+=chatat(g,w,f'it{i}',(TX(i),4.0,3.1),1.16,e,t,t0,t1,yaw=0.)
        q=smooth(seg(t,sf+i*.13,sf+i*.13+.35))
        if t<sf+i*.13+.2: I+=say(g,w,A_[i],(TX(i),3.9,4.35),.80,t,at('n2','letter',0,-.1)+i*.10,sf+i*.13+.2,yaw=0.)
        I+=say(g,w,B_[i],(TX(i),3.9,4.35+.0*q),.80,t,sf+i*.13+.18,t1,yaw=0.)
    I+=screenat(g,w,'poster',lerp(0,7.5,seg(t,S('n3'),E('n3'))),(-2.6,4.2,4.0),5.8,e,t,S('n3',.4),S('n4',.4),W2+', 16:40',yaw=0.)
    for tx,sb,z,t0 in(('5718','an older story',4.78,at('n3','two',0,-.2)),('204','an older story',3.70,at('n3','two',0,.2)),('480','no story yet',2.62,at('n3','four',0,-.2))): I+=say(g,w,tx,(2.7,2.6,z),.73,t,t0,S('n4',.4),yaw=0.)+say(g,w,sb,(4.85,2.6,z+.03),.224,t,t0+.3,S('n4',.4),yaw=0.,face='ui',gap=.012)
    I+=say(g,w,'BlinderMC',(0,4,4.6),1.0,t,at('n4','channel',0,.2),T3,yaw=0.)+say(g,w,'the next story, not the Spark',(0,4,3.4),.52,t,at('n4','nothing',0,-.2),T3,yaw=0.)
    f=w.shot(PCm,t,I,P,8,0.,g0=(1.,)*3,g1=(1.,)*3);return f*smooth(seg(t,T2,T2+.35))
# ───────────── 4  the museum, the last time
EC=E('o2',2.0);CR=(('Footage','MATCHBOX, rounds one to six'),('','Wifies, Solving the M4TCHB0X Mystery 2'),('The code','BlinderMC22 and Rumblr'),('Music','Scott Buckley, CC BY 4.0'))
PD=keys((T3-.1,(0,-29,17),(0,0,2)),(S('o1',1.2),(0,-28.6,8.4),(0,0,3)),(E('o1'),(0,-27.6,3.2),(0,-4,3.2)),(S('o2',.8),(-15.6,2.2,3.0),(-20,11,2.2)),(E('o2'),(-18.4,6.2,2.1),(-20.6,11.4,1.9)),(EC,(-18.8,6.8,2.05),(-20.7,11.4,1.95)),(END,(-18.9,7.0,2.05),(-20.7,11.4,1.95)))
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import flow as FL
@lru_cache(2)
def credits(W_,H_):
    im=Image.new('L',(W_,H_));d=ImageDraw.Draw(im);F=lambda f,s:ImageFont.truetype(str(FL.FONT/f'{FL.FACE[f]}.ttf'),int(s*H_));b=F('ui',.040);h=F('ui',.028);y=.34
    for a,l in CR:
        if a: y+=.035;d.text((W_*.26,(y+.006)*H_),a,font=h,fill=130)
        d.text((W_*.40,y*H_),l,font=b,fill=225);y+=.07
    return (np.asarray(im,np.float32)[...,None]/255)**2.2*.9*np.ones(3,np.float32)
def last(g,t):
    w=W(g,'museum');e=PD.at(t)[:3];I=[];P=[];ld=smooth(seg(t,S('o2',1.2),S('o2',1.9)))
    for p,y,k in((LP,-.35,ld),(RP,.30,0)): J=AIM(k) if k>0 else IDLE(t,p[0]);P+=player('Steve',p,y,J)+crossbow(p,y,J,k,k>0);I.append(shade(g,*p,.6,.6))
    f=w.shot(PD,t,I,P,8,0.,g0=(1.35,)*3,g1=(1.25,)*3)*smooth(seg(t,T3,T3+.5));f=f*(1-smooth(seg(t,EC-.8,EC+.2)));return f if t<EC else f+credits(g.w,g.h)*smooth(seg(t,EC+.1,EC+.9))*(1-smooth(seg(t,END-1.,END-.2)))
SC=[(T1,know),(T2,case),(T3,layer),(1e9,last)]
def frame(g,t):
    for i,(b,f) in enumerate(SC):
        if t<b: return f(g,t)*(1-smooth(seg(t,b-.22,b)))
if __name__=='__main__':
    print([round(b,1) for b,_ in SC],EC,END) if len(sys.argv)<2 or sys.argv[1]=='-v' else main(frame,'p5',END)
