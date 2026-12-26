"""The places of the film.  Blender builds each one and computes its light once (two light groups, so a room can be re-lit per scene);
r3d.py then flies a camera through it.   bv/bin/python rooms.py NAME [res] [spp]"""
import sys,math,random,json,bpy,numpy as np
from pathlib import Path
HERE=Path(__file__).parent;INTRO=HERE.parent/'intro';sys.path.insert(0,str(INTRO));sys.path.insert(1,str(HERE))
import sets as S
from sets import mat,box,plane,light,model,world,voxels,plants,tree,mesh,link
from mathutils import Matrix,Vector
T=lambda n,k='Diffuse':INTRO/f'assets/t/{n}_{k}.jpg'
F_=lambda n:HERE.parent/f'film/assets/t/{n}.jpg'                       # already carry their own relief light
ST=[];GRP={}
def lamp(g,*a,**k): o=light(*a,**k);GRP[o.name]=g;return o
def station(kind,pos,w,h,yaw=0,pitch=0,**k):
    """a place where something can be shown. yaw 0 faces -Y (towards the viewer), pitch 90 lies flat, face up"""
    ST.append(dict(kind=kind,pos=pos,w=w,h=h,yaw=yaw,pitch=pitch,**k))
def basis(q): return Matrix.Rotation(math.radians(q['yaw']),3,'Z')@Matrix.Rotation(math.radians(-q['pitch']),3,'X')
C1=lambda n,f,sc,t=None,r=.8,**k:mat(n,F_(f),tint=t,closest=False,rough=r,scale=sc,**k)
# ─────────────
def hall():
    world((.010,.013,.02),(.006,.007,.01),1);R=random.Random(1);L=50
    con=C1('con','brushed_concrete',(9,1.2,1),(.62,.64,.68));flo=C1('flo','brushed_concrete',(2,18,1),(.20,.21,.23),.12);cei=C1('cei','concrete_wall_008',(2,18,1),(.25,.26,.28));blk=mat('steel',col=(.03,.032,.036),rough=.4,metal=.6)
    for x,r in((-2.8,math.pi/2),(2.8,-math.pi/2)): plane('w',L,4.2,(x,L/2-2,2.1),con,(math.pi/2,0,r))
    plane('floor',5.6,L,(0,L/2-2,0),flo,(0,0,0));plane('ceil',5.6,L,(0,L/2-2,4.2),cei,(math.pi,0,0));plane('end',5.6,4.2,(0,L-2,2.1),con)
    pil=C1('pil','concrete_wall_008',(.5,1.2,1),(.50,.52,.56))
    for i in range(9):
        y=.6+i*5.4
        for x in(-2.62,2.62): box('p',(.36,.62,4.2),(x,y,2.1),pil,.012)
        box('b',(5.6,.42,.38),(0,y,4.02),pil,.01)
        for x in(-1,1): box('rail',(.05,5.0,.05),(x*1.25,y+2.7,3.86),blk)
        for q,x in enumerate((-1,1)):
            yy=y+2.7+(.55 if q else -.35);station('wall',(x*2.70,yy,1.86),3.1,1.95,yaw=-90*x);box('sp',(.10,.22,.10),(x*1.25,yy,3.76),blk,.01,(.6*0,0,0));lamp(0,'SPOT',(x*.95,yy,3.70),190,(1,.80,.58),.05,to=(x*2.8,yy,1.75),spot=1.02,blend=.75)
        station('stand',(0,y+3.4,1.55),3.7,2.1);lamp(1,'AREA',(0,y+2.0,3.95),34,(.52,.70,1),.18,to=(0,y+2.0,0),sy=3.2)
        if i%2: box('bench',(.42,1.5,.07),(0,y+1.1,.43),blk,.01);[box('leg',(.36,.06,.42),(0,y+1.1+q,.21),blk) for q in(-.6,.6)]
    lamp(1,'AREA',(0,L-2.4,2.1),260,(.60,.76,1),4.6,to=(0,0,1.8),sy=3.6);return dict(center=(0,14,1.7),mirror=0.)
def cinema():
    world((.004,.004,.006),(.002,.002,.003),1);wal=C1('wal','Fabric030',(5,2,1),(.55,.12,.10));flo=C1('flo','Fabric030',(6,6,1),(.30,.07,.07));cei=mat('cei',col=(.02,.02,.022));sea=C1('sea','Fabric030',(1,1,1),(.95,.15,.12),.8);blk=mat('blk',col=(.02,.02,.022),rough=.5);gold=mat('gold',col=(.55,.36,.12),rough=.35,metal=.8)
    plane('floor',16,22,(0,3,0),flo,(0,0,0));plane('ceil',16,22,(0,3,6.6),cei,(math.pi,0,0));plane('back',16,6.6,(0,13.2,3.3),cei);plane('front',16,6.6,(0,-8,3.3),wal,(math.pi/2,0,math.pi))
    for sx in(-1,1):
        n=90;V=[];U=[];F=[]
        for i in range(n+1):
            y=-8+21.2*i/n;x=sx*(7.6+.13*math.sin(i*1.45));V+=[(x,y,0),(x,y,6.6)];U+=[(i/n,0),(i/n,1)]
        for i in range(n): F.append((2*i,2*i+2,2*i+3,2*i+1) if sx<0 else (2*i,2*i+1,2*i+3,2*i+2))
        o=mesh('drape',V,F,[U[k] for f in F for k in f],[wal]);[setattr(p,'use_smooth',True) for p in o.data.polygons]
        for i in range(4): y=-4+i*4.4;box('sc',(.10,.16,.46),(sx*7.32,y,2.5),gold,.02);lamp(0,'POINT',(sx*7.0,y,2.85),26,(1,.60,.28),.06)
    box('frame',(9.5,.12,5.5),(0,12.75,3.35),blk,.03);box('stage',(11,1.6,.5),(0,12.2,.25),blk,.02);station('screen',(0,12.66,3.35),8.9,5.0)
    lamp(1,'AREA',(0,12.5,3.35),420,(.86,.93,1),8.6,to=(0,0,2.0),sy=4.8)
    for r in range(7):
        y=-3.6+r*1.55
        for c in range(14):
            x=(c-6.5)*.74
            if abs(x)<.5 and 0: continue
            box('bk',(.60,.14,.72),(x,y,.80),sea,.06,(-.14,0,0));box('st',(.56,.50,.14),(x,y+.30,.46),sea,.05);box('ar',(.07,.46,.40),(x+.37,y+.22,.50),blk,.02)
    station('stand',(0,8.6,2.6),6.6,2.6);station('light',(-7.35,6.2,3.6),4.6,2.0,yaw=90);station('light',(7.35,6.2,3.6),4.6,2.0,yaw=-90);return dict(center=(0,4,2.6))
def split():
    """two slabs face each other: the case and the defence"""
    world((.008,.009,.012),(.004,.004,.006),1);con=C1('con','concrete_wall_008',(1.2,1.2,1),(.80,.80,.82));flo=C1('flo','brushed_concrete',(8,8,1),(.16,.165,.18),.10);bk=C1('bk','brushed_concrete',(6,2,1),(.30,.31,.34))
    plane('floor',30,30,(0,6,0),flo,(0,0,0));plane('back',30,9,(0,15,4.5),bk);[plane('sd',30,9,(x,6,4.5),bk,(math.pi/2,0,r)) for x,r in((-12,math.pi/2),(12,-math.pi/2))];plane('ceil',30,30,(0,6,9),mat('c',col=(.02,.02,.02)),(math.pi,0,0))
    for q,(x,yw) in enumerate(((-3.15,24),(3.15,-24))):
        o=box('slab',(5.0,.5,4.4),(x,7.2,2.2),con,.02,(0,0,math.radians(yw)));a=math.radians(yw);nx,ny=math.sin(a),-math.cos(a);station('wall',(x+nx*.262,7.2+ny*.262,2.35),4.5,3.5,yaw=yw)
        lamp(q,'SPOT',(x*.62,1.6,7.6),2600,(1,.16,.10) if q==0 else (.25,1,.30),.10,to=(x,7.2,2.2),spot=.72,blend=.6);lamp(q,'AREA',(x*2.6,9,3),240,(1,.18,.1) if q==0 else (.25,1,.3),2,to=(x,7.2,2),sy=3)
        for i in range(3): box('pl',(.7,.7,9),(x*(1.9+.55*i)+(0),10.5+i*1.4,4.5),con,.02)
    station('stand',(0,3.6,1.9),4.4,2.4);station('stand',(0,11.6,2.6),6.5,3.0);lamp(0,'AREA',(0,5,8.6),160,(1,.92,.8),2.5,to=(0,6,0));lamp(1,'AREA',(0,14.4,4),120,(.55,.7,1),8,to=(0,0,2),sy=5);return dict(center=(0,3,2))
def klass():
    world((.02,.03,.05),(.01,.012,.016),1);wal=C1('wal','brushed_concrete',(4,1.6,1),(.62,.60,.52));wd=C1('wd','dark_wooden_planks',(3,3,1),(.9,.72,.55),.35);brd=C1('brd','brushed_concrete',(3,1,1),(.055,.105,.082),.6);fr=C1('fr','wood_table_worn',(4,.1,1),(.9,.7,.5),.5);ds=C1('ds','wood_table_worn',(1,1,1),(1,.8,.6),.4);blk=mat('blk',col=(.03,.03,.033),rough=.4,metal=.4)
    plane('floor',10,11,(0,.5,0),wd,(0,0,0));plane('back',10,3.6,(0,5,1.8),wal);plane('r',11,3.6,(5,.5,1.8),wal,(math.pi/2,0,-math.pi/2));plane('fr_',10,3.6,(0,-5,1.8),wal,(math.pi/2,0,math.pi));plane('ceil',10,11,(0,.5,3.6),mat('ce',col=(.55,.54,.5)),(math.pi,0,0))
    for z,h in((.55,1.1),(3.3,.6)): plane('l',11,h,(-5,.5,z),wal,(math.pi/2,0,math.pi/2))
    for i in range(6): box('mu',(.14,.30,1.95),(-5,-4.9+i*2.2,2.05),wal,.01);[box('gl',(.05,2.2,.05),(-5,-3.8+i*2.2,1.1+q*.64),blk) for q in(0,1,2,3)]
    box('board',(7.0,.05,1.9),(0,4.95,1.95),brd,.004);[box('f',(7.2,.09,.08),(0,4.93,1.95+q*.99),fr,.008) for q in(-1,1)];[box('f',(.08,.09,2.06),(q*3.56,4.93,1.95),fr,.008) for q in(-1,1)];box('tray',(7,.12,.03),(0,4.88,.94),fr,.005)
    r=random.Random(2);ch=mat('ch',col=(.9,.9,.86));[box('chalk',(.09,.014,.014),(r.uniform(-3,3),4.87,.965),ch,.004,(0,0,r.uniform(-.4,.4))) for _ in range(9)]
    for a in range(3):
        for b in range(4): x,y=-3.2+b*2.1,-3.2+a*2.0;box('d',(1.15,.58,.04),(x,y,.74),ds,.008,(0,0,r.uniform(-.05,.05)));[box('l',(.035,.035,.72),(x+i*.5,y+j*.22,.36),blk) for i in(-1,1) for j in(-1,1)];box('c',(.42,.04,.36),(x+r.uniform(-.1,.1),y-.62,.74),ds,.01,(-.12,0,0));box('c',(.42,.40,.03),(x,y-.44,.45),ds,.01)
    model('book_encyclopedia_set_01',(-1.1,-1.2,.76),.3,1);model('book_encyclopedia_set_01',(3.0,.8,.76),-.4,1)
    station('chalk',(0,4.918,1.97),6.2,1.75);station('chalk',(-1.75,4.918,1.97),3.2,1.75);station('chalk',(1.75,4.918,1.97),3.2,1.75);station('stand',(.2,2.2,1.75),3.4,1.9)
    lamp(0,'SPOT',(-13,-3.2,8.2),24000,(1,.80,.52),.16,to=(.2,3.6,1.0),spot=.62,blend=.15);lamp(0,'AREA',(-5.6,.5,2.2),110,(.75,.86,1),10,to=(0,1.5,1.2),sy=2);lamp(1,'AREA',(0,3.6,3.4),75,(1,.93,.80),5.5,to=(0,5,1.6),sy=.3);return dict(center=(0,.5,1.7))
def server():
    world((.004,.006,.012),(.002,.003,.006),1);blk=mat('blk',col=(.022,.024,.028),rough=.35,metal=.5,spec=.5);dk=mat('dk',col=(.05,.053,.06),rough=.5,metal=.4);flo=C1('flo','brushed_concrete',(6,12,1),(.10,.11,.13),.07);wal=C1('wal','concrete_wall_008',(3,1,1),(.20,.22,.26));r=random.Random(3)
    plane('floor',9,24,(0,6,0),flo,(0,0,0));plane('ceil',9,24,(0,6,3.7),wal,(math.pi,0,0));plane('back',9,3.7,(0,13,1.85),wal);[plane('s',24,3.7,(x,6,1.85),wal,(math.pi/2,0,q)) for x,q in((-4.5,math.pi/2),(4.5,-math.pi/2))]
    led=[mat(f'led{i}',col=c,emit=9) for i,c in enumerate(((.1,1,.25),(.1,.55,1),(1,.45,.05)))]
    for i in range(9):
        y=-3.6+i*1.42
        for sx in(-1,1):
            x=sx*2.75;box('rack',(.95,1.28,2.5),(x,y,1.25),blk,.01);fx=x-sx*.48
            for k in range(17):
                z=.18+k*.136;box('u',(.02,1.12,.118),(fx,y,z),dk,.004)
                for m in range(5):
                    if r.random()<.62: box('l',(.006,.022,.010),(fx-sx*.012,y-.48+m*.05,z+.02),led[0 if r.random()<.7 else r.choice([1,2])])
        for x in(-1.1,1.1): box('tr',(.22,1.42,.05),(x,y,3.3),dk)
    box('wall',(8.6,.2,3.3),(0,11.9,1.75),blk,.02)
    for x,w,yw,y in((0,3.5,0,11.35),(-3.15,2.7,28,10.75),(3.15,2.7,-28,10.75)): box('sf',(w+.10,.06,w*.5625+.10),(x,y+.05,1.95),blk,.01,(0,0,math.radians(yw)));a=math.radians(yw);station('screen',(x+math.sin(a)*.0,y-.0,1.95),w,w*.5625,yaw=yw);lamp(1,'AREA',(x+math.sin(a)*.08,y-.08*math.cos(a),1.95),46*w/3,(.62,.84,1),w,to=(x+math.sin(a)*3,y-3*math.cos(a),1.4),sy=w*.56)
    station('stand',(0,5.6,1.62),2.9,1.7);station('stand',(0,1.6,1.62),2.9,1.7)
    for i in range(6): lamp(0,'AREA',(0,-3+i*2.6,3.6),26,(.38,.62,1),.12,to=(0,-3+i*2.6,0),sy=1.8)
    return dict(center=(0,4,1.7))
def archive():
    world((.010,.009,.008),(.006,.005,.004),1);r=random.Random(5);con=C1('con','brushed_concrete',(3,10,1),(.36,.34,.31),.35);wal=C1('wal','brushed_concrete',(3,1.4,1),(.42,.38,.33));met=mat('met',col=(.10,.12,.11),rough=.45,metal=.5);cb=[C1(f'cb{i}','Paper005',(1,1,1),t) for i,t in enumerate(((.80,.62,.42),(.62,.48,.34),(.90,.76,.56)))];lab=mat('lab',col=(.85,.82,.72))
    plane('floor',9,26,(0,8,0),con,(0,0,0));plane('ceil',9,26,(0,8,3.8),wal,(math.pi,0,0));plane('back',9,3.8,(0,20,1.9),wal);[plane('s',26,3.8,(x,8,1.9),wal,(math.pi/2,0,q)) for x,q in((-4.5,math.pi/2),(4.5,-math.pi/2))]
    for i in range(6):
        y=-1.2+i*3.1
        for sx in(-1,1):
            x=sx*2.35
            for z in(.12,.86,1.60,2.34,3.05): box('sh',(.80,2.7,.035),(x,y,z),met,.004)
            for a in(-1,1):
                for b in(-1,1): box('up',(.045,.045,3.1),(x+a*.40,y+b*1.33,1.55),met)
            for z in(.14,.88,1.62,2.36):
                q=y-1.25
                while q<y+1.05:
                    w=r.uniform(.30,.42);h=r.uniform(.30,.58)
                    if r.random()<.90: b=box('bx',(r.uniform(.5,.64),w,h),(x,q+w/2,z+h/2),r.choice(cb),.008,(0,0,r.uniform(-.05,.05)));box('lb',(.004,w*.55,.09),(x-sx*.328,q+w/2,z+h*.62),lab) if r.random()<.6 else 0
                    q+=w+.03
        z=2.95;lamp(0,'POINT',(0,y+.6,z),58,(1,.66,.34),.05);box('blb',(.07,.07,.10),(0,y+.6,z+.04),mat('blb',col=(1,.7,.35),emit=14),.03);box('wr',(.01,.01,.8),(0,y+.6,z+.48),met)
        station('stand',(r.uniform(-.25,.25),y+1.9,1.62),2.5,1.6,yaw=r.uniform(-7,7))
    lamp(1,'AREA',(0,19.2,2.2),130,(.50,.68,1),3,to=(0,0,1.5),sy=2.4);return dict(center=(0,6,1.7))
def study():
    world((.012,.010,.010),(.006,.005,.005),1);w=C1('w','wood_table_worn',(1.1,.8,1),(1.05,.85,.68),.28);pan=mat('pan',T('dark_paneled_wood'),tint=(.65,.42,.30),closest=False,scale=(3,1.6,1),rough=.5);box('desk',(3.4,1.9,.06),(0,0,.72),w,.01);plane('wall',7,3.4,(0,1.7,1.7),pan);plane('floor',7,6,(0,0,0),C1('fl','dark_wooden_planks',(2,2,1),(.5,.4,.32),.4),(0,0,0));lea=C1('lea','brown_leather',(1.2,.7,1),(.55,.75,.60),.5);box('pad',(1.75,1.05,.012),(-.05,-.22,.757),lea,.004)
    model('desk_lamp_arm_01',(-1.12,.42,.84),2.2,1.05);model('book_encyclopedia_set_01',(.92,.62,.75),-.1,1.1);model('Camera_01',(1.18,-.02,.75),2.6,1.1);model('alarm_clock_01',(-.62,.66,.75),.2,.95);model('magnifying_glass_01',(.93,-.42,.765),.9,1.1,rx=-math.pi/2);model('cassette_player',(.28,.70,.86),-.1,.95);model('potted_plant_04',(1.45,.62,.75),.3,1.1)
    station('flat',(-.42,-.20,.766),.62,.80,yaw=5,pitch=90);station('flat',(.34,-.24,.767),.62,.80,yaw=-6,pitch=90);station('flat',(-.04,-.20,.768),1.25,.80,yaw=0,pitch=90);station('light',(.1,1.68,1.95),2.3,.9)
    lamp(0,'SPOT',(-.72,.18,1.62),95,(1,.68,.36),.05,to=(-.05,-.22,.76),spot=1.9,blend=.8);lamp(0,'AREA',(-.4,1.1,2.6),7,(1,.72,.45),.8,to=(0,1.7,1.5));lamp(1,'SPOT',(4.2,-3.2,3.6),700,(.45,.62,1),.05,to=(0,.4,.9),spot=.5,blend=.3);return dict(center=(0,-.5,1.3))
def stage():
    """black floor, haze, one row of light: words stand here like buildings"""
    world((.006,.008,.014),(.003,.004,.007),1);flo=C1('flo','brushed_concrete',(10,14,1),(.075,.08,.09),.04);bk=C1('bk','brushed_concrete',(8,2,1),(.42,.43,.47));pil=C1('pil','concrete_wall_008',(.4,2.4,1),(.34,.35,.39));plane('floor',44,64,(0,22,0),flo,(0,0,0));plane('back',44,16,(0,52,8),bk)
    P=[(0,7,0),(3.6,14,-20),(-3.8,21,20),(3.2,28.5,-16),(-2.6,36,14),(0,43.5,0)]
    for i,(x,y,yw) in enumerate(P): station('stand',(x,y,1.95),6.0,3.2,yaw=yw);lamp(0,'SPOT',(x+3,y-6,8.4),1500,(1,.82,.62),.12,to=(x,y,1.5),spot=.75,blend=.8);lamp(1,'SPOT',(x-2,y+6.5,8),2600,(.42,.62,1),.10,to=(x,y,.8),spot=.8,blend=.7)
    r=random.Random(9)
    for i in range(22): x=r.choice([-1,1])*r.uniform(7.5,15);box('col',(r.uniform(.7,1.4),r.uniform(.7,1.4),16),(x,r.uniform(2,48),8),pil,.02)
    lamp(1,'AREA',(0,50,5),2600,(.40,.60,1),26,to=(0,0,2),sy=8);return dict(center=(0,16,2.4))
def desk():
    import build;S.reset();build.room1();ST.clear();x,_,z,w,h=S.C.SCR
    for o in list(bpy.data.objects):
        if o.name.startswith(('screen','s.','s')) and o.type=='MESH' and (o.name.split('.')[0] in('screen',)): bpy.data.objects.remove(o)
        elif o.type=='LIGHT': GRP[o.name]=1 if o.data.type=='AREA' and o.data.energy<9 else 0
    station('screen',(x,-.001,z),w,h);station('light',(.52,.612,1.62),1.5,.5);station('flat',(-.02,-.36,.757),.50,.30,pitch=90,yaw=4);return dict(center=(0,-.6,1.15))
def evidence():
    import build;S.reset();build.corkmat=lambda:C1('cork','Cork004',(1.6,1.1,1),(.95,.80,.66));build.room2();ST.clear()
    for o in list(bpy.data.objects):
        if o.type=='MESH' and (o.name.startswith(('tvhole','pin')) or any(m and m.name.startswith('pr_') for m in o.data.materials)): bpy.data.objects.remove(o)
        elif o.type=='CURVE': bpy.data.objects.remove(o)
        elif o.type=='LIGHT': GRP[o.name]=1 if o.data.type in('SPOT','AREA') and o.location.x<-1 else 0
    x,y,z=S.C.TVc;station('screen',(x,y-.004,z),S.C.TVw,S.C.TVh,crt=1);cx,_,cz=S.C.BOARD
    for dx,dz,w,h in((-.40,.26,.74,.54),(.40,.24,.74,.54),(-.40,-.27,.74,.54),(.40,-.27,.74,.54),(0,0,1.45,1.02)): station('cork',(cx+dx,.078,cz+dz),w,h)
    station('light',(.35,.112,2.05),1.6,.62);return dict(center=(-.4,-1.6,1.4))
def day():
    fog=None;world((.13,.34,.82),(.62,.80,1.0),1.0,(.35,(.36,.62,.98)));Bk={};P=[];r=random.Random(4);import build;fn=build.fn
    for x in range(-34,43):
        for y in range(-20,58):
            h=int(round(fn(x,y)*.55-.1 if abs(x)>5 or y>40 else 0));h+=max(0,int((abs(x)-13)*.32))+max(0,int((y-40)*.28));Bk[x,y,h]='grass';Bk[x,y,h-1]='dirt';q=r.random()
            if q<.15 and abs(x)>1.4: P.append((x,y,h+1,'grass',S.GT))
            elif q<.17 and abs(x)>1.4: P.append((x,y,h+1,r.choice(['poppy','dandelion']),None))
    for i,(x,y) in enumerate([(-9,16),(-13,24),(11,19),(15,27),(-7,33),(9,36),(-17,12),(18,10),(-22,30),(24,33),(-11,2),(13,-6),(-10,-12)]):
        g=max((k[2] for k in Bk if k[0]==x and k[1]==y and Bk[k]=='grass'),default=0);tree(Bk,x,y,g+1,5+i%2,seed=i)
    voxels('w',Bk);plants('p',P);cl={}
    for i in range(26):
        cx,cy=r.randint(-70,80),r.randint(30,130)
        for a in range(r.randint(3,8)):
            for b in range(r.randint(2,6)): cl[cx+a+r.randint(0,2),cy+b,0]='cloud'
    v=voxels('cl',cl,None,2.2);v.location=(0,-20,25);lamp(0,'SUN',(0,0,9),4.6,(1,.93,.80),.012,rot=(math.radians(52),0,math.radians(38)))
    [station('stand',p,w,w*.46,yaw=q) for p,w,q in(((0,17,3.4),9,0),((-2.5,22,3.2),8.5,-32),((0,5,3.2),8.5,180),((3,12,3.),7.5,38),((0,32,4.),11,0),((-1,-3,3.),7.5,24),((2.5,27,3.4),8.5,148),((-3,9,3.),7.5,-20))];return dict(center=(0,6,2.4),sky=((.13,.34,.82),(.62,.80,1.)),fog=(38,.85))
def sea():
    world((.10,.22,.50),(.70,.80,.92),1.0,(.35,(.36,.58,.90)));Bk={};r=random.Random(7)
    for x in range(-30,31):
        for y in range(-30,46): Bk[x,y,0]='water'
    for z in range(1,34): Bk[0,6,z]='cobble'
    for i in range(7):
        a=r.uniform(0,6.3);d=r.uniform(17,28);cx,cy=int(math.cos(a)*d),int(8+abs(math.sin(a))*d)
        for x in range(-4,5):
            for y in range(-4,5):
                q=3.9-math.hypot(x,y)*(.9+.3*r.random())
                if q>0: Bk[cx+x,cy+y,1]='sand'
                if q>1.6: Bk[cx+x,cy+y,2]='grass'
    f0=S.faces;S.faces=lambda k,fog:((mat('cob',S.B('cobblestone')),)*3 if k=='cobble' else (mat('sand',S.B('sand')),)*3 if k=='sand' else f0(k,fog));voxels('w',Bk);cl={}
    for i in range(24):
        cx,cy=r.randint(-60,60),r.randint(10,110)
        for a in range(r.randint(3,8)):
            for b in range(r.randint(2,6)): cl[cx+a,cy+b,0]='cloud'
    v=voxels('cl',cl,None,2.2);v.location=(0,-20,40);lamp(0,'SUN',(0,0,9),4.4,(1,.86,.66),.012,rot=(math.radians(58),0,math.radians(-42)));station('stand',(0,14,4),9,4);return dict(center=(4,-4,8),sky=((.10,.24,.55),(.72,.82,.94)),fog=(46,.8))
# ───────────── the other worlds: same rules as the meadow (words stand on the ground), other ground
STAND=(((0,17,3.4),9,0),((-2.5,22,3.2),8.5,-32),((0,5,3.2),8.5,180),((3,12,3.),7.5,38),((0,32,4.),11,0),((-1,-3,3.),7.5,24),((2.5,27,3.4),8.5,148),((-3,9,3.),7.5,-20))
def pine(Bk,x,y,z,h,R,log,leaf):
    for i in range(h): Bk[x,y,z+i]=log
    for i,q in enumerate([3,2,3,2,2,1,1,0]):
        zz=z+h-6+i
        if zz<z+2: continue
        for a in range(-q,q+1):
            for b in range(-q,q+1):
                if abs(a)+abs(b)<=q+(q>1) and (a or b or i>5): Bk.setdefault((x+a,y+b,zz),leaf)
def biome(seed,ground,under,sky,mid,sun,sunc,rot,strength,blocks,plant=(),off=0,rise=1.,deco=None,cloud=True,fog=(38,.85),hills=.55):
    """ground/under: block names; blocks: name → textures (top, side, bottom) + material options"""
    world(sky[0],sky[1],strength,mid);Bk={};P=[];r=random.Random(seed);import build;fn=build.fn;f0=S.faces
    def fc(k,fog):
        if k not in blocks: return f0(k,fog)
        t,q=blocks[k];t=(t,)*3 if isinstance(t,str) else t;return tuple(mat(k+'_'+n+str(i if n!=t[0] else 0),S.firstframe(n) if n in('lava_still','magma') else S.B(n),**q) for i,n in enumerate(t))
    S.faces=fc;top={}
    for x in range(-34,43):
        for y in range(-20,58):
            h=int(round(fn(x+off,y+off*2)*hills-.1 if abs(x)>5 or y>40 else 0));e=max(0,int((abs(x)-13)*.32*rise))+max(0,int((y-40)*.28*rise));h+=e;g=ground(x,y,h,r) if callable(ground) else ground
            Bk[x,y,h]=g
            for q in range(1,2+int(rise>1)*3): Bk[x,y,h-q]=under(h-q) if callable(under) else under
            top[x,y]=h;c=0.;q=r.random()
            if abs(x)>1.4 and g not in('lava','ice'):
                for n,p,t in plant:
                    c+=p
                    if q<c: P.append((x,y,h+1,n,t));break
    if deco: deco(Bk,top,r,P)
    voxels('w',Bk);P and plants('p',P)
    if cloud:
        cl={}
        for i in range(26):
            cx,cy=r.randint(-70,80),r.randint(30,130)
            for a in range(r.randint(3,8)):
                for b in range(r.randint(2,6)): cl[cx+a+r.randint(0,2),cy+b,0]='cloud'
        v=voxels('cl',cl,None,2.2);v.location=(0,-20,25)
    S.faces=f0;lamp(0,'SUN',(0,0,9),sun,sunc,.012,rot=(math.radians(rot[0]),0,math.radians(rot[1])));[station('stand',p,w,w*.46,yaw=q) for p,w,q in STAND];return dict(center=(0,6,2.4),sky=sky,fog=fog)
SPOTS=[(-9,16),(-13,24),(11,19),(15,27),(-7,34),(9,37),(-17,12),(18,10),(-22,30),(24,33),(-11,2),(13,-6),(-10,-12),(20,20),(-19,22)]
def desert():
    def deco(Bk,top,r,P):
        for i,(x,y) in enumerate(SPOTS):
            z=top[x,y]+1
            for h in range(2+i%3): Bk[x,y,z+h]='cactus'
        for cx,cy,n in((-15,40,6),(17,41,5)):                               # two old pyramids on the horizon
            z=top[cx,cy]
            for q in range(n+1):
                for a in range(-n+q,n-q+1):
                    for b in range(-n+q,n-q+1): Bk[cx+a,cy+b,z+q]='cut' if q%3==2 else 'sst'
    return biome(11,'sand2','sst',((.16,.40,.80),(.96,.84,.62)),(.30,(.62,.72,.80)),5.2,(1,.86,.62),(58,-46),1.,dict(sand2=('sand',{}),sst=(('sandstone_top','sandstone','sandstone_bottom'),{}),cut=(('sandstone_top','chiseled_sandstone','sandstone_bottom'),{}),cactus=(('cactus_top','cactus_side','cactus_bottom'),{})),[('dead_bush',.035,None)],off=17,deco=deco,hills=.75)
def snow():
    def deco(Bk,top,r,P):
        for i,(x,y) in enumerate(SPOTS): pine(Bk,x,y,top[x,y]+1,7+i%4,r,'slog','sleaf')
        for k,z in list(Bk.items()):
            if z=='sleaf' and (k[0],k[1],k[2]+1) not in Bk and r.random()<.75: Bk[k[0],k[1],k[2]+1]='cap'
    return biome(12,lambda x,y,h,r:'ice' if h<0 and abs(x)>6 else 'snowg','dirt',((.30,.48,.74),(.86,.92,.98)),(.30,(.60,.74,.92)),3.6,(1,.92,.84),(62,28),1.05,dict(ice=('ice',dict(rough=.3)),snowg=(('snow','grass_block_snow','dirt'),{}),cap=('snow',{}),slog=(('spruce_log_top','spruce_log','spruce_log_top'),{}),sleaf=('spruce_leaves',dict(tint=(.20,.36,.22),alpha=True))),[('fern',.03,(.26,.42,.24))],off=5,deco=deco,hills=.8)
def mesa():
    B=['orange_terracotta','terracotta','yellow_terracotta','terracotta','white_terracotta','orange_terracotta','red_terracotta','brown_terracotta']
    def deco(Bk,top,r,P):
        for cx,cy,q,n in((-14,30,4,11),(16,35,5,13),(-20,14,4,9),(20,13,4,10),(-3,50,6,12),(12,-14,3,8),(-13,-14,3,8)):
            for a in range(-q,q+1):
                for b in range(-q,q+1):
                    d=math.hypot(a,b)
                    if d<q+.3:
                        z0=top.get((cx+a,cy+b),0)
                        for h in range(z0,z0+n-int(d*.9)+r.randint(0,1)): Bk[cx+a,cy+b,h]='t%d'%(h%8)
    bl={'t%d'%i:(n,{}) for i,n in enumerate(B)};bl['rsand']=('red_sand',{});return biome(13,'rsand',lambda z:'t%d'%(z%8),((.20,.36,.66),(1.0,.68,.42)),(.32,(.74,.62,.60)),5.4,(1,.70,.42),(66,-38),.85,bl,[('dead_bush',.045,None)],off=29,rise=1.5,deco=deco)
def nether():
    def g(x,y,h,r): return 'lava' if h<0 and abs(x)>6 else 'nyl' if math.sin(x*.21)+math.sin(y*.17+1)>.5 else 'nrack'
    def deco(Bk,top,r,P):
        for i,(x,y) in enumerate(SPOTS):
            z=top[x,y]+1;h=6+i%4
            if i%3==2:
                for q in range(h+8): Bk[x,y,z+q]='basalt';Bk[x+1,y,z+q-3]='basalt'
                continue
            for q in range(h): Bk[x,y,z+q]='stem'
            for a in range(-3,4):
                for b in range(-3,4):
                    for c in range(3):
                        d=abs(a)+abs(b)
                        if d<=4-c and not(d<2 and c<2): Bk[x+a,y+b,z+h-1+c]='glow' if r.random()<.10 else 'wart'
        for i in range(14):
            x,y=r.randint(-30,38),r.randint(10,56)
            for a in range(3): Bk[x+a%2,y,17+a]='glow'
    return biome(14,g,'nrack',((.10,.012,.010),(.42,.075,.035)),(.35,(.22,.03,.02)),2.2,(1,.52,.30),(40,20),1.25,dict(nrack=('netherrack',{}),nyl=(('crimson_nylium','crimson_nylium_side','netherrack'),{}),lava=('lava_still',dict(emit=3.2)),stem=(('crimson_stem_top','crimson_stem','crimson_stem_top'),{}),wart=('nether_wart_block',{}),basalt=(('basalt_top','basalt_side','basalt_top'),{}),glow=('shroomlight',dict(emit=2.6))),[('crimson_roots',.16,None),('crimson_fungus',.03,None)],off=9,deco=deco,cloud=False,hills=.9,fog=(26,1.))
def theend():
    def deco(Bk,top,r,P):
        for i,(x,y,n) in enumerate(((-13,24,17),(14,30,21),(-21,38,24),(6,48,26),(22,14,18),(-16,6,14),(12,-10,14))):
            for a in range(-2,3):
                for b in range(-2,3):
                    if abs(a)+abs(b)<4:
                        for h in range(n): Bk[x+a,y+b,top.get((x+a,y+b),0)+h]='obsidian'
            Bk[x,y,n+top.get((x,y),0)]='rod'
        for i,(x,y) in enumerate(((-9,16),(10,20),(-8,31),(11,3),(-10,-6),(9,40))):
            z=top[x,y]+1
            for h in range(5+i%3): Bk[x,y,z+h]='chor'
            for a,b in((1,0),(-1,0),(0,1)):
                Bk[x+a,y+b,z+3]='chor';Bk[x+a,y+b,z+4]='chor';Bk[x+a,y+b,z+5]='chof'
    return biome(15,'endst','endst',((.010,.007,.020),(.085,.060,.125)),(.35,(.04,.028,.065)),2.6,(.86,.80,1.),(50,-30),1.6,dict(endst=('end_stone',{}),obsidian=('obsidian',{}),chor=('chorus_plant',{}),chof=('chorus_flower',{}),rod=('glowstone',dict(emit=4.))),off=21,deco=deco,cloud=False,fog=(40,.7))
def night():
    def deco(Bk,top,r,P):
        for i,(x,y) in enumerate(SPOTS+[(-25,16),(26,22),(-15,33),(20,40),(-26,40)]):
            z=top.get((x,y),0)+1;h=6+i%3
            for q in range(h):
                for a in(0,1):
                    for b in(0,1): Bk[x+a,y+b,z+q]='dlogn'
            for c in range(3):
                for a in range(-3+(c>1),5-(c>1)):
                    for b in range(-3+(c>1),5-(c>1)):
                        if (a in(-3,4))+(b in(-3,4))<2: Bk.setdefault((x+a,y+b,z+h-1+c),'dleaf')
        for i,(x,y) in enumerate(((-6,13),(7,15),(-7,26),(7,30),(6,4),(-6,-1),(6,40),(-9,38))):
            z=top[x,y]+1;Bk[x,y,z]='fence';Bk[x,y,z+1]='fence';Bk[x,y,z+2]='lamp'
    return biome(16,lambda x,y,h,r:'pod' if r.random()<.12 else 'grass','dirt',((.006,.012,.035),(.035,.060,.120)),(.35,(.016,.030,.070)),1.1,(.55,.70,1.),(48,36),1.3,dict(pod=(('podzol_top','podzol_side','dirt'),{}),dlogn=(('dark_oak_log_top','dark_oak_log','dark_oak_log_top'),{}),dleaf=('dark_oak_leaves',dict(tint=(.14,.32,.09),alpha=True)),fence=('dark_oak_planks',{}),lamp=('glowstone',dict(emit=9.))),[('grass',.14,S.GT),('red_mushroom',.01,None),('brown_mushroom',.012,None)],off=13,deco=deco,cloud=False,fog=(34,.8))
# ───────────── export
def blocks_(M_):
    """block name → textures (top, side, bottom); what is not listed is looked up in the usual set"""
    f0=S.faces
    def fc(k,fog):
        if k not in M_: return f0(k,fog)
        t,q=M_[k];t=(t,)*3 if isinstance(t,str) else t;return tuple(mat(k+'_'+n+str(i if n!=t[0] else 0),S.B(n),**q) for i,n in enumerate(t))
    S.faces=fc;return f0
def den():
    """a player's room, built of blocks: desk, screen, chair, bed, books, two windows on the night"""
    world((.004,.008,.022),(.010,.018,.045),1);Bk={};D=lambda n:(n,{})
    f0=blocks_(dict(fl=D('spruce_planks'),wa=D('dark_oak_planks'),st=D('stone_bricks'),lo=(('stripped_spruce_log_top','spruce_log','spruce_log_top'),{}),ce=D('spruce_planks'),bk=(('oak_planks','bookshelf','oak_planks'),{}),wo=D('red_wool'),ww=D('white_wool'),bn=(('barrel_top','barrel_side','barrel_bottom'),{}),ct=(('crafting_table_top','crafting_table_side','oak_planks'),{}),fu=(('furnace_top','furnace_front','furnace_top'),{}),lan=('sea_lantern',dict(emit=1.2))))
    for x in range(-5,5):
        for y in range(-7,5):
            Bk[x,y,-1]='fl';Bk[x,y,4]='lo' if y%4==0 else 'ce'
            for z in range(4):
                if x in(-5,4) or y in(-7,4): Bk[x,y,z]='lo' if (x in(-5,4) and y in(-7,4,-2)) else 'st' if z==0 else 'wa'
    for x,z in((-4,1),(-3,1),(-4,2),(-3,2),(2,1),(3,1),(2,2),(3,2)): Bk.pop((x,4,z))
    for z in range(3): Bk[3,3,z] if 0 else None
    for y in(-1,-2,-3):
        for z in range(3): Bk[3,y,z]='bk'
    for q in((-4,3,0),(-4,2,0)): Bk[q]='bn'
    Bk[3,3,0]='ct';Bk[3,2,0]='fu';Bk[3,3,1]='bn'
    v=voxels('w',Bk);S.faces=f0
    wd=mat('wd',S.B('spruce_planks'));dk=mat('dk',S.B('stripped_spruce_log'));bl=mat('blk',S.B('black_concrete'));gr=mat('gry',S.B('gray_concrete'));rw=mat('rw',S.B('red_wool'));ww=mat('ww',S.B('white_wool'))
    for i in range(4): box('top',(.95,1.15,.12),(-1.425+i*.95,3.30,.90),wd)
    for x in(-1.75,1.75): box('leg',(.14,1.0,.84),(x,3.30,.42),dk)
    box('mon',(2.06,.10,1.22),(0,3.49,1.72),bl);box('neck',(.16,.14,.40),(0,3.56,1.14),bl);box('foot',(.70,.34,.05),(0,3.50,.985),bl);box('kb',(.84,.26,.05),(0,2.98,.985),gr);box('ms',(.12,.18,.05),(.68,2.98,.985),gr)
    box('seat',(.72,.66,.14),(0,2.02,.50),rw);box('post',(.12,.12,.44),(0,2.02,.22),bl);box('bk',(.66,.12,.50),(0,1.64,.92),rw);[box('ft',(.62,.10,.07),(0,2.02,.04),bl,rot=(0,0,a)) for a in(.785,-.785)]
    for i,y in enumerate((-3.4,-4.3)): box('bed',(1.,.9,.34),(-3.4,y,.37),wd);box('mt',(1.,.9,.2),(-3.4,y,.62),rw if i else ww)
    for x,y in((-1.7,.2),(2.3,-3.6)): box('ch',(.05,.05,.7),(x,y,3.66),bl);o=voxels('ln',{(0,0,0):'glow'},None,.34);o.location=(x-.17,y-.17,2.98);lamp(0,'POINT',(x,y,2.86),95,(1,.66,.34),.16)
    lamp(0,'POINT',(2.9,2.6,2.6),30,(1,.62,.32),.12);lamp(1,'AREA',(0,3.36,1.72),46,(.62,.80,1),1.9,to=(0,0,1.5),sy=1.06);station('stand',(0,2.,1.7),2,1.1)
    return dict(center=(0,0,1.7))
def pdist(x,y): return max(x*math.cos(a)+y*math.sin(a) for a in[math.radians(-90+72*k) for k in range(5)])
def pent():
    """the Pentagon, built of blocks: five rings, ten corridors, a green courtyard"""
    r=random.Random(5);Bk={};P=[];CY=10;D=lambda n:(n,{})
    world((.16,.34,.72),(1.0,.80,.58),1.,(.32,(.62,.74,.92)))
    f0=blocks_(dict(wall=D('quartz_block_side'),win=D('gray_concrete'),roof=D('light_gray_concrete'),rim=D('smooth_stone'),road=D('gray_concrete_powder'),line=D('white_concrete'),walk=D('smooth_stone'),park=D('light_gray_concrete_powder'),**{'c%d'%i:D(n) for i,n in enumerate(('red_concrete','white_concrete','black_concrete','blue_concrete','light_gray_concrete'))}))
    top={}
    for x in range(-62,63):
        for y in range(-54,76):
            X,Y=x+.5,y+.5-CY;d=pdist(X,Y);R=math.hypot(X,Y);h=max(0,int((R-52)*.30+1.2*math.sin(x*.21)+1.1*math.sin(y*.17)));g='grass'
            if 33<=d<36: g='road'
            elif abs(X)<2 and Y<-33: g='road'
            elif 31.<=d<33: g='walk'
            elif d<11 and (min(abs(X*math.cos(math.radians(-90+36*k))+Y*math.sin(math.radians(-90+36*k))) for k in range(5))<.8): g='walk'
            elif 40<X<52 and abs(Y)<16 or -52<X<-40 and abs(Y)<16: g='park';h=0
            if g in('road','walk'): h=0
            Bk[x,y,h]=g;[Bk.__setitem__((x,y,h-q),'dirt') for q in(1,2)];top[x,y]=h
            if 11<=d<30.5:
                q=(d-11)%4;ang=math.degrees(math.atan2(Y,X))+90;sp=min(abs((ang-36*k+180)%360-180) for k in range(10));cor=math.radians(sp)*R<1.1
                if q<2.9 or cor:
                    H=6 if d>26 else 5
                    for z in range(1,H+1): Bk[x,y,z]='wall'
                    k=max(range(5),key=lambda k:X*math.cos(math.radians(-90+72*k))+Y*math.sin(math.radians(-90+72*k)));a=math.radians(72*k);tq=X*math.cos(a)+Y*math.sin(a)
                    if int(math.floor(tq))%2==0:
                        for z in range(2,H,2): Bk[x,y,z]='win'
                    Bk[x,y,H+1]='rim' if (q<1.0 or q>=1.9) and not cor else 'roof'
            elif d<2: [Bk.__setitem__((x,y,z),'wall') for z in(1,2)];Bk[x,y,3]='roof'
            if g=='grass' and d<10 or g=='grass' and d>36:
                q=r.random()
                if q<.07: P.append((x,y,h+1,'grass',S.GT))
    for x0 in(-52,41):
        for i in range(0,11,4):
            for j in range(-14,15,3):
                if r.random()<.75:
                    c='c%d'%r.randrange(5)
                    for a in range(2): Bk[x0+i+a,CY+j,1]=c
    for i in range(170):
        x,y=r.randint(-60,60),r.randint(-52,73);d=pdist(x+.5,y+.5-CY)
        if d<38.5 or 38<abs(x)<55 and abs(y-CY)<19 or abs(x)<5 and y<CY: continue
        tree(Bk,x,y,top[x,y]+1,5+i%2,seed=i)
    for x,y in((5,3),(-5,3),(4,-5),(-4,-5),(0,7)): tree(Bk,x,CY+y,1,4,seed=x)
    voxels('w',Bk);plants('p',P);cl={}
    for i in range(34):
        cx,cy=r.randint(-90,90),r.randint(50,150)
        for a in range(r.randint(3,8)):
            for b in range(r.randint(2,6)): cl[cx+a+r.randint(0,2),cy+b,0]='cloud'
    v=voxels('cl',cl,None,2.2);v.location=(0,-20,40);S.faces=f0;lamp(0,'SUN',(0,0,9),5.0,(1,.80,.54),.014,rot=(math.radians(62),0,math.radians(-46)));station('stand',(0,-30,4),9,4)
    return dict(center=(0,-34,6),sky=((.16,.34,.72),(1.0,.82,.62)),fog=(70,.85))
def info(m):
    N=m.node_tree.nodes if m and m.use_nodes else [];b=next((n for n in N if n.type=='BSDF_PRINCIPLED'),None);o=dict(name=m.name if m else '-',tex=None,nor=None,tint=[1,1,1],scale=[1,1],rough=.8,metal=0,emit=[0,0,0],alpha=0,near=0)
    if not b: return o
    def src(sk):
        n=sk.links[0].from_node if sk.links else None;t=None
        while n and n.type!='TEX_IMAGE':
            if n.type=='MIX' and n.blend_type=='MULTIPLY': t=list(n.inputs[7].default_value)[:3] if not n.inputs[7].links else None
            i=next((k for k in n.inputs if k.links),None);n=i.links[0].from_node if i else None
        return n,t
    n,t=src(b.inputs['Base Color'])
    if n and n.image:
        o['tex']=bpy.path.abspath(n.image.filepath);o['near']=int(n.interpolation=='Closest')
        if t: o['tint']=t
        if n.inputs[0].links:
            mp=n.inputs[0].links[0].from_node
            if mp.type=='MAPPING': o['scale']=list(mp.inputs['Scale'].default_value)[:2]
    else: o['tint']=list(b.inputs['Base Color'].default_value)[:3]
    n,_=src(b.inputs['Normal']);o['nor']=bpy.path.abspath(n.image.filepath) if n and n.image else None
    o['rough']=float(b.inputs['Roughness'].default_value) if not b.inputs['Roughness'].links else .5;o['metal']=float(b.inputs['Metallic'].default_value) if not b.inputs['Metallic'].links else 0.;o['alpha']=int(bool(b.inputs['Alpha'].links))
    e=b.inputs['Emission Strength'].default_value;ec=b.inputs['Emission Color'];o['emit']=[float(c*e) for c in list(ec.default_value)[:3]] if e>0 and not ec.links else [0,0,0];return o
def env_npy(O): im=bpy.data.images.load(str(O/'env.exr'));a=np.empty(1024*512*4,np.float32);im.pixels.foreach_get(a);np.save(O/'env.npy',a.reshape(512,1024,4)[::-1,:,:3].astype(np.float16))
def main(name,res=2048,spp=96):
    S.reset();ST.clear();GRP.clear();meta=globals()[name]();sc=S.sc=bpy.context.scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();V=[];N=[];U=[];MI=[];mats=[];ix={};nv=0
    for o in [o for o in bpy.data.objects if o.type in('MESH','CURVE')]:
        ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();n=len(me.loop_triangles)
        if not n: continue
        lt=np.empty(n*3,np.int32);me.loop_triangles.foreach_get('loops',lt);vi=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',vi);co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);nn=np.empty(len(me.loops)*3,np.float32);me.corner_normals.foreach_get('vector',nn);nn=nn.reshape(-1,3);uv=np.zeros(len(me.loops)*2,np.float32)
        if me.uv_layers.active: me.uv_layers.active.data.foreach_get('uv',uv)
        uv=uv.reshape(-1,2);mw=np.array(o.matrix_world,np.float32);nm=np.linalg.inv(mw[:3,:3]).T;V.append(co[vi[lt]]@mw[:3,:3].T+mw[:3,3]);q=nn[lt]@nm.T;N.append(q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-9));U.append(uv[lt]);mi=np.empty(n,np.int32);me.loop_triangles.foreach_get('material_index',mi)
        for k in range(n) if False else []: pass
        lut=[]
        for s in (o.material_slots or [None]):
            m=s.material if s else None;key=m.name if m else '-'
            if key not in ix: ix[key]=len(mats);mats.append(m)
            lut.append(ix[key])
        MI.append(np.array(lut,np.int32)[np.clip(mi,0,len(lut)-1)]);ev.to_mesh_clear()
    V,N,U,MI=[np.concatenate(q) for q in(V,N,U,MI)];n=len(MI);print(name,'triangles',n,'materials',len(mats),flush=True);inf=[info(m) for m in mats]
    for o in [o for o in bpy.data.objects if o.type in('MESH','CURVE')]: bpy.data.objects.remove(o)
    # weld so that the light atlas has big islands
    key=np.round(V*2e4).astype(np.int64);_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();me=bpy.data.meshes.new('all');F=inv.reshape(-1,3);ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);V=V.reshape(-1,3,3)[ok];N=N.reshape(-1,3,3)[ok];U=U.reshape(-1,3,2)[ok];MI=MI[ok];F=F[ok];n=len(F)
    me.vertices.add(len(first));me.vertices.foreach_set('co',np.zeros(1) if 0 else (key[first]/2e4).astype(np.float32).ravel());me.loops.add(n*3);me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32));me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,n*3,3,dtype=np.int32));me.polygons.foreach_set('material_index',MI)
    u0=me.uv_layers.new(name='UV');u0.data.foreach_set('uv',U.ravel().astype(np.float32));me.uv_layers.new(name='LM');[me.materials.append(m or bpy.data.materials.new('none')) for m in mats];me.polygons.foreach_set('use_smooth',np.ones(n,bool));me.update(calc_edges=True);me.normals_split_custom_set(N.reshape(-1,3).tolist());al=link(bpy.data.objects.new('all',me))
    # light probes: one white card at every station
    PV=[];PF=[];PU=[];g=math.ceil(math.sqrt(len(ST)))
    for i,q in enumerate(ST):
        B=basis(q);c=Vector(q['pos'])+B@Vector((0,-.004,0));b=len(PV);PV+=[tuple(c+B@Vector((x*q['w']/2,0,z*q['h']/2))) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))];PF.append((b,b+1,b+2,b+3));x0,y0=(i%g)/g,(i//g)/g;e=.02/g;PU+=[(x0+e,y0+e),(x0+1/g-e,y0+e),(x0+1/g-e,y0+1/g-e),(x0+e,y0+1/g-e)]
        q['right']=list(B@Vector((1,0,0)));q['up']=list(B@Vector((0,0,1)));q['normal']=list(B@Vector((0,-1,0)));q['cell']=[i%g,i//g,g]
    wm=bpy.data.materials.new('probe');wm.use_nodes=True;pr=mesh('probes',PV,PF,PU,[wm]);[setattr(pr,a,False) for a in('visible_shadow','visible_diffuse','visible_glossy')]
    bpy.context.view_layer.objects.active=al;al.select_set(True);pr.select_set(False);me.uv_layers.active=me.uv_layers['LM'];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0012,area_weight=0.,margin_method='FRACTION') if name not in('day','sea','pent') else bpy.ops.uv.lightmap_pack(PREF_CONTEXT='ALL_FACES',PREF_PACK_IN_ONE=True,PREF_BOX_DIV=24,PREF_MARGIN_DIV=.15);bpy.ops.object.mode_set(mode='OBJECT');lm=np.empty(n*6,np.float32);me.uv_layers['LM'].data.foreach_get('uv',lm);print('unwrapped',flush=True)
    sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.samples=spp;c.max_bounces=6;c.diffuse_bounces=4;c.use_adaptive_sampling=False;sc.render.bake.margin=6;sc.render.bake.use_clear=True;c.sample_clamp_indirect=3
    O=HERE/f'assets/rooms/{name}';O.mkdir(parents=True,exist_ok=True)
    def bk(o,ms,uv,r,tag):
        im=bpy.data.images.new(tag,r,r,float_buffer=True,alpha=False);T_=[]
        for m in ms:
            m.use_nodes=True;t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;uvn=m.node_tree.nodes.new('ShaderNodeUVMap');uvn.uv_map=uv;m.node_tree.links.new(uvn.outputs[0],t.inputs[0]);[setattr(k,'select',False) for k in m.node_tree.nodes];t.select=True;m.node_tree.nodes.active=t;T_+= [(m,t),(m,uvn)]
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},uv_layer=uv,use_clear=True,margin=6);a=np.empty(r*r*4,np.float32);im.pixels.foreach_get(a);[m.node_tree.nodes.remove(t) for m,t in T_];bpy.data.images.remove(im);return a.reshape(r,r,4)[::-1,:,:3].astype(np.float16)
    met=[]                                                                  # a metal has no diffuse light of its own: bake it as if painted
    for m in me.materials:
        b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if m and m.use_nodes else None
        if b:
            k=b.inputs['Metallic'];met.append((m,k,k.default_value,k.links[0].from_socket if k.links else None));[m.node_tree.links.remove(l) for l in list(k.links)];k.default_value=0
            t=b.inputs['Transmission Weight'];[m.node_tree.links.remove(l) for l in list(t.links)];t.default_value=0
    LM=[];PR=[];ws=sc.world.node_tree.nodes['Background'].inputs[1].default_value;gs=sorted(set(GRP.values()));L_=[o for o in bpy.data.objects if o.type=='LIGHT']
    for g_ in gs:
        for o in L_: o.hide_render=GRP.get(o.name,0)!=g_
        sc.world.node_tree.nodes['Background'].inputs[1].default_value=ws if g_==gs[0] else 0;LM.append(bk(al,list(me.materials),'LM',res,f'lm{g_}'));PR.append(bk(pr,[wm],pr.data.uv_layers[0].name,min(1024,(ST and ST[0]['cell'][2] or 1)*160),f'pr{g_}'));print('baked group',g_,flush=True)
    for o in L_: o.hide_render=False
    for m,k,v,so in met: k.default_value=v;so and m.node_tree.links.new(so,k)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value=ws;pr.hide_render=True;cm=bpy.data.cameras.new('c');cm.type='PANO';cm.panorama_type='EQUIRECTANGULAR';co=link(bpy.data.objects.new('c',cm));co.location=meta['center'];co.rotation_euler=(math.pi/2,0,0);sc.camera=co;r=sc.render;r.resolution_x,r.resolution_y=1024,512;r.image_settings.file_format='OPEN_EXR';r.image_settings.color_depth='16';sc.view_settings.view_transform='Raw';c.samples=48;c.use_denoising=True;r.filepath=str(O/'env.exr');bpy.ops.render.render(write_still=True);env_npy(O)
    np.savez(O/'mesh.npz',V=V.astype(np.float32).reshape(-1,3),N=N.astype(np.float32).reshape(-1,3),U=U.astype(np.float32).reshape(-1,2),L=lm.reshape(-1,2),M=MI,LM=np.stack(LM),PR=np.stack(PR));lights=[dict(g=GRP.get(o.name,0),kind=o.data.type,pos=list(o.matrix_world.translation),dir=list(o.matrix_world.to_3x3()@Vector((0,0,-1))),col=list(o.data.color),e=o.data.energy,spot=getattr(o.data,'spot_size',0)) for o in L_]
    (O/'room.json').write_text(json.dumps(dict(meta=meta,stations=ST,mats=inf,lights=lights)));print('DONE',name,flush=True)
if __name__=='__main__': main(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 2048,int(sys.argv[3]) if len(sys.argv)>3 else 96)
