from desk import *
STYLE=dict(cf='archivo-black-400.ttf',cz=58,len=20)
MUSIC=('SB_the-long-dark',24,1.2)
def story(e,T):
    a=T.at;Y=PR.TYPE;V=variants(e,6);e.skin('Ph1LzA');P_='Ph1LzA'
    zk='zombie/zombie';e.etex(zk);e.etex('spider/spider');l=e.ent[zk]
    M=meadow(9,flat=17)
    house(M,38,21,30,13,9,6,wall='stone_bricks',beam='log',roof='spruce_planks');M.fill((32,21,32),(35,33,35),'stone_bricks');[M.set(x,34,z,'stone_bricks') for x,z in((32,32),(35,32),(32,35),(35,35))];M.fill((55,21,31),(58,30,34),'stone_bricks');[M.set(x,31,z,'stone_bricks') for x,z in((55,31),(58,31),(55,34),(58,34))];M.fill((43,20,40),(46,20,62),'gravel');[M.torch(x,21,z,13) for x,z in((42,44),(47,44),(42,50),(47,50))]
    def world(t,d,G): return dict(w=M,look='dusk',cam=(lerp((46.2,23.0,56.0),(48.6,26.5,68),ss(0,1,t/d)),lerp((44.8,23.4,46),(45.2,27.5,36),ss(0,1,t/d)),54),ents=[idle(e,P_,(44.9,21,50.6),G,yaw=8,head=(-2,12))],shad=55)
    ht=Image.open(MC/'gui/icons.png').convert('RGBA').crop((52,0,61,9)).resize((288,288),0)
    D=Desk(e,'black_walnut_veneer_01',.68);k=a(2,'Philza')-a(2);w=a(2,'about')-a(2);D.put('hc',doc(1100,560,[(550,190,'HARDCORE',PR.SANS,170,PR.RED,'mm'),(550,380,'1 life',Y,110,PR.INK,'mm')],2),0,-1.75,3.4,-2).put('ph',ph(P_,'Philza'),-.85,.35,1.75,-5,k,'drop')
    for i in range(12): n=V[(i*5)%6];f=PR.paper(170,170,(246,243,235),1);s=Image.fromarray(e.ei[e.ent[n]]).crop((8,8,16,16)).convert('RGB').resize((134,134),0);f.paste(s,(18,18));D.put(f'h{i}',f,.35+(i%4)*.42,-.25+(i//4)*.45,.38,((i*31)%11)-5,w+i*.09,'drop')
    intro=D.shot([(0,0,-1.0,4.1,20,4),(k-.2,0,-.9,4.3,20,2),(k+.7,0,-.3,5.0,20,-2)])
    C=World(24,22,60);C.fill((0,0,0),(23,21,59),'stone');r=np.random.default_rng(2)
    for _ in range(60): C.set(int(r.integers(6,18)),int(r.integers(3,12)),int(r.integers(4,56)),['coal_ore','iron_ore','gravel','andesite'][int(r.integers(4))])
    C.fill((9,4,8),(14,8,58),None)
    for z in range(8,58): 
        if r.random()<.5: C.set(9,4,z,'cobblestone')
        if r.random()<.35: C.set(14,8,z,'stone')
    [C.torch(x,4,z,12) for x,z in((10,44),(13,34),(10,24),(13,15))]
    LT=dict(over=dict(sky=(.36,.37,.44),amb=.25))
    def zomb(p,G,burn,yaw=0,ar=-85):
        P=human(e,zk,arms=(ar+8*math.sin(G*9),ar-8*math.sin(G*9)),legs=(-40*math.sin(G*14),40*math.sin(G*14)),layer2=False) if 0 else human(e,zk,arms=(ar,ar),legs=(-40*math.sin(G*14),40*math.sin(G*14)));o=[place(P,p,yaw,.55)];g=.55/16*1.0
        q=lambda lo,hi:np.array([[p[0]+lo[0]*g,p[1]+lo[1]*g,p[2]+lo[2]*g],[p[0]+hi[0]*g,p[1]+hi[1]*g,p[2]+hi[2]*g]]);B=[]
        for lo,hi in(((-4.8,11.6,-2.8),(4.8,24.4,2.8)),((-4.9,29.6,-4.9),(4.9,33.2,4.9)),((-4.9,25,-4.9),(-3.9,30,4.9)),((3.9,25,-4.9),(4.9,30,4.9)),((-4.5,0,-2.7),(-.1,5.5,2.7)),((.1,0,-2.7),(4.5,5.5,2.7))): x=q(lo,hi);B.append(bx(e,x[0],x[1],'gold_block',uv=(2,2,12,12),lt=(1.,1.,0.),glow=.15))
        o.append(('b',np.concatenate(B)))
        if burn: o+=fire(p,G,.75)
        return o
    fs=np.array(Image.open(MC/'block/fire_0.png').convert('RGBA'));NF=fs.shape[0]//16;[e.pic(f'fi{i}',np.kron(fs[i*16:i*16+16],np.ones((8,8,1),np.uint8))) for i in range(0,NF,2)]
    FP=[]
    def fire(p,G,s): FP.append((p,s,G));return []
    def firep():
        o=[]
        for p,s,G in FP:
            i=(int(G*16)%NF)//2*2
            for dx in(-.18,.18): x,y,z=p;o.append((f'fi{i}',[[x-s*.62,y,z+dx],[x+s*.62,y,z+dx],[x+s*.62,y+s*1.5,z+dx],[x-s*.62,y+s*1.5,z+dx]],1.7,.80))
        FP.clear();return o
    kf=a(3,'fire')-a(3)-.25;kr=a(3,'runs')-a(3)-.35;kb=a(3,'burns')-a(3)
    def tunnel(t,d,G):
        if t<kr: return dict(w=C,look='cave',cam=((13.2,6.1,37.6),(11.6,5.4,32),52),ents=[idle(e,P_,(11.4,4,33.0),G,yaw=170,arms=(-60-38*math.sin(t*10),0))]+bits(e,(t*1.6)%1.0,(11.2,5.6,31.6),['stone','cobblestone'],14,int(t*1.6),3.,.10),lights=[((12.6,6.2,35.5),9.,(1.6,1.1,.6))],shad=20,**LT)
        z=min(31.8,20+max(0,t-kr)*5.2);u=t-kf;b=u>0;kn=.8*math.sin(min(1,max(0,u)/.45)*math.pi*.5);E=zomb((10.9,4+(.5*math.sin(min(1,u/.45)*math.pi) if b else 0),z-kn*2.0*(1-ss(.6,1.3,u)) if b else z),G,b,0);sw=-110*math.exp(-((u)/.16)**2);E.append(idle(e,P_,(12.5,4,34.2),G,yaw=205,arms=(-55+sw,0),head=(6,0)));E.append(item(e,'diamond_sword',(12.55,5.15+.25*math.exp(-(u/.16)**2),33.35),.95,R=rot(0,90,-30) if 0 else rot(20,95)))
        if t>kb: fire((12.5,4,33.75),G,.95)
        fl=1.2+.3*math.sin(G*23);return dict(w=C,look='cave',cam=((12.3+.05*math.sin(G*31)*(b),6.3,38.4),(11.6,5.0,31.5),54),ents=E,pics=firep(),lights=[((12.8,6.4,36.2),8.,(1.4,1.0,.6))]+([((10.9,5.2,31.6),10.,(3.0*fl,1.5*fl,.4))] if b else []),shad=20,**LT)
    D4=Desk(e,'black_walnut_veneer_01',.68);n=a(4,'never')-a(4);g=a(4,'So')-a(4);D4.put('to',PR.cut('item/totem_of_undying',420,-6,tape=False),-.95,-.4,2.0,0,.1,'drop',sh=0).put('ap',PR.cut('item/golden_apple',420,8,tape=False),1.0,-.3,2.0,0,g-.1,'drop',sh=0).put('x',linep(420,420,[(30,30),(390,390)],2,t=26),-.95,-.4,1.8,0,n,'draw',sh=0).put('x2',linep(420,420,[(390,30),(30,390)],5,t=26),-.95,-.4,1.8,0,n+.22,'draw',sh=0)
    item_=D4.shot([(0,-.7,-.4,3.6,18,4),(n-.2,-.7,-.4,3.5,18,3),(g-.3,-.6,-.4,3.7,18,2),(g+.5,.45,-.3,4.2,18,-2)]);sp0=a(4,'And')-.1
    def spid(t,d,G):
        k=T.at(4,'kills')-sp0-.05;u=clamp(t/k);p=(11.3,4+1.5*math.sin(u*math.pi*.85),lerp(24,33.2,u));f=ss(k+.2,k+.65,t);h=place(human(e,P_,arms=(-88,-5)),(12.4,4,34.6),182,1.) if f<=0 else None;E=[place(spider(e,G),p,0,1.)]
        E.append(idle(e,P_,(12.4,4,34.6),G,yaw=182,arms=(-88+80*f,-5)));E+= [item(e,'golden_apple',(12.35,5.35-.9*f,33.85),.5)] if f<1 else [];red=ss(k,k+.12,t);dk=ss(k+.35,k+1.1,t)
        def fx(im): im=im*(1-dk)+0*dk;return im*np.array([1,1-.55*red,1-.55*red],np.float32)+np.array([46*red*(1-dk),0,0],np.float32)
        return dict(w=C,look='cave',cam=((13.0,6.5,38.0),(11.7,5.3,31.5),54,14*dk),ents=E,lights=[((12.8,6.4,36.2),9.,(1.6,1.1,.6)),((11.6,6,29),7.,(1.2,.8,.45))],shad=20,fx=fx,**LT)
    S=studio(e,90);r=np.random.default_rng(6);H_=[(45+(i%25-12)*1.25+r.uniform(-.25,.25),4,78-(i//25)*1.5+r.uniform(-.2,.2)) for i in range(900)];O=np.argsort([abs(x-45)*.8+(78-z)+r.uniform(0,2) for x,_,z in H_]);jy=r.uniform(-14,14,900);H_=[H_[i] for i in O];w5=a(5,'watched',0,1)-a(5)
    def crowd(t,d,G):
        n=int(6+6*ss(0,.4,t)+888*ss(w5-.2,w5+1.9,t)**2.2);u=ss(w5-.3,w5+2.0,t);q=.05*np.sin(np.arange(n)*1.7+t*3);return dict(w=S,look='studio',cam=(lerp((45,7.0,85),(45,20,90),u),lerp((45,5.4,76),(45,3,64),u),50),ents=[heads(e,V,[(x,4.55+q[i],z) for i,(x,_,z) in enumerate(H_[:n])],sz=.52,jig=lambda i:jy[i])],over=dict(sunc=(2.2,2.,1.8),sky=(.5,.5,.58)),shad=60)
    D5=Desk(e,'black_walnut_veneer_01',.68);D5.put('n',doc(1100,1250,[(550,170,'one week later',Y,64,(110,100,92),'mm'),(550,420,'BBC News',PR.SANS,190,PR.INK,'mm'),(550,600,'“Minecraft: Hardcore',Y,60,PR.INK,'mm')][:2]+[('pic','item/golden_apple',550,850,420,-6)],3),0,-.2,3.5,-3,.05,'slide:up').put('ph2',ph(P_,'Philza'),1.0,1.55,1.5,7,.45,'drop')
    news=D5.shot([(0,0,.0,4.7,20,4),(3,0,.0,4.3,18,0)])
    return [(0,world),(a(2)-.05,intro,('down',.25)),(a(3)-.05,tunnel,('break',.5)),(a(4)-.05,item_,('right',.24)),(sp0,spid,('fade',.2)),(a(5)-.05,crowd,('black',.4)),(a(5,'A')-.05,news,('left',.24))]
def NOTES(T): return []
