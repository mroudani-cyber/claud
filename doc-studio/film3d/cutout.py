"""a real picture taken apart: every figure in it becomes its own transparent PNG (assets/cut/)"""
import cv2,numpy as np,json
from pathlib import Path
H=Path(__file__).parent;OUT=H/'assets/cut';OUT.mkdir(parents=True,exist_ok=True);S=3
im=cv2.imread(str(H.parent/'dream/assets/th/LNsxw4VRTgQ_default.jpg'));f=im.astype(np.int32);b,g,r=f[...,0],f[...,1],f[...,2];hh,ww=b.shape
sky=(b-r>38)&(b>150);mx,mn=f.max(2),f.min(2);sat=(mx-mn);yy,xx=np.mgrid[0:hh,0:ww]
gray=(sat<26)&(mx>95)
def comp(m,seed):
    n,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=4);x,y=seed;return l==l[y,x]
fg=~sky;up=lambda box:fg&(xx>=box[0])&(xx<box[2])&(yy>=box[1])&(yy<box[3])
low=lambda m,y0:m&((yy<y0)|cv2.morphologyEx((gray|(mx<20)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)).astype(bool))
DV=np.interp(yy,[0,150,185,215,230,720],[1018,1016,1001,1008,1012,1012])      # where the two on the right touch
F=dict(h0=(low(up((0,30,270,600)),398),(150,300)),h1=(up((262,30,464,345)),(360,150)),h2=(up((464,8,636,245)),(530,110)),h3=(up((640,8,816,245)),(740,110)),h4=((up((806,30,1020,345))&(xx<DV)),(920,150)),h5=(low(up((996,30,1280,600))&(xx>=DV),452),(1120,280)))
def save(n,bgr,m,ol=True):
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);m=cv2.drawContours(np.zeros_like(m),[max(c,key=cv2.contourArea)],-1,1,-1)
    inner=cv2.erode(m,np.ones((3,3),np.uint8));col=cv2.inpaint(bgr,((m==0)|(inner==0)).astype(np.uint8)*0+((inner==0)&(cv2.dilate(m,np.ones((5,5),np.uint8))>0)).astype(np.uint8),3,cv2.INPAINT_TELEA)
    P=14;col=cv2.copyMakeBorder(col,P,P,P,P,cv2.BORDER_REPLICATE);m=cv2.copyMakeBorder(m,P,P,P,P,cv2.BORDER_CONSTANT);y,x=np.where(m);x0,x1,y0,y1=max(0,x.min()-8),x.max()+9,max(0,y.min()-8),y.max()+9
    C=cv2.resize(col[y0:y1,x0:x1],None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC);A=cv2.GaussianBlur(cv2.resize(m[y0:y1,x0:x1].astype(np.float32),None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC),(0,0),2.2);A=np.clip((A-.5)*4+.5,0,1)
    O=cv2.GaussianBlur(cv2.dilate((A>.5).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))),(0,0),1.1) if ol else A
    C=C*A[...,None]+np.float32([236,242,246])*(1-A[...,None]);cv2.imwrite(str(OUT/f'{n}.png'),np.dstack([np.clip(C,0,255),O*255]).astype(np.uint8));return [int(x0-P),int(y0-P),int(x1-P),int(y1-P)]
B={}
for n,(m,s) in F.items(): B[n]=save(n,im,comp(m,s))
# the runner: the title of the picture covers his legs, so his flat drawing is completed below it
hx=1000;D=np.zeros((hx,ww,3),np.uint8);D[:hh]=im;K,Wt,Gd=(0,0,0),(255,255,255),(0,160,35);m=np.zeros((hx,ww),np.uint8);m[:505]=(fg&(xx>450)&(xx<830))[:505]
bl=yy[:505]>484;hill=np.zeros_like(m[:505]);m[:505][bl&((xx[:505]<452+0)|(xx[:505]>822))]=0
poly=lambda p,c:(cv2.fillPoly(D,[np.int32(p)],c),cv2.fillPoly(m,[np.int32(p)],1))
poly([(484,556),(530,556),(526,630),(482,630)],Gd);poly([(778,515),(802,515),(802,630),(770,630)],Gd);poly([(455,490),(505,490),(505,537),(529,537),(529,562),(452,562)],K);poly([(798,490),(822,490),(826,516),(801,516)],K)
poly([(503,490),(797,490),(803,549),(503,549)],Wt);poly([(503,536),(530,536),(530,575),(503,575)],K);poly([(530,547),(803,547),(803,575),(530,575)],K);poly([(529,575),(733,575),(790,1000),(497,1000)],K);poly([(551,575),(716,575),(757,1000),(533,1000)],Wt)
B['dream']=save('dream',D,m)
q=cv2.imread(str(OUT/'dream.png'),-1);c=q[...,:3].astype(np.float32);pal=np.float32([(0,0,0),(255,255,255),(0,255,102),(0,160,35),(0,255,95)]);G=im[220,640].astype(np.float32);pal[2]=pal[4]=G;pal=pal[:4];a=((c[:,:,None]-pal[None,None])**2).sum(3).argmin(2);c=cv2.GaussianBlur(pal[a],(0,0),.8);edge=q[...,3]>0;q[...,:3]=np.clip(c,0,255);cv2.imwrite(str(OUT/'dream.png'),q)
# the title, and the empty stage behind them all
tx=((r>150)&(g>120)&(b<110)&(yy>510))|0;tx=cv2.dilate(tx.astype(np.uint8),np.ones((17,17),np.uint8))&((yy>505).astype(np.uint8));x0,x1,y0,y1=70,1225,505,690;A=cv2.resize(cv2.GaussianBlur(tx[y0:y1,x0:x1].astype(np.float32),(0,0),1.),None,fx=2,fy=2);cv2.imwrite(str(OUT/'title.png'),np.dstack([cv2.resize(im[y0:y1,x0:x1],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),A*255]).astype(np.uint8));B['title']=[x0,y0,x1,y1]
al=(fg&(yy<400))|tx.astype(bool);cv2.rectangle(q:=np.zeros_like(tx),(445,170),(835,720),1,-1);al=al|q.astype(bool)
for n in('h0','h5'): x0,y0,x1,y1=B[n];z=cv2.resize(cv2.imread(str(OUT/f'{n}.png'),-1)[...,3],(x1-x0,y1-y0))>40;X0,Y0=max(0,x0),max(0,y0);Z=z[Y0-y0:hh-y0,X0-x0:ww-x0];al[Y0:Y0+Z.shape[0],X0:X0+Z.shape[1]]|=Z
al=cv2.dilate(al.astype(np.uint8),np.ones((7,7),np.uint8));sm=cv2.inpaint(cv2.resize(im,(320,180),interpolation=cv2.INTER_AREA),cv2.resize(al,(320,180),interpolation=cv2.INTER_NEAREST),4,cv2.INPAINT_TELEA);sm=cv2.resize(sm,(ww,hh),interpolation=cv2.INTER_CUBIC);w=cv2.GaussianBlur(al.astype(np.float32),(0,0),2)[...,None];cv2.imwrite(str(OUT/'plate.png'),im*(1-w)+sm*w);json.dump(B,open(OUT/'box.json','w'))
if __name__=='__main__':
    V=[]
    for n in('h0','h1','h2','h3','h4','h5','dream','title'):
        q=cv2.imread(str(OUT/f'{n}.png'),-1).astype(np.float32);a=q[...,3:]/255;v=q[...,:3]*a+np.float32([120,60,140])*(1-a);k=min(480/v.shape[1],480/v.shape[0]);v=cv2.resize(v,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);p=np.zeros((480,480,3),np.float32);p[:v.shape[0],:v.shape[1]]=v;V.append(p)
    cv2.imwrite('out/s/cut.jpg',np.vstack([np.hstack(V[:4]),np.hstack(V[4:]),cv2.resize(cv2.imread(str(OUT/'plate.png')),(1920,1080)).astype(np.float32)[:700]]))
