"""what every Matchbox scene needs: the places, the players with things in their hands, original recordings on panels that stand in the world"""
import sys;from pathlib import Path
M_=Path(__file__).resolve().parent;sys.path.insert(0,str(M_.parent/'flow'))
from demo import *
import world as WD
IT=MC/'item';CL_=M_/'out/clips';INV=np.interp(np.arange(256)/255.,R3.CUR.mean(-1) if R3.CUR.ndim>1 else R3.CUR,(np.arange(4096)/4095.)**2.2*8.).astype(np.float32)
_v={}
def clip(g,name,t,fps=24,crop=None):
    """a frame of an original recording, turned back to light so that it comes out of the film curve the way it was"""
    n=len(_v.setdefault(name,sorted((CL_/name).glob('*.jpg'))));i=int(clamp(t*fps,0,n-1));k=(id(g),name,crop);b=cv2.imread(str(_v[name][i]))
    if crop: h,w=b.shape[:2];x0,y0,q=crop;b=cv2.resize(b[int(y0*h):int((y0+q)*h),int(x0*w):int((x0+q)*w)],(1280,720),interpolation=cv2.INTER_CUBIC)
    a=INV[b[...,::-1]]
    if k not in _v: q=g.x.texture((a.shape[1],a.shape[0]),4,dtype='f2');q.repeat_x=q.repeat_y=False;_v[k]=[q,-1]
    q=_v[k]
    if q[1]!=i: q[0].write(np.ascontiguousarray(np.dstack([a,np.ones(a.shape[:2]+(1,),np.float32)]).astype(np.float16)).tobytes());q[0].build_mipmaps();q[0].filter=(R3.mg.LINEAR_MIPMAP_LINEAR,R3.mg.LINEAR);q[0].anisotropy=8.;q[1]=i
    return q[0]
def flat1(g,c=(8,8,10)):
    k=(id(g),'c',c)
    if k not in _v: _v[k]=g.tex(np.dstack([np.full((8,8),v,np.uint8) for v in c]+[np.full((8,8),255,np.uint8)]))
    return _v[k]
def panel(g,tx,c,w,yaw,z=1.,mul=1.,rim=.05):
    """a picture w blocks wide, 16:9, that unfolds from its middle (z: 0 → 1); c = its middle"""
    if z<=0: return []
    ux=np.array([math.cos(yaw),math.sin(yaw),0]);n=np.array([math.sin(yaw),-math.cos(yaw),0]);h=w*9/16;zz=max(z,.004);c=np.array(c,float)
    return [dict(kind=0,o=c-n*max(.03,.012*w),x=ux*(w/2+rim),y=np.array([0,0,h/2*zz+rim]),tex=flat1(g,(225,225,225)),gain=0.,back=.55,a=1.),dict(kind=4,o=c,x=ux*w/2,y=np.array([0,0,h/2*zz]),tex=tx,uv=(0,0,1,1),mul=(mul,)*3)]
def held(png,at,yaw,J,side='ra',k=.62,spin=0.,off=(0,-.18,.02),flat=False):
    """thing in the fist; its diagonal points forward, away from the player"""
    A=AC.rot(*J.get(side,(0,0,0)));Y=AC.rot(0,0,yaw);p=hand(at,yaw,J,side)
    F=np.stack([np.array([0,-1.,0]),np.array([1.,0,0]),np.array([0,0,1.])],1)@AC.rot(0,spin,0)
    if flat: F=AC.rot(0,math.pi/2,0)@F
    return turn(item(png),Y@A@AC.rot(math.pi/2,0,0)@F,p+Y@A@np.array(off,float)*1.,k)
IDLE=lambda t,s=0.:{'ra':(-.12+.03*math.sin(t*1.7+s),0,-.05),'la':(-.03*math.sin(t*1.7+s),0,.05),'head':(.02*math.sin(t*.9+s),0,.10*math.sin(t*.7+s*2))}
AIM=lambda q,t=0.:{'ra':(lerp(-.3,-1.52,q),0,lerp(-.05,.28,q)),'la':(lerp(0,-1.42,q),0,lerp(.05,-.62,q)),'head':(0,0,0)}
def walk(t,v=1.,a=.75): s=math.sin(t*7.2*v)*a;return {'ra':(-s,0,-.04),'la':(s,0,.04),'rl':(s,0,0),'ll':(-s,0,0),'head':(0,0,0)}
_s={}
def signtex(lines):
    k=tuple(lines);f=M_/'out/sign';f.mkdir(parents=True,exist_ok=True);import hashlib;p=f/(hashlib.md5('|'.join(k).encode()).hexdigest()[:10]+'.png')
    if not p.exists():
        a=cv2.imread(str(MC/'block/oak_planks.png'));a=cv2.resize(a,(16,16),interpolation=cv2.INTER_NEAREST)[:8];a=np.hstack([a,a])[:, :24][:8];a=cv2.resize(a,(24*40,12*40),interpolation=cv2.INTER_NEAREST) if 0 else cv2.resize(np.vstack([a,a[:4]]),(960,480),interpolation=cv2.INTER_NEAREST)
        at=np.array(Image.open(MC/'font/ascii.png').convert('RGBA'))[...,3];im=a.copy();s=8
        for i,l in enumerate(lines):
            G=[]
            for c in l:
                if c==' ': G.append(np.zeros((8,4),np.uint8));continue
                o=ord(c);q=at[(o//16)*8:(o//16)*8+8,(o%16)*8:(o%16)*8+8];w=np.where(q.max(0)>0)[0];w=(w[-1]+1) if len(w) else 3;G.append(np.hstack([q[:,:w],np.zeros((8,1),np.uint8)]))
            r=np.hstack(G)>100;r=cv2.resize(r.astype(np.uint8),None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST)>0;y=28+i*108+(4-len(lines))*54;x=(960-r.shape[1])//2;assert x>=0,l;im[y:y+r.shape[0],x:x+r.shape[1]][r]=(8,10,14)
        cv2.imwrite(str(p),np.dstack([im,np.full(im.shape[:2],255,np.uint8)]))
    return p
def sign(g,lines,at,yaw,k=1.,rise=1.):
    """a standing sign, as in the game: board 1 × ½, a post, text on the front"""
    W_='oak_planks';p=MC/f'block/{W_}.png';b=AC.boxv((0,0),(24,12,2),(0,0,15.5),0,(64,32));q=AC.boxv((0,14),(2,14,2),(0,0,2.5),0,(64,32));t=signtex(lines);P=[(MC/'entity/oak.png',np.vstack([b,q]))]
    f=[];n=(0,-1,0)
    for i in(0,1,2,0,2,3): X=[(-12,9.5),(12,9.5),(12,21.5),(-12,21.5)][i];u=[(0,0),(1,0),(1,1),(0,1)][i];f.append((X[0],-1.06,X[1],*n,*u,1,0))
    P.append((t,np.float32(f)));o=[]
    for a,v in P: v=v.copy();v[:,8]=1.;v[:,:3]/=24/1.0;o.append((a,v))
    return turn(o,AC.rot(0,0,yaw),np.array(at,float)+np.array([0,0,-.95*(1-rise)]),k)
def cast(name,at,yaw,J,thing=None): return player(name,at,yaw,J)+(thing or [])
def crossbow(at,yaw,J,q=0.,loaded=False,pull=None):
    """q: 0 at the side, 1 aimed: lies flat between the two hands and points where the player looks"""
    P=item(IT/f"crossbow_{'arrow' if loaded else f'pulling_{pull}' if pull is not None else 'standby'}.png");Y=AC.rot(0,0,yaw);F=np.stack([np.array([0,-1.,0]),np.array([1.,0,0]),np.array([0,0,1.])],1)@AC.rot(0,math.radians(135),0)
    a=hand(at,yaw,J)+Y@AC.rot(*J['ra'])@np.array([0,-.17,-.10]);b=np.array(at,float)+Y@np.array([-.06,-.80,1.34]);A=AC.rot(*J['ra']);x=J['ra'][0]
    R=AC.rot((x+.12)*(1-q)*.6,0,0)@AC.rot(0,q*math.pi/2,0)@F;return turn(P,Y@R,lerp(a,b,smooth(q)),.95)
