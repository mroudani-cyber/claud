"""two shorts on this computer: the 2b2t one is drawn upright by the graphics card, the Wifies one is put together from its film.  RENDER.bat runs it; nothing is installed"""
import sys,os,time,subprocess,shutil
from pathlib import Path
sys.argv=['r'];import render_nc as K
R=K.R;say,stop=K.say,K.stop;Z=R/'film/doc-studio';T=R/'pictures-short';E=dict(K.E,TALL=str(T),PYTHONUNBUFFERED='1');PY=sys.executable
def borrow():
    """a renderer that an earlier package already downloaded is used again"""
    if (R/'data/renderer.ok').exists(): return
    L=[]
    for base in (R.parent,R.parent.parent):
        try: L+=[d for d in base.iterdir() if d.is_dir() and 'nocom' in d.name.lower()]
        except OSError: pass
    for d in [q for d in L for q in(d,d/'Nocom')]:
        if (d/'data/renderer.ok').exists() and (d/'python-packages/bpy').is_dir() and d!=R:
            K.E['PYTHONPATH']=E['PYTHONPATH']=str(K.PK)+os.pathsep+str(d/'python-packages');say('Using the renderer from',d);return True
def done(p,t): os.replace(p,t);say(f'\n>>> READY: "{t.name}", {t.stat().st_size/1e6:.0f} MB, in this folder.\n')
def wait(P,f,every=20):
    while P.poll() is None: time.sleep(1);f()
def wifies():
    t=R/'Short 1 - Wifies 3 seconds.mp4'
    if t.exists(): return None
    p=R/'_w.mp4';return subprocess.Popen([PY,'-u',str(Z/'shorts/three.py'),str(R/'data/wifies.mp4'),'make',str(p)],cwd=R,env=dict(E,THREE_WAV=str(R/'data/three.wav')),stdout=open(R/'log-w.txt','w'),stderr=subprocess.STDOUT),p,t
def base():
    t=R/'Short 2 - 2b2t 15,000 bases.mp4'
    if t.exists(): return
    if not borrow(): K.engine()
    T.mkdir(exist_ok=True);[q.unlink() for q in [*T.glob('*.lock'),*T.glob('_*')]]
    N=int(os.environ.get('TALL_N',1991));cnt=lambda:sum(1 for f in T.iterdir() if f.suffix=='.jpg' and f.name[0]!='_');new=lambda i:subprocess.Popen([PY,'-u',str(Z/'nocom/tall.py'),'draw',str(i)],cwd=R,env=E,stdout=open(R/f'log-{i}.txt','a',encoding='utf-8'),stderr=subprocess.STDOUT)
    t0=time.time();had=cnt();say(f'The 2b2t short has {N} pictures, {had} are done. You can keep using the computer. If you close this window, the same file goes on from there.')
    W=[new(0),new(1)];last=0;bad=0
    while cnt()<N or any(w.poll() is None for w in W):
        time.sleep(2);g=cnt();e=time.time()-t0
        if time.time()-last>30: last=time.time();v=(g-had)/e;say(f'{g} of {N} pictures'+(f', {v:.1f} a second, about {max(1,round((N-g)/v/60))} min left' if g-had>20 else ', starting …'))
        for i,w in enumerate(W):
            r=w.poll()
            if r is None: continue
            if r==0:
                if cnt()<N and all(q.poll()==0 for q in W): [q.unlink(missing_ok=True) for q in T.glob('*.lock')];bad+=1;W[i]=new(i)
                if bad>4: stop('some pictures are missing.')
                continue
            if r!=7:
                bad+=1;K.log.write((R/f'log-{i}.txt').read_text(encoding='utf-8',errors='replace')[-5000:]+'\n')
                if bad>4: [q.kill() for q in W if q.poll() is None];stop('a picture could not be drawn.')
            W[i]=new(i)
    say('Putting words and sound on it …');p=R/'_b.mp4'
    if subprocess.run([PY,'-u',str(Z/'nocom/tall.py'),'cut',str(p),str(R/'data/bases.wav')],cwd=R,env=E).returncode: stop('the 2b2t short could not be put together.')
    done(p,t);say(f'It took {(time.time()-t0)/60:.0f} minutes. The folder "pictures-short" can be deleted.')
def main():
    if K.WIN:
        import ctypes;k=ctypes.windll.kernel32;k.SetThreadExecutionState(0x80000001);h=k.GetStdHandle(-10);k.SetConsoleMode(h,0x0081)
    w=wifies()
    if w:
        say('Short 1 (Wifies) first, a few minutes …')
        if w[0].wait(): K.log.write((R/'log-w.txt').read_text(errors='replace')[-4000:]);stop('the Wifies short could not be made.')
        done(w[1],w[2])
    base();say('FINISHED. Both shorts are in this folder.')
if __name__=='__main__':
    try: main()
    except KeyboardInterrupt: say('stopped by hand')
    except SystemExit: raise
    except BaseException:
        import traceback;K.log.write(traceback.format_exc());stop('something went wrong.')
