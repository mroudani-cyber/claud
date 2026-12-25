"""find 16 s windows whose own swells fall on the camera moves"""
import numpy as np,sys
M='/home/user/claud/doc-studio/dream/assets/mus/';HIT=[2.95,6.25,7.7,9.1,11.0,13.1]
for n in['Crypto','Lightless_Dawn','Impact_Prelude','Hidden_Agenda','Investigations','Despair_and_Triumph','Echoes_of_Time_v2','Stay_the_Course','The_Complex','Cryptic_Sorrow']:
    a=np.load(M+n+'.npy',mmap_mode='r');ch=a if a.ndim==1 else (a if a.shape[0]>a.shape[1] else a.T);sr=48000;L=len(ch)/sr;h=1200
    x=np.asarray(ch[:len(ch)//h*h]);x=x.mean(1) if x.ndim==2 else x;e=np.sqrt((x.astype(np.float32).reshape(-1,h)**2).mean(1))+1e-6;fr=sr/h;on=np.maximum(0,np.diff(np.log(e),prepend=0));on=np.minimum(on,1.5)
    best=[]
    for s in np.arange(0,L-17,.05):
        i=int(s*fr);w=e[i:i+int(16*fr)]
        if w.min()<1e-4:continue
        hit=sum(on[int((s+t-.075)*fr):int((s+t+.1)*fr)].max() for t in HIT);rise=np.log(w[int(8*fr):].mean()/w[:int(3*fr)].mean());best.append((hit+.6*min(rise,1.2),round(s,2),round(hit,2),round(rise,2)))
    b=max(best);print(n,a.shape,a.dtype,round(L),b)
