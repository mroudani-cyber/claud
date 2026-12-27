"""the map of the world with its squares, the trail; signs in the game's letters"""
import numpy as np;from PIL import Image,ImageDraw,ImageFilter;from pathlib import Path
MC=Path(__file__).resolve().parent.parent/'dream/assets/mc'
def noise(n,o,r,cut=0):
    a=np.zeros((n,n));k=1.
    for i in range(cut,o): g=r.random((2**i+3,)*2);a+=k*np.asarray(Image.fromarray(g.astype('f4')).resize((n,n),Image.BICUBIC));k*=.5
    a-=a.min();return a/a.max()
def land(n=192,seed=4):
    r=np.random.default_rng(seed);h=noise(n,7,r,2);return h,noise(n,6,r,2),r
TRAIL=[(1,10),(2,9),(3,9),(4,8),(5,8),(6,7),(6,6),(7,5),(8,5),(9,4),(10,3)]
def chart(n=192,S=8,seed=4,trail=True,lum=1.):
    h,w,r=land(n,seed);c=np.zeros((n,n,3));L=[(.0,(18,34,62)),(.36,(30,56,92)),(.42,(150,138,98)),(.45,(62,96,46)),(.66,(44,76,40)),(.8,(88,90,88)),(.92,(196,200,204))]
    for t,k in L: c[h>=t]=k
    c[(h>.45)&(h<.8)&(w>.56)]=(28,58,34);sh=np.clip((h-np.roll(h,1,0))*22+(h-np.roll(h,1,1))*10,-.3,.3);c*=(1+sh)[...,None]*r.normal(1,.05,(n,n,1));i=Image.fromarray(np.clip(c,0,255).astype('u1')).resize((n*S,)*2,Image.NEAREST);d=ImageDraw.Draw(i,'RGBA')
    for k in range(0,n+1,16): d.line([(k*S,0),(k*S,n*S)],fill=(210,225,240,46),width=2);d.line([(0,k*S),(n*S,k*S)],fill=(210,225,240,46),width=2)
    if trail:
        p=TRAIL
        for q,(a,b) in enumerate(p): d.rectangle([a*16*S,b*16*S,(a+1)*16*S,(b+1)*16*S],fill=(255,52,36,60+14*q),outline=(255,96,70,255),width=5)
    a=np.asarray(i.convert('RGBA')).copy();a[...,:3]=np.clip(a[...,:3]*lum,0,255);return a
_F=None
def sign(t,z=8):
    """white letters of the game on nothing"""
    global _F
    if _F is None: _F=np.asarray(Image.open(MC/'font/ascii.png').convert('RGBA'))[...,3]>0
    o=[]
    for ch in t:
        k=ord(ch);g=_F[(k//16)*8:(k//16)*8+8,(k%16)*8:(k%16)*8+8];x=np.where(g.any(0))[0];o.append(np.zeros((8,4),bool) if not len(x) else np.pad(g[:,:x[-1]+1],((0,0),(0,1))))
    a=np.concatenate(o,1);a=np.repeat(np.repeat(a,z,0),z,1);r=np.full((*a.shape,4),255,'u1');r[...,3]=a*255;return r
FT=Path(__file__).resolve().parent.parent/'intro/assets/fonts'
def words(W,size=200,w=4096):
    """a sheet with the big words: → picture, {word: [(u0,v0,u1,v1,middle,width) of every letter, in heights of a capital]}"""
    from PIL import ImageFont
    f=ImageFont.truetype(str(FT/'anton-400.ttf'),size);cap=f.getbbox('H');ch=cap[3]-cap[1];row=int(ch*1.6);n=[];rows=[];x=y=0;pos={}
    for t in W:
        l=int(f.getlength(t)*1.02)+ch
        if x+l>w: x=0;y+=row
        pos[t]=(x,y);x+=l
    H=y+row;i=Image.new('L',(w,H));d=ImageDraw.Draw(i);G={}
    for t,(x,y) in pos.items():
        tot=f.getlength(t)+(len(t)-1)*size*.02;g=[];q=0.
        for c in t:
            a=f.getlength(c)
            if c!=' ':
                b=f.getbbox(c);X=x+8+q;d.text((X,y+row*.1-cap[1]),c,font=f,fill=255);p=5;g.append(((X+b[0]-p)/w,y/H,(X+b[2]+p)/w,(y+row)/H,(q+(b[0]+b[2])/2-tot/2)/ch,(b[2]-b[0]+2*p)/ch))
            q+=a+size*.02
        G[t]=(g,row/ch,tot/ch)
    r=np.full((H,w,4),255,'u1');r[...,3]=np.asarray(i);return r,G
