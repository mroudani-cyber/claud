"""the film, drawn by this computer's own graphics card.  RENDER.bat runs it; nothing is installed and nothing outside this folder is touched"""
import sys,os,subprocess,time,json,shutil,threading
from pathlib import Path
R=Path(__file__).resolve().parent;D=R/'film'/'doc-studio';F=D/'film3d';J=json.loads((R/'job.json').read_text());OUT=R/'parts';OUT.mkdir(exist_ok=True);LOG=R/'log.txt';A,B,L=J['from'],J['to'],J.get('part',120)
log=open(LOG,'a',encoding='utf-8',buffering=1)
def say(*a):
    s=' '.join(map(str,a));print(s,flush=True);log.write(time.strftime('%H:%M:%S ')+s+'\n')
E=dict(os.environ,PYTHONPATH=os.pathsep.join([str(R/'python-packages'),str(F)]),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',CAST_READY='1',PREVIEW=J.get('preview',''),PATH=str(R/'tools')+os.pathsep+os.environ.get('PATH',''),NARRATOR=J.get('narrator','warm'))
def stop(msg): say('\nSTOPPED:',msg);say('Send the file log.txt from this folder to Claude.');sys.exit(1)
def card():
    r=subprocess.run([sys.executable,'-c',"import sys,moderngl as m;c=m.create_context(standalone=True,**({'backend':'egl'} if sys.platform=='linux' else {}));print(c.info['GL_RENDERER'],'| OpenGL',c.version_code)"],env=E,capture_output=True,text=True)
    if r.returncode: log.write(r.stdout+r.stderr);stop('Windows could not open the graphics card. Update the NVIDIA driver and try again.')
    return r.stdout.strip().splitlines()[-1]
def main():
    say('The graphics card in use:',card());N=B-A;W=int(os.environ.get('WORKERS',J.get('workers',3)))
    for q in OUT.glob('*.lock'): q.unlink()
    for q in OUT.glob('*.tmp.mp4'): q.unlink()
    P=[];wl=[open(R/f'log-{i+1}.txt','w',encoding='utf-8') for i in range(W)]
    new=lambda i:subprocess.Popen([sys.executable,'-u','film.py','work',str(OUT),str(A),str(B),str(L)],cwd=F,env=E,stdout=wl[i],stderr=subprocess.STDOUT)
    for i in range(W): P.append(new(i));time.sleep(1.5)
    t0=time.time();parts=[OUT/f'{a:06d}.mp4' for a in range(A,B,L)];had=sum(p.exists() for p in parts);say(f'{len(parts)} parts, {had} already done. You can keep using the computer; closing this window stops it, RENDER.bat goes on from there.');last=-1
    while True:
        time.sleep(2);n=sum(p.exists() for p in parts);live=[p for p in P if p.poll() is None]
        if n!=last:
            e=time.time()-t0;g=n-had;say(f'{n} of {len(parts)} parts, {int(e//60)}:{int(e%60):02d} gone'+(f', about {max(1,round(e/g*(len(parts)-n)/60))} min left' if g and n<len(parts) else ''));last=n
        if n==len(parts): break
        if not live:
            for w in wl: w.flush()
            for i in range(W): log.write((R/f'log-{i+1}.txt').read_text(encoding='utf-8',errors='replace')[-6000:])
            stop('a part could not be drawn.')
    e=time.time()-t0;[p.wait() for p in P];ff=['ffmpeg','-v','error','-y'];l=R/'parts.txt';l.write_text(''.join(f"file '{p.as_posix()}'\n" for p in parts),encoding='utf-8');sh=lambda c:subprocess.run(c,env=E,cwd=R,check=True)
    exe=shutil.which('ffmpeg',path=E['PATH']);ff[0]=exe;dst=R/J['name']
    if J.get('intro'):
        body=R/'body.mp4';sh(ff+['-f','concat','-safe','0','-i',str(l),'-c','copy',str(body)]);i=D/'intro/out';a=R/'intro.mp4';S,T=A/24,B/24
        sh(ff+['-framerate','24','-i',str(i/'fin/%04d.jpg'),'-frames:v',str(A),'-vf','scale=1920:1080:in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','fast','-crf','15','-video_track_timescale','12288',str(a)])
        l.write_text(f"file '{a.as_posix()}'\nfile '{body.as_posix()}'\n",encoding='utf-8')
        sh(ff+['-f','concat','-safe','0','-i',str(l),'-i',str(i/'intro.mp4'),'-i',str(F/'out/mix.wav'),'-filter_complex',f'[1:a]aresample=48000,atrim=0:{S},afade=t=out:st={S-.25}:d=0.25[i];[2:a]aresample=48000[m];[i][m]amix=2:normalize=0:duration=longest,atrim=0:{T},afade=t=out:st={T-1.2}:d=1.2[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','224k','-t',str(T),'-movflags','+faststart',str(dst)])
    else: sh(ff+['-f','concat','-safe','0','-i',str(l),'-c','copy','-movflags','+faststart',str(dst)])
    say(f'\nFINISHED in {e/60:.1f} minutes: {dst.name}, {dst.stat().st_size/1e6:.0f} MB, in this folder.')
    import re;v=[float(x) for i in range(W) for x in re.findall(r'done \d+ \d+ ([\d.]+) s/frame',(R/f'log-{i+1}.txt').read_text(encoding='utf-8',errors='replace'))]
    if v: v=sorted(v)[len(v)//2]/W;say(f'Speed: {1/v:.1f} frames a second. The whole film would take about {v*J["film"]/60:.0f} minutes on this computer.')
if __name__=='__main__':
    try: main()
    except KeyboardInterrupt: say('stopped by hand')
    except SystemExit: raise
    except BaseException:
        import traceback;log.write(traceback.format_exc());stop('something went wrong.')
