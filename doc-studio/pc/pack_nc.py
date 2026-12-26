"""pack_nc.py DIR: the Nocom film as a folder and a zip for a Windows PC.  $NCKIT/wh: wheels, $NCPY: Python for Windows, $NCFF: ffmpeg.exe, $NCTR: lists of the files the scenes open"""
import sys,os,json,shutil,re,zipfile,subprocess as sp
from pathlib import Path
P=Path(__file__).resolve().parent;D=P.parent;T=Path(sys.argv[1]);sys.path.insert(0,str(D/'nocom'));import film
shutil.rmtree(T,ignore_errors=True);Z=T/'film/doc-studio';cp=lambda a,b:(b.parent.mkdir(parents=True,exist_ok=True),shutil.copyfile(a,b))
F=set()
for f in Path(os.environ['NCTR']).glob('tr_*.json'): F|=set(json.loads(f.read_text()))
F={Path(f) for f in F if '__pycache__' not in f and '.lock' not in f};F|={*(D/'nocom').glob('*.py'),D/'nocom/out/vo/words.json',*(D/'nocom/out/pr').glob('*.png'),*(D/'intro/assets/fonts').iterdir(),*[q for k in('block','item','entity') for q in (D/'dream/assets/mc'/k).rglob('*')],*(D/'intro/assets/skin').glob('nc_*'),*(D/'intro/assets/skin').glob('P*.png'),D/'intro/assets/skin/Steve.png'}
for f in F:
    if f.is_file(): cp(f,Z/f.relative_to(D))
py=next(Path(os.environ['NCPY']).glob('cpython-3.13.*windows*'));skip=re.compile(r'/(test|tests|idlelib|tkinter|ensurepip|tcl|include|libs|__pycache__|Doc|turtledemo|lib2to3|pip|bin)(/|$)|\.pdb$|\.pyi$|\.lib$|\.h$|\.lock$')
for q in py.rglob('*'):
    n=q.relative_to(py).as_posix()
    if q.is_file() and not skip.search('/'+n): cp(q,T/'python'/n)
for w in (Path(os.environ['NCKIT'])/'wh').glob('*.whl'):
    with zipfile.ZipFile(w) as z: z.extractall(T/'python-packages')
for q in [*(T/'python-packages').rglob('*.pyi'),*(T/'python-packages').rglob('tests/*')]: q.is_file() and q.unlink()

for w in (Path(os.environ['NCKIT'])/'vc').glob('*.whl'):                                   # Microsoft's runtime, which Blender needs and not every Windows has
    with zipfile.ZipFile(w) as z:
        for n in z.namelist():
            if '/data/' in n and '/Scripts/' not in n and n.endswith('.dll') and not (T/'python'/Path(n).name).exists(): (T/'python'/Path(n).name).write_bytes(z.read(n))
cp(os.environ['NCFF'],T/'tools/ffmpeg.exe');[cp(P/n,T/n) for n in('render_nc.py','nc_work.py')];(T/'data').mkdir()
(T/'RENDER.bat').write_bytes((P/'RENDER.bat').read_bytes().replace(b'render_pc.py',b'render_nc.py').replace(b'MC Case - film',b'Nocom'))
sp.run(['ffmpeg','-v','error','-y','-i',str(D/'nocom/out/film.wav'),'-c:a','aac','-b:a','256k',str(T/'data/sound.m4a')],check=True)
S={(c[1],c[2],q) for n in range(int(film.TOTAL*24)) for c,q in film.wants(n)}
(T/'job.json').write_text(json.dumps(dict(name='Nocom.mp4',frames=int(film.TOTAL*24),pictures=len(S),first=12,url='https://files.pythonhosted.org/packages/7c/37/64cc987f07bec2914803d0302b4db16498dae05670dd09c64373d86c4df6/bpy-5.3.1-cp313-cp313-win_amd64.whl',size=356293029,sha='2e6678180c48331e46e6b588ad939d14e50f3a0f79781582a2c7f9ac9af77354')))
o=T.parent/f'{T.name}.zip'
with zipfile.ZipFile(o,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for q in sorted(T.rglob('*')):
        if q.is_file(): z.write(q,f'{T.name}/{q.relative_to(T).as_posix()}')
print(o,round(o.stat().st_size/1e6),'MB',len(S),'pictures')
