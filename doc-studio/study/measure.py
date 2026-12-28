"""measure.py FILE FROM SECONDS: cuts, pauses, pace, melody and the sound under the voice: the same ruler for their films and ours"""
import sys,subprocess as sp,numpy as np,librosa;from faster_whisper import WhisperModel
f,a,d=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]);R=16000
x=np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(d),'-i',f,'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4');d=len(x)/R;o={}
v=np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(d),'-i',f,'-an','-vf','fps=12,scale=64:36,format=gray','-f','rawvideo','-'],capture_output=True).stdout,'u1')
if len(v):
    v=v.reshape(-1,36*64).astype(int);q=np.abs(np.diff(v,axis=0)).mean(1);h=np.array([np.abs(np.histogram(v[i],16,(0,256))[0]-np.histogram(v[i+1],16,(0,256))[0]).sum()/2304 for i in range(len(v)-1)]);c=[i for i in range(1,len(q)-1) if q[i]>14 and q[i]>2.2*np.median(q[max(0,i-6):i+7]) and h[i]>.22];c=[k for j,k in enumerate(c) if j==0 or k-c[j-1]>3];s=np.diff([0]+c+[len(q)])/12;o['shots']=f'{len(s)} in {d:.0f}s, middle {np.median(s):.1f}s, shortest tenth {np.percentile(s,10):.1f}, longest tenth {np.percentile(s,90):.1f}';o['still']=f'{(q<.25).mean()*100:.0f}% of the pictures hold still'
W=[w for s in WhisperModel('base.en',compute_type='int8',cpu_threads=1).transcribe(x,word_timestamps=True,vad_filter=True)[0] for w in s.words];g=np.array([b.start-a_.end for a_,b in zip(W,W[1:])]);L=np.array([w.end-w.start for w in W])
o['pace']=f'{len(W)/L.sum()*60*L.sum()/(L.sum()+g[g<.6].clip(0).sum()):.0f} words a minute while talking, voice in {L.sum()/d*100:.0f}% of the time'
p=g[g>.12];o['pauses']=f'{len(p)/d*60:.0f} a minute, middle {np.median(p):.2f}s, longest tenth {np.percentile(p,90):.2f}s, spread {p.std()/p.mean():.2f}'
F=[];
for w in W[::max(1,len(W)//90)]:
    y=x[int(max(0,w.start-.05)*R):int((w.end+.05)*R)]
    if len(y)>2400: f0,vo,_=librosa.pyin(y,fmin=65,fmax=300,sr=R,hop_length=320);k=f0[vo>0];len(k)>4 and F.append((np.median(k),12*np.log2(np.percentile(k,92)/np.percentile(k,8))))
F=np.array(F);m=np.median(F[:,0]);st=12*np.log2(F[:,0]/m);o['melody']=f'middle {m:.0f} Hz, words move {st.std():.1f} semitones around it, inside a word {np.median(F[:,1]):.1f}'
db=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-7);sp_=np.concatenate([x[int(w.start*R):int(w.end*R)] for w in W]);E=[db(x[int(w.start*R):int(w.end*R)]) for w in W if w.end-w.start>.08];o['loudness']=f'word to word it varies {np.std(E):.1f} dB';b=[db(x[int((u.end+.06)*R):int((n.start-.04)*R)]) for u,n in zip(W,W[1:]) if n.start-u.end>.22]
if b: o['behind']=f'music and room lie {db(sp_)-np.median(b):.0f} dB under the voice in the gaps'
u=np.std(L)/L.mean();o['rhythm']=f'word lengths spread {u:.2f}';print(f'== {f.split("/")[-1]} from {a:.0f}s');[print(f'  {k:9}{t}') for k,t in o.items()];n=[(round(w.start+a,1),w.word) for w in W if w.word.lower().strip(' .,').startswith(('wif','wi-f','wife','whif'))];n and print('  name     ',n[:8])
