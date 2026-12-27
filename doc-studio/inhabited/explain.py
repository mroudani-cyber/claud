"""words that stand in the room, moves of the camera, and the explanation after the title"""
import numpy as np,math,random,json,gl,world as W,cast3d as C,pics;from pathlib import Path
A=np.array;F=None                                                             # F: film.py
SHEET=('40,000 BLOCKS','11 YEARS','9 YEARS OLD','INHABITED TIME','1 HOUR','50 HOURS','16','11','YEARS','ELI','NOAH')
[W.lay(n) for v in W.B.values() for n in v[:3]]                                 # every block picture before the sheet of blocks is made
TICK=(3.4,.42,.22);WARM=(1.45,1.36,1.2)
def t_(i,w,n=0,end=False):
    """when a word of a line is said"""
    w={'sixteen':'16','thousand':'000'}.get(w,w);q=[x for x in F.Wd[i] if ''.join(c for c in x[0].lower() if c.isalnum())==w or (w=='000' and '000' in x[0])]
    if not q: print('word?',i,w,[x[0] for x in F.Wd[i]]);q=[F.Wd[i][-1]]
    return q[min(n,len(q)-1)][2 if end else 1]
def text(txt,t,c,h,t0,right,up=(0,0,1),out=None,col=WARM,fly=3.,st=.035):
    """every letter comes from its own depth and lands; what stands before it hides it"""
    g,row,tot=F.S_.G[txt];r,u=A(right,float),A(up,float);n=np.cross(r,u);R=random.Random(len(txt)*7);x=[]
    for j,(a,b,cc,d,m,w) in enumerate(g):
        q,z=R.random(),R.random()-.5;v=(t-t0-j*st)/.45
        if v<=0: continue
        e=1-(1-min(1,v))**4;al=min(1,v*2.);p=A(c,float)+r*h*m*(1+.35*(1-e))+n*fly*(1-e)*(.6+q)+u*h*z*(1-e)*.9
        if out is not None and t>out+j*.015: k=(t-out-j*.015)/.32;al*=max(0,1-k);p=p+n*fly*k*k*(1+q)
        if al>0: x+=gl.quad(p,r*h*w/2,u*h*row/2,(a,b,cc,d),(*[k*(1+.9*math.exp(-max(0,v-.8)*5)*(v>.8)) for k in col],al),4)
    return x
def on(sc,txt,t,t0,D,x,y,h,wide=.90,**k):
    """a word placed by the frame: x,y from -1 to 1, h part of the height, never wider than the frame allows; D metres away, so nearer things cover it"""
    s=F.S_;e=A(sc['eye'],float);_,r,u,f=gl.look(e,sc['at']);T=math.tan(math.radians(sc['fov'])/2)*D*F.WK[0];asp=s.w/s.h;tot=s.G[txt][2];H=min(h*2*T,wide*2*T*asp/tot);x=min(max(x,-(1-.05)+H*tot/2/(T*asp)),(1-.05)-H*tot/2/(T*asp));return text(txt,t,e+f*D+r*x*T*asp+u*y*T,H,t0,r,u,**k)
def onsign(sc,n,D,y,h,col):
    s=F.S_;e=A(sc['eye'],float);_,r,u,f=gl.look(e,sc['at']);T=math.tan(math.radians(sc['fov'])/2)*D*F.WK[0];return F.sign(e+f*D+u*y*T,h*2*T,n,tuple(r),col)
def title(t,c,h,hit,away,I):
    """the letters arrive one after another on the music, wait, and make room for the camera"""
    T='INHABITED TIME';a=F.S_.sg(0,T);w=[pics.sign(k,1).shape[1] for k in T];W_=sum(w);x=[];o=0;R=random.Random(9)
    for j,(k,l) in enumerate(zip(T,w)):
        m=(o+l/2)/W_-.5;u0,u1=o/W_,(o+l)/W_;o+=l;q,z,y=R.random(),R.random()-.5,R.random()-.5
        if k==' ': continue
        e=min(1,max(0,(t-(hit-.50+.012*j))/(.34+.004*j)));f=1-(1-e)**2.2
        if e<=0: continue
        p=A(c,float)+A([h*a*m*(1+1.2*(1-f)),-13.*(1-f)*(.6+q),h*1.3*z*(1-f)]);g=max(0,t-away)
        p=p+A([np.sign(m)*(1.0+4*abs(m)),-2.*q,2.4*y])*3.4*g**2.2;s=1.;al=min(1,e*2.5)
        x+=gl.quad(p,(h*a*l/W_/2*s,0,0),(0,0,h/2*s),(u0,0,u1,1),(3.1*I,2.75*I,2.3*I,al),1)
    return x
def whip(t,sc,L):
    """fast turns between two pictures: the end of one and the beginning of the next move the same way"""
    for c,d in L:
        if c-.14<t<c: k=((t-c+.14)/.14)**2*d
        elif c<=t<c+.20: k=-(1-(t-c)/.20)**3*d
        else: continue
        _,r,u,f=gl.look(sc['eye'],sc['at']);l=np.linalg.norm(A(sc['at'],float)-A(sc['eye'],float));sc['at']=tuple(A(sc['at'],float)+r*k*l*.75)
    return sc
def build(s):
    s.ax[2].release();a,s.G=pics.words(SHEET);s.ax[2]=s.pic(a);[s.stat.__setitem__(f'ck{i}',s.stat['chunk']) for i in range(8)]
    r=random.Random(2);v=np.zeros((9,8,9),'u1')
    for z in range(0,4):
        for a in range(1,8):
            for b in range(1,7):
                if a in(1,7) or b in(1,6): v[a,b,z]=4 if a in(1,7) and b in(1,6) else 15 if z==0 else 14
    v[4,1,0:2]=0
    for a in(2,6): v[a,1,1:3]=0;v[a,1,1]=20
    for k in range(4): v[k:9-k,:,4+k]=16 if k<4 else 0
    s.static('hut',W.mesh(v,(20.4,53,2)));s.chart2=pics.chart(trail=False,lum=.95);[s.actor(C.Actor(k)) for k in('za','zb','zi','ze','zd')]
DARK=dict(amb=(.030,.036,.050),ambg=(.020,.018,.018),fogc=(0,0,0),fog=(0.,1.,0.,1.),sky=dict(top=(0,0,0),hor=(0,0,0)),dens=0.,rim=(.9,1.1,1.5),far=60.,expo=1.3)
def ex1(t,a,b):
    """one chunk on black: what it is, how big, how it counts"""
    s=F.S_;K=F.K;sm=F.sg;cx,cy=F.CX,F.CY;z=s.zt;name=t_('pd','inhabited');ev=t_('pd','every');six=t_('pd','sixteen');stay=t_('pd','stay');hour=t_('pd','hour');n72=t_('pd','thousand',0,True)
    q=t-a;rise=-26*(1-F.sm(q/1.0))**2;th=float(K(t,[(a,-1.9),(name+.4,-1.62),(ev,-1.40),(ev+1.3,-.98),(six+.8,-.80),(stay+.5,-.95),(b,-1.55)]));R=float(K(t,[(a,80),(a+1.2,56),(name+1.2,50),(ev+.2,50),(ev+1.4,84),(six,46),(six+1.5,35),(stay+.7,19),(b,14.5)]));H=float(K(t,[(a,4),(name+1,6),(ev+.4,8),(ev+1.4,34),(six,40),(six+1.5,27),(stay+.7,s.zc-z+9),(b,s.zc-z+6)]));ty=float(K(t,[(a,-6),(name+1,-1.),(ev+1.3,-9),(six,-2),(six+1.5,-1),(stay+.7,s.zc-z+3.7),(b,s.zc-z+3.0)]))
    e=A([cx+R*math.cos(th),cy+R*math.sin(th),z+H]);at=A([cx,cy,z+ty]);_,r,u,f=gl.look(e,at);fl=A([f[0],f[1],0]);fl/=np.linalg.norm(fl);rr=np.cross(fl,(0,0,1.));x=[];st=['chunk','chg'];off=dict(chunk=(0,0,rise),chg=(0,0,rise))
    sc=dict(DARK,eye=tuple(e+F.hand(t,3,.05)),at=tuple(at),fov=31)
    if name-.1<t<ev+1: x+=on(sc,'INHABITED TIME',t,name-.05,R+13,0,.50,.27,out=ev-.05,fly=26.)
    g=sm(t,ev-.1,ev+.5)*(1-sm(t,six-.45,six+.1))
    if g>0:
        for i,(p,q_) in enumerate(((-1,0),(1,0),(0,1),(0,-1),(-1,1),(1,1),(-1,-1),(1,-1))): st.append(f'ck{i}');off[f'ck{i}']=(p*23*(1+.6*(1-g)),q_*23*(1+.6*(1-g)),-70*(1-g)**1.5-1.5)
    if t>six-.1:
        l=[sm(t,six-.08,six+.45),sm(t,t_('pd','sixteen',1)-.08,t_('pd','sixteen',1)+.45)];k=1-sm(t,stay-.1,stay+.4);y0=z+.35
        x+=gl.quad((cx-8+8*l[0],cy-8.05,y0),(8*l[0],0,0),(0,0,.16),col=(*[v*k for v in TICK],1),l=0);x+=gl.quad((cx+8.05,cy-8+8*l[1],y0),(0,8*l[1],0),(0,0,.16),col=(*[v*k for v in TICK],1),l=0)
        x+=text('16',t,(cx,cy-8.4,z+5.0),7.,six,(1,0,0),out=stay-.15,fly=9.,col=(1.9,.34,.20));x+=text('16',t,(cx+8.4,cy,z+5.0),7.,t_('pd','sixteen',1),(0,1,0),out=stay-.15,fly=9.,col=(1.9,.34,.20))
    act={}
    if t>stay-.3:
        q=t-stay;act['eli']=dict(pos=(cx,cy,s.zc),yaw=th+math.pi/2-.35+.05*q,head=(.02+.05*math.sin(q*1.3),.22*math.sin(q*1.1),.02*math.sin(q*.9)),look=(.25*math.sin(q*1.1+.4),0),brow=.1,lid=1. if (q%2.1)<.10 else 0.,ra=(.05,.05,0,.18+.03*math.sin(q*1.7)),la=(-.03,.05,0,.18+.03*math.sin(q*1.5)),lean=.01*math.sin(q*1.7))
        n=int(72000*F.sg(round(t*24)/24,hour-.35,n72)**1.);al=sm(t,stay,stay+.4);x+=onsign(sc,f'{n:,}',R-2,.02,.10,tuple(A(TICK)*.62*al));x+=on(sc,'1 HOUR',t,hour-.05,R+13,0,.58,.27,fly=16.)
    L=[dict(p=(cx-26,cy-46,z+40),at=(cx,cy,z-8),c=(3.9,3.4,2.8),cone=(38,24),near=12,far=140),dict(p=(cx+40,cy+30,z+22),at=(cx,cy,z-6),c=(1.1,1.7,2.9),cone=(38,28),near=10,far=140)]
    return dict(sc,static=st,off=off,actors=act,lights=L,extra=A(x,'f4').reshape(-1,10),focus=float(np.linalg.norm(e-A([cx,cy,z]))),ap=.10,amb=(.10,.115,.15),ambg=(.05,.045,.05))
def zombie(t,x,y,i,v=.62,stop=None):
    if stop is not None: t=min(t,stop)
    ph=t*3.3+i*1.7;w=C.walk(ph,.34,.0);w.update(ra=(1.48+.05*math.sin(t*2+i),.02,0,.02),la=(1.42+.05*math.sin(t*2.3+i*2),.02,0,.02));return dict(pos=(x,y-v*t,2),yaw=.04*math.sin(i*3),head=(.06+.03*math.sin(t*1.7+i),.10*math.sin(t*.6+i*2),.05*math.sin(t+i)),**w)
def ex2(t,a,b):
    """one place, night after night; then what comes out of the trees"""
    K=F.K;sg=F.sg;hard=t_('pe','harder');more=t_('pe','more');arm=t_('pe','armor') if any(w[0].lower().startswith('armor') for w in F.Wd['pe']) else t_('pe','armour');en=t_('pe','enchanted');that=t_('pe','that',1) if False else next(w[1] for w in F.Wd['pe'] if w[1]>en and w[0].lower().startswith('that'));fifty=next(w[1] for w in F.Wd['pe'] if w[1]>that+.4 and any(c in w[0].lower() for c in('fifty','50')));but=next(w[1] for w in F.Wd['pe'] if w[1]>fifty and w[0].lower().startswith('but'))
    N=F.NIGHT
    if t<more-.12:
        k=(t-a)/(hard-a);ph=.25+min(1.,max(0,k))**1.0*2.25;s_=math.sin(ph*2*math.pi);c_=math.cos(ph*2*math.pi)                # two days go by, then it stays dark
        if t>hard: s_=-1.;c_=0.
        d=max(0,s_)**.6 if s_>0 else 0.;w=math.exp(-(s_/.28)**2)*(t<hard);e=A([24.9+.35*(t-a)*.3,40.2+.78*(t-a),3.3]);sun=dict(p=(24.9+46*c_,34-10,2+46*max(.12,abs(s_))),at=(24.9,50,2),c=tuple(A((5.2,4.4,3.3))*d+A((4.,1.7,.6))*w*.6 if s_>0 else A((3.1,4.2,6.2))*min(1,-s_*1.6)),cone=(36,30),near=8,far=110,shaft=.25)
        sk=dict(top=tuple(A((.10,.24,.60))*d+A(N['sky']['top'])),hor=tuple(A((.42,.52,.62))*d+A((.55,.24,.10))*w+A(N['sky']['hor'])*(1-d)),moon=(.3,.93,.42),moonc=tuple(A((.7,.9,1.25))*(1-d)),stars=.3*(1-d));act={}
        if t>hard-.1:
            q=t-hard
            for i,(n,x,y) in enumerate((('za',21.2,51.5),('zb',28.9,50.8),('zd',22.8,47.9))): act[n]=zombie(q+.8,x+(.45*(q) if x<24 else -.45*q),y,i)
        return dict(N,eye=tuple(e+F.hand(t,4,.02)),at=(24.9,54,4.6),fov=38,static=['wood','fern','hut'],actors=act,lights=[sun,dict(p=(24.9,51.6,4.6),at=(24.9,44,2),c=(3.6,1.9,.8),cone=(180,179),fall=.16)],extra=None,focus=11.,ap=.03,amb=tuple(A(N['amb'])+A((1.0,1.15,1.35))*d+A((.30,.16,.08))*w),fogc=tuple(A(N['fogc'])+A((.34,.44,.54))*d+A((.16,.07,.03))*w),sky=sk,rim=(.3,.4,.6))
    st=that+(fifty-that)*.45;T=lambda i:min(t,st)-more;Y=46.4;act=dict(za=zombie(T(0),22.7,Y+1.2,0),zi=zombie(T(1),24.35,Y-.2,1),ze=zombie(T(2),26.05,Y+.35,2),zb=zombie(T(3),27.5,Y+2.0,3),zd=zombie(T(4),21.3,Y+3.,4))
    if t<but-.08:
        yi=act['zi']['pos'][1];ye=act['ze']['pos'][1];ar=next(w[1] for w in F.Wd['pe'] if w[1]>more and w[0].lower().startswith('armo'));wh=en-.42
        e0,a0=A([24.6,yi-6.2,2.8]),A([24.6,yi,3.2]);e1,a1=A([23.5,yi-3.0,3.0]),A([24.35,yi,3.35]);e2,a2=A([26.6,ye-2.7,3.05]),A([26.05,ye,3.35]);e3,a3=A([24.6,Y-10.8,2.7]),A([24.7,Y,4.0])
        if t<wh: k=1-(1-min(1,max(0,(t-ar+.10)/.5)))**4;e,at=e0*(1-k)+e1*k,a0*(1-k)+a1*k;fv=34-2.*k
        elif t<that-.10: e,at,fv=e2+A([-.10,.10,0])*(t-wh),a2,33.
        else: e,at,fv=e3+A([0,.28,0])*(t-that),a3,36.
        x=on(dict(eye=e,at=at,fov=fv),'50 HOURS',t,fifty-.05,10.4,0,.58,.27,fly=6.) if t>that else [];pu=1.;L=[dict(F.MOON,p=(30,74,28),at=(24.5,42,2),c=(4.8,6.6,9.6)),dict(p=(23.0,Y-8,6.),at=(24.6,Y-2,3.),c=(1.9,2.1,2.5),cone=(40,25),near=.5,far=30),dict(p=(26.05,ye-1.1,3.6),at=(26.05,ye,3.3),c=tuple(A((1.0,.5,2.0))*(1.1+.5*math.sin(t*5))),cone=(180,179),fall=1.3)]
        return dict(N,eye=tuple(e+F.hand(t,5,.02)),at=tuple(at),fov=fv,static=['wood','fern'],actors=act,lights=L,extra=A(x,'f4').reshape(-1,10) if x else None,focus=float(np.linalg.norm(e-A(at))),ap=.03,rim=(.8,1.1,1.7),expo=1.5)
    n=3600000+int(max(0,round(t*24)/24-but)**1.6*9000);u=t-but;c=A([24.9,40,6.]);e=c+A([-.5+.2*u,-5.2+.55*u,0]);x=F.sign(c,.72 if F.S_.w>F.S_.h else .49,f'{n:,}',(1,0,0),TICK)
    return dict(DARK,eye=tuple(e+F.hand(t,6,.01)),at=tuple(c+A([0,0,.10])),fov=34,static=[],actors={},lights=[],extra=A(list(x)+list(F.halo(c,e,3.,A(TICK)*.05)),'f4'),focus=5.,ap=.02)
T1=[(1,5),(2,5),(3,5),(3,6),(4,6),(5,6),(6,6)];T2=[(1,8),(2,8),(3,8),(4,8),(5,8),(6,8)];T3=[(11,5),(10,5),(10,6),(9,6),(8,6),(8,7),(7,7)]
def ex3(t,a,b):
    """the wall again: two ways through the world, and one that should not be there"""
    s=F.S_;K=F.K;sm=F.sm;P=lambda i,j:A([-2.5+5*(i+.5)/12,3.10,3.36-((j+.5)/12-.38)*5]);o,x,L,z=s.room;x=list(x);two=t_('pf','two');third=t_('pf','third');h=5/24;hl=t_('pf','long')
    def lit(p,u,c,w=1.):
        x_=[]
        if u<=0: return x_
        g=sm(u/.12)*(.55+1.4*math.exp(-u*4))*w
        for w_ in((-1,0),(1,0),(0,-1),(0,1)): x_+=gl.quad(p+A([w_[0]*h,0,w_[1]*h]),A([w_[1],0,w_[0]])*(h+.008),A([w_[0],0,w_[1]])*.009,col=(*[v*g for v in c],1),l=0)
        x_+=gl.quad(p,(h,0,0),(0,0,h),col=(*[v*g*.10 for v in c],1),l=0);return x_+gl.quad(p,(.6,0,0),(0,0,.6),col=(*[v*g*.16 for v in c],1),l=3)
    d1=(hl+.4-a)/len(T1);dim=1-.45*sm((t-third+.1)/.4)
    for i,q in enumerate(T1): x+=lit(P(*q),t-a-.25-i*d1,(1.5,1.9,2.6),dim)
    for i,q in enumerate(T2): x+=lit(P(*q),t-a-.55-i*d1,(1.5,1.9,2.6),dim)
    for i,q in enumerate(T3): x+=lit(P(*q),t-third+.05-i*.13,(3.4,.45,.22),1.25)
    if not F.WIDE: x+=text('ELI',t,P(5,5.22)+A([0,-.01,0]),.15,a+.35+4*d1,(1,0,0),out=third-.1,fly=.5,col=(1.3,1.5,1.9));x+=text('NOAH',t,P(5,8.80)+A([0,-.01,0]),.15,a+.65+4*d1,(1,0,0),out=third-.1,fly=.5,col=(1.3,1.5,1.9))
    A1,B1=P(4,7),P(8,6);C1=P(7,7);e=K(t,[(a,(A1[0]-1.0,.45,A1[2]+.05)),(hl,(A1[0]+.2,.05,A1[2]+.02)),(two+.3,(A1[0]+.45,-.15,A1[2])),(third-.05,(A1[0]+.5,-.05,A1[2])),(third+.55,(B1[0]+.05,.35,B1[2]+.02)),(b,(C1[0]+.05,1.55,C1[2]+.02))]);at=K(t,[(a,(A1[0]-.4,3.1,A1[2]+.05)),(hl,(A1[0]+.1,3.1,A1[2])),(two+.3,(A1[0]+.3,3.1,A1[2])),(third-.05,(A1[0]+.35,3.1,A1[2])),(third+.55,(B1[0],3.1,B1[2])),(b,(C1[0],3.1,C1[2]))])
    L=[dict(p=(-.6,.6,3.1),at=(-.2,3.1,1.9),c=(1.5,1.35,1.2),cone=(62,30),fall=.12,near=.2,far=20)]+L[1:]
    return dict(z,eye=tuple(e+F.hand(t,1,.008)),at=tuple(at),fov=33,static=['room_map'],actors={},lights=L,extra=A(x,'f4'),focus=float(np.linalg.norm(e-at)),ap=.028,expo=1.3,chart='##')
