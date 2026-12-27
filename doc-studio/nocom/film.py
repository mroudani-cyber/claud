"""the edit: which picture when, how one place becomes the next, words on the picture.   film.py plan · film.py frame N OUT · film.py make A B OUT.mp4
pictures come from out/f/SCENE_SEC/NNNNN.png (numbered in the time of their section)"""
import sys,math,subprocess,shutil,os;from pathlib import Path
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from cues import *
from cues import _J
H=Path(__file__).resolve().parent;FR=Path(os.environ.get('NC_FRAMES',H/'out/f'));EXT=os.environ.get('NC_EXT','png');FPS=int(os.environ.get('NC_FPS',24));W,HH=1920,1080
FT=H.parent/'intro/assets/fonts';A_=at
OFF={};_o=0.
for k in 'abcdefghijkl': OFF[k]=_o;_o+=END[k]
TOTAL=_o
# section, scene, SEC, start inside the section, how it comes in, seconds the change takes
B=lambda i,d=-.3:S_(i,d)
CUT=[('a','g','a',0.,'fade',1.0),('a','o','a',B('a2'),'pass',.7),('a','a','a',B('a3'),'iris',.8),
 ('b','w','b',0.,'tvon',.6),('b','m','b',B('b2',-.2),'tvoff',.55),('b','w','b',B('b4'),'cut',0.),('b','m','b',B('b6',-.2),'loaded',.8),('b','w','b',B('b7',-.1),'cut',0.),('b','m','b',B('b8',-.2),'blocks',.8),
 ('c','c','c',0.,'iris2',.9),('d','m','d',0.,'black',.5),('e','e','e',0.,'burn',.9),('e','x','q',B('e7',-.05),'cut',0.),('f','w','f',0.,'whip',.45),
 ('g','g','g',0.,'window',1.0),('h','i','h',0.,'lines',.6),('h','h','h',B('h4',-.2),'cut',0.),('i','i','i',0.,'nightfall',1.0),('i','x','m',B('i2',-.12),'cut',0.),('i','o','i',B('i3'),'snow',.9),('i','x','n',B('i4'),'fold',.7),('i','m','i',B('i5',-.1),'cut',0.),
 ('j','x','j',0.,'split',.8),('k','x','p',0.,'tvon2',.6),('k','r','k',B('k2'),'glass',.7),('k','x','p',B('k4',-.1),'cut',0.),('l','x','l',0.,'rewind',.6),('l','o','l',B('l3'),'dissolve',1.4)]
CUT=[(OFF[k]+a,n,s,OFF[k],h,d) for k,n,s,a,h,d in CUT];STARTS=[c[0] for c in CUT]+[TOTAL]
def need():
    """frames every scene has to draw, with what the changes need on both sides"""
    N={}
    for i,c in enumerate(CUT):
        d0=c[5]/2 if i else 0;d1=CUT[i+1][5]/2 if i+1<len(CUT) else 0;a=max(0,math.floor((c[0]-d0-c[3])*FPS)-1);b=math.ceil((STARTS[i+1]+d1-c[3])*FPS)+2;N.setdefault((c[1],c[2]),[]).append((a,b))
    return N
def wants(n):
    """(cut, picture number) that film picture n needs"""
    t=n/FPS;i=max(q for q,c in enumerate(CUT) if c[0]<=t+1e-6);L=[i]
    if i+1<len(CUT) and t>=CUT[i+1][0]-CUT[i+1][5]/2: L.append(i+1)
    if i and t<CUT[i][0]+CUT[i][5]/2: L.append(i-1)
    return [(CUT[q],max(0,int(round((t-CUT[q][3])*FPS)))) for q in L]
ez=lambda q:q*q*(3-2*q);cl=lambda q:min(1.,max(0.,q));eo=lambda q,p=3:1-(1-cl(q))**p
def pic(i,t):
    """the drawn picture of cut i at film time t"""
    c=CUT[i];n=max(0,int(round((t-c[3])*FPS)));p=FR/f'{c[1]}_{c[2]}'/f'{n:05d}.{EXT}';q=p
    k=0
    while not q.exists() and k<14: k+=1;q=p.with_name(f'{max(0,n-k):05d}.{EXT}')
    a=cv2.imread(str(q)) if q.exists() else None
    if a is None: a=np.full((HH,W,3),(40,24,24),np.uint8);cv2.putText(a,f'{c[1]}_{c[2]} {n/FPS:.1f}',(60,120),0,2,(200,200,200),4)
    if a.shape[1]!=W: a=cv2.resize(a,(W,HH),interpolation=cv2.INTER_CUBIC if a.shape[1]<W else cv2.INTER_AREA)
    return a.astype(np.float32)/255
# ─── how one place becomes the next.  A → B, p 0…1
YY,XX=np.mgrid[0:HH,0:W].astype(np.float32);UX,UY=XX/W,YY/HH;RR=np.hypot(XX-W/2,YY-HH/2)/math.hypot(W/2,HH/2)
_r=np.random.default_rng(7)
def field(s,seed):
    r=np.random.default_rng(seed);f=np.zeros((HH,W),np.float32);a=1.;t=0
    for k in range(4): g=r.random((max(2,int(s*2**k*HH/W)+2),int(s*2**k)+2)).astype(np.float32);f+=a*cv2.resize(g,(W,HH),interpolation=cv2.INTER_CUBIC);t+=a;a*=.5
    f/=t;return (f-f.min())/(f.max()-f.min())
_F={}
def fld(s,k): return _F.setdefault((s,k),field(s,k))
mix=lambda A,B,m:A*(1-m[...,None])+B*m[...,None]
st=lambda x,w:np.clip(x/w+.5,0,1)
def hblur(a,n): n=int(n)|1;return a if n<3 else cv2.blur(a,(n,1))
def vblur(a,n): n=int(n)|1;return a if n<3 else cv2.blur(a,(1,n))
def zoomed(a,s,cx=.5,cy=.5): return cv2.warpAffine(a,np.float32([[s,0,(1-s)*cx*W],[0,s,(1-s)*cy*HH]]),(W,HH),borderMode=cv2.BORDER_REPLICATE)
rmp=lambda a,x,y,*k,**q:cv2.remap(a,x.astype(np.float32),y.astype(np.float32),*k,**q)
def T_(k,A,B,p):
    e=ez(p)
    if k=='fade': return B*e
    if k=='black': return A*max(0,1-2.2*p) if p<.5 else B*cl((p-.5)*2.2)
    if k=='dip': g=lambda a,q:cv2.GaussianBlur(a,(0,0),1+18*q)*(1-q) if q>.02 else a;return g(A,ez(cl(p*2))) if p<.5 else g(B,ez(cl(2-2*p)))
    if k=='dissolve': l=cv2.GaussianBlur(A,(0,0),6).max(-1);return mix(A,B,np.clip(p*2.2-l*1.2+.0,0,1)**1.3 if p<1 else np.ones_like(l))
    if k=='pass':                                                            # something dark passes close to the lens
        x=-.40+1.90*e;w=.33;o=np.clip((w-np.abs(UX+.12*UY-x))/.06,0,1);r=mix(A,B,(UX+.12*UY<x).astype(np.float32));return r*(1-o[...,None])+.006*o[...,None]
    if k in('iris','iris2'):                                                 # an eye closes, another one opens
        q=1-ez(cl(p*2)) if p<.5 else ez(cl(p*2-1));a=A if p<.5 else B;m=np.clip((np.abs(UY-.5)*2.0+(UX-.5)**2*1.6*(1 if k=='iris' else 0) if k=='iris' else RR*1.02)*-1+q*1.12,0,.08)/.08;return a*m[...,None]
    if k in('tvon','tvon2'):                                                 # the tube warms up: a line, a band, a picture
        if p<.42: q=p/.42;return hblur(A,1+60*q)*(1-q)
        q=(p-.42)/.58;h=max(.004,eo(q,4)*.5+.0);w=eo(q*3,2)*.5+.01;m=((np.abs(UY-.5)<h)&(np.abs(UX-.5)<w)).astype(np.float32);b=cv2.resize(B,(W,max(2,int(HH*2*h))));y=(HH-b.shape[0])//2;c=np.zeros_like(B);c[y:y+b.shape[0]]=b;return (c+(1-q)**2*np.array([1.,.92,.80],np.float32))*m[...,None]
    if k=='tvoff':
        if p<.55:
            q=eo(p/.55,3);h=max(4,int(HH*(1-q*.994)));w=max(8,int(W*(1-ez(cl((p/.55-.6)/.4))*.98)));c=np.zeros_like(A);y,x=(HH-h)//2,(W-w)//2;c[y:y+h,x:x+w]=np.minimum(1,cv2.resize(A,(w,h),interpolation=cv2.INTER_AREA)*(1+2.5*q)+.55*q*q);return cv2.GaussianBlur(c,(0,0),1+3*q)
        return B*ez(cl((p-.62)/.38))
    if k=='loaded':                                                          # the picture arrives in squares, as the game loads its land
        n=12;gy,gx=(YY//(W/n)).astype(int),(XX//(W/n)).astype(int);d=np.hypot(gx-n/2+.5,gy-3.)/8+.18*_r.permutation(400).reshape(20,20)[gy%20,gx%20]/400*0;m=np.clip((p*1.35-d)/.12,0,1);fx=(XX%(W/n))/(W/n);fy=(YY%(W/n))/(W/n);ed=((np.minimum(np.minimum(fx,1-fx),np.minimum(fy,1-fy))<.012)*(m>0)*(m<1)).astype(np.float32);return mix(A*(1-.6*cl(p*2)),B,(m>.5).astype(np.float32))+ed[...,None]*np.array([.75,.6,.4],np.float32)
    if k in('tilt','slide'):                                                 # the camera swings down (or away) and stops somewhere else
        v=math.sin(p*PI_)**1.2;q=e
        if k=='tilt': s=int(q*HH);c=np.concatenate([A[s:],B[:s]],0);return vblur(c,1+170*v)
        s=int(q*W);c=np.concatenate([A[:,s:],B[:,:s]],1);return hblur(c,1+90*v)*(1-.0*v)
    if k=='whip': s=int(eo(p,3)*W) if p>.5 else int(ez(p*2)*W*.875*.5*2*.5*1.0);s=int(e*W);c=np.concatenate([B[:,W-s:],A[:,:W-s]],1) if s else A;return hblur(c,1+300*math.sin(p*PI_))
    if k=='blocks':
        n=30;s=W/n;gy,gx=(YY//s).astype(int),(XX//s).astype(int);r=np.random.default_rng(3).random((40,40)).astype(np.float32)[gy,gx];m=(p*1.5-.25-r*.55-(1-UY)*.45>0).astype(np.float32) if p<1 else np.ones_like(UX);g=((p*1.5-.25-r*.55-(1-UY)*.45>-.05)&(m==0)).astype(np.float32);return mix(A*(1-.55*g[...,None]),B,m)
    if k=='burn':                                                            # paper burns from the middle: the nether behind it
        f=fld(7,2)*.62+RR*.38;q=p*1.25-.10;m=np.clip((q-f)/.012,0,1);g=np.exp(-np.maximum(0,f-q)/.028)*(f>q);ch=np.clip((f-q)/.10,0,1);return mix(A*(.10+.90*ch[...,None]),B,m)+(g*(1-m))[...,None]*np.array([.10,.38,1.25],np.float32)*(1 if p<.97 else 0)
    if k=='ink': f=fld(5,4)*.7+np.clip(np.hypot(UX-.42,(UY-.55)*.56)*1.1,0,1)*.5;f=f/f.max();q=p*1.2-.08;m=np.clip((q-f)/.05,0,1);return mix(A*(1-.75*np.clip((q-f+.10)/.10,0,1))[...,None] if 0 else A*(1-.7*np.clip((q-f+.12)/.12,0,1)[...,None]),B,m)
    if k=='window':                                                          # one block opens and the whole land is behind it
        q=e**1.7;h=.03+1.3*q;ax,ay=np.abs(UX-.5)*W/HH,np.abs(UY-.5);m=((ax<h*.9)&(ay<h*.9)).astype(np.float32);l=((ax<h*.9+.012)&(ay<h*.9+.012)&(m==0)).astype(np.float32);z=zoomed(B,.72+.28*q) if q<.98 else B;return mix(zoomed(A,1+.9*q),B if p>.6 else z,m)*(1-l[...,None])+l[...,None]*np.array([.62,.85,1.],np.float32)*(1-q)
    if k=='lines': n=36;j=(YY//(HH/n)).astype(int);r=np.random.default_rng(5).random(64).astype(np.float32);d=(r[j%64]*.45);q=np.clip((p-d)/.5,0,1);q=q*q*(3-2*q);s=np.where(j%2,1,-1)*q*W;a=rmp(A,XX+s,YY,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(9,9,9));b=rmp(B,XX+s-np.where(j%2,1,-1)*W,YY,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0));v=(((XX+s)<0)|((XX+s)>=W-1)).astype(np.float32);return mix(a,b,v)
    if k=='nightfall': m=np.clip((e*1.5-UY)/.5,0,1);n=np.array([.34,.17,.07],np.float32);d=A*(1-m[...,None])+A*n*m[...,None];return d*(1-ez(cl(p*2-1)))+B*ez(cl(p*2-1))
    if k=='shutter':
        n=9;j=(XX//(W/n));f=(XX%(W/n))/(W/n);q=np.clip(p*1.6-j/n*.6,0,1);return mix(A*(1-.5*q[...,None]),B,(f<q).astype(np.float32))
    if k=='snow': f=fld(9,8)*.55+(1-UY)*.45;w=np.clip((p*2.4-f)/.12,0,1)*np.clip((f+1.2-p*2.3)/.12,0,1);return mix(A if p<.5 else B,np.full_like(A,.93),w)
    if k=='fold':                                                            # a page is turned
        x=1-e;m=(UX>x).astype(np.float32);sh=np.exp(-np.abs(UX-x)/.05)*.65*math.sin(p*PI_);lift=np.clip((UX-x)/.10,0,1);curl=((UX<x)&(UX>x-.16*math.sin(p*PI_))).astype(np.float32);sq=np.clip((x-UX)/.16,0,1);a=A*(1-sh[...,None]);pg=np.array([.74,.82,.87],np.float32)*(.55+.45*sq[...,None]);return mix(mix(a,pg,curl),B*(1-.55*(1-lift[...,None])*math.sin(p*PI_)),m)
    if k=='zoom': return cv2.GaussianBlur(zoomed(A,1+3.2*ez(p*2)**1.5),(0,0),.5+7*p) if p<.5 else cv2.GaussianBlur(zoomed(B,1+.35*(1-eo(p*2-1))),(0,0),.5+7*(1-p))
    if k=='split': s=int(e*HH*.5+.5);c=B.copy();h=HH//2;c[:h-s]=A[s:h];c[h+s:]=A[h:HH-s];return c if s<h else B
    if k=='glass':                                                           # out of the television, into the mine
        q=eo(p,2);a=zoomed(A,1+1.6*q);l=.5+.5*np.sin(YY*1.4);return mix(a*(1-.25*l[...,None]*(1-p)),zoomed(B,1.12-.12*q)*(1-.3*l[...,None]*(1-p)),np.full_like(UX,ez(cl(p*1.6-.3))))
    if k=='tear':
        f=(fld(26,6)-.5)*.10+(fld(90,7)-.5)*.02;y=-.15+1.3*e;d=UX*.35+UY*.80+f-y*1.12;m=(d<0).astype(np.float32);w=((d>=0)&(d<.022)).astype(np.float32);sh=np.exp(-np.maximum(0,d-.022)/.03)*.55*(d>=0);return mix(mix(A*(1-sh[...,None]),np.full_like(A,.86),w),B,m)
    if k=='rewind':
        j=np.sin(YY*.021+p*40)*.5+np.sin(YY*.13+p*90)*.25;a=(A if p<.5 else B);v=math.sin(p*PI_);r=rmp(a,XX+j*110*v,(YY+HH*(3*p if p<.5 else 3*(p-1)))%HH,cv2.INTER_LINEAR);n=(np.random.default_rng(int(p*99)).random((HH//3,W//3)).astype(np.float32));n=cv2.resize(n,(W,HH),interpolation=cv2.INTER_NEAREST);b=(np.abs((UY+p*2)%1-.5)<.06*v)[...,None];return r*(1-.35*v)+n[...,None]*(.20*v+.5*v*b)
    raise KeyError(k)
PI_=math.pi
# ─── words
def F(n,s): return ImageFont.truetype(str(FT/f'{n}.ttf'),int(s))
_W={}
def mask(s,font,size,x,y,a='l',sp=0):
    """white words on nothing, 0…1.  x, y in thousandths of the height, from the left or centred"""
    k=(s,font,size,x,y,a,sp)
    if k not in _W:
        if len(_W)>40: _W.clear()
        i=Image.new('L',(W,HH));d=ImageDraw.Draw(i);f=F(font,size*HH/1000);w=sum(f.getlength(c)+sp for c in s)-sp if sp else f.getlength(s);X=x*HH/1000-(w/2 if a=='m' else w if a=='r' else 0);Y=y*HH/1000
        if sp:
            for c in s: d.text((X,Y),c,font=f,fill=255,anchor='ls');X+=f.getlength(c)+sp
        else: d.text((X,Y),s,font=f,fill=255,anchor='ls')
        _W[k]=np.asarray(i).astype(np.float32)/255
    return _W[k]
def put(a,m,how,q,c=(1.,1.,1.)):
    """how the word sits in the picture.  q = how much of it is there"""
    c=np.array(c[::-1],np.float32);m=(m*q)[...,None]
    if how=='light': g=cv2.GaussianBlur(m[...,0],(0,0),16)[...,None]+.6*cv2.GaussianBlur(m[...,0],(0,0),50)[...,None];return 1-(1-np.clip(a,0,1))*(1-np.clip(m*c+g*c*.42,0,1))
    if how=='over': b=np.clip(a,0,1);o=np.where(b<.5,2*b*c,1-2*(1-b)*(1-c));o=o*.25+b*.05+.72*c;return a*(1-m)+o*m
    if how=='invert': return a*(1-m)+(1-np.clip(a,0,1))*m
    if how=='soft': b=np.clip(a,0,1);return a*(1-m*.88)+c*m*.88
    return a*(1-m)+c*m
def num(q,n): return f'{int(round(n*eo(q,3))):,}'
def words():
    """film time in, out, painter(a,t,q_in,q_out)"""
    L=[];C=W/HH*500;g=lambda k,t:OFF[k]+t
    def add(a,b,f,i=.35,o=.35): L.append((a,b,i,o,f))
    a0=g('a',at('a3','fifteen',0,-.1));add(a0,g('a',S_('a4',-.55)),lambda a,t,q:put(a,mask(num((t-a0)/3.2,15000),'archivo-black-400',150,C,885,'m'),'light',q,(1.,.80,.52)))
    h=g('a',at('a4','This',0,0.)+1.75);add(h,g('a',END['a']-.45),lambda a,t,q:put(a,mask('HOW 15,000 HIDDEN BASES WERE FOUND','oswald-500',44,C,800,'m',7),'plain',q,(1.,.93,.82)),.5,.3)
    add(g('c',at('c3','name',0,.0)) if any('name' in w[0].lower() for w in _J['c3']['w']) else g('c',S_('c3',2.)),g('c',END['c']-.7),lambda a,t,q:put(a,mask('no comment → Nocom'.replace('→','='),'special-elite-400',74,C,880,'m'),'light',q),.4,.4)
    d3=g('d',at('d3','twelve',0,-.15));add(d3,g('d',S_('d4',-.1)),lambda a,t,q:put(a,mask('12 YEARS','anton-400',210,90,900),'plain',q,(.96,.93,.86)),.12,.25)
    d5=g('d',at('d5','five',0,-.1));add(d5,g('d',END['d']-.5),lambda a,t,q:put(a,mask('500 PER SECOND','oswald-600',110,C,150+0,'m',4),'soft',q,(1.,.90,.74)),.3,.3)
    e5=g('e',at('e5','Monte',0,-.1));add(e5,g('e',S_('e6',-.45)),lambda a,t,q:put(a,mask('Monte Carlo localization'[:max(1,int((t-e5)*22))],'jetbrains-mono-600',62,90,900),'light',q,(.62,.86,1.)),.15,.3)
    g6=g('g',S_('g6',.2));add(g6,g('g',END['g']-.3),lambda a,t,q:put(a,mask(num((t-g6)/2.4,13500000000),'archivo-black-400',150,C,560,'m'),'over',q),.3,.25)
    h2=g('h',at('h2','two',0,-.2));add(h2,g('h',S_('h3',1.2)),lambda a,t,q:put(a,mask('200 MILLION ITEMS','anton-400',150,C*2-90,900,'r'),'soft',q,(1.,.88,.62)),.3,.35)
    i5=g('i',S_('i5',.2));add(i5,g('i',at('i5','stops',0,.8)),lambda a,t,q:put(a,mask('15 JULY 2021','oswald-600',120,C,890,'m',6),'light',q,(.80,.90,1.)),.35,.6)
    return L
_WL=None
def grade(a,t,n):
    """bloom, a breath of vignette, fine grain"""
    s=cv2.resize(a,(W//4,HH//4),interpolation=cv2.INTER_AREA);b=np.clip(s-.72,0,None);b=cv2.GaussianBlur(b,(0,0),5)*.8+cv2.GaussianBlur(b,(0,0),22)*.8;a=a+cv2.resize(b,(W,HH))*.55
    a=a*(1-.20*np.clip(RR-.35,0,1)**1.6)[...,None];g=np.random.default_rng(n%97).normal(0,1,(HH//2,W//2)).astype(np.float32);return a+cv2.resize(g,(W,HH))[...,None]*.010
def frame(n):
    global _WL
    t=n/FPS;i=max(k for k,c in enumerate(CUT) if c[0]<=t+1e-6)
    j=i+1 if i+1<len(CUT) and t>=CUT[i+1][0]-CUT[i+1][5]/2 else i if i and t<CUT[i][0]+CUT[i][5]/2 else 0
    if j: d=CUT[j][5];p=cl((t-CUT[j][0]+d/2)/d);a=T_(CUT[j][4],pic(j-1,t),pic(j,t),p)
    else: a=pic(i,t);d=CUT[0][5];a=T_('fade',a,a,cl(t/d)) if t<d else a
    a=np.nan_to_num(a.astype(np.float32));a=grade(a,t,n)
    if _WL is None: _WL=words()
    for x,y,qi,qo,f in _WL:
        if x<=t<y: a=f(a,t,ez(cl((t-x)/qi))*ez(cl((y-t)/qo)))
    if t>TOTAL-1.4: a=a*(1-ez(cl((t-TOTAL+1.4)/1.3)))
    return (np.clip(a,0,1)*255+.5).astype(np.uint8)
def make(a,b,out_,enc=('-c:v','libx264','-preset','medium','-crf','17')):
    p=subprocess.Popen([shutil.which('ffmpeg'),'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{HH}','-r',str(FPS),'-i','-',*enc,'-pix_fmt','yuv420p',str(out_)],stdin=subprocess.PIPE)
    for n in range(a,b): p.stdin.write(frame(n).tobytes())
    p.stdin.close();assert p.wait()==0
if __name__=='__main__':
    m=sys.argv[1]
    if m=='plan':
        s=0
        for k,v in need().items(): n=sum(b-a for a,b in v);s+=n;print(k,v,n)
        print('film',round(TOTAL,1),'s,',s,'pictures')
    elif m=='frame': cv2.imwrite(sys.argv[3],frame(int(float(sys.argv[2])*FPS)))
    else: make(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
