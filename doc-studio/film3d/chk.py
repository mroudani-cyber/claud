import film,sys,cv2,time,traceback
a,b,out,k=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3],float(sys.argv[4])
F=film.Film(540);I=[]
for i,q in enumerate(F.Q):
    if q['a']<a or q['a']>=b: continue
    for x in q['S']:
        t=x['a']+k*(x['e']-x['a'])
        try: f=F.frame(t)
        except Exception: traceback.print_exc();print('BAD',t,q['room'],type(x['o']).__name__,flush=True);continue
        f=cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA);cv2.putText(f,f"{t:.1f} {q['room'][:3]} {q['tr']}",(6,18),0,.5,(0,255,255),1,cv2.LINE_AA);I.append(f)
import numpy as np
while len(I)%5: I.append(I[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(I[r:r+5]) for r in range(0,len(I),5)]),[1,88])
