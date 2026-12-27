"""torn photos, strips, labels, a clock.  every function gives a PIL RGBA picture"""
import sys,math,random,numpy as np,cv2;from pathlib import Path;from PIL import Image,ImageDraw,ImageFont,ImageFilter
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'nocom'));import prints as PR
FT=H.parent/'intro/assets/fonts';YT=H/'assets/yt';F=lambda n,s:ImageFont.truetype(str(FT/f'{n}.ttf'),int(s));INK=(24,23,26);RED=(186,30,24)
def noise(n,o,seed):
    r=np.random.default_rng(seed);y=np.zeros(n)
    for k in range(o): m=max(3,int(n/(120/2.1**k)));y+=np.interp(np.linspace(0,m-1,n),np.arange(m),r.normal(0,1,m))*.58**k
    return y
def tear(im,seed=1,rough=7,lip=9,sides='lrtb'):
    """pulled out of a page by hand: an uneven edge, and the white inside of the paper showing along it"""
    a=np.asarray(im.convert('RGB'),np.float32);h,w=a.shape[:2];p=int(rough*3+lip*2);Hh,Ww=h+2*p,w+2*p;x=np.arange(Ww);y=np.arange(Hh);X,Y=np.meshgrid(x,y);d=np.full((Hh,Ww),1e4,np.float32);e=d.copy()
    for i,s in enumerate('lrtb'):
        n=Hh if s in'lr' else Ww;q=noise(n,5,seed*7+i)*rough if s in sides else np.zeros(n);l=np.abs(noise(n,5,seed*7+i+50))*lip*.55+lip*.45 if s in sides else np.zeros(n)
        j=Y if s in'lr' else X;k=X-(p+q[j]) if s=='l' else (p+w-1-q[j])-X if s=='r' else Y-(p+q[j]) if s=='t' else (p+h-1-q[j])-Y;o=l[j];d=np.minimum(d,k);e=np.minimum(e,k-o)
    b=cv2.copyMakeBorder(a,p,p,p,p,cv2.BORDER_REPLICATE);A=np.clip(d+.5,0,1);I=np.clip(e+.5,0,1)[...,None];g=np.asarray(PR.paper(Ww,Hh,(246,243,235),seed,False).convert('RGB'),np.float32);sh=np.clip(1-np.exp(-np.maximum(d,0)/5),.80,1)[...,None]
    return Image.fromarray(np.dstack([np.clip(b*I+g*sh*(1-I),0,255),A*255]).astype(np.uint8))
def printed(im,w,tint=None,dots=0,seed=2):
    """a screenshot printed on paper; dots: size of the raster; tint: one ink colour"""
    im=im.convert('RGB');im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS);a=np.asarray(im,np.float32)/255
    if tint or dots:
        g=np.clip((a@np.array([.3,.59,.11],np.float32)-.02)*1.25,0,1)**.8
        if dots:
            h,wd=g.shape;Y,X=np.mgrid[0:h,0:wd].astype(np.float32);c,s=math.cos(.55),math.sin(.55);u,v=(X*c-Y*s)/dots*math.pi,(X*s+Y*c)/dots*math.pi;t=(np.cos(u)*np.cos(v)+1)/2;g=np.clip((g-(1-t))*dots*.8+.5,0,1)*.8+g*.2
        k=np.array(tint or (235,232,224),np.float32)/255;a=np.array([.055,.052,.06],np.float32)*(1-g[...,None])+k*g[...,None]
    p=np.asarray(PR.paper(im.width,im.height,(255,255,255),seed,False).convert('RGB'),np.float32)/255;return Image.fromarray((np.clip(a*(.55+.45*p),0,1)*255).astype(np.uint8))
def thumb(i): 
    im=Image.open(YT/f'{i}.jpg').convert('RGB')
    if im.height*16>im.width*9+16: q=round(im.width*9/16);im=im.crop((0,(im.height-q)//2,im.width,(im.height+q)//2))      # small pictures come with black bars
    return im
def label(s,f='special-elite-400',z=64,c=INK,tone=(240,234,218),seed=3,px=46,py=26,sub=None,torn=True):
    ft=F(f,z);w=int(ft.getlength(s));L=[(s,ft,c)];
    if sub: L.append((sub[0],F(sub[1],sub[2]),sub[3]));w=max(w,int(L[1][1].getlength(sub[0])))
    b=[q[1].getbbox('HgÅ') for q in L];h=sum(int(q[1].size*1.12) for q in L)+(10 if sub else 0);i=PR.paper(w+2*px,h+2*py,tone,seed,False);d=ImageDraw.Draw(i);y=py
    for t,g,k in L: d.text((px,y+g.size*.56),t,font=g,fill=k,anchor='lm');y+=int(g.size*1.12)+10
    return tear(i,seed,3,4) if torn else i
def words(s,f,z,c,track=0,a='m'):
    ft=F(f,z);w=int(sum(ft.getlength(k)+track for k in s)) if track else int(ft.getlength(s));p=int(z*.3);i=Image.new('RGBA',(w+2*p,int(z*1.25)+2*p),(*c,0));d=ImageDraw.Draw(i);x=p
    if track:
        for k in s: d.text((x,i.height/2),k,font=ft,fill=(*c,255),anchor='lm');x+=ft.getlength(k)+track
    else: d.text((p,i.height/2),s,font=ft,fill=(*c,255),anchor='lm')
    return i
def clock(z=1100):
    """a station clock: a printed face under a steel ring"""
    S=2;n=z*S;i=PR.paper(n,n,(243,239,228),5,False);d=ImageDraw.Draw(i);c=n/2;R=n*.43
    for k in range(60):
        a=k*math.pi/30;l=.13 if k%5==0 else .05;w=n*(.017 if k%5==0 else .0055);u,v=math.sin(a),-math.cos(a);p,q=-v,u;r0,r1=R*.97,R*(.97-l);d.polygon([(c+u*r0+p*w/2,c+v*r0+q*w/2),(c+u*r1+p*w/2,c+v*r1+q*w/2),(c+u*r1-p*w/2,c+v*r1-q*w/2),(c+u*r0-p*w/2,c+v*r0-q*w/2)],fill=INK)
    a=np.asarray(i.resize((z,z),Image.LANCZOS).convert('RGB'),np.float32);Y,X=np.mgrid[0:z,0:z].astype(np.float32);X=(X-z/2)/(z/2);Y=(Y-z/2)/(z/2);r=np.hypot(X,Y);an=np.arctan2(Y,X)
    a*=np.clip(1-.30*np.clip((r-.55)/.33,0,1)**2,0,1)[...,None]*(1-.10*(X*.5+Y*.6))[...,None];sh=np.clip((r-.80)/.075,0,1)*.55*np.clip(.6-(X+Y)*.5,0,1);a*=(1-sh)[...,None]
    k=(r>.875);t=np.clip((r-.875)/.10,0,1);n_=np.sin(t*math.pi);m=(.18+.50*n_*(.5-.5*np.cos(2*(an+2.3)))+.16*n_)*255;st=np.dstack([m*.98,m,m*1.04]);kk=np.clip((r-.875)*z/2+.5,0,1)[...,None];a=a*(1-kk)+st*kk;al=np.clip((.985-r)*z/2+.5,0,1)*255
    return Image.fromarray(np.dstack([np.clip(a,0,255),al]).astype(np.uint8))
def hand_(l,b,w,c,z=1100,disc=0):
    S=3;i=Image.new('RGBA',(z*S,z*S),(*c,0));d=ImageDraw.Draw(i);m=z*S/2;R=m;d.polygon([(m-w*R/2,m+b*R),(m+w*R/2,m+b*R),(m+w*R*.36,m-l*R),(m-w*R*.36,m-l*R)],fill=(*c,255));q=w*R*.9;d.ellipse((m-q,m-q,m+q,m+q),fill=(*c,255))
    if disc: y=m-disc*R;q=.055*R;d.ellipse((m-q,y-q,m+q,y+q),fill=(*c,255))
    return i.resize((z,z),Image.LANCZOS)
ring=lambda w,h,seed=1,t=10:Image.open(PR.ring(w,h,RED,t,seed));line=lambda w,h,p,seed=1,t=9:Image.open(PR.line(w,h,tuple(p),RED,t,seed,2.5))
