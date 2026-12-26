from desk import *
STYLE=dict(cf='space-grotesk-700.ttf',cz=66,len=20)
MUSIC=('SB_signal-to-noise',20,1.15)
def story(e,T):
    a=T.at;Y=PR.TYPE;e.etex('steve');M=meadow(3,wt=16);GR=dict(sat=1.12)
    M.fill((49,20,44),(53,20,48),'cobblestone');house(M,48,21,36,7,7,4)
    def play(t,d,G): return dict(w=M,look='day',cam=(lerp((42.6,23.6,57.5),(44.6,23.4,56),ss(0,1,t/d)),(47.2,22.6,46),54),ents=[walkp(e,'steve',(44.9,21,50.5-t*.9),G,180)],shad=45,sat=1.1)
    ST=dict(w=M,look='day',cam=((44.6,23.2,56.5),(47.6,22.8,44),50),shad=45)
    pr=snap(e,ST);D=Desk(e,'dark_wooden_planks',.6);k=1;n=11
    for i in range(n+1): y=2010+i;D.put(f'y{i}',doc(900,640,[(450,330,str(y),PR.SANS,250,PR.RED if i in(0,n) else PR.INK,'mm')],i%4),.12*((i*7)%5-2),-.25+.05*(i%3),3.2,((i*37)%13)-6,.05+i*.27,'drop')
    years=D.shot([(0,0,-.2,4.6,22,-4),(4,0,-.2,4.1,18,3)])
    b=a(2,'bug')-a(2);br=np.array(pr);r=np.random.default_rng(4);g=br[26:-26,26:-26,:3].mean(2,keepdims=True)*.5+70;br[26:-26,26:-26,:3]=np.repeat(g,3,2)
    for _ in range(70): y0,x0=int(r.integers(26,900)),int(r.integers(26,560));h_,w_=int(r.integers(16,80)),int(r.integers(60,240));q=br[y0:y0+h_,x0:x0+w_,:3];br[y0:y0+h_,x0:x0+w_,:3]=np.roll(q,int(r.integers(10,90)),1)*.8
    br=Image.fromarray(br);c=a(2,'replaced')-a(2)
    D2=Desk(e,'black_walnut_veneer_01',.72);D2.put('v1',doc(1000,460,[(500,170,'Alpha 1.1.1',Y,120,PR.INK,'mm'),(500,320,'September 18, 2010',Y,62,(90,84,78),'mm')],2),0,-1.75,3.3,-2).put('ok',pr,.1,.75,2.5,3,.35,'drop').put('bad',br,.1,.75,2.5,3,b,'none',sh=0).put('v2',doc(1000,460,[(500,170,'Alpha 1.1.2',Y,120,PR.INK,'mm'),(500,320,'the same day',Y,62,PR.RED,'mm')],3),.05,-1.6,3.4,3,c,'slide:right')
    bug=D2.shot([(0,0,-.4,5.0,22,4),(b,.05,.0,4.6,20,0),(c,0,-.2,4.7,20,-3)])
    V=['a1.0.15','a1.0.16','a1.0.17','a1.1.0','a1.1.1','a1.1.2','a1.2.0'];S=studio(e,40);S.fill((9,4,14),(31,14,14),'dark_oak_planks')
    for lv in range(3): S.fill((9,5+lv*3,15),(31,5+lv*3,16),'oak_planks')
    P=[(12.5+i*3,6+lv*3,16) for lv in range(3) for i in range(6)];al=['c0.30','inf','a1.0.4','a1.0.10','a1.0.14','a1.0.15','a1.0.16','a1.0.17','a1.1.0','?','a1.1.2','a1.2.0','b1.0','b1.3','b1.5','b1.7','b1.8','1.0'];gap=9
    S.torch(10,6,15);S.torch(30,6,15);S.torch(10,12,15);S.torch(30,12,15);S.set(int(P[gap][0]),P[gap][1],15,'cobweb')
    for i,l in enumerate(al):
        if i!=gap: e.pic(f'lb{i}',plate([(100,l,120)],560,200,(34,20,8)))
    def shelf(t,d,G):
        k=T.at(3,'This')-T.at(3);u=ss(k-.5,k+.7,t);g=np.array(P[gap],float);return dict(w=S,look='studio',cam=(lerp((19+1.6*t/d,11.0,40),(g[0]+1,g[1]+1,24.6),u),lerp((20,9.6,16),(g[0],g[1]+.35,16),u),50),ents=[chest((x,y,z+.0),0,0,e) for i,(x,y,z) in enumerate(P) if i!=gap],pics=[(f'lb{i}',up(x,y-.72,z+1.02,1.7,.6),1.2) for i,(x,y,z) in enumerate(P) if i!=gap],lights=[((20,10,22),15.,(1.4,1.0,.65))],shad=26)
    D4=Desk(e,'dark_wooden_planks',.6);k4=T.at(4,'on')-T.at(4);D4.put('tw',doc(1150,760,[(110,130,'@lunasorcery',PR.SANS,62,PR.INK,'lm'),(110,300,'oooooohhhhhhh',Y,66,PR.INK,'lm'),(110,400,'MineCraft update!',Y,66,PR.INK,'lm'),(110,620,'September 18, 2010',Y,52,(120,40,30),'lm')],3),0,-.2,3.9,-3,.15,'slide:up').put('hl',mark(640,76),-.62,-.15,2.2,-3,T.at(4,'wrote')-T.at(4),'draw',sh=0,gain=.9).put('rg',ringp(640,130,3,t=9),-.5,.62,2.35,-3,k4+.1,'draw',sh=0).put('eg',PR.cut('grass_block_top+@' if 0 else 'grass_block_top+grass_block_side',300,12),1.25,1.55,1.3,0,.8,'drop',sh=0)
    tweet=D4.shot([(0,0,-.1,5.5,22,4),(k4-.2,0,-.1,5.2,20,1),(k4+.6,-.25,.2,4.3,18,-2)])
    D5=Desk(e,'black_walnut_veneer_01',.72);w1=T.at(5,'wasn')-T.at(5) if 0 else [x for x in T.words if x[0]=='alpha5' and x[1].startswith('wasn')][0][2]-T.at(5);u=T.at(5,'plugged')-T.at(5);z=T.at(5,'And')-T.at(5)
    D5.put('hd',drive(),-.95,-.9,1.75,-6,.3,'drop').put('x1',linep(420,560,[(30,30),(390,530)],2,t=20),-.95,-.9,1.4,-6,w1,'draw',sh=0).put('x2',linep(420,560,[(390,30),(30,530)],5,t=20),-.95,-.9,1.4,-6,w1+.25,'draw',sh=0).put('us',usb(),.75,.7,2.3,12,u-.2,'slide:right').put('fr',pr,.15,-.35,3.1,2,z,'drop').put('lb',doc(1000,300,[(500,150,'Alpha 1.1.1',Y,130,PR.RED,'mm')],2),.15,-2.0,2.6,-3,z+.35,'drop')
    find=D5.shot([(0,-.5,-.7,4.1,20,-4),(u-.4,-.4,-.6,4.1,20,-3),(u+.5,.1,.0,4.7,20,2),(z+.5,.1,-.35,5.0,16,0)])
    return [(0,play),(a(1,'Then')-.05,years,('blocks',.45)),(a(2)-.05,bug,('left',.25)),(a(3)-.05,shelf,('fade',.4)),(a(4)-.05,tweet,('up',.25)),(a(5)-.05,find,('mosaic',.35))]
def NOTES(T): return [fnt(.5,T.at(1,'Then')-.1,None,270,'space-grotesk-700.ttf',150,lambda t:['%d:%02d:%02d'%((lambda s:(s//3600,s//60%60,s%60))(int(12600*(1-ss(.6,T.at(1,'Then')-.35,t))))) ])]
