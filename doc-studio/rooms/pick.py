"""which take is the most alive and says every word"""
import sys,glob,json,numpy as np,librosa,soundfile as sf;from pathlib import Path;from faster_whisper import WhisperModel
H=Path(__file__).resolve().parent;p=H/'out/words.json';J=json.load(open(p)) if p.exists() else {};M=None
for f in sorted(glob.glob(str(H/'out/vo/*.wav'))):
    k=Path(f).stem
    if k in J: continue
    M=M or WhisperModel('base.en',compute_type='int8',cpu_threads=2);x,r=sf.read(f);y=librosa.resample(x.astype('f4'),orig_sr=r,target_sr=16000);S=[(w.word.strip(),round(w.start,3),round(w.end,3)) for s in M.transcribe(y,word_timestamps=True)[0] for w in s.words];F=[];E=[]
    for w,a,b in S:
        q=y[int(max(0,a-.03)*16000):int((b+.03)*16000)]
        if len(q)>2000: f0,v,_=librosa.pyin(q,fmin=65,fmax=300,sr=16000,hop_length=256);z=f0[v>0];len(z)>4 and F.append(np.median(z));E.append(20*np.log10(np.sqrt((q**2).mean())+1e-6))
    F=np.array(F);J[k]=dict(words=S,pitch=float(np.median(F)),move=float((12*np.log2(F/np.median(F))).std()),vol=float(np.std(E)),dur=len(x)/r)
json.dump(J,open(p,'w'))
for k,d in sorted(J.items(),key=lambda q:-q[1]['move']): g=[b[1]-a[2] for a,b in zip(d['words'],d['words'][1:])];print(k,f"{d['dur']:.1f}s pitch {d['pitch']:.0f} move {d['move']:.1f} vol {d['vol']:.1f} pauses {sum(q>.6 for q in g)}",' '.join(w[0] for w in d['words']))
