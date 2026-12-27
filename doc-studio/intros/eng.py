"""small film engine: ray-traced backgrounds and meshes in one lens, open shutter, real depth of field, finish, encoding"""
import moderngl,numpy as np,cv2,math,subprocess,sys,os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
H=Path(__file__).resolve().parent;FT=H.parent/'intro/assets/fonts';W,HH,FPS=1920,1080,30
V3=lambda *a:np.array(a,np.float64);nz=lambda v:v/np.linalg.norm(v);cl=lambda x,a=0.,b=1.:min(b,max(a,x));ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(cl((x-a)/(b-a)));eo=lambda q,n=3:1-(1-cl(q))**n;ei=lambda q,n=3:cl(q)**n
def eio(q,n=3): q=cl(q);return .5*(2*q)**n if q<.5 else 1-.5*(2-2*q)**n
class Path_:
    """smooth curve through (time, values…) with speed that never jumps"""
    def __init__(s,*K):
        s.t=np.array([k[0] for k in K],float);s.v=np.array([k[1:] for k in K],float);n=len(K);d=np.zeros_like(s.v)
        for i in range(1,n-1):
            a,b=(s.v[i]-s.v[i-1])/(s.t[i]-s.t[i-1]),(s.v[i+1]-s.v[i])/(s.t[i+1]-s.t[i]);h0,h1=s.t[i]-s.t[i-1],s.t[i+1]-s.t[i];w=(a*h1+b*h0)/(h0+h1);d[i]=w
        d[0]=(s.v[1]-s.v[0])/(s.t[1]-s.t[0])*.7;d[-1]=(s.v[-1]-s.v[-2])/(s.t[-1]-s.t[-2])*.35;s.d=d
    def __call__(s,t):
        t=min(max(t,s.t[0]),s.t[-1]);i=min(len(s.t)-2,max(0,int(np.searchsorted(s.t,t,'right'))-1));h=s.t[i+1]-s.t[i];q=(t-s.t[i])/h;return (2*q**3-3*q*q+1)*s.v[i]+(q**3-2*q*q+q)*h*s.d[i]+(-2*q**3+3*q*q)*s.v[i+1]+(q**3-q*q)*h*s.d[i+1]
class Cam:
    def __init__(s,eye,to,fov=40,roll=0,focus=None,ap=0.,up=(0,0,1)):
        s.e=V3(*eye);s.f=nz(V3(*to)-s.e);r=nz(np.cross(s.f,V3(*up)));u=np.cross(r,s.f);a=math.radians(roll);s.r=r*math.cos(a)+u*math.sin(a);s.u=u*math.cos(a)-r*math.sin(a);s.tan=math.tan(math.radians(fov)/2);s.fd=focus or np.linalg.norm(V3(*to)-s.e);s.ap=ap
NOISE='''
float h1(float n){return fract(sin(n)*43758.5453);} float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float h3(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float n1(float x){float i=floor(x),f=fract(x);f=f*f*(3-2*f);return mix(h1(i),h1(i+1),f);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3-2*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1),f.x),f.y);}
float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3-2*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+1),f.x),f.y),f.z);}
float fb2(vec2 p){float s=0,a=.5;for(int i=0;i<5;i++){s+=a*n2(p);p=p*2.03+17.1;a*=.5;}return s;} float fb3(vec3 p){float s=0,a=.5;for(int i=0;i<5;i++){s+=a*n3(p);p=p*2.03+17.1;a*=.5;}return s;}
#define PI 3.14159265
#define sat(x) clamp(x,0.,1.)
'''
VS='#version 330\nin vec2 v;out vec2 q;void main(){q=v;gl_Position=vec4(v,0,1);}'
RAY='''#version 330
in vec2 q;out vec4 o;uniform vec3 E,F,R,U;uniform float TN,FD,AP,T,SEED;uniform vec2 LO,PX;'''+NOISE+'''
vec3 eye,dir;float cone;
void lens(){vec2 g=gl_FragCoord.xy;float a=h2(g+SEED*7.13)*6.2831,r=sqrt(h2(g*1.7+SEED*3.1+9.))*AP;vec2 p=q*vec2(PX.x/PX.y,1)*TN;vec3 d=F+p.x*R+p.y*U;eye=E+(cos(a)*R+sin(a)*U)*r;dir=normalize(E+d*FD-eye);cone=2*TN/PX.y;}
'''
MV='''#version 330
uniform vec3 E,F,R,U;uniform float TN,FD;uniform vec2 LO,JT;uniform float ASP;
vec4 proj(vec3 p){vec3 d=p-E;float z=dot(d,F);vec2 c=vec2(dot(d,R),dot(d,U));c=(c-LO+LO*z/FD)/TN;c.x/=ASP;float n=.002,f=400.;return vec4(c+JT*z,(z*(f+n)-2*f*n)/(f-n),z);}
'''
class Film:
    def __init__(s,w=W,h=HH):
        s.w,s.h=w,h;c=s.c=moderngl.create_context(standalone=True,backend='egl');s.col=c.texture((w,h),4,dtype='f4');s.dep=c.depth_renderbuffer((w,h));s.fb=c.framebuffer([s.col],s.dep);s.quad=c.buffer(np.array([-1,-1,3,-1,-1,3],'f4').tobytes());s.P={}
    def ray(s,src): p=s.c.program(vertex_shader=VS,fragment_shader=RAY+src);return p,s.c.simple_vertex_array(p,s.quad,'v')
    def mesh(s,vs,fs,V,I=None,inst=None,fmt=('3f 3f 1f',('p','n','m')),ifmt=None):
        p=s.c.program(vertex_shader=MV+vs,fragment_shader='#version 330\n'+NOISE+fs);b=[(s.c.buffer(V.astype('f4').tobytes()),fmt[0],*fmt[1])]
        if inst is not None: b.append((s.c.buffer(inst.astype('f4').tobytes()),ifmt[0],*ifmt[1]))
        return p,s.c.vertex_array(p,b,s.c.buffer(I.astype('i4').tobytes()) if I is not None else None),(-1 if inst is None else len(inst))
    def set(s,p,**k):
        for n,v in k.items():
            if n in p: p[n].value=tuple(float(x) for x in v) if hasattr(v,'__len__') else v
    def cam(s,p,c,lo=(0,0),jt=(0,0),seed=0.,T=0.): s.set(p,E=c.e,F=c.f,R=c.r,U=c.u,TN=float(c.tan),FD=float(c.fd),AP=float(c.ap),LO=lo,JT=jt,ASP=s.w/s.h,PX=(float(s.w),float(s.h)),SEED=float(seed),T=float(T))
    def frame(s,draw,t,n=16,shutter=.55):
        """draw(t,lens offset,pixel jitter,seed) paints one instant; n of them make a picture"""
        a=np.zeros((s.h,s.w,3),np.float32);r=np.random.default_rng(int(t*1e4)%99991);o=r.random()*6.28;s.c.enable(moderngl.DEPTH_TEST)
        for k in range(n):
            j=((k*.7548776+.1)%1-.5,(k*.5698403+.6)%1-.5);q=math.sqrt((k+.5)/n);b=o+k*2.39996;s.fb.use();s.fb.clear(0,0,0,1,1.)
            draw(t+(k/n-.5)*shutter/FPS,(q*math.cos(b),q*math.sin(b)),(j[0]*2/s.w,j[1]*2/s.h),k+r.random());a+=np.minimum(np.frombuffer(s.fb.read(components=3,dtype='f4'),np.float32).reshape(s.h,s.w,3),40.)
        return np.nan_to_num(a[::-1]/n)
def bl(a,q): 
    k=max(1,int(q/5));h,w=a.shape[:2];b=cv2.resize(a,(w//k,h//k),interpolation=cv2.INTER_AREA) if k>1 else a;b=cv2.GaussianBlur(b,(0,0),q/k);return cv2.resize(b,(w,h)) if k>1 else b
_Y,_X=None,None
def finish(a,t,bloom=.10,th=.8,ca=.0009,vig=.5,grain=.012,streak=0.,sat_=1.08,con=.35,gain=1.,tint=(1,1,1)):
    """what a lens and a film do to the light"""
    global _Y,_X
    h,w=a.shape[:2];u=w/1920
    if _Y is None or _Y.shape!=(h,w): _Y,_X=np.mgrid[0:h,0:w].astype(np.float32)
    a=a*gain*np.array(tint,np.float32);b=np.maximum(a-th,0);b=b/(1+b*.06);g=sum(bl(b,q*u)*k for q,k in((5,1.),(18,.9),(60,.8),(170,.55)))*bloom
    if streak: q=cv2.resize(np.maximum(a-1.8,0),(w//4,h//4),interpolation=cv2.INTER_AREA);q=cv2.GaussianBlur(q,(0,0),sigmaX=95*u,sigmaY=.7);g+=cv2.resize(q,(w,h))*np.array([.45,.7,1.],np.float32)*streak
    a=a+g;r=np.hypot((_X/w-.5)*1.05,(_Y/h-.5)*.9)
    if ca:
        for c,k in((0,1+ca),(2,1-ca)): a[...,c]=cv2.warpAffine(a[...,c].copy(),np.float32([[k,0,w/2*(1-k)],[0,k,h/2*(1-k)]]),(w,h),borderMode=cv2.BORDER_REPLICATE)
    a*=(1-vig*np.clip(r-.22,0,1)**1.5*2)[...,None];a=np.maximum(a,0)
    a=(a*(2.51*a+.03))/(a*(2.43*a+.59)+.14);a=np.clip(a,0,1)**(1/2.2);l=(a@np.array([.3,.59,.11],np.float32))[...,None];a=l+(a-l)*sat_;s=a*a*(3-2*a);a=a+(s-a)*con
    n=np.random.default_rng(int(t*FPS)%211).normal(0,1,(h,w)).astype(np.float32);n=cv2.GaussianBlur(n,(0,0),.7)*1.6;return a+n[...,None]*grain*(1.15-l)
def type_(s,font,size,track=0,w=W,h=HH,x=.5,y=.5,ss_=2):
    f=ImageFont.truetype(str(FT/f'{font}.ttf'),int(size*ss_*w/1920));L=[f.getlength(c) for c in s];tw=sum(L)+track*ss_*(len(s)-1)*w/1920;i=Image.new('L',(w*ss_,h*ss_),0);d=ImageDraw.Draw(i);X=x*w*ss_-tw/2
    for c,l in zip(s,L): d.text((X,y*h*ss_),c,font=f,fill=255,anchor='ls');X+=l+track*ss_*w/1920
    return np.asarray(i.resize((w,h),Image.LANCZOS),np.float32)/255
def write(out,frames,w=W,h=HH):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','15','-threads','2','-pix_fmt','yuv420p',str(out)],stdin=subprocess.PIPE)
    for f in frames: p.stdin.write((np.clip(f,0,1)*255+.5).astype(np.uint8).tobytes())
    p.stdin.close();assert p.wait()==0
def main(make,DUR):
    """sheet t t t OUT.jpg | film A B OUT.mp4"""
    m=sys.argv[1]
    if m=='sheet':
        w,h=(int(os.environ.get('SW',960)),int(os.environ.get('SW',960))*9//16);f=make(w,h);T=[float(x) for x in sys.argv[2:-1]];I=[(np.clip(f(t),0,1)*255).astype(np.uint8)[...,::-1].copy() for t in T]
        for i,t in zip(I,T): cv2.putText(i,f'{t:.2f}',(8,h-10),0,.6,(90,255,90),1,cv2.LINE_AA)
        n=min(int(os.environ.get('COLS',3)),len(I))
        while len(I)%n: I.append(I[0]*0)
        cv2.imwrite(sys.argv[-1],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),[1,90])
    else: f=make(W,HH);write(sys.argv[4],(f(n/FPS) for n in range(int(sys.argv[2]),min(int(sys.argv[3]),round(DUR*FPS)))))
