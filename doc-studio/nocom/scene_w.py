"""the explanations in the office: board, desk, television"""
from office import *
from cues import *
from cues import _J
SEC='f';WHT=(240,234,216);V_=lambda a,b,q:tuple(lerp(x,y,q) for x,y in zip(a,b))
INK,RED,BLUE=P.INK,P.RED,P.BLUE;T_,HD,SE,SN,MO=P.TYPE,P.HAND,P.SER,P.SANS,P.MONO
def _st(*a,**k): return P.stroke(*a,**k)
_st.__name__='stk';STK=P.once(_st)
def path(t,*K_):
    """camera keys: (time, (u,v,distance, tilt u, tilt v), where, lens).  it glides, and settles"""
    for (a,p,w,l),(b,q,w2,l2) in zip(K_,K_[1:]):
        if a<=t<b:
            if w!=w2 or q is None: b2=b;q=p
            e=smooth(seg(t,a,b));r=V_(p,q,e);l=lerp(l,l2,e);break
    else: a,r,w,l=K_[-1] if t>=K_[-1][0] else K_[0]
    u,v,d,tu,tv=r;h=hand(t,.004)
    if w=='b': cam(Vector(onboard(u+tu*d,v+tv*d,d))+h,onboard(u,v),l,Vector(onboard(u,v)),2.8)
    elif w=='s': cam(Vector(onscreen(u+tu*d,v+tv*d,d))+h*.6,onscreen(u,v),l,Vector(onscreen(u,v)),4.)
    else: cam(Vector(ondesk(u+tu*d,v+tv*d,d))+h,ondesk(u,v),l,Vector(ondesk(u,v)),3.2)
# ---------------------------------------------------------------- f: names
def make_f():
    s=Set();s.at='b';A=lambda w,n=0,d=0.:at('f1',w,n,d);L=[]
    s.put(P.page(900,560,((70,60,'RECORD',SN,54,INK,'la'),('line',(70,136,830,136),INK,4),(70,176,'x     812 403',T_,58,INK,'la'),(70,266,'z     -96 120',T_,58,INK,'la'),(70,356,'time  19:42:07',T_,58,INK,'la'),(70,446,'name',T_,58,INK,'la'))),-1.12,.52,rot=.03,a=-1);s.pin(-1.12,.67,-1)
    s.put(P.ring(270,120,RED,8),-1.00,.375,a=A('names'),b=A('names',0,.5),ink=True,how='r',z=.006)
    s.put(P.chat((('Player_A left the game',(255,255,85)),('Player_B left the game',(255,255,85)),('Player_C left the game',(255,255,85)),('Player_D left the game',(255,255,85))),6),-.36,.545,w=.60,rot=-.025,a=A('something',0,-.5));s.pin(-.36,.665,A('something',0,-.2));s.thread((-1.12,.67),(-.36,.665),A('something'),A('something',0,.7))
    s.put(P.line(760,60,((14,30),(746,26)),RED,12,4),-.36,.592,a=A('message'),b=A('message',0,.5),ink=True,z=.0062,rot=-.025,w=.52);B=lambda w,n=0,d=0.:at('f2',w,n,d)
    W=2800;X=lambda sec:int(300+(sec+6)/7*2200);it=[('line',(120,330,W-120,330),INK,7)]
    for q in range(-6,2): it+=[('line',(X(q),300,X(q),360),INK,6),(X(q),380,f'{q:+d} s' if q else '0',T_,56,INK,'ma')]
    s.put(P.page(W,520,tuple(it)+((120,60,'WHO LEFT AROUND THE END OF THE TRAIL',SN,64,INK,'la'),),seed=2),0.,.10,w=2.15,a=B('trail',0,-.2));s.pin(-1.0,.235,B('trail'));s.pin(1.0,.235,B('trail',0,.1));sx=lambda q:(X(q)-W/2)*2.15/W
    s.put(P.word('trail ends',HD,70,RED),sx(0)+.02,.185,w=.26,a=B('ends') if any('ends' in w[0] for w in _J['f2']['w']) else B('trail',0,.4),ink=True,z=.006);s.put(P.line(40,200,((20,10),(20,190)),RED,9),sx(0),.098,w=.030,a=B('trail',0,.3),ink=True,how='y',z=.006)
    N=(('A',-5.1),('B',-3.2),('C',-1.1),('D',.5));U=(-.93,-.31,.31,.93);c0=B('everyone')
    for (n,q),u in zip(N,U):
        i=ord(n)-65;s.put(P.ring(70,70,BLUE,8,i+2),sx(q),.098,w=.05,a=c0+.15*i,ink=True,how='r',z=.006);s.put(P.unknown(),u,-.50,w=.36,rot=(-.04,.03,-.02,.045)[i],a=c0+.25+.18*i);s.pin(u,-.335,c0+.45+.18*i);s.put(P.word('Player '+n,HD,64,INK),u,-.668,w=.20,a=c0+.6+.18*i,ink=True,z=.0075)
        s.thread((sx(q),.098),(u,-.335),c0+.55+.18*i,c0+1.1+.18*i,sag=.02);s.put(P.word('1/4',HD,120,WHT),u-.075,-.57,w=.15,rot=.06,a=B('divides',0,.18*i),b=B('divides',0,.18*i+.3),ink=True,z=.0075)
    C=lambda w,n=0,d=0.:at('f3',w,n,d);s.put(P.word('+1/3',HD,120,WHT),.38,-.47,w=.17,rot=.06,a=C('two'),b=C('two',0,.35),ink=True,z=.0078);s.put(P.word('+1/3',HD,120,WHT),-.24,-.47,w=.17,rot=.06,a=C('two',0,.15),b=C('two',0,.45),ink=True,z=.0078);s.put(P.word('+1/2',HD,120,WHT),.38,-.585,w=.17,rot=-.05,a=C('three'),b=C('three',0,.35),ink=True,z=.0078)
    s.put(P.ring(620,720,RED,16,5),.31,-.50,w=.50,a=C('idea',0,-.1),b=C('idea',0,.7),ink=True,how='r',z=.0085)
    D=lambda w,n=0,d=0.:at('f4',w,n,d);s.at='d';s.put(P.page(1000,760,((80,70,'2013',SN,50,RED,'la'),(80,136,'UNIQUE IN THE CROWD',SE,78,INK,'la'),(80,226,'The privacy bounds of human mobility',SE,46,INK,'la'),(80,280,'de Montjoye, Hidalgo, Verleysen, Blondel',SE,36,INK,'la'),('line',(80,350,920,350),INK,3),(80,392,'phone records of',T_,46,INK,'la'),(80,452,'1.5 million people',T_,72,INK,'la'),(80,570,'15 months, one small country',T_,42,INK,'la')),tone=(244,240,230),seed=1),-.34,-.02,w=.62,rot=.06,a=-1)
    s.put(P.marker(660,80),-.375,-.075,w=.46,rot=.06,a=D('million',0,-.6),b=D('million',0,.1),ink=True,z=.005)
    r=random.Random(5);G=[('line',(int(x),0,int(x+r.uniform(-60,60)),900),(150,146,136),4) for x in range(40,1000,96)]+[('line',(0,int(y),1000,int(y+r.uniform(-60,60))),(150,146,136),4) for y in range(40,900,96)]
    s.put(P.page(1000,900,tuple(G),seed=3),.36,-.02,w=.58,rot=-.05,a=-1);Q=((-.17,.13),(.10,.17),(.17,-.06),(-.08,-.15));R=lambda x,y:(.36+x*math.cos(-.05)-y*math.sin(-.05),-.02+x*math.sin(-.05)+y*math.cos(-.05));f0=D('Four')
    for i,q in enumerate(Q): x,y=R(*q);s.put(P.ring(90,90,RED,12,i+1),x,y,w=.055,a=f0+.22*i,b=f0+.22*i+.25,ink=True,how='r',z=.005)
    px=[((q[0]+.29)*1724,(.261-q[1])*1724) for q in Q];s.put(P.line(1000,900,tuple(px),RED,8,2),.36,-.02,w=.58,rot=-.05,a=f0+1.,b=f0+1.7,ink=True,z=.0055)
    s.put(P.word('95%',HD,300,RED),.35,-.01,w=.36,rot=-.05,a=D('-five',0,-.3),b=D('-five',0,.4),ink=True,z=.0065);return s
import random
def shot_f(s,t):
    f=S_('f2',-.25);g=S_('f3',-.2);h=S_('f4',-.35)
    if t<h:
        s.lamp.data.energy=20;path(t,(-1,(-1.10,.50,1.15,.25,-.10),'b',38),(at('f1','program',0,-.1),(-1.10,.50,.86,.18,-.10),'b',38),(at('f1','message',0,-.3),(-.37,.55,.95,-.20,.02),'b',38),(f-.05,(-.36,.55,.80,-.12,.02),'b',38),(f+1.3,(.0,.06,2.45,.06,-.03),'b',38),(at('f2','six'),(-.45,.02,1.75,-.10,-.08),'b',38),(at('f2','divides',0,-.3),(.40,-.05,1.80,.10,-.06),'b',38),(at('f2','divides',0,.9),(.0,-.32,2.55,.04,.05),'b',38),(g+1.2,(.0,-.34,2.35,.0,.02),'b',38),(at('f3','three'),(.02,-.46,1.32,.06,.0),'b',38),(at('f3','idea',0,.6),(.31,-.49,1.10,.12,.03),'b',38),(h,(.31,-.49,.98,.10,.02),'b',38))
    else: s.lamp.data.energy=46;path(t,(h,(-.33,-.02,.86,.05,-.55),'d',38),(at('f4','million',0,.2),(-.35,-.03,.74,.0,-.45),'d',38),(at('f4','Four',0,-.55),(-.35,-.03,.70,.0,-.45),'d',38),(at('f4','Four',0,.25),(.36,-.02,.80,.04,-.40),'d',38),(END['f'],(.37,-.02,.68,.02,-.28),'d',38))
# ---------------------------------------------------------------- b: a click, and the repair
OX=-.08
def bk(n): return P.tex(n,16)
def make_b():
    s=Set();s.at='s';A=lambda w,n=0,d=0.:at('b1',w,n,d);SC=1.35;e=.0
    for n,(x,y) in enumerate([(i,j) for i in range(-2,3) for j in range(-1,2)]):                       # the wall of blocks on the television
        k='grass_block_side' if y==1 else 'dirt' if y==0 else 'stone' if _hh(x,y)<.8 else 'coal_ore'
        if y<2: s.put(bk(k),OX+x*.102,y*.102-.034,w=.102,a=-1,shine=1.0,z=.002)
    s.put(P.flat((118,164,226),50,38),OX,.005,w=.51,a=-1,shine=.8,z=.0005);s.put(P.game('+',10),OX,-.034,w=.030,a=-1,shine=2.,z=.006)
    s.hit=[s.put(P.line(200,200,((10,10),(190,10),(190,190),(10,190),(10,10)),(12,12,14),12,2,0),OX,-.034,w=.108,a=A('click.',0,-.9),shine=.2,z=.005)]
    s.crack=[s.put(P.tex('destroy_stage_%d'%q,16),OX,-.034,w=.102,a=A('click.',0,.1+.11*q),shine=.35,z=.0055) for q in(1,3,5,7)] if (P.MC/'block/destroy_stage_1.png').exists() else []
    s.scan=s.put(P.scan(),OX,.005,w=.51,a=-1,shine=.02,z=.009)
    s.at='d';B=lambda w,n=0,d=0.:at('b1',w,n,d);s.put(P.page(1100,620,((60,54,'YOUR GAME',SN,54,BLUE,'la'),('line',(60,130,1040,130),BLUE,5),(60,180,'Block at',T_,64,INK,'la'),(60,270,'100  64  -230',T_,92,INK,'la'),(60,440,'I am breaking it.',T_,56,INK,'la'),('pic','item/iron_pickaxe',900,380,250,8)),seed=1),-.30,.10,w=.50,rot=.05,a=B('tells',0,-.35))
    s.put(P.page(1100,620,((60,54,'SERVER',SN,54,RED,'la'),('line',(60,130,1040,130),RED,5),(60,180,'Block at 100  64  -230',T_,56,INK,'la'),(60,290,'It is dirt.',T_,104,INK,'la'),('pic','dirt',890,410,260,-7)),tone=(244,240,230),seed=2),.28,-.10,w=.50,rot=-.05,a=B('server',1,-.45),z=.004)
    s.put(P.line(700,300,((20,30),(300,60),(520,140),(660,270)),RED,10,6),.04,.02,w=.26,a=B('answers.',0,-.3),b=B('answers.',0,.4),ink=True,z=.010)
    for i in s.it: i['out']=S_('b4',-.3)
    n0=len(s.it);s.at='b';C=lambda w,n=0,d=0.:at('b4',w,n,d)                                                       # who, and what they were after
    for k,(n,q,u) in enumerate((('nc_0x22','0x22',-1.10),('nc_Babbaj','Babbaj',-.52))): s.put(P.photo(n,q),u,(.30,.20)[k],w=.44,rot=(-.04,.05)[k],a=-1);s.pin(u,(.53,.43)[k],-1);s.thread((u,(.53,.43)[k]),(.58,.50),C('interested',0,-.2+.25*k),C('interested',0,.7+.25*k),sag=.008)
    s.put(P.page(1100,760,((80,80,'THE CRASH',SN,120,INK,'la'),(80,260,'one server, one day',T_,60,INK,'la'),('line',(80,400,1020,400),INK,4),(80,450,'THE REPAIR',SN,120,INK,'la'),(80,630,'stays on every server',T_,60,INK,'la'),('pic','item/redstone',930,200,190,-9),('pic','item/writable_book',930,600,190,7)),seed=4),.58,.20,w=.92,rot=-.015,a=-1);s.pin(.58,.50,-1)
    s.put(P.line(760,60,((10,40),(750,18)),RED,16,3),.40,.365,w=.52,a=C('once.',0,-.1),b=C('once.',0,.35),ink=True,z=.006);s.put(P.ring(1100,340,RED,14,3),.50,.03,w=.92,a=C('repaired.',0,-.35),b=C('repaired.',0,.35),ink=True,how='r',z=.006)
    for i in s.it[n0:]: i['out']=S_('b5',-.3)
    s.at='d';D=lambda w,n=0,d=0.:at('b5',w,n,d)                                                       # the repair, in one page
    s.pg=[s.put(P.page(1500,1000,((90,80,'THE REPAIR',SN,92,INK,'la'),('line',(90,205,1410,205),INK,5),(90,270,'Somebody asks about a block.',T_,68,INK,'la'),(90,420,'Is that part of the world loaded?',T_,68,INK,'la'),(170,580,'Yes',HD,110,INK,'la'),(170,760,'No',HD,110,INK,'la'),(560,612,'answer',T_,76,INK,'la'),(560,792,'say nothing',T_,76,INK,'la'),('pic','grass_block_top+grass_block_side',1270,640,220,6)),seed=5),.0,.0,w=1.02,rot=.015,a=S_('b5',-.3),z=.012)]
    for y,w_ in((-.105,'answer'),(-.225,'only')): s.put(P.line(260,60,((10,30),(200,30),(170,8),(200,30),(170,52)),RED,10,3,1.),-.195,y,w=.16,rot=.015,a=D(w_),b=D(w_,0,.4),ink=True,z=.018)
    s.put(P.marker(620,84),-.01+.09,-.225,w=.34,rot=.015,a=D('already',0,-.2),b=D('already',0,.4),ink=True,z=.0175)
    s.at='b';E=lambda w,n=0,d=0.:at('b7',w,n,d);g=[(90,60,'JULY 2018',SN,120,INK,'la')]+[(130+k*150,225,q,SN,46,RED if k==6 else INK,'ma') for k,q in enumerate('MTWTFSS')]
    for d_ in range(1,32): k=(d_+5)%7;j=(d_+5)//7;g.append((130+k*150,310+j*118,str(d_),SN,72,INK,'ma'))
    s.put(P.page(900,560,((60,46,'SERVER DOWN',SN,92,INK,'la'),('line',(60,170,840,170),INK,5),('pic','tnt_top+tnt_side',770,105,150,8)),seed=33),-.95,.30,w=.80,rot=.02,a=S_('b5',.5));s.pin(-.95,.53,S_('b5',.5))
    for i,(x,q) in enumerate(((-1.20,'crash'),(-1.12,0),(-1.04,0),(-.96,0),(-1.08,1),(-.80,0),(-.72,0))):                        # a tally, one stroke for every crash
        u=E('crash',0,-.1)+(0,.55,1.0,1.4,1.8,2.2,2.6)[i];s.put(STK([(20,20),(34,230)] if i!=4 else [(20,190),(420,30)],20,RED,(60,250) if i!=4 else (440,220),seed=i+3),x+.02,.22,w=.05 if i!=4 else .36,a=u,b=u+.16,ink=True,z=.006+i*.0002)
    s.put(P.page(1160,1040,tuple(g),tone=(244,241,232),seed=6),0,-.10+.0,w=1.10,a=E('reports',0,-.4),z=.008);s.pin(0,.36,E('reports',0,-.2),z=.008);k=(12+5)%7;j=(12+5)//7;cx=(130+k*150-580)/1160*1.10;cy=-.10+(520-(310+j*118+52))/1160*1.10
    s.put(P.ring(190,170,RED,13,2),cx,cy,w=.17,a=E('12,',0,-.1),b=E('12,',0,.5),ink=True,how='r',z=.016);s.put(P.page(560,250,((280,36,'reported',T_,76,INK,'ma'),(280,128,'and repaired',T_,76,INK,'ma')),seed=31,tone=(248,236,176)),cx+.25,cy-.15,w=.30,rot=.05,a=E('same',0,-.35),z=.0165);s.cal=(cx,cy)
    return s
def _hh(x,y): from bricks import _h as h;return h(x,y,3)
def shot_b(s,t):
    cx,cy=s.cal;q=at('b1','click.');r=at('b1','tells',0,-.35);u=S_('b4',-.3);v=S_('b5',-.3);w=S_('b7',-.3)
    s.glow.data.energy=6 if t<r else 0;s.lamp.data.energy=46 if r<=t<u or v<=t<w else 14
    if t<r: s.pic.data.energy=16;path(t,(-1,(OX,-.02,1.55,.40,.10),'s',38),(q-.5,(OX,-.02,.80,.10,.03),'s',38),(r,(OX,-.034,.40,.0,.0),'s',38))
    elif t<u: path(t,(r,(-.29,.09,.80,-.05,-.62),'d',38),(at('b1','server',1,-.5),(-.28,.08,.76,.0,-.55),'d',38),(at('b1','server',1,.2),(.05,.0,1.14,.05,-.55),'d',38),(u,(.05,.0,1.08,.0,-.48),'d',38))
    elif t<v: s.pic.data.energy=34;path(t,(u,(-.81,.23,1.45,-.12,-.05),'b',38),(at('b4','with',0,.3),(-.78,.20,1.35,-.05,-.03),'b',38),(at('b4','interested',0,.5),(-.02,.14,2.35,.05,-.04),'b',38),(at('b4','would'),(.55,.18,1.30,.06,-.03),'b',38),(v,(.55,.16,1.20,.03,-.02),'b',38))
    elif t<w: path(t,(v,(.0,.0,1.30,.02,-.55),'d',38),(at('b5','already'),(.0,-.04,1.14,.0,-.44),'d',38),(w,(.0,-.05,1.06,.0,-.40),'d',38))
    else: s.pic.data.energy=34;path(t,(w,(-.92,.27,1.10,-.12,.03),'b',38),(at('b7','owner',0,-.1),(-.93,.24,1.02,-.05,.02),'b',38),(at('b7','reports',0,-.1),(-.05,-.02,1.62,.06,.02),'b',38),(at('b7','12,',0,-.2),(cx*.5,cy*.6,1.12,.08,.0),'b',38),(at('b7','same',0,-.4),(cx+.10,cy-.03,.80,.04,.0),'b',38),(S_('b8'),(cx+.12,cy-.05,.72,.02,.0),'b',38))
# ----------------------------------------------------------------
def setup(): return globals()['make_'+SEC]()
def act(c,t): c.act(t)
def shot(c,t):
    globals()['shot_'+SEC](c,t);showlamp(c,S.sc.camera.location.z<DZ+.95 and S.sc.camera.location.x>-1.9 and S.sc.camera.rotation_quaternion.to_euler().x<1.1)
if __name__=='__main__': SEC=sys.argv.pop(2) if sys.argv[1]!='frames' else sys.argv.pop();main(setup,act,shot,END[SEC])
