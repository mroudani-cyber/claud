from desk import *
STYLE=dict(cf='space-grotesk-700.ttf',cz=66,len=21)
MUSIC=('SB_discovery',18,1.15)
def vista():
    w=World(130,64,130);h=hills(130,130,33,20,12);x,z=np.mgrid[0:130,0:130];h=np.where(z<40,h+((40-z)*.35).astype(int),h);k=np.exp(-(((x-64)/7.)**2+((z-92)/8.)**2)**2);h=np.round(h*(1-k)+29*k).astype(int);land(w,h,water=19,flowers=.03,seed=8);r=np.random.default_rng(3)
    for _ in range(170):
        a,b=int(r.integers(4,126)),int(r.integers(4,126))
        if h[a,b]>19 and (a-64)**2+(b-92)**2>150 and not(abs(a-64)<9 and b<92 and b>60): w.tree(a,b,int(r.integers(5,8)),y=h[a,b]+1)
    c=r.random((26,26))
    for i in range(26):
        for j in range(26):
            if noise(26,26,5,4)[i,j]>.56: w.box((i*5,56,j*5),(i*5+5,57.2,j*5+5),'white_concrete',glow=.35)
    s=w.b[56:73,:,78:104];s[np.isin(s,[w.id('tallgrass')])]=0;return w,h
def story(e,T):
    a=T.at;Y=PR.TYPE;e.etex('steve');V,h=vista();y=int(h[64,92])+1;FG=dict(fog=(75.,140.));bl=lambda k:(lambda im:cv2.GaussianBlur(im,(0,0),k) if k>.4 else im)
    def view(t,G,an=0,f=60): r=math.radians(an);p=np.array((64.5,y+1.62,93.));return (p,p+np.array([10*math.sin(r),.35,-10*math.cos(r)]),f)
    def pan(t,d,G): return dict(w=V,look='day',cam=view(t,G,-26+6*G),over=FG,fx=bl(13*(1-ss(.2,1.6,t))),shad=60,sway=0)
    pr=snap(e,dict(w=V,look='day',cam=view(0,0,-8),over=FG,shad=60),900,1000)
    D=Desk(e,'dark_wooden_planks',.62);k=T.at(2,'nobody')-T.at(2);D.put('ph',pr,0,-.75,3.3,-3,.1,'drop').put('sd',doc(1000,360,[(90,180,'seed:',Y,110,PR.INK,'lm'),(560,180,'?',Y,190,PR.RED,'mm')],2),.15,1.65,3.0,3,k-.3,'slide:left')
    menu=D.shot([(0,0,-.6,4.6,20,4),(k-.4,0,-.5,4.7,20,1),(k+.6,.05,.0,5.0,20,-2)])
    def clouds(t,d,G): u=ss(0,1,t/d);return dict(w=V,look='day',cam=((64.5,y+1.62,93),(64.5+4*math.sin(t*.12),y+lerp(5,13,u),80),58),over=FG,shad=60)
    D3=Desk(e,'black_walnut_veneer_01',.74);m=PR.paper(1300,1500,(232,222,198),1);am=np.asarray(m).copy();n=noise(1500,1300,120,14)[:1500,:1300];N=(n*8).astype(int);ed=(np.abs(np.diff(N,axis=0,prepend=N[:1]))+np.abs(np.diff(N,axis=1,prepend=N[:,:1])))>0;am[n<.34]=(am[n<.34]*np.array([.76,.86,.98,1])).astype(np.uint8);am[ed]=(am[ed]*.70).astype(np.uint8);m=Image.fromarray(am);dr=ImageDraw.Draw(m);[dr.line((0,q,1300,q),fill=(120,112,96,255),width=1) for q in range(0,1500,125)];[dr.line((q,0,q,1500),fill=(120,112,96,255),width=1) for q in range(0,1300,125)]
    k3=T.at(3,'showed')-T.at(3,'The');D3.put('mp',m,0,-.3,4.4,-2).put('ln',linep(1300,120,[(20,60),(1280,60)],4,t=17,wig=.8),0,-.5,4.4,-2,k3,'draw',sh=0).put('zz',wrd('Z = -68.73',z=130,c=PR.RED),.75,-.95,2.0,-2,T.at(3,'line')-T.at(3,'The'),'drop',sh=0)
    mapp=D3.shot([(0,0,-.1,5.2,22,-4),(k3,0,-.2,5.0,22,0),(k3+1.5,.1,-.4,4.4,18,3)])
    R=studio(e,60);C=[]
    for j in range(7):
        for i in range(9):
            x,z=18+i*3,42-j*3.6;R.box((x-.9,4,z-.5),(x+.9,4.9,z+.5),'dark_oak_planks');R.box((x-.75,5.05,z-.12),(x+.75,6.15,z),'black_concrete');R.box((x-.1,4.9,z-.1),(x+.1,5.05,z),'black_concrete');C.append((x,z))
    r=np.random.default_rng(5);sc=np.zeros((22,30,4),np.uint8);sc[...,3]=255;sc[...,:3]=(14,34,30)
    for q in range(2,20,2): L_=int(r.integers(6,26));sc[q,2:2+L_,:3]=np.where(r.random((L_,1))<.8,(110,240,190),(30,90,80))
    e.pic('sc',np.kron(sc,np.ones((8,8,1),np.uint8)))
    O=np.argsort([abs(x-30)+abs(z-42)*.9+r.uniform(0,3) for x,z in C])
    def farm(t,d,G):
        n=int(1+len(C)*ss(0,.62*d,t)**1.6);S=[C[i] for i in O[:n]];return dict(w=R,look='studio',cam=(lerp((30,7.4,47.6),(30.6,14.5,55),ss(.2,.75*d,t)),lerp((30,5.6,40),(30,4.6,33),ss(.2,.75*d,t)),50),pics=[('sc',up(x,5.1,z+.012,1.4,1.0),1.5+.2*math.sin(t*9+i)) for i,(x,z) in enumerate(S)],lights=[((x,6.,z+1.4),4.5,(.10,.55,.42)) for x,z in S[:24:3]],shad=40)
    D5=Desk(e,'dark_wooden_planks',.62);D5.put('ph',pr,-.15,-1.05,2.7,-4).put('sd',doc(1300,620,[(80,120,'seed',Y,62,(110,100,92),'lm'),(80,225,'2151901553968352745',Y,96,PR.INK,'lm'),(80,400,'X 61.48',Y,74,PR.INK,'lm'),(500,400,'Y 75',Y,74,PR.INK,'lm'),(790,400,'Z -68.73',Y,74,PR.INK,'lm'),(80,520,'Beta 1.7.3',Y,58,(110,100,92),'lm')],2),.05,1.3,3.9,2,.25,'slide:up').put('hl',mark(1000,80),-.18,.93,3.05,2,T.at(5,'seed')-T.at(5)-.2,'draw',sh=0,gain=.9)
    got=D5.shot([(0,0,-.2,5.0,20,3),(1.,.05,.2,4.7,20,1),(4,.05,.5,4.5,18,-2)])
    s0=T.at(5,'walk')-.1
    def stand(t,d,G):
        z=99.5-min(t,2.6)*2.1;u=ss(0,1,t/d);return dict(w=V,look='day',cam=((64.5+1.0-.6*u,y+2.6,z+4.6),(64.5-.2,y+1.7,z-4),56),ents=[walkp(e,'steve',(64.5,y,max(z,93.6)),G,180,v=1 if t<2.6 else 0)],over=FG,shad=60)
    return [(0,pan),(a(2)-.05,menu,('white',.35)),(a(3)-.05,farn(e,V,FG,y),('down',.25)),(a(3,'So')-.05,clouds,('fade',.35)),(a(3,'The')-.1,mapp,('up',.25)),(a(4)-.05,farm,('black',.4)),(a(5)-.05,got,('left',.24)),(s0,stand,('fade',.4))]
def farn(e,V,FG,y):
    """many worlds: seeds that run past"""
    D=Desk(e,'black_walnut_veneer_01',.74);r=np.random.default_rng(8)
    for i in range(16): D.put(f'q{i}',doc(900,170,[(450,85,str(int(r.integers(10**17,9*10**18))*(1 if i%3 else -1)),PR.TYPE,66,PR.INK if i!=15 else PR.RED,'mm')],i%4),r.uniform(-.5,.5),-2.1+(i%8)*.55+r.uniform(-.1,.1),2.7,r.uniform(-9,9),i*.12-.1,'drop')
    return D.shot([(0,0,-.1,5.0,20,4),(4,0,-.1,5.5,20,-4)])
def NOTES(T): return [fnt(T.at(4,'ninety')-.1,T.at(4,'and')-.1,None,270,'space-grotesk-700.ttf',170,'93 days'),fnt(T.at(4,'and')+.1,T.at(5)-.1,None,270,'space-grotesk-700.ttf',112,'under 24 hours')]
