"""part 8: the test for the next one, and the credits"""
import math,numpy as np;from cues import *;import paper as P;from kit import *;from p1 import clk,ALX,sec
h1,h2,h3,h4,h5=(S(f'h{k}') for k in range(1,6));CX,KX=26.,35.4;T5=[at('h5','Fifty')+.05,at('h5','Fifty',1)+.05,at('h5','Fifty',2)+.05];BL=E('h5')+3.6;FIN=BL+10.5
NUM=(('5718','Hummer'),('204','Kane'),('480',''))
def setup(v,ids):
    T=v.tex;L=P.label;thread(v)
    i=P.PR.paper(1500,1900,(232,223,200),70,False);d=P.ImageDraw.Draw(i);d.rectangle((60,60,1440,1840),outline=P.INK,width=10);d.text((750,190),'THREE NUMBERS',font=P.F('oswald-600',110),fill=P.INK,anchor='mm');d.line((160,290,1340,290),fill=P.INK,width=6);d.text((750,1740),'from a poster in the Wifies shop, redrawn',font=P.F('special-elite-400',52),fill=(104,96,86),anchor='mm');T('post',P.tear(i,701,10,14))
    for k,(n,_) in enumerate(NUM): T(f'n{k}',P.words(n,'anton-400',400,P.INK));T(f'nr{k}',P.words(n,'anton-400',400,P.RED))
    T('hu',L('Hummer5718','oswald-700',110,seed=702));T('ka',L('Kane204','oswald-700',110,seed=703));T('un',L('? ? ? 480','oswald-700',110,seed=704));T('kf',P.tear(P.printed(P.thumb('0cq6v-GxwlA'),900),705,7,10));T('by',L('theory by BlinderMC22 and Rumblr','special-elite-400',64,seed=706));T('bv',P.tear(P.printed(P.thumb('v1J4VBUAEoc'),900),707,7,10))
    for k,i in enumerate(('sX7-uHzs6UE','DozJ3GOqQ7w','60C5dcEfGnY')): T(f'was{k}',P.tear(P.printed(P.thumb(i),900),740+k,7,10))
    g=P.PR.paper(900,506,(34,33,37),13,False);P.ImageDraw.Draw(g).text((450,253),'?',font=P.F('anton-400',320),fill=P.RED,anchor='mm');T('was3',P.tear(g,744,8,12));[T(f'wl{k}',L(s,'oswald-600',70,seed=745+k)) for k,s in enumerate(('Alex','Matchbox','Avery','the next one'))]
    T('card',card('…480',None,71));T('q',pen('?',150))
    for k in range(4):
        w=(1400,1700,1500,1450)[k];s=P.Image.new('RGB',(w,430),(20,19,22));d=P.ImageDraw.Draw(s);[d.rectangle((x,65,x+510,365),fill=(44,43,49)) for x in range(14,w,524)]
        for x in range(18,w,52): d.rounded_rectangle((x,18,x+26,46),6,fill=(226,221,208));d.rounded_rectangle((x,384,x+26,412),6,fill=(226,221,208))
        T(f't{k}',P.tear(s,710+k,3,4,'lr'))
    i=P.Image.new('RGBA',(40,2000),(0,0,0,0));d=P.ImageDraw.Draw(i);[d.rounded_rectangle((13,y,27,y+62),7,fill=(*P.RED,255)) for y in range(10,1960,100)];T('gate',i);T('wait',L('waiting?','special-elite-400',84,seed=715));g=P.PR.paper(1200,675,(34,33,37),9,False);P.ImageDraw.Draw(g).polygon([(510,220),(510,455),(720,338)],fill=(226,220,206));T('vid',P.tear(g,716,8,11));T('ring',P.ring(900,230,4,11))
    T('s1',L('1.  the day it was created','oswald-600',80,seed=717));T('s2',L('2.  the seconds','oswald-600',80,seed=718))
    T('clock',P.clock(1100));T('hh',P.hand_(.40,.12,.062,P.INK));T('mh',P.hand_(.64,.12,.046,P.INK));T('sh',P.hand_(.58,.20,.016,P.RED,1100,.54))
    for k,(i,s) in enumerate(zip(ALX,('00:44:50','00:44:53','00:44:56'))): T(f'a{k}',P.tear(P.printed(P.thumb(i),900),720+k,6,9));T(f'l{k}',L(s,'jetbrains-mono-700',64,seed=725+k,px=30,py=16))
    g=P.PR.paper(900,506,(238,232,216),12,False);d=P.ImageDraw.Draw(g);d.text((450,253),'480',font=P.F('anton-400',300),fill=P.INK,anchor='mm');T('a3',P.tear(g,730,8,12));T('l3',L('__:__:__','jetbrains-mono-700',64,seed=731,px=30,py=16))
    i=P.Image.new('RGBA',(1920,1080),(0,0,0,0));d=P.ImageDraw.Draw(i);c=(236,230,214);y=130;d.text((960,y),'THREE SECONDS',font=P.F('anton-400',92),fill=c,anchor='mm')
    def sp(x,y,h,rows):
        d.text((x,y),h,font=P.F('oswald-600',38),fill=(170,162,146))
        for k,r in enumerate(rows): d.text((x,y+62+k*48),r,font=P.F('oswald-500',38),fill=c)
    sp(200,260,'Stories and channels shown',['Wifies','xXCraftykingXx','MATCHBOX','AveryTheMayo','KNIGHTS','navy208','TheNick56','Old Minecraft Reuploads','AndrewGaming67','XtremeGamer11 Reuploads, Indomitable Sloth,','Twifies, dhutchins333']);sp(1070,260,'The three numbers',['Theory by BlinderMC22 and Rumblr']);sp(1070,440,'Data',['Public YouTube feeds and channel pages,','read on December 26 and 27, 2026 (UTC)']);sp(1070,640,'Music',['Scott Buckley: The Vision, Signal to Noise,','Computations, I Walk With Ghosts, Decoherence,','Tears in Rain, The Long Dark','CC BY 4.0, scottbuckley.com.au']);T('cred',i)
Y3=(1.25,-.15,-1.5)
WX_=-15.;HIS=at('h1','His')
K=[(0,0,WX_-1.5,0,9.2,.4,0,.0),(h1-.6,at('h1','one'),WX_+.1,0,9.6,-.2,0,.005),(HIS-.45,HIS+.45,0,-.1,8.0,.2,0,0),(HIS+.4,at('h1','numbers'),0,-.2,7.4,.2,0,.006),(at('h1','Fifty')-.4,at('h1','Fifty')+.6,0,.55,5.6,-.3,0,0),(at('h1','Two')-.4,at('h1','Two')+.4,0,-.35,5.6,.2,0,0),(at('h1','four',1)-.4,at('h1','four',1)+.4,0,-1.15,5.4,-.1,0,0),(h2-.6,h2+.7,2.8,-.1,9.2,.2,0,0),(at('h2','YouTubers')-.5,at('h2','YouTubers')+.6,2.9,-.55,8.6,-.2,0,.005),
   (h3-.7,h3+.6,CX,0,7.6,.3,0,0),(at('h3','waiting')-.6,at('h3','waiting')+.4,CX+3.2,0,9.6,-.2,0,.004),(h4-.5,h4+.5,CX-.6,.1,8.2,.2,0,0),(at('h4','Look')-.4,at('h4','Look')+.5,CX+.15,-.8,5.3,-.1,0,0),(at('h4','Then')-.3,h5-.3,KX+.2,0,9.8,.2,0,0),(T5[0]-.3,T5[0]+.3,KX+1.1,-.05,10.2,0,0,0),(T5[2]+.8,T5[2]+2.4,KX+1.2,-.3,10.6,-.1,0,0),(BL,BL+.05,200,0,8.,0,0,0)]
RR=[(-9,44)]+[(lp(at('h4','Then'),T5[0],j/6),44+j) for j in range(1,7)]+[(lp(T5[0],T5[1],j/3),50+j) for j in range(1,4)]+[(lp(T5[1],T5[2],j/3),53+j) for j in range(1,4)]+[(T5[2]+1.+k,57+k) for k in range(4)]
def scene(t):
    x,y,z,dx,dy,ro=path(K,t);w=lambda s,f,a:a*math.sin(t*f+s);o=[]
    if t>=BL: u=(t-BL);return ((200,0,8.),(200,0,0),42,0,8.,0.),[dict(k='cred',x=200,y=0,z=0,w=10.92,a=sm(.5,1.2,u)*(1-sm(9.4,10.2,u)))]
    cam=((x+dx*1.6+w(1,.7,.05),y+dy+w(2,.6,.04),z),(x,y,0),42,ro+w(5,.4,.003),z,26.)
    if t<HIS+.6:
        for k in range(4):
            xx=WX_+(k-1.5)*2.75;yy=(.25,-.15,.2,-.1)[k];tt=h1-.75+k*.12 if k<3 else at('h1','another')-.05;drop(o,t,tt,f'was{k}',xx,yy,0,2.6,(-2,1.5,-1.2,2.)[k]);drop(o,t,tt+.25,f'wl{k}',xx,yy-1.05,.3,(.75,1.15,.85,1.5)[k],(1.5,-1.5,1.2,-1.)[k])
    if t<h3+.4:
        o.append(dict(k='post',x=0,y=0,z=0,w=5.0,r=-1.,sh=.6));tt=(at('h1','Fifty')-.05,at('h1','Two')-.05,at('h1','four',1)-.05)
        for k in range(3):
            a=eo(tt[k]-.08,tt[k]+.22,t);ww=(2.8,2.15,2.2)[k];o.append(dict(k=f'n{k}',x=0,y=Y3[k],z=.05,w=ww*(1+(1-a)*.5),a=a,at=(0,0,0),o=3))
        drop(o,t,at('h2',"players'")-.05,'hu',3.95,1.2,.4,2.6,-1.5);drop(o,t,at('h2','names')+.15,'ka',3.75,-.3,.4,2.1,1.5);drop(o,t,at('h2','stories')-.1,'kf',6.6,-.1,-.4,3.1,2.);drop(o,t,at('h2','YouTubers')-.05,'by',5.3,-2.75,.5,3.6,-1.);drop(o,t,at('h2','next')-.1,'un',3.85,-1.75,.4,2.2,-1.5)
    if h3-1.<t<at('h4','Then')+.7:
        ww=3.4;o.append(dict(k='card',x=CX,y=0,z=0,w=ww,r=-1.2,sh=.7,g=lp(.22,1.,sm(h3+.3,at('h3','channel')+.5,t))));o.append(dict(k='gate',x=CX+7.0,y=0,z=0,w=.13,h=6.4,a=1-sm(h4-.1,h4+.5,t)))
        for k in range(4): a=eo(at('h3','recordings')-1.2+k*.12,at('h3','recordings')-.6+k*.12,t);ln=(2.3,2.8,2.5,2.4)[k]*1.35;o.append(dict(k=f't{k}',x=CX+6.6-ln/2-(1-a)*2,y=2.0-k*1.3,z=.02*k,w=ln,g=.42,a=a*(1-sm(h4-.1,h4+.5,t))))
        drop(o,t,at('h3','waiting'),'wait',CX+8.3,.3,.3,1.8,-2.) if t<h4+.3 else 0
        n=len(o);drop(o,t,h4+.05,'vid',CX-.4,.55,1.3,3.4,2.)
        u=sm(at('h4','video')+.1,at('h4','video')+.75,t)
        for q in o[n:]: q['x']-=u*9;q['r']+=u*50
        s=ww/960;gx,gy=CX+(330-450)*s+.35,(560-745)*s;l=at('h4','day')-.05
        if t>l: o.append(dict(k='ring',x=CX+.02,y=gy-.02,z=.03,w=3.2,reveal=eo(l,l+.6,t,2),o=7,at=(CX,0,0)))
        drop(o,t,at('h4','day')+.1,'s1',CX+.45,-2.35,.4,2.5,-1.5)
    if t>at('h4','Then')-.6:
        s=sec(RR,t);clk(o,(KX-2.6,.15),(44+s/60)*.5,(44+s/60)*6,s*6,5.2)
        for i,q in enumerate(o[-3:]): q['at']=(KX-2.6,.15,0);q['o']=3+i
        drop(o,t,at('h4','seconds')-.1,'s2',KX-2.7,-2.75,.5,2.3,-1.)
        for k in range(3): drop(o,t,T5[k],f'a{k}',KX+3.0,2.05-k*1.5,.05*k,2.35,(-2,1.6,-1)[k]);drop(o,t,T5[k]+.14,f'l{k}',KX+5.0,1.85-k*1.5,.35,1.5,(2,-2,1.5)[k])
        e=T5[2]+1.5;drop(o,t,e,'a3',KX+3.05,2.05-4.5,.2,2.35,1.4,d=.6);drop(o,t,e+.45,'l3',KX+5.05,1.85-4.5,.35,1.5,-2.)
    return cam,o
