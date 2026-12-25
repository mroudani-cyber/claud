"""How one thing becomes the next.  Nothing hangs in front of the shot and the camera never flies into a picture.
cut    plain, on the word                                   turn   the thing keeps its place on the lens while the room changes, turns over, and is the next thing
drop   the thing keeps its place, falls away; the next one comes up from below          pull   the next picture first fills the frame, then we see where it is
tilt   up into the sky, down out of another one (outdoors)  depth  the next shot comes in through the picture, the background first, the figure last      black  a new part of the story        match  same object, same place on the lens"""
import math,numpy as np
from kit import clamp,lerp,out,ss
PRE=dict(depth=0.,cut=0.,turn=.34,drop=.26,pull=0.,tilt=.50,black=.34,match=0.);POST=dict(depth=.62,cut=0.,turn=.52,drop=.62,pull=1.75,tilt=.70,black=.42,match=1.9)
def E(u,a=2.2,b=2.7): u=clamp(u);return 0. if u<=0 else 1. if u>=1 else u**a/(u**a+(1-u)**b)
CARD={'S','D','P','R','Q','LINE','FOLDER','SEED','STREAMS','SCORE','TWO','TW','CODE','V','HUD'}
def choose(o,kind,OUT):
    """what comes next decides; never the same move twice in a row, and at least as many plain cuts as moves"""
    last=[];cnt={};r=np.random.default_rng(11);run=0
    for k,q in enumerate(o):
        if not k: q['tr']='match';last.append('match');continue
        p=o[k-1];a,b=p['S'][-1]['o'],q['S'][0]['o'];ta,tb=type(a).__name__,type(b).__name__;wa,wb=p['room'] in OUT,q['room'] in OUT;la,lb=p['e']-p['a'],q['e']-q['a'];C=[]
        if q.get('hook') or p.get('hook'): q['tr']='black' if kind(b)=='chap' else 'cut';last.append(q['tr']);run=0;continue
        if 'chap' in(kind(b),) and tb!='Title': q['tr']='tilt' if wa and wb and last[-1]!='tilt' else 'black';last.append(q['tr']);run=1;continue
        if p['room']=='plate' and q['room'] not in('proto','cast','sea') and lb>1.9 and la>1.9 and [x for x in last if x!='cut'][-1:]!=['depth'] and r.random()<.55: q['tr']='depth';last.append('depth');run=1;continue
        if 'cast' in(p['room'],q['room']) or 'proto' in(p['room'],q['room']) or 'plate' in(p['room'],q['room']) or 'sea' in(p['room'],q['room']) or min(la,lb)<2.2: q['tr']='cut';last.append('cut');run=0;continue
        if wa and wb: C.append('tilt')
        if ta in CARD and tb in CARD and q['room'] in('evidence','study'): C.append('turn')
        if ta in CARD|{'T','N','Y'}: C.append('drop')
        if tb in('S','TW') and lb>3.2 and q['room'] in('evidence','study','desk','cinema'): C.append('pull')
        C=[c for c in C if c not in [x for x in last if x!='cut'][-1:]]
        if not C or (run and r.random()<.62): q['tr']='cut';last.append('cut');run=0;continue
        q['tr']=min(C,key=lambda c:cnt.get(c,0)+r.uniform(0,.9));cnt[q['tr']]=cnt.get(q['tr'],0)+1;last.append(q['tr']);run=1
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
