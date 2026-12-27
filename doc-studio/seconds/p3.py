"""part 3: one block for every week a channel had existed before the film about it came out"""
import math,numpy as np;from datetime import datetime as D;from cues import *;import paper as P;from p1 import sm,eo,lp,path,drop
MC=P.H.parent/'dream/assets/mc/block';B=.5;WD=1.0                                    # a week is .5 high and 1 wide
TW=[('nick',14.,62,'stone_bricks','TheNick56','created 2023, film 2024','435 days'),('old',22.5,153,'oak_planks','Old Minecraft Reuploads','created 2021, film 2024','1,074 days'),('andrew',31.,409,'quartz_bricks','AndrewGaming67','created 2016, film 2024','2,862 days'),
    ('alex',44.,14,'emerald_block','xXCraftykingXx','','97 days'),('match',49.4,7,'redstone_block','MATCHBOX','','48 days'),('avery',54.8,3,'gold_block','AveryTheMayo','','23 days')]
TX={k:x for k,x,*_ in TW};KX=78.;KU=['2024-09-14T02','2024-09-14T16','2024-09-15T21','2024-09-17T02','2024-09-18T16','2024-09-19T00','2024-09-19T23','2024-09-21T16','2024-09-23T02','2024-09-24T01','2024-10-15T17'];ku=[(D.fromisoformat(s)-D(2024,9,9)).total_seconds()/86400 for s in KU]
def col(n,tex,seed,side=1.):
    """n blocks on top of each other, two wide, every one its own shade, with a dark joint between them"""
    a=np.asarray(P.Image.open(MC/f'{tex}.png').convert('RGB').crop((0,0,16,16)),np.float32);r=np.random.default_rng(seed);S=5;o=[]
    for k in range(n):
        q=np.hstack([a,a] if k%2 else [a[:,::-1],a[:,::-1]])*r.uniform(.80,1.06);q=np.repeat(np.repeat(q,S,0),S,1);q[-2:]*=.35;q[:2]*=1.18;o.append(q)
    g=np.vstack(o);w=g.shape[1];x=np.linspace(-1,1,w);g*=(1-.22*np.abs(x)**3)[None,:,None]*side;return P.Image.fromarray(np.clip(g,0,255).astype(np.uint8))
def setup(v,ids):
    T=v.tex;L=P.label;gy=(112,104,95)
    for i,(k,x,n,tx,nm,yr,dy) in enumerate(TW):
        m=n
        while m>0: c=min(32,m);T(f'T{k}{(n-m)//32}',col(c,tx,i*50+m));T(f'S{k}{(n-m)//32}',col(c,tx,i*50+m,.42));m-=c
        T(f'c{k}',P.tear(P.Image.fromarray(np.repeat(np.repeat(np.asarray(P.Image.open(MC/f'{tx}.png').convert('RGB').crop((0,0,16,16))),24,0),24,1)),5,1,1)) if 0 else None
        T(f'n{k}',L(nm,'oswald-600',76,seed=200+i,sub=(yr,'special-elite-400',46,gy) if yr else None));T(f'd{k}',L(dy,'anton-400',120,seed=210+i,px=54,py=26))
        t=np.asarray(P.Image.open(MC/f'{tx}.png').convert('RGB').crop((0,0,16,16)),np.float32)*1.15;T(f'U{k}',P.Image.fromarray(np.clip(np.repeat(np.repeat(np.vstack([np.hstack([t,t])]*2),10,0),10,1),0,255).astype(np.uint8)))
    for k,i,h,j in LIFE: T('v'+i,P.tear(P.printed(P.thumb(i),620),300+j,6,8))
    for k in range(2):
        s=P.PR.paper(980,140,(238,232,216),3+k,False);d=P.ImageDraw.Draw(s)
        for j in range(7): d.rectangle((j*140+8,8,j*140+131,131),outline=(120,112,102),width=4)
        T(f'wk{k}',s)
    x=P.Image.new('RGBA',(980,140),(0,0,0,0));d=P.ImageDraw.Draw(x)
    for j in range(7): d.line((j*140+34,34,j*140+106,106),fill=(*P.RED,255),width=13);d.line((j*140+106,34,j*140+34,106),fill=(*P.RED,255),width=13)
    T('xx',x)
    T('made',L('Channel created','special-elite-400',56,sub=('December 1, 2024','oswald-600',84,P.INK),seed=221));T('film',L('Wifies film','special-elite-400',56,sub=('March 9, 2025','oswald-600',84,P.INK),seed=222));T('week',L('one block = one week','special-elite-400',64,seed=223));T('flm',P.tear(P.printed(P.thumb(ids['alexfilm']),900),224,7,10));T('rawb',P.tear(P.printed(P.thumb('Bnj_6LrQy4Y'),900,(96,120,150),6),226,8,11));T('raw',P.tear(P.printed(P.thumb('sX7-uHzs6UE'),900),225,7,10))
    # the exception, on squared paper: every upload on its real day
    w,h=2600,1300;i=P.PR.paper(w,h,(242,238,224),8,False);d=P.ImageDraw.Draw(i)
    for q in range(0,w,52): d.line((q,0,q,h),fill=(214,214,206),width=2)
    for q in range(0,h,52): d.line((0,q,w,q),fill=(214,214,206),width=2)
    d.text((150,120),'KNIGHTS',font=P.F('anton-400',150),fill=P.INK);d.text((150,345),'82 days old when the film came out',font=P.F('special-elite-400',66),fill=gy);d.line((150,900,2450,900),fill=P.INK,width=7)
    for q in range(6): xx=150+q*7*2300/38;d.line((xx,880,xx,930),fill=P.INK,width=6);d.text((xx,960),('Sep 9','Sep 16','Sep 23','Sep 30','Oct 7','Oct 14')[q],font=P.F('oswald-500',56),fill=P.INK,anchor='mt')
    d.text((150,1090),'each mark is one upload, 2024',font=P.F('special-elite-400',56),fill=gy);T('chart',P.tear(i,226,10,14))
    m=P.Image.new('RGBA',(60,420),(0,0,0,0));P.ImageDraw.Draw(m).rounded_rectangle((18,6,42,414),10,fill=(*P.RED,255));T('mk',m)
    i=P.PR.paper(2600,620,(242,238,224),9,False);d=P.ImageDraw.Draw(i);d.text((150,80),'xXCraftykingXx',font=P.F('anton-400',120),fill=P.INK);d.line((150,440,2450,440),fill=P.INK,width=7);d.text((1300,480),'December 4, 2024',font=P.F('oswald-500',60),fill=P.INK,anchor='mt');T('ch2',P.tear(i,227,10,14));T('three',L('3 uploads','special-elite-400',64,seed=228))
def tower(o,k,n,x,a=1.,dark=1.,cut=None,cam=(0,0,9)):
    m=n;j=0
    while m>0:
        c=min(32,m);y=(j*32+c/2)*B
        if abs(y-cam[1])<70:
            o.append(dict(k=f'T{k}{j}',x=x,y=y,z=0,w=WD,a=a,g=1.12*dark));s=1 if cam[0]>x else -1
            o.append(dict(k=f'S{k}{j}',x=x+s*WD/2,y=y,z=-WD/2,w=WD,turn=90*s,a=a,g=1.*dark,at=(x,y,-.02)))
        m-=c;j+=1
    if cam[1]>n*B: o.append(dict(k=f'U{k}',x=x,y=n*B,z=-WD/2,w=WD,tilt=-90,a=a,g=1.25*dark,at=(x,n*B-1,.02),o=2))
VID=[l.split() for l in (P.H/'assets/yt/ids.txt').read_text().splitlines()];LIFE=[]                    # what these channels had posted before the film, pinned at the height of its real week
for k,ch,a,b in (('nick','TheNick56','2023-01-05','2024-03-15'),('old','Old_Minecraft_Reuploads','2021-03-05','2024-02-12'),('andrew','AndrewGaming67','2016-08-16','2024-06-17')):
    V=[(v[0],(D.fromisoformat(v[2])-D.fromisoformat(a)).days/7) for v in VID if ch.replace('_','') in ''.join(v[1:-2]).replace('_','')+v[1].replace('_','') and v[2][:10]<b]
    for j,(i,wk) in enumerate(sorted(V,key=lambda q:q[1])): LIFE.append((k,i,wk*B,j))
c1,c2,c3=S('c1'),S('c2'),S('c3');AT=at('c2','Andrew');FALL=at('c3','numbers')-.1;LAND=at('c3',"Alex's")+.15
K=[(0,0,44.2,1.0,6.6,.6,0,.015),(c1-.6,c1+1.3,44.0,1.1,5.9,.3,.1,0),(at('c1','put'),at('c1','day',1)+1.4,44.0,3.5,11.2,-.5,-.2,-.006),
   (c2-1.3,at('c2','Nick')+.35,TX['nick']+1.2,2.1,9.0,.9,-.7,0),(at('c2','Old')-.75,at('c2','Old')+.5,TX['old']+1.3,2.1,9.0,.9,-.7,.0),(at('c2','almost')-.15,at('c2','Andrew')+.2,TX['old']+4.6,14.,17.,-.2,-3.,.02),
   (AT-.2,at('c2','eight')+.75,TX['andrew']+1.4,409*B-.6,8.6,.6,-.4,-.015),(at('c2','Those')-.5,E('c2')+.4,TX['andrew']+.6,409*B-5.5,6.2,1.5,11.,.05),
   (FALL,LAND,TX['alex']+2.2,3.55,14.,.4,-.3,0),(at('c3','Matchbox')-.5,at('c3','Matchbox')+.4,TX['match']-1.,3.4,13.6,.3,-.2,.008),(at('c3',"Avery's")-.5,at('c3',"Avery's")+.5,TX['avery']+.6,1.6,8.4,.4,0,-.008),(at('c3','twenty'),E('c3')+.3,TX['match']+.1,3.7,14.2,0.,-.1,0),
   (at('c4','One')-.75,at('c4','One')+.55,KX-.3,3.35,7.6,.2,0,0),(at('c4','only'),at('c4','posted'),KX-1.,3.1,6.6,.2,0,.006),(at('c4','weeks'),E('c4'),KX+1.,3.0,7.0,-.2,0,-.006),(S('c5')-.7,S('c5')+.6,KX,-2.9,6.4,.2,0,0),(at('c5','down')-.3,E('c5')+.75,KX,-2.85,.35,0,0,0)]
def scene(t):
    x,y,z,dx,dy,ro=path(K,t);w=lambda s,f,a:a*math.sin(t*f+s);e=(x+dx*1.6+w(1,.7,.06),y+dy+w(2,.6,.05),z);cam=(e,(x,y,0),42,ro+w(5,.4,.003),max(z,.4),30. if t<S('c4')-.3 else 20.);o=[]
    if t<at('c4','One')+.3:
        ax=TX['alex'];f0,f1=at('c1','put')-.1,at('c1','film')-.2;g0=E('c1')-.1
        if t<c2+1.:
            drop(o,t,c1+.1,'raw',ax-.1,1.6,-.9,3.9,-2.);u=sm(at('c1','put')-.4,at('c1','put')+.5,t);
            for q in o: q['x']-=u*5.2;q['z']-=u*2.2;q['g']=1-.35*u
            drop(o,t,at('c1','created')-.35,'made',ax-lp(-.1,3.3,u),lp(-.35,.35,u),.35,lp(2.7,2.3,u),1.4)
            o.append(dict(k='rawb',x=ax+3.2,y=4.4,z=-4.5,w=8.5,r=5,g=.17));o.append(dict(k='rawb',x=ax-5.,y=-.6,z=-5.,w=8.,r=-7,g=.13))
            for k in range(14):
                b=lp(f0,f1,k/13)
                if t<b-.1: continue
                a=eo(b-.1,b+.35,t);m=sm(g0+k*.022,g0+k*.022+.34,t);yy=(k+.5)*B;o.append(dict(k=f'wk{k%2}',x=ax,y=yy,z=.02+(1-a)*.8,w=lp(3.5,WD,m),a=a*(1-m),sh=.0,o=1));o.append(dict(k='xx',x=ax,y=yy,z=.04,w=lp(3.5,WD,m),a=a*(1-m),reveal=min(1.,max(0.,(t-b-.05)/.2))*(6/7 if k==13 else 1.),o=2,at=(ax,yy,.02+(1-a)*.8)))
                if m>0: o.append(dict(k='Talex0',x=ax,y=yy,z=0,w=WD,win=((13-k)/14,1/14),a=m,g=1.12))
            drop(o,t,at('c1','day',2)-.2,'film',ax-3.3,6.7,.3,2.3,-1.4);drop(o,t,at('c1','film')-.1,'flm',ax+3.7,5.7,-.6,3.3,2.)
        else: tower(o,'alex',14,ax,cam=e)
        for i,(k,xx,n,tx,nm,yr,dy) in enumerate(TW):
            if k!='alex' and abs(xx-x)<26 and (k in('nick','old','andrew') or t>FALL): tower(o,k,n,xx,cam=e)
        up=t<FALL+.9
        for k,i,h,j in LIFE:
            if up and abs(h-y)<34 and t>c2-1: q=(-1)**j;o.append(dict(k='v'+i,x=TX[k]+q*(1.75+.25*(j%3)),y=max(h,3.6 if k!='andrew' else h),z=-.3-.35*(j%4),w=2.1,r=q*(2+j%3)+.7*math.sin(t*.8+j),g=.72,sh=0))
        if up:
            for k,wd in (('nick',at('c2','Nick')),('old',at('c2','Old'))): xx=TX[k];drop(o,t,wd-.1,f'n{k}',xx+2.35,1.5,.45,2.9,-1.5)
            drop(o,t,c2+.9,'week',TX['nick']-2.,3.2,.3,2.3,2.)
            for k,n in (('nick',62),('old',153),('andrew',409)):
                xx=TX[k]
                if abs(n*B-y)<30: o.append(dict(k=f'd{k}',x=xx+(1.9 if k!='andrew' else 1.95),y=n*B-.7,z=.5,w=2.3 if k!='andrew' else 2.7,r=-1.5,sh=.6))
            drop(o,t,at('c2','Gaming')+.35,'nandrew',TX['andrew']+2.25,409*B-2.15,.45,3.,1.2)
        if t>FALL+.5:
            for k,wd,h in (('alex',at('c3','ninety'),7.9),('match',at('c3','forty'),4.4),('avery',at('c3','twenty'),2.4)): xx=TX[k];o.append(dict(k=f'n{k}',x=xx+.1,y=-.62,z=.5,w=2.5,r=(-1.2,1.,-.8)[int(k!='alex')+int(k=='avery')],sh=.7));drop(o,t,wd-.05,f'd{k}',xx,h,.3,2.3,(1.5,-1.5,1.2)[int(k!='alex')+int(k=='avery')])
    if t>at('c4','One')-1.:
        o.append(dict(k='chart',x=KX,y=3.4,z=0,w=8.6,r=-.7,sh=0));s=8.6/2600*.965;tt=[lp(at('c4','posted'),at('c4','person'),q/(ku[-1]-ku[0])) for q in [v-ku[0] for v in ku]]
        for j,q in enumerate(ku):
            a=eo(tt[j]-.12,tt[j]+.3,t);px=(150+q*2300/38-1300)*s;o.append(dict(k='mk',x=KX+px,y=3.4-(690-650)*s+(1-a)*.9-px*.0122,z=.03+(1-a)*.5,w=.17,a=a,sh=.4,lift=.03,at=(KX,3.4,0),o=3+j))
        o.append(dict(k='ch2',x=KX,y=-3.1,z=0,w=8.6,r=0));a=eo(S('c5')+.3,S('c5')+.8,t);o.append(dict(k='mk',x=KX,y=-3.1+(-90)*s*0+.22+(1-a)*.9,z=.03,w=.17,a=a,at=(KX,-3.1,0),o=3));drop(o,t,S('c5')+1.,'three',KX+1.3,-2.75,.12,1.5,-2.)
    return cam,o
