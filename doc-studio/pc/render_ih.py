"""Inhabited Time on this computer: the film and the upright short, drawn by the graphics card.  RENDER.bat runs it; nothing is installed"""
import sys,os,time,subprocess
from pathlib import Path
R=Path(__file__).resolve().parent;I=R/'film/inhabited'
JOBS=dict(film=(1920,1080,'Inhabited Time 1080p.mp4','film.wav'),short=(1080,1920,'Short - Inhabited Time.mp4','short.wav'));SC=float(os.environ.get('IH_SCALE',1));LIM=int(os.environ.get('IH_LIMIT',0));X=int(os.environ.get('IH_X',16))
def load(k):
    sys.path[:0]=[str(I)]
    if k=='film': import film as F;return F,int(F.END*F.FPS)
    import short as F;return F,int(F.DUR*F.FPS)
def draw(k,i,n):
    import cv2;F,N=load(k);N=min(N,LIM or N);w,h=(int(v*SC)//2*2 for v in JOBS[k][:2]);D=R/f'pictures-{k}';mine=[q for q in range(i,N,n) if not (D/f'{q:05d}.jpg').exists()]
    if not mine: return
    f=F
    if k=='film': F.setup(w,h);g=lambda t:F.picture(t,X)
    else: f=F.setup(w,h);g=lambda t:F.picture(f,t,X)
    print('CARD',f.S_.c.info['GL_RENDERER'],flush=True)
    for q in mine:
        b=cv2.imencode('.jpg',g(q/F.FPS)[...,::-1].copy(),[1,97])[1].tobytes();p=D/f'_{q:05d}';p.write_bytes(b);os.replace(p,D/f'{q:05d}.jpg')
LOG=None
def say(*a):
    s=' '.join(map(str,a));print(s,flush=True);LOG.write(time.strftime('%H:%M:%S ')+s+'\n');LOG.flush()
def make(k):
    w,h,name,snd=JOBS[k];t=R/name
    if t.exists(): say(f'"{name}" is already there.');return
    N=load(k)[1];N=min(N,LIM or N);D=R/f'pictures-{k}';D.mkdir(exist_ok=True);[q.unlink() for q in D.glob('_*')];cnt=lambda:sum(1 for q in os.listdir(D) if q[0]!='_' and int(q[:5])<N);n=int(os.environ.get('IH_N',max(2,min(5,(os.cpu_count() or 4)//2-1))));E=dict(os.environ,OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',PYTHONUTF8='1')
    new=lambda i:subprocess.Popen([sys.executable,'-u',__file__,'draw',k,str(i),str(n)],cwd=R,env=E,stdout=open(R/f'log-{k}-{i}.txt','w',encoding='utf-8'),stderr=subprocess.STDOUT)
    had=cnt();t0=time.time();say(f'\n{name}: {N} pictures, {had} are done.');W=[new(i) for i in range(n)];last=time.time()-10;bad=0;card=False
    try:
        while any(p.poll() is None for p in W) or cnt()<N:
            time.sleep(1);g=cnt()
            if not card:
                s=(R/f'log-{k}-0.txt').read_text(encoding='utf-8',errors='replace')
                if 'CARD' in s:
                    card=True;c=s.split('CARD ')[1].splitlines()[0];say('Drawing with:',c)
                    if 'nvidia' not in c.lower() and 'geforce' not in c.lower(): say('NOTE: this is not the NVIDIA card, so it will be slower. In the NVIDIA Control Panel, "Manage 3D settings", choose the high-performance NVIDIA processor, then start again.')
            if time.time()-last>15: last=time.time();v=(g-had)/(last-t0);say(f'{g} of {N}'+(f', {v:.1f} a second, about {max(1,round((N-g)/v/60))} min left' if g-had>20 else ', starting ...'))
            for i,p in enumerate(W):
                if p.poll() is None: continue
                if p.returncode or (cnt()<N and all(q.poll() is not None for q in W)):
                    bad+=1;s=(R/f'log-{k}-{i}.txt').read_text(encoding='utf-8',errors='replace')[-3000:]
                    if s.strip(): LOG.write(s+'\n')
                    if bad>6: say(s[-700:]);raise SystemExit('A picture could not be drawn. Send me the file log.txt.')
                    W[i]=new(i)
    finally: [p.kill() for p in W if p.poll() is None]
    say('Adding the sound ...');import imageio_ffmpeg as ff;p=R/'_tmp.mp4';r=subprocess.run([ff.get_ffmpeg_exe(),'-v','error','-y','-framerate','24','-i',str(D/'%05d.jpg'),'-i',str(I/'out'/snd),'-frames:v',str(N),'-t',str(N/24),'-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-movflags','+faststart',str(p)],capture_output=True,text=True)
    if r.returncode: LOG.write(r.stderr);raise SystemExit('The video could not be put together. Send me the file log.txt.')
    os.replace(p,t);say(f'>>> READY: "{name}", {t.stat().st_size/1e6:.0f} MB, {(time.time()-t0)/60:.1f} minutes.')
def main():
    global LOG;LOG=open(R/'log.txt','a',encoding='utf-8')
    if os.name=='nt':
        import ctypes;k=ctypes.windll.kernel32;k.SetThreadExecutionState(0x80000001);k.SetConsoleMode(k.GetStdHandle(-10),0x0081)     # no sleep, and a click in the window does not freeze it
    say('You can keep using the computer. If you close this window, the same file goes on from there.')
    try: [make(k) for k in('film','short')];say('\nFINISHED. Both videos are in this folder. The "pictures" folders can be deleted.')
    except KeyboardInterrupt: say('stopped by hand')
    except SystemExit as e: say(e)
    except Exception:
        import traceback;say(traceback.format_exc());say('Send me the file log.txt.')
if __name__=='__main__': draw(sys.argv[2],int(sys.argv[3]),int(sys.argv[4])) if sys.argv[1:2]==['draw'] else main()
