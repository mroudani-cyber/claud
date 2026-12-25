"""Narration + music + sound effects → out/mix.wav"""
import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt,oaconvolve
from pathlib import Path
from scipy.ndimage import uniform_filter1d
SR=48000;rng=np.random.default_rng(4)
MUS={'open':[('Darkest_Child',0)],'title':[('Impact_Prelude',0)],'rise':[('Mesmerize',0),('Crypto',0)],'tension':[('Hidden_Agenda',0),('The_Complex',0),('Investigations',0)],'sad':[('Heartbreaking',0),('Dreamy_Flashback',0)],'chase':[('Stay_the_Course',0),('Cryptic_Sorrow',0)],'mystery':[('Comfortable_Mystery',0),('Echoes_of_Time_v2',0)],'clock':[('Crypto',30),('Hidden_Agenda',40),('Unseen_Horrors',0),('The_Complex',60)],'defence':[('Clean_Soul',0),('Mesmerize',40)],'final':[('Lightless_Dawn',0),('Despair_and_Triumph',0)],'credits':[('Despair_and_Triumph',60)]}
def music_names(): return ', '.join(dict.fromkeys(f'“{n.replace("_"," ")}”' for v in MUS.values() for n,_ in v))
def bp(x,lo,hi): return sosfilt(butter(2,[lo/(SR/2),hi/(SR/2)],'band',output='sos'),x)
def lp(x,f): return sosfilt(butter(2,f/(SR/2),output='sos'),x)
T=lambda d:np.arange(int(d*SR))/SR
def env(t,a,d): return np.minimum(t/a,1)*np.exp(-np.maximum(t-a,0)/d)
def sweep(f0,f1,t): return np.sin(2*np.pi*np.cumsum(np.geomspace(f0,f1,len(t)))/SR)
def whoosh(d=.55,lo=300,hi=3800):
    t=T(d);n=rng.normal(0,1,len(t));o=np.zeros(len(t));k=8
    for i in range(k): c=(i+.5)/k;f=lo*(hi/lo)**np.sin(np.pi*c);w=np.exp(-((t/d-c)/.11)**2);o+=bp(n,f*.6,f*1.5)*w
    return o/np.abs(o).max()
def boom(): t=T(2.2);x=sweep(92,30,t)*env(t,.004,.55);x=np.tanh(2.2*x);x[:3000]+=lp(rng.normal(0,1,3000),900)*np.linspace(.8,0,3000);return x
def thud(): t=T(.5);return np.tanh(1.6*sweep(120,46,t)*env(t,.003,.11))+.18*bp(rng.normal(0,1,len(t)),900,4200)*env(t,.001,.018)
def tick(): t=T(.09);return bp(rng.normal(0,1,len(t)),2200,8000)*env(t,.0008,.008)*1.5+np.sin(2*np.pi*1900*t)*env(t,.001,.012)*.4
def paper(): t=T(.4);n=rng.normal(0,1,len(t));return bp(n,1400,7500)*(env(t,.03,.06)+.7*env(np.maximum(t-.16,0),.03,.05)*(t>.16))
def riser(d=2.2): t=T(d);return (bp(rng.normal(0,1,len(t)),500,6000)*.5+.4*sweep(110,440,t))*(t/d)**3
def count(d=1.1): o=np.zeros(int((d+.1)*SR));k=tick();q=0.
    # ticks that slow down as the number settles
def count(d=1.1):
    o=np.zeros(int((d+.2)*SR));k=tick();q=0.;s=.035
    while q<d: i=int(q*SR);o[i:i+len(k)]+=k*(.6+.4*rng.random());q+=s;s*=1.10
    return o
def typ(d=1.0):
    o=np.zeros(int((d+.2)*SR));k=tick();q=0.
    while q<d: i=int(q*SR);o[i:i+len(k)]+=k*(.4+.6*rng.random());q+=.05+.05*rng.random()
    return o*.8
def glitch(): 
    t=T(.35);x=np.sign(np.sin(2*np.pi*np.repeat(rng.integers(90,1400,18),int(len(t)/18)+1)[:len(t)]*t))*(np.repeat(rng.random(18)>.35,int(len(t)/18)+1)[:len(t)]);return lp(x,5000)*.6
def splash(): t=T(1.1);n=rng.normal(0,1,len(t));return bp(n,500,5000)*env(t,.02,.22)+thud_pad(len(t))
def thud_pad(n): x=np.zeros(n);k=thud();x[:len(k)]=k;return x
def chart(): t=T(1.4);return .5*sweep(220,660,t)*np.sin(np.pi*t/1.4)**2*.5+.25*bp(rng.normal(0,1,len(t)),1500,6000)*np.sin(np.pi*t/1.4)**2
FX={'boom':(boom,.40),'sub':(boom,.24),'thud':(thud,.24),'tick':(tick,.20),'paper':(paper,.20),'count':(count,.16),'type':(typ,.13),'glitch':(glitch,.13),'whoosh':(whoosh,.17),'chart':(chart,.16),'splash':(splash,.34),'stamp':(thud,.46),'chapter':(boom,.38),'title':(boom,.42)}
TRV={'whip':(.42,.24,500,5200),'drop':(.42,.22,300,3000),'push':(.5,.2,200,2400),'pull':(.5,.18,200,2400),'ink':(.8,.15,150,1400),'flash':(.3,.2,900,6500),'glitch':None,'fade':None}
def build():
    from film import plan,pcm,VO
    F,V,M,TT=plan();N=int((TT+.5)*SR);vo=np.zeros(N,np.float32);fx=np.zeros((N,2),np.float32);mu=np.zeros((N,2),np.float32)
    f=int(.006*SR)
    for t,k,a,e in V:
        x=pcm(VO/f'{k}.mp3')[int(a*SR):int(e*SR)].copy()
        if len(x)>2*f: x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f)
        i=int(t*SR);x=x[:N-i];vo[i:i+len(x)]+=x
    print('voice laid',flush=True)
    # narration: rumble cut, a little warmth and air, gentle compression
    vo=sosfilt(butter(2,70/(SR/2),'high',output='sos'),vo);vo=vo+.12*bp(vo,110,240)+.14*sosfilt(butter(1,5200/(SR/2),'high',output='sos'),vo)
    n=480;p=np.sqrt(np.convolve(np.add.reduceat(vo**2,np.arange(0,N,n))/n,np.ones(5)/5,'same')+1e-9);act=p>.012;ref=np.median(p[act]);g=np.where(p>ref*.7,(p/(ref*.7))**-.42,1.);g=np.interp(np.arange(N),np.arange(len(g))*n,np.convolve(g,np.ones(5)/5,'same'));vo=vo*g;vo=np.tanh(vo*.13/np.sqrt(np.mean(vo[np.abs(vo)>.012]**2))*1.0)
    def put(x,t,g,pan=0):
        i=int(t*SR);
        if i<0: x=x[-i:];i=0
        x=x[:max(0,N-i)]*g;fx[i:i+len(x),0]+=x*(1-max(0,pan));fx[i:i+len(x),1]+=x*(1+min(0,pan))
    last={}
    for q in F:
        s=q['s'];t=q['t'];r=TRV.get(q['tr'])
        if r: d,g,lo,hi=r;put(whoosh(d,lo,hi),t-d*.5,g,rng.uniform(-.35,.35))
        if q['tr']=='glitch': put(glitch(),t-.1,.10)
        if s.sfx and t-last.get(s.sfx,-9)>(.8 if s.sfx!='tick' else .3): fn,g=FX[s.sfx];put(fn(),t+(.18 if s.sfx in('stamp',) else .02),g,rng.uniform(-.2,.2));last[s.sfx]=t
        if s.sfx=='chapter': put(riser(),t-2.2,.10);put(boom(),t+.35,.26)
        if s.sfx=='title': put(riser(3),t-1.2,.14);put(boom(),t+3.2,.36)
    # reverb tail for the effects
    ir=rng.normal(0,1,(int(1.6*SR),2))*np.exp(-T(1.6)/.32)[:,None];ir/=np.sqrt((ir**2).sum(0));w=np.stack([oaconvolve(fx[:,c],ir[:,c].astype(np.float32))[:N].astype(np.float32) for c in(0,1)],1);fx+=.20*w;del w
    def mp(name):
        c=Path(__file__).parent/'assets/mus'/(name+'.npy')
        if not c.exists(): r=subprocess.run(['ffmpeg','-v','error','-i',str(c.with_suffix('.mp3')),'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout;np.save(c,np.frombuffer(r,np.float32).reshape(-1,2))
        x=np.load(c);l=np.sqrt(np.mean(x**2));return x,l
    M=M+[(TT,None)]
    for (a,k),(b,_) in zip(M,M[1:]):
        L=MUS[k];span=(b-a)/len(L)
        for i,(nm,off) in enumerate(L):
            x,l=mp(nm);x=x[int(off*SR):];s0=a+i*span-(1.0 if i else .0);n=int((span+2.6)*SR);
            while len(x)<n: c=int(3*SR);x=np.concatenate([x[:-c],x[-c:]*np.linspace(1,0,c)[:,None]+x[:c]*np.linspace(0,1,c)[:,None],x[c:]])
            x=x[:n].copy();fi=int((.4 if i==0 else 2.2)*SR);fo=int(2.4*SR);x[:fi]*=np.linspace(0,1,fi)[:,None]**.7;x[-fo:]*=np.linspace(1,0,fo)[:,None];j=max(0,int(s0*SR));x=x[:N-j];mu[j:j+len(x)]+=x*(.070/l)
    vo=vo.astype(np.float32);pr=np.clip(uniform_filter1d((np.abs(vo)>.03).astype(np.float32),int(.5*SR))*3,0,1);du=1-.60*pr
    # the music stops dead just before the big words, then comes back
    cut=np.ones(N,np.float32);R_=int(.09*SR)
    for q in F:
        s=q['s'];k=type(s).__name__
        if getattr(s,'style',None)=='slam' or (k=='HIST' and s.m=='gap') or (k=='R' and s.k=='disguise') or (k=='FALL' and s.m=='land') or (k=='MATCH' and s.done) or (k=='CLOCK' and s.m=='boat'):
            a=max(0,int((q['t']-1.15)*SR));b=min(N,int((q['t']+.12)*SR));c=min(N,b+int(1.4*SR));cut[a:b]=np.minimum(cut[a:b],np.maximum(.05,np.interp(np.arange(b-a),[0,R_*4],[1,.05])));cut[b:c]=np.minimum(cut[b:c],np.linspace(.05,1,c-b))
    du=du*cut
    bed=mu*du[:,None]+fx*(1-.28*pr)[:,None];out=np.stack([vo,vo],1)+bed;out[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
    raw=Path(__file__).parent/'out/raw.wav';import scipy.io.wavfile as w_;w_.write(raw,SR,(out/np.abs(out).max()*.95).astype(np.float32))
    pk=np.abs(out).max()
    m=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(raw),'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;I=float(m.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0])
    # one fixed gain plus a gentle limiter, so quiet moments stay quiet
    subprocess.run(['ffmpeg','-y','-v','error','-i',str(raw),'-af',f'volume={-14.2-I:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=false,aresample={SR}','-c:a','pcm_s16le',str(raw.with_name('mix.wav'))],check=True)
    # the same mix as two separate tracks, for the web player
    for nm,x,o in(('voice',vo,['-ac','1','-b:a','96k']),('music',bed,['-b:a','128k'])):
        subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','1' if x.ndim==1 else '2','-i','-','-af',f'volume={-14.2-I:.2f}dB,alimiter=limit=0.8:level=false',*o,str(raw.with_name(nm+'.mp3'))],input=(x/pk*.95).astype(np.float32).tobytes(),check=True)
if __name__=='__main__': build()
