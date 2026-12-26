"""a hidden base that people lived in, cut into a cliff far from spawn.  bv/bin/python base.py OUT.png W H SPP cams"""
import sys,math
import castle as K
from bricks import *
from bricks import _h,_dir
W=K.W;TOP=K.TOP;PL=K.PL;F0=4
def edge(x): return 19-(abs(x)/27)**2.2*13+5*(fbm(x*.09,3,41)-.5)
def hill(x,y):
    d=y-edge(x);low=3+1.6*fbm(x*.05,y*.05,1);lk=math.hypot((x+24)/15,(y+20)/9);low-=max(0,1-lk)*9
    k=min(max(d/9+.0,0),1);z=low*(1-k)+(27+5*fbm(x*.05,y*.05,6)+max(0,y-40)*.25)*k
    if .02<k<.985: st=6.;zz=z+6*fbm(x*.08+3,y*.08,15)-3;b=math.floor(zz/st);f=zz/st-b;z=(b+min(1,max(0,(f-.5)/.4))**.8)*st+2.4*(fbm(x*.33,y*.33,16,2)-.5)
    if abs(x)<30 and -14<y<=edge(x)+1 and lk>1.25 and k<.3: z=3 if y>-13 else z
    return z,k,50
K.hill=hill
def fence(x,y,z,d): W.rail(x,y,z,'spruce_planks',d)
def crop(x,y,z):
    W.put(x,y,z,'farmland');PL.append((x,y,z+1,'wheat_stage7' if _h(x,y,3)<.75 else 'wheat_stage6',None))
def field(x0,y0,x1,y1,z):
    for x in range(x0-1,x1+2):
        for y in range(y0-1,y1+2):
            e=x in(x0-1,x1+1) or y in(y0-1,y1+1);[W.rm(x,y,q) for q in range(z,z+9)]
            if e:
                W.put(x,y,z-1,'spr' if (x+y)%5==0 else 'dark_oak_planks')
                if (x+2*y)%3==0: W.slab(x,y,z,'spruce_planks')
                c=x in(x0-1,x1+1) and y in(y0-1,y1+1)
                if c: W.put(x,y,z,'spr');W.lantern(x,y,z+1,.7)
            elif x==(x0+x1)//2: W.put(x,y,z-1,'_water')
            else: crop(x,y,z-1)
def barrels(x,y,z,w,h,dy=-1):
    for a in range(w):
        for q in range(h):
            W.put(x+a,y,z+q,'spr' if a%4==0 else ('barrel' if _h(x+a,q,y)<.86 else 'bookshelf'))
            if q==2 and a%4: W.box(x+a,y+dy,z+q,(0,.62,.0,1,1,.12),'spruce_planks')
def hall():
    x0,x1,y0,y1=-13,13,6,20;z=F0;h1,h2=6,6
    for x in range(x0-1,x1+2):
        for y in range(y0-3,y1+3):
            for q in range(z,z+26): W.rm(x,y,q)
            W.put(x,y,z-1,pick('road',x,y,0) if y<y0 else ('dark_oak_planks' if (x+13)%4==0 or y in(y0,13,y1) else 'spruce_planks'))
            for q in range(-3,z-1): W.put(x,y,q,pick('wall',x,y,q,.15))
    col=lambda x:(x-x0)%5==0 or x==x1
    # back and side walls
    for q in range(h1+h2+1):
        for y in range(y0,y1+1):
            for x in(x0,x1):
                k='spr' if y in(y0,y1) or (y-y0)%5==0 else ('log' if q in(h1,h1+h2) else (pick('wall',x,y,z+q,.25+.06*q) if q<h1 else pick('plaster',x,y,q)));W.put(x,y,z+q,k)
        for x in range(x0,x1+1): W.put(x,y1,z+q,pick('wall',x,y1,z+q,.4) if (x-x0)%5 else 'spr')
    # the front: open bays below, timber frame above that leans out
    for x in range(x0,x1+1):
        c=col(x)
        for q in range(h1):
            if c: W.put(x,y0,z+q,pick('wall',x,y0,z+q,.1+.1*q) if q<2 else 'spr')
            elif abs(x)>4 and q<2: W.put(x,y0,z,pick('wall',x,y0,z,.3));W.slab(x,y0,z+1,'spruce_planks') if q else None
        if c:
            W.stair(x,y0-1,z,'cobblestone','n');W.put(x,y0-1,z+h1-1,'slog');W.stair(x,y0-1,z+h1-2,'dark_oak_planks','n',True)
            for s in(-1,1):
                if x0<=x+s<=x1: W.stair(x+s,y0,z+h1-1,'dark_oak_planks','e' if s<0 else 'w',True)
            W.lantern(x,y0-1,z+h1-3,1.1,1)
        W.put(x,y0,z+h1,'log');W.put(x,y0-1,z+h1,'dark_oak_planks');W.stair(x,y0-2,z+h1,'dark_oak_planks','n',True)
        for q in range(1,h2+1):
            wn=(x-x0)%5 in(2,3) and 2<=q<=4;W.put(x,y0-1,z+h1+q,'spr' if c else 'log' if q==h2 else '_win' if wn else pick('plaster',x,y0,q))
        if (x-x0)%5==2 and x+1<x1:                                         # sill, shutters and flowers
            for a in(0,1): W.box(x+a,y0-2,z+h1+1,(0,.35,.25,1,1,.8),'spruce_planks');PL.append((x+a,y0-2+.12,z+h1+1.8,'poppy' if _h(x,a)<.5 else 'cornflower',None))
            for a,s in((x-1,1),(x+2,0)): W.box(a,y0-2,z+h1+2,((.55 if s else 0),.86,0,(1 if s else .45),1,3),'dark_oak_planks')
    for x in range(x0,x1+1):                                               # upper floor, open in the middle
        for y in range(y0,y1):
            if not(abs(x)<5 and y>y0+2): W.put(x,y,z+h1,'spruce_planks')
            elif abs(x)==5: fence(x,y,z+h1+1,'y')
    for x in range(-5,6): fence(x,y0+3,z+h1+1,'x')
    for x in(-10,-5,0,5,10):                                               # beams
        for y in range(y0+1,y1): W.put(x-3 if x==-10 else x,y,z+h1-0,'slog') if abs(x)>=5 else None
    # what they stored and used
    barrels(x0+1,y1-1,z,x1-x0-1,5);[W.put(x0+1,y,z+q,'barrel') for y in range(y0+4,y1-1) for q in range(4) if y%4];[W.put(x1-1,y,z+q,'barrel') for y in range(y0+4,y1-1) for q in range(4) if y%4]
    for x,k in((-9,'crafting'),(-8,'crafting'),(-7,'furnace'),(7,'furnace'),(8,'furnace'),(9,'crafting')): W.put(x,y0+6,z,k)
    for x,y,q in((-3,y0+5,0),(-2,y0+5,0),(-3,y0+5,1),(3,y0+8,0),(4,y0+8,0),(4,y0+8,1),(5,y0-3,0),(6,y0-3,0),(6,y0-3,1),(-11,y0-3,0)): W.put(x,y,z+q,'barrel')
    for x in range(-3,4):
        for y in range(y0+1,y0+11): W.box(x,y,z,(0,0,0,1,1,.06),'red_terracotta' if abs(x)<3 else 'orange_terracotta') if abs(x)<4 and y<y0+5 else None
    for x,y in((0,y0+7),(-8,y0+4),(8,y0+4)):
        for q in range(3): W.post(x,y,z+h1+(2 if x==0 else -1)-q+(2 if x==0 else 0),'polished_blackstone',.12)
        for a,b in((-1,0),(1,0),(0,-1),(0,1)): W.box(x,y,z+h1-(0 if x==0 else 3),(.44+min(a,0),.44+min(b,0),.4,.56+max(a,0),.56+max(b,0),.52),'dark_oak_planks');W.lantern(x+a,y+b,z+h1-1-(0 if x==0 else 3)+.0,1.6)
    # roof with a cross gable over the door
    gable(W,x0-1,y0-1,x1+1,y1,z+h1+h2+1,'x',over=1,steep=1.05,fill=True)
    zr=z+h1+h2+1
    for q in range(6):
        for x in range(-5+q,6-q):
            W.put(x,y0-2,zr+q,'log' if q==0 or abs(x)==5-q or x==0 else ('_win' if abs(x)==1 and q in(1,2) else pick('plaster',x,1,q)))
            for y in range(y0-1,y0+q+2): W.rm(x,y,zr+q)
    for y in range(y0-4,y0+9):
        for a in range(0,7):
            t=6-a
            for s in(-1,1):
                X=s*a;k='dark_oak_planks' if y==y0-4 else pick('roof',X,y,t,t/7)
                if y<y0-1+t*1.05+1.5: (W.stair(X,y,zr+t,k,'e' if s<0 else 'w') if a else W.slab(X,y,zr+t,'polished_deepslate'));W.put(X,y,zr+t-1,k) if a and y>y0-4 else None
    # chimney
    for q in range(z,zr+15):
        for a in(0,1):
            for b in(0,1): W.put(9+a,y1-4+b,q,pick('wall',a,b,q,.3)) if q>z+h1+h2+4 or 1 else None
    for a in(0,1):
        for b in(0,1): W.box(9+a,y1-4+b,zr+15,(.2,.2,0,.8,.8,.5),'bricks')
def glasshouse(x0,y0,x1,y1):
    z=F0
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            for q in range(z,z+14): W.rm(x,y,q)
            e=x in(x0,x1) or y in(y0,y1);c=((x-x0)%3==0 or x==x1) if y in(y0,y1) else (y-y0)%3==0
            for q in range(-2,z): W.put(x,y,q,pick('wall',x,y,q,.2))
            if e:
                W.put(x,y,z,pick('wall',x,y,z,.3))
                for q in range(1,5): W.put(x,y,z+q,'spr' if c else '_glass') if not(y==y0 and x==(x0+x1)//2 and q<3) else None
                W.put(x,y,z+5,'dark_oak_planks')
            else: crop(x,y,z-1) if x!=(x0+x1)//2 else W.put(x,y,z-1,pick('road',x,y,0))
    m=(x0+x1)/2;w=(x1-x0)/2
    for x in range(x0-1,x1+2):
        t=int(w+1-abs(x-m))
        for y in range(y0-1,y1+2):
            fr=(y-y0)%3==0 or y in(y0-1,y1+1) or abs(x-m)<.6
            W.stair(x,y,z+5+t,'dark_oak_planks','e' if x<m else 'w') if fr and abs(x-m)>.6 else W.put(x,y,z+5+t,'dark_oak_planks' if fr else '_glass')
            if y in(y0,y1):
                for q in range(6,5+t): W.put(x,y,z+q,'_glass')
    for y in range(y0+2,y1,4): W.lantern((x0+x1)//2,y,z+5+int(w),1.2,1)
def portal(x,y):
    z=F0
    for a in range(-4,5):
        for b in range(-2,4):
            if math.hypot(a,b*1.4)<4.6: W.put(x+a,y+b,z-1,'obsidian' if _h(a,b,1)<.12 else pick('wall',a,b,x,0))
    for a in range(-2,2):
        for q in range(5):
            W.rm(x+a,y,z+q)
            if a in(-2,1) or q in(0,4): W.put(x+a,y,z+q,'crying_obsidian' if _h(a,q,2)<.2 else 'obsidian')
            else: W.box(x+a,y,z+q,(0,.4,0,1,.6,1),'_portal')
    for s in(-4,3):
        for q in range(6-(s>0)*2): W.put(x+s,y,z+q,pick('wall',s,q,y,.1+.1*q))
        W.lantern(x+s,y,z+6-(s>0)*2,1.)
def lamp(x,y,z):
    W.put(x,y,z,pick('wall',x,y,z,.2));[W.post(x,y,z+q,'spruce_planks',.3) for q in(1,2,3)];W.box(x,y,z+3,(.4,.4,.7,1.5,.6,.9),'spruce_planks');W.lantern(x+1,y,z+2.7,1.5,.35)
def build(people=True):
    K.ground();TREES=[];GR=GT_=dict(TOP)
    for x in range(-30,31) if people else ():                             # terrace and steps
        for y in range(-13,8):
            if TOP[x,y]==3 and fbm(x*.17,y*.17,33)>.60: W.put(x,y,3,pick('road',x,y,0))
    if people: hall();glasshouse(17,-1,25,9);portal(-21,5)
    if people: K.road([(0,4),(1,-6),(-3,-16),(4,-30),(10,-39)],1);K.road([(0,3),(-10,1),(-20,3)],1);K.road([(2,2),(12,0),(16,-3),(21,-3)],1)
    if people: field(6,-13,14,-6,F0);field(-16,-10,-7,-4,F0)
    for x,y in((-8,1),(4,-9),(-6,-14),(15,2),(-15,2),(1,-24)) if people else (): lamp(x,y,TOP[x,y]+1)
    for i in range(9) if people else ():                                   # a jetty and a boat
        for a in(0,1): W.slab(-17-i,-17-a,2,'spruce_planks' if (i+a)%3 else 'dark_oak_planks',True)
        if i%3==0: [W.post(-17-i,-19+3*b,q,'spr',.4) for b in(0,1) for q in(0,1,2)]
    if people: W.lantern(-23,-19,3,1.);W.box(-24,-21,1,(0,0,0,3,1.4,.2),'spruce_planks');[W.box(-24,-21,1,a,'dark_oak_planks') for a in((0,0,.2,3,.18,.65),(0,1.22,.2,3,1.4,.65),(0,0,.2,.18,1.4,.65),(2.82,0,.2,3,1.4,.65))]
    for x in range(-105,106):
        for y in range(-40,150):
            z,k=GR[x,y],hill(x,y)[1];r=_h(x,y,55)
            if .03<k<.97 and (x,y,z+1) not in W.G and not(-16<x<27 and y<22 and z<8):
                if fbm(x*.13,y*.13,61)>.54 and r<.15:
                    for a in range(-2,3):
                        for b in range(-2,3):
                            for q in range(3):
                                if math.hypot(a,b,q*1.2)<1.1+1.2*_h(x+a,y+b,q,3): W.G.setdefault((x+a,y+b,z+1+q),'_oak' if _h(x,y,2)<.7 else '_spruce')
            if .03<k<1 and fbm(x*.16,y*.16,71)>.54:
                for q in range(z-7,z+1):
                    if W.G.get((x,y,q)) in('stone','andesite','cobblestone') and _h(x,y,q,8)<.6: W.put(x,y,q,'mossy_cobblestone')
    for i in range(1700):
        x=int(_h(i,1)*206-103);y=int(_h(i,2)*180-40);z,k=TOP[x,y],hill(x,y)[1]
        if z<2 or .02<k<.96 or (abs(x)<33 and -28<y<edge(x)) or (abs(x-14)<14 and y<-20) or math.hypot((x+24)/19,(y+20)/13)<1 or fbm(x*.05,y*.05,21)<.40 or any(math.hypot(x-a,y-b)<4.2 for a,b in TREES): continue
        if W.G.get((x,y,z)) not in('grass','coarse_dirt'): continue
        TREES.append((x,y));pine(W,x,y,z+1,9+int(_h(x,y,8)*11),i) if _h(i,4)<.78 else oak(W,x,y,z+1,6,4,i)
    for x,y in((-9,24),(16,25),(-20,22),(27,12)): oak(W,x,y,TOP[x,y]+1,6,4,x)
    for (x,y),z in TOP.items():
        if W.G.get((x,y,z))=='grass' and (x,y,z+1) not in W.G and z>1:
            r=_h(x,y,77);PL.append((x,y,z+1,'grass',(.30,.62,.16))) if r<.24 else PL.append((x,y,z+1,'fern',(.26,.55,.16))) if r<.29 else PL.append((x,y,z+1,'cornflower' if _h(x,y,8)<.4 else 'oxeye_daisy',None)) if r<.302 else None
    for (x,y,z),k in list(W.G.items()):
        if k in('mossy_cobblestone','mossy_stone_bricks') and _h(x,y,z,4)<.10 and z>4:
            for d in((0,-1),(1,0),(-1,0)):
                if (x+d[0],y+d[1],z) not in W.G:
                    for q in range(1+int(_h(x,y,z,6)*7)):
                        if (x+d[0],y+d[1],z-q) in W.G or z-q<4: break
                        K.VN.append((x+d[0],y+d[1],z-q,d))
                    break
K.build=build;m0=K.material;S=K.S
MAT.update(barrel=('barrel_side','barrel_top'),farmland=('dirt','farmland_moist'),crafting=('crafting_table_front','crafting_table_top'),furnace=('furnace_front_on','furnace_top'))
def material(k,f):
    if k=='_glass': return S.mat('glass',S.B('glass'),alpha=True,fog=K.HAZE)
    if k=='_portal': return S.mat('portal',col=(.25,.03,.7),emit=3.2,emitcol=(.32,.05,1.),fog=K.HAZE)
    return m0(k,f)
K.material=material;K.SOFT.add('_glass')
K.SUN=(7.,(1,.72,.46),(.46,.80,-.46));K.EXPO=.75
K.CAM=dict(wide=((-29,-35,16),(1,8,10),25),front=((-3.4,-13,7.2),(2.2,10,10.2),21),inside=((-7.2,7.4,6.6),(5.5,19,7.2),18),green=((9,-19,8.5),(15,6,8.5),24))
if __name__=='__main__': K.main(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5])
