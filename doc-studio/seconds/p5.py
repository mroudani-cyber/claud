"""part 5: what this does not prove"""
import math,numpy as np;from cues import *;import paper as P;from kit import *;from p3 import ku
def setup(v,ids):
    T=v.tex;L=P.label;thread(v)
    for k in range(5):
        g=P.PR.paper(900,300,((240,234,218),(228,222,206))[k%2],400+k,False);d=P.ImageDraw.Draw(g);d.rectangle((24,24,440,276),fill=(34,33,37));d.polygon([(200,105),(200,195),(275,150)],fill=(226,220,206));[d.rounded_rectangle((480,y,480+w,y+26),8,fill=(150,142,130)) for y,w in((70,340),(130,250),(190,300))];T(f'v{k}',P.tear(g,400+k,5,7))
    i=P.Image.new('RGBA',(40,2000),(0,0,0,0));d=P.ImageDraw.Draw(i);[d.rounded_rectangle((13,y,27,y+62),7,fill=(*P.RED,255)) for y in range(10,1960,100)];T('gate',i)
    T('any',L('anyone can do this','special-elite-400',84,seed=410));T('pub',L('public','special-elite-400',80,seed=411));T('fin',L('waiting','special-elite-400',80,seed=412))
    T('pa',P.tear(P.printed(P.thumb('sX7-uHzs6UE'),1200),413,8,11));T('pm',P.tear(P.printed(P.thumb('DozJ3GOqQ7w'),1200),414,8,11));T('one',L('one maker?','anton-400',110,seed=415));T('no',L('not proven','anton-400',110,P.RED,seed=416))
    T('pin',pin());T('adv',L('prepared in advance','oswald-600',76,seed=417));T('same',L('released the same way','oswald-600',76,seed=418));T('ta',L('00:44:50   :53   :56','jetbrains-mono-700',60,seed=419));T('tm',L('16:14:52   :55   :58','jetbrains-mono-700',60,seed=420))
    w,h=2600,1400;i=P.PR.paper(w,h,(242,238,224),18,False);d=P.ImageDraw.Draw(i);[d.line((q,0,q,h),fill=(214,214,206),width=2) for q in range(0,w,52)];[d.line((0,q,w,q),fill=(214,214,206),width=2) for q in range(0,h,52)]
    for y,n,s in((110,'KNIGHTS','arrived over a month'),(770,'MATCHBOX','arrived in eight seconds')): d.text((150,y),n,font=P.F('anton-400',120),fill=P.INK);d.text((900 if n=='MATCHBOX' else 760,y+48),s,font=P.F('special-elite-400',66),fill=(112,104,95));d.line((150,y+480,2450,y+480),fill=P.INK,width=7)
    T('two',P.tear(i,421,10,14));m=P.Image.new('RGBA',(60,420),(0,0,0,0));P.ImageDraw.Draw(m).rounded_rectangle((18,6,42,414),10,fill=(*P.RED,255));T('mk',m)
    for k,(n,i) in enumerate((('MATCHBOX','n9xpEzx2Zxo'),('xXCraftykingXx','sX7-uHzs6UE'),('AveryTheMayo','60C5dcEfGnY'))): T(f'c{k}',card(n,i,40+k))
    T('ns',pen('not said'));T('wf',pen('Wifies',130,(30,92,60)))
    i=P.PR.paper(1500,760,(240,234,218),44,False);d=P.ImageDraw.Draw(i);d.text((90,80),'Wifies, under the Alex film:',font=P.F('special-elite-400',56),fill=(112,104,95));f=P.F('special-elite-400',84)
    for k,(s,m) in enumerate((('“… try to solve the',0),('mystery that the owner of',1),('this channel created.”',2))):
        y=230+k*140;x=90
        if m: a=f.getlength('mystery that ') if m==1 else 0;b=f.getlength(s) if m==1 else f.getlength('this channel created');d.rectangle((x+a-8,y-8,x+b+8,y+94),fill=(250,216,92))
        d.text((x,y),s,font=f,fill=P.INK)
    T('qt',P.tear(i,422,8,11));T('dk',P.tear(P.printed(P.thumb('Bnj_6LrQy4Y'),900,(96,120,150),6),423,8,11));T('dm',P.tear(P.printed(P.thumb('dmwAJjVQRNc'),900,(150,84,74),6),424,8,11))
def pin():
    n=160;Y,X=np.mgrid[0:n,0:n].astype(np.float32);r=np.hypot(X-80,Y-80)/70;l=np.clip(1.15-np.hypot(X-58,Y-55)/85,.25,1.2);a=np.dstack([200*l,34*l,28*l,np.clip((1-r)*70+.5,0,1)*255]);return P.Image.fromarray(np.clip(a,0,255).astype(np.uint8))
e1,e2,e3=S('e1'),S('e2'),S('e3');A,B,C=28.,56.,84.;ONCE=at('e1','at')-.05;LOOSE=at('e1','both')+.1
K=[(0,0,-1.2,.0,10.6,.4,0,.0),(e1-.6,e1+1.5,-.6,0,9.6,-.2,0,.004),(ONCE-.4,ONCE+.8,.5,0,10.2,.2,0,0),(at('e1','So')-.55,at('e1','So')+.6,A,.1,10.6,-.3,0,0),(at('e1','one'),E('e1'),A,-.1,9.6,.3,0,.006),(e2+.2,at('e2','released')+.3,A,-.55,9.9,-.2,0,-.004),(at('e2','mystery')-.75,at('e2','mystery')+.45,B,0,8.6,.2,0,0),(at('e2','happening'),E('e2'),B+.3,-.35,7.7,-.2,0,.006),
 (e3-.75,e3+.55,C,.0,6.4,.3,0,0),(at('e3','For')-.55,at('e3','For')+.6,C+6.7,0,7.9,-.2,0,0),(at('e3','He')-.4,at('e3','He')+.7,C+6.6,-.1,7.4,.2,0,.005),(at('e3','But')-.5,at('e3','But')+.75,C+15,0,6.6,.3,0,0),(at('e3','channel',1),E('e3')+.8,C+15.1,-.45,4.6,-.1,0,0)]
def scene(t):
    x,y,z,dx,dy,ro=path(K,t);w=lambda s,f,a:a*math.sin(t*f+s);cam=((x+dx*1.6+w(1,.7,.05),y+dy+w(2,.6,.04),z),(x,y,0),42,ro+w(5,.4,.003),z,30.);o=[]
    if t<at('e1','So')+.6:
        o.append(dict(k='gate',x=0,y=0,z=.0,w=.13));u=eo(ONCE,ONCE+.75,t,4)
        for k in range(5): a=eo(e1+.1+k*.1,e1+.7+k*.1,t);o.append(dict(k=f'v{k}',x=lp(-2.5-(1-a)*5,2.5,u),y=2.55-k*1.28,z=.02*k,w=3.5,r=(1,-.8,.6,-1,.8)[k],g=lp(.45,1.,u),sh=.5,a=a))
        drop(o,t,e1+.9,'fin',-4.95,.0,.3,1.7,-2.)
        if o[-1]['k']=='fin': o[-1]['a']*=1-sm(ONCE,ONCE+.5,t)
        drop(o,t,ONCE+.35,'pub',5.6,1.4,.3,1.5,2.);drop(o,t,at('e1','Anyone'),'any',5.9,-.7,.4,2.6,-1.5)
    if at('e1','So')-1.<t<at('e2','mystery')+.6:
        o+=[dict(k='dk',x=A-6,y=2.4,z=-5,w=9,r=6,g=.16),dict(k='dm',x=A+7,y=-1.8,z=-5,w=9,r=-6,g=.16),dict(k='pa',x=A-3.35,y=.55,z=0,w=4.3,r=-2+.4*math.sin(t*.9),sh=.6),dict(k='pm',x=A+3.35,y=.55,z=0,w=4.3,r=1.8+.4*math.sin(t*.8+2),sh=.6)]
        p,q=(A-3.35,1.6),(A+3.35,1.6);u=sm(at('e1','one')-.35,at('e1','one')+.45,t)
        if t<LOOSE: rope(o,p,q,.10+.04*math.sin(t*3),u)
        else:
            # one end comes off and swings under the other pin
            v=t-LOOSE;L_=2.45;an=math.pi/2*math.exp(-v*1.15)*math.cos(v*3.1);fall=min(1.,v*2.2);e=(p[0]+math.sin(an)*lp(6.7,L_,fall),p[1]-math.cos(an)*lp(6.7,L_,fall)*(1 if v>0 else 0));rope(o,p,e,.25*math.sin(an*2)*fall,1.)
        for xx,_ in (p,q): o.append(dict(k='pin',x=xx,y=1.6,z=.4,w=.26,o=9,sh=.6))
        if t<at('e2','both')+.2: 
            f=1-sm(e2-.1,e2+.3,t);n=len(o);drop(o,t,at('e1','one'),'one',A,-1.55,.4,2.5,-1.5);drop(o,t,LOOSE+.15,'no',A,-2.35,.5,2.4,1.5)
            for q_ in o[n:]: q_['a']*=f
        for k,xx in enumerate((A-3.35,A+3.35)): drop(o,t,at('e2','prepared')-.05+.12*k,'adv',xx,-1.35,.3,3.1,(-1.2,1.)[k]);drop(o,t,at('e2','released')-.05+.12*k,'same',xx,-2.15,.35,3.3,(1.,-1.2)[k]);drop(o,t,at('e2','same')+.1*k,('ta','tm')[k],xx,-2.95,.3,3.1,(-1.,1.)[k])
    if at('e2','mystery')-1.<t<e3+.5:
        s=8.6/2600*.965;o.append(dict(k='two',x=B,y=0,z=0,w=8.6,r=-.5,sh=0));m0=at('e2','still')-.3
        for j,q in enumerate(ku): a=eo(m0+j*.13,m0+j*.13+.4,t);o.append(dict(k='mk',x=B+(150+q*2300/38-1300)*s,y=(700-590+205-60)*s-.17+(1-a)*.9,z=.03,h=.85,w=.17,a=a,at=(B,0,0),o=3+j))
        for j in range(4): a=eo(at('e2','arrive')+j*.03,at('e2','arrive')+.35+j*.03,t);o.append(dict(k='mk',x=B+2.7+j*.012,y=(700-1250+205-60)*s-.17+(1-a)*.9,z=.03,h=.85,w=.17,a=a,at=(B,0,0),o=20+j))
    if t>e3-1.:
        o+=[dict(k='dm',x=C-3.4,y=1.6,z=-4,w=7,r=6,g=.16),dict(k='dk',x=C+11,y=-1.4,z=-5,w=8,r=-6,g=.16)];c0,c1,c2=(C,0,0),(C+3.9,0,0),(C+15,0,0)
        o.append(dict(k='c0',x=C,y=0,z=0,w=3.4,r=-1.5,sh=.7));ink(o,c0,'ns',1,1.25,t,at('e3','Matchbox')-.05,3.4,3.)
        drop(o,t,at('e3','For')-.1,'c1',C+3.9,0,0,3.4,1.2);drop(o,t,at('e3','wrote')-.1,'qt',C+8.3,.25,.3,4.7,-1.2)
        ink(o,c1,'ns',1,1.25,t,at('e3','who',1),3.4,3.)
        l=sm(at('e3','But')-.1,at('e3','But')+.7,t);o.append(dict(k='c2',x=C+15,y=0,z=0,w=3.4,r=-.8,g=lp(.06,1.,l),sh=.7));ink(o,c2,'wf',1,1.2,t,at('e3','did.')-.05,3.4,3.)
    return cam,o
