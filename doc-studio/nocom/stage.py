"""what every scene of the film shares: the set, the light, the camera, the look.  One process draws one scene."""
import sys,math,time;from pathlib import Path
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H.parent/'intro'),str(H)]
import bpy,numpy as np,sets as S,castle as K
from bricks import *
from bricks import _h,_dir
from rig import Actor,PX
from mathutils import Vector
FPS=24;TAU=math.tau;PI=math.pi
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
    k=math.floor(t/every);c=(k+.35+.5*_h(k,s,7))*every;d=t-c;return clamp(1-abs(d-.07)/.07) if 0<=d<.14 else 0.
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
def cam(p,q,lens=35,focus=None,fstop=2.8,roll=0.,shift=(0,0)):
    o=S.sc.camera;o.location=p;R=(Vector(q)-Vector(p)).to_track_quat('-Z','Y')
    from mathutils import Quaternion
    o.rotation_mode='QUATERNION';o.rotation_quaternion=R@Quaternion((0,0,1),roll);c=o.data;c.lens=lens;c.shift_x,c.shift_y=shift
    c.dof.use_dof=focus is not None
    if focus is not None: c.dof.focus_distance=(Vector(focus)-Vector(p)).length if not isinstance(focus,(int,float)) else focus;c.dof.aperture_fstop=fstop
def hand(t,a=.012,s=0): return Vector((wob(t,s,.23,a),wob(t,s+2,.19,a),wob(t,s+4,.27,a*.8)))
def shake(t,t0,a=.12,d=.35): q=t-t0;return Vector((0,0,0)) if q<0 or q>d else Vector((math.sin(q*95),math.cos(q*83),math.sin(q*71+1)))*a*(1-q/d)**2
def draw(path,w,h,spp=None):
    r=S.sc.render;r.resolution_x,r.resolution_y=w,h;r.filepath=str(path)
    if spp: S.sc.eevee.taa_render_samples=spp
    bpy.ops.render.render(write_still=True)
