"""studio.py IN OUT — a voice as if a close studio microphone took it: no breaths, no room, full low end, even level"""
import sys,subprocess as sp,numpy as np,soundfile as sf
from scipy.signal import butter,sosfiltfilt
def nobreath(a,sr):
    h=int(.01*sr);w=int(.04*sr);n=(len(a)-w)//h;db=np.zeros(n);v=np.zeros(n);hf=np.zeros(n)
    sos=butter(4,3500,'hp',fs=sr,output='sos');b=sosfiltfilt(sos,a)
    for i in range(n):
        x=a[i*h:i*h+w];x=x-x.mean();e=(x**2).mean()+1e-10;db[i]=10*np.log10(e);hf[i]=(b[i*h:i*h+w]**2).mean()/e;c=np.fft.irfft(abs(np.fft.rfft(x,2*w))**2);l,m=sr//260,sr//70;v[i]=c[l:m].max()/(c[0]+1e-9)
    ref=np.percentile(db,90);V=(v>.42)&(db>ref-26);V=np.convolve(V,np.ones(3),'same')>=2;g=np.ones(n);i=0;cut=0
    while i<n:
        if V[i]: i+=1;continue
        j=i
        while j<n and not V[j]: j+=1
        if j-i>=14:                                                    # a gap with no voice in it, longer than any consonant
            s,e=(i+7 if i else 0),(j-8 if j<n else n);loud=(db>ref-19)|((db>ref-24)&(hf>.30))            # anything loud is speech (ch, s, f, a creaky end); breaths are quiet and long
            while s<e and loud[s]: s+=1
            while e>s and loud[e-1]: e-=1
            m=s
            while m<e:                                                 # a short soft burst next to a word is the end or start of a t, k, p or g, not a breath
                if db[m]<=ref-36: m+=1;continue
                q=m
                while q<e and db[q]>ref-36: q+=1
                if q-m<=11 and (m-i<=26 or j-q<=16) and i: loud[max(s,m-1):q+2]=True
                m=q
            for k in range(s,e):
                if not loud[max(0,k-2):k+3].any(): g[k]=0
            cut+=int((g[s:e]==0).sum())
        i=j
    G=np.interp(np.arange(len(a)),np.arange(n)*h+w/2,np.convolve(np.pad(g,2,'edge'),np.ones(5)/5,'valid'));return tight(a*G**2,sr),cut*.01
def tight(a,sr,m=.27):
    """no pause longer than a speaker needs"""
    q=np.convolve(np.abs(a),np.ones(int(.01*sr))/int(.01*sr),'same')<8e-4;o=[];i=0;p=0;f=int(m/2*sr)
    while i<len(a):
        if not q[i]: i+=1;continue
        j=i
        while j<len(a) and q[j]: j+=1
        if j-i>m*sr: o.append(a[p:i+f]);p=j-f
        i=j
    return np.concatenate(o+[a[p:]])
CHAIN=('highpass=f=65,rubberband=pitch=0.97:pitchq=quality,afftdn=nr=10:nf=-52,equalizer=f=120:t=q:w=0.8:g=3.5,equalizer=f=350:t=q:w=1.1:g=-3,equalizer=f=900:t=q:w=1.4:g=-1,equalizer=f=3400:t=q:w=0.9:g=2,treble=g=2:f=9000,'
 'deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=3:attack=6:release=110:makeup=2.2,acompressor=threshold=-12dB:ratio=5:attack=2:release=60,asoftclip=type=tanh:threshold=0.95,alimiter=limit=0.89,aresample=24000')
def studio(i,o):
    a,sr=sf.read(i);a,c=nobreath(a,sr);t=str(o)+'.t.wav';sf.write(t,a,sr);sp.run(['ffmpeg','-v','error','-y','-i',t,'-af',CHAIN,str(o)],check=True);__import__('os').remove(t);return c
if __name__=='__main__': print('breath and air taken out: %.2f s'%studio(*sys.argv[1:3]))
