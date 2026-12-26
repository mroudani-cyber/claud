"""Every kind of shot in the film. draw(c, t, d): t seconds since the shot began, d its length. Shots know nothing about each other."""
from gfx import *
import json,re,html,subprocess
from data.clock import D as JD,sec,jolt
CRED={'qvcnEsA2mL8':'DreamXD','Wt1J9FGGqOU':'DreamXD','WJw_PtZpnnQ':'DreamXD','LNsxw4VRTgQ':'DreamXD','km1IlBAZJH0':'Dream','CtpdMkKvB6U':'Dream','WsWNWzSwVUA':'Dart Spark','Q934KcLk9gM':'masterwyatt','8Ko3TdPy0TU':'Stand-up Maths','G3Yzk-3SZfs':'Karl Jobst','Sd5SQ40sCoI':'Karl Jobst','gMYw9LcLCb4':'Geosquare','e7XVFBCM43Q':'SunnyV2','3y7FBN-NuAc':'Dream Team Streams','f_0F8P9N_t8':'Amanda Todhunter','B3AUMY5IVLo':'Cheeseburger','h1t5c2UGWec':'reefwon','lBauWJX3aAo':'scriptline','BAa4u4B2Gjg':'Christopher Norton','S5d5FMmMo-U':'Dart Spark','Nc8a3W5crJg':'Internet Anarchist'}
def credit(c,s,t,a=1.):
    q=out(seg(t,.25,.9))*a;c.drawRect(skia.Rect.MakeXYWH(0,900,W,180),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,900),(0,1050)],[0,rgba(0xD0000000,q)])));c.save();c.clipRect(skia.Rect.MakeXYWH(84,980,1500,46));text(c,s.upper(),84+4+14,1012+(1-q)*40,'sans',21,INK,.82,tr=2.2,sh=5);c.drawRect(skia.Rect.MakeXYWH(84,993+(1-q)*40,4,22),paint(GRN,.95));c.restore()
def under(c,s,t,d,a=.5,blur=22):
    """the previous picture, thrown out of focus, so words never sit on an empty background"""
    if s.ctx:
        p=t/max(d,.1);z=1.12+.08*p;k=a;draw(c,s.ctx,((W-W*z)/2+30*math.sin(t*.4),(H-H*z)/2,W*z,H*z),blur=blur,a=out(seg(t,0,.6)),gain=k)
class Shot:
    look='neutral';tr=None;sfx=None;seed=0;ctx=None
    def draw(s,c,t,d): bg(c,s.look,t)
class Black(Shot):
    def __init__(s,x=''): s.x=x;s.sfx='sub'
    def draw(s,c,t,d):
        c.clear(0xFF050506)
        if s.x: text(c,s.x,W/2,H/2+90,'big',260,INK,.9*ease(seg(t,.2,1.2)),.5)
        dust(c,t,a=.5)
# ── stills
class S(Shot):
    def __init__(s,n,mv='in'): s.n,s.mv=f'th/{n}.jpg',mv;s.id=n.rsplit('_',1)[0];s.style=sum(map(ord,n+mv))%3 if mv not in('hud',) else 9
    def draw(s,c,t,d):
        p=t/max(d,.1);e=out(seg(t,0,1.5),3);hx,hy=handheld(t+s.seed,.8);fo=(1-out(seg(t,0,.55),3))*13
        if s.mv=='hud':
            z=lerp(1.02,3.6,ease(seg(p,.12,.8)));fx,fy=lerp(W/2,W*.553,ease(seg(p,.12,.8))),lerp(H/2,H*.925,ease(seg(p,.12,.8)))
            w,h=W*z,H*z;x=min(0,max(W-w,W/2-fx*z))+hx;y=min(0,max(H-h,H*.55-fy*z))+hy;draw(c,s.n,(x,y,w,h),blur=fo)
            q=ease(seg(p,.55,.9));cx,cy=x+W*.553*z,y+H*.936*z;hw,hh=W*.047*z,H*.0165*z
            if q>0: c.drawRoundRect(skia.Rect.MakeLTRB(cx-hw,cy-hh,cx+hw,cy+hh),14,14,paint(GRN,q,w=5));c.drawRoundRect(skia.Rect.MakeLTRB(cx-hw,cy-hh,cx+hw,cy+hh),14,14,paint(GRN,q*.6,w=16,blur=14))
        elif s.style==0:                       # full bleed
            z=1.06+.10*p;dx={'left':-60*p,'right':60*p}.get(s.mv,0);dy=40*p if s.mv=='down' else 0;w,h=W*z,H*z;draw(c,s.n,((W-w)/2+dx+hx,(H-h)/2-dy+hy,w,h),blur=max(fo,.9))
        else:                                  # a screen hanging in the dark
            draw(c,s.n,(-200-60*p,-120,W+400,H+240),blur=30,gain=0.42)
            dust(c,t,a=.8);sg=1 if s.style==1 else -1;ry=sg*lerp(13,5,e)-sg*2*p;cam=Cam(hx*1.4,hy*1.4,lerp(-260,40,e)+70*p,1.5,0,0)
            with plane(c,cam,(0,-10,0),(lerp(5,1.5,e),ry,sg*-.6)):
                R=skia.Rect.MakeXYWH(-720,-405,1440,810);c.drawRoundRect(R.makeOutset(6,6).makeOffset(20,50),16,16,paint(0xFF000000,.75,blur=46))
                c.save();c.clipRRect(skia.RRect.MakeRectXY(R,14,14),True);draw(c,s.n,(-720-14*p,-405-8*p,1440+28*p,810+16*p),blur=fo)
                g=skia.GradientShader.MakeLinear([(-720,-405),(200,405)],[0x2CFFFFFF,0x05FFFFFF,0x00FFFFFF],[0,.35,.5]);c.drawRect(R,skia.Paint(Shader=g));c.restore();c.drawRoundRect(R,14,14,paint(0xFFFFFFFF,.20,w=2))
        credit(c,'Still: '+CRED.get(s.id,'')+' / YouTube',t)
def shade(c,x0,x1,a=.9): c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=skia.GradientShader.MakeLinear([(x0,0),(x1,0)],[rgba(0xFF000000,a),0])))
# ── real pages (captured in a browser, 1600 css px wide)
PG={('pcg_admit','title'):((336,452,590,215),'pcgamer.com'),('yt_channel','top'):((270,60,1310,440),'youtube.com/@dream'),('yt_channel','avatar'):((285,295,790,185),'youtube.com/@dream'),('wp_manhunt','title'):((258,80,960,330),'en.wikipedia.org'),('gwr','title'):((190,84,1020,90),'guinnessworldrecords.com'),
 ('pastebin','title'):((126,58,1020,92),'pastebin.com/7nfjLwi3'),('yt_videos','grid'):((272,600,1320,300),'youtube.com/@dream/videos'),('dex_pay','title'):((150,238,1230,155),'dexerto.com'),('yt_mw','title'):((20,712,900,165),'youtube.com'),('yt_mw','sidebar'):((1150,72,440,170),'youtube.com'),('yt_mw','anarchist'):((1150,238,440,170),'youtube.com'),('jolt','list'):((238,238,1120,320),'dartjs.com/joltcracker/dream'),('jolt5h','top'):((30,150,1550,75),'dartjs.com/joltcracker/dream/5h'),('jolt5h','chart'):((620,255,380,590),'dartjs.com/joltcracker/dream/5h')}
class P(Shot):
    def __init__(s,n,k): s.n,s.k=n+'.png',k;s.r,s.u=PG[(n,k)];s.sfx='tick'
    def draw(s,c,t,d):
        im=img(s.n);ph=1600*im.height()/im.width();bg(c,'cold' if 'jolt' in s.n else 'neutral',t);dust(c,t,a=.6);x,y,w,h=s.r;p=t/max(d,.1)
        zt=min(1500/w,720/h,2.7);e=ease(seg(t,.35,min(1.9,.35+d*.5)));z=lerp(.86,zt,e)*(1+.035*p);cx,cy=lerp(800,x+w/2,e),lerp(ph*.42,y+h/2,e);sg=1 if s.seed%2 else -1
        hx,hy=handheld(t,.7);cam=Cam(hx,hy,0,0,0,0);ty=sg*lerp(16,2.2,e);tx=lerp(9,1.2,e)
        with plane(c,cam,(0,0,lerp(300,0,e)),(tx,ty,sg*lerp(-2,-.3,e))):
            c.scale(z,z);c.translate(-cx,-cy);R=skia.Rect.MakeXYWH(0,0,1600,ph);c.drawRect(R.makeOutset(4,34).makeOffset(10,30),paint(0xFF000000,.7,blur=40))
            c.drawRoundRect(skia.Rect.MakeXYWH(0,-40,1600,60),12,12,paint(0xFF24262B));
            for i,q in enumerate((0xFFFF5F57,0xFFFEBC2E,0xFF28C840)): c.drawCircle(24+i*22,-20,6.5,paint(q))
            c.drawRoundRect(skia.Rect.MakeXYWH(500,-33,600,26),13,13,paint(0xFF111317));text(c,s.u,800,-14.5,'reg',14,0xFFC9CDD4,1,.5)
            c.save();c.clipRect(R);draw(c,s.n,(0,0,1600,ph),blur=(1-out(seg(t,0,.5)))*8)
            if s.n=='yt_mw.png': draw(c,'th/Q934KcLk9gM_default.jpg',(16,78,1112,628))
            q=ease(seg(t,.9,1.6)) if s.k not in('top','grid') else 0
            if q: 
                D=skia.Path();D.setFillType(skia.PathFillType.kEvenOdd);D.addRect(R);D.addRoundRect(skia.Rect.MakeXYWH(x,y,w,h),8,8);c.drawPath(D,paint(0xFF000000,.52*q))
                c.drawRoundRect(skia.Rect.MakeXYWH(x,y,w,h),8,8,paint(GRN,q,w=3.2/zt*1.6))
            c.restore()
# ── the original PDFs, located by their own words
_K={}
@functools.lru_cache(None)
def words(doc): return [[(float(a),float(b),float(e),float(f),html.unescape(w)) for a,b,e,f,w in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>',p)] for p in (A/f'doc/{doc}.html').read_text().split('<page ')[1:]]
def page(doc,n):
    f=A/f'doc/{doc}-{n}.png'
    if not f.exists(): subprocess.run(['pdftoppm','-r','210','-f',str(n),'-l',str(n),'-singlefile','-png',str(A/f'doc/{doc}.pdf'),str(f)[:-4]],check=True)
    return f'doc/{doc}-{n}.png'
NAME={'report':'Minecraft Speedrunning Team, Dream Investigation Results (2020)','critique':'Critique of Dream Investigation Results, Photoexcitation (2020), commissioned by Dream','rebuttal':'Minecraft Speedrunning Team, Response to Critique (2020)'}
nz=lambda s: re.sub(r'[^a-z0-9.%]','',s.lower().replace('ﬁ','fi').replace('ﬂ','fl'))
class D(Shot):
    def __init__(s,doc,n,q):
        s.doc,s.n,s.q=doc,n,q;s.sfx='paper';ws=words(doc)[n-1];qs=[nz(w) for w in q.split() if nz(w)];ks=[(nz(w[4]),w) for w in ws if nz(w[4])];s.R=[]
        for i in range(len(ks)-len(qs)+1):
            if all(ks[i+j][0]==qs[j] or (j==len(qs)-1 and ks[i+j][0].startswith(qs[j])) for j in range(len(qs))):
                for _,w in [k for k in ks[i:i+len(qs)]]:
                    if s.R and abs(s.R[-1][1]-w[1])<4 and w[0]>s.R[-1][0]: s.R[-1][2]=w[2];s.R[-1][3]=max(s.R[-1][3],w[3])
                    else: s.R.append([w[0],w[1],w[2],w[3]])
                break
        assert s.R,('quote not found',doc,n,q)
    def draw(s,c,t,d):
        f=page(s.doc,s.n);bg(c,'warm' if s.doc!='critique' else 'def',t);dust(c,t);x0=min(r[0] for r in s.R);x1=max(r[2] for r in s.R);y0=s.R[0][1];y1=s.R[-1][3];p=t/max(d,.1);e=ease(seg(t,.25,min(2,.25+d*.55)))
        zt=min(1420/max(x1-x0,240),3.7);z=lerp(1.15,zt,e)*(1+.03*p);cx=lerp(306,(x0+x1)/2,e);cy=lerp(396,(y0+y1)/2+8,e);sg=1 if s.seed%2 else -1;hx,hy=handheld(t,.7)
        for i in(2,1):
            with plane(c,Cam(hx,hy),(sg*i*60,i*30,i*120),(14,sg*12,sg*(2+i*3)*(1-e*.5))): c.scale(z,z);c.translate(-cx,-cy);c.drawRect(skia.Rect.MakeWH(612,792),paint(0xFFB9B2A2,.6*(1-e*.7)))
        with plane(c,Cam(hx,hy),(0,0,lerp(180,0,e)),(lerp(24,7,e),sg*lerp(-14,-4,e),sg*lerp(3,.8,e))):
            c.scale(z,z);c.translate(-cx,-cy);R=skia.Rect.MakeWH(612,792);c.drawRect(R.makeOffset(6,12),paint(0xFF000000,.6,blur=16));draw(c,f,(0,0,612,792),blur=(1-out(seg(t,0,.5)))*8);c.drawRect(R,skia.Paint(Color=0xFFF6EBD2,BlendMode=skia.BlendMode.kMultiply))
            n=len(s.R)
            for i,r in enumerate(s.R):
                q=ease(seg(t,1.0+i*.45,1.55+i*.45));
                if q: c.drawRect(skia.Rect.MakeLTRB(r[0]-2,r[1]-.5,r[0]-2+(r[2]-r[0]+4)*q,r[3]+.8),skia.Paint(Color=0xFFFFE23A if s.doc!='critique' else 0xFFB5F26A,BlendMode=skia.BlendMode.kMultiply))
            c.drawRect(R,skia.Paint(Shader=skia.GradientShader.MakeRadial((cx,cy),560/z*1.5,[0,0x99000000],[.45,1])))
        credit(c,f'{NAME[s.doc]}, p. {s.n}',t)
# ── type
class T(Shot):
    def __init__(s,x,sub='',style=None): s.x,s.sub,s.style=x,sub,style;s.look={'slam':'case'}.get(style,'neutral');s.sfx='boom' if style=='slam' else 'thud'
    def draw(s,c,t,d):
        bg(c,s.look,t);p=t/max(d,.1);v=9 if s.style=='slam' else 8 if 'separate' in s.x.lower() or 'NOT OUR' in s.x else s.seed%4
        if v in(0,2,3): under(c,s,t,d,.42)
        dust(c,t,a=.8,cx=t*60);big=430 if v==9 else 240;z=fit(s.x,'big',big,W*.84);hx,hy=handheld(t,.7);ws=s.x.split(' ')
        if v==3:                                     # rows of the same words sliding behind
            for i in range(-1,6):
                q=(s.x+'   ')*5;zz=170;w=tw(s.x+'   ','big',zz);o=((t*46*(1 if i%2 else -1))%w)-w;c.save();c.rotate(-7);text(c,q,o-140,150+i*205,'big',zz,INK,1,p=paint(INK,.085,w=2));c.restore()
        if v in(1,2):                                # words standing in space, with echoes behind them
            e=out(seg(t,0,.9));sg=1 if s.seed%8<4 else -1
            for k in range(4 if v==1 else 0,0,-1):
                with plane(c,Cam(hx,hy,-140+110*p),(sg*k*46*e,-k*34*e,k*170*e),(3,sg*lerp(34,13-5*p,e),0)): text(c,s.x,0,z*.36-(28 if s.sub else 0),'big',z,GRN,1,.5,p=paint(GRN,.30/k*e,w=3))
            with plane(c,Cam(hx,hy,-140+110*p),(0,0,0),(3,sg*lerp(34,13-5*p,e),0)): s.body(c,t,z,ws,0)
        else:
            c.save();c.translate(W/2+hx,H/2+hy)
            if v==9: k=1+.05*p;q=out(seg(t,0,.28),3);c.scale(lerp(2.4,1,q)*k,lerp(2.4,1,q)*k);sh=(1-seg(t,.24,.6))*14*(t>.22);c.translate(math.sin(t*90)*sh,math.cos(t*77)*sh)
            else: c.scale(1+.05*p,1+.05*p)
            s.body(c,t,z,ws,v==9);c.restore()
    def body(s,c,t,z,ws,slam):
        y=z*.36-(28 if s.sub else 0);X=-tw(s.x,'big',z)/2
        for i,w in enumerate(ws):
            q=1 if slam else out(seg(t,.04+i*.07,.5+i*.07));c.save();c.clipRect(skia.Rect.MakeLTRB(-W,y-z*1.12,W,y+z*.22));text(c,w,X,y+(1-q)*z*1.2,'big',z,INK,1 if not slam else out(seg(t,0,.12)),sh=24);c.restore();X+=tw(w+' ','big',z)
        if s.sub: q=out(seg(t,.35,.9));text(c,s.sub,0,y+84+(1-q)*20,'sans',fit(s.sub,'sans',38,W*.8),GRN,q,.5,sh=8)
class Y(Shot):
    look='warm'
    def __init__(s,x,sub): s.x,s.sub=x,sub;s.sfx='thud'
    def draw(s,c,t,d):
        bg(c,'warm',t);under(c,s,t,d,.30,26);dust(c,t);p=t/max(d,.1);z=fit(s.x,'big',210,W*.82);x=150+18*p;q=out(seg(t,.05,.6));c.drawRect(skia.Rect.MakeXYWH(150,H/2+58,(W-300)*ease(seg(t,.1,1.1)),4),paint(AMB))
        n=len(s.x);k=0;f=font('big',z)
        for i,ch in enumerate(s.x):
            a=out(seg(t,.05+i*.022,.42+i*.022));text(c,ch,x+k,H/2+20+(1-a)*46,'big',z,INK,a,sh=16);k+=f.measureText(ch)
        text(c,s.sub,152,H/2+128,'sans',fit(s.sub,'sans',46,W*.8),0xFFE9DFC8,out(seg(t,.5,1.1)),sh=8)
class N(Shot):
    def __init__(s,v,l,fmt='{:,.0f}'): s.v,s.l,s.fmt=v,l,fmt;s.look='case' if 'one in' in l or 'missing' in l else 'cold';s.sfx='count'
    def draw(s,c,t,d):
        bg(c,s.look,t);s.seed%2 and under(c,s,t,d,.34,26);dust(c,t);q=out(seg(t,.1,min(1.5,.4+d*.5)),5);v=s.v*q
        if s.fmt=='clock': v=int(round(v));x=f'{v//3600}:{v//60%60:02d}:{v%60:02d}';F=f'{s.v//3600}:{s.v//60%60:02d}:{s.v%60:02d}'
        else: x=s.fmt.format(v if s.fmt!='{:,.0f}' or q<.999 else s.v);F=s.fmt.format(s.v)
        z=fit(F,'big',330,W*.86);k=1+.05*t/max(d,.1);c.save();c.translate(W/2,H/2);c.scale(k,k);fw=max(font('big',z).measureText(ch) for ch in'0123456789');X=-sum(fw if ch.isdigit() else tw(ch,'big',z) for ch in x)/2
        for ch in x: w=fw if ch.isdigit() else tw(ch,'big',z);text(c,ch,X+w/2,z*.30,'big',z,INK,1,.5,sh=22);X+=w
        text(c,s.l,0,z*.30+96,'sans',fit(s.l,'sans',42,W*.8),AMB if s.look=='case' else GRN,out(seg(t,.3,.9)),.5,sh=8);c.restore()
class Q(Shot):
    def __init__(s,who,x,src,side='D'): s.who,s.x,s.src,s.side=who,x,src,side;s.look='def' if side=='D' else 'case';s.sfx='thud'
    def draw(s,c,t,d):
        bg(c,s.look,t);under(c,s,t,d,.26,28);col=GRN if s.side=='D' else RED;dust(c,t,a=.7);p=t/max(d,.1);par='paraphrase' in s.src;z=92 if len(s.x)<90 else 72 if len(s.x)<150 else 58;L=wrap(s.x if par else '“'+s.x+'”','ital',z,W-520);h=len(L)*z*1.2;y=H/2-h/2+z*.55
        hx,hy=handheld(t,.6)
        with plane(c,Cam(hx,hy,40*p),(0,0,0),(1.5,-3+3*p,0)):
            c.translate(-W/2,-H/2);c.drawRect(skia.Rect.MakeXYWH(196,y-z*.9,7,(h+20)*ease(seg(t,0,.8))),paint(col));n=0;tot=len(s.x.split());sp=min(.09,max(.02,(d-.9)/max(tot,1)*.62))
            for i,l in enumerate(L):
                X=250
                for w in l.split(' '): a=out(seg(t,.1+n*sp,.6+n*sp));text(c,w,X,y+i*z*1.2+(1-a)*16,'ital',z,INK,.10+.9*a,sh=8);X+=tw(w+' ','ital',z);n+=1
            text(c,s.who,250,y+h+46,'heavy',34,col,out(seg(t,.3,.9)));text(c,s.src,250+tw(s.who,'heavy',34)+24,y+h+46,'reg',28,MUT,out(seg(t,.4,1)))
class V(Shot):
    def __init__(s,a,b,sub=('',''),win=None): s.a,s.b,s.sub,s.win=a,b,sub,win;s.sfx='thud';s.tr='whip'
    def draw(s,c,t,d):
        e=out(seg(t,0,.55),5);w=ease(seg(t,.5,1.2))*(1 if s.win is not None else 0);m=W/2-(w*330 if s.win else -w*330 if s.win==0 else 0);sk=70
        for i,(x,look,col,sb) in enumerate(((s.a,'case',RED,s.sub[0]),(s.b,'def',GRN,s.sub[1]))):
            P=skia.Path();o=(1-e)*W*(-1 if i==0 else 1)
            if i==0: P.addPoly([(-200,0),(m+sk,0),(m-sk,H),(-200,H)],True)
            else: P.addPoly([(m+sk,0),(W+200,0),(W+200,H),(m-sk,H)],True)
            c.save();c.translate(o,0);c.clipPath(P,True);bg(c,look,t+i*7);c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0 if i==0 else W,0),(m,0)],[rgba(col,.30),rgba(col,.02)])))
            cx=(m/2 if i==0 else (m+W)/2);dim=1 if s.win is None or s.win==i else 1-.62*w;z=fit(x,'big',190,(m if i==0 else W-m)*.80);text(c,x,cx,H/2+z*.32,'big',z,INK,dim,.5,sh=20);text(c,sb,cx,H/2+z*.32+72,'sans',36,col,dim*out(seg(t,.4,1)),.5,sh=6);c.restore()
        c.drawLine(m+sk,-10,m-sk,H+10,paint(INK,e,w=6));dust(c,t,a=.6)
class X(Shot):
    tr='flash'
    def __init__(s,n,x): s.n,s.x=n,x;s.sfx='chapter';s.dur=4.6
    def draw(s,c,t,d):
        c.clear(0xFF050506);p=t/d;bg(c,'neutral',t,.8);k=1+.07*p;c.save();c.translate(W/2,H/2);c.scale(k,k)
        text(c,f'{s.n}',0,300,'big',900,GRN,.10*ease(seg(t,0,1)),.5);z=fit(s.x,'big',210,W*.82);X=-tw(s.x,'big',z)/2-0
        for i,ch in enumerate(s.x): a=out(seg(t,.35+i*.035,1.1+i*.035),3);text(c,ch,X,z*.36,'big',z,INK,a,sh=18+(1-a)*30);X+=font('big',z).measureText(ch)
        text(c,'PART '+['','ONE','TWO','THREE','FOUR','FIVE','SIX','SEVEN','EIGHT','NINE'][s.n],0,-z*.62,'sans',30,GRN,out(seg(t,.2,.9)),.5,tr=9);w=360*ease(seg(t,.5,1.5));c.drawRect(skia.Rect.MakeXYWH(-w/2,z*.62,w,4),paint(GRN));c.restore();dust(c,t);c.drawRect(skia.Rect.MakeWH(W,H),paint(0xFF000000,1-seg(t,0,.35)))
class Title(Shot):
    tr='flash'
    def __init__(s): s.dur=5.2;s.sfx='title'
    def draw(s,c,t,d):
        c.clear(0xFF040405);p=t/d;e=ease(seg(t,.2,3.4));macro(c,t,lerp(33,15,e),W/2,lerp(H*.5,H*.80,e),t*20+94733,a=out(seg(t,.1,.8)),blur=0)
        for i,(x,y,z,col) in enumerate((('HE CALLED IT UNCUT.',H*.36,170,INK),('THE GAME KEPT A CLOCK.',H*.56,170,GRN))): q=ease(seg(t,1.9+i*1.3,2.8+i*1.3));z=fit(x,'big',z,W*.8);text(c,x,W/2,y+(1-q)*24,'big',z*(1+.03*p),col,q,.5,sh=24)
        dust(c,t);c.drawRect(skia.Rect.MakeWH(W,H),paint(0xFF000000,max(1-seg(t,0,.6),seg(t,d-.7,d))))
# ── Minecraft HUD, real textures and real layout
IC='mc/gui/icons.png'
def food(c,x,y,k,lv,off,a=1.):
    """ten drumsticks as the game draws them: right to left, 8px apart, on a 9x9 cell"""
    pa=skia.Paint(Alphaf=a)
    for i in range(10):
        X=x+(9-i)*8*k;Yy=y+off[i]*k
        for u in ([16] if 1 else [])+([52] if i*2+1<lv else [61] if i*2+1==lv else []): im=tex(IC,u,27,9,9);c.drawImageRect(im,skia.Rect.MakeXYWH(X,Yy,9*k,9*k),NEAR,pa)
def offs(tick,lv=16):
    n=3*lv+1;q=tick-tick%n
    if tick%n>1: return [0]*10
    return [{'+':-1,'0':0,'-':1}[v] for v in jolt(int(q))[::-1]]
def macro(c,t,k,cx,cy,tick,lv=16,a=1.,blur=0,force=None): o=force if force else offs(int(tick),lv);food(c,cx-40.5*k,cy-4.5*k,k,lv,o,a)
def fulltick(t,base=94733,every=.62):  # speeds the wait between jolts up so the eye can follow; each pattern shown is a real one
    i=int(t/every);return (base//49+i)*49+(0 if (t/every)%1<.26 else 9)
def hms(tick): s=tick/20;return f'{int(s//3600):02d}:{int(s//60)%60:02d}:{s%60:05.2f}'
class HUD(Shot):
    def __init__(s,m): s.m=m;s.sfx='tick'
    def draw(s,c,t,d):
        m=s.m;p=t/max(d,.1);hx,hy=handheld(t,.8);tick=fulltick(t)
        im=f"th/{['qvcnEsA2mL8_1','qvcnEsA2mL8_2','Wt1J9FGGqOU_1'][s.seed%3]}.jpg"
        if m=='wide':
            z=1.1+.12*p;draw(c,im,((W-W*z)/2+hx,(H-H*z)/2+hy-60,W*z,H*z),blur=9);c.drawRect(skia.Rect.MakeWH(W,H),paint(0xFF000000,.35));k=lerp(5,7.4,ease(p));c.save();c.translate(W/2+lerp(0,-230,ease(p))+hx,H-20+lerp(0,-90,ease(p))+hy)
            wd='mc/gui/widgets.png';B=lambda u,v,w,h,x,y,f=IC:c.drawImageRect(tex(f,u,v,w,h),skia.Rect.MakeXYWH(x*k,y*k,w*k,h*k),NEAR)
            B(0,0,182,22,-91,-22,wd);B(0,22,24,22,-92,-23,wd);B(0,64,182,5,-91,-29)
            for i,n in enumerate(['iron_sword','iron_axe','bow','cobblestone','bread','bucket']):
                q=f'mc/item/{n}.png' if n!='cobblestone' else 'mc/block/cobblestone.png';c.drawImageRect(tex(q),skia.Rect.MakeXYWH((-88+i*20)*k,-19*k,16*k,16*k),NEAR)
            for i in range(10): B(16,0,9,9,-91+i*8,-39);B(52,0,9,9,-91+i*8,-39)
            food(c,(91-81)*k,-39*k,k,16,offs(tick));q=ease(seg(p,.35,.7));R=skia.Rect.MakeXYWH(7*k,-42*k,87*k,15*k);c.drawRoundRect(R,10,10,paint(GRN,q,w=5));c.drawRoundRect(R,10,10,paint(GRN,q*.5,w=16,blur=14));c.restore();dust(c,t,a=.5)
            return
        draw(c,im,(-120+hx,-300+hy,W+240,H+500),blur=30,gain=0.3);dust(c,t)
        if m=='macro': k=lerp(19,31,ease(p));macro(c,t,k,W/2+hx+lerp(-60,90,p),H/2+hy,tick)
        elif m=='jitter': macro(c,t,18+2*p,W/2+hx,H/2+hy,fulltick(t,every=.34))
        elif m=='last':
            k=lerp(18,24,p);macro(c,t,k,W/2,H/2,tick);c.drawRect(skia.Rect.MakeWH(W,H),paint(0xFF000000,seg(p,.55,1)))
        elif m in('clock','ticks'):
            T0=94733+t*20;macro(c,t,15,W/2+hx,H*.30+hy,tick);x=hms(T0);z=230;fw=max(font('mono',z).measureText(ch) for ch in '0');X=W/2-fw*len(x)/2
            text(c,x,X,H*.66,'mono',z,GRN,.35,sh=0,p=paint(GRN,.35,blur=22));text(c,x,X,H*.66,'mono',z,GRN);text(c,'TIME SINCE THE GAME WAS LAUNCHED',W/2,H*.66+78,'sans',30,INK,.8*out(seg(t,.2,.8)),.5,tr=4);text(c,f'tick {int(T0):,}'+('   ×   312,871   =   seed' if m=='ticks' else ''),W/2,H*.66+134,'mono',34,AMB,out(seg(t,.5,1.1)),.5)
        elif m=='repeat':
            for r in range(2):
                n=int(t/.75);q=(94733//49+n%4)*49;k=14;y=H*(.33+.30*r);ph=(t/.75)%1;macro(c,t,k,W/2+120+hx,y+hy,0,force=[{'+':-1,'0':0,'-':1}[v] for v in jolt(q)[::-1]] if ph<.6 else [0]*10);text(c,['FIRST RUN','SECOND RUN'][r],180,y-8,'heavy',34,MUT);text(c,f'seed {q}',180,y+36,'mono',34,GRN)
            text(c,'same seed, same shake',W/2,H*.86,'sans',42,INK,out(seg(t,.6,1.2)),.5)
        elif m=='decode':
            J=[j for j in JD[0]['jolts'] if j['joltCode'].startswith('16 ')];n=int(t/2.6)%8;j=J[n*7+3];ph=t%2.6;code=j['joltCode'][3:];o=[{'+':-1,'0':0,'-':1}[v] for v in code[::-1]];k=19;x0=W/2-40.5*k+hx;y0=H*.27+hy;food(c,x0,y0,k,16,[v*out(seg(ph,0,.12)) for v in o])
            for i,ch in enumerate(code): q=out(seg(ph,.25+i*.05,.5+i*.05));X=x0+i*8*k+4.5*k;text(c,{'+':'▲','0':'–','-':'▼'}[ch],X,y0+15.5*k+(1-q)*20,'sans',52,{'+':GRN,'0':MUT,'-':RED}[ch],q,.5)
            q=out(seg(ph,1.0,1.4));text(c,'only one time fits this pattern',W/2,H*.70,'sans',34,INK,.8*q,.5);text(c,hms(j['uptime']),W/2,H*.86,'mono',130,GRN,q,.5);text(c,f"'UNCUT' VS 5 Hunters at {j['timecode'].split('|')[0]}   ·   published reading",W/2,H*.94,'reg',26,MUT,q,.5)
# ── the clock chart
SEGS=[]
for d_ in JD:
    P_=[(sec(j['timecode']),j['uptime']/20) for j in d_['jolts']];S_=[[P_[0]]]
    for a_,b_ in zip(P_,P_[1:]):
        if abs((b_[1]-a_[1])-(b_[0]-a_[0]))>.35: S_.append([])
        S_[-1].append(b_)
    SEGS.append(S_)
TTL=['“UNCUT” VS 5 Hunters','“UNEDITED” 5 Hunters Finale Rematch','“UNEDITED” 4 Hunters Finale'];NC=[14,21,11];LEN=[7992,6397,10796]
hm=lambda s:f'{int(s//3600)}:{int(s//60)%60:02d}'
class CLOCK(Shot):
    look='cold'
    def __init__(s,m): s.m=m;s.sfx='chart'
    def axes(s,c,L,x0,x1,y0,y1,a,xt='time in the video',yt='time on the game clock',lab=1):
        x,y,w,h=L;ax=lambda v:x+(v-x0)/(x1-x0)*w;ay=lambda v:y+h-(v-y0)/(y1-y0)*h
        st=next(q for q in(5,10,30,60,300,600,1800,3600,7200) if (x1-x0)/q<=8);sy=next(q for q in(5,10,30,60,300,600,1800,3600,7200) if (y1-y0)/q<=7);F=(lambda v:hm(v)) if x1-x0>1200 else (lambda v:f'{int(v//60)}:{int(v%60):02d}' if v<3600 else f'{int(v//3600)}:{int(v//60)%60:02d}:{int(v%60):02d}')
        v=math.ceil(x0/st)*st
        while v<=x1: c.drawLine(ax(v),y,ax(v),y+h,paint(0xFFFFFFFF,.07*a,w=1.5));lab and text(c,F(v),ax(v),y+h+38,'mono',22,MUT,a,.5);v+=st
        v=math.ceil(y0/sy)*sy
        while v<=y1: c.drawLine(x,ay(v),x+w,ay(v),paint(0xFFFFFFFF,.07*a,w=1.5));lab and text(c,(hm if y1-y0>1200 else F)(v),x-16,ay(v)+8,'mono',22,MUT,a,1);v+=sy
        c.drawLine(x,y,x,y+h,paint(INK,.5*a,w=2));c.drawLine(x,y+h,x+w,y+h,paint(INK,.5*a,w=2));text(c,xt,x+w,y+h+78,'sans',26,INK,.75*a,1);text(c,yt,x,y-24,'sans',26,INK,.75*a);return ax,ay
    def plot(s,c,i,L,p,x0,x1,y0,y1,k=1.,n=1,lab=1,mark=None):
        ax,ay=s.axes(c,L,x0,x1,y0,y1,1,lab=lab) if lab else s.axes(c,L,x0,x1,y0,y1,1,'','',0);c.save();c.clipRect(skia.Rect.MakeXYWH(L[0]-8,L[1]-8,L[2]+16,L[3]+16));X=lerp(x0,x1,p);prev=None;cnt=0
        for g in SEGS[i]:
            pt=[q for q in g if q[0]<=X]
            if not pt: break
            if prev and g is not SEGS[i][0]:
                cnt+=1;fr=1-seg(X-g[0][0],0,(x1-x0)*.03);c.drawLine(ax(g[0][0]),ay(prev[1]),ax(g[0][0]),ay(g[0][1]),paint(RED,.9,w=3*k));c.drawLine(ax(g[0][0]),ay(prev[1]),ax(g[0][0]),ay(g[0][1]),paint(RED,.25+.6*fr,w=12*k,blur=9))
            w=skia.Path();w.moveTo(ax(pt[0][0]),ay(pt[0][1]));[w.lineTo(ax(q[0]),ay(q[1])) for q in pt];w.lineTo(ax(pt[-1][0])+.1,ay(pt[-1][1]));c.drawPath(w,paint(GRN,.35,w=16*k,blur=10));c.drawPath(w,paint(GRN,1,w=6*k));prev=pt[-1]
            if (x1-x0)<900: [c.drawCircle(ax(q[0]),ay(q[1]),8*k,paint(INK)) for q in pt]
        if prev and p<1: c.drawCircle(ax(prev[0]),ay(prev[1]),11*k,paint(INK));c.drawCircle(ax(prev[0]),ay(prev[1]),26*k,paint(GRN,.5,blur=12))
        c.restore();return ax,ay,cnt
    def draw(s,c,t,d):
        bg(c,'cold',t);m=s.m;p=t/max(d,.1);hx,hy=handheld(t,.6);src='Data: Dart Spark’s team, re-verified for this film';L=(210,210,1500,640)
        if m.startswith('ideal'):
            c.save();z=1+.04*p;c.translate(W/2,H/2);c.scale(z,z);c.translate(-W/2+hx,-H/2+hy);cut=m=='idealcut';q={'0':0,'1':ease(p),'2':1}.get(m[-1],1);x1=60;ax,ay=s.axes(c,L,0,x1,0,150 if cut else 60,1);e=ease(seg(t,.2,1.2))
            if m=='ideal0': r=seg(t,.3,max(1,d-.3))*10;X=ax(r);c.drawCircle(X,ay(r),14,paint(INK));c.drawLine(ax(0),ay(0),X,ay(r),paint(GRN,1,w=9));text(c,f'{r:04.1f} s = {r:04.1f} s',W/2+100,400,'mono',72,INK,1,.5)
            elif not cut: c.drawLine(ax(0),ay(0),ax(60*q),ay(60*q),paint(GRN,.35,w=22,blur=12));c.drawLine(ax(0),ay(0),ax(60*q),ay(60*q),paint(GRN,1,w=9));text(c,'nothing removed',ax(33),ay(30)+60,'sans',40,INK,out(seg(t,.6,1.2)) if q>.9 else 0)
            else: c.drawLine(ax(0),ay(0),ax(30),ay(30),paint(GRN,1,w=9));c.drawLine(ax(30),ay(30),ax(30),ay(30+80*e),paint(RED,1,w=5));c.drawLine(ax(30),ay(30+80*e),ax(60),ay(60+80*e),paint(GRN,1,w=9));text(c,'something is missing',ax(30)+30,ay(66),'sans',40,RED,e)
            c.restore();dust(c,t,a=.5);return
        if m=='all':
            for i in range(3):
                e=out(seg(t,i*.18,.8+i*.18));w=500
                with plane(c,Cam(hx,hy,60*p),((i-1)*590,10+(1-e)*160,abs(i-1)*50),(0,(1-i)*-9,0)):
                    c.drawRoundRect(skia.Rect.MakeXYWH(-275,-390,550,740),14,14,paint(0xFF0C131C,.92*e));_,_,n=s.plot(c,i,(-215,-250,450,470),ease(seg(t,.4+i*.2,min(d*.8,3)+i*.2)),0,LEN[i],0,30600 if i!=0 else 18000,.62,lab=0);text(c,TTL[i],-250,-336,'sans',fit(TTL[i],'sans',30,500),INK,e);text(c,str(n if t<d*.8 and t<3.4 else NC[i]),-215+tw('jumps','sans',30)+16,336,'big',84,RED,e);text(c,'jumps',-215,328,'sans',30,MUT,e)
            credit(c,src,t);dust(c,t,a=.5);return
        cfg={'5h':(0,0,7992,0,18000),'5hempty':(0,0,7992,0,18000),'5hfr':(1,0,6397,0,30600),'4hf':(2,0,10796,0,30600),'crash':(2,5400,7300,8800,18600),'boat':(0,780,960,370,480),'patch0':(0,4500,5100,6400,13400),'patch':(0,4700,4900,6800,13200),'full':(0,2000,2760,1300,5200),'iron':(1,3500,4900,14600,20000),'george':(1,4640,4910,18850,19500),'long':(2,2500,6700,6200,11200),'ladder':(2,60,1100,-300,4700),'zoom':(0,4300,6300,6000,11200),'5hj':(0,2000,5900,1200,10800),'5hfrj':(1,4400,5700,18200,25200)}[m];i,x0,x1,y0,y1=cfg
        if m in('crash','iron','full','patch','boat','george','long','ladder'): e=ease(seg(t,0,min(1.6,d*.45)));o=(0,0,LEN[i],0,18000 if i==0 else 30600);q=1-(1-e)**1;x0,x1,y0,y1=[lerp(a,b,q) for a,b in zip(o[1:],(x0,x1,y0,y1))];pr=1
        else: pr=0 if m=='5hempty' else ease(seg(t,.2,min(4.2,d*.72)))
        ry=lerp(-10,-2,out(seg(t,0,2)));hd=m in('5h','5hfr','4hf','5hempty')
        with plane(c,Cam(hx,hy,-30+70*p),(0,0,0),(2,ry,0)):
            c.translate(-W/2,-H/2);ax,ay,n=s.plot(c,i,L,pr,x0,x1,y0,y1,1.15)
            text(c,TTL[i],L[0],112,'heavy',40,INK)
            if hd: 
                text(c,str(NC[i] if pr>.97 else min(n,NC[i])),L[0]+L[2],188,'big',150,RED,1,1,sh=14);text(c,'jumps',L[0]+L[2]-tw(str(NC[i]),'big',150)-22,186,'sans',34,MUT,1,1)
                if m=='5hempty': c.drawLine(ax(0),ay(4700),ax(7992),ay(12692),paint(INK,.35*ease(seg(t,.3,1.4)),w=4));text(c,'what uncut should look like',ax(4300),ay(8900)-40,'sans',32,INK,.7*ease(seg(t,.6,1.5)),1)
            q=out(seg(t,min(1.5,d*.4),min(2.2,d*.6)))
            def lab(v,yv,x,sub,col=RED,al=0): text(c,x,ax(v)+(26 if al==0 else -26),ay(yv),'big',92,col,q,al,sh=14);text(c,sub,ax(v)+(28 if al==0 else -28),ay(yv)+46,'sans',30,INK,q,al,sh=8)
            if m=='crash': lab(6330,13600,'+1 h 52 min','“food break”: the one Dream disclosed',GRN,1)
            if m=='long': lab(4700,8100,'54 min 26 s','the longest unbroken stretch in seven hours',GRN)
            if m=='ladder': lab(486,2900,'−58 min','the game was restarted')
            if m=='boat': lab(872,466,'−52 s','while the video moves forward 58 s',RED,1)
            if m=='full': lab(2370,3400,'+39 min','caption: he went “full screen”')
            if m=='iron': lab(4644,17200,'+37 min','the same iron, taken twice',RED,1)
            if m=='george': lab(4804,19130,'+3 min 15 s','“the first uncut with one cut in it”')
            if m=='5hj': lab(2403,2500,'+39 min','');lab(5563,4600,'+31 min','',RED,1)
            if m=='5hfrj': lab(5032,21000,'+1 h 3 min','',RED,1)
            if m=='patch': lab(4819,10000,'+1 h 34 min','…and back again.')
        credit(c,src,t);dust(c,t,a=.5)
# ── odds
class BARTER(Shot):
    look='warm'
    def __init__(s,m): s.m=m;s.sfx='tick'
    def draw(s,c,t,d):
        bg(c,'warm' if s.m!='many' else 'case',t);p=t/max(d,.1);hx,hy=handheld(t);pg='mc/entity/piglin/piglin.png'
        def head(x,y,z,k,ry,cam): 
            F=box_faces((x,y,z),(10*k,8*k,8*k),skin(pg,0,0,10,8,8),(0,ry,0));F+=box_faces((x+math.sin(math.radians(ry))*-4.5*k,y+2*k,z-math.cos(math.radians(ry))*4.5*k),(4*k,4*k,1*k),skin(pg,31,1,4,4,1),(0,ry,0));B_=rot(0,ry,0)
            for sx,u in((-5.6,39),(5.6,51)): q=np.array([x,y,z])+B_@np.array([sx*k,-1*k,0]);F+=box_faces(q,(1*k,5*k,4*k),skin(pg,u,6,1,5,4),(0,ry,18 if sx>0 else -18))
            draw_faces(c,cam,F)
        cam=Cam(hx,hy,60*p,0,0,0)
        if s.m in('one','explain'):
            dust(c,t);head(430,-30,0,46,math.sin(t*.8)*14+22,cam);ph=t%2.4;names=['string','gravel_','iron_nugget','ender_pearl','fire_charge','leather'];n=int(t/2.4)%6
            for q0,(a,b,nm) in enumerate(((0,1.0,'gold_ingot'),(1.15,2.2,names[n] if names[n]!='gravel_' else 'quartz'))):
                q=seg(ph,a,b)
                if 0<q<1: x0,x1=(W*.16,W*.66) if q0==0 else (W*.62,W*.24);x=lerp(x0,x1,q);y=H*.62-math.sin(q*math.pi)*330;item(c,nm,x,y,190,q*8,glow=AMB if q0==0 else (0xFF35E0B0 if nm=='ender_pearl' else None))
        else:
            r=np.random.default_rng(5);n=262;pearl=set(r.choice(n,42,replace=False))
            for i in range(n):
                z=.35+r.random()*1.2;x=r.random()*W;t0=r.random()*max(d*.8,1);v=430*z;yy=-160+(t-t0)*v
                if yy<-150 or yy>H+150: r.random();continue
                item(c,'ender_pearl' if i in pearl else ['string','leather','iron_nugget','quartz','fire_charge'][i%5],x+hx*z,yy,92*z,t*2+i,a=min(1,z),glow=0xFF35E0B0 if i in pearl else None)
class ITEMS(Shot):
    def __init__(s,m): s.m=m;s.sfx='tick'
    def draw(s,c,t,d):
        bg(c,'cold' if s.m!='blaze' else 'warm',t);dust(c,t);p=t/max(d,.1);hx,hy=handheld(t);n={'goal':['ender_eye'],'two':['ender_pearl','blaze_rod'],'blaze':['blaze_rod']}[s.m];L={'ender_eye':'EYES OF ENDER open the final door','ender_pearl':'ENDER PEARL','blaze_rod':'BLAZE ROD'}
        for i,q in enumerate(n): e=back(seg(t,.05+i*.35,.7+i*.35));x=W/2+(i-(len(n)-1)/2)*680+hx;z=(430+30*p)*max(.01,e);item(c,q,x,H*.44+hy+math.sin(t*1.6+i)*12,z,math.sin(t*1.1+i)*.7,glow={'ender_eye':0xFF4ED07A,'ender_pearl':0xFF2FD3B0,'blaze_rod':AMB}[q]);text(c,L[q],x,H*.84,'big',78,INK,out(seg(t,.4+i*.35,1+i*.35)),.5,sh=12)
class ODDS(Shot):
    look='warm'
    def __init__(s,k,n,l): s.k,s.n,s.l=k,n,l;s.sfx='count'
    def draw(s,c,t,d):
        bg(c,'warm',t);C=47;k=33;r=np.random.default_rng(3);hit=set(r.choice(s.n,s.k,replace=False));hx,hy=handheld(t,.6)
        with plane(c,Cam(hx,hy,40*t/max(d,.1)),(0,-40,0),(10,-6,0)):
            for i in range(s.n):
                e=out(seg(t,i*.0022,.3+i*.0022));x=(i%C-C/2+.5)*k;y=(i//C-4.5)*k*1.35;h=i in hit;q=ease(seg(t,1.2,1.8)) if h else 0
                if e<=0: continue
                c.drawRoundRect(skia.Rect.MakeXYWH(x-13*e,y-13*e,26*e,26*e),4,4,paint(0xFF6B6250 if not h else 0xFF35E0B0,(.55 if not h else .55+.45*q)))
                if h and q: c.drawImageRect(tex('mc/item/ender_pearl.png'),skia.Rect.MakeXYWH(x-22*q,y-22*q,44*q,44*q),NEAR)
        text(c,f'{s.k} in {s.n}',W/2,H*.86,'big',130,INK,out(seg(t,.9,1.5)),.5,sh=14);text(c,s.l,W/2,H*.86+58,'sans',34,0xFF35E0B0,out(seg(t,1.1,1.7)),.5)
class BARS(Shot):
    def __init__(s,m): s.m=m;s.sfx='chart'
    def draw(s,c,t,d):
        rod='rod' in s.m;ex='exp' in s.m;bg(c,'warm' if ex else 'case',t);dust(c,t,a=.6);n,e,g=(305,152.5,211) if rod else (262,12.4,42);nm='blaze_rod' if rod else 'ender_pearl';u=5 if rod else 1;hx,hy=handheld(t,.5);p=t/max(d,.1)
        with plane(c,Cam(hx,hy,50*p),(0,0,0),(4,-8+4*p,0)):
            for r,(v,lab,col) in enumerate(((e,'fair odds',INK),(g,'Dream',GRN))):
                q=1 if (r==0 and not ex) else ease(seg(t,.15,1.6)) if r==0 or not ex else 0;y=-190+r*320;text(c,lab,-790,y-70,'heavy',40,col,1 if r==0 or not ex else .25)
                for i in range(int(round(v/u))):
                    a=clamp(q*v/u-i)
                    if a>0: z=(38 if not rod else 34);cw=36;c.drawImageRect(tex(f'mc/item/{nm}.png'),skia.Rect.MakeXYWH(-790+(i%21)*(cw+8),y-40+(i//21)*62-(1-a)*40,z*1.25,z*1.25),NEAR,skia.Paint(Alphaf=a))
                if q: text(c,f'{(round(v) if not rod or r else 153)*q:.0f}',760,y+70,'big',220,INK if r==0 else RED,1,1,sh=16)
        text(c,f'out of {n} '+('blazes' if rod else 'trades')+('   ·   one icon = 5' if rod else ''),W/2,H*.93,'sans',30,MUT,1,.5)
SIM=json.load(open(Path(__file__).parent/'data/sim.json'));HI={int(k):v for k,v in SIM['hist'].items()}  # real output of data/odds.py
class HIST(Shot):
    look='cold'
    def __init__(s,m): s.m=m;s.sfx='chart'
    def draw(s,c,t,d):
        bg(c,'cold' if s.m!='gap' else 'case',t);p=t/max(d,.1);e=ease(seg(t,.0,1.1)) if s.m!='build' else 0;z=1 if s.m=='build' else lerp(1,2.1,e) if s.m=='best' else lerp(2.1,2.3,e);cx=lerp(0,1360,e) if s.m=='best' else 1360 if s.m=='gap' else 0;hx,hy=handheld(t,.5);c.save();c.translate(hx,hy);x0,bw,y0=170,37,880;f=lambda v:x0+v*bw
        c.translate(W/2,y0);c.scale(z,z);c.translate(-(lerp(W/2,f(39),1 if s.m=='gap' else e) if s.m!='build' else W/2),-y0+(0 if s.m=='build' else 40*e if s.m=='best' else 40))
        for k,v in HI.items():
            q=ease(seg(t,.1+k*.03,.8+k*.03)) if s.m=='build' else 1;h=(math.log10(v)+.55)/9.3*620*q;c.drawRect(skia.Rect.MakeLTRB(f(k)-15,y0-h,f(k)+15,y0),paint(0xFF35E0B0 if k!=40 or s.m=='build' else AMB,.92))
        c.drawLine(x0-30,y0,f(45),y0,paint(INK,.5,w=2))
        for k in range(0,45,5): text(c,str(k),f(k),y0+34,'mono',22,MUT,1,.5)
        if s.m!='build': q=out(seg(t,.8,1.4)) if s.m=='best' else 1;text(c,'luckiest: 40',f(37.7),y0-172,'heavy',24,AMB,q);text(c,'1 in 4 billion',f(37.7),y0-148,'reg',16,INK,q*.8);c.drawLine(f(40),y0-138,f(40),y0-62,paint(AMB,q,w=2))
        if s.m=='gap': q=ease(seg(t,.2,.8));c.drawLine(f(42),y0,f(42),y0-300*q,paint(RED,1,w=4));c.drawLine(f(42),y0,f(42),y0-300*q,paint(RED,.6,w=16,blur=10));text(c,'Dream: 42',f(42)+14,y0-270,'heavy',30,RED,q)
        c.restore()
        if s.m=='build': text(c,'4,000,000,000 fair runs of 262 trades',W-130,150,'heavy',42,INK,out(seg(t,.3,.9)),1);text(c,'successful pearl trades per run (log scale)',W-130,200,'reg',30,MUT,out(seg(t,.4,1)),1)
        credit(c,'Our simulation, from the report’s published odds (20/423)',t);dust(c,t,a=.4)
class STREAMS(Shot):
    def __init__(s): s.sfx='tick'
    def draw(s,c,t,d):
        bg(c,'case',t);dust(c,t,a=.6);hx,hy=handheld(t,.6)
        with plane(c,Cam(hx,hy,60*t/max(d,.1)),(0,0,0),(5,-7,0)):
            for i in range(11):
                l=i>=5;e=back(seg(t,.05+i*.06,.5+i*.06));x=(i-5)*158;q=ease(seg(t,.9,1.5));k=max(.01,e);y=-30 if l else 20*q;R=skia.Rect.MakeXYWH(x-68*k,y-90*k,136*k,180*k);c.drawRoundRect(R,10,10,paint(RED if l else 0xFF3A3F47,(.25+.65*q) if l else .8-.45*q));text(c,str(i+1),x,y+34,'big',96*k,INK,1 if l else 1-.55*q,.5)
            text(c,'the lucky six',3*158,140,'heavy',44,RED,out(seg(t,1,1.6)),.5);text(c,'the first five',-3*158,190,'sans',36,MUT,out(seg(t,.6,1.2)),.5)
class CODE(Shot):
    look='cold'
    def __init__(s,m): s.m=m;s.sfx='type'
    TX={'uniq':['# can two moments share one twitch?','','for tick in range(0, 12 * 72000, 61):','    seen[twitch(tick)].append(tick)','','once only                 # 78 %','two in a row, once only   # 99.99 %'],'jolt':['# the food bar, exactly as the game does it','','if tick % (food * 3 + 1) == 0:','    rng = Random(tick * 312871)','    for drumstick in range(10):','        y += rng.nextInt(3) - 1'],'odds':['# appendix A of the report, trade by trade','','trades = [22, 5, 24, 18, 4, 1, 7, 12, 26, ...]','pearls = [ 3, 2,  2,  2, 0, 1, 2,  5,  3, ...]','','sum(trades), sum(pearls)      # 262, 42','P(at least 42)                # 1 in 179 billion']}
    def draw(s,c,t,d):
        bg(c,'cold',t);dust(c,t,a=.5);L=s.TX[s.m];p=t/max(d,.1);hx,hy=handheld(t,.7);n=int(seg(t,.1,min(d*.75,3.2))*sum(len(l)+1 for l in L)) if s.seed%2==0 or 1 else 999
        with plane(c,Cam(hx,hy,-20+70*p),(0,0,0),(4,lerp(11,4,out(p)),0)):
            R=skia.Rect.MakeXYWH(-790,-350,1580,700);c.drawRoundRect(R.makeOffset(14,40),18,18,paint(0xFF000000,.7,blur=40));c.drawRoundRect(R,18,18,paint(0xFF0B1016));c.drawRoundRect(R,18,18,paint(0xFFFFFFFF,.14,w=2));[c.drawCircle(-750+i*28,-316,8,paint(q)) for i,q in enumerate((0xFFFF5F57,0xFFFEBC2E,0xFF28C840))]
            for i,l in enumerate(L):
                q=l[:max(0,n)];n-=len(l)+1
                if q: 
                    com=q.startswith('#');y=-210+i*82;h=q.find('#') if not com else -1
                    text(c,q if h<0 else q[:h],-740,y,'mono',45,MUT if com else INK);h>0 and text(c,q[h:],-740+tw(q[:h],'mono',45),y,'mono',45,GRN)
class MATCH(Shot):
    look='def'
    ALL=[(j['joltCode'].split(' ')[1],'H' in j['joltCode'].split(' ')[0],j['uptime']) for d in JD for j in d['jolts']]
    def __init__(s,done=0,ctl=0): s.done,s.ctl=done,ctl;s.sfx='type'
    def draw(s,c,t,d):
        bg(c,'case' if s.ctl else 'def',t);p=t/max(d,.1);v=int(out(seg(t,.1,d*.85),2)*4587) if not s.done else 4587;o=int(t*(26 if s.done else 60));hx,hy=handheld(t,.5)
        with plane(c,Cam(hx,hy,30*p),(0,0,120),(0,-14,0)):
            for i in range(17):
                k,h,u=s.ALL[(o+i)*7%4587];y=-560+i*70-(t*(26 if s.done else 60)%1)*70;g=jolt(u+(1 if s.ctl else 0),h);ok=g==k;text(c,f'{u:>7}',-760,y,'mono',38,MUT);text(c,k.replace('-','−'),-520,y,'mono',38,INK,.9);text(c,g.replace('-','−'),-200,y,'mono',38,GRN if ok else RED,.9);text(c,'match' if ok else 'no',120,y,'heavy',34,GRN if ok else RED)
        shade(c,W*.78,W*.40,.95);text(c,f'{0 if s.ctl else v:,}',W-110,H/2+60,'big',250,RED if s.ctl else GRN,1,1,sh=18);text(c,'of 4,587 match',W-110,H/2+124,'sans',40,INK,1,1);text(c,'clock shifted by one tick' if s.ctl else 'published  vs  our calculation',W-110,H/2-190,'sans',32,MUT,1,1)
# ── walls, lines, little machines
WL={'dream':['WJw_PtZpnnQ_1','qvcnEsA2mL8_1','Wt1J9FGGqOU_1','km1IlBAZJH0_1','LNsxw4VRTgQ_1','WJw_PtZpnnQ_3','LNsxw4VRTgQ_default','km1IlBAZJH0_default','qvcnEsA2mL8_2','Wt1J9FGGqOU_3','km1IlBAZJH0_3','LNsxw4VRTgQ_3'],'verdict':['gMYw9LcLCb4_default','8Ko3TdPy0TU_default','VczZCoZ21jk_default','G3Yzk-3SZfs_default','6RGqs-Nyhq8_default','gMYw9LcLCb4_1','rWiZqBjyMEA_default','e7XVFBCM43Q_default','h1t5c2UGWec_default','4suO--caPRQ_default','gMYw9LcLCb4_3','Sd5SQ40sCoI_default'],'uncut':['qvcnEsA2mL8_1','Wt1J9FGGqOU_1','WJw_PtZpnnQ_1','qvcnEsA2mL8_2','Wt1J9FGGqOU_2','WJw_PtZpnnQ_2','qvcnEsA2mL8_3','Wt1J9FGGqOU_3','WJw_PtZpnnQ_3','qvcnEsA2mL8_1','Wt1J9FGGqOU_1','WJw_PtZpnnQ_1']}
class W_(Shot):
    def __init__(s,k): s.k=k;s.sfx='whoosh'
    def draw(s,c,t,d):
        bg(c,'neutral',t);p=t/max(d,.1);e=out(p,2);cam=Cam(lerp(-500,330,e),lerp(-160,40,e),lerp(-900,-330,e),lerp(-6,3,e),lerp(-20,8,e),lerp(-4,0,e));L=[]
        for i,n in enumerate(WL[s.k]): x=(i%4-1.5)*640;y=(i//4-1)*380;z=((i*7)%5-2)*90;L.append((z,x,y,n,i))
        for z,x,y,n,i in sorted(L,reverse=True):
            q=out(seg(t,((i*5)%12)*.035,.5+((i*5)%12)*.035));bl=abs(z)/90*2.2*(1-.4*e)
            with plane(c,cam,(x,y+(1-q)*200,z),((i%3-1)*3,(i%2*2-1)*4,(i%5-2)*.9)): R=skia.Rect.MakeXYWH(-300,-169,600,338);c.drawRect(R.makeOffset(12,24),paint(0xFF000000,.6*q,blur=22));draw(c,f'th/{n}.jpg',(-300,-169,600,338),a=q,blur=bl);c.drawRect(R,paint(0xFFFFFFFF,.18*q,w=2))
        dust(c,t,cx=e*800);credit(c,'Stills and thumbnails: '+('DreamXD, Dream' if s.k!='verdict' else 'as uploaded by each channel')+' / YouTube',t)
W_.__name__='W'
class LINE(Shot):
    look='warm'
    def __init__(s,L): s.L=L;s.sfx='whoosh'
    def draw(s,c,t,d):
        bg(c,'warm',t);n=len(s.L);e=ease(seg(t,.1,max(1.2,d*.7)));sp=620;hx,hy=handheld(t,.6);cam=Cam(lerp(-60,(n-1)*sp+40,e)+hx,hy-20,lerp(-300,120,ease(t/max(d,.1))),0,-9,0);dust(c,t,cx=e*1500)
        with plane(c,cam): c.drawLine(-900,0,(n-1)*sp*e+60,0,paint(AMB,.9,w=5));c.drawLine(-900,0,(n-1)*sp*e+60,0,paint(AMB,.4,w=18,blur=10))
        for i,(a,b) in enumerate(s.L):
            q=out(seg(e*(n-1)+.35-i,0,.6))
            if q>0:
                with plane(c,cam,(i*sp,0,-30)): c.drawCircle(0,0,17*q,paint(INK));text(c,a,0,-60,'big',118,INK,q,.5,sh=14);text(c,b,0,84,'sans',38,0xFFE9DFC8,q,.5,sh=8)
class GROW(Shot):
    look='def'
    def __init__(s): s.sfx='chart'
    def draw(s,c,t,d):
        bg(c,'def',t);e=ease(seg(t,.1,min(3,d*.85)));P_=skia.Path();x0,y0=180,880;P_.moveTo(x0,y0)
        for i in range(81):
            u=i/80;
            if u>e: break
            P_.lineTo(x0+u*1520,y0-640*(u**3.1))
        c.drawPath(P_,paint(GRN,.4,w=26,blur=16));c.drawPath(P_,paint(GRN,1,w=10));z=170;k=e;x,y=x0+k*1520,y0-640*k**3.1;c.save();P2=skia.Path();P2.addCircle(x,y,84);c.clipPath(P2,True);c.drawImageRect(img('yt_channel.png'),skia.Rect.MakeXYWH(576,608,320,320),skia.Rect.MakeXYWH(x-84,y-84,168,168),SMP);c.restore();c.drawCircle(x,y,84,paint(INK,1,w=6));text(c,'Illustration of growth, not exact monthly figures',102,1012,'sans',21,INK,.7,tr=1);dust(c,t,a=.5)
class SEED(Shot):
    look='def'
    def __init__(s): s.sfx='tick'
    def draw(s,c,t,d):
        bg(c,'def',t);p=t/max(d,.1);e=ease(seg(t,.4,1.9));cam=orbit(0,150,0,1750-140*p,27);F=[];r=lambda x,z:math.sin(x*.55+1)*1.1+math.cos(z*.6)*1.0+math.sin((x+z)*.35)*1.2;k=86;a=t*7+20;ca,sa=math.cos(math.radians(a)),math.sin(math.radians(a));C=[]
        for x in range(-6,7):
            for z in range(-6,7):
                h=round(r(x,z));g=out(seg(e*2.2-math.hypot(x,z)/8,0,.8))
                if g<=0: continue
                X,Z=x*ca+z*sa,-x*sa+z*ca;wt=h<0;tp='mc/block/sand.png' if h<=0 else 'mc/block/grass_block_top.png';sd='mc/block/sand.png' if h<=0 else 'mc/block/grass_block_side.png'
                gt=(tp,0,0,16,16,(.55,.95,.38)) if h>0 else (tp,);f={q:(sd,) for q in'nsew'};f['u']=gt;f['d']=(sd,);C+=box_faces((X*k,170-h*k*.5+(1-g)*300,Z*k),(k,k,k),f,(0,-a,0))
        draw_faces(c,cam,C);sd='1234567890';q=int(seg(t,.1,1.1)*len(sd));c.drawRect(skia.Rect.MakeXYWH(-90,-90,W+180,340),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,60),(0,250)],[0xCC000000,0])));text(c,'seed: '+sd[:q],W/2,150,'mono',74,GRN,1,.5,sh=12);text(c,'one number  →  one entire world',W/2,212,'sans',34,INK,out(seg(t,1.2,1.8)),.5,sh=8);text(c,'Illustration: example seed and terrain',102,1012,'sans',21,INK,.8,tr=1,sh=5);c.drawRect(skia.Rect.MakeXYWH(84,993,4,22),paint(AMB));dust(c,t,a=.5)
class TW(Shot):
    look='cold'
    def __init__(s,x): s.x=x;s.sfx='type'
    def draw(s,c,t,d):
        bg(c,'cold',t);dust(c,t,a=.6);e=out(seg(t,0,.8));hx,hy=handheld(t,.7);p=t/max(d,.1)
        with plane(c,Cam(hx,hy,60*p),(0,(1-e)*90,0),(2,-5+4*p,0)):
            R=skia.Rect.MakeXYWH(-600,-190,1200,380);c.drawRoundRect(R.makeOffset(12,36),20,20,paint(0xFF000000,.6,blur=36));c.drawRoundRect(R,20,20,paint(0xFFFFFFFF));P2=skia.Path();P2.addCircle(-520,-110,44);c.save();c.clipPath(P2,True);c.drawImageRect(img('yt_channel.png'),skia.Rect.MakeXYWH(576,608,320,320),skia.Rect.MakeXYWH(-564,-154,88,88),SMP);c.restore()
            text(c,'dream',-456,-118,'heavy',34,0xFF0F1419);text(c,'@dreamwastaken',-456,-78,'reg',28,0xFF536471);text(c,s.x[:int(seg(t,.4,1.3)*len(s.x)+.01)],-560,10,'reg',52,0xFF0F1419);text(c,'pastebin.com/…',-560,78,'reg',44,0xFF1D9BF0,out(seg(t,1.3,1.7)));text(c,'May 30, 2021',-560,150,'reg',28,0xFF536471)
        text(c,'Re-typeset: the original tweet was deleted. Wording reported by PC Gamer.',102,1012,'sans',21,INK,.75,tr=.6)
class FOLDER(Shot):
    look='def'
    def __init__(s): s.sfx='tick'
    def draw(s,c,t,d):
        bg(c,'def',t);dust(c,t,a=.6);hx,hy=handheld(t,.6)
        for i,(x,l) in enumerate(((-520,'the challenge server'),(520,'Dream’s own computer'))):
            with plane(c,Cam(hx,hy,40*t/max(d,.1)),(x,0,0),(0,8 if i==0 else -8,0)): c.drawRoundRect(skia.Rect.MakeXYWH(-330,-250,660,500),18,18,paint(0xFF0D1510,.95));c.drawRoundRect(skia.Rect.MakeXYWH(-330,-250,660,500),18,18,paint(GRN if i==0 else INK,.5,w=3));text(c,l,0,320,'heavy',38,INK,1,.5,sh=8)
        q=ease(seg(t,.8,2.0));
        def file(x,y,a): c.drawRoundRect(skia.Rect.MakeXYWH(x-190,y-52,380,104),12,12,paint(0xFF1C2A1E,a));text(c,'boosted drop rates',x,y+12,'mono',30,GRN,a,.5)
        file(W/2-520,H/2,1);(q>0) and file(lerp(W/2-520,W/2+520,q),H/2-math.sin(q*math.pi)*190,1);text(c,'he says he didn’t know',W/2+520,H/2+130,'sans',30,AMB,out(seg(t,2.1,2.7)),.5)
class FALL(Shot):
    look='cold'
    def __init__(s,m): s.m=m;s.sfx={'land':'splash','jump':'whoosh'}.get(m,'tick')
    def draw(s,c,t,d):
        m=s.m;p=t/max(d,.1);sky=skia.GradientShader.MakeLinear([(0,0),(0,H)],[0xFF17263C,0xFF5C86B8] if m!='land' else [0xFF243A58,0xFF7FA7CF]);c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=sky));k=90;hx,hy=handheld(t,1.4);F=[]
        if m=='tower': y=0;cam=orbit(hx,-60+hy,0,lerp(1500,820,ease(p)),lerp(6,26,ease(p)));a=24+t*5;py=0
        elif m in('jump','craft'): v=1500 if m=='jump' else 1900;off=(t*v)%(k*1);cam=orbit(hx+(300 if m=='craft' else 0),hy-60,0,1150-200*p,52 if m=='jump' else 8,5*math.sin(t*2));a=30+t*24;py=0
        elif m=='land': cam=orbit(hx,90+hy,0,lerp(1700,1050,out(p)),30);a=20+t*4;py=0
        else: cam=Cam(0,0,0);a=0;py=0
        ca,sa=math.cos(math.radians(a)),math.sin(math.radians(a));R3=lambda x,z:(x*ca+z*sa,-x*sa+z*ca)
        if m in('tower','jump','craft'):
            tx,tz=R3(0,0) if m=='tower' else R3(-260,160)
            for i in range(-6,10): F+=cube((tx,(45+i*k if m=='tower' else i*k-off),tz),k,'mc/block/cobblestone.png' if i%4 else 'mc/block/mossy_cobblestone.png',r=(0,-a,0)) if not (m=='tower' and i<0) else []
            ste=steve((0 if m=='tower' else 60,py,0 if m=='tower' else -60),6.2,r=((0 if m=='tower' else 18),-a+200,0),path=runner_skin(),arms=(18*math.sin(t*7) if m=='tower' else 150+20*math.sin(t*16)),legs=20*math.sin(t*(3 if m=='tower' else 13)))
            draw_faces(c,cam,F,.95);draw_faces(c,cam,ste,1.05)
            if m!='tower':
                for i in range(26): r=np.random.default_rng(i);x=r.random()*W;y=H-((t*(1900+900*r.random())+r.random()*H)%(H+300))+100;c.drawLine(x,y,x,y+90+90*r.random(),paint(0xFFFFFFFF,.16,w=3))
            if m=='craft':
                q=back(seg(t,.35,.75));kk=4.4*max(.01,q);gw,gh=176*kk,76*kk;X,Yy=W*.545,H/2-gh/2;c.save();c.translate(X,Yy);c.drawImageRect(tex('mc/gui/container/crafting_table.png',0,0,176,76),skia.Rect.MakeWH(gw,gh),NEAR)
                for i,(u,v) in enumerate(((30,17),(66,17),(30,35),(48,35),(66,35))): t<9 and seg(t,.8+i*.09,.86+i*.09)>=1 and draw_faces and c.drawImageRect(tex('mc/block/oak_planks.png'),skia.Rect.MakeXYWH(u*kk+2*kk,v*kk+2*kk,12*kk,12*kk),NEAR)
                seg(t,1.4,1.45)>=1 and c.drawImageRect(tex('mc/item/oak_boat.png'),skia.Rect.MakeXYWH(124*kk,35*kk,16*kk,16*kk),NEAR);c.restore()
        elif m=='land':
            for x in range(-5,6):
                for z in range(-4,6): X,Z=R3(x*k,z*k);F+=box_faces((X,180+4*math.sin(t*3+x+z),Z),(k,k*.5,k),{'u':('mc/block/water_still.png',0,0,16,16,(.25,.42,.95)),**{q:('mc/block/water_still.png',0,0,16,16,(.2,.35,.8)) for q in 'nsew'}},(0,-a,0))
            draw_faces(c,cam,F);q=out(seg(t,0,.35),3);y=lerp(-900,150,seg(t,0,.22)**2) if t<.22 else 150-26*math.exp(-3*(t-.22))*abs(math.sin((t-.22)*7));bt='mc/block/oak_planks.png';B=[]
            for (ox,oy,oz,sx,sy,sz) in ((0,0,0,200,16,110),(0,-26,-55,200,40,14),(0,-26,55,200,40,14),(-100,-26,0,14,40,120),(100,-26,0,14,40,120)): X,Z=R3(ox,oz);B+=box_faces((X,y+oy,Z),(sx,sy,sz),{q:(bt,) for q in 'nsewud'},(0,-a,0))
            X,Z=R3(10,0);draw_faces(c,cam,B);draw_faces(c,cam,steve((X,y+14,Z),5.2,r=(0,-a+110,0),path=runner_skin(),arms=40,legs=80))
            for i in range(40): r=np.random.default_rng(i);u=seg(t,.2,1.2);an=r.random()*6.28;x,yy,_=cam.pt((math.cos(an)*u*420,150-math.sin(u*math.pi)*260*r.random(),math.sin(an)*u*300));0<u<1 and c.drawRect(skia.Rect.MakeXYWH(x,yy,14,14),paint(0xFFBFE0FF,1-u))
        else:
            draw(c,'th/qvcnEsA2mL8_3.jpg',(-100,-300,W+200,H+400),blur=20,gain=0.4);two=s.seed%2==0;kk=(6.6 if two else 8)+.5*p;hc=700 if two else H/2;red=lambda k,x,y,t0:c.drawCircle(x,y,14*k*lerp(1.4,1,out(seg(t,t0,t0+.4))),paint(RED,out(seg(t,t0,t0+.2)),w=8))
            if two:                                                                # the crafting table's window above the hotbar: the boat is in both
                g=5.6+.3*p;x0,y0=W/2+hx-88*g,335+hy-38*g;c.drawImageRect(tex('mc/gui/container/crafting_table.png',0,0,176,76),skia.Rect.MakeXYWH(x0,y0,176*g,76*g),NEAR)
                for u,v in((30,17),(66,17),(30,35),(48,35),(66,35)): c.drawImageRect(tex('mc/block/oak_planks.png'),skia.Rect.MakeXYWH(x0+(u+1)*g,y0+(v+1)*g,14*g,14*g),NEAR)
                c.drawImageRect(tex('mc/item/oak_boat.png'),skia.Rect.MakeXYWH(x0+124*g,y0+35*g,16*g,16*g),NEAR);red(g,x0+132*g,y0+43*g,.5)
            c.save();c.translate(W/2+hx,hc+hy);wd='mc/gui/widgets.png';c.drawImageRect(tex(wd,0,0,182,22),skia.Rect.MakeXYWH(-91*kk,-11*kk,182*kk,22*kk),NEAR)
            for i,n in enumerate(['iron_sword','iron_axe','cooked_beef','water_bucket','oak_boat']): i!=4 and c.drawImageRect(tex(f'mc/item/{n}.png'),skia.Rect.MakeXYWH((-88+i*20)*kk,-8*kk,16*kk,16*kk),NEAR)
            on=1 if t>.8 or two else 0
            if on: c.drawImageRect(tex('mc/item/oak_boat.png'),skia.Rect.MakeXYWH((-88+80)*kk,-8*kk,16*kk,16*kk),NEAR);red(kk,0,0,1.1 if two else .8)
            c.restore();text(c,'the same boat, in two places at once' if two else 'the boat, already in the hotbar',W/2,890 if two else H*.76,'heavy',46,INK,out(seg(t,.9,1.5)),.5,sh=10)
        text(c,'Reconstruction, built with the game’s textures',102,1012,'sans',21,INK,.8,tr=1,sh=5);c.drawRect(skia.Rect.MakeXYWH(84,993,4,22),paint(AMB))
class FRAMES(Shot):
    look='case'
    def __init__(s): s.sfx='count'
    def draw(s,c,t,d):
        bg(c,'case',t);dust(c,t,a=.5);n=7
        for i in range(n):
            e=back(seg(t,.05+i*.08,.5+i*.08));x=(i-3)*250;hot=1<=i<=4
            with plane(c,Cam(*handheld(t,.6),50*t/max(d,.1)),(x,0,0),(0,-10,0)): k=max(.01,e);R=skia.Rect.MakeXYWH(-105*k,-120*k,210*k,240*k);c.drawRoundRect(R,8,8,paint(0xFF1A1516));c.drawRoundRect(R,8,8,paint(RED if hot else 0xFF555B63,1,w=5 if hot else 2));c.drawImageRect(tex('mc/gui/widgets.png',1,1,20,20),skia.Rect.MakeXYWH(-70*k,-82*k,140*k,140*k),NEAR);(hot or i>4) and c.drawImageRect(tex('mc/item/oak_boat.png'),skia.Rect.MakeXYWH(-56*k,-68*k,112*k,112*k),NEAR);text(c,f'frame {i+1}',0,98,'mono',26,INK if hot else MUT,1,.5)
        text(c,'4 frames',W/2,H*.83,'big',120,RED,out(seg(t,.9,1.4)),.5,sh=14);text(c,'the boat is in the hotbar before it is taken from the grid (illustration)',W/2,H*.83+58,'sans',32,INK,out(seg(t,1,1.6)),.5)
class MENU(Shot):
    look='cold'
    def __init__(s): s.sfx='tick'
    def draw(s,c,t,d):
        im=['th/Wt1J9FGGqOU_1.jpg','th/qvcnEsA2mL8_2.jpg'][s.seed%2];cyc=1.9;n=int(t/cyc);ph=t%cyc;op=.25<ph<1.25;sh=30 if n%2 else 0;hx,hy=handheld(t,.5);draw(c,im,(-60+hx+sh,-40+hy,W+120,H+80),blur=2.5);op and c.drawRect(skia.Rect.MakeWH(W,H),paint(0xFF000000,.62))
        if op: k=5.6;q=out(seg(ph,.25,.35));c.drawImageRect(tex('mc/gui/container/inventory.png',0,0,176,166),skia.Rect.MakeXYWH(W/2-88*k,H/2-83*k,176*k,166*k),NEAR,skia.Paint(Alphaf=q))
        if 1.25<ph<1.5: c.drawRect(skia.Rect.MakeWH(W,H),paint(RED,.30*(1-(ph-1.25)/.25)))
        q=1 if ph>1.25 else 0;text(c,'CUT' if q else 'menu open' if op else '',W-130 if q else W/2+88*5.6+(W/2-88*5.6)/2,190,'big',120 if q else 78,RED if q else INK,1,1 if q else .5,sh=16);text(c,'Illustration',102,1012,'sans',21,INK,.8,tr=1,sh=5);c.drawRect(skia.Rect.MakeXYWH(84,993,4,22),paint(AMB))
class LAG(Shot):
    look='cold'
    def __init__(s): s.sfx='glitch'
    def draw(s,c,t,d):
        st=int(t*FPS);ph=t%1.7;q=t if ph<.7 or ph>1.15 else t-ph+.7;j=(int(t/1.7)%2)*70+(35 if ph>1.15 else 0);z=1.12+q*.03;draw(c,'th/Wt1J9FGGqOU_3.jpg',((W-W*z)/2+j,(H-H*z)/2,W*z,H*z),blur=1.2)
        if .7<=ph<=1.15: text(c,'LAG?',W/2,H/2+90,'big',280,INK,1 if int(t*12)%2 else .55,.5,sh=24)
        text(c,'Illustration',102,1012,'sans',21,INK,.8,tr=1,sh=5);c.drawRect(skia.Rect.MakeXYWH(84,993,4,22),paint(AMB))
# ── Dream's real reply (as captured in scriptline's thumbnail, 1280x720)
RG={'full':None,'mod':((112,133,1062,38),'“I have a mod that takes screenshots whenever I trigger it”'),'clear':((112,232,1062,37),'“hiding all of the GUI/additional on screen elements”'),'queue':((112,311,1072,36),'“typically queued for inventory close”'),'sense':((112,170,1066,54),'“It also makes a ton of sense when you pay attention to when these happen”'),'george':((112,170,1066,54),'“LIKE right after George says to cut something out of the video.”'),'lag':((112,390,1064,36),'“it compressed the screenshot on the main thread”'),'lag2':((112,408,1066,37),'“Sometimes I’d cut the lag out”'),'genuine':((112,466,1072,19),'“there are some genuine cuts”'),'full runs':((112,466,1076,36),'“the FULL RUNS, not literally a raw file”'),'silly':((112,502,1066,36),'“critiquing the name … is kind of silly”'),'scroll':((112,520,1080,70),''),'suspicious':((112,554,1072,18),'“without it ruining the flow … or being ‘suspicious’”'),'disguise':((716,554,460,36),'“The same way I disguise cuts in the main video.”')}
class R(Shot):
    look='def'
    def __init__(s,k): s.k=k;s.sfx='tick'
    def draw(s,c,t,d):
        bg(c,'def',t);p=t/max(d,.1);g=RG[s.k];e=ease(seg(t,.1,min(1.6,d*.5)));hx,hy=handheld(t,.6);n='th/lBauWJX3aAo_default.jpg'
        if g is None: z,cx,cy=lerp(1.15,1.42,ease(p)),640,350
        else: (x,y,w,h),q=g;zt=min(1500/w,1.62);z=lerp(1.35,zt if s.k!='disguise' else 2.5,e);cx,cy=lerp(640,x+w/2,e),lerp(360 if s.k!='scroll' else 200,y+h/2+(46 if q else 0),e)
        with plane(c,Cam(hx,hy,20*p),(0,0,0),(lerp(12,3,e),lerp(-13,-3,e),0)):
            c.scale(z,z);c.translate(-cx,-cy);B=skia.Rect.MakeXYWH(84,64,1112,592);c.drawRoundRect(B.makeOffset(8,20),10,10,paint(0xFF000000,.8,blur=26));c.save();c.clipRRect(skia.RRect.MakeRectXY(B,8,8),True);draw(c,n,(0,0,1280,720),blur=(1-out(seg(t,0,.5)))*8,cf=skia.ColorFilters.Matrix([1.25,0,0,0,.015,0,1.25,0,0,.015,0,0,1.25,0,.015,0,0,0,1,0]))
            if g:
                a=ease(seg(t,.7,1.4))*(s.k!='scroll');P2=skia.Path();P2.setFillType(skia.PathFillType.kEvenOdd);P2.addRect(B);P2.addRoundRect(skia.Rect.MakeXYWH(x-4,y-1,w+8,h+2),4,4);c.drawPath(P2,paint(0xFF000000,.60*a));c.drawRoundRect(skia.Rect.MakeXYWH(x-4,y-1,w+8,h+2),4,4,paint(GRN,a,w=2))
            c.restore()
        if g and q:
            c.drawRect(skia.Rect.MakeXYWH(0,H-380,W,380),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,H-380),(0,H-130)],[0,0xF2000000])));zq=fit(q,'ital',84,W-260);a=out(seg(t,.8,1.4));text(c,q,W/2,H-150+(1-a)*24,'ital',zq,INK,a,.5,sh=12)
        credit(c,'Dream (u/dreamistaken), Reddit, October 10, 2026. Capture: scriptline',t)
# ── scoreboard
SC=[('His game was modified','Admitted',RED),('He knew at the time','Not proven',AMB),('The uncut videos are uncut','No, he says so himself',RED),('The cuts were hidden','“Disguise”',RED),('The boat clutch is one take','No, by the clock',RED),('Manhunt is scripted','Unknown',AMB)]
class SCORE(Shot):
    M={0:(0,None),1:(2,0),2:(2,0),3:(2,1),4:(2,1),5:(3,2),6:(4,3),7:(5,4),8:(6,5)}
    def __init__(s,n): s.k=n;s.n,s.h=s.M[n];s.sfx='stamp' if s.h is not None else 'thud'
    def draw(s,c,t,d):
        bg(c,'neutral',t);dust(c,t,a=.6);hx,hy=handheld(t,.5);p=t/max(d,.1);L=SC if s.k in(0,4,5,6,7,8) else SC[:2];h=118;y0=-len(L)*h/2-10
        with plane(c,Cam(hx,hy,-10+40*p),(0,48,0),(3,-5+3*p,0)):
            text(c,'What we know',-820,y0-46,'big',76,INK)
            for i,(a,b,col) in enumerate(L):
                e=out(seg(t,i*.06,.5+i*.06)) if s.k in(0,1) else 1;y=y0+i*h;on=i==s.h;known=i<s.n and not(s.k==1);R=skia.Rect.MakeXYWH(-820,y,1640,h-14);c.drawRoundRect(R,8,8,paint(0xFF1B1E24 if not on else 0xFF2A2F38,.95*e));text(c,a,-784,y+68,'sans',42,INK,e*(1 if on or known else .55))
                if known:
                    q=out(seg(t,.25,.5),3) if on and s.k not in(4,) else 1;z=lerp(1.9,1,q);c.save();c.translate(780,y+52);c.scale(z,z);text(c,b,0,18,'big',fit(b,'big',54,560),col,q,1);c.restore()
class TWO(Shot):
    def __init__(s,n): s.n=n;s.sfx='thud'
    A2=['1 in 7.5 trillion','“Clickbait”','A mod he didn’t know about'];B2=['Time missing from the videos','Some cuts were real']
    def draw(s,c,t,d):
        bg(c,'neutral',t);dust(c,t,a=.5);p=t/max(d,.1);hx,hy=handheld(t,.5);n=s.n
        for j,(yr,L,col,look) in enumerate((('2020',s.A2,RED,'case'),('2026',s.B2+['“A MOD.”'] if 0 else [s.B2[0],'A screenshot mod',s.B2[1]],GRN,'def'))):
            on=n+1 if j==0 else {3:2,4:3}.get(n,0)
            with plane(c,Cam(hx,hy,40*p),(-470 if j==0 else 470,0,0),(0,7 if j==0 else -7,0)):
                c.drawRoundRect(skia.Rect.MakeXYWH(-430,-400,860,800),16,16,paint(0xFF14171C,.94));text(c,yr,0,-250,'big',170,INK if on or j==0 else MUT,1 if on else .3,.5,sh=12)
                for i,x in enumerate(L):
                    if i<on: new=(i==on-1) or (n==3 and i>=0);q=out(seg(t,.05+(i*.35 if n==3 else 0),.55+(i*.35 if n==3 else 0))) if new else 1;y=-110+i*160;c.drawRoundRect(skia.Rect.MakeXYWH(-390,y-(1-q)*-30,780,128),8,8,paint(col,.20*q));text(c,x,0,y+82+(1-q)*30,'big',fit(x,'big',62,730),INK,q,.5)
class Credits(Shot):
    tr='fade'
    def __init__(s): s.dur=48;s.sfx=None
    L=[('h','THE 12 MISSING HOURS'),('',''),('h2','INVESTIGATIONS CREDITED'),('','Minecraft Speedrunning Team (Geosquare and others) · MinecrAvenger · danhem9'),('','Dart Spark, Fanda and team: “Dream’s ‘UNCUT’ Manhunts Are a Lie” · dartjs.com/joltcracker'),('','masterwyatt · scriptline · reefwon · Cheeseburger · Patches · Trash Bandit Files'),('','Stand-up Maths · Karl Jobst · Christopher Norton · repeater64'),('','Internet Anarchist: “The Never-Ending Downfall of Dream”'),('',''),('h2','DREAM’S SIDE, IN HIS OWN WORDS'),('','Statement of May 30, 2021, via PC Gamer and Happy Mag'),('','“The Truth” (2023), via Dexerto · “How Minecraft Manhunt is Made” (2026), via Dexerto'),('','Reddit reply of October 10, 2026 · WIRED interview (2023), via Patches'),('',''),('h2','DOCUMENTS'),('','Dream Investigation Results · Critique of Dream Investigation Results · Response to Critique'),('','Wikipedia · Guinness World Records · Know Your Meme'),('',''),('h2','OUR OWN WORK'),('','4,587 published readings recomputed · 4 billion runs simulated · 46 clock breaks found independently'),('','We checked the published data, not every frame of the original recordings.'),('',''),('h2','IMAGES'),('','Stills and thumbnails belong to their creators and are shown for commentary and criticism.'),('','Minecraft scenes: Minecraft Wiki, and {PICS} on Modrinth.'),('','Charts, game interfaces and the boat jump were rebuilt for this film.'),('','Minecraft textures © Mojang Studios. Not an official Minecraft product.'),('',''),('h2','MUSIC'),('','{MUSIC}, by Scott Buckley. Released under CC BY 4.0. www.scottbuckley.com.au'),('','“The Complex” by Kevin MacLeod, incompetech.com, CC BY 4.0'),('',''),('','Narrated with a synthetic voice.'),('','Dream has not been found by any court or by Mojang to have done anything unlawful.'),('','He was not contacted for this film. If something here is wrong, it will be corrected.')]
    def draw(s,c,t,d):
        c.clear(0xFF050506);bg(c,'neutral',t,.5);hh=sum({'h':130,'h2':74}.get(k,50) for k,_ in s.L);y=H*.62-(t/(d-3.5))*(hh+H*.10)*1.0
        for k,x in s.L:
            x=x.replace('{MUSIC}',getattr(s,'music',''))
            if -100<y<H+100: a=min(1,seg(y,40,190),1-seg(y,H-170,H-20));text(c,x,W/2,y,{'h':'big','h2':'heavy'}.get(k,'reg'),fit(x,{'h':'big','h2':'heavy'}.get(k,'reg'),{'h':92,'h2':28}.get(k,31),W*.86),GRN if k=='h2' else INK,a,.5,tr=0)
            y+={'h':130,'h2':74}.get(k,50)
        dust(c,t,a=.6);c.drawRect(skia.Rect.MakeWH(W,H),paint(0xFF000000,seg(t,d-2,d-.3)))
Wall=W_
