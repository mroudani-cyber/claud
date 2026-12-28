"""everything printed that lies in the room: words on the wall, tags, the photograph, the stamp, the footage for the monitor"""
import sys,json,math,numpy as np,cv2;from pathlib import Path;from PIL import Image,ImageDraw,ImageFont,ImageFilter
H=Path(__file__).resolve().parent;O=H/'out/art';FT=H.parent/'intro/assets/fonts';F=lambda n,s:ImageFont.truetype(str(FT/f'{n}.ttf'),s)
def words(n,s,font,size,track=0,col=(255,255,255),pad=40):
    f=F(font,size);w=sum(f.getlength(c)+track for c in s)-track;b=f.getbbox(s);i=Image.new('L',(int(w)+2*pad,b[3]-b[1]+2*pad));d=ImageDraw.Draw(i);x=pad
    for c in s: d.text((x,pad-b[1]),c,font=f,fill=255);x+=f.getlength(c)+track
    o=Image.new('RGBA',i.size,(*col,0));o.putalpha(i);o.save(O/f'{n}.png');return i.size
def tag(n,L,w,h):
    """a printed card: L = (text, font, size, x, y, colour)"""
    r=np.random.default_rng(3);a=np.full((h,w,3),(236,230,214),'f4')+cv2.GaussianBlur(r.normal(0,1,(h,w,1)).astype('f4'),(0,0),1.2)[...,None]*9+cv2.resize(r.normal(0,1,(8,12)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)[...,None]*3;i=Image.fromarray(a.clip(0,255).astype('u1'));d=ImageDraw.Draw(i)
    for q in L:
        if q[0]=='line': d.line(q[1],fill=q[2],width=q[3])
        else: t,fo,s,x,y,c=q;d.text((x,y),t,font=F(fo,s),fill=c,anchor='lm')
    i.filter(ImageFilter.GaussianBlur(.6)).save(O/f'{n}.jpg',quality=95)
if __name__=='__main__':
    S={}
    S['y2010']=words('y2010','2010','anton-400',620,6);S['title']=words('title','THE ROOMS NOBODY BUILT','anton-400',420,4)
    K=(28,26,24)
    tag('built',[('THE ROOMS','oswald-600',92,60,92,K),('line',(60,160,1140,160),K,4),('BUILT BY','oswald-600',64,60,262,K),('line',(330,292,1140,292),K,4)],1200,360)
    for n,t in(('chests','CHESTS'),('torches','TORCHES'),('house','HIS HOUSE'),('bridge','THE BRIDGE'),('hisworld','HIS WORLD'),('otherworld',"ANOTHER PLAYER'S WORLD")): f=F('oswald-600',150);w=int(f.getlength(t))+110;tag(n,[(t,'oswald-600',150,55,122,K)],w,240);S[n]=(w,240)
    # kraft board: soft clouds and short fibres, nothing printed on it
    r=np.random.default_rng(2);n=1024;b=np.full((n,n,3),(176,132,86),'f4');b+=cv2.resize(r.normal(0,1,(9,9)).astype('f4'),(n,n),interpolation=cv2.INTER_CUBIC)[...,None]*4+cv2.GaussianBlur(r.normal(0,1,(n,n)).astype('f4'),(0,0),1.)[...,None]*14;fi=np.zeros((n,n),'f4')
    for _ in range(5200): x,y=r.integers(0,n,2);a_=r.normal(0,.5);l=r.uniform(6,20);cv2.line(fi,(int(x),int(y)),(int(x+math.cos(a_)*l),int(y+math.sin(a_)*l)),float(r.choice([-1,1])),1,cv2.LINE_AA)
    b+=fi[...,None]*9;Image.fromarray(b.clip(0,255).astype('u1')).save(O/'kraft.jpg',quality=94)
    # a page of notes seen from too far to read, and small prints of the recording
    p=np.full((1100,800,3),(228,222,206),'f4')+cv2.GaussianBlur(r.normal(0,1,(1100,800,1)).astype('f4'),(0,0),1.5)[...,None]*8;y=110
    while y<1000:
        x=90
        while x<690: w=int(r.uniform(18,70));cv2.line(p,(x,y),(min(x+w,710),y),(92,90,92),7);x+=w+14
        y+=30 if r.random()<.86 else 62
    Image.fromarray(cv2.GaussianBlur(p,(0,0),1.6).clip(0,255).astype('u1')).save(O/'notes.jpg',quality=92)
    for k in(0,45,75): a=cv2.imread(str(H/f'out/scr/{k:04d}.jpg'));q=np.full((820,1360,3),(224,234,238),'u1');q[50:770,40:1320]=a;cv2.imwrite(str(O/f'p{k}.jpg'),q)
    # stamp: dry ink on paper
    f=F('anton-400',330);w=int(f.getlength('FAKE'))+130;i=Image.new('L',(w,520));d=ImageDraw.Draw(i);d.rounded_rectangle((14,14,w-14,506),26,outline=255,width=22);d.text((w/2,262),'FAKE',font=f,fill=255,anchor='mm');r=np.random.default_rng(8);n=cv2.GaussianBlur(r.normal(0,1,(520,w)).astype('f4'),(0,0),2.2);n/=n.std();n2=cv2.resize(r.normal(0,1,(9,14)).astype('f4'),(w,520),interpolation=cv2.INTER_CUBIC);a=np.asarray(i.filter(ImageFilter.GaussianBlur(1.6)))/255.*np.clip((n+n2*.8+1.9)*1.3,0,1);o=np.zeros((520,w,4),'u1');o[...,:3]=(176,16,14);o[...,3]=(a*238).astype('u1');Image.fromarray(o).save(O/'fake.png');S['fake']=(w,520)
    json.dump(S,open(O/'size.json','w'));print(S)
    import film as M
    a=(M.video(M.hud(M.B_(M.c['chests']-.02)))*255).astype('u1');h,w=a.shape[:2];p=np.full((h+110,w+80,3),(238,234,224),'u1');p[40:40+h,40:40+w]=a;Image.fromarray(cv2.resize(p,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)).save(O/'photo.jpg',quality=95)
    # the recording that runs on the monitor: he walks up to the door and stops in front of it
    c=M.c;g=M.G()
    def rec(t): return M.view(g,t,[(-2.,3.0,(17.0,40.6,12),(32.0,40.2,12))],[(0,0,84,-3),(.25,.40,96,-1),(.95,.45,80,-4),(1.75,.75,180,-2)])
    for k in range(5*24): Image.fromarray((M.video(M.hud(rec(k/24)))*255).astype('u1')).resize((1280,720),Image.LANCZOS).save(H/f'out/scr/{k:04d}.jpg',quality=94)
