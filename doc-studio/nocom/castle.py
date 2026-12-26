"""a castle over a river.  bv/bin/python castle.py OUT.png W H SPP [cam]"""
import sys,math,time
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H.parent/'intro'),str(H)]
import numpy as np,bpy,sets as S
from bricks import *
from bricks import _h,_dir
W=World();CY=34
def hill(x,y):
    d=math.hypot(x*.92,(y-CY)*1.0);a=math.atan2(y-CY,x);r=33+5*fbm(a*2+9,1.3,3)+3*math.sin(a*3)
    low=2+3.5*fbm(x*.03,y*.03,1)+max(0,(y-88)*1.05)*fbm(x*.022,y*.022,7)*1.5+max(0,abs(x)-62)*.32*fbm(x*.03+4,y*.03,8)
    v=y+24+9*math.sin(x*.035)+3*fbm(x*.05,2,4);riv=max(0,1-abs(v)/8.5);low-=riv*7.5
    k=min(max((r+21-d)/21,0),1);k=k**1.25;k=min(1,max(0,k+(fbm(x*.10,y*.10,5,3)-.5)*1.5*(1-abs(2*k-1))));z=low*(1-k)+20*k
    if .02<k<.985: st=5.;zz=z+5*fbm(x*.07+7,y*.07,15)-2.5;b=math.floor(zz/st);f=zz/st-b;z=min(20,(b+min(1,max(0,(f-.55)/.35))**.8)*st+2.2*(fbm(x*.33,y*.33,16,2)-.5))
    return z,k,v
TOP={}
def ground():
    X0,X1,Y0,Y1=-105,105,-84,150;hh={}
    for x in range(X0-1,X1+2):
        for y in range(Y0-1,Y1+2): z,k,v=hill(x,y);hh[x,y]=(int(round(z)),k,v)
    for x in range(X0,X1+1):
        for y in range(Y0,Y1+1):
            z,k,v=hh[x,y];lo=min(hh[x+a,y+b][0] for a,b in((1,0),(-1,0),(0,1),(0,-1)));st=max(abs(z-hh[x+a,y+b][0]) for a,b in((1,0),(-1,0),(0,1),(0,-1)));TOP[x,y]=z
            n=fbm(x*.09,y*.09,11)
            
            top='gravel' if z<1 and n<.5 else 'coarse_dirt' if z<1 else (pick('rock',x,y,z) if st>=2 or (st==1 and n>.66) else 'grass' if _h(x,y,3)>.05 else 'coarse_dirt')
            for q in range(min(lo,z-1),z+1): W.put(x,y,q,top if q==z else (pick('rock',x,y,q) if z-q>1 or st>=2 or k>.05 else 'dirt'))
            if z<0: W.put(x,y,0,'_water') if z<0 else None
def road(P,w=2):
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        n=int(math.hypot(x1-x0,y1-y0)*2)
        for i in range(n+1):
            cx,cy=x0+(x1-x0)*i/n+math.sin(i*.13)*.8,y0+(y1-y0)*i/n
            for a in range(-w,w+1):
                for b in range(-w,w+1):
                    if math.hypot(a,b)<=w+.3*_h(a,b,i):
                        p=(round(cx+a),round(cy+b))
                        if p in TOP and TOP[p]>=1: W.put(*p,TOP[p],pick('road',*p,0))
def house(x,y,w,l,h=5,axis='x',seed=0):
    z=max(TOP[x+a,y+b] for a in range(w+1) for b in range(l+1))+1;x1,y1=x+w,y+l
    for X in range(x,x1+1):
        for Y in range(y,y1+1):
            e=X in(x,x1) or Y in(y,y1);c=X in(x,x1) and Y in(y,y1);mid=(X-x)%4==0 if Y in(y,y1) else (Y-y)%4==0
            for q in range(-4,h):
                if e: W.put(X,Y,z+q,pick('wall',X,Y,z+q,.35) if q<2 else ('log' if c or mid or q==h-1 else pick('plaster',X,Y,z+q)))
            if e and not mid and not c and ((X-x)%4==2 if Y in(y,y1) else (Y-y)%4==2):
                W.put(X,Y,z+3,'_win')
                o=(0,-1) if Y==y else (0,1) if Y==y1 else (-1,0) if X==x else (1,0);W.stair(X+o[0],Y+o[1],z+2,'spruce_planks',_dir(-o[0],-o[1]),True);W.box(X+o[0],Y+o[1],z+3,(.1,.1,0,.9,.9,.45),'_oak')
    gable(W,x,y,x1,y1,z+h,axis,over=1,steep=1.25,fill=True)
    d=x+w//2+1
    for q in(0,1): W.put(d,y,z+q,'dark_oak_planks')
    W.stair(d,y-1,z-1,'cobblestone','n');W.post(d-1,y-1,z+2,'dark_oak_planks',.2,.5);W.lantern(d-1,y-1,z+1,.8,1)
    for q in range(h+7+w//4): W.put(x1-1,y1-2,z+q,pick('wall',x1,y1,z+q,.3)) if q>h else None
    W.slab(x1-1,y1-2,z+h+7+w//4,'polished_andesite')
    TOPS.append((x-2,y-3,x1+2,y1+2))
TOPS=[]
def build():
    ground();Z=21
    for x in range(-34,35):
        for y in range(CY-34,CY+35):
            if hill(x,y)[1]>.97: W.put(x,y,20,pick('road',x,y,1) if fbm(x*.1,y*.1,31)>.45 else 'grass');[W.rm(x,y,q) for q in range(21,30)]
    P=[(-25,14),(-8,9),(8,9),(25,14),(30,42),(14,60),(-14,60),(-30,42)]
    for i,(a,b) in enumerate(zip(P,P[1:]+P[:1])):
        if i!=1: curtain(W,a,b,Z,11,14)
    for (x,y),h,r,fl in(((-25,14),16,4.4,None),((25,14),20,5.2,'red_terracotta'),((30,42),17,4.5,None),((14,60),20,4.8,None),((-14,60),17,4.4,None),((-30,42),24,5.4,'red_terracotta')): tower(W,x,y,Z,h,r,base=15,flag=fl)
    # the gatehouse
    for s in(-1,1): tower(W,s*8,9,Z,17 if s<0 else 19,4.0,base=14,flag='red_terracotta')
    for x in range(-5,6):
        for y in range(6,14):
            for z in range(-14,15):
                a=abs(x)<=2 and 0<=z<(6 if abs(x)<2 else 5)
                if not a and (y in(6,13) or z in(-1,8,14) or abs(x)==3): W.put(x,y,Z+z,pick('trim' if z in(8,) or (abs(x)==3 and z<6) else 'wall',x,y,Z+z,max(0,z/16)))
        W.stair(x,5,Z+12,'polished_andesite','n',True);W.put(x,5,Z+13,pick('wall',x,5,0,.9));W.put(x,5,Z+14,pick('wall',x,5,1,.9))
        if x%3: W.put(x,5,Z+15,pick('wall',x,5,2,1.));W.slab(x,5,Z+16,'polished_andesite')
    for x in range(-2,3):                                                  # portcullis, half raised
        for q in range(3,6): W.box(x,8,Z+q,(.42,.42,0,.58,.58,1),'polished_blackstone');W.box(x,8,Z+q,(0,.44,.4,1,.56,.55),'polished_blackstone')
    arch(W,0,6,Z+8,1,3,True)
    for s in(-1,1):
        for q in range(5): W.box(s*4,5,Z+6+q,(.1,.85,0,.9,.95,1),'red_terracotta' if q else 'orange_terracotta')
        W.lantern(s*3,5,Z+4,1.2,1);W.post(s*3,5,Z+5,'polished_blackstone',.2)
    # the keep: a hall with buttresses and tall windows, a second hall across it, the great tower
    kx,ky0,ky1,kh=11,30,48,27
    for x in range(-kx,kx+1):
        for y in range(ky0,ky1+1):
            e=abs(x)==kx or y in(ky0,ky1);c=(abs(x)==kx and (y-ky0)%6==0) or (y in(ky0,ky1) and (x+kx)%6 in(0,4) and abs(x)>2)
            for z in range(kh):
                if e: W.put(x,y,Z+z,pick('trim' if z in(0,7,kh-1) else 'wall',x,y,Z+z,.35+.6*z/kh))
            if c:
                o=((1 if x>0 else -1),0) if abs(x)==kx else (0,-1 if y==ky0 else 1);X,Y=x+o[0],y+o[1]
                for z in range(kh-5): W.put(X,Y,Z+z,pick('wall',X,Y,Z+z,.3+.5*z/kh))
                for z in range(7): W.put(X+o[0],Y+o[1],Z+z,pick('wall',X,Y,Z+z,.2+.03*z))
                W.stair(X,Y,Z+kh-5,'polished_andesite',_dir(-o[0],-o[1]));W.stair(X+o[0],Y+o[1],Z+7,'polished_andesite',_dir(-o[0],-o[1]))
            if e and z:
                for o,on in(((0,-1),y==ky0),((0,1),y==ky1),((-1,0),x==-kx),((1,0),x==kx)):
                    if on: W.stair(x+o[0],y+o[1],Z+kh-1,'polished_andesite',_dir(-o[0],-o[1]),True)
    for y in range(ky0+3,ky1,6):
        for s in(-1,1): arch(W,s*kx,y,Z+15,1,8,False);arch(W,s*kx,y,Z+8,0,4,False);arch(W,s*kx,y,Z+2,0,3,False)
    arch(W,0,ky0,Z+14,3,11,True)
    for z in range(10):                                                    # tracery in the great window
        for x in(-1,1): W.box(x,ky0-1,Z+14+z,(.42,.7,0,.58,1,1),'polished_andesite')
    for x in range(-3,4): W.box(x,ky0-1,Z+18,(0,.7,.4,1,1,.6),'polished_andesite')
    for x in range(-2,3):
        for z in range(5): W.put(x,ky0,Z+z,'spruce_planks' if z<4-abs(x)//2 else 'polished_deepslate')
        for k in range(3): W.stair(x,ky0-1-k,Z-k if 0 else Z,'smooth_stone','n') if k==0 else None
    gable(W,-kx,ky0,kx,ky1,Z+kh,'y',over=1,steep=1.55,fill=True)
    for y in range(ky0+4,ky1,6):                                           # dormers
        for s in(-1,1):
            X=s*7
            for a in(-1,0,1):
                for q in range(5): W.put(X+s*1,y+a,Z+kh+4+q,'_win' if a==0 and q in(2,3) else ('log' if a else pick('plaster',X,y,q)))
                for q in range(4): W.put(X-s*q,y+a,Z+kh+8,pick('roof',X-q,y+a,3,.5)) if a==0 else W.stair(X-s*q+s,y+a,Z+kh+8,pick('roof',X-q,y+a,3,.5),'n' if a<0 else 's')
            W.slab(X+s*2,y,Z+kh+8,'polished_deepslate')
    tower(W,-13,49,Z,58,6.2,flag='red_terracotta',t0=.3);tower(W,13,31,Z,41,3.6,flag='red_terracotta',t0=.4);tower(W,-12,30,Z,34,3.0,t0=.4);tower(W,12,49,Z,46,4.4,t0=.3)
    # the yard
    for x,y,w,l,ax in((-23,22,8,6,'x'),(16,22,7,9,'y'),(18,36,6,9,'y'),(-25,36,6,9,'y')):
        for a in range(w+1):
            for b in range(l+1): TOP[x+a,y+b]=20
        house(x,y,w,l,5,ax)
    # the bridge: arches, a parapet with caps, lamps
    zb=lambda y:20-max(0,(-y-2)*.36);py=range(-46,7)
    for y in py:
        z=round(zb(y));k=(y+46)%13;fl=zb(y)
        for x in range(-3,4):
            W.put(x,y,z,pick('road',x,y,0) if abs(x)<3 else pick('wall',x,y,z,.6))
            r=math.hypot((k-6)/5.6,0);und=z-2-int((max(0,1-r*r)**.5)*0)
            for q in range(-8,z):
                pier=k in(0,12) or k==11 and 0;ar=q>z-3-5*(1-max(0,1-(abs(k-6)/6.)**2)**.5)
                if pier or ar: W.put(x,y,q,pick('wall',x,y,q,(q+6)/30)) if abs(x)==3 or pier else None
        for s in(-1,1):
            W.put(s*4,y,z,'polished_andesite') if k%2==0 else W.stair(s*4,y,z,pick('wall',s*4,y,z,.6),'w' if s>0 else 'e',True);W.box(s*4,y,z+1,(.15,0,0,.85,1,.8),pick('wall',s*4,y,z,.9));W.slab(s*4,y,z+1,'polished_andesite',True)
            if k==0:
                for q in range(3): W.put(s*4,y,z+1+q,pick('wall',s*4,y,z+q,.8))
                W.slab(s*4,y,z+4,'polished_andesite');W.lantern(s*4,y,z+4.5,1.3)
                for q in range(-8,z-1): W.put(s*4,y,q,pick('wall',s*4,y,q,q/25));W.put(s*5,y,q,pick('wall',s*5,y,q,q/25)) if q<z-7 else None
                W.stair(s*5,y,z-7,'polished_andesite','w' if s>0 else 'e')
    # the village below and its fields
    road([(0,-46),(-16,-49),(-34,-44),(-52,-20),(-60,8)],1);road([(0,-46),(20,-50),(42,-42),(60,-12)],1)
    for x,y,w,l,ax in((-27,-58,9,7,'x'),(-46,-52,8,6,'x'),(-62,-36,8,8,'y'),(-68,-8,8,9,'y'),(14,-61,9,7,'x'),(30,-57,8,7,'x'),(50,-44,8,8,'y'),(48,-12,7,8,'y'),(62,-20,8,7,'x')): house(x,y,w,l,5,ax)
    bl=lambda x,y,m:any(a-m<=x<=c+m and b-m<=y<=d+m for a,b,c,d in TOPS) or (abs(x)<8 and y<10)
    n=0
    for i in range(3100):
        x=int(_h(i,1)*206-103);y=int(_h(i,2)*232-82);z=TOP[x,y];k,v=hill(x,y)[1:]
        far=y>70 or abs(x)>66
        if z<2 or (.02<k and not (k<.93 and _h(i,9)<.5)) or bl(x,y,3) or abs(v)<10 or fbm(x*.04,y*.04,21)<(.44 if far else .56) or any(('spr' in str(W.G.get((x+a,y+b,z+1)))) for a in(-2,0,2) for b in(-2,0,2)): continue
        hgt=7+int(_h(x,y,8)*9);n+=1
        if _h(i,4)<.72: pine(W,x,y,z+1,hgt,i)
        else: oak(W,x,y,z+1,5+int(_h(i,5)*3),4,i)
    for (x,y),z in TOP.items():                                            # bushes, moss and loose rock on the ledges
        k=hill(x,y)[1]
        if .03<k<.97 and (x,y,z+1) not in W.G and z>1 and abs(x)>5:
            r=_h(x,y,55);dens=fbm(x*.13,y*.13,61)
            if dens>.55 and r<.17:
                for a in range(-2,3):
                    for b in range(-2,3):
                        for q in range(0,3):
                            if math.hypot(a,b,q*1.2)<1.1+1.2*_h(x+a,y+b,q,3): W.G.setdefault((x+a,y+b,z+1+q),'_oak' if _h(x,y,2)<.7 else '_spruce')
            elif r>.985: W.put(x,y,z+1,'mossy_cobblestone');W.stair(x+1,y,z+1,'mossy_cobblestone','w')
        if .03<k<.97 and fbm(x*.16,y*.16,71)>.56:
            for q in range(z-6,z+1):
                if W.G.get((x,y,q)) in('stone','andesite','cobblestone'): W.put(x,y,q,'mossy_cobblestone' if _h(x,y,q,8)<.55 else W.G[x,y,q])
    for (x,y),z in TOP.items():
        if W.G.get((x,y,z))=='grass' and (x,y,z+1) not in W.G and z>1:
            r=_h(x,y,77)
            if r<.20: PL.append((x,y,z+1,'grass',(.30,.62,.16)))
            elif r<.235: PL.append((x,y,z+1,'fern',(.26,.55,.16)))
            elif r<.243: PL.append((x,y,z+1,'poppy' if _h(x,y,8)<.4 else 'oxeye_daisy',None))
    for (x,y,z),k in list(W.G.items()):                                    # vines on the old stone
        if k in('mossy_cobblestone','mossy_stone_bricks') and _h(x,y,z,4)<.13 and z>3:
            for d in((0,-1),(1,0),(-1,0)):
                if (x+d[0],y+d[1],z) not in W.G:
                    for q in range(1+int(_h(x,y,z,6)*6)):
                        if (x+d[0],y+d[1],z-q) in W.G: break
                        VN.append((x+d[0],y+d[1],z-q,d))
                    break
PL=[];VN=[];EXPO=.55;SUN=(7.5,(1,.60,.30),(.80,.42,-.36))
HAZE=(300,(.86,.56,.40),.55)
def material(k,face):
    """face 0 side, 1 top"""
    f=HAZE;kw=dict(fog=f,rough=.95,spec=.12)
    if k=='_win': return S.mat('win',S.B('white_stained_glass'),tint=(1,.42,.10),emit=4.2,fog=f)
    if k[:6]=='_slate': return S.mat(k,S.B('deepslate_tiles'),tint={'1':(.75,1.15,2.1),'2':(1.0,1.6,2.8),'3':(1.35,2.1,3.4)}[k[6]],**kw)
    if k=='_win2': return S.mat('win2',S.B('white_stained_glass'),tint=(1,.30,.06),emit=2.6,fog=f)
    if k=='_lamp': return S.mat('lamp',S.B('glowstone'),emit=16,emitcol=(1,.56,.22),fog=f)
    if k=='_water': return S.mat('water',col=(.018,.07,.075),rough=.12,spec=.5,fog=f)
    if k in('_spruce','_oak'): return S.mat(k,S.B('spruce_leaves' if k=='_spruce' else 'oak_leaves'),tint=(.20,.36,.17) if k=='_spruce' else (.32,.50,.12),alpha=True,**kw)
    n=MAT.get(k,(k,k))[face]
    if not (B_/f'{n}.png').exists(): raise SystemExit('no texture '+n)
    return S.mat(n+('g' if n=='grass_block_top' else ''),S.B(n),tint=S.GT if n=='grass_block_top' else None,**kw)
SOFT={'_spruce','_oak'}
def emit():
    V=[];U=[];I=[];ms=[];ix={}
    def m_(k,f):
        q=ix.get((k,f))
        if q is None: m=material(k,f);q=ix[k,f]=ms.index(m) if m in ms else (ms.append(m) or len(ms)-1)
        return q
    G=W.G
    for (x,y,z),k in G.items():
        for (dx,dy,dz),q,w in S.DIR:
            n=G.get((x+dx,y+dy,z+dz))
            if n is not None and (n not in SOFT or k in SOFT) and not(n=='_water' and k!='_water'): continue
            if k=='_water' and dz!=1: continue
            V.append([(x+a,y+b,z+c-(.12 if k=='_water' else 0)) for a,b,c in q]);U.append(((0,0),(1,0),(1,1),(0,1)));I.append(m_(k,1 if dz else 0))
    print('cube faces',len(V),flush=True)
    for x0,y0,z0,x1,y1,z1,k in W.P:
        o=(math.floor(x0),math.floor(y0),math.floor(z0+1e-6));a,b=(x0,y0,z0),(x1,y1,z1)
        for (dx,dy,dz),q,w in S.DIR:
            p=[tuple(b[i] if c[i] else a[i] for i in range(3)) for c in q];V.append(p)
            if dz: U.append([(r[0]-o[0],r[1]-o[1]) for r in p])
            elif dy: U.append([(r[0]-o[0],r[2]-o[2]) for r in p])
            else: U.append([(r[1]-o[1],r[2]-o[2]) for r in p])
            I.append(m_(k,1 if dz else 0))
    vm=S.mat('vine',S.B('vine'),tint=(.20,.38,.10),alpha=True,fog=HAZE);ms.append(vm);vi=len(ms)-1
    for x,y,z,d in VN:
        e=.06
        if d[1]: q=[(x,y+1-e,z),(x+1,y+1-e,z),(x+1,y+1-e,z+1),(x,y+1-e,z+1)]
        else: X=x+e if d[0]>0 else x+1-e;q=[(X,y,z),(X,y+1,z),(X,y+1,z+1),(X,y,z+1)]
        V.append(q);U.append(((0,0),(1,0),(1,1),(0,1)));I.append(vi)
    n=len(V);v=np.asarray(V,np.float32).reshape(-1,3);me=bpy.data.meshes.new('w');me.vertices.add(n*4);me.vertices.foreach_set('co',v.ravel());me.loops.add(n*4);me.loops.foreach_set('vertex_index',np.arange(n*4,dtype=np.int32));me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,n*4,4,dtype=np.int32));me.polygons.foreach_set('material_index',np.asarray(I,np.int32))
    u=me.uv_layers.new();u.data.foreach_set('uv',np.asarray(U,np.float32).ravel());[me.materials.append(m) for m in ms];me.update(calc_edges=True);S.link(bpy.data.objects.new('w',me));S.plants('pl',[p for p in PL if (B_/f'{p[3]}.png').exists()],HAZE);print('faces',n,'parts',len(W.P),'plants',len(PL),flush=True)
CAM=dict(front=((-64,-82,36),(3,20,41),23),river=((-34,-27,8),(3,14,33),21),gate=((-10,-25,17),(1,16,37),26),yard=((-20,20,24.5),(6,36,38),20),high=((64,-46,62),(0,32,30),32))
def main(out,w,h,spp,cam):
    t=time.time();S.reset();sc=S.sc=bpy.context.scene;S.world((.07,.17,.46),(1.0,.52,.26),1.15,(.36,(.50,.47,.62)));build();emit();print('built',round(time.time()-t,1),flush=True)
    S.light('SUN',(0,0,0),SUN[0],SUN[1],.012,to=SUN[2])
    for x,y,z,e in W.L: S.light('POINT',(x,y,z),55*e,(1,.55,.24),.2)
    r=sc.render;r.engine='CYCLES';c=sc.cycles;c.samples=spp;c.max_bounces=4;c.diffuse_bounces=2;c.transparent_max_bounces=12;c.use_denoising=True;c.use_adaptive_sampling=True;c.adaptive_threshold=.05;c.sample_clamp_indirect=4;r.resolution_x,r.resolution_y=w,h;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Punchy';sc.view_settings.exposure=EXPO
    for nm in cam.split(','):
        p,q,f=CAM[nm];cm=bpy.data.cameras.new('c');cm.lens=f;cm.clip_end=900;o=S.link(bpy.data.objects.new('c',cm));o.location=p;o.rotation_euler=(S.Vector(q)-S.Vector(p)).to_track_quat('-Z','Y').to_euler();sc.camera=o;r.filepath=out.replace('.png',f'-{nm}.png');bpy.ops.render.render(write_still=True);print(nm,round(time.time()-t,1),flush=True)
if __name__=='__main__': main(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5] if len(sys.argv)>5 else 'front')
