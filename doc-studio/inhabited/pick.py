"""which take: words right, pace, pauses, pitch, hiss"""
import numpy as np,soundfile as sf,glob,json,re,subprocess as sp;from faster_whisper import WhisperModel;from lines import L,PAR
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4);T={i:t for i,_,t in L}|dict(PAR);import librosa,sys;R={};n=lambda s:re.sub(r'[^a-z0-9 ]','',s.lower().replace('...',' ')).split()
R=json.load(open('out/words.json'));miss={}
for f in sorted(glob.glob('out/vo/*_*.wav')):
    k=f.split('/')[-1][:-4];i=k.split('_')[0]
    if i not in T or k in R: continue
    x=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,'f4');s,_=m.transcribe(x,word_timestamps=True,beam_size=1);w=[q for g in s for q in g.words];e=np.sqrt((x[:len(x)//160*160].reshape(-1,160)**2).mean(1));on=np.where(e>.04*e.max())[0];g=np.diff(on).max()/100 if len(on)>1 else 0
    R[k]=[(q.word.strip(),round(q.start,2),round(q.end,2)) for q in w];print(k,'%.1fs'%(len(x)/16000),'speech %.2f-%.2f'%(on[0]/100,on[-1]/100),'gap %.2f'%g,'floor %.0f'%(20*np.log10(np.percentile(e,4)+1e-6)),' '.join(a for a,*_ in R[k]) if n(' '.join(a for a,*_ in R[k]))!=n(T[i]) else 'words ok')
    f0,v,_=librosa.pyin(x,fmin=65,fmax=260,sr=16000,hop_length=512);p=f0[v>0];print('      pitch %.0f moves %.1f'%(np.median(p),np.percentile(12*np.log2(p/np.median(p)),92)-np.percentile(12*np.log2(p/np.median(p)),8)))
json.dump(R,open('out/words.json','w'))
