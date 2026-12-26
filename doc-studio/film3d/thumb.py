"""the thumbnail: the film's own boat scene, seen from a little further left, and one line of fact.   thumb.py OUT.png"""
import sys;sys.path[:0]=['.','../dream','../film'];import film,actors,cv2,numpy as np,kit as K
C0=actors.Sea.cam
def cam(s,t):
    e,p,r=C0(s,t);d=p-e;L=np.linalg.norm(d);right=np.cross(d/L,[0,0,1]);right/=np.linalg.norm(right);return e+d*.16,p-right*1.50+np.array([0,0,.22]),0.
actors.Sea.cam=cam
F=film.Film(1080);im=F.frame(696.9).astype(np.float32);H,W=im.shape[:2]
x=np.linspace(0,1,W);sh=np.clip(1-x/.62,0,1)**.8*.62;im*=(1-sh)[None,:,None]                                    # darker behind the words
def put(txt,style,size,x,y,col=(243,246,250),track=0.):
    al,ox,oy,ad=K.word(txt,style,size,track);h,w=al.shape;x,y=int(x+ox),int(y+oy);q=al[...,None];im[y:y+h,x:x+w]=im[y:y+h,x:x+w]*(1-q)+np.float32(col[::-1])*q
put('12 hours','serif',250,92,400);put('are missing','serif',168,96,590);put('from Dream’s','uib',66,102,706);put('“uncut” videos','uib',66,102,790)
cv2.imwrite(sys.argv[1],cv2.resize(np.clip(im,0,255).astype(np.uint8),(1280,720),interpolation=cv2.INTER_AREA))
