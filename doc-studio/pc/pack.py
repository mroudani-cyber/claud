"""pack.py OUT.zip FROM TO [intro]    everything the frames FROM…TO need, found by watching a real run, with Windows' own Python, tools and starter.  Kit parts come from $KIT (dl/py, dl/site)"""
import sys,os,subprocess,re,json,shutil,zipfile
from pathlib import Path
P=Path(__file__).resolve().parent;D=P.parent;F=D/'film3d';K=Path(os.environ['KIT']);O=Path(sys.argv[1]);A,B=int(sys.argv[2]),int(sys.argv[3]);intro=len(sys.argv)>4
S='''import sys,json;sys.path[:0]=['.','../dream'];import film,cast as CA
F=film.Film(270);A,B=%d,%d;T=set()
for q in F.Q:
    a,e=q['a']*24,q['e']*24
    if e>=A and a<=B: T|={int(max(A,min(B-1,x))) for x in (a-4,a+1,a+9,(a+e)/2,e-3)}|{int(max(A,min(B-1,x['a']*24+14))) for x in q['S']}
for f in sorted(T): F.frame(f/24)
json.dump({str(int(q['S'][0]['a']*CA.FPS)):q['cast'] for q in F.Q if q['room']=='cast'},open(CA.OUT/'ids.json','w'));print('T',int(F.T*24),len(T))'''%(A,B)
t=K/'trace.txt';r=subprocess.run(['strace','-f','-qq','-e','trace=openat,stat,newfstatat','-e','status=successful','-o',str(t),sys.executable,'-B','-c',S],cwd=F,capture_output=True,text=True)
if r.returncode: sys.exit(r.stderr[-3000:])
film=int(r.stdout.split('T ')[-1].split()[0]);X=set()
for l in open(t,errors='replace'):
    m=re.search(r'"([^"]+)"',l)
    if m:
        p=Path(os.path.normpath(F/m[1]))
        if p.is_file() and D in p.parents and '__pycache__' not in p.parts and p.suffix!='.lock': X.add(p)
X|={F/'out/cast/ids.json',F/'assets/depth/names.json',*(D/'dream/assets/fonts').iterdir()};X|={Path(str(q)[:-4]) for q in X if q.name.endswith('.mp3.npy')}                # the sound itself, not its unpacked copy
X={q for q in X|{*F.glob('*.py')} if q.is_file() and not q.name.endswith('.mp3.npy')}
if intro: X|={*(D/'intro/out/fin').glob('*.jpg'),D/'intro/out/intro.mp4',F/'out/mix.wav'}
job=dict(name='film.mp4' if intro else 'test.mp4',film=film,intro=intro,workers=3,preview='',part=120 if intro else 40);job['from'],job['to']=A,B
top=O.stem;Z=zipfile.ZipFile(O,'w',zipfile.ZIP_DEFLATED,compresslevel=4)
def put(p,n): Z.write(p,f'{top}/{n}',zipfile.ZIP_STORED if p.suffix in('.mp4','.jpg','.png','.mp3','.npz') else None)
for p in sorted(X): put(p,'film/doc-studio/'+p.relative_to(D).as_posix())
py=next((K/'dl/py').glob('cpython-3.13.*windows*'));skip=re.compile(r'/(test|tests|idlelib|tkinter|ensurepip|tcl|include|libs|__pycache__|Doc|turtledemo|lib2to3|pip|pybind11|bin)(/|$)|\.pdb$|\.pyi$|\.lib$|\.h$|\.lock$')
for src,dst in((py,'python'),(K/'dl/site','python-packages')):
    for p in sorted(src.rglob('*')):
        n=p.relative_to(src).as_posix()
        if not p.is_file() or skip.search('/'+n) or 'imageio_ffmpeg' in n or 'opencv_videoio' in n: continue
        put(p,f"{dst}/{n.replace('Lib/site-packages/','')  if dst!='python' else n}")
put(next((K/'dl/site/imageio_ffmpeg/binaries').glob('*.exe')),'tools/ffmpeg.exe')
for n in('RENDER.bat','render_pc.py'): put(P/n,n)
Z.writestr(f'{top}/job.json',json.dumps(job));Z.close();print(len(X),'film files',round(sum(p.stat().st_size for p in X)/1e6),'MB; zip',round(O.stat().st_size/1e6),'MB; film',film,'frames')
