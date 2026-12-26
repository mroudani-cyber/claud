"""when every line of the narration starts and ends in the film"""
import json;from pathlib import Path;from script1 import L
H=Path(__file__).resolve().parent;V=H/'out/vo'
GAP=dict(a1=.9,a2=.35,a3=.35,a4=.5,a5=1.5,a6=1.1,a7=1.3,b1=2.2,q1=.45,b2=.6,b3=.6,c1=4.4,c2=.7,c3=.6,c4=.6,d1=1.1,d2=.5,d3=.6,e1=1.1,e2=.5,e3=.9);Q1=4.35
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
    return o,t+1.2
C,END=table()
if __name__=='__main__': print(C,END)
