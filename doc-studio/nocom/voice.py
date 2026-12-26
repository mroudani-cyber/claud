"""voice.py SEED ids… — the Warm voice, out/vo/ID_SEED.wav"""
import sys,time;from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'dream'));import engines;from script import L,spoken
s=int(sys.argv[1]);O=H/'out/vo';O.mkdir(parents=True,exist_ok=True);N=sys.argv[2:];J=[(i,spoken(w)) for i,_,w in L if (not N or any(i.startswith(n) for n in N)) and not (O/f'{i}_{s}.wav').exists()]
if J:
    say=engines.load('warm',2)
    for k in range(0,len(J),4):
        P=J[k:k+4];t=time.time();T=[O/f'{i}_{s}.tmp.wav' for i,_ in P];say([w for _,w in P],s,T);[t_.replace(O/f'{i}_{s}.wav') for t_,(i,_) in zip(T,P)];print(P[0][0],round(time.time()-t,1),flush=True)
