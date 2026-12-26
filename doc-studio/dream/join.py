"""The checked pieces, put together again: one mp3 + word times per beat, with the breath a person takes between sentences.   join.py [FIRST LAST]"""
import sys,json,subprocess,numpy as np
import voice,say as S
SR=24000                                                                 # his own pace is kept: stretching a voice makes it sound electric
def trim(x):
    e=np.array([np.sqrt((x[i:i+240]**2).mean()) for i in range(0,len(x)-240,240)]);i=np.flatnonzero(e>e.max()*.012);a=max(0,i[0]*240-int(.03*SR));b=min(len(x),(i[-1]+1)*240+int(.10*SR));y=x[a:b].copy();f=int(.008*SR);y[:f]*=np.linspace(0,1,f);y[-3*f:]*=np.linspace(1,0,3*f);return y,a/SR
def rms(x): e=x[np.abs(x)>.02];return np.sqrt((e**2).mean())+1e-6
def beat(L,room=99.):
    out=[];W=[];t=0.
    for p,g in L:
        j=json.loads(p.with_suffix('.json').read_text());v=max(1.,j['d']/room);x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(p),'-af',f'rubberband=tempo={v:.4f}:formant=preserved:pitchq=quality' if abs(v-1)>.004 else 'anull','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32);y,a=trim(x);y=y*(.11/rms(y));v=v if abs(v-1)>.004 else 1.
        if out: gap=.42;out.append(np.zeros(int(gap*SR),np.float32));t+=gap
        W+=[dict(word=w['word'],start=round(max(0,w['start']/v-a)+t,3),end=round(max(0,min(len(y)/SR,w['end']/v-a))+t,3)) for w in j['words']];out.append(y);t+=len(y)/SR
    return np.concatenate(out),W
def save(k,x,W):
    (voice.VO/f'{k}.mp3.npy').unlink(missing_ok=True);    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-ar','44100','-b:a','192k',str(voice.VO/f'{k}.mp3')],input=x.astype(np.float32).tobytes(),check=True);(voice.VO/f'{k}.json').write_text(json.dumps(dict(text=' '.join(w['word'] for w in W),duration=len(x)/SR,words=W)))
if __name__=='__main__':
    B=[voice.text(t) for t in voice.beats()];A,Z=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,len(B)-1);J={};tot=0
    for b,i,g in S.jobs(): J.setdefault(b,[]).append((S.path(b,i),g))
    for b in range(A,Z+1): x,W=beat(J[b]);save(voice.key(B[b]),x,W);tot+=len(x)/SR
    for b,g in S.EXTRA.items():
        if J[b][0][0].exists(): x,W=beat(J[b]);save(voice.key(g),x,W)
    print('beats %d-%d, %.1f min'%(A,Z,tot/60))
