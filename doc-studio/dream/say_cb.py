"""Narration with a free voice that runs here (Chatterbox Turbo, MIT).   say_cb.py N K → out/cb/BBB_S.T.wav: beat, sentence group, attempt.   check_cb.py listens to them and asks again for the bad ones"""
import sys,re,time,json,os
from pathlib import Path
H=Path(__file__).parent;sys.path.insert(0,str(H));import voice
D=H/'out/cb';D.mkdir(parents=True,exist_ok=True)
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
    n,k=int(sys.argv[1]),int(sys.argv[2]);import torch,torchaudio as ta;torch.set_num_threads(int(sys.argv[3]) if len(sys.argv)>3 else 1)
    from chatterbox.tts_turbo import ChatterboxTurboTTS as C
    m=C.from_pretrained('cpu');idle=0
    while idle<40:
        did=0
        for b,i,g in jobs():
            p=path(b,i);q=p.with_suffix('.try');a=int(q.read_text()) if q.exists() else 0
            if p.exists(): continue
            try: os.close(os.open(p.with_suffix('.lock'),os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
            t=time.time();torch.manual_seed(1000*b+10*i+a);w=m.generate(spoken(g),temperature=.8 if a<3 else .65);tmp=p.with_suffix('.tmp.wav');ta.save(str(tmp),w,m.sr);os.replace(tmp,p);p.with_suffix('.lock').unlink(missing_ok=True);did+=1
            print(b,i,a,round(w.shape[1]/m.sr,1),round(time.time()-t,1),flush=True);break      # from the top again: a take that failed the check comes first
        idle=0 if did else idle+1
        if not did: time.sleep(5)
