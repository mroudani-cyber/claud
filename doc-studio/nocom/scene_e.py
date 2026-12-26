"""the nether highway: a traveller, the clicks, and the thousand guesses (a real particle filter, run here)"""
from stage import *
from stage import _h,_dir
Y0,Y1=-24,120
def rockw(x,y,s): return 7.5+5.5*fbm(y*.055,s*3.,40+s)+2.5*fbm(y*.2,x*.1,43+s)
def nether(W):
    MIX.setdefault('nrock',[(('netherrack',8),('nether_quartz_ore',0),('basalt_side',1))]);MIX.setdefault('hw',[(('obsidian',9),('crying_obsidian',1))])
    for y in range(Y0,Y1):
        L,R=-rockw(0,y,1),rockw(0,y,2);T=9+5*fbm(y*.06,1,45);dmg=fbm(y*.13,2,46)
        for x in range(-22,23):
            if L-3<x<R+3:
                wall=x<L or x>R;top=T+3*fbm(x*.13,y*.13,47)-(abs(x)/11)**2*4
                f=-3+int(2.2*fbm(x*.16,y*.16,48)+(abs(x)/9)**2*2.2) if abs(x)>3 else -1
                if wall or f>=top-1:
                    for z in range(-6,int(top)+4):
                        if any(W.G.get((x+a,y,z)) is None for a in(-1,1)) or x<L and x>=L-3 or x>R and x<=R+3: W.put(x,y,z,'basalt_side' if fbm(x*.2+z*.1,y*.1,49)>.66 else 'netherrack')
                    continue
                for z in range(f-2,f+1):
                    if abs(x)>3: W.put(x,y,z,'_lava' if f<=-3 and z==f else ('magma' if z==f and _h(x,y)<.07 else 'soul_sand' if z==f and fbm(x*.1,y*.1,50)>.62 else 'netherrack'))
                for z in range(int(top),int(top)+2): W.put(x,y,z,'netherrack' if _h(x,y,z)>.05 else 'glowstone')
                if _h(x,y,51)<.05:                                           # what hangs from the roof
                    for q in range(1,1+int(4*_h(x,y,52))): W.put(x,y,int(top)-q,'glowstone' if _h(x,y,53)<.12 else 'netherrack')
        for x in range(-3,4):                                               # the road, with the holes of ten years
            hole=dmg>.60 and fbm(x*.4,y*.4,54)>.52
            if hole: (W.put(x,y,-2,'netherrack') if _h(x,y)<.8 else W.put(x,y,-2,'_lava'));continue
            W.put(x,y,-1,pick('hw',x,y,0) if abs(x)<3 else 'blackstone');W.put(x,y,-2,'netherrack')
        for s in(-1,1):
            if dmg<.63 or _h(y,s,55)<.35:
                k=y%8;W.put(s*4,y,-1,'polished_blackstone_bricks');W.put(s*4,y,0,'cracked_polished_blackstone_bricks' if _h(y,s)<.3 else 'polished_blackstone_bricks') if _h(y,s,56)<.86 else None
                if k==0:
                    for q in(1,2,3): W.put(s*4,y,q,'polished_blackstone_bricks' if q<3 else 'chiseled_polished_blackstone')
                    W.slab(s*4,y,4,'blackstone');W.box(s*4,y,3,(-.0-.6*(s>0),.4,.55,.0+.0*(s>0)+(1.6 if s<0 else 0),.6,.7),'polished_blackstone');W.lantern(s*4-s,y,2.95,1.6)
                elif (s*4,y,0) in W.G: W.slab(s*4,y,1,'blackstone') if _h(y,s,57)<.7 else W.stair(s*4,y,1,'polished_blackstone_bricks','n' if _h(y,s,58)<.5 else 's')
        if y%24==0 and dmg<.62:                                             # ribs across the road
            for x in range(-5,6):
                z=7-int((abs(x)/5)**2*2.4);W.put(x,y,z,'polished_blackstone_bricks');W.stair(x,y,z-1,'polished_blackstone_bricks','e' if x<0 else 'w',True) if abs(x)>2 else W.slab(x,y,z-1,'blackstone',True)
            for s in(-1,1): [W.put(s*5,y,z,'polished_blackstone_bricks') for z in range(-1,5)]
m0=K.material
def material(k,f):
    if k=='_lava': return S.mat('lava',S.firstframe('lava_still'),emit=2.0,fog=K.HAZE)
    if k=='glowstone': return S.mat('glow',S.B('glowstone'),emit=1.1,fog=K.HAZE)
    if k=='magma': return S.mat('magma',S.firstframe('magma') if (S.MC/'block/magma.png').exists() else S.B('magma'),emit=1.6,fog=K.HAZE)
    return m0(k,f)
def setup():
    K.material=material;start(exposure=.80,vol=.006,volcol=(1,.42,.26),top=(.16,.06,.05),bottom=(.26,.07,.045),strength=2.2,look='AgX - Punchy')
    L=build(nether,(46,(.20,.040,.022),.90))
    for x,y,z,e in L:
        if y<70: S.light('POINT',(x,y,z),130*e,(1,.56,.25),.12)
    for y in range(-20,80,14): S.light('AREA',(0,y,6.6),420,(1,.50,.36),6,to=(0,y,0))
    air((40,100,22),(0,38,4));return dict(p=Actor('Steve',(0,0,0),PI),key=S.light('AREA',(2.6,0,3.2),230,(1,.76,.58),1.0,to=(0,0,1)),rim=S.light('AREA',(-2.4,3.,2.6),300,(1,.40,.18),.8,to=(0,0,1)))
def run(a,t,y,x=0.,f=2.05,yaw=PI):
    """a sprint. f: full strides a second"""
    w=t*TAU*f;s,c=math.sin(w),math.cos(w);th=lambda q:.22+.88*math.sin(q);kn=lambda q:.18+1.25*max(0,math.cos(q+.25))**1.3
    a.pose(pos=(x,y,.05*abs(math.sin(w))),ground=1,yaw=yaw+.05*s,lean=.20,bend=.12,sway=.025*c,twist=.10*s,head=(-.20+.03*math.cos(2*w),0,-.13*s+.12*math.sin(t*.9)),
     rl=(th(w),0,0,kn(w)),ll=(th(w+PI),0,0,kn(w+PI)),ra=(.05-.75*s,.10,-.12,1.45-.25*s),la=(.05+.75*s,-.10,.12,1.45+.25*s),look=(.3*math.sin(t*1.1),0),lid=blink(t,4),brow=-.05,brow_tilt=-.10,mouth=.12+.08*c,wide=.3)
SPEED=5.6;from cues import *;import numpy as np
SEC='e';E4,E5,E6=S_('e4',-.25),S_('e5',-.2),S_('e6',-.25);HALT=at('e6','still',0,.1);CUT=[(-1.,-6.),(S_('e2',-.25),2.),(S_('e3',-.25),-2.),(E4,-4.),(E6,8.)]
def where(t):
    a,y=[c for c in CUT if t>=c[0]][-1];y+=SPEED*(t-a)
    if t>=E6:                                                                # the last steps, then no more
        q=t-HALT;d=.9;y0=8.+SPEED*(HALT-E6);y=8.+SPEED*(t-E6) if q<0 else y0+SPEED*(min(q,d)-min(q,d)**2/(2*d))
    return y
STEP=.45;N=1000;_C={}
def cloud(k):
    """a thousand guesses after k clicks: moved by their own speed, kept or thrown away by the answer, copied, and shaken a little"""
    if k in _C: return _C[k]
    if k<=0:
        r=np.random.default_rng(5);y=where(E4);P=np.stack([r.uniform(-2.9,2.9,N),y+r.uniform(-20,34,N),r.normal(0,1.2,N),r.uniform(-9,9,N)],1);_C[0]=(P,None);return _C[0]
    P=cloud(k-1)[0].copy();r=np.random.default_rng(100+k);P[:,:2]+=P[:,2:]*STEP;t=E4+k*STEP;ty=where(t);tx=0.
    m=np.median(P[:,1]);half=max(1.1,11.*.88**k);c=(m if k%2 else ty)+r.uniform(-.8,.8)*half;yes=abs(ty-c)<half;inside=abs(P[:,1]-c)<half
    w=np.where(inside==yes,1.,.02)*np.exp(-.5*(P[:,0]-tx)**2/max(.35,2.8*.90**k)**2);w/=w.sum();P=P[r.choice(N,N,p=w)];j=max(.03,1.0*.87**k);P[:,:2]+=r.normal(0,j*.55,(N,2));P[:,2]=P[:,2]*.7+r.normal(0,j*.3,N);P[:,3]+=r.normal(0,j*.8,N)
    P[:,1]=np.where(abs(P[:,1]-ty)<14,P[:,1],P[:,1]);P[:,0]=P[:,0].clip(-2.9,2.9);_C[k]=(P,(c,half,bool(yes)));return _C[k]
CU=np.array([(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)],np.float32);CF=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
_s0=setup
def setup():
    c=_s0();k=1/64;f=lambda u0,u1,v0,v1:(u0*k,u1*k,1-v0*k,1-v1*k)                    # the thousand guesses are heads of the player, where the program thinks the player could be
    def side(a,b,t,l,fl): u0,u1,v0,v1=f(a,b,t,l);return [(u0,v1),(u0,v0),(u1,v0),(u1,v1)]
    UV=side(8,0,8,16,0)[::1];UV=[(0*k,1-16*k),(0*k,1-8*k),(8*k,1-8*k),(8*k,1-16*k)] and [(24*k,.75),(24*k,.875),(16*k,.875),(16*k,.75)]+[(0,.75),(8*k,.75),(8*k,.875),(0,.875)]+[(24*k,.75),(32*k,.75),(32*k,.875),(24*k,.875)]+[(16*k,.75),(16*k,.875),(8*k,.875),(8*k,.75)]+[(16*k,.875),(16*k,1),(24*k,1),(24*k,.875)]+[(16*k,1),(8*k,1),(8*k,.875),(16*k,.875)]
    sk=Path(__file__).resolve().parent.parent/'intro/assets/skin/Steve.png';m=S.mat('gs',sk,emit=.35);c['pf']=S.mesh('pf',[(0,0,-50)]*(8*N),[tuple(8*i+q for q in f_) for i in range(N) for f_ in CF],UV*N,[m],[0]*(6*N))
    c['cl']=[S.box('ob',(.5,.5,.5),(0,0,-99),S.mat('obs',S.B('crying_obsidian'),emit=.9)) for _ in range(12)]+asks(12);return c
def frame(o,y,x,q,ask,t=0.):
    """a question, or the block the server sends back, turning like anything that lies on the ground in the game"""
    if q<=.02: o.location=(0,0,-999);return
    q=min(1.,q)
    if ask: o.location=(x,y,2.1);o.scale=(1.5*q,1.5*q,1)
    else: o.location=(x,y,1.25+.12*math.sin(t*3));o.scale=(q*.9,)*3;o.rotation_euler=(0,0,t*1.8)
def act(c,t):
    y=where(t);p=c['p'];st=smooth(seg(t,HALT,HALT+.95))
    if st<1: run(p,t,y)
    if st>0:
        w=wob(t,2);h=lambda a,b:lerp(a,b,st);u=t*TAU*2.05;p.pose(pos=(0,y,0),ground=1,yaw=PI+.25*math.sin(t*.8)*st,lean=h(.15,.0),bend=h(.12,.05),head=(h(-.2,.02),0,.45*math.sin(t*1.0)*st),rl=(h(.5*math.sin(u),.06),.03,0,h(.6,.05)),ll=(h(-.5*math.sin(u),-.07),-.03,0,h(.6,.05)),ra=(h(-.4*math.sin(u),.08+.03*w),.05,-.05,h(1.2,.2)),la=(h(.4*math.sin(u),-.05-.03*w),-.05,.05,h(1.2,.2)),lid=blink(t,4))
    c['y']=y;c['key'].location=(2.6,y+2.2,3.2);c['rim'].location=(-2.6,y-2.4,2.8);used=set();E3=S_('e3',-.25)
    def show(slot,yy,half,q,yes): used.add((slot,yes));frame(c['cl'][slot+(0 if yes else 12)],yy,0. if t<E4 else 1.35,q,not yes,t)
    ck=at('e3','click',0,-.2)
    if ck<t<E4:                                                              # clicks go down the road, one place after the other, over and over
        for i in range(11):
            yy=2+i*10;per=2.2;u=((t-ck)-i*.2)%per if t-ck>i*.2 else 9;q=(1-smooth(seg(u,.15,.95))) if u<1 else 0;show(i,yy,4.6,q*1.3,abs(y-yy)<4.6)
    if E4+.35<t<E6:
        k=int((t-E4)/STEP);P,ob=cloud(k);P1,_=cloud(k+1);u=(t-E4)/STEP-k;q=smooth(clamp(u*1.0));Y=P[:,:2]+P[:,2:]*STEP*u
        g=smooth(seg(t,at('e5','sit',0,-.1),at('e5','point.',0,.35)));Y=Y*(1-g)+np.array([[0,y]])*g;nv=380*(.03**clamp((t-E4-1.)/(E5-E4-1.)))*(1-g)+.0;I_=np.arange(N);vis=np.clip(nv-I_,0,1)*back(seg(t,E4+.35,E4+1.0),1.3);sz=(.20*vis*(1-.8*g))
        z=1.70+.10*np.sin(t*3+I_*1.7)*(1-g)+(I_%7)*.09*(1-smooth(seg(t,E4,E5)));P2=np.stack([Y[:,0],Y[:,1],z],1).astype(np.float32);V=(P2[:,None]+CU[None]*sz[:,None,None]).reshape(-1,3);c['pf'].data.vertices.foreach_set('co',V.astype(np.float32).ravel());c['pf'].data.update();c['pf'].hide_render=False
        if ob: show(0,ob[0],ob[1],(1-smooth(clamp(u*1.15)))*1.2,ob[2])
    else: c['pf'].hide_render=True
    if t>=E6:                                                                # two clicks a second; and one, for somebody who stands
        u=((t-E6)%.5)/.5 if t<HALT+.9 else (t-HALT-.9)/1.8;k=int((t-E6)/.5);yy=where(E6+k*.5) if t<HALT+.9 else where(t);show(0,yy,1.2,(1-smooth(clamp(u)))*1.1,True)
    for i in range(24):
        if (i%12,i<12) not in used: frame(c['cl'][i],0,0,0,0)
def shot(c,t):
    y=c['y'];d=hand(t,.03)+Vector((0,0,.02*math.sin(t*TAU*3.1)*(t<HALT)));E2,E3=S_('e2',-.25),S_('e3',-.25);V=lambda a,b,q:tuple(lerp(x,z,q) for x,z in zip(a,b))
    if t<2.6: q=smooth(seg(t,-.6,2.6));cam(Vector((2.7-.7*q,y+4.6-1.0*q,.55+.35*q))+d,(-.1,y-.2,1.25),26,(0,y,1.5),2.0,roll=.03)
    elif t<5.0: q=seg(t,2.6,5.);cam(Vector((-2.35,y-.2+1.3*q,1.75))+d,(.6,y+.45,1.5),34,(0,y,1.6),1.8)
    elif t<E2: q=smooth(seg(t,5.,8.4));cam(Vector((.5,y-4.4-2*q,2.0+2.2*q))+d,(0,y+9,1.5),26,(0,y,1.2),3.2)
    elif t<E3: q=smooth(seg(t,E2-.5,E3+.5));cam(Vector((-1.9+3.2*q,y-2.6-1.6*q,.40+.9*q))+d,(0,y+3,1.35),28,(0,y,1.1),2.2,roll=-.03)
    elif t<E4: q=smooth(seg(t,E3-.5,E4+.5));cam(Vector((1.6-1.2*q,-9-3*q,4.6+1.8*q))+d*.6,(0,18+16*q,0),27)
    elif t<E5: q=smooth(seg(t,E4-.5,E5+.5));cam(Vector((2.2-1.0*q,y-13+4.5*q,6.2-1.6*q))+d*.5,(0,y+7-5*q,.4),27)
    elif t<E6: q=smooth(seg(t,E5-.3,at('e5','point.',0,.6)));cam(Vector(V((2.0,y-7.5,3.6),(2.6,y+4.3,1.8),q))+d,V((0,y+2,.8),(0,y+.2,1.52),q),30,(0,y,1.3),2.6)
    else: q=smooth(seg(t,E6-.4,HALT+1.));cam(Vector((-2.5+.5*q,y+5.2-1.6*q,.65+.5*q))+d,(.1,y,1.0),30,(0,y,1.2),2.4)
if __name__=='__main__': SEC=sys.argv.pop(2) if sys.argv[1]!='frames' else sys.argv.pop();main(setup,act,shot,END['e'])
