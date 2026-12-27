"""part 2: whose films these are, how many people saw them, and the sentence under the video"""
import math,json,textwrap,numpy as np;from cues import *;import paper as P;from p1 import sm,eo,lp,path,drop
YT=json.loads((P.H/'assets/txt/yt.json').read_text());WALL=['mmL4kosieGs','II5h5V1Cov0','3V7Rvo4Gvic','YhFHoat4PCY','N3wUqKHtBP0','J5HVis7SmP4','-dMFUM0mU10','NnTycJg1MIo','izNezNuv9sU','0cq6v-GxwlA','Ex6voZc-T8g'];OLD=['sX7-uHzs6UE','60C5dcEfGnY','F2TrC53XaYc','9bJnvsocXNs','1feI4c3q-Go','hNeWQtONwdA','Vi5VnFy9QY8','PsqxegA2cDo','8cqLT0Fqw3k','BUyH5O6u7eE']
A0=S('b1')-.75;NX=30.;PX=62.;QX=84.
R_=np.random.default_rng(5);PW=1080
def screen():
    """the real words of the description, on a plain dark page"""
    d_=YT['mmL4kosieGs'];w=PW;f=P.F('space-grotesk-400',40);ink=(226,226,230);dim=(150,152,160);L=[]
    for p in d_['d'].split('\n'):
        x=''
        for q in p.split(' '):
            while f.getlength(q)>w-120: n=next(i for i in range(len(q),0,-1) if f.getlength(q[:i])<w-120);L.append((x,q));x='';L[-1]=(q[:n],'');q=q[n:]
            if f.getlength((x+' '+q).strip())>w-120: L.append((x,''));x=q
            else: x=(x+' '+q).strip()
        L.append((x,''))
    im=P.thumb('mmL4kosieGs');im=im.resize((w,round(w*im.height/im.width)));H0=im.height+330;h=H0+len(L)*58+1500;i=P.Image.new('RGBA',(w,h),(17,18,21,255));i.paste(im,(0,0));d=P.ImageDraw.Draw(i);d.text((60,im.height+50),d_['t'],font=P.F('space-grotesk-700',48),fill=(245,245,248));d.text((60,im.height+128),'Wifies',font=P.F('space-grotesk-500',40),fill=dim);d.line((60,im.height+215,w-60,im.height+215),fill=(52,54,60),width=3);y=H0;pos={}
    for k,(s,_) in enumerate(L):
        if s: d.text((60,y),s,font=f,fill=(120,170,240) if s.startswith('http') else ink)
        pos[k]=(y,s);y+=58
    hit=[(pos[k][0],pos[k][1]) for k in pos if any(q in pos[k][1] for q in('in this video isn','isn\'t of a','real person','known to be','fictional'))];return i,h,pos,hit,f
def setup(v,ids):
    T=v.tex;L=P.label
    for k,i in enumerate(WALL): T(f'W{k}',P.tear(P.printed(P.thumb(i),1100),100+k,8,11))
    for k,i in enumerate(OLD): T(f'O{k}',P.tear(P.printed(P.thumb(i),760,(200,196,186),6,k),130+k,7,9))
    T('name',L('Wifies','anton-400',230,seed=11,px=90,py=40));T('no',L('almost no views','special-elite-400',84,seed=12))
    for k,(s,q) in enumerate((('14 million views','Alex'),('9 million views','Matchbox'),('34 million views','The world that doesn’t exist'))): T(f'n{k}',L(s,'anton-400',110,seed=14+k))
    i,h,pos,hit,f=screen();T('scr',i);setup.h=h;ln=[k for k in pos if 'video isn' in pos[k][1] or "isn't of" in pos[k][1] or 'The footage' in pos[k][1]];k0=min(ln);end=min(k for k in pos if k>=k0 and 'we all' in pos[k][1] or k>=k0 and 'pretend' in pos[k][1]);setup.y0=pos[k0][0];setup.L=[]
    txt="The footage in this video isn't of a real person, an ARG is a story that's known to be fictional";full='';sp=[]
    for k in range(k0,end+1): sp.append((k,len(full)));full+=pos[k][1]+' '
    a=full.index('The footage');b=a+len(txt);assert full[a:b]==txt,(full,)
    for k,o in sp:
        s=pos[k][1];x,y=max(a,o)-o,min(b,o+len(s))-o
        if y>x: x0=60+f.getlength(s[:x]);x1=60+f.getlength(s[:y]);setup.L.append((pos[k][0],x0,x1))
    T('hl',P.Image.new('RGBA',(256,256),(250,214,70,255)))
    z=P.Image.new('RGBA',(1240,2480),(0,0,0,0));d=P.ImageDraw.Draw(z);d.rounded_rectangle((8,8,1232,2472),150,fill=(38,39,43,255));d.rounded_rectangle((20,20,1220,2460),140,fill=(9,9,11,255));d.rounded_rectangle((70,150,1170,2330),30,fill=(17,18,21,255));d.rounded_rectangle((520,80,720,98),9,fill=(34,35,40,255));T('ph',z)
    gl=np.zeros((256,256,4),np.uint8);Y,X=np.mgrid[-1:1:256j,-1:1:256j];gl[...,:3]=(120,150,200);gl[...,3]=np.clip(np.clip(1-np.hypot(X,Y),0,1)**2.6*95*(1+.5*(np.random.default_rng(1).random(X.shape)-.5)),0,255);T('glow',P.Image.fromarray(gl))
    for k,(n,i) in enumerate((('xXCraftykingXx','sX7-uHzs6UE'),('MATCHBOX','n9xpEzx2Zxo'),('AveryTheMayo','60C5dcEfGnY'))):
        g=P.PR.paper(900,1060,(240,234,218),k,False);d=P.ImageDraw.Draw(g);g.paste(P.printed(P.thumb(i),780),(60,60));d.text((60,560),n,font=P.F('oswald-600',78),fill=P.INK)
        for j,s in enumerate(('Created','Built by')): d.text((60,720+j*150),s,font=P.F('special-elite-400',54),fill=(110,102,94));d.line((330,776+j*150,840,776+j*150),fill=P.INK,width=4)
        T(f'c{k}',P.tear(g,150+k,7,10));T(f'q{k}',P.words('?','permanent-marker-400',150,P.RED))
WP=[];
for k in range(11): WP.append(((-1)**k*(1.9+.9*(k%3)),(.9,-1.1,.2,1.5,-1.6)[k%5],-3.-k*2.35))
SW,VW=2.2,2.2*PW/1080;VH=VW*2180/1100
def scene(t):
    w=lambda s,f,a:a*math.sin(t*f+s);o=[]
    if t<S('b2')-.35:
        # a flight between the hanging photos
        q=sm(A0-.2,S('b2')+1.2,t);u=(t-A0)/(S('b2')-A0);z=6.2-27.5*(.35*u+.65*q);e=(w(1,.5,.35),w(2,.43,.18)+.1,z);cam=(e,(w(3,.4,.15),.0,z-8),46,w(5,.4,.012),6.2,30.)
        for k,(x,y,zz) in enumerate(WP):
            ty=WALL[k] if k<5 else None;kk=f'W{k}' if k<4 else f'O{(k-4)}';late=k>=4;o.append(dict(k=kk,x=x,y=y+.05*math.sin(t*.9+k),z=zz,w=3.3 if not late else 2.7,r=(-3,4,-2,3,-4)[k%5]+.6*math.sin(t*.7+k),turn=(-14 if x<0 else 14)*-1,g=.9,sh=0,a=1-sm(4.4,3.2,z-zz+2.2) if 0 else 1))
        for k in range(8): x,y,zz=R0[k];o.append(dict(k=f'O{k%10}',x=x,y=y,z=zz,w=2.4,r=8*math.sin(k*3),turn=0,g=.35))
        f=at('b1','fies')
        if t<at('b1','Channels')+.6: a=eo(at('b1','Wi')-.12,at('b1','Wi')+.3,t);o.append(dict(k='name',x=0,y=-.05,z=e[2]-5.2,w=2.5,r=-2-(1-a)*6,a=a*(1-sm(at('b1','Channels')-.1,at('b1','Channels')+.35,t)),sh=0,o=9))
        a=eo(at('b1','almost')-.1,at('b1','almost')+.3,t)*(1-sm(at('b1','something')-.1,at('b1','something')+.3,t));o.append(dict(k='no',x=0,y=-1.45,z=e[2]-5.4,w=2.5,r=1.5,a=a,o=9));return cam,o
    if t<S('b3')-.25:
        K=[(0,0,NX,0,13.5,0,0,0),(S('b2')-.6,S('b2')+.9,NX-3.9,.55,6.4,.2,0,0),(at('b2','views')+.35,at('b2','Matchbox')+.35,NX+.2,.35,6.0,.2,0,.008),(at('b2','million',1)+.3,at('b2','thirty')-.2,NX+5.,.0,9.4,-.2,0,-.005),(at('b2','million',2)+.2,S('b3')+.3,NX+5.6,-.1,8.2,.2,0,0)]
        x,y,z,dx,dy,ro=path(K,t);cam=((x-dx+w(1,.7,.05),y+w(2,.6,.04),z),(x,y,0),40,ro,z,46.);sq=lambda m:.92*math.sqrt(m)
        for k,(i,X_,Y_,m,wd,n) in enumerate((('W0',NX-3.9,.75,14.52,at('b2','Alex'),at('b2','fourteen')),('W1',NX+.2,.55,9.05,at('b2','Matchbox'),at('b2','nine')),('W2',NX+6.1,.45,34.05,at('b2','world'),at('b2','thirty')))):
            ww=sq(m);drop(o,t,wd-.15 if k else S('b2')+.2,i,X_,Y_,0,ww,(-1.5,1.6,-1.)[k]);drop(o,t,n,f'n{k}',X_+(.1,.0,.2)[k],Y_-ww*.30-.32,.5,(2.1,1.95,2.9)[k],(1.5,-1.5,1.2)[k])
        o+=[dict(k='O3',x=NX+1.4,y=2.6,z=-4,w=5,r=8,g=.16),dict(k='O5',x=NX-5,y=-2.8,z=-4,w=5,r=-8,g=.16),dict(k='O7',x=NX+8,y=-3.4,z=-4,w=5,r=5,g=.16)];return cam,o
    if t<S('b4')-.3:
        h=setup.h;vis=2180;sy=lambda y:max(0,y)
        a,b=S('b3')+.55,at('b3','point')+.7;q=0;n=5;tot=setup.y0-820
        for j in range(n): q+=(eo(lp(a,b,j/n),lp(a,b,j/n)+.95,t,3))/n                    # a thumb scrolls in strokes, not evenly
        y=tot*q;K=[(0,0,PX,0,9.5,1.5,0,.12),(S('b3')-.35,S('b3')+1.6,PX,.35,6.3,.6,0,.05),(at('b3','below')-.6,at('b3','reading')+.4,PX,-.02,2.55,-.05,0,0)];x,yy,z,dx,dy,ro=path(K,t);cam=((x-dx+w(1,.7,.02),yy+w(2,.6,.02)-.1,z),(x,yy,0),40,ro,z,20.)
        o+=[dict(k='glow',x=PX,y=0,z=-1.6,w=13,a=.8),dict(k='ph',x=PX,y=0,z=0,w=2.5),dict(k='scr',x=PX,y=0,z=.004,w=2.5*1100/1240,win=(y/h,1100/PW*0+2180/1100*PW/h),g=1.05,o=2)]
        W_=2.5*1100/1240;px=W_/PW;top=W_*2180/1100/2;c0=at('b3','reading')-.75
        for j,(ly,x0,x1) in enumerate(setup.L):
            g=sm(c0+j*.26,c0+j*.26+.3,t)
            if g>0 and ly-y>0: o.append(dict(k='hl',x=PX-W_/2+(x0+x1)/2*px,y=top-(ly-y+27)*px,z=.012,w=(x1-x0)*px,win=(0,56/(x1-x0)),reveal=g,a=.33,o=3,at=(PX,0,0)))
        return cam,o
    K=[(0,0,QX-1.2,.3,10.5,0,0,0),(S('b4')-.5,S('b4')+1.,QX,.0,8.4,.4,0,0),(at('b4','question',1)-.3,at('b4','built')+.3,QX,-.55,6.6,-.4,0,.006),(at('b4','existed'),END_+.2,QX+.2,-.2,7.4,.3,0,-.004)];x,y,z,dx,dy,ro=path(K,t);cam=((x-dx+w(1,.7,.05),y+w(2,.6,.04),z),(x,y,0),40,ro,z,46.)
    for k in range(3):
        drop(o,t,S('b4')+.15+.22*k,f'c{k}',QX+(k-1)*3.1,(.05,-.1,.08)[k],(0,.25,-.1)[k],2.75,(-2.2,1.2,-1.4)[k])
        for j,wd in enumerate((at('b4','long'),at('b4','who'))): drop(o,t,wd+.16*k,f'q{k}',QX+(k-1)*3.1+.42,(.05,-.1,.08)[k]-.68-.44*j,(0,.25,-.1)[k]+.05,.36,6*(-1)**k,d=.25,at=(QX+(k-1)*3.1,(.05,-.1,.08)[k],(0,.25,-.1)[k]),o=3)
    return cam,o
END_=S('c1');R0=[(float(R_.uniform(3.8,6.2))*(-1)**k,float(R_.uniform(-2.8,2.8)),-6.-k*3.6) for k in range(8)]
