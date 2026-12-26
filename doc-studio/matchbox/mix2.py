"""narration, the original recordings that speak, and music for the parts after the opening → out/mix/pN.wav.  mix2.py [part …]"""
import subprocess as sp,wave,sys,json,numpy as np;from pathlib import Path;from cues2 import *
R=48000;D=Path('/home/user/claud/downloads/matchbox');MU=H.parent/'dream/assets/mus'
def load(f,a=0,d=None,ch=2): return np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(a),*(['-t',str(d)] if d else []),'-i',str(f),'-ac',str(ch),'-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch).copy()
def fade(x,i,o):
    a,b=int(i*R),int(o*R)
    if a: x[:a]*=np.linspace(0,1,a)[:,None]**1.3
    if b: x[-b:]*=np.linspace(1,0,b)[:,None]**1.3
    return x
rms=lambda x:float(np.sqrt((x**2).mean()+1e-12))
# track, where in the track, from when (cue, shift), fade in; every piece runs into the next one
SC=dict(p2=[('computations',20,('f1',-2.6),1.6),('signal-to-noise',0,('g1',-1.9),1.6),('emergent',4,('g8',-.6),2.5)],
 p3=[('decoherence',30,('h1',-1.6),1.4),('i-walk-with-ghosts',24,('h8',-1.1),2.4),('machina',4,('i1',-2.1),1.8),('nightfall',10,('i5',-1.),2.6),('passage-of-time',6,('i13',-1.),2.4)],
 p4=[('intervention',12,('j1',-1.6),1.4),('the-vision',16,('j6',.2),2.2),('simulacra',10,('q1',-.8),2.2),('convergence',8,('q9a',-.8),2.4),('aphelion',40,('k1',-1.8),2.0),('resonance',14,('k7',-1.),2.6)],
 p5=[('phase-shift',10,('m1',-1.8),1.8),('catalyst',20,('m8',-1.1),2.4),('discovery',6,('n1',-1.8),2.0),('tears-in-rain',196,('o1',-1.8),2.2)])
def mix(part):
    c=Cue(part);N=int(round(c.END*24)/24*R);v=np.zeros((N,2),np.float32);q=v.copy();m=v.copy()
    def put(b,x,t):
        i=int(t*R)
        if i<0: x=x[-i:];i=0
        x=x[:max(0,N-i)];b[i:i+len(x)]+=x
    for kind,k,t,a,b in c.J:
        if kind=='v': put(v,fade(load(V/f'{k}.wav',a,b-a,1).repeat(2,1),.012 if a else 0,.03),t)
        else: f=QUOTE[k][0];x=fade(load(D/f,a-.05,b-a+.17),.05,.12);put(q,x*(.105/rms(x)),t-.05)
    L_=[(n,o,c.C[k][0]+d,f) for n,o,(k,d),f in SC[part]]
    for i,(n,o,t,f) in enumerate(L_):
        e=L_[i+1][2]+L_[i+1][3] if i+1<len(L_) else c.END;t=max(0,t);x=load(MU/f'SB_{n}.mp3',o,e-t);w=R//2;g=np.array([rms(x[j:j+w]) for j in range(0,len(x),w)]);put(m,fade(x*(.115/np.percentile(g,75)),f,min(3.2,L_[i+1][3]+.6) if i+1<len(L_) else (2.2 if part!='p5' else 4.5)),t)
    e=np.abs(v+q*1.2).max(1);w=int(.02*R);g=np.array([e[i:i+w].max() for i in range(0,N,w)]);s=np.zeros(len(g));y=0.
    for i,x in enumerate(np.concatenate([g[6:],np.zeros(6)])): t_=1. if x>.03 else 0.;y+=(t_-y)*(.22 if t_>y else .03);s[i]=y
    d=np.interp(np.arange(N),np.arange(len(g))*w,s);m*=(10**(-(9.5*d)/20)*.44)[:,None]
    x=np.tanh((v+q+m)*1.05)/1.02;O=H/'out/mix';O.mkdir(exist_ok=True);f=wave.open(str(O/f'{part}_raw.wav'),'wb');f.setnchannels(2);f.setsampwidth(2);f.setframerate(R);f.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes());f.close()
    on=np.abs(v).max(1)>.02;print(part,round(c.END,1),'speech over music %.1f dB'%(20*np.log10(rms(v[on])/rms(m[on]))),'peak %.2f'%np.abs(x).max(),flush=True)
    sp.run(['ffmpeg','-v','error','-y','-i',str(O/f'{part}_raw.wav'),'-af','loudnorm=I=-15:TP=-1.2:LRA=11','-ar','48000',str(O/f'{part}.wav')],check=True)
if __name__=='__main__': [mix(p) for p in (sys.argv[1:] or PARTS)]
