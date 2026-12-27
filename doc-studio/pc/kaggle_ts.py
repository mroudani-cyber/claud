"""Three Seconds on Kaggle's machines: one share of the film's pieces, no sound (the voice never leaves home)"""
import subprocess as s,time,os,glob,tarfile;from pathlib import Path
PIECES=[]
T0=time.time();say=lambda *a:print(round(time.time()-T0),*a,flush=True);W=Path('/tmp/w');W.mkdir(exist_ok=True);OUT='/kaggle/working/film';os.makedirs(OUT,exist_ok=True)
def sh(c,**k):
    p=s.run(c,shell=True,capture_output=True,text=True,**k);say('$',c[:90],p.returncode,(p.stdout+p.stderr)[-900:]);return p
sh('nproc; free -g | sed -n 2p; pip install -q uv; uv venv -q --python 3.13 /tmp/v; uv pip install -q --index-url https://pypi.org/simple --python /tmp/v/bin/python moderngl==5.13.0 numpy==2.5.3 opencv-python-headless==5.1.0.95 pillow==13.0.0 ; (apt-get update -qq; apt-get install -qq -y libegl1 libegl-mesa0 libgl1-mesa-dri libgl1 ffmpeg) >/dev/null 2>&1; ls /usr/share/glvnd/egl_vendor.d')
sh('''/tmp/v/bin/python -c "import numpy,cv2,PIL,moderngl;print(moderngl.create_standalone_context(backend='egl').info['GL_RENDERER'])"''')
F=glob.glob('/kaggle/input/**/ts.tgz',recursive=True)
if F: tarfile.open(F[0]).extractall(W)
else: D=glob.glob('/kaggle/input/**/doc-studio',recursive=True);sh(f'cp -r {D[0]} {W}/')
C=W/'doc-studio/seconds';E=dict(os.environ,TS_W='1920',TS_H='1080',TS_OUT='30',LP_NUM_THREADS='1',PYTHONPATH='')
(C/'share.py').write_text('''import sys,os,movie
for a in eval(sys.argv[1]):
    o=f'{sys.argv[2]}/{a:06d}.mp4'
    try: os.close(os.open(o+'.mine',os.O_CREAT|os.O_EXCL))
    except FileExistsError: continue
    movie.film(a,a+150,o);print('done',a,flush=True)
''')
P=[s.Popen(['/tmp/v/bin/python','share.py',str(PIECES),OUT],cwd=C,env=E,stdout=open(f'/tmp/l{k}','w'),stderr=s.STDOUT) for k in range(os.cpu_count())]
while any(q.poll() is None for q in P): time.sleep(60);say(len([f for f in glob.glob(OUT+'/*.mp4') if 'tmp' not in f]),'pieces',' | '.join((open(f'/tmp/l{k}').read().strip().splitlines() or [''])[-1][-60:] for k in range(len(P))))
sh(f'rm -f {OUT}/*.mine {OUT}/*.tmp.mp4; tail -n 5 /tmp/l?; ls {OUT}');say('END')
