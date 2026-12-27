from desk import *
STYLE=dict(cf='playfair-display-700.ttf',cz=68,len=20)
MUSIC=('Dreamy_Flashback',8,1.1)
def story(e,T):
    a=T.at;Y=PR.TYPE;V=variants(e,6);M=meadow(5,flat=17);SUN=dict(sun=(.45,.6,.65))
    M.fill((44,20,38),(46,20,62),'gravel')
    house(M,34,21,34,9,8,4);house(M,50,21,33,7,7,4,wall='birch_planks',beam='birch',roof='dark_oak_planks');[M.torch(x,21,z,13) for x,z in((43,40),(47,40),(43,47),(47,47))]
    def dad(t,d,G): return dict(w=M,look='day',cam=(lerp((47.6,23.0,57.2),(46.6,22.7,55.4),ss(0,1,t/d)),(45.6,22.1,50),46),ents=[walkp(e,V[5],(44.9,21,48.6+t*.55),G,4),walkp(e,V[1],(46.5,21,48.9+t*.55),G*1.2,-6,size=.62)],shad=45,over=SUN)
    D=Desk(e,'dark_wooden_planks',.64);k=a(2,'Other')-a(2);D.put('ph',doc(1000,1000,[(500,170,'Stuart Duncan',PR.HAND,104,PR.INK,'mm'),(500,300,'online: AutismFather',Y,58,PR.INK,'mm'),('pic','item/writable_book',500,640,360,-8)],2),-.05,-.85,3.0,-3,.1,'drop')
    b=a(2,'bullied')-a(2)
    def alone(t,d,G):
        E=[idle(e,V[1],(45.5,21,51.4),G,yaw=0,size=.62,head=(26,0))]
        for i,(x,z,y) in enumerate(((43.9,50.4,66),(47.2,50.3,-62),(44.2,48.6,24),(47.0,48.5,-26))): g=(int(t*2)+i)%3==0;E.append(idle(e,V[(i+2)%5 if (i+2)%5!=1 else 0],(x,21,z),G,yaw=y,arms=(-80-14*math.sin(t*9+i),4) if g else (8,-8),head=(12,8*math.sin(t*5+i)),ph=i))
        return dict(w=M,look='dusk',cam=(lerp((45.5,23.9,58.6),(45.5,22.7,55.4),ss(0,1,t/d)),(45.5,21.9,50),46),ents=E,shad=45)
    desk=D.shot([(0,0,-.7,4.6,20,4),(4,0,-.6,4.2,18,0)])
    D3=Desk(e,'dark_wooden_planks',.64);r=np.random.default_rng(2);D3.put('ac',doc(1000,560,[(500,190,'Autcraft',PR.SANS,170,PR.INK,'mm'),(500,350,'opened June 2013',Y,62,(90,84,78),'mm')],1),0,-1.0,3.4,-2,.1,'drop').put('gr',PR.cut('grass_block_top+grass_block_side',300,12),1.45,-1.75,.95,0,.55,'drop',sh=0);k3=a(3,'He')-a(3)
    for j,(wd,xs) in enumerate((('them',(-1.3,-.72)),('families',(-.1,.46,1.02)),('friends',(-1.0,-.42,.16,.74)))):                      # the people he says, as they are said
        for i,x in enumerate(xs): f=PR.paper(170,170,(246,243,235),1);f.paste(Image.fromarray(e.ei[e.ent[V[(i*3+j*2+1)%len(V)]]]).crop((8,8,16,16)).convert('RGB').resize((134,134),0),(18,18));D3.put(f'pp{j}{i}',f,x+.12,.28 if j<2 else .88,.5,((i*31+j*17)%13)-6,a(3,wd)-a(3)-.1+i*.12,'drop')
    for i in range(26): D3.put(f'ev{i}',envelope(i),r.uniform(-1.35,1.35),-.95+(i%9)*.42+r.uniform(-.15,.15),1.55,r.uniform(-28,28),k3+.1+i*.10,'drop')
    mail=D3.shot([(0,0,-.5,4.6,20,-3),(k3-.1,0,-.4,4.7,20,0),(k3+2.6,0,.1,5.4,20,4)])
    GV=['diamond','bread','diamond_pickaxe','cake','iron_sword','apple'];GV=[g for g in GV if (MC/f'item/{g}.png').exists()]
    def give(t,d,G):
        E=[idle(e,V[1],(45.5,21,52.2),G,yaw=0,size=.62,head=(-8,18*math.sin(t*1.4)),arms=(-20-60*ss(1.6,2.2,t),-20-60*ss(1.6,2.2,t)))];k=T.at(4,'start')-T.at(4)-.3
        for i,(x,z,y) in enumerate(((43.7,51.8,82),(47.4,51.8,-82),(43.6,49.6,42),(47.4,49.6,-42),(45.5,48.7,0))):
            u=ss(.1+i*.12,1.3+i*.12,t);o=np.array([x+(x-45.5)*1.3*(1-u),21,z-2.2*(1-u)]);h=ss(k+i*.22,k+.4+i*.22,t);E.append(walkp(e,V[(i*2)%6 if (i*2)%6!=1 else 3],o,G,y,v=1-u) if u<1 else idle(e,V[(i*2)%6 if (i*2)%6!=1 else 3],o,G,yaw=y,arms=(-75*h,-6),ph=i))
            f=ss(k+.4+i*.22,k+1.0+i*.22,t)
            if h>.3: p=lerp((x+(45.5-x)*.30,22.25,z+(52.2-z)*.3),(45.5+(i-2)*.42,21.25,53.0),f);p=np.array(p)+np.array([0,.9*math.sin(math.pi*f),0]);E.append(item(e,GV[i%len(GV)],p,.55,yaw=G*50+i*60))
        return dict(w=M,look='day',cam=(lerp((45.5,24.0,60.2),(45.7,23.0,57.6),ss(0,1,t/d)),(45.5,21.9,51),46),ents=E,shad=45,over=SUN)
    N=meadow(7,n=100,flat=24,trees=60);r=np.random.default_rng(3);N.fill((48,20,20),(51,20,80),'gravel');N.fill((20,20,48),(80,20,51),'gravel');walls=['oak_planks','birch_planks','spruce_planks','cobblestone'];roofs=['spruce_planks','dark_oak_planks','oak_planks','bricks' if (MC/'block/bricks.png').exists() else 'spruce_planks']
    for i,(x,z) in enumerate(((36,34),(36,24),(55,34),(55,24),(26,38),(66,38),(36,55),(55,55),(26,55),(66,55),(26,28),(66,27))): house(N,x,21,z,7+2*(i%2),7,4,wall=walls[i%4],roof=roofs[(i+1)%4]);N.torch(x+3,21,z+9,13);N.torch(x-1,21,z+4,12)
    PL=[(46+r.uniform(0,7),30+i*1.7,i) for i in range(22)]
    def town(t,d,G): return dict(w=N,look='dusk',cam=(lerp((49.8,26,74),(49.8,33.5,80),ss(0,1,t/d)),lerp((49.8,23,52),(49.8,22.5,48),ss(0,1,t/d)),52),ents=[walkp(e,V[i%6],(x,21,z+((t*.9) if i%2 else -(t*.9))),G+i,0 if i%2 else 180,size=.62 if i%4==1 else 1.) for x,z,i in PL],shad=60)
    return [(0,dad),(a(2)-.05,desk,('page',.45)),(a(2,'Other')-.05,alone,('fade',.35)),(a(3)-.05,mail,('left',.25)),(a(4)-.05,give,('white',.4)),(a(5)-.05,town,('fade',.4))]
def NOTES(T): k=T.at(3,'seven');return [fnt(k-.1,T.at(4)-.1,None,240,'playfair-display-800.ttf',170,lambda t:['%d emails'%int(750*eo(k,k+1.6,t))]),fnt(T.at(5,'twenty')-.05,T.end-.2,None,250,'playfair-display-800.ttf',170,lambda t:[format(int(20000*eo(T.at(5,'twenty'),T.at(5,'twenty')+1.6,t)),',')+'+'])]
