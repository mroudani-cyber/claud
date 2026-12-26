"""assets/me.wav → assets/ref.wav: the first sentences, long pauses made short"""
import numpy as np,soundfile as sf
a,sr=sf.read('assets/me.wav');c=lambda x,y:a[int(x*sr):int(y*sr)];f=int(.02*sr)
def j(P):
    o=P[0]
    for p in P[1:]: r=np.linspace(0,1,f);o=np.concatenate([o[:-f],o[-f:]*(1-r)+p[:f]*r,p[f:]])
    return o
r=j([c(.30,9.25),c(9.60,13.62),c(14.40,23.95)]);r=r/abs(r).max()*.7;sf.write('assets/ref.wav',np.concatenate([r,np.zeros(int(.12*sr))]),sr);print(len(r)/sr)
