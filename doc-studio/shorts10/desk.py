"""a desk seen by a camera: papers, photos, stickers, marker. x to the right, z towards us, in hands' widths; the table is y=0"""
from props import *
TX=PR.T;_t={}
def table(e,n='dark_wooden_planks',k=.62):
    if 'tb_'+n not in e.pics:
        i=np.asarray(Image.open(TX/f'{n}.jpg').convert('RGB').resize((1536,1536)),np.float32)*k;i=np.dstack([np.clip(i,0,255),np.full(i.shape[:2],255.)]).astype(np.uint8);e.pic('tb_'+n,Image.fromarray(i))
    return 'tb_'+n
def shade(e):
    if 'shd' not in e.pics: a=np.zeros((128,128,4),np.uint8);m=np.zeros((128,128),np.float32);m[18:110,18:110]=1;a[...,3]=(cv2.GaussianBlur(m,(0,0),7)*255);e.pic('shd',Image.fromarray(a))
class Desk:
    """put(name, picture, x, z, width, turn, when it arrives, how).  how: drop | slide:left/right/up | draw (a marker line grows) | none"""
    def __init__(s,e,tb='dark_wooden_planks',k=.62,lamp=((-2.5,7.5,-2.),(1.25,1.08,.86),13.)): s.e=e;s.t=table(e,tb,k);shade(e);s.I=[];s.w=World(3,3,3);s.w.box((1,-6,1),(1.02,-5.98,1.02),'stone');s.lp=lamp;s.x3=[]
    def put(s,n,im,x,z,w,r=0,t=-9,how='none',out=99,gain=1.,sh=.62):
        n=s.pn(n);s.e.pic(n,im);a=s.e.pics[n].size;s.I.append(dict(n=n,x=x,z=z,w=w,h=w*a[1]/a[0],r=r,t=t,how=how,out=out,g=gain,sh=sh));return s
    def pn(s,n): return f'{id(s)}_{n}'
    def pics(s,t):
        o=[(s.t,[[-9+6*i,0,-9+6*j+6] if 0 else p for p in([-9+6*i,0,-3+6*j],[-3+6*i,0,-3+6*j],[-3+6*i,0,-9+6*j],[-9+6*i,0,-9+6*j])],1.) for i in range(-1,4) for j in range(-1,4)];y=.012
        for k in s.I:
            if t<k['t'] or t>k['out']: continue
            u=t-k['t'];x,z,r,h,rv=k['x'],k['z'],k['r'],0.,2.;q=eo(0,.42,u,4)
            if k['how']=='drop': h=(1-ss(0,.26,u))*1.5;r+=(1-q)*9
            elif k['how'].startswith('slide'): d=dict(left=(-6,0),right=(6,0),up=(0,-7),down=(0,7))[k['how'][6:]];x+=d[0]*(1-q);z+=d[1]*(1-q);r+=(1-q)*14
            elif k['how']=='draw': rv=ss(0,.55,u)*1.02
            a=math.radians(r);c,sn=math.cos(a),math.sin(a);C=lambda f,yy,dx=0,dz=0:[[x+dx+(u_*c+v*sn)*f,yy,z+dz+(-u_*sn+v*c)*f] for u_,v in((-k['w']/2,k['h']/2),(k['w']/2,k['h']/2),(k['w']/2,-k['h']/2),(-k['w']/2,-k['h']/2))]
            if k['sh']: o.append(('shd',C(1.16+.25*h,y-.006,.05+.16*h,.07+.14*h),1.,k['sh']*(1-.45*min(1,h)),(0,0,0)))
            o.append((k['n'],C(1.,y+h),k['g'],1.,None,rv));y+=.012
        return o
    def shot(s,cam,focus=1.5,K=1.62,**kw):
        """cam: list of (time, look at x, look at z, height above it, lean, turn)"""
        def f(t,d,G):
            K_=cam;i=max(0,min(len(K_)-2,max([j for j,k in enumerate(K_) if k[0]<=t] or [0]))) if len(K_)>1 else 0;a,b=(K_[i],K_[i+1]) if len(K_)>1 else (K_[0],K_[0]);u=ss(a[0],b[0],t) if b[0]>a[0] else 0;p=[a[j]*(1-u)+b[j]*u for j in range(1,6)];x,z,h,l,tn=p;h*=K;z+=.085*h;l,tn=math.radians(l),math.radians(tn+.5*math.sin(G*.7));h=h*(1-.018*min(t,6)/6)
            eye=np.array([x+h*math.sin(l)*math.sin(tn),h*math.cos(l),z+h*math.sin(l)*math.cos(tn)]);v=dict(w=s.w,look='studio',cam=(eye,(x,0,z),46),pics=s.pics(t),lamp=((*s.lp[0],s.lp[2]),s.lp[1]),ents=[k for g in s.x3 for k in g(t,G)],focus=(h,focus),sway=.02,shad=10,sat=.98,ex=1.0,glow=.2);v.update(kw);return v
        return f
P_=PR;ph=lambda n,cap,**k:Image.open(PR.photo(('s_' if (PR.A/f'skin/s_{n}.png').exists() else '')+n,cap,**k))
def doc(w,h,items,seed=0,tone=(238,231,214),holes=False): return Image.open(PR.page(w,h,items,tone,seed,holes))
def mark(w,h,c=(255,214,60)):                                                  # real ink: it multiplies with the paper, so the words under it stay black (pictures named hl)
    i=np.asarray(Image.open(PR.marker(w,h,c)).convert('RGBA'),np.float32);a=i[...,3:]/255*.9;return Image.fromarray(np.dstack([255*(1-a)+i[...,:3]*a,np.where(i[...,3:]>4,255,0)]).astype(np.uint8))
def ringp(w,h,seed=1,c=PR.RED,t=9): return Image.open(PR.ring(w,h,c,t,seed))
def linep(w,h,p,seed=1,c=PR.RED,t=8,wig=2.5): return Image.open(PR.line(w,h,p,c,t,seed,wig))
def wrd(s,f=PR.HAND,z=80,c=PR.INK): return Image.open(PR.word(s,f,z,c,a='c'))
def still(e,q,w=900,h=1100,f=None,grade={}):
    """a photo print of a place in the game"""
    e.world(q['w']) if e.static==[] or e.cur is not q['w'] else None;L_=q.get('look','day');a,_=e.frame(q['cam'],L_,q.get('ents',()),q.get('pics',()),q.get('lights',()),0,q.get('shad',50.),q.get('over'));a=develop(a.astype(np.float32),None,grade,1).astype(np.uint8);r=h/w;hh=int(W*r);y=(HH-hh)//2 if hh<=HH else 0;a=a[max(0,y):y+min(HH,hh)];i=Image.fromarray(a).resize((w,h),Image.LANCZOS);i=f(i) if f else i;m=26;o=PR.paper(w+2*m,h+2*m,(246,243,235),1);o.paste(i,(m,m));return o

def meadow(seed=3,n=90,trees=50,flat=16,wt=None):
    M=World(n,50,n);h=hills(n,n,seed+14,20,9);x,z=np.mgrid[0:n,0:n];c=n//2;k=np.exp(-(((x-c)/flat)**2+((z-c)/flat)**2)**2);h=np.round(h*(1-k)+20*k).astype(int);land(M,h,water=wt,flowers=.03,seed=seed);r=np.random.default_rng(seed+6)
    for _ in range(trees):
        p,q=int(r.integers(4,n-4)),int(r.integers(4,n-4))
        if (p-c)**2+(q-c)**2>flat**2+20: M.tree(p,q,int(r.integers(5,8)),y=h[p,q]+1)
    s=M.b[c-13:c+14,:,c-13:c+18];s[np.isin(s,[M.id('tallgrass')])]=0;return M                              # flat at y 20: feet stand on 21
def envelope(seed=0):
    i=PR.paper(620,400,((238,232,216),(226,214,190),(214,222,230))[seed%3],seed);d=ImageDraw.Draw(i);c=(150,140,120,255);d.line((0,0,310,215,620,0),fill=c,width=4);d.line((0,400,235,165),fill=c,width=2);d.line((620,400,385,165),fill=c,width=2);return i
def usb():
    i=Image.new('RGBA',(700,240),(0,0,0,0));d=ImageDraw.Draw(i);d.rounded_rectangle((6,20,500,220),26,fill=(34,36,42,255));d.rounded_rectangle((20,32,486,120),18,fill=(48,51,58,255));d.rectangle((500,52,688,188),fill=(176,180,186,255));d.rectangle((500,52,688,92),fill=(206,210,214,255));[d.rectangle((560,y,606,y+34),fill=(60,62,66,255)) for y in(66,140)];d.ellipse((34,96,82,144),fill=(20,21,24,255));f=PR.paper(280,120,(240,236,224),4);ImageDraw.Draw(f).text((140,58),'old stuff',font=font('permanent-marker-400.ttf',46),fill=(30,34,60),anchor='mm');i.alpha_composite(f,(130,60));return i
def drive():
    i=Image.new('RGBA',(620,860),(0,0,0,0));d=ImageDraw.Draw(i);d.rounded_rectangle((4,4,616,856),30,fill=(120,124,130,255));d.rounded_rectangle((20,18,600,840),22,fill=(150,154,160,255));d.ellipse((60,60,560,560),fill=(196,200,206,255),outline=(96,100,106,255),width=6);d.ellipse((110,110,510,510),outline=(178,182,188,255),width=4);d.ellipse((250,250,370,370),fill=(110,114,120,255));d.line((520,700,330,420),fill=(70,74,80,255),width=26);d.ellipse((480,650,570,740),fill=(90,94,100,255));f=PR.paper(420,110,(240,236,224),4);ImageDraw.Draw(f).text((210,54),'hard drive',font=font('permanent-marker-400.ttf',52),fill=(30,34,60),anchor='mm');i.alpha_composite(f,(40,700));return i
def snap(e,q,w=800,h=980): return still(e,q,w,h)
