import math,os,random,bpy,json
import sets as S,cam as C
from sets import *
HY=6.0                                             # runner's distance line in every world
R=lambda s:random.Random(s)
def fn(x,y,s=0): return math.sin(x*.31+s)+math.sin(y*.27+s*2)+.6*math.sin((x+y)*.53+s*3)
def bake(cf,focus,fstop,t0,t1,extra=()):
    c=link(bpy.data.objects.new('cam',bpy.data.cameras.new('cam')));S.sc.camera=c;c.data.lens=C.LENS;c.data.sensor_width=36;c.data.clip_start=.002;c.data.clip_end=2000;c.data.dof.use_dof=True;c.rotation_mode='XYZ'
    for f in range(int(t0*C.FPS)-1,int(t1*C.FPS)+3):
        t=f/C.FPS;x,y,z,yw,p,r=cf(max(0,t));c.location=(x,y,z);m=Matrix.Rotation(yw,3,'Z')@Matrix.Rotation(math.pi/2+p,3,'X')@Matrix.Rotation(r,3,'Z');c.rotation_euler=m.to_euler('XYZ',c.rotation_euler)
        c.data.dof.focus_distance=max(.01,focus(t,(x,y,z)));c.data.dof.aperture_fstop=fstop(t) if callable(fstop) else fstop
        c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_euler',frame=f);c.data.dof.keyframe_insert('focus_distance',frame=f);c.data.dof.keyframe_insert('aperture_fstop',frame=f)
        for g in extra:g(t,f)
def key(o,f,loc=None,rot=None):
    if loc is not None:o.location=loc;o.keyframe_insert('location',frame=f)
    if rot is not None:o.rotation_euler=rot;o.keyframe_insert('rotation_euler',frame=f)
# ------------------------------------------------------------ 1. his desk, at night
def slats(x,y,z,n,w,gap,rot):
    m=mat('slat',col=(.02,.02,.02))
    for i in range(n):box('s',(w,.004,gap*.62),(x,y,z+i*gap),m,rot=(0,0,rot))
def room1():
    world((.004,.006,.012),(.004,.004,.006),1)
    T=lambda n,k:A/f't/{n}_{k}.jpg'
    wall=mat('wall',T('painted_plaster_wall','Diffuse'),tint=(.20,.23,.27),closest=False,nor=T('painted_plaster_wall','nor_gl'),rough=.85,scale=(3,1.6,1),bump=1);plane('wall',7,3.6,(0,.62,1.5),wall)
    top=mat('desk',T('wood_table_001','Diffuse'),tint=(.42,.30,.22),closest=False,nor=T('wood_table_001','nor_gl'),rgh=T('wood_table_001','Rough'),scale=(2.2,.9,1),bump=.5,coat=.15);box('desk',(3.2,1.25,.045),(0,-.08,.7275),top,.004)
    blk=mat('blk',col=(.012,.012,.014),rough=.38,spec=.5);x,_,z,w,h=C.SCR
    box('bezel',(w+.022,.03,h+.022),(x,.0165,z),blk,.004);box('back',(w*.6,.05,h*.6),(x,.05,z),blk,.02);box('neck',(.05,.03,.3),(x,.075,.88),blk,.008);box('foot',(.27,.19,.012),(x,.05,.757),blk,.005)
    scr=mat('screen',ART/'page.jpg',emit=1.7,closest=False,col=(0,0,0),rough=.25,spec=.3);[scr.node_tree.links.remove(l) for l in list(scr.node_tree.links) if l.to_socket.name=='Base Color'];plane('screen',w,h,(x,0,z),scr)
    # keyboard and mouse
    kb=mat('kb',col=(.02,.02,.022),rough=.5,spec=.4);kc=mat('kc',col=(.035,.035,.04),rough=.6,spec=.3);box('kb',(.44,.14,.018),(-.05,-.36,.76),kb,.005,(.05,0,0))
    for r in range(5):
        for i in range(15):box('k',(.0235,.0225,.009),(-.05-.2+i*.0284,-.36-.054+r*.027,.7735+(r-2)*.0013),mat('kg',col=(.05,.35,.03),emit=.5,rough=.6) if (r,i) in((3,2),(2,1),(2,2),(2,3)) else kc,.003,(.05,0,0))
    box('mouse',(.062,.11,.032),(.29,-.37,.766),blk,.015)
    # the mask
    import bmesh
    me=bpy.data.meshes.new('mask');b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=96,v_segments=64,radius=1);uv=b.loops.layers.uv.new()
    for f in b.faces:
        f.smooth=True
        for l in f.loops:l[uv].uv=(.5+l.vert.co.x*.5,.5+l.vert.co.z*.5)
    b.to_mesh(me);b.free();me.materials.append(mat('mask',ART/'mask.png',closest=False,rough=.42,spec=.45,coat=.12));o=link(bpy.data.objects.new('mask',me));o.scale=(.112,.075,.112);o.location=(.475,-.17,.866);o.rotation_euler=(-.10,.06,.42)
    model('desk_lamp_arm_01',(-.66,.12,.84),2.5,.86);model('book_encyclopedia_set_01',(-1.28,.33,.75),0,1);model('potted_plant_04',(.82,.22,.75),.4,1.0);model('gaming_console',(.90,-.16,.75),-.5,.8);model('Camera_01',(-.56,-.33,.75),1.0,.9)
    model('alarm_clock_01',(-.43,.10,.75),.25,.8)
    # light: warm lamp, cold window through blinds, green strip behind the desk, the screen itself
    light('SPOT',(-.52,-.06,1.42),60,(1,.60,.28),.03,to=(-.50,-.2,.75),spot=1.9,blend=.8);light('AREA',(0,.52,.80),9,(.22,1,.10),1.9,to=(0,.62,1.25),sy=.05)
    light('SPOT',(3.2,-3.4,3.3),1100,(.42,.60,1),.02,to=(.55,.6,1.45),spot=.62,blend=.3);slats(1.95,-1.72,1.35,34,3.2,.075,.86)
    light('AREA',(x,-.05,z),2.6,(.95,1,.95),w,to=(x,-2,z-.35),sy=h);light('AREA',(1.6,-1.2,2.0),2.2,(.5,.62,1),.8,to=(.4,-.1,.85))
    def foc(t,p):
        m=math.dist(p,(.45,-.21,.866));s=max(.03,abs(p[1]));return C.lg(m,s,C.E(t,.75,1.75,.5,.6))
    bake(C.room1,foc,lambda t:1.5,0,4.0)
# ------------------------------------------------------------ worlds
AXE=dict(armor=True,hold='iron_axe',arm=(-1.15,0,-.30),d=(-.30,.05,1),blade=(-.75,-.65,0))
def day(word=False):
    fog=(38,(.62,.80,1.0),.85);world((.13,.34,.82),(.62,.80,1.0),1.0,(.35,(.36,.62,.98)));Bk={};P=[];r=R(4)
    for x in range(-34,43):
        for y in range(-26,62):
            h=int(round(fn(x,y)*.55-.1 if abs(x)>5 or y>30 else 0));h+=max(0,int((abs(x)-13)*.32))+max(0,int((y-34)*.28))
            Bk[x,y,h]='grass'
            for d in range(1,3):Bk[x,y,h-d]='dirt'
            q=r.random()
            if q<.17 and abs(x)>1.4:P.append((x,y,h+1,'grass',GT))
            elif q<.19 and abs(x)>1.4:P.append((x,y,h+1,r.choice(['poppy','dandelion']),None))
    for i,(x,y) in enumerate([(-9,16),(-13,24),(11,19),(15,27),(-7,33),(9,36),(-17,12),(18,10),(3,42),(-22,30),(24,33),(-11,2),(13,-6),(-10,-12)]):
        g=max((k[2] for k in Bk if k[0]==x and k[1]==y and Bk[k]=='grass'),default=0);tree(Bk,x,y,g+1,5+i%2,seed=i)
    g=link(bpy.data.objects.new('ground',None));o=voxels('w',Bk,fog,parent=g);p=plants('p',P,fog,g);o.location=p.location=(-.5,0,0)
    cl={};
    for i in range(26):
        cx,cy=r.randint(-70,80),r.randint(30,130)
        for a in range(r.randint(3,8)):
            for b in range(r.randint(2,6)):cl[cx+a+r.randint(0,2),cy+b,0]='cloud'
    v=voxels('cl',cl,(120,(.62,.80,1.0),.6),2.2);v.location=(0,-20,25)
    light('SUN',(0,0,9),4.6,(1,.93,.80),.012,rot=(math.radians(52),0,math.radians(38)))
    HAZE=[n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='MAP_RANGE'];D=player('Dream',(0,HY,1))
    # the hunters run on the ground behind him, each with their own stride; now and then one jumps, as players do
    HS=[('GeorgeNotFound',-1.75,1.9,.10,0.),('Sapnap',1.8,2.2,-.10,2.1),('BadBoyHalo',-3.3,3.4,.16,4.0),('awesamdude',3.35,3.7,-.16,1.2),('Antfrost',-1.05,4.9,.05,3.1),('CaptainPuffy',1.3,5.2,-.05,5.2)]
    Q=[player(n,(x,HY+y,1),a,**AXE) for n,x,y,a,_ in HS]
    def stride(J,t,ph,f,arm=True):                 # his face is painted across chest and arms, so his arms stay tight
        w=(t*8.6+ph);s_=math.sin(w);bob=.075*abs(math.cos(w));key(J['rl'],f,rot=(-s_*.92,0,0));key(J['ll'],f,rot=(s_*.92,0,0));key(J['la'],f,rot=(-s_*(.22 if arm else .85),0,0 if arm else .06))
        if arm:key(J['ra'],f,rot=(s_*.22,0,0))
        else:key(J['ra'],f,rot=(-1.15+.13*s_,0,-.30))
        key(J['hip'],f,(0,.02,12*PX),(.13,0,.05*s_));return bob
    if word:                                      # matte pass: the word stands on the grass behind the hunters, everything nearer cuts it out
        for m in bpy.data.materials:
            if not m.use_nodes:continue
            N=m.node_tree.nodes;K=m.node_tree.links;o=N['Material Output'];h=N.new('ShaderNodeHoldout');im=[x for x in N if x.type=='TEX_IMAGE'];leaf=any(k in m.name for k in('leaves','pl','skin2','iron')) and im
            if leaf:tr=N.new('ShaderNodeBsdfTransparent');x=N.new('ShaderNodeMixShader');K.new(im[0].outputs[1],x.inputs[0]);K.new(tr.outputs[0],x.inputs[1]);K.new(h.outputs[0],x.inputs[2]);K.new(x.outputs[0],o.inputs[0])
            else:K.new(h.outputs[0],o.inputs[0])
        v.hide_render=True;import typo,cv2;a=typo.mask('UNCUT','poster',600,.10,.02);p=ART/'uncut.png';cv2.imwrite(str(p),(np.dstack([np.ones_like(a)]*3+[a])*255).astype(np.uint8));W_=10.2;Hh=W_*a.shape[0]/a.shape[1]
        w_=bpy.data.materials.new('wordm');w_.use_nodes=True;N=w_.node_tree.nodes;K=w_.node_tree.links;t_=N.new('ShaderNodeTexImage');t_.image=img(p);e=N.new('ShaderNodeEmission');tr=N.new('ShaderNodeBsdfTransparent');x=N.new('ShaderNodeMixShader');K.new(t_.outputs[1],x.inputs[0]);K.new(tr.outputs[0],x.inputs[1]);K.new(e.outputs[0],x.inputs[2]);K.new(x.outputs[0],N['Material Output'].inputs[0])
        wd=plane('word',W_,Hh,(0,0,0),w_)
        for f in range(80,128):key(wd,f,(1.35,HY+8.2,C.L(1.0-Hh*.4,2.35+Hh/2,C.E(f/24,3.45,4.25,.2,.8))))
    def ani(t,f):
        # looking in through the thumbnail: haze starts at the glass, nothing in front of it exists
        d=max(0.,-C.world(max(0,t))[1]);S.sc.camera.data.clip_start=max(.02,d*.985);S.sc.camera.data.keyframe_insert('clip_start',frame=f)
        for mr in HAZE:
            for i,b in((1,38*.35),(2,38*2.2)):mr.inputs[i].default_value=b+d;mr.inputs[i].keyframe_insert('default_value',frame=f)
        key(g,f,(0,1+5.4*(t-4.0),0));z=stride(D,t,0,f);key(D['root'],f,(.05*math.sin(t*2.1),HY,1+z));key(D['head'],f,rot=(-.10,0,.16*math.sin(t*1.9)))
        for J,(n,x,y,a,ph) in zip(Q,HS):
            z=stride(J,t,ph,f,False);u=((t+ph*.37)%1.9)/.62;hop=0.95*4*u*(1-u) if u<1 else 0;gain=.75*max(0,t-3.0);key(J['root'],f,(x*C.L(.80,1,C.E(t,2.7,4.2,.5,.6)),HY+y-gain*.35,1+z*(hop==0)+hop));key(J['head'],f,rot=(-.13,0,-a*.5+.08*math.sin(t*2.3+ph)))
    bake(C.world,lambda t,p:max(.5,HY-p[1]),lambda t:.55 if t>3.6 else 4,2.2,7.7,[ani])
def trunk():
    world((.05,.05,.07),(.03,.03,.04),1);Bk={}
    for z in range(-2,9):Bk[0,0,z]='log'
    o=voxels('t',Bk,None,1.12);o.location=(3.45,4.15,0);Bl={};r=R(2)
    for x in range(-3,4):
        for y in range(-1,2):
            for z in(0,1):
                if r.random()<.75:Bl[x,y,z]='leaf'
    light('SUN',(0,0,9),9,(1,.62,.30),.02,rot=(math.radians(70),0,math.radians(100)));light('SUN',(0,0,9),1.6,(.7,.85,1),.05,rot=(math.radians(55),0,math.radians(-60)));light('SUN',(0,0,5),.5,(1,.9,.8),.3,rot=(math.radians(80),0,0))
    bake(C.world,lambda t,p:max(.5,HY-p[1]),.55,4.2,5.7)
# ------------------------------------------------------------ 5. the room with the wall
def curve(P,m,r=.0012,sag=.02):
    c=bpy.data.curves.new('st','CURVE');c.dimensions='3D';c.bevel_depth=r;s=c.splines.new('POLY');a,b=Vector(P[0]),Vector(P[1]);n=14;s.points.add(n)
    for i in range(n+1):
        u=i/n;p=a.lerp(b,u);p.z-=sag*4*u*(1-u);p.y-=.004*4*u*(1-u);s.points[i].co=(*p,1)
    c.materials.append(m);link(bpy.data.objects.new('st',c))
def corkmat():
    m=bpy.data.materials.new('cork');m.use_nodes=True;N=m.node_tree.nodes;K=m.node_tree.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=.95;b.inputs['Specular IOR Level'].default_value=.12
    g=N.new('ShaderNodeNewGeometry');v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=210;n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=75;n.inputs['Detail'].default_value=8;n.inputs['Roughness'].default_value=.75
    for x in(v,n):K.new(g.outputs['Position'],x.inputs['Vector'])
    s=N.new('ShaderNodeSeparateColor');K.new(v.outputs['Color'],s.inputs[0]);mx=N.new('ShaderNodeMath');mx.operation='MULTIPLY_ADD';K.new(s.outputs[0],mx.inputs[0]);mx.inputs[1].default_value=.42;K.new(n.outputs[0],mx.inputs[2])
    r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.36;e[0].color=(.055,.028,.013,1);e[1].position=.98;e[1].color=(.50,.31,.165,1);q=e.new(.56);q.color=(.255,.145,.07,1);K.new(mx.outputs[0],r.inputs[0]);K.new(r.outputs[0],b.inputs['Base Color'])
    u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=.45;u.inputs['Distance'].default_value=.0015;K.new(mx.outputs[0],u.inputs['Height']);K.new(u.outputs[0],b.inputs['Normal']);return m
def room2():
    world((.006,.004,.004),(.004,.003,.003),1);T=lambda n,k:A/f't/{n}_{k}.jpg'
    w=mat('panel',T('dark_paneled_wood','Diffuse'),tint=(1.0,.50,.32),closest=False,nor=T('dark_paneled_wood','nor_gl'),rgh=T('dark_paneled_wood','Rough'),scale=(4,2,1),bump=1,spec=.35);plane('wall',7.6,3.8,(-.6,.12,1.7),w)
    model('modern_wooden_cabinet',(.18,-.20,.0),0,1.18);tv=model('Television_01',(0,-.20,.785),0,1)
    x,y,z=C.TVc;hold=bpy.data.materials.new('hold');hold.use_nodes=True;n=hold.node_tree;h=n.nodes.new('ShaderNodeHoldout');n.links.new(h.outputs[0],n.nodes['Material Output'].inputs[0])
    n_=40;V=[(0,0,0)];
    for i in range(n_):
        a=2*math.pi*i/n_;c,s_=math.cos(a),math.sin(a);q=5.5;V.append((math.copysign(abs(c)**(2/q),c)*C.TVw/2,0,math.copysign(abs(s_)**(2/q),s_)*C.TVh/2))
    o=mesh('tvhole',V,[(0,i+1,(i+1)%n_+1) for i in range(n_)],[(0,0)]*(3*n_),[hold]);o.location=(x,y-.004,z)
    light('AREA',(x,y-.03,z),14,(1,.42,.16),C.TVw,to=(x,-3,z-.3),sy=C.TVh)
    # warm wall lamp on the right, a picture light over the board, faint cool fill
    model('industrial_wall_lamp',(.98,.10,1.62),0,1.0);light('POINT',(.98,-.12,1.62),55,(1,.52,.20),.06);model('book_encyclopedia_set_01',(.42,-.22,.80),0,.95);model('potted_plant_01',(1.42,-.32,0),.5,1.15);model('magnifying_glass_01',(-.62,-.33,.812),.7,1,rx=-math.pi/2)
    model('cassette_player',(-.48,-.18,.80+.105),-.25,.95)
    cx,_,cz=C.BOARD;cx-=.0;cork=corkmat()
    box('board',(1.62,.02,1.16),(cx,.095,cz),cork);fr=mat('frame',T('wood_table_worn','Diffuse'),tint=(.35,.20,.12),closest=False,scale=(3,.12,1),rough=.5)
    for sz in(-1,1):box('f',(1.70,.04,.045),(cx,.088,cz+sz*.60),fr,.006);box('f',(.045,.04,1.24),(cx+sz*.832,.088,cz),fr,.006)
    light('SPOT',(cx+.35,-1.05,cz+1.5),215,(1,.80,.55),.05,to=(cx+.08,.08,cz-.10),spot=1.05,blend=.7);light('AREA',(cx-1.6,-1.6,1.5),9,(.45,.6,1),1,to=(cx,0,cz))
    r=R(12);red=mat('red',col=(.55,.01,.01),rough=.6);pin=mat('pin',col=(.62,.02,.02),rough=.2,spec=.6,coat=.5);px=[]
    def card(n,dx,dz,w,asp,rot,d=0,emit=0,curl=.0):
        m=mat('pr_'+n,ART/f'{n}.jpg',closest=False,rough=.55,spec=.25);o=plane(n,w,w*asp,(cx+dx,.080-d*.006,cz+dz),m,(math.pi/2,rot,0),curl=curl or .02,seg=14,seed=len(px));p=(cx+dx+math.sin(rot)*w*asp*.45*1,.072-d*.006-.012,cz+dz+w*asp*.45);px.append(p)
        me=bpy.data.meshes.new('pin');b=bmesh_ball(me);me.materials.append(pin);q=link(bpy.data.objects.new('pin',me));q.location=p;q.scale=(.0085,)*3;return p
    a=1423/1100
    c1=card('dex',-.50,.37,.50,951/1498,-.035,1);c2=card('pcg',.52,.33,.42,1264/1498,.045,1);c3=card('clock',-.52,-.02,.50,1084/1872,.03,1);card('rep1',-.63,-.37,.27,a,-.06);c5=card('rep10',-.36,-.40,.27,a,.05,1);c6=card('crit',.66,-.20,.27,a,-.04,0);c7=card('reb',.44,-.37,.27,a,.05,1);c8=card('s4',.03,.44,.36,808/1368,-.05,1);c9=card('s1',-.05,-.43,.33,808/1368,.04,0);card('s3',.66,.02,.30,808/1368,-.03,2)
    fx,fz=C.PRINT[0]-cx,C.PRINT[2]-cz;c0=card('food',fx-.0655,fz,.50,816/2224,.035,3,curl=.012);card('s2',fx-.03,fz+.215,.30,808/1368,-.06,1)
    st=red
    if os.environ.get('THREADS'): [curve((p,q),st) for p,q in((c1,c0),(c2,c0),(c3,c0),(c6,c0),(c8,c2))]      # the threads move now: comp.py draws them (threads.json = where they are pinned)
    __import__('json').dump([[list(p),list(q)] for p,q in((c1,c0),(c2,c0),(c3,c0),(c6,c0),(c8,c2))],open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'threads.json'),'w'))
    light('AREA',(1.7,-2.2,2.5),34,(1,.50,.24),.9,to=(-.2,0,.9));ch=model('mid_century_lounge_chair',(-.66,-1.36,-.16),math.pi+.35,1.04);light('AREA',(-1.5,-.55,1.9),16,(1,.62,.34),.5,to=(-.66,-1.36,.7))   # low enough to see the wall over it, with an edge of light
    def foc(t,p):
        k=C.E(t,10.2,11.5,.5,.6);return C.L(max(.05,C.TVc[1]-p[1]),abs(.07-p[1]),k)
    bake(C.room2,foc,lambda t:C.L(1.3,2.0,C.E(t,12,14.5)),8.0,15.5)
def bmesh_ball(me):
    import bmesh;b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=20,v_segments=14,radius=1)
    for f in b.faces:f.smooth=True
    b.to_mesh(me);b.free()
F=24.
PASS=dict(room1=(room1,0,75/F,7),day=(day,56/F,123/F,5),word=(lambda:day(True),85/F,123/F,8),trunk=(trunk,109/F,126/F,5),room2=(room2,199/F,C.DUR,6))
