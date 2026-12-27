"""voice and music → out/film.wav.  the hit of the opening lands on the title.   mix.py UNTIL"""
import sys,subprocess as sp,numpy as np,soundfile as sf;from pathlib import Path;from cues import *
R=48000;H_=Path(__file__).resolve().parent;MU=H_.parent/'dream/assets/mus';END_=float(sys.argv[1]) if len(sys.argv)>1 else END-.0
def load(f,a,d): return np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(max(0,a)),'-t',str(d),'-i',str(f),'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
rms=lambda x:float(np.sqrt((x**2).mean()+1e-12))
M=[(0.,'SB_the-vision',174.85-TK[2],1.2,1.),(S('c3')-1.2,'SB_signal-to-noise',None,2.2,.95),(S('d1')-1.4,'SB_computations',None,2.,.95),(S('e1')-1.,'SB_i-walk-with-ghosts',None,2.5,.9),(S('f1')-1.2,'SB_decoherence',None,2.5,1.),(S('g1')-1.2,'SB_tears-in-rain',None,2.5,.9),(S('h1')-1.2,'SB_the-long-dark',None,2.5,1.)]   # when, track, from where in it (None: where it wakes up), fade in, loudness
def wake(f): x=load(f,0,150);q=np.array([rms(x[k:k+R]) for k in range(0,len(x)-R,R)]);return float(np.argmax(q>.45*np.percentile(q,70)))
M=[(t,n,wake(MU/f'{n}.mp3') if o is None else o,f,q) for t,n,o,f,q in M if t<END_];print([(round(t,1),n,round(o,1)) for t,n,o,f,q in M])
N=int(END_*R);v=np.zeros((N,2),np.float32);m=v.copy()
for i,_ in L:
    x,r=sf.read(H_/f'out/vo/{i}.wav');x=np.interp(np.arange(0,len(x),r/R),np.arange(len(x)),x) if r!=R else x;j=int(T[i]*R)
    if j<N: x=x[:N-j];v[j:j+len(x)]+=x[:,None]
for k,(t,n,o,f,q) in enumerate(M):
    e=M[k+1][0]+M[k+1][3] if k+1<len(M) else END_;x=load(MU/f'{n}.mp3',o,e-t);w=R;s=np.array([rms(x[j:j+w]) for j in range(0,len(x),w)]);tg=.07*q/np.percentile(s[:max(4,int(len(s)*.8))],70);g=np.full(len(x),tg)
    x*=g[:,None];i=int(f*R);x[:i]*=np.linspace(0,1,i)[:,None]
    if k+1<len(M): q_=int(M[k+1][3]*R);x[-q_:]*=np.linspace(1,0,q_)[:,None]
    j=int(t*R);x=x[:N-j];m[j:j+len(x)]+=x
if N>T['f2']*R:                                                                                                    # the written line is read by another, invented voice
    a,b=at('f2','The')-.06,T['f3']-.15;v[int(a*R):int(b*R)]*=0;q,r=sf.read(H_/'out/vo/quote.wav');q=np.interp(np.arange(0,len(q),r/R),np.arange(len(q)),q);z_=v[int(T['f2']*R):int(a*R)];z_=z_[np.abs(z_[:,0])>.02];q=q*rms(z_)/rms(q[np.abs(q)>.02*np.abs(q).max()/.6]);j=int((a+.12)*R);q=q[:int(b*R)-j+int(.5*R)];v[j:j+len(q)]+=q[:,None]
e=np.abs(v).max(1);w=int(.02*R);z=np.array([e[i:i+w].max() for i in range(0,N,w)]);s=np.zeros(len(z));y=0.
for i,x in enumerate(np.concatenate([z[6:],np.zeros(6)])): q=1. if x>.03 else 0.;y+=(q-y)*(.2 if q>y else .03);s[i]=y
d=np.interp(np.arange(N),np.arange(len(z))*w,s);m*=(10**(-8*d/20))[:,None]
if N>S('d4')*R:                                                                                                     # eight real seconds: the music steps far back, and comes in again
    k=np.interp(np.arange(N)/R,[E('d3')+.1,E('d3')+.9,S('d4')-.9,S('d4')-.1],[1,.16,.16,1]);m*=k[:,None]
on=e>.02;print('voice over music %.1f dB, title at %.2f'%(20*np.log10(rms(v[on])/rms(m[on])),TK[2]));x=v+m;x[-int(3*R):]*=np.linspace(1,0,int(3*R))[:,None]
sf.write(H_/'out/raw.wav',np.tanh(x*1.05)/1.02,R);sp.run(['ffmpeg','-v','error','-y','-i',str(H_/'out/raw.wav'),'-af','loudnorm=I=-15:TP=-1.2:LRA=12','-ar','48000',str(H_/'out/film.wav')],check=True)
