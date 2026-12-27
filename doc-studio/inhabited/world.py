"""blocks → triangles with the soft corner shading of the game; trees, plants, a cabin"""
import numpy as np,math,random;from pathlib import Path;from PIL import Image
MC=Path(__file__).resolve().parent.parent/'dream/assets/mc';TEX=[];LAY={}
def lay(n):
    if n not in LAY:
        i=Image.open(MC/f'block/{n}.png').convert('RGBA');w=i.width;i=i.crop((0,0,w,w)).resize((16,16),Image.NEAREST);a=np.asarray(i).copy();m=a[...,3]>10
        if not m.all() and m.any(): a[~m,:3]=a[m][:,:3].mean(0)
        LAY[n]=len(TEX);TEX.append(a)
    return LAY[n]
def flat():
    if '_w' not in LAY: LAY['_w']=len(TEX);TEX.append(np.full((16,16,4),255,'u1'))
    return LAY['_w']
def box(c,h,col,M=None,tex=None,uv=None,ao=1.):
    """a plain box: middle, half sizes, colour (linear), turn; tex: picture of a block, one per block of size"""
    l=flat() if tex is None else lay(tex);o=[];M=np.eye(3) if M is None else M;c=np.array(c,float);h=np.array(h,float)
    for a in range(3):
        for sg in(1,-1):
            n=np.zeros(3);n[a]=sg;u,v=((1,2),(0,2),(0,1))[a];U=np.zeros(3);V=np.zeros(3);U[u]=1;V[v]=1;a_=2*h[u] if tex else 1;b_=2*h[v] if tex else 1
            q=[(n*h-U*h-V*h,0,b_),(n*h+U*h-V*h,a_,b_),(n*h+U*h+V*h,a_,0),(n*h-U*h+V*h,0,0)]
            for i in(0,1,2,0,2,3): p,s_,t_=q[i];o.append((*(c+M@p),*(M@n),s_,t_,l,*col,ao))
    return np.array(o,'f4')
GT,LT=(.50,.74,.36),(.36,.60,.26)
# id: top, side, bottom, tint of top, tint of side
B={1:('grass_block_top','grass_block_side','dirt',GT,(1,1,1)),2:('dirt',)*3,3:('stone',)*3,4:('oak_log_top','oak_log','oak_log_top'),5:('oak_leaves',)*3+(LT,LT),6:('spruce_log_top','spruce_log','spruce_log_top'),7:('spruce_leaves',)*3+((.34,.52,.38),)*2,8:('coal_ore',)*3,9:('iron_ore',)*3,10:('gold_ore',)*3,11:('diamond_ore',)*3,12:('bedrock',)*3,13:('gravel',)*3,14:('oak_planks',)*3,15:('cobblestone',)*3,16:('dark_oak_planks',)*3,17:('redstone_ore',)*3,18:('coarse_dirt',)*3,19:('mossy_cobblestone',)*3,20:('glowstone',)*3,21:('podzol_top','dirt','dirt'),22:('dark_oak_log_top','dark_oak_log','dark_oak_log_top')}
CUT={5,7}
def mesh(v,org=(0,0,0),dark=None):
    """v[x,y,z] block ids → float32 (pos3, normal3, u, v, layer, r, g, b, ao)"""
    p=np.pad(v,1);s=(p>0);op=s&~np.isin(p,list(CUT));out=[];X,Y,Z=v.shape
    D=[((0,0,1),(1,0,0),(0,1,0)),((0,0,-1),(1,0,0),(0,-1,0)),((1,0,0),(0,1,0),(0,0,1)),((-1,0,0),(0,-1,0),(0,0,1)),((0,1,0),(-1,0,0),(0,0,1)),((0,-1,0),(1,0,0),(0,0,1))]
    for n,(N,U,V_) in enumerate(D):
        N,U,V_=map(np.array,(N,U,V_));nb=np.roll(p,-N,(0,1,2));no=np.roll(op,-N,(0,1,2));vis=(p>0)&~no&~((nb==p)&np.isin(p,list(CUT)));vis[[0,-1]]=0;vis[:,[0,-1]]=0;vis[...,[0,-1]]=0
        if n==1: vis[...,1]=0
        I=np.argwhere(vis)
        if not len(I): continue
        ids=p[tuple(I.T)];q=[];at=lambda o:s[tuple((I+N+o).T)].astype(np.float32)
        c=I-1+.5+N*.5
        for a,b in((-1,-1),(1,-1),(1,1),(-1,1)):
            s1,s2,s3=at(U*a),at(V_*b),at(U*a+V_*b);ao=np.where((s1>0)&(s2>0),3,s1+s2+s3);q.append((c+U*a*.5+V_*b*.5,(a+1)/2,(1-b)/2,1-ao*.21))
        k=0 if n==0 else 2 if n==1 else 1;L=np.zeros(len(I));T=np.ones((len(I),3))
        for i in np.unique(ids): m=ids==i;L[m]=lay(B[i][k]);T[m]=(B[i][3] if k==0 else B[i][4]) if len(B[i])>3 and k<2 else (1,1,1)
        F=[np.hstack([w+np.array(org),np.tile(N,(len(I),1)),np.full((len(I),1),u),np.full((len(I),1),vv),L[:,None],T,ao[:,None]]) for w,u,vv,ao in q];flip=(q[0][3]+q[2][3])<(q[1][3]+q[3][3])
        a=np.stack([F[0],F[1],F[2],F[0],F[2],F[3]],1);b=np.stack([F[1],F[2],F[3],F[1],F[3],F[0]],1);out.append(np.where(flip[:,None,None],b,a).reshape(-1,13))
    return np.concatenate(out).astype('f4') if out else np.zeros((0,13),'f4')
def plants(L):
    """(x,y,z,height,turn,texture,tint) → two crossed pictures"""
    o=[]
    for x,y,z,h,t,n,c in L:
        l=lay(n)
        for q in(.785+t,2.356+t):
            u,v=math.cos(q)*.5*min(1,h),math.sin(q)*.5*min(1,h);P=[(x-u,y-v,z,0,1),(x+u,y+v,z,1,1),(x+u,y+v,z+h,1,0),(x-u,y-v,z+h,0,0)]
            for i in(0,1,2,0,2,3): a=P[i];o.append((*a[:3],0,0,1,a[3],a[4],l,*c,.55 if a[4] else 1.))
    return np.array(o,'f4').reshape(-1,13)
def oak(v,x,y,z,r,h=None):
    h=h or r.randint(4,6);X,Y,Z=v.shape
    for k in range(h-2,h+2):
        R=2 if k<h else 1
        for a in range(-R,R+1):
            for b in range(-R,R+1):
                if abs(a)==R and abs(b)==R and (k>=h or r.random()<.5): continue
                i,j,q=x+a,y+b,z+k
                if 0<=i<X and 0<=j<Y and 0<=q<Z and v[i,j,q]==0: v[i,j,q]=5
    for k in range(h):
        if z+k<Z: v[x,y,z+k]=4
def spruce(v,x,y,z,r,h,leaf0=5):
    """a tall trunk with leaves only high above the heads"""
    X,Y,Z=v.shape
    for k in range(leaf0,h+2):
        q=(h+2-k);R=min(4,max(1,int(q*.42*(1 if (h-k)%3 else .62)+.6)))
        for a in range(-R,R+1):
            for b in range(-R,R+1):
                if abs(a)+abs(b)>R*1.45: continue
                i,j=x+a,y+b
                if 0<=i<X and 0<=j<Y and z+k<Z and v[i,j,z+k]==0 and r.random()>.05: v[i,j,z+k]=7
    for k in range(h):
        if z+k<Z: v[x,y,z+k]=6
