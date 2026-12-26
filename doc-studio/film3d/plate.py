"""plate: a real picture, filmed.  The camera moves over it, near and far things sway a little apart, the focus settles, and the keyword lies whole in front of it."""
import cv2,math,numpy as np,skia,moderngl as mg,functools
from pathlib import Path
import r3d as R3,kit as K,depth as DP
from kit import clamp,lerp,out,ss
H_=Path(__file__).parent;PL=H_/'assets/plates';FPS=24
def E(u,a=2.2,b=2.7): u=clamp(u);return 0. if u<=0 else 1. if u>=1 else u**a/(u**a+(1-u)**b)
# what the eye should see → what the film curve needs to get there
_x=np.linspace(0,1,4096);_o=np.maximum.accumulate(R3.CUR.ravel()[:4096] if R3.CUR.ndim==1 else R3.CUR[:,0]);LIN=(np.interp((lambda v:v*.72+.28*v*v*(3-2*v))(np.arange(256)/255.)**1.10*.97,_o+np.arange(4096)*1e-9,_x)**2.2*8).astype(np.float32)
WEB=H_/'assets/web'
CROP={'LNsxw4VRTgQ_1':(.06,.12,.94,1),'3y7FBN-NuAc_3':(.10,.07,.86,.79),'BAa4u4B2Gjg_1':(.03,0,.93,.90),'3y7FBN-NuAc_2':(0,0,1,.765),'w394':(.06,0,.94,.86),'w321':(.09,0,.91,.82)}                                              # parts of a picture that would raise questions stay out
@functools.lru_cache(8)
def load(n):
    """a picture and how far away things in it roughly are.  The distances are smoothed until nothing in them has an edge: the picture sways like a real space, and no outline is ever cut, doubled or painted over"""
    a=cv2.imread(str(WEB/f'{n[1:]}.jpg')) if n[0]=='w' and n[1:].isdigit() else K.still(n)[...,:3];h,w=a.shape[:2];x0,y0,x1,y1=CROP.get(n,(0,0,1,1));a=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)];h,w=a.shape[:2];t=min(w/16,h/9);a=a[int(h/2-t*4.5):int(h/2+t*4.5),int(w/2-t*8):int(w/2+t*8)];f=1920/a.shape[1]
    a=cv2.resize(a,(1920,1080),interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_LANCZOS4)
    if f>1.2: b=cv2.bilateralFilter(a,5,14,4);a=cv2.addWeighted(b,1.45,cv2.GaussianBlur(b,(0,0),2.),-.45,0)
    d=cv2.resize(DP.of(a,'plate:'+n),(320,180),interpolation=cv2.INTER_AREA).astype(np.float32)/255;d=cv2.GaussianBlur(d,(0,0),17);d=(d-d.min())/max(.15,d.max()-d.min());return a,cv2.resize(d,(640,360),interpolation=cv2.INTER_CUBIC).clip(0,1)
F1='''#version 330
in vec2 U;out vec4 c;uniform sampler2D C;uniform sampler2D D;uniform sampler2D T1;uniform vec3 cam;uniform vec2 at,sw;uniform float dim,roll;uniform vec4 r1;uniform vec4 t1;uniform vec3 gr;uniform vec4 shd;
void main(){vec2 q=U-.5;q.y*=.5625;float cr=cos(roll),sr=sin(roll);q=vec2(q.x*cr-q.y*sr,q.x*sr+q.y*cr);q.y/=.5625;
 vec2 p=at+q*cam.z;for(int i=0;i<3;i++)p=at+q*cam.z+sw*(texture(D,vec2(p.x,1.-p.y)).r-.5);
 float z=texture(D,vec2(p.x,1.-p.y)).r;vec3 col=texture(C,vec2(p.x,1.-p.y)).rgb*gr*dim;
 vec2 e=(U-shd.xy)/shd.zw;col*=1.-t1.w*exp(-dot(e*e,e*e));
 vec2 u=(U-r1.xy)/r1.zw+.5;if(u.x>0.&&u.y>0.&&u.x<1.&&u.y<1.){vec4 w=texture(T1,vec2(u.x,1.-u.y))*t1.y;col=col*(1.-w.a)+w.rgb*t1.z;if(w.a>.01)z=9.;}
 c=vec4(col,z);}'''
F2='''#version 330
in vec2 U;out vec4 c;uniform sampler2D C;uniform sampler2D T3;flat in vec4 Du[16];uniform float hf,B,ta,lum;uniform vec2 px;uniform vec4 r3;
const vec3 O[40]=vec3[40](OFFS);
float K(float z){return z>1.02?0.:min(abs(z-hf),.75)*B;}
void main(){vec4 a=texture(C,U);float k0=K(a.a);vec4 s=vec4(a.rgb,1.);
 for(int i=1;i<40;i++){float r=O[i].z*B*.75;if(r>k0+2.5)break;vec2 u=U+O[i].xy*r*px;vec4 b=texture(C,u);float k=K(b.a);if(b.a<a.a-.02)k=min(k,k0);
  float w=smoothstep(r-1.,r+1.,k)/(1.+k*k*.10);w*=1.+.5*min(dot(b.rgb,vec3(.33)),4.);s+=vec4(b.rgb*w,w);}
 vec3 col=s.rgb/s.a;
 for(int i=0;i<16;i++){vec4 g=Du[i];vec2 e=(U-g.xy)*vec2(1.7778,1.);if(dot(e,e)<g.z*g.z)col+=smoothstep(g.z,g.z*.72,length(e))*g.w*vec3(1.,.93,.8);}
 col*=1.-ta*.50*smoothstep(.34,.06,U.y)*smoothstep(1.,.25,U.x);
 vec2 u=(U-r3.xy)/r3.zw;if(u.x>0.&&u.y>0.&&u.x<1.&&u.y<1.){vec4 w=texture(T3,vec2(u.x,1.-u.y))*ta;col=col*(1.-w.a)+w.rgb*lum;}
 c=vec4(col,1);}'''
F2=F2.replace('OFFS',','.join('vec3(%.7f,%.7f,%.7f)'%(math.cos(i*2.39996),math.sin(i*2.39996),math.sqrt(i/40)) for i in range(40)))
V2='''#version 330
in vec2 q;out vec2 U;flat out vec4 Du[16];uniform float t,dust;uniform vec2 dr;
float hs(float n){return fract(sin(n*127.1)*43758.5453);}
void main(){U=q*.5+.5;gl_Position=vec4(q,0,1);                                 // the dust: worked out once a frame, not once a pixel
 for(int i=0;i<16;i++){float n=float(i)+3.;float z=hs(n);float sp=mix(.004,.02,z);Du[i]=vec4(fract(hs(n+20.)+t*sp*(hs(n+7.)-.3)+dr.x*(z*2.-.6)),fract(hs(n+40.)+t*sp*.8+dr.y*(z*2.-.6)),mix(.0016,.011,z*z),dust*mix(.55,.10,z));}}'''
class Eng:
    def __init__(s,g):
        x=s.x=g.x;s.g=g;s.p1,s.p2=x.program(vertex_shader=R3.VF,fragment_shader=F1),x.program(vertex_shader=V2,fragment_shader=F2);q=s.vb=x.buffer(np.float32([-1,-1,1,-1,-1,1,1,1]).tobytes());s.v1,s.v2=x.vertex_array(s.p1,[(q,'2f','q')]),x.vertex_array(s.p2,[(q,'2f','q')])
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
    len_=1.05                    # how long a number counts; the finished number stays longer than the counting takes
    """the keyword, letter by letter"""
    def __init__(s,txt,style,how,size=300,track=.0):
        s.txt,s.style,s.how,s.size,s.track=txt,style,how,size,track;s.X,s.w=pens(txt,style,size,track);a=[K.word(c,style,size) for c in set(txt) if c!=' '];s.up=max(-q[2] for q in a);s.dn=max(q[2]+q[0].shape[0] for q in a);s.pad=int(size*.42);s.W=int(s.w+2*s.pad);s.H=int(s.up+s.dn+2*s.pad);s.buf=np.zeros((s.H,s.W,4),np.uint8);s.sf=skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(s.W,s.H,skia.kBGRA_8888_ColorType,skia.kPremul_AlphaType),s.buf);s.n=len(txt);s.end={'type':.055*s.n+.3,'count':1.1}.get(how,.75+.045*s.n);s.done=False
    def draw(s,t,val=None):
        """t = seconds since the word is said"""
        if s.done: return False
        c=s.sf.getCanvas();c.clear(0);c.save();c.translate(s.pad,s.pad+s.up);X=s.X;T=s.txt
        if s.how=='count' and val is not None and t<s.len_:
            T=val(E(clamp((t+.1)/(s.len_+.05)),1.2,3.2));X,w=pens(T,s.style,s.size,s.track);c.translate((s.w-w)/2,0)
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
class Head:
    """a whole statement: the headline (one or two lines) and, right under it, the sentence that explains it"""
    def __init__(s,txt,sub,style,how,px,substyle='ui'):
        s.L=[Word(l.strip(),style,how,300) for l in txt.split('/')];s.txt=txt;s.how=how;kw=max(w.w for w in s.L);kh=max(w.up for w in s.L);k=min(px*1920/kw,(150 if len(s.L)>1 else 185)/kh);s.k=k;s.lead=300*1.02;s.up=s.L[0].up;s.pad=s.L[0].pad;s.S=[]
        if sub:
            z=int(46/k)
            for n in(1,2,3):
                T=sub.split();c=[[]];lim=len(sub)/n*1.12
                for w in T:
                    if len(' '.join(c[-1]+[w]))>lim and len(c)<n: c.append([])
                    c[-1].append(w)
                s.S=[K.word(' '.join(l),substyle,z,.004) for l in c]
                if max(q[0].shape[1] for q in s.S)*k<=1020: break
            s.z=z
        s.y1=s.lead*(len(s.L)-1);s.dn=s.y1+max(30,s.L[-1].dn*.5)+(s.z*(1.35+1.32*len(s.S)) if s.S else 0);s.w=max([w.w for w in s.L]+[q[0].shape[1] for q in s.S]);s.W=int(s.w+2*s.pad);s.H=int(s.up+s.dn+2*s.pad);s.buf=np.zeros((s.H,s.W,4),np.uint8);s.end=.75;s.done=False;s.width=s.w*k/1920
    def draw(s,t,val=None):
        if s.done: return False
        b=s.buf;b[:]=0;t2=(.0 if s.how=='count' else .16)
        for i,w in enumerate(s.L):
            w.draw(t-i*t2,val);y=int(i*s.lead+s.pad-w.pad+s.up-w.up);h=min(w.H,s.H-y);x=s.pad-w.pad;q=min(w.W,s.W-x);y0=max(0,-y);b[y+y0:y+h,x:x+q]=np.maximum(b[y+y0:y+h,x:x+q],w.buf[y0:h,:q])
        y=s.pad+s.up+s.y1+max(30,s.L[-1].dn*.5)+s.z*.42 if s.S else 0
        for i,(a,x,dy,_) in enumerate(s.S):
            y+=s.z*1.30;u=out(clamp((t-.42-i*.10)/.5),3);
            if u<=0: continue
            Y=int(y+dy+(1-u)*s.z*.5);h,w=a.shape;m=(np.clip(a,0,1)*225*u).astype(np.uint8)[...,None];b[Y:Y+h,s.pad:s.pad+w]=np.maximum(b[Y:Y+h,s.pad:s.pad+w],m[:s.H-Y])
        s.done=t>1.9;return True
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
class Clip:
    """a real clip that plays in the shot.  footage/clips.json: {"film time": ["file.mp4", second it starts at]}"""
    def __init__(s,f,t0): s.v=cv2.VideoCapture(str(H_/'footage'/f));s.fps=s.v.get(5) or 30.;s.t0=t0;s.i=-1;s.im=None
    def at(s,u):
        n=int((s.t0+max(0,u))*s.fps)
        if n<s.i or n>s.i+90: s.v.set(1,n);s.i=n-1
        new=False
        while s.i<n:
            if not s.v.grab(): break
            s.i+=1;new=True
        if new:
            ok,a=s.v.retrieve()
            if ok: h,w=a.shape[:2];t=min(w/16,h/9);a=a[int(h/2-t*4.5):int(h/2+t*4.5),int(w/2-t*8):int(w/2+t*8)];s.im=cv2.resize(a,(1920,1080),interpolation=cv2.INTER_AREA if a.shape[1]>=1920 else cv2.INTER_CUBIC);return s.im
def clips():
    import json;f=H_/'footage/clips.json';return {float(k):v for k,v in json.loads(f.read_text()).items()} if f.exists() else {}
class PlateScene:
    name='plate';th=()
    def __init__(s,g,q,VC=None,DF=None):
        if not hasattr(g,'plate'): g.plate=Eng(g)
        s.nx=None;M=q['plate'].get('more')
        if M:                                                                    # the second picture is a shot of its own, from there to the end
            t,n=M[0];P=dict(q['plate'],pic=n,more=M[1:],move={'push':'arc','slide':'push','back':'slide','arc':'back'}[q['plate'].get('move') or 'push']);P.pop('src',None);s.nx=PlateScene(g,dict(q,a=t,seed=q['seed']+1,plate=P));q=dict(q,e=t)
        s.g=g;s.e_=g.plate;s.q=q;s.a,s.e=q['a'],q['e'];s.d=s.e-s.a;s.seed=q['seed'];P=s.P=q['plate'];s.r=np.random.default_rng(s.seed*7+1)
        c=next((v for k,v in clips().items() if abs(k-s.a)<1. and (H_/'footage'/v[0]).exists()),None);s.clip=Clip(*c[:2]) if c else None;a,d=load(P['pic'])
        if s.clip: a=s.clip.at(0) if a is not None else a;a=load(P['pic'])[0] if a is None else a;d=d*0;P['move']='push';P['src']=c[2] if len(c)>2 else P.get('src','')
        s.tx=[s.e_.up(a),s.e_.up((d*255).astype(np.uint8),False)];s.im=a;s.dm=d
        sg=s.sg=P.get('dir') or (1 if s.seed%2 else -1);mv=s.mv=P.get('move') or ['push','slide','back','arc'][s.seed%4];v=min(1.,.45+s.d*.10)      # a short shot moves less, the speed is the same
        s.z0,s.z1={'push':(.965,.965-.075*v),'slide':(.90,.90),'back':(.965-.065*v,.965),'arc':(.94,.94-.04*v)}[mv];s.p0,s.p1={'push':(-.010,.010),'slide':(-.034*v,.034*v),'back':(.008,-.008),'arc':(-.020*v,.020*v)}[mv];s.s0,s.s1={'push':(.006,-.010),'slide':(.020,-.020),'back':(-.010,.006),'arc':(.026,-.026)}[mv];s.ro=.35*sg if mv=='arc' else 0.
        s.w=None;s.t0=P.get('t',0.);s.dim=P.get('dim',.86);s.behind='front';s.score=0.
        if P.get('key'):
            v=P.get('v');fm=P.get('fmt','{:,.0f}');s.val=(lambda k:fm.format(v*k)) if v is not None and P.get('how')=='count' else None
            s.w=Head(P['key'],P.get('cap',''),P['style'],P['how'],P.get('size') or .46);[setattr(w,'len_',max(.45,min(1.05,(s.d-s.t0)*.4))) for w in s.w.L];s.place();s.tw=g.x.texture((s.w.W,s.w.H),4);s.tw.swizzle='BGRA';s.tw.repeat_x=s.tw.repeat_y=False
        s.cap=None
        if 0:
            a,x,y,ad=K.word(P['cap'],P.get('capstyle','ui'),46,.005);b=np.repeat((np.pad(np.clip(a,0,1),8)*255).astype(np.uint8)[...,None],4,2);s.cap=(s.e_.up(b,False),b.shape[1]/1920,b.shape[0]/1080)
    def cam(s,t):
        u=clamp((t-s.a+.1)/(s.d+.3));e=lerp(u,1-(1-u)**2.,.6);z=lerp(s.z0,s.z1,e);sw=np.array([s.sg*lerp(s.s0,s.s1,e),lerp(.006,-.004,e)]);m=(1-z)/2-.022*z*abs(s.ro)-np.abs(sw)*.5-.002;p=np.array([s.sg*lerp(s.p0,s.p1,e),lerp(-.006,.006,e)]);m=np.maximum(m,0);return z,.5+np.clip(p,-m,m),sw
    def place(s):
        """the word lies in front, in the quietest part of the picture, whole; never over the edge, the small line or a face in the middle of the light"""
        w=s.w;P=s.P;asp=(w.H/w.W)*(16/9);iw,ih=w.w/w.W,(w.up+w.dn)/w.H;cap=min(s.w.width,.86);im=cv2.resize(s.im,(320,180),interpolation=cv2.INTER_AREA).astype(np.float32).mean(2)/255;G=np.abs(cv2.Laplacian(cv2.GaussianBlur(im,(0,0),.8),cv2.CV_32F));S=cv2.GaussianBlur(np.abs(im-cv2.GaussianBlur(im,(0,0),20)),(0,0),4);C=np.pad(np.cumsum(np.cumsum(G*2.2+S*.8+im*.35,0),1),((1,0),(1,0)));hh=cap/w.w*(w.up+w.dn)*16/9;best=None
        for x in np.arange(.06+cap/2,.9401-cap/2,.02):
            for y in np.arange(.24+hh/2,.861-hh/2,.02):
                x0,x1,y0,y1=int((x-cap/2)*320),int((x+cap/2)*320),int((1-y-hh/2)*180),int((1-y+hh/2)*180);c=(C[y1,x1]-C[y0,x1]-C[y1,x0]+C[y0,x0])/max(1,(x1-x0)*(y1-y0))+abs(y-.56)*.10+abs(abs(x-.5)-.10)*.06
                if best is None or c<best[0]: best=(c,x,y)
        c,x,y=best;x,y=P.get('x',x),P.get('y',y);W=cap/iw;s.score=-c;s.rc=(x,y,W,W*asp);s.box=(x,y,cap,hh);s.lum=float(im[max(0,int((1-y-hh/2)*180)):int((1-y+hh/2)*180),int((x-cap/2)*320):int((x+cap/2)*320)].mean())
    def frame(s,t,**k):
        if s.nx and t>=s.nx.a: return s.nx.frame(t,**k)
        g,x,e=s.g,s.g.x,s.e_;u=t-s.a;
        if s.clip and (n:=s.clip.at(u)) is not None: s.tx[0].release();s.tx[0]=e.up(n)
        z,at,sw=s.cam(t);p=e.p1;f=lambda P,n,v:P.__setitem__(n,v) if n in P else None;x.disable(mg.DEPTH_TEST);x.disable(mg.BLEND)
        s.tx[0].use(0);s.tx[1].use(1);f(p,'C',0);f(p,'D',1);f(p,'T1',4);e.no.use(4);f(p,'t1',(0.,0.,1.,0.));f(p,'r1',(0,0,1,1));f(p,'shd',(.5,.5,1.,1.));q=0.
        if s.w:
            tw=u-s.t0
            if s.w.draw(tw,s.val): s.tw.write(s.w.buf)
            s.tw.use(4);x_,y_,W,Hh=s.rc;q=clamp((tw+.12)/.25);out_=1-ss(clamp((t-s.e+.02)/.20))
            if s.w.how=='slide': x_+=(1-out(clamp((tw+.12)/.8),3))*.16*(1 if x_<.5 else -1)
            k=1+.012*clamp(u/max(s.d,.1));f(p,'r1',(x_,y_,W*k,Hh*k));f(p,'t1',(0.,q*out_,2.55,ss(clamp((tw+.35)/.6))*clamp(.22+s.lum*.55,.25,.62)));f(p,'shd',(s.box[0],s.box[1],s.box[2]*.72,s.box[3]*1.15))
        hf=lerp(.0,s.dm[120:240,200:440].mean(),ss(clamp((u-.05)/.7))) if not s.w else lerp(float(s.dm.mean()),1.25,ss(clamp((u-s.t0)/.6))*.42)
        f(p,'cam',(0.,0.,z));f(p,'at',tuple(at));f(p,'sw',tuple(sw));f(p,'dim',s.dim);f(p,'roll',math.radians(s.ro*(1-clamp(u/s.d))));f(p,'gr',tuple(s.P.get('gr',(1.02,1.,.97))))
        e.fa.use();e.v1.render(mg.TRIANGLE_STRIP);e.fb.use();p=e.p2;e.a.use(0);f(p,'C',0);f(p,'T3',1);f(p,'hf',float(hf));f(p,'B',s.P.get('blur',14.)*.6*g.h/1080);f(p,'px',(1/g.w,1/g.h));f(p,'t',float(u+s.seed*3.1));f(p,'dust',s.P.get('dust',.35)*.6);f(p,'dr',tuple(sw*1.2))
        if s.cap: s.cap[0].use(1);w,h=s.cap[1:];cu=u-s.P.get('ct',.45);f(p,'r3',(.0396,.105,w,h));f(p,'ta',ss(clamp(cu/.35))*(1-ss(clamp((t-s.e+.02)/.20))));f(p,'lum',2.3)
        else: e.no.use(1);f(p,'ta',0.);f(p,'r3',(2,2,1,1));f(p,'lum',1.)
        e.v2.render(mg.TRIANGLE_STRIP);return np.frombuffer(e.fb.read(components=4,dtype='f2'),np.float16).reshape(g.h,g.w,4)[::-1,:,:3].astype(np.float32)
    def src(s,t): return s.nx.src(t) if s.nx and t>=s.nx.a else (s.P.get('src',''),t-s.a)
    def free(s):
        if s.nx: s.nx.free()
        for k in(*s.tx,getattr(s,'tw',None),s.cap and s.cap[0]): k and k.release()
