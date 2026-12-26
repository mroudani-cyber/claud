"""frames + music → mp4.  the music's own turn lands on the turn of the picture"""
import re,subprocess as sp
from demo import H_,CL,CROSS,CUT,C0
from concurrent.futures import ThreadPoolExecutor as T
M=dict(intro=('tears-in-rain',221.55,CUT),sky=('simulacra',51.30,C0),carry=('passage-of-time',145.40,CROSS));N=dict(intro='1-introduction',sky='2-jet-to-chest',carry='3-portal')
def go(c):
    s,at,ev=M[c];d=int(CL[c][1]*24)/24;o=H_/f'out/{N[c]}.mp4';w=H_/f'out/{c}.wav';af=f'afade=t=in:d=0.25,afade=t=out:st={d-1:.3f}:d=1';src=['-ss',f'{at-ev-.04:.3f}','-t',f'{d:.4f}','-i',str(H_.parent/f'dream/assets/mus/SB_{s}.mp3')]
    r=sp.run(['ffmpeg','-hide_banner','-nostats',*src,'-af',af+',ebur128','-f','null','-'],capture_output=True,text=True).stderr;m=re.findall(r'I:\s+(-?[\d.]+) LUFS',r);assert m,r[-900:];I=float(m[-1])
    sp.run(['ffmpeg','-v','error','-y',*src,'-af',f'{af},volume={-15-I:.2f}dB,alimiter=limit=.86:level=0,aresample=48000','-ac','2',str(w)],check=True)
    sp.run(['ffmpeg','-v','error','-y','-framerate','24','-i',str(H_/f'out/{c}/%04d.jpg'),'-i',str(w),'-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','aac','-b:a','256k','-movflags','+faststart','-t',f'{d:.4f}',str(o)],check=True);return str(o)
if __name__=='__main__':
    with T(3) as p: print(*p.map(go,M),sep='\n')
