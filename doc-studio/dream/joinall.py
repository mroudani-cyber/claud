"""every beat whose pieces are all recorded; the others get an older narrator for the time being, only to have a length"""
import voice,join,say as S,shutil,hashlib,sys
from concurrent.futures import ThreadPoolExecutor
B=[voice.text(t) for t in voice.beats()];J={}
for b,i,g in S.jobs(): J.setdefault(b,[]).append((S.path(b,i),g))
def one(b):
    k=voice.key(B[b])
    if all(p.with_suffix('.json').exists() for p,_ in J[b]): x,W=join.beat(J[b]);join.save(k,x,W);return 1
    o=hashlib.md5((B[b]+str(voice.SPEED)).encode()).hexdigest()[:12]
    for e in('mp3','json'): shutil.copy(voice.VO/f'{o}.{e}',voice.VO/f'{k}.{e}')
    return 0
with ThreadPoolExecutor(4) as P: r=list(P.map(one,range(len(B))))
print('new narrator:',sum(r),'of',len(B),'missing:',[i for i,x in enumerate(r) if not x][:12])
