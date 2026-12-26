"""short.py sheet ID OUT [n] | work ID i n | join ID | stills ID OUT t…      one story → a vertical film, cut on the spoken words"""
import sys,json,subprocess as sp,os,importlib,math;from vox import *;from lines import L,IDS;from PIL import ImageDraw,ImageFont,ImageFilter
FPS=30;SR=48000;FO=H.parent/'intro/assets/fonts';J=json.loads((H/'out/vo/words.json').read_text()) if (H/'out/vo/words.json').exists() else {}
GAP=.30;LEAD=.12;TAIL=1.15
class Time:
    def __init__(s,k,gaps={}):
        s.k=k;s.id=[i for i,_ in L if i.startswith(k)];s.tx=dict(L);s.t0={};t=LEAD
        for i in s.id: s.t0[i]=t;t+=(J[i]['d'] if i in J else len(s.tx[i].split())/2.6)+gaps.get(i,GAP)
        s.end=t-gaps.get(s.id[-1],GAP)+TAIL;s.words=[]
        for i in s.id:                                                         # what is written, timed by what was heard
            ws=s.tx[i].split();h=J[i]['w'] if i in J else [(w,k_/2.6,(k_+.8)/2.6) for k_,w in enumerate(ws)];n=len(ws);cl=lambda w:''.join(c for c in w.lower() if c.isalnum());import difflib
            m={};a=[cl(w) for w in ws];b=[cl(w[0]) for w in h]
            for x in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks():
                for q in range(x.size): m[x.a+q]=(h[x.b+q][1],h[x.b+q][2])
            m[-1]=(0,0);m[n]=(J[i]['d'] if i in J else n/2.6,)*2;ks=sorted(m)
            for p,q in zip(ks,ks[1:]):
                for r in range(p+1,q): u=(m[q][0]-m[p][1])/(q-p-1);m[r]=(m[p][1]+u*(r-p-1),m[p][1]+u*(r-p))
            s.words+=[(i,w,s.t0[i]+m[r][0],s.t0[i]+m[r][1]) for r,w in enumerate(ws)]
    def at(s,i,w=None,o=0.,nth=0):
        i=s.k+str(i)
        if w is None: return s.t0[i]+o
        q=[x for x in s.words if x[0]==i and x[1].lower().strip('.,').startswith(w.lower())];x_=[x for x in s.words if x[0]==i and x[1].strip('.,')==w];q=x_ if len(x_)>nth else q;return q[nth][2]+o
def font(n,z): return ImageFont.truetype(str(FO/n),z)
_c={}
def text(lines,f,z,c=(255,255,255),sp_=1.05,al='c',tr=0):
    """clean lettering, one colour → rgba"""
    k=(tuple(lines),f,z,c,sp_,al,tr)
    if k in _c: return _c[k]
    F=font(f,z);wd=lambda s:sum(F.getlength(q)+tr for q in s)-tr if tr else F.getlength(s);w=int(max(wd(l) for l in lines))+24;h=int(z*sp_*len(lines)+z*.45);i=Image.new('L',(w,h),0);d=ImageDraw.Draw(i)
    for n,l in enumerate(lines):
        x=12+((w-24-wd(l))/2 if al=='c' else 0);y=int(n*z*sp_+z*.08)
        if tr:
            for q in l: d.text((x,y),q,fill=255,font=F);x+=F.getlength(q)+tr
        else: d.text((x,y),l,fill=255,font=F)
    a=np.zeros((h,w,4),np.float32);a[...,:3]=c;a[...,3]=np.asarray(i,np.float32)/255;_c[k]=a;return a
def over(im,a,x,y,op=1.,clip=None):
    h,w=a.shape[:2];x,y=int(round(x)),int(round(y));x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(HH,y+h)
    if clip: y1=min(y1,clip)
    if x1<=x0 or y1<=y0 or op<=0: return
    p=a[y0-y:y1-y,x0-x:x1-x];m=p[...,3:]*op;q=im[y0:y1,x0:x1];q*=1-m;q+=p[...,:3]*m
yy,xx=np.mgrid[0:HH,0:W].astype(np.float32);VIG=(1-.34*np.clip(np.hypot((xx/W-.5)*1.05,(yy/HH-.5)*1.25)-.22,0,1)**1.4*1.7)[...,None];BAND=(1-.40*np.exp(-((yy/HH-.715)/.085)**2))[...,None];TOPB=(1-.42*np.exp(-((yy/HH-.20)/.12)**2))[...,None]
GRAIN=[cv2.resize(np.random.default_rng(i).normal(0,1,(960,540)).astype(np.float32),(W,HH))[...,None]*3.0 for i in range(5)]
def develop(a,z,s,n):
    """film finish: focus, glow, tone, colour"""
    f=s.get('focus')
    if f and z is not None:
        d,k=f;c=np.clip(np.abs(1/np.maximum(z,.05)-1/d)*k,0,1).astype(np.float32);sm=cv2.resize(a,(W//2,HH//2),interpolation=cv2.INTER_AREA);b1=cv2.resize(cv2.GaussianBlur(np.minimum(sm,6),(0,0),4),(W,HH));b2=cv2.resize(cv2.GaussianBlur(cv2.resize(np.minimum(sm,8),(W//4,HH//4),interpolation=cv2.INTER_AREA),(0,0),5),(W,HH));c=cv2.GaussianBlur(cv2.resize(cv2.dilate(cv2.resize(c,(W//4,HH//4)),np.ones((3,3))),(W,HH)),(0,0),3)[...,None]
        a=a*np.clip(1-c*2,0,1)+b1*(1-np.abs(np.clip(c*2,0,2)-1))+b2*np.clip(c*2-1,0,1)
    g=cv2.resize(a,(W//8,HH//8),interpolation=cv2.INTER_AREA);lu=g.max(2,keepdims=True)*.4+g.mean(2,keepdims=True)*.6;g=g*np.clip((lu-1.0)/np.maximum(lu,.01),0,1);g=np.minimum(g,3);g=cv2.GaussianBlur(g,(0,0),5)*.5+cv2.GaussianBlur(g,(0,0),16)*.5;a=a+cv2.resize(g,(W,HH))*s.get('glow',.40)
    a=a*s.get('ex',.92);a=(a*(2.51*a+.03))/(a*(2.43*a+.59)+.14);a=np.clip(a,0,1)**(1/2.2);sat=s.get('sat',.94);l=a.mean(2,keepdims=True);a=l+(a-l)*sat;a=a*np.array(s.get('tone',(1,1,1)),np.float32);return np.clip(a*VIG,0,1)*255
# ways from one shot to the next, a and b are pictures 0…255
def blurx(a,k,ax):
    k=int(k)
    if k<3: return a
    s=cv2.resize(a,(W//2,HH//2));s=cv2.blur(s,(k//2+1,1) if ax==0 else (1,k//2+1));return cv2.resize(s,(W,HH))
def shift(a,b,u,ax,sg):
    q=u*u*(3-2*u);n=(W,HH)[ax];o=int(q*n);v=6*u*(1-u)*.25*n*.55;x=np.empty_like(a)
    if ax==0:
        if sg>0: x[:,:n-o]=a[:,o:];x[:,n-o:]=b[:,:o]
        else: x[:,o:]=a[:,:n-o];x[:,:o]=b[:,n-o:]
    elif sg>0: x[:n-o]=a[o:];x[n-o:]=b[:o]
    else: x[o:]=a[:n-o];x[:o]=b[n-o:]
    return blurx(x,v,ax)
_r=np.random.default_rng(4);ORD=_r.random((16,9)).astype(np.float32);ORD=ORD*.55+np.linspace(.45,0,16)[:,None]
CR=[np.array(Image.open(MC/f'block/destroy_stage_{i}.png').convert('RGBA').resize((W,W),0)).astype(np.float32) for i in range(10)]
def trans(nm,a,b,u,n=0):
    if nm=='right': return shift(a,b,u,0,1)
    if nm=='left': return shift(a,b,u,0,-1)
    if nm=='down': return shift(a,b,u,1,1)
    if nm=='up': return shift(a,b,u,1,-1)
    if nm=='blocks':                                                           # the new picture is placed block by block
        m=cv2.resize((ORD<u*1.02).astype(np.float32),(W,HH),interpolation=0)[...,None];e=cv2.resize(((ORD<u*1.02)&(ORD>u*1.02-.10)).astype(np.float32),(W,HH),interpolation=0)[...,None];return a*(1-m)+(b*(1-e*.35))*m
    if nm=='mosaic':
        k=int(2+58*math.sin(math.pi*u));c=a if u<.5 else b;return cv2.resize(cv2.resize(c,(max(1,W//k),max(1,HH//k)),interpolation=cv2.INTER_AREA),(W,HH),interpolation=0) if k>2 else c
    if nm=='break':                                                            # the picture is mined
        if u<.72:
            i=min(9,int(u/.72*10));c=np.zeros((HH,W,4),np.float32);c[:]=np.tile(CR[i],(2,1,1))[120:120+HH];m=c[...,3:]/255*.75;return a*(1-m)+c[...,:3]*.25*m
        v=(u-.72)/.28;o=np.array(b);r=np.random.default_rng(7);s=W//4
        for y in range(0,HH,s):
            for x in range(0,W,s):
                dx,dy=(x+s/2-W/2)*.9*v,(y+s/2-HH/2)*.5*v+1500*v*v+r.normal(0,60)*v;q=a[y:y+s,x:x+s];k=max(2,int(s*(1-v*.8)));q=cv2.resize(q,(k,max(2,int(q.shape[0]*k/s))));X_,Y_=int(x+dx+(s-k)/2),int(y+dy);x0,y0=max(0,X_),max(0,Y_);x1,y1=min(W,X_+k),min(HH,Y_+q.shape[0])
                if x1>x0 and y1>y0: o[y0:y1,x0:x1]=q[y0-Y_:y1-Y_,x0-X_:x1-X_]
        return o
    if nm=='tv':                                                               # an old set is switched off, the next channel comes on
        if u<.45:
            v=u/.45;h=max(3,int(HH*(1-ss(0,.8,v))));w=max(3,int(W*(1-ss(.65,1,v))));o=np.zeros_like(a);q=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)*(1+v*1.5);y,x=(HH-h)//2,(W-w)//2;o[y:y+h,x:x+w]=np.minimum(q,255);return o
        v=(u-.45)/.55;g=cv2.resize(np.random.default_rng(n).random((240,135)).astype(np.float32),(W,HH),interpolation=0)[...,None]*170;return g*(1-ss(0,1,v))+b*ss(0,1,v)
    if nm=='fade': return a*(1-u)+b*u
    if nm=='black': return a*(1-ss(0,.45,u)) if u<.5 else b*ss(.5,1,u)
    if nm=='white': return a+(255-a)*ss(0,.25,u) if u<.25 else 255+(b-255)*ss(.25,1,u)
    if nm=='roll':                                                             # the head turns over sideways
        q=ss(0,1,u);c,g=(a,1) if q<.5 else (b,-1);v=q if q<.5 else 1-q;M=cv2.getRotationMatrix2D((W/2,HH/2),-g*v*90,1+v*1.6);return blurx(cv2.warpAffine(c.astype(np.float32),M,(W,HH),borderMode=cv2.BORDER_REFLECT),30*v,0)
    if nm=='page':                                                             # a sheet is drawn away to the left
        q=ss(0,1,u);x=int(W*(1-q)*1.12);o=np.array(b);k=min(W,x);w=int(150*math.sin(math.pi*min(1,q*1.05)))+2;o[:,:max(0,k-w)]=a[:,:max(0,k-w)]
        if k>0 and k-w<W:
            x0=max(0,k-w);r=np.linspace(0,1,k-x0)[None,:,None];s=a[:,max(0,x0-(k-x0)):x0][:,::-1];s=cv2.resize(s,(k-x0,HH)) if s.shape[1] else np.full((HH,k-x0,3),200,np.float32);o[:,x0:k]=(s*.25+np.array([225,218,200])*.75)*(1-.45*np.abs(r-.35))
            if k<W: e=min(W,k+90);o[:,k:e]*=np.linspace(.45,1,90)[None,:e-k,None]
        return o
    raise KeyError(nm)
class Film:
    def __init__(s,k,eng=True):
        s.k=k;s.m=importlib.import_module('s_'+k);s.T=Time(k,getattr(s.m,'GAPS',{}));s.e=Eng() if eng else None;s.S=s.m.story(s.e,s.T);s.N=int(s.T.end*FPS);s.wc={}
        s.st=s.m.STYLE;s.G=[];g=[]
        for i,w in enumerate(s.T.words):
            g.append(w);nx=s.T.words[i+1] if i+1<len(s.T.words) else None;n=len(' '.join(x[1] for x in g))
            if nx is None or not(w[1][-1]==',' and nx[1][0].isdigit()) and w[1][-1] in '.,?!' and not (w[1][-1]==',' and n<9 and nx[2]-w[3]<.25) or n+len(nx[1])>s.st.get('len',18): s.G.append(g);g=[]
    def shot(s,k,t,n):
        t0,fn=s.S[k][:2];t1=s.S[k+1][0] if k+1<len(s.S) else s.T.end;q=fn(t-t0,t1-t0,t)
        if isinstance(q,np.ndarray): return q.astype(np.float32)
        w=q['w'];e=s.e
        if id(w) not in s.wc: e.world(w);s.wc[id(w)]=(w,e.static)
        e.static=s.wc[id(w)][1];e.cur=w;c=list(q['cam']);sh=q.get('sway',.03);c[1]=tuple(np.asarray(c[1],float)+sh*np.array([math.sin(t*1.1)+.5*math.sin(t*2.3+1),.7*math.sin(t*1.4+2),0]));e.wantz='focus' in q
        a,z=e.frame(c,q.get('look','day'),q.get('ents',()),q.get('pics',()),q.get('lights',()),t,q.get('shad',50.),q.get('over'),q.get('lamp'));im=develop(a.astype(np.float32),z,q,n)
        if 'fx' in q: im=q['fx'](im.astype(np.float32))
        return im.astype(np.float32)
    def frame(s,n):
        t=(n+.5)/FPS;k=max(i for i,x in enumerate(s.S) if x[0]<=t);tr=s.S[k][2] if len(s.S[k])>2 else None;im=s.shot(k,t,n)
        if tr and k and t-s.S[k][0]<tr[1]: im=trans(tr[0],s.shot(k-1,t,n),im,clamp((t-s.S[k][0])/tr[1]),n)
        im=np.nan_to_num(np.array(im,np.float32));s.words(im,t);im+=GRAIN[(n*7)%5];return np.clip(im,0,255).astype(np.uint8)
    def words(s,im,t):
        st=s.st;hk=st.get('hook') or ([],0,-9);u=eo(.10,.55,t);v=ss(hk[2],hk[2]+.22,t)
        if t<hk[2]+.25:
            im*=1+(TOPB-1)*u*(1-v);y=st.get('hy',250)
            for j,l in enumerate(hk[0]):
                a=text([l],st['hf'],hk[1][j] if isinstance(hk[1],(list,tuple)) else hk[1],st.get('hc',(255,255,255)),tr=st.get('htr',0));q=eo(.06+.09*j,.50+.09*j,t);z=hk[1][j] if isinstance(hk[1],(list,tuple)) else hk[1]
                b=a[:int(a.shape[0])];dy=(1-q)*z*.9;h=int(a.shape[0]-dy)
                if h>2: over(im,b[:h],(W-a.shape[1])/2,y+dy,(1-v)*min(1,q*1.5))
                y+=z*1.08
        for g in s.G:
            a=g[0][2]-.06;b=g[-1][3]+.18;k=s.G.index(g)
            if k+1<len(s.G): b=min(max(b,s.G[k+1][0][2]-.06 if s.G[k+1][0][2]-b<.35 else b),s.G[k+1][0][2]-.06)
            if a<=t<b:
                w=' '.join(x[1] for x in g).rstrip(',.');w=w.upper() if st.get('up') else w;z=st.get('cz',66);A=text([w],st['cf'],z,st.get('cc',(255,255,255)),tr=st.get('ctr',0))
                if A.shape[1]>W-150: A=text([w],st['cf'],int(z*(W-150)/A.shape[1]),st.get('cc',(255,255,255)),tr=st.get('ctr',0))
                im*=BAND;q=eo(a,a+.14,t);over(im,A,(W-A.shape[1])/2,HH*.715-A.shape[0]/2+(1-q)*st.get('rise',14),q)
        for (a,b,ls,f,z,c,x,y) in getattr(s.m,'NOTES',lambda T:[])(s.T):            # facts: a date, a number, a name.  f may be a function of time
            if a<=t<b: A=text(ls(t) if callable(ls) else ls,f,z,c);q=eo(a,a+.3,t)*(1-ss(b-.2,b,t));im*=1-.50*q*np.exp(-((yy-y-A.shape[0]*.45)/(A.shape[0]*.95))**2)[...,None];over(im,A,(W-A.shape[1])/2 if x is None else x,y,q)
def audio(k):
    T=Time(k,getattr(importlib.import_module('s_'+k),'GAPS',{}));M=importlib.import_module('s_'+k).MUSIC;n=int(T.end*SR);load=lambda f,a=0,d=None:np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(a),*(['-t',str(d)] if d else []),'-i',str(f),'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
    v=np.zeros((n,2),np.float32)
    for i in T.id: x=load(H/f'out/vo/{i}.wav');p=int(T.t0[i]*SR);x=x[:n-p];v[p:p+len(x)]+=x
    m=np.zeros_like(v);f=M[0];f=H.parent/f'dream/assets/mus/{f}.mp3';x=load(f,M[1],T.end);m[:len(x)]=x[:n];m*=.115*M[2]/(np.percentile(np.sqrt((m[:n//4800*4800]**2).reshape(-1,4800,2).mean((1,2))),80)+1e-6)
    e=np.abs(v).max(1);w=960;z=np.array([e[i:i+w].max() for i in range(0,n,w)]);s=np.zeros(len(z));y=0.
    for i,q in enumerate(np.concatenate([z[6:],np.zeros(6)])): g=1. if q>.03 else 0.;y+=(g-y)*(.25 if g>y else .03);s[i]=y
    d=np.interp(np.arange(n),np.arange(len(z))*w,s);m*=(10**(-(8.5*d)/20)*.62)[:,None]
    for a,b in (M[3](T) if len(M)>3 else []): i,j=int(a*SR),int(b*SR);q=int(.04*SR);m[i:j]=0;m[max(0,i-q):i]*=np.linspace(1,0,i-max(0,i-q))[:,None];m[j:j+q]*=np.linspace(0,1,len(m[j:j+q]))[:,None]
    q=int(.9*SR);m[-q:]*=np.linspace(1,0,q)[:,None]**1.3;m[:480]*=np.linspace(0,1,480)[:,None];x=np.tanh((v+m)*1.05)/1.02;o=H/f'out/{k}.raw.wav';import scipy.io.wavfile as wf;wf.write(o,SR,(np.clip(x,-1,1)*32767).astype(np.int16));sp.run(['ffmpeg','-v','error','-y','-i',str(o),'-af','loudnorm=I=-14:TP=-1.2:LRA=11','-ar','48000',str(H/f'out/{k}.wav')],check=True);o.unlink()
if __name__=='__main__':
    c,k=sys.argv[1:3]
    if c in('sheet','stills'):
        F=Film(k);n=int(sys.argv[4]) if c=='sheet' and len(sys.argv)>4 else 18;ts=[float(x) for x in sys.argv[4:]] if c=='stills' else [(i+.5)/n*F.T.end for i in range(n)];I=[cv2.resize(F.frame(int(t*FPS)),(300,533) if c=='sheet' else (540,960),interpolation=cv2.INTER_AREA) for t in ts];cols=6 if c=='sheet' else 3
        for i,t in zip(I,ts): cv2.putText(i,'%.1f'%t,(6,20),0,.55,(255,255,0),1)
        I+=[np.zeros_like(I[0])]*(-len(I)%cols);cv2.imwrite(sys.argv[3],np.vstack([np.hstack(I[r:r+cols]) for r in range(0,len(I),cols)])[...,::-1],[1,86]);print(k,'%.1f s'%F.T.end)
    elif c=='work':
        i,n=map(int,sys.argv[3:5]);O=H/f'out/{k}';O.mkdir(exist_ok=True);F=None
        for p in range(i,10**6,n):
            f=O/f'{p:03d}.mp4';F=F or Film(k)
            if p*60>=F.N: break
            if f.exists(): continue
            q=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{HH}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-threads','1',str(f)+'.t.mp4'],stdin=sp.PIPE)
            for j in range(p*60,min(F.N,p*60+60)): q.stdin.write(F.frame(j).tobytes())
            q.stdin.close();q.wait();os.replace(str(f)+'.t.mp4',f)
    elif c=='join':
        F=sorted((H/f'out/{k}').glob('???.mp4'));N=-(-int(Time(k,getattr(importlib.import_module('s_'+k),'GAPS',{})).end*FPS)//60);assert len(F)==N,f'{k}: {len(F)} of {N} pieces';l=H/f'out/{k}.txt';l.write_text(''.join(f"file '{f}'\n" for f in F));audio(k);sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(l),'-i',str(H/f'out/{k}.wav'),'-c:v','libx264','-preset','veryfast','-crf','18','-maxrate','12M','-bufsize','20M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',str(H/f'out/{k}.mp4')],check=True);l.unlink();print(k,len(F),'pieces')
