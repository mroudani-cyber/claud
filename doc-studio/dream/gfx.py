"""2.5D compositor on Skia: planes in 3D space, focus pulls, film finish. One process renders ~10-25 full-HD frames a second per core."""
import skia, numpy as np, cv2, math, functools
from pathlib import Path
W,H,FPS=1920,1080,30
A=Path(__file__).parent/'assets'; cv2.setNumThreads(1)
clamp=lambda x,a=0.,b=1.: a if x<a else b if x>b else x
lerp=lambda a,b,t: a+(b-a)*t
def ease(t): t=clamp(t); return t*t*t*(t*(t*6-15)+10)
def out(t,k=4): return 1-(1-clamp(t))**k
def back(t,s=1.4): t=clamp(t)-1; return t*t*((s+1)*t+s)+1
def seg(t,a,b): return clamp((t-a)/(b-a)) if b!=a else float(t>=a)
RED,GRN,AMB,INK,MUT,PAP=0xFFFF4438,0xFF9BE80C,0xFFFFB02E,0xFFF6F3EC,0xFF99A0A8,0xFFF1ECDF
def rgba(c,a=1.): return (c&0xFFFFFF)|(int(clamp(a)*(c>>24))<<24)
def paint(c=INK,a=1.,**k):
    p=skia.Paint(AntiAlias=True,Color=rgba(c,a))
    if 'w' in k: p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(k['w']);p.setStrokeCap(skia.Paint.kRound_Cap);p.setStrokeJoin(skia.Paint.kRound_Join)
    if k.get('blur'): p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,k['blur']))
    if 'mode' in k: p.setBlendMode(k['mode'])
    return p
# ── type
_F={'big':'anton.ttf','cond':'bebas-neue.ttf','serif':'newsreader.ttf','ital':'newsreader-i.ttf'}
_SYS={'sans':'/usr/share/fonts/opentype/inter/Inter-SemiBold.otf','reg':'/usr/share/fonts/opentype/inter/Inter-Medium.otf','heavy':'/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf','mono':'/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf'}
@functools.lru_cache(None)
def face(n):
    if n not in _F and not Path(_SYS[n]).exists(): return skia.Typeface.MakeFromFile(str(A/'fonts'/Path(_SYS[n]).name))
    return skia.Typeface.MakeFromFile(str(A/_F[n] if n in _F else _SYS[n]))
@functools.lru_cache(512)
def font(n,s): f=skia.Font(face(n),s);f.setSubpixel(True);f.setEdging(skia.Font.Edging.kAntiAlias);return f
def tw(s,n,z,tr=0): return font(n,z).measureText(s)+tr*max(0,len(s)-1)
def text(c,s,x,y,n='sans',z=40,col=INK,a=1.,al=0,tr=0,sh=0,p=None):
    """al: 0 left, .5 centre, 1 right"""
    if a<=0 or not s: return
    f=font(n,z);x-=tw(s,n,z,tr)*al
    def go(q,dx=0,dy=0):
        if tr:
            X=x
            for ch in s: c.drawString(ch,X+dx,y+dy,f,q);X+=f.measureText(ch)+tr
        else: c.drawString(s,x+dx,y+dy,f,q)
    if sh: go(paint(0xFF000000,a*.75,blur=sh),0,sh*.35)
    go(p or paint(col,a))
def wrap(s,n,z,w):
    L=[];l=''
    for q in s.split(' '):
        if l and tw(l+' '+q,n,z)>w: L.append(l);l=q
        else: l=(l+' '+q).strip()
    return L+[l]
def fit(s,n,z,w):
    m=tw(s,n,z);return z if m<=w else z*w/m
# ── images
@functools.lru_cache(400)
def arr(path):
    im=cv2.imread(str(A/path),cv2.IMREAD_UNCHANGED)
    if im is None: raise FileNotFoundError(path)
    if im.dtype!=np.uint8: im=(im/257).astype(np.uint8)
    if im.ndim==2: im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGRA)
    if im.shape[2]==3: im=cv2.cvtColor(im,cv2.COLOR_BGR2BGRA)
    return im
def toimg(a,mip=True):
    a=np.ascontiguousarray(a);
    if (a[...,3]<255).any():
        a=a.copy();a[...,:3]=(a[...,:3].astype(np.uint16)*a[...,3:]//255).astype(np.uint8)
    im=skia.Image.fromarray(a,colorType=skia.kBGRA_8888_ColorType,copy=True)
    return im.withDefaultMipmaps() if mip else im
@functools.lru_cache(300)
def img(path): return toimg(arr(path))
BL=[0,3,7,15,30]
@functools.lru_cache(400)
def blurred(path,i):
    a=arr(path);r=BL[i]*a.shape[1]/1280;k=max(1,int(r/3));s=cv2.resize(a,(max(8,a.shape[1]//k),max(8,a.shape[0]//k)),interpolation=cv2.INTER_AREA)
    return toimg(cv2.GaussianBlur(s,(0,0),max(.6,r/k)))
SMP=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
CUB=skia.SamplingOptions(skia.CubicResampler.Mitchell()) if hasattr(skia,'CubicResampler') else SMP
NEAR=skia.SamplingOptions(skia.FilterMode.kNearest)
SM1=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kNearest)
CUR=[None]   # the frame's raw memory: full-screen pictures are written straight into it, about 15x faster than through Skia
def _m(c,r,w,h):
    """affine source→screen matrix if this picture covers the whole, unclipped, unrotated frame, else None"""
    if CUR[0] is None: return None
    m=c.getTotalMatrix();q=c.getDeviceClipBounds()
    if m.getSkewX() or m.getSkewY() or m.getPerspX() or m.getPerspY() or q.width()<W or q.height()<H: return None
    s,tx,ty=m.getScaleX(),m.getTranslateX(),m.getTranslateY();x,y=r[0]*s+tx,r[1]*m.getScaleY()+ty;ww,hh=r[2]*s,r[3]*m.getScaleY()
    if x>0 or y>0 or x+ww<W or y+hh<H: return None
    kx,ky=ww/w,hh/h;return np.float32([[kx,0,x+kx*.5-.5],[0,ky,y+ky*.5-.5]])
def _warp(a,M): return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
@functools.lru_cache(400)
def barr(path,i):
    a=arr(path)
    if not i: return a
    r=BL[i]*a.shape[1]/1280;k=max(1,int(r/3));s=cv2.resize(a,(max(8,a.shape[1]//k),max(8,a.shape[0]//k)),interpolation=cv2.INTER_AREA);return cv2.GaussianBlur(s,(0,0),max(.6,r/k))
def _full(c,path,r,a,blur,gain):
    ims=[]
    i=0
    if blur<.25: ims=[(barr(path,0),1.)]
    else:
        while i<len(BL)-2 and blur>BL[i+1]: i+=1
        f=clamp((blur-BL[i])/(BL[i+1]-BL[i]));ims=[(barr(path,i),1-f),(barr(path,i+1),f)]
    L=[]
    for im,w in ims:
        if w<=.004: continue
        M=_m(c,r,im.shape[1],im.shape[0])
        if M is None: return False
        L.append((_warp(im,M),w))
    o=L[0][0] if len(L)==1 else cv2.addWeighted(L[0][0],L[0][1],L[1][0],L[1][1],0)
    if gain!=1: o=cv2.convertScaleAbs(o,alpha=gain);o[...,3]=255
    c.flush() if hasattr(c,'flush') else None
    CUR[0][:]=o if a>=.996 else cv2.addWeighted(o,a,CUR[0],1-a,0);return True
def draw(c,path,r,src=None,a=1.,blur=0.,near=False,cf=None,gain=1.):
    """blur is in px on a 1280-wide version of the picture; crossfades between pre-blurred copies, so focus pulls are cheap"""
    if not src and not cf and not near and path.startswith('th/') and _full(c,path,r,a,blur,gain): return
    if gain!=1: cf=skia.ColorFilters.Matrix([gain,0,0,0,0,0,gain,0,0,0,0,0,gain,0,0,0,0,0,1,0])
    R=skia.Rect.MakeXYWH(*r);S_=SM1 if path.startswith('th/') else SMP
    def one(im,al):
        if al<=0: return
        p=skia.Paint(AntiAlias=True,Alphaf=al);
        if cf: p.setColorFilter(cf)
        s=skia.Rect.MakeWH(im.width(),im.height())
        if src: k=im.width()/img(path).width();s=skia.Rect.MakeXYWH(*[v*k for v in src])
        c.drawImageRect(im,s,R,NEAR if near else S_,p,skia.Canvas.kStrict_SrcRectConstraint)
    if blur<.25: one(img(path),a);return
    i=0
    while i<len(BL)-2 and blur>BL[i+1]: i+=1
    f=clamp((blur-BL[i])/(BL[i+1]-BL[i]))
    one(blurred(path,i) if i else img(path),a); one(blurred(path,i+1),a*f)
# ── camera: planes in space
def rot(ax,ay,az):
    a,b,g=[math.radians(v) for v in(ax,ay,az)];ca,sa,cb,sb,cg,sg=math.cos(a),math.sin(a),math.cos(b),math.sin(b),math.cos(g),math.sin(g)
    return np.array([[cg,-sg,0],[sg,cg,0],[0,0,1]])@np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]])@np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]])
class Cam:
    """x,y: what we look at; z: dolly (positive = closer); f=1500 means a plane at z=0 is shown 1:1"""
    def __init__(s,x=0,y=0,z=0,rx=0,ry=0,rz=0,f=1500): s.p=np.array([x,y,z-f]);s.R=rot(rx,ry,rz).T;s.f=f
    def H(s,pos=(0,0,0),r=(0,0,0),k=1):
        O=s.R@rot(*r);t=s.R@(np.array(pos,float)-s.p);m=np.column_stack([O[:,0]*k,O[:,1]*k,t]);m[0]*=s.f;m[1]*=s.f
        return np.array([[1,0,W/2],[0,1,H/2],[0,0,1.]])@m
    def pt(s,q): v=s.R@(np.array(q,float)-s.p);return W/2+s.f*v[0]/v[2],H/2+s.f*v[1]/v[2],v[2]
def orbit(tx,ty,tz,dist,pitch,roll=0):
    """camera looking down at a point"""
    c=Cam(0,0,0,-pitch,0,roll);a=math.radians(pitch);c.p=np.array([tx,ty-math.sin(a)*dist,tz-math.cos(a)*dist],float);return c
class plane:
    def __init__(s,c,cam,pos=(0,0,0),r=(0,0,0),k=1): s.c=c;m=cam.H(pos,r,k);m=m/m[2,2];s.m=skia.Matrix.MakeAll(*m.flatten())
    def __enter__(s): s.c.save();s.c.concat(s.m);return s.c
    def __exit__(s,*a): s.c.restore()
def handheld(t,k=1): return (math.sin(t*.9)+.5*math.sin(t*2.17+1))*3*k,(math.sin(t*.73+2)+.5*math.sin(t*1.9))*2.4*k
# ── boxes (Minecraft models), painter-sorted
@functools.lru_cache(600)
def tex(path,x=0,y=0,w=0,h=0,tint=None,shade=1.):
    a=arr(path);
    if w: a=a[int(y):int(y+h),int(x):int(x+w)]
    else: a=a[:min(a.shape[0],a.shape[1])]
    a=a.astype(np.float32).copy()
    if tint: a[...,0]*=tint[2];a[...,1]*=tint[1];a[...,2]*=tint[0]
    a[...,:3]*=shade;return toimg(np.clip(a,0,255).astype(np.uint8),False)
F6=[('n',(0,0,0)),('s',(0,180,0)),('e',(0,90,0)),('w',(0,-90,0)),('u',(-90,0,0)),('d',(90,0,0))]
SH={'n':1.,'s':.75,'e':.62,'w':.82,'u':1.18,'d':.45}
def box_faces(pos,size,faces,r=(0,0,0),origin=(0,0,0)):
    """faces: {n,s,e,w,u,d: args for tex()}; size (x,y,z), pos = centre, y down"""
    sx,sy,sz=size;B=rot(*r);o=[]
    N={'n':((0,0,-1),sx,sy),'s':((0,0,1),sx,sy),'e':((1,0,0),sz,sy),'w':((-1,0,0),sz,sy),'u':((0,-1,0),sx,sz),'d':((0,1,0),sx,sz)}
    U={'n':((1,0,0),(0,1,0)),'s':((-1,0,0),(0,1,0)),'e':((0,0,1),(0,1,0)),'w':((0,0,-1),(0,1,0)),'u':((1,0,0),(0,0,-1)),'d':((1,0,0),(0,0,1))}
    U['u']=((1,0,0),(0,0,-1))
    for k,(n,w,h) in N.items():
        if k not in faces: continue
        n=np.array(n,float);ctr=n*np.array([sx,sy,sz])/2+np.array(origin)
        u,v=[np.array(q,float) for q in U[k]]
        o.append((B@ctr+np.array(pos,float),B@u,B@v,B@n,w,h,faces[k],k))
    return o
def draw_faces(c,cam,F,dim=1.,light=None):
    L=[]
    for ctr,u,v,n,w,h,tx,k in F:
        d=ctr-cam.p
        if n@d>=0: continue
        L.append((np.linalg.norm(d),ctr,u,v,w,h,tx,k))
    L.sort(key=lambda q:-q[0])
    for _,ctr,u,v,w,h,tx,k in L:
        im=tex(*tx[:5],tint=tx[5] if len(tx)>5 else None,shade=round(SH[k]*dim,2)) if len(tx)>1 else tex(tx[0],shade=round(SH[k]*dim,2))
        q=ctr-u*w/2-v*h/2-cam.p;m=np.column_stack([cam.R@(u*w/im.width()),cam.R@(v*h/im.height()),cam.R@q])
        zs=[(cam.R@(ctr+u*a*w/2+v*b*h/2-cam.p))[2] for a in(-1,1) for b in(-1,1)]
        if min(zs)<20: continue
        m[0]*=cam.f;m[1]*=cam.f;m=np.array([[1,0,W/2],[0,1,H/2],[0,0,1.]])@m
        c.save();c.concat(skia.Matrix.MakeAll(*(m/m[2,2]).flatten()));c.drawImageRect(im,skia.Rect.MakeWH(im.width()+.04,im.height()+.04),NEAR,skia.Paint(AntiAlias=False));c.restore()
def cube(pos,s,t,top=None,**k): f={q:(t,) for q in'nsewd'};f['u']=(top or t,);f['d']=(top or t,);return box_faces(pos,(s,s,s),f,**k)
def skin(path,u,v,w,h,d): return {'u':(path,u+d,v,w,d),'d':(path,u+d+w,v,w,d),'w':(path,u,v+d,d,h),'n':(path,u+d,v+d,w,h),'e':(path,u+d+w,v+d,d,h),'s':(path,u+2*d+w,v+d,w,h)}
def steve(pos,k,t=0,r=(0,0,0),arms=0,legs=0,path='mc/entity/steve.png'):
    B=rot(*r);P=lambda o:np.array(pos,float)+B@(np.array(o,float)*k);R=r;F=[]
    F+=box_faces(P((0,-28+0,0)),(8*k,8*k,8*k),skin(path,0,0,8,8,8),R)
    F+=box_faces(P((0,-18,0)),(8*k,12*k,4*k),skin(path,16,16,8,12,4),R)
    for sx,a in((-6,arms),(6,-arms if abs(arms)<90 else arms)): F+=box_faces(P((sx,-24,0)),(4*k,12*k,4*k),skin(path,40,16,4,12,4),(R[0]+a,R[1],R[2]),(0,6*k,0))
    for sx,a in((-2,legs),(2,-legs)): F+=box_faces(P((sx,-12,0)),(4*k,12*k,4*k),skin(path,0,16,4,12,4),(R[0]+a,R[1],R[2]),(0,6*k,0))
    return F
def item(c,name,x,y,z,spin=0,a=1.,glow=None,depth=.07):
    """a Minecraft item sprite with the real extruded edge"""
    if glow: c.drawCircle(x,y,z*.95,skia.Paint(Shader=skia.GradientShader.MakeRadial((x,y),z*.95,[rgba(glow,.5*a),rgba(glow,.16*a),rgba(glow,0)],[0,.5,1])))
    cs,sn=math.cos(spin),math.sin(spin);n=int(max(2,min(14,z*depth/2)));p='mc/item/'+name+'.png'
    for i in range(n+1):
        q=i/n;im=tex(p,shade=1. if i==n else .55);dx=(q-.5)*z*depth*sn*1.6
        w=z*max(.06,abs(cs));c.drawImageRect(im,skia.Rect.MakeXYWH(x-w/2+dx,y-z/2,w,z),NEAR,skia.Paint(Alphaf=a))
# ── backdrop, dust, finish
def _noise(w,h,s,seed): r=np.random.default_rng(seed);n=cv2.resize(r.random((h//s+2,w//s+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);return n
_BG={}
LK={'case':((70,17,14),(12,9,13)),'def':((30,48,10),(9,13,11)),'neutral':((40,38,48),(10,10,14)),'warm':((62,40,16),(13,11,11)),'cold':((14,34,56),(8,11,16)),'sad':((26,34,46),(9,11,14))}
@functools.lru_cache(None)
def backdrop(look):
    a,b=[np.array(v,np.float32)[::-1] for v in LK[look]];y,x=np.mgrid[0:300,0:520].astype(np.float32)
    d=np.clip(1-np.hypot((x-200)/330,(y-110)/210),0,1)**1.3;n=sum(_noise(520,300,s,s)*s for s in(90,45,22))/157
    v=(b+(a*1.35-b)*(d*(.45+.9*n))[...,None]);v=np.dstack([np.clip(v+np.random.default_rng(1).normal(0,.7,v.shape),0,255),np.full((300,520),255)]).astype(np.uint8);_BG[look]=cv2.resize(v,(W+180,H+120),interpolation=cv2.INTER_CUBIC);return toimg(v)
def bg(c,look,t,a=1.):
    dx,dy=math.sin(t*.11)*50,math.cos(t*.09)*30;A_=_bga(look);M=_m(c,(-90+dx,-60+dy,W+180,H+120),A_.shape[1],A_.shape[0]) if a>=1 else None
    if M is not None: CUR[0][:]=_warp(A_,M);return
    c.drawImageRect(backdrop(look),skia.Rect.MakeXYWH(-90+dx,-60+dy,W+180,H+120),skia.SamplingOptions(skia.FilterMode.kLinear),skia.Paint(Alphaf=a))
@functools.lru_cache(None)
def _bga(look): backdrop(look);return _BG[look]
@functools.lru_cache(None)
def _mote():
    y,x=np.mgrid[-32:32,-32:32]/32.;r=np.hypot(x,y);v=np.clip((1-r)*5,0,1)*(.55+.45*r);o=np.full((64,64,4),255,np.uint8);o[...,3]=(v*255*(r<1)).astype(np.uint8);return toimg(o)
_D=np.random.default_rng(7).random((46,6))
def dust(c,t,col=0xFFFFE2B8,a=1.,cx=0,cy=0):
    for q in _D:
        z=.35+q[2]*1.9;x=((q[0]*1.3+t*.006*(q[3]-.5)*z-cx*.00035*z)%1.3-.15)*W;y=((q[1]*1.3-t*.010*z*(.3+q[4])-cy*.00035*z)%1.3-.15)*H
        r=2.2+abs(z-1.1)**2*17;al=.42/(1+r*.16)*(.6+.4*math.sin(t*(.4+q[5])+q[0]*9))*a
        p=skia.Paint(Alphaf=al,BlendMode=skia.BlendMode.kPlus);p.setColorFilter(skia.ColorFilters.Blend(col,skia.BlendMode.kSrcIn));c.drawImageRect(_mote(),skia.Rect.MakeXYWH(x-r,y-r,2*r,2*r),SMP,p)
@functools.lru_cache(None)
def _finish():
    y,x=np.mgrid[0:H//4,0:W//4].astype(np.float32);d=np.hypot((x/(W/4)-.5)*1.02,(y/(H/4)-.5)*.86);v=1-.46*np.clip((d-.28)/.42,0,1)**1.7
    G=[]
    for s in range(6):
        r=np.random.default_rng(90+s);g=r.normal(0,1,(H//2,W//2)).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),.8)*1.7;g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR);G.append(np.clip(g*3.3,-10,10).astype(np.int16))
    return cv2.resize(v,(W,H),interpolation=cv2.INTER_LINEAR),G
_L=np.arange(256,dtype=np.float32)/255
_CURVE=np.clip(255*(_L+.085*np.sin((_L-.5)*2*np.pi)*-1*-1*(_L>0)*.0+ (3*_L**2-2*_L**3-_L)*.28),0,255).astype(np.uint8)
def finish(f,n,glow=.30,fringe=0):
    """f: BGRA uint8 → BGR: bloom, vignette, contrast, slight fringe, grain"""
    b=f[...,:3];s=cv2.resize(b,(W//8,H//8),interpolation=cv2.INTER_AREA);hi=cv2.subtract(s,(70,70,70,0));hi=cv2.GaussianBlur(hi,(0,0),5)
    big=cv2.resize(hi,(W,H),interpolation=cv2.INTER_LINEAR);b=cv2.addWeighted(b,1,big,glow,0)
    if fringe: b=b.copy();b[:,2:,2]=b[:,:-2,2] if fringe>1 else cv2.addWeighted(b[:,2:,2],.5,b[:,1:-1,2],.5,0);
    v,G=_finish();b=cv2.LUT(b,_CURVE);b=cv2.multiply(b,_v3(),scale=1/255.)
    g=G[(n*7+n//6)%6];g=np.roll(g,((n*37)%64,(n*53)%64),(0,1)) if 0 else g
    return cv2.add(b,_g3((n*5)%6),dtype=cv2.CV_8U)
@functools.lru_cache(None)
def _v3(): v=(_finish()[0]*255).astype(np.uint8);return cv2.merge([v,v,v])
@functools.lru_cache(None)
def _g3(i): g=_finish()[1][i];return cv2.merge([g,g,g])
# ── transitions on finished BGRA pictures
def mix(a,b,p,kind,seed=0):
    if kind=='whip':
        e=ease(p);s=1 if seed%2 else -1;o=int(e*W);v=math.sin(math.pi*p);st=np.concatenate([a,b],1) if s>0 else np.concatenate([b,a],1)
        x=o if s>0 else W-o;k=int(v*190)|1;f=st[:,x:x+W]
        return cv2.blur(f,(k,1)) if k>2 else np.ascontiguousarray(f)
    if kind=='drop':
        e=ease(p);o=int(e*H);v=math.sin(math.pi*p);k=int(v*130)|1;f=np.concatenate([a[o:],b[:o]],0);return cv2.blur(f,(1,k)) if k>2 else f
    if kind in('push','pull'):
        z0,z1=(1+2.6*p**2.4,.72+.28*out(p,3)) if kind=='push' else (1-.32*p**2,1.9-.9*out(p,3))
        def z(f,s):
            M=np.float32([[s,0,W/2*(1-s)],[0,s,H/2*(1-s)]]);return cv2.warpAffine(f,M,(W,H),borderMode=cv2.BORDER_REFLECT_101)
        m=ease(seg(p,.32,.68));o=np.zeros((H,W,4),np.float32);n=6;am=math.sin(math.pi*p)*.08
        r=None
        for i in range(n):
            k=1+am*(i/(n-1)-.5);f=z(a,z0*k) if m<.5 and m==0 else z(b,z1*k) if m==1 else cv2.addWeighted(z(a,z0*k),1-m,z(b,z1*k),m,0)
            r=f.astype(np.float32) if r is None else cv2.add(r,f.astype(np.float32))
        return (r/n).astype(np.uint8)
    if kind=='ink':
        n=_ink(seed%3);m=np.clip((p*1.25-.02-n*1.05)*9,0,1).astype(np.float32);e=np.clip(1-np.abs(m-.5)*2,0,1)*.55;m3=cv2.merge([m]*4);d=cv2.merge([1-e]*3+[np.ones_like(e)])
        return (cv2.blendLinear(b,a,m,1-m).astype(np.float32)*d).astype(np.uint8)
    if kind=='flash':
        f=a if p<.35 else b;w=1-abs(p-.35)/(.35 if p<.35 else .65);return cv2.convertScaleAbs(f,alpha=1+w*1.4,beta=w*w*150)
    if kind=='glitch':
        f=(a if (p*9+seed)%1.7<1.0-p*.6 else b).copy();r=np.random.default_rng(int(p*12)+seed*31)
        for _ in range(9): y=r.integers(0,H-60);h=r.integers(8,90);f[y:y+h]=np.roll((b if r.random()<.5 else a)[y:y+h],int(r.integers(-160,160)),1)
        f[...,2]=np.roll(f[...,2],9,1);return f
    return cv2.addWeighted(a,1-ease(p),b,ease(p),0)
@functools.lru_cache(None)
def _ink(s): 
    n=sum(_noise(W,H,k,s*9+k)*k for k in(330,170,80,38,16))/634;y,x=np.mgrid[0:H,0:W].astype(np.float32);n=n*.75+.45*np.hypot((x-W/2)/W,(y-H/2)/H);n-=n.min();return (n/n.max()).astype(np.float32)

@functools.lru_cache(None)
def runner_skin():
    """a simple green-hooded, white-masked runner drawn from scratch for the reconstructions"""
    a=np.zeros((64,64,4),np.uint8);G=(30,225,120,255);D=(22,165,85,255);W_=(238,240,240,255);K=(20,20,22,255)
    def f(x,y,w,h,c): a[y:y+h,x:x+w]=c
    f(0,0,32,16,G);f(8,8,8,8,W_);f(8,8,8,2,G)
    for x,y in((10,11),(13,11),(9,13),(10,14),(11,14),(12,14),(13,14),(14,13)): a[y,x]=K
    f(16,16,24,16,G);f(20,20,8,12,W_);f(20,20,1,12,G);f(27,20,1,12,G);f(40,16,16,16,G);f(40,29,16,3,W_);f(0,16,16,16,W_);f(0,29,16,3,K);f(0,20,16,1,D)
    cv2.imwrite(str(A/'runner.png'),a);return 'runner.png'
