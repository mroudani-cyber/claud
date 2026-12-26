"""building the way builders do: full blocks, slabs, stairs, walls, fences, lanterns; stone that changes with height and age.
A World holds full cubes in a grid (hidden faces are left out) and small parts as boxes cut from their texture."""
import math,random,numpy as np
from pathlib import Path
B_=Path(__file__).resolve().parent.parent/'dream/assets/mc/block'
def _h(x,y,z=0,s=0): n=(x*374761393+y*668265263+z*2147483647+s*974634777)&0xffffffff;n=((n^(n>>13))*1274126177)&0xffffffff;return((n^(n>>16))&0xffff)/65535.
def noise(x,y,s=0):
    i,j=math.floor(x),math.floor(y);u,v=x-i,y-j;u,v=u*u*(3-2*u),v*v*(3-2*v);a,b,c,d=(_h(i+p,j+q,0,s) for q in(0,1) for p in(0,1));return (a*(1-u)+b*u)*(1-v)+(c*(1-u)+d*u)*v
def fbm(x,y,s=0,o=4): return sum(noise(x*2**k,y*2**k,s+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
# block → texture(s) side, top, extra
MAT={'grass_path':('grass_path_side','grass_path_top'),'cactus':('cactus_side','cactus_top'),'bookshelf':('bookshelf','oak_planks'),'barrel':('barrel_side','barrel_top'),'crafting':('crafting_table_front','crafting_table_top'),'furnace':('furnace_front_on','furnace_top'),'grass':('grass_block_side','grass_block_top'),'log':('dark_oak_log','dark_oak_log_top'),'slog':('stripped_spruce_log','stripped_spruce_log_top'),'spr':('spruce_log','spruce_log_top'),'path':('grass_path_side','grass_path_top'),'black':('blackstone','blackstone_top')}
MIX={ # the older and lower, the darker and rougher
 'wall':[(('cobblestone',4),('mossy_cobblestone',5),('andesite',2)),(('cobblestone',2),('mossy_stone_bricks',3),('andesite',2),('stone_bricks',3)),(('stone_bricks',7),('cracked_stone_bricks',2),('andesite',2),('stone',1)),(('stone_bricks',6),('polished_andesite',2),('stone',1)),(('polished_andesite',5),('stone_bricks',4))],
 'roof':[(('_slate1',6),('_slate2',2)),(('_slate1',3),('_slate2',5)),(('_slate2',5),('_slate3',3))],
 'trim':[(('polished_andesite',3),('chiseled_stone_bricks',1))],'wood':[(('dark_oak_planks',3),('spruce_planks',2))],'plaster':[(('white_concrete_powder',5),('quartz_block_side',2),('diorite',0))],
 'rock':[(('stone',7),('andesite',5),('cobblestone',2))],'road':[(('grass_path',0),('path',4),('gravel',3),('coarse_dirt',0),('cobblestone',2))]}
def pick(m,x,y,z,t=0.):
    L=MIX[m];q=min(max(t,0),1)*(len(L)-1)+(_h(x,y,z,5)-.5)*.9;L=L[int(min(max(round(q),0),len(L)-1))];s=sum(w for _,w in L);r=_h(x,y,z,9)*s
    for n,w in L:
        r-=w
        if r<=0 and w: return n
    return L[0][0]
class World:
    def __init__(s): s.G={};s.P=[];s.L=[]
    def put(s,x,y,z,k): s.G[x,y,z]=k
    def rm(s,x,y,z): s.G.pop((x,y,z),None)
    def box(s,x,y,z,a,k): s.P.append((x+a[0],y+a[1],z+a[2],x+a[3],y+a[4],z+a[5],k))                   # a in blocks, inside the cell
    def slab(s,x,y,z,k,top=False): s.box(x,y,z,(0,0,.5*top,1,1,.5+.5*top),k)
    def stair(s,x,y,z,k,d,up=False):
        """d: the side the high step stands on: n(+y) s(-y) e(+x) w(-x)"""
        s.slab(x,y,z,k,up);a=dict(n=(0,.5,1,1),s=(0,0,1,.5),e=(.5,0,1,1),w=(0,0,.5,1))[d];s.box(x,y,z,(a[0],a[1],0 if up else .5,a[2],a[3],.5 if up else 1),k)
    def post(s,x,y,z,k,w=.5,h=1.): s.box(x,y,z,(.5-w/2,.5-w/2,0,.5+w/2,.5+w/2,h),k)
    def rail(s,x,y,z,k,d):
        s.post(x,y,z,k,.25)
        for h in(.38,.75): s.box(x,y,z,(0,.44,h,1,.56,h+.18) if d=='x' else (.44,0,h,.56,1,h+.18),k)
    def lantern(s,x,y,z,e=1.,hang=0):
        z+=.42*hang;s.box(x,y,z,(.36,.36,.05,.64,.64,.40),'_lamp');s.box(x,y,z,(.32,.32,0,.68,.68,.06),'polished_blackstone');s.box(x,y,z,(.32,.32,.38,.68,.68,.46),'polished_blackstone');s.box(x,y,z,(.41,.41,.46,.59,.59,.54),'polished_blackstone');s.box(x,y,z,(.485,.485,.54,.515,.515,.62+.5*(hang>0)),'polished_blackstone')
        for a in(.32,.62):
            for b in(.32,.62): s.box(x,y,z,(a,b,.06,a+.06,b+.06,.38),'polished_blackstone')
        s.L.append((x+.5,y+.5,z+.9 if not hang else z-.12,e))
def _dir(dx,dy): return ('e' if dx>0 else 'w') if abs(dx)>abs(dy) else ('n' if dy>0 else 's')
# ───────────── parts of a castle
def tower(W,cx,cy,z0,h,r,roof=1.,base=0,t0=0.,flag=None,win=True,gallery=True):
    """a round tower: a foot that spreads, belts, slits and lit windows, a gallery that leans out on corbels, a roof with a swept edge"""
    R=int(r+4)
    for x in range(-R,R+1):
        for y in range(-R,R+1):
            d=math.hypot(x,y);X,Y=cx+x,cy+y;a=math.atan2(y,x);o=_dir(-x,-y)
            for z in range(-base,h):
                q=z/h;rr=r+max(0,1.6*(1-(z+base)/max(6,h*.22)))
                if rr-1.05<=d<rr+.05:
                    rib=abs(((a/(math.pi/4))+.5)%1-.5)*math.pi/4*r<.62 and z<h-3
                    W.put(X,Y,z0+z,pick('trim' if z in(int(h*.42),h-5) else 'wall',X,Y,z0+z,t0+q*(1-t0)))
                elif d<rr-1.05 and z in(h-1,): W.put(X,Y,z0+z,'spruce_planks')
                rb=abs(((a/(math.pi/4)))%1-.5)*math.pi/4*r<.75 and r+.05<=d<r+1.05 and z<int(h*.42)-1
                if rb: W.put(X,Y,z0+z,pick('wall',X,Y,z0+z,t0+q*.8)) if z<int(h*.42)-2 else W.stair(X,Y,z0+z,'polished_andesite',o)
                if z in(int(h*.42),h-5) and r+.05<=d<r+1.0: W.stair(X,Y,z0+z,'polished_andesite',o,True)
            if gallery:
                if r+.05<=d<r+1.05: W.stair(X,Y,z0+h-2,pick('wall',X,Y,z0,.8),o,True)
                if r+.05<=d<r+2.05: W.stair(X,Y,z0+h-1,'polished_andesite',o,True) if d>=r+1.05 else W.put(X,Y,z0+h-1,pick('wall',X,Y,z0,.8))
                if r+1.05<=d<r+2.05:
                    c=int(round(a*(r+1.5)))%3;W.put(X,Y,z0+h,pick('wall',X,Y,z0+h,.9))
                    if c: W.put(X,Y,z0+h+1,pick('wall',X,Y,z0+h+1,1.));W.slab(X,Y,z0+h+2,'polished_andesite')
                if d<r+1.05: W.put(X,Y,z0+h-1,'spruce_planks')
    if win:
        for k in range(4):
            a=math.pi/4+k*math.pi/2+(math.pi/4 if k%2 else 0)*0
            for zz in range(int(h*.18),h-6,max(6,int(h*.27))): slit(W,cx,cy,r,a,z0+zz)
        for k in range(4): slit(W,cx,cy,r,k*math.pi/2,z0+int(h*.60),True)
    if roof:
        zr=z0+h+(3 if gallery else 0);ri=r+ (0 if gallery else 1.2)
        if gallery:
            for x in range(-R,R+1):
                for y in range(-R,R+1):
                    d=math.hypot(x,y);a=math.atan2(y,x)
                    if r-1.05<=d<r+.05:
                        for z in range(3): W.put(cx+x,cy+y,z0+h+z,'log' if int(round(a*r/1.0))%3==0 else (pick('plaster',cx+x,cy+y,z) if z!=1 or int(round(a*r))%3!=1 else '_win'))
        cone(W,cx,cy,zr,ri+1.6,int((ri*2.9+2)*roof),flag)
def slit(W,cx,cy,r,a,z,big=False):
    x,y=round(cx+math.cos(a)*(r-.4)),round(cy+math.sin(a)*(r-.4));dx,dy=round(math.cos(a)),round(math.sin(a))
    if dx and dy: dx=0
    ox,oy=x+dx,y+dy
    if not big: W.box(ox,oy,z,((.36,.94,0,.64,1.02,1.8) if dy<0 else (.36,-.02,0,.64,.06,1.8)) if dy else ((.94,.36,0,1.02,.64,1.8) if dx<0 else (-.02,.36,0,.06,.64,1.8)),'black_terracotta')
    else: [W.put(x,y,z+q,'_win') for q in range(3)]
    if big:
        W.stair(ox,oy,z-1,'polished_andesite',_dir(-dx,-dy),True);W.stair(ox,oy,z+3,'polished_andesite',_dir(-dx,-dy))
        for s in(-1,1): px,py=ox+(s if not dx else 0),oy+(s if dx else 0);[W.post(px,py,z+q,'polished_andesite',.5) for q in range(3)];
def cone(W,cx,cy,z0,r,h,flag=None):
    prev=r
    for z in range(h+1):
        q=z/h;rr=r*((1-q)**1.35*.86+.14*(1-q)**7);R=int(r)+1
        for x in range(-R,R+1):
            for y in range(-R,R+1):
                d=math.hypot(x,y)
                if rr-1.35<=d<rr+.1 or (z<h and d<rr+.1 and d>=r*((1-(z+1)/h)**1.35*.86+.14*(1-(z+1)/h)**7)-.4):
                    k=pick('roof',cx+x,cy+y,z0+z,q*1.1)
                    if d>=rr-.9 and rr>1.6 and (z*7+x*3+y*5)%1==0 and _h(cx+x,cy+y,z)<.75: W.stair(cx+x,cy+y,z0+z,k,_dir(-x,-y))
                    else: W.put(cx+x,cy+y,z0+z,k)
        prev=rr
    for q in range(3): W.post(cx,cy,z0+h+q,'polished_blackstone',.3 if q else .5)
    if flag:
        for a in range(5):
            for b in range(3):
                if a<4 or b!=1: W.box(cx,cy,z0+h+1,(.62+a*.5,.46+.10*math.sin(a*1.1),.1+b*.5,1.12+a*.5,.54+.10*math.sin(a*1.1),.6+b*.5),flag)
def curtain(W,p,q,z0,h,base=8,out=1):
    """a wall from p to q: buttresses, a belt, corbels under the walk, merlons with caps, lanterns"""
    (x0,y0),(x1,y1)=p,q;n=int(max(abs(x1-x0),abs(y1-y0)));ux,uy=(x1-x0)/n,(y1-y0)/n;l=math.hypot(ux,uy);nx,ny=(uy/l*out,-ux/l*out)
    o=_dir(-nx,-ny);i_=_dir(nx,ny)
    for i in range(n+1):
        cx,cy=x0+ux*i,y0+uy*i;but=i%9==4
        for w in range(-2,3):
            X,Y=round(cx+nx*w),round(cy+ny*w)
            for z in range(-base,h):
                if abs(w)<2 or z<0 and w==2 or (but and w==2 and z<h-4) or z==h-1: W.put(X,Y,z0+z,pick('trim' if z==int(h*.45) and w==1 else 'wall',X,Y,z0+z,(z+base*.4)/(h+base*.4)))
            if w==2 and but: W.stair(X,Y,z0+h-4,'polished_andesite',o)
            if w==2 and not but and i%3!=1: W.stair(X,Y,z0+h-2,pick('wall',X,Y,z0,.7),o,True)
            if w==2:
                W.put(X,Y,z0+h,pick('wall',X,Y,z0+h,.9))
                if i%4<2: W.put(X,Y,z0+h+1,pick('wall',X,Y,z0+h+1,1.));W.slab(X,Y,z0+h+2,'polished_andesite')
                else: W.slab(X,Y,z0+h+1,'polished_andesite')
            if w==-2: W.rail(X,Y,z0+h,'dark_oak_planks','x' if abs(ux)>abs(uy) else 'y') if i%2==0 else None
        if i%12==8: W.lantern(round(cx+nx),round(cy+ny),z0+h,.7)
def gable(W,x0,y0,x1,y1,z,axis,mat_='roof',over=1,steep=1.5,fill=None):
    """a steep roof with a swept foot, a ridge and closed timber gables"""
    a0,a1,b0,b1=(y0,y1,x0,x1) if axis=='x' else (x0,x1,y0,y1);half=(a1-a0)/2;c=(a0+a1)/2
    for a in range(a0-over-1,a1+over+2):
        d=half+over+1-abs(a-c);hh=lambda d:d*steep if d>2 else d*.7;top=int(hh(d));low=int(hh(max(0,d-1)))
        for b in range(b0-over,b1+over+1):
            X,Y=(b,a) if axis=='x' else (a,b);dr=(('n' if a<c else 's') if axis=='x' else ('e' if a<c else 'w'))
            edge=b in(b0-over,b1+over)
            for q in range(low,max(top,low+1)): W.put(X,Y,z+q,('dark_oak_planks' if edge else pick(mat_,X,Y,z+q,(q/(half*steep+1)))))
            if abs(a-c)>.6: W.stair(X,Y,z+max(top,low+1),'dark_oak_planks' if edge else pick(mat_,X,Y,z+top,(top/(half*steep+1))),dr)
            else: W.slab(X,Y,z+max(top,low+1),'polished_deepslate')
            if fill and b in(b0,b1) and a0<=a<=a1:
                for q in range(low): W.put(X,Y,z+q,'log' if abs(a-c)<.6 or q==0 or abs(a-c)==int(half) else ('_win' if abs(abs(a-c)-2)<.6 and 2<=q<=4 and half>4 else pick('plaster',X,Y,q)))
def arch(W,X,Y,z,w,h,dx,k='polished_andesite'):
    """a pointed window with a frame, one block deep; dx: True when the wall runs along x"""
    for i in range(-w-1,w+2):
        top=h-int((abs(i)/(w+.6))**1.6*(w+1.4))
        for q in range(-1,h+2):
            p=(X+i,Y) if dx else (X,Y+i);
            if abs(i)<=w and 0<=q<top: W.put(*p,z+q,'_win' if (i+q)%3 or w<1 else '_win2')
    return
def pine(W,x,y,z,h,s=0):
    for q in range(h): W.put(x,y,z+q,'spr')
    for q in range(2,h+2):
        t=(q-2)/h;r=(1-t)*(h*.27)*(1. if q%3 else .62)+.4
        for a in range(-5,6):
            for b in range(-5,6):
                if math.hypot(a,b)<=r+.5*_h(a+x,b+y,q,s) and (a or b or q>=h) and _h(x+a,y+b,z+q,s)>.10: W.G.setdefault((x+a,y+b,z+q),'_spruce')
def oak(W,x,y,z,h,r,s=0,leaf='_oak'):
    lx,ly=0.,0.;vx,vy=(_h(x,y,1,s)-.5)*.5,(_h(x,y,2,s)-.5)*.5
    for q in range(h): W.put(round(x+lx),round(y+ly),z+q,'log');lx+=vx;ly+=vy
    for k in range(4):
        a=k*1.7+_h(x,y,k,s)*2;bx,by,bz=x+lx+math.cos(a)*r*.6,y+ly+math.sin(a)*r*.6,z+h-1+(_h(x,y,k+9,s))*2
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                for q in range(-r,r+1):
                    if (i*i+j*j+q*q*1.9)**.5<r*.82*(.75+.5*_h(x+i,y+j,q+k,s)): W.G.setdefault((round(bx+i),round(by+j),round(bz+q)),leaf)
