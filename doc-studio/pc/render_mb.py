"""The Player on the Right, drawn by this computer's own graphics card.  RENDER.bat runs it; nothing is installed and nothing outside this folder is touched"""
import sys,os,subprocess,time,json,shutil,tarfile,zipfile
from pathlib import Path
R=Path(__file__).resolve().parent;D=R/'film/doc-studio/matchbox';J=json.loads((R/'job.json').read_text());OUT=R/'pieces';OUT.mkdir(exist_ok=True);LOG=R/'log.txt'
log=open(LOG,'a',encoding='utf-8',buffering=1)
def say(*a):
    s=' '.join(map(str,a));print(s,flush=True);log.write(time.strftime('%H:%M:%S ')+s+'\n')
E=dict(os.environ,PYTHONPATH=str(R/'python-packages'),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',PATH=str(R/'tools')+os.pathsep+os.environ.get('PATH',''))
def stop(msg): say('\nSTOPPED:',msg);say('Send the file log.txt from this folder to Claude.');sys.exit(1)
def unpack():
    """first start only: the packed parts, then the recordings back into single pictures"""
    if (R/'data').exists():
        free=shutil.disk_usage(R).free/1e9
        if free<float(os.environ.get('NEED','6')): stop(f'only {free:.1f} GB free on this drive. The film needs 6 GB.')
    for a in sorted((R/'data').glob('*.tar.xz')):
        if (R/'data'/(a.name+'.ok')).exists(): continue
        say('Unpacking',a.name.split('.')[0],'…')
        with tarfile.open(a,'r|xz') as t: t.extractall(R,filter='data')
        (R/'data'/(a.name+'.ok')).touch()
    V=[v for v in sorted((R/'data/clips').glob('*.mp4')) if not (R/'data/clips'/(v.stem+'.ok')).exists()]
    if V: say('Unpacking',len(V),'recordings …')
    for i in range(0,len(V),4):
        P=[]
        for v in V[i:i+4]:
            o=D/'out/clips'/v.stem;shutil.rmtree(o,ignore_errors=True);o.mkdir(parents=True);P.append((v,subprocess.Popen([shutil.which('ffmpeg',path=E['PATH']),'-v','error','-y','-i',str(v),'-fps_mode','passthrough','-q:v','1','-qmin','1',str(o/'%05d.jpg')],env=E,stderr=subprocess.PIPE)))
        for v,p in P:
            e=p.communicate()[1];n=len(list((D/'out/clips'/v.stem).glob('*.jpg')))
            if p.returncode or n!=J['clips'][v.stem]: log.write(e.decode(errors='replace'));stop(f'the recording {v.name} did not unpack ({n} of {J["clips"][v.stem]} pictures).')
            (R/'data/clips'/(v.stem+'.ok')).touch()
def ending():
    """the second download: found beside this folder, in it or in Downloads, and unpacked over it"""
    global J
    if J.get('whole'): return
    for z in [*R.glob('*Ending*.zip'),*R.parent.glob('*Ending*.zip'),*R.parent.parent.glob('*Ending*.zip'),*(Path.home()/'Downloads').glob('*Ending*.zip')]:
        try:
            with zipfile.ZipFile(z) as f: f.extractall(R)
        except Exception as e: say('Could not open',z.name,'-',e);continue
        J=json.loads((R/'job.json').read_text());say('Added the ending from',z.name);return
def card():
    r=subprocess.run([sys.executable,'-c',"import sys,moderngl as m;c=m.create_context(standalone=True,**({'backend':'egl'} if sys.platform=='linux' else {}));print(c.info['GL_RENDERER'],'| OpenGL',c.version_code)"],env=E,capture_output=True,text=True)
    if r.returncode: log.write(r.stdout+r.stderr);stop('Windows could not open the graphics card. Update the NVIDIA driver and try again.')
    return r.stdout.strip().splitlines()[-1]
def main():
    if sys.platform=='win32':
        import ctypes;ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)                                              # the PC does not fall asleep while this runs
        k=ctypes.windll.kernel32;h=k.GetStdHandle(-10);k.SetConsoleMode(h,0x0081)                                              # a click in the window no longer freezes it
    ending();unpack();c=card();say('The graphics card in use:',c)
    if sys.platform=='win32' and 'NVIDIA' not in c: say('This is not the NVIDIA card. It works, but slower. Windows Settings > Display > Graphics: add python\\python.exe from this folder and choose High performance.')
    W=int(os.environ.get('WORKERS',J['workers']));jobs=[tuple(x) for x in J['pieces']];only=os.environ.get('ONLY')
    if only: jobs=[x for x in jobs if f'{x[0]}-{x[1]}' in only.split(',')]
    (OUT/'jobs.json').write_text(json.dumps(jobs));parts=[OUT/f'{p}-{j:04d}.mp4' for p,j,_ in jobs]
    for q in [*OUT.glob('*.lock'),*OUT.glob('*.tmp.mp4')]: q.unlink()
    wl=[open(R/f'log-{i+1}.txt','w',encoding='utf-8') for i in range(W)];new=lambda i:subprocess.Popen([sys.executable,'-u',str(R/'mb_work.py'),str(OUT),str(i)],cwd=D,env=E,stdout=wl[i],stderr=subprocess.STDOUT)
    P=[];again=0
    for i in range(W): P.append(new(i));time.sleep(1.5)
    t0=time.time();had=sum(p.exists() for p in parts);say(f'{len(parts)} pieces of 10 seconds, {had} already done. You can keep using the computer. Closing this window stops it, RENDER.bat goes on from there.');last=-1
    while True:
        time.sleep(2);n=sum(p.exists() for p in parts);live=[p for p in P if p.poll() is None]
        if n!=last:
            e=time.time()-t0;g=n-had;say(f'{n} of {len(parts)} pieces, {int(e//60)}:{int(e%60):02d} gone'+(f', about {max(1,round(e/g*(len(parts)-n)/60))} min left' if g>=W and n<len(parts) else ''));last=n
        if n==len(parts): break
        if not live:
            for w in wl: w.flush()
            for i in range(W): log.write((R/f'log-{i+1}.txt').read_text(encoding='utf-8',errors='replace')[-6000:])
            if again: stop('a piece could not be drawn.')
            again=1;say('Some workers stopped. Trying the missing pieces once more, two at a time.')
            for q in [*OUT.glob('*.lock'),*OUT.glob('*.tmp.mp4')]: q.unlink()
            W=min(W,2);P=[new(i) for i in range(W)]
    e=time.time()-t0;[p.wait() for p in P];l=R/'pieces.txt';l.write_text(''.join(f"file '{p.as_posix()}'\n" for p in parts),encoding='utf-8')
    dst=R/('test.mp4' if only else J['name']);a=[] if only else ['-i',str(R/'data/sound.m4a'),'-map','0:v','-map','1:a'];say('Joining picture and sound …')
    r=subprocess.run([shutil.which('ffmpeg',path=E['PATH']),'-v','error','-y','-f','concat','-safe','0','-i',str(l),*a,'-c','copy','-movflags','+faststart',str(dst)],env=E,cwd=R,capture_output=True)
    if r.returncode: log.write(r.stderr.decode(errors='replace'));stop('the pieces could not be joined.')
    say(f'\nFINISHED in {e/60:.0f} minutes: "{dst.name}", {dst.stat().st_size/1e6:.0f} MB, in this folder.')
    if not J.get('whole') and not only: say('This is the film up to the end of round four. When you have Matchbox-Ending.zip, put it in this folder and start RENDER.bat again: only the rest is drawn.')
if __name__=='__main__':
    try: main()
    except KeyboardInterrupt: say('stopped by hand')
    except SystemExit: raise
    except BaseException:
        import traceback;log.write(traceback.format_exc());stop('something went wrong.')
