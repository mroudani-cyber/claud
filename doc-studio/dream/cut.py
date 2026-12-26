"""Long takes back into beats.   cut.py out/narr/NN.mp3 FIRST LAST → one mp3 + word times per beat, under the narrator's own keys (voice.VOICE)"""
import sys,re,json,subprocess,difflib,numpy as np
from pathlib import Path
import voice
from faster_whisper import WhisperModel
SR=48000
def let(t): return re.sub(r'[^a-z0-9]','',t.lower())
def beats_of(mp3,T,m):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(mp3),'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    s,_=m.transcribe(x,beam_size=2,word_timestamps=True,condition_on_previous_text=False);W=[w for g in s for w in g.words]
    a=''.join(let(t) for t in T);b='';o=[]
    for i,w in enumerate(W): l=let(w.word);b+=l;o+=[i]*len(l)
    M=[q for q in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks() if q.size>=3];X=[];Y=[]
    for q in M: X+=range(q.a,q.a+q.size);Y+=range(q.b,q.b+q.size)
    e=np.sqrt(np.convolve(x*x,np.ones(480)/480,'same'));P=[0.];n=0
    for t in T[:-1]:                                                        # the seam: the quietest spot between the last word of one beat and the first of the next
        n+=len(let(t));j=o[min(len(o)-1,int(round(np.interp(n,X,Y))))];u,v=W[j-1].end-.05,W[j].start+.05;v=max(v,u+.1);i=int(u*16000);z=e[i:int(v*16000)];q=np.flatnonzero(z<=z.min()*1.6+1e-5);P.append((i+q[len(q)//2])/16000)
    P.append(len(x)/16000);return W,P,difflib.SequenceMatcher(None,a,b,autojunk=False).ratio()
if __name__=='__main__':
    f=Path(sys.argv[1]);A,B=int(sys.argv[2]),int(sys.argv[3]);T=[voice.text(t) for t in voice.beats()][A:B+1];m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=int(sys.argv[4]) if len(sys.argv)>4 else 4)
    W,P,r=beats_of(f,T,m);print(f.name,'match %.3f'%r)
    for t,a,b in zip(T,P,P[1:]):
        k=voice.key(t);subprocess.run(['ffmpeg','-v','error','-y','-ss','%.3f'%a,'-t','%.3f'%(b-a),'-i',str(f),'-ar','44100','-ac','1','-b:a','192k',str(voice.VO/f'{k}.mp3')],check=True)
        w=[dict(word=q.word.strip(),start=round(max(0,q.start-a),3),end=round(min(b,q.end)-a,3)) for q in W if a-.05<=(q.start+q.end)/2<b];tx=' '.join(q['word'] for q in w)
        (voice.VO/f'{k}.json').write_text(json.dumps(dict(text=tx,duration=b-a,words=w)));q=difflib.SequenceMatcher(None,let(t),let(tx),autojunk=False).ratio();print(k,'%.2f %5.1fs'%(q,b-a),'' if q>.97 else '<<< '+tx[:160])
