"""part 1: two mysteries, one rhythm, the title"""
import math,numpy as np;from cues import *;import paper as P
def sm(a,b,t): q=min(1.,max(0.,(t-a)/(b-a))) if b>a else float(t>=a);return q*q*q*(q*(q*6-15)+10)
def eo(a,b,t,k=4): q=min(1.,max(0.,(t-a)/(b-a)));return 1-(1-q)**k
lp=lambda a,b,q:a+(b-a)*q
def path(K,t):
    """K: (time it leaves, time it arrives, x,y,z, look dx, dy, roll).  moves blend, the camera is never quite still"""
    v=np.array(K[0][2:],float)
    for k in K[1:]: v=v+(np.array(k[2:],float)-v)*sm(k[0],k[1],t)
    return v
ALX=['sX7-uHzs6UE','Bnj_6LrQy4Y','Qof9K0vVOrg'];MBX=['n9xpEzx2Zxo','cZJJOsgrEYg','8ElmDwkQViE','DozJ3GOqQ7w'];C1,C2=(9.6,0.),(41.,0.);RY=-7.4;TY=-17.6;X5=37.6;X6=49.5
STR=[('sX7-uHzs6UE',(120,205,120),.47),('1-F1oCFPiIM',(240,196,110),.5),('DoY6S4BpiXU',(232,86,70),.44),('NAVY',(110,176,236),.5),('CARN',(206,150,232),.5)]
def setup(v,ids):
    T=v.tex;T('clock',P.clock(1100));T('hh',P.hand_(.40,.12,.062,P.INK));T('mh',P.hand_(.64,.12,.046,P.INK));T('sh',P.hand_(.58,.20,.016,P.RED,1100,.54));L=P.label;gy=(120,112,102)
    T('alex',P.tear(P.printed(P.thumb(ALX[0]),1800),3,10,13));T('alexb',P.tear(P.printed(P.thumb(ALX[1]),1200,(96,120,150),7),8,10,12));T('mb',P.tear(P.printed(P.thumb(MBX[3]),1800),14,10,13));T('mbb',P.tear(P.printed(P.thumb('dmwAJjVQRNc'),1200,(150,84,74),7),18,10,12))
    for k,i in enumerate(ALX+MBX): T(f'p{k}',P.tear(P.printed(P.thumb(i),900),20+k,6,9))
    T('l_alex',L('playing with alex','special-elite-400',84,sub=('xXCraftykingXx','oswald-500',44,gy)));T('l_mb',L('Matchbox Round 5','special-elite-400',84,sub=('MATCHBOX','oswald-500',44,gy),seed=4));T('l_d1',L('December 4, 2024','oswald-600',70,seed=6));T('l_d2',L('July 12, 2025','oswald-600',70,seed=7))
    for k,s in enumerate(('00:44:50','00:44:53','00:44:56','16:14:52','16:14:55','16:14:58','16:15:00')): T(f't{k}',L(s,'jetbrains-mono-700',64,P.RED if 0 else P.INK,seed=30+k,px=30,py=16))
    T('ring',P.ring(760,170,2,10))
    for k,m in enumerate(('JANUARY','FEBRUARY','MARCH','APRIL','MAY','JUNE','JULY')): T(f'm{k}',L(m,'oswald-700',120,seed=40+k,px=60,py=30))
    s=P.Image.new('RGBA',(2400,60),(0,0,0,0));d=P.ImageDraw.Draw(s);d.line((10,30,2390,30),fill=(222,214,196,255),width=5);[d.line((60+k*228,8,60+k*228,52),fill=(222,214,196,255),width=5) for k in range(11)];T('rule',s)
    T('w0',P.tear(P.printed(P.thumb(ids['alexfilm']),1100),61,8,11));T('w1',P.tear(P.printed(P.thumb(ids['mbfilm']),1100),62,8,11));T('l_w',L('Wifies','oswald-600',72,seed=9))
    for k,(i,c,x) in enumerate(STR):
        im=P.thumb(ids.get(i,i));h=im.height;w=int(h*.46);x0=int(max(0,min(im.width-w,im.width*x-w/2)));T(f's{k}',P.tear(P.printed(im.crop((x0,0,x0+w,h)),820,c,9,k),70+k,13,16))
    b=P.PR.paper(3300,560,(245,240,226),4,False);f=P.F('anton-400',400);d=P.ImageDraw.Draw(b);d.text((1650,285),'THREE SECONDS',font=f,fill=P.INK,anchor='mm');T('title',P.tear(b,80,12,16));[T(f'sc{k}',P.tear(P.PR.paper(500,340,(236,229,212),k,False),90+k,12,12)) for k in range(4)]
def clk(o,c,h,m,s,w=4.4):
    x,y=c;o.append(dict(k='clock',x=x,y=y,z=0,w=w,sh=1.,lift=.22))
    for i,(k,a) in enumerate((('hh',h),('mh',m),('sh',s))): o.append(dict(k=k,x=x,y=y,z=.05+.035*i,w=w*.86,r=-a,sh=.55,lift=.05+.02*i,o=i))
def ticks(K,t):
    """a station clock: the hand jumps, and trembles for a moment"""
    a=K[0][1]
    for w,s in K[1:]:
        if t>=w: u=t-w;a=s-math.exp(-u*17)*math.cos(u*62)*(s-pv)*1.
        else: break
        pv=s
    return a
def run(K):
    """(time, second) pairs: the seconds in between are shared out evenly"""
    o=[(-9,K[0][1])];
    for (a,x),(b,y) in zip(K,K[1:]):
        for j in range(1,y-x+1): o.append((a+(b-a)*j/(y-x),x+j))
    return o
R1=run([(9.0,44),(at('a2','fifty')+.05,50)])+run([(at('a3','A')-.4,50),(at('a3','fifty')+.05,53)])[1:]+run([(at('a3','fifty')+.05,53),(at('a3','fifty',1)+.05,56)])[1:]
F_=[at('a4','fifty')+.05,at('a4','fifty',1)+.02,at('a4','fifty',2)+.02,at('a4','two',1)+.05]
R2=run([(28.6,48),(F_[0],52)])+run([(F_[0],52),(F_[1],55)])[1:]+run([(F_[1],55),(F_[2],58)])[1:]+run([(F_[2],58),(F_[3],60)])[1:]
def sec(R,t):
    a=R[0][1];u=9.
    for w,s in R[1:]:
        if t>=w: a=s;u=t-w
    return a-(math.exp(-u*17)*math.cos(u*60) if u<1 else 0)
def drop(O,t,t0,k,x,y,z,w,r=0.,d=.42,**q):
    """a photo is laid down: it comes from the side of the camera, turns a little, and settles"""
    if t<t0-d*.75: return
    u=eo(t0-d*.75,t0+d*.6,t,3);O.append(dict(k=k,x=x+(1-u)*.5,y=y+(1-u)*.55,z=z+(1-u)*2.6,w=w,r=r+(1-u)*11,tilt=(1-u)*26,a=min(1.,u*4),sh=u,lift=.08+(1-u)*.9,**q))
CAM=[(0,0,-.30,.78,3.3,0,0,.03),(1.1,5.2,-.5,.1,7.6,.4,-.1,-.01),(S('a2')-.7,S('a2')+1.1,C1[0]+.9,.05,7.2,.5,0,.0),(at('a2','at')-.2,at('a2','fifty')+.1,C1[0]-1.1,1.05,3.1,.15,0,.035),(E('a2')-.3,E('a2')+1.1,12.7,.05,8.7,-.3,0,-.008),(S('a3')+1.5,E('a3'),12.8,-.05,8.2,.25,0,.008),
 (S('a4')-.45,S('a4')+2.15,31.,.1,7.6,-.7,0,0),(S('a4')+2.2,at('a4','Fourteen')-.4,31.3,.1,6.9,.3,0,.01),(at('a4','Fourteen')-.75,at('a4','Fourteen')+.7,C2[0]+3.1,.1,8.2,-.4,0,0),(F_[0]-1,E('a4'),C2[0]+2.95,0,7.9,.3,0,-.01),
 (S('a5')-.75,S('a5')+.55,X5+3.9,RY,8.8,0,0,0),(S('a5')+.9,at('a5','One')-.2,X5+3.8,RY,7.9,.2,0,.006),(at('a5','One')-.55,at('a5','One')+.75,X5+11.6,RY,8.6,-.3,0,0),(TK[0]-.85,TK[0]+.05,X6,TY,9.0,0,0,0),(TK[0],TK[2]+.05,X6,TY,9.8,0,0,0),(TK[2],TK[2]+2.6,X6,TY,9.1,0,0,0)]
def scene(t):
    x,y,z,dx,dy,ro=path(CAM,t);w=lambda s,f,a:a*math.sin(t*f+s);e=(x-dx*1.6+w(1,.71,.05),y+dy+w(2,.57,.04)+.12,z+w(3,.43,.05));a=(x+w(4,.5,.02),y+w(5,.6,.02),0);cam=(e,a,40,ro+w(6,.33,.003),z+.0,46.);o=[]
    if t<S('a2')+1.6:
        o+=[dict(k='alexb',x=2.4,y=.9,z=-3.2,w=8.2,r=5,g=.42),dict(k='sc0',x=-5.6,y=2.2,z=-2.,w=2.2,r=24,g=.5),dict(k='alex',x=0,y=0,z=0,w=6.4,r=-1.2,sh=1.,lift=.3),dict(k='sc1',x=3.6,y=-2.35,z=2.6,w=1.1,r=-30,g=.55),dict(k='sc2',x=-3.9,y=2.6,z=2.9,w=1.0,r=14,g=.5)]
        drop(o,t,at('a1','called')-.1,'l_alex',-1.35,-1.62,.45,3.5,2.);
        if t>at('a1','friend')-.1: o.append(dict(k='ring',x=-.2,y=.70,z=.03,w=2.3,r=-1.,reveal=eo(at('a1','friend')-.1,at('a1','friend')+.65,t,2),o=5,at=(0,0,0)))
    if S('a2')-1.2<t<S('a4')+1.6:
        s=sec(R1,t);clk(o,C1,(44+s/60)*.5,(44+s/60)*6,s*6);o.append(dict(k='alexb',x=C1[0]+4,y=1.5,z=-4,w=9,r=-4,g=.22));drop(o,t,at('a2','December'),'l_d1',C1[0]-.2,-1.72,.5,2.5,-1.5)
        P3=((14.55,1.72),(14.95,.0),(14.5,-1.72));tt=(at('a2','midnight')+.15,at('a3','fifty')+.05,at('a3','fifty',1)+.05)
        for k in range(3): drop(o,t,tt[k],f'p{k}',P3[k][0],P3[k][1],.1+.05*k,2.75,(-2,1.6,-1)[k]);drop(o,t,tt[k]+.18,f't{k}',P3[k][0]+2.05,P3[k][1]-.35,.42,1.55,(2,-2,1.5)[k])
    if S('a4')-.6<t<at('a4','Fourteen')+.6:
        for k in range(7): o.append(dict(k=f'm{k}',x=15.5+k*1.42,y=(.75,-.8,.35,-.45,1.0,-.95,.1)[k],z=(.6,-1.2,1.8,-.4,.9,-1.6,.5)[k],w=2.3,r=(-4,3,2,-3,5,-2,-1)[k],sh=.0))
        o+=[dict(k='mbb',x=33.6,y=1.,z=-3.2,w=8.4,r=-5,g=.42),dict(k='mb',x=31.2,y=0,z=0,w=6.4,r=1.4,sh=1.,lift=.3),dict(k='sc3',x=34.7,y=2.4,z=2.6,w=1.,r=30,g=.5),dict(k='sc1',x=27.6,y=-2.4,z=2.2,w=1.2,r=-12,g=.5)];drop(o,t,at('a4','recordings')-.1,'l_mb',29.9,-1.62,.45,3.5,-2.)
    if at('a4','Fourteen')-1.2<t<S('a5')+.6:
        s=sec(R2,t);clk(o,C2,(16+(14+s/60)/60)*30,(14+s/60)*6,s*6);drop(o,t,at('a4','afternoon'),'l_d2',C2[0]-.2,-1.72,.5,2.3,1.5);o.append(dict(k='mbb',x=C2[0]+4,y=1.5,z=-4,w=9,r=4,g=.2));P4=((45.35,2.02),(46.3,.67),(45.3,-.67),(46.2,-2.02))
        for k in range(4): drop(o,t,F_[k],f'p{3+k}',P4[k][0],P4[k][1],.1+.04*k,2.35,(-1.8,1.4,-1.,1.8)[k]);drop(o,t,F_[k]+.18,f't{3+k}',P4[k][0]+(1.75 if k%2 else -1.65),P4[k][1]-.3,.42,1.4,(2,-2,1.5,-1.5)[k])
    if S('a5')-1.1<t<TK[0]+.3:
        x0=X5;q=.95
        for r,(yy,K,n) in enumerate(((RY+1.55,(50,53,56),0),(RY-1.55,(52,55,58,60),3))):
            o.append(dict(k='rule',x=x0+q*5-.02,y=yy-1.02,z=0,w=q*10*2400/2280,reveal=eo(S('a5')+.1+.2*r,S('a5')+1.6+.2*r,t,3)))
            for j,s in enumerate(K):
                p=max(0,1-abs(t-(at('a5','same')+(s-K[0])*.13))/.22);drop(o,t,S('a5')+.35+.12*j+.2*r,f'p{n+j}',x0+q*(s-K[0]),yy+.08,.1+.03*j+.35*p,1.95,(-2,1.5,-1,2)[j]);drop(o,t,S('a5')+.55+.12*j+.2*r,f't{n+j}',x0+q*(s-K[0]),yy-.66,.45+.35*p,1.15,(1,-1.5,1,-1)[j])
            drop(o,t,at('a5','made')+.25*r,f'w{r}',X5+13.6,yy,.2,4.3,(-1.5,1.5)[r])
        drop(o,t,at('a5','YouTuber'),'l_w',X5+13.2,RY,.7,1.5,-3.)
    if S('a5')-1.1<t<TK[1]: o+=[dict(k='mbb',x=X5+5.5,y=RY+3.9,z=-4.5,w=9,r=6,g=.16,a=1-sm(TK[0]-1.1,TK[0]-.5,t)),dict(k='alexb',x=X6+1.5,y=RY-5.2,z=-4,w=9,r=-7,g=.2,a=1-sm(TK[0]-1.1,TK[0]-.5,t))]
    if t>TK[0]-.9:
        for k in range(5):
            j=(0,1,2,1,0)[k];T0=TK[j];u=eo(T0-.28,T0+.32,t,4);d=1 if k%2 else -1
            if t>T0-.28: o.append(dict(k=f's{k}',x=X6+(k-2)*2.72,y=TY+d*(1-u)*7.5+d*.18*sm(T0,T0+4,t),z=(-.6,.15,-1.1,.25,-.5)[k],w=3.05,r=(1.4,-1.,.6,-.8,1.2)[k],sh=.9,lift=.35,g=.92))
        if t>TK[2]-.2: u=eo(TK[2]-.2,TK[2]+.22,t,4);o.append(dict(k='title',x=X6,y=TY-1.45,z=1.3+(1-u)*3.6,w=7.6,r=-1.6-(1-u)*5,a=min(1,u*3),sh=1.,lift=.3+.6*(1-u)))
    return cam,o
E0,E1=0.,S('b1')
