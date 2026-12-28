"""mix2.py : each line in its own mood, set down with the pauses of someone telling it → out/voice.wav, film.wav, cue2.json"""
import sys,json,re,subprocess as sp,numpy as np,soundfile as sf;from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'inhabited'));from mix import ff,rms,R
OWN="highpass=f=65,equalizer=f=130:t=q:w=1:g=1,equalizer=f=340:t=q:w=1:g=-2,equalizer=f=3400:t=q:w=1:g=1,acompressor=threshold=-20dB:ratio=1.5:attack=15:release=200:knee=6"
W=json.load(open(H/'out/words.json'));n_=lambda s:re.sub('[^a-z0-9]','',s.lower())
# file, words come from, pause before it, loudness, longest silence inside
L=json.load(open(H/'out/lines.json'));pos=.40;w=[];o=[]
for f,src,gap,db,lim,tp in L:
    x=ff(H/f'out/vo/{f}.wav',OWN+f',atempo={tp}')[:,0];e=np.convolve(np.abs(x),np.ones(480)/480,'same');q=e<.06*np.percentile(e,97);on=np.where(~q)[0];x=x/rms(x[np.abs(x)>.05*np.abs(x).max()])*.115*10**(db/20);p=max(0,on[0]-int(.03*R));S=[(s,a/tp,b/tp) for s,a,b in W[src]['words']];z=min(on[-1]+int(.10*R),int((S[-1][2]+.20)*R));on=on[on<z];seg=[];i=on[0];cur=p
    while i<on[-1]:
        if q[i]:
            j=i
            while q[j]: j+=1
            if (j-i)/R>lim: seg.append((cur,i+int(lim*R*.55)));cur=j-int(lim*R*.45)
            i=j
        i+=1
    seg.append((cur,min(z,len(x))));pos+=gap;of=[]
    for a,b in seg: y=x[a:b].copy();k=int(.006*R);y[:k]*=np.linspace(0,1,k);y[-k:]*=np.linspace(1,0,k);o.append((int(pos*R),y));of.append((a/R,b/R,pos-a/R));pos+=(b-a)/R
    for s,a,b in S:
        d=next((d for u,v,d in of if a<v),of[-1][2]);w.append(({'chest':'chests'}.get(n_(s),n_(s)),max(a,of[0][0])+d,b+d))
print([(s,round(float(a),2)) for s,a,_ in w])
F=lambda t:round(t*24)/24
def f(s,n=0): return [a for v,a,_ in w if v==s][n]
end=pos;c=dict(finds=f('finds'),rooms=f('rooms'),he=f('he'),chests=f('chests'),torches=f('torches'),bridge=f('unfinished'),pointing=f('pointing'),house=f('house'),people=f('people'),fake=f('fake'),then=f('then'),another=f('another'),had=f('had'),diff=f('different'));c['and']=f('unfinished')-.32
c={k:F(v) for k,v in c.items()};c['port']=F(c['rooms']-.08);c['back']=F(c['port']+.60);c['rec']=F(c['port']-3.4);c['link']=F(c['had']-.05);c['dark']=F(end-.12);c['title']=F(end+1.05);E=F(c['title']+2.7);N=int(E*R);v=np.zeros((N,2),'f4')
for a,y in o: v[a:a+len(y)]+=y[:N-a,None]
json.dump(dict(cue=c,end=E),open(H/'out/cue2.json','w'));print(c,E)
h=c['title'];S=39.0-h;pre=max(0,-S);m=ff(H.parent/'dream/assets/mus/SB_tears-in-rain.mp3',ss=max(0,S),t=E+3,ch=2)
z=np.array([rms(m[i:i+240]) for i in range(0,len(m)-240,240)]);d=np.diff(np.log(z+1e-4));i=int(h*200);i=i+int(np.argmax(np.convolve(d,np.ones(6),'same')[i:i+110]));sh=(i-1)*240-int(h*R);print('music opens on the title, moved',round(sh/R,3));m=m[sh:sh+N]
s=np.convolve(np.abs(v).max(1),np.ones(12000)/12000,'same');s/=s.max();on_=np.abs(v[:,0])>.02;g=rms(v[on_])/rms(m[:int(end*R)])/10**(9/20);n=int((h-.02)*R);G=np.full(N,g);G[n:]=.21/rms(m[n:n+2*R]);k=int(.02*R);G[n-k:n]=np.linspace(g,G[n],k);G[:n]*=(10**(-3*s/20))[:n];m*=G[:,None]*np.interp(np.arange(N)/R,[0,.5,E-1.3,E-.04],[.5,1,1,0])[:,None]
print('voice over music',round(20*np.log10(rms(v[on_])/rms(m[on_])),1),'dB');sf.write(H/'out/voice.wav',v,R);sf.write(H/'out/raw.wav',np.tanh(v+m),R);sp.run(['ffmpeg','-v','error','-y','-i',str(H/'out/raw.wav'),'-af','loudnorm=I=-14:TP=-1.2:LRA=14:linear=true','-ar','48000',str(H/'out/film.wav')],check=True)
