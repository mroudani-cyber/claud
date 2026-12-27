"""voices in their places, music whose silence and hit fall on the story → out/film.wav, mouths → out/talk.npz"""
import numpy as np,subprocess as sp,json;from pathlib import Path
H=Path(__file__).resolve().parent;R=48000;FPS=24;
TAKE=dict(n1='c2',n2='c1',n3='c2',e1='3',o1='3',e2='2',o2='1',n4='c1',w1='3')
AT=dict(n1=.55,n2=6.62,n3=14.72,e1=22.95,o1=25.5,e2=26.75,o2=31.45,n4=35.05,w1=37.25)     # where the first sound of each line is
OWN="highpass=f=65,equalizer=f=130:t=q:w=1:g=1.2,equalizer=f=340:t=q:w=1:g=-2,equalizer=f=3400:t=q:w=1:g=1.3,treble=g=1.8:f=8500,acompressor=threshold=-22dB:ratio=2:attack=12:release=160:knee=5,alimiter=limit=.9"
CH=dict(N=OWN,E="highpass=f=95,equalizer=f=300:t=q:w=1:g=-2,treble=g=2:f=7500,acompressor=threshold=-20dB:ratio=2.5:attack=6:release=120",O="highpass=f=85,equalizer=f=300:t=q:w=1:g=-2,treble=g=2:f=7500,acompressor=threshold=-20dB:ratio=2.5:attack=6:release=120",W="highpass=f=38,bass=g=5:f=95,equalizer=f=2600:t=q:w=1:g=1.5,acompressor=threshold=-22dB:ratio=3")
def ff(f,af='anull',ss=0,t=None,ch=1): return np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',str(f),'-af',af,'-ac',str(ch),'-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').reshape(-1,ch).copy()
rms=lambda x:float(np.sqrt((x**2).mean()+1e-12))
def line(i,who):
    x=ff(H/f'out/vo/{i}_{TAKE[i]}.wav',CH[who])[:,0];e=np.convolve(np.abs(x),np.ones(480)/480,'same');on=np.where(e>.02*e.max())[0];a,b=max(0,on[0]-int(.03*R)),min(len(x),on[-1]+int(.10*R));x=x[a:b];k=int(.012*R);x[:k]*=np.linspace(0,1,k);k=int(.08*R);x[-k:]*=np.linspace(1,0,k)**2
    y=x[np.abs(x)>.05*np.abs(x).max()];return x*(.115 if who!='W' else .125)/rms(y)
# ---- mouths: letters give the shape, the voice gives the strength
def shapes(w):
    w=''.join(c for c in w.lower() if c.isalpha());w=w[:-1] if len(w)>3 and w[-1]=='e' else w;o=[];i=0
    M=dict(a=(.95,.1),e=(.55,.7),i=(.5,.8),o=(.8,-.8),u=(.45,-.9),y=(.4,.7),m=(0,0),b=(0,0),p=(0,0),f=(.12,.3),v=(.12,.3),w=(.25,-1.),r=(.35,-.4),l=(.4,.2),t=(.22,.4),d=(.25,.3),s=(.15,.8),n=(.25,.3),h=(.45,.1),g=(.35,.1),k=(.3,.2),c=(.3,.2),j=(.3,-.4),x=(.25,.5),q=(.3,-.7),z=(.15,.8))
    while i<len(w):
        t=w[i:i+2]
        if t in('th',): o.append((.2,.4,1));i+=2
        elif t in('oo','ou','ow'): o.append((.6,-.95,2));i+=2
        elif t in('ee','ea','ie'): o.append((.45,.95,2));i+=2
        elif t in('ai','ay','ei'): o.append((.75,.6,2));i+=2
        elif len(t)==2 and t[0]==t[1]: o.append((*M[t[0]],1));i+=2
        else: o.append((*M[w[i]],1.8 if w[i] in 'aeiou' else 1));i+=1
    return o
def mouth(words,x,at,nf):
    """96 looks a second: opening, width"""
    n=nf*4;g=np.zeros((n,2));env=np.array([rms(x[max(0,int((k/96-at)*R)-700):int((k/96-at)*R)+700]) if 0<(k/96-at)*R<len(x) else 0 for k in range(n)]);env=np.clip(env/(.7*np.percentile(env[env>.01],90)),0,1)
    for w,a,b in words:
        P=shapes(w)
        if not P: continue
        W=np.cumsum([0]+[p[2] for p in P]);W=a+(b-a)*W/W[-1]
        for (m,q,_),u,v in zip(P,W,W[1:]): i,j=int(u*96),max(int(u*96)+1,int(v*96));g[i:j]=(m,q)
    q=np.array([1,2,3,3,2,1.]);q/=q.sum();g=np.stack([np.convolve(g[:,k],q,'same') for k in(0,1)],1);g[:,0]*=np.where(env<.07,0,.35+.65*env);return g
if __name__=='__main__':
    from lines import L,PAR;import soundfile as sf;W=json.load(open(H/'out/words.json'));PICK=json.load(open(H/'out/pick.json'));S={};T={};Q={};V=[]
    def put(i,f,who,at):
        """at: when the first sound is heard; → end"""
        x=ff(H/f'out/vo/{f}.wav',CH[who])[:,0];e=np.convolve(np.abs(x),np.ones(480)/480,'same');on=np.where(e>.02*e.max())[0];c=max(0,on[0]-int(.03*R));x=x[c:min(len(x),on[-1]+int(.12*R))].copy();k=int(.008*R);x[:k]*=np.linspace(0,1,k);k=int(.09*R);x[-k:]*=np.linspace(1,0,k)**2
        y=x[np.abs(x)>.05*np.abs(x).max()];x*=(.115 if who!='W' else .125)/rms(y);d=at-.03-c/R;w=[(a,max(at,b+d),q+d) for a,b,q in W[f]];V.append((who,at-.03,x));Q[i]=w;T[i]=(at,at-.03+len(x)/R-.12);return T[i][1]
    P=lambda i:f"{i}_{PICK[i]}"
    t=put('pa',P('pa'),'N',.45);t=put('pb',P('pb'),'N',t+.32);t=put('e1','e1_3','E',t+.42);t=put('o1','o1_3','O',t+.16);t=put('e2','e2_2','E',t+.24);t=put('o2','o2_1','O',t+.20);t=put('pc',P('pc'),'N',t+.26);t=put('w1','w1_3','W',t+.34);HIT=round((t+.58)*FPS)/FPS
    t=put('pd',P('pd'),'N',HIT+3.75);t=put('pe',P('pe'),'N',t+.38);t=put('pf',P('pf'),'N',t+.45);END=round((t+1.5)*FPS)/FPS;N=int(END*R);nf=int(END*FPS)+2;v=np.zeros((N,2),'f4')
    for who,a,x in V: p=dict(E=.44,O=.56).get(who,.5);j=int(a*R);v[j:j+len(x)]+=x[:,None]*np.array([1.4*(1-p)+.3,1.4*p+.3])
    for i,(who,a,x) in zip(T,V):
        if who in 'EOW': S.setdefault(who,np.zeros((nf*4,2)));S[who]=np.maximum(S[who],0)+0;g=mouth(Q[i],x,a,nf);m=g[:,0]>0;S[who][m]=g[m]
    np.savez(H/'out/talk.npz',**S);json.dump(dict(T=T,W=Q,HIT=HIT,END=END),open(H/'out/times.json','w'));print({k:(round(a,2),round(b,2)) for k,(a,b) in T.items()},HIT,END)
    m=ff(H.parent/'dream/assets/mus/SB_phase-shift.mp3',ss=184.1-HIT-1,t=END+3,ch=2);m=np.pad(m,((0,max(0,int((END+3)*R)-len(m))),(0,0)));e=np.array([rms(m[k:k+480]) for k in range(int((HIT-.5)*R),int((HIT+2.5)*R),480)]);d=np.diff(np.log(np.maximum(e,1e-4)));h=int((HIT-.5)*R)+480*(int(np.argmax(d))+1);o=h-int(HIT*R);print('hit moved',round(o/R,3));m=m[o:o+N];t=np.arange(N)/R
    m*=.20/rms(m[int(HIT*R):int((HIT+2)*R)]);lift=np.interp(t,[0,20,30,HIT-1.2,HIT-.6,HIT-.02,HIT],[1.15,1.5,1.9,1.9,.0,.0,1.]);m*=lift[:,None]*np.interp(t,[HIT,HIT+3.2,HIT+4.2,END],[1,1,.62,.75])[:,None]
    e=np.abs(v).max(1);w=960;z=np.array([e[k:k+w].max() for k in range(0,N,w)]);s=np.zeros(len(z));y=0
    for i,x in enumerate(np.concatenate([z[5:],np.zeros(5)])): q=x>.03;y+=(q-y)*(.25 if q else .05);s[i]=y
    d=np.interp(np.arange(N),np.arange(len(z))*w,s);m*=(10**(-6.5*d/20))[:,None];on=e>.02
    for a_,b_,g_ in((0,HIT-.6,10.),(HIT+3.2,END,11.)):                                       # the voice stays clearly in front
        i,j=int(a_*R),int(b_*R);q=on[i:j];k=rms(v[i:j][q])/rms(m[i:j][q])/10**(g_/20);ramp=np.ones(N);ramp[i:j]=k;w_=int(.8*R);q_=np.cumsum(np.pad(ramp,(w_//2+1,w_//2),'edge'));ramp=(q_[w_:]-q_[:-w_])/w_ if a_>0 else np.where(np.arange(N)<j,k,1.);ramp=ramp[:N];m*=ramp[:,None]
    print('voice over music %.1f dB'%(20*np.log10(rms(v[on])/rms(m[on]))))
    x=v+m;k=int(1.1*R);x[-k:]*=np.linspace(1,0,k)[:,None]**1.5;k=int(.25*R);x[:k]*=np.linspace(0,1,k)[:,None];sf.write(H/'out/raw.wav',np.tanh(x*1.05)/1.02,R);sf.write(H/'out/voice.wav',v,R)
    sp.run(['ffmpeg','-v','error','-y','-i',str(H/'out/raw.wav'),'-af','loudnorm=I=-15:TP=-1.2:LRA=14:linear=true','-ar','48000',str(H/'out/film.wav')],check=True)
