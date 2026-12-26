"""enc.py AUDIO OUT.mp4 — frames + sound"""
import subprocess as sp,sys
sp.run(['ffmpeg','-v','error','-y','-framerate','24','-i','out/p1/%05d.jpg','-i',sys.argv[1],'-map','0:v','-map','1:a','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','22','-maxrate','11M','-bufsize','22M','-g','48','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',sys.argv[2]],check=True)
