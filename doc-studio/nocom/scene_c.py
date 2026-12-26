"""FitMC asks Babbaj about the crashes.  The answer is the name."""
from stage import *
from stage import _h,_dir
def room(W):
    x0,x1,y0,y1,h=-8,8,-8,7,8;wall=lambda x,y,z:'dark_oak_planks' if z<2 else pick('wall',x,y,z,.75)
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            W.put(x,y,-1,'dark_oak_planks' if (x+y)%6==0 or x in(-4,4) else 'spruce_planks')
            if x in(x0,x1) or y in(y0,y1):
                for z in range(h+1): W.put(x,y,z,'spr' if (x in(x0,x1) and (y-y0)%5==0) or (y in(y0,y1) and x in(-8,-4,0,4,8)) else 'log' if z in(2,h) else wall(x,y,z))
            else:
                if (y-y0)%5==0: W.put(x,y,h,'slog')
                W.put(x,y,h+1,'dark_oak_planks')
    for a in(-6,-2,2,6):                                                     # tall windows with stone frames, glazing bars and deep sills
        for x in(a-1,a,a+1):
            for z in range(2,8-(x!=a)):
                W.rm(x,y1,z);W.box(x,y1,z,(0,.55,0,.06,.65,1),'polished_blackstone') if x!=a-1 else None;W.box(x,y1,z,(0,.55,0,1,.65,.05),'polished_blackstone')
            W.stair(x,y1-1,1,'dark_oak_planks','n',True);W.slab(x,y1,2,'polished_andesite')
        for s in(-2,2):
            for z in range(2,8): W.box(a+s,y1-1,z,(.2,.7,0,.8,1,1),'polished_andesite') if a+s not in(-8,8) else None
        for z in(0,1):
            for x in(a-1,a+1): W.box(x,y1-1,z,(.12,.88,.12,.88,1,.9),'dark_oak_planks')
    for y in(-6,-5,-4,-1,0,1,4,5):                                           # shelves on both sides
        for x in(x0+1,x1-1):
            for z in range(5): W.put(x,y,z,'bookshelf' if _h(x,y,z)<.74 else ('barrel' if _h(y,z,x)<.5 else 'bookshelf'))
            W.slab(x,y,5,'dark_oak_planks');W.lantern(x,y,5.5,.5) if y in(-5,0) else None
    for x in range(-3,4):                                                   # carpet
        for y in range(-6,6): W.box(x,y,0,(0,0,0,1,1,.06),'red_concrete' if abs(x)<3 and y not in(-6,5) else 'orange_terracotta')
    for x in range(-2,3):                                                   # the desk
        W.box(x,2,0,(0,.05,.88,1,1,1.0),'dark_oak_planks');W.box(x,3,0,(0,0,.88,1,.35,1.0),'dark_oak_planks');W.box(x,2,0,(0,.18,.1,1,.26,.88),'spruce_planks')
    for x in(-2,2): W.box(x,2,0,(.05 if x<0 else .75,.1,0,.25 if x<0 else .95,1,.9),'slog');W.box(x,3,0,(.05 if x<0 else .75,0,0,.25 if x<0 else .95,.3,.9),'slog')
    W.lantern(-2,2,1.,1.1);W.box(1,2,1,(.1,.3,0,.75,.75,.10),'red_terracotta');W.box(1,2,1,(.16,.33,.10,.78,.72,.19),'blue_terracotta');W.box(1,2,1,(.12,.36,.19,.7,.78,.26),'white_concrete_powder')
    W.box(0,2,1,(-.35,.25,0,.35,.75,.012),'white_concrete');W.box(0,2,1,(-.05,.35,.012,.6,.9,.022),'birch_planks')
    for q in(0,): W.box(-1,4,0,(.55,.2,.45,1.45,.95,.55),'spruce_planks');W.box(-1,4,0,(.55,.9,.5,1.45,1.,1.9),'dark_oak_planks');[W.box(-1,4,0,(a,b,0,a+.12,b+.12,.45),'spruce_planks') for a in(.55,1.33) for b in(.2,.85)]
    for x,y in((-6,-7),(6,-7)): [W.put(x,y,z,'barrel') for z in(0,1)];W.put(x+(1 if x<0 else -1),y,0,'barrel');W.lantern(x,y,2,.7)
def setup():
    sc=start(exposure=.35,vol=.012,volcol=(1,.80,.58),top=(.20,.25,.40),bottom=(.9,.5,.25),mid=(.4,(.8,.5,.3)),strength=.45,look='AgX - Punchy')
    for x,y,z,e in build(room): S.light('POINT',(x,y,z),26*e,(1,.55,.24),.08)
    air((16,14.6,8.6),(.5,-.2,4.3));S.light('SUN',(0,0,0),16,(1,.58,.26),.006,to=(-.34,-.80,-.46));S.light('AREA',(.5,-5.5,6.5),150,(.45,.55,1.),5,to=(.5,2,1));S.light('AREA',(-2.6,1.2,3.4),46,(1,.74,.5),1.2,to=(.5,4.3,1.4))
    sky=S.box('sky',(60,.1,40),(0,34,12),S.mat('skyc',col=(1,.55,.25),emit=2.4,emitcol=(1,.52,.22)));sky.visible_shadow=False
    return dict(f=Actor('nc_FitMC',(.5,.2,.06),PI),b=Actor('nc_Babbaj',(.5,4.35,.0),0.))
def act(c,t,talk):
    """talk(who,t) → how far the mouth is open"""
    f,b=c['f'],c['b'];m=talk('f',t)
    g=lambda *k,**q:track(t,*k,**q)
    f.pose(pos=(.5,.2,.06),yaw=PI+wob(t,1,.12,.02),bend=.06+wob(t,1,.24,.012),lean=g((.4,0.),(1.0,.10),(4.4,.10),(5.0,.02)),head=(g((.5,0.),(.9,.10),(1.5,-.02),(2.8,-.02),(3.1,.09),(4.4,0.))+.05*m,wob(t,3,.3,.02)+g((2.6,0.),(3.0,.10),(4.6,.05)),wob(t,5,.2,.05)),
     ra=(g((.7,-.10),(1.05,1.25),(1.5,1.05),(2.7,1.05),(3.0,1.45),(3.5,1.15),(4.9,.95),(5.4,-.05),ease=back),.12,-.2,g((.7,.2),(1.05,1.15),(2.7,.95),(3.0,.6),(4.9,1.),(5.4,.2))),la=(-.05+wob(t,2,.2,.03),-.06,0,.22),
     look=(g((0,0.),(.3,.1),(2.5,-.2),(2.62,.3),(3.8,.3),(3.9,0)),.1),lid=blink(t,1),mouth=m,wide=.5+.5*abs(wob(t,9,2.1)),brow=g((.6,0.),(.9,.8),(2.0,.3),(2.7,.3),(3.0,1.),(4.6,.4)),brow_tilt=g((2.6,0.),(3.,.18),(4.6,.05)))
    A=c['ans'];m=talk('b',t)                                                 # Babbaj sits, reads, looks up, answers
    up=A-1.15
    b.pose(pos=(.5,4.45,.52-12*PX+.16),yaw=wob(t,7,.1,.01),bend=g((up,.30),(up+.35,.10),(A+1.3,.10),(A+1.9,-.10)),lean=0,head=(g((up,.42),(up+.28,-.05),(up+.45,.02),(A-.1,.02),(A+.05,.10),(A+.35,-.02),(A+1.4,.0),(A+1.9,-.08),ease=back),g((A+1.3,0.),(A+1.8,-.13)),g((A+1.3,0.),(A+1.8,.12))+wob(t,8,.2,.02)),
     rl=(1.52,-.06,0,-1.45),ll=(1.52,.06,0,-1.45),ra=(g((A-.2,.92),(A+.08,1.3),(A+.4,1.0),(A+1.3,1.0),(A+1.8,.80),ease=back),.10,-.30,g((A-.2,.85),(A+.08,1.5),(A+.4,.95),(A+1.8,1.2))),la=(.92,-.10,.32,.85),
     look=(g((up-.3,-.1),(up-.2,0.),(A+1.2,0.),(A+1.3,.8),(A+2.4,.8),(A+2.5,0.)),g((up,-1.),(up+.12,0.))),lid=max(blink(t,2,2.7),g((up-.02,.45),(up+.1,0.)),g((A+1.3,0.),(A+1.7,.32))),mouth=m,wide=.7,brow=g((up,-.3),(up+.2,.7),(A,.2),(A+1.5,.9)),brow_tilt=g((A-.1,0.),(A+.1,-.15),(A+1.6,.12)),squint=g((A+1.2,0.),(A+1.7,.2)))
def shot(c,t):
    A=c['ans'];d=hand(t,.010)
    if t<2.55: q=smooth(seg(t,-.5,3.2));cam(Vector(lerp_((2.55,-2.6,1.55),(2.0,-1.9,1.62),q))+d,lerp_((.2,3.4,1.45),(.35,3.4,1.45),q),30,(.5,4.2,1.6),2.2)
    elif t<A-1.45: q=seg(t,2.55,A-1.4);cam(Vector((-.95+.12*q,2.75-.25*q,1.72))+d,(.42,.3,1.60),44,(.5,.1,1.6),1.7,roll=.015)
    elif t<A+1.15: q=out(seg(t,A-1.45,A+1.2),2);cam(Vector((.12+.1*q,1.55+.55*q,1.55))+d*.8,(.5,4.4,1.52),42+8*q,(.5,4.25,1.5),1.8)
    else: q=smooth(seg(t,A+1.15,A+6));cam(Vector((-1.5+.5*q,.9-.5*q,1.25+.1*q))+d,(1.4,4.6,1.95),29,(.5,4.3,1.5),2.4,roll=-.02)
lerp_=lambda a,b,q:tuple(lerp(x,y,q) for x,y in zip(a,b))
if __name__=='__main__':
    c=setup();c['ans']=7.6;tk=lambda w,t:clamp(abs(math.sin(t*13))*.9) if (w=='f' and .8<t<4.6) or (w=='b' and 7.6<t<8.5) else 0.
    for a in sys.argv[2:]: t=float(a);act(c,t,tk);shot(c,t);t0=time.time();draw(f'{sys.argv[1]}{a}.png',640,360,6);print(a,round(time.time()-t0,1),flush=True)
