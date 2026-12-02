import numpy as np,soundfile as sf,json
from scipy.signal import butter,sosfilt,fftconvolve
sr=48000;T=json.load(open('timing.json'));D=T['D'];N=int(D*sr);t=np.arange(N)/sr;rng=np.random.default_rng(3)
mus=np.zeros((N,2))
# chord progression (A minor-ish, slow): Am - F - C - G, 8s each
roots=[220.0,174.61,261.63,196.0];qual=[[0,3,7],[0,4,7],[0,4,7],[0,4,7]]
def pad(f,d):
    n=int(d*sr);tt=np.arange(n)/sr;s=sum(np.sin(2*np.pi*f*m*tt+ph)*g for m,g,ph in[(1,1,0),(2,.3,1),(3,.12,2)])
    env=np.minimum(1,tt/2.5)*np.minimum(1,(d-tt)/2.5);return s*env
def piano(f,d=3.5):
    n=int(d*sr);tt=np.arange(n)/sr;s=sum(np.sin(2*np.pi*f*m*tt)*np.exp(-tt*(1.2+m*.8))*g for m,g in[(1,1),(2,.45),(3,.2),(4,.1)]);return s*np.minimum(1,tt/0.005)
seglen=8.0
for i,st in enumerate(np.arange(0,D,seglen)):
    r=roots[i%4];q=qual[i%4]
    for k,semi in enumerate(q):
        f=r/2*2**(semi/12);p=pad(f,seglen+2.5);a=int(st*sr);n=min(len(p),N-a);mus[a:a+n,0]+=p[:n]*.045;mus[a:a+n,1]+=np.roll(p,300)[:n]*.045
    # sparse piano arpeggio
    for j,semi in enumerate([q[0],q[1],q[2],12,q[2],q[1]]):
        ts=st+j*1.33;f=r*2**(semi/12);p=piano(f);a=int(ts*sr);n=min(len(p),N-a)
        if n>0:pan=0.3*np.sin(j);mus[a:a+n,0]+=p[:n]*.05*(1-pan);mus[a:a+n,1]+=p[:n]*.05*(1+pan)
# low cello drone
mus+=np.stack([np.sin(2*np.pi*55*t),np.sin(2*np.pi*55.2*t)],1)*.03*np.minimum(1,t/4)[:,None]
# soft hall on music only
n=int(2.8*sr);tt=np.arange(n)/sr;ir=np.stack([rng.normal(0,1,n),rng.normal(0,1,n)],1)*np.exp(-tt*2.6)[:,None]/np.sqrt(n)*10
sos=butter(2,5000,'low',fs=sr,output='sos');ir=sosfilt(sos,ir,axis=0)
mus=np.stack([fftconvolve(mus[:,0],ir[:,0])[:N],fftconvolve(mus[:,1],ir[:,1])[:N]],1)*0.5+mus*0.5
# voice (dry, clean)
vo=np.zeros((N,2))
for sid,st in T['starts'].items():
    v,vsr=sf.read(f'vo/{sid}.wav');v=v if v.ndim==1 else v.mean(1)
    if vsr!=sr:
        from scipy.signal import resample_poly;v=resample_poly(v,sr,vsr)
    a=int(st*sr);n=min(len(v),N-a);vo[a:a+n]+=v[:n,None]
sos=butter(2,70,'high',fs=sr,output='sos');vo=sosfilt(sos,vo,axis=0)
env=np.convolve(np.abs(vo[:,0]),np.ones(4800)/4800,'same');duck=1-0.5*np.clip(env/(env.max()*0.12),0,1)
fade=np.minimum(1,t/3)*np.minimum(1,(D-t)/4)
mix=vo*1.0+mus*duck[:,None]*0.9*fade[:,None];mix/=np.abs(mix).max()*1.05
sf.write('mix.wav',mix.astype(np.float32),sr);print('ok')
