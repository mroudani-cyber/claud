"""pack_ih.py PYDIR SITEDIR OUTDIR: Inhabited Time for a Windows PC"""
import sys,shutil;from pathlib import Path
D=Path(__file__).resolve().parents[1];py,site,o=map(Path,sys.argv[1:]);ig=shutil.ignore_patterns('__pycache__','*.pyc','test','tests','*.pdb','idlelib','tkinter','ensurepip','tcl','python','include','libs','pip','pip-*')
shutil.copytree(py,o/'python',ignore=ig)
for n in('moderngl','_moderngl.py','glcontext','numpy','numpy.libs','cv2','PIL','imageio_ffmpeg','bin'):
    p=site/n
    if p.is_dir(): shutil.copytree(p,o/'python/Lib/site-packages'/n,ignore=shutil.ignore_patterns('__pycache__','*.pdb'),dirs_exist_ok=True)
    elif p.exists(): shutil.copy(p,o/'python/Lib/site-packages'/n)
f=o/'film';(f/'inhabited/out/vo').mkdir(parents=True)
for n in 'film gl world cast3d studio pics explain mix lines short'.split(): shutil.copy(D/f'inhabited/{n}.py',f/'inhabited')
for n in('times.json','talk.npz','film.wav','short.wav','vo/px.wav'): shutil.copy(D/'inhabited/out'/n,f/'inhabited/out'/n)
shutil.copytree(D/'dream/assets/mc',f/'dream/assets/mc');(f/'intro/assets/fonts').mkdir(parents=True);[shutil.copy(D/f'intro/assets/fonts/{n}.ttf',f/'intro/assets/fonts') for n in('anton-400','oswald-600')]
shutil.copy(D/'pc/render_ih.py',o);(o/'RENDER.bat').write_bytes((D/'pc/RENDER.bat').read_bytes().replace(b'render_pc.py',b'render_ih.py').replace(b'MC Case - film',b'Inhabited Time'))
