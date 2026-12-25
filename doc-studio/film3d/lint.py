"""every text in the film, checked where it really lands on the screen: text on text, text cut by the frame, text covered, text under the ground.   lint.py A B [step]"""
import film,stage as ST,r3d as R3,numpy as np,cv2,sys,math
from collections import defaultdict
A,B=float(sys.argv[1]),float(sys.argv[2]);dt=float(sys.argv[3]) if len(sys.argv)>3 else .25;TXT={};SOL=set();T0=ST.Thing.T
def T(s,im,prem=False):
    t=T0(s,im,prem);c=im[...,:3].reshape(-1,3);a=im[...,3]>60
    if not prem and im.shape[0]>8 and (c==c[0]).all() and a.any() and not a.all():
        y,x=np.where(a.any(1))[0],np.where(a.any(0))[0];h,w=a.shape;n=round(h/w) if h>w*4 else 0;TXT[id(t.t)]=(x[0]/w*2-1,x[-1]/w*2-1,1-y[0]/h*2,1-y[-1]/h*2) if not n else (-.78,.78,.62,-.62)
    elif a.mean()>.9: SOL.add(id(t.t))
    return t
ST.Thing.T=T;F=film.Film(540);P=R3.persp(R3.FOV,16/9,.02,260);H=defaultdict(list)
def proj(M,q,b):
    x0,x1,y0,y1=b;p=np.array([q['o']+q['x']*x+q['y']*y for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]);h=np.c_[p,np.ones(4)]@M.T
    if (h[:,3]<.05).any(): return None,None,p
    return np.float32(np.c_[(h[:,0]/h[:,3]+1)*960,(1-h[:,1]/h[:,3])*540]),h[:,3].mean(),p
SCR=np.float32([(0,0),(1920,0),(1920,1080),(0,1080)]);ar=lambda p:abs(cv2.contourArea(p));ix=lambda a,b:cv2.intersectConvexConvex(cv2.convexHull(a),cv2.convexHull(b))[0]
def add(kind,s,i,t,v): H[(kind,i)].append((t,v))
for i,q in enumerate(F.Q):
    if q['e']<A or q['a']>=B or q['room'] in('cast','sea'): continue
    s=F.sc(i);D0=F.dur(i) if i and q['tr'] in('into','out') else 0;nx=F.Q[i+1] if i+1<len(F.Q) else None;D1=F.dur(i+1) if nx and nx['tr'] in('into','out') else 0
    for t in np.arange(q['a']+.05,q['e'],dt):
        kw={};lf=None;w0=w1=0
        if D0 and q['tr']=='out': p=film.clamp((t-(q['a']-D0*film.PH))/D0);w0=1-film.E(p,1.7,2.6)
        if D1 and nx['tr']=='into': p=film.clamp((t-(nx['a']-D1*film.PH))/D1);w1=film.E(p,2.6,1.7)
        if max(w0,w1)>.30: continue
        V,e,f=s.view(t,intro=w0,outro=w1);M=P@V;I=s.items(t);n=len(I)
        if w0>0: I=I+s.leaf(s.white,0)
        if w1>0: I=I+s.leaf(s.white,-1)
        X=[];C=[]
        for k,z in enumerate(I):
            if z.get('a',1.)<.5 or z.get('mul')==(0,0,0): continue
            d=id(z['tex'])
            if d in TXT:
                b=TXT[d];p,w,P3=proj(M,z,b)
                if p is not None: X.append((k,p,w,P3))
            elif k>=n or d in SOL or z['tex'] is getattr(s.th,'x',None):
                p,w,_=proj(M,z,(-1,1,1,-1))
                if p is not None: C.append((k,p,w))
        cap=bool(s.src(t)[0]);seen=t>min(q['a']+1.2,q['e']-.3) and max(w0,w1)<.02
        for a in range(len(X)):
            k,p,w,P3=X[a];S=max(ar(p),1.)
            if ix(p,SCR)<S*.02: continue
            for b in range(a): r=ix(p,X[b][1])/max(1.,min(S,ar(X[b][1])));r>.10 and add('TEXT ON TEXT',s,i,t,r)
            c=1-ix(p,SCR)/S;seen and c>.02 and add('CUT BY FRAME',s,i,t,c)
            m=p.min(0),p.max(0);seen and c<=.02 and (min(m[0][0],1920-m[1][0])<36 or min(m[0][1],1080-m[1][1])<30) and add('TOO NEAR THE EDGE',s,i,t,min(m[0][0],1920-m[1][0],m[0][1],1080-m[1][1])/100)
            for kk,pp,ww in C:
                if ww<w-.02: r=ix(p,pp)/S;r>.06 and add('COVERED'+(' BY DOOR' if kk>=n else ''),s,i,t,r)
            if cap: r=ix(p,np.float32([(70,1005),(900,1005),(900,1050),(70,1050)]));r>300 and add('ON THE CREDIT',s,i,t,r/S)
            if s.room.hm is not None: r=max(s.room.ground(v[0],v[1])-v[2] for v in P3);r>.03 and add('IN THE GROUND',s,i,t,r)
            seen and p[:,1].max()-p[:,1].min()<16 and add('TOO SMALL',s,i,t,(p[:,1].max()-p[:,1].min())/100)
    s.free();F.S.pop(i,None)
for (k,i),L in sorted(H.items(),key=lambda x:x[1][0][0]): q=F.Q[i];v=max(L,key=lambda x:x[1]);o=[x for x in q['S'] if x['a']<=v[0]+.01][-1]['o'] if q['S'][0]['a']<=v[0] else q['S'][0]['o'];print(f"{L[0][0]:7.1f}-{L[-1][0]:7.1f} {k:18s} x{len(L):<3d} worst {v[1]:.2f} at {v[0]:.2f}  {q['room']:9s}{type(o).__name__} {str(getattr(o,'x',getattr(o,'l',getattr(o,'m','')))) [:34]}",flush=True)
print('LINTED',A,B)
