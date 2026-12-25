"""voice + music, nothing else → out/mix.wav (starts after the intro, which keeps its own sound)"""
import sys,numpy as np,subprocess,importlib.util as iu
from pathlib import Path
H=Path(__file__).parent;sys.path.insert(0,str(H.parent/'dream'))
_s=iu.spec_from_file_location('dmix',H.parent/'dream/mix.py');D=iu.module_from_spec(_s);_s.loader.exec_module(D)
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter,sosfilt
SR=48000;MUS=D.MUS
def music_names(): return D.music_names()
def build(limit=None):
    _t=iu.spec_from_file_location('film3',H/'film.py');F3=iu.module_from_spec(_t);sys.path.insert(0,str(H));_t.loader.exec_module(F3);plan,DF=F3.plan,F3.DF
    S,V,M,TT=plan();TT=min(TT,limit or 1e9);N=int((TT+.5)*SR);vo=np.zeros(N,np.float32);mu=np.zeros((N,2),np.float32);f=int(.006*SR)
    for t,k,a,e in V:
        i=int(t*SR)
        if i>=N: continue
        x=DF.pcm(DF.VO/f'{k}.mp3')[int(a*SR):int(e*SR)].copy()
        if len(x)>2*f: x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f)
        x=x[:N-i];vo[i:i+len(x)]+=x
    bp=D.bp;vo=sosfilt(butter(2,70/(SR/2),'high',output='sos'),vo);vo=vo+.12*bp(vo,110,240)+.14*sosfilt(butter(1,5200/(SR/2),'high',output='sos'),vo)
    n=480;p=np.sqrt(np.convolve(np.add.reduceat(vo**2,np.arange(0,N,n))/n,np.ones(5)/5,'same')+1e-9);act=p>.012;ref=np.median(p[act]);g=np.where(p>ref*.7,(p/(ref*.7))**-.42,1.);g=np.interp(np.arange(N),np.arange(len(g))*n,np.convolve(g,np.ones(5)/5,'same'));vo=vo*g;vo=np.tanh(vo*.13/np.sqrt(np.mean(vo[np.abs(vo)>.012]**2))).astype(np.float32)
    def mp(name):
        c=H.parent/'dream/assets/mus'/(name+'.npy')
        if not c.exists(): r=subprocess.run(['ffmpeg','-v','error','-i',str(c.with_suffix('.mp3')),'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout;np.save(c,np.frombuffer(r,np.float32).reshape(-1,2))
        x=np.load(c);return x,np.sqrt(np.mean(x**2))
    M=[(max(15.4,a),k) for a,k in M];M=([(15.4,'tension')] if not M or M[0][0]>16 else [])+M;M=[m for m in M if m[0]<TT]+[(TT,None)]
    for (a,k),(b,_) in zip(M,M[1:]):
        L=MUS[k];span=(b-a)/len(L)
        for i,(nm,off) in enumerate(L):
            x,l=mp(nm);x=x[int(off*SR):];s0=a+i*span-(1. if i else 0.);n=int((span+2.6)*SR);c=int(3*SR)
            while len(x)<n: x=np.concatenate([x[:-c],x[-c:]*np.linspace(1,0,c)[:,None]+x[:c]*np.linspace(0,1,c)[:,None],x[c:]])
            x=x[:n].copy();fi=int((.4 if i==0 else 2.2)*SR);fo=int(2.4*SR);x[:fi]*=np.linspace(0,1,fi)[:,None]**.7;x[-fo:]*=np.linspace(1,0,fo)[:,None];j=max(0,int(s0*SR));x=x[:N-j];mu[j:j+len(x)]+=x*(.074/l)
    pr=np.clip(uniform_filter1d((np.abs(vo)>.03).astype(np.float32),int(.5*SR))*3,0,1);du=1-.56*pr
    for q in S:                                                            # the music holds its breath before the big words
        s=q['o'];k=type(s).__name__
        if getattr(s,'style',None)=='slam' or (k=='HIST' and s.m=='gap') or (k=='R' and s.k=='disguise') or (k=='FALL' and s.m=='land') or (k=='MATCH' and s.done) or (k=='CLOCK' and s.m=='boat'):
            a=max(0,int((q['a']-1.1)*SR));b=int((q['a']+.12)*SR);c=min(N,b+int(1.6*SR))
            if b<N and a<b<c: du[a:b]*=np.maximum(.10,np.interp(np.arange(b-a),[0,.5*SR],[1,.10]));du[b:c]*=np.linspace(.10,1,c-b)
    out=np.stack([vo,vo],1)+mu*du[:,None];out[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None];out[:int(15.4*SR)]=0
    import scipy.io.wavfile as w;raw=H/'out/raw.wav';w.write(raw,SR,(out/np.abs(out).max()*.95).astype(np.float32));m=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(raw),'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;I=float(m.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0])
    subprocess.run(['ffmpeg','-y','-v','error','-i',str(raw),'-af',f'volume={-14.2-I:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=false,aresample={SR}','-c:a','pcm_s16le',str(H/'out/mix.wav')],check=True);print('mix',TT)
if __name__=='__main__': build(float(sys.argv[1]) if len(sys.argv)>1 else None)
