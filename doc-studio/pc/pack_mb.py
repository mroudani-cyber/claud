"""pack_mb.py DIR [final]   the whole Matchbox film as a folder for a Windows PC.  Big parts come ready packed from $MBKIT (pack, rooms, tools .tar.xz and clips/*.mp4); `final` also needs every line recorded and every part mixed, and writes DIR.zip"""
import sys,os,json,math,shutil,tarfile,wave,zipfile,re,subprocess as sp,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent;D=P.parent;M=D/'matchbox';K=Path(os.environ['MBKIT']);T=Path(sys.argv[1]);final='final' in sys.argv;sys.path.insert(0,str(M))
import cues,cues2
from cues2 import Cue
shutil.rmtree(T,ignore_errors=True);(T/'data/clips').mkdir(parents=True);Z=T/'film/doc-studio';link=lambda a,b:(b.parent.mkdir(parents=True,exist_ok=True),shutil.copyfile(a,b))
E1=int(cues.END*24) if hasattr(cues,'END') else int(143.60225*24);L=[('p1',E1)]+[(p,int(Cue(p).END*24)) for p in(('p2','p3','p4','p5') if final else ('p2','p3'))]
if final:
    miss=[j[1] for p in('p2','p3','p4','p5') for j in Cue(p).J if j[0]=='v' and j[1] not in cues2._w];assert not miss,miss
F=[f for f in json.loads((K/'files.json').read_text()) if not any(q in f for q in('assets/rooms/','/out/vo/','assets/mc/'))]
F=sorted(set(F)|{str(q.relative_to(D)) for d in('matchbox/out/chat','matchbox/out/sign','intro/assets/skin','intro/assets/fonts') for q in(D/d).iterdir() if q.is_file()})
for f in F: link(D/f,Z/f)
for f in(M/'out/vo').glob('*.wav'):                                                       # only their lengths are needed: the sound is mixed already
    if re.search(r'_\d+$',f.stem): continue
    x=wave.open(str(f));n=x.getnframes();w=wave.open(str((Z/'matchbox/out/vo').mkdir(parents=True,exist_ok=True) or Z/'matchbox/out/vo'/f.name),'wb');w.setnchannels(1);w.setsampwidth(1);w.setframerate(x.getframerate());w.writeframes(b'\x80'*n);w.close()
for f in(M/'out/vo').glob('*.json'): link(f,Z/'matchbox/out/vo'/f.name)
with tarfile.open(T/'data/textures.tar.xz','w:xz',preset=3) as t: t.add(D/'dream/assets/mc','film/doc-studio/dream/assets/mc')
for w in('pack','rooms','tools'): link(K/f'{w}.tar.xz',T/'data'/{'pack':'python-packages','rooms':'rooms','tools':'video-tool'}[w].__add__('.tar.xz'))
names=(K/'names').read_text().split();cl={};early=''.join((M/f).read_text() for f in('part1.py','part2.py','part3.py','kit2.py','kitmb.py','world.py'));LATE=[c for c in names if f"'{c}'" not in early]
if not final: names=[c for c in names if c not in LATE]
for c in names: link(K/f'clips/{c}.mp4',T/f'data/clips/{c}.mp4');cl[c]=len(list((M/'out/clips'/c).glob('*.jpg')))
py=next((K.parent/'pckit/dl/py').glob('cpython-3.13.*windows*'));skip=re.compile(r'/(test|tests|idlelib|tkinter|ensurepip|tcl|include|libs|__pycache__|Doc|turtledemo|lib2to3|pip|bin)(/|$)|\.pdb$|\.pyi$|\.lib$|\.h$|\.lock$')
for q in sorted(py.rglob('*')):
    n=q.relative_to(py).as_posix()
    if q.is_file() and not skip.search('/'+n): link(q,T/'python'/n)
(T/'RENDER.bat').write_bytes((P/'RENDER.bat').read_bytes().replace(b'render_pc.py',b'render_mb.py').replace(b'MC Case - film',b'The Player on the Right'))
for n in('render_mb.py','mb_work.py'): link(P/n,T/n)
if 1:
    A=[]
    for p,n in L:
        w=wave.open(str(M/('out/p1.wav' if p=='p1' else f'out/mix/{p}.wav')));assert w.getframerate()==48000 and w.getnchannels()==2;a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2)
        assert abs(len(a)/48000-n/24)<.2,(p,len(a)/48000,n/24);A.append(np.concatenate([a[:n*2000],np.zeros((max(0,n*2000-len(a)),2),np.int16)]))
    a=np.concatenate(A);w=wave.open(str(K/'all.wav'),'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(48000);w.writeframes(a.tobytes());w.close();sp.run(['ffmpeg','-v','error','-y','-i',str(K/'all.wav'),'-c:a','aac','-b:a','256k',str(T/'data/sound.m4a')],check=True)
J=[(p,j,min(240,n-j*240)) for p,n in L for j in range(math.ceil(n/240))];(T/'job.json').write_text(json.dumps(dict(whole=final,name='The Player on the Right.mp4' if final else 'The Player on the Right - to round four.mp4',workers=5,pieces=J,clips=cl)))
SMALL=[q for q in T.rglob('*') if q.is_file() and q.relative_to(T).parts[0] not in('python','data') or q==T/'data/sound.m4a' or q.parent==T/'data/clips' and q.stem in LATE];print(L,'film',sum(n for _,n in L)/24,'pieces',len(J))
def pack(o,Q,top):
    z=zipfile.ZipFile(o,'w',zipfile.ZIP_DEFLATED,compresslevel=6)
    for q in sorted(Q):
        if q.is_file() and q.name!='RENDER.bat' or top: q.is_file() and z.write(q,f'{top}{q.relative_to(T).as_posix()}',zipfile.ZIP_STORED if q.suffix in('.xz','.mp4','.m4a','.png') else None)
    z.close();print(Path(o).name,round(Path(o).stat().st_size/1e6),'MB')
if final: pack(str(T.parent/'Matchbox-Ending.zip'),SMALL,'')
else: pack(str(T.parent/f'{T.name}.zip'),T.rglob('*'),T.name+'/')
