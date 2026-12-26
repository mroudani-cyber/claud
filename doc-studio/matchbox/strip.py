"""strip.py OUT.jpg t0 t1 n [t0 t1 n …] — finished frames, small, with times"""
import cv2,sys,numpy as np
a=sys.argv[2:];I=[]
for i in range(0,len(a),3):
    for t in np.linspace(float(a[i]),float(a[i+1]),int(a[i+2])):
        f=cv2.resize(cv2.imread('out/p1/%05d.jpg'%min(3445,round(t*24))),(480,270),interpolation=cv2.INTER_AREA);cv2.putText(f,'%.2f'%t,(5,18),0,.55,(0,0,255),2);I.append(f)
while len(I)%6: I.append(I[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+6]) for i in range(0,len(I),6)]))
