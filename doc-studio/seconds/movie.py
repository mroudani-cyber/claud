"""the whole film.   movie.py film A B OUT: pictures A to B as a video   ·   movie.py sheet N OF STEP OUT: small pictures for looking through it"""
import sys,os,time,importlib,subprocess as sp,numpy as np,view,idx;from cues import *
FPS=view.OUT;CUTS=[('p1',0.),('p2',S('b1')),('p3',S('c1')-.3),('p4',S('d1')-.9),('p5',S('e1')-.35),('p6',S('f1')-.35),('p7',S('g1')-.45),('p8',S('h1')-.5)];FIN=396.0;N=round(FIN*FPS)
class Film:
    def __init__(s): s.v=view.View();s.p=None
    def pic(s,t):
        n=[c[0] for c in CUTS if t>=c[1]-1e-6][-1]
        if n!=s.p: [x.release() for x in s.v.T.values()];s.v.T.clear();s.m=importlib.import_module(n);s.m.setup(s.v,idx.IDS);s.p=n
        return s.v.frame(s.m.scene,t,fade=min(1.,max(0.,(FIN-t)/.3)))
def film(a,b,o,enc=('-c:v','libx264','-preset','medium','-crf','16')):
    f=Film();t0=time.time();q=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{view.W}x{view.HH}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',*enc,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','15360',o+'.tmp.mp4'],stdin=sp.PIPE)
    for k in range(a,min(b,N)):
        q.stdin.write(f.pic(k/FPS).tobytes())
        if (k-a)%60==59: print(k,'of',b,round((time.time()-t0)/(k-a+1),2),'s each',flush=True)
    q.stdin.close();assert q.wait()==0;os.replace(o+'.tmp.mp4',o)
if __name__=='__main__':
    if sys.argv[1]=='film': film(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
    elif sys.argv[1]=='all':                                                                                       # movie.py all FOLDER LENGTH: takes the next piece nobody has, until none are left
        d,n=sys.argv[2],int(sys.argv[3]);os.makedirs(d,exist_ok=True)
        for a in range(0,N,n):
            o=f'{d}/{a:06d}.mp4'
            if os.path.exists(o): continue
            try: os.close(os.open(o+'.mine',os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
            film(a,a+n,o);print('done',a,flush=True)
    else:
        import cv2;n,of,st,o=int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5];f=Film();L=np.arange(.4,FIN,st);L=np.array_split(L,of)[n]
        for t in L: a=cv2.resize(cv2.cvtColor(f.pic(float(t)),cv2.COLOR_RGB2BGR),(400,225),interpolation=cv2.INTER_AREA);cv2.putText(a,f'{t:.1f}',(4,14),0,.45,(0,255,255),1);cv2.imwrite(f'{o}/{t:07.2f}.jpg',a)
