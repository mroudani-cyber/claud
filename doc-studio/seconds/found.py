"""2b2t thumbnail: sky, red beam, the word behind the house, mist and grade over the scene of found3d.py
run: gl/bin/python found.py SCENE  → out/thumbnail_2b2t.jpg"""
import sys,math,numpy as np,cv2;from pathlib import Path;from io import BytesIO;from PIL import Image,ImageDraw,ImageFont;from fontTools.ttLib import TTFont
H=Path(__file__).resolve().parent;P=sys.argv[1];rd=lambda f:cv2.imread(P+f,-1).astype(np.float32)/65535;C3=lambda *c:np.array(c,np.float32)
s=rd('_scene.png');far=rd('_far.png');h,w=s.shape[:2];A=s[...,3:];S=s[...,2::-1]**2.2;Z=np.where(far[...,3:]>.05,far[...,2:3]/np.maximum(far[...,3:],1e-3),1);who=rd('_who.png')[...,3:];front=np.maximum(rd('_front.png')[...,3:],who)
bx,by,_=map(float,open(P+'_clock.txt').read().split());bx*=w;by*=h;Y,X=np.mgrid[0:h,0:w].astype(np.float32);u=w/1280;bl=lambda a,q:cv2.GaussianBlur(a,(0,0),q*u).reshape(h,w,-1);sh=lambda a,x,y:cv2.warpAffine(a,np.float32([[1,0,x*u],[0,1,y*u]]),(w,h)).reshape(h,w,-1);yy=(Y/h)[...,None];r=np.random.default_rng(4);RED=C3(1,.035,.02);sm=lambda q:q*q*(3-2*q)
# sky
dx=((X-bx)/u)[...,None];near=np.exp(-np.abs(dx)/210);sky=C3(.008,.030,.060)*(1.5-1.1*np.clip(yy/.4,0,1))+C3(.02,.07,.12)*np.exp(-((yy-.38)/.10)**2);st=np.zeros((h,w),np.float32);n=230;st[r.integers(0,int(h*.42),n),r.integers(0,w,n)]=r.random(n)**3*7;sky=sky+bl(st,.75)*C3(.7,.85,1)
cl=sum(cv2.resize(r.random((3*2**j,5*2**j)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)/2**j for j in range(6))/1.97;cl=np.clip((cl-.46)*3.2,0,1)[...,None];sky=sky*(1-cl*.5)+cl*(C3(.012,.034,.058)+RED*near*.34)
im=sky*(1-A)
mist=1-np.exp(-np.maximum(Z-.52,0)*2.2);S=S*1.5*(1-mist)+(C3(.016,.052,.085)+RED*near*.09)*mist;im=im+S*A;keep=im.copy()
# beam: soft on both sides, brightest in the middle, ending on the roof
wd=62+22*yy;end=1-sm(np.clip((Y/h*720-(by/h*720-150))/90,0,1))[...,None];core=np.exp(-(dx/(wd*.42))**2);wide=np.exp(-(np.abs(dx)/wd)**1.7);halo=np.exp(-np.abs(dx)/150);beam=(core*C3(1.5,.30,.22)+wide*RED*.95+halo*RED*.16)*(.72+.28*cl)*end
im=im+beam
# the word
b=BytesIO();t=TTFont(H.parent/'intro/assets/fonts/montserrat-900.woff2');t.flavor=None;t.save(b);b.seek(0);k=3;px=u*k;ft=ImageFont.truetype(b,int(302*px));m=Image.new('L',(w*k,h*k),0);d=ImageDraw.Draw(m);q='FOUND';B=[d.textbbox((0,0),c,font=ft) for c in q];gap=9*px;tw=sum(e[2]-e[0] for e in B)+gap*4;x=bx*k-(sum(e[2]-e[0] for e in B[:2])+gap*2+(B[2][2]-B[2][0])/2);x=min(max(x,34*px),w*k-tw-34*px);BASE=float(sys.argv[2]) if len(sys.argv)>2 else 346
for c,e in zip(q,B): d.text((x-e[0],BASE*px),c,font=ft,fill=255,anchor='ls');x+=e[2]-e[0]+gap
T=np.asarray(m.resize((w,h),Image.LANCZOS),np.float32)[...,None]/255;top=BASE-212
im*=1-.62*np.clip(bl(sh(T,0,6),20)*1.2,0,1)*(1-.55*wide)
v=np.clip((Y/h*720-top)/212,0,1)[...,None];col=C3(.98,.96,.93)*(1-v)+C3(.70,.66,.66)*v;red=np.exp(-np.abs(dx)/150);col=col*(1-red*.42)+RED*red*.42+C3(1.,.42,.12)*np.exp(-(((Y/h*720-BASE)/70)**2))[...,None]*np.exp(-(dx/230)**2)*.35
# light from the beam catches the edges that face it
L=np.clip(T-sh(T,3.4,0),0,1);Rr=np.clip(T-sh(T,-3.4,0),0,1);col+=(L*(dx>0)+Rr*(dx<0))*C3(1,.12,.08)*np.exp(-np.abs(dx)/330)*1.1+np.clip(T-sh(T,0,2.6),0,1)*C3(.25,.28,.32)
gn=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),u*.9)[...,None];col*=1+gn*.035
im+=bl(T,24)*C3(.30,.10,.09)*.22;im=im*(1-T)+col*T
low=np.exp(-((Y/h*720-BASE-4)/30)**2)[...,None];nz=cv2.resize(r.random((6,18)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)[...,None];im=im*(1-low*nz*.40)+(C3(.05,.09,.13)+RED*near*.16)*low*nz*.40
# ground and trees nearer than the word come back in front of it
nearer=np.clip((.60-Z)/.02,0,1)*A;nearer=np.maximum(nearer,front);im=im*(1-nearer)+keep*nearer
edge=np.clip(who-sh(who,-2,2.4),0,1);im+=bl(edge,.8)*C3(1,.55,.24)*.7+who*C3(.012,.016,.02)
hit=np.exp(-(dx/150)**2)*np.exp(-(((Y/h*720)-(by/h*720-95))/70)**2)[...,None];roof=np.exp(-(dx/135)**2)*np.clip(1-np.abs((Y/h*720-(by/h*720-205))/75),0,1)[...,None]*front*(1-who);im+=hit*RED*.24+im*roof*C3(9,1.6,1.2)+roof*C3(.16,.010,.006)
for q in open(P+'_lamps.txt').read().split('\n'): lx,ly,lz=map(float,q.split());dd=(np.hypot(X-lx*w,Y-ly*h)/u)[...,None];im+=(np.exp(-dd/(260*lz*3))*.16+np.exp(-(dd/(70*lz*3+3))**2)*.14)*C3(1,.46,.13)
# corners of a frame around the base
fx,fy=(230,by/h*720-190),0;m=Image.new('L',(w*2,h*2),0);d=ImageDraw.Draw(m);z=u*2;cx=bx*2;hw,t0,t1,l=205,by/h*720-172,by/h*720+30,34
for sx in(-1,1):
    for ty,sy in((t0,1),(t1,-1)): d.line([(cx+sx*(hw-l)*z,ty*z),(cx+sx*hw*z,ty*z),(cx+sx*hw*z,(ty+sy*l)*z)],fill=255,width=int(5*z),joint='curve')
m=np.asarray(m.resize((w,h),Image.LANCZOS),np.float32)[...,None]/255*(1-who);im=im*(1-m)+C3(1,.09,.06)*m;im+=bl(m,7)*RED*.7
for _ in range(80):
    x0=bx+r.normal(0,170)*u if r.random()<.7 else r.random()*w;y0=h*r.uniform(.05,.98);q=r.uniform(.6,1.8)*u;c=C3(1.3,.25,.14) if abs(x0-bx)<200*u else C3(1.1,.6,.25);a,e,f,g=[int(max(0,j)) for j in(x0-9*u,x0+9*u,y0-9*u,y0+9*u)];gg=np.hypot(X[f:g,a:e]-x0,Y[f:g,a:e]-y0);im[f:g,a:e]+=(np.clip(q-gg+.5,0,1)+.3*np.exp(-(gg/(q*2.4))**2))[...,None]*c*r.uniform(.25,.9)
for q,g in((6,.10),(26,.09),(80,.09)): im+=bl(np.maximum(im-.3,0),q)*g
im*=1-.6*np.clip(np.hypot((X/w-.5)*1.1,(Y/h-.5)*1.05)-.36,0,1)[...,None]*1.7
im=im*1.2;im=np.where(im<.7,im,.7+.3*(1-np.exp(-(im-.7)/.3)));g=np.clip(im,0,1)**(1/2.2);g=g+(sm(g)-g)*.4;l=(g@C3(.3,.59,.11))[...,None];g=l+(g-l)*1.12+r.normal(0,.006,(h,w,1))
o=H/'out/thumbnail_2b2t.jpg';Image.fromarray((np.clip(g,0,1)*255).astype(np.uint8)).resize((1280,720),Image.LANCZOS).save(o,quality=95,subsampling=0);print(o.stat().st_size,bx/u,by/u,tw/px)
