"""python3 film.py plan | sheet | clip A B out.mp4 | render | join      (plan = timing table, sheet = one frame of every shot)"""
import sys,re,json,subprocess,difflib,time,os
import numpy as np
from pathlib import Path
from voice import key,VO
H_=Path(__file__).parent;OUT=H_/'out';OUT.mkdir(exist_ok=True);SR=48000;FPS=30
def pcm(p):
    c=Path(str(p)+'.npy')
    if c.exists(): return np.load(c)
    r=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(p),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32);t=c.with_name(f'{c.stem}.{os.getpid()}.npy')
    try: np.save(t,r);os.replace(t,c)                                        # whole or not at all: several workers may want it at once
    except OSError: t.unlink(missing_ok=True)
    return r
def letters(s): return re.sub(r'[^a-z0-9]','',s.lower())
def marks(raw,js):
    cut=[];n=0
    for part in raw.split('|'): cut.append(n);n+=len(letters(part))
    return marks_at(raw,js,cut)
def marks_at(raw,js,cut):
    """time (s) at which each '|' falls, by aligning the script's letters with Whisper's timed words"""
    a=letters(raw)
    b='';T=[]
    for w in js['words']:
        l=letters(w['word']);n=max(1,len(l))
        for i in range(len(l)): T.append(w['start']+(w['end']-w['start'])*i/n)
        b+=l
    M=[m for m in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks() if m.size>=3];X=[0];Y=[T[0]]
    for m in M:
        for q in range(m.size): X.append(m.a+q);Y.append(T[m.b+q])
    X.append(len(a));Y.append(js['words'][-1]['end']);return [float(np.interp(c,X,np.maximum.accumulate(Y))) for c in cut]
def quiet(x,t):
    """nearest silent spot just before a word start"""
    a,b=int(max(0,t-.45)*SR),int((t+.10)*SR);s=x[a:b];n=int(.012*SR)
    if len(s)<3*n: return t
    e=np.convolve(s*s,np.ones(n)/n,'same');return (a+int(np.argmin(e)))/SR
POOL=['qvcnEsA2mL8_1','qvcnEsA2mL8_2','Wt1J9FGGqOU_1','Wt1J9FGGqOU_2','Wt1J9FGGqOU_3','WJw_PtZpnnQ_1','WJw_PtZpnnQ_2','WJw_PtZpnnQ_3','LNsxw4VRTgQ_1','LNsxw4VRTgQ_3','km1IlBAZJH0_2','3y7FBN-NuAc_3','qvcnEsA2mL8_3']   # gameplay only: never a person behind someone else's words
def split(SH):
    """nothing sits still: a still held too long hands over to another frame of the same video, a card hands over to footage"""
    from shots import S,A
    o=[];u=0
    for w_,(a,e,s,bi) in enumerate(SH):
        L=e-a;k=type(s).__name__;x=None;near={getattr(q[2],'n','') for q in SH[max(0,w_-3):w_+4]}|{q[2].n for q in o[-6:] if type(q[2]).__name__=='S'}
        if k=='S' and s.mv!='hud' and L>5.4:
            c=[q for q in('1','2','3','default') if s.id!='f_0F8P9N_t8' and f'th/{s.id}_{q}.jpg' not in near and (A/f'th/{s.id}_{q}.jpg').exists()];c=[f'{s.id}_{q}' for q in c] or [q for q in POOL if f'th/{q}.jpg' not in near][u%5:];x=[S(c[i],['left','in','right'][(u+i)%3]) for i in range(min(len(c),1 if L<8.4 else 2))]
        elif k in('T','Y','N') and L>5.2 and getattr(s,'x','')not in('A SEPARATE MATTER','NOT OUR STORY'):   # those two stay plain: no one else's picture near that subject
            c=[q for q in POOL if f'th/{q}.jpg' not in near];x=[S(c[(u*3+1)%len(c)],['in','left','right'][u%3])]
        if x:
            u+=1;first=L/(len(x)+1) if k=='S' else min(3.4,L*.55);w=(L-first)/len(x);o.append([a,a+first,s,bi]);o+=[[a+first+i*w,a+first+(i+1)*w,q,bi] for i,q in enumerate(x)]
        else: o.append([a,e,s,bi])
    return o
def speech(x):
    """where somebody is actually talking: [(on, off)] in seconds"""
    n=240;r=np.sqrt(np.add.reduceat(x*x,np.arange(0,len(x),n))/n+1e-12);r=np.convolve(r,np.ones(3)/3,'same');d=20*np.log10(r+1e-9);q=d>np.percentile(d,95)-35;i=np.flatnonzero(np.diff(np.r_[0,q.astype(int),0])).reshape(-1,2)*n/SR;o=[]
    for a,b in i:
        if o and a-o[-1][1]<.05: o[-1][1]=b
        else: o.append([a,b])
    return [(a,b) for a,b in o if b-a>.05]
def seams(I,x,raw,js,end):
    """every full stop and comma of the script is matched to a pause of the take, all at once; the cuts are the pauses that belong to '|'"""
    G=[(b,a2) for (_,b),(a2,_) in zip(I,I[1:]) if a2-b>.045];vo=lambda t:sum(max(0,min(b,t)-a) for a,b in I);TV=vo(1e9);txt=raw;tot=max(1,len(letters(txt)));K=[]
    for q in re.finditer(r"[.?!,]+(?=\s|$)|\|",txt):                                     # boundaries: (letters before, strong?, cut?)
        n=len(letters(txt[:q.start()]));c=q.group()=='|'
        if n>=tot: continue
        if K and K[-1][0]==n: K[-1][2]|=c
        else: K.append([n,0 if c else 2 if q.group()[0] in '.?!' else 1,c])
    W=marks_at(txt,js,[k[0] for k in K]);E_=[TV*k[0]/tot for k in K];g=[(vo(a),(a+b)/2,b-a) for a,b in G];n,mm=len(K),len(g);D=np.full((n+1,mm+1),1e9);D[0,0]=0;B_={}
    for a in range(n+1):
        for b in range(mm+1):
            if a and b:
                k=K[a-1];v,t,d=g[b-1];w=W[a-1];dw=max(0,G[b-1][0]-w,w-G[b-1][1]);c=D[a-1,b-1]+.28*abs(v-E_[a-1])+1.3*min(dw,.9)-min(d,.55)*(1.9 if k[1]==2 else .9 if k[1] else .7)
                if c<D[a,b]: D[a,b]=c;B_[a,b]=(a-1,b-1,1)
            if a and D[a-1,b]+(k_:=(.75 if K[a-1][1]==2 else .05)+(.35 if K[a-1][2] else 0))<D[a,b]: D[a,b]=D[a-1,b]+k_;B_[a,b]=(a-1,b,0)
            if b and D[a,b-1]+max(0,g[b-1][2]-.12)*1.3<D[a,b]: D[a,b]=D[a,b-1]+max(0,g[b-1][2]-.12)*1.3;B_[a,b]=(a,b-1,0)
    a,b=n,mm;A={}
    while (a,b)!=(0,0):
        p=B_[a,b]
        if p[2]: A[a-1]=b-1
        a,b=p[0],p[1]
    c=[0.]
    for i,k in enumerate(K):
        if k[2]: c.append(G[A[i]] if i in A else quiet(x,W[i]))
    return c+[end]
HOLD=.30
def pause(p,nx,last,nb):
    """how long to wait: by what was said and what comes next"""
    e=p.rstrip()[-1:];w=len(nx.split()) if nx else 0;own=len(p.split())
    if last: return .62 if re.match(r'(So|But|And|Then|Or|Now|That)\b',nb or '') else .82
    if e in ',': return .17
    if e not in '.?!': return .11
    return .62 if e=='?' else .58 if w<=4 else .52 if own<=4 else .40
def plan():
    from script import B
    t=.0;SH=[];VC=[];MU=[];wb=0;nb=[]
    for i,b in enumerate(B):
        raw,sh=b[0],b[1]
        if len(b)>2: MU.append((t,b[2]))
        if not raw:
            d=getattr(sh[0],'dur',1.6)
            SH.append([t,t+d,sh[0],i]);t+=d;continue
        k=key(re.sub(r'\s+',' ',raw.replace('|',' ')).strip());x=pcm(VO/f'{k}.mp3');js=json.load(open(VO/f'{k}.json'));P=raw.split('|')
        assert len(P)==len(sh),(len(P),len(sh),raw[:60])
        I=speech(x);m=marks(raw,js);C=seams(I,x,raw,js,len(x)/SR);hook=len(b)>3;nb=next((q[0] for q in B[i+1:i+2]),'')
        for j in range(len(P)):
            l=C[j][1] if isinstance(C[j],tuple) else C[j];h=C[j+1][0] if isinstance(C[j+1],tuple) else C[j+1];J=[(max(a,l),min(e,h)) for a,e in I if e>l+.02 and a<h-.02] or [(l,h)];t0=t;prev=None
            for a,e in J:
                if prev is not None: g=a-prev;t+=g if g<.24 else HOLD+.35*(min(g,.8)-.24)
                a_,e_=max(0,a-.035),min(len(x)/SR,e+.085);VC.append((max(0,t-.035),k,a_,e_));t+=e-a;prev=e
            last=j==len(P)-1;t+=(.95 if last else .46 if P[j].rstrip()[-1:] in '.?!' else .2) if hook else pause(P[j],None if last else P[j+1],last,nb)
            sh[j].hook=hook;sh[j].say=P[j].strip();SH.append([t0-(.08 if j else 0),t,sh[j],i])
            if j: SH[-2][1]=SH[-1][0]
    SH=split(SH);F=[];ctx=None
    kinds=['whip','push','ink','drop','whip','pull'];kc=0;prev=-1
    for n,(a,e,s,bi) in enumerate(SH):
        s.seed=n;tr=None;s.ctx=f'th/{POOL[(n*5+bi)%len(POOL)]}.jpg'
        if n:
            q=SH[n-1][2]
            if s.tr: tr=s.tr
            elif type(q).__name__=='X': tr='fade'
            elif bi!=prev: tr=kinds[kc%6];kc+=1
            elif s.sfx=='boom' or type(s).__name__=='Black': tr=None
            elif type(s) is type(q) and type(s).__name__ in('CLOCK','SCORE','TWO','HIST','BARS','HUD','FALL','R'): tr='push' if type(s).__name__=='HUD' and (n%2) else None
            elif n%3==0: tr=['whip','push','glitch','drop','pull'][(n//3)%5]
        F.append(dict(a=round(a*FPS),e=round(e*FPS),s=s,tr=tr,beat=bi,t=a));prev=bi
    return F,VC,MU,t
TL={'whip':12,'drop':12,'push':13,'pull':13,'ink':18,'flash':10,'glitch':7,'fade':20}
MOVE=('CLOCK','SCORE','TWO','BARS')
class Renderer:
    def __init__(s):
        import gfx,skia,shots;s.g,s.k=gfx,skia;s.F,_,_,s.T=plan();s.buf=[np.zeros((1080,1920,4),np.uint8) for _ in range(2)];s.sf=[skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(1920,1080,skia.kBGRA_8888_ColorType,skia.kPremul_AlphaType),b) for b in s.buf]
        used=getattr(__import__('mix'),'music_names',lambda:'')();[setattr(f['s'],'music',used) for f in s.F if type(f['s']).__name__=='Credits'];s.n=int(s.T*FPS)
    def punch(s,t,d,k):
        if k in('Credits','Title','X','Black','V','SCORE','TWO','FRAMES','STREAMS') or d<5: return 1
        E=s.g.ease;m=d/3 if d>8 else d*.52;z=1+.07*E((t-m)/.34);return z-.07*E((t-2*m)/.34) if d>8 else z
    def shot(s,i,f,b):
        q=s.F[i];tl=TL.get(q['tr'],0)//2;nx=TL.get(s.F[i+1]['tr'],0)-TL.get(s.F[i+1]['tr'],0)//2 if i+1<len(s.F) else 0
        t=(f-q['a']+tl)/FPS;d=(q['e']-q['a']+tl+nx)/FPS;c=s.sf[b].getCanvas();s.g.CUR[0]=s.buf[b];c.save();c.clear(0xFF000000);z=s.punch(t,d,type(q['s']).__name__);z!=1 and (c.translate(670,900),c.scale(z,z),c.translate(-670,-900));q['s'].draw(c,max(0,t),d);c.restore();s.sf[b].flushAndSubmit() if hasattr(s.sf[b],'flushAndSubmit') else None;return s.buf[b]
    def frame(s,f):
        i=next((k for k,q in enumerate(s.F) if q['a']<=f<q['e']),len(s.F)-1);q=s.F[i];tl=TL.get(q['tr'],0)//2
        if q['tr'] and i and f<q['a']+TL[q['tr']]-tl: j=i;p=(f-(q['a']-tl)+.5)/TL[q['tr']]
        elif i+1<len(s.F) and s.F[i+1]['tr'] and f>=s.F[i+1]['a']-TL[s.F[i+1]['tr']]//2: j=i+1;p=(f-(s.F[j]['a']-TL[s.F[j]['tr']]//2)+.5)/TL[s.F[j]['tr']]
        else: return s.g.finish(s.shot(i,f,0),f)
        a=s.shot(j-1,f,0);b=s.shot(j,f,1);return s.g.finish(s.g.mix(a,b,p,s.F[j]['tr'],j),f)
def enc(path,crf=23): return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf',str(crf),'-g','60','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','30000',str(path)],stdin=subprocess.PIPE)
_R=None
def chunk(a):
    global _R;f0,f1,p=a
    if Path(p).exists(): return p
    _R=_R or Renderer();e=enc(str(p)+'.tmp.mp4')
    for f in range(f0,f1): e.stdin.write(_R.frame(f).tobytes())
    e.stdin.close();assert e.wait()==0;os.rename(str(p)+'.tmp.mp4',p);print('done',Path(p).name,time.strftime('%H:%M:%S'),flush=True);return p
if __name__=='__main__':
    m=sys.argv[1]
    if m=='plan':
        F,V,M,T=plan();print('total %.2f min, %d shots, avg %.2f s'%(T/60,len(F),T/len(F)));print('longest',sorted([(round((q['e']-q['a'])/30,1),type(q['s']).__name__,q['beat']) for q in F],key=lambda r:-r[0])[:16]);print('shortest',sorted([(round((q['e']-q['a'])/30,1),type(q['s']).__name__,q['beat']) for q in F],key=lambda r:r[0])[:14]);print([(round(a/60,2),b) for a,b in M])
    if m=='clip':
        R=Renderer();a,b=float(sys.argv[2]),float(sys.argv[3]);t0=time.time();e=enc(sys.argv[4],20);n=0
        for f in range(int(a*FPS),int(b*FPS)): e.stdin.write(R.frame(f).tobytes());n+=1
        e.stdin.close();e.wait();print('fps %.1f'%(n/(time.time()-t0)))
    if m=='sheet':
        from multiprocessing import Pool
        import cv2
        r=[float(x) for x in sys.argv[2:4]] if len(sys.argv)>3 else (0,1e9);pos=float(sys.argv[4]) if len(sys.argv)>4 else .72
        def one(i): 
            global _R;_R=_R or Renderer();q=_R.F[i];im=cv2.resize(_R.frame(int(q['a']+(q['e']-q['a'])*pos)),(480,270),interpolation=cv2.INTER_AREA);cv2.putText(im,f"{i} b{q['beat']} {type(q['s']).__name__}",(6,16),0,.45,(0,255,255),1);return im
        F=plan()[0];I=[i for i in range(len(F)) if r[0]<=i<r[1]]
        with Pool(4) as P:G=P.map(one,I,chunksize=6)
        while len(G)%5: G.append(np.zeros((270,480,3),np.uint8))
        cv2.imwrite(str(OUT/f'sheet_{int(r[0])}.jpg'),np.vstack([np.hstack(G[i:i+5]) for i in range(0,len(G),5)]),[1,86])
    if m=='render':
        from multiprocessing import Pool
        n=int(plan()[3]*FPS);S=OUT/'seg';S.mkdir(exist_ok=True);J=[(a,min(n,a+450),S/f'{a:06d}.mp4') for a in range(0,n,450)]
        with Pool(4) as P:
            for _ in P.imap_unordered(chunk,J): pass
        (OUT/'list.txt').write_text(''.join(f"file 'seg/{j[2].name}'\n" for j in J))
    if m=='join':
        subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(OUT/'list.txt'),'-i',str(OUT/'mix.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',str(OUT/'dream-documentary.mp4')],check=True)
