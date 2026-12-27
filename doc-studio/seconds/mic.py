"""mic.py IN OUT [CURVE] — a close, dry studio microphone: room and boom out, tone balanced, words even and loud.   mic.py curve IN — prints the tone curve of a recording"""
import sys,subprocess as sp,os,numpy as np,soundfile as sf
from scipy.signal import stft,istft,welch,butter,sosfiltfilt
B=np.geomspace(70,11000,23)                                                  # thirds of an octave, about
TARGET=None
def curve(a,sr):
    h=int(.02*sr);n=len(a)//h;e=(a[:n*h].reshape(n,h)**2).mean(1);v=a[:n*h].reshape(n,h)[e>np.percentile(e,55)].ravel();f,p=welch(v,sr,nperseg=2048)
    c=np.array([10*np.log10(p[(f>=lo)&(f<hi)].mean()+1e-15) if ((f>=lo)&(f<hi)).any() else np.nan for lo,hi in zip(B[:-1],B[1:])]);m=np.sqrt(B[:-1]*B[1:]);c=np.interp(np.log(m),np.log(m)[~np.isnan(c)],c[~np.isnan(c)]);return c-c[(m>250)&(m<2500)].mean()
def dry(a,sr):
    """between the words and right after them the room is turned down, the words themselves are left alone"""
    N,H=1024,256;f,_,Z=stft(a,sr,nperseg=N,noverlap=N-H);P=np.abs(Z)**2;nz=np.percentile(P,8,axis=1,keepdims=True)*2.2;L=np.zeros_like(P);r=10**(-6*H/sr/.38)
    for t in range(5,P.shape[1]): L[:,t]=r*L[:,t-1]+(1-r)*P[:,t-5]
    G=np.sqrt(np.clip(1-(nz+.9*L)/np.maximum(P,1e-15),.05,1));k=np.ones(5)/5;G=np.apply_along_axis(lambda x:np.convolve(x,k,'same'),0,G);G=np.maximum(G,np.roll(G,1,1)*.75)
    _,o=istft(Z*G,sr,nperseg=N,noverlap=N-H);o=o[:len(a)];h=int(.005*sr);n=len(o)//h;e=10*np.log10((o[:n*h].reshape(n,h)**2).mean(1)+1e-12);hi=np.percentile(e,92);g=np.clip((e-(hi-44))/12,0,1)
    s=np.zeros(n);y=0.
    for i in range(n): x=g[min(n-1,i+4)] if i+4<n else 0;x=max(x,g[i]);y+=(x-y)*(.25 if x>y else .05);s[i]=y
    return o*np.interp(np.arange(len(o)),np.arange(n)*h+h/2,.25+.75*s)
def eq(a,sr,T,k=.85,lim=11):
    d=np.clip((T-curve(a,sr))*k,-lim,7);m=np.sqrt(B[:-1]*B[1:]);d=np.convolve(np.pad(d,1,'edge'),[.25,.5,.25],'valid');n=2048;f=np.fft.rfftfreq(n,1/sr);g=np.interp(np.log(np.maximum(f,20)),np.log(m),d);g=np.where(f<62,-30,g);h=np.fft.irfft(10**(g/20));h=np.roll(h,n//2)*np.hanning(n);return np.convolve(a,h,'same')
def smooth(a,sr,up=.045,dn=.22,th=-25.,ratio=2.6):
    """an even level without a jump: the gain follows slowly and starts moving before the word does"""
    h=int(.005*sr);n=len(a)//h+1;x=np.pad(a,(0,n*h-len(a)));e=np.sqrt(np.convolve((x.reshape(n,h)**2).mean(1),np.hanning(9)/np.hanning(9).sum(),'same')+1e-10);d=20*np.log10(e);g=-np.maximum(0,d-th)*(1-1/ratio);y=0.;o=np.zeros(n);L=int(up/.005)
    for k in range(n): t=g[k:k+L+1].min();y+=(t-y)*(1-np.exp(-.005/(up/2 if t<y else dn)));o[k]=y
    o=np.convolve(np.pad(o,6,'edge'),np.hanning(13)/np.hanning(13).sum(),'valid');return a*10**(np.interp(np.arange(len(a)),np.arange(n)*h+h/2,o)/20)
def deboom(a,sr,top=-7.):
    """the lowest tone of the voice may never stand out from the words"""
    N,H=1536,384;f,_,Z=stft(a,sr,nperseg=N,noverlap=N-H);P=np.abs(Z)**2;l=(f>=60)&(f<190);b=(f>=250)&(f<2500);k=np.hanning(9);k/=k.sum();A=np.convolve(P[l].sum(0),k,'same');B_=np.convolve(P[b].sum(0),k,'same');r=10*np.log10((A+1e-12)/(B_+1e-12));g=10**(-np.clip(r-top,0,14)/20);w=np.interp(f,[0,170,260],[1,1,0])[:,None]
    _,o=istft(Z*(g[None]*w+1-w),sr,nperseg=N,noverlap=N-H);return o[:len(a)]
def mic(i,o,T,room=False):
    a,sr=sf.read(i);a=a.mean(1) if a.ndim>1 else a;a=a-a.mean();a=dry(a,sr) if room else a;a=eq(a,sr,T);a=eq(a,sr,T,.5);a=a*10**((-20-10*np.log10((a[np.abs(a)>.01]**2).mean()))/20);a=deboom(a,sr);a=smooth(a,sr);a=sosfiltfilt(butter(4,88,'hp',fs=sr,output='sos'),a)      # nothing below the voice, and this comes last
    t=str(o)+'.t.wav';sf.write(t,a/np.abs(a).max()*.8,sr);m=sp.run(['ffmpeg','-hide_banner','-i',t,'-af','deesser=i=0.25,ebur128','-f','null','-'],capture_output=True,text=True).stderr;I=float(m.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0])
    sp.run(['ffmpeg','-v','error','-y','-i',t,'-af',f'deesser=i=0.25,volume={-15.5-I}dB,alimiter=limit=0.84:attack=8:release=80:level=0,aresample=48000',str(o)],check=True);os.remove(t)
# tone of a finished documentary narration (about 250 Hz … 2.5 kHz = 0 dB)
if __name__=='__main__':
    if sys.argv[1]=='curve': a,s=sf.read(sys.argv[2]);print([round(float(x),1) for x in curve(a,s)])
    else: mic(sys.argv[1],sys.argv[2],np.array(eval(open(sys.argv[3]).read())),'room' in sys.argv)
