"""bloom, the light around the outline, the hand-written word"""
import sys,numpy as np,cv2;from PIL import Image,ImageDraw,ImageFont;from pathlib import Path
F=Path(__file__).resolve().parent.parent/'intro/assets/fonts/permanent-marker-400.ttf';W,H=1280,720
rd=lambda p:np.asarray(Image.open(p).convert('RGBA').resize((W,H),Image.LANCZOS)).astype(np.float32)/255
a=rd(sys.argv[1])[...,:3];m=rd(sys.argv[1][:-4]+'_m.png')[...,3:];bl=lambda i,s:cv2.GaussianBlur(i,(0,0),s) if i.ndim==3 and i.shape[2]>1 else cv2.GaussianBlur(i[...,0],(0,0),s)[...,None]
x=np.linspace(0,1,W,dtype=np.float32)[None,:,None];q=np.clip((x-.36)/.22,0,1);col=(1-q)*np.array([.05,.42,1.],np.float32)+q*np.array([1.,.07,.04],np.float32)
back=a*(1-m);halo=np.clip(bl(m,46)*1.0+bl(m,14)*.55,0,1.3)*(1-m)*col*.62;f=np.clip(back*(1-.35*bl(m,60)),0,1)+halo
def title(f,s,x0,x1,y0,y1):
    """light, not paint: bright letters that take the two colours of the room, split a little at the edges, glow, and fade where they go behind the player"""
    k=2;ft=ImageFont.truetype(str(F.parent/'archivo-black-400.ttf'),400);b=ft.getbbox(s);g=Image.new('L',(b[2]-b[0],b[3]-b[1]),0);ImageDraw.Draw(g).text((-b[0],-b[1]),s,font=ft,fill=255)
    L=Image.new('L',(W*k,H*k),0);L.paste(g.resize(((x1-x0)*k,(y1-y0)*k),Image.LANCZOS),(x0*k,y0*k));L=L.resize((W,H),Image.LANCZOS)
    M=cv2.getPerspectiveTransform(np.float32([[x0,y0],[x1,y0],[x1,y1],[x0,y1]]),np.float32([[x0,y0-4],[x1,y0+6],[x1-10,y1-2],[x0+10,y1+10]]));l=cv2.warpPerspective(np.asarray(L).astype(np.float32)/255,M,(W,H));sh=lambda d:np.roll(l,d,1)
    yy=np.clip((np.mgrid[0:H,0:W][0]-y0)/(y1-y0),0,1)[...,None].astype(np.float32);tint=np.array([1,1,1],np.float32)*(1-.50*yy)+col*(.50*yy)*1.5
    e=l-cv2.erode(l,np.ones((5,5)));al=l[...,None]*(1-.22*yy**2);o=f*(1-al)+np.minimum(tint*(1.0-.10*yy),1.)*al
    ca=np.stack([np.clip(sh(5)-l,0,1),np.zeros_like(l),np.clip(sh(-5)-l,0,1)],2);o+=ca*np.array([1.,0,1.],np.float32)*.85+ca[...,2:]*np.array([0,.45,0],np.float32)
    o+=e[...,None]*(1-yy)*.35;g1=bl(l[...,None],9);g2=bl(l[...,None],34);g3=cv2.GaussianBlur(l,(0,0),sigmaX=120,sigmaY=5)[...,None];return o+(1-l[...,None])*(g1*.55+g2*.80+g3*.35)*(col*.85+.12)
v=1-.42*np.clip(((np.mgrid[0:H,0:W][1]/W-.5)**2*3.2+(np.mgrid[0:H,0:W][0]/H-.5)**2*2.2),0,1)[...,None];
f=f*v;f=title(f,'THE SPARK',52,1228,34,232);f=f*(1-bl(m,10)*.55*(1-m));f=f*(1-m)+a*m*v;f+=halo*.35
hi=np.clip(a-.78,0,1)*1.6;f=f+bl(hi,7)*.5+bl(hi,26)*.75
f=np.clip(f,0,1);g=f.mean(2,keepdims=True);f=np.clip(g+(f-g)*1.15,0,1);Image.fromarray((f*255).astype(np.uint8)).save(sys.argv[2],quality=95)
