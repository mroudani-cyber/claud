"""Listen to every piece (Whisper), compare it with the script, and throw out what was misread, rushed, dragged or has a hole in it.   check.py [once]"""
import sys,re,json,time,subprocess,difflib,numpy as np,wave
from pathlib import Path
from faster_whisper import WhisperModel
from num2words import num2words
import say as S,librosa
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=1)
def norm(t):
    t=re.sub(r'(\d) +,(\d)',r'\1,\2',t);t=re.sub(r'\$(\d[\d,]*(?:\.\d+)?(?: (?:thousand|million|billion))?)',r'\1 dollars',t)
    t=t.replace('%',' percent ').replace('$','')
    def f(q):
        s=q.group().replace(',','');k=re.match(r'(\d+)(st|nd|rd|th)$',s)
        if k: return ' '+num2words(int(k.group(1)),to='ordinal')+' '
        v=float(s)
        if v==int(v) and 1900<v<2100 and '.' not in s: return ' '+num2words(int(v),to='year')+' '
        return ' '+num2words(int(s) if '.' not in s else v)+' '
    t=re.sub(r'\d[\d,]*(?:\.\d+)?(?:st|nd|rd|th)?\b',lambda q:f(q) if q.group().strip(',') else '',t);return re.sub(r'[^a-z]','',re.sub(r'\band\b','',t.lower()))
SAME=.97
def listen(p,g):
    p_=p
    w=wave.open(str(p));sr=w.getframerate();x=np.frombuffer(w.readframes(1<<30),np.int16).astype(np.float32)/32768 if w.getsampwidth()==2 else None
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(p),'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    s,_=m.transcribe(y,beam_size=2,word_timestamps=True,condition_on_previous_text=False);W=[q for z in s for q in z.words];t=' '.join(q.word.strip() for q in W);r=difflib.SequenceMatcher(None,norm(S.spoken(g)),norm(t),autojunk=False).ratio()
    d=len(y)/16000;e=np.array([np.sqrt((y[i:i+320]**2).mean()) for i in range(0,len(y)-320,320)]);q=e>e.max()*.02;i=np.flatnonzero(q);hole=max(np.diff(i))*.02 if len(i)>1 else 0;cps=len(g)/((i[-1]-i[0])*.02+1e-6) if len(i) else 0
    bad=[]
    z=y[:int(12*16000)];p,v,_=librosa.pyin(z,fmin=60,fmax=400,sr=16000,hop_length=512);p=p[v];hz=float(np.median(p)) if len(p) else 0;st=12*np.log2(p/hz) if hz else [0];mel=float(np.percentile(st,90)-np.percentile(st,10))
    sm=p_.with_suffix('.same');sim=float(sm.read_text()) if sm.exists() else 1.;lo,hi=(80,128) if S.WHO=='warm' else (75,175)
    if not lo<hz<hi or sim<SAME: bad.append('not his voice')
    if d>3 and mel<4.5: bad.append('flat')
    if r<.955: bad.append('words')
    if not 10.5<cps<26: bad.append('pace')
    if hole>1.05: bad.append('hole')
    if len(i) and len(q)-i[-1]<2 and e[-3:].mean()>e.max()*.08: bad.append('cut off')
    return dict(hz=round(hz),same=sim,mel=round(mel,1),r=round(r,3),d=round(d,2),cps=round(cps,1),hole=round(float(hole),2),bad=bad,text=t,words=[dict(word=q.word.strip(),start=round(q.start,3),end=round(q.end,3)) for q in W])
if __name__=='__main__':
    J=S.jobs();t0=time.time()
    while 1:
        left=0
        for b,i,g in J:
            p=S.path(b,i);j=p.with_suffix('.json')
            if j.exists(): continue
            if not p.exists(): left+=1;continue
            R=listen(p,g);q=p.with_suffix('.try');a=int(q.read_text()) if q.exists() else 0;best=p.with_suffix('.best.json')
            if R['bad']:
                print(b,i,a,R['bad'],R['r'],R['cps'],R['hole'],'|',R['text'][:150],flush=True);old=json.loads(best.read_text()) if best.exists() else None
                if not old or (len(R['bad']),-R['r'])<(len(old['bad']),-old['r']): best.write_text(json.dumps(R));p.with_suffix('.best.wav').write_bytes(p.read_bytes())
                if a<5: q.write_text(str(a+1));p.unlink();left+=1;continue
                R=json.loads(best.read_text());p.write_bytes(p.with_suffix('.best.wav').read_bytes());print('kept the best of six',b,i,R['bad'],R['r'],flush=True)
            j.write_text(json.dumps(R))
        if not left or 'once' in sys.argv: break
        time.sleep(4)
    print('left',left)
