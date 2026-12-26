"""bloom, the light around the outline, the hand-written word"""
import sys,numpy as np,cv2;from PIL import Image,ImageDraw,ImageFont;from pathlib import Path
F=Path(__file__).resolve().parent.parent/'intro/assets/fonts/permanent-marker-400.ttf';W,H=1280,720
rd=lambda p:np.asarray(Image.open(p).convert('RGBA').resize((W,H),Image.LANCZOS)).astype(np.float32)/255
a=rd(sys.argv[1])[...,:3];m=rd(sys.argv[1][:-4]+'_m.png')[...,3:];bl=lambda i,s:cv2.GaussianBlur(i,(0,0),s) if i.ndim==3 and i.shape[2]>1 else cv2.GaussianBlur(i[...,0],(0,0),s)[...,None]
x=np.linspace(0,1,W,dtype=np.float32)[None,:,None];q=np.clip((x-.36)/.22,0,1);col=(1-q)*np.array([.05,.42,1.],np.float32)+q*np.array([1.,.07,.04],np.float32)
back=a*(1-m);halo=np.clip(bl(m,46)*1.0+bl(m,14)*.55,0,1.3)*(1-m)*col*.62;f=np.clip(back*(1-.35*bl(m,60)),0,1)+halo
def title(s,x0,x1,y0,y1):
    k=2;ft=ImageFont.truetype(str(F.parent/'archivo-black-400.ttf'),400);b=ft.getbbox(s);g=Image.new('L',(b[2]-b[0],b[3]-b[1]),0);ImageDraw.Draw(g).text((-b[0],-b[1]),s,font=ft,fill=255)
    L=Image.new('L',(W*k,H*k),0);L.paste(g.resize(((x1-x0)*k,(y1-y0)*k),Image.LANCZOS),(x0*k,y0*k));L=L.resize((W,H),Image.LANCZOS)
    M=cv2.getPerspectiveTransform(np.float32([[x0,y0],[x1,y0],[x1,y1],[x0,y1]]),np.float32([[x0,y0-4],[x1,y0+6],[x1-10,y1-2],[x0+10,y1+10]]));return cv2.warpPerspective(np.asarray(L).astype(np.float32)/255,M,(W,H))[...,None]
v=1-.42*np.clip(((np.mgrid[0:H,0:W][1]/W-.5)**2*3.2+(np.mgrid[0:H,0:W][0]/H-.5)**2*2.2),0,1)[...,None];

# three depths: the recordings far away and out of focus, the white letters in the middle, the player in front of both
B=bl(a*(1-m),2.6)/np.maximum(bl(1-m,2.6),.02);f=(np.clip(B*.80*(1-.35*bl(m,60)),0,1)+halo*(1-0))*v
l=title('THE SPARK',46,1234,30,292);yy=np.clip((np.mgrid[0:H,0:W][0]-30)/262,0,1)[...,None].astype(np.float32)
f=np.maximum(np.clip(f+(bl(l,5)*1.05+bl(l,18)*.62+bl(l,60)*.30)*np.array([.93,.97,1.],np.float32),0,1),l*(1-.04*yy))
near=np.clip(bl(np.roll(m,14,0),16)*1.25,0,1);f=f*(1-near*.62*l)                       # the player's own shade on the letters behind
w=bl(l,26);edge=np.clip(m-bl(m,7),0,1)*2.6;c=a*v+edge*w*1.5+m*bl(l,60)*.10;f=f*(1-m)+c*m    # their white light wraps around the player
hi=np.clip(a-.78,0,1)*1.6;f=f+bl(hi,7)*.5+bl(hi,26)*.75
f=np.clip(f,0,1);g=f.mean(2,keepdims=True);f=np.clip(g+(f-g)*1.15,0,1);Image.fromarray((f*255).astype(np.uint8)).save(sys.argv[2],quality=95)
