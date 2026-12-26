"""the narrator on the cut of the intro: every sentence starts where its picture starts.   fit.py → assets/vo.mp3 + vo_words.json"""
import sys,json,subprocess,numpy as np
from pathlib import Path
H=Path(__file__).parent;sys.path.insert(0,str(H.parent/'dream'));import say_cb as S,join_cb as J
SR=J.SR;AT={900:0.,901:5.12,902:9.24};o=np.zeros(int(15.3*SR),np.float32);W=[]
for b,t in AT.items():
    x,w=J.beat([(S.path(b,0),S.EXTRA[b])],{900:5.0,901:4.05,902:5.55}[b]);i=int(t*SR);n=min(len(x),len(o)-i);print(b,t,round(t+len(x)/SR,2));o[i:i+n]+=x[:n];W+=[[q['word'],q['start']+t,q['end']+t] for q in w]
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-ar','48000','-b:a','192k',str(H/'assets/vo.mp3')],input=o.tobytes(),check=True);json.dump(W,open(H/'assets/vo_words.json','w'));print(' '.join(q[0] for q in W))
