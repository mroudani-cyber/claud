"""plate: the camera is inside a real picture.  Every pixel has its depth, the subject comes off the background as the lens moves,
the keyword lives between them (behind the subject, in front of the rest), the focus travels, and only a small line says the fact."""
import cv2,math,numpy as np,skia,moderngl as mg,functools
from pathlib import Path
import r3d as R3,kit as K,depth as DP
from kit import clamp,lerp,out,ss
H_=Path(__file__).parent;PL=H_/'assets/plates';FPS=24
def E(u,a=2.2,b=2.7): u=clamp(u);return 0. if u<=0 else 1. if u>=1 else u**a/(u**a+(1-u)**b)
# what the eye should see → what the film curve needs to get there
_x=np.linspace(0,1,4096);_o=np.maximum.accumulate(R3.CUR.ravel()[:4096] if R3.CUR.ndim==1 else R3.CUR[:,0]);LIN=(np.interp((lambda v:v*.72+.28*v*v*(3-2*v))(np.arange(256)/255.)**1.10*.97,_o+np.arange(4096)*1e-9,_x)**2.2*8).astype(np.float32)
def fill(a,m):
    """what is behind the figure: the surroundings, spread inwards from every side (no streaks)"""
    a=a.astype(np.float32);a=a[...,None] if a.ndim==2 else a;w=(m==0).astype(np.float32);P=[(a*w[...,None],w)]
    while min(P[-1][1].shape)>3: x,y=P[-1];h_,w_=y.shape;P.append((cv2.resize(cv2.GaussianBlur(x,(0,0),1.2),((w_+1)//2,(h_+1)//2),interpolation=cv2.INTER_AREA).reshape((h_+1)//2,(w_+1)//2,-1),cv2.resize(cv2.GaussianBlur(y,(0,0),1.2),((w_+1)//2,(h_+1)//2),interpolation=cv2.INTER_AREA)))
    f=P[-1][0]/np.maximum(P[-1][1],1e-3)[...,None]
    for x,y in P[-2::-1]: up=cv2.resize(f,(y.shape[1],y.shape[0]),interpolation=cv2.INTER_CUBIC).reshape(*y.shape,-1);k=np.clip(y,0,1)[...,None];f=x+up*(1-k)
    return np.clip(f,0,255).squeeze().astype(np.uint8)
@functools.lru_cache(8)
def load(n):
    """picture, depth 0..1, the background with the near things painted out, its depth"""
    if (PL/f'{n}.png').exists(): a=cv2.imread(str(PL/f'{n}.png'));d=cv2.imread(str(PL/f'{n}_d.png'),0)
    else: a=K.still(n)[...,:3];d=DP.of(a)
    f=1600/a.shape[1]
    if f>1.6: a=cv2.bilateralFilter(a,5,18,5);a=cv2.resize(a,(1600,900),interpolation=cv2.INTER_CUBIC);a=np.clip(a.astype(np.float32)+(a.astype(np.float32)-cv2.GaussianBlur(a,(0,0),2.4))*.7,0,255).astype(np.uint8)
    else: a=cv2.resize(a,(1600,900),interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_CUBIC)
    d=cv2.resize(d,(800,450),interpolation=cv2.INTER_AREA).astype(np.float32)/255;lo,hi=np.percentile(d,[1,99]);d=np.clip((d-lo)/max(hi-lo,.05),0,1)
    if (PL/f'{n}.png').exists(): d=cv2.morphologyEx(d,cv2.MORPH_CLOSE,np.ones((17,17)))      # leaves have holes; a tree does not
    for _ in range(9): D_,E_=cv2.dilate(d,np.ones((9,9))),cv2.erode(d,np.ones((9,9)));d=np.where(D_-E_>.15,np.where(D_-d<d-E_,D_,E_),d).astype(np.float32)      # a clean step at every real outline,
    d=cv2.medianBlur(d,5)
    for _ in range(3): d=cv2.bilateralFilter(d,13,.07,6)                    # and nothing but gentle slopes everywhere else (small steps smear the picture)
    if not (PL/f'{n}.png').exists(): d=cv2.erode(d,np.ones((3,3)))          # the model draws its outlines a little outside the figure
    s=cv2.resize(a,(400,225),interpolation=cv2.INTER_AREA);e=cv2.resize(d,(400,225),interpolation=cv2.INTER_AREA);loc=cv2.erode(cv2.blur(e,(5,5)),np.ones((41,41)));loc=cv2.GaussianBlur(loc,(0,0),12);m=cv2.dilate((e>loc+.16).astype(np.uint8),np.ones((7,7)))
    bd=(cv2.GaussianBlur(cv2.erode(e,np.ones((45,45))),(0,0),26)*255).astype(np.uint8);A8=cv2.resize(a,(800,450),interpolation=cv2.INTER_AREA);M=cv2.resize(m,(800,450),interpolation=cv2.INTER_NEAREST);lo_=cv2.resize(fill(s,m),(800,450),interpolation=cv2.INTER_CUBIC).astype(np.float32)
    ds,lb=cv2.distanceTransformWithLabels(M,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.where(M==0);ix=np.zeros((lb.max()+1,2),np.int32);ix[lb[yy,xx]]=np.stack([yy,xx],1);Y,X=np.mgrid[0:450,0:800];ny,nx=ix[lb][...,0],ix[lb][...,1];ry,rx=np.clip(2*ny-Y,0,449),np.clip(2*nx-X,0,799)      # the surroundings, mirrored inwards
    ok=cv2.GaussianBlur((M[ry,rx]==0).astype(np.float32),(0,0),3)[...,None]*np.clip(1.25-ds/90,0,1)[...,None];mir=A8[ry,rx].astype(np.float32);mir=cv2.blur(mir,(3,3));b2=lo_*(1-ok)+mir*ok;k=cv2.GaussianBlur(M.astype(np.float32),(0,0),1.2)[...,None];b2=b2*k+A8*(1-k)
    return a,d,b2.astype(np.uint8),cv2.resize(cv2.GaussianBlur(bd,(0,0),2),(800,450))
F1='''#version 330
in vec2 U;out vec4 c;uniform sampler2D C;uniform sampler2D D;uniform sampler2D G;uniform sampler2D GD;uniform sampler2D T1;uniform sampler2D T2;uniform sampler2D M;
uniform vec3 cam;uniform vec2 at;uniform float s0,A,dim,roll;uniform vec3 haze;uniform float hz;uniform vec4 r1,r2;uniform vec4 t1,t2;uniform vec3 gr;
vec2 P(float s,vec2 q){return at+cam.xy*(s-s0)+q*cam.z*(1.-A*s)/(1.-A*s0);}
float Hh(vec2 p){return textureLod(D,vec2(p.x,1.-p.y),0.).r;}
vec4 word(sampler2D T,vec4 r,vec2 p){vec2 u=(p-r.xy)/r.zw+.5;if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)return vec4(0);return texture(T,vec2(u.x,1.-u.y));}
void main(){vec2 q=U-.5;q.y*=.5625;float cr=cos(roll),sr=sin(roll);q=vec2(q.x*cr-q.y*sr,q.x*sr+q.y*cr);q.y/=.5625;
 float s=1.,ds=1./44.,h=0.;vec2 p=P(1.,q);bool hit=false;
 for(int i=0;i<46;i++){p=P(s,q);h=Hh(p);if(h>=s){hit=true;break;}s-=ds;}
 vec3 col;float z;
 if(hit){float a=s,b=s+ds;for(int i=0;i<6;i++){float m=(a+b)*.5;if(Hh(P(m,q))>=m)a=m;else b=m;}p=P(a,q);z=a;vec2 di=normalize((P(0.,q)-P(1.,q))*vec2(1.7778,1.)+1e-6)*vec2(.0016,.0028);if(abs(Hh(p+di)-Hh(p-di))>.075)hit=false;}      // it went in behind an outline: there is nothing there but background
 if(hit){col=texture(C,vec2(p.x,1.-p.y)).rgb;}
 else{z=.2;for(int i=0;i<4;i++){p=P(z,q);z=textureLod(GD,vec2(p.x,1.-p.y),0.).r;}col=texture(G,vec2(p.x,1.-p.y)).rgb;}
 col*=gr*dim*mix(.80,1.06,smoothstep(0.,.8,z));col=mix(col,haze,hz*(1.-z)*(1.-z));float ze=z;
 // the words, each at its own distance
 vec4 w=word(T1,r1,P(t1.x,q));float k=hit?1.-smoothstep(.35,.65,textureLod(M,vec2(p.x,1.-p.y),0.).r):1.;w*=k*t1.y;col=col*(1.-w.a)+w.rgb*t1.z;if(w.a>.35)ze=t1.x;
 w=word(T2,r2,P(t2.x,q))*t2.y;col=col*(1.-w.a)+w.rgb*t2.z;if(w.a>.35)ze=t2.x;
 c=vec4(col,ze);}'''
F2='''#version 330
in vec2 U;out vec4 c;uniform sampler2D C;uniform sampler2D T3;uniform float hf,B,t,dust,ta,lum;uniform vec2 px;uniform vec4 r3;uniform vec2 dr;
float K(float z){return min(abs(z-hf),.75)*B;}
float hs(float n){return fract(sin(n*127.1)*43758.5453);}
void main(){vec4 a=texture(C,U);float k0=K(a.a);vec4 s=vec4(a.rgb,1.);
 for(int i=1;i<40;i++){float r=sqrt(float(i)/40.)*B*.75;float g=float(i)*2.39996;vec2 u=U+vec2(cos(g),sin(g))*r*px;vec4 b=texture(C,u);float k=K(b.a);if(b.a<a.a-.02)k=min(k,k0);
  float w=smoothstep(r-1.,r+1.,k)/(1.+k*k*.10);w*=1.+.5*min(dot(b.rgb,vec3(.33)),4.);s+=vec4(b.rgb*w,w);}
 vec3 col=s.rgb/s.a;
 for(int i=0;i<16;i++){float n=float(i)+3.;float z=hs(n);float sp=mix(.004,.02,z);vec2 o=vec2(fract(hs(n+20.)+t*sp*(hs(n+7.)-.3)+dr.x*(z*2.-.6)),fract(hs(n+40.)+t*sp*.8+dr.y*(z*2.-.6)));vec2 e=(U-o)*vec2(1.7778,1.);float R=mix(.0016,.011,z*z);float m=smoothstep(R,R*.72,length(e));col+=m*dust*mix(.55,.10,z)*vec3(1.,.93,.8);}
 col*=1.-ta*.50*smoothstep(.34,.06,U.y)*smoothstep(1.,.25,U.x);
 vec2 u=(U-r3.xy)/r3.zw;if(u.x>0.&&u.y>0.&&u.x<1.&&u.y<1.){vec4 w=texture(T3,vec2(u.x,1.-u.y))*ta;col=col*(1.-w.a)+w.rgb*lum;}
 c=vec4(col,1);}'''
class Eng:
    def __init__(s,g):
        x=s.x=g.x;s.g=g;s.p1,s.p2=x.program(vertex_shader=R3.VF,fragment_shader=F1),x.program(vertex_shader=R3.VF,fragment_shader=F2);q=s.vb=x.buffer(np.float32([-1,-1,1,-1,-1,1,1,1]).tobytes());s.v1,s.v2=x.vertex_array(s.p1,[(q,'2f','q')]),x.vertex_array(s.p2,[(q,'2f','q')])
        s.a=x.texture((g.w,g.h),4,dtype='f2');s.a.repeat_x=s.a.repeat_y=False;s.fa=x.framebuffer([s.a]);s.b=x.texture((g.w,g.h),4,dtype='f2');s.fb=x.framebuffer([s.b]);s.no=x.texture((1,1),4,b'\0'*4)
    def up(s,a,lin=True):
        """bytes → what the film curve wants, so that a picture comes out the way it went in"""
        if a.ndim==3 and a.shape[2]==3: a=a[...,::-1]
        if lin: a=LIN[a].astype(np.float16);t=s.x.texture((a.shape[1],a.shape[0]),a.shape[2],np.ascontiguousarray(a).tobytes(),dtype='f2',alignment=1)
        else: a=np.ascontiguousarray(a);t=s.x.texture((a.shape[1],a.shape[0]),1 if a.ndim==2 else a.shape[2],a.tobytes(),alignment=1)
        t.repeat_x=t.repeat_y=False;t.build_mipmaps() if lin else None;t.filter=(mg.LINEAR_MIPMAP_LINEAR if lin else mg.LINEAR,mg.LINEAR);return t
@functools.lru_cache(400)
def glyph(ch,style,size):
    a,x,y,_=K.word(ch,style,size);b=np.zeros((*a.shape,4),np.uint8);b[:]=(np.clip(a,0,1)*255).astype(np.uint8)[...,None];return skia.Image.fromarray(np.ascontiguousarray(b),colorType=skia.kBGRA_8888_ColorType),x,y
def pens(txt,style,size,track):
    o=[];x=0
    for i,c in enumerate(txt): o.append(x);a=K.word(txt[:i+1],style,size)[3] if style not in('mc','mcb') else K.word(txt[:i+1]+'.',style,size)[3]-K.word('.',style,size)[3];x=a+track*size*(i+1)
    return o,x
class Word:
    """the keyword, letter by letter"""
    def __init__(s,txt,style,how,size=300,track=.0):
        s.txt,s.style,s.how,s.size,s.track=txt,style,how,size,track;s.X,s.w=pens(txt,style,size,track);a=[K.word(c,style,size) for c in set(txt) if c!=' '];s.up=max(-q[2] for q in a);s.dn=max(q[2]+q[0].shape[0] for q in a);s.pad=int(size*.42);s.W=int(s.w+2*s.pad);s.H=int(s.up+s.dn+2*s.pad);s.buf=np.zeros((s.H,s.W,4),np.uint8);s.sf=skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(s.W,s.H,skia.kBGRA_8888_ColorType,skia.kPremul_AlphaType),s.buf);s.n=len(txt);s.end={'type':.055*s.n+.3,'count':1.1}.get(how,.75+.045*s.n);s.done=False
    def draw(s,t,val=None):
        """t = seconds since the word is said"""
        if s.done: return False
        c=s.sf.getCanvas();c.clear(0);c.save();c.translate(s.pad,s.pad+s.up);X=s.X;T=s.txt
        if s.how=='count' and val is not None and t<1.05:
            T=val(E(clamp((t+.1)/1.1),1.2,3.2));X,w=pens(T,s.style,s.size,s.track);c.translate((s.w-w)/2,0)
        for i,ch in enumerate(T):
            if ch==' ': continue
            im,x,y=glyph(ch,s.style,s.size);m=(s.n-1)/2;j={'rise':i,'fall':s.n-i,'turn':abs(i-m)*1.4,'open':0,'slide':0,'push':0,'type':0,'count':0,'wave':i*1.3}[s.how];u=out(clamp((t+.12-j*.045)/.60),3.2);a=clamp((t+.12-j*.045)/.22);dx=dy=0;k=kx=1.
            if s.how=='rise': dy=(1-u)*s.size*.85
            elif s.how=='fall': dy=-(1-u)*s.size*.7
            elif s.how=='wave': dy=math.sin((1-u)*5)*s.size*.18*(1-u);k=.7+.3*u
            elif s.how=='turn': kx=max(.02,math.sin(u*math.pi/2))
            elif s.how=='open': dx=-(i-m)*s.size*.16*(1-u)
            elif s.how=='push': k=1+.35*(1-u)
            elif s.how=='type': a=1. if t+.1>i*.055 else 0.
            elif s.how=='count': a=clamp((t+.12)/.2)
            if a<=0: continue
            w,h=im.width(),im.height();c.save();c.translate(X[i]+x+w/2+dx,y+h/2+dy);c.scale(kx*k,k);c.drawImage(im,-w/2,-h/2,skia.SamplingOptions(skia.FilterMode.kLinear),skia.Paint(Alphaf=float(a)));c.restore()
        if s.how=='type' and t<s.end+.8 and (t*2.4%1)<.6:
            n=int(clamp((t+.1)/.055/s.n)*s.n);x=X[n] if n<s.n else s.w;c.drawRect(skia.Rect.MakeXYWH(x+s.size*.06,-s.up,s.size*.07,s.up),skia.Paint(Color=0xFFFFFFFF))
        c.restore();s.done=t>s.end+(.9 if s.how=='type' else 0);return True
def item(n,sz=640):
    a=cv2.imread(str(K.DREAM/f'assets/mc/item/{n}.png'),-1)
    if a.ndim<3 or a.shape[2]==3: a=cv2.cvtColor(a,cv2.COLOR_BGR2BGRA)
    a=a[:16,:16];return cv2.resize(a,(sz,sz),interpolation=cv2.INTER_NEAREST)
def spin(a,ang):
    """a flat game item turning round, with its real one-pixel thickness"""
    sz=a.shape[0];W=int(sz*1.3);o=np.zeros((W,W,4),np.float32);c,s=math.cos(ang),math.sin(ang);p=sz/16;n=max(2,int(abs(s)*p/2)+1);L=[(j/(n-1)-.5)*p for j in range(n)]
    if c<0: a=a[:,::-1]
    w=max(2,int(abs(c)*sz));b=cv2.resize(a,(w,sz),interpolation=cv2.INTER_NEAREST).astype(np.float32);y0=(W-sz)//2
    for j,z in enumerate(L[::-1] if c*s<0 else L):
        x=int(W/2-w/2+z*abs(s));m=b[...,3:]/255;top=j==n-1;f=(.80+.20*abs(c)) if top else .46;r=o[y0:y0+sz,x:x+w];r[...,:3]=r[...,:3]*(1-m)+b[...,:3]*f*m;r[...,3:]=r[...,3:]*(1-m)+255*m
    return o.astype(np.uint8)
class PlateScene:
    name='plate';th=()
    def __init__(s,g,q,VC=None,DF=None):
        if not hasattr(g,'plate'): g.plate=Eng(g)
        s.g=g;s.e_=g.plate;s.q=q;o=q['S'][0]['o'];s.a,s.e=q['a'],q['e'];s.d=s.e-s.a;s.seed=q['seed'];P=s.P=q['plate'];s.r=np.random.default_rng(s.seed*7+1);r=s.r
        a,d,bg,bd=load(P['pic']);s.dm=d;s.tx=[s.e_.up(a),s.e_.up((d*255).astype(np.uint8),False),s.e_.up(bg),s.e_.up(bd,False)]
        near=d>np.percentile(d,62);yy,xx=np.mgrid[0:450,0:800];w=(d**2)*np.exp(-(((xx-400)/330)**2+((yy-235)/210)**2));cx,cy=(w*xx).sum()/w.sum()/800,1-(w*yy).sum()/w.sum()/450;s.hs=float((w*d).sum()/w.sum());s.at=np.array(P.get('at') or (lerp(.5,cx,.45),lerp(.5,cy,.35)))
        sg=P.get('dir') or (1 if s.seed%2 else -1);s.sg=sg;mv=P.get('move') or ['push','slide','back','arc'][s.seed%4];s.mv=mv
        s.z0,s.z1={'push':(.92,.72),'slide':(.84,.80),'back':(.70,.88),'arc':(.86,.74)}[mv];s.c0,s.c1={'push':(.016,-.016),'slide':(.075,-.062),'back':(-.03,.022),'arc':(.055,-.045)}[mv];s.y0,s.y1={'push':(.0,.012),'slide':(.012,.0),'back':(-.03,.015),'arc':(-.04,.022)}[mv]
        s.hb=float(np.percentile(d,18));s.hb=min(s.hb,s.hs-.18);sep=clamp(.026+.014*s.d,.040,.085);k=sep*(s.z0+s.z1)/2/(abs(s.c1-s.c0)*(s.hs-s.hb));m_=(s.c0+s.c1)/2;s.c0,s.c1=[clamp((c-m_)*k,-.10,.10) for c in(s.c0,s.c1)];s.sep=sep
        s.ro=P.get('roll',r.uniform(.4,1.3)*sg);s.w=None;s.tm=None;s.t0=P.get('t',0.);s.dim=P.get('dim',.80)
        if P.get('key'):
            v=P.get('v');fm=P.get('fmt','{:,.0f}');s.val=(lambda k:fm.format(v*k)) if v is not None and P.get('how')=='count' else None
            s.w=Word(P['key'],P['style'],P['how'],300,P.get('track',{'ui':-.02,'osw':.02,'fine':-.01}.get(P['style'],0)));s.place();s.tw=g.x.texture((s.w.W,s.w.H),4);s.tw.swizzle='BGRA';s.tw.repeat_x=s.tw.repeat_y=False
        if P.get('item'): s.it=item(P['item']);k=spin(s.it,0);s.ti=g.x.texture((k.shape[1],k.shape[0]),4);s.ti.swizzle='BGRA';s.ti.repeat_x=s.ti.repeat_y=False
        s.cap=None
        if P.get('cap'):
            a,x,y,ad=K.word(P['cap'],P.get('capstyle','ui'),46,.005);b=np.repeat((np.pad(np.clip(a,0,1),8)*255).astype(np.uint8)[...,None],4,2);s.cap=(s.e_.up(b,False),b.shape[1]/1920,b.shape[0]/1080)
    def view(s,h,t):
        """the window onto the layer at depth h: centre, width (in picture units)"""
        A,cx,cy,z,at=s.cam(t);return at+np.array([cx,cy])*(h-s.hs),z*(1-A*h)/(1-A*s.hs)
    def cam(s,t):
        u=clamp((t-s.a+.1)/(s.d+.3));e=lerp(u,1-(1-u)**2.2,.75);z=lerp(s.z0,s.z1,e);b=.0016;m=lambda k:math.sin(t*k+s.seed)*b
        A=lerp(.17,.29,e) if s.z1<s.z0 else lerp(.31,.20,e);cx=s.sg*lerp(s.c0,s.c1,e)+m(.7);cy=lerp(s.y0,s.y1,e)+m(.9);far=1/(1-A*s.hs);mx=max(s.hs,1-s.hs);z=min(z,(.985-2*max(abs(cx),abs(cy))*mx)/far)/(1+.022*abs(s.ro))
        at=s.at.copy();H2=z*far*.5*(1+.022*abs(s.ro));lx,ly=H2+abs(cx)*mx+.006,H2+abs(cy)*mx+.006;at=np.array([clamp(at[0],min(lx,.5),max(1-lx,.5)),clamp(at[1],min(ly,.5),max(1-ly,.5))]);return A,cx,cy,z,at
    def place(s):
        """one rule for every word: it stands behind something solid, a little of it is hidden, every letter can be read, and it never leaves the frame"""
        P,w,d=s.P,s.w,s.dm;w.draw(99.);al=cv2.resize(w.buf[...,3],(240,max(24,int(240*w.H/w.W))),interpolation=cv2.INTER_AREA).astype(np.float32)/255;w.done=False;w.buf[:]=0;ah,aw=al.shape
        asp=(w.H/w.W)*(16/9);iw=w.w/w.W;ih=(w.up+w.dn)/w.H;ed=[int((w.pad+x)/w.W*aw) for x in(*w.X,w.w)];lt=[(max(0,p),max(p+1,q),2.4 if c in 'pqgyj,' else 1.) for p,q,c in zip(ed[:-1],ed[1:],w.txt) if c!=' '];rw=np.where(al.max(1)>.1)[0];r0,r1=rw[0],rw[-1]+1;rm=r0+int((r1-r0)*.45)
        im=cv2.resize(load(P['pic'])[0],(800,450),interpolation=cv2.INTER_AREA);L=im.astype(np.float32).mean(2)/255;G=cv2.blur(np.abs(cv2.Laplacian(cv2.GaussianBlur(L,(0,0),1.5),cv2.CV_32F)),(9,9))
        cap=P.get('size') or clamp(.060*len(w.txt)+.05,.22,.50);cap=min(cap,.30/((w.up+w.dn)/w.w*16/9));T=[min(s.a+s.t0+.15,s.e-.1),s.e-.04];T.insert(1,(T[0]+T[1])/2);V={};D9,E9=cv2.dilate(d,np.ones((7,7))),cv2.erode(d,np.ones((7,7)));cr=(D9-E9>.11);tot=al.sum()
        def view(h,i):
            if (h,i) not in V: V[h,i]=s.view(h,T[i])
            return V[h,i]
        def sl(M,x,y,W_,H_):
            """the part of a map that lies under the word's box"""
            A_=np.float32([[W_*800/aw,0,(x-W_/2)*800],[0,H_*450/ah,(1-y-H_/2)*450]]);return cv2.warpAffine(M,A_,(aw,ah),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
        best=None;free=None
        for kc in(1.,.86,.72):
            if best and best[0]>-2.2: break
            for f in P.get('ht') and [None] or (.45,.6,.75,.88):
                ht=P.get('ht') or s.hb+f*(s.hs-s.hb);Q=cv2.morphologyEx((d>ht+.03).astype(np.uint8),cv2.MORPH_OPEN,np.ones((13,13)));Q=cv2.morphologyEx(Q,cv2.MORPH_CLOSE,np.ones((9,9)));bad=(cv2.morphologyEx(Q,cv2.MORPH_GRADIENT,np.ones((3,3)))>0)&~cr;Qf,Bf=Q.astype(np.float32),bad.astype(np.float32);c,z=view(ht,1);W=cap*kc*z/iw;Hh=W*asp;ww,hh=W*iw,Hh*ih;ho=float(d[Q>0].mean()) if Q.any() else s.hs
                for fx in np.arange(-.27,.271,.045):
                    for fy in np.arange(-.12,.34,.035):
                        if P.get('pos'): fx,fy=P['pos']
                        x,y=c+np.array([fx,fy])*z;ok=True;hid=0;col=0;top=0;soft=0
                        for i in range(3):
                            ci,zi=view(ht,i);sx,sy=(x-ci[0])/zi,(y-ci[1])/zi
                            if abs(sx)+ww/zi/2>.462 or sy+hh/zi/2>.445 or sy-hh/zi/2<-.27: ok=False;break
                        if not ok: continue
                        O=[]
                        for i in(0,2):
                            ci,zi=view(ht,i);co,zo=view(ho,i);k=zo/zi;xo,yo=co+(np.array([x,y])-ci)*k;q=sl(Qf,xo,yo,W*k,Hh*k)*al;O.append(q.sum()/tot);col=max(col,max(q[:,p:r].sum()/max(al[:,p:r].sum(),1)*m_ for p,r,m_ in lt));top=max(top,q[r0:rm].sum()/max(al[r0:rm].sum(),1));soft=max(soft,sl(Bf,xo,yo,W*k,Hh*k)[r0:r1].mean())
                        n,oc=min(O),max(O);v=(al>.3)&(sl(Qf,x,y,W,Hh)<.5);bl=sl(L,x,y,W,Hh)[r0:r1];g=float(sl(G,x,y,W,Hh)[r0:r1].mean());mb=float(bl.mean());leg=-g*18-float(bl.std())*1.8-max(0,mb-.55)*2-abs(fx)*.5-abs(fy-.10)*.7-(1-kc)*2.5
                        sc=leg-max(0,.035-n)*60-max(0,oc-.15)*14-max(0,col-.25)*18-max(0,top-.05)*9-soft*110
                        if best is None or sc>best[0]: best=(sc,ht,x,y,W,Hh,oc,col,mb,Q,n,soft)
                        fl=leg-oc*14-abs(abs(fx)-.05)*.3
                        if free is None or fl>free[0]: free=(fl,ht,x,y,W,Hh,0,0,mb,Q*0,0,0,fx,fy,ww/z,hh/z)
                    if P.get('pos'): break
        s.behind='figure'
        if best is None or P.get('item') or best[0]<-2.6 or best[10]<.018:          # nothing solid in this picture: a turning game item takes that place
            s.behind='item';_,ht,x,y,W,Hh,_,_,mb,Q,_,_,fx,fy,wz,hz_=free;P.setdefault('item',(['ender_eye','ender_pearl'] if s.a<790 else ['clock_16','cooked_beef','ender_eye'])[int(s.a)%(2 if s.a<790 else 3)]);best=free;ik=P.get('isize',.185);it=spin(item(P['item'],320),.5)[...,3];it=it.astype(np.float32)/255;bi=None;cc,zc=view(.93,1);cw,zw=view(ht,1)
            for sd in(1,-1):
                for u_ in np.arange(-.02,.10,.02):
                    for v_ in np.arange(.02,.16,.02):
                        jx=fx+sd*(wz/2+u_);jy=fy-hz_/2-v_+.02;kw=ik*1.3
                        if abs(jx)+ik*.55>.475 or jy-ik*.55*16/9<-.47 or (jx-ik*.6<-.02 and jy-ik*.5*16/9<-.29): continue
                        x0,x1=(jx-kw/2-(fx-wz/iw/2))/(wz/iw)*aw,(jx+kw/2-(fx-wz/iw/2))/(wz/iw)*aw;Hz=wz/iw*asp;y0,y1=((fy+Hz/2)-(jy+kw*8/9))/Hz*ah,((fy+Hz/2)-(jy-kw*8/9))/Hz*ah
                        m=cv2.warpAffine(it,np.float32([[(x1-x0)/it.shape[1],0,x0],[0,(y1-y0)/it.shape[0],y0]]),(aw,ah))*al;c_=m.sum()/tot;lm=max(m[:,p:r].sum()/max(al[:,p:r].sum(),1)*m_ for p,r,m_ in lt);sc=-abs(c_-.06)*20-max(0,lm-.30)*14-(.15 if sd!=s.sg else 0)
                        if bi is None or sc>bi[0]: bi=(sc,jx,jy,c_,lm)
            s.ip=bi[1:3] if bi else (.27*s.sg,-.12);best=(best[0],ht,x,y,W,Hh,bi[3] if bi else 0,bi[4] if bi else 0,mb,Q,0,0)
        s.score,s.ht,x,y,W,Hh,s.oc,s.co,bl,Q=best[:10];s.rc=(x,y,W,Hh);s.ink=P.get('ink') or (0.05 if bl*s.dim>.60 else 1.);s.tm=s.e_.up((cv2.GaussianBlur(Q.astype(np.float32),(0,0),.8)*255).astype(np.uint8),False)
    def zbuf(s): return np.frombuffer(s.e_.fa.read(components=4,dtype='f2'),np.float16).reshape(s.g.h,s.g.w,4)[::-1,:,3].astype(np.float32)
    def frame(s,t,**k):
        g,x,e=s.g,s.g.x,s.e_;u=t-s.a;A,cx,cy,z,at=s.cam(t);p=e.p1;f=lambda P,n,v:P.__setitem__(n,v) if n in P else None;x.disable(mg.DEPTH_TEST);x.disable(mg.BLEND)
        for i,n in enumerate(('C','D','G','GD')): s.tx[i].use(i);f(p,n,i)
        f(p,'T1',4);f(p,'T2',5);f(p,'M',6);(s.tm or e.no).use(6);e.no.use(4);e.no.use(5);f(p,'t1',(.5,0.,1.,0.));f(p,'t2',(.5,0.,1.,0.));f(p,'r1',(0,0,1,1));f(p,'r2',(0,0,1,1));hf=s.hs
        if s.w:
            tw=u-s.t0
            if s.w.draw(tw,s.val): s.tw.write(s.w.buf)
            s.tw.use(4);x_,y_,W,Hh=s.rc
            if s.w.how=='slide': x_+=(1-out(clamp((tw+.12)/.8),3))*(s.at[0]-x_)*1.0
            f(p,'r1',(x_,y_,W,Hh));f(p,'t1',(s.ht,clamp((tw+.12)/.25)*(1-ss(clamp((t-s.e+.02)/.20))),2.1*s.ink if s.ink<.5 else 2.55,0.));q=ss(clamp((tw-.05)/.7));hf=lerp(s.hs,lerp(s.hs,s.ht,.80),q) if s.P.get('rack',1) else s.hs
        else: hf=lerp(s.P.get('hf',.15),s.hs,ss(clamp((u-.10)/.8)))
        if s.P.get('item'):
            a=spin(s.it,.42*math.sin(u*1.1+.4)*(1 if s.w else 1)+(1-out(clamp((u-s.t0+.6)/1.1),3))*4.);s.ti.write(a);s.ti.use(5);h=.93;c,z_=s.view(h,t);ix,iy=getattr(s,'ip',(.23*s.sg,-.13));k=s.P.get('isize',.185);en=out(clamp((u-s.t0+.55)/.7),3);f(p,'r2',(c[0]+ix*z_,c[1]+(iy+.012*math.sin(t*1.7)-(1-en)*.5)*z_,k*z_*1.3,k*z_*1.3*16/9));f(p,'t2',(h,1.,1.0,0.))
        f(p,'cam',(cx,cy,z));f(p,'at',tuple(at));f(p,'s0',s.hs);f(p,'A',A);f(p,'dim',s.dim);f(p,'roll',math.radians(s.ro*(1-.5*clamp(u/s.d))));f(p,'haze',tuple(s.P.get('haze',(.34,.40,.46))));f(p,'hz',s.P.get('hz',.07));f(p,'gr',tuple(s.P.get('gr',(1.03,1.,.95))))
        e.fa.use();e.v1.render(mg.TRIANGLE_STRIP);e.fb.use();p=e.p2;e.a.use(0);f(p,'C',0);f(p,'T3',1);f(p,'hf',hf);f(p,'B',s.P.get('blur',20.)*g.h/1080);f(p,'px',(1/g.w,1/g.h));f(p,'t',float(u+s.seed*3.1));f(p,'dust',s.P.get('dust',.5));f(p,'dr',(cx*1.2,cy*1.2))
        if s.cap: s.cap[0].use(1);w,h=s.cap[1:];cu=u-s.P.get('ct',.45);f(p,'r3',(.0396,.105,w,h));f(p,'ta',ss(clamp(cu/.35))*(1-ss(clamp((t-s.e+.02)/.20))));f(p,'lum',2.3)
        else: e.no.use(1);f(p,'ta',0.);f(p,'r3',(2,2,1,1));f(p,'lum',1.)
        e.v2.render(mg.TRIANGLE_STRIP);return np.frombuffer(e.fb.read(components=4,dtype='f2'),np.float16).reshape(g.h,g.w,4)[::-1,:,:3].astype(np.float32)
    def src(s,t): return s.P.get('src',''),t-s.a
    def free(s):
        for k in(*s.tx,s.tm,getattr(s,'tw',None),getattr(s,'ti',None),s.cap and s.cap[0]): k and k.release()
