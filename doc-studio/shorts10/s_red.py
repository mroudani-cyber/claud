from desk import *
STYLE=dict(cf='jetbrains-mono-800.ttf',cz=58,len=20)
MUSIC=('SB_machina',16,1.15)
NF=48
def mini(e):
    """the small game on the screen: blocks in five plain tones, no pictures on them. rays walk through a small world; made once and kept"""
    f=H/'out/mini.npz'
    if f.exists(): return np.load(f)['a']
    X_,Y_,Z_=40,24,70;g=np.zeros((X_,Y_,Z_),np.uint8);n=np.round(6+6*noise(X_,Z_,14,5)[:X_,:Z_]).astype(int);n[17:24]=np.minimum(n[17:24],8)
    for x in range(X_):
        for z in range(Z_): g[x,:n[x,z],z]=1
    r=np.random.default_rng(2)
    for x,z in((13,48),(26,44),(12,34),(28,32),(14,22),(25,18),(11,12),(29,8),(16,4)): y=n[x,z];g[x,y:y+4,z]=2;g[x-1:x+2,y+3:y+5,z-1:z+2]=3;g[x,y+5,z]=3
    o=[];H2,W2=86,96;v,u=np.mgrid[0:H2,0:W2];u=(u+.5-W2/2)/(H2/2)*.62;v=-(v+.5-H2/2)/(H2/2)*.62
    for i in range(NF):
        p=np.array([20.5+1.2*math.sin(i*.12),11.6,64-i*.62]);yw=.32*math.sin(i*.10);d=np.stack([u*math.cos(yw)+math.sin(yw)*-1*-1,v-.18,-np.cos(yw)+u*math.sin(yw)],-1).reshape(-1,3);d=d/np.linalg.norm(d,axis=1,keepdims=True)+1e-9
        c=np.floor(p)[None].repeat(len(d),0).astype(int);st=np.sign(d).astype(int);tm=((c+(st>0))-p)/d;td=np.abs(1/d);out=np.zeros(len(d),np.uint8);al=np.ones(len(d),bool)
        for _ in range(90):
            ax=tm.argmin(1);q=np.arange(len(d));t=tm[q,ax];c[q,ax]+=st[q,ax];tm[q,ax]+=td[q,ax];ok=((c>=0)&(c<[X_,Y_,Z_])).all(1)&al;b=np.zeros(len(d),np.uint8);b[ok]=g[c[ok,0],c[ok,1],c[ok,2]];h=b>0
            if h.any():
                w=p+d*t[:,None]-c;m=np.ones_like(w)*.5;m[:]=w;m[q,ax]=.5;ed=(np.abs(m-.5).max(1)>.5-np.clip(.012*t,.05,.16))&(t<22);s_=np.where(ax==1,4,np.where(ax==0,2,3));s_=np.where(b==2,1,np.where(b==3,np.maximum(1,s_-1),s_));s_=np.where(ed,np.maximum(1,s_-1),s_);out[h]=s_[h];al&=~h
            if not al.any(): break
        o.append(out.reshape(H2,W2))
    a=np.array(o);np.savez(f,a=a);return a
def story(e,T):
    a=T.at;Y=PR.TYPE;SK=['sammyuri','Uwerta','StackDoubleFlow'];[e.skin(k) for k in SK];mi=mini(e)
    def scr(i): m=mi[int(i)%NF];q=np.zeros((86,96,4),np.uint8);q[...,3]=255;q[...,:3]=np.array([(26,14,12),(74,38,22),(140,78,40),(205,136,70),(255,214,140)],np.uint8)[m];q=np.kron(q,np.ones((8,8,1),np.uint8));q[::8,:,:3]=(q[::8,:,:3]*.72).astype(np.uint8);q[:,::8,:3]=(q[:,::8,:3]*.72).astype(np.uint8);e.pic('scr',q)
    N=110;w=World(N,60,N);w.fill((0,0,0),(N-1,3,N-1),'black_concrete');r=np.random.default_rng(3);wl=['white_wool','light_gray_wool','gray_wool','red_wool','orange_wool','lime_wool','light_blue_wool','cyan_wool'];wl=[x for x in wl if (MC/f'block/{x}.png').exists()]
    for lv in range(9):
        for bz in range(5):
            for bx_ in range(7):
                x0,z0,y0=22+bx_*10,16+bz*10,4+lv*4;c=wl[(bx_+bz*2)%len(wl)]
                if r.random()<.08: continue
                for j in range(0,8,2):
                    w.fill((x0,y0,z0+j),(x0+7,y0,z0+j),c);w.box((x0,y0+1.0,z0+j+.35),(x0+8,y0+1.07,z0+j+.65),'redstone_block',glow=.25 if (j+bx_)%4 else .8)
                    if j%4==0: w.box((x0+3,y0+1,z0+j),(x0+4,y0+1.13,z0+j+1),'smooth_stone' if (MC/'block/smooth_stone.png').exists() else 'stone');w.box((x0+3.4,y0+1.1,z0+j+.4),(x0+3.55,y0+1.5,z0+j+.55),'redstone_torch',glow=1.2,uv=(7,6,9,16))
                w.fill((x0+(lv*3)%8,y0,z0),(x0+(lv*3)%8,y0+3,z0),c)
    w.fill((43,4,70),(66,26,71),'black_concrete');w.fill((42,4,70),(42,27,71),'iron_block');w.fill((67,4,70),(67,27,71),'iron_block');w.fill((42,27,70),(67,27,71),'iron_block');S_=up(55,5.4,72.03,22.5,20.2);AM=dict(over=dict(sunc=(1.9,1.8,1.7),sky=(.42,.44,.52),amb=.10,fog=(90.,170.)),shad=85)
    def one(t,d,G): scr(8+int(t*3)/3*3);u=ss(.5,d*.9,t);return dict(w=w,look='studio',cam=(lerp((55,15.5,95),(63,37,150),u),lerp((55,15.5,72),(55,18,60),u),50),pics=[('scr',S_,1.25)],lights=[((55,14,80),24.,(1.2,.7,.35))],**AM)
    wide=snap(e,dict(w=w,look='studio',cam=((92,42,112),(55,17,40),50),over=AM['over'],shad=85),1000,900) if 0 else None
    D=Desk(e,'black_walnut_veneer_01',.70);k=a(2,'seven')-a(2);rd=a(2,'redstone')-a(2)
    scr(12);e.world(w);aa,_=e.frame(((88,40,118),(55,18,45),52),'studio',shad=85,over=AM['over'],pics=[('scr',S_,1.25)]);aa=develop(aa.astype(np.float32),None,dict(ex=1.1),1).astype(np.uint8);im=Image.fromarray(aa[400:1480]).resize((900,900),Image.LANCZOS);pr=PR.paper(952,952,(246,243,235),1);pr.paste(im,(26,26))
    D.put('m',pr,.25,-1.0,2.9,3).put('s',ph('sammyuri','sammyuri'),-.95,.7,1.6,-6,.2,'drop').put('c',doc(700,620,[(350,240,'7',PR.SANS,330,PR.RED,'mm'),(350,500,'months',Y,84,PR.INK,'mm')],2),.9,.95,1.6,5,k-.1,'drop').put('r',PR.cut('item/redstone',260,-10,tape=False),1.35,-.1,1.0,0,rd-.1,'drop',sh=0)
    who=D.shot([(0,-.2,.35,4.5,20,4),(k,0,.35,4.9,20,0),(k+3,.05,.4,4.7,18,-3)])
    L_=studio(e,60);n=7
    for i in range(n): L_.fill((22+i*2+i%1,4,30),(22+i*2,4,30),'iron_block');L_.box((21.6+i*2,4.95,30.35),(23.6+i*2,5.05,30.65),'redstone_block')
    def step(t,d,G):
        q=int(t+.35)%n;E=[];fl=math.exp(-((t+.35)%1)*2.2)
        for i in range(n): on=i==q;E.append(('b',bx(e,(22+i*2,5,30),(23+i*2,6,31),'redstone_lamp_on' if on else 'redstone_lamp',lt=(1.,1.,0.),glow=.9 if on else 0.)))
        return dict(w=L_,look='studio',cam=(lerp((26.0,7.8,42),(30.5,7.4,43),t/d),(26.5+4.2*t/d,5.3,30.5),46),ents=E,lights=[((22.5+q*2,6.4,31.6),8.,(2.4,1.6,.8))],over=dict(sunc=(1.0,.95,.9),sky=(.28,.28,.34)),shad=30,focus=(12,1.6))
    def team(t,d,G):
        k1=T.at(4,'screen')-T.at(4);on=ss(k1-.1,k1+.2,t);scr(20+int(t));z=78.6;E=[idle(e,s,(x,4,z),G,yaw=lerp((y-180 if i else y-180,),(y,),ss(k1-.7,k1-.05,t))[0],arms=(-70-16*math.sin(t*7+i),0) if (int(t*1.4)+i)%2 else (0,0),head=(-14,0),ph=i,size=2.) for i,(s,x,y) in enumerate(((SK[1],52.0,165),(SK[0],55,180),(SK[2],58.0,195)))];return dict(w=w,look='studio',cam=(lerp(lerp((55.7,7.7,96.2),(55,7.5,95.0),t/k1),(55,11.5,101),ss(k1-.7,k1+.5,t)),lerp((55,5.0,78),(55,11.2,72),ss(k1-.7,k1+.5,t)),50),pics=[('scr',S_,1.25*on)],ents=E,lights=[((55,14,80),22.,(1.3*on,.75*on,.4*on)),((55,14,92),24.,(2.6,2.4,2.3))],**AM)
    def play(t,d,G):
        k5=T.at(5,'thousands')-T.at(5);i=10+(int(t) if t<k5 else int(k5)+(t-k5)*14*ss(k5,k5+.8,t)+0);scr(i);u=ss(k5-.3,k5+1.2,t);return dict(w=w,look='studio',cam=(lerp((57,13,112),(55,14,103),u),(55,13.6,72),50),pics=[('scr',S_,1.3)],ents=[idle(e,SK[0],(55,4,84),G,yaw=180,size=2.6,head=(-16,0),arms=(-55-8*math.sin(t*12),-55+8*math.sin(t*12)))] if u<.02 or 1 else [],lights=[((55,14,80),24.,(1.3,.75,.4)),((58,15,93),20.,(2.2,2.,1.9))],**AM)
    return [(0,one),(a(2)-.05,who,('left',.24)),(a(3)-.05,step,('black',.4)),(a(4)-.05,team,('fade',.4)),(a(5)-.05,play,('tv',.45))]
def NOTES(T): return [fnt(T.at(3)+.1,T.at(3,'Your')-.1,None,290,'jetbrains-mono-800.ttf',84,'1 step per second'),fnt(T.at(3,'Your'),T.at(4)-.1,None,290,'jetbrains-mono-800.ttf',84,'your phone: billions'),fnt(T.at(5,'thousands')-.1,T.end-.3,None,230,'jetbrains-mono-800.ttf',92,'server sped up')]
