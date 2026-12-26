from desk import *
STYLE=dict(cf='special-elite-400.ttf',cz=66,len=20)
MUSIC=('SB_nightfall',30,1.2,lambda T:[(T.at(2,'ends')+.1,T.at(3)-.05)])
def housew():
    w=World(34,18,70);w.fill((0,0,0),(33,4,69),'grass');w.fill((6,4,6),(24,4,42),'oak_planks');w.fill((6,5,6),(24,10,42),'cobblestone');w.fill((7,5,7),(23,9,41),None);w.fill((6,10,6),(24,10,42),'spruce_planks')
    w.fill((7,5,25),(23,9,25),'dark_oak_planks');w.fill((14,5,25),(16,7,25),None);w.fill((7,5,7),(23,9,7),'dark_oak_planks');[w.fill((x,5,z),(x,9,z),'log') for x in(7,23) for z in(8,16,24,26,34,41)];w.fill((14,5,42),(16,7,42),None)
    w.fill((7,5,28),(8,7,32),'shelf');w.set(22,5,30,'craft');w.set(22,5,31,'furnace');w.set(8,5,12,'craft');w.fill((21,5,10),(22,5,10),'barrel');w.set(22,6,10,'barrel');[w.set(x,4,z,'red_wool') for x in(14,15,16) for z in range(27,41)]
    w.torch(9,8,34,13);w.torch(21,7,39,12);w.torch(9,6,12,7);w.box((21,5,33),(22,5.6,34),'oak_planks')
    for a,b in((4,54),(27,50),(5,64),(28,62)): w.tree(a,b,6)
    return w
def story(e,T):
    a=T.at;e.etex('steve');white_eyes(e);V=variants(e,6);w=housew();im=body2d(e,'steve',28,(255,255,255));cv=Image.new('RGBA',(620,1020),(26,20,16,255));q=np.random.default_rng(2).normal(0,5,(102,62)).astype(int);ca=np.array(cv);ca[...,:3]=np.clip(ca[...,:3]+cv2.resize(q.astype(np.float32),(620,1020),interpolation=0)[...,None],0,255).astype(np.uint8);cv=Image.fromarray(ca);cv.alpha_composite(im,(86,62));dk=ImageDraw.Draw(cv);dk.rectangle((0,0,619,1019),outline=(70,46,24,255),width=26);e.pic('hb',cv)
    PZ=8.02;ppl=lambda dz=0:('hb',up(15.5,5.35,PZ+.09+dz,1.55,2.55),.55)
    w.box((14.72,5.35,8.0),(16.28,7.9,8.09),'dark_oak_planks')
    def pov(t,d,G):
        s=T.at(2,'Herobrine')-T.at(2);u=ss(0,s-.1,t);z=33-u*13.6;b=math.sin(t*9)*.07*(1 if t<s else 0);k=ss(s,s+.5,t);return dict(w=w,look='night',cam=((15.5+b,6.75+abs(b),z-k*1.2),(15.5+b*.5,6.6,z-12),62-14*k),pics=[(*ppl()[:2],(.5+.5*k))],lights=[((15.5,8.2,12.5),11.,(1.9,1.8,1.8)),((15.5,8.6,31),15.,(2.8,1.6,.8))],fx=old_video,sway=.05,shad=30)
    def run(t,d,G):
        y=180*ss(.35,.62,t)+math.sin(t*22)*2*(t>.6);z=18.2+max(0,t-.6)**1.05*13;r=math.radians(y);b=.12*math.sin(t*15)*(t>.6);p=np.array([15.5+b,6.75+abs(b),min(z,56)]);sh=.10*math.sin(t*40)*(t<.4);return dict(w=w,look='night',cam=(p,p+np.array([10*math.sin(r)+sh,-.15+sh,-10*math.cos(r)]),58,b*18),pics=[ppl()],lights=[((15.5,8.2,12.5),11.,(1.9,1.8,1.8)),((15.5,8.6,31),15.,(2.8,1.6,.8))],fx=old_video,shad=30)
    lit=dict(torch=(2.6,1.7,1.0),sky=(.5,.45,.42),sunc=(0,0,0))
    def reveal(t,d,G):
        u=ss(.1,2.6,t);an=math.radians(4+74*u);r=4.6-1.2*u;p=np.array([15.5+r*math.sin(an),6.7+.25*u,8.1+r*math.cos(an)]);E=[]
        return dict(w=w,look='night',cam=(p,(15.5,6.62,8.2),50),pics=[('hb',up(15.5,5.35,PZ+.09,1.55,2.55),.8)],lights=[((17.5,8.6,12.5),12.,(2.3,1.6,1.0)),((13,7.5,11),8.,(.7,.55,.45))],ents=E,shad=25,focus=(4.2,1.6))
    def knew(t,d,G):
        p=ss(.1,.8,t);return dict(w=w,look='night',cam=(lerp((18.4,7.0,14.6),(17.2,6.9,14.9),t/d),(15.9,6.35,8.6),50),pics=[('hb',up(15.5,5.35,PZ+.09,1.55,2.55),.8)],lights=[((17.5,8.6,12.5),12.,(2.3,1.6,1.0)),((13,7.5,11),8.,(.7,.55,.45))],ents=[idle(e,'steve',(17.15,5,9.4),G,yaw=-128+100*ss(1.2,1.9,t),arms=(-88*p*(1-ss(1.1,1.7,t)),4),lt=(1.,.2,.5))],shad=25)
    tv=studio(e);tv.fill((15,4,17),(24,4,19),'dark_oak_planks');tv.fill((16,5,18),(23,14,18),'black_concrete');[tv.box((15+i*.02,4,17),(15.01,4.01,17.01),'cobweb') for i in range(1)];tv2=studio(e);tv2.b=tv.b.copy();tv2.n=list(tv.n);[tv2.set(x,y,z,'cobweb') for x,y,z in((15,5,19),(24,5,19),(24,14,19),(15,13,19),(15,14,19),(14,4,19))];tv2.n=[('cobweb' if n=='cobweb' else n) for n in tv2.n]
    q=pov(2.9+T.at(2,'Herobrine')-T.at(2),9,0);e.world(w);aa,_=e.frame(q['cam'],'night',pics=q['pics'],lights=q['lights'],shad=30);rec=old_video(develop(aa.astype(np.float32),None,q,1).astype(np.float32)).astype(np.uint8);rec=np.dstack([cv2.resize(rec[300:1500],(540,600),interpolation=cv2.INTER_AREA),np.full((600,540),255,np.uint8)]);e.pic('tv',rec);S=up(20,5.6,19.02,7.0,8.6)
    def lost(t,d,G):
        n=int(t*24);k=T.at(4,'recording')-T.at(4);m=rec.copy()
        if t>k: g=static_noise(n,540,600);u=clamp((t-k)/.7);m[...,:3]=(m[...,:3]*(1-u)+g[...,:3]*u).astype(np.uint8)
        o=1.-ss(d-.75,d-.5,t);e.pic('tv',m);return dict(w=tv,look='studio',cam=(lerp((20,9.4,31),(20,9.4,36),ss(0,1,t/d)),(20,9.4,18),50),pics=[('tv',S,1.15*o)],lights=[((20,9,22),16.,tuple(o*np.array((.7,.8,1.1))))],over=dict(sunc=(.25,.25,.3),sky=(.10,.11,.15)),shad=30)
    def back(t,d,G):
        k=T.at(5,'Somebody')-T.at(5);on=ss(k,k+.12,t);n=int(t*24);m=rec.copy();u=1-ss(k+.1,k+.8,t);m[...,:3]=(m[...,:3]*(1-u)+static_noise(n,540,600)[...,:3]*u).astype(np.uint8);e.pic('tv',m);x=ss(0,k,t);z=25.6-1.2*x
        return dict(w=tv2,look='studio',cam=(lerp((22.4,7.6,37),(21,8.8,33.5),ss(0,1,t/d)),(20,8.6,18),50),pics=[('tv',S,1.15*on)],lights=[((20,9,22),16.,tuple(.30+on*np.array((.7,.8,1.1))))],ents=[walkp(e,V[2],(18.2,4,z),G,180,v=1-ss(k-.3,k,t),head=(-14*on,0))],over=dict(sunc=(.35,.35,.42),sky=(.13,.14,.19)),shad=30)
    D=Desk(e,'black_walnut_veneer_01',.7);d0=np.random.default_rng(6);org=Image.new('RGBA',(620,1020),(120,150,170,255));do=ImageDraw.Draw(org);sc=cv2.resize(np.kron(d0.random((12,8)),np.ones((85,78))).astype(np.float32),(620,1020),interpolation=0)
    oa=np.zeros((1020,620,4),np.uint8);oa[...,3]=255;g_=np.linspace(0,1,17);cols=np.array([(150,186,214),(168,196,214),(120,150,90),(86,120,62)]);px=np.zeros((51,31,3));px[:]=cols[0];px[18:30]=cols[1]
    for x in range(31): h=int(27+4*math.sin(x*.4)+2*math.sin(x*1.1));px[h:]=cols[2];px[h+9:]=cols[3]
    px+=d0.normal(0,7,(51,31,1));px[8:13,21:26]=(246,230,160);oa[...,:3]=np.clip(cv2.resize(px,(620,1020),interpolation=0),0,255);org=Image.fromarray(oa);ImageDraw.Draw(org).rectangle((0,0,619,1019),outline=(70,46,24,255),width=26)
    def card(i,cap): o=PR.paper(740,1240,(246,243,235),1);o.paste(i.convert('RGB'),(60,60));ImageDraw.Draw(o).text((370,1160),cap,font=font('permanent-marker-400.ttf',70),fill=(30,30,36),anchor='mm');return o
    c3=T.at(3,'He')-T.at(3);D.put('p0',card(org,'before'),-1.05,0,1.95,3,-9).put('p1',card(cv,'after'),1.05,.05,1.95,-3,T.at(3,'white')-c3-T.at(3)-1.0,'drop').put('rg',ringp(420,190,3,t=11),1.06,-.93,1.15,-3,T.at(3,'eyes')-c3-T.at(3)-.1,'draw',sh=0)
    prints=D.shot([(0,-.6,-.1,4.3,16,3),(T.at(3,'white')-c3-T.at(3)-.9,-.3,-.1,4.6,16,2),(T.at(3,'eyes')-c3-T.at(3)+.3,.75,-.5,3.3,14,-3)])
    D4=Desk(e,'black_walnut_veneer_01',.7);sp_=Image.fromarray(rec[...,:3]).resize((900,1000));fr=PR.paper(960,1140,(246,243,235),1);fr.paste(sp_,(30,30));k4=T.at(4,'And')-T.at(4)
    D4.put('fr',fr,0,-.2,3.1,-3,out=k4+.55).put('r4',ringp(420,560,5,t=12),-.02,-.12,1.25,-3,.5,'draw',out=k4+.55,sh=0);D4.put('mt',doc(960,1140,[(480,500,'no copy',PR.TYPE,110,(120,112,104),'mm'),(480,620,'of the recording',PR.TYPE,70,(120,112,104),'mm')],3),0,-.2,3.1,-1,k4+.5,'slide:up')
    famous=D4.shot([(0,0,-.1,3.7,18,-4),(k4,0,-.1,4.6,20,3)])
    f0=lambda t,d,G:reveal(.5+t*.8,d,G)
    return [(0,f0),(a(2)-.05,pov,('tv',.45)),(a(2,'screams')-.15,run),(a(2,'ends')+.35,lambda t,d,G:np.zeros((HH,W,3),np.float32),('tv',.4)),(a(3)-.05,reveal,('black',.3)),(a(3,'He')-.05,prints,('down',.26)),(a(3,'and')-.05,knew,('fade',.3)),(a(4)-.05,famous,('left',.24)),(a(5)-.05,back,('black',.4))]
def NOTES(T): return []
