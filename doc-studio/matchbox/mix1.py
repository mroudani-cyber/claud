"""narration + music + the one spoken quote → out/p1.wav"""
import subprocess as sp,wave,numpy as np,sys;from pathlib import Path;sys.path.insert(0,'.')
from cues import C,END;import part1 as P
H=Path(__file__).resolve().parent;R=48000;N=int(END*R);D='/home/user/claud/downloads/matchbox/wifies2.mp4'
def load(f,a=0,d=None,ch=2): return np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(a),*(['-t',str(d)] if d else []),'-i',str(f),'-ac',str(ch),'-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch)
v=np.zeros((N,2),np.float32);q=v.copy();m=v.copy()
def put(b,x,t): i=int(t*R);x=x[:max(0,N-i)];b[i:i+len(x)]+=x
def fade(x,i,o):
    x=x.copy();a,b=int(i*R),int(o*R)
    if a: x[:a]*=np.linspace(0,1,a)[:,None]**1.5
    if b: x[-b:]*=np.linspace(1,0,b)[:,None]**1.5
    return x
rms=lambda x:np.sqrt((x**2).mean()+1e-12)
for k,(a,b) in C.items():
    if k!='q1': put(v,load(H/f'out/vo/{k}.wav',ch=1).repeat(2,1),a)
Q=fade(load(D,3038+5.80,4.45),.06,.12);put(q,Q*(.105/rms(Q)),C['q1'][0]-.05)
mus=lambda n,a,d,i,o,db:fade(load(H.parent/f'dream/assets/mus/SB_{n}.mp3',a,d),i,o)*10**(db/20)
black=P.AEND+2.3;hit=P.THRU+.32
put(m,mus('the-long-dark',.3,black+.4,.05,1.6,7),0);s=221.52-(hit-(black-.9));put(m,mus('tears-in-rain',s,hit-black+.9,1.8,.0,3),black-.9);put(m,mus('tears-in-rain',221.52,END-hit,.0,1.4,-1.5),hit)
# the music steps back while somebody speaks
e=np.abs(v+q*1.2).max(1);w=int(.02*R);g=np.array([e[i:i+w].max() for i in range(0,N,w)]);s=np.zeros(len(g));y=0.
for i,x in enumerate(np.concatenate([g[6:],np.zeros(6)])): t_=1. if x>.03 else 0.;y+=(t_-y)*(.22 if t_>y else .035);s[i]=y
d=np.interp(np.arange(N),np.arange(len(g))*w,s);m*=(10**(-(9.5*d)/20)*.62)[:,None]
x=v+q+m;x=np.tanh(x*1.05)/1.02;f=wave.open(str(H/'out/p1_raw.wav'),'wb');f.setnchannels(2);f.setsampwidth(2);f.setframerate(R);f.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes());f.close()
print('speech over music %.1f dB'%(20*np.log10(rms(v[np.abs(v).max(1)>.02])/rms(m[np.abs(v).max(1)>.02]))))
sp.run(['ffmpeg','-v','error','-y','-i',str(H/'out/p1_raw.wav'),'-af','loudnorm=I=-15:TP=-1.2:LRA=11','-ar','48000',str(H/'out/p1.wav')],check=True)
