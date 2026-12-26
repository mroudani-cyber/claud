"""every frame, the way an eye sees it: jumps between neighbours, stuck frames"""
import cv2,numpy as np,sys
from pathlib import Path
O=Path(__file__).parent/'out'
for c in('intro','sky','carry'):
    F=sorted((O/c).glob('*.jpg'));I=[cv2.imread(str(f),cv2.IMREAD_REDUCED_COLOR_4).astype(np.float32) for f in F];d=np.array([np.abs(a-b).mean() for a,b in zip(I,I[1:])]);m=np.array([np.median(d[max(0,i-4):i+5]) for i in range(len(d))])
    print(c,len(F),'jumps',[(i+1,round(float(d[i]),1),round(float(m[i]),1)) for i in range(len(d)) if d[i]>2.2*m[i]+3],'still',[i+1 for i in range(len(d)) if d[i]<.15])
def strip(c,a,b,s,o):
    I=[]
    for n in range(a,b,s): i=cv2.resize(cv2.imread(str(O/c/f'{n:04d}.jpg')),(512,288),interpolation=cv2.INTER_AREA);cv2.putText(i,str(n),(5,18),0,.55,(0,0,255),2);I.append(i)
    while len(I)%5: I.append(I[0]*0)
    cv2.imwrite(o,np.vstack([np.hstack(I[i:i+5]) for i in range(0,len(I),5)]))
S=sys.argv[1];strip('intro',40,72,1,S+'/a.jpg');strip('intro',98,134,1,S+'/b.jpg');strip('carry',26,82,2,S+'/c.jpg')
