"""python render.py PASS [half|full] [frame ...]   no frames = the whole pass (finished frames are skipped)"""
import sys,os,time,bpy;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sets as S,build as B,cam as C
n=sys.argv[1];full=(sys.argv+['full'])[2]=='full';fr=[int(x) for x in sys.argv[3:]];fnc,t0,t1,spp=B.PASS[n];sc=S.reset();sc.frame_start=0;fnc()
sc.render.engine='CYCLES';cy=sc.cycles;cy.samples=int(os.environ.get('SPP',spp)) if full else max(8,spp//3);cy.use_adaptive_sampling=True;cy.adaptive_threshold=.1;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_prefilter=os.environ.get('PRE','ACCURATE');cy.denoising_quality=os.environ.get('DQ','BALANCED');cy.max_bounces=4;cy.diffuse_bounces=2;cy.glossy_bounces=2;cy.transparent_max_bounces=14;cy.caustics_reflective=cy.caustics_refractive=False;cy.sample_clamp_indirect=4;cy.pixel_filter_type='BLACKMAN_HARRIS'
r=sc.render;r.resolution_x,r.resolution_y=1920,1080;r.resolution_percentage=int(os.environ.get('PCT',67)) if full else 40;r.fps=C.FPS;r.use_motion_blur=True;r.motion_blur_shutter=.5;r.use_persistent_data=True;r.film_transparent=n in('trunk','room2','word');r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.image_settings.color_depth='16';r.image_settings.compression=15
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
if n=='word':cy.use_denoising=False;cy.max_bounces=0;cy.use_adaptive_sampling=False
import pathlib;O=pathlib.Path(__file__).parent/'out'/('f' if full else 'p')/n;O.mkdir(parents=True,exist_ok=True)
STEP=int(os.environ.get('STEP',1));R=[f for f in range(round(t0*C.FPS),int(t1*C.FPS+.01)+1) if f%STEP==0]
if n=='room2':R=[f for f in R if (f>=320 and f%4==0)==(os.environ.get('PCT')=='100') and (f<320 or f%4==0)]   # the last move is over a flat wall: 13 sharp keys, warped in between
if n=='room1':R=[f for f in R if f>=55 or f%2==0]   # slow drift: the in-betweens are motion-interpolated
if n=='room2':R=[f for f in R if f<262 or f%2==0]
for f in fr or sorted(R,key=lambda f:(0 if f%4==0 else 1 if f%2==0 else 2,f)):   # coarse first, so the cut can be judged early
    p=O/f'{f:04d}.png'
    if p.exists() and not fr:continue
    t=time.time();sc.frame_set(f);r.filepath=str(p.with_name('tmp_'+p.name));bpy.ops.render.render(write_still=True);os.replace(r.filepath,p);print('FRAME',n,f,round(time.time()-t,1),flush=True)
