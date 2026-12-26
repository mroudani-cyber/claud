"""voice + music, nothing else → out/mix.wav (starts after the intro, which keeps its own sound)"""
import sys,numpy as np,subprocess,importlib.util as iu
from pathlib import Path
H=Path(__file__).parent;sys.path.insert(0,str(H.parent/'dream'))
_s=iu.spec_from_file_location('dmix',H.parent/'dream/mix.py');D=iu.module_from_spec(_s);_s.loader.exec_module(D)
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,sosfilt
SR=48000;MUS=D.MUS
def music_names():
    import score;return score.names()+' (Scott Buckley), “The Complex” (Kevin MacLeod)'
DROP=[(1701.40,1702.87,1706.44,.75)]      # a few words that would be out of date once the film is up: (from, to, end of the sentence after them, how much earlier that sentence is said)
def drop(V):
    for a,b,c,sh in DROP:
        O=[]
        for t,k,x,y in V:
            for u,v,d in((-1e9,a,0),(b,c,-sh),(c,1e9,0)):
                lo,hi=max(t,u),min(t+y-x,v)
                if hi-lo>.03: O.append((lo+d,k,x+lo-t,x+hi-t))
        V=O
    return V
def build(limit=None):
    _t=iu.spec_from_file_location('film3',H/'film.py');F3=iu.module_from_spec(_t);sys.path.insert(0,str(H));_t.loader.exec_module(F3);plan,DF=F3.plan,F3.DF
    S,V,M,TT=plan();V=drop(V);TT=min(TT,limit or 1e9);N=int((TT+.5)*SR);vo=np.zeros(N,np.float32);mu=np.zeros((N,2),np.float32);f=int(.012*SR)
    for t,k,a,e in V:
        i=int(t*SR)
        if i>=N: continue
        x=DF.pcm(DF.VO/f'{k}.mp3')[int(a*SR):int(e*SR)].copy()
        if len(x)>2*f: x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f)
        x=x[:N-i];vo[i:i+len(x)]+=x
    bp=D.bp;vo=sosfilt(butter(2,70/(SR/2),'high',output='sos'),vo);vo=vo+.12*bp(vo,110,240)+.14*sosfilt(butter(1,5200/(SR/2),'high',output='sos'),vo)
    n=480;p=np.sqrt(np.convolve(np.add.reduceat(vo**2,np.arange(0,N,n))/n,np.ones(5)/5,'same')+1e-9);act=p>.012;ref=np.median(p[act]);g=np.where(p>ref*.7,(p/(ref*.7))**-.42,1.);g=np.interp(np.arange(N),np.arange(len(g))*n,np.convolve(g,np.ones(5)/5,'same'));vo=vo*g;vo=np.tanh(vo*.13/np.sqrt(np.mean(vo[np.abs(vo)>.012]**2))).astype(np.float32)
    import score as SC
    C=[c for c in SC.place(S) if c[0]<TT];C=[(max(15.4,c[0]),*c[1:]) for c in C]
    for i,(a,tr,off,db,how) in enumerate(C):
        b,nx=(C[i+1][0],C[i+1][4]) if i+1<len(C) else (TT,'end');tail=.35 if nx=='hit' else 2.6;n=int((b-a+tail)*SR)
        lead=0. if how=='hit' else 1.2 if how=='x' else 0.;a0=max(15.4,a-lead);n+=int((a-a0)*SR)
        r=subprocess.run(['ffmpeg','-v','error','-ss',str(max(0,off-(a-a0))),'-t',str(n/SR),'-i',str(H.parent/f'dream/assets/mus/SB_{tr}.mp3'),'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout;x=np.frombuffer(r,np.float32).reshape(-1,2).copy()[:n]
        assert len(x)>n-SR,('track too short',tr,off,len(x)/SR,n/SR)
        w=x[int((a-a0)*SR):];l=np.sqrt(np.mean(w**2)+1e-9);l=max(l,.6*np.sqrt(np.max(np.add.reduceat(np.mean(w**2,1),np.arange(0,len(w),SR*2))/(SR*2))));x*=.078/l*10**(db/20)      # loud enough where it plays, without flattening what it builds to
        fi=int({'hit':.02,'x':2.4,'soft':1.8,'hush':2.}[how]*SR);fo=min(len(x),int(tail*SR));x[:fi]*=np.sin(np.linspace(0,np.pi/2,min(fi,len(x))))[:,None];x[-fo:]*=np.cos(np.linspace(0,np.pi/2,fo))[:,None];k=int(a0*SR);x=x[:N-k];mu[k:k+len(x)]+=x
    talk=(np.abs(vo)>.03).astype(np.float32);pr=np.clip(uniform_filter1d(talk,int(.35*SR))*3.2,0,1);pr=uniform_filter1d(np.maximum(pr,uniform_filter1d(talk,int(1.1*SR))*1.5).clip(0,1),int(.12*SR));du=1-.67*pr
    for c in(0,1): mu[:,c]-=.42*pr*bp(mu[:,c],900,3800).astype(np.float32)                 # room for the voice exactly where a voice lives
    def hush(a,b,c,lo=.08):
        a,b,c=[int(max(0,min(N-1,v*SR))) for v in(a,b,c)]
        if a<b<=c: du[a:b]*=np.maximum(lo,np.linspace(1,lo,b-a)**1.5);du[b:c]*=np.linspace(lo,1,c-b) if c>b else 1
    for i,(a,tr,off,db,how) in enumerate(C):                               # a breath of nothing before every title
        if how=='hit' and i and C[i-1][4]=='hit': hush(a-.75,a-.02,a-.01,.03)
        elif how=='hit': hush(a-1.1,a-.02,a-.01,.10)
    for q in S:                                                            # the music holds its breath before the big words
        s=q['o'];k=type(s).__name__
        if getattr(s,'style',None)=='slam' or (k=='HIST' and s.m=='gap') or (k=='R' and s.k=='disguise') or (k=='FALL' and s.m=='land') or (k=='MATCH' and s.done) or (k=='CLOCK' and s.m=='boat') or getattr(s,'say','').startswith('was one in seven'): hush(q['a']-.9,q['a']+.1,q['a']+1.8,.10)
    out=np.stack([vo,vo],1)+mu*du[:,None];out[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None];out[:int(15.4*SR)]=0
    import scipy.io.wavfile as w;raw=H/'out/raw.wav';w.write(raw,SR,(out/np.abs(out).max()*.95).astype(np.float32));m=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(raw),'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;I=float(m.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0])
    subprocess.run(['ffmpeg','-y','-v','error','-i',str(raw),'-af',f'volume={-14.2-I:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=false,aresample={SR}','-c:a','pcm_s16le',str(H/'out/mix.wav')],check=True);print('mix',TT)
if __name__=='__main__': build(float(sys.argv[1]) if len(sys.argv)>1 else None)
