"""python film.py plan | still OUT T.. | sheet A B STEP OUT | clip A B OUT | part A B DIR       one 3-D film from script + voice timings"""
import os;os.environ.setdefault("LP_NUM_THREADS","1");os.environ.setdefault("OPENCV_IO_ENABLE_OPENEXR","1")
import copy,re,sys,math,time,json,subprocess,os,numpy as np,cv2
from pathlib import Path
from stage import *
import actors as AC,cast as CA,trans as TR
sys.path.insert(0,str(HERE.parent/'dream'));import importlib.util as iu
_s=iu.spec_from_file_location('dfilm',HERE.parent/'dream/film.py');DF=iu.module_from_spec(_s);_s.loader.exec_module(DF)
FPS=24;INTRO=15.4;_n=DF.split;DF.split=lambda SH:SH
VO=None
def plan():
    """shots with their word times.  the first three sentences are told by the intro; the film picks up at 'Down here'"""
    F,VC,MU,T=DF.plan();S=[dict(a=q['a']/30.,e=q['e']/30.,o=q['s'],beat=q['beat']) for q in F];i=next(k for k,q in enumerate(S) if type(q['o']).__name__=='HUD');t0=S[i]['a'];off=INTRO-t0
    S=S[i:]
    for q in S: q['a']+=off;q['e']+=off
    VC=[(t+off,k,a,e) for t,k,a,e in VC if t>=t0-.2];MU=[(t+off,n) for t,n in MU if t+off>INTRO];import refs;S=refs.put(S,DF.S if hasattr(DF,'S') else __import__('shots').S);return S,VC,MU,T+off
# room → what it is good at, and its places in walking order
KIND={'H':'cast','S':'pic','W':'cloud','P':'doc','D':'doc','R':'doc','Q':'doc','T':'word','N':'word','Y':'word','X':'chap','Title':'chap','Credits':'roll','V':'vs','CLOCK':'chart','HIST':'chart','GROW':'chart','BARS':'chart','ODDS':'chart','MATCH':'chart','CODE':'chart','MENU':'pic','LAG':'pic','FRAMES':'chart','STREAMS':'doc','SCORE':'doc','TWO':'doc','LINE':'doc','FOLDER':'doc','SEED':'doc','TW':'pic','BARTER':'fall','ITEMS':'fall','Black':'word','HUD':'food','FALL':'sea'}
def kind(o): return 'food' if type(o).__name__=='HUD' and o.m!='wide' else 'pic' if type(o).__name__=='HUD' else 'pic' if type(o).__name__=='FALL' and o.m=='hotbar' else KIND.get(type(o).__name__,'pic')
FIT=dict(evidence=dict(pic=2.6,doc=2.9,word=2.3,vs=2.6,food=3.6),study=dict(doc=3.2,vs=2.4,pic=1.2),desk=dict(pic=3.0,chart=3.0,word=1.6),cinema=dict(pic=2.2,chart=2.8,roll=9),day=dict(word=2.8,chap=9,fall=9,cloud=9))
CAP=dict(cinema=3,study=2,evidence=4,desk=2,day=4,sea=9)
AV=[r for r in FIT if (HERE/f'assets/rooms/{r}/room.json').exists()]
OUT=('sea',)+R3.WILD
def worlds(o):
    """the meadow is only one of seven worlds: never the same one twice in a row, and the Nether when the shot is about its things"""
    A=[w for w in R3.WILD if (HERE/f'assets/rooms/{w}/env.npy').exists()];last=[];cnt={w:0 for w in A}
    for q in o:
        if q['room']!='day': continue
        ty=[type(x['o']).__name__ for x in q['S']];pr=[w for w in A if w not in last[-2:]]
        if any(t in('ITEMS','BARTER') for t in ty) and 'nether' in A: w='nether'
        elif 'Title' in ty: w='day'
        else: w=min(pr,key=lambda w:(cnt[w]+(1.5 if w=='nether' else 0),(R3.WILD.index(w)*3+len(last))%7))
        q['room']=w;cnt[w]+=1;last.append(w)
OTHER={(112, 0): 'w308', (115, 0): 'w447', (276, 0): 'w264', (293, 0): 'w227', (330, 0): 'w003'}                      # (scene, shot) → a picture that had been on the board before
def scenes():
    """split every beat into runs of shots that share a room"""
    S,VC,MU,T=plan();import plates;plates.assign(S,VC,DF);o=[];used=[];i=0;r=np.random.default_rng(3);LAY=HERE/'layout.json';rec=os.environ.get('RECORD');keep=json.loads(LAY.read_text()) if LAY.exists() and not rec else None
    while i<len(S):
        b=S[i]['beat'];n=1
        if keep:                                                            # the rooms were chosen once
            R,m,hk=keep[len(o)];o.append(dict(room=R,S=S[i:i+m],**({'plate':S[i]['plate']} if R=='plate' else {}),**({'hook':1} if hk else {})));i+=m;continue
        if 'plate' in S[i]: o.append(dict(room='plate',S=S[i:i+1],plate=S[i]['plate'],**({'hook':1} if getattr(S[i]['o'],'hook',0) else {})));used.append('plate');i+=1;continue      # a keyword: the camera goes inside a picture
        if getattr(S[i]['o'],'hook',0):                                    # the opening of a part: every line its own close shot
            K_=kind(S[i]['o']);h=sum(1 for z in o if z.get('hook'));R='sea' if K_=='sea' else 'day' if K_ in('word','fall') else ['evidence','desk','study'][h%3] if K_ in('pic','food') else ['study','evidence'][h%2];o.append(dict(room=R,S=S[i:i+1],hook=1));used.append(R);i+=1;continue
        ks=[kind(S[i]['o'])];full='sea' if ks[0]=='sea' else None
        while i+n<len(S) and S[i+n]['beat']==b and n<4 and not full and 'plate' not in S[i+n] and not getattr(S[i+n]['o'],'say','').startswith('One player tries'): ks.append(kind(S[i+n]['o']));n+=1
        if full:
            while i+n<len(S) and kind(S[i+n]['o'])=='sea' and S[i+n]['beat']==b: n+=1
            o.append(dict(room='sea' if (HERE/'assets/rooms/sea/room.json').exists() else AV[0],S=S[i:i+n]));i+=n;used.append('sea');continue
        if getattr(S[i]['o'],'say','').startswith('One player tries'): o.append(dict(room='proto',S=S[i:i+3]));i+=3;used.append('proto');continue
        if ks[0]=='cast': o.append(dict(room='cast',S=S[i:i+1]));i+=1;used.append('cast');continue
        best=None
        for m in range(1,len(ks)+1):
            for R in AV:
                f=FIT[R]
                if m>CAP[R] or any(k not in f and k!='roll' for k in ks[:m]) or ('roll' in ks[:m] and R!='cinema'): continue
                if ('chap' in ks[:m] or 'roll' in ks[:m]) and m>1: continue
                tm=S[i+m-1]['e']-S[i]['a'];v=np.mean([f.get(k,3) for k in ks[:m]])+(-4 if used and used[-1]==R else 0)-.9*(R in used[-3:-1])-.35*used[-9:].count(R)+(.9 if 6<tm<15 else -.6 if tm<3.4 else -.3 if tm>17 else .3)+r.uniform(0,.5)
                if m<len(ks) and len(ks)-m==1 and S[i+m]['e']-S[i+m]['a']<2.4: v-=1.
                if best is None or v>best[0]: best=(v,m,R)
        if best is None: best=(0,1,'hall' if 'hall' in AV else AV[0])
        _,m,R=best;o.append(dict(room=R,S=S[i:i+m]));used.append(R);i+=m
    if rec: LAY.write_text(json.dumps([[q['room'],len(q['S']),q.get('hook',0)] for q in o]))
    if keep: assert len(o)==len(keep) and i==len(S),(len(o),len(keep),i,len(S))
    worlds(o);seen={}
    for k,q in enumerate(o): q['a']=q['S'][0]['a'];q['e']=q['S'][-1]['e'];q['seed']=k+1;q['n']=seen.get(q['room'],0);seen[q['room']]=q['n']+1
    TR.choose(o,kind,OUT+('cast',))
    for q in o:                                                             # a picture that has been on the board already: another one instead
        for x in q['S']:
            n=next((n for t,n in OTHER.items() if t==(o.index(q),q['S'].index(x))),None)
            if n: x['o']=copy.copy(x['o']);x['o'].n=f'th/{n}.jpg';x['o'].id=n
    return o,VC,MU,T
# light moods: key colour/level, second light, haze
MOOD=[((1.,1.,1.),(1.,.95,.88)),((1.08,.95,.80),(.80,.85,1.)),((.90,.97,1.05),(1.1,1.02,.92)),((1.12,.90,.72),(.75,.80,.95)),((.92,1.,.93),(.95,1.02,.90))]
BASE=dict(hall=(1.6,1.25,.0),cinema=(1.5,2.2,.0),stage=(2.6,.20,.55),split=(1.0,1.0,.16),klass=(1.25,1.3,.06),server=(1.6,1.2,.10),archive=(1.35,1.1,.22),study=(1.35,1.25,.0),evidence=(1.35,1.2,.0),desk=(1.2,1.3,.0),day=(1.,1.,.8),sea=(1.,1.,.75))
EXPO=dict(hall=2.1,cinema=1.9,stage=1.6,split=1.6,klass=1.6,server=1.8,day=.70,archive=1.9,study=1.05,evidence=1.3,desk=1.6)
WEXP=dict(desert=.74,snow=.70,mesa=.74,nether=.90,theend=.80,night=1.5)
def _tone(g,c):
    k=('tone',c)
    if not hasattr(g,'tones'): g.tones={}
    if c not in g.tones: g.tones[c]=Tex(g,np.full((8,8,4),(*c,255),np.uint8)).t
    return g.tones[c]
LIM=dict(hall=((-2.45,-1.8,.35),(2.45,46,3.6)),archive=((-1.75,-4.5,.4),(1.75,19.4,3.4)),server=((-2.1,-5.5,.4),(2.1,11.2,3.3)),klass=((-4.6,-4.6,.5),(4.6,4.8,3.3)),cinema=((-6.9,-7.5,1.05),(6.9,12.4,6.)),split=((-11,-8,.4),(11,14.5,8.4)),stage=((-20,-9,.35),(20,50,12)),study=((-3,-2.8,.80),(3,1.55,3.1)),evidence=((-3.6,-4,.5),(2.4,.0,3.)),desk=((-2,-3,.80),(2,.55,2.6)))
class Scene3:
    def __init__(s,g,q,trn=None):
        s.g=g;s.q=q;s.doors={};s.white=_tone(g,(236,240,242));s.black=_tone(g,(20,18,17));s.room=R=g.room(q['room']);s.name='day' if q['room'] in R3.WILD else q['room'];s.wild=q['room'];s.ink=0xFF141C26 if q['room'] in('snow','desert') else 0xFFF6F1E6;s.bk=1.08/(WEXP.get(s.wild) or EXPO['day']);s.seed=q['seed'];s.cnt={};s.a,s.e=q['a'],q['e'];s.zf=R.zf if s.name in('day','hall','stage','split','server','cinema') else 0.;s.floor=s.name in('day','hall','stage','split','cinema','server','archive','klass');s.ceil=dict(hall=3.8,stage=9.,split=8.8,klass=3.6,server=3.65,archive=3.7,cinema=6.5).get(s.name,3.4);s.th=[]
        if s.name=='sea': s.sea=AC.Sea(s);s.next_=trn;return
        st=s.assign([kind(x['o']) for x in q['S']])
        for i,(x,k) in enumerate(zip(q['S'],st)):
            t0=x['a'] if i else s.a;n=type(x['o']).__name__;kd=kind(x['o']);Cl=Words3 if n in('T','X','Title','Black','Y') else Num3 if n=='N' else Cloud3 if n=='W' else Food3 if kd=='food' else Rain3 if kd=='fall' else Card3
            if n in('X','Title'): Cl=Chap3
            if n=='V' and k['kind']=='slab': Cl=Versus3
            if s.name=='day': r_=math.radians(k['yaw']);k=dict(k);p=k['pos'];g_=max(s.room.ground(p[0]+math.cos(r_)*u*k['w']*.5+math.sin(r_)*v,p[1]+math.sin(r_)*u*k['w']*.5-math.cos(r_)*v) for u in np.linspace(-1,1,9) for v in(0,.8,1.6));k['pos']=[p[0],p[1],p[2]-1+g_];s.zf=g_+.72
            if k['kind'] in('screen',) and Cl in(Words3,Num3): k=dict(k,kind='stand2')
            s.th.append(Cl(x['o'],s,k,t0,x['e']-x['a']))
        for i_,a_ in enumerate(s.th):
            b_=next((b for b in s.th[i_+1:] if b.st['ix']==a_.st['ix']),None)
            if b_ is not None: a_.off=b_.t0;b_.shared=1
        if q.get('hook') and s.name!='sea':                                 # close, from the side, always moving
            sg=1 if q['seed']%2 else -1
            for T_ in s.th:
                p=dict(T_.poses[-1 if type(T_.o).__name__ in('D','P','R') else 0]);wd=isinstance(T_,(Words3,Num3));dc=type(T_.o).__name__ in('D','P','R','V');p.update(fr=0,dist=p['dist']*(.92 if wd else 1.04 if dc else .66),yaw=sg*(16 if wd else 11 if dc else 24),pit=5,rate=-sg*4.5,push=.16,roll=-sg*1.6);T_.poses=[p]
        s.keys=[]
        for i,T_ in enumerate(s.th):
            end=s.th[i+1].t0 if i+1<len(s.th) else s.e
            for j,p in enumerate(T_.poses): t=T_.t0+p['fr']*(end-T_.t0);s.keys.append(dict(p,t=t,i=i,big=j==0))
        k=s.name;b0,b1,h=BASE[k];m=MOOD[(q['n']*2+q['seed'])%len(MOOD)] if k not in('split','klass','study','desk','evidence') else MOOD[0 if q['n']%2==0 else 1];s.g0=[b0*c for c in m[0]];s.g1=[b1*c for c in m[1]];sk=R.meta.get('sky');hz=np.float32(m[1])*np.float32([.20,.27,.40])*(.40 if k!='stage' else .16);s.fog=(tuple(map(float,hz)),{'hall':17.,'stage':26.,'archive':12.,'cinema':16.,'server':14.,'split':18.}.get(k,20.),h)
        if sk: s.g0=s.g1=[1.,1.,1.];fg=R.meta.get('fog',(38,.85));s.fog=(tuple(sk[1]),75.*fg[0]/38,.62*fg[1]/.85)
        if s.name=='day': s.clearview()
    def blocked(s,ks,t):
        """how much of the picture is taken by something standing between the camera and the words"""
        e,p,r=s.one(ks,t);e=s.keep(e);V=R3.look(e,p,math.radians(r));d=float(np.linalg.norm(p-e));R3.render(s.g,R3.Scene(s.room,(V,e),[],s.g0,s.g1,s.fog,1.,d,0.,0.,None));z=np.frombuffer(s.g.dt.read(),np.float32).reshape(s.g.h,s.g.w)[::-1];h,w=z.shape;z=z[int(h*.08):int(h*.66):4,int(w*.10):int(w*.90):4];n,f=s.g.near,s.g.far;return float((2*n*f/(f+n-(2*z-1)*(f-n))<d*.86).mean())
    def clearview(s):
        for i,T_ in enumerate(s.th):
            K_=[k for k in s.keys if k['i']==i];end=s.th[i+1].t0 if i+1<len(s.th) else s.e
            if not K_: continue
            def score(m,q): return max(s.blocked(dict(k,yaw=k['yaw']*m,rate=k['rate']*m,dist=k['dist']*q),t) for k in K_ for t in(T_.t0,(T_.t0+end)/2,end))
            best=None
            for m,q in((1,1),(-1,1),(.3,1),(1,.88),(-1,.88),(.2,.88),(1.7,.9),(-1.7,.9),(0,.78)):
                v=score(m,q)
                if best is None or v<best[0]-.01: best=(v,m,q)
                if v<.02: break
            v,m,q=best;[k.update(yaw=k['yaw']*m,rate=k['rate']*m,dist=k['dist']*q) for k in K_];s.view_=(round(v,3),m,q)
    def next(s,k): s.cnt[k]=s.cnt.get(k,s.seed)+1;return s.cnt[k]
    def assign(s,ks):
        """walk forward through the room, taking the place that suits each thing"""
        S=[dict(q,ix=i) for i,q in enumerate(s.room.st)];o=[];free=list(range(len(S)));W_=dict(pic=['wall','screen','cork','flat','stand'],doc=['wall','flat','cork','stand','screen'],chart=['screen','wall','stand','chalk'],word=['stand','light','chalk','wall'],food=['stand','screen'],fall=['stand'],cloud=['stand'],chap=['stand'],vs=['cork','flat'],roll=['screen'])
        n0=s.q['n'];start=(n0*4+s.seed)%5 if s.name=='hall' else (n0*2)%3 if s.name in('archive','stage') else 0;i=0;dep=start*3 if s.name=='hall' else start
        for k in ks:
            if s.name=='cinema' or (s.name=='desk' and k in('pic','chart')) or (s.name=='evidence' and k=='food'): o.append(S[0]);continue
            want=W_[k];big=dict(study=2,evidence=5).get(s.name);c=[j for j in free if S[j]['kind'] in want and not(len(ks)>1 and j==big)];c=c or free or list(range(len(S)))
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
        e=e+A3(math.sin(t*.61+s.seed),0,math.sin(t*.83+2*s.seed))*.0025*d;return e,k['p'],k['roll']
    def cam(s,t):
        K_=s.keys;e,p,r=s.one(K_[0],t);rm_=s.room.meta
        for a,b in zip(K_,K_[1:]):
            ln=float(np.linalg.norm(b['p']-a['p'])/max(.3,.5*(a['dist']+b['dist'])));D=clamp(1.05+.28*ln,1.2,2.1) if b['big'] else clamp((s.e-b['t'])*.75,.9,2.4);t0=b['t']-(.46*D if b['big'] else .05);u=(t-t0)/D
            if u<=0: break
            w=E(u);wp=E(clamp(u*1.12),2.,2.6);e2,p2,r2=s.one(b,t);e0=e;e=e+(e2-e)*w;p=p+(p2-p)*wp;r=r+(r2-r)*w
            if b['big'] and w<1:                                         # swing wide: never a straight line between two things
                c=A3(*rm_['center']);mid=(a['p']+b['p'])/2;v=(a['n']+b['n'])*.5+1e-3;v=v/np.linalg.norm(v);e=e+v*math.sin(math.pi*w)*.12*min(ln,3)*.5*(a['dist']+b['dist'])*.5;r=r+math.sin(math.pi*w)*(.8 if np.dot(np.cross(v,[0,0,1.]),b['p']-a['p'])>0 else -.8)
            if b['big'] and w<1:                                         # and never nearer to the next thing than where the camera will rest
                v=e-b['p'];m=float(np.linalg.norm(v));R=float(np.linalg.norm(e2-b['p']))
                if m<R: v=v+b['n']*(R-m)*.6;e=b['p']+v/np.linalg.norm(v)*(R+(m-R)*.08)
        return s.keep(e),p,r
    def keep(s,e):
        """stay inside the walls"""
        if s.name=='day': e=e.copy();e[2]=max(e[2],np.mean([s.room.ground(e[0]+a,e[1]+b) for a in(-1.2,-.4,.4,1.2) for b in(-1.2,-.4,.4,1.2)])*.5+.5*s.room.ground(e[0],e[1],1)+1.25)
        L=LIM.get(s.name)
        if L: lo,hi=L;e=e.copy();[e.__setitem__(i,min(max(e[i],lo[i]),hi[i])) for i in range(3)]
        return e
    def door(s,which):
        """a print (or a screen) hanging near the first/last thing, just off the camera's way: the next room plays inside it"""
        if which in s.doors: return s.doors[which]
        if which==0 and s.q['tr'] in('pull','match') and s.name!='sea':     # the thing itself, filling the frame
            T_=s.th[0];P_,N_,w_,h_=T_.rect();w=min(w_,h_*16/9)*.90;p=P_
            if s.q['tr']=='match': w=w_*.44;p=P_+T_.X*w_*.147-T_.Y*h_*.332      # the hunger bar, where the intro left it
            d=dict(p=p,n=N_,x=T_.X,y=T_.Y,w=w,h=w*9/16);d['d']=w/2/TAN;d['e']=p+N_*d['d'];s.doors[0]=d;return d
        if s.name=='sea': d=s.sea.door(which)
        else:
            T_=s.th[which];st=T_.st;W_=st['w'];k=st['kind'];X,Y,N=T_.X,T_.Y,T_.N;sg=1 if (s.seed+(which==0))%2 else -1;w=clamp(W_*.40,.42,4.2);ps=T_.poses[-1 if which else 0];c=ps['p'];wo=isinstance(T_,(Words3,Num3,Food3)) and k not in('light','chalk','screen')
            if k=='flat': p=c+X*sg*W_*.62+N*.05;n=N
            elif wo and which: p=c-N*W_*.42+X*sg*W_*.10+Y*.02*W_;n=yaw(N,sg*8)                     # behind the words: the way in is through the letters
            else: p=c+X*sg*W_*(.74 if k!='screen' else .60)+N*W_*.24;n=yaw(N,-sg*18)
            L=LIM.get(s.name)
            if L and k!='flat': lo,hi=L;m=.3+w*.3;p=np.array([clamp(p[i],lo[i]+(m if i<2 else 0),hi[i]-(m if i<2 else 0)) for i in range(3)])
            if k!='flat': p[2]=max(p[2],s.room.zf+w*.30+.25)
            y=Y if k=='flat' else A3(0,0,1);x=np.cross(y,n);x/=np.linalg.norm(x);d=dict(p=p,n=n,x=x,y=y,w=w)
        d['h']=d['w']*9/16;d['d']=d['w']/2/TAN;d['e']=d['p']+d['n']*d['d'];s.doors[which]=d;return d
    def view(s,t,intro=0.,outro=0.,whip=0.,tilt=0.):
        """intro 1→0: backing out of the door; outro 0→1: flying in"""
        if s.name=='sea': e,p,r=s.sea.cam(t)
        else: e,p,r=s.cam(t)
        up=A3(0,0,1)
        for w,i in((intro,0),(outro,-1)):
            if w>0:
                D=s.door(i);f0=p-e;d0=np.linalg.norm(f0);f0=f0/d0;lk=E(clamp(w*1.35),1.5,1.9);f1=-D['n'];aim=(D['p']-e);aim/=np.linalg.norm(aim);tr=np.linalg.norm(D['e']-e);sw=math.sin(math.pi*w)
                side=np.cross(f0,A3(0,0,1));side=side/max(1e-3,np.linalg.norm(side));sg=-1 if np.dot(side,D['p']-e)>0 else 1
                e2=e+(D['e']-e)*w+side*sg*sw*.05*tr+A3(0,0,1)*sw*.03*tr;aim2=D['p']-e2;aim2/=max(1e-6,np.linalg.norm(aim2));f=f0*(1-lk)+aim2*lk;q=ss((w-.55)/.45);f=f*(1-q)+f1*q;f/=np.linalg.norm(f);up=up*(1-q)+D['y']*q;r=r*(1-w)+sg*1.5*sw;e=e2;p=e+f*(d0*(1-lk)+max(D['d'],np.linalg.norm(D['p']-e))*lk)
        if whip: p=e+yaw(p-e,whip)
        if tilt: f=p-e;h=math.hypot(f[0],f[1]);L_=math.hypot(h,f[2]);a=min(1.35,math.atan2(f[2],h)+math.radians(tilt));p=e+A3(f[0]/h*math.cos(a),f[1]/h*math.cos(a),math.sin(a))*L_
        return R3.look(e,p,math.radians(r),up),e,float(np.linalg.norm(p-e))
    def leaf(s,win,i):
        D=s.door(i);b=.035 if s.seed%3 else .012;w,h=D['w'],D['h'];fr=s.white if s.seed%3 else s.black;st=s.th[i].st if s.name!='sea' else None
        return [dict(tex=fr,o=D['p']-D['n']*.012*w,x=D['x']*(w/2+b*w),y=D['y']*(h/2+b*w),kind=0,gain=.9,back=.05,st=st),dict(tex=win,o=D['p'],x=D['x']*w/2,y=D['y']*h/2,kind=4,pr=.03*w)]
    def beams(s,t):
        """light you can see: a soft cone from the rig, behind the words, and the pool it leaves on the floor"""
        g=s.g
        if not hasattr(g,'beam'):
            y,x=np.mgrid[0:512,0:512].astype(np.float32)/511;w=.06+.40*y;a=np.exp(-((x-.5)/w)**2*2.2)*(1-y)**.55*np.clip(y*14,0,1)*np.clip((1-y)*6,0,1);r=np.hypot(x-.5,y-.5)*2;b=np.clip(1-r,0,1)**1.6
            def t_(m): q=np.zeros((512,512,4),np.uint8);q[...,:3]=(205,228,255);q[...,3]=np.clip(m*255+np.random.default_rng(1).uniform(-.5,.5,m.shape),0,255);return Tex(g,q)
            g.beam,g.pool=t_(a),t_(b)
        I=[]
        for T_ in s.th:
            if t<T_.t0-1.2 or t>s.e+1: continue
            W_=T_.st['w'];p=T_.P-T_.N*W_*.30;top=s.ceil+.6;zf=s.room.zf;u=ss((t-T_.t0+.9)/1.0)
            for dx,k in((-.30,.9),(.32,.7)): I.append(dict(tex=g.beam.t,o=A3(p[0],p[1],(top+zf)/2)+T_.X*dx*W_,x=T_.X*W_*.62,y=A3(0,0,(top-zf)/2),kind=1,gain=.15*k,a=u,dw=0,nomirror=True))
            I.append(dict(tex=g.pool.t,o=A3(T_.P[0],T_.P[1],zf+.006),x=T_.X*W_*.95,y=T_.N*-W_*.62,kind=1,gain=.13,a=u,dw=0,nomirror=True))
        return I
    def leave(s,T_,I,t):
        """words step aside before the camera reaches the next thing"""
        i=s.th.index(T_)
        if i+1<len(s.th) and isinstance(T_,(Words3,Num3,Food3)):
            k=1-ss((t-s.th[i+1].t0+.55)/.35)
            if k<=0: return [q for q in I if q.get('keep') and t<s.th[i+1].t0+.05]
            for q in I:
                if not q.get('keep'): q['a']=q.get('a',1.)*k
        return I
    def items(s,t):
        I=s.beams(t) if s.name=='stage' else []
        for n,T_ in enumerate(s.th):
            if t>T_.t0-(1.3 if not getattr(T_,'shared',0) else 0) and not(t>s.e+1.2) and t<getattr(T_,'off',1e9):
                L=s.leave(T_,T_.items(t),t)
                if s.name=='day' and isinstance(T_,(Words3,Num3)) and t<(s.th[n+1].t0-.5 if n+1<len(s.th) else 1e9): [q.__setitem__('nz',1) for q in L]      # no plant in front of a word while it is being read
                I+=L
        return I
    def frame(s,t,win=None,wina=1.,wini=-1,extra=None,**kw):
        """win = the picture of another scene, shown through the last (or first) thing of this one"""
        dt=getattr(s,'dt',1/FPS);V,e,f=s.view(t,**{k:v(t) for k,v in kw.items()});V1,_,_=s.view(t+dt,**{k:v(t+dt) for k,v in kw.items()})
        if s.name=='sea': return s.sea.frame(t,V,e,f,V1)
        I=s.items(t) if extra is None else extra(t)
        if win is not None: I+=s.leaf(win,wini)
        ac=[a for T_ in s.th for a in(T_.actors(t) if hasattr(T_,'actors') and t>T_.t0-.28 else [])]
        sc=R3.Scene(s.room,(V,e),I,s.g0,s.g1,s.fog,WEXP.get(s.wild) or EXPO.get(s.name,1.6),f,150. if s.name=='day' else 30. if s.name=='cinema' else 9.,0.,AC.drawer(ac) if ac else None);return R3.render(s.g,sc,V1)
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
        return o.x,'',False
    def setup(s):
        super().setup();o=s.o;s.poses[0]['push']=.13;s.poses[0]['dist']*=1.12;s.num=None
        if 0: a,_,_,_=K.word(str(o.n),'poster',900);s.num=(s.T(K.solid(a,0xFFE9B64A)),a.shape[1],a.shape[0])
    def items(s,t):
        I=super().items(t-.45)
        if s.num: tx,w,h=s.num;u=t-s.t0;e=out((u+.1)/1.0);H_=s.st['w']*.95;I.append(s.quad(tx,s.st['w']*.05,s.sc.zf-s.P[2]+H_*.46-(1-e)*H_*.12,H_*w/h,H_,-s.st['w']*.55,kind=0,gain=.55,back=.03,a=e))
        return I
class Versus3(Thing):
    """two slabs, two texts"""
    def setup(s):
        L=[q for q in s.sc.room.st if q['kind']=='wall'][:2];s.W2=[];o=s.o
        class o2: pass
        for i,(x,sub) in enumerate(((o.a,o.sub[0]),(o.b,o.sub[1]))): q=o2();q.x,q.sub,q.style=x,sub,None;w=Words3.__new__(Words3);w.o,w.sc,w.st,w.t0,w.d=q,s.sc,dict(L[i],kind='slab'),s.t0+i*min(.9,s.d*.28),s.d;w.g=s.g;w.r=s.r;w.P,w.X,w.Y,w.N=[A3(*L[i][k]) for k in('pos','right','up','normal')];w.TX=[];w.poses=[];w.setup();w.mv='on';[z.__setitem__('z',.03) for z in w.L];s.W2.append(w)
        for i,w in enumerate(s.W2): p=dict(w.poses[0]);p.update(fr=0 if i==0 else min(.34,.9/max(s.d,.5)),dist=p['dist']*1.12,yaw=[7,-7][i],rate=[-1,1][i]);s.poses.append(p)
        if s.d>2.4 or o.win is not None:
            c=(s.W2[0].P+s.W2[1].P)/2;p=dict(s.poses[0]);w=o.win;p.update(fr=.66,p=c+A3(0,0,-.1) if w is None else s.W2[w].P,n=A3(0,-1,0) if w is None else s.W2[w].N,dist=8.6 if w is None else 4.6,yaw=0,rate=1.2);s.poses.append(p)
    def items(s,t): return [q for w in s.W2 for q in w.items(t)]
    def free(s): [w.free() for w in s.W2]
    def rect(s): return s.W2[1].rect()
# ───────────── the film
_cap={}
from webcred import webcred
def channel(txt):
    m=re.match(r'^(?:Stills and thumbnails: |Still: )?(.*?)(?:, “.*”)?\s*[·/] YouTube$',txt or '');return m.group(1) if m and 'as uploaded' not in m.group(1) else ''
def caption(b,txt,t):
    """nothing is written at the bottom, except whose YouTube channel a picture is from: the name alone.  Everything else is in the end credits"""
    txt=channel(txt)
    if not txt: return b
    if txt not in _cap: a,_,_,_=K.word(txt,'ui',30,.01);p=np.pad(a,14);_cap[txt]=(a,cv2.GaussianBlur(p,(0,0),6))
    a,sh=_cap[txt];q=out((t-.2)/.5);x,y=76,1012;h,w=a.shape;w=min(w,1760);r=b[y-14:y+h+14,x-14:x+w+14].astype(np.float32);r*=(1-.62*q*sh[:,:w+28,None]);r[14:-14,14:-14]=r[14:-14,14:-14]*(1-a[:,:w,None]*.92*q)+a[:,:w,None]*.92*q*np.float32([226,236,240]);b[y-14:y+h+14,x-14:x+w+14]=r;return b
PH=.70
def mem():
    try: return int(open('/proc/self/statm').read().split()[1])*4096
    except OSError: return 0                                                # not Linux: there is memory enough, or the starter begins again
# in the middle of a scene the film may look away for a few words: from, to, picture (plain cuts; the scene goes on underneath)
AWAY=[(312.36,316.44,'w183'),(320.74,325.10,'w241'),(544.30,548.60,'w155'),(581.46,584.60,'w120'),(925.74,929.60,'w240'),(1090.15,1094.92,'w194'),(1462.55,1466.40,'w212'),(1698.98,1701.25,'w303'),(1035.20,1037.10,'w219'),(1610.90,1615.62,'w271'),(1615.62,1621.34,'w340')]
def away(g,S,q):
    L=[z for z in AWAY if q['a']-.3<=z[0]<q['e']]
    if not L: return S
    import plate as PLT;W=[(a,b,PLT.PlateScene(g,dict(a=a,e=b,seed=500+k,plate=dict(sid='',pic=n,key='',cap='',dim=.96,blur=15.,dust=.25,move=['push','slide','arc'][k%3],src=webcred(n))))) for k,(a,b,n) in enumerate(L)];f0,s0,x0=S.frame,S.src,S.free;at=lambda t:next((p for a,b,p in W if a<=t<b),None)
    S.frame=lambda t,**k:(lambda p:p.frame(t) if p else f0(t,**k))(at(t));S.src=lambda t:(lambda p:p.src(t) if p else s0(t))(at(t));S.free=lambda:([p.free() for _,_,p in W],x0());return S
class Film:
    def __init__(s,h=1080):
        s.Q,s.VC,s.MU,s.T=scenes();CA.DF=DF;CA.prepare(s.Q,s.VC);s.h=h;s.g=R3.GL(h*16//9,h);s.S={};s.win=s.g.x.texture((s.g.w,s.g.h),4,dtype='f2');s.win.filter=(R3.mg.LINEAR,R3.mg.LINEAR)
    def sc(s,i):
        if i not in s.S:
            for k in [k for k in s.S if abs(k-i)>1]: s.S.pop(k).free()
            if s.Q[i]['room']=='plate':
                import plate as PLT;s.S[i]=PLT.PlateScene(s.g,s.Q[i])
                x=s.S[i]
                while x:
                    try: x.P.setdefault('src',webcred(x.P['pic']) or C.cred(x.P['pic'][:11]))
                    except Exception: pass
                    x=x.nx
            elif s.Q[i]['room']=='proto': import proto as PT;s.S[i]=PT.ManhuntScene(s.g,s.Q[i],s.VC,DF);s.S[i].P.sub=s.sub
            else: s.S[i]=(CA.CastScene if s.Q[i]['room']=='cast' else Scene3)(s.g,s.Q[i]);s.S[i]=away(s.g,s.S[i],s.Q[i])
        return s.S[i]
    sub=9
    def lin(s,t):
        """one scene, or two on either side of a cut: see trans.py"""
        i=next((k for k,q in enumerate(s.Q) if q['a']<=t<q['e']),len(s.Q)-1)
        for k in(i,i+1):
            if k>=len(s.Q): continue
            q=s.Q[k];tr=q['tr'];c=q['a'];a0,a1=c-TR.PRE[tr],c+TR.POST[tr]
            if tr!='cut' and a0<=t<a1 and (k or t>=c):
                n=s.sub if tr in('turn','drop') else 1;L=[s.mid(k,tr,t+j/n/FPS*.6,c,n) for j in range(n)];return sum(L)/n,(k if t>=(a0 if tr in('turn','drop') else c) else k-1)
        return s.sc(i).frame(t),i
    def mid(s,k,tr,t,c,n):
        B=s.sc(k);u=t-c;B.dt=1/FPS/n
        if tr=='match': return B.frame(t,win=None,intro=lambda x:1-TR.E((x-c-.18)/1.7,1.9,2.6))
        if tr in TR.MV.FN: A=s.sc(k-1);return TR.MV.draw(tr,A.frame(min(t,c+.45)),B.frame(max(t,c)),t,c,getattr(B,'seed',k),s.sub,1/FPS,s.Q[k].get('fg',0))
        if tr=='pull': return B.frame(t,intro=lambda x:1-TR.E((x-c-.12)/1.6,1.8,2.7))
        A=s.sc(k-1);A.dt=B.dt
        if tr=='black': return A.frame(t)*(1-ss(clamp((u+.34)/.32))) if u<0 else B.frame(t)*ss(clamp((u-.04)/.38))
        ky=(k,tr);C=s.carry if getattr(s,'cky',None)==ky else TR.Carry(A,B,c-TR.PRE[tr]);s.cky,s.carry=ky,C;v=(t-c+TR.PRE[tr])/(TR.PRE[tr]+TR.POST[tr])
        rest=lambda:[q for T_ in B.th[1:] if t>T_.t0-1.3 and not getattr(T_,'shared',0) for q in T_.items(t)]
        if tr=='turn': return B.frame(t,extra=lambda x:rest()+C.turn(t,v))
        own=isinstance(B.th[0],(Words3,Num3,Rain3,Cloud3,Food3)) or B.th[0].st['kind']=='screen'
        return B.frame(t,extra=lambda x:rest()+(B.th[0].items(t) if own else C.rise(t,(t-c+.10)/.62))+C.drop(t,(t-c+.20)/.62))
    def frame(s,t):
        a,i=s.lin(t);b=R3.finish(a,int(t*FPS));x,u=s.sc(i).src(t)
        if s.g.h==1080: caption(b,x,u)
        elif os.environ.get('PREVIEW')=='2': b=cv2.resize(b,(1920,1080),interpolation=cv2.INTER_LANCZOS4);b=np.ascontiguousarray(cv2.addWeighted(b,1.35,cv2.GaussianBlur(b,(0,0),1.3),-.35,0));caption(b,x,u)      # the higher-resolution capture
        elif os.environ.get('PREVIEW'): b=np.ascontiguousarray(cv2.resize(b,(1920,1080),interpolation=cv2.INTER_CUBIC));caption(b,x,u);b=cv2.resize(b,(1280,720),interpolation=cv2.INTER_AREA)
        return b
if __name__=='__main__':
    m=sys.argv[1]
    if m=='plan':
        Q,VC,MU,T=scenes();print('total %.1f min, %d scenes'%(T/60,len(Q)));import collections;print(collections.Counter(q['room'] for q in Q),collections.Counter(q['tr'] for q in Q))
        for k,q in enumerate(Q[:int(sys.argv[2]) if len(sys.argv)>2 else 30]): print(k,round(q['a'],1),round(q['e']-q['a'],1),q['room'],q['tr'],[type(x['o']).__name__ for x in q['S']])
    if m=='still':
        F=Film(540)
        for t in map(float,sys.argv[3:]): t0=time.time();b=F.frame(t);cv2.imwrite(f'{sys.argv[2]}_{t:07.2f}.jpg',b,[1,92]);print(t,round(time.time()-t0,2),F.Q[next((k for k,q in enumerate(F.Q) if q['a']<=t<q['e']),0)]['room'],flush=True)
    if m=='work':                                                          # work DIR first last : takes free chunks until none is left; any number of workers
        PV=os.environ.get('PREVIEW');HI=PV=='2';F=Film(720 if HI else 540 if PV else 1080);F.sub=4 if PV else 9;D=Path(sys.argv[2]);D.mkdir(parents=True,exist_ok=True);L=int(sys.argv[5]) if len(sys.argv)>5 else 120
        for a in range(int(sys.argv[3]),int(sys.argv[4]),L):
            b=min(a+L,int(sys.argv[4]),int(F.T*FPS));p=D/f'{a:06d}.mp4';lk=D/f'{a:06d}.lock'
            if b<=a or p.exists(): continue
            if mem()>float(os.environ.get('MAXMEM','3.0'))*2**30: sys.exit(7)                 # fresh start: run.sh begins again
            try: os.close(os.open(lk,os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
            t0=time.time();e=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720' if PV and not HI else '1920x1080','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','20' if PV and not HI else '21' if HI else '17','-g','48','-threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(p)+'.tmp.mp4'],stdin=subprocess.PIPE)
            try:
                for f in range(a,b): e.stdin.write(F.frame(f/FPS).tobytes())
            except Exception as x: import traceback;print('FAILED',a,f,flush=True);traceback.print_exc();e.kill();lk.unlink();continue
            e.stdin.close();assert e.wait()==0;os.rename(str(p)+'.tmp.mp4',p);print('done',a,b,'%.2f s/frame'%((time.time()-t0)/(b-a)),time.strftime('%H:%M:%S'),flush=True)
        print('EMPTY',flush=True)
