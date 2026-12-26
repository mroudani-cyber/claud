"""word times for every take, made here (faster-whisper): asr.py [dir]"""
import sys,json,time,subprocess,numpy as np
from pathlib import Path
from faster_whisper import WhisperModel
V=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).parent/'assets/vo');n,k=int(sys.argv[2]),int(sys.argv[3]);m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=2);t0=time.time()
keys=[l.strip() for l in open(sys.argv[4])]
for q in keys[k::n]:
    f=V/f'{q}.mp3';j=V/f'{q}.json'
    if j.exists(): continue
    while not f.exists() or time.time()-f.stat().st_mtime<2:
        time.sleep(1)
        if time.time()-t0>900: sys.exit('no take')
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(f),'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    s,_=m.transcribe(x,beam_size=2,word_timestamps=True,condition_on_previous_text=False);W=[];T=''
    for g in s: T+=g.text;W+=[dict(word=w.word.strip(),start=round(float(w.start),3),end=round(float(w.end),3)) for w in g.words]
    j.write_text(json.dumps(dict(text=T.strip(),duration=len(x)/16000,words=W)))
