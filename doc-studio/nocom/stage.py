"""what every scene of the film shares: the set, the light, the camera, the look.  One process draws one scene."""
import sys,os,math,time;from pathlib import Path
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H.parent/'intro'),str(H)]
import bpy,numpy as np,sets as S,castle as K
from bricks import *
from bricks import _h,_dir
from rig import Actor,PX
from mathutils import Vector
FPS=int(os.environ.get('NC_FPS',24));TAU=math.tau;PI=math.pi
clamp=lambda x,a=0.,b=1.:min(max(x,a),b);lerp=lambda a,b,q:a+(b-a)*q;seg=lambda t,a,b:clamp((t-a)/(b-a));smooth=lambda q:q*q*(3-2*q);out=lambda q,p=3:1-(1-q)**p
def back(q,s=1.4): q=clamp(q)-1;return q*q*((s+1)*q+s)+1                       # goes a little too far, then settles
def track(t,*K_,ease=None):
    """keys (time, value or tuple); each move arrives with weight"""
    e=ease or smooth
    if t<=K_[0][0]: return K_[0][1]
    for (a,x),(b,y) in zip(K_,K_[1:]):
        if t<b: q=e((t-a)/(b-a));return tuple(lerp(m,n,q) for m,n in zip(x,y)) if isinstance(x,tuple) else lerp(x,y,q)
    return K_[-1][1]
def wob(t,s=0,f=.5,a=1.): return a*(math.sin(t*f*TAU+s)+.5*math.sin(t*f*TAU*2.17+s*3.1)+.25*math.sin(t*f*TAU*4.3+s*1.7))/1.75
def blink(t,s=0,every=3.1):
    s=int(s*10);k=math.floor(t/every);c=(k+.35+.5*_h(k,s,7))*every;d=t-c;return clamp(1-abs(d-.07)/.07) if 0<=d<.14 else 0.
def start(exposure=0.,look='AgX - Medium High Contrast',vol=0.,volcol=(1,.86,.7),top=(.02,.02,.03),bottom=(.01,.01,.012),mid=None,strength=1.):
    S.reset();sc=S.sc=bpy.context.scene;S.world(top,bottom,strength,mid);r=sc.render;r.engine='BLENDER_EEVEE';e=sc.eevee
    for k,v in dict(taa_render_samples=48,use_raytracing=True,use_shadows=True,volumetric_tile_size='4',volumetric_samples=96,use_volumetric_shadows=True,volumetric_end=60.,shadow_ray_count=2,shadow_step_count=8,bokeh_max_size=60).items():
        try: setattr(e,k,v)
        except Exception as x: print('eevee',k,x)
    r.fps=FPS;r.use_motion_blur=False;v=sc.view_settings;v.view_transform='AgX';v.look=look;v.exposure=exposure;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    cm=bpy.data.cameras.new('c');cm.sensor_width=36;o=S.link(bpy.data.objects.new('c',cm));sc.camera=o;cm.clip_start=.03;cm.clip_end=900
    if vol:
        m=bpy.data.materials.new('air');m.use_nodes=True;N=m.node_tree.nodes;N.clear();q=N.new('ShaderNodeVolumeScatter');q.inputs['Density'].default_value=vol;q.inputs['Color'].default_value=(*volcol,1);q.inputs['Anisotropy'].default_value=.55;oo=N.new('ShaderNodeOutputMaterial');m.node_tree.links.new(q.outputs[0],oo.inputs['Volume']);sc['_vol']=1;start.air=m
    else: start.air=None
    return sc
def air(size,loc):
    if start.air: o=S.box('air',size,loc,start.air);o.visible_shadow=False
def build(f,haze=None):
    """run a set function with the block world, then make it one mesh"""
    K.HAZE=haze;K.W.G.clear();K.W.P.clear();K.W.L.clear();K.PL.clear();K.VN.clear();f(K.W);K.emit()
    return K.W.L
def grown(make0,make1,first,steps,haze=None):
    """the same place before and after people. Every changed block gets a step, in the order of a search that spreads from the first odd block.
    → show(step): what the copy holds so far"""
    W=K.W;K.HAZE=haze
    def run(f): W.G.clear();W.P.clear();W.L.clear();K.PL.clear();K.VN.clear();f();return dict(W.G),list(W.P),list(W.L),list(K.PL),list(K.VN)
    A=run(make0);B=run(make1);cell=lambda p:(math.floor(p[0]),math.floor(p[1]),math.floor(p[2]+1e-6));A0,B0=A[0],B[0];sa,sb=set(A[1]),set(B[1])
    ch={c for c in set(A0)|set(B0) if A0.get(c)!=B0.get(c)}|{cell(p) for p in sa^sb};todo=set(ch);step={};import heapq
    near=lambda c:min(todo,key=lambda q:(q[0]-c[0])**2+(q[1]-c[1])**2+(q[2]-c[2])**2);n=0;order=[];c=near(first);H_=[(0,c)];todo.discard(c)
    while H_:
        d,c=heapq.heappop(H_);order.append(c)
        for a in(-1,0,1):
            for b in(-1,0,1):
                for e in(-1,0,1):
                    q=(c[0]+a,c[1]+b,c[2]+e)
                    if q in todo: todo.discard(q);heapq.heappush(H_,(d+1+1.6*_h(*q)+2.2*(e>0),q))
        if not H_ and todo: q=near(c);todo.discard(q);H_=[(d,q)]
    N=len(order);step={c:1+int(steps*i/N) for i,c in enumerate(order)};INF=steps+9;R={}
    def add(k0,k1,V,U,m): R.setdefault((k0,k1),[]).append((V,U,m))
    SO=K.SOFT;hid=lambda k,n:n is not None and (n not in SO or k in SO) and not(n=='_water' and k!='_water')
    allc=set(A0)|set(B0);sq=((0,0),(1,0),(1,1),(0,1))
    for c in allc:
        x,y,z=c;s0=step.get(c)
        for (dx,dy,dz),q,w in S.DIR:
            nb=(x+dx,y+dy,z+dz);s1=step.get(nb);cut=sorted({v for v in(s0,s1) if v})
            for a,b in zip([0]+cut,cut+[INF]):
                k=(B0 if (s0 and a>=s0) else A0).get(c)
                if k is None or (k=='_water' and dz!=1): continue
                o=(B0 if (s1 and a>=s1) else A0).get(nb)
                if hid(k,o): continue
                add(a,b,[(x+i,y+j,z+l-(.12 if k=='_water' else 0)) for i,j,l in q],sq,(k,1 if dz else 0))
    for p in sa|sb:
        x0,y0,z0,x1,y1,z1,k=p;o=cell(p);st=step.get(o,0);a,b=(x0,y0,z0),(x1,y1,z1);k0,k1=(0,INF) if p in sa and p in sb else ((st,INF) if p in sb else (0,st))
        for (dx,dy,dz),q,w in S.DIR:
            v=[tuple(b[i] if c[i] else a[i] for i in range(3)) for c in q];add(k0,k1,v,[(r[0]-o[0],r[1]-o[1]) if dz else (r[0]-o[0],r[2]-o[2]) if dy else (r[1]-o[1],r[2]-o[2]) for r in v],(k,1 if dz else 0))
    ob=[];ms=[];ix={}
    for (k0,k1),L in R.items():
        if k0>=k1: continue
        loc={};I=[]
        for *_,m in L:
            if m not in ix: ix[m]=K.material(*m)
            I.append(loc.setdefault(ix[m].name,len(loc)))
        nn=len(L);me=bpy.data.meshes.new('g');me.vertices.add(nn*4);me.vertices.foreach_set('co',np.asarray([l[0] for l in L],np.float32).ravel());me.loops.add(nn*4);me.loops.foreach_set('vertex_index',np.arange(nn*4,dtype=np.int32));me.polygons.add(nn);me.polygons.foreach_set('loop_start',np.arange(0,nn*4,4,dtype=np.int32));me.polygons.foreach_set('material_index',np.asarray(I,np.int32));me.uv_layers.new().data.foreach_set('uv',np.asarray([l[1] for l in L],np.float32).ravel())
        [me.materials.append(bpy.data.materials[q]) for q in loc];me.update(calc_edges=True);ob.append((k0,k1,S.link(bpy.data.objects.new('g',me))))
    pa,pb=set(A[3]),set(B[3]);under=lambda p:step.get((math.floor(p[0]),math.floor(p[1]),math.floor(p[2]))) or step.get((math.floor(p[0]),math.floor(p[1]),math.floor(p[2])-1)) or 0
    PLn={}
    for p in pa|pb: st=under(p);PLn.setdefault((0,INF) if p in pa and p in pb else ((st,INF) if p in pb else (0,st)),[]).append(p)
    for (k0,k1),P in PLn.items():
        P=[p for p in P if (B_/f'{p[3]}.png').exists()]
        if P and k0<k1: ob.append((k0,k1,S.plants('pl',P,haze)))
    print('changed blocks',N,'objects',len(ob),flush=True)
    def show(k):
        for a,b,o in ob:
            h=not(a<=k<b)
            if o.hide_render!=h: o.hide_render=h
    show.order=order;show.step=step;show.lights=[(l,step.get(cell(l),0)) for l in B[2]];show.G1=B0;show.G0=A0;return show
def lamps(L,energy,col=(1,.55,.24),near=(0,0,0),shadows=4,size=.12):
    """the lanterns of a set. only the ones next to the action throw shadows, and lanterns that hang together are one light"""
    G=[]
    for x,y,z,e in L:
        for g in G:
            if (g[0]/g[4]-x)**2+(g[1]/g[4]-y)**2+(g[2]/g[4]-z)**2<4: g[0]+=x;g[1]+=y;g[2]+=z;g[3]+=e;g[4]+=1;break
        else: G.append([x,y,z,e,1])
    G=[(a/n,b/n,c/n,e) for a,b,c,e,n in G];G.sort(key=lambda g:sum((g[i]-near[i])**2 for i in range(3)));R=[]
    for i,(x,y,z,e) in enumerate(G): o=S.light('POINT',(x,y,z),energy*e,col,size);o.data.use_shadow=i<shadows;o.data.use_custom_distance=True;o.data.cutoff_distance=16;R.append(o)
    print('lamps',len(L),'→',len(R),flush=True);return R
ASK_=[]
def asks(n):
    """a question mark in the letters of the game, one for every question to the server.  it always looks at the camera"""
    import prints;m=S.mat('ask',prints.glyph('?'),emit=1.,alpha=True,rough=1.,spec=0.);L=[S.mesh('ask',[(-.5,0,-.5),(-.5,0,.5),(.5,0,.5),(.5,0,-.5)] and [(-.5,-.5,0),(-.5,.5,0),(.5,.5,0),(.5,-.5,0)],[(3,2,1,0)],[(1,0),(1,1),(0,1),(0,0)],[m]) for _ in range(n)]
    for o in L: o.location=(0,0,-999);o.visible_shadow=False
    ASK_.extend(L);return L
def black():
    """nothing behind the place and nothing under it"""
    t=S.sc.world.node_tree;N=t.nodes;b=N['Background'];k=N.new('ShaderNodeBackground');k.inputs[0].default_value=(0,0,0,1);k.name='Black';p=N.new('ShaderNodeLightPath');m=N.new('ShaderNodeMixShader');t.links.new(p.outputs['Is Camera Ray'],m.inputs[0]);t.links.new(b.outputs[0],m.inputs[1]);t.links.new(k.outputs[0],m.inputs[2]);t.links.new(m.outputs[0],N['World Output'].inputs[0])
_cam_done=lambda:[(setattr(o,'rotation_mode','QUATERNION'),setattr(o,'rotation_quaternion',S.sc.camera.rotation_quaternion)) for o in ASK_ if o.location.z>-500]
def cam(p,q,lens=35,focus=None,fstop=2.8,roll=0.,shift=(0,0)):
    o=S.sc.camera;o.location=p;R=(Vector(q)-Vector(p)).to_track_quat('-Z','Y')
    from mathutils import Quaternion
    o.rotation_mode='QUATERNION';o.rotation_quaternion=R@Quaternion((0,0,1),roll);c=o.data;c.lens=lens;c.shift_x,c.shift_y=shift
    c.dof.use_dof=focus is not None
    if focus is not None: c.dof.focus_distance=(Vector(focus)-Vector(p)).length if not isinstance(focus,(int,float)) else focus;c.dof.aperture_fstop=fstop
    _cam_done()
def hand(t,a=.012,s=0): return Vector((wob(t,s,.23,a),wob(t,s+2,.19,a),wob(t,s+4,.27,a*.8)))+Vector((wob(t,s+7,1.9,a*.09),wob(t,s+8,1.6,a*.05),wob(t,s+9,2.3,a*.09)))
def shake(t,t0,a=.12,d=.35): q=t-t0;return Vector((0,0,0)) if q<0 or q>d else Vector((math.sin(q*95),math.cos(q*83),math.sin(q*71+1)))*a*(1-q/d)**2
def draw(path,w,h,spp=None):
    r=S.sc.render;r.resolution_x,r.resolution_y=w,h;r.filepath=str(path)

    if 'NORT' in os.environ: S.sc.eevee.use_raytracing=False
    if spp: S.sc.eevee.taa_render_samples=spp
    bpy.ops.render.render(write_still=True)
def main(setup,act,shot,end):
    """PREFIX t t t: moments · frames DIR first last W H SPP: the real thing"""
    c=setup();a=sys.argv
    if a[1]=='frames':
        D=Path(a[2]);D.mkdir(parents=True,exist_ok=True)
        for n in range(int(a[3]),int(a[4])):
            p=D/f'{n:05d}.png'
            if not p.exists(): act(c,n/FPS);shot(c,n/FPS);draw(D/f'_{n:05d}.png',int(a[5]),int(a[6]),int(a[7]));(D/f'_{n:05d}.png').rename(p)
    else:
        for x in a[2:]: t=float(x);act(c,t);shot(c,t);q=time.time();draw(f"{a[1]}{x}.png",*map(int,os.environ.get("SZ","640,360,6").split(",")));print(x,round(time.time()-q,1),flush=True)
