from desk import *
STYLE=dict(cf='oswald-600.ttf',cz=72,len=22)
MUSIC=('SB_vanguard',26,1.1)
def farmw(e):
    M=meadow(11,n=96,flat=20,trees=60);r=np.random.default_rng(1)
    for x in range(30,67):
        for z in range(22,66):
            if x in(36,42,48,54,60): M.set(x,20,z,'water') if x!=48 else M.set(x,20,z,'dirt_path' if 'dirt_path' in globals() else 'gravel')
            else:
                M.set(x,20,z,'farmland_moist');s=3 if r.random()<.8 else 2
                for k in(.25,.75): M.box((x,20.94,z+k-.01),(x+1,21.94,z+k+.01),f'potatoes_stage{s}') if (x+z)%2==0 or z>50 else None
    return M
def story(e,T):
    a=T.at;Y=PR.TYPE;TE,SQ='Technoblade','im_a_squid_kid';[e.skin(k) for k in(TE,SQ)];F=farmw(e);V=variants(e,6)
    def farm(sk,x,z,d_=1):
        def f(t,d,G):
            zz=z-t*1.9;E=[walkp(e,sk,(x,21,zz),G,180,arms=(-62-26*math.sin(G*14),6)),item(e,'diamond_hoe',(x+.42,22.0,zz-.75),.9,R=rot(30+14*math.sin(G*14),90))];r=np.random.default_rng(int(G*7))
            for i in range(10): q=(G*1.7+i*.37)%1.1;E.append(item(e,'potato',(x+math.sin(i*2.4)*1.1*q,21.5+2.4*q-2.6*q*q,zz-.4+math.cos(i*2.4)*.9*q+.9*q),.34,yaw=G*200+i*40))
            return dict(w=F,look='day',cam=((x+d_*2.7,23.6,zz+5.4),(x-d_*.1,21.9,zz-1.2),48),ents=E,shad=40,over=dict(sun=(.5,.6,.45)))
        return f
    D=Desk(e,'dark_wooden_planks',.62);k=a(2,'he')-a(2);s=a(2,'But')-a(2);D.put('pp',doc(1200,520,[(600,150,'Hypixel SkyBlock',PR.SANS,110,PR.INK,'mm'),(600,330,'most potatoes farmed',Y,70,(90,84,78),'mm')],2),0,-1.75,3.5,-2,k+.1,'drop').put('t',ph(TE,'Technoblade'),-.95,.38,1.75,-4,.25,'drop').put('s',ph(SQ,'im_a_squid_kid'),1.0,.33,1.75,4,s,'drop').put('n1',wrd('#1',z=150,c=PR.RED),1.0,1.72,.9,4,a(2,'already')-a(2),'drop',sh=0).put('p',PR.cut('item/potato',260,-12,tape=False),1.45,-1.0,1.0,0,k+.5,'drop',sh=0)
    two=D.shot([(0,-.75,.35,3.5,20,5),(k,-.7,.35,3.6,20,4),(k+.7,-.15,.1,4.75,20,2),(s-.2,-.1,.1,4.6,20,1),(s+.6,.05,.25,4.9,20,-3)])
    def race(t,d,G):
        E=[]
        for sk,x,v in((TE,46.9,2.0),(SQ,50.1,2.0)):
            zz=60-t*v-(.5*math.sin(t*1.3) if sk==TE else 0);E+=[walkp(e,sk,(x,21,zz),G+(x>48)*.3,180,arms=(-62-26*math.sin(G*14+x),6)),item(e,'diamond_hoe',(x+.42,22.0,zz-.75),.9,R=rot(30+14*math.sin(G*14+x),90))]
            for i in range(8): q=(G*1.7+i*.37)%1.1;E.append(item(e,'potato',(x+math.sin(i*2.4)*1.1*q,21.5+2.4*q-2.6*q*q,zz+.6*q),.34,yaw=G*200+i*40))
        zz=60-t*2.0;return dict(w=F,look='dusk' if t>d*.55 else 'day',cam=((48.3,26.4-.5*t/d,zz+9.0),(48.5,21.4,zz-1.5),50),ents=E,shad=45)
    S=studio(e,60);r=np.random.default_rng(4);PO=[]
    def heap(cx,n,R,H0):
        o=[]
        for i in range(n): f=i/n;y=H0*f;rad=R*(1-f)**.8+.25;an=i*2.39996;q=rad*(1-.12*r.random());o.append((cx+q*math.cos(an),4.15+y,30+q*math.sin(an),r.uniform(0,360),r.uniform(-50,50)))
        return o
    HA=heap(27.6,330,1.9,4.12);HB=heap(32.4,400,1.9,5.0);pv=lambda h:[item(e,'potato',(0,0,0),.62,yaw=y,R=rot(p,y))[1] for _,_,_,y,p in h[:12]];PV=pv(HA);kc=.3;kt=a(4,'Techno')-a(4,'Squid')+.3
    def pack(h,n):
        o=[]
        for i,(x,y,z,_,_) in enumerate(h[:n]): v=PV[i%12].copy();v[:,:3]+=np.array([x,y,z]);o.append(v)
        return ('b',np.concatenate(o)) if o else None
    CA={}
    def bars(t,d,G):
        na=int(len(HA)*ss(kc,kc+1.7,t));nb=int(len(HB)*ss(kt-.1,kt+1.2,t));E=[q for q in(pack(HA,na),pack(HB,nb)) if q];E+=[idle(e,SQ,(27.6,4,33.3),G,yaw=8),idle(e,TE,(32.4,4,33.3),G,yaw=-8,arms=(-150*ss(kt+1.1,kt+1.5,t),0))];return dict(w=S,look='studio',cam=(lerp((30,8.4,50.5),(30,7.6,48.6),t/d),(30,6.2,30),50),ents=E,over=dict(sunc=(2.6,2.3,1.9),sky=(.55,.55,.62)),shad=26)
    K=studio(e,40);K.fill((17,4,16),(22,4,21),'gold_block');K.fill((18,5,17),(21,5,20),'gold_block')
    def crown(h,y0): o=[bx(e,(19.45+dx*1.,0,0),(0,0,0),'gold_block') for dx in []];g=.30;c=np.array([20.,y0,18.9]);B=[((-g,0,-g),(g,.14,-g+.07)),((-g,0,g-.07),(g,.14,g)),((-g,0,-g),(-g+.07,.14,g)),((g-.07,0,-g),(g,.14,g))]+[((sx*(g-.05)-.05,.14,sz*(g-.05)-.05),(sx*(g-.05)+.05,.30,sz*(g-.05)+.05)) for sx in(-1,0,1) for sz in(-1,0,1) if sx or sz];return ('b',np.concatenate([bx(e,c+np.array(l),c+np.array(q),'gold_block',uv=(3,3,9,9),lt=(1.,1.,0.),glow=.12) for l,q in B]))
    def king(t,d,G): k=T.at(5,'crown')-T.at(5);y=lerp(11.5,7.93,eo(0,k+.1,t,3));return dict(w=K,look='studio',cam=(lerp((21.5,7.6,26.4),(20.7,7.4,25.0),t/d),(20,7.0,18.8),46),ents=[place(human(e,TE,arms=(4,-4)),(20,6,18.9),4,1.),crown(0,y)],over=dict(sunc=(2.6,2.2,1.6),sky=(.5,.5,.58)),shad=20)
    M=meadow(4,flat=17);M.fill((38,20,34),(52,20,46),'stone_bricks');M.fill((43,21,36),(47,21,39),'stone_bricks');M.fill((44,22,37),(46,22,38),'polished_andesite' if (MC/'block/polished_andesite.png').exists() else 'stone_bricks');r2=np.random.default_rng(7)
    for x in range(39,52):
        for z in range(40,47):
            if (x<43 or x>47) and r2.random()<.85: M.set(x,20,z,'grass');M.set(x,21,z,['poppy','dandelion','oxeye_daisy'][int(r2.integers(3))] if r2.random()<.6 else 'poppy')
    for x,z in((42,40),(48,40),(41,36),(49,36)): M.torch(x,21,z,13)
    def mem(t,d,G): k=T.at(5,'He')-T.at(5);return dict(w=M,look='dusk',cam=(lerp((45.5,23.6,52.5),(45.5,24.4,55.4),ss(0,1,t/d)),(45.5,24.2,38),48),ents=[place(human(e,TE,arms=(4,-4)),(45.5,23,38),0,1.15)]+[idle(e,V[i],(x,21,z),G,yaw=180,head=(-6,0),ph=i) for i,(x,z) in enumerate(((43.4,48.5),(47.7,48.2),(45.0,49.6)))],shad=45)
    return [(0,farm(TE,45.2,60)),(a(2)-.05,two,('right',.24)),(a(3)-.05,race,('fade',.35)),(a(4,'Squid')-.3,bars,('blocks',.45)),(a(5)-.05,king,('up',.26)),(a(5,'Techno')-.08,mem,('fade',.5))]
def NOTES(T):
    c,k=T.at(4,'Squid'),T.at(4,'Techno');F_='oswald-700.ttf';return [fnt(T.at(1,'five')-.05,T.at(2)-.1,None,270,F_,170,lambda t:[format(int(500e6*eo(T.at(1,'five'),T.at(1,'five')+1.4,t)),',')]),fnt(c,T.at(5)-.1,95,330,F_,84,lambda t:['%d million'%int(412*eo(c,c+1.7,t))]),fnt(k,T.at(5)-.1,600,330,F_,84,lambda t:['%d million'%int(500*eo(k,k+1.3,t))])]
