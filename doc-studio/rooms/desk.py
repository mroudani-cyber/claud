"""a desk at night, and on it the rooms as an architect's model. desk.py OUT W SPP f… : one camera, no Minecraft except on the monitor"""
import sys,os,math,json,random,time,numpy as np;from pathlib import Path
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H.parent/'intro'),str(H)]
import bpy,sets as S;from sets import *;from mathutils import Vector,Matrix;from cam import bez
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
def layers(name,v,z0,z1,m,edge,d=0,gap=.93):
    V=[];F=[];U=[];I=[]
    def q(p,u,i): b=len(V);V.extend(p);F.append((b,b+1,b+2,b+3));U.extend(u);I.append(i)
    for z in range(z0,z1):
        g=np.pad(v[16:58,17:95,z],1)
        for a,b in np.argwhere(g):
            x,y=a+15,b+16;lo,hi=z,z+gap;c0=lambda x_,y_,z_:P(x_,y_,z_,0);u=[(y/20,x/20),((y+1)/20,x/20),((y+1)/20,(x+1)/20),(y/20,(x+1)/20)]
            q([c0(x+1,y,hi),c0(x+1,y+1,hi),c0(x,y+1,hi),c0(x,y,hi)],u,0)
            if z==z0: q([c0(x,y,lo),c0(x,y+1,lo),c0(x+1,y+1,lo),c0(x+1,y,lo)],u,0)
            for (da,db),(p,r) in {(1,0):((x+1,y),(x+1,y+1)),(-1,0):((x,y+1),(x,y)),(0,1):((x+1,y+1),(x,y+1)),(0,-1):((x,y),(x+1,y))}.items():
                if not g[a+da,b+db]: q([c0(*p,lo),c0(*r,lo),c0(*r,hi),c0(*p,hi)],[(p[1]/6+p[0]/6,z*.21),(r[1]/6+r[0]/6,z*.21),(r[1]/6+r[0]/6,z*.21+.14),(p[1]/6+p[0]/6,z*.21+.14)],1)
    return mesh(name,V,F,U,[m,edge],I)
def build():
    p_=c['people']
    S.reset();world((.016,.020,.030),(.006,.007,.010),1);T=lambda n,k:TX/f'{n}_{k}.jpg';A_=[]                       # A_: all that also stands on the second desk
    card=mat('card',AR/'kraft.jpg',tint=(.86,.80,.72),closest=False,rough=.92);edge=mat('edge',col=(.30,.20,.115),rough=.95);white=mat('white',col=(.74,.71,.65),rough=.9);wood=mat('bass',col=(.62,.43,.24),rough=.7);dark=mat('dark',col=(.17,.095,.04),rough=.6);grey=mat('grey',col=(.20,.20,.21),rough=.8);sea=mat('sea',col=(.030,.060,.085),rough=.75);green=mat('sponge',col=(.055,.085,.035),rough=1.)
    wall=mat('wall',T('painted_plaster_wall','Diffuse'),tint=(.16,.17,.19),closest=False,nor=T('painted_plaster_wall','nor_gl'),rough=.9,scale=(5,1.6,1),bump=1.);plane('wall',14,4.6,(1.55,1.05,2.0),wall);plane('floor',14,9,(1.55,-3,0),mat('floor',T('dark_wooden_planks','Diffuse'),tint=(.35,.3,.27),closest=False,nor=T('dark_wooden_planks','nor_gl'),rough=.6,scale=(5,3,1)),(0,0,0))
    top=mat('desk',T('wood_table_001','Diffuse'),tint=(.40,.27,.19),closest=False,nor=T('wood_table_001','nor_gl'),rgh=T('wood_table_001','Rough'),scale=(2.2,.9,1),bump=.5);add=lambda *o:(A_.extend(o),o[0])[1]
    add(box('desk',(2.65,1.30,.045),(-.12,0,TOP-.0225),top,.004));[add(box('leg',(.06,.06,.71),(x,y,.355),dark,.003)) for x in(-1.36,1.12) for y in(-.55,.55)]
    # the ground of the model: sheets of cardboard, one per step of height
    v=np.load(H/'out/world.npy');g=np.isin(v,(1,2,3,6,8));g[36:42,80:86,:]=np.isin(v[36:42,80:86,:],(1,2,3,6,8))&(np.arange(v.shape[2])<11);g[38:40,43:60,11]=False;g[..., :8]=False
    add(box('board',(80*s,44*s,.008),P(37,56,7.7),dark,.001));add(box('water',(78*s,42*s,.004),P(37,56,8.35),sea));add(layers('ground',g,8,15,card,edge));lid=layers('lid',g,15,31,card,edge);add(lid)
    t0=c['port']
    for t,o in((t0+.42,(0,0,0)),(t0+.62,(0,.02,.09)),(t0+1.0,(0,.12,.40)),(t0+1.5,(0,.30,.95)),(t0+1.9,(0,.5,1.6))): lid.location=o;lid.keyframe_insert('location',frame=t*FPS)
    lid.hide_render=False;lid.keyframe_insert('hide_render',frame=0);lid.hide_render=True;lid.keyframe_insert('hide_render',frame=(t0+1.9)*FPS)
    # inside: white card, wooden chests, lamps the size of a match
    B_=lambda x0,x1,y0,y1,z0,z1,m,n='b',bv=.0004:add(box(n,((y1-y0)*s,(x1-x0)*s,(z1-z0)*s),P((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),m,bv))
    B_(30,35,21,36,11.9,12.06,white);B_(29.93,30.02,21,36,12.05,14.9,white);B_(34.98,35.07,21,36,12.05,14.9,white);B_(30,35,20.93,21.02,12.05,14.9,white);B_(30,31,35.98,36.07,12.05,14.9,white);B_(33,35,35.98,36.07,12.05,14.9,white);B_(31,33,35.98,36.07,14.05,14.9,white);B_(31,31.12,36.1,37.05,12.06,14.,wood,'door')
    for y in(22,24,27,30,33): B_(30.08,30.92,y+.08,y+.92,12.06,12.62,dark,'chest',.0006);B_(30.04,30.96,y+.04,y+.96,12.65,12.95,dark,'lid_',.0008);B_(30.95,31.03,y+.40,y+.60,12.50,12.78,grey,'lock',.0002)
    for y in(29,30): B_(34.05,34.95,y+.03,y+.97,12.06,12.98,grey,'oven',.0005)
    L_=[];tor=[(30.18,y+.5,-1) for y in(23,26,29,32,34)]+[(34.82,y+.5,1) for y in(22,28,33)];ON=[t0+.02+.075*(33-0)*0+.07*i for i in range(8)];o_=sorted(range(8),key=lambda i:-tor[i][1])
    for r,i in enumerate(o_):
        x,y,k=tor[i];m=mat(f'flame{i}',col=(1,.55,.18),emit=1.);B_(x-.06,x+.06,y-.06,y+.06,13.0,13.62,wood,'stick',0);B_(x-.09,x+.09,y-.09,y+.09,13.60,13.80,m,'flame',.0003);l=light('POINT',P(x-k*.30,y,13.85),.0062,(1,.60,.28),.0012);glow(m,ON[r],15);flash(l,ON[r],.0062);L_.append(l)
    # bridge, thread, house, trees
    B_(38,40,43,59,11.05,11.72,wood,'bridge');B_(38,39,59,60,11.05,11.72,wood,'bridge')
    for y in(45,49,53,57): [B_(x,x+.16,y,y+.16,8.4,11.05,wood,'post',0) for x in(38.2,39.6)]
    thread=mat('thread',col=(.62,.012,.012),rough=.7,emit=.25);th=box('thread',(1,.0018,.0018),(0,0,0),thread);y0,y1=59.6,80.2
    for k in range(13): q=k/12;y=y0+(y1-y0)*q;p0,p1=P(39,y0,12.15),P(39,y,12.15);th.scale=(max(1e-4,p1[0]-p0[0]),1,1);th.location=((p0[0]+p1[0])/2,p0[1],p0[2]);f=(c['pointing']-.05+(c['house']-c['pointing']+.02)*q)*FPS;th.keyframe_insert('scale',frame=f);th.keyframe_insert('location',frame=f)
    A_.append(th);win=mat('window',col=(1,.62,.28),emit=5.)
    B_(36,42,80.0,80.15,11,14,white,'h');B_(36,42,85.85,86,11,14,white,'h');B_(36,36.15,80,86,11,14,white,'h');B_(41.85,42,80,86,11,14,white,'h');B_(35.7,42.3,79.7,86.3,14,14.35,wood,'roof');B_(38.1,39.9,79.93,80.02,11,13.05,dark,'hd',0);[B_(x,x+.9,79.95,80.01,12.1,13.0,win,'w',0) for x in(36.6,40.5)]
    r=random.Random(5)
    for x,y in((23,28),(23,44),(47,29),(52,24),(22,90),(50,90),(55,86),(30,92),(46,92),(27,22),(50,40),(33,88.5)):
        zz=np.nonzero(g[int(x),int(y)])[0];z=zz.max()+1;hi=z>=15;h=r.uniform(2.6,3.8);q=[box('trunk',(.0035,.0035,h*s),P(x+.5,y+.5,z+h/2),wood)]
        me=bpy.data.meshes.new('ball');import bmesh;b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=3,radius=r.uniform(1.5,2.2)*s);[setattr(f_,'smooth',True) for f_ in b.faces];b.to_mesh(me);b.free();me.materials.append(green);o=link(bpy.data.objects.new('ball',me));o.location=P(x+.5,y+.5,z+h+1.);q.append(o)
        for o in q:
            A_.append(o)
            if hi: o.parent=lid;o.hide_render=False;o.keyframe_insert('hide_render',frame=0);o.hide_render=True;o.keyframe_insert('hide_render',frame=(t0+1.9)*FPS)
    # printed cards
    pm=lambda n:mat(n,AR/f'{n}.jpg',closest=False,rough=.85);up=lambda a:(math.radians(a),0,0)
    pm2=pm;CARD=(MX-.36,-.255,TOP+.045);add(plane('built',.235,.0705,CARD,pm('built'),up(58)));add(box('cardback',(.235,.0705,.002),(CARD[0],CARD[1]+.0016,CARD[2]-.0012),white,rot=up(58)))
    def flag(n,x,y,z,w,on,a=80,side=False):
        h=w*SZ[n][1]/SZ[n][0];p=P(x,y,z);o=plane(n,w,h,p,pm(n),(math.radians(84),0,-math.pi/2) if side else up(a));b=box('pin',(.0009,.0009,.05),(p[0]+(.001 if side else 0),p[1]+(0 if side else .001),p[2]-.025),grey)
        for q,o_ in((o,1),(b,1)):
            l0=q.location.copy()
            for t,dz in((on-.16,.10),(on+.02,-.0025),(on+.10,0)): q.location=l0+Vector((0,0,dz));q.keyframe_insert('location',frame=t*FPS)
            q.scale=(0,0,0);q.keyframe_insert('scale',frame=(on-.17)*FPS);q.scale=(1,1,1);q.keyframe_insert('scale',frame=(on-.16)*FPS);A_.append(q)
    flag('chests',28.9,24.2,16.1,.040,c['chests']);flag('torches',28.9,33.2,16.1,.046,c['torches']);flag('house',39,81.2,16.0,.070,c['house'],side=True)
    # monitor
    SX,SY,SZ_=-.98,.20,1.115;sw,sh=.62,.34875;blk=mat('blk',col=(.012,.012,.014),rough=.45,spec=.35);[add(box(*q)) for q in(('bez',(sw+.045,.035,sh+.045),(SX,SY+.02,SZ_),blk,.006),('back',(sw*.6,.07,sh*.6),(SX,SY+.06,SZ_),blk,.02),('neck',(.07,.04,.2),(SX,SY+.07,.86),blk,.008),('foot',(.27,.20,.014),(SX,SY+.05,.757),blk,.005))]
    m=bpy.data.materials.new('screen');m.use_nodes=True;N=m.node_tree.nodes;K=m.node_tree.links;t=N.new('ShaderNodeTexImage');i=bpy.data.images.load(str(H/'out/scr/0000.jpg'));i.source='SEQUENCE';t.image=i;t.image_user.frame_duration=120;t.image_user.frame_start=int(c['rec']*FPS)+1;t.image_user.frame_offset=-1;t.image_user.use_auto_refresh=True;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Roughness'].default_value=.3;K.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.25;A_.append(plane('screen',sw,sh,(SX,SY,SZ_),m))
    add(light('AREA',(SX,SY-.03,SZ_),2.0,(.72,.88,1),sw,to=(SX,-2,SZ_-.35),sy=sh))
    kb=mat('kb',col=(.02,.02,.022),rough=.5);kc=mat('kc',col=(.05,.05,.055),rough=.6);add(box('kb',(.44,.14,.018),(SX,-.26,.76),kb,.005,(.05,0,0)));[add(box('k',(.0235,.0225,.009),(SX-.2+a*.0284,-.26-.054+r_*.027,.7735+(r_-2)*.0013),kc,.003,(.05,0,0))) for r_ in range(5) for a in range(15)];add(box('mouse',(.06,.105,.03),(SX+.34,-.27,.765),blk,.013))
    for d in(0,DB):
        model('desk_lamp_arm_01',(SX+.53+d,.33,TOP),2.6,.80);model('alarm_clock_01',(SX+.40+d,.16,TOP),.35,.8);model('book_encyclopedia_set_01',(SX-.26+d,-.02,TOP),.25,.8) if 0 else None;model('Camera_01',(SX+.02+d,-.47,TOP),.7,.9)
        l=light('SPOT',(SX+.42+d,.20,1.24),14 if not d else 0,(1,.62,.32),.03,to=(SX+.36+d,.02,TOP),spot=1.9,blend=.8)
        if d: flash(l,c['another']-.05,14)
    r=random.Random(9)
    for k,(n,x,y,w,a) in enumerate((('notes',-.30,-.50,.21,.22),('notes',.98,-.40,.21,-.30),('notes',.93,-.36,.21,.05),('p0',.27,-.47,.15,-.16),('p45',.86,-.52,.15,.12),('p75',.40,-.40,.15,.34),('p0',-.62,-.50,.15,.4))):
        from PIL import Image;q=Image.open(AR/f'{n}.jpg').size
        add(plane('sheet',w,w*q[1]/q[0],(x,y,TOP+.0004+k*.00012),pm2(n),(0,0,a),curl=.004,seg=10,seed=k))
    for d in(0,DB): model('magnifying_glass_01',(.98+d,-.50,TOP+.004),.6,.9)
    # photograph and stamp, only on the first desk
    PH=(.62,-.44);ph=plane('photo',.30,.30*1180/1868,(*PH,TOP+.0012),pm('photo'),(0,0,.07));wd=mat('stampwood',T('dark_wooden_planks','Diffuse'),tint=(.42,.25,.17),closest=False,rough=.42,spec=.35,scale=(.35,.35,1));rb=mat('rubber',col=(.09,.005,.005),rough=.7);e=link(bpy.data.objects.new('stamp',None))
    for q in((box('sb',(.150,.112,.022),(0,0,.020),wd,.004)),(box('sr',(.142,.104,.010),(0,0,.005),rb,.001))): q.parent=e
    me=bpy.data.meshes.new('knob');b=bmesh.new();bmesh.ops.create_cone(b,cap_ends=True,segments=48,radius1=.017,radius2=.013,depth=.075);b.to_mesh(me);b.free();me.materials.append(wd);kn=link(bpy.data.objects.new('kn',me));kn.location=(0,0,.066);kn.parent=e;me=bpy.data.meshes.new('ball');b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=48,v_segments=24,radius=.026);[setattr(f_,'smooth',True) for f_ in b.faces];b.to_mesh(me);b.free();me.materials.append(wd);kn=link(bpy.data.objects.new('kb_',me));kn.location=(0,0,.115);kn.parent=e
    h=c['fake'];STP=(PH[0]+.035,PH[1]-.005);e.rotation_euler=(0,0,.20)
    for t,z,y in((h-.60,.55,-.25),(h-.18,.16,-.02),(h,.0014,0),(h+.13,.0014,0),(h+.42,.20,-.06),(h+.75,.75,-.35)): e.location=(STP[0],STP[1]+y,TOP+z);e.keyframe_insert('location',frame=t*FPS)
    e.scale=(0,0,0);e.keyframe_insert('scale',frame=(h-.62)*FPS);e.scale=(1,1,1);e.keyframe_insert('scale',frame=(h-.60)*FPS);e.keyframe_insert('scale',frame=(h+.74)*FPS);e.scale=(0,0,0);e.keyframe_insert('scale',frame=(h+.78)*FPS)
    fk=decal('fake','fake.png',.146,(*STP,TOP+.0019),(0,0,.20));fk.hide_render=True;fk.keyframe_insert('hide_render',frame=0);fk.hide_render=False;fk.keyframe_insert('hide_render',frame=round(h*FPS)+1);hold(fk)
    # words on the wall
    yy=decal('y2010','y2010.png',1.02,(-.62,1.045,1.60),up(90),emit=0);yy.hide_render=False;yy.keyframe_insert('hide_render',frame=0);yy.hide_render=True;yy.keyframe_insert('hide_render',frame=int(p_*FPS));hold(yy);n0=len(S.sc.collection.objects)
    ti=mat('titlem',AR/'title.png',alpha=True,closest=False,rough=.8,emit=.0);tw=4.5;tl=plane('title',tw,tw*449/4165,(1.40,1.044,2.02),ti,up(90));b=ti.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];b.default_value=0;b.keyframe_insert('default_value',frame=round(c['title']*FPS)-1);b.default_value=.85;b.keyframe_insert('default_value',frame=round(c['title']*FPS));tl.hide_render=True;tl.keyframe_insert('hide_render',frame=0);tl.hide_render=False;tl.keyframe_insert('hide_render',frame=round(c['title']*FPS));hold(tl)
    g_=light('AREA',(1.40,.55,2.62),70,(1,.93,.84),5.2,to=(1.40,1.05,1.85),sy=.06);flash(g_,c['title'],60,.04)
    # the lamp over the desk: narrow, warm; a second for the other desk, cooler, later
    add(light('SPOT',(SX+.75,-.75,2.5),95,(.45,.62,1),.05,to=(SX+.45,.9,1.45),spot=1.0,blend=.8))
    for d,t_,col in((0,None,(1,.74,.47)),(DB,c['another']-.05,(.62,.80,1))):
        for loc,to,en,sp in(((MX-.55+d,-.75,2.0),(MX-.12+d,.12,TOP),150,.72),((MX+.75+d,.85,1.75),(MX+.25+d,.05,TOP),80,.95)):
            l=light('SPOT',loc,en,col,.035,to=to,spot=sp,blend=.75);
            if t_: flash(l,t_,en)
            else:
                k=c['port'];l.data.energy=en*.13;l.data.keyframe_insert('energy',frame=(k+.5)*FPS);l.data.energy=en;l.data.keyframe_insert('energy',frame=(k+1.25)*FPS)
    l=light('SPOT',(PH[0]-.35,-1.1,1.75),60,(1,.80,.58),.04,to=(*PH,TOP),spot=.50,blend=.8);l.data.energy=0;l.data.keyframe_insert('energy',frame=(c['people']-.5)*FPS);l.data.energy=48;l.data.keyframe_insert('energy',frame=(c['people']-.1)*FPS)
    # the second desk: the same things once more
    root=link(bpy.data.objects.new('desk2',None));root.location=(DB,0,0);cp={}
    for o in dict.fromkeys(A_):
        n=o.copy();link(n);cp[o]=n
        if n.type=='LIGHT': n.data=o.data.copy()
        n.parent=cp.get(o.parent,root)
    return dict(SX=SX,SY=SY,SZ=SZ_,sw=sw,sh=sh,CARD=CARD,PH=PH)
def camera(I):
    p=c['port'];D=(I['SX']-.0135*I['sw']+.001,I['SY'],I['SZ']-.098*I['sh']);co=P(32.5,28,13);U=lambda q,d:tuple(a+b for a,b in zip(q,d));CD=I['CARD'];PH=(*I['PH'],TOP)
    # when, where, looking at, lens, f-number, how it gets there ('l' even, 'e' eased, 'c' cut)
    K=[(0,(-.52,-1.30,1.06),(-.70,.45,1.27),32,1.6,'c'),
       (p-1.15,(-.64,-1.06,1.10),(-.76,.45,1.25),32,1.6,'l'),
       (p,(D[0],D[1]-.045,D[2]),(D[0],D[1],D[2]),30,8,'x'),
       (p+.001,P(32.2,35.7,13.35),P(32.4,21,13.0),20,11,'c'),
       (p+.50,P(32.4,31.5,13.6),P(32.2,21,12.8),20,11,'l'),
       (p+1.45,(MX-.52,-.60,1.22),(MX-.40,.13,.80),32,5.6,'e'),
       (c['he']+.15,(MX-.50,-.63,1.20),(MX-.39,.11,.80),32,5.6,'l'),
       (c['he']+.80,U(CD,(.075,-.30,.105)),CD,40,5.6,'e'),
       (c['chests']-.42,U(CD,(.055,-.275,.095)),CD,40,5.6,'l'),
       (c['chests']+.02,P(42.0,23.6,20.0),P(29.6,24.6,14.5),36,9,'e'),
       (c['torches']-.22,P(41.6,24.0,19.8),P(29.6,24.7,14.5),36,9,'l'),
       (c['torches']+.08,P(41.2,34.2,19.0),P(29.6,33.0,14.8),36,9,'e'),
       (c['and']-.18,P(40.9,33.8,18.8),P(29.6,33.0,14.8),36,9,'l'),
       (c['bridge']-.15,P(51.5,51.5,17.5),P(39,54.5,11.0),32,8,'e'),
       (c['pointing']-.30,P(49.5,55.0,16.3),P(39,59.5,11.3),32,8,'l'),
       (c['pointing']+.38,P(39.6,54.5,14.6),P(39,74,12.0),26,8,'e'),
       (c['house']+.32,P(39.7,64.0,15.0),P(39,83,14.2),28,8,'s'),
       (c['people']-.30,P(39.7,65.0,15.0),P(39,83,14.2),28,8,'l'),
       (c['people']+.35,(PH[0]-.02,PH[1]-.13,1.17),PH,34,5.6,'e'),
       (c['then']-.10,(PH[0]-.005,PH[1]-.10,1.12),PH,34,5.6,'l'),
       (c['another']+.60,(DB+MX-.42,-.80,1.25),(DB+MX-.36,.13,.80),32,4,'e'),
       (c['in']-.12,(DB+MX-.46,-.72,1.20),(DB+MX-.37,.13,.80),32,4,'l'),
       (c['title']-.02,(1.40,-4.05,1.62),(1.40,.6,1.44),27,5.6,'e'),
       (END,(1.40,-4.40,1.65),(1.40,.6,1.44),27,5.6,'l')]
    n=int(END*FPS)+3;O=np.zeros((n*2,9));T=np.arange(n*2)/FPS/2
    for a,b in zip(K,K[1:]):
        m=(T>=a[0])&(T<b[0]+(1 if b is K[-1] else 0));q=np.clip((T[m]-a[0])/(b[0]-a[0]),0,1);w=b[5]
        if w=='c': w='l'
        q=np.array([bez(x,.62,.30) for x in q]) if w=='e' else np.array([bez(x,.40,.62) for x in q]) if w=='s' else q**2.6 if w=='x' else q
        A=np.array([*a[1],*a[2],a[3],a[4],0.]);B=np.array([*b[1],*b[2],b[3],b[4],0.])
        if w=='x' or a[0]==K[1][0]:                                                           # the dive: the distance shrinks evenly to the eye
            d0,d1=abs(A[1]-I['SY']),abs(B[1]-I['SY']);u=np.array([bez(x,.55,.75) for x in np.clip((T[m]-a[0])/(b[0]-a[0]),0,1)]);d=np.exp(np.log(d0)*(1-u)+np.log(d1)*u);k=(d-d1)/(d0-d1);V=B+(A-B)*k[:,None];V[:,1]=I['SY']-d
        else: V=A+(B-A)*q[:,None]
        O[m]=V
    if True:                                                                                 # corners are rounded, cuts are not
        cut=int(np.searchsorted(T,p+.0005));g=np.exp(-.5*(np.arange(-7,8)/2.6)**2);g/=g.sum()
        for lo,hi in((0,cut),(cut,len(O))): seg=np.pad(O[lo:hi],((7,7),(0,0)),'edge');O[lo:hi]=np.stack([np.convolve(seg[:,j],g,'valid') for j in range(9)],1)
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
    O=Path(sys.argv[1]);O.mkdir(parents=True,exist_ok=True);t0=time.time();I=build();port=camera(I);ready(int(sys.argv[2]),int(sys.argv[3]));print('built',round(time.time()-t0),flush=True)
    for a in sys.argv[4:]:
        f=int(round(float(a[1:])*FPS)) if a[0]=='t' else int(a);p=O/f'{f:04d}.png'
        if p.exists() and a[0]!='t': continue
        t=time.time();S.sc.render.use_motion_blur=abs(f/FPS-port)>1.1/FPS;S.sc.frame_set(f);S.sc.render.filepath=str(O/f'tmp{f:04d}.png');bpy.ops.render.render(write_still=True);os.replace(S.sc.render.filepath,p);print('FRAME',f,round(time.time()-t,1),flush=True)
