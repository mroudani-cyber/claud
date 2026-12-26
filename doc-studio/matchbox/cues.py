"""when every line of the narration starts and ends in the film"""
import json;from pathlib import Path;from script1 import L
H=Path(__file__).resolve().parent;V=H/'out/vo'
GAP=dict(a1=.9,a2=.35,a3=.35,a4=.5,a5=1.5,a6=1.7,a7=2.3,b1=2.4,q1=.45,b2=.6,b3=.6,c1=4.4,c2=.7,c3=.6,c4=.7,d1=2.0,d2=.5,d3=1.1,e1=1.3,e2=.7,e3=1.3);Q1=4.35
def dur(i,w):
    f=V/f'{i}.wav'
    if f.exists(): import wave;x=wave.open(str(f));return x.getnframes()/x.getframerate()
    return len(w.split())/2.55
def table():
    t=0;o={};J=[]
    for i,w in L:
        J.append((i,w))
        if i=='b1': J.append(('q1',None))
    for i,w in J: t+=GAP[i];d=Q1 if i=='q1' else dur(i,w);o[i]=(round(t,3),round(t+d,3));t+=d
    return o,t+3.2
C,END=table()
_w=json.loads((V/'words.json').read_text()) if (V/'words.json').exists() else {}
def at(k,word,n=0,d=0.):
    """the moment a word is said (n: which one of them)"""
    return C[k][0]+[a for w,a,b in _w[k] if w.lower().strip('.,?!').startswith(word)][n]+d
if __name__=='__main__': print(C,END)
