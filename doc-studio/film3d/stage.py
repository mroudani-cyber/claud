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
def thanks():
    """the music and the pictures that are really in the film"""
    import score,json;from webcred import webcred
    N={webcred(n).split(' / ')[0] for n in json.load(open(HERE/'picks.json')).values() if webcred(n) and webcred(n)!='Minecraft Wiki'}
    return ', '.join(dict.fromkeys('“'+' '.join(w if i and w in('to','in','with','of') else w.capitalize() for i,w in enumerate(c[1].split('-')))+'”' for c in score.CUES)),', '.join(sorted(N,key=str.lower))
class Tex:
    """bgra picture on the card's side of the glass; updated only while something moves in it"""
    def __init__(s,g,im,prem=False):
        im=unpre(im) if prem else im;s.g=g;s.h,s.w=im.shape[:2];s.t=g.x.texture((s.w,s.h),4,np.ascontiguousarray(im).tobytes(),internal_format=0x8C43);s.t.swizzle='BGRA';s.t.filter=(R3.mg.LINEAR_MIPMAP_LINEAR,R3.mg.LINEAR);s.t.anisotropy=4.;s.t.repeat_x=s.t.repeat_y=False;s.t.build_mipmaps();s.prem=prem
    def up(s,im): im=unpre(im) if s.prem else im;s.t.write(np.ascontiguousarray(im).tobytes());s.t.build_mipmaps()
    def free(s): s.t.release()
def shade(g):
    if not hasattr(g,'shade_'): a=np.zeros((256,256,4),np.uint8);q=np.zeros((256,256),np.float32);q[22:-22,20:-20]=255;a[...,3]=cv2.GaussianBlur(q,(0,0),8);g.shade_=Tex(g,a)
    return g.shade_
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
GAME={'SEEDS','LUCK','SETTINGS','THE BOAT CLUTCH','1:20:02','50 / 50','HOW MANY?','THE CLOCK WORKS','THE LADDER'}      # said by the game, so set in the game's own letters
class Words3(Thing):
    """every word is its own sheet in space, at its own depth, so the line opens up when the camera moves"""
    def text(s): return s.o.x,getattr(s.o,'sub',''),getattr(s.o,'style',None)=='slam'
    def setup(s):
        x,sub,slam=s.text();kd=s.st['kind'];s.sm=sm=x in('A SEPARATE MATTER','NOT OUR STORY');s.k=k='chalk' if kd=='chalk' else 'light' if kd=='light' else 'ink';s.sc.next('p');n=s.sc.seed;dt=type(s.o).__name__=='Y';mc=x in GAME
        if mc: P,tw,th,px=K.mcstack(x,1400,430,560)
        else:
            f=('italic','italic') if dt or x=='APRIL 24, 2021' else ('poster','italic');x_=x.capitalize() if f[0]=='italic' else x;P,tw,th=lockup(x_,1400,*f,maxs=520,maxh=720,lines=1 if dt else 0)
        W_,H_=s.st['w']*(.86 if s.sc.name=='day' else 1),s.st['h'];tall=th+(150 if sub else 0);s.u=u=min(W_*.94/tw,H_*.94/tall);s.y0=(75 if sub else 0)*u;s.tw,s.thh=tw,th;s.L=[];grd=kd=='stand' and s.sc.floor;s.lift=0.
        if grd: s.lift=s.sc.zf+max(tall*u/2+.16,.95 if tall*u<1.6 else 0)-s.P[2]
        for i,(t_,st_,z,X,Y) in enumerate(P):
            a,ox,oy,ad=K.word(t_,st_,z,0. if mc else .006);acc=st_=='italic' and not dt;col=s.sc.ink if k!='light' else 0xFFFFF0CF
            h,w=a.shape;im=K.solid(a if mc else cv2.GaussianBlur(a,(0,0),.7),col)
            if k=='chalk': im[...,3]=im[...,3]*np.clip((cv2.GaussianBlur(np.random.default_rng(i).normal(.5,.42,(h,w)).astype(np.float32),(0,0),1.)-.24)*3.2,.25,1)*.95
            q=dict(t=s.T(im),x=(X+ox+w/2)*u,y=-(Y+oy+h/2)*u+s.y0,w=w*u,h=h*u,z=0.,i=i)
            if k=='light': a=np.zeros((h+240,w+240,4),np.uint8);a[...,:3]=(207,240,255);a[120:-120,120:-120,3]=im[...,3];q['b']=[s.T(np.dstack([a[...,:3],cv2.GaussianBlur(a[...,3],(0,0),b)])) for b in(9,34)];q['bw'],q['bh']=(w+240)*u,(h+240)*u
            s.L.append(q)
        class ty: pass
        ty.w,ty.h=tw,th
        s.sb=None
        if sub:
            a,ox,oy,ad=K.word(sub,'ui' if dt or mc else 'italic',74 if dt or mc else 112,.01);k2=min(1.,max(tw*1.05,900)/ad);im=K.solid(a,s.sc.ink if k!='light' else 0xFFFFF0CF);s.sb=dict(t=s.T(im),w=im.shape[1]*u*k2,h=im.shape[0]*u*k2,x=0,y=s.y0-(th/2+95)*u)
        s.mv='chalk' if k=='chalk' else 'light' if k=='light' else 'on';fw=tw*u/(.72 if tw>700 else .5);fw=max(fw,tall*u*16/9/.62);sg=1 if n%2 else -1
        s.pose(0,0,s.lift,fw,sg*13,2,-sg*1.1,.07)
    def items(s,t):
        t-=s.t0;I=[]
        for q in s.L:
            u=(t-q['i']*.10+.10);e=out(u/.7,3);a=clamp(u/.12);x,y,z=q['x'],q['y']+s.lift,q['z'];g,b=(.30,s.sc.bk) if s.sc.name=='day' else (.45,.85) if s.st['kind'] in('wall','cork') else (.95,.22)
            if u<=0: continue
            if s.k=='light':
                f=out(u/1.0);w=[clamp((f-.72)/.28),1-abs(f-.5)/.5 if f<1 else 0,clamp(1-f/.5)];fl=1-.45*(.07<u<.11)-.3*(.17<u<.2);I.append(s.quad(q['b'][1],x,y,q['bw'],q['bh'],.012,kind=1,a=(.30+.6*w[2])*fl,gain=.75,dw=0,pr=.01))
                if w[1]>.02: I.append(s.quad(q['b'][0],x,y,q['bw'],q['bh'],.013,kind=1,a=w[1]*fl,gain=.9,dw=0,pr=.02))
                if w[0]>.02: I.append(s.quad(q['t'],x,y,q['w'],q['h'],.014,kind=1,a=w[0]*fl,gain=.95,dw=0,pr=.03))
                continue
            if s.k=='chalk': I.append(s.quad(q['t'],x,y,q['w'],q['h'],.006,kind=0,a=1.,gain=1.15,back=.05,wipe=clamp(u/.6),dw=0,pr=.02));continue
            if s.mv=='rise': y-=(1-e)*q['h']*.35;a=clamp(u/.3)
            elif s.mv=='lens': z+=(1-e)*s.st['w']*.62;x*=1+(1-e)*.5;a=clamp(u/.25)
            elif s.mv=='side': x+=(1-e)*(1 if q['i']%2 else -1)*s.st['w']*1.3;a=clamp(u/.2)
            elif s.mv=='slam': z+=(1-out(u/.28,4))*s.st['w']*.55;a=clamp(u/.08)
            else: a=clamp(u/.22)
            if s.st['kind']=='slab': I.append(s.quad(q['t'],x+.035,y-.05,q['w'],q['h'],.012,kind=0,a=a*.7,mul=(0,0,0),dw=0))
            I.append(s.quad(q['t'],x,y,q['w'],q['h'],z,kind=0,a=a,gain=g,back=b))
        if s.sb: q=s.sb;f=out((t-.38)/.6);f>0 and I.append(s.quad(s.sb['t'],q['x'],q['y']+s.lift-(1-f)*.06,q['w'],q['h'],.02+.05*(s.k not in('light','chalk'))*s.st['w'],kind=1 if s.k=='light' else 0,a=f,gain=.95 if s.sc.name!='day' else .45,back=0 if s.k=='light' else .20 if s.sc.name!='day' else s.sc.bk,dw=int(s.k!='light'),pr=.05))
        return I
class Date3(Words3):
    def text(s): return s.o.x,s.o.sub,False
class Num3(Thing):
    """each digit is a wheel"""
    def setup(s):
        o=s.o
        if o.fmt=='clock': v=int(o.v);F=f'{v//3600}:{v//60%60:02d}:{v%60:02d}'
        else: F=o.fmt.format(o.v)
        s.F=F;z=300;s.li=s.st['kind']=='light';s.lv=dict(gain=.95,back=.22) if s.sc.name!='day' else dict(gain=.30,back=s.sc.bk);s.sty='mcb' if o.fmt=='clock' or o.v in(4.73,14164) else 'poster';mc=s.sty=='mcb';col=s.sc.ink;ch_=int(z*1.36);px=int(round(z/8.6)) if mc else 14;cw=int(6.5*px) if mc else int(max(ft(s.sty,z).getlength(c) for c in '0123456789')*1.05);S=np.zeros((ch_*11,cw,4),np.uint8);S[...,:3]=K.bgr(col)
        for i in range(11): a=K.solid(K.word(str(i%10),s.sty,z)[0],col);y=int(ch_*i+ch_*.5-a.shape[0]/2);xx=max(0,(cw-a.shape[1])//2);S[y:y+a.shape[0],xx:xx+a.shape[1]]=a[:,:cw-xx]
        s.S=s.T(S);s.ch_=ch_;s.D=[];x=0
        for c in F:
            if c.isdigit(): s.D.append((c,x+cw/2,cw,ch_,None));x+=cw
            else: a,ox,oy,_=K.word(c,s.sty,z);cap=K.word('0',s.sty,z);a=K.solid(a,col);s.D.append((c,x+a.shape[1]/2,a.shape[1],a.shape[0],(s.T(a),(oy+a.shape[0]/2)-(cap[2]+cap[0].shape[0]/2))));x+=a.shape[1]+(px if c!=' ' else 0)
        s.wt=x;W_,H_=s.st['w'],s.st['h'];s.u=u=min(W_*.98/x,H_*.66/ch_);s.lift=s.sc.zf+ch_*u*.62+.55-s.P[2] if s.st['kind']=='stand' and s.sc.floor else 0
        a,ox,oy,ad=K.word(o.l,'italic',116,.01);k=min(1.,max(x,1000)/ad);a=K.solid(a,s.sc.ink);s.lb=(s.T(a),a.shape[1]*u*k,a.shape[0]*u*k);fw=max(x*u/.80,ch_*u*16/9/.50);sg=(1 if s.sc.seed%2 else -1)*(-1 if s.sc.wild=='desert' else 1)
        if len(F)>9: s.pose(0,0,s.lift-.05*fw,fw*1.05,sg*12,3,-sg*1.1,.08)
        else: s.pose(0,0,s.lift-.04*fw,fw*1.05,sg*12,3,-sg*1.1,.08)
    def items(s,t):
        t-=s.t0-.08;I=[]
        if t<=0: return I
        n=sum(c.isdigit() for c in s.F);T=min(1.5,.4+s.d*.42);k=0;u=s.u
        for c,x,w,h,tx in s.D:
            X=(x-s.wt/2)*u
            if tx is None:
                q=out(t/(T*(.5+.5*k/max(n-1,1))),3);v=(int(c)+10*(1+(n-k)%3))*q;f=round(v)%10;                 # whole digits only: it ticks, it never slides
                I.append(s.quad(s.S,X,s.lift,w*u,s.ch_*u*.98,.014,kind=int(s.li),dw=0 if s.li else 1,**s.lv,a=clamp(t/.15),uv=(0,(f+.01)/11,1,.98/11)));k+=1
            else: I.append(s.quad(tx[0],X,s.lift-tx[1]*u,w*u,h*u,.014,kind=int(s.li),dw=0 if s.li else 1,**s.lv,a=out(t/.4)))
        f=out((t-.3)/.5);f>0 and I.append(s.quad(s.lb[0],0,s.lift-s.ch_*u*.62-s.lb[2]*.4-(1-f)*.05,s.lb[1],s.lb[2],.014 if s.li else .08,kind=int(s.li),**s.lv,a=f,dw=int(not s.li),pr=.05));return I
# ───────────── papers, prints and screens
class St:                                                                                # what cards.py expects to know about where it is
    def __init__(s,kind,seed,d): s.kind=kind;s.r=np.random.default_rng(seed);s.nT=s.nY=s.nS=0;s.d0=d;s.music=''
class Card3(Thing):
    def setup(s):
        import mix as MX;scr=s.st['kind']=='screen';k=type(s.o).__name__;st=St('navy' if scr else 'cork',int(s.r.integers(1,9999)),s.d);st.music,st.pics=thanks();st.nS=0 if k!='S' else [0,3,1][s.sc.next('s')%3];st.nY=0;s.c=c=C.make(s.o,st);s.scr=scr;s.crt=s.st.get('crt');s.src=c.src
        roll=scr and isinstance(c,C.Roll)
        if roll: c.w,c.h,c.poses=1920,1080,[(0,0,0,1.0,0)]
        if scr and isinstance(c,C.Ink) and not isinstance(c,C.Printout): c.theme=C.DARK
        s.full=scr and (roll or isinstance(c,(C.Photo,C.Ink)) and not isinstance(c,C.Printout));w,h=(1600,900) if scr and isinstance(c,C.Photo) else (1920,1080) if s.full else (c.w+150,c.h+150);s.cw,s.chh=w,h
        if scr and not s.full: h=max(h,w*9/16);w=h*16/9;s.cw,s.chh=w,h
        s.ps=min(1.15 if not scr else 1.,2900/max(w,h));pw,ph=int(w*s.ps),int(h*s.ps);s.buf=np.zeros((ph,pw,4),np.uint8);s.sf=skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(pw,ph,skia.kBGRA_8888_ColorType,skia.kPremul_AlphaType),s.buf);cv=s.sf.getCanvas()
        def base(cv): cv.save();cv.scale(s.ps,s.ps);cv.translate(w/2,h/2)
        s.base=base
        if scr:
            y,x=np.mgrid[0:ph,0:pw].astype(np.float32);v=1.15-.55*np.hypot(x/pw-.5,y/ph-.5);s.buf[...]=255;s.buf[...,:3]=np.clip(np.float32([30,19,11])*v[...,None],0,255)
            if s.full and isinstance(c,C.Photo): s.buf[...,:3]=cv2.resize(c.im[...,:3],(pw,ph),interpolation=cv2.INTER_CUBIC)
            elif not s.full: base(cv);c.bake(cv);cv.restore()
        else: base(cv);c.bake(cv);cv.restore()
        s.vid=None
        if k=='S' and scr:                                                # a real clip of this video, if there is one
            import refs;f=refs.clip(s.o.id)
            if f: s.vid=cv2.VideoCapture(str(f));s.vfps=s.vid.get(5) or 30.;s.vn=-1;s.vlen=max(1,int(s.vid.get(7))-1);s.v0=int(s.sc.seed*137)%max(1,s.vlen-int((s.d+2)*s.vfps)) if s.vlen>(s.d+2)*s.vfps else 0
        s.st0=s.buf.copy();s.tx=s.T(s.buf,True);W_,H_=s.st['w'],s.st['h'];s.u=u=(max(W_/w,H_/h) if s.full and 0 else min(W_/w,H_/h)) if not scr else min(W_/w,H_/h);s.last=None;s.done=-1;s.ends=1.6 if k in('T','S','P','D','Q','W','Y','N','V','FOLDER','STREAMS','SCORE','TWO','SEED') else 1e9
        if k in('Q',): s.ends=s.d+.2
        if k=='S' and c.hud: s.ends=s.d*.42+.8
        sg=1 if s.r.random()<.5 else -1;flat=s.st['kind']=='flat'
        for i,(fr,x,y,z,ro) in enumerate(c.poses):
            n_=len(c.poses);fw=max(1920/z*u*1.12,min(s.c.w*u*1.02,1920/z*u*1.5) if i==0 and not scr else 0)*((1.42 if n_>1 else 1.26) if i==0 else .84 if k=='D' and not scr else 1.04)*(1 if not scr else 1.12)*(1.45 if s.crt and i==0 else (1.55 if isinstance(c,C.Photo) else 1.32) if scr and i==0 and s.sc.name=='cinema' else 1)
            yw=pt=0.
            if k in('D','P','R','Q') and not scr and n_>1 and i==0:                    # papers are not all read the same way: from far, along a line, down the page, or low across it
                va=(s.sc.seed+int(s.t0*7)+len(s.sc.th)*2)%4;x1,y1=c.poses[1][1:3]
                if va==1: fw*=.62;x,y=x1-s.chh*.42*sg,y1-s.chh*.05;yw,pt=9,-3
                elif va==2: fw*=.66;x,y=x1*.6,y1-s.chh*.40;yw,pt=-7,3
                elif va==3: fw*=.88;x,y=x1,y1+s.chh*.16;yw,pt=6,11
            if len(c.poses)>1 and fr<.06: fr=fr+(.0 if i==0 else .05)
            lx,ly=max(0,s.cw/2-fw/u/2),max(0,s.chh/2-fw/u*.28)+.10*fw/u;x,y=(clamp(x,-lx,lx),clamp(y,-ly,ly)) if not scr else (x,y)      # never look past the edge of the sheet
            s.pose(fr,x*u,-y*u,fw,sg*((15+yw if i==0 else 5) if not flat else 3+yw*.6)*(1 if not scr else .8),(-2+pt if i==0 else 1) if not flat else 12-5*i+pt*.6,-sg*(1.2 if i==0 else .6),.20 if n_==1 and s.sc.name!='cinema' else .30 if n_==1 else .10,0)
        if roll: s.poses[0].update(yaw=2.5,pit=0.,rate=-.10,push=.12,dist=s.poses[0]['dist']*.74)      # three quarters of a minute: hold still and let the lines move
    def rect(s): return s.P+s.N*.03,s.N,s.cw*s.u,s.chh*s.u
    def items(s,t):
        t-=s.t0;lim=min(s.ends,s.d+.5)
        if s.vid is not None:
            n=min(s.vlen,s.v0+int(max(0,t+.8)*s.vfps))
            if n!=s.vn:
                if n<s.vn or n>s.vn+90: s.vid.set(1,n);s.vn=n-1
                while s.vn<n: ok=s.vid.grab();s.vn+=1
                ok,f=s.vid.retrieve()
                if ok:
                    h_,w_=s.buf.shape[:2];k_=max(w_/f.shape[1],h_/f.shape[0]);f=cv2.resize(f,(int(f.shape[1]*k_+.5),int(f.shape[0]*k_+.5)),interpolation=cv2.INTER_AREA if k_<1 else cv2.INTER_CUBIC);y_,x_=(f.shape[0]-h_)//2,(f.shape[1]-w_)//2;s.st0[...,:3]=f[y_:y_+h_,x_:x_+w_];s.done=-1
        if t>-.05 and s.done<lim:
            s.buf[...]=s.st0;cv=s.sf.getCanvas();s.base(cv);s.c.live(cv,max(0,min(t,lim)),max(s.d,.6));cv.restore();s.sf.flushAndSubmit() if hasattr(s.sf,'flushAndSubmit') else None;s.tx.up(s.buf);s.done=max(0.,t)
        I=[];hang=s.st['kind']=='stand'
        if s.crt:
            r=s.st['w']/s.st['h']/(s.cw/s.chh);wide=type(s.o).__name__=='S' and r<.98
            if wide: I+=[s.quad(s.tx,0,0,s.st['w']*1.02,s.st['h']*1.02,.002,kind=2,gain=0.,pr=.01,mul=(0,0,0)),s.quad(s.tx,0,0,s.st['w']*1.0,s.st['w']*s.chh/s.cw,.006,kind=2,gain=1.0,pr=.01)]      # an old set shows a wide picture whole, with black above and below: no word loses its first letter
            else: I.append(s.quad(s.tx,0,0,s.st['w']*1.02,s.st['h']*1.02,.004,kind=2,gain=1.0,pr=.01,uv=((1-r)/2,0,r,1)))
        elif s.scr: I.append(s.quad(s.tx,0,0,s.cw*s.u,s.chh*s.u,.004,kind=2,gain=1.5 if s.sc.name=='cinema' else 1.15,pr=.01))
        else:
            u0=t+.42 if s.t0>s.sc.a+.1 else 9.                                    # laid down on its own cue, not lying there from the start
            if u0<=0: return I
            e=out(u0/.5,3);lz=(1-e)*.16*s.st['w'];al=clamp(u0/.16)
            if not hang: w,h=s.c.w*s.u,s.c.h*s.u;I.append(s.quad(shade(s.g),w*.018+lz*.3,-h*.035-lz*.5,w*(1.16+.2*(1-e)),h*(1.20+.2*(1-e)),.008,kind=3,a=.72*al*(.4+.6*e),dw=0,pr=.0))
            I.append(s.quad(s.tx,0,0,s.cw*s.u,s.chh*s.u,.03+lz+.0025*(s.st['ix'] if s.st['kind']=='flat' else 0) if not hang else 0,kind=0,a=al,gain=.62 if s.sc.name=='study' and type(s.o).__name__ in('D','P','R','Q') else 1.,back=.05 if hang else .02,pr=.02))
            if hang:
                if not hasattr(s,'wire'): s.wire=s.T(np.full((4,4,4),(26,24,22,255),np.uint8))
                top=s.sc.ceil-s.P[2]-s.c.h*s.u/2
                for q in(-1,1): I.append(s.quad(s.wire,q*s.c.w*s.u*.38,s.c.h*s.u/2+top/2,.008,top,-.004,kind=0,gain=.8))
        return I
class Cloud3(Thing):
    """a wall of pictures, taken off the wall: they hang in the air and the camera goes through them"""
    def setup(s):
        L=O.WL[s.o.k];s.src=('DreamXD, Dream' if s.o.k!='verdict' else 'Geosquare, Stand-up Maths, The Game Theorists, Karl Jobst, Patches, SunnyV2, reefwon')+' · YouTube';s.Q=[];w=s.st['w']
        for i,n in enumerate(L):
            im=np.dstack([cv2.copyMakeBorder(cv2.resize(K.still(n)[...,:3],(960,540),interpolation=cv2.INTER_AREA),16,16,16,16,cv2.BORDER_CONSTANT,value=(238,244,247)),np.full((572,992),255,np.uint8)]);s.Q.append((s.T(im),((i%4)-1.5)*w*.40+s.r.uniform(-.06,.06)*w,(1-(i//4))*w*.235+s.r.uniform(-.03,.03)*w,[.34,-.30,.05,.58,-.12][(i*3)%5]*w*.55,s.r.uniform(-14,14)))
        s.lift=max(0,w*.36-s.P[2]);s.pose(0,0,s.lift,w*1.35,9,2,-1.4,.10)
    def items(s,t):
        t-=s.t0;I=[]
        for i,(tx,x,y,z,r) in enumerate(s.Q):
            e=E((t+.25-i*.05)/.8);h=s.st['w']*.36;q=s.quad(tx,x,y+s.lift+.02*math.sin(t*.7+i),h,h*572/992,z+(1-e)*s.st['w']*.9,kind=0,gain=1.05,back=.10,a=clamp((t+.25-i*.05)/.2));q['x']=yaw(q['x'],r*(1+1.5*(1-e)));I.append(q)
        return I
# ───────────── the food bar, as big as a person
class Food3(Thing):
    cont=True
    def setup(s):
        s.fw=s.st['w']*(.80 if s.sc.name=='evidence' else 1.);m=s.m=s.o.m;c=C.Food(s.o,St('navy',5,s.d));s.c=c;a=[]
        for u in(16,52): q=O.arr(O.IC);z=q.shape[1]//256;a.append(cv2.resize(q[27*z:36*z,u*z:(u+9)*z],(576,576),interpolation=cv2.INTER_NEAREST).astype(np.float32))
        f=a[1][...,3:]/255;b=a[0].copy();b[...,:3]=b[...,:3]*(1-f)+a[1][...,:3]*f;b[...,3]=np.maximum(b[...,3],a[1][...,3]);s.im=s.T(b.astype(np.uint8));W_=s.fw;s.k=W_/10*1.0;s.px=s.k/9
        s.lift=(max(s.k*.75,1.0)-s.P[2] if s.sc.floor else 0);s.DJ=c.DJ;S=np.zeros((13*300,190,4),np.uint8);S[...,:3]=(246,241,230)[::-1]
        for i,ch in enumerate('0123456789:.,'): a_,ox,oy,ad=K.word(ch,'mcb',224);x=int(95-ad/2+ox);y=int(i*300+235+oy);S[y:y+a_.shape[0],max(0,x):x+a_.shape[1],3]=a_[:,max(0,-x):]*255
        s.dg=s.T(S);l={'clock':'time since the game was launched','ticks':'this number decides every shake','repeat':'same seed, same shake','decode':'only one time fits this pattern'}.get(m);s.lb=None;s.n0=0
        if m=='decode' and s.o.seed in s.SAY: l,s.n0=s.SAY[s.o.seed]
        if l: a_,_,_,ad=K.word(l,'italic',120,.01);s.lb=(s.T(K.solid(a_,0xFFF6F1E6)),a_.shape[1]*W_/2100,a_.shape[0]*W_/2100)
        if m=='decode': s.src=c.src;s.ar=[s.T(K.solid(K.word(ch,'poster',300)[0],col)) for ch,col in(('+',0xFFF6F1E6),('–',0xFFF6F1E6),('0',0xFFF6F1E6))]
        if m in('clock','ticks','decode'): s.lift+=W_*.17;s.lift=max(s.lift,W_*(.46 if m=='ticks' else .40)+s.sc.zf+.2-s.P[2]) if s.sc.floor else s.lift;s.pose(0,0,s.lift-W_*(.175 if m=='ticks' else .13),W_*(1.42 if W_<s.st['w'] else 1.16),10,3,-1.2,.10)
        elif m=='macro': s.pose(0,-W_*.12,s.lift,W_*.70,16,3,-1.5,.08)
        elif m=='repeat': s.lift+=s.k*.9;s.pose(0,0,s.lift-s.k*.9,W_*1.2,10,3,-1.4)
        else: s.pose(0,0,s.lift,W_*1.18,-11,3,1.4)
    SAY={193:('a new moment, a new pattern',2),195:('the pattern gives the game clock',5),202:('two readings in a row fit only one time',3)}      # not the same reading three times
    BG=['day_2','desert_2','snow_6','mesa_7','theend_0','night_5','desert_6','day_5','snow_4','mesa_3','theend_4']
    def back(s):
        """the bar lies over the game, as it does for the player: a world behind it, out of focus"""
        w,h=s.st['w'],s.st['h'];n=s.BG[int(s.sc.a/6)%len(s.BG)];im=cv2.imread(str(HERE/f'assets/plates/{n}.png'))
        if im is None: s.bg=0;return
        im=cv2.resize(im,(960,540),interpolation=cv2.INTER_AREA);r=w/h;hh=min(540,int(960/r));ww=int(hh*r);im=im[(540-hh)//2:(540-hh)//2+hh,(960-ww)//2:(960-ww)//2+ww].astype(np.float32);im=cv2.GaussianBlur(im,(0,0),11);y,x=np.mgrid[0:hh,0:ww].astype(np.float32);v=1.05-.55*np.hypot(x/ww-.5,y/hh-.5)*1.3;L=max(1.,float(im.mean())/62);im=im*(v/L)[...,None]
        s.bg=s.T(np.dstack([im,np.full((hh,ww),255,np.float32)]).clip(0,255).astype(np.uint8))
    def digits(s,x,y,h,txt,I,a=1.,g=1.2):
        w=h*190/300*.80;X=-w*len(txt)/2
        for ch in txt:
            i='0123456789:.,'.find(ch)
            if i>=0: I.append(s.quad(s.dg,x+X+w/2,y,w/.80,h,.05,kind=1 if s.sc.name!='day' else 0,gain=g if s.sc.name!='day' else .5,back=.5,a=a,uv=(0,i/13,1,1/13),dw=0,pr=.004))
            X+=w
    def items(s,t):
        t-=s.t0;m=s.m;I=[]
        if s.st['kind']=='screen' and not s.sc.floor:
            if not hasattr(s,'bg'): s.back()
            if s.bg: I.append(s.quad(s.bg,0,0,s.st['w']*1.02,s.st['h']*1.02,.004,kind=2,gain=.95,pr=-3,keep=1,a=clamp((t+.5)/.4)))
        tk=int(O.fulltick(max(0,t),every=.34 if m=='jitter' else .5));W_=s.fw;code=None
        if m=='repeat': n=int(max(0,t)/.75);ph=(max(0,t)/.75)%1;q=(94733//49+n%4)*49;of=[{'+':-1,'0':0,'-':1}[v] for v in C.jolt(q)[::-1]] if ph<.6 else [0]*10;rows=[0,-s.k*1.7]
        elif m=='decode': pr_=max(2.6,s.d/max(1,int(s.d/2.6))+.6);n=int(max(0,t)/pr_)%8;j=s.DJ[((n+s.n0)*7+3)%len(s.DJ)];ph=max(0,t)%pr_;code=j['joltCode'][3:];of=[{'+':-1,'0':0,'-':1}[v] for v in code[::-1]];rows=[0]
        else: of=O.offs(tk,16);rows=[0]
        dim=clamp(1-(t/s.d*1.5-.5)) if m=='last' else 1.
        for y in rows:
            for i in range(10): e=E((t+.35-i*.03)/.7);I.append(s.quad(s.im,(4.5-i)*s.k*1.02,y+s.lift-of[i]*s.px+(1-e)*-1.2*s.k,s.k,s.k,(i%3-1)*.10*s.k if s.sc.floor else .02,kind=0,gain=1.25*dim,back=.12*dim,a=clamp(e*3)))
        if m in('clock','ticks'): T0=94733+max(0,t)*20;s.digits(0,s.lift-W_*.185,W_*.155,O.hms(T0),I);m=='ticks' and s.digits(0,s.lift-W_*.325,W_*.055,f'{int(T0)}',I,.9,.9)
        if m=='decode':
            for i,ch in enumerate(code): q=clamp((ph-.2-i*.04)/.12);q>0 and I.append(s.quad(s.ar['+-0'.find(ch)],(i-4.5)*s.k*1.02,s.lift-s.k*.98,s.k*.42,s.k*(.42 if ch!='-' else .12),.02,kind=0,gain=1,back=.35,a=q))
            q=out((ph-.8)/.3);q>0 and s.digits(0,s.lift-W_*.235,W_*.125,O.hms(j['uptime']),I,q)
        if s.lb: q=out((t-.5)/.5);y={'clock':-W_*.30,'ticks':-W_*.40,'repeat':-s.k*2.7,'decode':-W_*.335}[m];q>0 and I.append(s.quad(s.lb[0],0,s.lift+y,s.lb[1],s.lb[2],.05,kind=0,gain=.35,back=.95,a=q,dw=0,pr=.004))
        return I
# ───────────── luck, falling through the room
class Rain3(Thing):
    cont=True
    def setup(s):
        im=lambda n,z=512:cv2.resize((lambda a:a if a.shape[2]==4 else cv2.cvtColor(a,cv2.COLOR_BGR2BGRA))(cv2.imread(str(K.DREAM/f'assets/mc/item/{n}.png'),-1))[:16,:16],(z,z),interpolation=cv2.INTER_NEAREST);s.many=getattr(s.o,'m','') in('many','fair');k=type(s.o).__name__;s.k=k;W_=s.st['w'];s.lift=0
        s.im={n:s.T(im(n)) for n in('ender_pearl','string','leather','iron_nugget','quartz','fire_charge','gold_ingot','blaze_rod','ender_eye')}
        if k=='ITEMS':
            s.L=dict(goal=['ender_eye'],two=['ender_pearl','blaze_rod'],blaze=['blaze_rod'])[s.o.m];s.lab=[]
            for n in s.L: a,_,_,_=K.word({'ender_eye':'eyes of ender open the final door','ender_pearl':'ENDER PEARL','blaze_rod':'BLAZE ROD'}[n],'mc',150);s.lab.append((s.T(K.solid(a,0xFFF6F1E6)),a.shape[1],a.shape[0]))
            s.pose(.02*W_ if len(s.L)>1 else 0,0,-.04*W_,W_*(1.26 if len(s.L)>1 else .92),6 if len(s.L)>1 else 10,3,-1.3);return
        q=np.random.default_rng(5);s.pearl=set(q.choice(262,42,replace=False).tolist());s.P_=[(q.uniform(-1.1,1.1),q.uniform(-1.4,.9),q.uniform(0,1),q.uniform(0,6.3),q.uniform(.8,1.5)) for _ in range(262)]
        if s.many: s.fair=s.o.m=='fair';s.pose(0,0,0,W_*1.12,5,2,-.6)
        else: s.pose(0,0,0,W_*1.12,-9,2,1.3)
    def run(s,n):
        r=np.random.default_rng(900+n);k=int(r.binomial(262,20/423)) if s.fair else 42
        return (s.pearl if not s.fair else set(r.choice(262,k,replace=False).tolist()),r.integers(0,5,262))
    def spin(s,q,a): q['x']=yaw(q['x'],math.degrees(a));return q
    def items(s,t):
        t-=s.t0;I=[];W_=s.st['w'];nm=['string','leather','iron_nugget','quartz','fire_charge']
        if s.k=='ITEMS':
            for i,n in enumerate(s.L):
                x=(i-(len(s.L)-1)/2)*W_*.52;e=E((t+.12-i*.4)/.7);z=W_*.30
                if e<=0: continue
                for j in range(7): I.append(s.spin(s.quad(s.im[n],x,W_*.07+(1-e)*W_*.5+.015*math.sin(t*1.6+i)*W_,z,z,0,kind=0,gain=1.2,back=.16 if j==6 else .02,a=clamp(e*3),mul=(1,1,1) if j==6 else (.45,.45,.45)),math.sin(t*1.1+i)*.7));I[-1]['o']=I[-1]['o']+np.cross(I[-1]['x']/np.linalg.norm(I[-1]['x']),s.Y)*(j-6)*.0045*W_
                tx,w,h=s.lab[i];q=out((t-.3-i*.4)/.4);k=min(W_*.42/w,W_*.075/h);q>0 and I.append(s.quad(tx,x,-W_*.16,w*k,h*k,.04,kind=0,gain=.4,back=1.,a=q,pr=.05))
            return I
        if s.many:
            # all 262 trades at once, one square each. 'fair': an honest piglin plays them again and again (pearls really drawn at 20 in 423)
            C_,R_=22,12;c=W_*.0415;u=t+.1;T1=min(1.7,s.d*.45);n=0 if u<T1 or not s.fair else 1+int((u-T1)/.62);v=u if n==0 else (u-T1)%.62;w=s.run(n)
            for i in range(262):
                x,y=i%C_,i//C_;q=out((u-T1*.8*i/262)/.22) if n==0 else 1.
                if q<=0: continue
                pe=i in w[0];k=1.14 if pe else .80;f=1. if n==0 else out((v-.004*(x+y))/.12)
                I.append(s.quad(s.im['ender_pearl' if pe else nm[w[1][i]]],(x-(C_-1)/2)*c,s.lift+((R_-1)/2-y)*c+(1-q)*c,c*k*(.55+.45*f),c*k*(.55+.45*f),.03 if pe else 0,kind=0,gain=1.25 if pe else .8,back=.30 if pe else .02,a=q,mul=(1,1,1) if pe else (.50,.50,.50)))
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
