"""voices in their places, music whose silence and hit fall on the story → out/film.wav, mouths → out/talk.npz"""
import numpy as np,subprocess as sp,json;from pathlib import Path
H=Path(__file__).resolve().parent;R=48000;FPS=24;HIT=40.95;END=46.4
TAKE=dict(n1='c2',n2='c1',n3='c2',e1='3',o1='3',e2='2',o2='1',n4='c1',w1='3')
AT=dict(n1=.55,n2=6.62,n3=14.72,e1=22.95,o1=25.5,e2=26.75,o2=31.45,n4=35.05,w1=37.25)     # where the first sound of each line is
OWN="highpass=f=72,afftdn=nr=8:nf=-62,equalizer=f=115:t=q:w=1.1:g=1.6,equalizer=f=330:t=q:w=1.0:g=-3,equalizer=f=820:t=q:w=1.4:g=-1.2,equalizer=f=3600:t=q:w=1.0:g=2.6,treble=g=3.4:f=8200,deesser=i=.35:m=.5:f=.55,acompressor=threshold=-21dB:ratio=3:attack=6:release=110:makeup=2,alimiter=limit=.9"
CH=dict(N=OWN,E="highpass=f=95,equalizer=f=300:t=q:w=1:g=-2,treble=g=2:f=7500,acompressor=threshold=-20dB:ratio=2.5:attack=6:release=120",O="highpass=f=85,equalizer=f=300:t=q:w=1:g=-2,treble=g=2:f=7500,acompressor=threshold=-20dB:ratio=2.5:attack=6:release=120",W="highpass=f=38,bass=g=5:f=95,equalizer=f=2600:t=q:w=1:g=1.5,acompressor=threshold=-22dB:ratio=3")
def ff(f,af='anull',ss=0,t=None,ch=1): return np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',str(f),'-af',af,'-ac',str(ch),'-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').reshape(-1,ch).copy()
rms=lambda x:float(np.sqrt((x**2).mean()+1e-12))
def line(i,who):
    x=ff(H/f'out/vo/{i}_{TAKE[i]}.wav',CH[who])[:,0];e=np.convolve(np.abs(x),np.ones(480)/480,'same');on=np.where(e>.02*e.max())[0];a,b=max(0,on[0]-int(.03*R)),min(len(x),on[-1]+int(.10*R));x=x[a:b];k=int(.012*R);x[:k]*=np.linspace(0,1,k);k=int(.08*R);x[-k:]*=np.linspace(1,0,k)**2
    y=x[np.abs(x)>.05*np.abs(x).max()];return x*(.115 if who!='W' else .125)/rms(y)
if __name__=='__main__':
    from lines import L;import soundfile as sf
    N=int(END*R);v=np.zeros((N,2),'f4');T={};nf=int(END*FPS)+2;S={}
    for i,w,_ in L:
        x=line(i,w);j=int((AT[i]-.03)*R);p=dict(E=.44,O=.56).get(w,.5);v[j:j+len(x)]+=x[:,None]*np.array([1.4*(1-p)+.3,1.4*p+.3]);T[i]=(AT[i],AT[i]+len(x)/R-.13);g=S.setdefault(w,np.zeros((nf*4,2)))    # mouth four times a picture
        from numpy.fft import rfft
        for k in range(nf*4):
            c=int((k/(FPS*4)-AT[i]+.03)*R)
            if -1200<c<len(x)+1200:
                q=x[max(0,c-1000):max(0,c+1000)]
                if len(q)>600: s=np.abs(rfft(q*np.hanning(len(q))))**2;f=np.arange(len(s))*R/len(q);g[k]=(rms(q),(s[(f>1400)&(f<4200)].sum()+1e-9)/(s[(f>150)&(f<1400)].sum()+1e-9))
    for w,g in S.items():
        a=np.clip(g[:,0]/(.62*np.percentile(g[g[:,0]>.01,0],92)),0,1)**.8;K=np.array([1,3,5,5,3,1.]);K/=K.sum();a=np.convolve(a,K,'same');b=np.convolve(np.clip(g[:,1]*1.6,0,1),K,'same');S[w]=np.stack([np.where(a<.10,0,a),b],1)
    np.savez(H/'out/talk.npz',**S);json.dump(T,open(H/'out/times.json','w'));print({k:(round(a,2),round(b,2)) for k,(a,b) in T.items()});q=sorted(T.values());print('gaps',[round(b[0]-a[1],2) for a,b in zip(q,q[1:])])
    m=ff(H.parent/'dream/assets/mus/SB_phase-shift.mp3',ss=184.1-HIT-1,t=END+3,ch=2);e=np.array([rms(m[k:k+480]) for k in range(int((HIT-.5)*R),int((HIT+2.5)*R),480)]);d=np.diff(np.log(np.maximum(e,1e-4)));h=int((HIT-.5)*R)+480*(int(np.argmax(d))+1);o=h-int(HIT*R);print('hit moved',round(o/R,3));m=m[o:o+N];t=np.arange(N)/R
    m*=.20/rms(m[int(HIT*R):int((HIT+2)*R)]);lift=np.interp(t,[0,20,30,HIT-1.2,HIT-.6,HIT-.02,HIT],[1.15,1.5,1.9,1.9,.0,.0,1.]);m*=lift[:,None]
    e=np.abs(v).max(1);w=960;z=np.array([e[k:k+w].max() for k in range(0,N,w)]);s=np.zeros(len(z));y=0
    for i,x in enumerate(np.concatenate([z[5:],np.zeros(5)])): q=x>.03;y+=(q-y)*(.25 if q else .05);s[i]=y
    d=np.interp(np.arange(N),np.arange(len(z))*w,s);m*=(10**(-6.5*d/20))[:,None];on=e>.02;print('voice over music %.1f dB'%(20*np.log10(rms(v[on])/rms(m[on]))))
    x=v+m;k=int(1.1*R);x[-k:]*=np.linspace(1,0,k)[:,None]**1.5;k=int(.25*R);x[:k]*=np.linspace(0,1,k)[:,None];sf.write(H/'out/raw.wav',np.tanh(x*1.05)/1.02,R);sf.write(H/'out/voice.wav',v,R)
    sp.run(['ffmpeg','-v','error','-y','-i',str(H/'out/raw.wav'),'-af','loudnorm=I=-15:TP=-1.2:LRA=14:linear=true','-ar','48000',str(H/'out/film.wav')],check=True)
