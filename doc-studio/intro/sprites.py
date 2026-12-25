"""paper cut-outs for the flat chapter: every player, eight steps of a run"""
import sys,math;sys.path.insert(0,'.')
import sets as Q,bpy
from sets import *
import cam as C
sc=Q.reset();O=A/'spr';O.mkdir(exist_ok=True);world((.62,.66,.75),(.5,.48,.46),1.0);light('SUN',(0,0,5),3.6,(1,.94,.86),.05,rot=(math.radians(48),0,math.radians(35)))
c=link(bpy.data.objects.new('c',bpy.data.cameras.new('c')));c.data.type='ORTHO';c.data.ortho_scale=2.7;c.location=(0,-9,2.1);c.rotation_euler=(math.radians(82.5),0,0);sc.camera=c
r=sc.render;r.engine='CYCLES';sc.cycles.samples=12;r.film_transparent=True;r.resolution_x=r.resolution_y=460;r.image_settings.color_mode='RGBA';sc.view_settings.view_transform='Standard'
for n in(sys.argv[1:] or ['Dream','GeorgeNotFound','Sapnap','BadBoyHalo','Antfrost','awesamdude']):
    if (O/f'{n}_7.png').exists():continue
    h=n!='Dream';J=player(n,(0,0,0),.80 if h else .52,**(dict(armor=True,hold='iron_axe',arm=(-1.12,0,0),d=(0,-1,.62),blade=(0,-.5,-.9)) if h else {}))
    for k in range(8):
        w=k/8*2*math.pi;s=math.sin(w);J['rl'].rotation_euler=(-s*1.0,0,0);J['ll'].rotation_euler=(s*1.0,0,0);J['la'].rotation_euler=(-s*(.95 if h else .2),0,0)
        J['ra'].rotation_euler=(-1.12+.12*s,0,0) if h else (s*.2,0,0);J['hip'].rotation_euler=(.17,0,.06*s);J['root'].location.z=.08*abs(math.cos(w))
        r.filepath=str(O/f'{n}_{k}.png');bpy.ops.render.render(write_still=True)
    for o in list(J['root'].children_recursive)+[J['root']]:bpy.data.objects.remove(o)
