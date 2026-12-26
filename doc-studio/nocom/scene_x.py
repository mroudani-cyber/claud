"""more explanations in the office.  m: what the program saved (i2)  n: the limit (i4)  j: two sides  p: Randar on television, the years, a tape (k1 k4 k5)  l: chapters and distance (l1 l2)"""
from scene_w import *
import scene_w as W_
from cues import _J
def _st(*a,**k): return P.stroke(*a,**k)
_st.__name__='stk';STK=P.once(_st)
SEC='j';OX=-.08                                                              # the middle of the glass
def scr(s,col,**k): s.put(P.flat(col,50,38),OX,.005,w=.51,shine=k.pop('shine',.8),z=.0004,**k)
def make_m():
    s=Set();s.at='d';A=lambda w,n=0,d=0.:at('i2',w,n,d);a0=S_('i2',-.2)
    s.put(P.page(900,1040,((70,60,'WHAT THE PROGRAM SAVED',SN,60,INK,'la'),('line',(70,146,830,146),INK,5),('pic','tnt_top+tnt_side',770,925,170,-8)),seed=11),-.44,-.02,w=.60,rot=.03,a=a0)
    k0=len(s.it);s.put(P.page(1000,300,((0,0,' ',T_,20,INK,'la'),),seed=14,tone=(248,236,176)),-.44,-.10,w=.52,rot=.05,a=A('people',0,-.2),z=.012,curl=.2)
    s.put(P.word('it can see the future',HD,92,BLUE),-.44,-.10,w=.42,rot=.05,a=A('said'),b=A('future.',0,.1),ink=True,z=.0165);s.put(P.line(900,70,((10,40),(300,28),(620,44),(890,22)),RED,17,3),-.44,-.10,w=.45,rot=.05,a=A('corrected',0,-.1),b=A('corrected',0,.35),ink=True,z=.0168)
    for q in s.it[k0:]: q['out']=A('program',0,.30);q['fly']=1
    R=[('a player arrives',0),('a player arrives',.45),('a player arrives',.8),('block placed: TNT',A('blocks.')-A('arrivals')),('block placed: TNT',A('blocks.')-A('arrivals')+.35),('block placed: TNT',A('blocks.')-A('arrivals')+.7)]
    for i,(q,d) in enumerate(R): s.put(P.word(q,T_,56,INK),-.45,.155-i*.082,w=.40 if i<3 else .425,rot=.03,a=A('arrivals',0,-.1)+d,b=A('arrivals',0,.25)+d,ink=True,z=.004)
    G=[('line',(300,330,700,330),INK,8),('line',(700,330,700,700),INK,8),('line',(700,700,300,700),INK,8),('line',(300,700,300,330),INK,8),('line',(440,330,440,520),INK,6),('line',(300,520,440,520),INK,6)]
    s.put(P.page(1000,1040,((70,60,'THE BASE, FROM ABOVE',SN,60,INK,'la'),*G,('pic','barrel_top+barrel_side',372,428,110,5,False),('pic','crafting_table_top+crafting_table_side',560,560,130,-6,False)),seed=12,tone=(243,239,228)),.24,-.02,w=.66,rot=-.035,a=a0+.35,z=.003);X=lambda x,y:(.24+(x-500)/1000*.66,-.02-(y-520)/1000*.66)
    import random as r_;r=r_.Random(4)
    for i in range(3): x,y=X((150,860,820)[i],(840,860,220)[i]);s.put(STK([(20,20),(24,22)],26,BLUE,(48,44),seed=i),x,y,w=.030,a=A('arrivals',0,-.05+.4*i),b=A('arrivals',0,.1+.4*i),ink=True,z=.0075)
    for i in range(16): q=i/16*4;k=int(q);f=q-k;x,y=X(*[(300+400*f,330),(700,330+370*f),(700-400*f,700),(300,700-370*f)][k]);s.put(P.line(60,60,((10,10),(50,50),(30,30),(50,10),(10,50)),RED,9,i),x,y,w=.034,a=A('blocks.',0,.05*i),b=A('blocks.',0,.05*i+.15),ink=True,z=.0076)
    x,y=X(500,515);s.put(P.ring(760,680,RED,15,7),x,y,w=.42,a=A('person',0,.0),b=A('person',0,.9),ink=True,how='r',z=.0085);s.put(P.word('an attack',HD,110,RED),x+.03,y-.255,w=.27,rot=.03,a=A('understood',0,-.15),b=A('understood',0,.45),ink=True,z=.0086);return s
def shot_m(s,t):
    A=lambda w,n=0,d=0.:at('i2',w,n,d);t0=S_('i2',-.3);s.lamp.data.energy=46
    path(t,(t0,(-.06,.0,1.36,.10,-.42),'d',38),(A('said'),(-.24,-.04,1.02,.02,-.42),'d',38),(A('that.',0,.2),(-.34,-.05,.86,-.02,-.44),'d',38),(A('arrivals',0,.4),(-.40,.02,.78,-.06,-.45),'d',38),(A('blocks.',0,.1),(-.36,-.02,.74,-.02,-.42),'d',38),(A('person',0,-.2),(.20,-.02,.92,.06,-.40),'d',38),(S_('i3'),(.24,-.05,.76,.02,-.30),'d',38))
def make_n():
    s=Set();s.at='b';A=lambda w,n=0,d=0.:at('i4',w,n,d);s.put(P.page(1500,1500,((90,80,'MESSAGES PER SECOND',SN,84,INK,'la'),('line',(300,250,300,1390),INK,7),('line',(300,1390,1400,1390),INK,7),(850,1405,'ordinary mining',T_,58,INK,'ma')),seed=21),0,-.02,w=1.60,a=-1);s.pin(-.7,.72,-1);s.pin(.7,.72,-1)
    b=STK([(20+13*i,(20,560)[i%2]) for i in range(41)],13,BLUE,(560,580),seed=6);Y=lambda y:-.02+(750-y)/1500*1.60;s.put(b,(850-750)/1500*1.60,Y(1080),w=.60,a=S_('i4',.2),b=S_('i4',1.4),ink=True,z=.004)
    s.bar=s.put(P.page(1500,120,((750,12,'LIMIT',SN,78,(240,234,216),'ma'),),tone=(168,34,28),seed=3),.06,Y(360),w=1.34,a=-1,z=.012,curl=.12);s.Y=Y
    s.put(P.word('kicked',HD,150,RED),.60,Y(1010),w=.36,rot=.10,a=A('kicked,'if any(w[0]=='kicked,' for w in _J['i4']['w']) else 'kicked',0,-.1),b=A('kicked',0,.35),ink=True,z=.0082);return s
def shot_n(s,t):
    A=lambda w,n=0,d=0.:at('i4',w,n,d);q=smooth(seg(t,A('lowers',0,-.1),A('far',0,.2)));r=back(seg(t,A('raise',0,-.25),A('raise',0,.45)),1.1);y=lerp(s.Y(360),s.Y(1230),q);y=lerp(y,s.Y(640),r) if t>A('raise',0,-.25) else y
    s.bar['o'].location.y=y;s.bar['o'].rotation_euler.z=.012*math.sin(t*3)*(1-q)+.02*q*(1-r);s.pic.data.energy=34
    path(t,(S_('i4',-.3),(-.05,.12,2.35,-.14,-.02),'b',38),(A('far',0,.1),(.06,-.28,2.05,.05,-.05),'b',38),(A('kicked'),(.16,-.40,1.60,.10,-.06),'b',38),(A('raise',0,-.2),(.16,-.36,1.60,.08,-.05),'b',38),(S_('i5'),(.05,-.12,2.15,.02,.0),'b',38))
def make_j():
    s=Set();s.at='b';A=lambda w,n=0,d=0.:at('j1',w,n,d);B=lambda w,n=0,d=0.:at('j2',w,n,d)
    s.put(P.photo('nc_leijurv','leijurv'),-1.28,.40,w=.40,rot=-.05,a=-1);s.pin(-1.28,.60,-1);s.put(P.photo('nc_Babbaj','Babbaj'),-1.30,-.22,w=.40,rot=.04,a=-1);s.pin(-1.30,-.02,-1)
    s.put(P.page(1200,1500,((90,80,'THE MAKERS',SN,110,INK,'la'),('line',(90,230,1110,230),INK,5)),seed=31),-.58,.0,w=.92,rot=.012,a=-1);s.pin(-.58,.53,-1)
    s.put(P.word('"no rules"'.replace('"',''),HD,130,BLUE),-.68,.26,w=.52,a=A('no',0,-.1),b=A('rules,' if any('rules,' in w[0] for w in _J['j1']['w']) else 'rules',0,.2),ink=True,z=.005);s.put(P.word('every question\nwas answered',HD,110,BLUE),-.60,-.02,w=.68,a=A('answered',0,-.1),b=A('answered',0,1.1),ink=True,z=.005)
    s.put(P.word('2024: all data released',T_,90,INK),-.60,-.34,w=.66,a=A('2024',0,-.1),b=A('data.',0,-.2),ink=True,z=.012)
    s.put(P.photo('nc_FitMC','FitMC'),1.30,.40,w=.40,rot=.05,a=S_('j2',-.3));s.pin(1.30,.60,S_('j2',-.05));s.put(P.unknown(),1.28,-.22,w=.40,rot=-.04,a=B('Most',0,-.2));s.pin(1.28,-.02,B('Most',0,.05))
    s.put(P.page(1200,1500,((90,80,'THE PLAYERS',SN,110,INK,'la'),('line',(90,230,1110,230),INK,5),('pic','item/ender_eye',960,1290,220,8)),seed=32,tone=(243,239,228)),.56,.0,w=.92,rot=-.014,a=S_('j2',.1));s.pin(.56,.53,S_('j2',.35))
    H=[w[0] for w in _J['j2']['w']];k=next(w for w in H if 'hundred' in w or '300' in w)
    s.put(P.word('300 000',HD,190,RED),.52,.22,w=.70,a=B('number',0,-.3),b=B('number',0,.7),ink=True,z=.005);s.put(P.word('tracked, or more',T_,90,INK),.54,.06,w=.60,a=B(k,0,.5),b=B(k,0,1.2),ink=True,z=.005);s.put(P.word('most did not know',HD,110,RED),.54,-.24,w=.74,a=B('Most',0,.0),b=B('know',0,.2),ink=True,z=.005);s.put(P.line(760,50,((10,30),(400,18),(750,34)),RED,14,8),.54,-.33,w=.72,a=B('hide',0,-.2),b=B('hide',0,.3),ink=True,z=.005)
    s.thread((-.13,.53),(.12,.53),S_('j2',.3),S_('j2',1.0),sag=.01);return s
def shot_j(s,t):
    A=lambda w,n=0,d=0.:at('j1',w,n,d);B=lambda w,n=0,d=0.:at('j2',w,n,d);s.pic.data.energy=36
    path(t,(-1,(-1.20,.30,1.10,-.22,.05),'b',38),(A('no',0,-.4),(-.74,.20,1.45,-.08,.0),'b',38),(A('released',0,-1.),(-.62,-.04,1.40,.02,-.05),'b',38),(A('data.',0,.1),(-.60,-.14,1.22,.05,-.04),'b',38),(S_('j2',1.2),(.62,.18,1.55,.10,.02),'b',38),(B('Most',0,-.3),(.58,.10,1.35,.04,.0),'b',38),(B('hide',0,-.4),(.66,-.12,1.45,.08,-.05),'b',38),(END['j'],(.0,.02,2.75,.02,.0),'b',38))
def make_p():
    s=Set();s.at='s';A=lambda w,n=0,d=0.:at('k1',w,n,d);k4=S_('k4',-.3);k5=S_('k5',-.3)
    scr(s,(112,158,222),a=-1,b=0);n0=len(s.it);[s.put(P.tex('stone',16),OX+i*.102,-.134,w=.102,a=-1,shine=.8,z=.0015) for i in range(-2,3)]
    s.put(P.tex('stone',16),OX,-.032,w=.102,a=-1,shine=1.,z=.002);s.brk=s.it[-1];s.crk=[s.put(P.tex('destroy_stage_%d'%q,16),OX,-.032,w=.102,a=.5+.22*i,shine=.35,z=.0025) for i,q in enumerate((1,3,5,7,9))] if (P.MC/'block/destroy_stage_9.png').exists() else []
    s.itm=s.put(P.tex('cobblestone',16),OX,-.032,w=.045,a=1.7,shine=1.1,z=.003);s.brk['out']=1.7
    for q in s.crk: q['out']=1.7
    s.put(P.game('RANDAR',12),OX,.10,w=.34,a=A('Ran',0,-.15),shine=1.6,z=.004)
    for q in s.it[n0:]: q['out']=q['out'] or k4
    s.scan=s.put(P.scan(),OX,.005,w=.51,a=-1,shine=.02,z=.006)
    s.at='d';s.put(P.photo('nc_n0pf0x','n0pf0x'),-.30,.02,w=.40,rot=.06,a=A('player',0,-.4));s.put(P.page(900,620,((70,60,'OCTOBER 2022',SN,92,INK,'la'),('line',(70,190,830,190),INK,5),(70,240,'a second way',T_,84,INK,'la'),(70,370,'to find a player',T_,84,INK,'la'),('pic','cobblestone',765,180,170,8)),seed=41),.20,.0,w=.58,rot=-.04,a=A('October',0,-1.) if A('October')>1. else -1,z=.002);n1=len(s.it)
    for q in s.it: q['out']=q['out'] if q['on']!='d' else k4
    D=lambda w,n=0,d=0.:at('k4',w,n,d);X=lambda y:-.80+(y-2010.8)/13.4*1.60;g=[('line',(110,300,3290,300),INK,8)]
    for y in range(2011,2025): x=1700+X(y)/1.72*3400;g+=[('line',(x,270,x,330),INK,6),(x,345,str(y),T_,58,INK,'ma')]
    s.put(P.page(3400,560,tuple(g)+((110,70,'TWO VERSIONS OF THE SAME GAME',SN,84,INK,'la'),),seed=42),.0,.06,w=1.72,a=k4,z=.004);Y0=.06-(300-280)/3400*1.72
    s.put(P.word('Mojang changes it',HD,80,BLUE),X(2017.0),.170,w=.30,a=D('2017',0,-.6),b=D('2017',0,.1),ink=True,z=.009);s.put(P.line(60,200,((30,10),(30,190)),BLUE,12),X(2017.5),.095,w=.034,a=D('2017',0,-.1),b=D('2017',0,.25),ink=True,how='y',z=.009)
    s.put(P.marker(620,84),(X(2017.5)+X(2023.6))/2,.048,w=X(2023.6)-X(2017.5),a=D('old',0,-.4),b=D('August'),ink=True,z=.0088);s.put(P.word('2b2t still open',HD,80,RED),(X(2017.5)+X(2023.6))/2+.02,.105,w=.28,a=D('old',0,-.2),b=D('old',0,.5),ink=True,z=.0092)
    s.put(P.line(60,200,((30,10),(30,190)),RED,12),X(2023.6),.055,w=.034,a=D('August',0,-.1),b=D('August',0,.3),ink=True,how='y',z=.0091);s.put(P.word('August 2023',T_,70,RED),X(2023.2),-.06,w=.22,a=D('August',0,.1),b=D('August',0,.7),ink=True,z=.009)
    s.at='s';s.put(P.flat((112,158,222),50,38),OX,.005,w=.51,a=k5,shine=.8,z=.0005)                       # the tape: an item falls in an old recording
    for i in range(-3,4):
        for j in range(2):
            if abs(i)<3: s.put(P.tex(('grass_block_side','dirt')[j],16),OX+i*.102,-.085-j*.102+(.0),w=.102 if j==0 else .102,a=k5,shine=1.,z=.0012-j*.0001)
    s.tap=s.put(P.tex('cobblestone',16),OX,.1,w=.05,a=k5,shine=1.1,z=.003);s.put(P.game('PLAY',7),OX-.16,.145,w=.10,a=k5,shine=1.5,z=.004);s.put(P.ring(200,190,RED,12,4),OX+.045,-.012,w=.13,a=at('k5','item'),b=at('k5','falling'),ink=True,how='r',z=.0075,shine=1.4);s.put(P.word('position',HD,80,RED),OX+.135,.075,w=.15,rot=.06,a=at('k5','position',0,-.3),b=at('k5','position',0,.3),ink=True,z=.0076,shine=1.4);return s
def shot_p(s,t):
    A=lambda w,n=0,d=0.:at('k1',w,n,d);D=lambda w,n=0,d=0.:at('k4',w,n,d);k4=S_('k4',-.3);k5=S_('k5',-.3);dk=A('player',0,-.6);r=A('Ran',0,-.5);tv=t<k5 and not(dk<=t<r) and t<k4;s.scan['o'].location.y=.005+.004*math.sin(t*9)
    u=t-1.7;o=s.itm['o'];y=max(-.060,-.032+.32*u-.95*u*u);o.location=(OX+.05*min(1,max(0,u/.52)),y+(.006*math.sin(t*3) if u>.55 else 0),.003);o.scale=(max(.15,abs(math.cos(t*2.2))),1,1)
    if t>k5: v=(t-k5)%3.4;y=max(-.012,.15-1.1*v*v);o=s.tap['o'];o.location=(OX+.045,y+(.004*math.sin(t*3) if y<=-.012 else 0),.003);o.scale=(max(.15,abs(math.cos(t*2.2))),1,1)
    s.glow.data.energy=7 if tv or t>=k5 else 0;s.lamp.data.energy=14 if tv or t>=k5 else 46;s.pic.data.energy=10
    if t<dk: path(t,(-1,(OX,-.02,1.25,-.35,.12),'s',38),(dk,(OX,-.02,.86,-.12,.05),'s',38))
    elif t<r: path(t,(dk,(-.10,.0,1.15,.06,-.50),'d',38),(r,(-.06,.0,1.0,.0,-.44),'d',38))
    elif t<k4: path(t,(r,(OX,.0,.95,.15,.04),'s',38),(S_('k2'),(OX,-.05,.50,.0,.0),'s',38))
    elif t<k5: path(t,(k4,(.0,.06,1.75,-.05,-.40),'d',38),(D('2017',0,.2),(X_(2017.2),.08,.86,-.04,-.42),'d',38),(D('old',0,.2),(X_(2019),.07,.90,.0,-.40),'d',38),(D('August',0,.4),(X_(2022.2),.04,.90,.05,-.40),'d',38),(k5,(X_(2021.5),.05,1.12,.02,-.36),'d',38))
    else: path(t,(k5,(OX,.0,1.45,.42,.14),'s',38),(at('k5','item'),(OX,.0,.95,.10,.05),'s',38),(END['k'],(OX+.02,.01,.74,.02,.02),'s',38))
def make_q():
    s=Set();s.at='d';A=lambda w,n=0,d=0.:at('e7',w,n,d);a0=S_('e7',-.3)
    s.put(P.page(1800,1160,((80,60,'ONE PLAYER, SEEN FROM ABOVE',SN,64,INK,'la'),('pic','item/leather_boots',1010,740,170,-9),('line',(80,900,1720,900),INK,9),(1710,920,'highway',T_,50,INK,'ra')),seed=61),.0,.0,w=1.28,a=a0,curl=.25);X=lambda x,y:(-.64+x/1800*1.28,.4124-y/1800*1.28)
    p=[(20,560),(300,560),(420,520),(470,400),(560,330),(640,190),(760,150),(840,90)];s.put(P.line(900,600,tuple(p),BLUE,12,4),*X(200+450,340+300),w=.64,a=a0+.35,b=A('place,',0,-.1),ink=True,z=.004)
    import random as r_;r=r_.Random(6);cx,cy=1040,430
    for i in range(26): x,y=X(cx+r.gauss(0,58),cy+r.gauss(0,46));b=A('Ninety',0,.35)+i*(A('program')-A('Ninety')-.3)/26;s.put(STK([(20,20),(24,22)],24,BLUE,(48,44),seed=i),x,y,w=.022,a=b,b=b+.1,ink=True,z=.0045)
    s.put(P.word('90 minutes',HD,120,RED),*X(1390,215),w=.30,a=A('Ninety',0,-.05),b=A('minutes',0,.35),ink=True,z=.0046);s.put(P.ring(520,440,RED,14,4),*X(cx,cy),w=.36,a=A('calls',0,-.1),b=A('base',0,.0),ink=True,how='r',z=.005);s.put(P.word('base',HD,190,RED),*X(1430,640),w=.26,rot=.07,a=A('base',0,-.1),b=A('base',0,.35),ink=True,z=.0052);return s
def shot_q(s,t):
    A=lambda w,n=0,d=0.:at('e7',w,n,d);s.lamp.data.energy=46;path(t,(S_('e7',-.3),(-.18,-.06,.98,-.12,-.5),'d',38),(A('program',0,-.2),(.15,.06,.90,.03,-.44),'d',38),(END['e'],(.17,.04,.84,.04,-.38),'d',38))
X_=lambda y:-.80+(y-2010.8)/13.4*1.60
def make_l():
    s=Set();s.at='d';A=lambda w,n=0,d=0.:at('l1',w,n,d);B=lambda w,n=0,d=0.:at('l2',w,n,d);l2=S_('l2',-.35)
    G=('Signs','NBT','Highway data','Player stats','Memes to cover up the exploit','List of all bases that fell due to this','Interesting human psychology things')
    s.put(P.page(1500,1180,((90,70,'More stuff to write about',T_,84,INK,'la'),('line',(90,190,1410,190),INK,4),*[(130,240+i*124,'TODO   '+q if 0 else q,T_,62,INK,'la') for i,q in enumerate(G)],('pic','item/oak_sign',1010,320,200,7),('pic','item/name_tag',1080,560,180,-8)),seed=51),-.02,.0,w=1.16,rot=.02,a=-1)
    s.put(P.marker(1700,110),-.06,.0-(240+6*124+30-590)/1500*1.16,w=.98,rot=.02,a=A('people',0,-.8),b=A('people',0,.4),ink=True,z=.004)
    for q in s.it: q['out']=l2
    import random as r_;r=r_.Random(9);R=lambda b:(.18+.19*(math.log10(b)-3.2)/1.8 if b<1e5 else .37+.22*(math.log10(b)-5)) if b>1e3 else .1
    s.put(P.page(2000,1500,((80,60,'BASES, BY DISTANCE FROM THE CENTER',SN,70,INK,'la'),(1920,1400,'not to scale',T_,48,INK,'ra'),('pic','item/compass_00',250,1290,210,-7)),seed=52,tone=(236,229,212)),.0,.0,w=1.30,a=l2);C=(-.16,-.05)
    def dots(N,r0,r1,pw,seed,col,size=9):
        r=r_.Random(seed);L=[]
        for _ in range(N): a=r.uniform(-.62,.62)+(PI if 0 else 0);q=r0+(r1-r0)*r.random()**pw;L.append((q,a))
        W,H_=1900,1360;Q=[(W/2+(q*math.cos(a)+C[0]-.05)*1600*.92,H_/2-(q*math.sin(a)+C[1]+.0)*1600*.92) for q,a in L];Q=[p for p in Q if 40<p[0]<W-40 and 130<p[1]<H_-90];return P.dots(W,H_,Q,size,col)
    O=(C[0]-.22,C[1]);
    def arc(rad,seed): n=30;return STK([(30+0,30+0)],1,RED,(8,8))
    def ringpart(rad,col,wd,seed):                                             # an arc on the paper, drawn by hand
        n=40;pts=[(rad*math.cos(-.55+1.10*i/n),rad*math.sin(-.55+1.10*i/n)) for i in range(n+1)];x0,x1=min(p[0] for p in pts),max(p[0] for p in pts);y0=min(p[1] for p in pts);y1=max(p[1] for p in pts);w=x1-x0;h=y1-y0;k=1600;pad=20
        return STK([((p[0]-x0)*k+pad,(y1-p[1])*k+pad) for p in pts],wd,col,(int(w*k)+2*pad,int(h*k)+2*pad),seed=seed),O[0]+(x0+x1)/2,O[1]+(y0+y1)/2,(int(w*k)+2*pad)/k
    s.put(STK([(20,20),(26,24)],30,INK,(52,48)),*O,w=.034,a=l2+.4,b=l2+.5,ink=True,z=.004);s.put(P.word('center',T_,60,INK),O[0]-.01,O[1]-.05,w=.12,a=l2+.4,b=l2+.8,ink=True,z=.004)
    def cloud(N,r0,r1,pw,a,b,seed,size):
        r=r_.Random(seed)
        for k in range(8):                                                    # in eight portions, from the ring outwards
            Q=[];lo,hi=(k/8)**pw*(r1-r0)+r0,((k+1)/8)**pw*(r1-r0)+r0
            for _ in range(N//8): q=r.uniform(lo,hi);u=r.uniform(-.53,.53);Q.append((800+q*math.cos(u)*1600-160,560-q*math.sin(u)*1600))
            s.put(P.dots(1600+320,1120,[p for p in Q if 10<p[0]<1900 and 10<p[1]<1110],size,INK),O[0]+(960-640)/1600,O[1],w=1.2,a=a+(b-a)*k/8,b=a+(b-a)*k/8+.01,ink=True,z=.0042)
    cloud(56,.07,.42,1.,l2+.5,l2+1.6,1,5);f=B('hundred') ;m=B('million') if any('million' in w[0].lower() for w in _J['l2']['w']) else B('one',1)
    for rad,q,txt,sd in((.44,f,'100 000',3),(.80,m,'1 000 000',5)):
        i,x,y,w=ringpart(rad,RED,13,sd);s.put(i,x,y,w=w,a=q-.35,b=q+.35,ink=True,how='y',z=.005);s.put(P.word(txt,HD,90,RED),O[0]+rad*math.cos(.55)-.02,O[1]+rad*math.sin(.55)+(.035 if rad<.6 else .02),w=.20 if rad<.6 else .24,a=q,b=q+.5,ink=True,z=.0051)
    cloud(220,.448,.62,2.4,f+.15,f+1.0,2,6);cloud(260,.808,.93,2.2,m+.15,m+1.0,3,6);return s
def shot_l(s,t):
    A=lambda w,n=0,d=0.:at('l1',w,n,d);l2=S_('l2',-.35);s.lamp.data.energy=46
    if t<l2: path(t,(-1,(-.12,.16,1.05,-.10,-.52),'d',38),(A('chapters',0,.6),(-.12,.02,.98,-.02,-.46),'d',38),(A('people',0,.3),(-.06,-.20,.94,.03,-.44),'d',38))
    else: path(t,(l2,(-.30,-.02,.95,-.08,-.42),'d',38),(at('l2','hundred',0,.3),(-.02,-.02,1.02,.0,-.42),'d',38),(S_('l3'),(.22,-.02,1.05,.06,-.34),'d',38))
def setup(): return globals()['make_'+SEC]()
def shot(c,t): W_.shot_x=globals()['shot_'+SEC];W_.SEC='x';W_.shot(c,t)
if __name__=='__main__':
    SEC=sys.argv.pop(2) if sys.argv[1]!='frames' else sys.argv.pop();main(setup,act,shot,END[dict(m='i',n='i',p='k',q='e').get(SEC,SEC)])
