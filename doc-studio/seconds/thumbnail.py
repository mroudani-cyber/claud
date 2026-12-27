"""the picture on YouTube: lays clock, mist, light rays and grade over the scene of thumb3d.py
run: gl/bin/python thumbnail.py SCENE  → out/thumbnail.jpg"""
import sys,math,numpy as np,cv2;from pathlib import Path;from PIL import Image,ImageDraw,ImageFont
H=Path(__file__).resolve().parent;P=sys.argv[1];rd=lambda f:cv2.imread(P+f,-1).astype(np.float32)/65535
s=rd('_scene.png');far=rd('_far.png');who=rd('_who.png')[...,3:];front=rd('_front.png')[...,3:];front=np.maximum(front,who);h,w=s.shape[:2];A=s[...,3:];Lin=lambda c:c**2.2;S=Lin(s[...,2::-1]);Z=far[...,2:3]/np.maximum(far[...,3:],1e-3) if far.shape[2]>3 else far[...,2:3]
if far.shape[2]>3: Z=np.where(far[...,3:]>.05,Z,1)
x,y,r=map(float,open(P+'_clock.txt').read().split());cx,cy,cr=x*w,y*h,r*w
def heavy():
    from io import BytesIO;from fontTools.ttLib import TTFont;t=TTFont(H.parent/'intro/assets/fonts/montserrat-900.woff2');t.flavor=None;b=BytesIO();t.save(b);b.seek(0);return b
# one Wifies film per ten seconds of the face: id, the point of the picture that matters, zoom
FILMS=(('mmL4kosieGs',.50,.70,1.10,1.25,.35),('izNezNuv9sU',.50,.50,1.05,1.0,.30),('YhFHoat4PCY',.55,.42,1.45,.74,.45),('NnTycJg1MIo',.50,.55,1.0,.95,.62),('II5h5V1Cov0',.50,.55,.92,.92,.45),('3V7Rvo4Gvic',.45,.45,1.0,1.0,.35))
def pictures(i,c,R):
    z=i.width
    acc=np.zeros((z,z,3),np.float32);V,U=np.mgrid[0:z,0:z].astype(np.float32);U-=c;V-=c;rr=np.hypot(U,V)/R;an=np.degrees(np.arctan2(U,-V))%360;tot=np.zeros((z,z,1),np.float32)
    for k,(n,fx,fy,q,ex,mix) in enumerate(FILMS):
        im=Image.open(H/f'assets/yt/{n}.jpg').convert('RGB');hh=R*1.16*q;im=im.resize((int(hh*im.width/im.height),int(hh)),Image.LANCZOS);a=math.radians(k*60+30);X0,Y0=c+math.sin(a)*R*.60,c-math.cos(a)*R*.60
        v=np.asarray(im,np.float32)/255;v=np.clip(v*ex*1.08+.03,0,1)**.92;g=(v@np.array([.32,.56,.12],np.float32))[...,None];v=v*(1-mix)+np.clip(g*np.array([1.22,.95,.62],np.float32),0,1)*mix;im=Image.fromarray((np.clip(v,0,1)*255).astype(np.uint8))
        L=Image.new('RGB',(z,z),tuple(int(p) for p in np.asarray(im)[:8].reshape(-1,3).mean(0)));L.paste(im,(int(X0-fx*im.width),int(Y0-fy*im.height)));e=np.abs((an-(k*60+30)+180)%360-180);m=np.clip((30-e)*np.maximum(rr,.02)*(math.pi/180)/.15+.5,0,1);m=(m*m*(3-2*m))[...,None]   # neighbours melt into each other
        acc+=np.asarray(L,np.float32)*m;tot+=m
    acc/=np.maximum(tot,1e-3);e=np.abs((an+30)%60-30)*rr*(math.pi/180);j=np.exp(-(e/.075)**2)*np.clip(rr/.25,0,1)
    low=cv2.GaussianBlur(cv2.resize(acc,(z//4,z//4),interpolation=cv2.INTER_AREA),(0,0),R*.014);low=cv2.resize(low,(z,z));acc=acc*(1-j[...,None])+low*j[...,None];acc*=(1-.30*np.exp(-(e/.045)**2)*np.clip(rr/.25,0,1))[...,None]      # seams: out of focus and a little darker
    q=np.clip((rr-.54)/.38,0,1);acc*=(1-.60*q*q*(3-2*q))[...,None]                             # the rim falls into shadow, so the numbers stand out
    al=np.clip((.985-rr)*R/2+.5,0,1)*255;i.alpha_composite(Image.fromarray(np.dstack([np.clip(acc,0,255),al]).astype(np.uint8)))
def face():
    q=3;z=int(cr*2.2)*q;i=Image.new('RGBA',(z,z),(0,0,0,0));d=ImageDraw.Draw(i);c=z/2;R=cr*q;K=(255,244,222,255);RD=(188,0,10,255)
    e=lambda k,f:d.ellipse((c-R*k,c-R*k,c+R*k,c+R*k),fill=f);[e(1.075-.075*j/40,tuple(int(v*(.10+.62*max(0,math.sin(j/40*math.pi*2.2+.3))**2)) for v in(150,128,100))+(255,)) for j in range(41)];e(1.0,(6,7,9,255));e(.985,(255,226,176,255));pictures(i,c,R);d=ImageDraw.Draw(i);i=i.resize((z//2,z//2),Image.LANCZOS);a=np.asarray(i,np.float32).copy();n=z//2;V,U=np.mgrid[0:n,0:n].astype(np.float32);U-=n/2;V-=n/2;rr=np.hypot(U,V)/(R/2);an=np.degrees(np.arctan2(U,-V))%360
    t=lambda e,w:np.clip((an-e)/w+.5,0,1);sm=lambda q:q*q*(3-2*q);al=sm(t(318,11))*(1-sm(t(337,7)))*np.clip((1-rr)*n/8,0,1);halo=np.exp(-((an-328)/15)**2)*.38*np.clip((1-rr)*n/8,0,1);al=np.maximum(al,halo)[...,None];a[...,:3]=a[...,:3]*(1-al)+np.array(RD[:3],np.float32)*al;i=Image.fromarray(a.astype(np.uint8)).resize((z,z),Image.BICUBIC);d=ImageDraw.Draw(i)
    def bar(a,r0,r1,w0,w1,f):
        u,v=math.sin(a),-math.cos(a);d.polygon([(c+(u*t-k*v*b)*R,c+(v*t+k*u*b)*R) for t,k,b in((r0,1,w0),(r1,1,w1),(r1,-1,w1),(r0,-1,w0))],fill=f)
    base=i;i=Image.new('RGBA',(z,z),(255,244,222,0));d=ImageDraw.Draw(i)
    for k in range(60): u=k%5==0;bar(k*math.pi/30,.885 if u else .925,.965,.020 if u else .006,.020 if u else .006,K)
    f=ImageFont.truetype(str(H.parent/'intro/assets/fonts/oswald-600.ttf'),int(R*.165))
    for k in (1,2,3,4,5,6,8,9,10,11,12): a=k*math.pi/6;d.text((c+math.sin(a)*R*.755,c-math.cos(a)*R*.755),str(k),font=f,fill=K,anchor='mm')
    m=np.asarray(i.getchannel('A'));m=np.clip(cv2.GaussianBlur(m,(0,0),R*.022).astype(np.float32)*2.1,0,225).astype(np.uint8);q_=Image.new('RGBA',(z,z),(6,8,14,0));q_.putalpha(Image.fromarray(m));base.alpha_composite(q_);base.alpha_composite(i);i=base;d=ImageDraw.Draw(i)
    def hands(f,g):
        bar(math.radians(22),-.13,.50,.036,.026,f);bar(math.radians(22),.10,.44,.007,.005,f if f==g else (92,74,50,255));bar(math.radians(269.4),-.15,.70,.028,.018,f);bar(math.radians(269.4),.10,.62,.006,.004,f if f==g else (92,74,50,255));bar(math.radians(336),-.22,.93,.012,.007,g);u,v=math.sin(math.radians(336)),-math.cos(math.radians(336));q=R*.032;X0,Y0=c-u*R*.20,c-v*R*.20;d.ellipse((X0-q,Y0-q,X0+q,Y0+q),fill=g);e(.06,g)
    base=i;i=Image.new('RGBA',(z,z),(4,5,9,0));d=ImageDraw.Draw(i);hands((4,5,9,255),(4,5,9,255));m=cv2.GaussianBlur(np.asarray(i.getchannel('A')),(0,0),R*.012);m=cv2.warpAffine(m,np.float32([[1,0,R*.018],[0,1,R*.03]]),(z,z));i.putalpha(Image.fromarray(np.clip(m*1.0,0,235).astype(np.uint8)));base.alpha_composite(i);i=base;d=ImageDraw.Draw(i);hands(K,RD);e(.026,(236,206,160,255));e(.012,(60,20,14,255))
    return np.asarray(i.resize((z//q,z//q),Image.LANCZOS),np.float32)/255
Y,X=np.mgrid[0:h,0:w].astype(np.float32);D=np.hypot(X-cx,Y-cy)/cr
glow=np.exp(-np.maximum(D-1,0)*1.5)[...,None];cold=np.array([.010,.050,.085],np.float32);warm=np.array([.60,.30,.10],np.float32)
sky=cold*(1.15-.5*(Y/h)[...,None])+warm*glow**2.6*.75
rs=np.random.default_rng(4);st=np.zeros((h,w),np.float32);ys,xs_=rs.integers(0,int(h*.6),260),rs.integers(0,w,260);st[ys,xs_]=rs.random(260)**3*5;st=cv2.GaussianBlur(st,(0,0),w/1280*.75);sky=sky+st[...,None]*np.array([.7,.85,1],np.float32)*(1-np.clip(glow*2,0,1))
cl=sum(cv2.resize(rs.random((3*2**j,5*2**j)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)/2**j for j in range(5))/1.94;cl=np.clip((cl-.5)*3.2,0,1)[...,None];sky=sky*(1-cl*.25)+cl*(warm*glow*.55+cold*.75)
f=face();n=f.shape[0];a0,b0=int(round(cx-n/2)),int(round(cy-n/2));L=np.zeros((h,w,4),np.float32);y0,y1,x0,x1=max(b0,0),min(b0+n,h),max(a0,0),min(a0+n,w);L[y0:y1,x0:x1]=f[y0-b0:y1-b0,x0-a0:x1-a0]
k=L[...,3:];C=Lin(L[...,:3]/np.maximum(k,1e-3));C*=1.02-.22*(np.clip(D,0,1)**2.4)[...,None];bg=sky*(1-k)+C*k
mist=1-np.exp(-np.maximum(Z-.25,0)*2.5);fog=cold*1.05+warm*np.exp(-np.maximum(D-.6,0)*1.7)[...,None]*.42;S=S*.95;S=S*(1-mist)+fog*mist*.8
im=bg*(1-A)+S*A
keep=im.copy()
for q in open(P+'_lamps.txt').read().split('\n'): lx,ly,lz=map(float,q.split());dd=np.hypot(X-lx*w,Y-ly*h)/w*1280;im+=(np.exp(-dd/(230*lz*3))*.26+np.exp(-(dd/(60*lz*3+4))**2)*.12)[...,None]*np.array([1,.46,.13],np.float32)
# rays: the open light smeared away from the clock
o=(bg*(1-A)*np.clip(1.5-D,0,1)[...,None]);small=cv2.resize(o,(w//2,h//2),interpolation=cv2.INTER_AREA);ray=np.zeros_like(small);m=48
for i in range(m):
    z=1+i/m*.75;M=np.float32([[z,0,cx/2*(1-z)],[0,z,cy/2*(1-z)]]);ray+=cv2.warpAffine(small,M,(w//2,h//2))*(1-i/m)
ray=cv2.resize(ray/(m*.5),(w,h));im+=ray*.15*(1-k*(1-A)*.85)*(1-A*.8*(Z<.3))
for sg,g in((w*.006,.07),(w*.03,.06),(w*.09,.05)): im+=cv2.GaussianBlur(np.maximum(im-.25,0),(0,0),sg)*g
ww,hh=w*3,h*3;t=Image.new('L',(ww,hh),0);d=ImageDraw.Draw(t);px=w*3/1280;ft=ImageFont.truetype(heavy(),int(163*px));base=int(640*px);xs=np.where(who.max(0)[:,0]>.5)[0];mid=(xs.min()+xs.max())/2/w*ww
def run(q,x,sg):                                                                               # letters set outwards from the player, who stands between E and C
    for k in (q if sg>0 else q[::-1]):
        b=d.textbbox((0,0),k,font=ft);l=(b[2]-b[0]) if k!=' ' else 30*px;x0=x if sg>0 else x-l
        if k!=' ': d.text((x0-b[0],base),k,font=ft,fill=255,anchor='ls')
        x+=sg*(l+7*px)
run('3 SE',mid-29*px,-1);run('CONDS',mid+27*px,1)
T=np.asarray(t.resize((w,h),Image.LANCZOS),np.float32)[...,None]/255;bl=lambda a,s:cv2.GaussianBlur(a,(0,0),s*w/1280).reshape(h,w,-1);sh=lambda a,x,y:cv2.warpAffine(a,np.float32([[1,0,x*w/1280],[0,1,y*w/1280]]),(w,h)).reshape(h,w,-1)
im*=1-.72*np.clip(bl(sh(T,0,8),20)*1.25,0,1)                                                  # the words darken what is behind them
yy=np.clip((Y/h*720-515)/130,0,1)[...,None];near=np.exp(-np.maximum(D-.75,0)*1.1)[...,None]
col=(np.array([1.0,.97,.90],np.float32)*(1-yy)+np.array([.74,.60,.46],np.float32)*yy)*(.95+.25*near)
top=np.clip(T-sh(T,0,3.2),0,1);side=np.clip(T-bl(T,5),0,1);col=col+top*np.array([.9,.55,.2],np.float32)*(.35+near)+side*np.array([.5,.26,.08],np.float32)*near*.9     # clock light on the upper edges
con=np.clip(bl(sh(who,5,9),7)*1.0,0,1)*.72;col=col*(1-con)                                    # the hands throw a shadow on the letters
im+=bl(T,26)*np.array([.55,.26,.09],np.float32)*.20;im=im*(1-T)+col*T;keep0=keep.copy();edge=np.clip(who-sh(who,-2.6,3.2),0,1);keep=keep*1.55+who*np.array([.012,.016,.022],np.float32);keep+=bl(edge,.8)*np.array([1.0,.58,.22],np.float32)*.75+bl(edge,5)*who*np.array([.5,.25,.08],np.float32)*.5
keep=np.where(who>.02,keep,keep0);im=im*(1-front)+keep*front
low=np.exp(-((Y/h*720-612)/34)**2)[...,None]*(1-front);nz=cv2.resize(np.random.default_rng(5).random((5,16)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)[...,None];im+=low*np.clip(nz,0,1)*np.array([.16,.13,.11],np.float32)*.8                      # mist on the ground
R_=np.random.default_rng(8)
def spot(x,y,q,c,b):
    n=int(q*4+b*4+3);x0,y0=int(x),int(y);a,b0,c0,d0=max(x0-n,0),min(x0+n,w),max(y0-n,0),min(y0+n,h)
    if b0<=a or d0<=c0: return
    g=np.hypot(X[c0:d0,a:b0]-x,Y[c0:d0,a:b0]-y);im[c0:d0,a:b0]+=(np.clip((q-g)/max(b,.7)+.5,0,1)+.35*np.exp(-(g/(q*2.4))**2))[...,None]*np.array(c,np.float32)
for _ in range(70): spot(R_.random()*w,h*(.25+.75*R_.random()**.7),w/1280*R_.uniform(.7,1.9),np.array([1.3,.72,.22])*R_.uniform(.35,1),.8)                 # fireflies
for _ in range(0): spot(R_.random()*w,h*R_.uniform(.45,1),w/1280*R_.uniform(9,20),np.array([.30,.15,.05])*R_.uniform(.25,.6),3)                            # the same, out of focus
for _ in range(34):                                                                                                                                          # leaves in the wind
    lx,ly,q,an=R_.random()*w,h*R_.uniform(.02,.8),w/1280*R_.uniform(2.5,7),R_.random()*3;dd=np.hypot(lx-cx,ly-cy)/cr
    if dd<1.12: continue
    p=np.array([[-1,-.5],[1,-.5],[1,.5],[-1,.5]])*q@np.array([[math.cos(an),math.sin(an)],[-math.sin(an),math.cos(an)]])+[lx,ly];mk=np.zeros((h,w),np.float32);cv2.fillPoly(mk,[(p*16).astype(np.int32)],1.0,cv2.LINE_AA,4);mk=cv2.GaussianBlur(mk,(0,0),max(.5,q*.10))[...,None]*(1-front)*(1-T);im=im*(1-mk)+mk*(np.array([.035,.045,.02],np.float32) if dd<1.05 else np.array([.34,.20,.05],np.float32)*math.exp(-dd*.45))
v=1-.55*np.clip(np.hypot((X/w-.5)*1.15,(Y/h-.5)*1.1)-.35,0,1)[...,None]*1.6;im*=v
im=im*1.12;im=np.where(im<.7,im,.7+.3*(1-np.exp(-(im-.7)/.3)))              # soft shoulder
g=np.clip(im,0,1)**(1/2.2);g=g+(g*g*(3-2*g)-g)*.45;l=g@np.array([.3,.59,.11],np.float32);g=l[...,None]+(g-l[...,None])*1.18;g+=np.random.default_rng(3).normal(0,.006,(h,w,1))
o=Image.fromarray((np.clip(g,0,1)*255).astype(np.uint8))
def save(i,q): t=H/f'out/{q}.jpg';i.resize((1280,720),Image.LANCZOS).save(t,quality=95,subsampling=0);print(t,t.stat().st_size)
save(o,'thumbnail')
