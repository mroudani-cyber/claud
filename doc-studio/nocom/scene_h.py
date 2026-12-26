"""what is left of a base.  0Neb looks at four accounts that never sleep"""
from stage import *
from stage import _h,_dir
from cues import *
import base as BB
F0=BB.F0;SEC='h'
HOLES=[(-6,9,F0+9,5.2),(8,7,F0+4,4.6),(3,14,F0+14,6.),(-12,16,F0+7,4.),(11,16,F0+11,4.4),(-7,-4,F0-1,3.4),(9,-8,F0-1,3.8),(-13,-6,F0-1,3.2),(21,2,F0+2,5.),(6,4,F0,2.6),(-19,4,F0+2,2.6)]
def ruin(W):
    BB.build(True);G=W.G
    def dmg(x,y,z): return max((r+1.3*fbm(x*.5,y*.5+z*.4,int(a*7+r*10))-1.0-math.dist((x,y,z),(a,b,c)) for a,b,c,r in HOLES))
    for (x,y,z),k in list(G.items()):
        d=dmg(x+.5,y+.5,z+.5)
        if d>0 and (z>=F0-3): W.rm(x,y,z)
        elif d>-1.3 and k not in('grass','_water','dirt','sand'): G[x,y,z]='coal_block' if _h(x,y,z,3)<.30 else 'netherrack' if _h(x,y,z,4)<.10 else 'cobblestone' if _h(x,y,z,5)<.25 and k.startswith(('stone','polished','andesite')) else k
        elif d>-2.4 and k=='grass': G[x,y,z]='coarse_dirt' if _h(x,y,z)<.7 else 'dirt'
        elif k=='barrel' and _h(x,y,z,9)<.72: W.rm(x,y,z)                      # the stores are empty
    for x in range(-22,28):                                                   # the craters have walls and a floor of earth and stone
        for y in range(-16,22):
            g=BB.TOP.get((x,y),0)
            for z in range(F0-5,min(g,F0-1)+1):
                if (x,y,z) not in G and dmg(x+.5,y+.5,z+.5)<=0: W.put(x,y,z,'dirt' if z>F0-3 else pick('rock',x,y,z,.3))
            if g>=F0-4: W.put(x,y,F0-5,pick('rock',x,y,0,.3))
    for x,y in BOT+[(NX,NY)]:                                                 # flat ground where somebody stands
        for a in(-1,0,1):
            for b in(-1,0,1):
                X,Y=math.floor(x)+a,math.floor(y)+b;W.put(X,Y,F0-1,pick('road',X,Y,0))
                for z in(0,1,2): W.rm(X,Y,F0+z)
    W.P[:]=[p for p in W.P if dmg((p[0]+p[3])/2,(p[1]+p[4])/2,(p[2]+p[5])/2)<-.25]
    W.L[:]=[l for i,l in enumerate(W.L) if dmg(*l[:3])<-1.5 and _h(i,5)<.34]
    K.PL[:]=[p for p in K.PL if dmg(p[0]+.5,p[1]+.5,p[2]+.5)<-1.6];K.VN[:]=[p for p in K.VN if dmg(*p[:3])<-1]
    for a,b,c,r in HOLES:                                                     # what fell down lies around
        for i in range(int(r*9)):
            q=_h(i,int(a),1)*TAU;R=r*(.4+.9*_h(i,int(b),2));x,y=int(a+R*math.cos(q)),int(b+R*math.sin(q))
            for z in range(F0+3,F0-8,-1):
                if (x,y,z-1) in G and (x,y,z) not in G:
                    if _h(i,3)<.5: W.put(x,y,z,('cobblestone','mossy_cobblestone','coal_block','spruce_planks','stone_bricks')[int(_h(i,7)*4.99)])
                    else: W.box(x,y,z,(.1,.15,0,.7+.3*_h(i,8),.6,.35+.3*_h(i,9)),('dark_oak_planks','spruce_planks','cobblestone')[int(_h(i,6)*2.99)])
                    break
NX,NY=.2,-3.0
BOT=[(-3.6,1.6),(-1.2,2.0),(1.2,1.7),(3.0,.6)]
def setup():
    start(exposure=.45,top=(.16,.20,.27),bottom=(.52,.50,.47),mid=(.45,(.36,.38,.42)),strength=1.1,look='AgX - Punchy');K.material=BB.material
    L=build(ruin,(150,(.42,.43,.45),.75));lamps(L,90,near=(0,0,F0+1));c={};c['sun']=S.light('SUN',(0,0,0),2.2,(1,.86,.72),.03,to=(.5,.7,-.5))
    c['n']=Actor('nc_0Neb',(0,0,0),0);c['b']=[Actor('Steve',(0,0,0),0) for _ in BOT];c['z']=[next(z+1 for z in range(F0+1,F0-9,-1) if (math.floor(x),math.floor(y),z) in K.W.G) for x,y in BOT]
    c['key']=S.light('AREA',(-3,-5,F0+3),300,(1,.82,.64),2,to=(0,-1,F0+1));c['red']=S.light('POINT',(1.2,1.2,F0+2.),0,(1,.12,.05),.05);c['lamp']=S.box('lp',(.16,.05,.16),(0,0,-99),S.mat('lp',col=(1,.1,.05),emit=16,emitcol=(1,.10,.04)));return c
MORSE='.--. .- .-. .- -. --- .. -..'                                           # what the narration says 0Neb was told
def morse(t):
    k=0.
    for ch in MORSE:
        n={'.':1,'-':3,' ':2}[ch]*.085
        if k<=t<k+n: return ch!=' '
        k+=n+.085
    return False
def act(c,t):
    H4,H5,H6=S_('h4'),S_('h5'),S_('h6');r0,r1=at('h4','accounts',0,-.2),E_('h4',-.9);q=seg(t,r0,r1);a=q*4*TAU if r0<t<r1 else 0.;h=math.cos(a);D=smooth(seg(h,-.3,.35))
    c['sun'].rotation_euler=Vector((math.sin(a+.5),math.cos(a+.5)*.8,-.55)).to_track_quat('-Z','Y').to_euler();c['sun'].data.energy=.15+2.4*D;c['sun'].data.color=(lerp(.45,1,D),lerp(.6,.86,D),lerp(1,.72,D));S.sc.world.node_tree.nodes['Background'].inputs[1].default_value=.12+1.0*D
    M=t>at('h5','programmed',0,-.1);on=M and morse((t-at('h5','programmed'))%4.6)
    for i,(b,(x,y),z) in enumerate(zip(c['b'],BOT,c['z'])):                   # they stand. only one of them ever moves
        b.pose(pos=(x,y,z),yaw=PI*0+0.,bend=0,head=(0,0,(.0 if i!=2 or not M else 0)),ra=(0,.02,0,.05) if not(i==2 and M) else (1.35,.05,-.12,.25),la=(0,-.02,0,.05),rl=(0,0,0,0),ll=(0,0,0,0),lid=0,wide=0,mouth=0)
    x,y=BOT[2];z=c['z'][2];c['lamp'].location=(x-.30,y-.72,z+1.42) if M else (0,0,-99);c['lamp'].hide_render=not on;c['red'].location=(x-.3,y-.95,z+1.45);c['red'].data.energy=60 if on else 0
    nz=next(z+1 for z in range(F0+1,F0-9,-1) if (math.floor(NX),math.floor(NY),z) in K.W.G);g=lambda *k,**e:track(t,*k,**e);A=at('h4','why',0,-.3) if any('why' in w[0].lower() for w in __import__('cues')._J['h4']['w']) else E_('h4',-.4)
    f=seg(t,H6-.3,H6+.3);m=.7*abs(math.sin(t*9)) if A<t<A+.8 else 0.
    c['n'].pose(pos=(NX,NY,nz),yaw=PI+lerp(0,PI,smooth(f))+wob(t,1,.15,.02),bend=.05+wob(t,2,.23,.012),head=(.02+.06*g((H4,0),(H4+1,1)),wob(t,3,.2,.02),g((H4,.0),(H4+1.4,.42),(H4+2.6,-.42),(H4+3.6,.1),(A,0.))*(1-f)),
      ra=(g((A-.3,.05),(A,.95),(A+.9,.75),(A+1.4,.08),ease=back),.12,-.2,g((A-.3,.2),(A,1.1),(A+1.4,.25))),la=(g((A-.2,.05),(A+.1,.8),(A+1.4,.08),ease=back),-.12,.2,g((A-.2,.2),(A+.1,1.),(A+1.4,.25))),rl=(.04,-.03,0,.05),ll=(-.05,.03,0,.05),lid=max(blink(t,3),.0),brow=g((H4,0.),(H4+2,.6),(H5,.3)),brow_tilt=g((H5,0.),(H5+1.5,.12),(H6,-.10)),mouth=m,look=(.35*math.sin(t*.9),0))
    c['key'].data.energy=300*lerp(.35,1,D)
def shot(c,t):
    d=hand(t,.02);V=lambda a,b,q:tuple(lerp(x,y,q) for x,y in zip(a,b));H4,H5,H6=S_('h4',-.2),S_('h5',-.2),S_('h6',-.3)
    if t<H4: q=smooth(seg(t,12.5,H4+1));cam(Vector(V((13,-27,F0+12),(4,-20,F0+6),q))+d,(0,5,F0+5),28)
    elif t<at('h4','accounts',0,-.25): q=smooth(seg(t,H4,H4+4));cam(Vector(V((2.0,-6.6,F0+1.9),(1.5,-5.9,F0+1.85),q))+d,(-.4,1.6,F0+1.35),30,(.0,1.2,F0+1.3),2.2)
    elif t<H5: q=seg(t,at('h4','accounts',0,-.25),H5);cam(Vector((-7.2+.8*q,-2.2,F0+.9))+d*.3,(.4,1.8,F0+1.25),30,(-1.2,1.9,F0+1.4),3.)
    elif t<at('h5','programmed',0,-.2): q=seg(t,H5,H5+4);cam(Vector((NX+.5,NY+2.2-.2*q,F0+1.45))+d,(NX,NY,F0+1.32),44,(NX,NY,F0+1.5),1.8)
    elif t<H6: q=smooth(seg(t,H5+3.5,H6));cam(Vector(V((2.5,-1.2,F0+1.55),(1.9,-.5,F0+1.5),q))+d,(1.1,1.7,F0+1.35),40,(1.0,1.0,F0+1.4),2.)
    else: q=out(seg(t,H6,END['h']));cam(Vector((NX+.3,NY-2.9-.5*q,F0+1.35))+d,(NX-.1,NY,F0+1.38),40,(NX,NY-.3,F0+1.5),2.0)
if __name__=='__main__': main(setup,act,shot,END['h'])
