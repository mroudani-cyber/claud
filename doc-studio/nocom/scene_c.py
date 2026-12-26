"""FitMC asks Babbaj about the crashes.  The answer is the name."""
from stage import *
from stage import _h,_dir
from cues import *
ASK=at('c1','asks');A=at('c2','no');END_=END['c']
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
def act(c,t):
    """FitMC talks with his hands; Babbaj reads, looks up, answers, looks away"""
    f,b=c['f'],c['b'];g=lambda *k,**q:track(t,*k,**q);Q=ASK;Z=E_('c1');m=loud('c1',t) if t>Q-.1 else 0.
    f.pose(pos=(.5,.2,.06),yaw=PI+wob(t,1,.12,.015)+g((Q-.5,0.),(Q,.05),(Z,.05),(Z+.6,-.03)),bend=.05+wob(t,1,.24,.01)+g((Q-.4,0.),(Q+.1,.10),(Z,.08),(Z+.6,0.)),lean=.02,
     head=(g((Q-.6,.05),(Q-.2,.12),(Q+.1,-.06),(Q+.9,-.02),(Q+1.2,.07),(Z,0.),(Z+.5,.04))+.05*m,wob(t,3,.3,.015)+g((Q+.8,0.),(Q+1.2,.10),(Z+.4,.06)),wob(t,5,.2,.05)+g((Q,0.),(Q+.6,-.08),(Q+1.3,.07))),
     ra=(g((Q-.35,.05),(Q+.05,.62),(Q+.55,.50),(Q+.95,.50),(Q+1.2,.75),(Z,.55),(Z+.6,.06),ease=back),.16,-.25,g((Q-.35,.30),(Q+.05,1.35),(Q+.55,1.05),(Q+.95,1.05),(Q+1.2,1.45),(Z,1.1),(Z+.6,.30),ease=back)),
     la=(g((Q+.5,.05),(Q+.95,.45),(Z,.35),(Z+.6,.05),ease=back),-.12,.22,g((Q+.5,.28),(Q+.95,1.15),(Z,.95),(Z+.6,.28),ease=back)),rl=(.03,-.03,0,.04),ll=(-.05,.03,0,.05),
     look=(g((0,0.),(.3,.1),(Q+.7,-.2),(Q+.82,.3),(Z,.3),(Z+.1,0)),.1),lid=blink(t,1),mouth=m,wide=.45+.5*abs(wob(t,9,2.1)),brow=g((Q-.4,0.),(Q,.8),(Q+.8,.3),(Q+1.2,1.),(Z+.5,.5)),brow_tilt=g((Q+.9,0.),(Q+1.2,.16),(Z+.5,.06)))
    up=A-1.25;m=loud('c2',t) if t>A-.05 else 0.;L_=at('c3','name')
    b.pose(pos=(.5,4.45,.52-12*PX+.16),yaw=wob(t,7,.1,.01),bend=g((up,.34),(up+.4,.12),(A+1.5,.12),(A+2.2,-.10)),lean=0,head=(g((up,.40),(up+.30,-.06),(up+.5,.0),(A-.12,.0),(A+.05,.10),(A+.40,-.02),(A+1.6,.0),(A+2.2,-.06),(L_-.1,-.06),(L_+.1,.06),(L_+.5,-.03),ease=back),g((A+1.5,0.),(A+2.1,-.12)),g((A+1.5,0.),(A+2.1,.14))+wob(t,8,.2,.015)),
     rl=(1.50,-.08,0,1.50),ll=(1.50,.08,0,1.50),ra=(g((A-.25,.62),(A+.05,.85),(A+.5,.68),(A+1.6,.68),(A+2.1,.42),ease=back),.10,-.42,g((A-.25,1.0),(A+.05,1.55),(A+.5,1.10),(A+2.1,1.35),ease=back)),la=(.62,-.10,.42,1.05),
     look=(g((up-.3,-.1),(up-.2,0.),(A+1.5,0.),(A+1.6,.8),(A+2.8,.8),(A+2.9,0.)),g((up,-1.),(up+.12,0.))),lid=max(blink(t,2,2.7),g((up-.02,.45),(up+.1,0.)),g((A+1.5,0.),(A+1.9,.30))),mouth=m,wide=.7,brow=g((up,-.3),(up+.2,.7),(A,.2),(A+1.6,.9)),brow_tilt=g((A-.1,0.),(A+.1,-.12),(A+1.7,.10)),squint=g((A+1.4,0.),(A+1.9,.15)))
def shot(c,t):
    d=hand(t,.010);X1=ASK-.25;X2=A-1.6;X3=A+1.35
    if t<X1: q=smooth(seg(t,-.6,X1+.8));cam(Vector(lerp_((2.9,-3.0,1.75),(2.15,-1.9,1.62),q))+d,lerp_((-.2,3.4,1.75),(.30,3.4,1.45),q),28,(.5,4.2,1.6),2.4)
    elif t<X2: q=seg(t,X1,X2);cam(Vector((-1.25+.16*q,2.95-.35*q,1.70))+d,(.38,.3,1.46),40,(.5,.1,1.6),1.8,roll=.015)
    elif t<X3: q=out(seg(t,X2,X3),2);cam(Vector((.10+.1*q,1.35+.6*q,1.62))+d*.8,(.5,4.4,1.56),40+8*q,(.5,4.25,1.5),2.0)
    else: q=smooth(seg(t,X3,END_));cam(Vector((-1.5+.18*q,.9-.12*q,1.35+.05*q))+d,(1.5,4.6,1.95),29,(.5,4.3,1.5),2.4,roll=-.02)
lerp_=lambda a,b,q:tuple(lerp(x,y,q) for x,y in zip(a,b))
if __name__=='__main__': main(setup,act,shot,END_)
