"""close-up check of every character"""
import sys,math;sys.path.insert(0,'.')
import sets as Q,bpy
from sets import *
sc=Q.reset();world((.5,.55,.65),(.5,.5,.55),1.0);light('SUN',(0,0,5),3.5,(1,.95,.88),.05,rot=(math.radians(50),0,math.radians(30)))
AX=dict(armor=True,hold='iron_axe',arm=(-1.15,0,-.30),d=(-.30,.05,1),blade=(-.75,-.65,0))
player('Dream',(0,0,0),0)
for i,n in enumerate(['GeorgeNotFound','Sapnap','BadBoyHalo']):player(n,((i-3)*1.35,0,0),.25,**AX)
for i,n in enumerate(['Antfrost','awesamdude','CaptainPuffy']):player(n,((i+1)*1.35,0,0),-.25,**AX)
c=link(bpy.data.objects.new('c',bpy.data.cameras.new('c')));c.location=(0,-11,1.6);c.rotation_euler=(math.radians(87.5),0,0);c.data.lens=40;sc.camera=c
sc.render.engine='CYCLES';sc.cycles.samples=16;sc.render.resolution_x,sc.render.resolution_y=1800,520;sc.render.filepath='/tmp/claude-0/s/926879003119/scratchpad/ch.png';bpy.ops.render.render(write_still=True)
