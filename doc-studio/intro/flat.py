"""The flat chapter: a hand-made map, cut-out players, real frames from the recording, one travelling 2.5D camera."""
import cv2,math,numpy as np,random,cam as C
from pathlib import Path
H=Path(__file__).parent;A=H/'assets';D=H.parent/'dream/assets';E=C.E;W,HH=1920,1080;FC=1493.3
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(np.float32)
rd=lambda p:lin(cv2.imread(str(p))[:,:,:3].astype(np.float32)/255)
def noise(h,w,seed,b=3,o=6,p=.52):
    r=np.random.default_rng(seed);z=np.zeros((h,w),np.float32);a=1
    for k in range(o):n=b*2**k;z+=a*cv2.resize(r.random((n+2,int(n*w/h)+2),np.float32),(w,h),interpolation=cv2.INTER_CUBIC);a*=p
    return (z-z.min())/(z.max()-z.min())
# ---------------------------------------------------------------- the map: x -1500..5200, y -1150..1150, one px per unit
X0,Y0,MW,MH=-1500,-1150,6700,2300;CELL=14
def route(n=900):
    P=np.float32([(-900,-60),(-300,40),(250,-150),(800,60),(1350,190),(1850,60),(2350,-140),(2850,20),(3250,120),(3700,40)]);t=np.linspace(0,len(P)-1.001,n);o=[]
    for u in t:
        i=int(u);f=u-i;p=[P[max(0,min(len(P)-1,i+k))] for k in(-1,0,1,2)];o.append(.5*((2*p[1])+(-p[0]+p[2])*f+(2*p[0]-5*p[1]+4*p[2]-p[3])*f*f+(-p[0]+3*p[1]-3*p[2]+p[3])*f**3))
    o=np.float32(o);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))];return o,s
RT,RS=route();at=lambda s:np.array([np.interp(s,RS,RT[:,0]),np.interp(s,RS,RT[:,1])])
def hexc(h): return [int(h[i:i+2],16)/255 for i in(4,2,0)]
def make_map():
    h,w=MH//CELL,MW//CELL;n=noise(h,w,3,3,5);m=noise(h,w,11,6,4);x=np.arange(w)[None,:]*CELL+X0;col=np.zeros((h,w,3),np.float32)
    n=n+.0*x;P=lambda c,k:col.__setitem__(k,hexc(c))
    P('7d8a4a',np.ones_like(n,bool));P('667540',n>.55);P('8a9458',(n<.42));P('c9b27c',n<.345);P('5f8794',n<.315);P('4d7484',n<.25);P('8b867b',n>.70);P('a7a297',n>.77);P('4e6135',(m>.60)&(n>.40)&(n<.68))
    net=(x+260*(n-.5)+180*(m-.5))>2550;P('7c3127',net);P('5d231f',net&(n>.55));P('d07a2c',net&(n<.36));P('e0a040',net&(n<.30));P('3b3034',net&(n>.72))
    hgt=np.round(n*22);sh=1+.13*np.sign(hgt-np.roll(hgt,1,0));col=np.clip(col*sh[:,:,None],0,1)*(1+.05*(np.random.default_rng(1).random((h,w,1))-.5))
    col=cv2.resize(col.astype(np.float32),(MW,MH),interpolation=cv2.INTER_NEAREST)
    f=noise(MH,MW,21,4,7,.6);g=np.random.default_rng(2).normal(0,1,(MH,MW)).astype(np.float32);fib=cv2.GaussianBlur(g,(0,0),1.2)*.035+cv2.GaussianBlur(g,(0,0),sigmaX=9,sigmaY=.8)*.05
    paper=np.float32(hexc('d9c7a0'))*(.86+.24*f+fib)[:,:,None]
    fold=np.ones((MH,MW),np.float32)
    for fx in range(-900,5200,760):d=np.arange(MW)+X0-fx;fold*=(1-.20*np.exp(-(d/5)**2)+.10*np.exp(-((d-16)/16)**2))[None,:]
    for fy in(-420,360):d=np.arange(MH)+Y0-fy;fold*=(1-.20*np.exp(-(d/5)**2)+.10*np.exp(-((d-16)/16)**2))[:,None]
    ink=lin(np.clip(col*(paper/np.float32(hexc('d9c7a0')))*1.02,0,1));paper=lin(np.clip(paper,0,1))
    # the painted map grows out along the route: when does each spot turn to colour?
    s=8;yy,xx=np.mgrid[0:MH:s,0:MW:s].astype(np.float32);xx+=X0;yy+=Y0;T=np.full(xx.shape,1e9,np.float32)
    for k in range(0,len(RT),9):T=np.minimum(T,np.hypot(xx-RT[k,0],yy-RT[k,1])*1.15+RS[k])
    nz=noise(*T.shape,31,8,6,.6);T=cv2.resize(T+620*(nz-.5),(MW,MH),interpolation=cv2.INTER_CUBIC)+cv2.GaussianBlur(g,(0,0),3)*60
    # the number is printed into the map, worn where the paper is worn
    import typo
    def press(txt,style,px,track,cx,cy,col,k):
        a=typo.mask(txt,style,px,track,.05);hh,ww=a.shape;x0=int(cx-ww/2-X0);y0=int(cy-hh/2-Y0);w=np.clip(1.25-1.0*np.clip(noise(hh,ww,len(txt),9,6,.62)-.48,0,1)*2,.55,1);a=(cv2.GaussianBlur(a,(0,0),1.1)*w*k)[:,:,None];q=ink[y0:y0+hh,x0:x0+ww];q[:]=q*(1-a)+q*np.float32(col)*a
    press('12,045,021','poster',330,.01,1700,322,(.055,.045,.05),.96);press('views','italic',170,.0,2150,512,(.04,.035,.42),.98)
    # light on the table: a warm lamp pool and the shadow of window bars
    yy,xx=np.mgrid[0:MH:10,0:MW:10].astype(np.float32);xx+=X0;yy+=Y0;L=.34+.95*np.exp(-((yy+40)/620)**2)*(.72+.28*np.sin(xx/520+.6));bar=((xx*.42+yy)%330);L*=1-.42*np.clip((np.abs(bar-165)-108)/26,0,1);L=cv2.resize(cv2.GaussianBlur(L,(0,0),2.2),(MW,MH))
    return paper*fold[:,:,None],ink*fold[:,:,None],T,L[:,:,None]*np.float32([.80,.95,1.10])
MAP=make_map()
def rgba(c,a): return np.dstack([c*a[:,:,None],a]).astype(np.float32)
def card(im,w,h,b=20,rad=0):
    """a printed photo with a white border"""
    im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA if im.shape[1]>w else cv2.INTER_CUBIC);c=np.full((h+2*b,w+2*b,3),.80,np.float32)*np.float32([.92,.97,1]);c[b:-b,b:-b]=im;return rgba(c,np.ones(c.shape[:2],np.float32))
from PIL import Image,ImageDraw,ImageFont
import glob
def slip(txt,size=58):
    """a typed paper label"""
    f=[p for p in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'LiberationMono-Bold' in p or 'DejaVuSansMono-Bold' in p];F=ImageFont.truetype(sorted(f)[-1],size);w=int(F.getlength(txt))+70;h=int(size*1.75)
    i=Image.new('L',(w,h),0);ImageDraw.Draw(i).text((35,h*.17),txt,font=F,fill=255);t=np.asarray(i,np.float32)/255;t*=np.clip(.72+.5*noise(h,w,5,14,4),0,1);p=np.float32([.62,.76,.82])*(.92+.12*noise(h,w,8,6,5))[:,:,None];c=p*(1-t[:,:,None]*.94)
    a=np.ones((h,w),np.float32);r=np.random.default_rng(len(txt))
    for y in range(h):
        k=int(5+3*math.sin(y*.7)+r.random()*4);a[y,:k]=0;a[y,-k:]=0
    return rgba(c,a)
def sticker(p):
    i=cv2.imread(str(p),-1).astype(np.float32)/255;a=i[:,:,3];k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15));o=cv2.GaussianBlur(cv2.dilate(a,k),(0,0),1.1);c=lin(i[:,:,:3]);c=(c+(c.mean(2,keepdims=True)-c)*.16)*.92;c=c*a[:,:,None]+.78*(1-a[:,:,None]);return rgba(c,o)
SPR={n:[sticker(A/'spr'/f'{n}_{k}.png') for k in range(8)] for n in('Dream','GeorgeNotFound','Sapnap','BadBoyHalo','Antfrost','awesamdude') if (A/'spr'/f'{n}_7.png').exists()}
S1,S2,S3=[rd(D/'th'/f'qvcnEsA2mL8_{k}.jpg') for k in(1,2,3)]
import typo
C1=card(S1,700,394);C2=card(S2,760,428);C2g=C2.copy();_l=C2[:,:,:3]@np.float32([.11,.59,.3]);C2g[:,:,:3]=_l[:,:,None]*np.float32([.72,.9,1.0]);L1=slip('"UNCUT"  April 2021');L2=slip('12,045,021 views')
SC3=1.5;P3=(3500.,30.);C3=card(S3,int(1280*SC3),int(720*SC3),34)
N2=noise(C2.shape[0],C2.shape[1],77,5,6)
# ---------------------------------------------------------------- camera
def camera(t):
    """x, y, distance, tilt back, turn, roll.  every move overlaps the next"""
    a,b,c=E(t,4.25,6.0,.5,.6),E(t,5.45,6.75,.55,.75),E(t,7.0,8.36,.62,.72)
    x=-250+650*a+1310*b+(P3[0]-1710)*c;y=-40+90*a-10*b+(P3[1]-40)*c
    d1=FC/(1920/(1280*SC3*.6765))                     # fills the frame exactly as the television picture will
    d=C.lg(C.lg(C.lg(1500,1180,a),1420,b),d1,c);tilt=.40-.10*a+.12*b-.42*c;turn=-.16+.10*a+.14*b-.08*c;roll=.07-.05*a-.09*b+.07*c
    return x,y,d,tilt,turn,roll
def pose(t):
    x,y,d,ti,tu,ro=camera(t);cr,sr=math.cos(ro),math.sin(ro);ct,st=math.cos(ti),math.sin(ti);cu,su=math.cos(tu),math.sin(tu)
    Rz=np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]]);Rx=np.array([[1,0,0],[0,ct,-st],[0,st,ct]]);Ry=np.array([[cu,0,su],[0,1,0],[-su,0,cu]]);R=Rz@Rx@Ry
    return R,np.array([x,y]),d
def proj(cam,P):
    """P: x, y (down), h above the table"""
    R,c,d=cam;q=(np.asarray(P,float)-[c[0],c[1],0])*[1,1,-1]@R.T;z=q[:,2]+d;return np.c_[q[:,0]/z*FC+960,q[:,1]/z*FC+540],z
def put(img,cam,L,pos,size,rot,h,focus,ap,shadow=0,light=1.,mul=1.):
    ih,iw=L.shape[:2];w=size;hh=size*ih/iw;c,s=math.cos(rot),math.sin(rot);K=[(-w/2,-hh/2),(w/2,-hh/2),(w/2,hh/2),(-w/2,hh/2)]
    Q=[(pos[0]+c*x-s*y,pos[1]+s*x+c*y,h) for x,y in K];p,z=proj(cam,Q)
    if z.min()<60 or p[:,0].max()<-300 or p[:,0].min()>2220 or p[:,1].max()<-300 or p[:,1].min()>1380:return img
    src=np.float32([[0,0],[iw,0],[iw,ih],[0,ih]])
    if shadow:
        q,_=proj(cam,[(a+shadow*.55+h*.35,b+shadow*.8+h*.5,0) for a,b,_ in Q]);m=cv2.warpPerspective(L[:,:,3],cv2.getPerspectiveTransform(src,np.float32(q)),(W,HH),flags=cv2.INTER_AREA);m=cv2.GaussianBlur(m,(0,0),5+h*.12+shadow*.3);img=img*(1-.62*m[:,:,None])
    o=cv2.warpPerspective(L,cv2.getPerspectiveTransform(src,np.float32(p)),(W,HH),flags=cv2.INTER_AREA);zc=z.mean();coc=ap*abs(1/focus-1/zc)*FC
    if coc>.7:o=disc(o,coc)
    lx=int(np.clip(pos[0]-X0,0,MW-1));ly=int(np.clip(pos[1]-Y0,0,MH-1));lt=(MAP[3][ly,lx]*.7+.35)*light
    return img*(1-o[:,:,3:])+o[:,:,:3]*lt*mul
_K={}
def disc(o,r):
    f=1
    while r>14:o=cv2.resize(o,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);r/=2;f*=2
    k=int(math.ceil(r));key=round(r,1)
    if key not in _K:y,x=np.mgrid[-k:k+1,-k:k+1];q=np.clip(r+.5-np.hypot(x,y),0,1).astype(np.float32);_K[key]=q/q.sum()
    o=cv2.filter2D(o,-1,_K[key],borderType=cv2.BORDER_REPLICATE)
    return cv2.resize(o,(W,HH),interpolation=cv2.INTER_LINEAR) if f>1 else o
def table(cam,t,focus,ap):
    front=runner_s(t)+520+760*E(t,5.2,6.5)*(1-E(t,7.2,8.3));K=[(X0,Y0),(X0+MW,Y0),(X0+MW,Y0+MH),(X0,Y0+MH)]
    # crop to what the lens sees, so only that part is computed
    x=camera(t)[0];a=int(np.clip(x-2300-X0,0,MW-10));b=int(np.clip(x+2300-X0,a+10,MW));pp,ink,T,Lt=[m[:,a:b] for m in MAP];m=np.clip((front-T)/70+.5,0,1)[:,:,None];e=np.exp(-((front-T-10)/60)**2)[:,:,None]
    tx=(pp*(1-m)+ink*m)*(1-.45*e)
    # the red line, drawn just ahead of him
    s1=runner_s(t)+150;Pn=(RT[(RS<s1)]-[X0+a,Y0]);v=np.zeros(tx.shape[:2],np.uint8);cv2.polylines(v,[np.int32(Pn*8)],False,255,13,cv2.LINE_AA,3);r=v[:,:,None].astype(np.float32)/255*.90;tx=(tx*(1-r)+np.float32([.012,.012,.42])*r)*Lt
    q,_=proj(cam,[(X0+a,Y0,0),(X0+b,Y0,0),(X0+b,Y0+MH,0),(X0+a,Y0+MH,0)]);o=cv2.warpPerspective(tx,cv2.getPerspectiveTransform(np.float32([[0,0],[b-a,0],[b-a,MH],[0,MH]]),np.float32(q)),(W,HH),flags=cv2.INTER_AREA,borderValue=(.004,.005,.008))
    R,c,d=cam;ys=[0,540,1080];z=[]                      # tilted table: focus falls off towards the top and bottom of frame
    for y in ys:v3=np.array([0,(y-540)/FC,1.])@R;z.append(max(80,d*R[2,2]*1/max(.12,v3[2])))
    cs=[ap*abs(1/focus-1/k)*FC for k in z];mx=max(cs)
    if mx>1.2:B=disc(o,mx);k=np.interp(np.arange(HH),ys,cs)/mx;o=o*(1-k[:,None,None])+B*k[:,None,None]
    return o.astype(np.float32)
def runner_s(t): return 560+1180*E(t,4.0,5.9,.35,.45)+1290*E(t,5.35,7.1,.45,.45)+900*E(t,7.0,8.5,.45,.5)
PACK=[('Sapnap',330,-60,0.),('GeorgeNotFound',520,48,3.),('BadBoyHalo',700,-90,5.),('Antfrost',860,60,1.),('awesamdude',1040,-30,6.)]
def draw(t,sub=0):
    cam=pose(t);d=cam[2];f0=d-30;ap=C.L(16,5,E(t,7.5,8.2));img=table(cam,t,f0,ap);P=lambda *a,**k:put(img,cam,*a,**k)
    img=P(C1,(180,330),700,-.07,14,f0,ap,shadow=16);img=P(L1,(20,118),470,.03,24,f0,ap,shadow=10)
    g=np.clip((E(t,5.7,6.9)*1.35-N2)/.10,0,1)[:,:,None];c2=C2g*(1-g)+C2*g;c2[:,:,3]=1
    img=P(c2,(1640,-262),660,.055,16,f0,ap,shadow=18)
    img=P(C3,P3,1280*SC3*1.0+68,0,10,f0,ap,shadow=22,light=C.L(1,.0,0) if 0 else 1.0,mul=1)
    k=int(t*12)                                          # cut-outs move on twos, the camera does not
    out=1-E(t,7.55,7.95);tt=k/12
    for i,(n,b,o,ph) in enumerate(reversed(PACK)):
        if n not in SPR:continue
        s=runner_s(tt)-b*(1-.16*E(t,5.5,7.4));q=at(s);img=P(SPR[n][(k+int(ph))%8],(q[0],q[1]+o-150),370,.05*math.sin(k*.9+i),34+5*i,f0,ap,shadow=16)
    q=at(runner_s(tt));img=P(SPR['Dream'][k%8],(q[0],q[1]-150),400,.04*math.sin(k*1.1),60,f0,ap,shadow=20)
    # close to the lens: things the camera slides past
    img=P(C1,(1010,560),900,.5,d*.52 if d>900 else 470,f0,ap*2.6,light=.3);img=P(SPR['BadBoyHalo'][3],(2450,330),900,.25,560,f0,ap*2.6,light=.22)
    return img
def frame(f,n=8):
    """real shutter: sub-frames, each smeared along the camera's own path so no doubled edges are left"""
    t=f/C.FPS;c0,c1=pose(t),pose(t+.5/C.FPS);R,c,d=c0;ctr=[(c[0],c[1],0)];p0=proj(c0,ctr)[0][0];p1=proj(c1,ctr)[0][0];v=p1-p0;L=float(np.hypot(*v));zoom=abs(c1[2]-c0[2])/d*700
    k=int(np.clip((L+zoom)/14,1,n));o=0
    for i in range(k):o=o+draw(t+(i+.5)/k*.5/C.FPS)
    o=o/k;l=L/k
    if l>1.5:
        m=int(math.ceil(l/2))+1;K=np.zeros((2*m+1,2*m+1),np.float32)
        for u in np.linspace(-.5,.5,int(l*4)+2):
            x,y=m+v[0]/L*l*u,m+v[1]/L*l*u;a,b=int(x),int(y);fx,fy=x-a,y-b
            for ii,jj,w in((a,b,(1-fx)*(1-fy)),(a+1,b,fx*(1-fy)),(a,b+1,(1-fx)*fy),(a+1,b+1,fx*fy)):K[min(jj,2*m),min(ii,2*m)]+=w
        o=cv2.filter2D(o,-1,K/K.sum(),borderType=cv2.BORDER_REPLICATE)
    return o
if __name__=='__main__':
    import sys,time;srgb=lambda a:np.where(np.clip(a,0,1)<=.0031308,a*12.92,1.055*np.clip(a,1e-9,1)**(1/2.4)-.055)
    for f in map(int,sys.argv[1:]):t=time.time();i=draw(f/C.FPS);cv2.imwrite(str(H/'out/c'/f'flat{f:04d}.jpg'),np.clip(srgb(i)*255,0,255).astype(np.uint8));print(f,round(time.time()-t,1),flush=True)
