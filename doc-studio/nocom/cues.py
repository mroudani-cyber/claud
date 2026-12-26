"""when every line and word is heard, counted from the start of its section"""
import json;from pathlib import Path
_J=json.loads((Path(__file__).resolve().parent/'out/vo/words.json').read_text());from lines import L
GAP=.42;LEAD=dict(a=1.6,c=.9,l=.9);TAIL=dict(c=2.2,h=1.2,l=3.0);HOLD=dict(c2=.9,c1=.5,h6=.9,b3=.6,b6=.5,e5=.4,g6=.4,i5=.6,l2=.4)
# nobody pauses the same length after every sentence
PAUSE=dict(a1=.80,a2=.30,a3=.62,b1=.22,b2=.55,b3=.40,b4=.70,b5=.18,b6=.35,b7=.62,b8=.80,c1=.28,c2=.75,d1=.20,d2=.46,d3=.78,d4=.34,e1=.24,e2=.66,e3=.50,e4=.20,e5=.72,e6=.36,f1=.55,f2=.26,f3=.85,g1=.30,g2=.18,g3=.64,g4=.48,g5=.90,h1=.36,h2=.95,h3=.52,h4=.20,h5=.70,i1=.74,i2=.60,i3=.25,i4=.82,j1=.90,k1=.24,k2=.70,k3=.55,k4=.88,l1=.58,l2=.30)
T0={};SEC={}
for i,_,_t in L:
    if i in _J: k=i[0];t=SEC.get(k,LEAD.get(k,.7));T0[i]=t;SEC[k]=t+_J[i]['d']+PAUSE.get(i,GAP)+HOLD.get(i,0.)
END={k:v+TAIL.get(k,.5)-GAP for k,v in SEC.items()}
S_=lambda i,d=0.:T0[i]+d
E_=lambda i,d=0.:T0[i]+_J[i]['d']+d
def at(i,w,n=0,d=0.):
    c=0
    for q,a,b in _J[i]['w']:
        if w.lower() in q.lower():
            if c==n: return T0[i]+a+d
            c+=1
    raise KeyError((i,w,[q[0] for q in _J[i]['w']]))
def loud(i,t):
    e=_J[i]['e'];k=(t-T0[i])*50;return 0. if k<0 or k>=len(e)-1 else min(1.,max(0.,(e[int(k)]-.02)*7.5))
if __name__=='__main__':
    print({k:round(v,1) for k,v in END.items()},round(sum(END.values()),1));print({i:round(v,2) for i,v in T0.items()});print(_J['c1']['w'],_J['c2']['w'])
