"""shared bits for the Blender side: camera, render settings, easing."""
import sys,math,json,os,random,numpy as np
from pathlib import Path
H=Path(__file__).parent;sys.path[:0]=[str(H.parent/'film3d'),str(H.parent/'intro')]
import bpy
from mathutils import Matrix,Vector,Euler
import sets as S
from sets import mat,link
V3=Vector;clamp=lambda x,a=0.,b=1.:max(a,min(b,x));lerp=lambda a,b,q:a+(b-a)*q
def ease(q): q=clamp(q);return q*q*(3-2*q)
def cam(e,to,lens,fst=0,focus=None):
    sc=bpy.context.scene;c=sc.camera or link(bpy.data.objects.new('cam',bpy.data.cameras.new('cam')));sc.camera=c;c.location=e;c.rotation_euler=(V3(to)-V3(e)).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;c.data.sensor_width=36;c.data.clip_start=.01;c.data.dof.use_dof=fst>0
    if fst: c.data.dof.aperture_fstop=fst;c.data.dof.focus_distance=focus or (V3(to)-V3(e)).length
def setup(w=1280,h=720,spp=16):
    sc=bpy.context.scene;sc.render.engine='CYCLES';cy=sc.cycles;cy.samples=spp;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.08;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_input_passes='RGB_ALBEDO_NORMAL';cy.max_bounces=4;cy.diffuse_bounces=2;cy.glossy_bounces=2;cy.transmission_bounces=2;cy.transparent_max_bounces=6;cy.sample_clamp_indirect=4;cy.caustics_reflective=cy.caustics_refractive=False;sc.render.use_persistent_data=True;sc.render.resolution_x,sc.render.resolution_y=w,h;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.render.image_settings.file_format='PNG';sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('TH','4'))

