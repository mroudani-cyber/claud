"""is every line cut on the words it says?  compares each cut with the timed words"""
import film as F,json,re,sys
DF=F.DF;from script import B
import subprocess,difflib,numpy as np,time,scipy.io.wavfile as w_
from concurrent.futures import ThreadPoolExecutor
O=F.HERE/'out/vc';O.mkdir(exist_ok=True,parents=True);J=[];n=0
for b in B:
    if not b[0]: continue
    raw=b[0];k=DF.key(re.sub(r'\s+',' ',raw.replace('|',' ')).strip());x=DF.pcm(DF.VO/f'{k}.mp3');js=json.load(open(DF.VO/f'{k}.json'));P=raw.split('|');I=DF.speech(x);m=DF.marks(raw,js);C=DF.seams(I,x,raw,js,len(x)/DF.SR);D=[0]*len(P)
    for j in range(1,len(P)):
        c=C[j];n+=1;l,h=c if isinstance(c,tuple) else (c,c)
        if h-l<.10 or max(0,l-m[j],m[j]-h)>.12: D[j]=D[j-1]=1
    for j in range(len(P)):
        if D[j]: a=C[j][1] if isinstance(C[j],tuple) else C[j];e=C[j+1][0] if isinstance(C[j+1],tuple) else C[j+1];J.append((k,j,P[j].strip(),x[int(max(0,a-.035)*DF.SR):int((e+.085)*DF.SR)]))
import sys;A_=set(sys.argv[1:]);J=[q for q in J if not A_ or any(z in q[2] for z in A_)];print(n,'cuts,',len(J),'pieces to listen to',flush=True)
def hear(q):
    k,j,t,x=q;f=O/f'{k}_{j}.wav';y=np.concatenate([np.zeros(9600),x,np.zeros(14400)]).astype(np.float32);w_.write(f,DF.SR,(y*32000).astype(np.int16))
    for i in range(8):
        r=subprocess.run(['curl','-s','-m','40','https://api.groq.com/openai/v1/audio/transcriptions','-H','Authorization: Bearer x','-F',f'file=@{f}','-F','model='+['whisper-large-v3-turbo','whisper-large-v3'][i%2],'-F','language=en'],capture_output=True)
        try: return t,json.loads(r.stdout)['text'].strip(),k,j
        except Exception: time.sleep(4+5*i)
    return t,'(no answer)',k,j
N=lambda s:DF.letters(s)
with ThreadPoolExecutor(4) as p:
    for t,h,k,j in p.map(hear,J):
        print(".",end="",flush=True)
        a,b_=t.lower().split(),h.lower().split();f=lambda q:re.sub('[^a-z0-9]','',q)
        if not b_ or f(a[0])!=f(b_[0]) or f(a[-1])!=f(b_[-1]): print(k,j,'|',t[:70],'  →  ',h[:70])
