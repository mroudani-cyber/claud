"""Flat artwork the 3D sets use: the runner's skin, prints for the wall, the mask."""
import cv2,numpy as np
from pathlib import Path
H=Path(__file__).parent;D=H.parent/'dream/assets';O=H/'assets/art';O.mkdir(parents=True,exist_ok=True)
G=(24,238,132);K=(14,14,16);W=(244,246,246)          # BGR
def skin():
    s=np.zeros((64,64,4),np.uint8);R=lambda x,y,w,h,c:s.__setitem__((slice(y,y+h),slice(x,x+w)),(*c,255))
    R(0,0,32,16,G);R(0,13,32,3,K);R(16,0,8,8,K)                      # head: lime hood, black below
    R(16,16,24,16,W);R(16,20,4,12,W);R(28,20,4,12,W);R(20,16,8,4,G);R(16,30,24,2,K)
    R(21,23,1,1,K);R(26,23,1,1,K);R(21,25,1,1,K);R(26,25,1,1,K);R(21,26,6,1,K)   # the smile sits on the chest
    for x,y in((40,16),(32,48)):
        R(x,y,16,16,W);R(x+4,y,4,4,G);R(x,y+4,16,2,G);R(x,y+4,4,12,K);R(x+8,y+4,4,12,K);R(x,y+13,16,3,G);R(x+8,y,4,4,G)
        o=x+4 if y==16 else x+7;R(o,y+6,1,7,K)
    for x,y in((0,16),(16,48)): R(x,y,16,16,W);R(x,y+4,4,12,K);R(x+8,y+4,4,12,K);R(x,y+14,16,2,K)
    cv2.imwrite(str(O/'runner.png'),s)
def crop(src,x0,y0,x1,y1,out,w=1400,edge=.035):
    im=cv2.imread(str(D/src));h,ww=im.shape[:2];im=im[int(y0*h):int(y1*h),int(x0*ww):int(x1*ww)];im=cv2.resize(im,(w,int(im.shape[0]*w/im.shape[1])),interpolation=cv2.INTER_AREA if im.shape[1]>w else cv2.INTER_CUBIC)
    e=int(w*edge);im=cv2.copyMakeBorder(im,e,e,e,e,cv2.BORDER_CONSTANT,value=(236,241,243)) if e else im;cv2.imwrite(str(O/(out+'.jpg')),im,[1,93]);print(out,im.shape)
def foodbar():
    """a straight enlargement of the real frame, nothing redrawn"""
    c=cv2.imread(str(D/'th/qvcnEsA2mL8_3.jpg'))[632:716,540:800];c=cv2.resize(c,None,fx=8,fy=8,interpolation=cv2.INTER_LANCZOS4);e=int(c.shape[1]*.035);cv2.imwrite(str(O/'food.jpg'),cv2.copyMakeBorder(c,e,e,e,e,cv2.BORDER_CONSTANT,value=(236,241,243)),[1,95]);print('food',c.shape)
def mask():
    n=1024;m=np.full((n,n,3),(232,236,238),np.uint8);m=np.clip(m+np.random.default_rng(1).normal(0,2.5,(n,n,1)),0,255).astype(np.uint8)
    cv2.ellipse(m,(350,400),(38,52),8,0,360,(20,20,22),-1,16);cv2.ellipse(m,(680,370),(38,52),8,0,360,(20,20,22),-1,16)
    a=np.linspace(.12,.88,60)*np.pi;p=np.stack([512+330*np.cos(a),500+230*np.sin(a)],1);M=cv2.getRotationMatrix2D((512,512),7,1);p=p@M[:,:2].T+M[:,2];cv2.polylines(m,[p.astype(np.int32)],False,(20,20,22),34,16)
    cv2.imwrite(str(O/'mask.png'),m)
if __name__=='__main__':
    skin();foodbar();mask()
    crop('yt_videos.png',0,0,1,1,'page',3200,0)
    crop('dex_pay.png',.09,.20,.91,1,'dex');crop('pcg_admit.png',.20,.44,.62,1,'pcg');crop('jolt5h.png',0,.0,1,1,'clock',1800,.02);crop('wp_manhunt.png',.15,.08,.78,1,'wiki')
    for a,b in(('report-1','rep1'),('report-10','rep10'),('report-22','rep22'),('critique-1','crit'),('rebuttal-1','reb'),('report-3','rep3')): crop(f'doc/{a}.png',0,0,1,1,b,1100,0)
    for v,o in(('qvcnEsA2mL8_1','s1'),('qvcnEsA2mL8_2','s2'),('qvcnEsA2mL8_3','s3'),('Wt1J9FGGqOU_1','s4'),('Wt1J9FGGqOU_3','s5'),('CtpdMkKvB6U_default','face')): crop(f'th/{v}.jpg',0,0,1,1,o,1280)
