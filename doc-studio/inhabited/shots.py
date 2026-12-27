"""shots.py OUT W H N t… : pictures of these moments on one sheet"""
import sys,numpy as np,film,cv2;o,w,h,n=sys.argv[1],*map(int,sys.argv[2:5]);film.setup(w,h);O=[]
for t in map(float,sys.argv[5:]):
    a=film.picture(round(t*24)/24,n)[...,::-1].copy();cv2.putText(a,f'{t:.2f}',(6,18),0,.55,(0,255,255),1);O.append(a);print(t,flush=True)
c=4
while len(O)%c: O.append(O[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(O[i:i+c]) for i in range(0,len(O),c)]))
