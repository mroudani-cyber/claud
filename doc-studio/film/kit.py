"""Surfaces, paper, stickers and type.  Everything on screen is made of something: ink, chalk, spray, light, cut paper, tape."""
import sys,math,functools,cv2,numpy as np,skia
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).parent;DREAM=HERE.parent/'dream';INTRO=HERE.parent/'intro';sys.path.insert(0,str(DREAM))
import gfx as G
from gfx import paint,rgba,toimg,clamp,lerp,NEAR,SMP
W,H=1920,1080;T_=HERE/'assets/t';FD=INTRO/'assets/fonts';cv2.setNumThreads(1)
FONT=dict(poster='anton-400',tall='league-gothic-400',caps='bebas-neue-400',slab='archivo-black-400',serif='playfair-display-900',display='dm-serif-display-400',fine='instrument-serif-400',italic='instrument-serif-400-italic',bookit='playfair-display-700-italic',book='cormorant-garamond-600',news='abril-fatface-400',typed='special-elite-400',pen='permanent-marker-400',ui='space-grotesk-600',uib='space-grotesk-700',code='jetbrains-mono-700',osw='oswald-600')
ss=lambda x:(lambda u:u*u*(3-2*u))(clamp(x))
def move(u,a=2.1,b=3.1): u=clamp(u);return 0. if u<=0 else 1. if u>=1 else u**a/(u**a+(1-u)**b*.62)     # leaves quickly, settles slowly
def out(u,k=3): return 1-(1-clamp(u))**k
@functools.lru_cache(400)
def noise(h,w,seed,b=4,o=5,p=.55):
    r=np.random.default_rng(seed);z=np.zeros((h,w),np.float32);a=1.
    for k in range(o):
        n=b*2**k
        if n>max(h,w)/2: break
        z+=a*cv2.resize(r.random((max(2,int(n*h/w))+2,n+2),np.float32),(w,h),interpolation=cv2.INTER_CUBIC);a*=p
    return (z-z.min())/(z.max()-z.min()+1e-9)
hx=lambda s:np.float32([int(s[i:i+2],16) for i in(4,2,0)])/255        # 'rrggbb' → bgr
# ───────────── surfaces
@functools.lru_cache(40)
def tex(name,tone='ffffff',gain=1.,con=1.,sat=1.,scale=1.):
    a=cv2.imread(str(T_/f'{name}.jpg')).astype(np.float32)/255
    if scale!=1: a=cv2.resize(a,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
    m=a.mean((0,1));g=a.mean(2,keepdims=True);a=g+(a-g)*sat;a=m.mean()+(a-m.mean())*con if con!=1 else a
    return np.clip(a*hx(tone)*gain*255,0,255).astype(np.uint8)
def tiled(t,w,h,seed=0):
    r=np.random.default_rng(seed);oy,ox=int(r.integers(0,t.shape[0])),int(r.integers(0,t.shape[1]));yy=(np.arange(h)+oy)%t.shape[0];xx=(np.arange(w)+ox)%t.shape[1];return t[yy][:,xx]
SURF=dict(cork=('Cork004','e8cfae',.74,1.15,.72,.8),desk=('wood_table_worn','ffe9d2',1.05,1.1,.9,1.),planks=('dark_wooden_planks','f2e4d6',1.05,1.1,.8,1.),leather=('brown_leather','6f9a7c',2.3,1.1,.15,1.),kraft=('Paper005','f3e6d2',.90,1.35,.62,1.),cream=('Paper001','efe4cc',.90,1.5,1.,1.),lime=('Paper001','a4d94a',.84,1.5,1.,1.),graph=('Paper001','e9e4d2',.90,1.4,1.,1.),blue=('Paper001','1f4f86',.86,1.6,1.,1.),sea=('Paper001','2b7f8c',.84,1.6,1.,1.),navy=('rough_linen','4d6fa0',.52,1.3,.35,1.),felt=('Fabric030','5fae78',1.20,1.2,.1,1.),red=('Fabric030','d64a3c',1.25,1.2,.05,1.),chalk=('brushed_concrete','86a394',.52,.8,.1,1.),wall=('concrete_wall_008','d9dbe0',.78,1.1,.35,1.),plaster=('brushed_concrete','cfd3dc',1.0,1.2,.3,1.),map=None)
PAPERS={'kraft','cream','lime','graph','blue','sea','map'}
# ink = what is printed on it; acc = second colour; kinds = how big words are made there; amb/pool = light
TH=dict(
 cork=dict(ink=0xFF1B1714,acc=0xFFD2231A,kinds=['strip','note','cut'],amb=.34,pool=1.0),desk=dict(ink=0xFFF4EBDC,acc=0xFFE8B04A,kinds=['note','tape','strip'],amb=.26,pool=1.05),planks=dict(ink=0xFFF4EBDC,acc=0xFFE8B04A,kinds=['spray','note','tape'],amb=.26,pool=1.1),
 leather=dict(ink=0xFFF0E6CF,acc=0xFFE2C271,kinds=['note','foil'],amb=.28,pool=1.05),kraft=dict(ink=0xFF1E1712,acc=0xFFC3281C,kinds=['ink','spray','strip'],amb=.46,pool=.72),cream=dict(ink=0xFF17151A,acc=0xFFD0281C,kinds=['ink','photo','depth'],amb=.46,pool=.62),
 lime=dict(ink=0xFF10140C,acc=0xFFFFFFFF,kinds=['depth','cut','ink'],amb=.50,pool=.62),graph=dict(ink=0xFF1A2230,acc=0xFFD0281C,kinds=['pen','ink','photo'],amb=.48,pool=.62),blue=dict(ink=0xFFEAF3FF,acc=0xFFFFD34A,kinds=['chalk'],amb=.46,pool=.85),
 sea=dict(ink=0xFFF3F1E4,acc=0xFFFFC34A,kinds=['cut','chalk'],amb=.46,pool=.80),navy=dict(ink=0xFFF1ECE0,acc=0xFFE9C46A,kinds=['light','cut'],amb=.40,pool=1.25),felt=dict(ink=0xFFF5F1E2,acc=0xFFF2D25A,kinds=['cut','note'],amb=.34,pool=1.1),red=dict(ink=0xFFFBEFE0,acc=0xFFFFD34A,kinds=['cut','strip'],amb=.34,pool=1.1),
 chalk=dict(ink=0xFFEFF2EA,acc=0xFFFFD96B,kinds=['chalk'],amb=.44,pool=1.05),wall=dict(ink=0xFF1A1B1F,acc=0xFFC9261B,kinds=['spray','light'],amb=.34,pool=.90),plaster=dict(ink=0xFF17181C,acc=0xFFC9261B,kinds=['light','spray'],amb=.30,pool=.95),map=dict(ink=0xFF14120F,acc=0xFFC3231A,kinds=['ink','cut'],amb=.44,pool=.78))
def mapart(w,h,seed,cell=14):
    hh,ww=h//cell+1,w//cell+1;n=noise(hh,ww,seed,4,5);m=noise(hh,ww,seed+9,7,4);col=np.zeros((hh,ww,3),np.float32);P=lambda c,k:col.__setitem__(k,hx(c))
    P('7d8a4a',np.ones_like(n,bool));P('667540',n>.55);P('8a9458',n<.42);P('c9b27c',n<.345);P('5f8794',n<.315);P('4d7484',n<.25);P('8b867b',n>.72);P('a7a297',n>.80);P('4e6135',(m>.6)&(n>.4)&(n<.68))
    g=np.round(n*22);col=np.clip(col*(1+.13*np.sign(g-np.roll(g,1,0)))[...,None],0,1);col=cv2.resize(col,(ww*cell,hh*cell),interpolation=cv2.INTER_NEAREST)[:h,:w]
    p=tiled(tex('Paper005','fff2dc',1.,1.3,.3),w,h,seed).astype(np.float32)/178.;return np.clip(col*p*255,0,255).astype(np.uint8)
def surface(kind,w,h,seed,pools,bs=1.):
    """bgra board with its light already on it. pools: (x,y,r) in board px"""
    if kind=='map': a=mapart(w,h,seed)
    else: n,t,g,c,s,k=SURF[kind];a=tiled(tex(n,t,g,c,s,k*bs),w,h,seed)
    a=np.ascontiguousarray(a);q=TH[kind];lw,lh=w//16+1,h//16+1
    if kind=='chalk':                                                      # wiped-off chalk
        z=cv2.resize(noise(lh,lw,seed+3,3,6,.62),(w,h),interpolation=cv2.INTER_LINEAR);z=np.clip((z-.45)*46,0,26).astype(np.uint8);a=cv2.add(a,cv2.merge([z,z,z]))
    if kind in('graph','blue','sea','cream','map','kraft'):
        sf=np.dstack([a,np.full((h,w),255,np.uint8)]);c=skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w,h,skia.kBGRA_8888_ColorType,skia.kPremul_AlphaType),sf).getCanvas()
        if kind in('graph','blue'):
            st=44*bs;col=0xFF6FA0B8 if kind=='graph' else 0xFFBFD9F5
            for i in range(int(w/st)+1): c.drawLine(i*st,0,i*st,h,paint(col,.55 if i%5==0 else .22,w=(2 if i%5==0 else 1.2)))
            for i in range(int(h/st)+1): c.drawLine(0,i*st,w,i*st,paint(col,.55 if i%5==0 else .22,w=(2 if i%5==0 else 1.2)))
        if kind=='sea':
            z=noise(lh,lw,seed+5,3,4,.5)
            for lv in np.linspace(.15,.85,15):
                for k in cv2.findContours((z>lv).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)[0]:
                    if len(k)>30: k=cv2.GaussianBlur(k.astype(np.float32),(1,9),0,borderType=cv2.BORDER_REPLICATE)[:,0]*16;p=skia.Path();p.addPoly([(float(x),float(y)) for x,y in k],True);c.drawPath(p,paint(0xFFE8F4EE,.20,w=2.4))
        if kind in('map','kraft','cream'):                                 # it has been folded and carried around
            for x in np.arange(300,w,980*bs): c.drawLine(x,0,x,h,paint(0xFF000000,.20,w=5,blur=2));c.drawLine(x+9,0,x+9,h,paint(0xFFFFFFFF,.16,w=9,blur=5))
            for y in np.arange(420,h,900*bs): c.drawLine(0,y,w,y,paint(0xFF000000,.20,w=5,blur=2));c.drawLine(0,y+9,w,y+9,paint(0xFFFFFFFF,.16,w=9,blur=5))
        del c;a=sf[...,:3].copy()
    y,x=np.mgrid[0:lh,0:lw].astype(np.float32)*16;L=np.zeros((lh,lw),np.float32)
    for px,py,r in pools: L=np.maximum(L,np.exp(-(((x-px)/r)**2+((y-py)/(r*.8))**2)))
    v=.82+.36*noise(lh,lw,seed+1,3,4);bar=((x*.46+y)%(620*bs));win=1-.42*np.clip((np.abs(bar-310*bs)-205*bs)/(40*bs),0,1) if kind in('desk','planks','leather','cork','plaster','wall','map','kraft','cream') else 1.
    L=(q['amb']+q['pool']*L*win)*v;tint=np.float32([.84,.97,1.08]) if kind not in('blue','sea','navy','chalk','wall') else np.float32([1.06,1.,.95]);sh=np.float32([1.12,1.,.88]);M=L[...,None]*(sh+(tint-sh)*np.clip(L*1.1,0,1)[...,None])
    M=cv2.resize(cv2.GaussianBlur(M,(0,0),1.1),(lw*16,lh*16),interpolation=cv2.INTER_LINEAR)[:h,:w];o=np.empty((h,w,4),np.uint8);o[...,3]=255
    for i in range(0,h,512): o[i:i+512,:,:3]=np.clip(a[i:i+512]*M[i:i+512],0,255).astype(np.uint8)
    return o,L
# ───────────── type: letters → masks
@functools.lru_cache(300)
def ft(style,size): return ImageFont.truetype(str(FD/f'{FONT[style]}.ttf'),int(size))
FIX=str.maketrans({'−':'–','→':'>'})
_mcf=[None]
def mcword(txt,size,bold):
    """the game's own font sheet: 8-pixel letters, drawn at a whole number of screen pixels per game pixel"""
    if _mcf[0] is None:
        q=cv2.imread(str(DREAM/'assets/mc/font/ascii.png'),-1);q=(q[...,3] if q.ndim==3 else q)>0;k=q.shape[0]//128;_mcf[0]=q[::k,::k]
    q=_mcf[0];n=max(1,int(round(size/8.6)));txt=txt.replace('–','-').replace('−','-').replace('—','-').replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"').replace('…','...').replace('·','-').replace('é','e').replace('×','x').replace('\u00a0',' ')
    G=[];x=0
    for ch in txt:
        if ch==' ': x+=4;continue
        o=ord(ch) if ord(ch)<128 else 63;g=q[(o//16)*8:(o//16)*8+8,(o%16)*8:(o%16)*8+8];c=np.where(g.any(0))[0];g=g[:,:c.max()+1] if len(c) else g[:,:3]
        g=np.repeat(np.repeat(g,2,0),2,1)
        if bold: g=np.pad(g,((0,0),(0,1)));g=g|np.roll(g,1,1)
        G.append((x*2,g));x+=(g.shape[1]+(3 if bold else 2))//2 if not bold else (g.shape[1]+2)/2
    n=n if n>1 else 1;W=int(np.ceil(x*2))+2;a=np.zeros((16,W),np.float32)
    for X,g in G: X=int(round(X));a[:,X:X+g.shape[1]]=np.maximum(a[:,X:X+g.shape[1]],g[:,:W-X])
    c=np.where(a.any(0))[0];a=a[:,:(c.max()+1 if len(c) else 4)];return cv2.resize(a,(int(round(a.shape[1]*n/2)),8*n),interpolation=cv2.INTER_NEAREST),0,-7*n,(x-1)*n
@functools.lru_cache(600)
def word(txt,style,size,track=0.):
    """(alpha 0..1, x, y, advance): x,y = top-left of the bitmap from the pen position on the baseline"""
    if style in('mc','mcb'): return mcword(txt,size,style=='mcb')
    txt=txt.translate(FIX);f=ft(style,size);x=0;P=[]
    for i,c in enumerate(txt): P.append(x);k=f.getlength(txt[i:i+2])-f.getlength(txt[i+1:i+2]) if i+1<len(txt) else f.getlength(c);x+=k+track*size
    p=int(size*.4)+4;im=Image.new('L',(int(x)+2*p+4,int(size*1.9)+2*p),0);d=ImageDraw.Draw(im);by=p+int(size*1.25)
    for c,q in zip(txt,P): d.text((p+q,by),c,font=f,fill=255,anchor='ls')
    a=np.asarray(im,np.float32)/255;ys,xs=np.where(a>.02)
    if len(ys)==0: return np.zeros((4,4),np.float32),0,0,x
    m=3;y0,y1,x0,x1=max(0,ys.min()-m),ys.max()+m+1,max(0,xs.min()-m),xs.max()+m+1;return a[y0:y1,x0:x1].copy(),x0-p,y0-by,x-track*size
SMALL=set('the of a an it was is to in and that’s they were be for on at he his i but then this can’t how from'.split())
PAIR=[('poster','italic'),('slab','pen'),('serif','bookit'),('tall','italic'),('news','italic'),('display','bookit')]
def lockup(txt,w,main='poster',alt='italic',maxs=460,gap=.10,lines=0,maxh=9999):
    """justified stack: big words fill the measure, the little words sit between them in a second face. → [(txt,style,size,x,y)],w,h  (0,0 = centre)"""
    T=txt.split(' ');n=lines or (1 if len(txt)<=11 or len(T)==1 else 2 if len(txt)<=21 else 3);n=min(n,len(T));best=None
    import itertools
    for cut in itertools.combinations(range(1,len(T)),n-1):
        L=[T[a:b] for a,b in zip((0,)+cut,cut+(len(T),))];c=max(len(' '.join(q)) for q in L)-min(len(' '.join(q)) for q in L)*.6+sum(3 for q in L if all(k.lower().strip('.?“”') in SMALL for k in q))
        if best is None or c<best[0]: best=(c,L)
    R=[]
    for q in best[1]:
        allsm=all(k.lower().strip('.?“”') in SMALL for k in q);st=[]
        for k in q: sm=k.lower().strip('.?“”') in SMALL and len(T)>1 and not allsm;st.append((k.lower() if sm or allsm else k,alt if sm or allsm else main,.70 if sm else 1.))
        adv=sum(word(k,s,int(200*z))[3] for k,s,z in st)+200*.22*(len(st)-1);s0=min(200*(w*(.42 if allsm else 1))/adv,maxs*(.6 if allsm else 1));k=s0/200;x=0;row=[];top=1e9;bot=-1e9
        for t,s,z in st: a,ox,oy,ad=word(t,s,int(s0*z));row.append([t,s,int(s0*z),x]);top=min(top,oy);bot=max(bot,oy+a.shape[0]);x+=ad+s0*.22
        R.append((row,x-s0*.22,top,bot))
    g=gap*max(r[3]-r[2] for r in R);h=sum(r[3]-r[2] for r in R)+g*(len(R)-1);ww=max(r[1] for r in R)
    if h>maxh: return lockup(txt,w*maxh/h*.99,main,alt,maxs,gap,lines,maxh)
    y=-h/2;o=[]
    for row,rw,top,bot in R:
        for t,s,z,x in row: o.append((t,s,z,x-rw/2,y-top))
        y+=bot-top+g
    return o,ww,h
def mcstack(txt,w,maxs=460,maxh=9999):
    import itertools
    T=txt.split(' ');best=None
    for n in range(1,min(3,len(T))+1):
        for cut in itertools.combinations(range(1,len(T)),n-1):
            L=[' '.join(T[a:b]) for a,b in zip((0,)+cut,cut+(len(T),))];px=max(mcword(l,8.6,True)[3] for l in L);k=min(w/px,maxh/(n*10.5),maxs/8.6);v=k*(1-.07*(n-1))-(.02*(max(len(l) for l in L)-min(len(l) for l in L)))
            if best is None or v>best[0]: best=(v,L,int(k))
    _,L,k=best;k=max(2,k);h=(len(L)*10.5-2.5)*k;o=[];ww=0
    for i,l in enumerate(L):
        x=0;rw=mcword(l,k*8.6,True)[3];ww=max(ww,rw)
        for t in l.split(' '): o.append((t,'mcb',k*8.6,x-rw/2,-h/2+i*10.5*k+7*k));x+=mcword(t,k*8.6,True)[3]+5*k
    return o,ww,h,k
def mcink(a,col,k):
    """game text: flat colour, hard shadow one pixel down-right at a quarter of the brightness"""
    h,w=a.shape;o=np.zeros((h+k,w+k,4),np.uint8);q=a>.5;o[k:,k:][q]=(*np.clip(bgr(col)*.25,0,255),255);o[:h,:w][q]=(*bgr(col),255);return o
def bgr(c): return np.float32([c&255,(c>>8)&255,(c>>16)&255])
def solid(a,col,shade=None):
    o=np.empty(a.shape+(4,),np.uint8);o[...,:3]=bgr(col) if shade is None else np.clip(bgr(col)*shade[...,None],0,255);o[...,3]=np.clip(a*255,0,255);return o
def shadow(img,r=14,k=.55):
    a=cv2.copyMakeBorder(img[...,3],3*r,3*r,3*r,3*r,cv2.BORDER_CONSTANT,value=0);a=cv2.GaussianBlur(cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),(0,0),r/2);o=np.zeros(a.shape+(4,),np.uint8);o[...,3]=a*k;return toimg(o,False),3*r
def paper(w,h,col='f4ecd9',seed=0,torn=0,tx='Paper001',con=1.5):
    """a sheet as a bgra picture, edges cut or torn"""
    w,h=int(w),int(h);t=tiled(tex(tx,col,1.0 if tx=='Paper001' else 1.15,con,1. if tx=='Paper001' else .5),w,h,seed);n=noise(h//4+1,w//4+1,seed+2,3,3);t=np.clip(t*(.93+.12*cv2.resize(n,(w,h)))[...,None],0,255).astype(np.uint8);a=np.full((h,w),255,np.uint8)
    if torn:
        y,x=np.mgrid[0:h,0:w].astype(np.float32);d=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y));e=noise(h,w,seed+7,24,5,.7)*torn;a=np.clip((d-e)*1.2,0,1);rim=np.clip(1-np.abs(d-e-7)/7,0,1)*(d-e>0);t=np.clip(t+rim[...,None]*70,0,255).astype(np.uint8);a=(a*255).astype(np.uint8)
    return np.dstack([t,a])
def put(c,img,x,y,sh=16,k=.55,dx=.5,dy=.9,rot=0,mode=None,a=1.):
    """lay a bgra picture centred at x,y with its shadow"""
    h,w=img.shape[:2];c.save();c.translate(x,y);rot and c.rotate(rot)
    if sh: s,p=shadow(img,int(sh),k);c.drawImageRect(s,skia.Rect.MakeXYWH(-w/2-p+sh*dx,-h/2-p+sh*dy,w+2*p,h+2*p),SMP)
    q=skia.Paint(AntiAlias=True,Alphaf=a);mode and q.setBlendMode(mode);c.drawImageRect(toimg(img,False),skia.Rect.MakeXYWH(-w/2,-h/2,w,h),SMP,q);c.restore()
MULT=skia.BlendMode.kMultiply;PLUS=skia.BlendMode.kPlus;SCRN=skia.BlendMode.kScreen
def still(name):
    if name[0]=='w' and name[1:].isdigit(): a=cv2.imread(str(DREAM.parent/f'film3d/assets/web/{name[1:]}.jpg'));h,w=a.shape[:2];t=min(w/16,h/9);return cv2.cvtColor(cv2.resize(a[int(h/2-t*4.5):int(h/2+t*4.5),int(w/2-t*8):int(w/2+t*8)],(1280,720),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2BGRA)
    return cv2.cvtColor(cv2.imread(str(DREAM/'assets/th'/f'{name}.jpg')),cv2.COLOR_BGR2BGRA)
class Ty:
    """big words made of a material.  kind: ink chalk spray light cut strip tape photo pen typed foil"""
    def __init__(s,txt,kind,w,ink,acc,seed=0,pair=None,maxs=460,photo=None,lines=0,maxh=9999,step=.085):
        s.kind,s.seed,s.step=kind,seed,step;main,alt=pair or PAIR[seed%len(PAIR)]
        if kind=='chalk': main,alt=[('poster','italic'),('tall','italic'),('serif','bookit')][seed%3]
        if kind=='spray': main,alt=[('poster','typed'),('caps','typed')][seed%2]
        if kind=='pen': main=alt='pen'
        if kind=='typed': main=alt='typed'
        if kind=='light': main,alt=[('italic','italic'),('display','italic'),('tall','italic')][seed%3]
        if kind in('tape','strip'): main,alt=[('caps','caps'),('slab','slab'),('osw','osw')][seed%3];w=w*.92
        if kind=='light' and main=='italic': txt=txt.capitalize() if txt.isupper() and len(txt)>3 else txt
        P,s.w,s.h=lockup(txt,w,main,alt,maxs,.24 if kind in('strip','tape') else .10,lines,maxh);s.L=[];r=np.random.default_rng(seed+5);s.masks=[]
        ph=cv2.resize(still(photo or 'Wt1J9FGGqOU_1'),(int(s.w)+60,int((s.w+60)*.5625)))[...,:3] if kind=='photo' else None
        for i,(t,st,z,x,y) in enumerate(P):
            a,ox,oy,_=word(t,st,z,.01);sm=st==alt and main!=alt;col=acc if sm else ink;h_,w_=a.shape;X,Y=x+ox,y+oy;rot=0.;sd=None
            s.masks.append((a,X,Y))
            if kind in('ink','typed'): wn=np.clip(1.28-1.05*np.clip(noise(h_,w_,seed+i,9,6,.62)-.46,0,1)*2,.42,1);im=solid(cv2.GaussianBlur(a,(0,0),.9)*wn*.95,col)
            elif kind=='pen': im=solid(a*np.clip(1.12-.5*noise(h_,w_,seed+i,3,3),.6,1),col if i%3 or len(P)==1 else acc)
            elif kind=='chalk': g=np.random.default_rng(seed+i).normal(.5,.42,(h_,w_)).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),1.0);im=solid(cv2.GaussianBlur(a,(0,0),1.)*np.clip((g-.24)*3.2,.18,1)*(.72+.3*noise(h_,w_,seed+i,5,4)),col)
            elif kind=='spray':
                p=int(z*.16);b=cv2.copyMakeBorder(a,p,p,p,p,cv2.BORDER_CONSTANT,value=0);h_,w_=b.shape;hz=cv2.GaussianBlur(b,(0,0),z*.055);sp=(np.random.default_rng(seed+i).random((h_,w_),np.float32)<hz*.30).astype(np.float32);sp=cv2.GaussianBlur(sp,(0,0),.8);im=solid(np.clip(b*(.78+.3*noise(h_,w_,seed+i,7,4))+hz*.16+sp*.75*(1-b),0,1),col);X-=p;Y-=p
            elif kind=='light': im=solid(cv2.GaussianBlur(a,(0,0),2.2),0xFFFFF0CF)
            elif kind=='foil': sh=np.clip(.55+.9*noise(h_,w_,seed+i,3,3)+.35*np.sin(np.arange(w_)/w_*7+i)[None,:],.4,1.7).astype(np.float32);e=cv2.GaussianBlur(a,(0,0),2);sh=sh+np.clip((np.roll(e,3,0)-e)*1.4,-.5,.8);im=solid(a,acc,sh)
            elif kind=='photo': yy=int(np.clip(ph.shape[0]/2+Y,0,max(0,ph.shape[0]-h_)));xx=int(np.clip(s.w/2+30+X,0,max(0,ph.shape[1]-w_)));q=ph[yy:yy+h_,xx:xx+w_];q=cv2.resize(q,(w_,h_));im=np.dstack([cv2.convertScaleAbs(q,alpha=1.05),(a*255).astype(np.uint8)])
            elif kind=='cut':
                rot=float(r.uniform(-3.2,3.2));tone=.92+.12*noise(h_,w_,seed+i,4,4);k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5));im=solid(cv2.dilate(a,k),col,tone);im[...,:3]=np.clip(im[...,:3]*(tiled(tex('Paper001'),w_,h_,i)/236.),0,255)
            else:                                                          # a strip of paper or embossed tape behind each word
                px,py=int(z*.20),int(z*.13);h_,w_=h_+2*py,w_+2*px;b=cv2.copyMakeBorder(a,py,py,px,px,cv2.BORDER_CONSTANT,value=0)
                if kind=='strip': bc,tc=[(0xFF17161A,0xFFF7F2E6),(0xFFF3ECDC,0xFF17161A),(0xFFC9261B,0xFFFFF6E8)][(i+seed)%3 if len(P)>1 else seed%2];im=paper(w_,h_,f'{bc&0xffffff:06x}',seed+i,torn=7);rot=float(r.uniform(-1.8,1.8))
                else:
                    bc,tc=0xFF1C1D22 if seed%2 else 0xFFB3231B,0xFFF6F4EE;im=solid(np.ones((h_,w_),np.float32),bc);im[:4,:,:3]=np.clip(im[:4,:,:3]*1.7+20,0,255);im[-4:,:,:3]=im[-4:,:,:3]*.5;e=cv2.GaussianBlur(b,(0,0),2);im[...,:3]=np.clip(im[...,:3]+((np.roll(e,2,0)-np.roll(e,-2,0))*-70)[...,None],0,255)
                im[...,:3]=np.clip(im[...,:3]*(1-b[...,None])+bgr(tc)*b[...,None]*(.9+.14*noise(h_,w_,i,6,4))[...,None],0,255);X-=px;Y-=py
            if kind in('cut','strip','tape','photo','foil'): sd=shadow(im,max(6,int(z*.045)) if kind!='foil' else 3,.6)
            wipe=(np.arange(w_)/w_)[None,:]*.62+.38*noise(h_,w_,seed+i+40,7,5) if kind in('chalk','pen','typed') else noise(h_,w_,seed+i+40,5,5)
            s.L.append(dict(im=im,sk=toimg(im,False),x=X,y=Y,w=w_,h=h_,rot=rot,sd=sd,wipe=wipe,blur=[toimg(solid(cv2.GaussianBlur(cv2.copyMakeBorder(a,60,60,60,60,cv2.BORDER_CONSTANT,value=0),(0,0),b_),0xFFFFF0CF),False) for b_ in(5,14,30)] if kind=='light' else None))
        s.mode={'ink':MULT,'typed':MULT,'pen':MULT}.get(kind) if (ink&255)<120 else None
        if kind=='light': s.mode=PLUS
    def draw(s,c,t,still_=False):
        for i,l in enumerate(s.L):
            q=1. if still_ else (t-i*s.step)/(.62 if s.kind in('ink','chalk','spray','pen','typed') else .42)
            if q<=0: continue
            q=min(q,1.);p=skia.Paint(AntiAlias=True);s.mode and p.setBlendMode(s.mode);R=skia.Rect.MakeXYWH(l['x'],l['y'],l['w'],l['h'])
            if s.kind in('ink','chalk','spray','pen','typed','foil'):
                if q<1: im=l['im'].copy();im[...,3]=im[...,3]*np.clip((q*1.24-l['wipe'])/.16,0,1);c.drawImageRect(toimg(im,False),R,SMP,p)
                else: c.drawImageRect(l['sk'],R,SMP,p)
            elif s.kind=='light':
                u=out((t-i*.1)/.9);f=[(3,1-clamp(u/.35)),(2,1-abs(u-.35)/.35),(1,1-abs(u-.7)/.3),(0,clamp((u-.7)/.3))];g=.78*(1-.5*(.06<t<.10)-.35*(.17<t<.20))
                for k,a_ in f:
                    if a_>.01:
                        p.setAlphaf(clamp(a_)*g)
                        if k: c.drawImageRect(l['blur'][k-1],R.makeOutset(60,60),SMP,p)
                        else: c.drawImageRect(l['sk'],R,SMP,p)
                p.setAlphaf(.30*g);c.drawImageRect(l['blur'][1],R.makeOutset(60,60),SMP,p)
            else:
                e=out(q,4);z=1+.34*(1-e);cx,cy=l['x']+l['w']/2,l['y']+l['h']/2;c.save();c.translate(cx,cy-(1-e)*46);c.rotate(l['rot']*(2.6-1.6*e));c.scale(z,z);a_=clamp(q*4);im,pd=l['sd'];o=8+70*(1-e);p2=skia.Paint(Alphaf=a_*(.35+.65*e))
                c.drawImageRect(im,skia.Rect.MakeXYWH(-l['w']/2-pd+o*.5,-l['h']/2-pd+o,l['w']+2*pd,l['h']+2*pd),SMP,p2);p.setAlphaf(a_);c.drawImageRect(l['sk'],skia.Rect.MakeXYWH(-l['w']/2,-l['h']/2,l['w'],l['h']),SMP,p);c.restore()
    def deep(s):
        """the roomiest point inside a letter, for flying through it"""
        b=None
        for a,x,y in s.masks:
            d=cv2.distanceTransform(cv2.copyMakeBorder((a>.5).astype(np.uint8),1,1,1,1,cv2.BORDER_CONSTANT,value=0),cv2.DIST_L2,5);_,v,_,(px,py)=cv2.minMaxLoc(d)
            if b is None or v>b[0]: b=(v,x+px-1,y+py-1)
        return b
@functools.lru_cache(500)
def line_img(txt,style,size,col,track=0.,worn=0):
    a,ox,oy,ad=word(txt,style,size,track);a=a*np.clip(1.2-.9*np.clip(noise(*a.shape,len(txt),9,5,.6)-.5,0,1)*2,.5,1) if worn else a;return toimg(solid(a,col),False),ox,oy,ad,a.shape
def plain(col):
    """words have one colour in this film: anything tinted becomes ink or paper white"""
    r,g,b=(col>>16)&255,(col>>8)&255,col&255
    if max(r,g,b)-min(r,g,b)<70: return col
    return (col&0xFF000000)|(0xF6F3EC if .3*r+.59*g+.11*b>118 else 0x1A181B)
def tx(c,txt,x,y,style='typed',size=48,col=0xFF17151A,al=0,a=1.,track=0.,mode=None,worn=0,rot=0,fit=0):
    col=plain(col)
    if fit: size=min(size,int(size*fit/max(1,word(txt,style,int(size),track)[3])))
    im,ox,oy,ad,sh=line_img(txt,style,int(size),col,track,worn);p=skia.Paint(Alphaf=clamp(a));(mode or (col&255)<110 and MULT) and p.setBlendMode(mode or MULT);c.save();c.translate(x,y);rot and c.rotate(rot);c.drawImageRect(im,skia.Rect.MakeXYWH(-ad*al+ox,oy,sh[1],sh[0]),SMP,p);c.restore();return ad
def wrap(txt,style,size,w):
    L=[];l='';wd=(lambda q:mcword(q,size,style=='mcb')[3]) if style in('mc','mcb') else ft(style,size).getlength
    for q in txt.split(' '):
        if l and wd(l+' '+q)>w: L.append(l);l=q
        else: l=(l+' '+q).strip()
    return L+[l]
# ───────────── stickers
def outline(im,k=9,col=(236,242,244)):
    p=k+2;im=cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_CONSTANT,value=(0,0,0,0));a=im[...,3].astype(np.float32)/255;d=cv2.GaussianBlur(cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*k+1,2*k+1))),(0,0),.8);o=np.empty_like(im);o[...,:3]=np.clip(im[...,:3]*a[...,None]+np.float32(col)*(1-a[...,None]),0,255);o[...,3]=d*255;return o
@functools.lru_cache(200)
def icon(name,px,k=8):
    a=cv2.imread(str(DREAM/'assets/mc'/f'{name}.png'),-1);a=cv2.cvtColor(a,cv2.COLOR_BGR2BGRA) if a.ndim==3 and a.shape[2]==3 else cv2.cvtColor(a,cv2.COLOR_GRAY2BGRA) if a.ndim==2 else a;a=a[:a.shape[1]];n=max(1,px//a.shape[1]);return outline(cv2.resize(a,None,fx=n,fy=n,interpolation=cv2.INTER_NEAREST),k)
@functools.lru_cache(200)
def man(name,k,px=520):
    a=cv2.imread(str(INTRO/'assets/spr'/f'{name}_{k%8}.png'),-1);z=px/a.shape[0];a=cv2.resize(a,None,fx=z,fy=z,interpolation=cv2.INTER_AREA);return outline(a,8)
@functools.lru_cache(300)
def sk(key): f,args=key;im={'icon':icon,'man':man}[f](*args);return toimg(im),shadow(im,14,.55),im.shape
def stick(c,key,x,y,size=None,rot=0,lift=10,a=1.):
    im,(sd,pd),sh=sk(key);h,w=sh[:2];z=1 if size is None else size/h;c.save();c.translate(x,y);rot and c.rotate(rot);c.scale(z,z);c.drawImageRect(sd,skia.Rect.MakeXYWH(-w/2-pd+lift*.5,-h/2-pd+lift,w+2*pd,h+2*pd),SMP,skia.Paint(Alphaf=a));c.drawImageRect(im,skia.Rect.MakeXYWH(-w/2,-h/2,w,h),G.SMP,skia.Paint(Alphaf=a));c.restore()
def pen_path(pts,seed=0,k=2.2):
    r=np.random.default_rng(seed);p=skia.Path();pts=[(x+r.normal(0,k),y+r.normal(0,k)) for x,y in pts];p.moveTo(*pts[0])
    for i in range(1,len(pts)-1): p.quadTo(*pts[i],(pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2)
    p.lineTo(*pts[-1]);return p
def trace(c,path,q,col,w,mode=None,a=1.):
    """draw a path the way a hand does: from its start to q"""
    if q<=0: return
    m=skia.PathMeasure(path,False);o=skia.Path();m.getSegment(0,m.getLength()*clamp(q),o,True);p=paint(col,a,w=w);mode and p.setBlendMode(mode);c.drawPath(o,p)
def ring(w,h,seed=0): return pen_path([(math.cos(a)*w/2*(1+.05*math.sin(a*2+seed)+.02*a),math.sin(a)*h/2*(1+.03*a)) for a in np.linspace(-2.4,4.6,26)],seed,1.5)
def pin(c,x,y,col=0xFFC9261B):
    c.drawOval(skia.Rect.MakeXYWH(x+6,y+8,34,24),paint(0xFF000000,.5,blur=6));c.drawCircle(x,y,19,paint(col));c.drawCircle(x,y,19,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((x-7,y-8),24,[0xB0FFFFFF,0x00FFFFFF,0x60000000],[0,.45,1])))
def tapebit(c,x,y,rot=0,w=190,h=58,col=0xFFE9DDB4):
    c.save();c.translate(x,y);c.rotate(rot);p=skia.Path();n=7;P=[(-w/2+(4 if i%2 else -4),-h/2+h*i/n) for i in range(n+1)]+[(w/2+(4 if i%2 else -4),h/2-h*i/n) for i in range(n+1)];p.addPoly(P,True);c.drawPath(p,paint(0xFF000000,.25,blur=5));c.drawPath(p,paint(col,.62));c.drawLine(-w/2,-h*.2,w/2,-h*.2,paint(0xFFFFFFFF,.25,w=5,blur=2));c.restore()
