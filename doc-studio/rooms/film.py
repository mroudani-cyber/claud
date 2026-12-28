"""film.py still OUT t… | make OUT [W]: the rooms nobody built, twenty seconds"""
import sys,os,json,math,subprocess as sp,numpy as np,cv2;from pathlib import Path;from PIL import Image,ImageDraw,ImageFont
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H)];import old
FPS=30;W,HH=1920,1080;D=json.load(open(H/'out/cut.json'));C=D['cue'];END=D['end'];MC=old.MC
# ---------- a person at a mouse
def mj(k): k=min(1,max(0,k));return k*k*k*(10-15*k+6*k*k)
def mouse(t,K):
    """K: (start, length, yaw, pitch): quick moves with a small overshoot and a correction; between them the hand is still"""
    y,p=K[0][2:]
    for (a,d,y1,p1) in K[1:]:
        if t<=a: break
        n=math.hypot(y1-y,p1-p);o=1+min(.05,.9/max(n,1));m=mj((t-a)/d);c=mj((t-a-d-.05)/.16);g=m*o-(o-1)*c;b=math.sin(math.pi*min(1,max(0,(t-a)/d)))*min(1.2,n*.03);y,p=y+(y1-y)*g,p+(p1-p)*g+b*(1 if y1>y else -1)*.5
    q=.15;return round(y/q)*q,round(p/q)*q                                                                                   # a mouse moves in steps
def walk(t,K):
    """K: (start, end, from, to) in a straight line at walking pace with the short push at the beginning; → place, way walked, is walking"""
    pos=np.array(K[0][2],float);w=0;on=0
    for a,b,p,q in K:
        p,q=np.array(p,float),np.array(q,float);d=np.linalg.norm(q-p)
        if t<a: break
        r=.18;u=min(t,b)-a;L=b-a;s=(u*u/(2*r) if u<r else u-r/2 if u<L-r else L-r-(max(0,L-u))**2/(2*r))/(L-r);pos=p+(q-p)*s;w+=d*s;on=min(1,u/r,(max(0,b-t))/r) if t<b else 0
    return pos,w,on
def view(g,t,W_,M,**k):
    p,w,on=walk(t,W_);y,q=mouse(t,M);s=w*.6*math.pi;b=on*.055;r=math.radians(y);e=p+np.array([math.cos(r),-math.sin(r),0])*math.sin(s)*b*.9+np.array([0,0,1.62-abs(math.cos(s))*b*1.2]);return g.shot(e,y,q+abs(math.cos(s-.2))*on*.35,t=t,bob=s*(on>0),**k)
# ---------- what the game draws over the picture
_G={}
def gui(n,box): 
    k=(n,box)
    if k not in _G: _G[k]=Image.open(MC/f'{n}.png').convert('RGBA').crop(box) if box else Image.open(MC/f'{n}.png').convert('RGBA')
    return _G[k]
ITEMS=[('item/iron_sword',0),('item/iron_axe',0),('item/iron_pickaxe',0),('block/dirt',42),('item/redstone',64),('block/cobblestone',8),('item/flint_and_steel',0),('item/compass_00',0),('item/iron_shovel',0)]
_f=None
def letters(s,c=(255,255,255)):
    global _f
    if _f is None: _f=np.asarray(Image.open(MC/'font/ascii.png').convert('RGBA'))[...,3]>0
    o=[]
    for ch in s:
        k=ord(ch);q=_f[(k//16)*8:(k//16)*8+8,(k%16)*8:(k%16)*8+8];x=np.where(q.any(0))[0];o.append(np.zeros((8,4),bool) if not len(x) else np.pad(q[:,:x[-1]+1],((0,0),(0,1))))
    a=np.concatenate(o,1);m=np.zeros((9,a.shape[1]+1,4),'u1');m[1:9,1:][a]=(*[v//4 for v in c],255);m[:8,:-1][a]=(*c,255);return Image.fromarray(m)
def icon(n,s=16):
    if n.startswith('block'):                                                          # a small block, seen from its corner, as in the bar
        k=('ic',n)
        if k not in _G:
            t=np.float32(np.asarray(Image.open(MC/f'{n}.png').convert('RGBA').crop((0,0,16,16)).resize((64,64),0)));o=np.zeros((64,64,4),'f4')
            for P,l in((((32,4),(60,18),(32,32),(4,18)),1.),(((4,18),(32,32),(32,60),(4,46)),.8),(((32,32),(60,18),(60,46),(32,60)),.6)): m=cv2.getPerspectiveTransform(np.float32([(0,0),(64,0),(64,64),(0,64)]),np.float32(P));q=cv2.warpPerspective(t,m,(64,64),flags=0);a=q[...,3:]>200;o=np.where(a,np.concatenate([q[...,:3]*l,q[...,3:]],2),o)
            _G[k]=Image.fromarray(o.astype('u1')).resize((16,16),Image.BOX)
        return _G[k]
    return gui(n,(0,0,16,16))
def hud(a,sel=3,z=2,bar=True):
    i=Image.fromarray(a).convert('RGBA');w,h=i.width//z+1,i.height//z;o=Image.new('RGBA',(w,h));x=w//2-91;o.paste(gui('gui/widgets',(0,0,182,22)),(x,h-22));q=gui('gui/widgets',(0,22,24,46));o.alpha_composite(q.crop((0,0,24,min(24,h-(h-23)))),(x-1+sel*20,h-23))
    for k,(n,c) in enumerate(ITEMS):
        o.alpha_composite(icon(n),(x+3+k*20,h-19))
        if c: s=letters(str(c));o.alpha_composite(s,(x+3+k*20+17-s.width+1,h-19+9))
    for k in range(10): o.alpha_composite(gui('gui/icons',(16,0,25,9)),(x+k*8,h-32));o.alpha_composite(gui('gui/icons',(52,0,61,9)),(x+k*8,h-32))
    o.alpha_composite(letters('Minecraft Alpha v1.2.0_02'),(2,2));o=o.resize((w*z,h*z),0).crop((0,0,i.width,i.height));i.alpha_composite(o);b=np.asarray(i.convert('RGB')).copy()
    if bar: cy,cx=b.shape[0]//2,b.shape[1]//2;m=np.zeros(b.shape[:2],bool);m[cy-1:cy+1,cx-9:cx+9]=1;m[cy-9:cy+9,cx-1:cx+1]=1;b[m]=255-b[m]
    return b
LOOT=[(1,'item/coal',37),(2,'block/cobblestone',64),(3,'block/cobblestone',64),(10,'item/iron_ingot',12),(11,'item/redstone',29),(13,'item/bread',0),(20,'block/oak_log',18),(22,'item/diamond',3),(24,'item/string',7)]
def inside(a,full,z=2):
    """the window of a chest"""
    a=(a*.28).astype('u1');i=Image.fromarray(a).convert('RGBA');p=Image.new('RGBA',(176,167));p.paste(gui('gui/container/generic_54',(0,0,176,71)),(0,0));p.paste(gui('gui/container/generic_54',(0,126,176,222)),(0,71));put=lambda s,x,y:p.alpha_composite(s,(x,y))
    f=lambda s:Image.fromarray(np.where(np.asarray(letters(s,(64,64,64)))[...,:1]==64,np.asarray(letters(s,(64,64,64))),0).astype('u1'));put(f('Chest'),8,6);put(f('Inventory'),8,74)
    def slot(n,c,x,y):
        put(icon(n),x,y)
        if c: s=letters(str(c));put(s,x+17-s.width+1,y+9)
    if full: [slot(n,c,8+k%9*18,18+k//9*18) for k,n,c in LOOT]
    [slot(n,c,8+k*18,143) for k,(n,c) in enumerate(ITEMS)];p=p.resize((176*z,167*z),0);i.alpha_composite(p,((i.width-p.width)//2,(i.height-p.height)//2));return np.asarray(i.convert('RGB'))
# ---------- the shots; every time is taken from the voice
S_={};RISE=1.0
def G(second=False):
    if second not in S_: S_[second]=old.Game()
    return S_[second]
c=C
A_=lambda t:view(G(),t,[(c['cutB']-.1-17.4/4.3,c['cutB']-.1,(10.2,40.6,12),(27.6,40.9,12))],[(0,0,58,-5),(.30,.46,87,-2),(1.75,.40,104,1),(2.5,.45,84,-4),(c['finds']-.62,.44,141,-3),(c['cutB']-.16,.34,215,-6)])
B_=lambda t:view(G(),t,[(c['rooms']-.6,c['rooms']+1.15,(32.45,21.6,12),(32.45,24.6,12))],[(0,0,-78,-9),(c['cutB']-.16,.36,-4,-7),(c['he']+.1,.5,-42,-14),(c['he']+.95,.6,16,-8)])
def CH(t): return view(G(),t,[(0,1,(32.7,24.3,12),(32.7,24.3,12))],[(0,0,-64,-25)])
def TO(t): return view(G(),t,[(0,1,(31.9,27.5,12),(31.9,27.5,12))],[(0,0,-49,-1)])
def BR(t): p=c['pointing'];return view(G(),t,[(p-1.5,p-.06,(39.0,52.5,12),(39.0,58.55,12))],[(0,0,1.5,-15),(p-.62,.24,-1.5,-36),(p-.24,.22,0,-4)])
def line_(k):
    """the red dashes from the end of the bridge to the door, lying in the world"""
    def f(g):
        o=[];a=59.35;b=80.;y=a+(b-a)*k;u=a
        while u<y: v=min(u+.62,y);old.quad(o,[(38.86,u,12.06),(39.14,u,12.06),(39.14,v,12.06),(38.86,v,12.06)],[(0,1),(1,1),(1,0),(0,0)],g.white,(1.,.13,.07));u+=1.05
        return np.array(o or [(0,)*9]*3,'f4')
    return f
def RI(t):
    """the eye leaves the player and climbs until the bridge and the house lie in one picture"""
    u=t-c['pointing'];k=mj(u/RISE);q=mj((u-.06)/(RISE-.06));e=np.array([39.,58.55+(71.3-58.55)*k,13.62+(37.4-13.62)*k**1.25+max(0,u-RISE)*.4]);a=G().shot(e,0,-4-86*q,t=t,held=False,far=62+260*k,extra=line_(mj((u-.30)/.75)));d=int(70*min(1,u/.18)**2);return a if d>=70 else drop(a,d)
def drop(a,d): h=hud(a,bar=False);m=np.abs(h.astype(int)-a).max(2)>0;m[:40]=0;o=a.copy();o[d:][m[:len(a)-d]]=h[:len(a)-d][m[:len(a)-d]];return o
def blur(f,t,q):
    """fast turns smear a little, as any recording does"""
    return f(t) if not q else np.mean([np.float32(f(t+(i-1.5)/4/FPS*.6)) for i in range(4)],0).astype('u1')
TWO=[(0,1,(32.45,24.6,12),(32.45,24.6,12))]
def side(t,second):
    """the same steps in both worlds, a breath apart, as two people do it"""
    u=t-(.13 if second else 0);o=c['diff']+.02;lid=mj((u-o)/.32);a=view(G(),u,[(0,.1,(32.45,24.6,12),(32.45,24.6,12)),(c['said']+.35,c['said']+.95,(32.45,24.6,12),(32.3,24.55,12))],[(0,0,-4,-7),(c['said']+.30,.50 if not second else .56,-70 if not second else -68,-27 if not second else -26)],lids={(30,24,12):lid} if u>o else None)
    return inside(a,not second) if u>o+.36 else hud(a)
def video(a,q=0):
    """what an upload of those days did to a picture: softer, colours at half size, a little more contrast"""
    a=np.float32(a)/255;a=a**.86;a=np.clip((a-.5)*1.07+.5,0,1);y=cv2.cvtColor(a,cv2.COLOR_RGB2YCrCb);h,w=y.shape[:2];l=cv2.resize(cv2.resize(y[...,0],(w*3//4,h*3//4),interpolation=cv2.INTER_AREA),(w,h),interpolation=cv2.INTER_LINEAR);l=l+(l-cv2.GaussianBlur(l,(0,0),1.6))*.55;k=cv2.resize(cv2.resize(y[...,1:],(w//4,h//4),interpolation=cv2.INTER_AREA),(w,h),interpolation=cv2.INTER_LINEAR);k=(k-.5)*1.10+.5;return np.clip(cv2.cvtColor(np.dstack([l,k]).astype('f4'),cv2.COLOR_YCrCb2RGB),0,1)
def game(t):
    """the recording at a moment, 854 by 480"""
    if t<c['cutB']: return hud(blur(A_,t,t>c['cutB']-.16))
    if t<c['chests']: return hud(blur(B_,t,t<c['cutB']+.14))
    if t<c['torches']: return hud(CH(t))
    if t<c['and']: return hud(TO(t))
    if t<c['pointing']-1e-6: return hud(BR(t))
    return RI(t)
F_={}
def write(o,s,x,y,size,font='oswald-600',a=1.,anchor='l',col=(1,1,1),track=0):
    k=(s,size,font,track)
    if k not in F_:
        f=ImageFont.truetype(str(H.parent/f'intro/assets/fonts/{font}.ttf'),size);w=sum(f.getlength(q)+track for q in s);b=f.getbbox(s);i=Image.new('L',(int(w)+8,b[3]-b[1]+8));d=ImageDraw.Draw(i);q=4.
        for ch in s: d.text((q,4-b[1]),ch,font=f,fill=255);q+=f.getlength(ch)+track
        F_[k]=np.asarray(i).astype('f4')/255
    m=F_[k]*a;h,w=m.shape;x=int(x-(w/2 if anchor=='m' else 0));y=int(y-h/2);o[y:y+h,x:x+w]=o[y:y+h,x:x+w]*(1-m[...,None])+np.float32(col)*m[...,None]
def fill(a): return cv2.resize(a,(W,HH),interpolation=cv2.INTER_CUBIC).clip(0,1)
def window(o,a,x,y,w):
    h=round(w*9/16);p=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA);x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+w),min(HH,y+h);o[y0:y1,x0:x1]=p[y0-y:y1-y,x0-x:x1-x]
def out(k): return 1-(1-min(1,max(0,k)))**4
def screen(o,a,label,pos,yaw,k=1.,tilt=0.,al=1.):
    """a picture standing in the dark: pos is its middle, one unit is half a frame height"""
    pw,ph=1280,860;p=np.zeros((ph,pw,4),'f4');p[:720,:,:3]=cv2.resize(a,(pw,720),interpolation=cv2.INTER_CUBIC).clip(0,1);p[:720,:,3]=1
    if al>0 and label:
        q=np.zeros((ph,pw,3),'f4');write(q,label,0,790,58,a=al);p[720:,:,:3]=1;p[720:,:,3]=q[720:,:,0]
    w=1.6;h=.9;cy,sy=math.cos(math.radians(yaw)),math.sin(math.radians(yaw));P=[]
    for x,y in((-w/2,h/2),(w/2,h/2),(w/2,h/2-ph/pw*w),(-w/2,h/2-ph/pw*w)): X,Z=x*cy,x*sy;X+=pos[0];Y=y+pos[1];Z+=pos[2];f=2.2;P.append((W/2+X/Z*f*HH/2,HH/2-Y/Z*f*HH/2))
    M=cv2.getPerspectiveTransform(np.float32([(0,0),(pw,0),(pw,ph),(0,ph)]),np.float32(P));p[...,:3]*=p[...,3:];q=cv2.warpPerspective(p,M,(W,HH),flags=cv2.INTER_LINEAR);o[:]=o*(1-q[...,3:])+q[...,:3]*k
Z0=2.2*.45                                                                                   # at this distance a picture fills the frame
def night(t):
    """the hill cut open; the torches come on one after another, all of them on the hit"""
    t0=c['dark'];h=c['title'];ON=[t0+.10+(h-t0-.10)*(i/6)**.92 for i in range(6)];n=sum(t>=q-1e-6 for q in ON)
    if t>=h-1e-6: n=8
    k=min(1,max(0,(t-t0)/(h-t0)));z=out((t-h)/2.6) if t>h else 0;e=np.array([37.4+1.9*k+.5*z,26.8+1.7*k,17.0+2.7*k+.45*z]);a=G().shot(e,-90,-25-6*k-.5*z,t=t,held=False,night=n);return np.clip((fill(video(a))**.86-.075)/.925,0,1)*(1 if n else 0)
def frame(t):
    if t<c['people']:
        o=fill(video(game(t)));write(o,'RECREATION',64,HH-66,26,track=3,a=.8);u=t-c['pointing']-RISE
        if u>-.12:
            g=min(1,max(0,(u+.12)/.14));z=HH/2/math.tan(math.radians(35))/(37.4+max(0,u)*.4-12);X=lambda x:W/2+(x-39)*z;Y=lambda y:HH/2-(y-71.3)*z;write(o,'THE BRIDGE',X(42.8),Y(56.5),46,a=g);write(o,'HIS HOUSE',X(42.8),Y(83),46,a=g*min(1,max(0,(t-c['house']+.05)/.12)))
    elif t<c['dark']:
        o=np.zeros((HH,W,3),'f4');s=c['then'];u=t-c['people'];k=out(u/.5)
        if 'p' not in S_: S_['p']=video(hud(B_(c['chests']-.02)))
        m=mj((t-s-.02)/.62);dr=min(.05,(t-s)*.012) if t>s else 0;z=Z0*(1+.45*k+.06*u);z+=(2.24-dr*2.4-z)*m;yw=-5*k+(-4)*m
        a=S_['p'] if t<c['said']+.2 else video(side(t,False));g=min(1,max(0,(t-s-.5)/.15));screen(o,a,'HIS WORLD',(-.90*m,.075*m,z),yw,al=g)
        n=mj((t-c['another']+.05)/.62)
        if n>0: screen(o,video(side(t,True)),"ANOTHER PLAYER'S WORLD",(.90+2.6*(1-n),.075,z),9+48*(1-n),al=1.)
        write(o,'RECREATION',64,HH-66,26,track=3,a=.8)
    else:
        o=night(t)
        if t>=c['title']-1e-6:
            u=t-c['title'];write(o,'THE ROOMS NOBODY BUILT',W/2,352,168,font='anton-400',anchor='m')
    if t>END-.35: o=o*max(0,(END-t-.03)/.32)
    n=np.random.default_rng(int(t*FPS)).normal(0,.010,(HH//2,W//2,1)).astype('f4');n=cv2.resize(n,(W,HH))[...,None];return (np.clip(o+n*(o.max()>.01),0,1)*255+.5).astype('u1')
if __name__=='__main__':
    m=sys.argv[1]
    if m=='still':
        L=[cv2.resize(frame(float(t)),(640,360),interpolation=cv2.INTER_AREA) for t in sys.argv[3:]]
        while len(L)%3: L.append(L[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(L[i:i+3]) for i in range(0,len(L),3)])[...,::-1])
    if m=='part':
        i,n=map(int,sys.argv[2:4]);i+=int(sys.argv[4]) if len(sys.argv)>4 else 0;O=H/'out/fr';O.mkdir(exist_ok=True)
        for k in range(i,round(END*FPS),n): cv2.imwrite(str(O/f'{k:05d}.jpg'),frame(k/FPS)[...,::-1],[1,96])
