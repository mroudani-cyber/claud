"""ten seconds, two ways of getting from one thing to the next.   proto.py still OUT t…  |  proto.py work DIR first last
1  the picture comes apart: its figures become cut-outs and act out the sentence
2  a match: the last heart keeps its place while the world changes behind it, then its pixels become the word"""
import json,math,sys,time,cv2,numpy as np,os,subprocess
WEXP=dict(night=1.5)
from pathlib import Path
import r3d as R3,stage as ST,kit as K
from kit import clamp,lerp,out,ss
from actors import *                                                          # (textures)
E=lambda x:ss(clamp(x));A3=lambda *a:np.array(a,float);TAN=math.tan(R3.FOV/2);CUT=Path(__file__).parent/'assets/cut';FPS=24;T0=104.95;LEN=10.2
B=json.load(open(CUT/'box.json'));PX=1280
def smooth(x,p=3): x=clamp(x);return x**p/(x**p+(1-x)**p+1e-9)
class Proto:
    def __init__(s,h=1080,g=None):
        s.sub=9;s.g=g=g or R3.GL(h*16//9,h);s.day=g.room('day');s.night=g.room('night');s.t={}
        for n in(*[f'h{i}' for i in range(6)],'dream','title','plate'):
            a=cv2.imread(str(CUT/f'{n}.png'),-1);a=a if a.shape[2]==4 else np.dstack([a,np.full(a.shape[:2],255,np.uint8)]);s.t[n]=ST.Tex(g,a);s.t[n].ar=a.shape[0]/a.shape[1]
        I=cv2.imread(str(K.DREAM/'assets/mc/gui/icons.png'),-1);z=I.shape[1]//256
        f=I[0:9*z:z,52*z:61*z:z].copy();e=I[0:9*z:z,16*z:25*z:z].copy();m=f[...,3:]>0;h_=np.where(m,f,e);s.heart=h_;s.empty=e
        up=lambda a:np.ascontiguousarray(cv2.resize(a,(432,432),interpolation=cv2.INTER_NEAREST));s.t['heart']=ST.Tex(g,up(h_));s.t['empty']=ST.Tex(g,up(e));s.t['px']=ST.Tex(g,np.full((8,8,4),255,np.uint8))
        # the heart's squares, cut four ways each, and the squares of the word
        H=[(x+dx,y+dy,(h_[y,x,:3][::-1]/255.)**2.2) for y in range(9) for x in range(9) if h_[y,x,3]>0 for dx in(-.25,.25) for dy in(-.25,.25)]
        a,_,_,_=K.word('MANHUNT','mcb',80);b=(a>.5);ys=np.where(b.any(1))[0];xs=np.where(b.any(0))[0];b=b[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1];r=np.diff(np.where(np.diff(np.r_[0,b.any(0).astype(int),0]))[0]);px=max(1,int(round(b.shape[0]/7)));w=b[px//2::px,px//2::px]
        W=[(x,y) for y in range(w.shape[0]) for x in range(w.shape[1]) if w[y,x]];s.ww,s.wh=w.shape[1],w.shape[0];ik=(np.float32([.92,.88,.80])**(1/2.2)*255).astype(np.uint8)[::-1];q_=np.zeros((*w.shape,4),np.uint8);q_[...,:3]=ik;q_[...,3]=w*255;s.t['word']=ST.Tex(g,np.ascontiguousarray(cv2.resize(q_,None,fx=40,fy=40,interpolation=cv2.INTER_NEAREST)));s.t['word'].ar=w.shape[0]/w.shape[1];print('word',w.shape,len(W),'heart',len(H))
        H.sort(key=lambda p:(p[0]+.03*p[1]));W.sort();N=max(len(H),len(W));s.P=[(H[i*len(H)//N],W[i*len(W)//N],i/N) for i in range(N)]
        st=s.day.st[0];s.st=st
        for r_ in(s.day,s.night): q=r_.st[0];p=A3(*q['pos']);p[2]=max(r_.ground(p[0]+u,p[1]+v) for u in(-1.5,0,1.5) for v in(-1.5,0,1.5))+1.9;r_.o=(p,A3(*q['right']),A3(0,0,1),A3(*q['normal']))
    # ── the camera: one slow pull back that never stops, and never enters anything
    def cam(s,t,r):
        P,X,Y,N=r.o;z=lerp(5.0,6.6,smooth((t-.35)/2.6,2.2))+.045*t;x=.55*E((t-.4)/7)*1.;e=P+N*z+X*x+Y*(.10*E((t-.4)/3));return e,P+X*x*.35
    def q(s,n,x,y,w,z=0.,a=1.,roll=0.,g=.30,b=None,**k):
        P,X,Y,N=s.r.o;t=s.t[n];h=w*getattr(t,'ar',1.);c,q=math.cos(roll),math.sin(roll);u,v=X*c+Y*q,Y*c-X*q;return dict(tex=t.t,prem=False,o=P+X*x+Y*y+N*z,x=u*w/2,y=v*h/2,kind=0,a=a,gain=g,back=s.b if b is None else b,**k)
    def on(s,n,z):
        """where a figure is while it is still part of the picture: any depth, same place on the lens"""
        x0,y0,x1,y1=B[n];k=2*5.0*TAN/PX;f=(5.0-z)/5.0;return ((x0+x1)/2-640)*k*f,-((y0+y1)/2-360)*k*f,(x1-x0)*k*f
    def items(s,t):
        I=[];s.b=.62/WEXP['night'] if s.r is s.night else .62/.70
        if t<7.25:
            a=1-E((t-.45)/.75)
            if a>0: k=2*9.0*TAN;I.append(s.q('plate',0,0,k*1.002,-4.0,a,nz=1))
            # hunters:   in the picture → gone → up again behind him, on “his friends” → away on “if he dies”
            for i,(gx,gy,gw,gz) in enumerate(((-3.32,-.40,1.78,.75),(-1.98,.46,1.22,-.5),(-.98,.98,.98,-1.3),(1.02,.98,.98,-1.35),(2.02,.44,1.22,-.55),(3.36,-.40,1.78,.70))):
                n=f'h{i}';z0=(.5,-.6,-1.2,-1.2,-.6,.5)[i];x,y,w=s.on(n,z0);d=E((t-.42-.05*abs(i-2.5))/.75)
                if d<1: I.append(s.q(n,x,y-d*4.9,w,z0,nz=1))
                o=(2,1,0,0,1,2)[i]*.11+(.05 if i>2 else 0);u=out((t-2.02-o)/.62,3);v=E((t-4.18-o*.45)/.50);c=smooth((t-2.9)/1.5,2)
                if 0<u and v<1: I.append(s.q(n,gx*(1-(.035 if i in(0,5) else .10)*c),gy-(1-u)*4.2-v*4.6,gw*(1+.05*c),gz+.25*c,roll=(-1 if i<3 else 1)*.03*c))
            sh=E((t-1.3)/.8)*(1-E((t-4.2)/.4));P,X,Y,N=s.r.o;gz=s.r.ground(P[0],P[1])
            if sh>0: I.append(dict(tex=ST.shade(s.g).t,o=A3(P[0],P[1],gz+.03),x=X*1.05,y=N*-.55,kind=3,a=.55*sh,dw=0,pr=.02))
            x,y,w=s.on('dream',0.);e=smooth((t-.4)/1.8,2.);v=E((t-4.26)/.55)
            if v<1: I.append(s.q('dream',lerp(x,0,e),lerp(y,y-.10,e)-v*5.2,w,.02))
            x,y,w=s.on('title',.9);d=E((t-.38)/.6)
            if d<1: I.append(s.q('title',x,y-d*3.,w,.9,nz=1))
            # one life, no second chances: ten hearts, then one
            for i in range(10):
                u=out((t-4.32-.025*i)/.45,3)
                if u<=0: continue
                x=(i-4.5)*.50;y=.10-(1-u)*3.0;w=.46;lose=5.06+(9-i)*.105;k=smooth((t-6.15)/.80,2.2)
                if i==0: x=lerp(x,0,k);y=lerp(y,.12,k);w=lerp(w,s.hw,k);I.append(s.q('heart',x,y,w,.30+.001*i))
                else:
                    f=clamp(t-lose);y-=4.9*f*f;gone=y<-3.4
                    if not gone: I.append(s.q('heart',x,y,w,.30+.001*i,roll=(1 if i%2 else -1)*.55*f))
        else:
            c=s.hw/9;W=5.3;cw=W/s.ww
            if t<7.44: return [s.q('heart',0,.12,s.hw,.30)]
            if t>8.47: return [s.q('word',0,.12,W,.30,b=.86/WEXP['night'])]
            for (hx,hy,col),(wx,wy),f in s.P:
                u=smooth((t-7.44-.30*f)/.72,2.4);x0,y0=(hx-4)*c,.12-(hy-4)*c;x1,y1=(wx-(s.ww-1)/2)*cw,.12-(wy-(s.wh-1)/2)*cw;m=math.sin(math.pi*u);x=lerp(x0,x1,u);y=lerp(y0,y1,u)+m*.16*(1 if wy<3 else -1);sz=lerp(c*.55,cw*1.07,u);ink=np.float32([.92,.88,.80]);C=np.float32(col)*(1-u)+ink*u
                I.append(s.q('px',x,y,sz,.30+m*.35,mul=tuple(float(v) for v in C),b=lerp(.62,.86,u)/WEXP['night']))
        return I
    hw=1.42
    def one(s,t,dt):
        s.r=s.day if t<7.25 else s.night;e,p=s.cam(t,s.r);V=R3.look(e,p);e1,p1=s.cam(t+dt,s.r);m=s.r.meta;sk=m['sky'];fg=m.get('fog',(38,.85))
        sc=R3.Scene(s.r,(V,e),s.items(t),[1.,1.,1.],[1.,1.,1.],(tuple(sk[1]),75.*fg[0]/38,.62*fg[1]/.85),.70 if s.r is s.day else WEXP['night'],float(np.linalg.norm(e-s.r.o[0]))-.1,120.,0.,None);return R3.render(s.g,sc,R3.look(e1,p1))
    BUSY=((.36,1.35),(1.98,3.0),(4.15,6.95),(7.40,8.55))
    def lin(s,t):
        n=s.sub if any(a<=t<=b for a,b in s.BUSY) else 1;L=[s.one(min(t+.5*i/n/FPS,7.249) if t<7.25 else t+.5*i/n/FPS,1/FPS/n) for i in range(n)];return sum(L)/n
    def frame(s,t):
        from film import caption
        b=R3.finish(s.lin(t),int((t+T0)*FPS))
        if s.g.h==1080 and t<4.3: b=np.ascontiguousarray(b);caption(b,'Picture: DreamXD, YouTube',t+.3)
        return b
class ManhuntScene:
    """the same ten seconds inside the film: its clock is bent so that every move stays on its word"""
    name='proto';th=()
    KEY=(('one player',.28),('his friends',2.10),('if he dies',4.32),('even once',5.42),('the series',7.28),('manhunt',8.0))
    def __init__(s,g,q,VC,DF):
        if not hasattr(g,'proto'): g.proto=Proto(g=g)
        s.P=g.proto;s.q=q;s.a,s.e=q['a'],q['e'];s.seed=1;W_=[]
        for t,k,a,e in VC:
            if t<s.a-.3 or t>s.e: continue
            js=json.load(open(DF.VO/f'{k}.json'));W_+=[(t+w['start']-a,w['word'].lower().strip('.,')) for w in js['words'] if a-.35<=w['start']<e-.1]
        W_.sort();X=[s.a];Y=[0.]
        for ph,y in s.KEY:
            p=ph.split();h=[W_[i][0] for i in range(len(W_)) if [w for _,w in W_[i:i+len(p)]]==p and W_[i][0]>X[-1]-.2];assert h,(ph,W_);X.append(max(h[0],X[-1]+.05));Y.append(y)
        s.X,s.Y=X+[X[-1]+2.2],Y+[10.2]
    def loc(s,t): return float(np.interp(t,s.X,s.Y))+max(0,t-s.X[-1])
    def frame(s,t,**k): return s.P.lin(s.loc(t))
    def src(s,t): return ('Picture: DreamXD, YouTube',s.loc(t)+.3) if s.loc(t)<4.3 else ('',0)
    def free(s): pass
if __name__=='__main__':
    m=sys.argv[1]
    if m=='still':
        F=Proto(540)
        for t in map(float,sys.argv[3:]): cv2.imwrite(f'{sys.argv[2]}_{t:06.2f}.jpg',F.frame(t),[1,92])
    else:
        F=Proto();D=Path(sys.argv[2]);D.mkdir(parents=True,exist_ok=True)
        for f in range(int(sys.argv[3]),int(sys.argv[4])):
            p=D/f'{f:04d}.jpg';lk=D/f'{f:04d}.lock'
            if p.exists(): continue
            try: os.close(os.open(lk,os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
            cv2.imwrite(str(p),F.frame(f/FPS),[1,97]);lk.unlink()
