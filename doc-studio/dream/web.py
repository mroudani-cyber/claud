"""Turns finished render pieces into two-minute web chunks and writes the player's data. Safe to run while the render is going."""
import json,subprocess,sys
from pathlib import Path
from film import plan,OUT
W=OUT/'web';W.mkdir(exist_ok=True);F,V,M,T=plan();n=int(T*30);S=sorted(range(0,n,450));G=[S[i:i+8] for i in range(0,len(S),8)];done=[]
for i,g in enumerate(G):
    p=W/f'v{i:02d}.mp4';src=[OUT/f'seg/{a:06d}.mp4' for a in g]
    if not p.exists():
        if not all(s.exists() for s in src): break
        l=W/'l.txt';l.write_text(''.join(f"file '{s.resolve()}'\n" for s in src));t=W/'tmp.mp4'
        subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(l),'-an','-vf','scale=1280:-2','-c:v','libx264','-preset','veryfast','-crf','25','-maxrate','1700k','-bufsize','4M','-g','60','-pix_fmt','yuv420p','-movflags','+faststart',str(t)],check=True);t.rename(p)
        l.unlink()
    done.append(p.name)
ch=[[0,'Cold open']]+[[round(q['t'],2),q['s'].x.strip('“”').capitalize().replace('dream','Dream')] for q in F if type(q['s']).__name__=='X']+[[round(F[-1]['t'],2),'Sources and credits']]
cap=[]
for b in (OUT/'captions.srt').read_text().split('\n\n'):
    L=b.strip().split('\n')
    if len(L)<3: continue
    s=lambda x:(lambda h,m,q:round(int(h)*3600+int(m)*60+float(q.replace(',','.')),2))(*x.split(':'));a,e=L[1].split(' --> ');cap.append([s(a),s(e),' '.join(L[2:])])
(W/'film.json').write_text(json.dumps([{'length':round(n/30,2),'chunk':120,'chunks':done,'chapters':ch,'captions':cap}],ensure_ascii=False).replace('], [','],\n['))
print(len(done),'of',len(G),[round((W/x).stat().st_size/1e6,1) for x in done],ch)
