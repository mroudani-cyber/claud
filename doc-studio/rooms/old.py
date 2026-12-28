"""the game as it looked in 2010: light in steps, no smooth corners, hard pixels, a hand on a mouse"""
import numpy as np,math,random,moderngl;from pathlib import Path;from PIL import Image
MC=Path(__file__).resolve().parent.parent/'dream/assets/mc';T=[];LY={}
def lay(n,box=None):
    k=(n,box)
    if k not in LY:
        i=Image.open(MC/f'{n}.png').convert('RGBA')
        i=i.crop(box) if box else i.crop((0,0,i.width,i.width));a=np.asarray(i.resize((16,16),Image.NEAREST)).copy();m=a[...,3]>10
        if m.any(): a[~m,:3]=a[m][:,:3].mean(0)
        LY[k]=len(T);T.append(a)
    return LY[k]
G=(.56,.82,.36);LF=(.36,.62,.24)
# id: top, side, bottom, tint of the top
B={1:('grass_block_top','grass_block_side','dirt',G),2:('dirt',)*3,3:('stone',)*3,4:('oak_log_top','oak_log','oak_log_top'),5:('oak_leaves',)*3,6:('cobblestone',)*3,7:('oak_planks',)*3,8:('sand',)*3,9:('gravel',)*3,10:('furnace_top','furnace_side','furnace_top'),11:('glass',)*3}
OPEN={0,5,11}
X,Y,Z=80,104,40
def world(second=False):
    r=random.Random(5);n=np.random.default_rng(3);v=np.zeros((X,Y,Z),'u1');q=np.asarray(Image.fromarray(n.random((14,9)).astype('f4')).resize((Y,X),Image.BICUBIC));H=np.zeros((X,Y),int)
    for x in range(X):
        for y in range(Y):
            if y>=45: h=5+(q[x,y]-.5)*3
            else: h=11
            if y<=36:
                d=36-y+(q[x,y]-.5)*7;h=max(11,12+min(d,7)*.95+max(0,d-7)*.55)
                if 28<=x<=36: h=max(h,15)
            if 36<y<45 and x<9: h=12+(9-x)*.8
            far=y-72+(q[x,y]-.5)*9
            if far>0: h=min(10,7+far*.8)+max(0,far-16)*.35
            H[x,y]=h=int(round(min(h,30)));v[x,y,:h]=3;v[x,y,max(0,h-3):h]=2;v[x,y,h]=1 if h>8 else 8
    # the corridor in the hill, as in the pictures: dirt, panels of stone, floor of stone
    v[30:35,21:36,12:15]=0;v[30:35,21:36,11]=3;v[29,21:36,12:15]=2;v[35,21:36,12:15]=2;v[28:37,20:37,15]=2;v[29:36,36,12:15]=2;v[29,22:35,13]=3;v[29,25:31,12]=3;v[35,21:27,12:14]=3;v[35,31:34,13]=3;v[29:36,20,12:15]=2;v[35,24:27,12:15]=6;v[35,29:31,12:14]=6;v[31:33,36,12:14]=0;v[31:33,36,11]=3
    v[33:35,31,12]=0
    # the bridge of dirt that stops above the water
    v[38:40,43:59,11]=1;v[38,59,11]=1
    # the house on the other side, exactly in line
    hx,hy=36,80;v[hx:hx+6,hy:hy+6,8:11]=2;v[hx:hx+6,hy:hy+6,10]=6
    for a in range(6):
        for b in range(6):
            if a in(0,5) or b in(0,5): v[hx+a,hy+b,11:14]=7
    for a in(0,5):
        for b in(0,5): v[hx+a,hy+b,11:15]=4
    v[hx:hx+6,hy:hy+6,14]=6;v[hx+2:hx+4,hy,11:13]=0;v[hx+1,hy,12]=11;v[hx+4,hy,12]=11;v[hx+1:hx+5,hy+1:hy+5,11:14]=0
    for x,y in [(8,28),(16,24),(23,30),(46,29),(52,24),(58,32),(12,88),(22,92),(50,90),(57,86),(30,96),(46,99),(5,82),(42,18),(27,14),(70,27),(66,89),(74,94)]:
        z=int(np.max(np.nonzero(v[x,y])[0]))+1;h=r.randint(4,6)
        if v[x,y,z-1]!=1: continue
        for k in range(h-2,h+2):
            R=2 if k<h else 1
            for a in range(-R,R+1):
                for b in range(-R,R+1):
                    if abs(a)==R and abs(b)==R and (k>=h or r.random()<.5): continue
                    i,j,l=x+a,y+b,z+k
                    if 0<=i<X and 0<=j<Y and l<Z and v[i,j,l]==0: v[i,j,l]=5
        v[x,y,z:z+h]=4
    return v
# torches: cell, wall it hangs on
def torches(second=False):
    t=[((30,y,13),(-1,0)) for y in(23,26,29,32,34)]+[((34,y,13),(1,0)) for y in(22,28,33)]+[((30,37,13),(0,-1)),((33,37,13),(0,-1)),((38,45,12),(0,0)),((39,52,12),(0,0)),((38,79,12),(0,1)) if 0 else ((37,79,12),(0,1)),((40,79,12),(0,1)),((22,37,13),(0,-1)),((44,37,14),(0,-1))];return t
CHEST=[(30,y,12) for y in(22,24,27,30,33)]
FURN=[(34,29,12),(34,30,12)]
def light(v,tor,day=True):
    op=np.isin(v,list(OPEN));sky=np.zeros(v.shape,int);s=np.zeros(v.shape,int)
    up=np.cumprod(op[:,:,::-1],2)[:,:,::-1].astype(bool);sky[up]=15 if day else 0
    for (c,_) in tor: s[c]=14
    for f in(sky,s):
        for _ in range(15):
            p=np.pad(f,1);m=np.maximum.reduce([p[2:,1:-1,1:-1],p[:-2,1:-1,1:-1],p[1:-1,2:,1:-1],p[1:-1,:-2,1:-1],p[1:-1,1:-1,2:],p[1:-1,1:-1,:-2]])-1;n=np.where(op,np.maximum(f,m),f)
            if (n==f).all(): break
            f[...]=n
    return np.maximum(sky,s)
def lum(l): f=1-np.asarray(l)/15;return (1-f)/(f*3+1)*.95+.05
SH={(0,0,1):1.,(0,0,-1):.5,(1,0,0):.6,(-1,0,0):.6,(0,1,0):.8,(0,-1,0):.8}
def quad(o,P,uv,l,c):
    for i in(0,1,2,0,2,3): o.append((*P[i],*uv[i],l,*c))
def cube(o,lo,hi,layers,c,uvs=None):
    """a box; layers and uvs per side: top,bottom,+x,-x,+y,-y"""
    a,b=np.array(lo,float),np.array(hi,float);x0,y0,z0=a;x1,y1,z1=b
    S=[((0,0,1),[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]),((0,0,-1),[(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)]),((1,0,0),[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)]),((-1,0,0),[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)]),((0,1,0),[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)]),((0,-1,0),[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)])]
    for i,(n,P) in enumerate(S):
        u=uvs[i] if uvs else (0,0,1,1);quad(o,P,[(u[0],u[3]),(u[2],u[3]),(u[2],u[1]),(u[0],u[1])],layers[i],[k*SH[n] for k in c])
def mesh(v,L):
    o=[];p=np.pad(v,1);D=[(0,0,1),(0,0,-1),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0)];out=[]
    C={(0,0,1):[(0,0,1),(1,0,1),(1,1,1),(0,1,1)],(0,0,-1):[(0,1,0),(1,1,0),(1,0,0),(0,0,0)],(1,0,0):[(1,0,0),(1,1,0),(1,1,1),(1,0,1)],(-1,0,0):[(0,1,0),(0,0,0),(0,0,1),(0,1,1)],(0,1,0):[(1,1,0),(0,1,0),(0,1,1),(1,1,1)],(0,-1,0):[(0,0,0),(1,0,0),(1,0,1),(0,0,1)]};UV=[(0,1),(1,1),(1,0),(0,0)];LL=np.pad(L,1,constant_values=15)
    for n in D:
        nb=np.roll(p,[-k for k in n],(0,1,2));vis=(p>0)&np.isin(nb,list(OPEN))&~((nb==p)&(p==11));vis[[0,-1]]=0;vis[:,[0,-1]]=0;vis[...,[0,-1]]=0
        if n==(0,0,-1): vis[...,1]=0
        I=np.argwhere(vis)
        if not len(I): continue
        ids=p[tuple(I.T)];l=lum(LL[tuple((I+n).T)])*SH[n];k=0 if n[2]==1 else 2 if n[2]==-1 else 1;t=np.array([lay('block/'+B[i][k]) if i else 0 for i in range(12) if i in B or i==0]);t={i:lay('block/'+B[i][k]) for i in np.unique(ids)};Lr=np.array([t[i] for i in ids]);c=np.stack([l]*3,1)
        for i in np.unique(ids):
            if i==5: c[ids==i]*=LF
            elif len(B[i])>3 and k==0: c[ids==i]*=B[i][3]
        V=[np.hstack([I-1+np.array(C[n][j]),np.tile(UV[j],(len(I),1)),Lr[:,None],c]) for j in range(4)];out.append(np.stack([V[0],V[1],V[2],V[0],V[2],V[3]],1).reshape(-1,9))
    return np.concatenate(out).astype('f4')
def boxuv(name,u,v,w,h,d,s=64):
    """six pieces of an entity picture → layers"""
    f=lambda x,y,a,b:lay(name,(x,y,x+a,y+b));return [f(u+d,v,w,d),f(u+d+w,v,w,d),f(u,v+d,d,h),f(u+d+w,v+d,d,h),f(u+2*d+w,v+d,w,h),f(u+d,v+d,w,h)]
def chest(o,c,l,lid=0.,face=1):
    """faces +x (the corridor)"""
    x,y,z=c;k=[lum(l)]*3;e=1/16;N='entity/chest/normal';flip=[(0,1,1,0)]*6
    b=boxuv(N,0,19,14,10,14);t=boxuv(N,0,0,14,5,14);order=lambda q:[q[1],q[0],q[4],q[5],q[2],q[3]]                       # the front looks to +x; the new pictures stand on their head
    cube(o,(x+e,y+e,z),(x+1-e,y+1-e,z+10*e),order(b),k,flip);p=[];cube(p,(x+e,y+e,z+9*e),(x+1-e,y+1-e,z+14*e),order(t),k,flip);la=boxuv(N,0,0,2,4,1);cube(p,(x+1-e,y+7*e,z+7*e),(x+1,y+9*e,z+11*e),order(la),k,flip)
    if lid:
        a=lid*1.35;hx,hz=x+e,z+9*e;q=[]
        for P in p: dx,dz=P[0]-hx,P[2]-hz;q.append((hx+dx*math.cos(a)-dz*math.sin(a),P[1],hz+dx*math.sin(a)+dz*math.cos(a),*P[3:]))
        p=q
    o+=p
def torch(o,c,w):
    x,y,z=c;l=lay('block/torch');e=1/16;p=[];cube(p,(-e,-e,0),(e,e,10*e),[l]*6,(1/.6,)*3,[(7*e,6*e,9*e,8*e),(7*e,14*e,9*e,1)]+[(7*e,6*e,9*e,1)]*4);p=[(*q[:6],1,1,1) for q in p];t=.38 if any(w) else 0
    for q in p:
        a=np.array(q[:3]);d=np.array([-w[0],-w[1],0.]);a=a+d*math.tan(t)*a[2];o.append((x+.5+w[0]*.46+a[0],y+.5+w[1]*.46+a[1],z+(.2 if any(w) else 0)+a[2],*q[3:]))
def things(v,L,lids={},second=False,lit=None):
    o=[];[chest(o,c,L[c],lids.get(c,0.)) for c in CHEST];fr=lay('block/furnace_front');sd,tp=lay('block/furnace_side'),lay('block/furnace_top')
    for c in FURN: cube(o,c,np.array(c)+1,[tp,tp,sd,fr,sd,sd],[lum(L[c[0]-1,c[1],c[2]])]*3)
    for c,w in (torches() if lit is None else lit): torch(o,c,w)
    lo,up=lay('block/oak_door_bottom'),lay('block/oak_door_top');k=[lum(L[31,35,13]) if lit is not None else 1.]*3                 # the door stands open
    for z,l in((12,lo),(13,up)): cube(o,(31,36,z),(31+3/16,37,z+1),[l]*6,k)
    r=random.Random(4);pp,gr=lay('block/poppy'),lay('block/grass')
    for _ in range(170):
        x,y=r.randrange(2,X-2),r.choice([r.randrange(37,43),r.randrange(6,36),r.randrange(84,100)]);z=int(np.max(np.nonzero(v[x,y])[0]))+1 if v[x,y].any() else 0
        if v[x,y,z-1]!=1 or 30<=x<=34 or x in(38,39): continue
        l,c=(pp,(1,1,1)) if r.random()<.10 else (gr,G)
        if l==gr and y>36: continue
        for a in(.146,-.146): quad(o,[(x+.146,y+(.146 if a>0 else .854),z),(x+.854,y+(.854 if a>0 else .146),z),(x+.854,y+(.854 if a>0 else .146),z+1),(x+.146,y+(.146 if a>0 else .854),z+1)],[(0,1),(1,1),(1,0),(0,0)],l,c)
    return np.array(o,'f4')
VS="#version 330\nin vec3 p;in vec2 t;in float l;in vec3 c;uniform mat4 VP;uniform vec3 eye;out vec2 T;out float L,R;out vec3 C;void main(){gl_Position=VP*vec4(p,1);T=t;L=l;C=c;R=length(p-eye);}"
FS="#version 330\nin vec2 T;in float L,R;in vec3 C;uniform sampler2DArray a;uniform vec3 fog;uniform vec2 fr;uniform float al;out vec4 o;void main(){vec4 k=texture(a,vec3(T,L));if(k.a<.5)discard;o=vec4(mix(k.rgb*C,fog,clamp((R-fr.x)/(fr.y-fr.x),0.,1.)),al);}"
SKY=(.53,.72,.98);FOG=(.74,.85,1.)
class Game:
    def __init__(s,w=854,h=480):
        c=s.c=moderngl.create_standalone_context(**({} if __import__('os').name=='nt' else dict(backend='egl')));s.w,s.h=w,h;s.p=c.program(vertex_shader=VS,fragment_shader=FS);s.col=c.texture((w,h),4);s.fb=c.framebuffer([s.col],c.depth_renderbuffer((w,h)));s.v=world();s.L=light(s.v,torches());M=mesh(s.v,s.L);things(s.v,s.L,{});s.wl=[lay('block/water_still',(0,16*k,16,16*k+16)) for k in range(32)];s.dirt=[lay('block/dirt')]*6;s.white=len(T);T.append(np.full((16,16,4),255,'u1'));a=np.stack(T);s.t=c.texture_array((16,16,len(a)),4,a.tobytes());s.t.build_mipmaps();s.t.filter=(moderngl.NEAREST_MIPMAP_LINEAR,moderngl.NEAREST);s.m=s.vao(M);s.n=s.vao(things(s.v,s.L));s.N={}
    def dark(s,n):
        """the hill cut open at the height of the ceiling, with the first n torches burning"""
        t=[q for q in torches() if q[0][1]<36];t.sort(key=lambda q:q[0][1]);t=t[:n];L=light(s.v,t,False);v=s.v.copy();L[:,:,15:]=0;L[:,37:]=0;v[:,:,15:]=0;v[:,38:]=0;M=mesh(v,L)
        T_=things(v,L,lit=t);tri=T_.reshape(-1,3,9);keep=(tri[...,1].max(1)<37.1)&(tri[...,2].min(1)>10.9)&(tri[...,2].max(1)<15.2);return [s.vao(M),s.vao(tri[keep].reshape(-1,9))]
    def vao(s,M): b=s.c.buffer(np.asarray(M,'f4').tobytes());return s.c.vertex_array(s.p,[(b,'3f 2f 1f 3f','p','t','l','c')])
    def shot(s,eye,yaw,pitch,t=0.,fov=70,lids=None,held=True,far=62,ortho=None,bob=0.,extra=None,night=None):
        """yaw 0 looks to +y, to the right is plus"""
        from math import sin,cos,tan,radians as R
        c=s.c;y,q=R(yaw),R(pitch);f=np.array([sin(y)*cos(q),cos(y)*cos(q),sin(q)]);r=np.array([cos(y),-sin(y),0]);u=np.cross(r,f);V=np.eye(4);V[0,:3],V[1,:3],V[2,:3]=r,u,-f;e=np.array(eye,float);V[:3,3]=-V[:3,:3]@e;a=s.w/s.h
        if ortho: P=np.diag([1/(ortho*a),1/ortho,-1/100,1.]);P[2,3]=0
        else: k=1/tan(R(fov)/2);n,F=.05,200;P=np.zeros((4,4));P[0,0]=k/a;P[1,1]=k;P[2,2]=(F+n)/(n-F);P[2,3]=2*F*n/(n-F);P[3,2]=-1
        FOG,SKY=(globals()['FOG'],globals()['SKY']) if night is None else ((0,0,0),(0,0,0))
        s.fb.use();s.fb.clear(*FOG,1.,depth=1.);c.enable(moderngl.DEPTH_TEST);c.disable(moderngl.BLEND);s.t.use(0);p=s.p;w=lambda k,v:p[k].write(np.asarray(v,'f4').tobytes());w('VP',(P@V).T);w('eye',e);w('fog',FOG);w('fr',(far*.45,far) if not ortho else (900,1000));p['al'].value=1.
        if not ortho: o=[];z=e[2]+9;quad(o,[(e[0]-400,e[1]-400,z),(e[0]+400,e[1]-400,z),(e[0]+400,e[1]+400,z),(e[0]-400,e[1]+400,z)],[(0,0)]*4,s.white,SKY);w('fr',(8,150));q=s.vao(o);q.render();q.release();s.fb.clear(depth=1.,color=None) if 0 else None;w('fr',(far*.45,far))
        if night is not None:
            if night not in s.N: s.N[night]=s.dark(night)
            for q in s.N[night]: q.render()
            return np.frombuffer(s.fb.read(components=3),'u1').reshape(s.h,s.w,3)[::-1].copy()
        s.m.render()
        if extra: q=s.vao(extra(s));q.render();q.release()
        if lids: q=s.vao(things(s.v,s.L,lids));q.render();q.release()
        else: s.n.render()
        c.enable(moderngl.BLEND);c.blend_func=(moderngl.SRC_ALPHA,moderngl.ONE_MINUS_SRC_ALPHA);p['al'].value=.72;o=[];g=s.wl[int(t*10)%32]
        for x in range(0,X,1):
            for yy in range(45,82): 
                if s.v[x,yy,8]==0: quad(o,[(x,yy,8.88),(x+1,yy,8.88),(x+1,yy+1,8.88),(x,yy+1,8.88)],[(0,1),(1,1),(1,0),(0,0)],g,(.25,.42,1.))
        q=s.vao(o);q.render();q.release();p['al'].value=1.;c.disable(moderngl.BLEND)
        if held and not ortho:
            pass
            c.disable(moderngl.DEPTH_TEST) if 0 else None;o=[];l=lum(s.L[tuple(int(k) for k in e)]);cube(o,(-.5,-.5,-.5),(.5,.5,.5),s.dirt,(l,)*3);M=np.array([[cos(.785),-sin(.785),0],[sin(.785),cos(.785),0],[0,0,1]]);b=bob;of=np.array([.56+.02*sin(b),.72,-.52-.02*abs(cos(b))]);o=[(*(np.array(q[:3])@M.T*.4+of),*q[3:]) for q in o];V2=np.zeros((4,4));V2[0,0]=1;V2[1,2]=1;V2[2,1]=-1;V2[3,3]=1;P2=P.copy();k=1/tan(R(70)/2);P2[0,0]=k/a;P2[1,1]=k;P2[2,2]=-1.0;P2[2,3]=-.1;D=np.eye(4);D[2,2]=.02;D[2,3]=-.97;w('VP',(D@P2@V2).T if 0 else (np.array([[1,0,0,0],[0,1,0,0],[0,0,.02,-.97],[0,0,0,1]])@P2@V2).T);w('eye',(0,0,0));w('fr',(900,1000));q=s.vao(o);q.render();q.release()
        return np.frombuffer(s.fb.read(components=3),'u1').reshape(s.h,s.w,3)[::-1].copy()
