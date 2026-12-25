"""contact sheet: python sheet.py out.jpg cols file..."""
import cv2,sys,numpy as np
I=[]
for p in sys.argv[3:]:
    i=cv2.imread(p,-1)
    if i is None:print('skip',p);continue
    if i.ndim==2:i=cv2.cvtColor(i,cv2.COLOR_GRAY2BGR)
    i=(i/257).astype(np.uint8) if i.dtype==np.uint16 else i
    if i.shape[2]==4:a=i[:,:,3:]/255.;i=(i[:,:,:3]*a+np.array([90,20,90])*(1-a)).astype(np.uint8)
    i=cv2.resize(i,(768,432));cv2.putText(i,p[-14:-4],(8,20),0,.5,(0,255,255),1);I.append(i)
c=int(sys.argv[2])
while len(I)%c:I.append(np.zeros_like(I[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]))
