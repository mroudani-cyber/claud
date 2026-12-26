"""all parts → out/The Player on the Right.mp4 (one picture stream copied piece by piece, one sound track)"""
import subprocess as sp,wave,numpy as np;from kit2 import ENC
from pathlib import Path;from cues2 import Cue
H=Path(__file__).resolve().parent;O=H/'out';S=O/'seg';FF=['ffmpeg','-v','error','-y'];p1=S/'p1.mp4'
def frames(f): return int(sp.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',str(f)],capture_output=True,text=True).stdout.strip().strip(','))
if not p1.exists(): sp.run([*FF,'-framerate','24','-i',str(O/'p1/%05d.jpg'),*ENC,str(p1)],check=True)
L=[p1];A=[];tot=0
def wav(f,n):
    w=wave.open(str(f));a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2);m=n*2000;return np.concatenate([a[:m],np.zeros((max(0,m-len(a)),2),np.int16)])
n=frames(p1);A.append(wav(O/'p1.wav',n));tot+=n;print('p1',n/24)
for p in('p2','p3','p4','p5'):
    F=sorted((S/p).glob('[0-9][0-9][0-9][0-9].mp4'));want=int(Cue(p).END*24);k=[frames(f) for f in F];assert sum(k)==want,(p,sum(k),want);L+=F;A.append(wav(O/f'mix/{p}.wav',want));print(p,'starts',round(tot/24,2),'length',want/24);tot+=want
a=np.concatenate(A);w=wave.open(str(O/'all.wav'),'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(48000);w.writeframes(a.tobytes());w.close()
(O/'join.txt').write_text(''.join(f"file '{f}'\n" for f in L));sp.run([*FF,'-f','concat','-safe','0','-i',str(O/'join.txt'),'-i',str(O/'all.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',str(O/'The Player on the Right.mp4')],check=True);print('film',tot/24)
