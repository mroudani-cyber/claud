"""the Wifies one: which player did not load.  footage: the players' own recordings, as used in ../matchbox"""
from desk import *
STYLE=dict(cf='archivo-black-400.ttf',cz=58,len=20)
MUSIC=('SB_the-long-dark',62,1.2)
CL=H.parent/'matchbox/out/clips';_f={}
def fr(n,k):
    F=_f.setdefault(n,sorted((CL/n).iterdir()));return np.asarray(Image.open(F[int(clamp(k,0,1)*0+max(0,min(len(F)-1,k)))]).convert('RGB'),np.float32)
def crop(im,w,h,cx,cy,k):
    """w×h window on the picture; k = how much of its height is seen"""
    ih,iw=im.shape[:2];ch=ih*k;cw=ch*w/h;M=np.float32([[w/cw,0,w/2-cx*iw*w/cw],[0,h/ch,h/2-cy*ih*h/ch]]);return np.clip(cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,255)
def sharp(a): return np.clip(a+.7*(a-cv2.GaussianBlur(a,(0,0),3)),0,255)
XB=next(n for n in('crossbow_standby','crossbow','bow') if (MC/f'item/{n}.png').exists())
def bar(im,s,x,y,z=54): over(im,text([s],'archivo-black-400.ttf',z),x,y,1.)
def story(e,T):
    a=T.at;Y=PR.TYPE;e.etex('steve');S=studio(e);k1=a(1,'one')
    def three(t,d,G):                                                          # three players nobody can tell apart; the light picks one after the other
        u=ss(.25,a(1,'same')+.5,t);z=lerp(22.7,28.0,u)-.35*max(0,t-a(1,'same'));q=int(max(0,G-k1)/.42)%3 if G>k1 else -1;P=[(18.62,4,20),(20,4,19.7),(21.38,4,20)]
        E=[idle(e,'steve',p,G,yaw=(10,0,-10)[i],ph=i*2.1,lt=(1.,1.,0.) if q in(-1,i) else (.22,.22,0.),head=(0,0)) for i,p in enumerate(P)]
        return dict(w=S,look='studio',cam=((20+.9*(1-u),lerp(5.55,5.7,u),z),(20,lerp(5.35,4.62,u),20),46),ents=E,shad=16)
    D=Desk(e,'black_walnut_veneer_01',.68);kp=a(2,'Every')-a(2);kk=a(2,'and')-a(2)
    pr=lambda n,k,cap,cx=.5,z=1.: PR and _print(crop(fr(n,k),1040,760,cx,.45,z),cap)
    D.put('mu',pr('full',60,'Matchbox, season 2'),0,-1.15,3.7,-3).put('ru',doc(1000,470,[(60,150,'1 arrow per player',PR.HAND,72,PR.INK,'lm'),(60,300,'for the whole game',PR.HAND,72,PR.INK,'lm'),('pic','item/arrow',880,235,150,-12)],3),.1,1.2,3.3,2,kp,'slide:right')
    intro=D.shot([(0,0,-.95,4.5,20,3),(kp-.2,0,-.85,4.4,20,1),(kp+.7,.0,.1,4.75,20,-2)])
    kf=a(2,'fired')
    def duel(t,d,G):                                                           # round five: the shot, from the player it is aimed at
        im=np.zeros((HH,W,3),np.float32);im[250:1210]=crop(fr('duel',min(94,18+34*clamp((G-kf+1.3)/1.1,0,1) if G<kf-.2 else 64+(G-kf+.2)*26)),W,960,.655,.47,lerp(.98,.93,ss(0,1,t/d)))*1.2;return im
    l0=a(3,'left');l1=a(3,'loads');r0=a(3,'The',0,1);r1=a(3,'doesn')
    def ask(t,d,G): return crop(fr('full',30+t*24),W,HH,lerp(.40,.62,ss(0,1,t/d)),.44,.88)*1.15
    def split(t,d,G):                                                          # the same seconds, left player above, right player below
        im=np.zeros((HH,W,3),np.float32);h=600;q=eo(0,.4,G-r0+.15) if G>r0-.15 else 0;hh=h
        A=sharp(crop(fr('left',(82+(G-l1)*24)),W,h,.47,.66,lerp(.66,.58,ss(0,1,t/d))))*(1.45-.75*q);im[70:70+h]=A
        im[700:700+h]=sharp(crop(fr('right',(125+(G-l1)*24)),W,h,.53,.68,lerp(.66,.58,ss(0,1,(G-r0)/3))))*(.55+.85*q)
        bar(im,'LEFT',36,84)
        bar(im,'RIGHT',36,714)
        return im
    g0=a(4,'game')
    def end(t,d,G): return crop(fr('end',min(334,(258+(G-g0-.45)*24))),W,HH,.5,.44,lerp(.92,.80,ss(0,1,t/d)))*1.15
    kr=a(4,'standing')
    def who(t,d,G):                                                            # the player in the right corner, crossbow in hand, no name
        u=ss(0,1,t/d);return dict(w=S,look='studio',cam=(lerp((21.6,5.7,25.6),(20.5,5.65,23.3),u),lerp((20,4.75,20),(20,5.05,20),u),46),ents=[idle(e,'steve',(20,4,20),G,yaw=8,arms=(-52,-52)),item(e,XB,(20.0,4.98,20.62),.85,R=rot(0,8,90))],shad=14)
    B=Desk(e,'dark_wooden_planks',.6);k5=a(5,'every')-a(5);kv=a(5,'It')-a(5);ROW=[('hit',200,'Round 2',.5),('spark3',300,'Round 3',.5),('med4',60,'Round 4',.5),('duel',60,'Round 5',.62),('full',60,'Round 6',.5)]
    for i,(n,k,c,cx) in enumerate(ROW): B.put(f'r{i}',_print(crop(fr(n,k),640,560,cx,.42,.8),c,44),(-1.2,0,1.2,-.66,.66)[i],(-2.35,-2.4,-2.3,-1.12,-1.08)[i],1.16,(-5,2,5,-3,4)[i],.05+i*k5*.26,'drop')
    B.put('th',_print(np.asarray(Image.open(H.parent/'matchbox/out/send/Matchbox-thumbnail.jpg').convert('RGB').resize((1200,675),Image.LANCZOS),np.float32),'MC Case on YouTube',62),0,.62,3.25,-2,kv,'slide:down')
    last=B.shot([(0,0,-1.0,4.5,20,3),(kv-.1,0,-.95,4.4,20,1),(kv+.8,0,-.2,4.75,20,-1)])
    return [(0,three),(a(2)-.05,intro,('up',.3)),(a(2,'killer')-.1,duel,('tv',.4)),(a(3)-.05,ask,('fade',.3)),(a(3,'The')-.1,split,('blocks',.35)),(a(4)-.05,end,('black',.35)),(a(4,'And')-.05,who,('fade',.4)),(a(5)-.05,last,('left',.28))]
def _print(im,cap,z=50):
    h,w=im.shape[:2];m=22;o=PR.paper(w+2*m,h+m+96,(246,243,235),2);o.paste(Image.fromarray(np.clip(im*1.12,0,255).astype(np.uint8)),(m,m));ImageDraw.Draw(o).text((w/2+m,h+m+46),cap,font=font('permanent-marker-400.ttf',z),fill=(34,32,38),anchor='mm');return o
def NOTES(T): return [fnt(T.at(2,'killer')-.1,T.at(4,'And')-.05,None,HH-86,'archivo-black-400.ttf',30,'Footage: Matchbox players, Wifies')]
