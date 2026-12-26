"""Randar.  one block breaks in a mine and its item lands somewhere inside a square; far above, the game drops its houses inside squares in the same way.  section k, lines k2 and k3"""
from stage import *
from stage import _h
from cues import *
import castle
SEC='k';MX,MZ=400,-40;R=22;NX,NY=6,5;T2=S_('k2',-.3);T4=S_('k4',-.3)
A2=lambda w,n=0,d=0.:at('k2',w,n,d);A3=lambda w,n=0,d=0.:at('k3',w,n,d)
BRK=A2('breaks',0,-.05);LAND=BRK+.62;UP=A2('those',0,-.25);DOWN=S_('k3',-.3);BACK=A3('calculate',0,-.55)
HOME=(4,3);IT=(.71,.36)                                                      # the square of the one that is found; where in its square the item lies
GP=((.16,.20),(.40,.12),(.62,.12),(.20,.52),(.44,.40),(.30,.80),(.86,.14),(.52,.70))
def gh(x,y): return int(3+3.2*fbm(x*.035,y*.035,31))
def spot(i,j): return int(5+_h(i,j,71)*(R-10)),int(5+_h(i,j,72)*(R-10))
def hut(W,x,y,s):
    z=min(gh(x+a,y+b) for a in(-2,2) for b in(-2,2));w=('oak_planks','spruce_planks','birch_planks')[s%3]
    for a in range(-3,4):
        for b in range(-3,4):
            h=gh(x+a,y+b)
            for q in range(h+1,z+9): W.G.pop((x+a,y+b,q),None)
            K.PL[:]=[p for p in K.PL if not(p[0]==x+a and p[1]==y+b)]
            e=max(abs(a),abs(b))
            if e<=2: W.put(x+a,y+b,z,'cobblestone')
            if e==2:
                for q in range(1,4): W.put(x+a,y+b,z+q,'slog' if abs(a)==2 and abs(b)==2 else 'cobblestone' if q==1 and not(a==0 and b==-2) else w if not(a==0 and b==-2 and q==2) else 'dark_oak_planks')
            if e<=3-0 and True:
                for q in range(3):
                    if abs(a)==3-q: W.stair(x+a,y+b,z+4+q-0,'dark_oak_planks','e' if a<0 else 'w')
                if a==0: W.slab(x+a,y+b,z+7-0,'dark_oak_planks')
                if abs(b)==2 and abs(a)<2:
                    for q in range(4,4+2-abs(a)+0): W.put(x+a,y+b,z+q,w)
    W.lantern(x+1,y-3,z+1,1.);W.lantern(x,y,z+2,.8)
    return z
def top(W):
    for x in range(-8,NX*R+8):
        for y in range(-8,NY*R+26):
            h=gh(x,y);lo=min(gh(x+a,y+b) for a,b in((1,0),(-1,0),(0,1),(0,-1)))
            for z in range(min(lo,h)-1,h+1): W.put(x,y,z,'grass' if z==h else 'dirt')
            r=_h(x,y,9);i,j=x//R,y//R;sx,sy=spot(i,j);n=math.hypot(x-i*R-sx,y-j*R-sy)
            if n>5.5 and fbm(x*.05,y*.05,33)>.5 and r<.02: oak(W,x,y,h+1,4+int(2*_h(x,y,8)),2 if r<.01 else 3,x)
            elif r>.93: K.PL.append((x,y,h+1,'grass',(.30,.62,.16)))
            elif r>.915: K.PL.append((x,y,h+1,('cornflower','oxeye_daisy','poppy','dandelion')[int(3.9*fbm(x*.1,y*.1,85))],None))
    global HZ;HZ={(i,j):hut(W,i*R+spot(i,j)[0],j*R+spot(i,j)[1],i*3+j) for i in range(NX) for j in range(NY)}
def mine(W):
    ore={(4,3,1):'coal_ore',(5,3,2):'coal_ore',(-2,3,2):'iron_ore',(-3,3,2):'iron_ore',(1,3,0):'coal_ore'}
    for x in range(-9,8):
        for y in range(-7,6):
            for z in range(-2,6):
                inside=(-8<=x<=2 and -6<=y<=2 and 0<=z<=2+(1 if _h(x,y,5)<.5 and y<2 else 0)) or(x==3 and 0<=y<=0 and z in(0,1)) or (x in(3,4,5) and y<0 and y>-6 and 0<=z<=2)
                if not inside: W.put(MX+x,y,MZ+z,ore.get((x,y,z),'cobblestone' if _h(x,y,z,4)<.12 else 'stone'))
    for x in(-5,1):                                                          # props that hold the roof
        for z in range(3): W.post(MX+x,2,MZ+z,'spruce_planks',.38)
        for y in range(-1,3): W.box(MX+x,y,MZ+2,(.3,0,.66,.7,1,1),'spruce_planks')
    W.lantern(MX-1,1,MZ+1,1.,hang=1);W.lantern(MX+4,-2,MZ,.9);W.lantern(MX-6,0,MZ,1.)
    for a in(-7,-6): W.put(MX+a,2,MZ,'barrel') if a==-7 else None
def cube(name,m,s=1.): return S.mesh(name,[(q[0]-.5,q[1]-.5,q[2]-.5) for _,f,_ in S.DIR for q in f],[tuple(range(4*k,4*k+4)) for k in range(6)],[(0,0),(1,0),(1,1),(0,1)]*6,[m],[0]*6)
def setup():
    start(exposure=.55,top=(.07,.11,.30),bottom=(.95,.50,.30),mid=(.42,(.42,.36,.50)),strength=1.,look='AgX - Punchy');c={}
    L=build(top,(260,(.52,.38,.42),.55));c['sun']=S.light('SUN',(0,0,0),3.4,(1,.62,.36),.012,to=(.70,.50,-.36));c['ltop']=[S.light('POINT',l[:3],0,(1,.60,.26),.12) for l in L]
    for o in c['ltop']: o.data.use_shadow=False
    n0=set(S.sc.objects);L=build(mine,None);c['lm']=[S.light('POINT',l[:3],0,(1,.60,.30),.10) for l in L]
    c['p']=Actor('PlayerOne',(0,0,0),0);c['v']=Actor('PlayerTwo',(0,0,0),0);c['arm']=[q[1] for q in c['p'].G if q[0]=='ra'][0];c['pk']=S.item('iron_pickaxe',c['arm'],(0,0,0),(0,0,0),.050);c['key']=S.light('AREA',(MX-.6,-4.6,MZ+2.7),0,(1,.80,.60),1.2,to=(MX+2.4,.4,MZ+.9))
    c['blk']=cube('blk',S.mat('st',S.B('stone')));c['blk'].location=(MX+3.5,.5,MZ+1.5)
    cm=S.mat('cb',S.B('cobblestone'));c['it']=cube('it',cm);c['it'].scale=(.27,)*3;c['bits']=[cube('bit',S.mat('st',S.B('stone'))) for _ in range(22)]
    c['crk']=[]
    if (S.MC/'block/destroy_stage_1.png').exists():
        for q in range(1,10,2): o=cube('ck',S.mat('ck%d'%q,S.B('destroy_stage_%d'%q),alpha=True));o.scale=(1.004,)*3;o.location=c['blk'].location;c['crk'].append(o)
    g=S.mat('gl',col=(1,.55,.15),emit=7,emitcol=(1,.50,.14));w=S.mat('gw',col=(1,1,1),emit=6,emitcol=(1,.92,.75));f=.022;x,y,z=MX+3,0,MZ+.012
    c['sq']=[S.box('sq',s,l,g) for s,l in(((1,f,f),(x+.5,y,z)),((1,f,f),(x+.5,y+1,z)),((f,1,f),(x,y+.5,z)),((f,1,f),(x+1,y+.5,z)))]
    c['gh']=[S.box('gh',(.13,.13,.02),(x+GP[i][0],y+GP[i][1],z),w) for i in range(8)];c['ax']=[S.box('ax',(1,.016,.016),(0,0,-99),w),S.box('ax',(.016,1,.016),(0,0,-99),w)]
    c['gx']=[S.box('gx',(.34,1,.34),(0,0,-99),g) for _ in range(NX+1)];c['gy']=[S.box('gy',(1,.34,.34),(0,0,-99),g) for _ in range(NY+1)]
    c['bm']={(i,j):S.box('bm',(.55,.55,1),(i*R+spot(i,j)[0]+.5,j*R+spot(i,j)[1]+.5,-99),w) for i in range(NX) for j in range(NY)};return c
ORD=sorted(((i,j) for i in range(NX) for j in range(NY) if (i,j)!=HOME),key=lambda p:-math.hypot(p[0]-HOME[0],p[1]-HOME[1])+1.2*_h(*p,3))
def act(c,t):
    up=UP<=t<DOWN or t>=BACK;c['sun'].data.energy=3.4 if up else 0;S.sc.world.node_tree.nodes['Background'].inputs[1].default_value=1. if up else .05
    for o in c['ltop']: o.data.energy=70 if up else 0
    c['key'].data.energy=0 if up else 95
    for o in c['lm']: o.data.energy=(150+8*wob(t,o.location.x,2.))*(0 if up else 1)
    b=t<BRK;c['blk'].location.z=MZ+1.5 if b else -99;q=seg(t,T2,BRK)
    for i,o in enumerate(c['crk']): o.location.z=MZ+1.5 if b and i==min(len(c['crk'])-1,int(q*(len(c['crk'])+1))-1) else -99
    u=t-BRK;gx,gy=MX+3+IT[0],IT[1];v=clamp(u/.62);z=max(MZ+.20,MZ+1.5+.6*u-7.2*u*u) if u>0 else -99
    rest=.05*math.sin(t*2.4) if u>.7 else 0;c['it'].location=(lerp(MX+3.5,gx,v),lerp(.5,gy,v),z+rest+.02);c['it'].rotation_euler=(0,0,t*1.1)
    for i,o in enumerate(c['bits']):
        s=_h(i,3)*.09+.05;d=u*(1-.2*u);x=MX+3.5+(_h(i,1)-.7)*.9+(_h(i,4)-.75)*2.2*d;y=.5+(_h(i,2)-.5)*.9+(_h(i,5)-.5)*2*d;z=max(MZ+s/2,MZ+1.1+.8*_h(i,6)+1.6*_h(i,7)*u-7*u*u);on=0<=u<1.3+_h(i,8)*.4;o.location=(x,y,z if on else -99);o.scale=(s,)*3
    r=out(seg(t,A2('random',0,-.9),A2('random',0,-.3)),3)
    for i,o in enumerate(c['sq']): o.scale=((r,1,1) if i<2 else (1,r,1)) if r>0 else (.001,)*3
    for i,o in enumerate(c['gh']): e=back(seg(t,A2('random',0,-.2)+i*.09,A2('random',0,.05)+i*.09),2.)*(1 if t<DOWN else 0);o.scale=(max(.001,e),)*3
    e=out(seg(t,A3('exact',0,-.1),A3('exact',0,.6)),3)
    for k,o in enumerate(c['ax']): o.location=((MX+3+e*IT[0]/2+0,gy,MZ+.015) if k==0 else (gx,e*IT[1]/2,MZ+.015)) if e>0 else (0,0,-99);o.scale=(max(.001,e*IT[0]),1,1) if k==0 else (1,max(.001,e*IT[1]),1)
    p=c['p'];n=(t-T2)*4.2;h=max(0,math.sin(n*PI*.95)) if t<BRK+.15 else 0;k=smooth(seg(t,BRK+.3,BRK+1.1))
    p.pose(pos=(MX+1.75,.35,MZ),yaw=PI/2+.12,bend=.08+.10*k,head=(.02+.42*k,0,.05),ra=(1.15+.55*h-.75*k,.02,-.12,.25+.35*h),la=(.22-.1*k,-.05,.05,.35),rl=(.10,.03,0,.10),ll=(-.12,-.03,0,.06),lid=blink(t))
    from mathutils import Matrix;e3=.25+.35*h;c['pk'].location=(0,-5.5*math.sin(e3)*PX,(-4-5.5*math.cos(e3))*PX);c['pk'].rotation_euler=(Matrix.Rotation(-e3+1.15,3,'X')@Matrix.Rotation(-PI/2,3,'Z')).to_euler()
    Zg=8.2;s=out(seg(t,UP+.25,UP+1.5),3)
    for i,o in enumerate(c['gx']): o.location=(i*R,NY*R*.5*s,Zg) if up and s>0 and t<A3('player') else (0,0,-99);o.scale=(1,NY*R*max(s,.001),1)
    for i,o in enumerate(c['gy']): o.location=(NX*R*.5*s,i*R,Zg) if up and s>0 and t<A3('player') else (0,0,-99);o.scale=(NX*R*max(s,.001),1,1)
    a=A2('place',0,-.4);d0,d1=A3('calculate',0,.1),A3('find',0,.0)
    for (i,j),o in c['bm'].items():
        if t<DOWN: e=back(seg(t,a+.05*(i+j),a+.05*(i+j)+.4),1.4)
        else:
            e=1.
            if (i,j)!=HOME: q=d0+(d1-d0)*ORD.index((i,j))/len(ORD);e=1-smooth(seg(t,q,q+.22))
        H=26*(1 if (i,j)!=HOME or t<BACK else 1.5);o.scale=(1,1,max(.001,H*e));o.location.z=HZ[i,j]+8+H*e/2 if up and e>0 else -99
    i,j=HOME;hx,hy=i*R+spot(i,j)[0],j*R+spot(i,j)[1];w=math.sin(t*1.7)
    c['v'].pose(pos=(hx-1.6,hy-4.4,max(gh(hx-2,hy-5),gh(hx-2,hy-4))+1),yaw=-.25+.05*w,bend=.02,head=(-.03+.05*w,0,.35*math.sin(t*.9)),ra=(.10+.05*w,.05,0,.18),la=(-.05-.05*w,-.05,0,.18),rl=(.04,.03,0,.04),ll=(-.05,-.03,0,.04),lid=blink(t,2))
V_=lambda a,b,q:tuple(lerp(x,y,q) for x,y in zip(a,b))
def shot(c,t):
    d=hand(t,.02);gx,gy=MX+3+IT[0],IT[1]
    if t<UP:
        a=A2('random',0,-1.);q=smooth(seg(t,T2,a));r=smooth(seg(t,a,a+1.1))
        P0=V_((MX-.2,-4.6,MZ+1.55),(MX+.5,-3.9,MZ+1.45),q);cam(Vector(V_(P0,(MX+2.55,-1.75,MZ+1.75),r))+d*(1-.6*r)+shake(t,BRK,.03,.25),V_((MX+2.0,.4,MZ+1.1),(MX+3.45,.45,MZ+.05),r),lerp(30,34,r),V_((MX+2.4,.4,MZ+1.3),(MX+3.5,.5,MZ),r),2.4)
    elif t<DOWN: q=smooth(seg(t,UP-.8,DOWN+.8));cam(Vector(V_((58,-46,42),(76,-40,58),q))+d,V_((62,44,4),(66,50,2),q),30)
    elif t<BACK: q=smooth(seg(t,DOWN-.5,BACK));cam(Vector(V_((MX+2.75,-1.25,MZ+1.35),(MX+3.1,-.85,MZ+1.15),q))+d*.4,(MX+3.5,.36,MZ+.08),36,(gx,gy,MZ+.15),2.2)
    else:
        i,j=HOME;hx,hy=i*R+spot(i,j)[0],j*R+spot(i,j)[1];f=A3('find',0,-.35);q=smooth(seg(t,f,T4-.1));p=V_((74,-34,62),(70,-30,58),seg(t,BACK,f));z=HZ[HOME]
        cam(Vector(V_(p,(hx-4.2,hy-13.5,z+4.4),q))+d*(1-.3*q),V_((66,50,2),(hx-1.0,hy-3.6,z+2.2),smooth(min(1,q*1.35))),lerp(30,34,q))
if __name__=='__main__': SEC=sys.argv.pop(2) if sys.argv[1]!='frames' else sys.argv.pop();main(setup,act,shot,END[SEC])
