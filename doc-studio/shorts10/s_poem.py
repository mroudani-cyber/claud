from desk import *
STYLE=dict(cf='cormorant-garamond-700.ttf',cz=84,len=22)
MUSIC=('SB_tears-in-rain',30,1.15)
POEM=[(0,'I see the player you mean.'),(1,'Steve?'),(0,'Yes. Take care. It has reached','a higher level now. It can read','our thoughts.'),(1,'That doesn’t matter. It thinks','we are part of the game.'),(0,'I like this player. It played well.','It did not give up.'),(1,'It is reading our thoughts as','though they were words on','a screen.'),(0,'That is how it chooses to imagine','many things, when it is deep in','the dream of a game.'),(1,'Words make a wonderful interface.','Very flexible.'),(0,'What did this player dream?'),(1,'This player dreamed of sunlight','and trees. Of fire and water.','It dreamed it created. And it','dreamed it destroyed.')]
def endw():
    w=World(100,70,100);x,z=np.mgrid[0:100,0:100];n=noise(100,100,9,2)*7;r=np.hypot(x-50,z-50)+n;h=np.where(r<44,24-((r/44)**3*3).astype(int),0);lo=np.where(r<44,(6+(r/44)**2*16+noise(100,100,5,4)*3).astype(int),0);y=np.arange(70)[None,:,None];w.b[(y<=h[:,None])&(y>=lo[:,None])&(h[:,None]>0)]=w.id('end_stone');rr=np.random.default_rng(1)
    for i in range(8):
        a=i*math.pi/4+.3;cx,cz=int(50+27*math.cos(a)),int(50+27*math.sin(a));R=2+i%3;H_=36+(i*7)%19
        for p in range(-R,R+1):
            for q in range(-R,R+1):
                if p*p+q*q<=R*R+1: w.fill((cx+p,16,cz+q),(cx+p,H_,cz+q),'obsidian')
        w.set(cx,H_+1,cz,'bedrock');w.box((cx+.2,H_+2,cz+.2),(cx+.8,H_+2.9,cz+.8),'pink_stained_glass',glow=1.5)
    for p in range(-3,4):
        for q in range(-3,4):
            d=p*p+q*q
            if d<=12: w.set(50+p,24,50+q,'bedrock')
            if 6<d<=12: w.set(50+p,25,50+q,'bedrock')
    w.fill((50,25,50),(50,28,50),'bedrock');[w.box((50.44+dx,27,50.44+dz),(50.56+dx,27.6,50.56+dz),'torch',glow=1.6,uv=(7,6,9,16)) for dx,dz in((.6,0),(-.6,0),(0,.6),(0,-.6))];w.box((50.2,29,50.2),(50.8,29.9,50.8),'dragon_egg');w.lamps+=[(51,27,50,13),(49,27,50,13)];return w
def story(e,T):
    a=T.at;E=endw();e.etex('steve');e.skin('notch');V=variants(e,6);S=studio(e);r=np.random.default_rng(3);st=np.zeros((160,160,4),np.uint8);st[...,3]=255;st[...,:3]=(4,8,12)
    for _ in range(420): st[r.integers(160),r.integers(160),:3]=np.array([(60,180,160),(40,90,120),(120,200,190),(30,60,80)][r.integers(4)])
    pq=lambda o:[[47.6+o,25.55,52.4],[53.4-o,25.55,52.4],[53.4-o,25.55,48.6+.0*o-1.0],[47.6+o,25.55,47.6]];
    def pic(n,o): e.pic(n,o)
    pic('port',np.roll(st,3,1));C=[(85,255,85),(85,255,255)];rows=[]
    for who,*ls in POEM: rows+=[PR.mc(l.replace('’',"'"),6,C[1-who]) for l in ls]+[None]
    LH=78;scr=np.zeros((LH*len(rows)+40,W,4),np.float32)
    for i,q in enumerate(rows):
        if q is not None:
            q=q if q.width<=940 else q.resize((940,int(q.height*940/q.width)),0);A=np.asarray(q,np.float32);A=np.dstack([A[...,:3],A[...,3]/255]);scr[i*LH+10:i*LH+10+A.shape[0],70:70+A.shape[1]]=A
    dirt=np.array(Image.open(MC/'block/dirt.png').convert('RGB').resize((216,216),0),np.float32);dirt=np.tile(dirt,(9,5,1))[:HH,:W]*.19
    def roll(y0,sp,t,im=None): o=dirt.copy() if im is None else im;over(o,scr,0,y0-sp*t,1.,int(HH*.665));o[:300]*=np.linspace(0,1,300)[:,None,None];return o
    def one(t,d,G):
        k=T.at(1,'and');z=60.5-1.9*min(t,3.6);return dict(w=E,look='end',cam=((50.5+1.6*math.sin(t*.25),28.0,z+7.2),(50.5,27.6,50),52),ents=[walkp(e,'steve',(50.5,25,z),G,180,v=1 if t<3.6 else 0)],pics=[('port',pq(0),1.6)],lights=[((50.5,26.5,50.5),10.,(.25,1.1,.9))],shad=40)
    tl=['Are YOU a talented writer','(famous is a plus ;D) who wants','to write a silly over-the-top','out-of-nowhere text for when','you win Minecraft?'];Y_=PR.TYPE
    D=Desk(e,'dark_wooden_planks',.6);k0=T.at(2,'So')-T.at(2);kp=T.at(2,'people')-T.at(2);cal=doc(700,620,[(350,120,'OCTOBER',PR.SANS,120,PR.RED,'mm'),(350,250,'2011',PR.SANS,80,PR.INK,'mm'),(350,440,'Minecraft 1.0: November 18',Y_,42,PR.INK,'mm')],2)
    D.put('cal',cal,-.1,-.4,3.2,-4).put('eg',PR.cut('item/ender_eye',300,10),1.1,1.5,1.5,0,.7,'drop',sh=0).put('tw',doc(1150,900,[(110,110,'@notch',PR.SANS,62,PR.INK,'lm')]+[(110,250+88*i,l,Y_,54,PR.INK,'lm') for i,l in enumerate(tl)]+[(110,770,'Twitter, 16 October 2011',Y_,42,(120,40,30),'lm')],3),0,-.1,4.1,2,k0,'slide:right').put('hl',mark(860,70),-.13,-.85,2.95,2,T.at(2,'writer')-T.at(2),'draw',sh=0,gain=.9)
    D.put('go',ph('Steve','Julian Gough',grey=True) if 0 else doc(900,620,[(450,190,'Julian Gough',PR.HAND,92,PR.INK,'mm'),(450,330,'writer, from Ireland',Y_,56,PR.INK,'mm'),('pic','item/writable_book',450,470,170,-8)],1),.35,1.75,2.7,-6,kp,'drop')
    ask=D.shot([(0,0,.2,4.7,22,4),(k0-.1,0,.2,4.4,22,2),(k0+.6,0,-.1,4.5,20,-2),(kp-.1,0,.0,4.3,20,-3),(kp+.6,.15,1.0,4.6,22,2)])
    def scroll(t,d,G): return roll(900,240,t)
    gd=[(x,y,z) for y in range(8) for x in range(-4+y//2,5-y//2) for z in range(-3+y//2,4-y//2)];gb=np.concatenate([bx(e,(20+x*.5,4+y*.5,19+z*.5),(20+(x+1)*.5,4+(y+1)*.5,19+(z+1)*.5),'gold_block',uv=(0,0,16,16),lt=(1.,1.,0.)) for x,y,z in gd])
    def paid(t,d,G): k=T.at(3,'twenty')-T.at(3,'He',0,1 if 0 else 0);n=int(len(gd)*ss(.3,1.8,t))*216;return dict(w=S,look='studio',cam=(lerp((22,8.2,30.5),(19,7.6,29.6),t/d),(20,5.9,19),48),ents=[('b',gb[:n]) if n else ('b',gb[:0]),idle(e,V[5],(23.3,4,20.4),G,yaw=-35)],shad=18)
    def sig(d_,i): [d_.line((130,y,130+w_,y),fill=(150,144,134,255),width=9) for y,w_ in zip(range(330,900,58),(640,600,660,560,630,650,480,610,640,300))];d_.line((130,1080,560,1080),fill=(40,36,40,255),width=6);d_.text((130,1100),'signature',font=font('special-elite-400.ttf',42),fill=(110,104,100,255));d_.text((700,1040),'date',font=font('special-elite-400.ttf',42),fill=(110,104,100,255))
    pic('ct',sheet([(180,'CONTRACT',92)],900,1240,1,draw=sig));tb=World(40,24,40);tb.fill((0,0,0),(39,3,39),'dark_oak_planks')
    def contract(t,d,G):
        u=ss(0,1,t/d);k=T.at(4,'never')-T.at(4);h=lerp((21.2,5.9,22.0),(20.2,4.75,22.55),ss(.4,1.7,t));h=lerp(h,(24.5,8.5,23.5),ss(k-.1,k+.7,t));q=lambda x,z:[x,4.02,z];return dict(w=tb,look='studio',cam=(lerp((20,12.6,23.2),(19.8,9.0,24.6),u),lerp((20,4,20.3),(19.8,4,22.0),u),44),pics=[('ct',[q(17.6,23.2),q(22.4,23.2),q(22.4,16.6),q(17.6,16.6)],.9)],ents=[item(e,'feather',h,.95,R=rot(-55,20,20+6*math.sin(t*3)))],over=dict(sunc=(2.0,1.7,1.3),sky=(.4,.38,.42),sun=(-.5,.8,.2)),shad=16,sat=.85)
    M=World(90,50,90);hh=hills(90,90,17,20,9);x,z=np.mgrid[0:90,0:90];k_=np.exp(-(((x-45)/16.)**2+((z-45)/16.)**2)**2);hh=np.round(hh*(1-k_)+20*k_).astype(int);land(M,hh,flowers=.04,seed=3);rr=np.random.default_rng(9)
    for _ in range(50):
        p,q=int(rr.integers(4,86)),int(rr.integers(4,86))
        if (p-45)**2+(q-45)**2>260: M.tree(p,q,int(rr.integers(5,8)),y=hh[p,q]+1)
    M.b[34:57,:,34:62][np.isin(M.b[34:57,:,34:62],[M.id('tallgrass')])]=0
    BK=[item(e,n,(0,0,0),.62)[1] for n in('written_book','writable_book','book')];PL=[(39+i%5*2.4+(i//5%2)*1.1,46-(i//5)*2.6,i) for i in range(20)]
    def give(t,d,G):
        E_=[];rr=np.random.default_rng(4)
        for i in range(80):
            x_,z_=rr.uniform(38,53),rr.uniform(36,54);y=21.35+max(0,(8+i*.13)-t*7+rr.uniform(0,3));v=BK[0].copy();A=rot(0,rr.uniform(0,360)+(t*120 if y>21.4 else 0));v[:,:3]=v[:,:3]@A.T+np.array([x_,y,z_]);v[:,6:9]=v[:,6:9]@A.T
            E_.append(('b',v))
        for x_,z_,i in PL: up_=ss(1.2+i*.05,1.8+i*.05,t);E_.append(idle(e,V[i%6],(x_,21,z_),G,yaw=(i*37)%50-25,arms=(-150*up_,-150*up_ if i%3==0 else 0),head=(-18*(1-up_)-8,0),ph=i))
        return dict(w=M,look='dusk',cam=(lerp((45,24.2,58),(45,27.6,61),ss(0,1,t/d)),(44.6,23.0,45),50),ents=E_,shad=40,over=dict(sun=(.5,.42,.7)))
    p3=a(3,'He',0,1);pk=a(3,'you')
    return [(0,one),(a(2)-.05,ask,('fade',.35)),(a(3)-.05,scroll,('black',.4)),(p3-.1,paid,('mosaic',.35)),(a(4)-.05,contract,('left',.25)),(a(5)-.05,give,('white',.5))]
def NOTES(T):
    h=T.at(3,'He',0,1);return [fnt(h+.5,T.at(4)-.1,None,300,'dm-serif-display-400.ttf',170,lambda t:['€'+format(int(20000*eo(h+.5,h+2.2,t)),',')])]
