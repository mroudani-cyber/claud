import numpy as np,soundfile as sf,json,sys
sr=48000;D=155.0;N=int(D*sr);rng=np.random.default_rng(11)
T=json.load(open('timing.json'));starts=T['starts']
def lp(x,a):  # one-pole lowpass, a in (0,1)
    from scipy.signal import lfilter;return lfilter([1-a],[1,-a],x)
def env(n,att,dec): t=np.arange(n)/sr;return np.minimum(1,t/max(att,1e-4))*np.exp(-t/dec)
mus=np.zeros((N,2));sfx=np.zeros((N,2));vo=np.zeros((N,2))
def add(buf,sig,t,g=1,pan=0):
    i=int(t*sr);n=min(len(sig),N-i)
    if n<=0:return
    if sig.ndim==1: sig=np.stack([sig*(1-max(0,pan)),sig*(1+min(0,pan))],1)
    buf[i:i+n]+=sig[:n]*g
# ---------- score ----------
t=np.arange(N)/sr
def saw(f): return 2*((t*f)%1)-1
# sections: (start,end,root Hz,intensity)
secs=[(0,24.8,55,0.5),(24.8,31,41.2,0.9),(31,53,49,0.55),(53,67.4,55,0.7),(67.4,93.4,46.25,0.6),(93.4,121,41.2,0.95),(121,142.8,49,0.75),(142.8,155,36.7,0.5)]
for a,b,f,inten in secs:
    m=(t>=a)&(t<b);fade=np.clip(np.minimum((t-a)/2.0,(b-t)/2.0),0,1)*m
    pad=sum(saw(f*r*(1+d))*g for r,g in[(1,1),(1.5,.5),(2,.45),(3,.18)] for d in(-.003,.003))
    mus[:,0]+=lp(pad,0.985)*fade*0.10*inten;mus[:,1]+=lp(np.roll(pad,240),0.985)*fade*0.10*inten
    sub=np.sin(2*np.pi*f/2*t)*0.18*inten*fade;mus[:,0]+=sub;mus[:,1]+=sub
# tension pulse during invasion chapter (eighths at 92 bpm)
spb=60/92
for k in np.arange(96.8,120.5,spb/2):
    n=int(.12*sr);tt=np.arange(n)/sr;s=np.sin(2*np.pi*82.4*tt)*np.exp(-tt*28)*0.5+lp(rng.normal(0,1,n),0.6)*np.exp(-tt*40)*0.12
    add(mus,s,k,0.55)
def timp(f=55,dec=1.6,g=1.0):
    n=int(3*sr);tt=np.arange(n)/sr;fr=f*(1+0.25*np.exp(-tt*18));return (np.sin(2*np.pi*np.cumsum(fr)/sr)*np.exp(-tt/dec)+lp(rng.normal(0,1,n),0.92)*np.exp(-tt*14)*0.5)*g
for tm in[24.8,31.0,93.4,119.6,148.8]: add(mus,timp(),tm,0.9)
# ---------- sfx ----------
def noise_burst(n,a): return lp(rng.normal(0,1,n),a)
def whoosh(d=0.7):
    n=int(d*sr);tt=np.linspace(0,1,n);x=rng.normal(0,1,n);y=np.zeros(n);acc=0;al=0.97-0.5*np.sin(np.pi*tt)
    for i in range(n):acc=(1-al[i])*x[i]+al[i]*acc;y[i]=acc
    return y*np.sin(np.pi*tt)**2*2.2
def boom(g=1):
    n=int(2.5*sr);tt=np.arange(n)/sr;return (np.sin(2*np.pi*np.cumsum(48*np.exp(-tt*2)+28)/sr)*np.exp(-tt*2.2)*0.9+noise_burst(n,0.85)*np.exp(-tt*6)*0.8)*g
def thud(): n=int(.5*sr);tt=np.arange(n)/sr;return np.sin(2*np.pi*90*tt)*np.exp(-tt*22)*0.8+noise_burst(n,0.5)*np.exp(-tt*50)*0.5
def click(): n=int(.035*sr);tt=np.arange(n)/sr;return noise_burst(n,0.3)*np.exp(-tt*150)*0.7+np.sin(2*np.pi*1800*tt)*np.exp(-tt*200)*0.2
def tear(): n=int(.9*sr);tt=np.arange(n)/sr;x=rng.normal(0,1,n)*(rng.random(n)>0.6);return lp(x,0.4)*np.sin(np.pi*tt/0.9)*1.2
def scratch(d): n=int(d*sr);tt=np.arange(n)/sr;return lp(rng.normal(0,1,n),0.2)*(0.5+0.5*np.sin(2*np.pi*7*tt))*0.25
def siren(d=1.8):
    n=int(d*sr);tt=np.arange(n)/sr;f=900-500*(tt/d);return np.sin(2*np.pi*np.cumsum(f)/sr)*np.minimum(1,tt/0.3)*0.18
for st,ln in[(1.0,1.33),(4.1,0.56),(76.3,1.5)]:
    for k in np.arange(st,st+ln,1/12 if st<70 else 1/16): add(sfx,click(),k+rng.uniform(-0.01,0.01),0.6)
for d in(0,.35,.7): add(sfx,boom(0.9),11.72+d)
for tm in[6.3,24.75,31.0,34.3,52.8,67.2,75.5,87.2,93.4,96.7,120.9,127.2,148.7]: add(sfx,whoosh(),tm-0.3,0.45)
for tm in[40.6,41.7,42.96,70.2,87.62]: add(sfx,thud(),tm+0.1,0.9)
add(sfx,thud(),44.6,0.4);add(sfx,tear(),49.4,0.8)
add(sfx,scratch(0.7),85.2,1);add(sfx,scratch(0.6),85.8,1)
for tm in[113.6,114.6,115.2,115.8]: add(sfx,siren(),tm-1.8,0.8);add(sfx,boom(0.55),tm,1)
for tm in[133.8,134.1,134.5,134.9]: add(sfx,boom(0.5),tm,1)
add(sfx,boom(1.0),119.6,1);add(sfx,timp(41,2.5,0.6),18.4,0.5)
# ---------- voice ----------
for sid,st in starts.items():
    v,vsr=sf.read(f'vo/{sid}.wav');v=v if v.ndim==1 else v.mean(1)
    if vsr!=sr:
        import scipy.signal as ss;v=ss.resample_poly(v,sr,vsr)
    add(vo,v,st,1.0)
# duck music under voice
venv=lp(np.abs(vo[:,0]),0.9995);duck=1-0.55*np.clip(venv/ (venv.max()*0.15),0,1)

from scipy.signal import fftconvolve,butter,sosfilt
def ir(sec,dec):
    n=int(sec*sr);tt=np.arange(n)/sr;l=rng.normal(0,1,n)*np.exp(-tt*6.9/dec);r=rng.normal(0,1,n)*np.exp(-tt*6.9/dec)
    sos=butter(2,4500,'low',fs=sr,output='sos');return np.stack([sosfilt(sos,l),sosfilt(sos,r)],1)/np.sqrt(n)*12
def verb(x,sec,dec,wet):
    I=ir(sec,dec);y=np.stack([fftconvolve(x[:,0],I[:,0])[:len(x)],fftconvolve(x[:,1],I[:,1])[:len(x)]],1);return x*(1-wet)+y*wet
# risers into big moments
def riser(d=2.4):
    n=int(d*sr);tt=np.arange(n)/sr;x=rng.normal(0,1,n);sos=butter(2,[300,6000],'band',fs=sr,output='sos');y=sosfilt(sos,x)*(tt/d)**2.2
    tone=np.sin(2*np.pi*np.cumsum(80+400*(tt/d)**2)/sr)*(tt/d)**2*0.4;return (y*0.7+tone)
for tm in[24.8,31.0,93.4,119.6]: add(sfx,riser(),tm-2.4,0.55)
def hit(g=1):
    n=int(4*sr);tt=np.arange(n)/sr;sub=np.sin(2*np.pi*np.cumsum(38*np.exp(-tt*1.2)+26)/sr)*np.exp(-tt*1.1);
    sos=butter(2,1800,'low',fs=sr,output='sos');nz=sosfilt(sos,rng.normal(0,1,n))*np.exp(-tt*5)*0.7;return (sub+nz)*g
for tm in[24.8,31.0,93.4,119.6,148.8]: add(sfx,hit(0.8),tm,1)
sfx=verb(sfx,3.2,2.6,0.45);mus=verb(mus,2.5,2.2,0.3)
# narrator chain: HPF 80, warmth, compression, room
sos=butter(2,80,'high',fs=sr,output='sos');v=sosfilt(sos,vo,axis=0)
sosw=butter(2,220,'low',fs=sr,output='sos');v=v+sosfilt(sosw,v,axis=0)*0.35
envv=lp(np.abs(v[:,0]),0.999)+1e-6;thr=np.percentile(envv[envv>1e-4],70);gain=np.where(envv>thr,(thr/envv)**0.4,1.0);v=v*gain[:,None]
vo=verb(v,1.2,0.9,0.12)
mix=vo*1.25+mus*duck[:,None]*0.85+sfx*0.6
mix/=np.max(np.abs(mix))*1.05
sf.write('mix.wav',mix.astype(np.float32),sr);print('ok')
