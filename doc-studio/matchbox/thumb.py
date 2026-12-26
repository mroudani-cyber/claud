"""the thumbnail of the Matchbox film: the Spark, close, with an empty crossbow, in front of the recordings.  thumb.py OUT.png W H SPP"""
import sys;from pathlib import Path;R=Path(__file__).resolve().parent;sys.path[:0]=[str(R.parent/'nocom')]
from stage import *
start(exposure=.35,top=(.004,.006,.012),bottom=(.004,.004,.006),strength=1.,look='AgX - High Contrast')
bg=S.mat('bg',col=(.020,.022,.030),rough=.6);S.box('wall',(14,.1,9),(0,3.2,1.5),bg)
def shot_(n,x,z,w,y=2.4,r=(0,0,0),glow=1.):
    from PIL import Image
    a,b=Image.open(R/f'out/th/{n}.png').size;h=w*b/a;S.plane('fr',w+.07,h+.07,(x,y+.012,z),S.mat('edge',col=(1,.05,.03),emit=1.3,emitcol=(1,.015,.01)),rot=(PI/2+r[0],r[1],r[2]));m=S.mat('p'+n,R/f'out/th/{n}.png',closest=False,emit=glow,rough=1.,spec=0)
    N=m.node_tree;q=N.nodes['Principled BSDF'];[N.links.remove(l) for l in list(N.links) if l.to_socket==q.inputs['Base Color']];q.inputs['Base Color'].default_value=(0,0,0,1);S.plane('p',w,h,(x,y,z),m,rot=(PI/2+r[0],r[1],r[2]))   # they shine by themselves: the red light does not change their colours
shot_('wthumb',2.45,1.60,2.05,r=(0,-.08,-.25),glow=1.25);shot_('hall',2.50,.30,1.85,r=(0,.06,-.27),glow=1.35)      # the thumbnail of Wifies' film (credited in the description) and a room of the Matchbox
S.light('AREA',(1.55,.95,2.15),540,(1,.035,.02),.8,to=(.30,-.1,1.45));S.light('AREA',(-1.25,.95,2.05),760,(.04,.40,1.),.8,to=(.25,-.1,1.45));S.light('AREA',(-1.5,-2.2,2.2),46,(.62,.78,1.),1.0,to=(.25,-.2,1.5));S.light('AREA',(1.3,-1.9,.3),20,(1,.25,.12),.8,to=(.2,-.4,1.3))
b=Actor('Steve',(0,0,0),0);b.pose(pos=(.30,.05,0),yaw=-.05,bend=.18,lean=.05,head=(.20,.11,-.04),ra=(1.02,.06,-.35,.95),la=(.22,-.10,.15,.75),rl=(.1,-.06,0,.05),ll=(-.1,.06,0,.05))
for i,x in enumerate((-2,2)):                                                 # the Spark
    S.box('eye',(2.04*PX,.10*PX,1.04*PX),(x*PX,-4.06*PX,3.5*PX),S.mat('spark',col=(1,.12,.03),emit=11,emitcol=(1,.10,.02)),parent=b.neck);S.box('eyec',(.9*PX,.10*PX,.62*PX),(x*PX*(.86),-4.13*PX,3.5*PX),S.mat('core',col=(1,.8,.5),emit=16,emitcol=(1,.72,.38)),parent=b.neck)
S.light('POINT',(.28,-.55,1.62),2.4,(1,.12,.04),.06)
import prints as P
f=Actor('mb_Wifies',(0,0,0),0);f.pose(pos=(-2.15,2.2,-.36),yaw=.34,bend=.05,head=(.02,.10,.05),ra=(.10,.06,-.1,.35),la=(1.05,-.05,.1,.75),rl=(.05,-.05,0,.03),ll=(-.08,.05,0,.05))       # Wifies, further back
S.light('AREA',(-1.9,.5,1.7),46,(1,.95,.88),.8,to=(-2.15,2.2,1.1));S.light('AREA',(-2.9,2.95,1.9),120,(.10,.45,1.),.6,to=(-2.15,2.2,1.1))
S.plane('nm',.86,.86*9/36,(-2.13,2.17,1.68),S.mat('nm',P.game('Wifies',10),alpha=True,emit=1.5,closest=True))
s=.035;e=S.link(bpy.data.objects.new('e',None));e.location=(-.20,-.80,1.05);e.rotation_euler=(.30,.22,-.22);o=S.item('crossbow_standby',e,(0,0,0),(0,0,0),s);o.location=(-8*s+.2*16*s,0,8*s-.18*16*s-.5*s*8)
L=[q for q in S.sc.objects if q.type=='LIGHT' and q.data.color[0]>.9 and q.data.color[1]<.3];C=bpy.data.collections.new('spark')      # the red light falls on the Spark only
for q in list(b.root.children_recursive)+list(e.children_recursive):
    if q.type=='MESH': C.objects.link(q)
for q in L: q.light_linking.receiver_collection=C
cam((.02,-1.80,1.47),(.12,0,1.50),23,(.25,-.40,1.55),3.4,roll=.06)
if __name__=='__main__':
    o,w,h,n=sys.argv[1],*map(int,sys.argv[2:5]);draw(o,w,h,n);keep=set(b.root.children_recursive)|set(e.children_recursive)
    for q in S.sc.objects:
        if q.type=='MESH' and q not in keep: q.hide_render=True
    S.sc.render.film_transparent=True;S.sc.render.image_settings.color_mode='RGBA';draw(o[:-4]+'_m.png',w,h,2)
    for q in S.sc.objects:                                                    # and the recordings with the player: everything that stands before the title
        if q.type=='MESH': q.hide_render=q.name.startswith('wall')
    draw(o[:-4]+'_p.png',w,h,2)
