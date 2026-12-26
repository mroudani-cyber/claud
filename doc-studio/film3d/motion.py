"""Watch every single frame.   motion.py VIDEO [FROM TO]
for each frame: how far the picture moves (optical flow) and how much it changes.  Reports held frames inside a movement (stutter), jumps of the speed (a camera that starts or stops hard),
one-frame flashes, and every cut, with the frame numbers; writes VIDEO.motion.jpg: the 12 worst moments, 9 consecutive frames each."""
import sys,cv2,numpy as np
from pathlib import Path
f=sys.argv[1];a,b=(float(sys.argv[2]),float(sys.argv[3])) if len(sys.argv)>3 else (0,1e9)
c=cv2.VideoCapture(f);fps=c.get(5);i0=int(a*fps);c.set(1,i0);w,h=int(c.get(3)),int(c.get(4));k=320/max(w,h);G=[];T=[]
while True:
    ok,im=c.read()
    if not ok or (i0+len(G))/fps>=b: break
    s=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);T.append(cv2.resize(im,(int(w*230/max(w,h)*1.4),int(h*230/max(w,h)*1.4)),interpolation=cv2.INTER_AREA));G.append(cv2.cvtColor(s,cv2.COLOR_BGR2GRAY))
n=len(G);D=np.zeros(n);V=np.zeros((n,2));Z=np.zeros(n)
for i in range(1,n):
    D[i]=np.abs(G[i].astype(np.float32)-G[i-1]).mean()
    p=cv2.goodFeaturesToTrack(G[i-1],150,.01,6)
    if p is None: continue
    q,st,_=cv2.calcOpticalFlowPyrLK(G[i-1],G[i],p,None,winSize=(21,21),maxLevel=3);st=st.ravel()==1
    if st.sum()<8: continue
    M,_=cv2.estimateAffinePartial2D(p[st],q[st],ransacReprojThreshold=1.5)
    if M is None: continue
    y,x=G[0].shape;m=M@np.array([x/2,y/2,1]);V[i]=(m-(x/2,y/2))/max(x,y)*100;Z[i]=(np.hypot(M[0,0],M[1,0])-1)*100
S=np.hypot(V[:,0],V[:,1])+np.abs(Z)*.5;E=[]
med=lambda i,r=6:np.median(D[max(1,i-r):i+r+1])
cut=[i for i in range(1,n) if D[i]>14 and D[i]>4*max(.6,np.median(np.r_[D[max(1,i-5):i],D[i+1:i+6]]))]
for i in range(2,n-2):
    if min([abs(i-q) for q in cut] or [99])<2: continue
    if D[i]<.12 and D[i-1]>.7 and D[i+1]>.7: E.append((3+D[i+1],i,'held frame inside a movement'))
    if D[i]>5 and np.abs(G[i+1].astype(np.float32)-G[i-1]).mean()<.45*D[i]: E.append((3+D[i],i,'one-frame flash'))
    acc=np.hypot(*(V[i]-V[i-1]));
    if acc>1.1 and acc>2.5*(.15+np.median([np.hypot(*(V[j]-V[j-1])) for j in range(max(2,i-6),min(n,i+7))])): E.append((acc,i,'speed jumps by %.1f%% of the frame'%acc))
E.sort(reverse=True);K=[]
for e in E:
    if all(abs(e[1]-q[1])>7 for q in K): K.append(e)
print(f'{n} frames, {len(cut)} hard cuts at',' '.join(f'{(i0+i)/fps:.2f}' for i in cut));
for e in sorted(K[:24],key=lambda e:e[1]): print(f'{(i0+e[1])/fps:7.2f}s  frame {i0+e[1]:5d}  {e[2]}')
R=[]
for e in sorted(K[:12],key=lambda e:e[1]):
    r=np.hstack([T[min(n-1,max(0,e[1]+j))] for j in range(-4,5)]);cv2.putText(r,f'{(i0+e[1])/fps:.2f}s {e[2]}',(6,18),0,.5,(0,255,255),1);R.append(r)
if R: cv2.imwrite(str(Path(f).with_suffix('.motion.jpg')),np.vstack(R))
