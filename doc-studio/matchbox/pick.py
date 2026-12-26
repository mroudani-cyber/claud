"""wv/bin/python pick.py — listens to every new take, writes word times, trims silence, keeps the best as out/vo/ID.wav.  finished lines are kept"""
import json,re,wave,difflib,hashlib,sys,numpy as np;from pathlib import Path;from faster_whisper import WhisperModel;from script1 import L as L1;from script2 import L as L2;L=L1+L2
V=Path(__file__).resolve().parent/'out/vo';m=WhisperModel('small.en',compute_type='int8',cpu_threads=3)
N=[('fifty-one','51'),('twenty-first','21st'),('one thousand dollars','1000'),('$1,000','1000'),('minute and forty','minute and 40'),('twenty-eight','28'),('seventeen','17'),('eighteen','18'),('four eighty','480'),('fifteen','15'),('forty','40'),('seven','7'),('eight','8'),('nine','9'),('ten','10'),('three','3'),('four','4'),('five','5'),('six','6'),('two','2'),('one','1'),('wifies','wifi'),('withies','wifi'),('witheyes','wifi'),('gekko','gecko')]
def n(s):
    s=s.lower()
    for a,b in N: s=s.replace(a,b)
    return re.sub('[^a-z0-9]','',s)
J=V/'words.json';W=json.loads(J.read_text()) if J.exists() else {};Hf=V/'heard.json';D=json.loads(Hf.read_text()) if Hf.exists() else {}
for i,t in L:
    F=sorted(V.glob(f'{i}_[0-9].wav'))
    if not F: print(i,'MISSING');continue
    key=hashlib.md5((t+''.join(f'{f.name}{f.stat().st_size}{f.stat().st_mtime_ns}' for f in F)).encode()).hexdigest()
    if D.get(i,[0])[0]==key and i in W and (V/f'{i}.wav').exists(): continue
    b=None
    for f in F:
        w=wave.open(str(f));sr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;e=np.abs(a);k=np.where(np.convolve(e,np.ones(400)/400,'same')>.004)[0];a=a[max(0,k[0]-int(.05*sr)):k[-1]+int(.12*sr)]
        x=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype(np.float32);same=float(f.with_suffix('.same').read_text()) if f.with_suffix('.same').exists() else 1
        for o in({},dict(beam_size=5,condition_on_previous_text=False,initial_prompt='Gecko, Snake, Dice, Rose, North, Knife, Ears, Spark, medic, Wifies. '+t)):
            S=[w for s in m.transcribe(x,word_timestamps=True,**o)[0] for w in s.words];h=' '.join(s.word.strip() for s in S);q=difflib.SequenceMatcher(None,n(t),n(h),autojunk=False).ratio()
            if b is None or q+same*.2>b[0]: b=(q+same*.2,a,sr,S,h,q,f.name,same)
            if q>.95: break
    a=b[1];a=a*10**((-20-20*np.log10(np.sqrt((a[np.abs(a)>.02]**2).mean())))/20);o=wave.open(str(V/f'{i}.wav'),'wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(b[2]);o.writeframes((np.clip(a,-.99,.99)*32767).astype(np.int16).tobytes());o.close();W[i]=[(s.word.strip(),round(float(s.start),2),round(float(s.end),2)) for s in b[3]];D[i]=[key,round(b[5],3),b[4]];J.write_text(json.dumps(W));Hf.write_text(json.dumps(D));print(b[6],'%.2f same %.2f %.1fs'%(b[5],b[7],len(a)/b[2]),b[4] if b[5]<.97 else '',flush=True)
