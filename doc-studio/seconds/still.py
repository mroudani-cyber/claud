"""still.py PART OUT t t t …: moments of a part"""
import sys,importlib,cv2,numpy as np,view,idx;m=importlib.import_module(sys.argv[1]);v=view.View();m.setup(v,idx.IDS);R=[]
import time
for t in map(float,sys.argv[3:]): q=time.time();a=cv2.resize(cv2.cvtColor(v.frame(m.scene,t,3),cv2.COLOR_RGB2BGR),(640,360),interpolation=cv2.INTER_AREA);cv2.putText(a,f'{t:.1f}',(6,20),0,.6,(0,255,255),1);R.append(a);print(t,round(v.mv,1),'px',round(time.time()-q,2),'s')
while len(R)%3: R.append(R[0]*0)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(R[i:i+3]) for i in range(0,len(R),3)]))
