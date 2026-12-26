"""figures cut out of real frames, with a paper edge round them → assets/cuts/<name>.png"""
import cv2,numpy as np,sys
from pathlib import Path
import stage,kit as K,depth as DP
O=Path(__file__).parent/'assets/cuts';O.mkdir(exist_ok=True,parents=True)
# name: still, box of the figure (x0,y0,x1,y1 in 0..1)
L=dict(book=('km1IlBAZJH0_1',(.0,.0,.62,1.)),torch=('km1IlBAZJH0_2',(.33,.0,.78,1.)),george=('qvcnEsA2mL8_1',(.24,.2,.62,.98)),jungle=('rWiZqBjyMEA_2',(.40,.36,.62,.9)),mask=('CtpdMkKvB6U_default',(.22,.12,.82,1.)),snow=('LNsxw4VRTgQ_1',(.22,.0,.60,1.)),horse=('y9TgiCIw9lQ_2',(.32,.22,.92,.98)),carrot=('WJw_PtZpnnQ_3',(.2,.30,.62,.99)),bread=('WJw_PtZpnnQ_2',(.30,.50,.74,1.)),furnace=('qvcnEsA2mL8_3',(.22,.25,.75,.8)),bbh=('WJw_PtZpnnQ_1',(.36,.05,.64,.75)),group=('km1IlBAZJH0_default',(.12,.0,.80,.98)))
def cut(n):
    st,(x0,y0,x1,y1)=L[n];a=K.still(st)[...,:3];h,w=a.shape[:2];f=max(1,1280/w);a=cv2.resize(a,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC);h,w=a.shape[:2]
    d=cv2.resize(DP.of(K.still(st)[...,:3],'cut:'+str(st)),(w,h)).astype(np.float32)/255;X0,Y0,X1,Y1=[int(v) for v in(x0*w,y0*h,x1*w,y1*h)];b=d[Y0:Y1,X0:X1];t=cv2.threshold((b*255).astype(np.uint8),0,1,cv2.THRESH_BINARY+cv2.THRESH_OTSU)[0]/255
    m=np.full((h,w),cv2.GC_BGD,np.uint8);m[Y0:Y1,X0:X1]=np.where(b>t+.06,cv2.GC_PR_FGD,cv2.GC_PR_BGD);core=cv2.erode((b>t+.10).astype(np.uint8),np.ones((25,25)));m[Y0:Y1,X0:X1][core>0]=cv2.GC_FGD
    cv2.grabCut(np.ascontiguousarray(a),m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);s=((m==1)|(m==3)).astype(np.uint8);k,lb,st_,_=cv2.connectedComponentsWithStats(s)
    s=(lb==1+np.argmax(st_[1:,4])).astype(np.uint8);s=cv2.morphologyEx(s,cv2.MORPH_CLOSE,np.ones((15,15)));s=cv2.morphologyEx(s,cv2.MORPH_OPEN,np.ones((31,31) if n=='group' else (9,9)));k,lb,st_,_=cv2.connectedComponentsWithStats(s);s=(lb==1+np.argmax(st_[1:,4])).astype(np.uint8);P=40;s=cv2.copyMakeBorder(s,P,P,P,P,cv2.BORDER_CONSTANT);a=cv2.copyMakeBorder(a,P,P,P,P,cv2.BORDER_REPLICATE);s=(cv2.GaussianBlur(s.astype(np.float32),(0,0),3)>.5).astype(np.float32)
    o=(cv2.GaussianBlur(cv2.dilate(s,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))),(0,0),4)>.5).astype(np.float32);s=cv2.GaussianBlur(s,(0,0),1.);o=cv2.GaussianBlur(o,(0,0),1.);c=a*s[...,None]+np.float32([232,240,243])*(1-s[...,None]);r=np.dstack([c,o*255]).clip(0,255).astype(np.uint8);y,x=np.where(o>.02);return r[y.min():y.max()+1,x.min():x.max()+1]
if __name__=='__main__':
    R=[]
    for n in L:
        r=cut(n);cv2.imwrite(str(O/f'{n}.png'),r);f=300/max(r.shape[:2]);q=cv2.resize(r,None,fx=f,fy=f,interpolation=cv2.INTER_AREA);t=np.full((300,300,3),(60,70,90),np.float32);h,w=q.shape[:2];y,x=(300-h)//2,(300-w)//2;k=q[...,3:]/255.;t[y:y+h,x:x+w]=t[y:y+h,x:x+w]*(1-k)+q[...,:3]*k;R.append(t)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+6]) for i in range(0,len(R),6)]))
