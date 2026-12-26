from desk import *
STYLE=dict(cf='oswald-600.ttf',cz=70,len=22)
MUSIC=('SB_i-walk-with-ghosts',30,1.1)
def biome(kind,seed):
    w=World(110,64,150);h=hills(110,150,seed,20,16);x=np.arange(110)[:,None];k=np.exp(-((x-55)/7.)**2);p=20+np.round(1.5*np.sin(np.arange(150)/19.))[None,:];h=np.round(h*(1-k)+p*k).astype(int);h[50:61]=20;r=np.random.default_rng(seed)
    if kind=='desert':
        land(w,h,top='sand',under='sandstone',flowers=0)
        for _ in range(60):
            a,b=r.integers(3,147),r.integers(2,108)
            if not 48<b<63: [w.set(b,h[b,a]+1+i,a,'cactus_side') for i in range(r.integers(1,4))] if r.random()<.6 else w.set(b,h[b,a]+1,a,'dead_bush')
    else:
        land(w,h,top='snowy' if kind=='snow' else 'grass',flowers=0 if kind=='snow' else .035,water=None if kind=='snow' else 15,seed=seed)
        for _ in range(110):
            a,b=int(r.integers(4,146)),int(r.integers(4,106))
            if not 49<b<62 and h[b,a]>15: w.tree(b,a,int(r.integers(5,8)),*(('spruce','sleaves') if kind=='snow' else ('log','leaves') if r.random()<.7 else ('birch','bleaves')),y=h[b,a]+1)
        w.b[49:62][np.isin(w.b[49:62],[w.id('tallgrass')])]=0
    return w
def farlands():
    w=World(120,120,120);r=np.random.default_rng(8);g=r.random((16,18,7)).astype(np.float32);from scipy.ndimage import zoom
    n=zoom(g,(120/16,120/18,120/7),order=3)[:120,:120,:120];f=zoom(np.random.default_rng(3).random((40,40,16)).astype(np.float32),(3,3,7.5),order=1)[:120,:120,:120];n=n+.22*(f-.5);z=np.arange(120)[None,None];y=np.arange(120)[None,:,None];solid=(n>.47)&(z>62+6*(noise(120,120,18,5)[:,:,None]-.5))&(y<104)
    h=hills(120,120,14,18,5);h[:,58:]=np.minimum(h[:,58:],18);land(w,h,flowers=.03,seed=4);w.b[52:69,:,:60][np.isin(w.b[52:69,:,:60],[w.id('tallgrass')])]=0
    b=w.b;b[solid]=w.id('stone');u=np.roll(solid,-1,1)|np.roll(solid,-2,1)|np.roll(solid,-3,1);up1=np.roll(solid,-1,1);b[solid&~u]=w.id('dirt');b[solid&(np.roll(solid,-1,1))&~np.roll(solid,-3,1)]=w.id('dirt');b[solid&~up1]=w.id('grass')
    for _ in range(26):
        x,q=int(r.integers(5,115)),int(r.integers(5,50))
        if not 50<x<70: w.tree(x,q,int(r.integers(4,7)),y=h[x,q]+1)
    return w
def walk(e,t,p,yaw=0,skin='kurtmac',v=1.): s=math.sin(t*7.5)*34*v;return place(human(e,skin,arms=(s*.8,-s*.8),legs=(-s,s),head=(math.sin(t*.7)*4,math.sin(t*.9)*9)),(p[0],p[1]+abs(math.cos(t*7.5))*.04,p[2]),yaw)
FL=dict(amb=.30,fog=(70.,130.),sun=(.42,.62,-.62),sunc=(2.7,2.3,1.8),sky=(1.0,1.15,1.45),gnd=(.55,.52,.50),torch=(1,1,1))
def story(e,T):
    P,D,S,F=biome('plain',5),biome('desert',9),biome('snow',12),farlands();[e.skin(k) for k in('kurtmac','notch')];e.etex('wolf/wolf_tame')
    sign=Image.new('RGBA',(640,320),(0,0,0,0));d=ImageDraw.Draw(sign);f=font('special-elite-400.ttf',62)
    for j,l in enumerate(['“impossible to','reach”']): d.text((320,96+j*82),l,font=f,fill=(24,18,10,255),anchor='mm')
    d.text((320,262),'Notch',font=font('special-elite-400.ttf',44),fill=(24,18,10,255),anchor='mm');e.pic('sign',sign)
    gold=[(x,y,z) for y in range(9) for x in range(-4+y//2,5-y//2) for z in range(-3+y//2,4-y//2)];mw=World(110,64,150);mw.__dict__.update(P.__dict__);
    C=World(110,64,150);C.b=P.b.copy();C.n=list(P.n);C.fill((49,21,60),(62,30,74),None);C.box((54.3,21,68.3),(55.7,21.12,69.7),'campfire_log_lit',glow=.6);C.lamps.append((55,21,69,15));C.box((49,21,66),(49.9,21.5,71),'oak_planks')
    def go(w,lk,z0,cam,**k):
        if w in(D,S): k=dict(k,ex=.62 if w is D else .70)
        def f(t,d,G): z=z0+t*4.3;p=(55.5,21,z);c=cam(t,d,z);return dict(w=w,look=lk,cam=c,ents=[walk(e,G,p)],**k)
        return f
    front=lambda t,d,z:((55.5+1.5-.5*t,21.9+.12*t,z+4.6-.1*t),(55.4,22.25,z),50)
    side=lambda t,d,z:((55.5+5.2,22.9,z+.9),(55.5,22.05,z+.15),52)
    def f_wall(t,d,G):
        u=ss(0,1,t/d);return dict(w=F,look='day',cam=(lerp((60,24,16),(57,50,10),u),lerp((60,46,75),(60,56,75),u),64),shad=75,over=FL,ents=[])
    def f_gap(t,d,G): u=t/d;return dict(w=F,look='day',cam=(lerp((30,40,52),(66,62,50),u),lerp((44,46,80),(74,64,80),u),66),shad=70,over=FL)
    def notch(t,d,G):
        sh=math.sin(t*6)*26*(1 if t<1.8 else 0);b=T.at(3,'Kurt')-T.at(3);k=ss(b-.1,b+.5,t)
        q=np.array([[52.2,22.0,80.42],[54.4,22.0,80.42],[54.4,23.1,80.42],[52.2,23.1,80.42]])
        return dict(w=Sg,look='day',cam=(lerp((54.6,22.9,88.6),(57.0,22.6,86.2),k),lerp((54.35,22.35,80),(56.7,22.15,80),k),46),ents=[place(human(e,'notch',arms=(-6,-70 if t<1.8 else -6),head=(0,sh)),(55.3,21,80.6),8),place(human(e,'kurtmac',arms=(4,-4),head=(-4,-38+38*k)),(57.6,21,80.9),-4)],pics=[('sign',q,1.)])
    Sg=World(110,64,150);Sg.b=P.b.copy();Sg.n=list(P.n);Sg.fill((48,21,74),(64,32,92),None);Sg.box((52.05,21.9,80.2),(54.55,23.2,80.36),'oak_planks');Sg.box((53.2,21,80.22),(53.4,21.95,80.34),'oak_log')
    def camp(t,d,G):
        b=T.at(4,'gave')-T.at(4);n=int(len(gold)*clamp((t-b)/2.6));l=e.ent['wolf/wolf_tame'];g=[('b',np.concatenate([bx(e,(52.2+x*.42,21+y*.42,64.4+z*.42),(52.2+(x+1)*.42,21+(y+1)*.42,64.4+(z+1)*.42),'emerald_block',uv=(0,0,16,16),lt=(1.,.8,.35)) for x,y,z in gold[:n]]))] if n else []
        w=part(l,(0,0),(6,6,4),(-3,-3,-2),np.array([0,14.5,7]),rot(0,math.sin(t*1.7)*20))+part(l,(18,14),(6,9,6),(-3,-4,-3),np.array([0,10.,-1]),rot(48))+part(l,(21,0),(8,6,7),(-4,-3,-3),np.array([0,12.5,2.5]),rot(62))+sum([part(l,(0,18),(2,8,2),(-1,-8,-1),np.array([x,8.,z]),np.eye(3)) for x in(-1.5,1.5) for z in(4,)],[])+sum([part(l,(0,18),(2,8,2),(-1,-8,-1),np.array([x,2.,-3.]),rot(-90)) for x in(-1.5,1.5)],[])
        fi=e.tex('campfire_fire');fl=[('b',quad([(55+a*.6-.0,21.1,69+c*.6),(55-a*.6,21.1,69-c*.6),(55-a*.6,22.2,69-c*.6),(55+a*.6,22.2,69+c*.6)],[(0,1),(1,1),(1,0),(0,0)],fi,(0,1,0),(1,1,2.6))) for a,c in((.8,.8),(.8,-.8))]
        return dict(w=C,look='dusk',cam=(lerp((57.2,22.6,74.4),(54.6,23.4,74.8),ss(0,1,t/d)),lerp((55.6,21.9,68),(54,22.1,66),ss(b-.5,b+1.2,t)),50),ents=[place(human(e,'kurtmac',legs=(-88,-84),arms=(-30+8*math.sin(t*4),-14),head=(4,18*math.sin(t*1.2))),(56.8,20.35,67.6),-24),place(w,(57.7,21,68.9),-40)]+g+fl,lights=[((55,22.2,69),9.,(2.6,1.3,.5))],focus=(6.6,2.2))
    def end(t,d,G):
        z=30+min(t,3.2)*4.3;s=1 if t<3.2 else 0;u=ss(.4,d,t);return dict(w=F,look='dusk',cam=(lerp((61.5,20.6,z-5.2),(62.2,24.2,29.5),u),lerp((60,22.5,z+6),(60,31.5,70),u),60),ents=[walk(e,G,(60.5,19,z),v=s)],shad=80,over=dict(FL,fogc=(.80,.62,.55),sunc=(3.2,2.0,1.1)))
    a=T.at;t1=T.t0['far1'];q=(a(2)-0)/4
    e.world(F);wall=still(e,f_wall(1.,4,0),700,860)
    r_=dict(day=P,des=D,sno=S)
    D1=Desk(e);m=PR.paper(1500,2300,(232,222,198),1);dr=ImageDraw.Draw(m);rr=np.random.default_rng(5)
    n=noise(1500,2300,90,4).T;N=(n*6).astype(int);ed=(np.abs(np.diff(N,axis=0,prepend=N[:1]))+np.abs(np.diff(N,axis=1,prepend=N[:,:1])))>0;am=np.asarray(m).copy();am[ed]=(am[ed]*.72).astype(np.uint8);lk=n<.27;am[lk]=(am[lk]*np.array([.80,.88,.98,1])).astype(np.uint8);m=Image.fromarray(am);dr=ImageDraw.Draw(m)
    dr.rectangle((0,0,1500,330),fill=(40,38,40,255));[dr.rectangle((int(x),int(y),int(x+rr.integers(20,110)),int(y+rr.integers(10,60))),fill=(232,222,198,255)) for x,y in zip(rr.integers(0,1500,70),rr.integers(150,420,70))];dr.text((750,120),'FAR LANDS',font=font('special-elite-400.ttf',130),fill=(232,222,198),anchor='mm');dr.ellipse((725,2045,775,2095),fill=(176,34,28));dr.text((750,2160),'center of the map',font=font('special-elite-400.ttf',74),fill=(40,36,34),anchor='mm')
    D1.put('map',m,0,0,4.6,2).put('kurt',ph('kurtmac','Kurt'),-.85,1.95,1.7,-7,.15,'drop')
    b=a(2,'It')-a(2);D1.put('route',linep(300,2000,[(150,1980),(120,1500),(185,1000),(130,500),(150,20)],3,t=15).transpose(Image.ROTATE_270),.02,.3,5.2,88,b,'draw',sh=0);D1.put('dist',wrd('12,550,821 blocks',z=120,c=PR.RED),-.55,-1.3,2.0,86,a(2,'twelve')-a(2),'drop',sh=0)
    k=a(2,'where')-a(2);desk1=D1.shot([(0,-.6,2.0,4.3,22,-4),(b-.5,-.3,1.8,4.5,22,-2),(b+.9,0,-1.1,5.6,30,3),(k+.2,0,-1.75,3.7,30,0)])
    D2=Desk(e,'black_walnut_veneer_01',.75);t_=PR.TYPE;D2.put('qt',doc(1150,900,[(575,250,'“...impossible to reach',t_,76,PR.INK,'mm'),(575,355,'the Far Lands.”',t_,76,PR.INK,'mm'),(575,560,'Notch, creator of Minecraft',t_,46,(90,84,78),'mm')],3),.12,-.5,3.7,-3).put('hl',mark(720,92),.02,-1.19,2.5,-3,a(3,'impossible')-a(3)-.1,'draw',sh=0,gain=.9).put('no',ph('notch','Notch'),-1.05,1.35,1.75,6,.2,'slide:left')
    k3=a(3,'So')-a(3);cal=doc(700,760,[(350,110,'MARCH',PR.SANS,120,PR.RED,'mm'),(350,230,'2011',PR.SANS,70,PR.INK,'mm')]+[(85+88*(i%7),340+88*(i//7),str(i-1),PR.SANS,44,PR.INK,'mm') for i in range(2,33)],1)
    D2.put('cal',cal,1.0,1.75,2.0,5,k3,'drop').put('ci',ringp(150,130,2,t=8),.26,1.95,.5,5,k3+1.1,'draw',sh=0)
    desk2=D2.shot([(0,-.2,.35,4.9,24,4),(k3-.2,-.1,.4,4.7,24,2),(k3+.7,.7,1.5,3.8,20,-3)])
    return [(0,go(P,'day',40,front)),(q*1.25,go(D,'day',60,side)),(q*2.1,go(S,'day',70,side)),(q*2.95,go(P,'dusk',85,side)),(a(2)-.08,desk1,('down',.28)),(a(2,'world')-.25,f_wall,('white',.35)),(a(3)-.05,desk2,('left',.24)),(a(4)-.05,camp,('fade',.35)),(a(5)-.05,end,('black',.5))]
def NOTES(T): return [fnt(T.at(4,'gave',.6),T.at(5)-.1,None,280,'oswald-600.ttf',130,lambda t:['$'+format(int(500000*eo(T.at(4,'gave',.6),T.at(4,'dollars'),t)),',')])]
