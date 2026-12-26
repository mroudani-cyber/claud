"""wv/bin/python pick.py — listens to every take, writes word times, trims silence, keeps the best as out/vo/ID.wav"""
import json,re,wave,difflib,numpy as np;from pathlib import Path;from faster_whisper import WhisperModel;from script1 import L as L1;from script2 import L as L2;L=L1+L2
V=Path(__file__).resolve().parent/'out/vo';m=WhisperModel('small.en',compute_type='int8',cpu_threads=3);n=lambda s:re.sub('[^a-z0-9]','',s.lower().replace('fifty-one','51').replace('twenty-first','21st').replace('one thousand dollars','1000').replace('$1,000','1000').replace('two','2'))
W={}
for i,t in L:
    b=None
    for f in sorted(V.glob(f'{i}_[0-9].wav')):
        w=wave.open(str(f));sr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;e=np.abs(a);k=np.where(np.convolve(e,np.ones(400)/400,'same')>.004)[0];a=a[max(0,k[0]-int(.05*sr)):k[-1]+int(.12*sr)]
        x=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype(np.float32);S=[w for s in m.transcribe(x,word_timestamps=True)[0] for w in s.words];h=' '.join(s.word.strip() for s in S);q=difflib.SequenceMatcher(None,n(t),n(h),autojunk=False).ratio();same=float(f.with_suffix('.same').read_text()) if f.with_suffix('.same').exists() else 1
        if b is None or q+same*.2>b[0]: b=(q+same*.2,a,sr,S,h,q,f.name,same)
    if not b: print(i,'MISSING');continue
    a=b[1];a=a*10**((-20-20*np.log10(np.sqrt((a[np.abs(a)>.02]**2).mean())))/20);o=wave.open(str(V/f'{i}.wav'),'wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(b[2]);o.writeframes((np.clip(a,-.99,.99)*32767).astype(np.int16).tobytes());o.close();W[i]=[(s.word.strip(),round(s.start,2),round(s.end,2)) for s in b[3]];print(b[6],'%.2f same %.2f %.1fs'%(b[5],b[7],len(a)/b[2]),b[4] if b[5]<.97 else '')
(V/'words.json').write_text(json.dumps(W))
