"""The director.  Words, pictures, papers and charts become things with a place in a room; one camera flies between them."""
import os;os.environ.setdefault("LP_NUM_THREADS","1");os.environ.setdefault("OPENCV_IO_ENABLE_OPENEXR","1")
import sys,math,numpy as np,cv2,skia
from pathlib import Path
HERE=Path(__file__).parent;sys.path[:0]=[str(HERE),str(HERE.parent/'film')]
import kit as K,cards as C,r3d as R3
from kit import clamp,lerp,out,ss,Ty,lockup,PAIR,ft
O=C.O;TAN=math.tan(R3.FOV/2);A3=lambda *v:np.array(v,float)
def E(u,a=2.2,b=2.7): u=clamp(u);return 0. if u<=0 else 1. if u>=1 else u**a/(u**a+(1-u)**b)
def yaw(v,deg): a=math.radians(deg);c,s=math.cos(a),math.sin(a);return A3(c*v[0]-s*v[1],s*v[0]+c*v[1],v[2])
def unpre(im):
    a=im[...,3];m=(a>0)&(a<255)
    if m.any(): im=im.copy();q=im[m].astype(np.float32);q[:,:3]=np.minimum(q[:,:3]*255/q[:,3:],255);im[m]=q.astype(np.uint8)
    return im
class Tex:
    """bgra picture on the card's side of the glass; updated only while something moves in it"""
    def __init__(s,g,im,prem=False):
        im=unpre(im) if prem else im;s.g=g;s.h,s.w=im.shape[:2];s.t=g.x.texture((s.w,s.h),4,np.ascontiguousarray(im).tobytes(),internal_format=0x8C43);s.t.swizzle='BGRA';s.t.filter=(R3.mg.LINEAR_MIPMAP_LINEAR,R3.mg.LINEAR);s.t.anisotropy=4.;s.t.repeat_x=s.t.repeat_y=False;s.t.build_mipmaps();s.prem=prem
    def up(s,im): im=unpre(im) if s.prem else im;s.t.write(np.ascontiguousarray(im).tobytes());s.t.build_mipmaps()
    def free(s): s.t.release()
class Thing:
    cont=False;src=''
    def __init__(s,o,sc,st,t0,d): s.o,s.sc,s.st,s.t0,s.d=o,sc,st,t0,d;s.g=sc.g;s.r=np.random.default_rng(sc.seed*31+int(t0*7)+3);s.P,s.X,s.Y,s.N=[A3(*st[k]) for k in('pos','right','up','normal')];s.TX=[];s.poses=[];s.setup()
    def quad(s,tex,x,y,w,h,z=0.,**k):
        """x,y,w,h in metres on the station's plane, z = towards the camera"""
        return dict(tex=tex.t,prem=tex.prem,o=s.P+s.X*x+s.Y*y+s.N*z,x=s.X*w/2,y=s.Y*h/2,st=s.st,**k)
    def T(s,im,prem=False): t=Tex(s.g,im,prem);s.TX.append(t);return t
    def free(s): [t.free() for t in s.TX];s.TX=[]
    def at(s,x,y,z=0.): return s.P+s.X*x+s.Y*y+s.N*z
    def rect(s): return s.P,s.N,s.st['w'],s.st['h']
    def pose(s,fr,x,y,fw,ya=0.,pi=0.,rate=None,push=.05,roll=0.): s.poses.append(dict(fr=fr,p=s.at(x,y),dist=fw/2/TAN,yaw=ya,pit=pi,rate=(s.r.choice([-1,1])*1.4 if rate is None else rate),push=push,roll=roll,n=s.N))
# ───────────── words that stand in the room
def cut(im): return im
class Words3(Thing):
    """every word is its own sheet in space, at its own depth, so the line opens up when the camera moves"""
    def text(s): return s.o.x,getattr(s.o,'sub',''),s.o.style=='slam'
    def setup(s):
        x,sub,slam=s.text();kd=s.st['kind'];s.sm=sm=x in('A SEPARATE MATTER','NOT OUR STORY');s.k=k='ink' if kd=='slab' else 'light' if kd=='light' else 'chalk' if kd=='chalk' else ['ink','photo','ink','foil','ink'][s.sc.next('w')%5] if not sm else 'ink';n=s.sc.next('p');col=0xFFF4EDDF
        s.ty=ty=Ty(x,k,1420,col,0xFFE9B64A if k!='foil' else 0xFFD9A441,n*3+s.sc.seed,pair=PAIR[(n+s.sc.seed)%len(PAIR)] if k not in('light','chalk') else None,maxs=520,photo=['qvcnEsA2mL8_1','Wt1J9FGGqOU_3','WJw_PtZpnnQ_1','WJw_PtZpnnQ_3'][n%4],maxh=780);W_,H_=s.st['w'],s.st['h'];tall=ty.h+(170 if sub else 0);s.u=u=min(W_*.96/ty.w,H_*.98/tall)
        s.y0=(85 if sub else 0)*u;grd=kd=='stand' and s.sc.floor;s.lift=0.
        if grd: s.lift=max(tall*u/2+.16,.95 if tall*u<1.6 else 0)-s.P[2]
        s.L=[]
        for i,l in enumerate(ty.L):
            im=l['im'];q=dict(t=s.T(im),x=(l['x']+l['w']/2)*u,y=-(l['y']+l['h']/2)*u+s.y0,w=l['w']*u,h=l['h']*u,z=(0 if k in('light','chalk') else s.r.uniform(-.075,.075)*W_*(.6 if len(ty.L)>1 else 0)),i=i)
            if k=='light': a=np.zeros((l['h']+240,l['w']+240,4),np.uint8);a[...,:3]=(207,240,255);a[120:-120,120:-120,3]=im[...,3];q['b']=[s.T(np.dstack([a[...,:3],cv2.GaussianBlur(a[...,3],(0,0),b)])) for b in(9,34)];q['bw'],q['bh']=(l['w']+240)*u,(l['h']+240)*u
            s.L.append(q)
        s.sb=None
        if sub:
            st=['italic','fine','typed','italic'][n%4];z=120 if st!='typed' else 92;a,ox,oy,ad=K.word(sub,st,z,.01);k2=min(1.,ty.w*1.02/ad if ty.w>700 else 900/ad);s.sb=dict(t=s.T(K.solid(a,0xFFF4EDDF if k!='light' else 0xFFFFF0CF)),w=a.shape[1]*u*k2,h=a.shape[0]*u*k2,x=0,y=s.y0-(ty.h/2+100)*u)
        s.mv='chalk' if k=='chalk' else 'light' if k=='light' else ['rise','lens','light_on','side'][s.sc.next('m')%4] if not(slam or sm) else 'slam' if slam else 'light_on';fw=ty.w*u/(.80 if ty.w*u/max(tall*u,.1)>1.4 else .62);fw=max(fw,tall*u*16/9/.72);sg=1 if n%2 else -1;s.c=(0,s.lift)
        if s.k in('light','chalk'): s.pose(0,0,s.lift,fw*1.02,sg*17,-3,-sg*2.2)
        elif slam: s.pose(0,0,s.lift,fw*.90,sg*5,1,sg*1.2,.07)
        else: s.pose(0,0,s.lift,fw,sg*24,s.r.uniform(-3,6),-sg*3.4,.06,sg*-1.5)
    def items(s,t):
        t-=s.t0;I=[]
        for q in s.L:
            u=(t-q['i']*(.11 if s.mv!='slam' else .0)+.10);e=E(u/.72);a=clamp(u/.12);x,y,z=q['x'],q['y']+s.lift,q['z'];g,b=1.05,.10
            if u<=0: continue
            if s.k=='light':
                f=out(u/1.0);w=[clamp((f-.72)/.28),1-abs(f-.5)/.5 if f<1 else 0,clamp(1-f/.5)];fl=1-.45*(.07<u<.11)-.3*(.17<u<.2);I.append(s.quad(q['b'][1],x,y,q['bw'],q['bh'],.012,kind=1,a=(.30+.6*w[2])*fl,gain=.75,dw=0,pr=.01))
                if w[1]>.02: I.append(s.quad(q['b'][0],x,y,q['bw'],q['bh'],.013,kind=1,a=w[1]*fl,gain=.9,dw=0,pr=.02))
                if w[0]>.02: I.append(s.quad(q['t'],x,y,q['w'],q['h'],.014,kind=1,a=w[0]*fl,gain=.95,dw=0,pr=.03))
                continue
            if s.k=='chalk': I.append(s.quad(q['t'],x,y,q['w'],q['h'],.006,kind=0,a=1.,gain=1.15,back=.05,wipe=clamp(u/.6),dw=0,pr=.02));continue
            if s.mv=='rise': y-=(1-e)*(q['h']+.7)
            elif s.mv=='lens': z+=(1-e)*s.st['w']*.62;x*=1+(1-e)*.5;a=clamp(u/.25)
            elif s.mv=='side': x+=(1-e)*(1 if q['i']%2 else -1)*s.st['w']*1.3;a=clamp(u/.2)
            elif s.mv=='slam': z+=(1-out(u/.28,4))*s.st['w']*.55;a=clamp(u/.08)
            else: g=1.05*clamp(u/.05)*(1-.7*(.08<u<.14)-.5*(.2<u<.24));b=.02+.08*clamp(u/.4)
            I.append(s.quad(q['t'],x,y,q['w'],q['h'],z,kind=0,a=a,gain=g,back=b))
        if s.sb: q=s.sb;f=out((t-.38)/.6);f>0 and I.append(s.quad(s.sb['t'],q['x'],q['y']+s.lift-(1-f)*.06,q['w'],q['h'],.02+.05*(s.k not in('light','chalk'))*s.st['w'],kind=1 if s.k=='light' else 0,a=f,gain=.95 if s.k=='light' else .95,back=0 if s.k=='light' else .10,dw=0,pr=.05))
        return I
class Date3(Words3):
    def text(s): return s.o.x,s.o.sub,False
class Num3(Thing):
    """each digit is a wheel"""
    def setup(s):
        o=s.o
        if o.fmt=='clock': v=int(o.v);F=f'{v//3600}:{v//60%60:02d}:{v%60:02d}'
        else: F=o.fmt.format(o.v)
        s.F=F;z=300;s.sty=['poster','slab','tall'][s.sc.next('n')%3];col=0xFFF6EFE0;ch_=int(z*1.36);cw=int(max(ft(s.sty,z).getlength(c) for c in '0123456789')*1.06);S=np.zeros((ch_*11,cw,4),np.uint8);S[...,:3]=K.bgr(col)
        for i in range(11): a,ox,oy,ad=K.word(str(i%10),s.sty,z);y=int(ch_*i+ch_*.5-a.shape[0]/2);x=int(cw/2-a.shape[1]/2);S[y:y+a.shape[0],max(0,x):x+a.shape[1],3]=(a[:,max(0,-x):max(0,-x)+cw-max(0,x)]*255)
        s.S=s.T(S);s.ch_=ch_;s.D=[];x=0
        for c in F:
            if c.isdigit(): s.D.append((c,x+cw/2,cw,ch_,None));x+=cw
            else: a,ox,oy,ad=K.word(c,s.sty,z);cap=K.word('0',s.sty,z);yy=(oy+a.shape[0]/2)-(cap[2]+cap[0].shape[0]/2);s.D.append((c,x+ad/2+8,a.shape[1],a.shape[0],(s.T(K.solid(a,col)),yy)));x+=ad+16
        s.wt=x;W_,H_=s.st['w'],s.st['h'];s.u=u=min(W_*.98/x,H_*.66/ch_);s.lift=max(ch_*u*.62+.35-s.P[2],-.5*s.P[2]) if s.st['kind']=='stand' and s.sc.floor else 0
        st=['italic','typed','fine'][s.sc.next('ns')%3];a,ox,oy,ad=K.word(o.l,st,110 if st!='typed' else 84,.01);k=min(1.,max(x,1000)/ad)*min(1,2.2*.25/u if 0 else 1);s.lb=(s.T(K.solid(a,0xFFE9B64A)),a.shape[1]*u*k,a.shape[0]*u*k);fw=max(x*u/.80,ch_*u*16/9/.50);sg=1 if s.sc.seed%2 else -1
        if len(F)>9: s.pose(0,-x*u*.22,s.lift,fw*.62,sg*30,2,-sg*3,.02);s.pose(.30,0,s.lift-.05*fw,fw,sg*9,3,-sg*2)
        else: s.pose(0,0,s.lift-.04*fw,fw,sg*22,4,-sg*3.6)
    def items(s,t):
        t-=s.t0-.08;I=[]
        if t<=0: return I
        n=sum(c.isdigit() for c in s.F);T=min(1.5,.4+s.d*.42);k=0;u=s.u
        for c,x,w,h,tx in s.D:
            X=(x-s.wt/2)*u
            if tx is None:
                q=out(t/(T*(.5+.5*k/max(n-1,1))),3);v=(int(c)+10*(1+(n-k)%3))*q;f=v%10;e=out((t-k*.02)/.5);I.append(s.quad(s.S,X,s.lift,w*u,s.ch_*u*.98,(1-e)*.5+.05*math.sin(k*1.7)*s.st['w']*.12,kind=0,gain=1.05,back=.10,a=clamp(t/.15),uv=(0,(f+.01)/11,1,.98/11)));k+=1
            else: I.append(s.quad(tx[0],X,s.lift-tx[1]*u,w*u,h*u,0,kind=0,gain=1.05,back=.10,a=out(t/.4)))
        f=out((t-.3)/.5);f>0 and I.append(s.quad(s.lb[0],0,s.lift-s.ch_*u*.62-s.lb[2]*.4-(1-f)*.05,s.lb[1],s.lb[2],.08,kind=0,gain=1.,back=.14,a=f,dw=0,pr=.05));return I
# ───────────── papers, prints and screens
class St:                                                                                # what cards.py expects to know about where it is
    def __init__(s,kind,seed,d): s.kind=kind;s.r=np.random.default_rng(seed);s.nT=s.nY=s.nS=0;s.d0=d;s.music=''
class Card3(Thing):
    def setup(s):
        import mix as MX;scr=s.st['kind']=='screen';k=type(s.o).__name__;st=St('navy' if scr else 'cork',int(s.r.integers(1,9999)),s.d);st.music=MX.music_names();st.nS=0 if k!='S' else [0,3,1][s.sc.next('s')%3];st.nY=0;s.c=c=C.make(s.o,st);s.scr=scr;s.src=c.src
        if scr and isinstance(c,C.Ink) and not isinstance(c,C.Printout): c.theme=C.DARK
        s.full=scr and (isinstance(c,(C.Photo,C.Ink)) and not isinstance(c,C.Printout));w,h=(1600,900) if scr and isinstance(c,C.Photo) else (1920,1080) if s.full else (c.w+150,c.h+150);s.cw,s.chh=w,h
        if scr and not s.full: h=max(h,w*9/16);w=h*16/9;s.cw,s.chh=w,h
        s.ps=min(1.15 if not scr else 1.,2900/max(w,h));pw,ph=int(w*s.ps),int(h*s.ps);s.buf=np.zeros((ph,pw,4),np.uint8);s.sf=skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(pw,ph,skia.kBGRA_8888_ColorType,skia.kPremul_AlphaType),s.buf);cv=s.sf.getCanvas()
        def base(cv): cv.save();cv.scale(s.ps,s.ps);cv.translate(w/2,h/2)
        s.base=base
        if scr:
            y,x=np.mgrid[0:ph,0:pw].astype(np.float32);v=1.15-.55*np.hypot(x/pw-.5,y/ph-.5);s.buf[...]=255;s.buf[...,:3]=np.clip(np.float32([30,19,11])*v[...,None],0,255)
            if s.full and isinstance(c,C.Photo): s.buf[...,:3]=cv2.resize(c.im[...,:3],(pw,ph),interpolation=cv2.INTER_CUBIC)
            elif not s.full: base(cv);c.bake(cv);cv.restore()
        else: base(cv);c.bake(cv);cv.restore()
        s.st0=s.buf.copy();s.tx=s.T(s.buf,True);W_,H_=s.st['w'],s.st['h'];s.u=u=(max(W_/w,H_/h) if s.full and 0 else min(W_/w,H_/h)) if not scr else min(W_/w,H_/h);s.last=None;s.done=-1;s.ends=1.6 if k in('T','S','P','D','Q','W','Y','N','V','FOLDER','STREAMS','SCORE','TWO','SEED') else 1e9
        if k in('Q',): s.ends=s.d+.2
        if k=='S' and c.hud: s.ends=s.d*.42+.8
        sg=1 if s.r.random()<.5 else -1;flat=s.st['kind']=='flat'
        for i,(fr,x,y,z,ro) in enumerate(c.poses):
            fw=1920/z*u*(1.12 if not scr else 1.05);last=i==len(c.poses)-1
            if len(c.poses)>1 and fr<.06: fr=fr+(.0 if i==0 else .05)
            s.pose(fr,x*u,-y*u,fw,sg*((15 if i==0 else 8) if not flat else 4)*(1 if not scr else .8),(3 if i==0 else 1) if not flat else 14-6*i,None,.055)
    def rect(s): return s.P+s.N*.03,s.N,s.cw*s.u,s.chh*s.u
    def items(s,t):
        t-=s.t0;lim=min(s.ends,s.d+.5)
        if t>-.05 and s.done<lim:
            s.buf[...]=s.st0;cv=s.sf.getCanvas();s.base(cv);s.c.live(cv,max(0,min(t,lim)),max(s.d,.6));cv.restore();s.sf.flushAndSubmit() if hasattr(s.sf,'flushAndSubmit') else None;s.tx.up(s.buf);s.done=max(0.,t)
        I=[];hang=s.st['kind']=='stand'
        if s.scr: I.append(s.quad(s.tx,0,0,s.cw*s.u,s.chh*s.u,.004,kind=2,gain=1.15,pr=.01))
        else:
            I.append(s.quad(s.tx,0,0,s.cw*s.u,s.chh*s.u,.03 if not hang else 0,kind=0,gain=1.,back=.05 if hang else .02,pr=.02))
            if hang:
                if not hasattr(s,'wire'): s.wire=s.T(np.full((4,4,4),(26,24,22,255),np.uint8))
                top=s.sc.ceil-s.P[2]-s.c.h*s.u/2
                for q in(-1,1): I.append(s.quad(s.wire,q*s.c.w*s.u*.38,s.c.h*s.u/2+top/2,.008,top,-.004,kind=0,gain=.8))
        return I
class Cloud3(Thing):
    """a wall of pictures, taken off the wall: they hang in the air and the camera goes through them"""
    def setup(s):
        L=O.WL[s.o.k];s.src='Stills and thumbnails: '+('DreamXD, Dream' if s.o.k!='verdict' else 'as uploaded by each channel')+' / YouTube';s.Q=[];w=s.st['w']
        for i,n in enumerate(L):
            im=np.dstack([cv2.copyMakeBorder(cv2.resize(K.still(n)[...,:3],(960,540),interpolation=cv2.INTER_AREA),16,16,16,16,cv2.BORDER_CONSTANT,value=(238,244,247)),np.full((572,992),255,np.uint8)]);s.Q.append((s.T(im),((i%4)-1.5)*w*.40+s.r.uniform(-.06,.06)*w,(1-(i//4))*w*.235+s.r.uniform(-.03,.03)*w,[.34,-.30,.05,.58,-.12][(i*3)%5]*w*.55,s.r.uniform(-14,14)))
        s.lift=max(0,w*.36-s.P[2]);s.pose(0,-w*.42,s.lift+.12*w,w*.62,34,4,-3,.02);s.pose(.05,w*.12,s.lift,w*1.05,-10,2,-4,.05);s.d>3 and s.pose(.55,0,s.lift,w*1.55,8,3,2,.03)
    def items(s,t):
        t-=s.t0;I=[]
        for i,(tx,x,y,z,r) in enumerate(s.Q):
            e=E((t+.25-i*.05)/.8);h=s.st['w']*.36;q=s.quad(tx,x,y+s.lift+.02*math.sin(t*.7+i),h,h*572/992,z+(1-e)*s.st['w']*.9,kind=0,gain=1.05,back=.10,a=clamp((t+.25-i*.05)/.2));q['x']=yaw(q['x'],r*(1+1.5*(1-e)));I.append(q)
        return I
# ───────────── the food bar, as big as a person
class Food3(Thing):
    cont=True
    def setup(s):
        m=s.m=s.o.m;c=C.Food(s.o,St('navy',5,s.d));s.c=c;a=[]
        for u in(16,52): q=O.arr(O.IC);z=q.shape[1]//256;a.append(cv2.resize(q[27*z:36*z,u*z:(u+9)*z],(576,576),interpolation=cv2.INTER_NEAREST).astype(np.float32))
        f=a[1][...,3:]/255;b=a[0].copy();b[...,:3]=b[...,:3]*(1-f)+a[1][...,:3]*f;b[...,3]=np.maximum(b[...,3],a[1][...,3]);s.im=s.T(b.astype(np.uint8));W_=s.st['w'];s.k=W_/10*1.0;s.px=s.k/9
        s.lift=(max(s.k*.75,1.0)-s.P[2] if s.sc.floor else 0);s.DJ=c.DJ;S=np.zeros((13*300,190,4),np.uint8);S[...,:3]=(110,255,150)
        for i,ch in enumerate('0123456789:.,'): a_,ox,oy,ad=K.word(ch,'code',260);x=int(95-ad/2+ox);y=int(i*300+235+oy);S[y:y+a_.shape[0],max(0,x):x+a_.shape[1],3]=a_[:,max(0,-x):]*255
        s.dg=s.T(S);l={'clock':'time since the game was launched','ticks':'one starting number for every twitch','repeat':'same seed, same shake','decode':'only one clock value fits'}.get(m);s.lb=None
        if l: a_,_,_,ad=K.word(l,'italic',120,.01);s.lb=(s.T(K.solid(a_,0xFFF4EDDF)),a_.shape[1]*W_/2100,a_.shape[0]*W_/2100)
        if m=='decode': s.src=c.src;s.ar=[s.T(K.solid(K.word(ch,'poster',300)[0],col)) for ch,col in(('+',0xFF9BF07A),('–',0xFFFF6A58),('0',0xFF8D9098))]
        if m in('clock','ticks','decode'): s.lift+=W_*.17;s.pose(0,0,s.lift-W_*.13,W_*1.16,20,4,-3.5);s.pose(.4,0,s.lift-W_*.13,W_*1.05,-8,2,-2)
        elif m=='macro': s.pose(0,-W_*.30,s.lift,W_*.46,38,4,-2,.02);s.pose(.06,W_*.28,s.lift,W_*.52,-20,2,-4)
        elif m=='repeat': s.lift+=s.k*.9;s.pose(0,0,s.lift-s.k*.9,W_*1.2,22,4,-5)
        else: s.pose(0,0,s.lift,W_*1.18,-26,4,5)
    def digits(s,x,y,h,txt,I,a=1.,g=1.2):
        w=h*190/300*.80;X=-w*len(txt)/2
        for ch in txt:
            i='0123456789:.,'.find(ch)
            if i>=0: I.append(s.quad(s.dg,x+X+w/2,y,w/.80,h,.05,kind=1,gain=g,a=a,uv=(0,i/13,1,1/13),dw=0,pr=.05))
            X+=w
    def items(s,t):
        t-=s.t0;m=s.m;I=[];tk=int(O.fulltick(max(0,t),every=.34 if m=='jitter' else .5));W_=s.st['w'];code=None
        if m=='repeat': n=int(max(0,t)/.75);ph=(max(0,t)/.75)%1;q=(94733//49+n%4)*49;of=[{'+':-1,'0':0,'-':1}[v] for v in C.jolt(q)[::-1]] if ph<.6 else [0]*10;rows=[0,-s.k*1.7]
        elif m=='decode': n=int(max(0,t)/2.6)%8;j=s.DJ[n*7+3];ph=max(0,t)%2.6;code=j['joltCode'][3:];of=[{'+':-1,'0':0,'-':1}[v] for v in code[::-1]];rows=[0]
        else: of=O.offs(tk,16);rows=[0]
        dim=clamp(1-(t/s.d*1.5-.5)) if m=='last' else 1.
        for y in rows:
            for i in range(10): e=E((t+.35-i*.03)/.7);I.append(s.quad(s.im,(4.5-i)*s.k*1.02,y+s.lift-of[i]*s.px+(1-e)*-1.2*s.k,s.k,s.k,(i%3-1)*.10*s.k+(.0),kind=0,gain=1.25*dim,back=.12*dim,a=clamp(e*3)))
        if m in('clock','ticks'): T0=94733+max(0,t)*20;s.digits(0,s.lift-W_*.185,W_*.155,O.hms(T0),I);m=='ticks' and s.digits(0,s.lift-W_*.325,W_*.055,f'{int(T0)}',I,.9,.9)
        if m=='decode':
            for i,ch in enumerate(code): q=clamp((ph-.2-i*.04)/.12);q>0 and I.append(s.quad(s.ar['+-0'.find(ch)],(i-4.5)*s.k*1.02,s.lift-s.k*.98,s.k*.42,s.k*(.42 if ch!='-' else .12),.02,kind=0,gain=1,back=.35,a=q))
            q=out((ph-.8)/.3);q>0 and s.digits(0,s.lift-W_*.235,W_*.125,O.hms(j['uptime']),I,q)
        if s.lb: q=out((t-.5)/.5);y={'clock':-W_*.30,'ticks':-W_*.40,'repeat':-s.k*2.7,'decode':-W_*.335}[m];q>0 and I.append(s.quad(s.lb[0],0,s.lift+y,s.lb[1],s.lb[2],.05,kind=0,gain=1,back=.2,a=q,dw=0,pr=.05))
        return I
# ───────────── luck, falling through the room
class Rain3(Thing):
    cont=True
    def setup(s):
        im=lambda n,z=512:cv2.resize((lambda a:a if a.shape[2]==4 else cv2.cvtColor(a,cv2.COLOR_BGR2BGRA))(cv2.imread(str(K.DREAM/f'assets/mc/item/{n}.png'),-1))[:16,:16],(z,z),interpolation=cv2.INTER_NEAREST);s.many=getattr(s.o,'m','')=='many';k=type(s.o).__name__;s.k=k;W_=s.st['w'];s.lift=0
        s.im={n:s.T(im(n)) for n in('ender_pearl','string','leather','iron_nugget','quartz','fire_charge','gold_ingot','blaze_rod','ender_eye')}
        if k=='ITEMS':
            s.L=dict(goal=['ender_eye'],two=['ender_pearl','blaze_rod'],blaze=['blaze_rod'])[s.o.m];s.lab=[]
            for n in s.L: a,_,_,_=K.word({'ender_eye':'eyes of ender open the final door','ender_pearl':'ENDER PEARL','blaze_rod':'BLAZE ROD'}[n],'italic' if n=='ender_eye' else 'poster',150 if n=='ender_eye' else 170,.01);s.lab.append((s.T(K.solid(a,0xFFF4EDDF)),a.shape[1],a.shape[0]))
            s.pose(0,0,-.04*W_,W_*(1.1 if len(s.L)>1 else .92),22,3,-4);return
        q=np.random.default_rng(5);s.pearl=set(q.choice(262,42,replace=False).tolist());s.P_=[(q.uniform(-1.1,1.1),q.uniform(-1.4,.9),q.uniform(0,1),q.uniform(0,6.3),q.uniform(.8,1.5)) for _ in range(262)]
        if s.many: s.pose(0,-.1*W_,0,W_*.9,16,2,-5,.02);s.pose(.06,0,.05*W_,W_*1.35,-10,5,-5,.04)
        else: s.pose(0,0,0,W_*1.12,-20,2,5)
    def spin(s,q,a): q['x']=yaw(q['x'],math.degrees(a));return q
    def items(s,t):
        t-=s.t0;I=[];W_=s.st['w'];nm=['string','leather','iron_nugget','quartz','fire_charge']
        if s.k=='ITEMS':
            for i,n in enumerate(s.L):
                x=(i-(len(s.L)-1)/2)*W_*.52;e=E((t+.12-i*.4)/.7);z=W_*.30
                if e<=0: continue
                for j in range(7): I.append(s.spin(s.quad(s.im[n],x,W_*.07+(1-e)*W_*.5+.015*math.sin(t*1.6+i)*W_,z,z,0,kind=0,gain=1.2,back=.16 if j==6 else .02,a=clamp(e*3),mul=(1,1,1) if j==6 else (.45,.45,.45)),math.sin(t*1.1+i)*.7));I[-1]['o']=I[-1]['o']+np.cross(I[-1]['x']/np.linalg.norm(I[-1]['x']),s.Y)*(j-6)*.0045*W_
                tx,w,h=s.lab[i];q=out((t-.3-i*.4)/.4);k=min(W_*.44/w,W_*.09/h);q>0 and I.append(s.quad(tx,x,-W_*.16,w*k,h*k,.04,kind=0,gain=1,back=.12,a=q,dw=0,pr=.05))
            return I
        if s.many:
            H0=s.sc.ceil;T=max(1.2,s.d*.8)
            for i,(x,z,d,a,v) in enumerate(s.P_):
                u=t-(d*T-.5)
                if u<0: continue
                y=H0*1.05-1.9*v*u-1.1*u*u;g=s.sc.zf+.09;b=y-g
                if b<0: ub=(u-(-1.9*v+math.sqrt((1.9*v)**2+4.4*(H0*1.05-g)))/2.2);y=g+max(0,.55*v*ub-1.6*ub*ub) if ub<.35*v else g
                p='ender_pearl' if i in s.pearl else nm[i%5];sz=.17*(1 if W_<4.5 else 1.5);q=s.quad(s.im[p],x*W_*.75,0,sz,sz,z*W_*.6,kind=0,gain=1.1,back=.22 if i in s.pearl else .05);q['o'][2]=y;q['y']=A3(0,0,sz/2);I.append(s.spin(q,a+t*2.2*v if y>g+.01 else a))
            return I
        ph=max(0,t)%2.2;seq=['string','iron_nugget','ender_pearl','fire_charge','leather','quartz'];n=int(max(0,t)/2.2)%6
        for g_,(a,b,i) in enumerate(((0,.85,'gold_ingot'),(1.,1.95,seq[(n+2)%6]))):
            q=clamp((ph-a)/(b-a))
            if 0<q<1:
                x=lerp(-.52,.20,q) if g_==0 else lerp(.18,-.40,q)
                for j in range(5): I.append(s.spin(s.quad(s.im[i],x*W_,(-.05+math.sin(q*math.pi)*.26)*W_,W_*.13,W_*.13,(.25-.2*q if g_==0 else .05+.3*q)*W_,kind=0,gain=1.2,back=.15 if j==4 else .02,mul=(1,1,1) if j==4 else (.45,)*3),q*7));I[-1]['o']=I[-1]['o']+np.cross(I[-1]['x']/np.linalg.norm(I[-1]['x']),s.Y)*(j-4)*.0035*W_
        return I
    def actors(s,t):
        if s.k!='BARTER' or s.many: return []
        k=t-s.t0;W_=s.st['w'];return [('piglin',s.at(.30*W_,-.04*W_,-.1*W_),math.atan2(s.N[0],-s.N[1])+math.radians(-24+10*math.sin(k*1.4)),W_*.30,.10*math.sin(k*2.1))]
