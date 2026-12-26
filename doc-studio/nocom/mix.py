"""voice and music → out/film.wav (48 kHz).  the big hit of the opening lands on the title"""
import subprocess as sp,wave,sys,numpy as np;from pathlib import Path;from cues import *;from lines import L
from film import OFF,TOTAL
R=48000;H=Path(__file__).resolve().parent;MU=H.parent/'dream/assets/mus'
def load(f,a=0,d=None): return np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(max(0,a)),*(['-t',str(d)] if d else []),'-i',str(f),'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
rms=lambda x:float(np.sqrt((x**2).mean()+1e-12));g=lambda k,t:OFF[k]+t
HIT=g('a',at('a4','This')+1.15)
# from when, track, where in the track, fade in, loudness.  silence is allowed: before the title, after a crash, after "no comment"
M=[(0.,'signal-to-noise',76.7-HIT,.8,1.35),(g('b',2.0),'computations',14,3.0,.8),(g('b',at('b3','crashes')+3.4),'passage-of-time',20,3.0,.75),(g('b',S_('b8',-1.)),'phase-shift',30,3.0,1.0),
 (g('c',.0),'i-walk-with-ghosts',30,1.5,.8),(g('d',.4),'emergent',8,1.5,.85),(g('e',-.3),'machina',30,1.2,.95),(g('e',S_('e4',-.8)),'convergence',40,2.5,.85),(g('f',.2),'simulacra',12,2.0,.75),(g('g',-.5),'the-vision',40,2.0,1.0),(g('g',S_('g5',-.6)),'intervention',112,2.0,.95),
 (g('h',.0),'nightfall',30,1.5,.8),(g('h',S_('h4',-.4)),'decoherence',60,2.0,.8),(g('i',-.4),'vanguard',30,1.5,.9),(g('i',S_('i3',-.6)),'aphelion',30,2.5,.8),(g('j',.2),'discovery',12,2.0,.75),(g('k',.0),'catalyst',18,1.5,.85),(g('k',S_('k3',-.6)),'resonance',40,2.5,.8),(g('l',.2),'tears-in-rain',196,2.5,.95)]
CUTS=[(g('b',at('b3','crashes')+.05),g('b',at('b3','crashes')+3.4)),(g('i',at('i5','stops',0,.5)),g('i',END['i'])),(g('c',at('c2','comment' if any('comment' in w[0].lower() for w in __import__('cues')._J['c2']['w']) else 'No')+.1),g('c',S_('c3',1.2)))]   # the music simply stops
def main():
    N=int(TOTAL*R)+R//10;v=np.zeros((N,2),np.float32);m=v.copy()
    def put(b,x,t):
        i=int(t*R);x=x[-i:] if i<0 else x;i=max(0,i);x=x[:max(0,N-i)];b[i:i+len(x)]+=x
    for i,_,_t in L: put(v,load(H/f'out/vo/{i}.wav'),OFF[i[0]]+T0[i])
    for k,(t,n,o,f,q) in enumerate(M):
        e=M[k+1][0]+M[k+1][3] if k+1<len(M) else TOTAL;a=max(0,t);x=load(MU/f'SB_{n}.mp3',o,e-a);w=R//2;s=np.array([rms(x[j:j+w]) for j in range(0,len(x),w)]);x*=.115*q/np.percentile(s,80);i=int(f*R);x[:i]*=np.linspace(0,1,i)[:,None]**1.3;j=min(len(x),int((M[k+1][3] if k+1<len(M) else 3.)*R));x[-j:]*=np.linspace(1,0,j)[:,None]**1.3;put(m,x,a)
    c=np.ones(N,np.float32)
    for a,b in CUTS: i,j=int(a*R),min(N,int(b*R));c[i:j]=0;k=int(.03*R);c[max(0,i-k):i]*=np.linspace(1,0,k)[-(i-max(0,i-k)):]
    m*=c[:,None];e=np.abs(v).max(1);w=int(.02*R);z=np.array([e[i:i+w].max() for i in range(0,N,w)]);s=np.zeros(len(z));y=0.
    for i,x in enumerate(np.concatenate([z[6:],np.zeros(6)])): t_=1. if x>.03 else 0.;y+=(t_-y)*(.22 if t_>y else .028);s[i]=y
    d=np.interp(np.arange(N),np.arange(len(z))*w,s);m*=(10**(-(9.*d)/20)*.62)[:,None];x=np.tanh((v+m)*1.05)/1.02
    f=wave.open(str(H/'out/film_raw.wav'),'wb');f.setnchannels(2);f.setsampwidth(2);f.setframerate(R);f.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes());f.close();on=e>.02;print('film %.1f s, voice over music %.1f dB, title at %.1f'%(TOTAL,20*np.log10(rms(v[on])/rms(m[on])),HIT))
    sp.run(['ffmpeg','-v','error','-y','-i',str(H/'out/film_raw.wav'),'-af','loudnorm=I=-15:TP=-1.2:LRA=12','-ar','48000',str(H/'out/film.wav')],check=True)
if __name__=='__main__': main()
