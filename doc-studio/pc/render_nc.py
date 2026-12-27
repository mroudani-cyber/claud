"""Nocom, drawn by this computer's own graphics card.  RENDER.bat runs it; nothing is installed and nothing outside this folder is touched"""
import sys,os,subprocess,time,json,shutil,tarfile,zipfile,hashlib,urllib.request
from pathlib import Path
R=Path(__file__).resolve().parent;J=json.loads((R/'job.json').read_text());FPS=int(os.environ.get('NC_FPS',24));X_='' if FPS==24 else str(FPS);J['frames']=J['frames']*FPS//24;J['pictures']=J['pictures'] if FPS==24 else 29709*FPS//60;NAME='Nocom'+(' '+X_ if X_ else '');PC=10*FPS;OUT=R/f'pieces{X_}';FR=R/f'pictures{X_}';OUT.mkdir(exist_ok=True);FR.mkdir(exist_ok=True);PK=R/'python-packages';WIN=sys.platform=='win32'
log=open(R/'log.txt','a',encoding='utf-8',buffering=1)
def say(*a): s=' '.join(map(str,a));print(s,flush=True);log.write(time.strftime('%H:%M:%S ')+s+'\n')
def stop(m): say('\nSTOPPED:',m);say('Send the file log.txt from this folder to Claude.');sys.exit(1)
E=dict(os.environ,PYTHONPATH=os.environ.get('NC_PYPATH',str(PK)),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',NC_FRAMES=str(FR),NC_FPS=str(FPS),PATH=str(R/'tools')+os.pathsep+os.environ.get('PATH',''));FF=shutil.which('ffmpeg',path=E['PATH'])
def engine():
    """the renderer (Blender, 356 MB) comes from its makers' page on pypi.org, once"""
    if (R/'data/renderer.ok').exists() or not WIN: return
    if shutil.disk_usage(R).free<14e9: stop(f'only {shutil.disk_usage(R).free/1e9:.0f} GB free on this drive. The film needs 14 GB.')
    f=R/'data/renderer.whl';n=J['size']
    for k in range(6):
        h=f.stat().st_size if f.exists() else 0
        if h>=n: break
        try:
            say('Downloading the renderer (Blender, 356 MB) …' if not h else f'Going on with the download at {h//1000000} MB …');q=urllib.request.Request(J['url'],headers={'Range':f'bytes={h}-'} if h else {})
            with urllib.request.urlopen(q,timeout=60) as r,open(f,'ab' if h and r.status==206 else 'wb') as o:
                g=f.stat().st_size;m=g//50000000
                while b:=r.read(1<<20):
                    o.write(b);g+=len(b)
                    if g//50000000>m: m=g//50000000;say(f'  {g*100//n} %')
        except Exception as e: log.write(repr(e)+'\n');say('The connection broke. Trying again …');time.sleep(5)
    if not f.exists() or f.stat().st_size!=n: stop('the renderer could not be downloaded. Check the internet connection and start it again.')
    d=hashlib.sha256()
    with open(f,'rb') as i:
        while b:=i.read(1<<22): d.update(b)
    if d.hexdigest()!=J['sha']: f.unlink();stop('the download was damaged. Start it again.')
    say('Unpacking the renderer …')
    with zipfile.ZipFile(f) as z: z.extractall(PK)
    (R/'data/renderer.ok').touch();f.unlink()
def join(parts,dst,sec=None):
    l=R/'pieces.txt';l.write_text(''.join(f"file '{p.as_posix()}'\n" for p in parts),encoding='utf-8');t=dst.with_suffix('.tmp.mp4')
    r=subprocess.run([FF,'-v','error','-y','-f','concat','-safe','0','-i',str(l),'-i',str(R/'data/sound.m4a'),'-map','0:v','-map','1:a','-c','copy',*(['-t',str(sec)] if sec else []),'-movflags','+faststart',str(t)],cwd=R,capture_output=True)
    if r.returncode: log.write(r.stderr.decode(errors='replace'));stop('the pieces could not be joined.')
    os.replace(t,dst)
def main():
    if WIN:
        import ctypes;k=ctypes.windll.kernel32;k.SetThreadExecutionState(0x80000001);h=k.GetStdHandle(-10);k.SetConsoleMode(h,0x0081)            # no sleep; a click in the window does not freeze it
    engine()
    for q in [*OUT.glob('*.lock'),*OUT.glob('*.tmp.mp4'),*FR.glob('*/*.lock'),*FR.glob('*/_*')]: q.unlink()
    n=min(int(os.environ.get('NC_LAST',J['frames'])),J['frames']);parts=[OUT/f'{j:04d}.mp4' for j in range(-(-n//PC))];FIRST=J['first'];A,B=int(os.environ.get('NC_DRAW',2)),int(os.environ.get('NC_CUT',3))
    lg=[open(R/f'log-{i+1}.txt','w',encoding='utf-8') for i in range(A+B)];new=lambda i:subprocess.Popen([sys.executable,'-u',str(R/'nc_work.py'),'draw' if i<A else 'cut',str(i)],cwd=R,env=E,stdout=lg[i],stderr=subprocess.STDOUT)
    P=[]
    for i in range(A+B): P.append(new(i));time.sleep(2 if i<A else .3)
    cnt=lambda:min(J['pictures'],sum(1 for d in FR.iterdir() if d.is_dir() for f in d.iterdir() if f.suffix=='.jpg' and f.name[0]!='_')+(int(sum(p.exists() for p in parts)*J['pictures']/len(parts)) if X_ else 0));t0=time.time();had=cnt();N=J['pictures'];last=0;bad=0;f2=R/f'{NAME} - first 2 minutes.mp4'
    say(f'The film has {N} pictures, {had} are done. The first two minutes come first. You can keep using the computer. Closing this window stops it, the same file goes on from there.')
    while True:
        time.sleep(3);g=cnt();e=time.time()-t0
        if time.time()-last>60 or g==0 and time.time()-last>30:
            last=time.time();v=(g-had)/e;say(f'{g} of {N} pictures'+(f', {v:.1f} a second, about {max(1,round((N-g)/v/60))} min left' if g-had>40 else ', starting …'))
        if not f2.exists() and len(parts)>=FIRST and all(p.exists() for p in parts[:FIRST]): join(parts[:FIRST],f2,FIRST*10);say(f'\n>>> READY TO WATCH: "{f2.name}" is in this folder. The rest goes on.\n')
        if all(p.exists() for p in parts): break
        for i,p in enumerate(P):
            r=p.poll()
            if r is None or i<A and r==0: continue
            if r==7: P[i]=new(i);continue                                   # the next place, in a clean program
            if r:
                bad+=1;lg[i].flush();log.write((R/f'log-{i+1}.txt').read_text(encoding='utf-8',errors='replace')[-5000:]+'\n')
                if bad>4: [q.kill() for q in P if q.poll() is None];stop('a picture could not be drawn.')
                if i<A: [q.unlink(missing_ok=True) for q in FR.glob('*/*.lock')] if all(q.poll() is not None for q in P[:A]) else None
                P[i]=new(i)
        if all(q.poll()==0 for q in P[:A]) and all(q.poll()==0 for q in P[A:]) and not all(p.exists() for p in parts): stop('some pieces are missing.')
    for p in P: p.wait()
    d=R/f'{NAME}.mp4';say('Joining picture and sound …');join(parts,d,n/FPS if n<J['frames'] else None);say(f'\nFINISHED in {(time.time()-t0)/60:.0f} minutes: "{d.name}", {d.stat().st_size/1e6:.0f} MB, in this folder. The folder "pictures" can be deleted now.')
if __name__=='__main__':
    try: main()
    except KeyboardInterrupt: say('stopped by hand')
    except SystemExit: raise
    except BaseException:
        import traceback;log.write(traceback.format_exc());stop('something went wrong.')
