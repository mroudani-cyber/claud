import bpy,math,random,numpy as np
from mathutils import Vector,Matrix
from pathlib import Path
import cam as C
H=Path(__file__).parent;A=H/'assets';MC=H.parent/'dream/assets/mc';ART=A/'art'
sc=None
def reset():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;M.clear();return sc
def link(o): sc.collection.objects.link(o);return o
def img(p,cs='sRGB'):
    i=bpy.data.images.load(str(p),check_existing=True);i.colorspace_settings.name=cs;return i
M={}
def mat(name,tex=None,tint=None,rough=.9,metal=0,spec=.2,emit=0,alpha=False,closest=True,col=(.8,.8,.8),nor=None,rgh=None,scale=None,fog=None,coat=0,bump=.6,emitcol=None,uvmap=None,trans=0):
    if name in M:return M[name]
    m=M[name]=bpy.data.materials.new(name);m.use_nodes=True;N=m.node_tree.nodes;K=m.node_tree.links;b=N['Principled BSDF'];out=N['Material Output']
    b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Specular IOR Level'].default_value=spec;b.inputs['Coat Weight'].default_value=coat;b.inputs['Base Color'].default_value=(*col,1);b.inputs['Transmission Weight'].default_value=trans
    vec=None
    if scale:
        tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(scale if isinstance(scale,tuple) else (scale,)*3);K.new(tc.outputs['UV'],mp.inputs[0]);vec=mp.outputs[0]
    src=None
    if tex:
        t=N.new('ShaderNodeTexImage');t.image=img(tex);t.interpolation='Closest' if closest else 'Cubic';src=t.outputs[0]
        if vec:K.new(vec,t.inputs[0])
        if tint:
            x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;K.new(src,x.inputs[6]);x.inputs[7].default_value=(*tint,1);src=x.outputs[2]
        K.new(src,b.inputs['Base Color'])
        if alpha:K.new(t.outputs[1],b.inputs['Alpha'])
        if emit:K.new(src,b.inputs['Emission Color'])
    if emit:
        b.inputs['Emission Strength'].default_value=emit
        if not tex or emitcol:b.inputs['Emission Color'].default_value=(*(emitcol or col),1)
    if nor:
        t=N.new('ShaderNodeTexImage');t.image=img(nor,'Non-Color');n=N.new('ShaderNodeNormalMap');n.inputs[0].default_value=bump;K.new(t.outputs[0],n.inputs[1]);K.new(n.outputs[0],b.inputs['Normal'])
        if vec:K.new(vec,t.inputs[0])
    if rgh:
        t=N.new('ShaderNodeTexImage');t.image=img(rgh,'Non-Color');K.new(t.outputs[0],b.inputs['Roughness'])
        if vec:K.new(vec,t.inputs[0])
    if fog:                                   # aerial haze: far things melt into the sky colour
        d,c,mx=fog;cd=N.new('ShaderNodeCameraData');mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=d*.35;mr.inputs[2].default_value=d*2.2;mr.inputs[4].default_value=mx;K.new(cd.outputs['View Distance'],mr.inputs[0])
        e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);s=N.new('ShaderNodeMixShader');K.new(mr.outputs[0],s.inputs[0]);K.new(b.outputs[0],s.inputs[1]);K.new(e.outputs[0],s.inputs[2])
        if alpha:
            tr=N.new('ShaderNodeBsdfTransparent');s2=N.new('ShaderNodeMixShader');im=[n for n in N if n.type=='TEX_IMAGE'][0];K.new(im.outputs[1],s2.inputs[0]);K.new(tr.outputs[0],s2.inputs[1]);K.new(s.outputs[0],s2.inputs[2]);b.inputs['Alpha'].default_value=1
            for l in list(K):
                if l.to_socket==b.inputs['Alpha']:K.remove(l)
            s=s2
        K.new(s.outputs[0],out.inputs[0])
    return m
def mesh(name,V,F,UV,mats,mi=None,parent=None):
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);u=me.uv_layers.new();u.data.foreach_set('uv',np.asarray(UV,np.float32).ravel())
    for m in mats:me.materials.append(m)
    if mi is not None:me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    me.update();o=link(bpy.data.objects.new(name,me));o.parent=parent;return o
def box(name,size,loc,m,bevel=.0,rot=(0,0,0),parent=None):
    x,y,z=[s/2 for s in size];V=[(sx*x,sy*y,sz*z) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)];F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh(name,V,F,[(0,0),(0,1),(1,1),(1,0)]*6,[m],parent=parent);o.location=loc;o.rotation_euler=rot
    if bevel:q=o.modifiers.new('b','BEVEL');q.width=bevel;q.segments=3
    return o
def plane(name,w,h,loc,m,rot=(math.pi/2,0,0),curl=0,seg=1,parent=None,seed=0):
    """vertical card facing the camera (-Y); curl lifts the free edges like real paper"""
    n=seg;V=[];U=[];R=random.Random(seed);k=[R.uniform(.4,1) for _ in range(4)]
    for j in range(n+1):
        for i in range(n+1):
            u,v=i/n,j/n;z=curl*(k[0]*max(0,u-.72)**2*(1-v)*9+k[1]*max(0,.28-u)**2*(1-v)*9+k[2]*(1-v)**3*.5+k[3]*.12*math.sin(u*5+seed));V.append(((u-.5)*w,(v-.5)*h,z));U.append((u,v))
    F=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]
    o=mesh(name,V,F,[U[i] for f in F for i in f],[m],parent=parent);o.location=loc;o.rotation_euler=rot
    if n>1:
        for p in o.data.polygons:p.use_smooth=True
    return o
def light(kind,loc,energy,col=(1,1,1),size=1,rot=None,to=None,spot=None,blend=.4,sy=None):
    l=bpy.data.lights.new('l',kind);l.energy=energy;l.color=col
    if kind=='AREA':
        l.size=size
        if sy:l.shape='RECTANGLE';l.size_y=sy
    elif kind=='SUN':l.angle=size
    else:l.shadow_soft_size=size
    if kind=='SPOT':l.spot_size=spot;l.spot_blend=blend
    o=link(bpy.data.objects.new('l',l));o.location=loc
    if to is not None:o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    elif rot:o.rotation_euler=rot
    return o
def model(n,loc,rot=0,scale=1,rx=0,ry=0):
    b=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(A/'m'/n/(n+'.gltf')));e=link(bpy.data.objects.new(n,None))
    for o in [x for x in bpy.data.objects if x not in b and x!=e]:
        if o.parent is None:o.parent=e
    e.location=loc;e.rotation_euler=(rx,ry,rot);e.scale=(scale,)*3;return e
def world(top,bottom,strength=1,mid=None):
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;N=w.node_tree.nodes;K=w.node_tree.links;t=N.new('ShaderNodeTexCoord');s=N.new('ShaderNodeSeparateXYZ');r=N.new('ShaderNodeValToRGB');m=N.new('ShaderNodeMapRange');m.inputs[1].default_value=-.15;m.inputs[2].default_value=.7
    K.new(t.outputs['Generated'],s.inputs[0]);K.new(s.outputs[2],m.inputs[0]);K.new(m.outputs[0],r.inputs[0]);r.color_ramp.elements[0].color=(*bottom,1);r.color_ramp.elements[1].color=(*top,1)
    if mid:e=r.color_ramp.elements.new(mid[0]);e.color=(*mid[1],1)
    b=N['Background'];K.new(r.outputs[0],b.inputs[0]);b.inputs[1].default_value=strength
# ---------------------------------------------------------------- blocks
B=lambda n:MC/f'block/{n}.png'
GT=(.30,.62,.16);LT=(.17,.42,.09)
def firstframe(n):
    """animated textures are strips: keep the first tile"""
    import cv2;p=ART/f'{n}.png'
    if not p.exists():
        i=cv2.imread(str(B(n)),-1);cv2.imwrite(str(p),i[:i.shape[1]])
    return p
def faces(k,fog):
    s=lambda n,**q:mat(n+str(q.get('tint',''))+str(fog),B(n),fog=fog,**q)
    return {'grass':lambda:(s('grass_block_top',tint=GT),s('grass_block_side'),s('dirt')),'dirt':lambda:(s('dirt'),)*3,'coarse':lambda:(s('coarse_dirt'),)*3,'log':lambda:(s('oak_log_top'),s('oak_log'),s('oak_log_top')),'dlog':lambda:(s('dark_oak_log_top'),s('dark_oak_log'),s('dark_oak_log_top')),'leaf':lambda:(s('oak_leaves',tint=LT,alpha=True),)*3,'stone':lambda:(s('stone'),)*3,'cob':lambda:(s('cobblestone'),)*3,'plank':lambda:(s('oak_planks'),)*3,'sand':lambda:(s('sand'),)*3,
     'nether':lambda:(s('netherrack'),)*3,'basalt':lambda:(s('basalt_top'),s('basalt_side'),s('basalt_top')),'black':lambda:(s('blackstone'),)*3,'glow':lambda:(mat('glowb',B('glowstone'),emit=1.5,fog=fog),)*3,'brick':lambda:(s('nether_bricks'),)*3,'path':lambda:(s('grass_path_top'),s('grass_path_side'),s('dirt')),
     'lava':lambda:(mat('lavab',firstframe('lava_still'),emit=5.5,fog=fog),)*3,'water':lambda:(mat('waterb',firstframe('water_still'),tint=(.12,.3,.75),rough=.08,spec=.7,fog=fog),)*3,'cloud':lambda:(mat('cloud',col=(1,1,1),emit=.75,rough=1),)*3}[k]()
DIR=[((0,0,1),[(0,0,1),(1,0,1),(1,1,1),(0,1,1)],0),((0,0,-1),[(0,1,0),(1,1,0),(1,0,0),(0,0,0)],2),((0,-1,0),[(0,0,0),(1,0,0),(1,0,1),(0,0,1)],1),((0,1,0),[(1,1,0),(0,1,0),(0,1,1),(1,1,1)],1),((-1,0,0),[(0,1,0),(0,0,0),(0,0,1),(0,1,1)],1),((1,0,0),[(1,0,0),(1,1,0),(1,1,1),(1,0,1)],1)]
def voxels(name,Bk,fog=None,scale=1,parent=None):
    V=[];F=[];U=[];I=[];ms=[];ix={}
    for (x,y,z),k in Bk.items():
        tri=faces(k,fog)
        for (dx,dy,dz),q,w in DIR:
            n=Bk.get((x+dx,y+dy,z+dz))
            if n is not None and (n!='leaf' or k=='leaf') and (n!='water' or k=='water'):continue
            m=tri[w];j=ix.setdefault(m.name,len(ix))
            if j==len(ms):ms.append(m)
            b=len(V);V+=[((x+a)*scale,(y+c)*scale,(z+e)*scale) for a,c,e in q];F.append((b,b+1,b+2,b+3));U+=[(0,0),(1,0),(1,1),(0,1)];I.append(j)
    return mesh(name,V,F,U,ms,I,parent)
def plants(name,P,fog=None,parent=None):
    V=[];F=[];U=[];I=[];ms=[];ix={}
    for x,y,z,n,t in P:
        m=mat(n+'pl'+str(fog),B(n),tint=t,alpha=True,fog=fog);j=ix.setdefault(m.name,len(ix))
        if j==len(ms):ms.append(m)
        for a,b_ in(((.15,.15),(.85,.85)),((.15,.85),(.85,.15))):
            b=len(V);V+=[(x+a[0],y+a[1],z),(x+b_[0],y+b_[1],z),(x+b_[0],y+b_[1],z+1),(x+a[0],y+a[1],z+1)];F.append((b,b+1,b+2,b+3));U+=[(0,0),(1,0),(1,1),(0,1)];I.append(j)
    return mesh(name,V,F,U,ms,I,parent)
def tree(Bk,x,y,z,h=5,log='log',r=2,seed=0):
    R=random.Random(seed)
    for i in range(h):Bk[x,y,z+i]=log
    for dz in range(-2,2):
        q=r if dz<0 else r-1
        for dx in range(-q,q+1):
            for dy in range(-q,q+1):
                if abs(dx)==q and abs(dy)==q and (dz>=0 or R.random()<.5):continue
                Bk.setdefault((x+dx,y+dy,z+h+dz),'leaf')
# ---------------------------------------------------------------- characters (1 unit = 1 block, 32 px tall = 1.8)
PX=1.8/32
def part(tex,uv,size,m,parent,loc,off=(0,0,0),grow=0,sz=64):
    """loc = pivot, off = box centre from the pivot, in pixels"""
    w,h,d=size;u,v=uv;x,y,z=[(s+grow)/2*PX for s in(w,d,h)];ox,oy,oz=[q*PX for q in off]
    Vx=lambda X,Y,Z:(ox+X*x,oy+Y*y,oz+Z*z)
    R={'f':([(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)],(u+d,v+d,w,h)),'b':([(1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)],(u+2*d+w,v+d,w,h)),'l':([(-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1)],(u,v+d,d,h)),'r':([(1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)],(u+d+w,v+d,d,h)),'t':([(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],(u+d,v,w,d)),'o':([(-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)],(u+d+w,v,w,d))}
    V=[];F=[];U=[]
    for q,(a,b,c,e) in R.values():
        n=len(V);V+=[Vx(*p) for p in q];F.append((n,n+1,n+2,n+3));U+=[(a/sz,1-(b+e)/sz),((a+c)/sz,1-(b+e)/sz),((a+c)/sz,1-b/sz),(a/sz,1-b/sz)] if sz else [(0,0),(1,0),(1,1),(0,1)]
    o=mesh('part',V,F,U,[m],parent=parent);o.location=[q*PX for q in loc];return o
def item(n,parent,loc,rot,s=.06):
    import cv2
    im=cv2.imread(str(MC/f'item/{n}.png'),-1);h,w=im.shape[:2];V=[];F=[];U=[];a=im[:,:,3]>40
    for y in range(h):
        for x in range(w):
            if not a[y,x]:continue
            uv=((x+.5)/w,1-(y+.5)/h);X,Z=x-w*.2,h*.82-y
            for d,q,_ in DIR:
                if d[1]==0:
                    nx,ny=x+d[0],y-d[2]
                    if 0<=nx<w and 0<=ny<h and a[ny,nx]:continue
                b=len(V);V+=[((X+i)*s,(j-.5)*s,(Z+k-1)*s) for i,j,k in q];F.append((b,b+1,b+2,b+3));U+=[uv]*4
    o=mesh(n,V,F,U,[mat(n,MC/f'item/{n}.png',rough=.45,spec=.5)],parent=parent);o.location=[q*PX for q in loc];o.rotation_euler=rot;return o
def player(skin,loc,rot=0,scale=1,armor=False,hold=None,pose=(0,0,0,0),lean=0,head=(0,0),emis=0,slim=False,hr=(1.35,-.6,math.pi/2)):
    """pose = right arm, left arm, right leg, left leg (radians, + swings forward)"""
    root=link(bpy.data.objects.new('p',None));root.location=loc;root.rotation_euler=(0,0,rot);root.scale=(scale,)*3
    hip=link(bpy.data.objects.new('hip',None));hip.parent=root;hip.location=(0,0,12*PX);hip.rotation_euler=(lean,0,0)
    m=mat('skin'+Path(skin).stem+str(emis),skin,rough=.65,spec=.25,emit=emis);J={'root':root,'hip':hip}
    aw=3 if slim else 4
    J['head']=part(skin,(0,0),(8,8,8),m,hip,(0,0,12),(0,0,4));J['head'].rotation_euler=(head[0],0,head[1])
    J['body']=part(skin,(16,16),(8,12,4),m,hip,(0,0,0),(0,0,6))
    J['ra']=part(skin,(40,16),(aw,12,4),m,hip,(-4-aw/2,0,10),(0,0,-4));J['la']=part(skin,(32,48),(aw,12,4),m,hip,(4+aw/2,0,10),(0,0,-4))
    J['rl']=part(skin,(0,16),(4,12,4),m,root,(-2,0,12),(0,0,-6));J['ll']=part(skin,(16,48),(4,12,4),m,root,(2,0,12),(0,0,-6))
    if armor:
        k=mat('iron',B('iron_block'),rough=.38,metal=.55,spec=.6,tint=(.86,.88,.9));P=lambda s,p,l,o,g:part(None,(0,0),s,k,p,l,o,g,0)
        P((8,8,8),J['head'],(0,0,0),(0,.75,4.2),1.3);P((9.2,3,1.2),J['head'],(0,0,0),(0,-4.2,7),.4)
        for sx in(-1,1):P((1.6,8,1.4),J['head'],(0,0,0),(sx*4,-4.1,4),.1)
        P((8,12,4),hip,(0,0,0),(0,0,6),1.5)
        for a in('ra','la'):P((aw,6,4),J[a],(0,0,0),(0,0,-.6),1.6)
        for l in('rl','ll'):P((4,7,4),J[l],(0,0,0),(0,0,-3),.9);P((4,5,4),J[l],(0,0,0),(0,0,-10),1.5)
    if hold:item(hold,J['ra'],(0,-1.5,-9),hr)
    for n,a in zip(('ra','la','rl','ll'),pose):J[n].rotation_euler=(-a,0,0)
    return J
