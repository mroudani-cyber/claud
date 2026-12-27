"""2b2t thumbnail: a hidden base alone at night, seen from above, found by a red beam
run: bv/bin/python found3d.py OUT [width] [samples]"""
import bpy,sys,math,random,numpy as np
from pathlib import Path
H=Path(__file__).resolve().parent;M=H.parent/'dream/assets/mc';out=sys.argv[1];W=int(sys.argv[2]) if len(sys.argv)>2 else 640;N=int(sys.argv[3]) if len(sys.argv)>3 else 48
from PIL import Image,ImageDraw
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';C=S.cycles;C.samples=N;C.use_denoising=True;S.render.film_transparent=True;C.max_bounces=4;C.volume_bounces=0;C.transparent_max_bounces=12;S.render.resolution_x=W;S.render.resolution_y=W*9//16;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.threads_mode='FIXED';S.render.threads=4
def mat(name,img=None,col=(1,1,1),emit=0,tint=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.95;b.inputs['Specular IOR Level'].default_value=.1
    if img:
        t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(img));t.interpolation='Linear' if emit else 'Closest';o=t.outputs['Color']
        if tint: x=n.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs['Factor'].default_value=1;x.inputs['B'].default_value=(*tint,1);n.links.new(o,x.inputs['A']);o=x.outputs['Result']
        if emit: b.inputs['Base Color'].default_value=(0,0,0,1);n.links.new(o,b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emit
        else: n.links.new(o,b.inputs['Base Color']);n.links.new(t.outputs['Alpha'],b.inputs['Alpha'])
    else: b.inputs['Base Color'].default_value=(*col,1)
    return m
def boxes(name,L,mats):
    """L: (x,y,z,sx,sy,sz,material,uv or None) cubes from the low corner; one mesh"""
    V,Fc,U,I=[],[],[],[]
    Q=((0,1,5,4,'f'),(2,3,7,6,'b'),(3,0,4,7,'l'),(1,2,6,5,'r'),(4,5,6,7,'t'),(3,2,1,0,'d'))
    for x,y,z,a,b,c,m,uv in L:
        k=len(V);V+=[(x,y,z),(x+a,y,z),(x+a,y+b,z),(x,y+b,z),(x,y,z+c),(x+a,y,z+c),(x+a,y+b,z+c),(x,y+b,z+c)]
        for *f,s in Q:
            Fc.append([k+j for j in f]);I.append(m)
            if uv: u0,v0,u1,v1=uv[s];U+=[(u0,v1),(u1,v1),(u1,v0),(u0,v0)]
            else:
                w=a if s in'fbtd' else b;h=c if s in'fblr' else b;U+=[(0,0),(w,0),(w,h),(0,h)]
    e=bpy.data.meshes.new(name);e.from_pydata(V,[],Fc);l=e.uv_layers.new();l.data.foreach_set('uv',np.array(U,np.float32).ravel());e.polygons.foreach_set('material_index',I)
    for m in mats: e.materials.append(m)
    o=bpy.data.objects.new(name,e);S.collection.objects.link(o);return o
r=random.Random(23);B=lambda n:M/f'block/{n}.png';BX,BY=0,19
def hz(x,y):
    d=math.hypot((x-BX)/15,(y-BY)/11);h=1.5*math.sin(x*.16+2)+1.3*math.sin(y*.15+x*.07)+.8*math.sin(x*.37+y*.29);h+=max(0,abs(x)-20)*.16+max(0,y-46)*.17+1.6*math.sin(x*.13+y*.07)*min(1,max(0,y-36)/12);return 0 if y<BY-4 and abs(x)<8+max(0,8-y)*.4 else math.floor(h*min(1,max(0,d-.55)*1.6))
G=[];RD={}
for x in range(-66,67):
    for y in range(-14,92):
        z=hz(x,y);road=abs(x-BX-.7*math.sin(y*.5))<=1.4 and y<BY-3;m=r.choice((2,3,3,4)) if road and r.random()<.85 else 0 if r.random()<.94 else 4;farm=5<=x<=10 and BY-5<=y<=BY;RD[x,y]=road or farm or (-6<=x<=4 and BY-1<=y<=BY+7)
        if farm: m=5
        G.append((x,y,z-1,1,1,1,m,None));G.append((x,y,z-9,1,1,8,1,None))
boxes('ground',G,[mat('gt',B('grass_block_top'),tint=(.24,.42,.20)),mat('dt',B('dirt')),mat('c1',B('cobblestone')),mat('c2',B('mossy_cobblestone')),mat('c3',B('gravel'),tint=(.7,.7,.7)),mat('c4',B('farmland_moist'))])
# plants: two crossed pictures each; those nearer than the words are drawn again as a layer of their own
def plants(name,L,img,tint=None):
    V,Fc,U=[],[],[]
    for x,y,z,h,t in L:
        for q in(.785+t,2.356+t):
            u,v=math.cos(q)*.68*h,math.sin(q)*.68*h;k=len(V);V+=[(x-u,y-v,z),(x+u,y+v,z),(x+u,y+v,z+h),(x-u,y-v,z+h)];Fc.append((k,k+1,k+2,k+3));U+=[(0,0),(1,0),(1,1),(0,1)]
    e=bpy.data.meshes.new(name);e.from_pydata(V,[],Fc);l=e.uv_layers.new();l.data.foreach_set('uv',np.array(U,np.float32).ravel());m=mat(name,B(img),tint=tint);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=0;e.materials.append(m);o=bpy.data.objects.new(name,e);S.collection.objects.link(o)

lm=mat('lamp',B('lantern'),emit=2.6);wood=mat('post',B('stripped_spruce_log'),tint=(.6,.5,.42))
def lamp(x,y,front):
    z=hz(math.floor(x),math.floor(y));t=lambda a,b,c,d:(a/16,1-b/16,c/16,1-d/16);sd=t(0,2,6,9);tp=t(0,9,6,15);boxes('Fpost' if front else 'post',[(x-.12,y-.12,z,.24,.24,1.5,0,None),(x-.19,y-.19,z+1.5,.38,.38,.09,0,None)],[wood])
    o=boxes('Flamp' if front else 'lamp',[(x-.19,y-.19,z+1.59,.38,.38,.44,0,dict(f=sd,b=sd,l=sd,r=sd,t=tp,d=tp)),(x-.12,y-.12,z+2.03,.24,.24,.12,0,dict(f=t(1,0,5,2),b=t(1,0,5,2),l=t(1,0,5,2),r=t(1,0,5,2),t=tp,d=tp))],[lm]);l=bpy.data.lights.new('w','POINT');l.energy=60;l.color=(1,.52,.18);l.shadow_soft_size=.2;q=bpy.data.objects.new('w',l);q.location=(x,y-.05,z+2.35);S.collection.objects.link(q)

# the house: stone foot, log posts, plank walls, stepped roof, windows with light behind
SX,SY=-5,BY;Wd,Dp,Hh=9,6,4;K=[];ms=[mat('h0',B('stone_bricks')),mat('h1',B('spruce_planks')),mat('h2',B('spruce_log')),mat('h3',B('dark_oak_planks'),tint=(.75,.7,.7)),mat('h4',B('mossy_stone_bricks')),mat('h5',B('oak_planks'))];win=mat('win',B('glass'),emit=0);glow=mat('glow',col=(0,0,0));gb=glow.node_tree.nodes['Principled BSDF'];gb.inputs['Emission Color'].default_value=(1,.50,.16,1);gb.inputs['Emission Strength'].default_value=3.2
Wn=[]
for i in range(Wd):
    for j in range(Dp):
        if 0<i<Wd-1 and 0<j<Dp-1: continue
        c=(i in(0,Wd-1)) and (j in(0,Dp-1))
        for k in range(Hh):
            u=(SX+i,SY+j,k)
            if j==0 and i==4 and k<2: continue
            if (j==0 and i in(1,2,6,7) or i in(0,Wd-1) and j in(2,3)) and k in(1,2): Wn.append((*u,));continue
            K.append((*u,1,1,1,2 if c else (r.choice((0,0,4)) if k==0 else 1),None))
for t in range(4):                                                      # roof, one step per block, with an overhang
    for i in range(-1,Wd+1): K.append((SX+i,SY-1+t,Hh+t-.0,1,1,1,3,None));K.append((SX+i,SY+Dp-t,Hh+t,1,1,1,3,None))
    for j in range(t,Dp-t):
        for i in(0,Wd-1): K.append((SX+i,SY+j,Hh+t,1,1,1,1,None))
for k in range(5): K.append((SX+Wd-2,SY+Dp-2,Hh+1+k,1,1,1,r.choice((0,4)),None))
boxes('house',K,ms);boxes('panes',[(x+.12,y+.45 if x not in(SX,SX+Wd-1) else y,z,1-.24,.1,1,0,None) if x not in(SX,SX+Wd-1) else (x+.45,y,z,.1,1,1,0,None) for x,y,z in Wn],[glow])
F_=[]                                                                    # window bars, sills, door
for x,y,z in Wn:
    if x not in(SX,SX+Wd-1): F_+=[(x+.45,y+.30,z,.1,.12,1,0,None),(x,y+.30,z+.45,1,.12,.1,0,None)]
F_+=[(SX+i,SY-.25,.82,2,.3,.18,0,None) for i in(1,6)];boxes('bars',F_,[mat('bar',B('dark_oak_planks'))])
dr=mat('door',B('spruce_door_bottom'));du=mat('door2',B('spruce_door_top'));boxes('door',[(SX+4,SY+.4,0,1,.18,1,0,None),(SX+4,SY+.4,1,1,.18,1,1,None)],[dr,du])
C_=[(SX-2,SY+1,0,1,1,1,0,None),(SX-2,SY+2,0,1,1,1,0,None),(SX-2,SY+1,1,1,1,1,0,None),(SX+Wd+0,SY+4,0,1,1,1,0,None)];boxes('barrels',C_,[mat('brl',B('barrel_side'))])
for q in range(4,12):                                                    # fence around the field
    for x,y in((q,BY-6),(q,BY+1)): F_=None
fn=[];X0,X1,Y0,Y1=4,11,BY-6,BY+1
for x in range(X0,X1+1):
    for y in(Y0,Y1): fn+=[(x+.38,y+.38,0,.24,.24,1,0,None)]+([(x+.6,y+.44,.35,.8,.12,.14,0,None),(x+.6,y+.44,.72,.8,.12,.14,0,None)] if x<X1 else [])
for y in range(Y0,Y1):
    for x in(X0,X1): fn+=[(x+.38,y+.38,0,.24,.24,1,0,None),(x+.44,y+.6,.35,.12,.8,.14,0,None),(x+.44,y+.6,.72,.12,.8,.14,0,None)]
boxes('fence',fn,[mat('fen',B('oak_planks'),tint=(.8,.75,.7))])
plants('wheat',[(x+.5,y+.5,0,.85,0) for x in range(5,11) for y in range(BY-5,BY+1)],'wheat_stage7')
gr='grass';kinds={gr:(.30,.52,.22),'fern':(.25,.46,.22),'poppy':None,'dandelion':None,'oxeye_daisy':None};Q={}
for x in range(-34,35):
    for y in range(-10,48):
        if RD.get((x,y)) or abs(x)<4 and y<9 or r.random()>.24: continue
        k=gr if r.random()<.78 else r.choice(list(kinds));Q.setdefault(k,[]).append((x+r.random(),y+r.random(),hz(x,y),r.uniform(.4,.85),r.random()))
for k,L in Q.items(): plants('p'+k,L,k,kinds[k])
T=[];log=mat('tl',B('spruce_log'));leaf=mat('tv',B('spruce_leaves'),tint=(.22,.40,.30))
def tree(x,y,h,R):
    z=hz(x,y);T.append((x,y,z-1,1,1,h*.8//1,0,None))
    for k in range(int(h*.72)):
        q=math.floor(R*(1-k/(h*.72))*(1 if k%3 else .62)+.6)
        for a in range(-q,q+1):
            for b in range(-q,q+1):
                if abs(a)+abs(b)<=q*1.45 and r.random()>.06: T.append((x+a,y+b,z-1+h*.32//1+k,1,1,1,1,None))
for x,y,h,R in((-23,20,14,4),(-13,27,14,3),(-25,30,17,4),(21,23,16,4),(15,30,13,3),(27,33,17,4),(-32,40,15,4),(34,44,15,4),(-8,40,11,3),(9,42,11,3),(-33,14,15,4),(33,18,15,4)): tree(x,y,h,R)
boxes('trees',T,[log,leaf])
LP=[(-2.4,BY-5,0),(2.6,BY-5,0),(-2.6,BY-10,0),(3.0,BY-10,0)]
for x,y,f in LP: lamp(x,y,f)
# the edges of the chunks, lying on the ground: the squares that were asked about
rd=bpy.data.materials.new('grid');rd.use_nodes=True;gn=rd.node_tree.nodes['Principled BSDF'];gn.inputs['Base Color'].default_value=(0,0,0,1);gn.inputs['Emission Color'].default_value=(1,.02,.015,1);gn.inputs['Emission Strength'].default_value=2.2
gl=[];c0=lambda v,o:(v-o)%12==0
for x in range(-60,61):
    for y in range(-10,88):
        z=hz(x,y)+.015
        if c0(x,-6): gl.append((x-.08,y,z,.16,1,.04,0,None));dz=hz(x,y+1)+.015-z;dz and gl.append((x-.05,y+.97,min(z,z+dz),.10,.05,abs(dz),0,None))
        if c0(y,BY-6): gl.append((x,y-.08,z,1,.16,.04,0,None));dz=hz(x+1,y)+.015-z;dz and gl.append((x+.97,y-.05,min(z,z+dz),.05,.10,abs(dz),0,None))
boxes('grid',gl,[rd])
E=bpy.data.objects.new('player',None);S.collection.objects.link(E)
P=1/16*1.9/2;sk=mat('s',H.parent/'dream/assets/mc/entity/steve.png')
def uv(u,v,w,h,d): q=lambda a,b,c,e:(a/64,1-b/64,c/64,1-e/64);return dict(b=q(u+d,v+d,u+d+w,v+d+h),f=q(u+2*d+w,v+d,u+2*d+2*w,v+d+h),r=q(u,v+d,u+d,v+d+h),l=q(u+d+w,v+d,u+2*d+w,v+d+h),t=q(u+d,v,u+d+w,v+d),d=q(u+d+w,v,u+d+2*w,v+d))
def part(n,x,y,z,w,h,d,u,v,rot=(0,0,0),piv=(0,0,0)):
    o=boxes(n,[((x-piv[0])*P,(y-piv[1])*P,(z-piv[2])*P,w*P,d*P,h*P,0,uv(u,v,w,h,d))],[sk]);o.parent=E;o.location=[p*P for p in piv];o.rotation_euler=[math.radians(a) for a in rot]

E.location=(0,8.6,hz(0,8));E.scale=(1.55,)*3
part('legL',-4,-2,0,4,12,4,16,48);part('legR',.05,-2,0,4,12,4,0,16);part('body',-4,-2,12,8,12,4,16,16);part('armL',-8,-2,12,4,12,4,32,48,(0,7,0),(-6,0,22));part('armR',4,-2,12,4,12,4,40,16,(0,-7,0),(6,0,22));part('head',-4,-4,24,8,8,8,0,0,(-10,0,8),(0,0,24))
def area(co,en,sz,loc,rot):
    l=bpy.data.lights.new('k','AREA');l.size=sz;l.energy=en;l.color=co;o=bpy.data.objects.new('k',l);o.location=loc;o.rotation_euler=[math.radians(a) for a in rot];o.visible_camera=False;S.collection.objects.link(o)
area((.36,.60,1),14000,34,(-22,14,34),(26,0,-60));area((.45,.68,1),9000,34,(10,66,30),(-58,0,0));area((1,.8,.6),110,5,(2,-1,9),(35,0,0))
l=bpy.data.lights.new('beam','SPOT');l.energy=230000;l.color=(1,.03,.02);l.spot_size=math.radians(24);l.spot_blend=.6;o=bpy.data.objects.new('beam',l);o.location=(-.5,BY+2.5,46);S.collection.objects.link(o)
l=bpy.data.lights.new('in','POINT');l.energy=380;l.color=(1,.50,.17);l.shadow_soft_size=1;o=bpy.data.objects.new('in',l);o.location=(-.5,BY-1.3,2.2);S.collection.objects.link(o)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.014,.040,.075,1)
c=bpy.data.cameras.new('c');c.lens=30;o=bpy.data.objects.new('c',c);S.collection.objects.link(o);S.camera=o;o.location=(0,-15,9.6);o.rotation_euler=(math.radians(85.5),0,0)
S.render.filepath=out+'_scene.png';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.image_settings.color_depth='16';bpy.ops.render.render(write_still=True)
from bpy_extras.object_utils import world_to_camera_view as wv;from mathutils import Vector
p=[wv(S,o,Vector(q)) for q in((-.5,BY-1,0),(6,BY-1,0))];Path(out+'_lamps.txt').write_text('\n'.join('%f %f %f'%(q.x,1-q.y,1/q.z) for q in [wv(S,o,Vector((x,y,hz(math.floor(x),math.floor(y))+1.8))) for x,y,f in LP]));Path(out+'_clock.txt').write_text(f'{p[0].x} {1-p[0].y} {p[1].x-p[0].x}')
m=bpy.data.materials.new('z');m.use_nodes=True;n=m.node_tree;n.nodes.clear();a=n.nodes.new('ShaderNodeCameraData');e=n.nodes.new('ShaderNodeEmission');q=n.nodes.new('ShaderNodeOutputMaterial');d=n.nodes.new('ShaderNodeMath');d.operation='DIVIDE';d.inputs[1].default_value=60;n.links.new(a.outputs['View Distance'],d.inputs[0]);n.links.new(d.outputs[0],e.inputs['Color']);n.links.new(e.outputs[0],q.inputs['Surface'])
bpy.context.view_layer.material_override=m;C.samples=4;C.use_denoising=False;S.view_settings.view_transform='Raw';S.view_settings.look='None';S.render.filepath=out+'_far.png';bpy.ops.render.render(write_still=True)
for nm,keep in(('_front',('house','bars','door','panes','grid')),('_who',())):                 # what stands before the word: house and player
    for q in S.objects:
        if q.type=='MESH' and q.parent!=E and (q.name not in keep or nm=='_who' or q.name=='grid'): q.hide_render=True
    S.render.filepath=out+nm+'.png';bpy.ops.render.render(write_still=True)
