import math,random,bpy,json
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
def run(J,t,ph,sp=9.5,amp=.95):
    s=math.sin(t*sp+ph);return dict(ra=-s*amp*.9,la=s*amp*.9,rl=s*amp,ll=-s*amp)
def runner(x=0,y=HY,z=1.0,rot=0,**k): return player(ART/'runner.png',(x,y,z),rot,**k)
def axe(d,n):
    d=Vector(d).normalized();n=Vector(n);n=(n-d*n.dot(d)).normalized();s=n.cross(d);h=math.sqrt(.5);x=d*h+s*h;z=d*h-s*h   # sprite diagonal -> d, face normal -> n
    return Matrix((x,x.cross(-z) if 0 else z.cross(x),z)).transposed().to_euler()
AX=axe((-.12,-.75,-.66),(.55,-.6,.6))
def day():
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
    HAZE=[n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='MAP_RANGE'];D=runner();sk=[(H.parent/'dream/assets/mc/entity'/f'{n}.png') for n in('steve','alex')]
    HS=[(-3.0,HY+1.3,1.25,.55,0),(-2.75,HY+3.3,2.0,.35,1),(-1.35,HY+5.2,2.7,.15,0),(1.45,HY+5.1,2.75,-.15,1),(2.8,HY+3.2,2.05,-.35,0),(3.05,HY+1.2,1.3,-.55,1)]
    Q=[player(sk[s],(x,y,z),a,armor=True,hold='iron_axe',hr=AX,pose=(2.4,.6,.7,-.5),lean=-.0,head=(.25,0),slim=s==1) for x,y,z,a,s in HS]
    def ani(t,f):
        # looking in through the thumbnail: haze starts at the glass, nothing in front of it exists
        d=max(0.,-C.world(max(0,t))[1]);S.sc.camera.data.clip_start=max(.02,d*.985);S.sc.camera.data.keyframe_insert('clip_start',frame=f)
        for mr in HAZE:
            for i,b in((1,38*.35),(2,38*2.2)):mr.inputs[i].default_value=b+d;mr.inputs[i].keyframe_insert('default_value',frame=f)
        key(g,f,(0,1+4.6*(t-4.0),0));q=run(D,t,0);[key(D[k],f,rot=(-v,0,0)) for k,v in q.items()];key(D['hip'],f,(0,0,12*PX+.05*abs(math.sin(t*9.5))),(-.0+.16,0,0));key(D['head'],f,rot=(-.12,0,.14*math.sin(t*1.7)))
        for i,(J,(x,y,z,a,s)) in enumerate(zip(Q,HS)):
            e=1-math.exp(-max(0,t-2.4)*1.1);up=math.sin(min(1,max(0,(t-2.3+i*.05)/3.6))*math.pi)
            key(J['root'],f,(x*C.L(.62,.94,C.E(t,2.7,4.3,.5,.6)),y-.75*e,1+(z-1)*(.55+.55*up)),(0,0,a));sw=math.sin(t*3.2+i);key(J['ra'],f,rot=(-(2.45+.35*sw),0,0));key(J['rl'],f,rot=(-(.75+.25*sw),0,0));key(J['ll'],f,rot=(.55+.2*sw,0,0));key(J['la'],f,rot=(-.5+.3*sw,0,0))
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
    bake(C.world,lambda t,p:max(.5,HY-p[1]),.55,4.8,7.8)
def hero2(): return runner(C.X2,HY,1.0,-.42,hold='iron_axe',hr=(.25,-.75,.35),pose=(.30,-.12,.0,.0),head=(.04,.34))
def dusk():
    fog=(75,(1.0,.40,.15),.80);world((.05,.09,.28),(1.0,.36,.10),1.15,(.32,(.95,.34,.22)));Bk={};P=[];r=R(9);X=int(C.X2)
    for x in range(X-46,X+46):
        for y in range(1,74):
            d=math.hypot(x-X,(y-6)*1.0);lake=y>11+fn(x,0)*.8 and y<46+fn(x,5)*3
            if lake:Bk[x,y,-3]='water';continue
            h=int(round(fn(x,y,2)*.5)) if y<14 and d>3 else 0
            if y>=46:h=int((y-46)*.45+fn(x,y,1)*1.6+5*max(0,math.sin(x*.12+1)))
            if y<14 and abs(x-X)>7:h+=int((abs(x-X)-7)*.5)
            for q in range(h,-4 if y<48 else h-3,-1):Bk[x,y,q]='grass' if q==h else('dirt' if q>h-3 else'stone')
            if 4<=y<13 and r.random()<.25 and d>1.4:P.append((x,y,h+1,'grass',(.42,.52,.13)))
    for i,(x,y) in enumerate([(X-9,9),(X+9,8),(X-13,12),(X+13,11),(X+11,5),(X-12,5)]):
        g=max((k[2] for k in Bk if k[0]==x and k[1]==y),default=0);tree(Bk,x,y,g+1,6,seed=i+20)
    voxels('w',Bk,fog).location=(-.5,-.5,0);plants('p',P,fog).location=(-.5,-.5,0)
    sun=mat('sunq',col=(1,.72,.32),emit=26);plane('sun',9,9,(X-26,118,23),sun);J=hero2()
    light('SUN',(0,0,9),7,(1,.50,.20),.01,to=(26,-118,-22));light('SUN',(0,0,9),1.5,(1,.70,.52),.4,rot=(math.radians(62),0,math.radians(-35)))
    cl={}
    for i in range(24):
        cx,cy=r.randint(-60,60),r.randint(40,90)
        for a in range(r.randint(4,10)):
            for b in range(r.randint(1,4)):cl[cx+a,cy+b,0]='cloud'
    M['cloud']=mat('cloud2',col=(1,.55,.42),emit=.55,rough=1);v=voxels('cl',cl,(150,(1.0,.42,.16),.6),2.2);v.location=(0,-10,30)
    bake(C.world,lambda t,p:max(.5,HY-p[1]),.6,5.3,8.7)
def nether():
    fog=(30,(.42,.055,.02),.93);world((.10,.012,.008),(.34,.04,.012),1.0);Bk={};r=R(6);X=int(C.X2)
    for x in range(X-40,X+40):
        for y in range(1,66):
            isl=math.hypot((x-X)*.8,y-6)<5.2+fn(x,y)*.5;far=fn(x,y,4)>1.75 and y>14
            if isl:
                for q in range(0,-5,-1):Bk[x,y,q]='nether' if (x*7+y*13)%11 else'black'
            elif far:
                top=int(2+fn(x,y,1)*2.5)
                for q in range(-3,top):Bk[x,y,q]='basalt'
            elif abs(x-X)>14+fn(0,y,3)*3 and y>3:
                top=int((abs(x-X)-13)*.9+fn(x,y,2)*2)
                for q in range(max(-3,top-4),top+1):Bk[x,y,q]='nether'
            else:Bk[x,y,-3]='lava'
            c=int(15+fn(x,y,7)*2.2)
            for q in range(c,c+2):Bk[x,y,q]='nether'
            if fn(x,y,9)>2.05:
                for q in range(1,2+r.randint(0,3)):Bk[x,y,c-q]='glow'
    # a fortress bridge on the horizon
    for x in range(X-40,X+40):
        for y in(40,41,42):Bk[x,y,8]='brick'
        for y in(40,42):Bk[x,y,9]='brick'
        if (x-X)%11==0:
            for q in range(-3,8):
                for y in(40,41,42):Bk[x,y,q]=Bk[x+1,y,q]='brick'
    voxels('w',Bk,fog).location=(-.5,-.5,0);hero2()
    light('AREA',(X-3.5,HY+5,-1.6),900,(1,.34,.07),7,to=(X,HY,2));light('AREA',(X+6,HY-1,-1.5),420,(1,.42,.10),5,to=(X,HY,1.8));light('AREA',(X-3.4,HY-3.6,4.2),330,(1,.66,.42),2.2,to=(X,HY,1.9));light('SPOT',(X+3,HY+5,5),900,(1,.30,.08),.3,to=(X,HY,2),spot=.9)
    em=mat('ember',col=(1,.42,.08),emit=14);E_=[]
    for i in range(90):o=box('e',(.016,)*3,(0,0,0),em);E_.append((o,r.uniform(-7,7),r.uniform(1.5,16),r.uniform(-2,6),r.uniform(.4,1.2),r.uniform(0,6)))
    def ani(t,f):
        for o,x,y,z,v,p in E_:key(o,f,(X+x+.35*math.sin(t*1.3+p),y,-2+((z+t*v)%8)))
    bake(C.world,lambda t,p:max(.5,HY-p[1]),lambda t:.6 if t<9 else 4,6.8,10.2,[ani])
# ------------------------------------------------------------ 5. the room with the wall
def curve(P,m,r=.0012,sag=.02):
    c=bpy.data.curves.new('st','CURVE');c.dimensions='3D';c.bevel_depth=r;s=c.splines.new('POLY');a,b=Vector(P[0]),Vector(P[1]);n=14;s.points.add(n)
    for i in range(n+1):
        u=i/n;p=a.lerp(b,u);p.z-=sag*4*u*(1-u);p.y-=.004*4*u*(1-u);s.points[i].co=(*p,1)
    c.materials.append(m);link(bpy.data.objects.new('st',c))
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
    cx,_,cz=C.BOARD;cx-=.0;cork=mat('cork',T('cardboard_box_01','Diffuse'),tint=(.80,.50,.27),closest=False,nor=T('cardboard_box_01','nor_gl'),rough=.95,scale=(1.3,.9,1),bump=1)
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
    for p,q in((c1,c0),(c2,c0),(c3,c0),(c6,c0),(c8,c2)):curve((p,q),st)
    # the pen ring round the drumsticks
    t=bpy.data.curves.new('ring','CURVE');t.dimensions='3D';t.bevel_depth=.0014;s=t.splines.new('POLY');n=90;s.points.add(n)
    for i in range(n+1):
        a_=-.5+i/n*2*math.pi*1.06;k=1+.03*math.sin(a_*2.3)+.05*i/n;s.points[i].co=(math.cos(a_)*.122*k,0,math.sin(a_)*.036*k,1)
    t.materials.append(mat('pen',col=(.62,.012,.012),rough=.7));o=link(bpy.data.objects.new('ring',t));o.location=(C.PRINT[0],.080-.018-.0032,C.PRINT[2]);o.rotation_euler=(0,.035,0)
    light('AREA',(1.7,-2.2,2.5),34,(1,.50,.24),.9,to=(-.2,0,.9));ch=model('mid_century_lounge_chair',(-.62,-1.42,.02),math.pi+.35,1.12)
    def foc(t,p):
        k=C.E(t,10.2,11.5,.5,.6);return C.L(max(.05,C.TVc[1]-p[1]),abs(.07-p[1]),k)
    bake(C.room2,foc,lambda t:C.L(1.3,2.0,C.E(t,12,14.5)),8.0,15.5)
def bmesh_ball(me):
    import bmesh;b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=20,v_segments=14,radius=1)
    for f in b.faces:f.smooth=True
    b.to_mesh(me);b.free()
F=24.
PASS=dict(room1=(room1,0,75/F,10),day=(day,56/F,156/F,8),trunk=(trunk,141/F,159/F,8),dusk=(dusk,144/F,203/F,8),nether=(nether,173/F,243/F,8),room2=(room2,215/F,C.DUR,11))
