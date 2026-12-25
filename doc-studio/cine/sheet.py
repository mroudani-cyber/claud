import cv2,numpy as np,glob,sys
I=[]
for p in sorted(glob.glob(sys.argv[1])):
    a=cv2.imread(p,-1).astype(np.float32);k=a[...,3:]/255 if a.shape[2]==4 else 1;I.append((a[...,:3]*k+np.float32([40,34,30])*(1-k)).astype(np.uint8))
c=int(sys.argv[3])
while len(I)%c: I.append(I[0]*0)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
