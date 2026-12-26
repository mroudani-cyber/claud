"""the new narrator on the old cut of the intro: every phrase starts where its picture starts.   fit.py take.mp3 → assets/vo.mp3"""
import sys,subprocess,numpy as np
SR=48000;V=1.05;P=[(0,1.90,0.),(1.98,5.10,1.86),(5.40,9.75,5.10),(10.06,11.38,9.32),(11.42,15.62,10.94)]      # from, to (in the take), at (in the film)
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar',str(SR),'-af',f'atempo={V}','-f','f32le','-'],capture_output=True).stdout,np.float32);o=np.zeros(int(15.3*SR),np.float32);f=int(.015*SR)
for a,b,t in P: q=x[int(a/V*SR):int(b/V*SR)].copy();q[:f]*=np.linspace(0,1,f);q[-f:]*=np.linspace(1,0,f);i=int(t*SR);q=q[:len(o)-i];o[i:i+len(q)]+=q
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','192k','assets/vo.mp3'],input=o.tobytes(),check=True)
