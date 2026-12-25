"""Narration: one take per beat (Fish Audio official narrator 'Ethan', free model), then word timings from Whisper."""
import re,json,subprocess,hashlib,sys,time,difflib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
H=Path(__file__).parent;VO=H/'assets/vo';VO.mkdir(parents=True,exist_ok=True);SPEED=1
def beats():
    s=open(H/'script.py').read();return re.findall(r'^b\("((?:[^"\\]|\\.)*)"',s,re.M)
def curl(a,inp=None): return subprocess.run(['curl','-s','-m','150',*a],capture_output=True,input=inp)
def key(t): return hashlib.md5((t+str(SPEED)).encode()).hexdigest()[:12]
def one(t):
    txt=re.sub(r'\s+',' ',t.replace('|',' ')).strip();k=key(txt);mp=VO/f'{k}.mp3';js=VO/f'{k}.json'
    for i in range(7):
        if mp.exists() and mp.stat().st_size>5000: break
        body=json.dumps({'text':txt,'reference_id':'536d3a5e000945adb7038665781a4aca','format':'mp3','mp3_bitrate':192,'normalize':True,'temperature':.7,'top_p':.7})
        r=curl(['-o',str(mp),'-w','%{http_code}','-H','Authorization: Bearer x','-H','content-type: application/json','-H','model: s2.1-pro-free','--data','@-','https://api.fish.audio/v1/tts'],body.encode())
        if r.stdout!=b'200': print('tts',r.stdout,mp.read_bytes()[:160] if mp.exists() else '',flush=True); mp.unlink(missing_ok=True); time.sleep(6*(i+1))
    for i in range(16):
        if js.exists(): break
        mdl=['whisper-large-v3-turbo','whisper-large-v3'][i%2]
        r=curl(['https://api.groq.com/openai/v1/audio/transcriptions','-H','Authorization: Bearer x','-F',f'file=@{mp}','-F','model='+mdl,'-F','language=en','-F','response_format=verbose_json','-F','timestamp_granularities[]=word'])
        try: d=json.loads(r.stdout);d['words'];js.write_text(json.dumps(d))
        except Exception: print('asr',r.stdout[:160],flush=True); time.sleep(min(60,8*(i+1)))
    a=re.findall(r"[a-z0-9]+",txt.lower().replace("'",""));w=re.findall(r"[a-z0-9]+",json.loads(js.read_text())['text'].lower().replace("'",""))
    q=difflib.SequenceMatcher(None,''.join(a),''.join(w),autojunk=False).ratio()
    return k,q,json.loads(js.read_text())['duration'],txt,json.loads(js.read_text())['text']
if __name__=='__main__':
    with ThreadPoolExecutor(2) as P:R=list(P.map(one,beats()))
    print('total',sum(r[2] for r in R)/60,'min');
    for k,q,d,t,w in sorted(R,key=lambda r:r[1])[:14]: print(round(q,3),k,'\n  S',t[:230],'\n  W',w[:230])
