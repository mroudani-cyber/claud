"""far out, where nobody has been.  a: the walk and the first block.  i: a player who is followed.  l: the end"""
from stage import *
from stage import _h,_dir
from cues import *
import base as BB
SEC='a';TP={}
def kind(): return 'snow' if SEC=='i' else 'plain'
def hgt(x,y):
    s=5 if SEC=='i' else 0;v=abs(x+6*math.sin(y*.05))
    return int(4+6*fbm(x*.03+s,y*.03,81)+(max(0,v-9)*.34)*fbm(x*.05,y*.05,82)*1.7+(max(0,y-70)*.35)*fbm(x*.04,y*.03,83))
def land(W):
    SN=SEC=='i';TP.clear()
    for x in range(-62,63):
        for y in range(-30,135): TP[x,y]=hgt(x,y)
    for (x,y),h in TP.items():
        st=h>17+4*_h(x,y);lo=min(TP.get((x+a,y+b),h) for a,b in((1,0),(-1,0),(0,1),(0,-1)))
        for z in range(min(lo,h)-1,h+1): W.put(x,y,z,(('snow' if SN or h>24 else 'grass') if not st or (SN and _h(x,y,3)<.6) else pick('rock',x,y,z,.3)) if z==h else 'dirt' if z>h-3 and not st else pick('rock',x,y,z,.3))
        v=abs(x+6*math.sin(y*.05));f=fbm(x*.06,y*.06,84)
        if v>6 and not st and f>.47 and _h(x,y,5)<(.045 if SN else .022): (pine(W,x,y,h+1,8+int(9*_h(x,y,6)),x) if SN or _h(x,y,7)<.45 else oak(W,x,y,h+1,5+int(2*_h(x,y,8)),3,x))
        elif not SN and not st:
            r=_h(x,y,9)
            if max(abs(x+.5-FB[0]),abs(y+.5-FB[1]+1.2))<3.6: pass                          # nothing grows where they stand
            elif r<(.05 if v<3.5 or abs(y-28)<8 and abs(x+5)<7 else .24): K.PL.append((x,y,h+1,'grass',(.30,.62,.16)))
            elif .24<r<.262 and v>1.5: K.PL.append((x,y,h+1,('cornflower','oxeye_daisy','poppy','dandelion')[int(3.9*fbm(x*.1,y*.1,85))],None))
        elif SN and _h(x,y,9)<.02 and v>3: K.PL.append((x,y,h+1,'fern',(.30,.45,.32)))
        if v>4 and _h(x,y,11)<.0035:                                          # boulders
            for a in range(-1,2):
                for b in range(-1,2):
                    for q in range(2):
                        if _h(x+a,y+b,q)<.75-.3*q: W.G.setdefault((x+a,y+b,h+1+q),pick('rock',x+a,y+b,q,.6))
    if SN:
        for (x,y,z),k in list(W.G.items()):
            if k=='_spruce' and (x,y,z+1) not in W.G and _h(x,y,z,5)<.62: W.box(x,y,z+1,(0,0,0,1,1,.16),'snow')
        for (x,y),h in TP.items():
            if (x,y,h+1) not in W.G and fbm(x*.2,y*.2,86)>.55: W.box(x,y,h+1,(0,0,0,1,1,.12),'snow')
def top(x,y): return TP[math.floor(x),math.floor(y)]+1
def foot(x,y):
    """the ground under somebody walking along y: a step up is climbed, not jumped to"""
    f=y%1;a,b=top(x,y),top(x,y+1);return lerp(a,b,smooth(seg(f,.55,1.)))
PX_=lambda y:-6*math.sin(y*.05)+.5
FB=(PX_(30)-.0,31.)
def setup():
    SN=SEC=='i';E=SEC=='l'
    start(exposure=.25 if not E else .35,top=(.13,.30,.70) if not SN and not E else (.30,.40,.55) if SN else (.06,.09,.26),bottom=(1.,.80,.62) if not SN and not E else (.86,.82,.82) if SN else (1.,.42,.20),mid=(.42,(.62,.72,.86)) if not E else (.46,(.42,.28,.42)),strength=1. if not E else .8,look='AgX - Punchy');K.material=BB.material
    build(land,(210,(.78,.76,.76),.75) if not E else (230,(.55,.32,.30),.7));S.light('SUN',(0,0,0),5. if not E else 3.6,(1,.84,.64) if not E else (1,.50,.26),.012,to=(.66,.52,-.44) if not E else (-.80,-.42,-.20))
    c={};c['p']=Actor('Steve' if SEC!='i' else 'nc_FitMC',(0,0,0),0);c['q']=[Actor(n,(0,0,0),0) for n in('PlayerTwo','PlayerOne')] if SN else []
    x,y=math.floor(FB[0]),math.floor(FB[1]);S.mat;c['blk']=S.box('first',(1,1,1),(0,0,-99),S.mat('cob',S.B('cobblestone'),fog=K.HAZE));me=c['blk'].data
    if SN:
        r=np.random.default_rng(4);V=[];F=[]
        for i in range(2600):
            a,b,q=r.uniform(-14,14),r.uniform(-14,14),r.uniform(0,12);k=len(V);e=r.uniform(.012,.03);V+=[(a-e,b,q-e),(a+e,b,q-e),(a+e,b,q+e),(a-e,b,q+e)];F.append((k,k+1,k+2,k+3))
        c['sn']=[S.mesh('sn',V,F,[(0,0)]*len(V),[S.mat('flake',col=(1,1,1),emit=.7,emitcol=(1,1,1))]) for _ in range(2)]
    return c
import scene_i
def act(c,t):
    if SEC=='i':
        v=2.3;y=6+v*(t-S_('i3'));x=PX_(y);scene_i.walk(c['p'],t,(x,y,foot(x,y)),PI-math.atan(-6*.05*math.cos(y*.05)),f=1.15)
        for k,a in enumerate(c['q']):                                        # they stop when the one in front stops
            yy=y-13-3.5*k;xx=PX_(yy)+(-2.6 if k else 2.4);scene_i.walk(a,t+.3*k,(xx,yy,foot(xx,yy)),PI,f=1.15,s=1.+k)
        for k,o in enumerate(c['sn']): o.location=(x+1.2*math.sin(t*.5+k),y,top(x,y)-3+((-t*1.5+6*k)%12)-3)
        c['y']=y;return
    A2=S_('a2');PL_=at('a2','place') if SEC=='a' else 99;Y1=FB[1]-1.75
    if SEC=='a':
        v=4.6;ta=PL_-.75;y=Y1-v*max(0,ta-t);x=PX_(y);z=foot(x,y)
        if t<ta: scene_i.walk(c['p'],t,(x,y,z),PI,f=1.75,st=.85)
    else: x,y=PX_(Y1),Y1;z=top(x,y);ta=0
    if t>=ta or SEC=='l':
        h=track(t,(PL_-.45,0.),(PL_-.05,1.),(PL_+.12,.72),(PL_+.8,0.),ease=back) if SEC=='a' else 0.;u=seg(t,PL_+1.4,PL_+2.8) if SEC=='a' else seg(t,S_('l3')+1,S_('l3')+3)
        c['p'].pose(pos=(x,y,z),yaw=PI+wob(t,1,.1,.02),bend=.06+.16*h+wob(t,2,.22,.012),head=(.30*(1-.7*smooth(u)),0,wob(t,3,.12,.3)*smooth(u)),ra=(.08+1.0*h,.06,-.1,.25+.2*h),la=(.05,-.07,0,.25),rl=(.05,-.03,0,.05),ll=(-.06,.03,0,.06),lid=blink(t,2))
    bx,by=math.floor(FB[0])+.5,math.floor(FB[1])+.5;q=back(clamp((t-PL_)/.16),2.) if SEC=='a' else 1.;c['blk'].location=(bx,by,top(bx,by)+.5*q) if q>0 else (0,0,-99);c['blk'].scale=(max(.001,q),)*3;c['y']=y
V_=lambda a,b,q:tuple(lerp(x,y,q) for x,y in zip(a,b))
def safe(p): x,y,z=p;return Vector((x,y,max(z,max(top(x+a,y+b) for a in(-.6,.6) for b in(-.6,.6))+.45)))
def shot(c,t):
    d=hand(t,.03);y=c['y'];x=PX_(y);z=top(x,y);bx,by=math.floor(FB[0])+.5,math.floor(FB[1])+.5;bz=top(bx,by)
    if SEC=='i':
        S1=at('i3','choose',0,-.3)
        if t<S1: q=smooth(seg(t,S_('i3')-1,S1+1));cam(safe((x-1.6+.4*q,y+5.2-.6*q,z+1.5))+d,(x+.15,y,z+1.55),32,(x,y,z+1.6),2.4)
        else: q=smooth(seg(t,S1,END['i']*0+S1+5));cam(safe((PX_(y-19)+1.2,y-19.5-q,top(PX_(y-19),y-19)+2.4+1.6*q))+d,(x+.2,y,z+1.6),34,(x,y-13,z+1.6),2.8)
    elif SEC=='a':
        P=at('a2','place')
        if t<S_('a2')+2.: q=seg(t,S_('a2')-.4,S_('a2')+2.);cam(safe((x-4.6,y+5.5-3.*q,z+1.2))+d,(x+.8,y+1.,z+1.4),26,(x,y,z+1.4),3.)
        elif t<P-.6: q=seg(t,S_('a2')+2.,P-.6);cam(safe((x+1.4,y-6.2-.8*q,z+2.6))+d,(x-.3,y+6,z+1.9),24,(x,y,z+1.4),4.)
        elif t<P+1.9: q=out(seg(t,P-.6,P+2.));cam(safe((bx-1.7-.3*q,by+1.6,bz+.65+.15*q))+d*.7,(bx+.0,by-.9,bz+.85),30,(bx,by-.1,bz+.6),2.2)
        else: q=smooth(seg(t,P+1.9,END['a']*0+S_('a3')+.3));cam(safe(V_((bx+5,by-10,bz+4),(bx+17,by-28,bz+26),q))+d,(bx,by+6-6*q,bz+1),28)
    else: q=smooth(seg(t,S_('l3')-.3,END['l']));cam(safe(V_((bx+2.6,by-5.6,bz+1.5),(bx+4.2,by-13.5,bz+5.2),q))+d,(bx-.4,by+3,bz+2.0),27,(bx,by-1.5,bz+1.2),3.2)
if __name__=='__main__': SEC=sys.argv.pop(2) if sys.argv[1]!='frames' else sys.argv.pop();main(setup,act,shot,END[SEC])
