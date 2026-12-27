"""part 4: every gap between two uploads, then eight seconds at their real length, then the same second of the clock three times"""
import math,json,numpy as np;from datetime import datetime as D;from cues import *;import paper as P;from p1 import sm,eo,lp,path,drop,clk
J_=json.loads((P.H/'assets/txt/gaps.json').read_text())['u'];t0_,t1_=D(2021,1,1),D(2027,1,1);X_=lambda d:-6.6+13.4*(d-t0_).total_seconds()/(t1_-t0_).total_seconds()
ROW=sorted(J_.items(),key=lambda q:q[1][0]);UP=[];GAP=[]
for r,(n,V) in enumerate(ROW):
    V=[D.fromisoformat(v) for v in V];y=5.4-r*.62
    UP+=[(X_(v),y) for v in V];GAP+=[(n.strip(),(b-a).total_seconds(),(X_(a)+X_(b))/2,y) for a,b in zip(V,V[1:])]
AY=-8.6;LX=lambda g:-6.6+13.2*(math.log10(g)-.15)/8.05;SZ=.27;BIN={};DOT=[]
for n,g,x,y in sorted(GAP,key=lambda q:(q[1],q[0])): b=round(LX(g)/SZ);k=BIN.get(b,0);BIN[b]=k+1;DOT.append((n,g,x,y,b*SZ,AY+.24+k*SZ))
assert len(DOT)==123 and sum(d[1]<=3 for d in DOT)==5
LEN=[('Round 2',19+16/60,'n9xpEzx2Zxo','19:16'),('Round 3',24+7/60,'cZJJOsgrEYg','24:07'),('Round 4',20+35/60,'8ElmDwkQViE','20:35'),('Round 5',19+58/60,'DozJ3GOqQ7w','19:58')];M=.155;TX_=19.;CX=44.;GX=68.;HX=93.
T0=E('d3')+.8;LAND=[T0,T0+3,T0+6,T0+8]                                          # 16:14:52, :55, :58, 16:15:00 — played at their real speed
S2=[('Round 3','December 19, 2025','9KrPAJkxXBU'),('Round 4','December 26, 2025','sTLGo9Mnb_8'),('Round 5','January 9, 2026','kpmcdwPukTs')]
def tape(i,mn,name,ln,seed):
    """a strip of film as long as the recording"""
    w=int(mn*78);h=430;s=P.Image.new('RGB',(w,h),(20,19,22));d=P.ImageDraw.Draw(s);t=P.thumb(i);t=t.resize((round(300*t.width/t.height),300));x=14
    while x<w: s.paste(t,(x,65));x+=t.width+14
    for x in range(18,w,52): d.rounded_rectangle((x,18,x+26,46),6,fill=(226,221,208));d.rounded_rectangle((x,h-46,x+26,h-18),6,fill=(226,221,208))
    return P.tear(s,seed,3,4,'lr')
def setup(v,ids):
    T=v.tex;L=P.label;cr=(236,230,214)
    def dot(c): i=P.Image.new('RGBA',(120,120),(*c,0));P.ImageDraw.Draw(i).ellipse((10,10,110,110),fill=(*c,255));return i
    T('dc',dot(cr));T('dg',dot((70,200,112)));T('dr',dot((214,52,44)))
    i=P.Image.new('RGBA',(1500,2),(120,114,104,255));T('row',i);i=P.Image.new('RGBA',(24,120),(0,0,0,0));P.ImageDraw.Draw(i).rounded_rectangle((5,4,19,116),7,fill=(*cr,255));T('up',i)
    for r,(n,V) in enumerate(ROW): T(f'n{r}',P.words(n.strip(),'oswald-500',90,cr))
    for y in range(2021,2027): T(f'y{y}',P.words(str(y),'oswald-500',90,(150,143,130)))
    w=2800;i=P.Image.new('RGBA',(w,150),(0,0,0,0));d=P.ImageDraw.Draw(i);d.line((0,20,w,20),fill=(*cr,255),width=8)
    for g,s in ((1.5,None),(3,'3 seconds'),(60,'1 minute'),(3600,'1 hour'),(86400,'1 day'),(604800,'1 week'),(2629800,'1 month'),(31557600,'1 year')):
        x=(LX(g)+7.)/14*w
        if s: d.line((x,20,x,58),fill=(*cr,255),width=7);d.text((x+(8 if s=='1 day' else 0),66),s,font=P.F('oswald-500',42),fill=(*cr,255),anchor='mt')
    T('ax',i);T('g118',L('118 gaps: a minute to four years','special-elite-400',64,seed=311) if 0 else L('118 gaps','anton-400',110,seed=311));T('g5',L('5 gaps','anton-400',110,seed=312,sub=('three seconds or less','special-elite-400',52,P.INK)));T('gc',L('13 channels','anton-400',110,seed=313));T('g123',L('123 gaps','anton-400',110,seed=314))
    T('gA',L('Alex: 2','oswald-700',84,seed=315,tone=(196,226,200)));T('gM',L('Matchbox: 3','oswald-700',84,seed=316,tone=(238,196,188)))
    for k,(n,m,i,s) in enumerate(LEN): T(f't{k}',tape(i,m,n,s,320+k));T(f'tl{k}',L(n,'oswald-600',70,seed=330+k,sub=(s,'jetbrains-mono-700',60,P.INK),px=30,py=16))
    T('sum',L('84 minutes','anton-400',130,seed=340));T('eight',L('8 seconds','anton-400',130,seed=341))
    for k,s in enumerate(('16:14:52','16:14:55','16:14:58','16:15:00')): T(f'c{k}',L(s,'jetbrains-mono-700',64,seed=345+k,px=30,py=16))
    T('clock',P.clock(1100));T('hh',P.hand_(.40,.12,.062,P.INK));T('mh',P.hand_(.64,.12,.046,P.INK));T('sh',P.hand_(.58,.20,.016,P.RED,1100,.54));T('dd',L('July 12, 2025','oswald-600',70,seed=350))
    i=P.Image.new('RGBA',(40,2000),(0,0,0,0));d=P.ImageDraw.Draw(i);[d.rounded_rectangle((13,y,27,y+62),7,fill=(*P.RED,255)) for y in range(10,1960,100)];T('gate',i);T('fin',L('finished','special-elite-400',80,seed=351));T('pub',L('public','special-elite-400',80,seed=352))
    for k,(n,d_,i) in enumerate(S2): T(f's{k}',P.tear(P.printed(P.thumb(i),1000),355+k,7,10));T(f'sl{k}',L(n,'oswald-700',80,seed=360+k,sub=(d_,'special-elite-400',54,P.INK)));T(f'sx{k}',L('16:13:00','jetbrains-mono-700',80,seed=365+k,px=34,py=18))
d1,d2,d3,d4,d5=(S(f'd{k}') for k in range(1,6));FALL=at('d1','gaps')-.75
off=[-(sum(q[1] for q in LEN)*M)/2+sum(q[1] for q in LEN[:k])*M+LEN[k][1]*M/2 for k in range(4)]
K=[(0,0,-.6,3.6,3.2,0,0,0),(d1-1.5,d1+1.2,-1.0,1.12,14.,.3,0,.0),(at('d1','That'),at('d1','hundred'),-.8,1.12,13.5,-.3,0,.004),(FALL-.1,FALL+2.,0,-5.9,11.6,.2,0,0),(at('d2','gaps')-.2,at('d2','weeks')+.6,2.9,-7.1,7.4,-.2,0,-.006),(at('d2','Only')-.45,at('d2','Only')+.75,LX(3)+1.25,-7.72,4.5,.2,0,.0),(at('d2','Two'),E('d2'),LX(3)+1.2,-7.75,4.1,-.1,0,.006),
 (d3-.75,d3+.5,TX_-4.,.1,6.2,.4,0,0),(d3+.4,at('d3','together')+.2,TX_+4.6,.1,6.2,-.4,0,0),(at('d3','together')-.2,at('d3','They')-.0,TX_,.0,16.4,0,0,0),(at('d3','They')+.1,at('d3','eight')+.1,CX-.1,.0,9.6,.4,0,0),(T0,T0+8.6,CX+.5,.0,8.7,-.3,0,.008),
 (d4-.6,d4+.7,GX-1.1,.0,10.2,.3,0,0),(at('d4','waiting'),at('d4','released')-.1,GX-1.6,0,8.9,-.2,0,-.006),(at('d4','released')-.3,at('d4','another')+.6,GX+.6,0,10.2,.2,0,0),
 (d5-.65,d5+.65,HX,.9,10.8,0,0,0),(at('d5','three')-.3,at('d5','row'),HX,-.1,9.7,.3,0,.005),(at('d5','Exactly')-.3,at('d5','second',1),HX,-.35,8.9,0,0,0)]
def clk2(o,c,h,m,s,w): 
    n=len(o);clk(o,c,h,m,s,w)
    for i,q in enumerate(o[n+1:]): q['at']=(c[0],c[1],0);q['o']=3+i
def tick(R,t):
    a=R[0][1];u=9.
    for w,s in R:
        if t>=w: a=s;u=t-w
    return a-(math.exp(-u*17)*math.cos(u*60) if u<1 else 0)
def scene(t):
    x,y,z,dx,dy,ro=path(K,t);w=lambda s,f,a:a*math.sin(t*f+s);cam=((x+dx*1.6+w(1,.7,.05),y+dy+w(2,.6,.04),z),(x,y,0),42,ro+w(5,.4,.003),z,24.);o=[]
    if t<d3+.3:
        up=t<FALL+3.4
        if up:
            for r,(n,V) in enumerate(ROW):
                yy=5.4-r*.62;a=eo(d1-1.1+r*.05,d1-.4+r*.05,t);o.append(dict(k='row',x=.1,y=yy,z=-.02,w=13.6*a,a=a*.8,o=-1));o.append(dict(k=f'n{r}',x=-7.05-v_w[r]/2,y=yy,z=0,w=v_w[r],a=a))
            for q in range(2021,2027): o.append(dict(k=f'y{q}',x=X_(D(q,7,1)),y=5.98,z=0,w=.62,a=sm(d1,d1+.6,t)))
            for j,(ux,uy) in enumerate(UP): a=eo(d1+.1+(ux+7)*.11,d1+.45+(ux+7)*.11,t);o.append(dict(k='up',x=ux,y=uy+(1-a)*.4,z=.02,w=.075,a=a))
            drop(o,t,at('d1','thirteen'),'gc',4.6,-3.2,.5,2.7,-2.)
        if t>FALL-1.: o.append(dict(k='ax',x=0,y=AY-.29,z=0,w=14.))
        A,Mb,On=at('d2','Alex'),at('d2','Matchbox'),at('d2','Only')
        for j,(n,g,gx,gy,fx,fy) in enumerate(DOT):
            a0=at('d1','one')-.2+j*.006;s=FALL+.004*((j*53)%123)*2.2;H=gy-fy;u=max(0.,t-s);dur=math.sqrt(H/7.5);q=min(1.,u/dur);yy=gy-H*q*q;xx=lp(gx,fx,sm(0,1,q))
            if u>dur: v=u-dur;yy=fy+abs(math.sin(v*15))*math.exp(-v*9)*.35
            a=eo(a0,a0+.4,t)
            if a<=0: continue
            c='dc';e=1.
            if g<=3:
                if n.startswith('xX'): c='dg' if t>A-.05 else c;e+=.35*math.exp(-max(0,t-A)*6)*(t>A-.05)
                else: c='dr' if t>Mb-.05 else c;e+=.35*math.exp(-max(0,t-Mb)*6)*(t>Mb-.05)
            o.append(dict(k=c,x=xx,y=yy,z=.05,w=SZ*.98*e*(.55+.45*q),a=a,o=2,g=1. if g<=3 or t<On-.3 else lp(1.,.32,sm(On-.3,On+.5,t))))
        drop(o,t,at('d1','gaps')+1.1,'g123',-3.9,-5.4,.4,2.8,2.)
        if o[-1]['k']=='g123': o[-1]['a']*=1-sm(at('d2','weeks')+.3,at('d2','weeks')+.7,t)
        drop(o,t,at('d2','days')-.05,'g118',4.6,-4.35,.4,2.3,-1.5);drop(o,t,at('d2','five')-.05,'g5',LX(3)+2.2,-7.05,.35,2.2,-1.5)
        drop(o,t,A-.05,'gA',LX(3)+1.0,AY+.24+SZ*3.0-.1,.2,.78,1.5) ;drop(o,t,Mb-.05,'gM',LX(3)+1.1,AY+.27,.2,1.05,-1.)
    if d3-1.<t<T0+.2:
        for k,(n,m,i,s) in enumerate(LEN): o.append(dict(k=f't{k}',x=TX_+off[k],y=.1,z=0,w=m*M*.985,sh=0,r=.0));drop(o,t,d3+.2+k*.75,f'tl{k}',TX_+off[k]-.4,-1.3,.3,1.2,(-2,1.5,-1,2)[k])
        drop(o,t,at('d3','eighty')+.5,'sum',TX_,2.1,.3,4.2,-1.2)
    if at('d3','They')-.6<t<d4+.5:
        R=[(0,52)]+[(T0+j,52+j) for j in range(1,9)];s=tick(R,t);mm=14+s/60;clk2(o,(CX-3.6,.25),16+mm/60 and (16%12+mm/60)*30,mm*6,s*6,5.0);drop(o,t,at('d3','became'),'dd',CX-3.7,-2.35,.5,2.4,-1.5)
        for k,(n,m,i,s_) in enumerate(LEN):
            yy=2.05-k*1.32;drop(o,t,LAND[k]+.02,f't{k}',CX-.35+m*M*.5+.35,yy,0,m*M,(-.6,.5,-.4,.6)[k],d=.32);drop(o,t,LAND[k]+.16,f'c{k}',CX+.55+m*M+.55,yy,.3,1.35,(2,-2,1.5,-1.5)[k])
        drop(o,t,at('d3','eight')-.05,'eight',CX+2.1,.2,.4,3.4,-1.5) if t<T0-.5 else [o.append(dict(a=1-sm(T0-.3,T0-.05,t),k='eight',x=CX+2.1+(1-(1-sm(T0-.5,T0-.05,t)))*9,y=.2,z=.4,w=3.4,r=-1.5,sh=1.))]
    if d4-1.<t<d5+.4:
        o.append(dict(k='gate',x=GX,y=0,z=.0,w=.13));drop(o,t,at('d4','finished')-.05,'fin',GX-3.4,3.1,.3,2.0,-1.5);drop(o,t,at('d4','released')-.1,'pub',GX+3.2,3.1,.3,1.7,1.5);q0=[at('d4','one')-.1,at('d4','one')+.38,at('d4','after')+.2,at('d4','another')+.1]
        for k,(n,m,i,s_) in enumerate(LEN): u=sm(q0[k],q0[k]+.5,t);ww=m*M;xx=lp(GX-.5-ww/2,GX+.5+ww/2,u);o.append(dict(k=f't{k}',x=xx,y=2.05-k*1.32-.25,z=0,w=ww,g=lp(.42,1.,u),sh=0))
    if t>d5-1.:
        for k in range(3):
            xx=HX+(k-1)*4.15;tt=at('d5','three')-.05+.16*k;drop(o,t,at('d5','came')-.2+.12*k,f's{k}',xx,1.95,-.6,3.7,(-1.5,1.2,-1.)[k])
            if t>tt-.35:
                a=eo(tt-.35,tt+.3,t);HIT=at('d5','Exactly');u=sm(tt,HIT,t);sec=lp(-(37+9*k),0,u*u)if t<HIT else 0
                if t>=HIT: v=t-HIT;sec=-math.exp(-v*17)*math.sin(v*60)*.8
                mn=13+sec/60;n=len(o);clk2(o,(xx,-.95-(1-a)*4),(4+mn/60)*30,mn*6,sec*6,2.9)
                for q in o[n:]: q['a']=a
                drop(o,t,tt+.45,f'sl{k}',xx-.0,-2.95,.5,2.15,(-1.5,1.,-1.)[k]);drop(o,t,HIT+.02+.0*k,f'sx{k}',xx,.62,.6,2.0,(1.5,-1.5,1.)[k],d=.3)
    return cam,o
_f=P.F('oswald-500',90);v_w=[(int(_f.getlength(n.strip()))+54)/90*.27 for n,_ in ROW]
