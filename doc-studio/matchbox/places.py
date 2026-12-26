"""the Matchbox map, rebuilt from blocks.  bv/bin/python places.py NAME RES SPP"""
import sys,math,random
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'film3d'))
import rooms as Q
from rooms import S,voxels,plants,lamp,station,world,blocks_
D=lambda n,**k:(n,k)
def line(B,a,b,k='bone'):
    n=max(abs(b[i]-a[i]) for i in range(3)) or 1
    for q in range(int(n)+1): B[tuple(round(a[i]+(b[i]-a[i])*q/n) for i in range(3))]=k
def path(B,P,k='bone'): [line(B,a,b,k) for a,b in zip(P,P[1:])]
def ribs(B,x0,x1,z,r,step=2,drop=1.25):
    for x in range(x0,x1,step):
        q=r*(1-.35*abs((x-(x0+x1)/2)/((x1-x0)/2+1)))
        for a in range(-150,151,12): t=math.radians(a);B[x,round(q*math.sin(t)),round(z-q*drop+q*drop*math.cos(t))]='bone'
def sc(P): return [tuple(2*v for v in q) for q in P]
def skull(B,cx,cz,l,h,w,jaw=1,horn=0):
    """head seen from the side: brow, eye and nose holes, teeth, a jaw that hangs open"""
    for x in range(l):
        t=x/(l-1);hh=max(2,round(h*(1-.45*(1-t))));ww=max(1,round(w*(.55+.45*t)))
        for y in range(-ww,ww+1):
            for z in range(hh):
                shell=abs(y)==ww or z in(0,hh-1) or x in(0,l-1)
                eye=abs(y)==ww and .55<t<.78 and hh*.45<z<hh*.85;nose=abs(y)==ww and .08<t<.26 and z>hh*.45
                if shell and not eye and not nose and not(z==0 and abs(y)<ww): B[cx+x-l,y,cz+z]='bone'
        for y in(-ww,ww):
            if x%2==0 and x<l*.7: B[cx+x-l,y,cz-1]='bone'
            if jaw and x<l*.9: B[cx+x-l,y,cz-3-round((1-t)*2.6)]='bone'
            if jaw and x%2 and x<l*.6: B[cx+x-l,y,cz-2-round((1-t)*2.6)]='bone'
def spines(B,h=1):
    for (x,y,z) in [k for k in B if k[1]==0 and k[0]%3==0]: B.setdefault((x,0,z+h),'bone')
def rex():
    B={};path(B,sc([(-8,0,12),(-6,0,10.5),(0,0,9.5),(5,0,10),(11,0,11.5),(17,0,15)]));path(B,sc([(-6,0,10),(0,0,9),(5,0,9.5)]));spines(B,1);ribs(B,-13,5,19,5.5,3);skull(B,-15,23,13,9,3)
    for s in(-1,1): path(B,sc([(2,s*1.5,9),(-1.5,s*2,6),(2,s*2.5,3),(1,s*2.5,0),(-1.5,s*2.5,0)]));path(B,sc([(2.5,s*1.5,9),(-1,s*2,6)]));path(B,[(3,s*5,0),(-1,s*7,0)]);path(B,[(0,s*3,18),(8,s*4,19)]);path(B,sc([(-5.5,s*2,8),(-7,s*2,6.5),(-8,s*2,7)]))
    return B
def long():
    B={};path(B,sc([(-10,0,21),(-7.5,0,20),(-6,0,14),(-4,0,10),(4,0,9),(9,0,7),(16,0,2)]));path(B,sc([(-7,0,20),(-5.5,0,14),(-3.5,0,10)]));spines(B);ribs(B,-8,11,19,6,3);skull(B,-19,41,6,4,1,0)
    for x in(-3.5,4.5):
        for s in(-1,1): path(B,sc([(x,s*2,8),(x-1,s*2.5,4),(x,s*2.5,0)]));path(B,sc([(x+.5,s*2,8),(x-.5,s*2.5,4)]))
    return B
def trike():
    B={};path(B,sc([(-5,0,6),(4,0,6.5),(10,0,3)]));spines(B);ribs(B,-8,9,13,5,3)
    for y in range(-8,9):
        for z in range(9,24):
            q=y*y+(z-14)**2
            if q<72 and (q>40 or y%3==0): B[-11,y,z]='bone'
    skull(B,-11,9,9,6,2,0)
    for s in(-1,1): path(B,[(-14,s*2,15),(-23,s*4,21)])
    path(B,[(-19,0,13),(-22,0,17)])
    for x in(-4,4):
        for s in(-1,1): path(B,sc([(x,s*2,5.5),(x-.5,s*2.5,3),(x,s*2.5,0)]))
    return B
def whale():
    B={};path(B,sc([(-7,0,7),(-3,0,8),(6,0,7),(14,0,9)]));spines(B);ribs(B,-12,12,16,6,3,1.1);skull(B,-13,11,15,5,3)
    for y in range(-8,9): B[27+abs(y)//2,y,18]='bone'
    for s in(-1,1): path(B,[(-8,s*6,10),(-3,s*11,7)])
    for x in(-6,10): line(B,(x,0,0),(x,0,14),'rod')
    return B
BN={}
def put(W,B,at,yaw):
    """bones are half a block thick"""
    c,s=[(1,0),(0,1),(-1,0),(0,-1)][yaw]
    for (x,y,z),k in B.items(): BN[round(at[0]*2+x*c-y*s),round(at[1]*2+x*s+y*c),round(at[2]*2+z)]=k
STONE=dict(con=D('gray_concrete',tint=(1.25,1.22,1.25)),dark=D('gray_concrete',tint=(.50,.52,.60)),tile=D('deepslate_tiles',tint=(1.1,1.08,1.25)),til2=D('polished_deepslate',tint=(1.1,1.08,1.25)),ring=D('light_gray_concrete',tint=(.80,.80,.95)),bone=D('white_concrete',tint=(.92,.90,1.)),san=D('smooth_sandstone') if 0 else D('birch_planks',tint=(1.05,1.05,1.05)),oak=D('dark_oak_planks'),ora=D('mb_orange',emit=.55),cop=D('cut_copper'),bulb=D('copper_bulb_lit',emit=3.2),rod=D('iron_block'),bed=D('bedrock',tint=(.92,.92,.96)),dirt=D('coarse_dirt'),root=D('rooted_dirt'),ct=(('crafting_table_top','crafting_table_side','oak_planks'),{}),fu=(('furnace_top','furnace_front','furnace_top'),{}),olive=D('green_concrete',tint=(.95,.88,.70)),leaf=D('oak_leaves',tint=(.30,.52,.16),alpha=True),log=(('oak_log_top','oak_log','oak_log_top'),{}),brick=D('stone_bricks'),mos=D('mossy_stone_bricks'),red=D('red_wool'),gold=D('gold_block'),shelf=(('oak_planks','bookshelf','oak_planks'),{}),pla=D('spruce_planks'),lan=D('sea_lantern',emit=1.4),sh=D('shroomlight',emit=2.6))
R=36
def corridor(W,x0,y0,y1,w=3,h=5):
    """grey passage with the orange band, along y"""
    for y in range(y0,y1):
        for x in range(x0-w,x0+w+1):
            W[x,y,-1]='con';W[x,y,h]='con'
        for z in range(h): W[x0-w,y,z]=W[x0+w,y,z]='ora' if z in(1,2) else 'con'
        
def museum():
    world((.004,.005,.010),(.008,.009,.016),1);W={}
    f0=blocks_(STONE)
    for x in range(-R-2,R+3):
        for y in range(-R-2,R+3):
            d=math.hypot(x+.5,y+.5)
            if d<R+1: W[x,y,-1]='ring' if 12<d<14.5 else 'til2' if (d>=14.5 and (x+2*y)%7==0) else 'tile'
            if R<=d<R+1.6:
                rib=int(math.degrees(math.atan2(y+.5,x+.5))/3.4)%2
                for z in range(0,34):
                    W[x,y,z]='con' if rib else 'dark'
    rng=random.Random(4)
    def plinth(test):
        C=[(x,y) for x in range(-R-1,R+1) for y in range(-R-1,R+1) if test(x+.5,y+.5) and math.hypot(x+.5,y+.5)<R]
        for x,y in C: W[x,y,0]='oak';W[x,y,1]='ring'
        s=set(C)
        for x,y in C:
            if any((x+a,y+b) not in s for a,b in((1,0),(-1,0),(0,1),(0,-1))): W[x,y,1]='san'
    plinth(lambda x,y:(x/13)**2+(y/8.5)**2<1)
    doors=[-90,0,90,180]
    def ringp(x,y):
        d=math.hypot(x,y);a=math.degrees(math.atan2(y,x));return d>27.5 and min(abs((a-q+180)%360-180) for q in doors)>10.5
    plinth(ringp)
    put(W,rex(),(-1,0,2),0)
    for f,a,y in((long,45,1),(trike,135,1),(whale,-45,1),(long,-135,3)):
        t=math.radians(a);put(W,f(),(round(30.3*math.cos(t)),round(30.3*math.sin(t)),2),y)
    for f,a,y in((trike,22,1),(whale,158,1),(trike,-22,3),(whale,-158,3),(long,68,0),(whale,112,0),(trike,-66,0)):
        t=math.radians(a);put(W,f(),(round(31*math.cos(t)),round(31*math.sin(t)),2),y)
    # nothing sticks through the wall
    for k in [k for k in BN if math.hypot(k[0]+.5,k[1]+.5)>2*R-1]: BN.pop(k)
    # doors with the orange corridors
    for y in range(-R-3,-R+3):
        for x in range(-3,4):
            for z in range(5): W.pop((x,y,z),None)
    corridor(W,0,-R-30,-R)
    for z in range(5):
        for x in range(-3,4): W[x,-R-31,z]='dark'
    for (x,y) in((R,0),(-R-1,0),(0,R)):
        for a in range(-3,4):
            for z in range(5):
                for o in range(-1,3):
                    k=(x+(o if x>0 else -o),a,z) if x else (a,y+o,z);W.pop(k,None)
                q=6;ex=(x+(q if x>0 else -q),a,z) if x else (a,y+q,z);W[ex]='ora' if z in(1,2) else 'con'
                for o in range(-1,q):
                    if abs(a)==3 or 0:
                        k=(x+(o if x>0 else -o),a,z) if x else (a,y+o,z);W[k]='ora' if z in(1,2) and o>1 else 'con'
    L=[(-20,-9),(20,-9),(-9,22),(-24,-1),(0,23),(0,-20.0)]
    for i,(x,y) in enumerate(L):
        x,y=int(x),int(y)
        if i==5: x=8
        W[x,y,0]='cop'
        for z in range(1,6): W[x,y,z]='rod' if 0 else 'cop'
        W[x,y,6]='bulb'
    voxels('w',W);voxels('b',BN,None,.5);S.faces=f0
    for i,(x,y) in enumerate(L): x,y=int(x),int(y);x=8 if i==5 else x;lamp(0,'POINT',(x+.5,y+.5,7.6),420,(1,.60,.32),.3)
    lamp(1,'AREA',(0,0,32),15000,(.74,.78,1.),34,to=(0,0,0))
    for i in range(5): lamp(0,'AREA',(0,-R-4-i*6,4.8),150,(1,.80,.62),2.6,to=(0,-R-4-i*6,0))
    for x,y in((R+3,0),(-R-3,0),(0,R+3)): lamp(0,'AREA',(x,y,4.8),130,(1,.80,.62),2.6,to=(x,y,0))
    station('stand',(0,-20,1.7),2,1.1);return dict(center=(0,-18,3))
def maze():
    world((.002,.002,.005),(.004,.005,.010),1);W={};r=random.Random(7);f0=blocks_(STONE);N=15;H_=7
    seen={(0,0)};st=[(0,0)];op=set()                                      # cells are 3 apart: passage 2 wide, wall 1
    while st:
        c=st[-1];n=[(c[0]+a,c[1]+b) for a,b in((1,0),(-1,0),(0,1),(0,-1)) if 0<=c[0]+a<N and 0<=c[1]+b<N and (c[0]+a,c[1]+b) not in seen]
        if not n: st.pop();continue
        k=r.choice(n);op.add((c,k));op.add((k,c));seen.add(k);st.append(k)
    o=-N*3//2
    for x in range(N*3+1):
        for y in range(N*3+1):
            W[x+o,y+o,-1]='dirt' if r.random()<.62 else 'root'
            cx,cy=x//3,y//3;wall=False
            if x%3==0 and y%3==0: wall=True
            elif x%3==0: wall=not(0<x<N*3 and ((cx-1,cy),(cx,cy)) in op)
            elif y%3==0: wall=not(0<y<N*3 and ((cx,cy-1),(cx,cy)) in op)
            X,Y=x+o,y+o
            if -9<X<9 and -10<Y<11: wall=False
            if abs(X)<2 and Y<=-9: wall=False                                  # the way in
            if (abs(X) in(9,) and -10<=Y<=11) or (Y in(-10,11) and abs(X)<=9): wall=not(abs(X)<2 or (X==9 and 3<Y<6) or (X==-9 and -6<Y<-3))
            if wall:
                for z in range(H_): W[X,Y,z]='bed'
    W[5,10,0]='ct';W[6,10,0]='fu'
    voxels('w',W);S.faces=f0
    lamp(1,'AREA',(0,0,30),5200,(.74,.78,1.),46,to=(0,0,0));lamp(0,'AREA',(-4,-6,16),700,(1,.86,.70),6,to=(1,2,0));station('stand',(0,-4,1.7),2,1.1);return dict(center=(0,-3,2))
def green():
    world((.004,.005,.003),(.008,.010,.005),1);W={};P=[];r=random.Random(3);f0=blocks_(STONE);a,b,h=22,30,15
    for x in range(-a,a+1):
        for y in range(-10,b+1):
            W[x,y,-1]='leaf' if 0 else 'olive';W[x,y,h]='olive'
            for z in range(h):
                if x in(-a,a) or y in(-10,b): W[x,y,z]='olive'
    for x in range(-a+1,a):
        for y in range(-9,b):
            q=2.2+1.5*math.sin(x*.33+1)*math.cos(y*.27)+1.2*math.sin(x*.12+y*.17)
            if abs(x)<4: q=2.6 if abs(x)<3 else 2
            top=int(max(0,q))
            for z in range(top): W[x,y,z]='log' if (x%7==3 and y%6==2) else 'leaf'
            if r.random()<.10 and abs(x)>4: P.append((x,y,top,'grass',S.GT))
    for i in range(9):
        x,y=r.choice((-1,1))*r.randint(7,19),r.randint(-4,27)
        for z in range(9): W[x,y,z]='log'
        for dx in range(-3,4):
            for dy in range(-3,4):
                for dz in range(3):
                    if abs(dx)+abs(dy)+dz<5: W.setdefault((x+dx,y+dy,8+dz),'leaf')
    for x,y in((-9,6),(10,14),(-11,20),(12,2)): W[x,y,11]='sh'
    voxels('w',W);plants('p',P);S.faces=f0
    lamp(1,'AREA',(0,10,14.6),2600,(.92,1.,.78),26,to=(0,10,0));lamp(0,'AREA',(-10,-6,12),900,(1,.86,.58),6,to=(0,12,2));station('stand',(0,6,4),2,1.1);return dict(center=(0,2,5))
def throne():
    world((.004,.004,.006),(.008,.008,.012),1);W={};r=random.Random(5);f0=blocks_(STONE);a,y0,y1,h=13,-18,20,11
    for x in range(-a,a+1):
        for y in range(y0,y1+1):
            W[x,y,-1]='red' if abs(x)<2 else 'gold' if abs(x)==2 and y%2==0 else 'red' if abs(x)==2 else 'til2' if (x+y)%3 else 'mos';W[x,y,h]='brick'
            for z in range(h):
                if abs(x)==a or y in(y0,y1): W[x,y,z]='mos' if r.random()<.18 else 'brick'
    for y in range(y0+5,y1,8):
        for s in(-1,1):
            for z in range(h):
                for q in(0,1): W[s*(a-1),y+q,z]='mos';
            W[s*(a-2),y,4]='oak';W[s*(a-2),y,5]='sh'
    for q in range(3):
        for x in range(-6+q,7-q):
            for y in range(13+q*2,y1): W[x,y,q]='brick' if abs(x)>1 else 'red'
    for x in range(-2,3):
        for z in range(3,10): W[x,y1-1,z]='oak' if abs(x)==2 or z>8 else 'red'
        W[x,y1-2,3]='oak'
    for s in(-2,2): W[s,y1-3,3]=W[s,y1-3,4]=W[s,y1-2,4]='oak'
    for y in(-9,-1,7):
        for s in(-1,1):
            for q in range(4): W[s*(6+q),y,0]='oak' if q in(0,3) else W.get((s*(6+q),y,0),'pla')
    for x in range(-2,3):
        for z in range(5): W.pop((x,y0,z),None)
    corridor(W,0,y0-16,y0,3,5);voxels('w',W);S.faces=f0
    for y in range(y0+5,y1,8):
        for s in(-1,1): lamp(0,'POINT',(s*(a-3.4),y+.5,6.2),330,(1,.62,.32),.3)
    lamp(1,'AREA',(0,0,10.6),900,(.80,.86,1.),16,to=(0,0,0));station('stand',(0,0,1.7),2,1.1);return dict(center=(0,-4,3))
STONE.update(spr=D('spruce_planks',tint=(1.15,1.1,1.05)),slog=(('spruce_log_top','spruce_log','spruce_log_top'),{}),gst=D('stone_bricks',tint=(.72,.74,.80)),cave=D('stone',tint=(.82,.84,.90)),cob=D('cobblestone',tint=(.8,.82,.88)),pur=D('purple_concrete',tint=(1.5,1.2,1.6),emit=.35),qz=D('quartz_block_top'),bk=D('black_concrete',tint=(1.6,1.6,1.7)),note=D('note_block'),terr=D('terracotta',tint=(1.1,.85,.7)),grn=D('green_concrete',tint=(.8,.95,.6)),wat=D('blue_concrete',tint=(.75,1.2,1.6)),moss=D('oak_leaves',tint=(.40,.62,.20)),end=D('end_stone_bricks'),lamp=D('glowstone',emit=5.))
for c_ in('lime','yellow','orange','blue','magenta','white'): STONE['w_'+c_]=D(c_+'_wool')
def library():
    """the hall with the shelves: tables, pillars, a gallery"""
    world((.006,.005,.004),(.012,.010,.008),1);W={};P=[];f0=blocks_(STONE);a,y0,y1,h=17,-14,18,13;r=random.Random(9)
    for x in range(-a,a+1):
        for y in range(y0,y1+1):
            W[x,y,-1]='spr';W[x,y,h]='gst'
            for z in range(h):
                if abs(x)==a or y in(y0,y1):
                    q=x if y in(y0,y1) else y;W[x,y,z]='gst' if q%8 in(0,1) or z>10 else 'pla' if z in(5,) else 'shelf'
    for x in(-11,-4,4,11):                                              # pillars and the gallery above
        for z in range(h): W[x,y1-5,z]='gst'
        for d in((1,0),(-1,0)): W[x+d[0],y1-5,0]=W[x+d[0],y1-5,h-1]='gst'
    for x in range(-a+1,a):
        for y in range(y1-4,y1): W[x,y,6]='pla'
        if x%2==0: W[x,y1-5,7]='oak'
        W[x,y1-5,6]='oak'
    for (cx,cy) in((-9,-4),(-9,5),(9,-4),(9,5)):
        for x in range(-2,3):
            for y in range(-1,2): W[cx+x,cy+y,0]='slog' if abs(x)==2 else 'spr'
        W[cx,cy,1]='lamp'
        for x in(-1,1): W[cx+x,cy-2,0]='pla';W[cx+x,cy+2,0]='pla'
    for (cx,cy) in((-14,1),(14,1)):
        for y in range(-2,3):
            for z in range(4): W[cx,cy+y,z]='shelf'
    for x in range(-2,3):
        for z in range(5): W.pop((x,y0,z),None)
    corridor(W,0,y0-16,y0,3,5);voxels('w',W);S.faces=f0
    for (cx,cy) in((-9,-4),(-9,5),(9,-4),(9,5)): lamp(0,'POINT',(cx+.5,cy+.5,2.6),300,(1,.62,.32),.3)
    lamp(1,'AREA',(0,1,12.5),2300,(1.,.88,.72),18,to=(0,1,0));lamp(0,'AREA',(0,-10,9),500,(1,.80,.60),6,to=(0,6,1));station('stand',(0,0,1.7),2,1.1);return dict(center=(0,-4,3))
SP=24;CELL=dict(jungle=(-1,1),greenhouse=(0,1),throneroom=(1,1),library=(-1,0),museum=(0,0),mazeroom=(1,0),cave=(-1,-1),kitchen=(0,-1),disco=(1,-1))
def rooms9():
    """all nine rooms as a model on a black table, joined by the orange corridors"""
    world((.002,.002,.004),(.004,.004,.008),1);W={};P=[];f0=blocks_(STONE);r=random.Random(2);n=7
    for nm,(i,j) in CELL.items():
        ox,oy=i*SP,j*SP;F=dict(jungle='moss',greenhouse='terr',throneroom='til2',library='spr',museum='tile',mazeroom='dirt',cave='cave',kitchen='qz',disco='bk')[nm];B=dict(jungle='olive',greenhouse='grn',throneroom='brick',library='shelf',museum='con',mazeroom='bed',cave='cave',kitchen='qz',disco='bk')[nm]
        for x in range(-n,n+1):
            for y in range(-n,n+1):
                for z in(-2,): W[ox+x,oy+y,z]='dark'
                W[ox+x,oy+y,-1]=F
                e=6 if y==n else max(0,min(6,y)) if abs(x)==n else 0
                if abs(x)==n or y in(n,-n):
                    for z in range(e): W[ox+x,oy+y,z]=B
        q=lambda x,y,z,k: W.__setitem__((ox+x,oy+y,z),k)
        if nm=='jungle':
            for x in range(-n+1,n):
                for y in range(-n+1,n):
                    if abs(x+y*.5)<1.6: q(x,y,-1,'wat')
                    elif r.random()<.16: P.append((ox+x,oy+y,0,'grass',S.GT))
            for x,y in((-4,3),(4,4),(-3,-4)):
                for z in range(4): q(x,y,z,'log')
                for dx in range(-2,3):
                    for dy in range(-2,3):
                        for dz in range(3):
                            if abs(dx)+abs(dy)+dz<4 and abs(x+dx)<n: W.setdefault((ox+x+dx,oy+y+dy,3+dz),'leaf')
        if nm=='greenhouse':
            for y in range(-5,6):
                for x in(-5,-4,4,5):
                    if y%4==0: q(x,y,0,'slog')
                    else: q(x,y,-1,'dirt');P.append((ox+x,oy+y,0,'poppy' if (x+y)%3 else 'grass',None if (x+y)%3 else S.GT))
            for x in(-5,0,5):
                for y in(4,5): W.setdefault((ox+x,oy+y,5),'leaf');W.setdefault((ox+x,oy+y,4),'leaf')
        if nm=='throneroom':
            for y in range(-n+1,n): q(0,y,-1,'red');q(1,y,-1,'red');q(-1,y,-1,'red')
            for x in range(-3,4):
                for y in(4,5,6): q(x,y,0,'brick' if abs(x)>1 else 'red')
            for x in(-1,0,1): q(x,6,1,'oak');[q(x,6,z,'red' if x==0 else 'oak') for z in range(2,5)]
            for x in(-5,5):
                for y in(-2,3): [q(x,y,z,'mos') for z in range(4)];q(x,y,4,'sh')
        if nm=='library':
            for cx,cy in((-3,2),(3,-2)):
                for x in(-1,0,1): q(cx+x,cy,0,'slog')
                q(cx,cy,1,'lamp')
            for y in(-1,0,1,2): [q(5,y,z,'shelf') for z in range(3)]
        if nm=='museum':
            for x in range(-4,5):
                for y in range(1,6): q(x,y,0,'ring' if abs(x)<4 and 1<y<5 else 'san')
            for (x,y,z),k in rex().items(): W.setdefault((ox+round(x/4.4),oy+3+round(y/4.4),1+round(z/4.4)),'bone')
            for x in(-5,5): [q(x,-3,z,'cop') for z in range(3)];q(x,-3,3,'bulb')
        if nm=='mazeroom':
            for x in range(-5,6):
                for y in range(-5,6):
                    if (x in(-5,5) or y in(-5,5) or (x in(-2,2) and abs(y)>1 and abs(y)<4) ) and not(abs(x)<=1 and y==-5) and not(x==5 and y==0) and not(x==-5 and y==1): [q(x,y,z,'bed') for z in range(2)]
        if nm=='cave':
            for k in range(60):
                x,y=r.choice((-6,-5,-4,4,5,6)),r.randint(-6,6);[q(x,y,z,r.choice(('cave','cob'))) for z in range(r.randint(1,3))]
            for x,y in((-3,5),(4,2),(-4,-3)): [q(x,y,z,'pur') for z in range(3)]
        if nm=='kitchen':
            for x in range(-n+1,n):
                for y in range(-n+1,n): q(x,y,-1,'qz' if (x+y)%2 else 'bk')
            for x in range(-6,7): q(x,6,0,'fu' if x in(-2,2) else 'qz')
            for x in(-2,-1,0,1,2): q(x,1,0,'oak')
        if nm=='disco':
            C=['w_lime','w_yellow','w_orange','w_blue','w_magenta','red'];
            for x in range(-5,6):
                for y in range(-5,5): q(x,y,-1,C[((x//2)*7+(y//2)*3)%6])
            for x in(-3,-2,2,3): [q(x,6,z,'note') for z in range(2)]
            for x in(-6,6): [q(x,y,z,'pur') for y in(5,) for z in range(4)]
    for (i,j) in CELL.values():                                          # corridors
        for dx,dy in((1,0),(0,1)):
            if (i+dx,j+dy) in CELL.values():
                for q in range(n,SP-n+1):
                    for w in range(-2,3):
                        k=lambda z: ((i*SP+q*dx+w*dy),(j*SP+q*dy+w*dx),z)
                        if n<q<SP-n: W[k(-1)]='con';W[k(-2)]='dark'
                        if abs(w)==2 and n<q<SP-n: W[k(0)]='ora'
                        elif abs(w)<2 and q in(n,SP-n): [W.pop(k(z),None) for z in range(4)]
    voxels('w',W);plants('p',P);S.faces=f0
    T=dict(jungle=(.80,1.,.62),greenhouse=(1.,.92,.70),throneroom=(1,.70,.45),library=(1,.74,.46),museum=(.70,.78,1.),mazeroom=(.74,.78,.92),cave=(.72,.70,1.),kitchen=(1,.97,.92),disco=(.95,.55,1.))
    for nm,(i,j) in CELL.items(): lamp(0,'AREA',(i*SP-3,j*SP-6,13),1150 if nm in('mazeroom','museum','throneroom','disco') else 800,T[nm],5,to=(i*SP,j*SP,0))
    lamp(1,'AREA',(0,-10,60),9000,(.80,.86,1.),70,to=(0,0,0));station('stand',(0,-20,12),2,1.1);return dict(center=(0,-4,3))
def court():
    """two sides that look the same, for the two suspects; one dark hall"""
    world((.002,.002,.004),(.005,.005,.010),1);W={};f0=blocks_(STONE);a,y0,y1,h=24,-24,14,15
    for x in range(-a,a+1):
        for y in range(y0,y1+1):
            W[x,y,-1]='til2' if (x//2+y//2)%5 else 'tile'
            if abs(x)==a or y in(y0,y1):
                for z in range(h): W[x,y,z]='dark' if (x if y in(y0,y1) else y)%4 else 'con'
            W[x,y,h]='dark'
    for s in(-1,1):
        cx=s*8
        for x in range(-3,4):
            for y in range(4,11): W[cx+x,y,0]='ring' if abs(x)<3 and 4<y<10 else 'san'
        for x in(-5,5):
            for z in range(h): W[cx+x,10,z]='gst';W[cx+x,11,z]='gst'
            W[cx+x,9,5]='cop';W[cx+x,9,4]='bulb'
        for x in range(-4,5):
            for z in range(h): W[cx+x,13,z]='slog' if x%2 else 'oak'
    for z in range(h): W[0,12,z]=W[1,12,z]=W[-1,12,z]='brick'
    voxels('w',W);S.faces=f0
    for s in(-1,1):
        for x in(-5,5): lamp(0,'POINT',(s*8+x+.5,8.2,4.5),340,(1,.62,.34),.3)
        lamp(1,'AREA',(s*8,1,13),1500,(.86,.90,1.),5,to=(s*8,7,1))
    lamp(1,'AREA',(0,-10,14),1500,(.70,.78,1.),24,to=(0,-6,0));station('stand',(0,-4,1.7),2,1.1);return dict(center=(0,0,3))
for f in(museum,maze,green,throne,library,rooms9,court): setattr(Q,f.__name__,f)
if __name__=='__main__': Q.main(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
