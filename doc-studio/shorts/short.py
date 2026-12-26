"""a vertical clip out of the film.   short.py CLIP still OUT t…  |  short.py CLIP make
every shot is reframed by hand (KEYS: film time, centre x, part of the width that is shown); the rest of the tall screen is the same picture, out of focus"""
import sys,json,subprocess,numpy as np,cv2,skia,glob,re
from pathlib import Path
H=Path(__file__).parent;sys.path[:0]=[str(H.parent/'film'),str(H.parent/'dream'),str(H)]
import kit as K,brand
from scipy.signal import butter,sosfilt
from scipy.ndimage import uniform_filter1d
FPS=24;SR=48000;W,HT=1080,1920;INTRO=370;clamp=lambda x,a=0.,b=1.:min(b,max(a,x));out=lambda u,k=3:1-(1-clamp(u))**k;ss=lambda u:(lambda x:x*x*(3-2*x))(clamp(u))
VO=H.parent/'dream/assets/vo';CARD=3.2;NAME=brand.NAME
CLIPS={
 'uncut':dict(hook=['The cuts in Dream’s','“uncut” recording'],cut=[(0.,14.97),(24.10,36.75)],music=('emergent',116.,0.),
  keys=[(0,.62,.60),(1.9,.63,.60),(2.45,.64,.60),(2.72,.64,.60),(2.75,.50,.56),(3.4,.50,.58),(3.9,.53,.66),(4.35,.54,.66),(4.6,.45,.66),(5.0,.50,.62),(5.6,.52,.64),(6.0,.52,.80),(6.6,.505,.83),(7.25,.50,.83),(7.6,.55,.62),(8.4,.52,.58),(9.0,.47,.58),(9.5,.47,.56),(10.1,.50,.60),(10.6,.46,.64),(11.0,.42,.70),(11.6,.45,.72),(12.4,.52,.70),(12.9,.50,.64),(13.4,.49,.70),(15.4,.49,.70),
        (24.1,.51,.93),(30.59,.51,.93),(30.6,.50,.60),(31.2,.50,.60),(32.0,.40,.46),(32.8,.29,.40),(33.3,.28,.40),(34.1,.50,.40),(34.7,.50,.40),(35.5,.73,.40),(36.8,.74,.39)],src=[(24.6,36.75,'Data: Dart Spark’s team')]),
 'boat':dict(hook=['Dream’s boat clutch,','frame by frame'],h=860,cut=[(686.375,698.95),(703.50,724.05)],music=('the-vision',4.,0.),
  keys=[(686.3,.50,.46),(689.0,.50,.44),(689.9,.50,.50),(690.5,.49,.60),(691.1,.50,.76),(691.6,.51,.78),(693.8,.51,.78),(694.4,.50,.62),(696.0,.48,.48),(699.0,.48,.48),
        (703.4,.49,.56),(705.0,.49,.74),(706.4,.495,.92),(707.42,.50,1.),(707.43,.51,.48),(708.4,.51,.48),(709.6,.50,.80),(711.0,.50,.88),(712.17,.50,.98),(712.18,.51,.48),(713.3,.50,.48),(714.4,.51,.64),(715.4,.50,.80),(716.5,.50,.82),(718.19,.50,.86),(718.2,.46,.78),(720.0,.47,.86),(722.0,.49,.93),(724.1,.49,.95)],
  src=[(686.8,698.6,'Reconstruction')]),
}
for k in('uncut','boat'): CLIPS[k+'-yt']=dict(CLIPS[k],line=('Watch the full video','on this channel'))                    # on YouTube the channel is the one it is on
class Src:
    """the film, frame by frame: the intro, then whatever has been captured so far (best first)"""
    def __init__(s): s.c={}
    def at(s,n):
        o=H/f'out/open/{n}.png'                                                  # the first second of a clip, drawn without the change from the shot before it
        if o.exists(): return cv2.imread(str(o))
        if n<INTRO: f,k=H.parent/'intro/out/intro.mp4',n
        else:
            b=INTRO+(n-INTRO)//120*120;f=next((p for d in('full','hi','pv') for p in[H.parent/f'film3d/out/{d}/{b:06d}.mp4'] if p.exists()),None);k=n-b
            if f is None: return np.zeros((1080,1920,3),np.uint8)
        q=s.c.get(f)
        if q is None: s.c={f:[cv2.VideoCapture(str(f)),0]};q=s.c[f]
        if k<q[1] or k>q[1]+40: q[0].set(1,k);q[1]=k
        while q[1]<k: q[0].grab();q[1]+=1
        ok,im=q[0].read();q[1]+=1
        if not ok: return np.zeros((1080,1920,3),np.uint8)
        return im if im.shape[0]==1080 else cv2.resize(im,(1920,1080),interpolation=cv2.INTER_CUBIC)
class Clip:
    def __init__(s,name):
        s.name=name;s.q=CLIPS[name];s.S=[];t=0
        for a,b in s.q['cut']: s.S.append((t,a,b));t+=b-a
        s.body=t+.10;s.T=s.body+CARD;s.src=Src();D=json.load(open(H.parent/'film3d/out/words.json'));I=json.load(open(H.parent/'intro/assets/vo_words.json'));L=(H.parent/'intro/line.txt').read_text().split()
        ws=[(w[1]+.1,w[2]+.1,L[i]) for i,w in enumerate(I) if i<len(L)] if len(I)==len(L) else [(w[1]+.1,w[2]+.1,w[0]) for w in I]
        s.voice=D['voice'];ws+=[tuple(w) for w in D['words']];s.W=[(t+max(x,a+.03 if x<a-.05 else x)-a,t+min(y,b)-a,w) for t,a,b in s.S for x,y,w in ws if a-.05<=x<b-.05 or a-.35<=x<a and y>a+.1]   # a word marked early but heard after the cut counts too
        s.te=s.body+.25
        for t0,_,_ in s.S:                                                      # a sentence that starts on a cut starts with a capital
            k=next((i for i,w in enumerate(s.W) if w[0]>=t0-.06),None)
            if k is not None: w=s.W[k];s.W[k]=(w[0],w[1],w[2][:1].upper()+w[2][1:])
        s.G=[];g=[]                                                             # a few words at a time, broken where the speaker breaks
        for i,w in enumerate(s.W):
            g.append(w);nx=s.W[i+1] if i+1<len(s.W) else None;n=len(' '.join(x[2] for x in g))
            if nx is None or w[2][-1] in '.,?!' or nx[0]-w[1]>.35 or n+len(nx[2])>19: s.G.append(g);g=[]
        s.cx=[k[0] for k in s.q['keys']];s.cap=[];s.av=None
        for g in s.G: s.cap.append([K.word(w[2].strip('“”"') if 0 else w[2],'uib',72,.0) for w in g])
        s.hk=[K.word(l,'serif',84,.0) for l in s.q['hook']];y,x=np.mgrid[0:HT,0:W].astype(np.float32);s.vig=(1-.30*np.clip(np.abs(y/HT-.5)*2-.45,0,1)*1.6)[...,None]
    def film(s,t):
        for a_,a,b in reversed(s.S):
            if t>=a_-1e-6: return min(a+t-a_,b-.02)
    def view(s,tf):
        k=s.q['keys'];i=max(0,min(len(k)-2,int(np.searchsorted(s.cx,tf,'right'))-1));a,b=k[i],k[i+1];u=ss((tf-a[0])/max(1e-6,b[0]-a[0]));return a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u
    def text(s,o,m,x,y,a=1.):
        """white letters, nothing around them"""
        al,ox,oy,ad=m;h,w=al.shape;x,y=int(round(x+ox)),int(round(y+oy));x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+w),min(HT,y+h)
        if x1<=x0 or y1<=y0: return
        q=al[y0-y:y1-y,x0-x:x1-x,None]*a;o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-q)+np.float32([236,243,246])*q
    def frame(s,t):
        t_=min(t,s.body-.06);im=s.src.at(int(round(s.film(t_)*FPS)));cx,fw=s.view(s.film(t_));z=W/(fw*1920);R=1080 if s.film(t_)<15.4 else 1000;h=min(int(R*z),s.q.get('h',1300));w0=fw*1920;x0=clamp(cx*1920-w0/2,0,1920-w0);hh=h/z;y0=(R-hh)/2      # the film's own small credits lie below line 1000: they are set again, whole, further down
        f=cv2.warpAffine(im,np.float32([[z,0,-x0*z],[0,z,-y0*z]]),(W,h),flags=cv2.INTER_CUBIC if z>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        sm=cv2.resize(im,(192,108),interpolation=cv2.INTER_AREA);c=int(clamp(cx*192-34,0,192-68));bg=cv2.GaussianBlur(cv2.resize(sm[:,c:c+68],(270,480),interpolation=cv2.INTER_LINEAR),(0,0),13 if s.film(t_)<15.4 else 34);o=cv2.resize(bg,(W,HT),interpolation=cv2.INTER_LINEAR).astype(np.float32)*.42*s.vig
        Y=int(860-h/2);e=110 if s.film(t_)<15.4 else 44;m=np.ones(h,np.float32);r=np.linspace(0,1,e);m[:e]=r*r*(3-2*r);m[-e:]=m[:e][::-1];m=m[:,None,None];o[Y:Y+h]=o[Y:Y+h]*(1-m)+f*m
        end=clamp((t-s.body)/.45);
        if end>0:
            o=o*(1-ss(end))+np.float32([16,13,11])*ss(end);o=s.card(o,t-s.body)
        ha=clamp((t+.3)/.4)*(1-ss(end*1.3))
        if ha>0:
            for i,m_ in enumerate(s.hk): s.text(o,m_,(W-m_[3])/2,232+i*96,ha)
        for a,b,x in s.q.get('src',[]):
            tf=s.film(t_);q=clamp((tf-a)/.3)*clamp((b-tf)/.2)*(1-ss(end*1.3))
            if q>0: m_=K.word(x,'ui',32);s.text(o,m_,(W-m_[3])/2,1470,q*.75)
        for g,c in zip(s.G,s.cap):
            i=s.G.index(g);z0=g[0][0];z1=s.G[i+1][0][0] if i+1<len(s.G) else s.T;z1=min([z1,g[-1][1]+.7]+[q[0]+.045 for q in s.S[1:] if q[0]>z0+.1])
            if z0-.04<=t<z1-.045:
                sp=22;wd=sum(q[3] for q in c)+sp*(len(c)-1);x=(W-wd)/2;y=1405
                for w,q in zip(g,c):
                    u=out((t-w[0]+.05)/.16);u>0 and s.text(o,q,x,y+(1-u)*14,u);x+=q[3]+sp
        return np.clip(o,0,255).astype(np.uint8)
    def card(s,o,t):
        """plain: where the full video is, and a small logo"""
        if s.av is None: s.av=brand.badge(132);a_,b_=s.q.get('line',('Watch the full video on YouTube','@mccases'));s.nm=K.word(a_,'ui',54);s.l2=K.word(b_,'uib',78)
        u=ss(clamp((t-.10)/.45))
        if u>0: n=132;x,y=(W-n)//2,730;r=o[y:y+n,x:x+n];r[:]=r*(1-s.av[...,3:]/255*u)+s.av[...,:3]*u
        u=ss(clamp((t-.25)/.45));u>0 and (s.text(o,s.nm,(W-s.nm[3])/2,960,u),s.text(o,s.l2,(W-s.l2[3])/2,1056,u));return o
    def sound(s):
        N=int(s.T*SR);vo=np.zeros(N,np.float32);pcm=lambda f,a,b:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(f),'-ss',str(max(0,a)),'-t',str(b-a),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
        def lay(x,t):
            f=int(.012*SR);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f);i=int(t*SR);x=x[:N-i];vo[i:i+len(x)]+=x
        lv=lambda x:np.sqrt(np.mean(x[np.abs(x)>.02]**2)+1e-9)
        for t,a,b in s.S:
            if a<15: x=pcm(H.parent/'intro/assets/vo.mp3',a-.1,b-.1);lay(x*.12/lv(x),t+max(0,.1-a))
            for tv,k,p,q in s.voice:
                if a-.6<=tv<b-.05:
                    d=0.
                    if tv<a-.1: d=min(w[0] for w in s.W if w[0]>=t)-t+a-tv-.03           # the clip starts inside this sentence: from its first whole word, so that words and voice stay together
                    x=pcm(VO/f'{k}.mp3',p+d,min(q,p+b-tv));lay(x*.12/lv(x),max(t,t+tv+d-a))
        vo=sosfilt(butter(2,70/(SR/2),'high',output='sos'),vo).astype(np.float32);tr,off,db=s.q['music'];r=subprocess.run(['ffmpeg','-v','error','-ss',str(off),'-t',str(s.T),'-i',str(H.parent/f'dream/assets/mus/SB_{tr}.mp3'),'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout;mu=np.frombuffer(r,np.float32).reshape(-1,2)[:N].copy();mu=np.pad(mu,((0,N-len(mu)),(0,0)));mu*=.075/np.sqrt(np.mean(mu**2)+1e-9)*10**(db/20)
        talk=(np.abs(vo)>.03).astype(np.float32);pr=uniform_filter1d(np.clip(uniform_filter1d(talk,int(.5*SR))*3,0,1),int(.15*SR));mu*=(1-.62*pr)[:,None];k=int(1.1*SR);mu[-k:]*=np.cos(np.linspace(0,np.pi/2,k))[:,None];mu[:2400]*=np.linspace(0,1,2400)[:,None]
        import scipy.io.wavfile as w;o=np.stack([vo,vo],1)+mu;raw=H/f'out/{s.name}.raw.wav';w.write(raw,SR,(o/np.abs(o).max()*.9).astype(np.float32));m=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(raw),'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',m)[-1]);f=H/f'out/{s.name}.wav'
        subprocess.run(['ffmpeg','-y','-v','error','-i',str(raw),'-af',f'volume={-14-I:.2f}dB,alimiter=limit=0.84:attack=4:release=90:level=false','-ar',str(SR),str(f)],check=True);return f
    def part(s,i,k):
        n=int(s.T*FPS);a,b=n*i//k,n*(i+1)//k;p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{HT}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','fast','-crf','19','-threads','2','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(H/f'out/{s.name}.{i}.mp4')],stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(s.frame(f/FPS).tobytes())
        p.stdin.close();assert p.wait()==0
    def make(s,k=3):
        P=[subprocess.Popen([sys.executable,__file__,s.name,'part',str(i),str(k)]) for i in range(k)];a=s.sound();assert all(p.wait()==0 for p in P);l=H/f'out/{s.name}.txt';l.write_text(''.join(f"file '{s.name}.{i}.mp4'\n" for i in range(k)));o=H/f'out/{s.name}.mp4'
        subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(l),'-i',str(a),'-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(o)],check=True);[(H/f'out/{s.name}.{i}.mp4').unlink() for i in range(k)];l.unlink();print(o,s.T)
if __name__=='__main__':
    c=Clip(sys.argv[1])
    if sys.argv[2]=='still':
        I=[]
        for t in(np.arange(*map(float,sys.argv[4].split(':'))) if ':' in sys.argv[4] else map(float,sys.argv[4:])): b=cv2.resize(c.frame(t),(270,480),interpolation=cv2.INTER_AREA);cv2.putText(b,f'{t:.1f}/{c.film(min(t,c.body-.06)):.1f}',(6,16),0,.45,(0,255,255),1);I.append(b)
        while len(I)%9: I.append(I[0]*0)
        cv2.imwrite(sys.argv[3],np.vstack([np.hstack(I[i:i+9]) for i in range(0,len(I),9)]));print(c.T)
    elif sys.argv[2]=='part': c.part(int(sys.argv[3]),int(sys.argv[4]))
    else: c.make()
