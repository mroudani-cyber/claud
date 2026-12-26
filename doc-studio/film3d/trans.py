"""How one thing becomes the next.  Nothing hangs in front of the shot and the camera never flies into a picture.
cut    plain, on the word                                   turn   the thing keeps its place on the lens while the room changes, turns over, and is the next thing
drop   the thing keeps its place, falls away; the next one comes up from below          pull   the next picture first fills the frame, then we see where it is
tilt   up into the sky, down out of another one (outdoors)  depth  the next shot comes in through the picture, the background first, the figure last      black  a new part of the story        match  same object, same place on the lens"""
import math,numpy as np,moves as MV
from kit import clamp,lerp,out,ss
PRE=dict(depth=0.,cut=0.,turn=.34,drop=.26,pull=0.,tilt=.50,black=.34,match=0.);POST=dict(depth=.62,cut=0.,turn=.52,drop=.62,pull=1.75,tilt=.70,black=.42,match=1.9)
PRE.update(MV.PRE);POST.update(MV.POST)
def E(u,a=2.2,b=2.7): u=clamp(u);return 0. if u<=0 else 1. if u>=1 else u**a/(u**a+(1-u)**b)
CARD={'S','D','P','R','Q','LINE','FOLDER','SEED','STREAMS','SCORE','TWO','TW','CODE','V','HUD'}
AGAIN=122.                                                                 # seconds before the same move may come back
def choose(o,kind,OUT):
    """a move belongs where the story goes on to something new; inside a thought it is a plain cut.  no move comes back within two minutes, and there is air between any two"""
    seen={};last=-9.;nf=[0];r=np.random.default_rng(11)
    def put(q,t): 
        nonlocal last
        q['tr']=t
        if t!='cut':
            seen[t]=q['a'];last=q['a']
            if t in('table','desk','cuts'): q['fg']=nf[0];nf[0]+=1
    for k,q in enumerate(o):
        if not k: put(q,'match');continue
        p=o[k-1];a,b=p['S'][-1]['o'],q['S'][0]['o'];ta,tb=type(a).__name__,type(b).__name__;wa,wb=p['room'] in OUT,q['room'] in OUT;la,lb=p['e']-p['a'],q['e']-q['a'];ok=lambda n:q['a']-seen.get(n,-999)>=AGAIN
        if kind(b)=='chap' and tb!='Title': put(q,next((n for n in(['tilt'] if wa and wb else [])+['black','ink','wall'] if ok(n)),'cut'));continue
        new=p['S'][-1]['beat']!=q['S'][0]['beat'];gap=q['a']-last
        if (q.get('hook') and p.get('hook')) or q.get('hook') or kind(b)=='roll' or gap<6.5 or not(new or gap>13): put(q,'cut');continue
        pl,ql=p['room']=='plate',q['room']=='plate';sp={'cast','proto','sea'};S_=p['room'] in sp or q['room'] in sp;tk=q['plate']['t'] if ql and q['plate'].get('key') else 9;C={}
        def add(n,need_a,need_b,s):
            if ok(n) and la>=need_a and lb>=need_b+(.6 if tk<9 else 0) and (tk>POST[n]*.55 or lb-POST[n]>2.2): C[n]=s+min(3.,(q['a']-seen.get(n,-300))/150)+r.uniform(0,.8)
        add('table',2.4,3.0,1.3);add('desk',2.4,3.0,1.3);add('cuts',2.6,2.8,1.4 if p['room']!='cast' else -1);add('ink',1.6,2.2,.9 if ql or wb else .2);add('wall',1.8,2.2,.4);add('sheet',1.7,2.3,1.6 if tb in('D','P','R') or ta in('D','P','R') else .3)
        if pl and not S_: add('depth',1.9,1.9,1.)
        if wa and wb and not S_: add('tilt',2.2,2.2,.8)
        if not S_ and not pl and not ql:
            if ta in CARD and tb in CARD and q['room'] in('evidence','study'): add('turn',2.2,2.2,1.2)
            if ta in CARD|{'T','N','Y'}: add('drop',2.2,2.2,.9)
        if tb in('S','TW') and q['room'] in('evidence','study','desk','cinema'): add('pull',1.6,3.2,1.2)
        put(q,max(C,key=C.get) if C else 'cut')
# ── things carried from one room into another
def basis(e,p,roll=0.):
    f=p-e;f=f/np.linalg.norm(f);r=np.cross(f,[0,0,1.]);r/=np.linalg.norm(r);u=np.cross(r,f);c,s=math.cos(roll),math.sin(roll);return np.stack([r*c+u*s,u*c-r*s,f])
def rigid(Q,c0,B0,c1,B1,k,st=None,a=1.,gain=1.):
    """move a set of quads: the frame (c0,B0) lands on (c1,B1), k times as large"""
    M=(B1.T@B0)*k;L=[]
    for q in Q:
        if q.get('kind')==3: continue                                       # its shadow stays behind
        z=dict(q,o=c1+M@(np.asarray(q['o'],float)-c0),x=M@np.asarray(q['x'],float),y=M@np.asarray(q['y'],float),nz=1,a=q.get('a',1.)*a)
        if st is not None: z['st']=st
        L.append(z)
    return L
def turnY(B,deg): a=math.radians(deg);c,s=math.cos(a),math.sin(a);x,y,n=B;return np.stack([x*c-n*s,y,x*s+n*c])
def turnZ(B,deg): a=math.radians(deg);c,s=math.cos(a),math.sin(a);x,y,n=B;return np.stack([x*c+y*s,y*c-x*s,n])
def ortho(B): x,y=B[0],B[1];y=y/np.linalg.norm(y);x=x-y*np.dot(x,y);x/=np.linalg.norm(x);return np.stack([x,y,np.cross(x,y)])
class Carry:
    """the last thing of A, at the moment of the cut, seen from B"""
    def __init__(s,A,B,tc):
        s.A,s.B,s.tc=A,B,tc;T=s.T=A.th[-1];e,p,r=A.cam(tc);s.lA=basis(e,p,math.radians(r));s.cA=np.asarray(T.poses[-1]['p'],float);s.bA=ortho(np.stack([T.X,T.Y,T.N]));s.loc=s.lA@(s.cA-e);s.Q=T.items(tc);U=s.U=B.th[0];s.cB=np.asarray(U.poses[0]['p'],float);s.bB=ortho(np.stack([U.X,U.Y,U.N]));s.dA=s.loc[2]
    def lens(s,t):
        """where A's thing is if it never left the lens"""
        e,p,r=s.B.cam(t);L=basis(e,p,math.radians(r));k=max(.05,np.dot(s.cB-e,L[2])*.96)/s.dA;return e+L.T@(s.loc*k),ortho((s.lA@s.bA.T).T@L),k,L
    def look(s): A,B=s.A,s.B;return
    def turn(s,t,u):
        c,b,k,L=s.lens(t);w=E(u,2.0,2.2);wA=np.dot(s.dA,1.)*k;kA=k;ps=s.U.poses[0]['dist'];kB=1.;v=ss(clamp(w*1.0));c1=c*(1-v)+s.cB*v;b1=ortho(b*(1-v)+s.bB*v);th=180*w
        lift=L[2]*(-.10*ps*math.sin(math.pi*w))
        kA*=lerp(1.,min(1.,s.U.rect()[2]/(s.T.rect()[2]*k)),ss(clamp(w/.42)))
        if th<90: return rigid(s.Q,s.cA,s.bA,c1+lift,turnY(b1,th),kA,s.U.st)
        return rigid(s.U.items(t),s.cB,s.bB,c1+lift,turnY(b1,th-180),kB,s.U.st)
    def drop(s,t,u):
        c,b,k,L=s.lens(t);H=s.dA*k*.643*2;ex=max(1.,.5+.5*s.T.rect()[3]*k/H*1.2);f=clamp(u)**2.1;I=[]
        if u<1: I=rigid(s.Q,s.cA,s.bA,c-L[1]*f*H*(.65+ex*.6),turnZ(b,-9*f*(1 if s.B.seed%2 else -1)),k,s.U.st)
        return I
    def rise(s,t,u):
        e=out(clamp(u),3);H=s.U.poses[0]['dist']*1.286;return rigid(s.U.items(t),s.cB,s.bB,s.cB-s.bB[1]*(1-e)*H*1.1,turnZ(s.bB,(1-e)*5),1.,s.U.st) if u>0 else []
