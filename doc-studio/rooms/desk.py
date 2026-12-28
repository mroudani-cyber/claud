"""the three moments that are really 3D: a desk at night, the stamp, the title. The rest is flat.py. desk.py OUT W SPP f… : one camera, no Minecraft except on the monitor"""
import sys,os,math,json,random,time,numpy as np;from pathlib import Path
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H.parent/'intro'),str(H)]
import bpy,bmesh,sets as S;from sets import *;from mathutils import Vector,Matrix;from cam import bez
H=Path(__file__).resolve().parent;AR=H/'out/art';TX=S.A/'t';FPS=24;SZ=json.load(open(AR/'size.json'));Q=json.load(open(H/'out/cue2.json'));c=Q['cue'];END=Q['end'];TOP=.75;s=.014;MX,MY=.36,.13;DB=3.1
def P(x,y,z,d=0): return (MX+(y-57)*s+d,MY-(x-36)*s,TOP+.004+(z-8)*s)
E_=lambda t,a,b,i=.65,o=.65:bez((t-a)/(b-a),i,1-o)
def key(o,path,val,f,idx=-1): 
    if idx<0: setattr(o,path,val)
    o.keyframe_insert(path,frame=f)
def hold(o):                                                                               # values jump, they do not glide
    a=o.animation_data
    if a and a.action:
        cs=[fc for l in a.action.layers for st in l.strips for bag in st.channelbags for fc in bag.fcurves] if hasattr(a.action,'layers') else a.action.fcurves
        for fc in cs:
            for k in fc.keyframe_points: k.interpolation='CONSTANT'
def flash(l,on,full,rise=.10):
    """a lamp that is switched on: a short rise, not a fade"""
    l=l.data;l.energy=0;l.keyframe_insert('energy',frame=on*FPS-1);l.energy=full*1.12;l.keyframe_insert('energy',frame=(on+rise)*FPS);l.energy=full;l.keyframe_insert('energy',frame=(on+rise+.12)*FPS)
def glow(m,on,full):
    b=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];b.default_value=.0;b.keyframe_insert('default_value',frame=on*FPS-1);b.default_value=full;b.keyframe_insert('default_value',frame=(on+.10)*FPS)
def decal(n,img_,w,loc,rot,rough=.8,col=None,emit=0):
    """printed or painted letters: only the ink is there"""
    from PIL import Image;a=Image.open(AR/img_).size;m=mat(n,AR/img_,alpha=True,closest=False,rough=rough,spec=.1,emit=emit);return plane(n,w,w*a[1]/a[0],loc,m,rot)
def build():
    p_=c['people']
    S.reset();world((.016,.020,.030),(.006,.007,.010),1);T=lambda n,k:TX/f'{n}_{k}.jpg';A_=[]                       # A_: all that also stands on the second desk
    card=mat('card',AR/'kraft.jpg',tint=(.86,.80,.72),closest=False,rough=.92);edge=mat('edge',col=(.30,.20,.115),rough=.95);white=mat('white',col=(.74,.71,.65),rough=.9);wood=mat('bass',col=(.62,.43,.24),rough=.7);dark=mat('dark',col=(.17,.095,.04),rough=.6);grey=mat('grey',col=(.20,.20,.21),rough=.8);sea=mat('sea',col=(.030,.060,.085),rough=.75);green=mat('sponge',col=(.055,.085,.035),rough=1.)
    wall=mat('wall',T('painted_plaster_wall','Diffuse'),tint=(.16,.17,.19),closest=False,nor=T('painted_plaster_wall','nor_gl'),rough=.9,scale=(5,1.6,1),bump=1.);plane('wall',14,4.6,(1.55,1.05,2.0),wall);plane('floor',14,9,(1.55,-3,0),mat('floor',T('dark_wooden_planks','Diffuse'),tint=(.35,.3,.27),closest=False,nor=T('dark_wooden_planks','nor_gl'),rough=.6,scale=(5,3,1)),(0,0,0))
    top=mat('desk',T('wood_table_001','Diffuse'),tint=(.40,.27,.19),closest=False,nor=T('wood_table_001','nor_gl'),rgh=T('wood_table_001','Rough'),scale=(2.2,.9,1),bump=.5);add=lambda *o:(A_.extend(o),o[0])[1]
    add(box('desk',(2.65,1.30,.045),(-.12,0,TOP-.0225),top,.004));[add(box('leg',(.06,.06,.71),(x,y,.355),dark,.003)) for x in(-1.36,1.12) for y in(-.55,.55)]
    pm=pm2=lambda n:mat(n,AR/(f'{n}.jpg' if (AR/f'{n}.jpg').exists() else f'{n}.png'),closest=False,rough=.85);up=lambda a:(math.radians(a),0,0)
    # monitor
    SX,SY,SZ_=-.98,.20,1.115;sw,sh=.62,.34875;blk=mat('blk',col=(.012,.012,.014),rough=.45,spec=.35);[add(box(*q)) for q in(('bez',(sw+.045,.035,sh+.045),(SX,SY+.02,SZ_),blk,.006),('back',(sw*.6,.07,sh*.6),(SX,SY+.06,SZ_),blk,.02),('neck',(.07,.04,.2),(SX,SY+.07,.86),blk,.008),('foot',(.27,.20,.014),(SX,SY+.05,.757),blk,.005))]
    m=bpy.data.materials.new('screen');m.use_nodes=True;N=m.node_tree.nodes;K=m.node_tree.links;t=N.new('ShaderNodeTexImage');i=bpy.data.images.load(str(H/'out/scr/0000.jpg'));i.source='SEQUENCE';t.image=i;t.image_user.frame_duration=120;t.image_user.frame_start=int(c['rec']*FPS)+1;t.image_user.frame_offset=-1;t.image_user.use_auto_refresh=True;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Roughness'].default_value=.3;K.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.25;A_.append(plane('screen',sw,sh,(SX,SY,SZ_),m))
    add(light('AREA',(SX,SY-.03,SZ_),2.0,(.72,.88,1),sw,to=(SX,-2,SZ_-.35),sy=sh))
    kb=mat('kb',col=(.02,.02,.022),rough=.5);kc=mat('kc',col=(.05,.05,.055),rough=.6);add(box('kb',(.44,.14,.018),(SX,-.26,.76),kb,.005,(.05,0,0)));[add(box('k',(.0235,.0225,.009),(SX-.2+a*.0284,-.26-.054+r_*.027,.7735+(r_-2)*.0013),kc,.003,(.05,0,0))) for r_ in range(5) for a in range(15)];add(box('mouse',(.06,.105,.03),(SX+.34,-.27,.765),blk,.013))
    for d in(0,DB):
        model('desk_lamp_arm_01',(SX+.53+d,.33,TOP),2.6,.80);model('alarm_clock_01',(SX+.40+d,.16,TOP),.35,.8);model('book_encyclopedia_set_01',(SX-.26+d,-.02,TOP),.25,.8) if 0 else None;model('Camera_01',(SX+.02+d,-.47,TOP),.7,.9)
        l=light('SPOT',(SX+.42+d,.20,1.24),14 if not d else 0,(1,.62,.32),.03,to=(SX+.36+d,.02,TOP),spot=1.9,blend=.8)
        if d: flash(l,c['dark']+.52,14)
    r=random.Random(9)
    for k,(n,x,y,w,a) in enumerate((('mapd',.42,.10,.46,1.50),('d_house',.08,.22,.24,.20),('d_torch',.78,.26,.24,-.24),('d_chest',.02,-.08,.24,-.13),('notes',-.30,-.50,.21,.22),('notes',.98,-.40,.21,-.30),('notes',.93,-.36,.21,.05),('p0',.27,-.47,.15,-.16),('p45',.86,-.52,.15,.12),('p75',.24,-.28,.15,.34),('p0',-.62,-.50,.15,.4))):
        from PIL import Image;q=Image.open(AR/f'{n}.jpg').size
        add(plane('sheet',w,w*q[1]/q[0],(x,y,TOP+.0004+k*.00012),pm2(n),(0,0,a),curl=.004,seg=10,seed=k))
    for d in(0,DB): model('magnifying_glass_01',(.98+d,-.50,TOP+.004),.6,.9)
    light('AREA',(SX+.52,-.12,1.02),.55,(1,.86,.68),.05,to=(SX+.40,.13,.81),sy=.05)                 # the clock can be read
    # photograph and stamp, only on the first desk
    PH=(.62,-.44);ph=plane('photo',.30,.30*1180/1868,(*PH,TOP+.0012),pm('photo'),(0,0,.07));wd=mat('stampwood',T('dark_wooden_planks','Diffuse'),tint=(.42,.25,.17),closest=False,rough=.42,spec=.35,scale=(.35,.35,1));rb=mat('rubber',col=(.09,.005,.005),rough=.7);e=link(bpy.data.objects.new('stamp',None))
    for q in((box('sb',(.150,.112,.022),(0,0,.020),wd,.004)),(box('sr',(.142,.104,.010),(0,0,.005),rb,.001))): q.parent=e
    me=bpy.data.meshes.new('knob');b=bmesh.new();bmesh.ops.create_cone(b,cap_ends=True,segments=48,radius1=.017,radius2=.013,depth=.075);b.to_mesh(me);b.free();me.materials.append(wd);kn=link(bpy.data.objects.new('kn',me));kn.location=(0,0,.066);kn.parent=e;me=bpy.data.meshes.new('ball');b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=48,v_segments=24,radius=.026);[setattr(f_,'smooth',True) for f_ in b.faces];b.to_mesh(me);b.free();me.materials.append(wd);kn=link(bpy.data.objects.new('kb_',me));kn.location=(0,0,.115);kn.parent=e
    h=c['fake'];STP=(PH[0]+.035,PH[1]-.005);e.rotation_euler=(0,0,.20)
    for t,z,y,x in((h-.60,.34,-.10,.62),(h-.20,.13,-.02,.10),(h,.0014,0,0),(h+.13,.0014,0,0),(h+.40,.17,-.04,.20),(h+.75,.36,-.10,.75)): e.location=(STP[0]+x,STP[1]+y,TOP+z);e.keyframe_insert('location',frame=t*FPS)
    e.scale=(0,0,0);e.keyframe_insert('scale',frame=(h-.62)*FPS);e.scale=(1,1,1);e.keyframe_insert('scale',frame=(h-.60)*FPS);e.keyframe_insert('scale',frame=(h+.74)*FPS);e.scale=(0,0,0);e.keyframe_insert('scale',frame=(h+.78)*FPS)
    fk=decal('fake','fake.png',.146,(*STP,TOP+.0019),(0,0,.20));fk.hide_render=True;fk.keyframe_insert('hide_render',frame=0);fk.hide_render=False;fk.keyframe_insert('hide_render',frame=round(h*FPS)+1);hold(fk)
    # words on the wall
    yy=decal('y2010','y2010.png',1.02,(-.62,1.045,1.60),up(90),emit=0);yy.hide_render=False;yy.keyframe_insert('hide_render',frame=0);yy.hide_render=True;yy.keyframe_insert('hide_render',frame=int(p_*FPS));hold(yy);n0=len(S.sc.collection.objects)
    ti=mat('titlem',AR/'title.png',alpha=True,closest=False,rough=.8,emit=.0);tw=4.5;tl=plane('title',tw,tw*449/4165,(1.40,1.044,2.02),ti,up(90));b=ti.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];b.default_value=0;b.keyframe_insert('default_value',frame=round(c['title']*FPS)-1);b.default_value=.85;b.keyframe_insert('default_value',frame=round(c['title']*FPS));tl.hide_render=True;tl.keyframe_insert('hide_render',frame=0);tl.hide_render=False;tl.keyframe_insert('hide_render',frame=round(c['title']*FPS));hold(tl)
    g_=light('AREA',(1.40,.55,2.62),70,(1,.93,.84),5.2,to=(1.40,1.05,1.85),sy=.06);flash(g_,c['title'],60,.04)
    # the lamp over the desk: narrow, warm; a second for the other desk, cooler, later
    add(light('SPOT',(SX+.75,-.75,2.5),95,(.45,.62,1),.05,to=(SX+.45,.9,1.45),spot=1.0,blend=.8))
    for d,t_,col in((0,None,(1,.74,.47)),(DB,c['dark']+.52,(.62,.80,1))):
        for loc,to,en,sp in(((MX-.55+d,-.75,2.0),(MX-.12+d,.12,TOP),150,.72),((MX+.75+d,.85,1.75),(MX+.25+d,.05,TOP),80,.95)):
            l=light('SPOT',loc,en,col,.035,to=to,spot=sp,blend=.75);
            if t_: flash(l,t_,en)
            elif 1:
                e0=en;l.data.energy=e0*.13;l.data.keyframe_insert('energy',frame=(c['people']-.6)*FPS);l.data.energy=e0;l.data.keyframe_insert('energy',frame=(c['people']-.2)*FPS);l.data.keyframe_insert('energy',frame=(c['then']+.5)*FPS);l.data.energy=0;l.data.keyframe_insert('energy',frame=(c['then']+.6)*FPS);flash(l,c['dark']+.18,e0)
    l=light('SPOT',(PH[0]-.35,-1.1,1.75),60,(1,.80,.58),.04,to=(*PH,TOP),spot=.50,blend=.8);l.data.energy=0;l.data.keyframe_insert('energy',frame=(c['people']-.5)*FPS);l.data.energy=48;l.data.keyframe_insert('energy',frame=(c['people']-.1)*FPS)
    for m in bpy.data.materials:                                                           # glass over a dial: nothing to see, so nothing there
        if 'glass' in m.name.lower() and m.use_nodes and 'clock' in m.name.lower():
            for n in [n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL']: q=m.node_tree.nodes.new('ShaderNodeBsdfTransparent');m.node_tree.links.new(q.outputs[0],n.inputs[0])
    # the second desk: the same things once more
    root=link(bpy.data.objects.new('desk2',None));root.location=(DB,0,0);cp={}
    for o in dict.fromkeys(A_):
        n=o.copy();link(n);cp[o]=n
        if n.type=='LIGHT': n.data=o.data.copy()
        n.parent=cp.get(o.parent,root)
    return dict(SX=SX,SY=SY,SZ=SZ_,sw=sw,sh=sh,PH=PH)
def camera(I):
    p=c['port'];D=(I['SX'],I['SY'],I['SZ']-.012*I['sh']);PH=(*I['PH'],TOP)
    # when, where, looking at, lens, f-number, how it gets there ('l' even, 'e' eased, 'c' cut)
    K=[(0,(-.42,-.36,.86),(-.60,.16,.83),40,2.2,'c'),                                        # it opens low over the desk, on the clock, and rises to the year
       (.50,(-.46,-.44,.87),(-.60,.16,.85),40,2.2,'l'),
       (1.45,(-.50,-1.28,1.05),(-.70,.45,1.27),32,1.8,'e'),
       (p-1.15,(-.64,-1.06,1.10),(-.76,.45,1.25),32,1.6,'l'),
       (p,(D[0],D[1]-.045,D[2]),(D[0],D[1],D[2]),30,8,'x'),
       (c['people']-.30,(PH[0]-.30,PH[1]-.34,1.42),(PH[0]-.10,PH[1]+.10,TOP),30,5.6,'c'),
       (c['people']+.42,(PH[0]-.02,PH[1]-.13,1.17),PH,34,5.6,'e'),
       (c['then']+.0,(PH[0]-.005,PH[1]-.10,1.12),PH,34,5.6,'l'),
       (c['dark']-.30,(1.40,-2.75,1.36),(1.40,.6,1.12),27,5.6,'c'),
       (c['title']-.02,(1.40,-4.00,1.62),(1.40,.6,1.44),27,5.6,'e'),
       (END,(1.40,-4.00,1.62),(1.40,.6,1.44),27,5.6,'l')]
    n=int(END*FPS)+3;O=np.zeros((n*2,9));T=np.arange(n*2)/FPS/2
    for a,b in zip(K,K[1:]):
        m=(T>=a[0])&(T<b[0]+(1 if b is K[-1] else 0));q=np.clip((T[m]-a[0])/(b[0]-a[0]),0,1);w=b[5]
        if w=='c': O[m]=np.array([*a[1],*a[2],a[3],a[4],0.]) if b[0]-a[0]<=0 or T[m].size==0 else O[m];O[m]=np.array([*b[1],*b[2],b[3],b[4],0.]);continue
        q=np.array([bez(x,.62,.30) for x in q]) if w=='e' else np.array([bez(x,.40,.62) for x in q]) if w=='s' else q**2.6 if w=='x' else q
        A=np.array([*a[1],*a[2],a[3],a[4],0.]);B=np.array([*b[1],*b[2],b[3],b[4],0.])
        if w=='x' or b[5]=='x':                                                           # the dive: the distance shrinks evenly to the eye
            d0,d1=abs(A[1]-I['SY']),abs(B[1]-I['SY']);u=np.array([bez(x,.55,.75) for x in np.clip((T[m]-a[0])/(b[0]-a[0]),0,1)]);d=np.exp(np.log(d0)*(1-u)+np.log(d1)*u);k=(d-d1)/(d0-d1);V=B+(A-B)*k[:,None];V[:,1]=I['SY']-d
        else: V=A+(B-A)*q[:,None]
        O[m]=V
    if True:                                                                                 # corners are rounded, cuts are not
        cuts=[int(np.searchsorted(T,z)) for z in(p-.0005,c['then']-.001)];g=np.exp(-.5*(np.arange(-7,8)/2.6)**2);g/=g.sum()
        for lo,hi in zip([0]+cuts,cuts+[len(O)]): seg=np.pad(O[lo:hi],((7,7),(0,0)),'edge');O[lo:hi]=np.stack([np.convolve(seg[:,j],g,'valid') for j in range(9)],1)
    r=np.random.default_rng(4);w=lambda f:sum(np.sin(2*np.pi*f_*T+r.uniform(0,7))*a_ for f_,a_ in((f,1),(f*1.7,.5),(f*2.9,.25)));near=np.linalg.norm(O[:,3:6]-O[:,:3],axis=1)
    O[:,0]+=w(.33)*.0016*near;O[:,2]+=w(.41)*.0014*near                                        # it rests on a shoulder, not on rails
    h=c['fake'];q=np.where(T>=h,np.exp(-(T-h)*11),0);O[:,2]-=q*.010*np.cos((T-h)*60);O[:,8]=q*.012*np.sin((T-h)*52)
    c_=link(bpy.data.objects.new('cam',bpy.data.cameras.new('cam')));S.sc.camera=c_;c_.data.sensor_width=36;c_.data.clip_start=.004;c_.data.dof.use_dof=True;c_.data.dof.aperture_blades=7;c_.rotation_mode='QUATERNION';last=None
    for i in range(len(O)):
        x=O[i];f=T[i]*FPS;d=Vector(x[3:6])-Vector(x[:3]);Q_=d.to_track_quat('-Z','Y')@Matrix.Rotation(x[8],3,'Z').to_quaternion()
        if last and last.dot(Q_)<0: Q_.negate()
        last=Q_;c_.location=x[:3];c_.rotation_quaternion=Q_;c_.data.lens=x[6];c_.data.dof.focus_distance=max(.02,d.length);c_.data.dof.aperture_fstop=x[7]
        for o,a in((c_,'location'),(c_,'rotation_quaternion'),(c_.data,'lens'),(c_.data.dof,'focus_distance'),(c_.data.dof,'aperture_fstop')): 
            (c_.data.keyframe_insert('dof.'+a,frame=f) if o==c_.data.dof else o.keyframe_insert(a,frame=f))
    return p
def ready(w,spp):
    sc=S.sc;sc.render.engine='CYCLES';y=sc.cycles;y.samples=spp;y.use_adaptive_sampling=True;y.adaptive_threshold=.06;y.use_denoising=True;y.denoiser='OPENIMAGEDENOISE';y.denoising_prefilter='FAST';y.max_bounces=4;y.diffuse_bounces=2;y.glossy_bounces=2;y.transparent_max_bounces=8;y.caustics_reflective=y.caustics_refractive=False;y.sample_clamp_indirect=3;y.pixel_filter_type='BLACKMAN_HARRIS';y.use_light_tree=True
    r=sc.render;r.resolution_x,r.resolution_y=w,round(w*9/16);r.resolution_percentage=100;r.fps=FPS;r.use_motion_blur=True;r.motion_blur_shutter=.5;r.use_persistent_data=True;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';r.threads_mode='FIXED';r.threads=int(os.environ.get('TH',4))
if __name__=='__main__':
    O=Path(sys.argv[1]);O.mkdir(parents=True,exist_ok=True);t0=time.time();I=build();print('materials',[m.name for m in bpy.data.materials if 'clock' in m.name.lower() or 'glass' in m.name.lower()]);port=camera(I);ready(int(sys.argv[2]),int(sys.argv[3]));print('built',round(time.time()-t0),flush=True)
    for a in sys.argv[4:]:
        f=int(round(float(a[1:])*FPS)) if a[0]=='t' else int(a);p=O/f'{f:04d}.png'
        if p.exists() and a[0]!='t': continue
        t=time.time();S.sc.render.use_motion_blur=abs(f/FPS-port)>1.1/FPS;S.sc.frame_set(f);S.sc.render.filepath=str(O/f'tmp{f:04d}.png');bpy.ops.render.render(write_still=True);os.replace(S.sc.render.filepath,p);print('FRAME',f,round(time.time()-t,1),flush=True)
