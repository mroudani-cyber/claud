"""film.py N OF PART FROM TO OUT STEP SUB — one of several workers: draws its share of a part straight into a video"""
import sys,importlib,subprocess as sp,numpy as np,view,idx
n,of,p,a,b,o,st,sub=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],float(sys.argv[4]),float(sys.argv[5]),sys.argv[6],int(sys.argv[7]),int(sys.argv[8]);m=importlib.import_module(p);v=view.View();m.setup(v,idx.IDS);F=list(range(round(a*60),round(b*60),st));k=len(F);F=F[k*n//of:k*(n+1)//of]
q=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{view.W}x{view.HH}','-r',str(60/st),'-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',o],stdin=sp.PIPE)
for f in F: q.stdin.write(v.frame(m.scene,f/60,sub).tobytes())
q.stdin.close();sys.exit(q.wait())
