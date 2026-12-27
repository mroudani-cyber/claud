"""the upright short from the same scenes, only the true part: the counter of the game
short.py audio | sheet OUT W H X t… | part I N DIR W H X | join DIR OUT"""
import sys,os,re,json,difflib,subprocess as sp,numpy as np;from pathlib import Path
H=Path(__file__).resolve().parent;J=json.load(open(H/'out/times.json'));T,W=J['T'],J['W'];FPS=24;R=48000
from lines import PAR
CAP=dict(pa="There's a number|hidden inside|your Minecraft world,|and almost nobody|knows it's there.|Every chunk|keeps count of|how long players|have been near it,|20 times a second,=twenty times a second,|for as long as|that world exists.",
pd="Now, that counter|is real.|The game calls it|Inhabited Time,|and it's saved|inside every|single chunk,|16 blocks=sixteen blocks|by 16.=by sixteen.|Stay near one|for an hour,|and it goes up by|72,000.=seventy-two thousand.",
pe="And the game|uses it against you.|The longer you live|in one place,|the harder the nights|get there.|More zombies|show up in armor,=show up in armour,|and more of that|armor=armour|is enchanted.|That part stops|growing at|50 hours,=fifty hours,|but the counter|never does.",
pf="So every world|remembers where|somebody stayed,|and for how long.")
def align(i):
    """when each written word is said"""
    n=lambda w:''.join(c for c in w.lower() if c.isalnum());txt=dict(PAR)[i].split();a=[n(w) for w in txt];w=W[i];b=[n(q[0]) for q in w];t=[None]*len(a)
    for x,y,k in difflib.SequenceMatcher(None,a,b,False).get_matching_blocks():
        for q in range(k): t[x+q]=w[y+q][1]
    k=[j for j,v in enumerate(t) if v is not None];return [float(np.interp(j,k,[t[q] for q in k])) for j in range(len(a))]
def caps():
    o=[]
    for i,s in CAP.items():
        t=align(i);j=0;txt=dict(PAR)[i].split()
        for p in s.split('|'):
            show,say=(p.split('=')+[p])[:2];n=len(say.split());assert ' '.join(txt[j:j+n])==say,(txt[j:j+n],say);o.append([t[j],show.rstrip('.,')]);j+=n
    return o
PFE=T['pf'][0]+0;PFE=next(q[2] for q in W['pf'] if 'long' in q[0].lower());B0=T['pd'][0]-.35;CUT=T['pa'][1]+.12                      # film time: where the first part ends and the second begins
LAST=PFE+.12
def ends():
    import wave;p=H/'out/vo/px.wav'
    if not p.exists(): return 1.6
    with wave.open(str(p)) as w: return w.getnframes()/w.getframerate()
TAIL=.35+ends()+.55
L1=CUT-.25;DUR=round((L1+LAST-B0+TAIL)*FPS)/FPS
def film_t(t): return .25+t if t<L1 else B0+(t-L1)
def short_t(f): return f-.25 if f<CUT else f-B0+L1
CP=[[short_t(a)-.03,s] for a,s in caps()]
def cue(t):
    k=[c for c in CP if c[0]<=t]
    if not k or t<.5*0: return None
    if t>short_t(PFE)+.12: return ('Full story soon on the channel',min(1,(t-short_t(PFE)-.35)/.12+.25)) if t>short_t(PFE)+.35 else None
    e=film_t(t);q=max((T[i][1] for i in('pa','pd','pe') if T[i][0]<=e),default=0)
    if e>q+.12 and film_t(k[-1][0]+.03)<=q: return None                                      # nothing on the picture while nobody talks
    return (k[-1][1],min(1,(t-k[-1][0])/.09+.3))
_F={}
def text(o,s,y,sz,a=1.,font='oswald-600'):
    from PIL import Image,ImageDraw,ImageFont;h_,w_=o.shape[:2];z=w_/1080
    if (s,sz,font) not in _F:
        q=sz*z
        while 1:
            f=ImageFont.truetype(str(H.parent/f'intro/assets/fonts/{font}.ttf'),max(4,round(q)));b=f.getbbox(s)
            if b[2]-b[0]<=.88*w_: break
            q*=.96
        i=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8));ImageDraw.Draw(i).text((4-b[0],4-b[1]),s,font=f,fill=255);_F[s,sz,font]=np.asarray(i).astype('f4')/255
    m=_F[s,sz,font]*a;h,w=m.shape;x=(w_-w)//2;y=int(y*z-h/2);c=o[y:y+h,x:x+w].astype('f4');o[y:y+h,x:x+w]=c*(1-m[...,None])+255*m[...,None]
def setup(w,h):
    import film;film.WIDE.update(desk=1.55,land=1.5,ex1=1.75,ex2=1.75,ex3=1.72);film.setup(w,h);return film
def picture(film,t,x):
    f=min(film_t(t),AT_third(film)-.35);a=film.picture(f,x);a=a.copy()
    if t<2.55: g=min(1,(2.55-t)/.15);text(a,'INHABITED TIME',235,120,g,'anton-400')
    c=cue(t)
    if c:
        y=(np.arange(a.shape[0])*1920/a.shape[0]-1500)/150;a=(a*(1-.42*np.exp(-y**2))[:,None,None]).astype('u1');text(a,c[0],1500,78,c[1])                 # the picture gets darker behind the words
    if t>DUR-.35: a=(a*max(0,(DUR-t)/.35)).astype('u1')
    return a
def AT_third(film): return film.X_.t_('pf','third')
def audio():
    import soundfile as sf;from mix import ff,rms,CH
    v,_=sf.read(H/'out/voice.wav',dtype='f4');N=int(DUR*R);o=np.zeros((N,2),'f4')
    def put(a,b,at): x=v[int(a*R):int(b*R)].copy();k=int(.02*R);x[:k]*=np.linspace(0,1,k)[:,None];x[-k:]*=np.linspace(1,0,k)[:,None];j=int(at*R);o[j:j+len(x)]+=x
    put(.25,CUT,0);put(B0+.1,LAST,short_t(B0+.1))
    p=H/'out/vo/px.wav'
    if p.exists(): x=ff(p,CH['N'])[:,0];x*=.115/rms(x[np.abs(x)>.05*np.abs(x).max()]);j=int((short_t(PFE)+.35)*R);x=x[:N-j];o[j:j+len(x)]+=x[:,None]
    m=ff(H.parent/'dream/assets/mus/SB_phase-shift.mp3',ss=20,t=DUR+1,ch=2)[:N];m=np.pad(m,((0,N-len(m)),(0,0)));e=np.abs(o).max(1);w=960;z=np.array([e[k:k+w].max() for k in range(0,N,w)]);y=0;s=[]
    lv=np.array([rms(m[max(0,k-R):k+R]) for k in range(0,N,w)]);m/=np.interp(np.arange(N),np.arange(len(lv))*w,np.maximum(lv,.3*lv.max()))[:,None]                     # an even bed
    for x in np.concatenate([z[5:],np.zeros(5)]): q=x>.03;y+=(q-y)*(.25 if q else .05);s.append(y)
    d=np.interp(np.arange(N),np.arange(len(s))*w,s);m*=(10**(-5*d/20))[:,None];on=e>.02;m*=rms(o[on])/rms(m[on])/10**(12.5/20);x=o+m;k=int(.5*R);x[-k:]*=np.linspace(1,0,k)[:,None];sf.write(H/'out/short_raw.wav',np.tanh(x),R)
    sp.run(['ffmpeg','-v','error','-y','-i',str(H/'out/short_raw.wav'),'-af','loudnorm=I=-14:TP=-1.2:LRA=11','-ar','48000',str(H/'out/short.wav')],check=True);print('short',DUR,'s')
if __name__=='__main__':
    import cv2;m=sys.argv[1]
    if m=='audio': audio();print([(round(a,2),b) for a,b in CP])
    elif m=='sheet':
        o,w,h,x=sys.argv[2],*map(int,sys.argv[3:6]);f=setup(w,h);O=[]
        for t in map(float,sys.argv[6:]): a=picture(f,round(t*FPS)/FPS,x)[...,::-1].copy();cv2.putText(a,f'{t:.1f}',(4,14),0,.45,(0,255,255),1);O.append(a)
        cv2.imwrite(o,np.hstack(O))
    elif m=='part':
        i,n=map(int,sys.argv[2:4]);d=sys.argv[4];w,h,x=map(int,sys.argv[5:8]);f=setup(w,h);os.makedirs(d,exist_ok=True)
        for k in range(i,int(DUR*FPS),n):
            p=f'{d}/{k:05d}.jpg'
            if not os.path.exists(p): cv2.imwrite(p+'.tmp.jpg',picture(f,k/FPS,x)[...,::-1],[1,95]);os.replace(p+'.tmp.jpg',p)
    elif m=='join': sp.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i',f'{sys.argv[2]}/%05d.jpg','-i',str(H/'out/short.wav'),'-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',sys.argv[3]],check=True)
