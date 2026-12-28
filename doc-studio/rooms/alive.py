"""alive.py IN OUT K word:+semitones… : widens the melody that is already there and leans on the words that carry the story"""
import os,sys,json,re,numpy as np,soundfile as sf,parselmouth as pm;from parselmouth.praat import call;from pathlib import Path
H=Path(__file__).resolve().parent;a,b,K=sys.argv[1],sys.argv[2],float(sys.argv[3]);x,r=sf.read(H/f'out/vo/{a}.wav');W=json.load(open(H/'out/words.json'))[a]['words'];n=lambda s:re.sub('[^a-z0-9]','',s.lower());E=dict((q.split(':')[0],float(q.split(':')[1])) for q in sys.argv[4:])
s=pm.Sound(x,r);m=call(s,'To Manipulation',.01,70,260);p=call(m,'Extract pitch tier');N=call(p,'Get number of points');T=np.array([call(p,'Get time from index',i+1) for i in range(N)]);F=np.array([call(p,'Get value at index',i+1) for i in range(N)]);c=np.median(F);st=12*np.log2(F/c);st=np.clip(st,-6,6)*K;g=np.zeros(len(x));tt=np.arange(len(x))/r
for w,u,v in W:
    if n(w) in E:
        e=E[n(w)];mid=u+(v-u)*.42;L=max(.14,(v-u)*.55);st+=e*np.exp(-.5*((T-mid)/(L*.7))**2);g+=.75*e*np.exp(-.5*((tt-mid)/(L*.8))**2)
st=7*np.tanh(st/7)+float(os.environ.get('SH',0));q=call('Create PitchTier','p',0,s.duration)
for t,f in zip(T,c*2**(st/12)): call(q,'Add point',float(t),float(f))
call([q,m],'Replace pitch tier');y=call(m,'Get resynthesis (overlap-add)').values[0];y=y*10**(g[:len(y)]/20);sf.write(H/f'out/vo/{b}.wav',y/max(1,abs(y).max()/.95),r);print(b,'words move now',round(float(st.std()),1))
