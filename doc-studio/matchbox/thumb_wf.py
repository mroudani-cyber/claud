"""Wifies' own character, for the picture on the left.  the name above the head is written like in their video"""
import sys;from pathlib import Path;R=Path(__file__).resolve().parent;sys.path[:0]=[str(R.parent/'nocom')]
from stage import *
from stage import _h,_dir
import prints as P
def room(W):
    for x in range(-6,7):
        for z in range(-1,7): W.put(x,3,z,'dark_oak_planks' if z not in(2,5) else 'slog');W.box(x,2,z,(0,.6,0,1,1,1),'spruce_planks') if z in(1,) else None
        for y in range(-3,3): W.put(x,y,-1,'spruce_planks')
    for x in(-3,3): [W.put(x,2,z,'log') for z in range(7)];W.lantern(x+(1 if x>0 else -1),2,1.6,1.2)
start(exposure=.5,top=(.03,.03,.05),bottom=(.02,.015,.01),look='AgX - High Contrast')
lamps(build(room),70,near=(0,0,2),shadows=2)
S.light('AREA',(-1.6,-2.,2.6),170,(1,.80,.58),1.,to=(0,0,1.5));S.light('AREA',(1.5,.9,2.3),260,(.25,.55,1.),.7,to=(0,0,1.5));S.light('AREA',(-1.5,.9,2.3),200,(1,.55,.25),.7,to=(0,0,1.5))
a=Actor('mb_Wifies',(0,0,0),0);a.pose(pos=(0,0,0),yaw=.16,bend=.06,head=(.04,.05,.06),ra=(.12,.05,-.1,.4),la=(.15,-.05,.1,.4))
m=S.mat('nm',P.game('Wifies',10),alpha=True,emit=1.6,closest=True);S.plane('nm',.95,.95*9/36,(.0,-.1,2.10),m)
cam((.16,-1.75,1.66),(.16,0,1.70),30,(0,-.25,1.6),2.8);draw(sys.argv[1],1100,640,10)
