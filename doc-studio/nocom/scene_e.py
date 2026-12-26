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
    if k=='_lava': return S.mat('lava',S.firstframe('lava_still'),emit=9.,fog=K.HAZE)
    if k=='glowstone': return S.mat('glow',S.B('glowstone'),emit=5.,fog=K.HAZE)
    if k=='magma': return S.mat('magma',S.firstframe('magma') if (S.MC/'block/magma.png').exists() else S.B('magma'),emit=1.6,fog=K.HAZE)
    return m0(k,f)
def setup():
    K.material=material;start(exposure=.80,vol=.006,volcol=(1,.42,.26),top=(.16,.06,.05),bottom=(.26,.07,.045),strength=2.2,look='AgX - Punchy')
    L=build(nether,(46,(.20,.040,.022),.90))
    for x,y,z,e in L:
        if y<70: S.light('POINT',(x,y,z),130*e,(1,.56,.25),.12)
    for y in range(-20,80,14): S.light('AREA',(0,y,6.6),420,(1,.50,.36),6,to=(0,y,0))
    air((40,100,22),(0,38,4));return dict(p=Actor('Steve',(0,0,0),PI),key=S.light('AREA',(2.6,0,3.2),230,(1,.76,.58),1.0,to=(0,0,1)),rim=S.light('AREA',(-2.4,3.,2.6),300,(1,.40,.18),.8,to=(0,0,1)))
def run(a,t,y,x=0.,sp=1.):
    """a sprint: the whole body works, not only the legs"""
    w=t*TAU*1.55*sp;s,c=math.sin(w),math.cos(w);h=abs(math.cos(w))
    a.pose(pos=(x,y,-.0+.085*h),yaw=PI+.06*s,lift=0,lean=.26+.03*h,bend=.10+.05*h,sway=.04*s,twist=.12*s,head=(-.20-.05*h,-.03*s,-.12*s),
     rl=(1.00*s,0,0,-.25-.95*max(0,-c)),ll=(-1.00*s,0,0,-.25-.95*max(0,c)),ra=(-1.05*s-.05,.10,0,1.15+.3*s),la=(1.05*s-.05,-.10,0,1.15-.3*s),look=(.25*math.sin(t*1.3),0),lid=max(blink(t,4),.12),brow=-.1,brow_tilt=-.12,mouth=.10+.10*h,wide=.3)
SPEED=7.6
def act(c,t): y=-6+SPEED*t;run(c['p'],t,y);c['y']=y;c['key'].location=(2.6,y+2.2,3.2);c['rim'].location=(-2.6,y-2.4,2.8)
def shot(c,t):
    y=c['y'];d=hand(t,.03)+Vector((0,0,.02*math.sin(t*TAU*3.1)))
    if t<2.6: q=smooth(seg(t,0,2.6));cam(Vector((2.7-.7*q,y+4.6-1.0*q,.55+.35*q))+d,(-.1,y-.2,1.25),26,(0,y,1.5),2.0,roll=.03)
    elif t<5.0: q=seg(t,2.6,5.);cam(Vector((-2.35,y-.2+1.3*q,1.75))+d,(.6,y+.45,1.5),34,(0,y,1.6),1.8)
    else: q=smooth(seg(t,5.,9.));cam(Vector((.5,y-4.4-2*q,2.0+2.2*q))+d,(0,y+9,1.5),26,(0,y,1.2),3.2)
if __name__=='__main__':
    c=setup()
    for a in sys.argv[2:]: t=float(a);act(c,t);shot(c,t);t0=time.time();draw(f'{sys.argv[1]}{a}.png',640,360,6);print(a,round(time.time()-t0,1),flush=True)
