from desk import *
STYLE=dict(cf='space-grotesk-700.ttf',cz=66,len=20)
MUSIC=('SB_computations',14,1.15)
def morph(e,t,q,head=(0,0),ty=0):
    """the pig's own parts: q=0 it lies, q=1 it stands"""
    l=e.ent[t];o=[];hp=lerp((0,12,6),(0,18,0),q);w,h,d=10-2*q,16-4*q,8-4*q;by=lerp(10,12,q)
    o+=part(l,(0,0),(8,8,8),(-4,-4*(1-q),-4*q),hp,rot(*head))
    if q<.5: o+=part(l,(16,16),(4,3,1),(-2,-3*(1-q)+2*q,8-4*q),hp,rot(*head))
    o+=[(p,u,L,n) for p,u,L,n in part(l,(28,8),(10,16,8),(-5,-8,-4),np.zeros(3),rot(90*(1-q)))];o=o[:-6]+[(( [np.array(k)*np.array([1-.2*q,1-.25*q,1-.5*q])+np.array([0,by,0]) for k in p]),u,L,n) for p,u,L,n in o[-6:]]
    for x,z in((-3,5-1*q),(3,5-1*q),(-3,-5+1*q),(3,-5+1*q)): o+=part(l,(0,16),(4,6,4),(-2,-6,-2),np.array([x*(1-.33*q),6.,z]),np.eye(3))
    return o
def field():
    w=World(110,60,110);h=hills(110,110,21,20,13);x,z=np.mgrid[0:110,0:110];k=np.exp(-(((x-55)/16.)**2+((z-55)/16.)**2)**2);h=np.round(h*(1-k)+20*k).astype(int);land(w,h,water=15,flowers=.03,seed=6);r=np.random.default_rng(5)
    for _ in range(70):
        a,b=int(r.integers(4,106)),int(r.integers(4,106))
        if h[a,b]>15 and (a-55)**2+(b-55)**2>230: w.tree(a,b,int(r.integers(5,8)),y=h[a,b]+1)
    house(w,47,21,40,9,7,4);w.b[50:61,:,48:66][np.isin(w.b[50:61,:,48:66],[w.id('tallgrass')])]=0;w.torch(49,21,48);w.torch(54,21,48);return w
def story(e,T):
    a=T.at;F=field();S=studio(e);[e.etex(k) for k in('creeper/creeper','pig/pig')];e.skin('notch');p0=e.ei[e.ent['pig/pig']];c0=e.ei[e.ent['creeper/creeper']];pk=p0.copy();pk[16:32,16:40]=np.tile(p0[17:25,37:45],(2,3,1));pk[20:32,20:28]=np.tile(p0[17:25,37:45],(2,1,1))[:12];r=np.random.default_rng(1);R=r.random((64,64));R[8:16,8:16]=.5+.5*R[8:16,8:16]
    for i in range(13): m=R<i/12;q=np.where(m[...,None],c0,pk);e.ent[f'c{i}']=len(e.ei);e.ei.append(q)
    e.ea=None
    def crp(tx): o=creeper(e);return [(p,u,e.ent[tx],n) for p,u,_,n in o]
    def open_(t,d,G):
        k=T.at(1,'supposed')-.05;z=50+t*1.15;c=dict(w=F,look='dusk',cam=((55.5+1.6-.5*t,22.1+.1*t,z+4.0),(55.35,22.15 if t<k else 21.8,z),46),shad=40,focus=(4.0,1.6),over=dict(sun=(.45,.35,.80)))
        c['ents']=[place(creeper(e,30*math.sin(G*9)),(55.4,21,z),0,1.)] if t<k else [place(quadr(e,'pig/pig',30*math.sin(G*9)),(55.4,21,z),0,1.)];return c
    bp=Image.new('RGBA',(900,900),(24,58,120,255));d_=ImageDraw.Draw(bp);[d_.line((x,0,x,900),fill=(60,96,160,255),width=2) or d_.line((0,x,900,x),fill=(60,96,160,255),width=2) for x in range(0,900,60)];wl=(235,242,255,255)
    d_.rectangle((240,300,660,510),outline=wl,width=9);d_.rectangle((120,230,300,410),outline=wl,width=9);[d_.rectangle((x,510,x+80,660),outline=wl,width=9) for x in(270,550)];d_.rectangle((96,330,122,392),outline=wl,width=7);d_.line((240,725,660,725),fill=wl,width=5);[d_.line((x,705,x,745),fill=wl,width=5) for x in(240,660)];d_.line((730,300,730,510),fill=wl,width=5);[d_.line((710,y,750,y),fill=wl,width=5) for y in(300,510)];d_.text((450,110),'PIG',font=font('space-grotesk-700.ttf',90),fill=wl,anchor='mm')
    n1,n2=[text([s],'space-grotesk-700.ttf',92) for s in('16','8')]
    S2=World(40,24,40);S2.fill((0,0,0),(39,3,39),'black_concrete');S2.fill((12,4,15),(27,13,15),'dark_oak_planks');[S2.fill((x,4,15),(x,13,15),'log') for x in(12,27)];S2.set(17,4,18,'craft');S2.fill((23,4,16),(24,4,16),'barrel');S2.set(24,5,16,'barrel');S2.torch(23,5,16,12);S2.torch(14,4,17,12)
    D=Desk(e,'black_walnut_veneer_01',.72);D.put('bp',bp,0,-.35,4.4,-2).put('nt',ph('notch','Notch, 2009'),-1.2,2.15,1.6,7,.2,'drop').put('stk',PR.cut('item/porkchop',300,-14),1.35,2.05,1.1,0,.6,'drop',sh=0)
    k2=T.at(2,'mixes')-T.at(2)
    def anim(t):
        u=ss(k2,k2+.7,t);im=bp.copy();P=[np.array((450,785.)),np.array((815,405.))]
        for a_,p,q,s_ in((n1,P[0],P[1],1),(n2,P[1],P[0],-1)): c=p*(1-u)+q*u+np.array([0,s_*170*math.sin(math.pi*u)*.5]);i=Image.fromarray((a_*np.array([1,1,1,255])).astype(np.uint8));im.alpha_composite(i,(int(c[0]-i.width/2),int(c[1]-i.height/2)))
        e.pic(D.pn('bp'),im)
    D.put('r1',ringp(190,150,2,t=9),.03,1.32,.95,0,k2+.8,'draw',sh=0).put('r2',ringp(190,150,4,t=9),1.8,-.63,.95,0,k2+1.0,'draw',sh=0)
    _pl=D.shot([(0,-.05,1.15,6.1,22,-4),(k2-1.4,.05,.75,5.7,20,2),(k2+1.2,.15,.9,5.7,18,0)])
    def plan(t,d,G): anim(t);return _pl(t,d,G)
    def stand(t,d,G):
        k=T.at(3,'stands')-T.at(3)-.3;q=ss(k,k+.75,t);q=q+.06*math.sin(min(1,max(0,(t-k-.6)/.5))*math.pi*2)*(1-ss(k+.6,k+1.1,t));an=math.radians(62-30*ss(k,d,t));r=5.4;h=T.at(3,'looking')-T.at(3)-.1;y=math.degrees(an)*ss(h,h+.45,t);c=np.array([20,5.0+.55*q,20.]);return dict(w=S,look='studio',ex=.62,glow=.15,cam=(c+np.array([r*math.sin(an),.9,r*math.cos(an)]),c,46),ents=[place(morph(e,'pig/pig' if q<.5 else 'pig/pig',clamp(q),(0,y)),(20,4,20),0,1.15)],shad=12)
    def follow(t,d,G):
        k=T.at(4,'exploded')-T.at(4)-.05;z=49.5+min(t,k)*1.1;u=t-k;tn=ss(1.6,2.1,t)
        if u<0:
            sw=1+.10*ss(k-.9,k,t)*(1+.4*math.sin(t*40));return dict(w=F,look='dusk',cam=((57.6-.2*t,22.6,z+7.6),(55.5,22.0,z+.6),46),ents=[walkp(e,'notch',(54.8,21,z+2.6),G,0,head=(0,-38*math.sin(min(1,t/1.5)*math.pi))),place(crp('c0'),(56.1,21,z),0,sw,tn=(1+.8*ss(k-.5,k,t)))],shad=40,over=dict(sun=(.45,.35,.80)))
        zz=49.5+k*1.1;sh=.25*math.exp(-u*4);fl=math.exp(-u*5);return dict(w=FX,look='dusk',cam=(np.array((57.6-.2*k,22.6,zz+7.6))+sh*np.array([math.sin(G*50),math.cos(G*43),0]),(55.5,22.0,zz+.6),46),ents=bits(e,u,(56.1,21.8,zz),['grass_block_top','dirt','dirt','stone'],90,3,8.,.24),shad=40,lights=[((56.1,22,zz),16.,tuple(14*fl*np.array((1.,.8,.5))))],over=dict(sun=(.45,.35,.80)),ex=.92+2.4*math.exp(-u*9))
    zz=49.5+(T.at(4,'exploded')-T.at(4)-.05)*1.1;FX=World(110,60,110);FX.b=F.b.copy();FX.n=list(F.n);FX.bx=list(F.bx);FX.lamps=list(F.lamps);g=np.random.default_rng(2)
    for x in range(48,64):
        for y in range(16,26):
            for z in range(int(zz)-8,int(zz)+8):
                if (x+.5-56.1)**2+((y+.5-21)*1.25)**2+(z+.5-zz)**2<(3.4+g.uniform(-.6,.5))**2: FX.b[x,y,z]=0
    def skin_(t,d,G):
        i=int(12*ss(.3,1.6,t));an=math.radians(-26+30*t/d);c=np.array([20,5.35,20.]);return dict(w=S,look='studio',ex=.62,glow=.15,cam=(c+np.array([3.1*math.sin(an),.15,3.1*math.cos(an)]),c,42),ents=[place(crp(f'c{i}'),(20,4,20),0,1.)],shad=10)
    def pair(t,d,G): return dict(w=F,look='day',cam=(lerp((55.5,22.0,62.5),(55.5,22.4,64.6),ss(0,1,t/d)),(55.5,21.75,57),44),ents=[place(creeper(e,0,(0,-10*math.sin(t))),(54.55,21,57.4),12),place(quadr(e,'pig/pig',0,(0,14*math.sin(t*1.3))),(56.6,21,57.2),-14)],shad=40,over=dict(sun=(.35,.7,.6)))
    return [(0,open_),(a(2)-.05,plan,('blocks',.45)),(a(3)-.05,stand,('down',.28)),(a(4)-.05,follow,('page',.45)),(a(5)-.05,skin_,('black',.4)),(a(5,'Every')-.1,pair,('mosaic',.35))]
def NOTES(T): return []
