"""one of several workers on the PC: takes the next ten-second piece nobody has, draws it, writes it. mb_work.py OUT NUMBER"""
import sys,os,math,importlib,subprocess as sp,time,json
from pathlib import Path
O=Path(sys.argv[1]);K=int(sys.argv[2]);J=[tuple(x) for x in json.loads((O/'jobs.json').read_text())];sys.argv=['mb_work'];sys.path.insert(0,os.getcwd())
import numpy as np,cv2;cv2.setNumThreads(2)
from kit2 import R3,film,FPS,N_
ENC=['-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-maxrate','30M','-bufsize','60M','-g','48','-threads','2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale','12288']
g=R3.GL(1920,1080);M={}
for part,j,n in J:
    f=O/f'{part}-{j:04d}.mp4';l=O/f'{part}-{j:04d}.lock'
    if f.exists(): continue
    try: os.close(os.open(l,os.O_CREAT|os.O_EXCL))
    except OSError: continue
    if f.exists(): l.unlink(missing_ok=True);continue
    if part not in M: M[part]=importlib.import_module('part'+part[1:])
    m=M[part];t0=time.time();t_=O/f'{part}-{j:04d}.tmp.mp4';p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-',*ENC,str(t_)],stdin=sp.PIPE)
    for q in range(j*N_,j*N_+n): p.stdin.write(np.ascontiguousarray(film(m.frame(g,q/FPS),q)).astype(np.uint8).tobytes())
    p.stdin.close()
    if p.wait(): raise SystemExit(f'{f.name}: the video writer stopped')
    os.replace(t_,f);l.unlink(missing_ok=True);print('done',part,j,round((time.time()-t0)/n,3),'s/frame',flush=True)
