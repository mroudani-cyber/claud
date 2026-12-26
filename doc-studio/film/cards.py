"""Every item that can lie on a surface.  w,h = its size; poses = where the camera looks: (moment 0..1 of its time, x, y, zoom, roll);
bake(c) = what is printed for good; live(c,t,d) = what moves (t = seconds since its word)."""
from kit import *
import shots as O,json
from data.clock import jolt
R_=skia.Rect.MakeXYWH
INK_,RED_,GRN_,YEL=0xFF1A181B,0xFFCF2A1E,0xFF1E8A3C,0xFFFFE23A
class Card:
    src='';kindT=None
    def __init__(s,o,st): s.o,s.st=o,st;s.th=TH[st.kind];s.dark=st.kind not in PAPERS;s.sd=st.r.integers(1,9999);s.r=np.random.default_rng(s.sd);s.w,s.h=1500,900;s.poses=[(0,0,0,1.,0)];s.setup()
    def setup(s): pass
    def bake(s,c): pass
    def live(s,c,t,d): pass
    def fitz(s,k=.80,v=.76): return min(W*k/s.w,H*v/s.h)
# ───────────── words
class Words(Card):
    def setup(s):
        o=s.o;slam=o.style=='slam';K=s.th['kinds'];s.k=K[int(s.st.nT)%len(K)];s.st.nT+=1;ph=None;s.men=None
        if slam and s.k in('note','pen','typed'): s.k=K[-1] if K[-1]!='note' else 'cut'
        s.depth=s.k=='depth' or (slam and s.k in('ink','spray'));kind={'depth':'ink','note':'ink'}.get(s.k,s.k);ink,acc=s.th['ink'],s.th['acc']
        if s.k=='note': ink,acc=INK_,RED_
        if s.k=='cut' and not s.dark and s.st.kind=='map': ink=0xFFF7F0DF
        if s.k=='cut' and s.st.kind=='lime': ink=0xFFFBFBF4
        if s.k=='spray' and s.st.kind=='planks': ink=0xFFF1E8D6
        solemn=o.x in('A SEPARATE MATTER','NOT OUR STORY')
        if solemn: s.depth=False;kind='typed' if not s.dark else 'light'
        s.sub=o.sub;q=s.x_=o.x;w=1560 if slam else 1420;s.ty=Ty(q,kind,w,ink,acc,s.sd,maxs=620 if slam else 430,photo=['qvcnEsA2mL8_1','Wt1J9FGGqOU_3','WJw_PtZpnnQ_1','qvcnEsA2mL8_3'][s.sd%4],maxh=760 if slam else 640)
        s.w=max(s.ty.w,700)+(220 if s.k=='note' else 0);s.h=s.ty.h+(120 if s.sub else 0)+(190 if s.k=='note' else 0);s.dy=-60 if s.sub else 0
        if s.depth and not solemn: s.men=['Dream'] if len(q)>4 or not slam else ['Dream','Sapnap','GeorgeNotFound']
        z=s.fitz(.80,.70);rl=s.r.uniform(-3,3);s.poses=[(0,0,0,z*(1.30 if slam else .97),rl),(.02,0,0,z*(1.02 if slam else 1.05),rl*.3)] if slam else [(0,0,0,z,rl)]
        if s.k=='light': s.subst=('italic',0xFFFFF0CF)
        elif s.k=='note' or kind in('ink','photo','pen','typed'): s.subst=(['italic','typed','pen','fine'][s.sd%4],INK_ if (ink&255)<120 or s.k=='note' else ink)
        else: s.subst=(['italic','typed','fine'][s.sd%3],s.th['ink'])
    def bake(s,c):
        if s.k=='note': put(c,paper(s.w+60,s.h+60,['f3ead6','efe2c4','f6f1e6'][s.sd%3],s.sd,torn=26),0,0,18,.6);tapebit(c,s.r.uniform(-200,200),-s.h/2-20,s.r.uniform(-6,6))
    def live(s,c,t,d):
        c.save();c.translate(0,s.dy);s.ty.draw(c,t);c.restore();y=s.dy+s.ty.h/2
        if s.sub:
            q=out((t-.34)/.5);st,col=s.subst;mode=PLUS if s.k=='light' else None;tx(c,s.sub,0,y+104+(1-q)*14,st,74 if st!='typed' else 58,col,.5,q*(.85 if s.k=='light' else 1),mode=mode,fit=max(1000,s.ty.w*.96))
        if s.men:
            k=int(t*12);n=len(s.men);e=out((t-.12)/.55)
            for i,m in enumerate(s.men): X=s.ty.w*(.30-.24*i) if n==1 or i else s.ty.w*.18;X-=(1-e)*520;stick(c,('man',(m,k+i*3,520)),X+(t*16),s.ty.h*.5+s.dy-min(s.ty.h*.33,170)+30,min(s.ty.h*.98,470)*(1 if m=='Dream' else .86),3*math.sin(k*.9+i),14)
class Date(Card):
    """a tear-off calendar, a rubber stamp or a printed dateline"""
    def setup(s):
        x=s.o.x;s.v=[0,1,2][s.st.nY%3];s.st.nY+=1;p=x.replace(',','').split(' ');s.mon=p[0];s.year=p[-1];s.day=p[1] if len(p)==3 else ''
        if s.v==0: s.w,s.h=1500,820;s.poses=[(0,0,0,1.06,s.r.uniform(-3,3))]
        elif s.v==1: s.ty=Ty(x,'ink',1180,0xFFB4231C if not s.dark else 0xFFB4231C,0xFFB4231C,s.sd,pair=('typed','typed'),maxs=300,step=0);s.w,s.h=1500,760;s.poses=[(0,0,0,1.10,s.r.uniform(-4,4))]
        else: s.ty=Ty(x,'ink',1330,INK_,INK_,s.sd,pair=('serif','bookit'),maxs=320);s.w,s.h=1600,800;s.poses=[(0,0,0,1.02,s.r.uniform(-2,2))]
    def bake(s,c):
        if s.v==0:
            X=-430
            for i in(3,2,1): put(c,paper(560,660,'e4dcc8',i),X+i*7,i*8,8,.4,rot=i*.9)
            a=paper(560,660,'f7f1e4',s.sd);a[:170,:,:3]=np.clip(a[:170,:,:3]*bgr(0xFFBE2A20)/235.,0,255);put(c,a,X,0,18,.55);tx(c,s.mon,X,-212,'caps',150,0xFFFDF6E8,.5,fit=480)
            for q in(-150,150): c.drawCircle(X+q,-312,13,paint(0xFF2a2624));c.drawRoundRect(R_(X+q-7,-362,14,64),7,7,paint(0xFFB9BBC0))
            tx(c,s.year if not s.day else s.day,X,150 if s.day else 110,'poster',360 if s.day else 210,INK_,.5,worn=1);tx(c,s.year if s.day else 'THIS MONTH' if 0 else '',X,278,'serif',92,0xFF6a6258,.5)
            put(c,paper(840,430,'f3ead6',s.sd+3,torn=20),330,20,14,.55,rot=1.5)
        elif s.v==1: put(c,paper(1460,700,'f1e7d0',s.sd,torn=18),0,0,18,.6);[c.drawLine(-640,-230+i*92,640,-230+i*92,paint(0xFF7FA3BE,.45,w=2)) for i in range(6)]
        else: put(c,paper(1560,740,'f5efe2',s.sd),0,0,18,.6);c.drawLine(-690,-290,690,-290,paint(INK_,.9,w=7));c.drawLine(-690,-276,690,-276,paint(INK_,.9,w=2));c.drawLine(-690,290,690,290,paint(INK_,.9,w=2))
    def live(s,c,t,d):
        sub=s.o.sub
        if s.v==0:
            L=wrap(sub or s.o.x.title(),'serif',78,720);c.save();c.translate(330,20);c.rotate(1.5);n=0
            for i,l in enumerate(L):
                X=-360
                for w in l.split(' '): q=out((t-.15-n*.07)/.4);X+=tx(c,w+' ',X,-(len(L)-1)*46+i*92+24+(1-q)*10,'serif',78,INK_,0,q)+18;n+=1
            c.restore()
            q=out((t-.35)/.5);s.day and trace(c,pen_path([(-430+math.cos(a)*180*(1+.02*a),30+math.sin(a)*165) for a in np.linspace(-2.2,4.7,24)],s.sd),q,RED_,12,MULT,.85)
        elif s.v==1:
            u=clamp((t-.02)/.16);z=1.5-.5*u*u;c.save();c.rotate(-4);c.scale(z,z);a=clamp(u*1.6)
            if a>0:
                c.saveLayerAlpha(None,int(a*235));s.ty.draw(c,9,True);R=R_(-s.ty.w/2-46,-s.ty.h/2-44,s.ty.w+92,s.ty.h+88);q=paint(0xFFB4231C,.9,w=11);c.drawRoundRect(R,22,22,q);c.restore()
            c.restore();tx(c,sub,0,s.ty.h/2+150,'typed',62,INK_,.5,out((t-.4)/.5),fit=1280)
        else:
            c.save();c.translate(0,-40);s.ty.draw(c,t);c.restore();tx(c,sub,0,s.ty.h/2+110,'bookit',72,INK_,.5,out((t-.4)/.5),fit=1320)
class Num(Card):
    """a mechanical counter, a printed figure or a chalk sum"""
    def setup(s):
        o=s.o
        if o.fmt=='clock': v=int(o.v);s.F=f'{v//3600}:{v//60%60:02d}:{v%60:02d}'
        else: s.F=o.fmt.format(o.v)
        nd=len(s.F);s.v='roll' if s.dark and s.st.kind not in('chalk',) else 'print';s.lab=o.l
        if nd>16: s.v='print'
        z=min(400,int(1640/(nd*.52)));s.z=z;s.st_='poster';s.cw=int(z*.56);s.W_=[s.cw if ch.isdigit() else int(word(ch,'poster',z)[3]+z*.05) for ch in s.F];tot=sum(s.W_);s.w=max(tot,900)+240;s.h=z*1.0+330;s.tot=tot;k=min(W*.82/s.w,1.35);s.poses=[(0,-s.w*.10,0,k*1.08,s.r.uniform(-2.5,2.5)),(.25,0,0,k,0)] if s.r.random()<.5 else [(0,0,0,k,s.r.uniform(-2.5,2.5))]
        s.ink=0xFFF7F3E8 if s.v=='roll' or (s.th['ink']&255)>120 else s.th['ink'];s.D={ch:line_img(ch,'poster',z,s.ink) for ch in set(s.F+'0123456789')}
        s.y0=-20
    def bake(s,c):
        z=s.z
        if s.v=='roll':
            hh=z*1.34;R=R_(-s.tot/2-64,s.y0-hh/2-44,s.tot+128,hh+88);c.drawRoundRect(R.makeOffset(12,24),26,26,paint(0xFF000000,.7,blur=22));c.drawRoundRect(R,26,26,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(0,R.top()),(0,R.bottom())],[0xFF5b5e63,0xFF2c2e32,0xFF3b3d42],[0,.5,1])));c.drawRoundRect(R.makeInset(3,3),24,24,paint(0xFFFFFFFF,.25,w=2))
            for q in(-1,1):
                for r in(-1,1): X,Y=q*(s.tot/2+36),s.y0+r*(hh/2+20);c.drawCircle(X,Y,11,paint(0xFF8b8e94));c.drawLine(X-7,Y-5,X+7,Y+5,paint(0xFF25262a,1,w=3))
        l=s.lab;put(c,paper(min(s.w,ft('typed',54).getlength(l)+110),104,'f3ead6',s.sd,torn=8),0,s.y0+z*.72+126,9,.5,rot=s.r.uniform(-1.6,1.6))
    def live(s,c,t,d):
        z=s.z;X=-s.tot/2;n=len(s.F);hh=z*1.34;T=min(1.5,.35+d*.45);nd=sum(ch.isdigit() for ch in s.F);k=0
        for i,ch in enumerate(s.F):
            w=s.W_[i];im,ox,oy,ad,sh=s.D[ch]
            if s.v=='roll' and ch.isdigit():
                R=R_(X+3,s.y0-hh/2,w-6,hh);c.save();c.clipRect(R,True);c.drawRect(R,skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,s.y0-hh/2),(0,s.y0+hh/2)],[0xFF060607,0xFF24262a,0xFF26282c,0xFF060607],[0,.3,.7,1])))
            dg=ch.isdigit()
            if dg:
                q=out(t/(T*(.55+.45*k/max(nd-1,1))),3);tv=int(ch)+10*(1+(nd-k)%3);v=tv*q;a=int(v);f=v-a;f=f*f*(3-2*f) if q>.97 else f;k+=1
                for j in(0,1):
                    y=s.y0+(j-f)*hh*.94;al=1-abs(y-s.y0)/(hh*.62)
                    if al>0: im2,ox2,oy2,ad2,sh2=s.D[str((a+j)%10)];p=skia.Paint(Alphaf=clamp(al*1.35) if s.v=='roll' else clamp(al*2-.7));(s.ink&255)<120 and p.setBlendMode(MULT);c.drawImageRect(im2,R_(X+w/2-ad2/2+ox2,y-sh2[0]/2,sh2[1],sh2[0]),SMP,p)
            else: p=skia.Paint(Alphaf=out(t/.4));(s.ink&255)<120 and p.setBlendMode(MULT);yb=s.y0+z*.43;c.drawImageRect(im,R_(X+w/2-ad/2+ox,yb+oy,sh[1],sh[0]),SMP,p)
            if s.v=='roll' and dg: c.restore()
            X+=w
        tx(c,s.lab,0,s.y0+z*.72+144,'typed',54,INK_,.5,out((t-.3)/.4),fit=s.w-90)
        if s.v=='print': trace(c,pen_path([(-s.tot/2,s.y0+z*.56),(0,s.y0+z*.60),(s.tot/2,s.y0+z*.55)],s.sd),out((t-T*.8)/.4),s.th['acc'],13,None if (s.ink&255)>120 else MULT,.9)
class Quote(Card):
    """his words, set like a page of a book; the marker follows the voice"""
    def setup(s):
        o=s.o;s.par='paraphrase' in o.src;x=o.x if s.par else '“'+o.x+'”';s.v=(s.sd%3) if len(x)<120 else 0;s.st_=['fine','typed','bookit'][s.v];z=112 if len(x)<60 else 92 if len(x)<110 else 76 if len(x)<160 else 62
        if s.st_=='typed': z=int(z*.80)
        s.z=z;s.L=wrap(x,s.st_,z,1290);s.lh=z*(1.26 if s.v!=1 else 1.5);s.h=len(s.L)*s.lh+330;s.w=1600;k=min(1.10,H*.84/s.h);s.poses=[(0,-60,-20,k*1.05,s.r.uniform(-3,3)),(.12,0,10,k,0)];s.col=INK_;s.kw=s.key();s.src=''
    def key(s):
        w=re.findall(r"[a-z’']+",s.o.x.lower());return None
    def bake(s,c):
        put(c,paper(s.w,s.h,['f6f0e2','f2e8d2','f7f3ea'][s.v],s.sd,torn=0 if s.v!=1 else 16),0,0,20,.6);y0=-s.h/2
        if s.v==0: tx(c,'“',-s.w/2+44,y0+250,'serif',330,s.col,0,.16)
        if s.v==1: [c.drawCircle(-s.w/2+52,y0+q,17,paint(0xFF15120f,.85)) for q in(120,s.h/2,s.h-120)]
        if s.v==2: c.drawRect(R_(-s.w/2+58,y0+90,8,s.h-250),paint(s.col,.9))
        y=s.h/2-92;c.drawLine(-650,y-52,650,y-52,paint(INK_,.4,w=2));a=tx(c,s.o.who.upper(),-650,y+14,'uib',38,s.col,track=.06);tx(c,s.o.src,-650+a+44,y+14,'italic',42,0xFF5b544c,fit=1290-a-44)
        for q in(-1,1): tapebit(c,q*(s.w/2-40),-s.h/2+20,45*q,190)
    def live(s,c,t,d):
        n=0;tot=len(s.o.x.split());sp=min(.24,max(.05,(d-.7)/max(tot,1)*.80));y=-s.h/2+130+s.z*.5
        for i,l in enumerate(s.L):
            X=-650;tw=ft(s.st_,s.z).getlength(l);wc=len(l.split(' '));q=clamp((t-.12-n*sp)/(wc*sp))
            if q>0: c.drawRect(R_(X-10,y-s.z*.74,(tw+20)*q,s.z*.98),paint(YEL if s.o.side!='D' else 0xFFC7F27A,.78,mode=MULT))
            tx(c,l,X,y,s.st_,s.z,INK_);n+=wc;y+=s.lh
class Versus(Card):
    def setup(s): s.w,s.h=1860,860;s.poses=[(0,-330,0,1.12,-2),(.14 if s.o.win is None else .05,0,0,.96,1)];s.n=s.r.integers(0,9)
    def bake(s,c):
        for q,(x,col) in enumerate(((-470,'efe6d3'),(470,'efe6d3'))):
            put(c,paper(860,760,col,s.sd+q,torn=20),x,[-14,14][q],22,.62,rot=[-1.6,1.4][q])
            l=s.o.b if q else s.o.a;b=s.o.sub[q];c.save();c.translate(x,[-14,14][q]);c.rotate([-1.6,1.4][q]);P,w,h=lockup(l,720,'poster','italic',300,maxh=430)
            for t,st,z,a,y in P: im,ox,oy,ad,sh=line_img(t,st,z,0xFF1F1B18,.01);c.drawImageRect(im,R_(a+ox,y-(60 if b else 0)+oy,sh[1],sh[0]),SMP)
            c.restore()
    def live(s,c,t,d):
        for q,x in enumerate((-470,470)):
            b=s.o.sub[q];b and tx(c,b,x,270,'italic',74,0xFF1F1B18,.5,out((t-.25-.25*q)/.4),rot=[-1.6,1.4][q],fit=740)
        w=s.o.win
        if w is not None:
            q=out((t-.45)/.5);X=470 if w else -470;c.drawRect(R_(-X-480,-450,960,900),paint(0xFF000000,.42*q));trace(c,ring(900,560,s.sd),q,0xFFFFE9A8,15,a=.95) if 0 else None
            c.save();c.translate(X,10);trace(c,ring(860,520,s.sd),q,0xFFC9281D,13,a=.95);c.restore()
# ───────────── pictures
def cred(id_):
    if id_[0]=='w' and id_[1:].isdigit(): from webcred import webcred;return webcred(id_)
    try: import refs;return refs.credit(id_,O.CRED.get(id_,''))
    except ImportError: return O.CRED.get(id_,'')+' / YouTube'
class Photo(Card):
    def setup(s):
        n=s.o.n[3:-4];s.n=n;s.id=s.o.id;s.src=cred(s.id);s.hud=s.o.mv=='hud';s.v=9 if s.hud else [0,1,2,3][s.st.nS%4];s.st.nS+=1;s.im=still(n);s.w,s.h=1600,900
        r=s.r.uniform(-2.5,2.5);dx={'left':-1,'right':1}.get(s.o.mv,s.r.choice([-1,1]))
        if s.v==9: s.poses=[(0,0,0,1.10,r),(.30,(.553-.5)*1600,(.936-.5)*900-40,3.3,0)]
        elif s.v==1: s.poses=[(0,-90*dx,-20,1.30,r),(.02,70*dx,10 if s.o.mv!='down' else 70,1.42,r*.3)]
        elif s.v==2: s.poses=[(0,0,0,1.02,r)]
        else: s.poses=[(0,-60*dx,-10,1.10,r),(.02,30*dx,0,1.17,r*.4)]
        s.pr=s.print_()
    def print_(s):
        a=cv2.resize(s.im,(1600,900),interpolation=cv2.INTER_CUBIC);b=a[...,:3].astype(np.float32);b=b+(b-cv2.GaussianBlur(b,(0,0),2.2))*.5;g=np.random.default_rng(s.sd).normal(0,1,(900,1600,1)).astype(np.float32);p=tiled(tex('Paper001'),1600,900,s.sd)/236.;y,x=np.mgrid[0:900,0:1600].astype(np.float32);v=1-.20*np.clip(np.hypot((x-800)/1000,(y-450)/640)-.45,0,1)
        a[...,:3]=np.clip((b*.93+9+g*4)*p*v[...,None],0,255);return a
    def bake(s,c):
        if s.v==2:                                                         # a strip of film: the same recording, before and after
            put(c,solid(np.ones((1130,5300),np.float32),0xFF131113),0,0,20,.6)
            for i in range(60): X=-2600+i*88;[c.drawRoundRect(R_(X,Y,46,58),9,9,paint(0xFFE9DFC6 if not s.dark else 0xFF77716a,.92)) for Y in(-540,482)]
            A=[q for q in('1','2','3','default') if (DREAM/f'assets/th/{s.id}_{q}.jpg').exists() and f'{s.id}_{q}'!=s.n and not(s.id=='f_0F8P9N_t8')];
            for i,q in enumerate(A[:2]): im=cv2.resize(still(f'{s.id}_{q}'),(1600,900));put(c,im,[-1690,1690][i],0,0)
            put(c,s.pr,0,0,0);tx(c,'► 21A',-780,-462,'code',30,0xFFE8A13A);return
        b=34;put(c,paper(1600+2*b,900+2*b+(90 if s.v==3 else 0),'f8f5ee',s.sd,con=1.1),0,45 if s.v==3 else 0,22,.62);put(c,s.pr,0,0,0)
        g=skia.GradientShader.MakeLinear([(-800,-450),(300,450)],[0x26FFFFFF,0x05FFFFFF,0],[0,.4,.6]);c.drawRect(R_(-800,-450,1600,900),skia.Paint(Shader=g))
        if s.v==0: pin(c,s.r.uniform(-60,60),-452)
        elif s.v==3: tapebit(c,-790,-450,-42);tapebit(c,790,-450,42)
        else: tapebit(c,s.r.uniform(-300,300),-484,s.r.uniform(-5,5))
    def live(s,c,t,d):
        if s.hud: c.save();c.translate((.553-.5)*1600,(.936-.5)*900);trace(c,ring(182,54,s.sd),out((t-d*.42)/.5),0xFFE8291C,6.5,a=.95);c.restore()
class Grid(Card):
    def setup(s):
        L=O.WL[s.o.k];s.L=L;s.w,s.h=2700,1300;s.src='Stills and thumbnails: '+('DreamXD, Dream' if s.o.k!='verdict' else 'as uploaded by each channel')+' / YouTube';s.poses=[(0,-620,-240,1.20,-4),(.03,330,160,.98,2),(.55,0,0,.72,0)] if s.st.d0>3 else [(0,-300,-60,.98,-4),(.05,160,60,.84,1)]
    def bake(s,c):
        for i in s.r.permutation(len(s.L)):
            n=s.L[i];x=(i%4-1.5)*660+s.r.uniform(-26,26);y=(i//4-1)*410+s.r.uniform(-20,20);im=cv2.resize(still(n),(600,338),interpolation=cv2.INTER_AREA);p=paper(632,370,'f8f5ee',i,con=1.1);p[16:354,16:616]=im;put(c,p,x,y,13,.6,rot=s.r.uniform(-4,4));pin(c,x,y-172,[0xFFC9261B,0xFF2f7d3a,0xFFE8B04A][i%3])
class Page(Card):
    """a page from the web, printed out"""
    def setup(s):
        o=s.o;s.w,s.h=1760,1040;s.src='Page: '+o.u;x,y,w,h=o.r;s.z=z=min(1560/w,800/h,2.5);s.hl=o.k not in('top','grid','avatar','chart','list');im=cv2.imread(str(DREAM/'assets'/o.n));f=im.shape[1]/1600
        if o.n=='yt_mw.png': t=cv2.resize(cv2.imread(str(DREAM/'assets/th/Q934KcLk9gM_default.jpg')),(int(1112*f),int(628*f)));Y,X=int(78*f),int(16*f);im[Y:Y+t.shape[0],X:X+t.shape[1]]=t
        cw,ch=1700/z,980/z;x0=clamp(x+w/2-cw/2,0,max(0,1600-cw));y0=clamp(y+h/2-ch/2,0,max(0,im.shape[0]/f-ch));s.reg=((x-x0)*z-850,(y-y0)*z-490,w*z,h*z);M=np.float32([[z/f,0,-x0*z],[0,z/f,-y0*z]]);a=cv2.warpAffine(im,M,(1700,980),flags=cv2.INTER_CUBIC if z/f>1 else cv2.INTER_AREA,borderValue=(250,250,250));p=tiled(tex('Paper001'),1700,980,3)/240.;s.im=np.dstack([np.clip(a*.95*p+4,0,255).astype(np.uint8),np.full((980,1700),255,np.uint8)])
        rx,ry,rw,rh=s.reg;r=s.r.uniform(-3,3);s.poses=[(0,0,0,.92,r),(.16,rx+rw/2,ry+rh/2,min(1.5,W*.86/rw,H*.66/rh),r*.2)]
    def bake(s,c):
        put(c,paper(1500,1000,'efe7d6',s.sd+2),60,40,16,.5,rot=5);put(c,paper(s.w,s.h,'fbfaf5',s.sd,con=1.1),0,0,20,.6);put(c,s.im,0,6,0);tx(c,s.o.u,-840,-496,'code',22,0xFF6d6860)
    def live(s,c,t,d):
        if s.hl: x,y,w,h=s.reg;c.save();c.translate(x+w/2,y+6+h/2);trace(c,ring(w*1.04+30,h*1.12+34,s.sd),out((t-min(1.,d*.3))/.7),RED_,11,MULT,.9);c.restore()
class Doc(Card):
    def setup(s):
        o=s.o;f=O.page(o.doc,o.n);im=cv2.imread(str(DREAM/'assets'/f));s.src=f'{O.NAME[o.doc]}, p. {o.n}';R=o.R;x0=min(r[0] for r in R);x1=max(r[2] for r in R);y0,y1=R[0][1],R[-1][3];s.z=z=min(1420/max(x1-x0,240),3.3);s.w,s.h=612*z,792*z;s.im=cv2.resize(im,(int(s.w),int(s.h)),interpolation=cv2.INTER_AREA if im.shape[1]>s.w else cv2.INTER_CUBIC)
        s.fx,s.fy=((x0+x1)/2-306)*z,((y0+y1)/2-396)*z;r=s.r.uniform(-4,4);s.poses=[(0,s.fx*.4,s.fy+ (260 if s.fy<0 else -260),.72,r),(.10,s.fx,s.fy+14,1.0,r*.2)]
    def bake(s,c):
        for i in(2,1): put(c,paper(s.w,s.h,'ddd3bd',i),i*18,i*22,14,.45,rot=i*1.8*(-1 if s.sd%2 else 1))
        p=tiled(tex('Paper001','f8efdc',1.02,1.3),int(s.w),int(s.h),s.sd)/255.;put(c,np.dstack([np.clip(s.im*p,0,255).astype(np.uint8),np.full(s.im.shape[:2],255,np.uint8)]),0,0,22,.6)
        c.drawRoundRect(R_(-s.w/2+40,-s.h/2-24,26,120),13,13,paint(0xFF8d9096,1,w=7))
    def live(s,c,t,d):
        z=s.z;o=s.o
        for i,r in enumerate(o.R):
            q=ss((t-.55-i*.4)/.55)
            if q>0: c.drawRect(R_((r[0]-2-306)*z,(r[1]-.6-396)*z,(r[2]-r[0]+4)*z*q,(r[3]-r[1]+1.4)*z),paint(YEL if o.doc!='critique' else 0xFFB5F26A,.95,mode=MULT))
        q=out((t-.9-len(o.R)*.4)/.5);x0=min(r[0] for r in o.R);y1=o.R[-1][3];x1=o.R[-1][2];trace(c,pen_path([((o.R[-1][0]-306)*z,(y1-396)*z+1.5*z+2),((x1-306)*z,(y1-396)*z+1.2*z+1)],s.sd,2),q,RED_,5,MULT,.85)
# ───────────── charts and little machines from the first cut, now drawn in ink on paper
LIGHT=dict(INK=INK_,MUT=0xFF6d655a,GRN=GRN_,RED=RED_,AMB=0xFFB46A08,PAP=INK_);BLUE=dict(INK=0xFFF2F6FF,MUT=0xFFA9C3E2,GRN=0xFFB6F27C,RED=0xFFFF7A66,AMB=0xFFFFD34A,PAP=0xFFFFFFFF);DARK=dict(INK=0xFFF6F3EC,MUT=0xFFA5A19a,GRN=0xFF9BE80C,RED=0xFFFF4438,AMB=0xFFFFB02E,PAP=0xFFFFFFFF)
class _P:
    def __init__(s,c,cam,pos=(0,0,0),r=(0,0,0),k=1): s.c,s.p=c,pos
    def __enter__(s): z=1500/max(300,1500+s.p[2]);s.c.save();s.c.translate(W/2+s.p[0]*z,H/2+s.p[1]*z);s.c.scale(z,z);return s.c
    def __exit__(s,*a): s.c.restore()
_gt=G.text;_cr=['']
def _text(c,s,x,y,n='sans',z=40,col=None,a=1.,al=0,tr=0,sh=0,p=None): _gt(c,s,x,y,n,z,O.INK if col is None or plain(col)!=col else col,a,al,tr,0,p)
O.text=_text;O.dust=O.shade=O.under=lambda *a,**k:None;O.bg=lambda *a,**k:None;O.plane=_P;O.handheld=lambda *a,**k:(0,0);O.credit=lambda c,s,t,a=1.:_cr.__setitem__(0,s)
class Ink(Card):
    sheet='graph';theme=LIGHT;clip=None;z0=.94;tail=0
    def setup(s):
        k=type(s.o).__name__;s.w,s.h=1920,1080;s.k=k;s.theme=LIGHT
        s.sheet={'CLOCK':'graph','HIST':'graph','BARS':'ledger','ODDS':'ledger','GROW':'graph','MATCH':'fan','CODE':'fan','FRAMES':'film','MENU':'photo','LAG':'photo','HUD':'photo','TW':None,'FALL':'photo','TWO':None}.get(k,'cream')
        if k=='CLOCK' and s.st.kind in('blue','navy') : s.sheet='blue'
        if s.sheet=='blue': s.theme=BLUE
        if s.sheet in('film','photo'): s.theme=DARK
        s.o.seed=int(s.sd)%8;m=getattr(s.o,'m','');r=s.r.uniform(-2.5,2.5);s.poses=[(0,0,0,.93,r),(.04,0,0,.97,r*.2)]
        s.src={'CLOCK':'Data: Dart Spark’s team, re-verified for this film','HIST':'Our simulation, from the report’s published odds (20/423)','MENU':'Illustration','LAG':'Illustration','FALL':'Reconstruction, built with the game’s textures','GROW':'Illustration of growth, not exact monthly figures','TW':'Re-typeset: the original tweet was deleted. Wording reported by PC Gamer','HUD':'Interface rebuilt with the game’s own textures','FRAMES':'Illustration'}.get(k,'')
        if k=='CLOCK' and m.startswith('ideal'): s.src='How an uncut recording should look'
        if k=='CLOCK' and m in('crash','iron','full','patch','boat','george','long','ladder'): fx={'crash':(-60,60),'iron':(-60,0),'full':(120,-40),'patch':(120,0),'boat':(-40,0),'george':(100,0),'long':(60,0),'ladder':(-260,60)}[m];s.poses=[(0,0,0,.90,r),(.30,fx[0],fx[1],1.16,0)]
    def bake(s,c):
        W2,H2=1920,1080
        if s.sheet is None: return
        if s.sheet in('graph','blue','ledger','cream'):
            p=paper(W2+40,H2+40,{'graph':'f1eee0','blue':'1d4c84','ledger':'eee6cd','cream':'f4eddc'}[s.sheet],s.sd,torn=0);put(c,p,0,0,22,.62);col={'graph':0xFF7FB0A8,'blue':0xFFBFD9F5,'ledger':0xFF9CB7A0,'cream':0xFFd8cdb4}[s.sheet]
            if s.sheet in('graph','blue'):
                for i in range(49): c.drawLine(-960+i*40,-560,-960+i*40,560,paint(col,.50 if i%5==0 else .22,w=2 if i%5==0 else 1.2))
                for i in range(29): c.drawLine(-980,-560+i*40,980,-560+i*40,paint(col,.50 if i%5==0 else .22,w=2 if i%5==0 else 1.2))
            if s.sheet=='ledger': [c.drawLine(-980,-560+i*62,980,-560+i*62,paint(col,.5,w=2)) for i in range(19)];c.drawLine(-840,-560,-840,560,paint(RED_,.35,w=3))
            for q in(-1,1): tapebit(c,q*900,-520,40*q)
        if s.sheet=='fan':
            put(c,paper(W2+140,H2+60,'f3f3e8',s.sd),0,0,22,.6)
            for i in range(0,19,2): c.drawRect(R_(-1030,-570+i*60,2060,60),paint(0xFFBFDCC0,.45,mode=MULT))
            for i in range(20): [c.drawCircle(q*996,-540+i*57,11,paint(0xFF14120f,.75)) for q in(-1,1)]
        if s.sheet=='film':
            put(c,solid(np.ones((H2+60,W2+400),np.float32),0xFF131113),0,0,22,.6);[c.drawRoundRect(R_(-1150+i*88,Y,46,58),9,9,paint(0xFFE9DFC6,.9)) for i in range(27) for Y in(-552,494)]
        if s.sheet=='photo': put(c,paper(W2+70,H2+70,'f8f5ee',s.sd,con=1.1),0,0,22,.62);tapebit(c,-960,-540,-42);tapebit(c,960,-540,42)
    def live(s,c,t,d):
        for k,v in s.theme.items(): setattr(O,k,v)
        G.CUR[0]=None;c.save();c.translate(-W/2,-H/2);c.clipRect(skia.Rect.MakeWH(W,H),True);t=max(t,.001)
        if s.sheet=='photo': c.drawRect(skia.Rect.MakeWH(W,H),paint(0xFF08090b))
        if s.k in('GROW','CLOCK','HIST','BARS','ODDS') and s.sheet!='photo': pass
        s.o.draw(c,t,d);c.restore()
class Printout(Ink):
    """code, typed by a line printer"""
    def setup(s): super().setup();s.L=s.o.TX[s.o.m];s.sheet='fan';r=s.r.uniform(-2,2);s.poses=[(0,-200,-120,1.12,r),(.08,-40,10,.98,0)];s.src=''
    def live(s,c,t,d):
        n=int(clamp((t-.05)/min(d*.7,2.8))*sum(len(l)+1 for l in s.L))
        for i,l in enumerate(s.L):
            q=l[:max(0,n)];n-=len(l)+1
            if q.strip():
                com=q.startswith('#');h=q.find('#') if not com else -1;y=-250+i*100;a=q if h<0 else q[:h];x=-880;tx(c,a,x,y,'typed' if com else 'code',60 if com else 54,0xFF6a645b if com else INK_)
                if h>0: tx(c,q[h:],x+ft('code',54).getlength(q[:h]),y,'code',54,0xFF6a645b)
# ───────────── the food bar
class Food(Card):
    """ten drumsticks, cut out and laid in a row.  they twitch exactly the way the game twitches them"""
    def setup(s):
        m=s.o.m;s.m=m;s.k=16;s.w=1600;s.h=760 if m!='macro' else 420;r=s.r.uniform(-2,2);s.src='';s.poses={'macro':[(0,-420,0,2.0,r*2),(.03,380,0,1.85,-r)],'jitter':[(0,0,0,1.16,r)],'repeat':[(0,0,0,1.08,r)],'decode':[(0,0,-120,1.28,r),(.38,0,60,1.12,0)],'last':[(0,0,0,1.2,r)]}.get(m,[(0,0,-90,1.24,r),(.20,0,40,1.10,0)])
        im=[]
        for u in(16,52):
            a=O.arr(O.IC);z=a.shape[1]//256;q=a[27*z:36*z,u*z:(u+9)*z];im.append(cv2.resize(q,(9*s.k,9*s.k),interpolation=cv2.INTER_NEAREST).astype(np.float32))
        f=im[1][...,3:]/255;b=im[0].copy();b[...,:3]=b[...,:3]*(1-f)+im[1][...,:3]*f;b[...,3]=np.maximum(b[...,3],im[1][...,3]);b=outline(b.astype(np.uint8),9,(238,243,245));s.im=toimg(b);s.sh=shadow(b,12,.55);s.iw=b.shape[1]
        s.DJ=[j for j in O.JD[0]['jolts'] if j['joltCode'].startswith('16 ')]
        if m=='decode': s.src='Published reading, “UNCUT” VS 5 Hunters. Data: Dart Spark’s team'
    def row(s,c,y,off,a=1.):
        for i in range(10):
            x=(4.5-i)*158;Y=y+off[i]*s.k;im,p=s.sh;l=9+(6 if off[i] else 0);c.drawImageRect(im,R_(x-s.iw/2-p+l*.5,Y-s.iw/2-p+l,s.iw+2*p,s.iw+2*p),SMP,skia.Paint(Alphaf=a));c.drawImageRect(s.im,R_(x-s.iw/2,Y-s.iw/2,s.iw,s.iw),G.SMP,skia.Paint(Alphaf=a))
    def bake(s,c):
        if s.m in('clock','ticks'):
            R=R_(-760,60,1520,300);c.drawRoundRect(R.makeOffset(10,22),24,24,paint(0xFF000000,.65,blur=20));c.drawRoundRect(R,24,24,paint(0xFF3a3c40));c.drawRoundRect(R.makeInset(16,16),14,14,paint(0xFF07110a));put(c,paper(1000,92,'f3ead6',s.sd,torn=8),0,440,8,.5);tx(c,'time since the game was launched',0,456,'typed',50,INK_,.5)
        if s.m=='repeat': [put(c,paper(330,80,'f3ead6',s.sd+q,torn=8),-640,[-250,70][q],8,.5) for q in(0,1)];[tx(c,['first run','second run'][q],-640,[-234,86][q],'typed',48,INK_,.5) for q in(0,1)]
        if s.m=='decode': put(c,paper(1240,330,'f6f0e2',s.sd,torn=14),0,270,14,.55,rot=-1)
    def live(s,c,t,d):
        m=s.m;ink=s.th['ink'] if s.dark else INK_
        if m in('macro','jitter','last'): s.row(c,0,O.offs(int(O.fulltick(t,every=.34 if m=='jitter' else .5)),16));m=='last' and c.drawRect(R_(-3000,-3000,6000,6000),paint(0xFF000000,clamp(t/d*1.6-.6)))
        elif m in('clock','ticks'):
            s.row(c,-150,O.offs(int(O.fulltick(t)),16));T0=94733+t*20;x=O.hms(T0);f=ft('code',190);cw=f.getlength('0');X=-cw*len(x)/2
            for i,ch in enumerate(x): im,ox,oy,ad,sh=line_img(ch,'code',190,0xFF8CFF5A);p=skia.Paint();q=R_(X+i*cw+ox,275+oy,sh[1],sh[0]);p.setBlendMode(PLUS);c.drawImageRect(im,q,SMP,p)
            if m=='ticks': tx(c,f'tick {int(T0):,}   ×   312,871   =   seed',0,570,'code',46,ink if s.dark else INK_,.5,out((t-.5)/.5))
        elif m=='repeat':
            n=int(t/.75);ph=(t/.75)%1;q=(94733//49+n%4)*49;o=[{'+':-1,'0':0,'-':1}[v] for v in jolt(q)[::-1]] if ph<.6 else [0]*10
            for r in(0,1): s.row(c,[-120,200][r],o)
            tx(c,'same seed, same shake',0,400,'pen',86,s.th['acc'] if not s.dark else 0xFFFFE9A8,.5,out((t-.5)/.5))
        elif m=='decode':
            n=int(t/2.6)%8;j=s.DJ[n*7+3];ph=t%2.6;code=j['joltCode'][3:];o=[{'+':-1,'0':0,'-':1}[v] for v in code[::-1]];s.row(c,-190,[v*out(ph/.12) for v in o])
            for i,ch in enumerate(code):
                q=clamp((ph-.22-i*.05)/.14);x=(i-4.5)*158;col=0xFFE8291C if ch=='-' else (0xFF1E8A3C if not s.dark else 0xFFA8F06A)
                if q<=0: continue
                if ch=='0': trace(c,pen_path([(x-34,20),(x+34,18)],i),q,ink,11)
                else: g=1 if ch=='+' else -1;trace(c,pen_path([(x,20+40*g),(x,20-34*g)],i),q,col,12);trace(c,pen_path([(x-26,20-8*g),(x,20-42*g),(x+26,20-6*g)],i,1),q,col,12)
            q=out((ph-.95)/.35);tx(c,O.hms(j['uptime']),0,298,'code',146,INK_,.5,q,rot=-1);tx(c,'only one time fits this pattern   ·   at '+j['timecode'].split('|')[0]+' in the video',0,380,'typed',42,0xFF5b544c,.5,q,rot=-1,fit=1140)
# ───────────── luck
class Trades(Card):
    def setup(s):
        s.many=s.o.m=='many';s.w,s.h=1800,980;r=s.r.uniform(-3,3);s.poses=[(0,-120,-40,1.30,r),(.03,0,0,1.02,0)] if s.many else [(0,-60,0,1.0,r),(.03,0,0,1.06,r*.3)];s.N=262;q=np.random.default_rng(5);s.pearl=set(q.choice(262,42,replace=False).tolist());s.P=[(q.uniform(-900,900),q.uniform(-470,470),q.uniform(-40,40)) for _ in range(262)]
        a=O.arr('mc/entity/piglin/piglin.png');z=a.shape[1]//64;k=44*1;f=lambda u,v,w,h:cv2.resize(a[v*z:(v+h)*z,u*z:(u+w)*z],(w*k,h*k),interpolation=cv2.INTER_NEAREST)
        F=np.zeros((9*k,14*k,4),np.uint8);F[0:8*k,2*k:12*k]=f(8,8,10,8);sn=f(32,2,4,4);m=sn[...,3]>0;F[4*k:8*k,5*k:9*k][m]=sn[m];e=f(43,10,4,5) if 0 else f(55,10,1,5);
        for X in(1,12): F[2*k:7*k,X*k:(X+1)*k]=cv2.resize(e,(k,5*k),interpolation=cv2.INTER_NEAREST)
        s.pig=toimg(outline(F,12));s.pg=outline(F,12);s.ps=shadow(s.pg,20,.55)
        s.ic={n:('icon',(f'item/{n}',(96 if s.many else 200),6 if s.many else 9)) for n in('string','iron_nugget','ender_pearl','fire_charge','leather','quartz','gold_ingot')}
    def live(s,c,t,d):
        if s.many:
            n=['string','leather','iron_nugget','quartz','fire_charge'];T=max(1.2,d*.72)
            for i,(x,y,r) in enumerate(s.P):
                q=(t-(i/262)**.8*T)/.22
                if q<=0: continue
                q=min(q,1);e=1-(1-q)**2;stick(c,s.ic['ender_pearl' if i in s.pearl else n[i%5]],x,y-(1-e)*260,96*(1.5-.5*e),r*(2-e),8+(1-e)*60,clamp(q*3))
            q=(t-T*.75)/.8;k=0
            for i in s.pearl:
                x,y,_=s.P[i];k+=1;u=clamp(q*3-k/21)
                if u>0: c.save();c.translate(x,y);trace(c,ring(128,122,i),u,0xFF19C2A0 if s.dark else RED_,8);c.restore()
            return
        im=s.pig;w,h=im.width(),im.height();k=int(t*12);b=6*math.sin(k*.7);sm,p=s.ps;c.save();c.translate(430,-20+b);c.rotate(2.2*math.sin(k*.5));c.drawImageRect(sm,R_(-w/2-p+12,-h/2-p+20,w+2*p,h+2*p),SMP);c.drawImageRect(im,R_(-w/2,-h/2,w,h),SMP);c.restore()
        ph=t%2.2;nm=['string','iron_nugget','ender_pearl','fire_charge','leather','quartz'];n=int(t/2.2)%6
        for g,(a,b,i) in enumerate(((0,.85,'gold_ingot'),(1.,1.95,nm[(n+2)%6]))):
            q=clamp((ph-a)/(b-a))
            if 0<q<1: x=lerp(-760,330,q) if g==0 else lerp(300,-560,q);stick(c,s.ic[i],x,150-math.sin(q*math.pi)*330,190,q*300*(1 if g==0 else -1),14+80*math.sin(q*math.pi),clamp(min(q,1-q)*8) if g==0 else 1)
class Items(Card):
    def setup(s):
        m=s.o.m;s.n={'goal':['ender_eye'],'two':['ender_pearl','blaze_rod'],'blaze':['blaze_rod']}[m];s.lab={'ender_eye':'eyes of ender open the final door','ender_pearl':'ENDER PEARL','blaze_rod':'BLAZE ROD'};s.w=1700 if len(s.n)>1 else 1000;s.h=900;r=s.r.uniform(-3,3);s.poses=[(0,-300,0,1.15,r),(.35,0,0,1.02,0)] if len(s.n)>1 else [(0,0,0,1.08,r)]
    def bake(s,c):
        for i,q in enumerate(s.n): x=(i-(len(s.n)-1)/2)*830;put(c,paper(700,820,['f4ecd9','efe2c4'][i%2],s.sd+i),x,0,18,.58,rot=[-2.5,2][i%2]);pin(c,x,-380)
    def live(s,c,t,d):
        for i,q in enumerate(s.n):
            x=(i-(len(s.n)-1)/2)*830;e=out((t-i*.4)/.4,4)
            if e>0: stick(c,('icon',(f'item/{q}',448,12)),x,-70-(1-e)*80,470*(1.35-.35*e),[-2.5,2][i%2]+3*math.sin(t*1.3+i),16+60*(1-e),clamp(e*2));l=s.lab[q];tx(c,l,x,310,'poster' if l.isupper() else 'italic',104,INK_,.5,out((t-.25-i*.4)/.4),fit=600,rot=[-2.5,2][i%2])
class Streams(Card):
    """eleven tapes on the table"""
    def setup(s): s.w,s.h=1980,760;r=s.r.uniform(-2,2);s.poses=[(0,-520,-20,1.35,r),(.18,0,0,.93,0)]
    def bake(s,c):
        for i in range(11): x=(i-5)*176;l=i>=5;put(c,paper(158,430,'c9ccd1' if not l else 'f4ecd9',s.sd+i,con=1.2),x,(-26 if l else 18)+s.r.uniform(-8,8),12,.55,rot=s.r.uniform(-2.5,2.5));tx(c,str(i+1),x,110 if not l else 66,'poster',170,0xFF55585e if not l else INK_,.5,worn=1);tx(c,'stream',x,-120 if not l else -164,'typed',34,0xFF55585e if not l else INK_,.5)
    def live(s,c,t,d):
        q=out((t-.9)/.6);ink=0xFFFFE9A8 if s.dark else RED_
        c.save();c.translate(3*176-88+0,-20);trace(c,ring(1130,560,s.sd),q,0xFFE8291C,15);c.restore();tx(c,'the lucky six',440,340,'pen',86,ink,.5,out((t-1.1)/.5));tx(c,'the first five',-560,330,'typed',56,s.th['ink'] if s.dark else INK_,.5,out((t-.5)/.5))
# ───────────── the case file
def stamp(c,txt,x,y,col,t,al=1,w=560,rot=-3):
    u=clamp(t/.14)
    if u<=0: return
    a,ox,oy,ad=word(txt,'caps',88,.03);k=min(1,(w-60)/ad);z=(1.55-.55*u*u)*k;im,_,_,_,sh=line_img(txt,'caps',88,col,.03,1);c.save();c.translate(x-(ad*k/2+30)*(1 if al==1 else 0),y);c.rotate(rot);c.scale(z,z);q=skia.Paint(Alphaf=.92*u,BlendMode=MULT);c.drawImageRect(im,R_(-ad/2+ox,30+oy,sh[1],sh[0]),SMP,q);c.drawRoundRect(R_(-ad/2-26,-52,ad+52,102),12,12,paint(col,.88*u,w=8,mode=MULT));c.restore()
class Score(Card):
    def setup(s): o=s.o;s.L=O.SC if o.k in(0,4,5,6,7,8) else O.SC[:2];s.w=1760;s.h=250+len(s.L)*128;r=s.r.uniform(-1.5,1.5);y=(-s.h/2+190+(o.h if o.h is not None else 0)*128+40);s.poses=[(0,0,0,min(1.02,H*.92/s.h),r)]+([(.06,120,y*.55,1.12,0)] if o.h is not None else [])
    def bake(s,c):
        put(c,paper(s.w+110,s.h+80,'d9b777',s.sd,tx='Paper001'),16,-6,20,.6,rot=.6);put(c,paper(s.w,s.h,'f7f1e3',s.sd+1),0,14,10,.45);tx(c,'WHAT WE KNOW SO FAR',-s.w/2+70,-s.h/2+138,'poster',112,INK_,worn=1);c.drawLine(-s.w/2+70,-s.h/2+172,s.w/2-70,-s.h/2+172,paint(INK_,.8,w=5))
        for i,(a,_,_) in enumerate(s.L): y=-s.h/2+262+i*128;c.drawRect(R_(-s.w/2+70,y-40,44,44),paint(INK_,.8,w=4));tx(c,a,-s.w/2+146,y,'typed',56,INK_);c.drawLine(-s.w/2+70,y+46,s.w/2-70,y+46,paint(0xFF7FA3BE,.6,w=2))
    def live(s,c,t,d):
        o=s.o
        for i,(a,b,col) in enumerate(s.L):
            y=-s.h/2+246+i*128;on=i==o.h;kn=i<o.n and o.k!=1
            if kn: tt=t-.30 if on and o.k!=4 else 9;stamp(c,b,s.w/2-60,y,0xFFB8241A if col==O_RED else 0xFFB4700A,tt,1,600,-2+(i%3));trace(c,pen_path([(-s.w/2+74,y-22),(-s.w/2+90,y+4),(-s.w/2+126,y-56)],i),1 if tt>=9 else out((tt-.1)/.3),0xFFB8241A,9,MULT)
O_RED=O.SC[0][2]
class Two(Card):
    def setup(s): s.w,s.h=1840,940;n=s.o.n;r=s.r.uniform(-1.5,1.5);s.poses=[(0,-430,0,1.16,r)] if n<2 else [(0,-300,0,1.06,r)] if n==2 else [(0,430,0,1.14,r)] if n==3 else [(0,0,0,1.0,r)]
    def bake(s,c):
        for j,x in enumerate((-470,470)): put(c,paper(860,900,['f4e4d2','e6f0d8'][j],s.sd+j,torn=16),x,0,20,.6,rot=[-1.2,1][j]);tx(c,['2020','2026'][j],x,-220,'poster',250,INK_,.5,worn=1)
    def live(s,c,t,d):
        n=s.o.n;A=[s.o.A2,[s.o.B2[0],'IT WAS A SCREENSHOT MOD',s.o.B2[1]]]
        for j,x in enumerate((-470,470)):
            on=n+1 if j==0 else {3:2,4:3}.get(n,0)
            for i,l in enumerate(A[j]):
                if i>=on: continue
                q=out((t-.05-(i*.45 if n==3 and j else 0))/.4) if (i==on-1 or (n==3 and j)) and not(j==0 and n>2) else 1;y=-60+i*165
                if q>0: c.save();c.translate(x-(1-q)*80,y);c.rotate([-1,1.2,-.6][i]);c.drawRect(R_(-385,-62,770,124),paint([0xFF9E2219,0xFF23682F][j],.94*q));tx(c,l,0,24,'caps',74,0xFFFCF4E4,.5,q,fit=715);c.restore()
class Line(Card):
    """a red thread from pin to pin: the camera walks along it.  each length hangs loose until the walk gets there, then it is pulled tight, swings past and comes to rest; the sheets hang from their pins and swing with it"""
    def setup(s):
        L=s.o.L;n=len(L);s.n=n;s.g=880;s.w=(n-1)*s.g+700;s.h=640;s.poses=[(i/n*.92,(i-(n-1)/2)*s.g,0,1.22 if i<n-1 else 1.12,s.r.uniform(-2.5,2.5)) for i in range(n)];s.yy=[s.r.uniform(-70,70) for _ in L];s.ro=[s.r.uniform(-3,3) for _ in L];s.C=[]
        for i,(a,b) in enumerate(L):
            q=np.zeros((560,800,4),np.uint8);sf=skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(800,560,skia.kBGRA_8888_ColorType,skia.kPremul_AlphaType),q);c=sf.getCanvas();c.translate(400,102);put(c,paper(640,400,['f4ecd9','efe2c4','f7f3ea'][i%3],s.sd+i,torn=12),0,178,16,.58);tx(c,a,0,198,'poster',170,INK_,.5,worn=1,fit=560);tx(c,b,0,300,'italic',76,INK_,.5,fit=570);sf.flushAndSubmit();s.C.append(skia.Image.fromarray(q.copy(),colorType=skia.kBGRA_8888_ColorType))
    def live(s,c,t,d):
        from thread import shape,swing
        T=[i/s.n*.92*d for i in range(s.n)];X=[(i-(s.n-1)/2)*s.g for i in range(s.n)]
        for i in range(s.n):
            ev=[(t-T[i]+.35,1. if i%2 else -1.)]+([(t-T[i+1]+.62,-.55)] if i+1<s.n else []);c.save();c.translate(X[i],s.yy[i]-88);c.rotate(s.ro[i]+swing(ev));c.drawImage(s.C[i],-400,-102,SMP);c.restore()
        for i in range(s.n-1):
            ev=[(t-T[i+1]+.62,1.),(t-T[i+1]-.30,.5)]+([(t-T[i+2]+.55,-.6)] if i+2<s.n else []);q=shape((X[i],s.yy[i]-88),(X[i+1],s.yy[i+1]-88),ev,.15,.035);p=skia.Path();p.addPoly([(float(x),float(y)) for x,y in q],False)
            c.save();c.translate(7,15);c.drawPath(p,paint(0xFF000000,.4,w=7,blur=5));c.restore();c.drawPath(p,paint(0xFFB3201A,1,w=7));c.drawPath(p,paint(0xFFFF8A7A,.5,w=2))
        for i in range(s.n): pin(c,X[i],s.yy[i]-88)
class Seed(Card):
    """a world grows out of one number"""
    def setup(s): s.w,s.h=1640,980;s.im=mapart(1500,760,int(s.sd)%50+1,20);y,x=np.mgrid[0:760,0:1500].astype(np.float32);s.D=np.hypot((x-750)/750,(y-380)/520)*.8+.35*noise(760,1500,s.sd,9,5);r=s.r.uniform(-3,3);s.poses=[(0,0,260,1.55,r),(.18,0,0,1.0,0)];s.src='Illustration: example seed and terrain'
    def bake(s,c): put(c,paper(1640,1010,'f1e7d0',s.sd,torn=16),0,0,20,.6)
    def live(s,c,t,d):
        q=clamp((t-.45)/1.5);a=np.clip((q*1.5-s.D)/.06,0,1)
        if q>0:
            if q<1: im=np.dstack([s.im,(a*255).astype(np.uint8)]);sk_=toimg(im,False)
            else: s.full=getattr(s,'full',None) or toimg(np.dstack([s.im,np.full(s.im.shape[:2],255,np.uint8)]),False);sk_=s.full
            c.drawImageRect(sk_,R_(-750,-450,1500,760),SMP)
        n='1234567890'[:int(clamp((t-.02)/.7)*10+.01)];tx(c,'seed: '+n,-430,430,'code',96,INK_)
class Folder(Card):
    def setup(s): s.w,s.h=1800,860;s.poses=[(0,-420,0,1.18,-2),(.25,0,0,.98,1)]
    def bake(s,c):
        for i,(x,l) in enumerate(((-480,'the challenge server'),(480,'Dream’s own computer'))):
            put(c,paper(330,90,['c99f5a','b9b7a8'][i],i),x-210,-338,6,.4);put(c,paper(800,620,['d9b777','cbc8b8'][i],s.sd+i),x,10,20,.6,rot=[-1,1.2][i]);tx(c,l,x,-220,'typed',56,INK_,.5,rot=[-1,1.2][i],fit=700)
    def live(s,c,t,d):
        q=ss((t-.7)/1.2)
        def slip(x,y,l=8): c.save();c.translate(x,y);c.rotate(-3);c.drawRect(R_(-250+l*.5,-70+l,500,140),paint(0xFF000000,.4,blur=l));c.drawRect(R_(-250,-70,500,140),paint(0xFFFBF6E9));c.drawRect(R_(-250,-70,18,140),paint(GRN_));tx(c,'boosted drop rates',10,16,'code',38,INK_,.5);c.restore()
        slip(-480,40);q>0 and slip(lerp(-480,480,q),40-math.sin(q*math.pi)*210,8+50*math.sin(q*math.pi));tx(c,'he says he didn’t know',480,230,'pen',62,INK_,.5,out((t-2.)/.5))
# ───────────── the jump, as a paper theatre
class Theatre(Card):
    def setup(s):
        s.m=s.o.m;s.w,s.h=1860,1040;r=s.r.uniform(-1.5,1.5);s.src='Reconstruction, cut from the game’s own textures';s.poses={'tower':[(0,0,160,1.02,r),(.10,0,-150,1.50,0)],'jump':[(0,40,0,1.22,r+5),(.1,60,0,1.08,-4)],'craft':[(0,-160,0,1.12,-3),(.15,120,0,1.06,0)],'land':[(0,0,-120,1.05,r),(.05,0,120,1.32,0)]}[s.m]
        a=lambda n:cv2.imread(str(DREAM/'assets/mc/block'/f'{n}.png'))[:16,:16];k=11;B=[cv2.resize(a(n),(16*k,16*k),interpolation=cv2.INTER_NEAREST) for n in('cobblestone','mossy_cobblestone')];s.tw=16*k;col=np.vstack([B[i%4==1] for i in range(16)]);p=tiled(tex('Paper001'),col.shape[1],col.shape[0],2)/236.;x=np.linspace(-1,1,16*k,dtype=np.float32);s.col=toimg(np.dstack([np.clip(col*p*(1-.22*x[None,:,None]),0,255).astype(np.uint8),np.full(col.shape[:2],255,np.uint8)]),False);s.ch=col.shape[0];s.wv=[]
        for i in range(4):
            y,x=np.mgrid[0:330,0:2400].astype(np.float32);e=np.clip((y-46-26*np.sin(x/62+i*1.7)-8*np.sin(x/23+i))*1.,0,1);q=hx(['2f6f9c','2a6290','245582','1d4673'][i]);sh=tiled(tex('Paper001'),2400,330,i)/236.;rim=np.clip(1-np.abs(y-50-26*np.sin(x/62+i*1.7)-8*np.sin(x/23+i))/7,0,1);im=np.dstack([np.clip(q*255*sh+rim[...,None]*70,0,255),e*255]).astype(np.uint8);s.wv.append((toimg(im,False),shadow(im,14,.5)))
        s.g=toimg(cv2.resize(O.arr('mc/gui/container/crafting_table.png')[:76,:176],(176*5,76*5),interpolation=cv2.INTER_NEAREST),False)
    def bake(s,c):
        put(c,paper(s.w+70,s.h+70,'f3ead6',s.sd),0,0,22,.62);R=R_(-s.w/2,-s.h/2,s.w,s.h);im=paper(s.w,s.h,'8fc1dd' if s.m!='land' else 'a5cfe0',s.sd,con=1.8);g=np.linspace(.72,1.12,s.h,dtype=np.float32)[:,None,None];im[...,:3]=np.clip(im[...,:3]*g,0,255);put(c,im,0,0,0)
    def cloud(s,c,x,y,z): 
        for dx,dy,w,h in((0,0,300,70),(50,-46,170,70),(-70,34,200,50)): c.drawRect(R_((x+dx-w/2)*1+6,y+dy+12,w*z,h*z),paint(0xFF1b3a52,.22,blur=8));
        for dx,dy,w,h in((0,0,300,70),(50,-46,170,70),(-70,34,200,50)): c.drawRect(R_(x+dx-w/2,y+dy,w*z,h*z),paint(0xFFF6F8F6))
    def live(s,c,t,d):
        m=s.m;k=int(t*12);c.save();c.clipRect(R_(-s.w/2,-s.h/2,s.w,s.h),True);v=0 if m in('tower','land') else 1500
        for i in range(5): y=((i*397-t*v*.35+(t*12 if v==0 else 0))%1500)-750;x=(i*733%1900)-950;s.cloud(c,x+t*(10 if v==0 else 0),y*(.5 if m=='tower' else 1)-(200 if m in('tower','land') else 0),1.)
        def col(x,top):
            c.drawRect(R_(x-s.tw/2+16,top+20,s.tw,3000),paint(0xFF10222e,.45,blur=16));y=top
            while y<700: c.drawImageRect(s.col,R_(x-s.tw/2,y,s.tw,s.ch),SMP);y+=s.ch
        if m=='tower':
            col(0,-60)
            for i,n in enumerate(('Sapnap','GeorgeNotFound','BadBoyHalo')): u=(t*.16+i*.24)%1;stick(c,('man',(n,k+i*2,300)),[-170,176,-176][i]+4*math.sin(k+i),620-u*330-i*70,250,[8,-8,8][i],12)
            stick(c,('man',('Dream',k//3,420)),0,-200+4*math.sin(t*3),320,3*math.sin(t*2.2),16)
        if m in('jump','craft'):
            col(-420 if m=='jump' else -640,-600-((t*v)%(16*11*4)));
            for i in range(16): x=(i*617%1800)-900;y=600-((t*(1900+i*70)+i*311)%1500);c.drawLine(x,y,x,y+150,paint(0xFFFFFFFF,.55,w=5))
            X=120 if m=='jump' else -290;stick(c,('man',('Dream',k,460)),X+14*math.sin(t*5),-10+22*math.sin(t*3),430,24*math.sin(t*2.4)+(150 if m=='jump' else 12),46)
        if m=='craft':
            q=out((t-.1)/.35,4)
            if q>0:
                c.save();c.translate(430,0);c.scale(q,q);c.rotate(1.5);c.drawRect(R_(-446,-190+22,900,404),paint(0xFF000000,.45,blur=20));c.drawRect(R_(-452,-202,904,404),paint(0xFFF8F5EE));c.drawImageRect(s.g,R_(-440,-190,880,380),NEAR);T=min(1.1,d*.42)
                for i,(u,v_) in enumerate(((30,17),(66,17),(30,35),(48,35),(66,35))): t>.3+T*i/6 and c.drawImageRect(O.tex('mc/block/oak_planks.png'),R_(-440+(u+2)*5,-190+(v_+2)*5,60,60),NEAR)
                t>.35+T and stick(c,('icon',('item/oak_boat',160,6)),-440+(124+8)*5,-190+(35+8)*5,130*(1.4-.4*out((t-.35-T)/.25)),0,8);c.restore()
        if m=='land':
            T=.26;y=lerp(-900,150,clamp(t/T)**2) if t<T else 150-34*math.exp(-2.6*(t-T))*abs(math.sin((t-T)*6))+6*math.sin(t*2)
            def wave(i): im,(sh,p)=s.wv[i];x=-1200+((i%2*2-1)*t*26)+40*math.sin(t*.8+i);Y=170+i*88+7*math.sin(t*1.7+i);c.drawImageRect(sh,R_(x-p,Y-p-16,2400+2*p,330+2*p),SMP);c.drawImageRect(im,R_(x,Y,2400,330),SMP)
            wave(0);stick(c,('man',('Dream',2,460)),10,y-66,330,2*math.sin(t*2),14);stick(c,('icon',('item/oak_boat',448,10)),0,y+96,400,3*math.sin(t*1.8),16);wave(1)
            u=clamp((t-T)/1.);r=np.random.default_rng(3)
            for i in range(46):
                a,b,z=r.uniform(-1,1),r.random(),r.uniform(14,38)
                if 0<u<1: c.save();c.translate(a*620*u,230-math.sin(u*math.pi)*480*b);c.rotate(a*400*u);c.drawRect(R_(-z/2,-z/2,z,z),paint([0xFFF6FBFF,0xFF9CCBE6,0xFF4F93BF][i%3],1-u**3));c.restore()
            wave(2);wave(3)
        c.restore()
class Reply(Card):
    """his real comment, as captured, with the line read out"""
    def setup(s):
        g=O.RG[s.o.k];s.w,s.h=1112*1.62,592*1.62;s.src='Dream (u/dreamistaken), Reddit, October 10, 2026. Capture: scriptline';im=still('lBauWJX3aAo_default')[64:656,84:1196];im=cv2.resize(im,None,fx=1.62,fy=1.62,interpolation=cv2.INTER_CUBIC);b=im[...,:3].astype(np.float32);b=(b+(b-cv2.GaussianBlur(b,(0,0),1.8))*.7)*1.22+6;im[...,:3]=np.clip(b,0,255);s.im=im;r=s.r.uniform(-2.5,2.5);s.g=None
        if g is None: s.poses=[(0,-60,-160,1.20,r),(.05,0,40,1.0,0)];s.q=''
        else:
            (x,y,w,h),s.q=g;s.g=((x-84-556)*1.62,(y-64-296)*1.62,w*1.62,h*1.62);X,Y,w_,h_=s.g;s.poses=[(0,0,Y*.4,.96,r),(.08,X+w_/2,Y+h_/2+(130 if s.q else 0),min(1.06,W*.94/w_) if s.o.k!='disguise' else 1.0,0)]
            if s.q:                                                                 # near an edge of the page the strip goes to the other side of the line
                s.sx=max(-60,min(60,X+w_/2));s.up=Y+h_+70+260>s.h/2+60;s.poses[1]=(.08,s.sx,Y+h_/2+(-130 if s.up else 130),s.poses[1][3],0)
            if s.o.k=='scroll': s.poses=[(0,0,-330,1.04,r),(.02,0,Y+h_/2,1.04,0)]
        if s.q: z=92 if len(s.q)<60 else 76;s.L=wrap(s.q,'italic',z,1500);s.z=z
    def bake(s,c): put(c,paper(s.w+70,s.h+70,'f8f5ee',s.sd,con=1.1),0,0,22,.62);put(c,s.im,0,0,0);tapebit(c,-s.w/2,-s.h/2,-42);tapebit(c,s.w/2,-s.h/2,42)
    def live(s,c,t,d):
        if not s.g or s.o.k=='scroll': return
        x,y,w,h=s.g;q=out((t-.45)/.6);P=skia.Path();P.setFillType(skia.PathFillType.kEvenOdd);P.addRect(R_(-s.w/2,-s.h/2,s.w,s.h));P.addRect(R_(x-6,y-3,w+12,h+6));c.drawPath(P,paint(0xFF000000,.55*q));c.drawRect(R_(x-6,y-3,(w+12)*q,h+6),paint(0xFFFFE23A,.30))
        if s.q:
            e=out((t-.7)/.45,4);hh=len(s.L)*s.z*1.12+90;Y=y+h+70+hh/2 if not s.up else y-60-hh/2
            if e>0:
                c.save();c.translate(s.sx,Y+(1-e)*60);c.rotate(-1.1);c.saveLayerAlpha(None,int(255*clamp(e*2)));c.drawRect(R_(-810+8,-hh/2+18,1620,hh),paint(0xFF000000,.5,blur=16));c.drawRect(R_(-810,-hh/2,1620,hh),paint(0xFFF6F0E2))
                for i,l in enumerate(s.L): tx(c,l,0,-hh/2+45+s.z*(.80+1.12*i),'italic',s.z,INK_,.5)
                c.restore();c.restore()
class Blank(Card):
    def setup(s): s.w,s.h=1500,800;s.poses=[(0,0,0,1.0,0)];s.x_=s.o.x;s.ty=Ty(s.x_,'light',900,0,0,1,pair=('display','italic'),maxs=520) if s.x_ else None
    def live(s,c,t,d): s.ty and s.ty.draw(c,t-.05)
class Chapter(Card):
    """part titles: the number fills the table, the title is built in front of it"""
    def setup(s):
        o=s.o;x=o.x;K=s.th['kinds'];s.k=[q for q in K if q not in('note','typed','pen')] or ['strip'];kind=s.k[o.n%len(s.k)];kind='ink' if kind=='depth' else kind;s.num=line_img(str(o.n),'poster',1500,s.th['acc'] if s.st.kind!='lime' else 0xFF10140C,0,1)
        ink=s.th['ink'];s.ty=Ty(x,kind,1500,ink,s.th['acc'],o.n*7,maxs=520,maxh=640,photo=['CtpdMkKvB6U_default','qvcnEsA2mL8_1','WJw_PtZpnnQ_3'][o.n%3]);s.w,s.h=1760,1000;s.poses=[(0,[-420,420][o.n%2],-120,2.3,[-9,8][o.n%2]),(.02,0,20,1.0,0)];s.lab='part '+['','one','two','three','four','five','six','seven','eight','nine'][o.n]
    def bake(s,c):
        im,ox,oy,ad,sh=s.num;p=skia.Paint(Alphaf=.30);p.setBlendMode(MULT if (s.th['ink']&255)<120 else SCRN);c.drawImageRect(im,R_(-sh[1]/2+430,-sh[0]/2-20,sh[1],sh[0]),SMP,p)
    def live(s,c,t,d):
        c.save();c.translate(0,30);s.ty.draw(c,t-.75);c.restore();y=30-s.ty.h/2-70;q=out((t-.5)/.5);a=tx(c,s.lab,-s.ty.w/2,y,'italic',110,s.th['ink'],0,q);trace(c,pen_path([(-s.ty.w/2+a+40,y-28),(s.ty.w/2,y-32)],s.o.n),out((t-.7)/.7),s.th['ink'],7)
        if s.o.n in(1,4): k=int(t*12);e=out((t-1.3)/1.0);stick(c,('man',('Dream',k,520)),-1300+e*1900+t*12,s.ty.h/2-80,430,2*math.sin(k),18)
class Title(Card):
    def setup(s):
        s.w,s.h=1800,1000;s.a=Ty('HE CALLED IT UNCUT.','light',1500,0,0,2,pair=('tall','italic'),lines=1,maxs=330);s.b=Ty('THE GAME KEPT A CLOCK.','light',1500,0,0,2,pair=('tall','italic'),lines=1,maxs=330);s.f=Food(type('q',(),dict(m='jitter'))(),s.st);s.poses=[(0,-300,330,2.2,-5),(.03,0,330,1.7,2),(.24,0,0,1.0,0)]
    def live(s,c,t,d):
        c.save();c.translate(0,330);s.f.row(c,0,O.offs(int(O.fulltick(t,every=.5)),16));c.restore()
        for q,y,t0 in((s.a,-250,2.4),(s.b,0,3.8)): c.save();c.translate(0,y);q.draw(c,t-t0);c.restore()
class Roll(Card):
    """end credits on one long sheet"""
    def setup(s):
        s.L=[(k,x.replace('{MUSIC}',s.st.music).replace('{PICS}',getattr(s.st,'pics',''))) for k,x in s.o.L];s.Z={'h':150,'h2':96};s.R=[]
        for k,x in s.L: s.R+=[(k,l) for l in (wrap(x,'fine',56,1420) if k=='' and x else [x])]
        s.h=sum(s.Z.get(k,74) for k,_ in s.R)+500;s.w=1660;y=s.h/2-330;s.poses=[(0,0,-y,1.12,-1),(.03,0,-y,1.08,0)];s.scroll=(-y,y)
    def live(s,c,t,d):
        """on a screen: light lines, rolling up at one speed, the last ones left standing for a moment"""
        n=sum(s.Z.get(k,74) for k,_ in s.R);y=200-(n-160)*clamp((t-1.2)/max(1.,d-6.))
        for k,x in s.R:
            if x and -640<y<680: tx(c,x,0,y,{'h':'poster','h2':'typed'}.get(k,'fine'),{'h':104,'h2':46}.get(k,54),0xFFF2ECDF,.5,fit=1560)
            y+=s.Z.get(k,74)
    def bake(s,c):
        put(c,paper(s.w,s.h,'f5eedd',s.sd),0,0,24,.6);y=-s.h/2+220
        for k,x in s.R:
            if x: tx(c,x,0,y,{'h':'poster','h2':'typed'}.get(k,'fine'),{'h':104,'h2':50}.get(k,56),INK_,.5,fit=1460)
            y+=s.Z.get(k,74)
import re
MAP={'T':Words,'Y':Date,'N':Num,'Q':Quote,'V':Versus,'S':Photo,'W':Grid,'P':Page,'D':Doc,'BARTER':Trades,'ITEMS':Items,'STREAMS':Streams,'SCORE':Score,'TWO':Two,'LINE':Line,'SEED':Seed,'FOLDER':Folder,'R':Reply,'Black':Blank,'X':Chapter,'Title':Title,'Credits':Roll,'CODE':Printout}
def make(o,st):
    k=type(o).__name__
    if k=='HUD' and o.m!='wide': return Food(o,st)
    if k=='FALL' and o.m!='hotbar': return Theatre(o,st)
    return MAP.get(k,Ink)(o,st)
