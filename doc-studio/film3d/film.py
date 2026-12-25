"""python film.py plan | still OUT T.. | sheet A B STEP OUT | clip A B OUT | part A B DIR       one 3-D film from script + voice timings"""
import os;os.environ.setdefault("LP_NUM_THREADS","1");os.environ.setdefault("OPENCV_IO_ENABLE_OPENEXR","1")
import sys,math,time,json,subprocess,os,numpy as np,cv2
from pathlib import Path
from stage import *
import actors as AC
sys.path.insert(0,str(HERE.parent/'dream'));import importlib.util as iu
_s=iu.spec_from_file_location('dfilm',HERE.parent/'dream/film.py');DF=iu.module_from_spec(_s);_s.loader.exec_module(DF)
FPS=24;INTRO=15.4;_n=DF.split;DF.split=lambda SH:SH
VO=None
def plan():
    """shots with their word times.  the first three sentences are told by the intro; the film picks up at 'Down here'"""
    F,VC,MU,T=DF.plan();S=[dict(a=q['a']/30.,e=q['e']/30.,o=q['s'],beat=q['beat']) for q in F];i=next(k for k,q in enumerate(S) if type(q['o']).__name__=='HUD');t0=S[i]['a'];off=INTRO-t0
    S=S[i:]
    for q in S: q['a']+=off;q['e']+=off
    VC=[(t+off,k,a,e) for t,k,a,e in VC if t>=t0-.02];MU=[(t+off,n) for t,n in MU if t+off>INTRO];return S,VC,MU,T+off
# room → what it is good at, and its places in walking order
KIND={'S':'pic','W':'cloud','P':'doc','D':'doc','R':'doc','Q':'doc','T':'word','N':'word','Y':'word','X':'chap','Title':'chap','Credits':'roll','V':'vs','CLOCK':'chart','HIST':'chart','GROW':'chart','BARS':'chart','ODDS':'chart','MATCH':'chart','CODE':'chart','MENU':'pic','LAG':'pic','FRAMES':'chart','STREAMS':'doc','SCORE':'doc','TWO':'doc','LINE':'doc','FOLDER':'doc','SEED':'doc','TW':'pic','BARTER':'fall','ITEMS':'fall','Black':'word','HUD':'food','FALL':'sea'}
def kind(o): return 'food' if type(o).__name__=='HUD' and o.m!='wide' else 'pic' if type(o).__name__=='HUD' else 'pic' if type(o).__name__=='FALL' and o.m=='hotbar' else KIND.get(type(o).__name__,'pic')
FIT=dict(hall=dict(pic=3,word=2.6,doc=2.4,cloud=3,food=1.6,fall=1.5,chart=1.),cinema=dict(pic=3,chart=3,word=1.8,cloud=1.),stage=dict(word=3,chap=9,food=3,fall=3,cloud=2.4,pic=1.2),split=dict(vs=9,word=1.8,doc=1.4),klass=dict(chart=2.,word=2.6,fall=1.4,doc=1.),server=dict(chart=3.4,food=3.2,pic=1.8,word=1.4),archive=dict(doc=3.,word=2.,pic=2.2),study=dict(doc=3.4,word=.8),evidence=dict(pic=2.6,doc=2.4,word=.5),desk=dict(pic=2.4,chart=1.4,word=.8))
CAP=dict(hall=5,cinema=3,stage=5,split=3,klass=3,server=4,archive=4,study=3,evidence=4,desk=2,sea=9)
AV=[r for r in FIT if (HERE/f'assets/rooms/{r}/room.json').exists()]
def scenes():
    """split every beat into runs of shots that share a room"""
    S,VC,MU,T=plan();o=[];used=[];i=0;r=np.random.default_rng(3)
    while i<len(S):
        b=S[i]['beat'];n=1
        ks=[kind(S[i]['o'])];full='sea' if ks[0]=='sea' else None
        while i+n<len(S) and S[i+n]['beat']==b and n<4 and not full: ks.append(kind(S[i+n]['o']));n+=1
        if full:
            while i+n<len(S) and kind(S[i+n]['o'])=='sea' and S[i+n]['beat']==b: n+=1
            o.append(dict(room='sea' if (HERE/'assets/rooms/sea/room.json').exists() else AV[0],S=S[i:i+n]));i+=n;used.append('sea');continue
        best=None
        for m in range(1,len(ks)+1):
            for R in AV:
                f=FIT[R]
                if m>CAP[R] or any(k not in f and k!='roll' for k in ks[:m]) or ('roll' in ks[:m] and R!='cinema'): continue
                if ('chap' in ks[:m] or 'roll' in ks[:m]) and m>1: continue
                tm=S[i+m-1]['e']-S[i]['a'];v=np.mean([f.get(k,3) for k in ks[:m]])+(-1.6 if used and used[-1]==R else 0)-.9*(R in used[-3:-1])-.35*used[-9:].count(R)+(.9 if 6<tm<15 else -.6 if tm<3.4 else -.3 if tm>17 else .3)+r.uniform(0,.5)
                if m<len(ks) and len(ks)-m==1 and S[i+m]['e']-S[i+m]['a']<2.4: v-=1.
                if best is None or v>best[0]: best=(v,m,R)
        if best is None: best=(0,1,'hall' if 'hall' in AV else AV[0])
        _,m,R=best;o.append(dict(room=R,S=S[i:i+m]));used.append(R);i+=m
    seen={}
    for k,q in enumerate(o): q['a']=q['S'][0]['a'];q['e']=q['S'][-1]['e'];q['seed']=k+1;q['n']=seen.get(q['room'],0);seen[q['room']]=q['n']+1
    # how one room becomes the next
    for k,q in enumerate(o):
        if not k: q['tr']='out';continue
        p=o[k-1];big=any(kind(x)=='chap' for x in(p['S'][-1]['o'],q['S'][0]['o']));lo=p['e']-p['a'];ln=q['e']-q['a']
        tr='into' if big or 'sea' in(p['room'],) and 0 else ['into','out','into','pass','into','out','into','whip'][k%8]
        if q['room']=='sea' and tr in('out','whip'): tr='into'
        if p['room']=='sea' and tr!='pass': tr='out'
        q['tr']=tr
    return o,VC,MU,T
DUR=dict(into=1.30,out=1.30,whip=.62,**{'pass':.85})
# light moods: key colour/level, second light, haze
MOOD=[((1.,1.,1.),(1.,1.,1.)),((1.1,.92,.72),(.55,.72,1.1)),((.55,.72,1.05),(1.1,1.1,1.25)),((1.15,.86,.66),(.35,.5,.8)),((.8,.95,.9),(.9,1.15,1.))]
BASE=dict(hall=(1.6,1.25,.0),cinema=(.9,1.0,.05),stage=(1.25,1.05,.42),split=(1.0,1.0,.16),klass=(1.25,1.3,.06),server=(1.6,1.2,.10),archive=(1.35,1.1,.22),study=(1.35,1.25,.0),evidence=(1.35,1.2,.0),desk=(1.2,1.3,.0),day=(1.,1.,.8),sea=(1.,1.,.75))
EXPO=dict(hall=2.1,cinema=1.7,stage=1.6,split=1.6,klass=1.6,server=1.8,archive=1.9,study=1.6,evidence=1.6,desk=1.6)
def _tone(g,c):
    k=('tone',c)
    if not hasattr(g,'tones'): g.tones={}
    if c not in g.tones: g.tones[c]=Tex(g,np.full((8,8,4),(*c,255),np.uint8)).t
    return g.tones[c]
LIM=dict(hall=((-2.45,-1.8,.35),(2.45,46,3.6)),archive=((-1.75,-4.5,.4),(1.75,19.4,3.4)),server=((-2.1,-5.5,.4),(2.1,11.2,3.3)),klass=((-4.6,-4.6,.5),(4.6,4.8,3.3)),cinema=((-6.9,-7.5,1.05),(6.9,12.4,6.)),split=((-11,-8,.4),(11,14.5,8.4)),stage=((-20,-9,.35),(20,50,12)),study=((-3,-2.8,.80),(3,1.55,3.1)),evidence=((-3.6,-4,.5),(2.4,.0,3.)),desk=((-2,-3,.80),(2,.55,2.6)))
class Scene3:
    def __init__(s,g,q,trn=None):
        s.g=g;s.q=q;s.doors={};s.white=_tone(g,(236,240,242));s.black=_tone(g,(20,18,17));s.room=R=g.room(q['room']);s.name=q['room'];s.seed=q['seed'];s.cnt={};s.a,s.e=q['a'],q['e'];s.zf=R.zf if s.name in('hall','stage','split','server','cinema') else 0.;s.floor=s.name in('hall','stage','split','cinema','server','archive','klass');s.ceil=dict(hall=3.8,stage=9.,split=8.8,klass=3.6,server=3.65,archive=3.7,cinema=6.5).get(s.name,3.4);s.th=[]
        if s.name=='sea': s.sea=AC.Sea(s);s.next_=trn;return
        st=s.assign([kind(x['o']) for x in q['S']])
        for i,(x,k) in enumerate(zip(q['S'],st)):
            t0=x['a'] if i else s.a;n=type(x['o']).__name__;kd=kind(x['o']);Cl=Words3 if n in('T','X','Title','Black','Y') else Num3 if n=='N' else Cloud3 if n=='W' else Food3 if kd=='food' else Rain3 if kd=='fall' else Card3
            if n in('X','Title'): Cl=Chap3
            if n=='V': Cl=Versus3
            if k['kind'] in('screen',) and Cl in(Words3,Num3): k=dict(k,kind='stand2')
            s.th.append(Cl(x['o'],s,k,t0,x['e']-x['a']))
        s.keys=[]
        for i,T_ in enumerate(s.th):
            end=s.th[i+1].t0 if i+1<len(s.th) else s.e
            for j,p in enumerate(T_.poses): t=T_.t0+p['fr']*(end-T_.t0);s.keys.append(dict(p,t=t,i=i,big=j==0))
        k=s.name;b0,b1,h=BASE[k];m=MOOD[(q['n']*2+q['seed'])%len(MOOD)] if k not in('split','klass','study','desk','evidence') else MOOD[0 if q['n']%2==0 else 1];s.g0=[b0*c for c in m[0]];s.g1=[b1*c for c in m[1]];hz=np.float32(m[1])*np.float32([.20,.27,.40])*(.55 if k!='stage' else .8);s.fog=(tuple(map(float,hz)),{'hall':17.,'stage':26.,'archive':12.,'cinema':16.,'server':14.,'split':18.}.get(k,20.),h)
    def next(s,k): s.cnt[k]=s.cnt.get(k,s.seed)+1;return s.cnt[k]
    def assign(s,ks):
        """walk forward through the room, taking the place that suits each thing"""
        S=[dict(q,ix=i) for i,q in enumerate(s.room.st)];o=[];free=list(range(len(S)));W_=dict(pic=['wall','screen','cork','flat','stand'],doc=['wall','flat','cork','stand','screen'],chart=['screen','wall','stand','chalk'],word=['stand','light','chalk','wall'],food=['stand','screen'],fall=['stand'],cloud=['stand'],chap=['stand'],vs=['wall'],roll=['screen'])
        n0=s.q['n'];start=(n0*4+s.seed)%5 if s.name=='hall' else (n0*2)%3 if s.name in('archive','stage') else 0;i=0;dep=start*3 if s.name=='hall' else start
        for k in ks:
            want=W_[k];c=[j for j in free if S[j]['kind'] in want];c=c or free or list(range(len(S)))
            if s.name in('hall','archive','stage'): f=[j for j in c if j>=dep] or c;j=min(f,key=lambda j:(want.index(S[j]['kind'])*(.9 if s.name=='hall' else .2) if S[j]['kind'] in want else 9)+(j-dep)*1.0);dep=j+1
            else: j=min(c,key=lambda j:(want.index(S[j]['kind']) if S[j]['kind'] in want else 9)*2+((j+n0*(1 if k!='roll' else 0))%len(S))*.6)
            if j in free: free.remove(j)
            o.append(S[j])
        return o
    # ── the camera
    def one(s,k,t):
        u=max(-1.,t-k['t']);a=k['yaw']+k['rate']*u;d=k['dist']*(1-k['push']*(1-math.exp(-max(0,u)*.32)));n=k['n'];flat=abs(n[2])>.8;pi=math.radians(k['pit'])
        if flat: ph=math.radians(max(8.,k['pit']+20));e=k['p']+A3(math.sin(math.radians(a))*math.sin(ph)*.6,-math.sin(ph),math.cos(ph))*d
        else: v=yaw(n,a);e=k['p']+v*d*math.cos(pi)+A3(0,0,1)*d*math.sin(pi)
        e=e+A3(math.sin(t*.61+s.seed),0,math.sin(t*.83+2*s.seed))*.004*d;return e,k['p'],k['roll']
    def cam(s,t):
        K_=s.keys;e,p,r=s.one(K_[0],t);rm_=s.room.meta
        for a,b in zip(K_,K_[1:]):
            ln=float(np.linalg.norm(b['p']-a['p'])/max(.3,.5*(a['dist']+b['dist'])));D=clamp(.80+.24*ln,.9,1.55) if b['big'] else clamp((s.e-b['t'])*.75,.9,2.4);t0=b['t']-(.46*D if b['big'] else .05);u=(t-t0)/D
            if u<=0: break
            w=E(u);wp=E(clamp(u*1.12),2.,2.6);e2,p2,r2=s.one(b,t);e0=e;e=e+(e2-e)*w;p=p+(p2-p)*wp;r=r+(r2-r)*w
            if b['big'] and w<1:                                         # swing wide: never a straight line between two things
                c=A3(*rm_['center']);mid=(a['p']+b['p'])/2;v=(a['n']+b['n'])*.5+1e-3;v=v/np.linalg.norm(v);e=e+v*math.sin(math.pi*w)*.22*min(ln,3)*.5*(a['dist']+b['dist'])*.5;r=r+math.sin(math.pi*w)*(3.2 if np.dot(np.cross(v,[0,0,1.]),b['p']-a['p'])>0 else -3.2)
        return s.keep(e),p,r
    def keep(s,e):
        """stay inside the walls"""
        L=LIM.get(s.name)
        if L: lo,hi=L;e=e.copy();[e.__setitem__(i,min(max(e[i],lo[i]),hi[i])) for i in range(3)]
        return e
    def door(s,which):
        """a print (or a screen) hanging near the first/last thing, just off the camera's way: the next room plays inside it"""
        if which in s.doors: return s.doors[which]
        if s.name=='sea': d=s.sea.door(which)
        else:
            T_=s.th[which];st=T_.st;W_=st['w'];k=st['kind'];X,Y,N=T_.X,T_.Y,T_.N;sg=1 if (s.seed+(which==0))%2 else -1;w=clamp(W_*.40,.42,4.2);ps=T_.poses[-1 if which else 0];c=ps['p'];wo=isinstance(T_,(Words3,Num3,Food3)) and k!='light' and k!='chalk'
            if k=='flat': p=c+X*sg*W_*.62+N*.05;n=N
            elif wo and which: p=c-N*W_*.42+X*sg*W_*.10+Y*.02*W_;n=yaw(N,sg*8)                     # behind the words: the way in is through the letters
            else: p=c+X*sg*W_*(.74 if k!='screen' else .60)+N*W_*.24;n=yaw(N,-sg*30)
            L=LIM.get(s.name)
            if L and k!='flat': lo,hi=L;m=.3+w*.3;p=np.array([clamp(p[i],lo[i]+(m if i<2 else 0),hi[i]-(m if i<2 else 0)) for i in range(3)])
            if k!='flat': p[2]=max(p[2],s.room.zf+w*.30+.25)
            y=Y if k=='flat' else A3(0,0,1);x=np.cross(y,n);x/=np.linalg.norm(x);d=dict(p=p,n=n,x=x,y=y,w=w)
        d['h']=d['w']*9/16;d['d']=d['w']/2/TAN;d['e']=d['p']+d['n']*d['d'];s.doors[which]=d;return d
    def view(s,t,intro=0.,outro=0.,whip=0.):
        """intro 1→0: backing out of the door; outro 0→1: flying in"""
        if s.name=='sea': e,p,r=s.sea.cam(t)
        else: e,p,r=s.cam(t)
        up=A3(0,0,1)
        for w,i in((intro,0),(outro,-1)):
            if w>0:
                D=s.door(i);f0=p-e;d0=np.linalg.norm(f0);f0=f0/d0;lk=E(clamp(w*1.35),1.5,1.9);f1=-D['n'];aim=(D['p']-e);aim/=np.linalg.norm(aim);tr=np.linalg.norm(D['e']-e);sw=math.sin(math.pi*w)
                side=np.cross(f0,A3(0,0,1));side=side/max(1e-3,np.linalg.norm(side));sg=-1 if np.dot(side,D['p']-e)>0 else 1
                e2=e+(D['e']-e)*w+side*sg*sw*.10*tr+A3(0,0,1)*sw*.03*tr;aim2=D['p']-e2;aim2/=max(1e-6,np.linalg.norm(aim2));f=f0*(1-lk)+aim2*lk;q=ss((w-.55)/.45);f=f*(1-q)+f1*q;f/=np.linalg.norm(f);up=up*(1-q)+D['y']*q;r=r*(1-w)+sg*7*sw;e=e2;p=e+f*(d0*(1-lk)+max(D['d'],np.linalg.norm(D['p']-e))*lk)
        if whip: p=e+yaw(p-e,whip)
        return R3.look(e,p,math.radians(r),up),e,float(np.linalg.norm(p-e))
    def leaf(s,win,i):
        D=s.door(i);b=.035 if s.seed%3 else .012;w,h=D['w'],D['h'];fr=s.white if s.seed%3 else s.black;st=s.th[i].st if s.name!='sea' else None
        return [dict(tex=fr,o=D['p']-D['n']*.012*w,x=D['x']*(w/2+b*w),y=D['y']*(h/2+b*w),kind=0,gain=.9,back=.05,st=st),dict(tex=win,o=D['p'],x=D['x']*w/2,y=D['y']*h/2,kind=4,pr=.03*w)]
    def items(s,t):
        I=[]
        for T_ in s.th:
            if t>T_.t0-1.3 and not(t>s.e+1.2): I+=T_.items(t)
        return I
    def frame(s,t,win=None,wina=1.,wini=-1,**kw):
        """win = the picture of another scene, shown through the last (or first) thing of this one"""
        dt=1/FPS;V,e,f=s.view(t,**{k:v(t) for k,v in kw.items()});V1,_,_=s.view(t+dt,**{k:v(t+dt) for k,v in kw.items()})
        if s.name=='sea': return s.sea.frame(t,V,e,f,V1)
        I=s.items(t)
        if win is not None: I+=s.leaf(win,wini)
        ac=[a for T_ in s.th for a in(T_.actors(t) if hasattr(T_,'actors') and t>T_.t0-.6 else [])]
        sc=R3.Scene(s.room,(V,e),I,s.g0,s.g1,s.fog,EXPO.get(s.name,1.6),f,30. if s.name not in('study','desk','evidence') else 9.,1.,AC.drawer(ac) if ac else None);return R3.render(s.g,sc,V1)
    def src(s,t):
        for T_ in reversed(s.th):
            if t>=T_.t0-.05: return T_.src,t-T_.t0
        return '',0
    def free(s): [T_.free() for T_ in s.th]
class Chap3(Words3):
    """part titles: a street of words"""
    def text(s):
        o=s.o
        if type(o).__name__=='Title': return 'HE CALLED IT UNCUT.','the game kept a clock',False
        return o.x,'part '+['','one','two','three','four','five','six','seven','eight','nine'][o.n],False
    def setup(s):
        super().setup();s.mv='rise';W_=s.st['w'];s.poses=[];sg=1 if s.sc.seed%2 else -1;s.pose(0,sg*W_*.34,s.lift*.6,W_*.34,sg*62,-2,-sg*4,.02,sg*5);s.pose(.05,0,s.lift+.02*W_,W_*1.28,sg*10,3,-sg*1.6,.08);o=s.o;s.num=None
        if type(o).__name__=='X': a,_,_,_=K.word(str(o.n),'poster',900);s.num=(s.T(K.solid(a,0xFFE9B64A)),a.shape[1],a.shape[0])
    def items(s,t):
        I=super().items(t-.45)
        if s.num: tx,w,h=s.num;u=t-s.t0;e=E((u+.2)/1.2);H_=s.st['w']*.95;I.append(s.quad(tx,s.st['w']*.05,s.sc.zf-s.P[2]+H_*.46-(1-e)*H_,H_*w/h,H_,-s.st['w']*.55,kind=0,gain=.55,back=.03,a=1.))
        return I
class Versus3(Thing):
    """two slabs, two texts"""
    def setup(s):
        L=[q for q in s.sc.room.st if q['kind']=='wall'][:2];s.W2=[];o=s.o
        class o2: pass
        for i,(x,sub) in enumerate(((o.a,o.sub[0]),(o.b,o.sub[1]))): q=o2();q.x,q.sub,q.style=x,sub,None;w=Words3.__new__(Words3);w.o,w.sc,w.st,w.t0,w.d=q,s.sc,dict(L[i],kind='slab'),s.t0+i*min(.9,s.d*.28),s.d;w.g=s.g;w.r=s.r;w.P,w.X,w.Y,w.N=[A3(*L[i][k]) for k in('pos','right','up','normal')];w.TX=[];w.poses=[];w.setup();w.mv='light_on';[z.__setitem__('z',.05) for z in w.L];s.W2.append(w)
        for i,w in enumerate(s.W2): p=dict(w.poses[0]);p.update(fr=0 if i==0 else min(.34,.9/max(s.d,.5)),dist=p['dist']*1.12,yaw=[14,-14][i],rate=[-2,2][i]);s.poses.append(p)
        if s.d>2.4 or o.win is not None:
            c=(s.W2[0].P+s.W2[1].P)/2;p=dict(s.poses[0]);w=o.win;p.update(fr=.66,p=c+A3(0,0,-.1) if w is None else s.W2[w].P,n=A3(0,-1,0) if w is None else s.W2[w].N,dist=8.6 if w is None else 4.6,yaw=0,rate=1.2);s.poses.append(p)
    def items(s,t): return [q for w in s.W2 for q in w.items(t)]
    def free(s): [w.free() for w in s.W2]
    def rect(s): return s.W2[1].rect()
# ───────────── the film
_cap={}
def caption(b,txt,t):
    """where every picture comes from: small, always in the same place"""
    if not txt: return b
    if txt not in _cap: a,_,_,_=K.word(txt,'ui',25,.02);p=np.pad(a,14);_cap[txt]=(a,cv2.GaussianBlur(p,(0,0),6))
    a,sh=_cap[txt];q=out((t-.2)/.5);x,y=76,1012;h,w=a.shape;w=min(w,1760);r=b[y-14:y+h+14,x-14:x+w+14].astype(np.float32);r*=(1-.62*q*sh[:,:w+28,None]);r[14:-14,14:-14]=r[14:-14,14:-14]*(1-a[:,:w,None]*.80*q)+a[:,:w,None]*.80*q*np.float32([226,236,240]);b[y-14:y+h+14,x-14:x+w+14]=r;return b
PH=.70
class Film:
    def __init__(s,h=1080):
        s.Q,s.VC,s.MU,s.T=scenes();s.h=h;s.g=R3.GL(h*16//9,h);s.S={};s.win=s.g.x.texture((s.g.w,s.g.h),4,dtype='f2');s.win.filter=(R3.mg.LINEAR,R3.mg.LINEAR)
    def dur(s,k): return min(DUR[s.Q[k]['tr']],.55*(s.Q[k]['e']-s.Q[k]['a']),.55*(s.Q[k-1]['e']-s.Q[k-1]['a']))
    def sc(s,i):
        if i not in s.S:
            for k in [k for k in s.S if abs(k-i)>1]: s.S.pop(k).free()
            s.S[i]=Scene3(s.g,s.Q[i])
        return s.S[i]
    def lin(s,t):
        i=next((k for k,q in enumerate(s.Q) if q['a']<=t<q['e']),len(s.Q)-1);j=None
        for k in(i,i+1):
            if 0<k<len(s.Q):
                D=s.dur(k);c=s.Q[k]['a']
                if c-D*PH<=t<c+D*(1-PH): j=k
        if j is None: return s.sc(i).frame(t),i
        tr=s.Q[j]['tr'];D=s.dur(j);c=s.Q[j]['a'];p=lambda x:clamp((x-(c-D*PH))/D);A,B=s.sc(j-1),s.sc(j);q=p(t)
        def tow(a): s.win.write(np.ascontiguousarray(np.dstack([a,np.ones(a.shape[:2],np.float32)]).astype(np.float16)).tobytes());s.win.build_mipmaps();s.win.filter=(R3.mg.LINEAR_MIPMAP_LINEAR,R3.mg.LINEAR);s.win.anisotropy=4.;return s.win
        if tr=='into':
            b=B.frame(t)
            if q>=1: return b,j
            return A.frame(t,win=tow(b),wini=-1,outro=lambda x:E(p(x),2.6,1.7)),j-1
        if tr=='out':
            a=A.frame(t)
            if q<=0: return a,j-1
            return B.frame(t,win=tow(a),wini=0,intro=lambda x:1-E(p(x),1.7,2.6)),j
        if tr=='whip':
            f=lambda x:75*(2*p(x))**2.4 if p(x)<.5 else -75*(2*(1-p(x)))**2.8
            return ((A if q<.5 else B).frame(t,whip=(lambda x:f(x) if (p(x)<.5)==(q<.5) else (120 if q<.5 else 0)))),(j-1 if q<.5 else j)
        if tr=='pass':                                                    # something large and dark goes by, close to the lens
            sg=1 if j%2 else -1;a=A.frame(t,whip=lambda x:sg*14*p(x)**2);b=B.frame(t,whip=lambda x:-sg*14*(1-p(x))**2);h,w=a.shape[:2];x=(np.arange(w,dtype=np.float32)/w-.5)*sg;c0=lerp(1.35,-1.35,q);u=x-c0;hw=.62;m=np.clip((hw-np.abs(u))/.22,0,1);m=m*m*(3-2*m);sd=(u>0).astype(np.float32);o=np.where(sd[None,:,None]>0,b,a);tone=np.float32([.010,.011,.014])*(1+.6*np.sin(u*30)[:,None]*.3);return o*(1-m[None,:,None])+tone[None]*m[None,:,None],(j-1 if q<.5 else j)
    def frame(s,t):
        a,i=s.lin(t);b=R3.finish(a,int(t*FPS));x,u=s.sc(i).src(t);full=s.g.h==1080
        if full: caption(b,x,u)
        return b
if __name__=='__main__':
    m=sys.argv[1]
    if m=='plan':
        Q,VC,MU,T=scenes();print('total %.1f min, %d scenes'%(T/60,len(Q)));import collections;print(collections.Counter(q['room'] for q in Q),collections.Counter(q['tr'] for q in Q))
        for k,q in enumerate(Q[:int(sys.argv[2]) if len(sys.argv)>2 else 30]): print(k,round(q['a'],1),round(q['e']-q['a'],1),q['room'],q['tr'],[type(x['o']).__name__ for x in q['S']])
    if m=='still':
        F=Film(540)
        for t in map(float,sys.argv[3:]): t0=time.time();b=F.frame(t);cv2.imwrite(f'{sys.argv[2]}_{t:07.2f}.jpg',b,[1,92]);print(t,round(time.time()-t0,2),F.Q[next((k for k,q in enumerate(F.Q) if q['a']<=t<q['e']),0)]['room'],flush=True)
    if m=='part':                                                          # part OUTDIR first last  (frame numbers), resumable
        F=Film();D=Path(sys.argv[2]);D.mkdir(parents=True,exist_ok=True);a,b=int(sys.argv[3]),int(sys.argv[4]);p=D/f'{a:06d}.mp4'
        if p.exists(): sys.exit()
        e=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-g','48','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(p)+'.tmp.mp4'],stdin=subprocess.PIPE)
        for f in range(a,b): e.stdin.write(F.frame(f/FPS).tobytes())
        e.stdin.close();assert e.wait()==0;os.rename(str(p)+'.tmp.mp4',p);print('done',a,b,time.strftime('%H:%M:%S'),flush=True)
