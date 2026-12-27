"""wv/bin/python listen.py — hears every take, trims and levels the best to out/vo/ID.wav, writes word times to out/vo/words.json"""
import json,re,wave,difflib,numpy as np;from pathlib import Path;from faster_whisper import WhisperModel;from lines import L,spoken
V=Path(__file__).resolve().parent/'out/vo';m=WhisperModel('small.en',compute_type='int8',cpu_threads=1);J=V/'words.json';W=json.loads(J.read_text()) if J.exists() else {}
import sys
n=lambda s:re.sub('[^a-z0-9]','',s.lower())
K_=int(sys.argv[1]) if len(sys.argv)>1 else 0;KN=int(sys.argv[2]) if len(sys.argv)>2 else 1
J=V/f'words{K_}.json';W=json.loads(J.read_text()) if J.exists() else {}
for i,t in L[K_::KN]:
    F=sorted(V.glob(f'{i}_[0-9].wav'));st=''.join(f'{f.name}{f.stat().st_size}' for f in F)
    if not F or (W.get(i) or {}).get('st')==st: continue
    b=None
    for f in F:
        w=wave.open(str(V/f'm_{f.name}'));sr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;k=np.where(np.convolve(np.abs(a),np.ones(400)/400,'same')>.004)[0];a=a[max(0,k[0]-int(.05*sr)):k[-1]+int(.12*sr)]
        x=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype(np.float32);S_=[q for s in m.transcribe(x,word_timestamps=True,initial_prompt=spoken(t))[0] for q in s.words];h=' '.join(q.word.strip() for q in S_);q=difflib.SequenceMatcher(None,n(spoken(t)),n(h),autojunk=False).ratio()
        if b is None or q>b[0]: b=(q,a,sr,S_,h)
    q,a,sr,S_,h=b;a=a*10**((-20-20*np.log10(np.sqrt((a[np.abs(a)>.02]**2).mean())))/20);o=wave.open(str(V/f'{i}.wav'),'wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(sr);o.writeframes((np.clip(a,-.99,.99)*32767).astype(np.int16).tobytes());o.close()
    e=np.convolve(np.abs(a),np.ones(int(.03*sr))/int(.03*sr),'same')[::sr//50];W[i]=dict(st=st,d=round(len(a)/sr,3),q=round(q,3),w=[(s.word.strip(),round(s.start,2),round(s.end,2)) for s in S_],e=[round(float(v),3) for v in e]);J.write_text(json.dumps(W))
    if q<.93: print(i,round(q,2),'|',h,flush=True)
print(len(W),'lines',round(sum(v['d'] for v in W.values()),1),'s')
