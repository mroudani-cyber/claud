"""thumbnail as one lit scene: a huge clock behind a dark block forest, one player in front of it
run: bv/bin/python thumb3d.py OUT [width] [samples]"""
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
r=random.Random(11);CX,CY,CZ,CR=3.2,46,15.9,11.8;PX=.02
ground=mat('g',M/'block/grass_block_top.png',tint=(.30,.55,.22));dirt=mat('d',M/'block/dirt.png');log=mat('l',M/'block/spruce_log.png' if (M/'block/spruce_log.png').exists() else M/'block/oak_log.png');leaf=mat('v',M/'block/spruce_leaves.png',tint=(.25,.42,.30))
def hz(x,y):
    h=.9*math.sin(x*.21+1)+.7*math.sin(y*.17+x*.09);h+=max(0,abs(x-1)-6)*.34;h+=-max(0,y-12)*.10;d=math.hypot((x-.2)/14.5,(y-10)/8.5);h=h*min(1,d)
    if d<1: return 2+(d<.80)
    return math.floor(h)
G=[];RD={}
for x in range(-34,38):
    for y in range(-6,42):
        z=hz(x,y);road=abs(x-.0-.5*math.sin(y*.55))<=1.6 and y<15;m=(r.choice((2,3,3,4,5)) if r.random()<.86 else 0) if road else (0 if r.random()<.93 else 5);G.append((x,y,z-1,1,1,1,m,None));RD[x,y]=road and m;G.append((x,y,z-7,1,1,6,1,None))
B=lambda n:M/f'block/{n}.png'
boxes('ground',G,[ground,dirt]+[mat(n,B(n),tint=t) for n,t in(('cobblestone',(.8,.8,.8)),('mossy_cobblestone',(.75,.8,.7)),('gravel',(.6,.6,.6)),('podzol_top',(.55,.6,.45)))])
T=[]
def tree(x,y,h,R):
    z=hz(x,y);T.append((x,y,z-1,1,1,h*.8//1,0,None))
    for k in range(int(h*.72)):
        q=R*(1-k/(h*.72))*(1 if k%3 else .62)+.6;q=math.floor(q)
        for a in range(-q,q+1):
            for b in range(-q,q+1):
                if abs(a)+abs(b)<=q*1.45 and r.random()>.06: T.append((x+a,y+b,z-1+h*.32//1+k,1,1,1,1,None))
for x,y,h,R in((-10,4,17,4),(-13,8,23,5),(-8,16,15,3),(-17,16,24,5),(-13,25,20,4),(-22,26,27,5),(12,2,18,4),(17,8,24,5),(14,17,14,3),(22,18,24,5),(20,28,18,4),(-9,33,10,3),(28,30,24,5),(-28,18,30,6),(11,34,9,3)): tree(x,y,h,R)
boxes('trees',T,[log,leaf])
# plants: two crossed pictures each; those nearer than the words are drawn again as a layer of their own
def plants(name,L,img,tint=None):
    V,Fc,U=[],[],[]
    for x,y,z,h,t in L:
        for q in(.785+t,2.356+t):
            u,v=math.cos(q)*.68*h,math.sin(q)*.68*h;k=len(V);V+=[(x-u,y-v,z),(x+u,y+v,z),(x+u,y+v,z+h),(x-u,y-v,z+h)];Fc.append((k,k+1,k+2,k+3));U+=[(0,0),(1,0),(1,1),(0,1)]
    e=bpy.data.meshes.new(name);e.from_pydata(V,[],Fc);l=e.uv_layers.new();l.data.foreach_set('uv',np.array(U,np.float32).ravel());m=mat(name,B(img),tint=tint);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=0;e.materials.append(m);o=bpy.data.objects.new(name,e);S.collection.objects.link(o)
gr='short_grass' if B('short_grass').exists() else 'grass';kinds={k:v for k,v in {gr:(.34,.62,.24),'fern':(.28,.55,.25),'poppy':None,'dandelion':None,'azure_bluet':None,'oxeye_daisy':None}.items() if B(k).exists()}
Q={}
for x in range(-20,24):
    for y in range(-1,30):
        if RD.get((x,y)): continue
        n=2 if y<13 else 1
        for _ in range(n):
            if r.random()<(.30 if y<9 else .42):
                k=gr if r.random()<.72 else r.choice(list(kinds));yy=y+r.random();f='F' if yy<8.1 else 'N'
                if f=='F' and yy<2.2 and -3<x<4: continue
                Q.setdefault((f,k),[]).append((x+r.random(),yy,hz(x,y),(r.uniform(.26,.46) if f=='F' else r.uniform(.45,.85)) if k in(gr,'fern') else (.42 if f=='F' else .6),r.random()))
for (f,k),L in Q.items(): plants(f+k,L,k,kinds[k])
# lanterns on posts
lm=mat('lamp',B('lantern'),emit=2.6);wood=mat('post',B('stripped_spruce_log'),tint=(.6,.5,.42))
def lamp(x,y,front):
    z=hz(math.floor(x),math.floor(y));t=lambda a,b,c,d:(a/16,1-b/16,c/16,1-d/16);sd=t(0,2,6,9);tp=t(0,9,6,15);boxes('Fpost' if front else 'post',[(x-.12,y-.12,z,.24,.24,1.5,0,None),(x-.19,y-.19,z+1.5,.38,.38,.09,0,None)],[wood])
    o=boxes('Flamp' if front else 'lamp',[(x-.19,y-.19,z+1.59,.38,.38,.44,0,dict(f=sd,b=sd,l=sd,r=sd,t=tp,d=tp)),(x-.12,y-.12,z+2.03,.24,.24,.12,0,dict(f=t(1,0,5,2),b=t(1,0,5,2),l=t(1,0,5,2),r=t(1,0,5,2),t=tp,d=tp))],[lm]);l=bpy.data.lights.new('w','POINT');l.energy=60;l.color=(1,.52,.18);l.shadow_soft_size=.2;q=bpy.data.objects.new('w',l);q.location=(x,y-.05,z+2.35);S.collection.objects.link(q)
LP=[(-4.6,10.5,0),(5.6,11,0),(-6.4,17,0),(7.6,18,0),(-3.4,24,0)]
for x,y,f in LP: lamp(x,y,f)
# the player, from behind, with the real skin
P=1/16*1.9/2;sk=mat('s',H.parent/'dream/assets/mc/entity/steve.png')
def uv(u,v,w,h,d): q=lambda a,b,c,e:(a/64,1-b/64,c/64,1-e/64);return dict(b=q(u+d,v+d,u+d+w,v+d+h),f=q(u+2*d+w,v+d,u+2*d+2*w,v+d+h),r=q(u,v+d,u+d,v+d+h),l=q(u+d+w,v+d,u+2*d+w,v+d+h),t=q(u+d,v,u+d+w,v+d),d=q(u+d+w,v,u+d+2*w,v+d))
px,py=PX,8.5;pz=hz(0,8);E=bpy.data.objects.new('player',None);S.collection.objects.link(E);E.location=(px,py,pz);E.scale=(1.72,)*3
def part(n,x,y,z,w,h,d,u,v,rot=(0,0,0),piv=(0,0,0)):
    o=boxes(n,[((x-piv[0])*P,(y-piv[1])*P,(z-piv[2])*P,w*P,d*P,h*P,0,uv(u,v,w,h,d))],[sk]);o.parent=E;o.location=[p*P for p in piv];o.rotation_euler=[math.radians(a) for a in rot]
part('legL',-4,-2,0,4,12,4,16,48,(0,0,0));part('legR',.05,-2,0,4,12,4,0,16);part('body',-4,-2,12,8,12,4,16,16);part('armL',-8,-2,12,4,12,4,32,48,(0,9,0),(-6,0,22));part('armR',4,-2,12,4,12,4,40,16,(0,-9,0),(6,0,22));part('head',-4,-4,24,8,8,8,0,0,(6,0,-14),(0,0,24))
# light from where the clock hangs (the clock itself is laid in by thumbnail.py)
for v,(ax,co,en,sz) in enumerate((((CX,CY-1.5,CZ),(1,.70,.36),70000,14),)):
    l=bpy.data.lights.new('k','AREA');l.shape='DISK';l.size=sz;l.energy=en;l.color=co;o=bpy.data.objects.new('k',l);o.location=ax;o.rotation_euler=(math.radians(90),0,math.pi);o.visible_camera=False;S.collection.objects.link(o)
    o.rotation_euler=(math.radians(-90),0,0)
l=bpy.data.lights.new('h','AREA');l.size=5;l.energy=130;l.color=(1,.80,.55);o=bpy.data.objects.new('h',l);o.location=(1,-2.5,8.5);o.rotation_euler=(math.radians(32),0,0);S.collection.objects.link(o)
l=bpy.data.lights.new('f','AREA');l.size=14;l.energy=560;l.color=(.40,.70,1);o=bpy.data.objects.new('f',l);o.location=(-9,-9,14);o.rotation_euler=(math.radians(50),0,math.radians(-38));S.collection.objects.link(o)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.045,.085,1);w.node_tree.nodes['Background'].inputs[1].default_value=1
c=bpy.data.cameras.new('c');c.lens=30;o=bpy.data.objects.new('c',c);S.collection.objects.link(o);S.camera=o;o.location=(1.1,-4.2,5.0);o.rotation_euler=(math.radians(97),0,math.radians(-1))
S.render.filepath=out+'_scene.png';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.image_settings.color_depth='16';bpy.ops.render.render(write_still=True)
from bpy_extras.object_utils import world_to_camera_view as wv;from mathutils import Vector
p=[wv(S,o,Vector(q)) for q in((CX,CY,CZ),(CX+CR,CY,CZ))];Path(out+'_lamps.txt').write_text('\n'.join('%f %f %f'%(q.x,1-q.y,1/q.z) for q in [wv(S,o,Vector((x,y,hz(math.floor(x),math.floor(y))+1.8))) for x,y,f in LP]));Path(out+'_clock.txt').write_text(f'{p[0].x} {1-p[0].y} {p[1].x-p[0].x}')
m=bpy.data.materials.new('z');m.use_nodes=True;n=m.node_tree;n.nodes.clear();a=n.nodes.new('ShaderNodeCameraData');e=n.nodes.new('ShaderNodeEmission');q=n.nodes.new('ShaderNodeOutputMaterial');d=n.nodes.new('ShaderNodeMath');d.operation='DIVIDE';d.inputs[1].default_value=60;n.links.new(a.outputs['View Distance'],d.inputs[0]);n.links.new(d.outputs[0],e.inputs['Color']);n.links.new(e.outputs[0],q.inputs['Surface'])
bpy.context.view_layer.material_override=m;C.samples=4;C.use_denoising=False;S.view_settings.view_transform='Raw';S.view_settings.look='None';S.render.filepath=out+'_far.png';bpy.ops.render.render(write_still=True)
for q in S.objects:
    if q.type=='MESH' and q.parent!=E and q.name[0]!='F': q.hide_render=True
S.render.filepath=out+'_front.png';bpy.ops.render.render(write_still=True)
for q in S.objects:
    if q.type=='MESH' and q.name[0]=='F': q.hide_render=True
S.render.filepath=out+'_who.png';bpy.ops.render.render(write_still=True)
