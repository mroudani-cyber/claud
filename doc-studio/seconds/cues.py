"""when every line is heard, on the clock of the whole film"""
import json;from pathlib import Path;from lines import L
_J=json.loads((Path(__file__).resolve().parent/'out/vo/words.json').read_text())
P=dict(a1=.45,a2=.55,a3=.75,a4=.55,a5=4.3,b1=.4,b2=.7,b3=.8,b4=1.6,c1=.4,c2=.6,c3=.9,c4=.6,c5=1.8,d1=.5,d2=1.6,d3=10.3,d4=.6,d5=1.6,e1=.5,e2=.5,e3=1.5,f1=.5,f2=.8,f3=.5,f4=.4,f5=1.6,g1=.5,g2=.8,g3=.4,g4=1.8,h1=.4,h2=.5,h3=.5,h4=1.0,h5=4.)
T={};t=1.1
for i,_ in L: T[i]=t;t+=_J[i]['d']+P[i]
END=t
S=lambda i,d=0.:T[i]+d
E=lambda i,d=0.:T[i]+_J[i]['d']+d
def at(i,w,n=0,d=0.):
    c=0
    for q,a,b in _J[i]['w']:
        if w.lower() in q.lower():
            if c==n: return T[i]+a+d
            c+=1
    raise KeyError((i,w,[q[0] for q in _J[i]['w']]))
TK=[at('a5','famous')+1.35+k for k in range(3)]                                    # the three ticks before the title
if __name__=='__main__': print(round(END,1));[print(i,round(T[i],2),[(w,round(T[i]+a,2)) for w,a,b in _J[i]['w']]) for i in('a1','a2','a3','a4','a5')]
