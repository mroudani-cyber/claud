"""voice and music → out/film.wav.  the hit of the opening lands on the title.   mix.py UNTIL"""
import sys,subprocess as sp,numpy as np,soundfile as sf;from pathlib import Path;from cues import *
R=48000;H_=Path(__file__).resolve().parent;MU=H_.parent/'dream/assets/mus';END_=float(sys.argv[1]) if len(sys.argv)>1 else END
def load(f,a,d): return np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(max(0,a)),'-t',str(d),'-i',str(f),'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
rms=lambda x:float(np.sqrt((x**2).mean()+1e-12))
M=[(0.,'SB_the-vision',174.85-TK[2],1.2,1.)]                                                                             # when, track, from where in it, fade in, loudness
N=int(END_*R);v=np.zeros((N,2),np.float32);m=v.copy()
for i,_ in L:
    x,r=sf.read(H_/f'out/vo/{i}.wav');x=np.interp(np.arange(0,len(x),r/R),np.arange(len(x)),x) if r!=R else x;j=int(T[i]*R)
    if j<N: x=x[:N-j];v[j:j+len(x)]+=x[:,None]
for k,(t,n,o,f,q) in enumerate(M):
    e=M[k+1][0]+M[k+1][3] if k+1<len(M) else END_;x=load(MU/f'{n}.mp3',o,e-t);w=R;s=np.array([rms(x[j:j+w]) for j in range(0,len(x),w)]);tg=.07*q/np.percentile(s[:max(4,int(len(s)*.8))],70);g=np.full(len(x),tg)
    x*=g[:,None];i=int(f*R);x[:i]*=np.linspace(0,1,i)[:,None];j=int(t*R);x=x[:N-j];m[j:j+len(x)]+=x
e=np.abs(v).max(1);w=int(.02*R);z=np.array([e[i:i+w].max() for i in range(0,N,w)]);s=np.zeros(len(z));y=0.
for i,x in enumerate(np.concatenate([z[6:],np.zeros(6)])): q=1. if x>.03 else 0.;y+=(q-y)*(.2 if q>y else .03);s[i]=y
d=np.interp(np.arange(N),np.arange(len(z))*w,s);m*=(10**(-8*d/20))[:,None];on=e>.02;print('voice over music %.1f dB, title at %.2f'%(20*np.log10(rms(v[on])/rms(m[on])),TK[2]));x=v+m;x[-int(.5*R):]*=np.linspace(1,0,int(.5*R))[:,None]
sf.write(H_/'out/raw.wav',np.tanh(x*1.05)/1.02,R);sp.run(['ffmpeg','-v','error','-y','-i',str(H_/'out/raw.wav'),'-af','loudnorm=I=-15:TP=-1.2:LRA=12','-ar','48000',str(H_/'out/film.wav')],check=True)
