"""Narration: one take per beat (Fish Audio official narrator 'Ethan', free model), then word timings from Whisper."""
import os,re,json,subprocess,hashlib,sys,time,difflib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
H=Path(__file__).parent;VO=H/'assets/vo';VO.mkdir(parents=True,exist_ok=True);SPEED=1;VOICE=os.environ.get('NARRATOR','warm')      # who tells the film: every narrator has his own set of takes
def beats():
    return [t for t in re.findall(r'(?:^b\(|^ch\(\d,[\'"][^\n]*\n\s+)"((?:[^"\\]|\\.)*)"',open(H/'script.py').read(),re.M)]
def text(t): return re.sub(r'\s+',' ',t.replace('|',' ')).strip()
def curl(a,inp=None): return subprocess.run(['curl','-s','-m','150',*a],capture_output=True,input=inp)
def key(t): return hashlib.md5((t+str(SPEED)+(VOICE if VOICE!='ethan' else '')).encode()).hexdigest()[:12]
def one(t):
    txt=re.sub(r'\s+',' ',t.replace('|',' ')).strip();k=key(txt);mp=VO/f'{k}.mp3';js=VO/f'{k}.json'
    for i in range(7):
        if mp.exists() and mp.stat().st_size>5000: break
        body=json.dumps({'text':txt,'reference_id':'536d3a5e000945adb7038665781a4aca','format':'mp3','mp3_bitrate':192,'normalize':True,'temperature':.7,'top_p':.7})
        r=curl(['-o',str(mp),'-w','%{http_code}','-H','Authorization: Bearer x','-H','content-type: application/json','-H','model: s2.1-pro-free','--data','@-','https://api.fish.audio/v1/tts'],body.encode())
        if r.stdout!=b'200': print('tts',r.stdout,mp.read_bytes()[:160] if mp.exists() else '',flush=True); mp.unlink(missing_ok=True); time.sleep(6*(i+1))
    return k,txt
def check(k,txt):
    js=VO/f'{k}.json'
    a=re.findall(r"[a-z0-9]+",txt.lower().replace("'",""));w=re.findall(r"[a-z0-9]+",json.loads(js.read_text())['text'].lower().replace("'",""))
    q=difflib.SequenceMatcher(None,''.join(a),''.join(w),autojunk=False).ratio()
    return k,q,json.loads(js.read_text())['duration'],txt,json.loads(js.read_text())['text']
if __name__=='__main__':
    # voice.py say | voice.py check      (asr.py in between writes the word times)
    B=beats()
    if sys.argv[1]=='say':
        with ThreadPoolExecutor(4) as P:R=list(P.map(one,B))
        print(len(R),'takes')
    else:
        R=[check(key(text(t)),text(t)) for t in B];print('total %.2f min'%(sum(r[2] for r in R)/60))
        for k,q,d,t,w in sorted(R,key=lambda r:r[1])[:int(sys.argv[2]) if len(sys.argv)>2 else 12]: print(round(q,3),k,round(d,1),'\n  S',t[:330],'\n  W',w[:330])
