"""bloom, the light around the outline, the hand-written word"""
import sys,numpy as np,cv2;from PIL import Image,ImageDraw,ImageFont;from pathlib import Path
F=Path(__file__).resolve().parent.parent/'intro/assets/fonts/permanent-marker-400.ttf';W,H=1280,720
rd=lambda p:np.asarray(Image.open(p).convert('RGBA').resize((W,H),Image.LANCZOS)).astype(np.float32)/255
a=rd(sys.argv[1])[...,:3];m=rd(sys.argv[1][:-4]+'_m.png')[...,3:];bl=lambda i,s:cv2.GaussianBlur(i,(0,0),s) if i.ndim==3 and i.shape[2]>1 else cv2.GaussianBlur(i[...,0],(0,0),s)[...,None]
x=np.linspace(0,1,W,dtype=np.float32)[None,:,None];q=np.clip((x-.36)/.22,0,1);col=(1-q)*np.array([.05,.42,1.],np.float32)+q*np.array([1.,.07,.04],np.float32)
back=a*(1-m);halo=np.clip(bl(m,46)*1.0+bl(m,14)*.55,0,1.3)*(1-m)*col*.62;f=np.clip(back*(1-.35*bl(m,60)),0,1)+halo
def letters(s,x0,x1,y0,tight=.048,tall=1.22):
    """very heavy letters that almost touch. → the face, and the thin edge under it"""
    k=2;ft=ImageFont.truetype(str(F.parent/'montserrat-900.woff2'),400);x=0;P=[]
    for c in s: P.append((x,c));x+=ft.getlength(c)*(1.05 if c==' ' else 1)-400*tight
    g=Image.new('L',(int(x)+200,560),0);d=ImageDraw.Draw(g)
    for q,c in P: d.text((q+60,40),c,font=ft,fill=255)
    g=g.crop(g.getbbox());h=int(g.height/g.width*(x1-x0)*tall);L=Image.new('L',(W*k,H*k),0);L.paste(g.resize(((x1-x0)*k,h*k),Image.LANCZOS),(x0*k,y0*k));l=np.asarray(L).astype(np.float32)/255
    lip=l.copy()
    for q in range(1,17): lip=np.maximum(lip,np.roll(l,q,0))                  # straight down, eight points thick
    dn=lambda z:cv2.resize(z,(W,H),interpolation=cv2.INTER_AREA);return dn(l),dn(lip),h
v=1-.42*np.clip(((np.mgrid[0:H,0:W][1]/W-.5)**2*3.2+(np.mgrid[0:H,0:W][0]/H-.5)**2*2.2),0,1)[...,None];

# four depths: the wall, the white letters on it, the recordings before them a little out of focus, the player in front of everything
pm=np.maximum(rd(sys.argv[1][:-4]+'_p.png')[...,3:],m);B=bl(a*(1-m)*pm,.8)/np.maximum(bl((1-m)*pm,.8),.02);pa=np.clip(bl(np.clip(pm,0,1),1.3),0,1);f=halo*.9
l,lip,h=letters('THE SPARK',40,1240,66);yy=np.clip((np.mgrid[0:H,0:W][0]-66)/h,0,1).astype(np.float32)
X_,Y_=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32));r=(X_-W/2)/(W/2);A=np.sign(r)*np.abs(r)**1.7
def lens(z,d):
    """the colours come apart towards the sides, and the sides are a little soft"""
    p=cv2.remap(z,X_-A*d,Y_,cv2.INTER_LINEAR);s=np.clip((np.abs(r)-.55)/.45,0,1);return p*(1-s*.8)+cv2.GaussianBlur(p,(0,0),2.6)*s*.8
face=1-.045*yy;grey=.60
def layer(d): q,w=lens(l,d),lens(lip,d);return np.maximum(q*face,w*grey*(1-q)+q*face),w
# left side: blue outside, orange inside; right side: orange outside, blue inside, as through a wide lens
cR,cG,cB=(layer(-7),layer(-1),layer(7));o=np.stack([cR[0],cG[0],cB[0]],2);w=np.stack([cR[1],cG[1],cB[1]],2)
f=np.clip(f+bl(l[...,None],34)*.20+bl(l[...,None],10)*.16,0,1);f=f*(1-w)+o
near=np.clip(bl(np.roll(pm,10,0),11)*1.15,0,1);f=f*(1-near*.55*lip[...,None])               # the recordings and the player shade the letters behind them
gl_=np.clip(bl(pm*(1-m),9)-pm,0,1)*np.where(X_[...,None]<W/2,np.array([.05,.40,1.],np.float32),np.array([1.,.06,.04],np.float32))*.55;f=f+gl_*(1-m)
f=f*(1-pa)+np.clip(B,0,1)*v*.95*pa*(1-0);edge=np.clip(m-bl(m,6),0,1)*2.0;c=a*v+edge*bl(l[...,None],22)*.9;f=f+halo*.30*(1-m);f=f*(1-m)+c*m
def sparks(n,s0,s1,soft,seed,keep):
    """square, like everything in the game; they rise from the lower right"""
    r=np.random.default_rng(seed);k=2;L=Image.new('L',(W*k,H*k),0);d=ImageDraw.Draw(L)
    for _ in range(n):
        x=W*(1-r.beta(1.1,1.7)*1.05);y=H*r.uniform(.05,1.02);z=r.uniform(s0,s1)*k;q=r.uniform(-.5,.5);P=[(x*k+z*(np.cos(q)*i-np.sin(q)*j),y*k+z*(np.sin(q)*i+np.cos(q)*j)) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
        if not keep(x,y): continue
        d.polygon(P,fill=int(255*r.uniform(.45,1)))
    l=np.asarray(L.resize((W,H),Image.LANCZOS)).astype(np.float32)[...,None]/255;return bl(l,soft) if soft else l
face_=lambda x,y:not(600<x<905 and 190<y<520) and not(y<250 and x<1240) and not(x<250 and y<560) and not(x>850 and 260<y<480)
for n,s0,s1,soft,sd in((70,1.2,2.6,.5,3),(26,2.6,4.4,.9,5)):
    z=sparks(n,s0,s1,soft,sd,face_);f=f*(1-z*.9)+z*np.array([1.,.62,.26],np.float32)*1.25+(bl(z,7)*1.4+bl(z,20)*1.2)*np.array([1.,.20,.05],np.float32)
hi=np.clip(a-.78,0,1)*1.6;f=f+bl(hi,7)*.5+bl(hi,26)*.75
f=np.clip(f,0,1);g=f.mean(2,keepdims=True);f=np.clip(g+(f-g)*1.15,0,1);Image.fromarray((f*255).astype(np.uint8)).save(sys.argv[2],quality=95)
