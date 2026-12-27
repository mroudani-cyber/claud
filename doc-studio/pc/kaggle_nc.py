"""the film on Kaggle's graphics cards.  SHARD i of N draws its places and packs them; NC_TEST: a few pictures of every kind, with times"""
import subprocess as s,time,os,sys,glob,tarfile,threading
from pathlib import Path
SHARD,OF,TEST=0,2,True
T0=time.time();say=lambda *a:print(round(time.time()-T0),*a,flush=True);W=Path('/tmp/w');W.mkdir(exist_ok=True)
def sh(c,**k):
    p=s.run(c,shell=True,capture_output=True,text=True,**k);say('$',c[:80],p.returncode,(p.stdout+p.stderr)[-900:]);return p
sh('nvidia-smi -L; nproc')
sh('pip install -q uv; uv venv -q --python 3.13 /tmp/v; uv pip install -q --python /tmp/v/bin/python bpy==5.3.1 opencv-python-headless pillow numpy --index-url https://pypi.org/simple; apt-get install -qq -y libegl1 libxkbcommon0 libxi6 libxxf86vm1 libsm6 libgl1 libxfixes3 libxrender1 libice6 >/dev/null 2>&1; ls /usr/share/glvnd/egl_vendor.d')
F=glob.glob('/kaggle/input/**/film.tgz',recursive=True)
if F: tarfile.open(F[0]).extractall(W)
else:
    D=[p for p in glob.glob('/kaggle/input/**/nc_work.py',recursive=True)];sh(f'cp -r {Path(D[0]).parent}/. {W}/')
sh(f'ls {W}')
E=dict(os.environ,NC_FPS='60',NC_FRAMES=str(W/'pictures'),PYTHONPATH='',PYTHONUTF8='1');(W/'pictures').mkdir(exist_ok=True)
(W/'part.py').write_text('''
import os,sys,time;from pathlib import Path
sys.path.insert(0,'film/doc-studio/nocom');K,N,test,JOB=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]=='1',sys.argv[4];sys.argv=['nc'];import film,importlib;FR=Path(os.environ['NC_FRAMES']);S={}
for n in range(int(film.TOTAL*film.FPS)):
    for c,q in film.wants(n): S.setdefault((c[1],c[2]),set()).add(q)
if JOB=='list': [print(a,b,len(v)) for (a,b),v in S.items()];sys.exit()
a,b=JOB.split('_');Q=sorted(S[a,b]);Q=[Q[int(len(Q)*x)] for x in(.2,.5,.8)] if test else Q[K::N];O=FR/JOB;O.mkdir(parents=True,exist_ok=True)
m=importlib.import_module('scene_'+a);m.SEC=b;c=m.setup();r=m.S.sc.render.image_settings;r.file_format='JPEG';r.quality=94;r.color_mode='RGB'
for i,q in enumerate(Q):
    p=O/f'{q:05d}.jpg'
    if p.exists(): continue
    t0=time.time();t=q/film.FPS;m.act(c,t);m.shot(c,t);f=O/f'_{q:05d}.jpg';m.draw(f,1920,1080,12);os.replace(f,p)
    if test or i%100==0: print(JOB,q,round(time.time()-t0,2),'s',flush=True)
    if test and i==0:
        import gpu
        try: print('CARD',gpu.platform.renderer_get(),gpu.platform.backend_type_get(),flush=True)
        except Exception as e: print('CARD?',e)
''')
R=lambda *a,n=3600:s.run(['/tmp/v/bin/python','part.py',*map(str,a)],cwd=W,env=E,capture_output=True,text=True,timeout=n)
if TEST:
    for j in('o_a','a_a','m_b','x_'+'?','w_b','g_?','e_?','h_?','c_?','i_?','r_?'):
        if '?' in j:
            l=[x.split() for x in R(0,1,0,'list').stdout.splitlines()];j=next('_'.join(x[:2]) for x in l if x[0]==j[0])
        p=R(0,1,1,j,n=400);say('\n'.join(x for x in p.stdout.splitlines() if j in x or 'CARD' in x),'' if p.returncode==0 else p.stderr[-700:])
    sh('nvidia-smi');sh(f'cd {W} && tar cf /kaggle/working/test.tar pictures')
