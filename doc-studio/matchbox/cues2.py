"""when every line of the later parts starts and ends.  a part is a list of (name, pause before it, …):
('f1',.8)  a whole line · ('f3a',.5,'f3',None,'round')  a line from after one word up to and with another · ('=knife',.4)  somebody else's voice"""
import json,wave,re,difflib,numpy as np;from pathlib import Path;from script2 import L
H=Path(__file__).resolve().parent;V=H/'out/vo';W2='wifies2.mp4';TXT=dict(L)
QUOTE=dict(                      # file, from, to, picture (clip folder and where in it the quote starts)
 knife=(W2,238.15,242.45,'knife',2.15),rules1=('rules.mp4',72.75,74.05+1.25,'rules1',1.75),dframe=(W2,782.35,789.75,'dframe',.35),dback=(W2,735.05,740.75,'dback',1.05),
 bail=(W2,1422.3,1425.95,'bail',1.3),rooms=(W2,1465.0,1468.65,'rooms',1.0),snake4=(W2,2012.2,2018.9,'snake4',1.2),dice4=(W2,1994.8,1999.75,'dice4',1.0),cave4=(W2,2197.9,2203.0,'cave4',1.0),
 arrows=(W2,2543.7,2546.35,'arrows',1.0),medic=(W2,2571.2,2583.95,'medic',1.0),target=(W2,1396.5,1401.5,'target',1.0),immortal=(W2,2584.8,2590.0,'immortal',1.0))
PARTS=dict(
 p2=[('f1',2.6),('f2',.6),('=knife',.45),('f3a',.7,'f3',None,'round'),('=rules1',.5),('f3b',.55,'f3','round',None),('f4',.7),('f5',1.5),('f6',.6),('f7',.6),
     ('g1',2.0),('g2',.7),('g3',.7),('g4',1.2),('g5',1.0),('g6a',1.6,'g6',None,'explanation'),('=dframe',.4),('g7',.8),('g8',.7),('g9',.45),('g10',1.1),('g11',1.2),('g11b',1.4),('g12',1.0),('g13a',2.4,'g13',None,'this'),('=dback',.35),('g14',.8),('g15',.7)],
 p3=[('h1',1.6),('h2',.7),('h3',.8),('h4',.7),('h5',.6),('h6',.5),('h7',.7),('h8',1.2),('h9a',.6,'h9',None,'gecko'),('=rooms',.6),('h10',.8),('h11a',.8,'h11',None,'it'),('=bail',.4),('h12',.7),
     ('i1',2.2),('i2',.6),('i3',.5),('i4',.8),('i4b',.8),('i4c',.7),('i5',.9),('i6',.6),('=snake4',.6),('i8',.8),('=cave4',.6),('i9',.7),('=dice4',.7),('i11',.9),('i12',.8),('i13',1.0),('i14',.6),('i15',.6),('i16',.7),('i17',1.2),('i18',.8)],
 p4=[('j1',1.6),('j2',.6),('j3',.7),('j4',.8),('j5',.9),('j6',1.3),('j7',.7),('j8a',1.0,'j8',None,'arrow'),('=arrows',.5),('j9',.9),('j10',.9),('q1',.8),('=medic',.6),('q4',1.0),('q5',.9),('=target',.5),('q7',.7),('q8',.7),('q9a',.8,'q9',None,'safe'),('=immortal',.45),('q10',.8),('q11',.6),('q12',.9),('q13',.8),('j11',.9),
     ('k1',1.8),('k2',.5),('k3',.8),('k4',.7),('k5',.9),('k6',.9),('k7',1.0),('k8',.7),('k9',.9),('k10',.9)],
 p5=[('m1',1.8),('m2',.7),('m3',.7),('m4',1.0),('m5',1.0),('m6',.7),('m7',.8),('m8',1.1),('m9',.8),('m10',1.0),('m11',.8),('n1',1.8),('n2',.6),('n3',.7),('n4',.7),('o1',1.8),('o2',.8)])
_w=json.loads((V/'words.json').read_text()) if (V/'words.json').exists() else {}
nz=lambda w:re.sub('[^a-z0-9]','',w.lower())
def length(k):
    f=V/f'{k}.wav'
    if k in _w and f.exists(): x=wave.open(str(f));return x.getnframes()/x.getframerate()
    return len(TXT[k])/14.6+.35
_sd={}
def said(k):
    """the script's own words with the times they were spoken; a word the listener misheard gets its time from its neighbours"""
    if k in _sd: return _sd[k]
    T=[nz(w) for w in TXT[k].split(' ')];n=length(k)/len(TXT[k])
    if k not in _w:
        o=[];i=0
        for w in TXT[k].split(' '): o.append((nz(w),i*n,(i+len(w))*n));i+=len(w)+1
        return o
    H_=[(nz(w),x,y) for w,x,y in _w[k]];ot=[None]*len(T);j0=i0=0
    B=difflib.SequenceMatcher(None,T,[h[0] for h in H_],autojunk=False).get_matching_blocks()
    for i,j,m in B:
        if i>i0:                                                       # words between two sure ones share the time between them, by length
            ta=H_[j0][1] if j>j0 else (H_[j0-1][2] if j0 else 0.);tb=H_[j-1][2] if j>j0 else (H_[j][1] if j<len(H_) else H_[-1][2]);q=np.cumsum([0]+[len(w)+1 for w in T[i0:i]]);q=ta+(tb-ta)*q/q[-1]
            for x in range(i0,i): ot[x]=(T[x],float(q[x-i0]),float(q[x-i0+1]))
        for x in range(m): ot[i+x]=(T[i+x],H_[j+x][1],H_[j+x][2])
        i0,j0=i+m,j+m
    _sd[k]=ot;return ot
def bounds(e):
    """a part of a line: from the middle of the pause before it to the middle of the pause after it"""
    k,w0,w1=e[2:];S=said(k);a,b=0.,length(k)
    if w0: i=[j for j,s in enumerate(S) if s[0].startswith(w0)][0];a=max(S[i][2]+.03,(S[i][2]+S[i+1][1])/2-.02)
    if w1: i=[j for j,s in enumerate(S) if s[0].startswith(w1)][0 if (k,w1)!=('h11','it') else 0];b=(S[i][2]+S[i+1][1])/2+.02 if i+1<len(S) else b
    return a,b
class Cue:
    def __init__(s,part,tail=2.6):
        t=0.;s.C={};s.J=[]
        for e in PARTS[part]:
            k=e[0];t+=e[1]
            if k[0]=='=': f,a,b,*_=QUOTE[k[1:]];s.J.append(('q',k[1:],t,a,b));d=b-a
            elif len(e)>2: a,b=bounds(e);s.J.append(('v',e[2],t,a,b));d=b-a;s.C.setdefault('_'+k,(e[2],a))
            else: d=length(k);s.J.append(('v',k,t,0,d))
            s.C[k]=(round(t,3),round(t+d,3));t+=d
        s.END=round(t+(8. if part=='p5' else tail),3);s.part=part
    def S(s,k,d=0.): return s.C[k][0]+d
    def E(s,k,d=0.): return s.C[k][1]+d
    def at(s,k,word,n=0,d=0.):
        """the moment a word is said"""
        src,o=s.C.get('_'+k,(k,0.));L=[a for w,a,b in said(src) if w.startswith(word) and a>=o-.05];return s.C[k][0]+L[n]-o+d
if __name__=='__main__':
    import sys
    for p in PARTS:
        c=Cue(p);print(p,round(c.END,1),'missing',[j[1] for j in c.J if j[0]=='v' and j[1] not in _w][:40])
        if len(sys.argv)>1: print(c.C)
