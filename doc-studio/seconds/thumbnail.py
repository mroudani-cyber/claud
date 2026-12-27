"""the picture on YouTube, two versions → out/thumb_a.jpg, out/thumb_b.jpg"""
import math,numpy as np,paper as P;from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
W,H=2560,1440
def put(c,i,x,y,w,r=0,sh=.75,b=34,d=26):
    i=i.resize((int(w),int(i.height*w/i.width)),Image.LANCZOS).rotate(r,Image.BICUBIC,expand=True);X,Y=int(x-i.width/2),int(y-i.height/2)
    s=Image.new('RGBA',c.size,(0,0,0,0));k=Image.new('RGBA',i.size,(0,0,0,255));k.putalpha(i.getchannel('A').point(lambda v:int(v*sh)));s.paste(k,(X+d//2,Y+d),k);c.alpha_composite(s.filter(ImageFilter.GaussianBlur(b)));c.alpha_composite(i,(max(X,0),max(Y,0)),(max(-X,0),max(-Y,0)))
def photo(i,box,w,seed,gain=1.,sat=1.15,rough=12):
    a=P.thumb(i).crop(box);a=ImageEnhance.Color(ImageEnhance.Brightness(a).enhance(gain)).enhance(sat);a=a.resize((w,round(a.height*w/a.width)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(3,70,2));return P.tear(a,seed,rough,15)
def face(sec,span=0,h=.76,m=.75):
    """the station clock with its red second hand; span: that many seconds before it, filled in red"""
    c=P.clock(1500).convert('RGBA');z=1500
    if span:
        o=Image.new('RGBA',(z,z),(200,22,18,0));R=.80*z/2;ImageDraw.Draw(o).pieslice((z/2-R,z/2-R,z/2+R,z/2+R),(sec-span)*6-90,sec*6-90,fill=(200,22,18,205));c.alpha_composite(o)
    for a,q in((h*30,P.hand_(.45,.12,.045,(22,21,24),z)),(m,P.hand_(.68,.14,.034,(22,21,24),z)),(sec*6,P.hand_(.72,.2,.018,(200,22,18),z,.62))): c.alpha_composite(q.rotate(-a,Image.BICUBIC))
    return c
def finish(c,n):
    a=np.asarray(c.convert('RGB').resize((1280,720),Image.LANCZOS),np.float32);a+=np.random.default_rng(1).normal(0,2.2,a.shape[:2])[...,None];o=P.H/f'out/thumb_{n}.jpg';Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(o,quality=94,subsampling=0);print(o,o.stat().st_size)
def base(): return Image.new('RGBA',(W,H),(5,5,6,255))
def text(s,z,seed,c=P.INK,tone=(240,234,218)): return P.label(s,'anton-400',z,c,tone,seed,int(z*.34),int(z*.10))
if __name__=='__main__':
    c=base();put(c,photo('Bnj_6LrQy4Y',(395,150,785,512),1300,31,2.1),500,625,1310,2.5);put(c,photo('DozJ3GOqQ7w',(445,170,845,570),1300,37,1.5),2070,640,1290,-2.5)
    put(c,face(56,3,.75,44.9*6),1280,545,960);put(c,text('3 SECONDS',330,41),1280,1190,1440,-1.5);finish(c,'a')
    c=base();put(c,face(56,6,.75,44.9*6),470,720,1500,0)
    for k,(i,b,s,y,r) in enumerate((('sX7-uHzs6UE',(0,60,1280,560),'00:44:50',250,-2),('Bnj_6LrQy4Y',(0,60,1280,560),'00:44:53',715,1.5),('Qof9K0vVOrg',(0,60,1280,560),'00:44:56',1180,-1.2))):
        put(c,photo(i,b,1300,51+k,1.4 if k==1 else 1.05),1680,y,1180,r);put(c,text(s,210,61+k,P.RED if k==2 else P.INK),2110,y+95,760,-r)
    finish(c,'b')
