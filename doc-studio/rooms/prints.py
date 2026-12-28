"""the pictures and papers for the board; the game is shown only as it really looks"""
import numpy as np,cv2,math;from pathlib import Path;from PIL import Image,ImageDraw,ImageFont
import film as M,old;H=Path(__file__).resolve().parent;O=H/'out/art';r=np.random.default_rng(6);c=M.c;g=M.G()
def up(a,w=1600): return cv2.resize((M.video(a)*255).astype('u1'),(w,w*9//16),interpolation=cv2.INTER_CUBIC)
def paper(h,w,col=(238,234,224),n=5): return (np.full((h,w,3),col,'f4')+cv2.GaussianBlur(r.normal(0,1,(h,w)).astype('f4'),(0,0),1.1)[...,None]*n+cv2.resize(r.normal(0,1,(7,11)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)[...,None]*3)
def save(n,rgb,al=None,pad=60):
    h,w=rgb.shape[:2];a=np.zeros((h+2*pad,w+2*pad,4),'f4');a[...,:3]=cv2.copyMakeBorder(np.float32(rgb),pad,pad,pad,pad,cv2.BORDER_REPLICATE);a[pad:-pad,pad:-pad,3]=255 if al is None else al;Image.fromarray(a.clip(0,255).astype('u1')).save(O/f'{n}.png');print(n,w,h)
def photo(n,a,b=54):
    h,w=a.shape[:2];p=paper(h+2*b,w+2*b);p[b:b+h,b:b+w]=a;save(n,p)
Vw=lambda e,y,p,**k:M.hud(g.shot(e,y,p,t=1.,**k))
photo('ph_rooms',up(Vw((32.45,34.6,13.62),180,-7)));photo('ph_chest',up(Vw((33.2,24.9,13.62),-74,-20)));photo('ph_torch',up(Vw((31.7,27.4,13.62),-46,0)))
photo('ph_door',up(Vw((26.,41.3,13.62),141,-3)));photo('ph_out',up(Vw((14,41.5,13.62),80,-3)));photo('ph_bridge',up(Vw((39,52.5,13.62),1.5,-15)));photo('ph_house',up(Vw((39,58.4,13.62),0,-3)))
photo('ph_a',up(Vw((32.45,22.4,13.62),-6,-8)));photo('ph_b',up(Vw((32.45,22.4,13.62),-6,-8)))
# the map: the same world from straight above, printed and folded
old_w=g.w,g.h;import moderngl
G2=old.Game(1600,2000);a=np.float32(G2.shot((39,63,39),0,-90,ortho=31))/255;a=a[...,:]**1.05;gr=a.mean(2,keepdims=True);a=(gr+(a-gr)*.62)*.95;h,w=a.shape[:2];p=paper(h+140,w+140,(232,226,210),7);b=p[70:-70,70:-70];b[:]=b/255*a*255*1.02+6
f=np.ones(p.shape[:2],'f4');yy,xx=np.mgrid[:p.shape[0],:p.shape[1]]
for v,d in((p.shape[1]/3,xx),(p.shape[1]*2/3,xx),(p.shape[0]/2,yy)): q=(d-v)/9.;f*=1-.20*np.exp(-q**2)+.12*np.exp(-((d-v-14)/11.)**2);f*=1+.035*np.tanh((d-v)/160.)*np.exp(-abs(d-v)/300.)
save('map',p*f[...,None])
# strips of tape, a pin, scraps for the foreground
t=paper(90,330,(214,200,150),5);al=np.full((90,330),190.);z=r.integers(0,9,45);[al.__setitem__((slice(i*2,i*2+2),slice(0,int(z[i]))),0) for i in range(45)];z=r.integers(0,9,45);[al.__setitem__((slice(i*2,i*2+2),slice(330-int(z[i]) or 330,330)),0) for i in range(45)];save('tape',t,al,20)
y,x=np.mgrid[-60:60,-60:60]/50.;d=np.hypot(x,y);l=np.clip(.55+.5*(-x-y)*.6,0,1.4);q=np.stack([190*l,22*l,18*l],2)+(np.exp(-((x+.32)**2+(y+.36)**2)/.03)*150)[...,None];save('pin',q,np.clip((1-d)*50,0,1)*255,10)
save('black',np.full((400,700,3),20,'f4'))
for a,b in(('ph_house','d_house'),('ph_torch','d_torch'),('ph_chest','d_chest'),('map','mapd')):
    q=np.array(Image.open(O/f'{a}.png').convert('RGB'))[60:-60,60:-60];im=Image.fromarray(q);im.thumbnail((1000,1000));im.save(O/f'{b}.jpg',quality=93)
