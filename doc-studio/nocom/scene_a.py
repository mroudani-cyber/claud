"""the opening: fifteen thousand lights, one for every place that was found.  they come on from the center outwards, then fly together and write the name"""
from stage import *
from cues import *
import numpy as np
from PIL import Image,ImageDraw,ImageFont
SEC='a';A3,A4=S_('a3',-.3),S_('a4',-.35);N=15000;R=np.random.default_rng(12);HIT=at('a4','This',0,.0)+1.15
CU=np.array([(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)],np.float32);CF=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def places():
    n0,n1,n2=int(N*.42),int(N*.30),N-int(N*.42)-int(N*.30);r=6+120*R.random(n0)**.75;a=R.random(n0)*TAU;P=[np.stack([r*np.cos(a),r*np.sin(a)],1)]
    d=R.integers(0,8,n1)*TAU/8;u=4+135*R.random(n1)**.8;P.append(np.stack([u*np.cos(d),u*np.sin(d)],1)+R.normal(0,1.1,(n1,2)));c=np.stack([R.uniform(-105,105,70),R.uniform(-105,105,70)],1);k=R.integers(0,70,n2);P.append(c[k]+R.normal(0,2.6,(n2,2))*R.random((n2,1)));return np.concatenate(P)
CELL=37./87;SZ=np.full(N,CELL*.5)
def letters(s='NOCOM'):
    """the letters of the game, built from whole blocks: three blocks to a dot, six deep"""
    import prints;a=np.asarray(prints.mc(s,1).convert('RGBA'))[:,:,3]>128;y,x=np.nonzero(a);a=a[y.min():y.max()+1,x.min():x.max()+1];h,w=a.shape;L=[(u*3+p,d,(h-1-v)*3+q) for v in range(h) for u in range(w) if a[v,u] for p in range(3) for q in range(3) for d in range(6)]
    L=np.array(L,float);R.shuffle(L);M=len(L);k=np.concatenate([np.arange(min(M,N)),R.integers(0,M,max(0,N-M))]);SZ[M:]*=.86;P=L[k];return np.stack([(P[:,0]-w*1.5+.5)*CELL,(P[:,1]-2.5)*CELL,P[:,2]*CELL],1)
P_=Path(__file__).resolve().parent.parent/'intro/assets/fonts'
def setup():
    global A_,B_,O_,Q_,F_;start(exposure=.4,top=(.006,.009,.022),bottom=(.010,.014,.030),mid=(.5,(.012,.016,.034)),strength=1.,look='AgX - Punchy')
    p=places();p=p[np.argsort(np.hypot(p[:,0],p[:,1]))];O_=np.hypot(p[:,0],p[:,1]);A_=np.concatenate([p,np.zeros((N,1))],1);B_=letters();B_[:,2]+=5.;Q_=R.random((N,4));F_=R.normal(0,1,(N,3))
    black();S.light('SUN',(0,0,0),4.2,(1,.84,.62),.02,to=(.45,.75,-.5));S.light('SUN',(0,0,0),1.1,(.5,.62,1.),.1,to=(-.7,.4,-.2));m=[S.mat('pt'+q,S.B(q),emit=e) for q,e in(('oak_planks',.35),('birch_planks',.35),('stone_bricks',.35),('oak_planks',.35),('birch_planks',.35),('spruce_planks',.4),('mossy_cobblestone',.35))];c=dict()
    c['pf']=S.mesh('pf',[(0,0,-90)]*(8*N),[tuple(8*i+q for q in f) for i in range(N) for f in CF],[(0,0),(0,1),(1,1),(1,0)]*(6*N),m,[int(Q_[i,3]*6.99) for i in range(N) for _ in range(6)])
    return c
def act(c,t):
    f=at('a3','fifteen',0,-.1);d0=A3+.1;on=d0+(O_/140)**.8*(E_('a3',-1.3)-d0)+Q_[:,0]*.5;e=np.clip((t-on)/.35,0,1);e=1-(1-e)**3;fl=np.clip((t-on)/.7,0,1);H=(.34+.45*Q_[:,1]**3)*e
    s=np.stack([H*.5,H*.5,H*.5],1);P=A_.copy();P[:,2]=H*.5-.3;s*=(1+1.6*(1-fl)*(e>0))[:,None]**.6
    q=np.clip((t-(A4-.15)-Q_[:,2]*.55)/1.05,0,1);w=(q*q*(3-2*q))[:,None]                    # everything lifts, turns once around, and lands as letters
    a=(1-w[:,0])*1.1;mid=P*(1-w)+B_*w;x,y=mid[:,0].copy(),mid[:,1].copy();sw=np.sin(q*PI)*.9;mid[:,0]=x*np.cos(sw)-y*np.sin(sw);mid[:,1]=x*np.sin(sw)+y*np.cos(sw);mid[:,2]+=np.sin(q*PI)*(5+9*Q_[:,1])
    z=SZ[:,None]*np.ones(3)*(1+.35*max(0,1-(t-HIT)/.35)*(t>=HIT));s=s*(1-w)+z*w;br=(.0*np.sin(t*2+Q_[:,3]*9))[:,None]*F_*w;P=mid+br
    c['pf'].data.vertices.foreach_set('co',((P[:,None]+CU[None]*s[:,None]).reshape(-1,3)).astype(np.float32).ravel());c['pf'].data.update()
V_=lambda a,b,q:tuple(lerp(x,y,q) for x,y in zip(a,b))
def shot(c,t):
    d=hand(t,.05)
    if t<A4: q=smooth(seg(t,A3-1.,A4+1.5));cam(Vector(V_((3,-20,2.6),(26,-74,46),q))+d,V_((0,14,1.),(0,2,0),q),26)
    else: q=out(seg(t,A4,A4+1.6),3);r=seg(t,HIT,END['a']);cam(Vector(V_((25,-73,44),(-2.0,-47+4.5*r,10.5),q))+d+shake(t,HIT,.22,.4),V_((0,2,0),(0,0,8.3),q),34)
if __name__=='__main__': SEC=sys.argv.pop(2) if sys.argv[1]!='frames' else sys.argv.pop();main(setup,act,shot,END['a'])
