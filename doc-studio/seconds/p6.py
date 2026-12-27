"""part 6: the one he admitted.  23 days are 23 pieces of a tunnel, and the tunnel turns out to be a film set"""
import math,numpy as np;from cues import *;import paper as P;from kit import *;from p3 import MC
RL=2.3;WX,WY=1.75,1.35;N_=23;ZE=-RL*N_-.6;QX,SX,MX,FX=60.,74.,130.,160.;f1,f2,f3,f4,f5=(S(f'f{k}') for k in range(1,6))
def tile(n,w,h,z=5,seed=0,br=1.):
    a=np.asarray(P.Image.open(MC/f'{n}.png').convert('RGB').crop((0,0,16,16)),np.float32);r=np.random.default_rng(seed);R=[np.hstack([a*r.uniform(.82,1.08) for _ in range(w)]) for _ in range(h)];g=np.repeat(np.repeat(np.vstack(R),z,0),z,1)*br;H,W=g.shape[:2]
    x=np.linspace(-1,1,W);g*=(1-.28*np.abs(x)**4)[None,:,None];return P.Image.fromarray(np.clip(g,0,255).astype(np.uint8))
def setup(v,ids):
    T=v.tex;L=P.label;thread(v)
    for k in range(4): T(f'wa{k}',tile('deepslate_tiles',5,6,6,k,1.5));T(f'fl{k}',tile('oak_planks',7,5,6,k+9,.8));T(f'ce{k}',tile('stone_bricks',7,5,6,k+20,.7))
    g=P.Image.new('RGBA',(700,540),(0,0,0,0));d=P.ImageDraw.Draw(g);lo=P.Image.open(MC/'oak_log.png').convert('RGB').crop((0,0,16,16)).resize((70,70),0);[g.paste(lo,(x,y)) for x in(0,630) for y in range(0,540,70)];[g.paste(lo.rotate(90),(x,0)) for x in range(0,700,70)];T('fr',g)
    f=P.PR.paper(920,1080,(196,160,112),7,False);d=P.ImageDraw.Draw(f)
    for q in((0,0,920,60),(0,1020,920,1080),(0,0,60,1080),(860,0,920,1080),(0,510,920,565)): d.rectangle(q,fill=(142,106,66),outline=(96,70,42),width=4)
    d.line((60,1020,860,565),fill=(142,106,66),width=52);T('back',f)
    b=np.zeros((400,400,4),np.uint8);Y,Xx=np.mgrid[0:1:400j,-1:1:400j];w_=.10+.85*Y;b[...,:3]=(255,232,190);b[...,3]=np.clip(1-np.abs(Xx)/w_,0,1)**.7*(1-Y)**1.2*95*(1+.3*(np.random.default_rng(1).random(Y.shape)-.5));T('beam',P.Image.fromarray(b))
    i=P.Image.new('RGBA',(500,1500),(0,0,0,0));d=P.ImageDraw.Draw(i);c=(70,70,78);d.line((250,330,250,1300),fill=c,width=22);d.line((250,1180,70,1480),fill=c,width=20);d.line((250,1180,430,1480),fill=c,width=20);d.line((250,1180,250,1490),fill=c,width=20);d.rounded_rectangle((90,60,410,330),30,fill=(46,46,52),outline=(120,120,130),width=10);d.ellipse((140,90,360,300),fill=(255,240,206));T('lamp',i)
    i=P.PR.paper(900,700,(30,29,33),6,False);d=P.ImageDraw.Draw(i);[d.polygon([(x,0),(x+90,0),(x+30,130),(x-60,130)],fill=(236,230,214)) for x in range(0,980,180)];d.text((60,190),'AVERY',font=P.F('anton-400',150),fill=(236,230,214));d.line((60,420,840,420),fill=(150,144,132),width=5);d.text((60,460),'OCT 1, 2025',font=P.F('oswald-500',110),fill=(236,230,214));T('clap',P.tear(i,501,4,5))
    T('cr',L('Channel created','special-elite-400',56,sub=('October 1, 2025','oswald-600',84,P.INK),seed=502));T('v1',P.tear(P.printed(P.thumb('60C5dcEfGnY'),1000),503,8,11));T('m17',L('first video','special-elite-400',56,sub=('17 minutes later','oswald-600',84,P.INK),seed=504))
    for k in range(1,N_+1): T(f'd{k}',P.words(str(k),'anton-400',200,(240,234,218)))
    T('film',P.tear(P.printed(P.thumb('3V7Rvo4Gvic'),1600),505,9,12));T('ndays',L('day 23','anton-400',110,seed=506))
    # the words under the film, as they stand there
    f=P.F('special-elite-400',54);B=[('Avery’s Channel:  @averylargemayo',0),('',0),('DISCLAIMER!! Don’t read for spoilers: ----',2),('',0),('',0),('The ARG in this video is one that',1),('I created specifically for this video.',1),('Upcoming videos will continue to feature',0),('ARGs I find in the wild, but I wanted to',0),('experiment with storytelling …',0)];i=P.PR.paper(1500,1300,(242,237,223),52,False);d=P.ImageDraw.Draw(i);y=110;setup.hl=[]
    for s,m in B:
        if m==1: setup.hl.append((y,f.getlength(s)))
        z_=P.F('special-elite-400',54 if m<2 else 56);d.text((110,y),s,font=z_,fill=P.INK if m else (96,89,80))
        if m==1: n_=int(f.getlength(s));b_=(100,y-10,120+n_,y+74);c_=i.crop(b_).convert('RGB');a_=np.asarray(c_,np.float32)*np.array([1.,.88,.40],np.float32);T(f'hl{len(setup.hl)}',P.Image.fromarray(np.clip(a_*1.03,0,255).astype(np.uint8)))
        y+=104
    T('desc',P.tear(i,507,9,12,'lrb'));T('hl',P.Image.new('RGBA',(64,64),(250,206,60,255)));T('src',L('description of the film, by Wifies','oswald-500',50,seed=508))
    T('seq',P.tear(P.printed(P.thumb('NnTycJg1MIo'),1200),509,8,11));T('gat',P.tear(P.printed(P.thumb('1-F1oCFPiIM'),1200),510,8,11));T('z0',L('March 30, 2026','special-elite-400',56,sub=('00:00:00','jetbrains-mono-700',96,P.INK),seed=511));T('z5',L('Avery’s own channel','special-elite-400',56,sub=('00:05:00','jetbrains-mono-700',96,P.INK),seed=512))
    for k in range(5): T(f'mi{k}',tile('gold_block',2,2,14,k));T(f'mn{k}',P.words(f'{k+1} min','oswald-600',90,(240,234,218)))
    T('voice',L('Voice of Avery','special-elite-400',84,sub=('AndrewGaming67','anton-400',150,P.INK),seed=513))
    T('a24',P.tear(P.printed(P.thumb('HZtjpxO5rm8'),1200),514,8,11));T('l24',L('2024','anton-400',110,seed=515,sub=('the mystery is Andrew’s channel','special-elite-400',52,P.INK)));T('l26',L('2026','anton-400',110,seed=516,sub=('Andrew is the voice of Avery','special-elite-400',52,P.INK)));T('sd',P.tear(P.printed(P.thumb('NnTycJg1MIo'),900,(170,60,66),6),518,8,11));T('gd',P.tear(P.printed(P.thumb('60C5dcEfGnY'),900,(96,120,150),6),519,8,11));T('w',L('Wifies','oswald-600',72,seed=517));from p5 import pin;T('pin',pin())
def tunnel(o,cam,n0,n1,out=False,lit=9.):
    for k in range(n0,n1):
        z=-RL*(k+.5);d=math.dist(cam,(0,0,z));g=(.10+1.15*math.exp(-abs(d)/lit)) if not out else .9
        if not out and z>cam[2]+RL: continue
        q=k%4
        if out:
            s=1 if cam[0]>0 else -1;o.append(dict(k='back',x=s*(WX+.02),y=0,z=z,w=RL,h=2*WY,turn=90*s,g=.75))
            if cam[1]>WY: o.append(dict(k='back',x=0,y=WY+.02,z=z,w=2*WX,h=RL,tilt=-90,g=.55))
        if not out or k<1:
            o+=[dict(k=f'fl{q}',x=0,y=-WY,z=z,w=2*WX,h=RL,tilt=-90,g=g),dict(k=f'ce{q}',x=0,y=WY,z=z,w=2*WX,h=RL,tilt=90,g=g*.8),dict(k=f'wa{q}',x=-WX,y=0,z=z,w=RL,h=2*WY,turn=90,g=g),dict(k=f'wa{(q+1)%4}',x=WX,y=0,z=z,w=RL,h=2*WY,turn=-90,g=g)]
            o.append(dict(k='fr',x=0,y=0,z=z+RL/2-.02,w=2*WX,h=2*WY,g=g*1.2,o=2))
TW,TA=at('f2','Twenty')-.05,at('f2','Wi')+.1;CUTF=at('f2','Under')-.02;FAR=3.3
KM=[(0,0,QX,0,FAR,0,0,0),(CUTF+.1,at('f2','warning')+.2,QX-.3,-2.75,3.6,.1,0,.006),(at('f2','wrote')-.2,at('f2','wrote')+.7,QX-.25,-3.55,3.0,-.1,0,-.004),(f3-.7,f3+.55,SX-3.1,.1,7.4,.3,0,0),(at('f3','Five')-.4,at('f3','later')+.5,SX,.0,9.6,-.2,0,.004),(at('f3','recording')-.5,at('f3','recording')+.6,SX+3.3,.1,7.0,.2,0,0)]
KF=[(0,0,FX-3.3,.2,8.2,.3,0,0),(at('f5','Two')-.4,at('f5','later')+.4,FX,.3,10.6,-.2,0,.004),(at('f5','person')-.2,at('f5','voice'),FX+3.1,.2,7.4,.2,0,0),(at('f5','lead')-.1,E('f5')+1.2,FX,.2,10.2,0,0,0)]
def scene(t):
    w=lambda s,f,a:a*math.sin(t*f+s);o=[]
    if t<CUTF:
        z=6.6;z=lp(z,1.6,sm(f1-.3,f1+1.6,t));z=lp(z,-1.2,sm(at('f1','first',1)-.7,at('f1','first',1)+.6,t));go=lp(0,1,sm(TW-.1,TA+.35,t));z=lp(z,ZE+FAR,go);e=(w(1,.7,.05)*(1-go)+.12*math.sin(go*9)*(1-go),w(2,.6,.04)*(1-go),z);cam=(e,(e[0]*.3,e[1]*.3,z-4),lp(46,42,go),w(5,.4,.004)*(1-go)+.05*math.sin(go*math.pi*2)*(1-go),lp(3.6,FAR,go),16.)
        c=int(max(0,-z/RL-1));tunnel(o,e,c,min(N_,c+13))
        drop(o,t,at('f1','created')-.1,'cr',-.55,.25,-2.2,1.75,-2.);o[-1]['a']=o[-1].get('a',1)*(1-sm(at('f1','first',1)-.75,at('f1','first',1)-.25,t)) if o[-1]['k']=='cr' else o[-1].get('a',1)
        if t>at('f1','first',1)-.2: drop(o,t,at('f1','first',1),'v1',.35,.28,-4.4,1.9,1.5);drop(o,t,at('f1','seventeen')-.1,'m17',-.35,-.55,-4.1,1.35,-1.5)
        for k in range(1,N_+1):
            zz=-RL*k;d=z-zz
            if go>0 and .5<d<9: o.append(dict(k=f'd{k}',x=0,y=.62,z=zz,w=.62 if k>9 else .42,a=min(1.,(d-.5)*1.5)*min(1.,go*30),g=1.1*math.exp(-d/6)+.1,o=5))
        if go>0:
            for q in o:
                if q['k'] in('cr','v1','m17'): q['a']*=max(0.,1-go*60)
        o.append(dict(k='film',x=0,y=0,z=ZE,w=2.35,g=lp(.25,1.,sm(TA-.8,TA+.2,t))));return cam,o
    if t<f4-.35:
        x,y,z,dx,dy,ro=path(KM,t);cam=((x+dx*1.6+w(1,.7,.03),y+dy+w(2,.6,.03),z),(x,y,0),42,ro,z,20.)
        if t<f3+.4:
            o+=[dict(k='film',x=QX,y=0,z=0,w=2.35),dict(k='desc',x=QX,y=-2.55,z=-.02,w=3.3)];s=3.3/1560;c0=at('f2','The')-.05
            for j,(ly,ln) in enumerate(setup.hl): g=sm(c0+j*1.75,c0+j*1.75+1.55,t);o.append(dict(k=f'hl{j+1}',x=QX+(110+int(ln)/2-750)*s,y=-2.55+(650-ly-32)*s,z=-.015,w=(int(ln)+20)*s,reveal=g,a=min(1,g*9),o=4,at=(QX,-2.55,0)))
            drop(o,t,at('f2','wrote')+.1,'src',QX+.75,-4.0,.2,1.25,-1.5)
        if t>f3-1.:
            o+=[dict(k='gd',x=SX+2.6,y=2.4,z=-5,w=9,r=6+.5*math.sin(t*.4),g=.17),dict(k='sd',x=SX-7.6,y=-2.2,z=-5,w=9,r=-7,g=.17),dict(k='gd',x=SX+10,y=-2.,z=-5,w=8,r=-5,g=.15)]
            drop(o,t,at('f3','sequel')-.3,'seq',SX-4.2,.45,0,4.2,-1.5);drop(o,t,at('f3','March')-.1,'z0',SX-4.4,-1.35,.4,2.3,1.5)
            for k in range(5): tt=lp(at('f3','Five')-.1,at('f3','exactly',1)-.1,k/4);a=eo(tt-.2,tt+.35,t);o+=[dict(k=f'mi{k}',x=SX+(k-2)*.78,y=-.1+(1-a)*2,z=0,w=.66,a=min(1,a*2),sh=.5),dict(k=f'mn{k}',x=SX+(k-2)*.78,y=-.78,z=.02,w=.62,a=a)]
            drop(o,t,at('f3','recording')-.15,'gat',SX+4.2,.45,0,4.2,1.5);drop(o,t,at('f3','Avery')-.1,'z5',SX+4.3,-1.35,.4,2.5,-1.5)
        return cam,o
    if t<f5-.35:
        # out of the tunnel, and round it
        u=sm(f4-.2,at('f4','belongs')+.5,t);v=sm(at('f4','The')-.4,E('f4')+.6,t);e=(lp(0,7.6,u)+w(1,.6,.05),lp(0,2.5,u)+w(2,.5,.04),lp(-3.,7.8,u)-v*.8);a=(lp(0,1.7,u)+v*.5,lp(0,.15,u),lp(-9,-3.6,u));out=e[2]>1.2;cam=(e,a,lp(50,44,u),w(4,.4,.003),lp(4.,11.,u),14.)
        tunnel(o,e,0,8,out)
        if not out: return cam,o
        for x,z,s in ((-3.6,1.6,1),(3.7,.2,1),(4.6,-7.,1)): o.append(dict(k='lamp',x=x,y=-.05,z=z,w=.95,g=1.1));o.append(dict(k='beam',x=x-1.2*(1 if x>0 else -1),y=.1,z=z-.05,w=2.6,h=3.,r=-62 if x>0 else 62,a=.8*sm(f4+.3,f4+1.,t)))
        drop(o,t,at('f4','voice')+.2,'clap',.75,-1.0,3.2,1.25,-4.,turn=34);drop(o,t,at('f4','credits')-.1,'voice',4.4,.55,3.4,2.6,-1.5,turn=34);return cam,o
    x,y,z,dx,dy,ro=path(KF,t);cam=((x+dx*1.6+w(1,.7,.05),y+dy+w(2,.6,.04),z),(x,y,0),42,ro,z,26.);o+=[dict(k='gd',x=FX+1.2,y=2.6,z=-5,w=9,r=6+.5*math.sin(t*.4),g=.15),dict(k='sd',x=FX-8.4,y=-2.4,z=-5,w=9,r=-7,g=.17),dict(k='sd',x=FX+9.4,y=-2.4,z=-5,w=8,r=6,g=.17)];drop(o,t,f5+.1,'a24',FX-3.3,.75,0,4.6,-1.5);drop(o,t,at('f5','video')-.1,'l24',FX-3.3,-1.45,.35,3.3,1.2);drop(o,t,at('f5','person')-.1,'seq',FX+3.3,.75,0,4.6,1.5);drop(o,t,at('f5','voice')-.1,'l26',FX+3.3,-1.45,.35,3.1,-1.2)
    p,q=(FX-3.3,2.1),(FX+3.3,2.1);rope(o,p,q,.35,sm(at('f5','later')-.2,at('f5','person')+.2,t));o.append(dict(k='pin',x=p[0],y=p[1],z=.4,w=.26,o=9,sh=.5));o.append(dict(k='pin',x=q[0],y=q[1],z=.4,w=.26,o=9,sh=.5,a=sm(at('f5','person')-.1,at('f5','person')+.1,t)));return cam,o
