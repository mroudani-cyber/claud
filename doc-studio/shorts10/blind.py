"""wv/bin/python blind.py [ids] — hears finished takes without being shown the script; lists words that came out different or unclear"""
import re,sys,wave,difflib,numpy as np;from pathlib import Path;from faster_whisper import WhisperModel;from lines import L,spoken
V=Path(__file__).resolve().parent/'out/vo';M=[WhisperModel(k,compute_type='int8',cpu_threads=2) for k in('small.en','base.en')];n=lambda s:re.sub("[^a-z0-9]",'',s.lower());want=set(sys.argv[1:])
for i,t in L:
    p=V/f'{i}.wav'
    if (want and i not in want) or not p.exists(): continue
    w=wave.open(str(p));sr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;x=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype(np.float32);out=[]
    T=[q for q in re.split(r'[\s-]+',spoken(t)) if n(q)]
    for m in M:
        S=[q for s in m.transcribe(x,word_timestamps=True,condition_on_previous_text=False)[0] for q in s.words];A=[n(q) for q in T];B=[n(s.word) for s in S]
        d=[f"{' '.join(T[a0:a1])}>{' '.join(s.word.strip() for s in S[b0:b1])}" for o,a0,a1,b0,b1 in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes() if o!='equal' and ''.join(A[a0:a1])!=''.join(B[b0:b1])]
        out.append('; '.join(d)+' ~ '+' '.join(f'{s.word.strip()}{s.probability:.2f}@{s.start:.1f}' for s in S if s.probability<.55))
    print(i,'||',' || '.join(out),flush=True)
