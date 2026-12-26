"""the skeleton from the side: a run in 8 steps"""
from stage import *
from scene_e import run
start(exposure=.2,top=(.6,.65,.75),bottom=(.35,.35,.38),strength=1.);S.box('g',(60,60,.1),(0,0,-.05),S.mat('g',col=(.28,.30,.27)));S.light('SUN',(0,0,0),3,(1,.95,.85),.05,to=(.5,.6,-.8))
f=2.05
for i in range(8): A=Actor('Steve',(0,0,0),PI);run(A,i/8/f,i*2.1-7.3,f=f)
cam((13,.1,2.2),(0,.1,.95),30);draw(sys.argv[1],1600,300,8)
