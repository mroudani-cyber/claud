"""mix.py TAKE : one whole take, untouched in its melody; only pauses are cut where a picture needs it → out/film.wav, out/cut.json"""
import sys,json,re,subprocess as sp,numpy as np,soundfile as sf;from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'inhabited'));from mix import ff,rms,R
OWN="highpass=f=65,equalizer=f=130:t=q:w=1:g=1,equalizer=f=340:t=q:w=1:g=-2,equalizer=f=3400:t=q:w=1:g=1,acompressor=threshold=-20dB:ratio=1.6:attack=15:release=200:knee=6"
k=sys.argv[1];W=json.load(open(H/'out/words.json'))[k]['words'];x=ff(H/f'out/vo/{k}.wav',OWN)[:,0];e=np.convolve(np.abs(x),np.ones(480)/480,'same');q=e<.03*np.percentile(e,97);on=np.where(~q)[0];norm=lambda s:re.sub('[^a-z0-9]','',s.lower())
A=.35;LIM=float(sys.argv[2]) if len(sys.argv)>2 else .62;seg=[];p=max(0,on[0]-int(.04*R));gaps=[];i=on[0]
while i<on[-1]:                                                                          # silences, measured in the sound itself
    if q[i]:
        j=i
        while q[j]: j+=1
        if (j-i)/R>.14: gaps.append((i,j))
        i=j
    i+=1
o=[];off=[];pos=int(A*R)-(on[0]-p);cur=p
def add(a,b):
    global pos
    y=x[a:b].copy();f=int(.006*R);y[:f]*=np.linspace(0,1,f);y[-f:]*=np.linspace(1,0,f);o.append((pos,y));off.append((a,b,pos-a));pos+=b-a
for a,b in gaps:
    if (b-a)/R>LIM: c=int(LIM*R*.55);add(cur,a+c);cur=b-int(LIM*R*.45)
add(cur,min(len(x),on[-1]+int(.14*R)));end=pos/R
def at(t):
    n=t*R
    for a,b,d in off:
        if n<b: return (max(n,a)+d)/R
    return end
def snap(t):                                                                               # the word begins where the sound begins
    for a,b in gaps:
        if a/R-.12<t<b/R+.12: return b/R
    return t
w=[(norm(s),float(at(snap(a))),float(at(b))) for s,a,b in W];print([(s,round(a,2)) for s,a,_ in w])
def f(s,n=0): return [a for v,a,_ in w if v==s][n]
c=dict(finds=f('finds'),rooms=f('rooms'),he=f('he'),chests=f('chests'),torches=f('torches'),bridge=f('bridge'),pointing=f('pointing'),house=f('house'),people=f('people'),then=f('then'),another=f('another'),said=f('said'),diff=f('different'));c['and']=f('and',1) if [v for v,_,_ in w].count('and')>1 else f('and')
F=lambda t:round(t*30)/30
c={n:F(t) for n,t in c.items()};c['cutB']=F(c['rooms']-.10);c['dark']=F(end+.10);c['title']=F(end+1.35);E=F(c['title']+2.6);N=int(E*R);v=np.zeros((N,2),'f4')
for a,y in o: v[a:a+len(y)]+=y[:N-a,None]
v*=.115/rms(v[np.abs(v)>.05*np.abs(v).max()]);json.dump(dict(cue=c,end=E,take=k),open(H/'out/cut.json','w'));print(c,E)
h=c['title'];S=39.0-h;m=ff(H.parent/'dream/assets/mus/SB_tears-in-rain.mp3',ss=S,t=E+3,ch=2)                    # the piece itself holds its breath and then opens: that moment is the title
z=np.array([rms(m[i:i+240]) for i in range(0,len(m)-240,240)]);d=np.diff(np.log(z+1e-4));i=int(h*200);i=i+int(np.argmax(np.convolve(d,np.ones(6),'same')[i:i+110]));sh=(i-1)*240-int(h*R);print('the music opens on the title, moved',round(sh/R,3));m=m[sh:sh+N]
s=np.convolve(np.pad(np.abs(v).max(1),(0,0)),np.ones(12000)/12000,'same');s/=s.max();on_=np.abs(v[:,0])>.02;g=rms(v[on_])/rms(m[:int(end*R)])/10**(13/20);n=int((h-.02)*R);G=np.full(N,g);G[n:]=.21/rms(m[n:n+2*R]);k=int(.02*R);G[n-k:n]=np.linspace(g,G[n],k);G[:n]*=(10**(-3*s/20))[:n];m*=G[:,None]*np.interp(np.arange(N)/R,[0,.5,E-1.3,E-.04],[.5,1,1,0])[:,None]
print('voice over music',round(20*np.log10(rms(v[on_])/rms(m[on_])),1),'dB')
sf.write(H/'out/voice.wav',v,R);sf.write(H/'out/raw.wav',np.tanh(v+m),R);sp.run(['ffmpeg','-v','error','-y','-i',str(H/'out/raw.wav'),'-af','loudnorm=I=-14:TP=-1.2:LRA=14:linear=true','-ar','48000',str(H/'out/film.wav')],check=True)
