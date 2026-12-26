"""Narration with a free voice that runs here (engines.py; NARRATOR=…).   say.py N K → out/NARRATOR/BBB_S.wav: beat, sentence group, attempt.   check.py listens to them and asks again for the bad ones"""
import sys,re,time,json,os
from pathlib import Path
H=Path(__file__).parent;sys.path.insert(0,str(H));import voice
WHO=os.environ.get('NARRATOR','warm');D=H/f'out/{WHO}';D.mkdir(parents=True,exist_ok=True)
NUM=[('99.99 percent','ninety-nine point nine nine percent'),('December 11th','December eleventh'),('December 23rd','December twenty-third'),('April 23rd','April twenty-third'),('April 24th','April twenty-fourth'),('May 30th','May thirtieth'),('October 9th','October ninth'),('October 10th','October tenth'),('versus 5 Hunters','versus five hunters'),
 ('2019','twenty nineteen'),('2020','twenty twenty'),('2021','twenty twenty-one'),('2023','twenty twenty-three'),('2025','twenty twenty-five'),('2026','twenty twenty-six'),(' EP ',' E.P. '),('Dream SMP','Dream S.M.P.'),('WIRED','Wired'),('MinecrAvenger','Minecravenger'),('danhem nine','Danhem Nine'),('masterwyatt','Master Wyatt'),('GeorgeNotFound','George Not Found'),('scriptline','Scriptline')]
def spoken(t):
    for a,b in NUM: t=t.replace(a,b)
    return t
def groups(t,n=230):
    """one breath at a time: whole sentences, together up to a length the voice carries well"""
    o=[]
    for s in re.split(r'(?<=[.?!])\s+',t):
        if o and len(o[-1])+len(s)<n: o[-1]+=' '+s
        else: o.append(s)
    return o
EXTRA={900:'In April of 2021, Dream uploaded a recording, and called it uncut.',901:'Twelve million people watched it, as proof that his videos were real.',902:'But five years later, a few people looked at the hunger bar, and found out that the recording had been cut.',903:'The full story is on YouTube. The channel is called M.C. Case.',904:'The full story is on this channel.'}
def jobs():
    o=[(b,i,g) for b,t in enumerate(voice.text(x) for x in voice.beats()) for i,g in enumerate(groups(t))]
    return [(b,0,g) for b,g in EXTRA.items()]+o
def path(b,i): return D/f'{b:03d}_{i}.wav'
if __name__=='__main__':
    n,k=int(sys.argv[1]),int(sys.argv[2]);import engines;say=engines.load(WHO,int(sys.argv[3]) if len(sys.argv)>3 else 1);idle=0
    while idle<40:
        did=0;L=[]
        J=jobs();J.sort(key=lambda x:(not path(x[0],x[1]).with_suffix('.try').exists(),-len(x[2]))) if WHO=='warm' else 0          # equally long lines together: nobody waits for the longest
        for b,i,g in J:                                                     # always from the top: a take that failed the check comes first
            p=path(b,i);q=p.with_suffix('.try');a=int(q.read_text()) if q.exists() else 0
            if p.exists(): continue
            try: os.close(os.open(p.with_suffix('.lock'),os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
            L.append((b,i,g,p,a))
            if len(L)>=(int(os.environ.get('GROUP','10')) if WHO=='warm' else 1): break
        if L:
            t=time.time();T=[p.with_suffix('.tmp.wav') for *_,p,a in L];z=sum(1000*b+10*i+a for b,i,g,p,a in L);dur=say([spoken(x[2]) for x in L],z,T) if len(L)>1 else say(spoken(L[0][2]),z,T[0]);did=len(L)
            for (b,i,g,p,a),x in zip(L,T): os.replace(x,p);p.with_suffix('.lock').unlink(missing_ok=True)
            print([(b,i,a) for b,i,g,p,a in L],round(dur,1),round(time.time()-t,1),flush=True)
        idle=0 if did else idle+1
        if not did: time.sleep(5)
