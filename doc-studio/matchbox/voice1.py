"""voice1.py SEED GROUP_FROM GROUP_TO — the Warm voice; out/vo/ID_SEED.wav"""
import sys,time;from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'dream'));import engines;from script1 import L as L1;from script2 import L as L2;L=L1+L2
s,a,b=map(int,sys.argv[1:4]);O=H/'out/vo';O.mkdir(parents=True,exist_ok=True);J=[l for l in L[a:b] if not (O/f'{l[0]}_{s}.wav').exists()]
if J: say=engines.load('warm',4);t=time.time();T=[O/f'{i}_{s}.tmp.wav' for i,_ in J];d=say([w for _,w in J],s,T);[t_.replace(O/f'{i}_{s}.wav') for t_,(i,_) in zip(T,J)];print(round(d,1),round(time.time()-t,1),flush=True)
