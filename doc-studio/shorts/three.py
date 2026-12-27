"""the three seconds, standing up: a tall cut of the Wifies film.   three.py FILM audio | sheet OUT STEP | make OUT [W]
every shot: spoken part (seconds of the film), panels = parts of the picture stacked in the tall frame"""
import sys,os,cv2,numpy as np,subprocess as sp;from pathlib import Path;from PIL import Image,ImageDraw,ImageFont
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'seconds'));
FILM=sys.argv[1];FPS=30;W,HH=1080,1920;R=48000;FT=H.parent/'intro/assets/fonts';OUT=H/'out'
# panel: middle y, width, height on the screen; keys (film time, cx, cy, part of the width)
full=lambda k,y=850,h=1240: [(y,1080,h,k)]
S=[
 dict(v=(39.30,43.60),gap=.30,see=(41.0,.62),p=[(690,1080,470,[(41,.405,.235,.76),(43.8,.40,.24,.80)]),(1140,1080,470,[(41,.36,.745,.66),(42.2,.60,.76,.74),(43.8,.62,.77,.76)])],
  c=[('Two mysteries',39.32),('on two channels',41.10),('released in the same rhythm',42.24)]),
 dict(v=(1.05,4.85),gap=.35,p=full([(1.05,.53,.5,.52),(2.5,.54,.5,.54),(3.4,.50,.52,.80),(4.85,.52,.54,.74)]),c=[('This Minecraft video',1.1),('is called',2.76),('“playing with alex”',3.4)]),
 dict(v=(9.05,16.60),gap=.30,p=full([(9.05,.42,.5,.72),(9.5,.50,.5,.66),(10.,.40,.5,.52),(12.5,.42,.5,.54),(14.,.53,.5,.66),(16.6,.62,.5,.72)]),c=[('It went online',9.2),('on December 4th, 2024',10.5),('at 44 minutes',13.1),('and 50 seconds',14.5),('past midnight',15.8)]),
 dict(v=(17.32,23.10),gap=.35,p=[(455,560,610,[(17.32,.26,.52,.44),(19,.226,.5,.42),(23.1,.195,.5,.42)]),(1110,730,760,[(17.32,.81,.48,.46),(19,.77,.48,.46),(23.1,.77,.49,.47)])],c=[('A second video',17.35),('came at 53 seconds',18.35),('The third',20.97),('came at 56',21.63)]),
 dict(v=(24.10,29.55),gap=.25,p=full([(24.1,.45,.5,.80),(24.8,.60,.5,.75),(25.5,.72,.52,.62),(26.3,.60,.56,.66),(27,.52,.58,.72),(29.55,.51,.57,.72)]),c=[('Seven months later',24.2),('a different channel',25.81),('posts recordings',27.23),('of a murder game',28.33)]),
 dict(v=(30.05,38.30),gap=.25,p=[(455,560,610,[(30.05,.63,.5,.44),(30.7,.30,.5,.43),(31.1,.212,.5,.42),(38.3,.205,.5,.42)]),(1110,900,780,[(30.05,.69,.5,.61),(33,.69,.5,.60),(38.3,.69,.5,.61)])],fade=(31.3,31.8),c=[('14 minutes past 4',30.1),('in the afternoon',31.45),('and 52 seconds',32.43),('55',34.07),('58',34.93),('The last one lands',36.03),('two seconds later',37.09)]),
 dict(v=(44.60,46.70),gap=.28,p=full([(44.6,.72,.5,.56),(45.5,.72,.5,.50),(46.7,.70,.5,.50)]),c=[('One YouTuber',44.66),('made both of them famous',45.38)]),
 dict(v=(51.40,53.25),gap=.35,see=(45.9,.18),p=full([(45.9,.72,.31,.46),(46.3,.72,.31,.43)],y=850,h=820),c=[('His name is Wifies',51.46)]),
 dict(v=(72.83,76.50),gap=.45,p=full([(72.8,.495,.52,.40),(74.5,.50,.5,.42),(76.5,.50,.5,.42)]),c=[('These stories are fiction',72.9),('and he says so',75.33)]),
 dict(v=(170.02,174.40),gap=.30,see=(170.75,.86),p=full([(170,.62,.5,.72),(172,.50,.5,.74),(173.4,.47,.5,.80),(174.5,.47,.5,.72)]),c=[('The four recordings',170.1),('run for 84 minutes',172.25)]),
 dict(v=(174.87,177.10),gap=.65,p=[(620,760,790,[(174.8,.235,.5,.40),(177.7,.235,.5,.40)]),(1210,760,240,[(174.8,.69,.475,.34),(177.7,.69,.475,.32)])],c=[('They became public',174.9),('in eight seconds',175.97)]),
 dict(v=(188.0,197.45),gap=.45,see=(188.42,.96),p=full([(188,.54,.5,.46),(189.5,.50,.5,.44),(191,.44,.5,.42),(194,.45,.5,.44),(195.6,.47,.5,.62),(197.9,.48,.5,.66)]),c=[('That isn’t somebody',188.1),('uploading as they go',189.49),('The recordings',191.73),('were already finished',192.29),('and waiting',193.49),('and somebody released them',194.69),('one after another',196.07)]),
 dict(v=(215.36,218.60),gap=.35,see=(216.25,.62),p=[(430,690,560,[(216,.255,.36,.37)]),(1240,690,560,[(216,.755,.36,.37)]),(850,560,330,[(216,.50,.757,.26)])],c=[('This doesn’t prove',215.65),('that one person',216.49),('made both channels',217.41)]),
 dict(v=(219.90,225.35),gap=.55,p=[(470,640,720,[(219.9,.255,.52,.37),(225.9,.25,.52,.37)]),(1150,640,720,[(219.9,.755,.52,.37),(225.9,.745,.52,.37)])],c=[('It shows that both',220.0),('were prepared in advance',221.65),('and released',223.77),('in the same way',224.29)]),
]
TITLE=('THE 3-SECOND PATTERN','in two Wifies mysteries');NAME='three';VO=H.parent/'seconds/out/vo';MUS=lambda:('SB_the-vision',174.85-CARD);END_=(49.75,.8,1.3,[(49.7,.52,.5,.70),(51.2,.52,.5,.64)],'The full film is on the channel')
def times(): import cues as Q;return Q.T
def plan(shots):
    global S,CARD,END
    S=shots;t=.12
    for s in S: s['t']=t;a,b=s['v'];t+=b-a+s['gap']
    CARD=t;END=CARD+3.0
    for i,s in enumerate(S): s['cut']=max(0,s['t']-.07);s['to']=(S[i+1]['t'] if i+1<len(S) else CARD)-.07
plan(S)
def key(k,t):
    if t<=k[0][0]: return k[0][1:]
    for a,b in zip(k,k[1:]):
        if t<=b[0]: u=(t-a[0])/(b[0]-a[0]);u=u*u*(3-2*u);return tuple(x+(y-x)*u for x,y in zip(a[1:],b[1:]))
    return k[-1][1:]
V=None;P=-1;IM=None
def film(t):
    global V,P,IM
    n=int(round(t*30))
    if V is None: V=cv2.VideoCapture(FILM)
    if n==P: return IM
    if n<P or n>P+45: V.set(0,n/30*1000);P=n-1
    while P<n: ok=V.grab();P+=1
    IM=V.retrieve()[1];return IM
F={}
def text(o,s,y,sz,a=1.,col=(255,255,255),font='oswald-600'):
    k=(s,sz,font)
    if k not in F:
        q=sz
        while True:
            f=ImageFont.truetype(str(next(FT.glob(font+'*'))),q);b=f.getbbox(s)
            if b[2]-b[0]<=960: break
            q-=2
        i=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8));ImageDraw.Draw(i).text((4-b[0],4-b[1]),s,font=f,fill=255);F[k]=np.asarray(i).astype('f4')/255
    m=F[k];h,w=m.shape;x=(W-w)//2;y=int(y-h/2);q=m[...,None]*a;o[y:y+h,x:x+w]=o[y:y+h,x:x+w]*(1-q)+np.float32(col[::-1])*q
def panel(o,im,p,tf,a=1.,push=1.):
    y,w,h,k=p;cx,cy,fw=key(k,tf);fw/=push;z=w/(fw*1920);M=np.float32([[z,0,w/2-cx*1920*z],[0,z,h/2-cy*1080*z]]);q=cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_CUBIC if z>.9 else cv2.INTER_AREA).astype('f4')
    e=np.ones((h,w),'f4');f=46;r=np.linspace(0,1,f)**1.3;e[:f]*=r[:,None];e[-f:]*=r[::-1,None]
    if w<1080: e[:,:f]*=r;e[:,-f:]*=r[::-1]
    x0=(W-w)//2;y0=int(y-h/2);o[y0:y0+h,x0:x0+w]=np.maximum(o[y0:y0+h,x0:x0+w],q*(e*a)[...,None])
def frame(t):
    o=np.full((HH,W,3),5.,'f4')
    if t>=CARD-.07:
        u=t-CARD+.07;f0,sp_,mx,kk,ln=END_;panel(o,film(f0+min(u*sp_,mx)),(850,1080,1000,kk),f0+u*sp_);text(o,ln,1500,58,min(1,max(0,(u-.35)/.3)));o*=1-np.clip((t-END+.35)/.3,0,1);return o
    s=next(s for s in S if t<s['to']);u=t-s['t']+s['v'][0]
    if 'see' in s: tf=s['see'][0]+(t-s['cut'])*s['see'][1]
    else: tf=u
    im=film(max(0,tf));q=t-s['cut'];push=1+.10*np.exp(-q*9)                    # every cut lands with a small zoom
    for i,p in enumerate(s['p']): panel(o,im,p,tf,(np.clip((tf-s['fade'][0])/(s['fade'][1]-s['fade'][0]),0,1) if 'fade' in s and i else 1.),push)
    if t<S[1]['cut']: g=min(1,.4+t/.25);text(o,TITLE[0],235,104,g,font='anton');text(o,TITLE[1],345,62,g)
    c=[x for x in s['c'] if x[1]-.05<=u]
    if c: a=min(1,(u-c[-1][1]+.05)/.1+.25);text(o,c[-1][0],1555,76,a)
    return o
def audio():
    import soundfile as sf;N=int(END*R);v=np.zeros(N,'f4');T=list(times().items());mus,off=MUS()
    for s in S:
        a,b=s['v'];i=max((k for k in T if k[1]<=a+.06),key=lambda k:k[1]);x,r=sf.read(VO/f'{i[0]}.wav');x=np.interp(np.arange(0,len(x),r/R),np.arange(len(x)),x).astype('f4');j,k=int(max(0,a-i[1])*R),int((b+.10-i[1])*R);x=x[j:k].copy();f=int(.012*R);x[:f]*=np.linspace(0,1,f);f=int(.07*R);x[-f:]*=np.linspace(1,0,f);o=int((s['t']+max(0,i[1]-a))*R);v[o:o+len(x)]+=x
    rms=lambda x:float(np.sqrt((x**2).mean()+1e-12));m=np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(off),'-t',str(END+1),'-i',str(H.parent/f'dream/assets/mus/{mus}.mp3'),'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2)[:N].copy()
    m*=.075/rms(m[:int(30*R)]);e=np.abs(v);w=960;z=np.array([e[i:i+w].max() for i in range(0,N,w)]);y=0;d=[]
    for q in np.concatenate([z[5:],np.zeros(5)]): y+=((q>.03)-y)*(.2 if q>.03 else .04);d.append(y)
    d=np.interp(np.arange(N),np.arange(len(z))*w,d);m*=(10**(-6*d/20))[:,None];on=e>.02;m*=rms(v[on])/rms(m[on])/10**(11/20);x=v[:,None]+m;k=int(.5*R);x[-k:]*=np.linspace(1,0,k)[:,None];on=e>.02;print('length %.1f, voice over music %.1f dB'%(END,20*np.log10(rms(v[on])/rms(m[on]))));sf.write(OUT/f'{NAME}.raw.wav',np.tanh(x*1.05)/1.02,R)
    sp.run(['ffmpeg','-v','error','-y','-i',str(OUT/f'{NAME}.raw.wav'),'-af','loudnorm=I=-14:TP=-1.2:LRA=11','-ar','48000',str(OUT/f'{NAME}.wav')],check=True)
def main():
    m=sys.argv[2]
    if m=='audio': audio()
    if m=='sheet':
        o=[]
        for t in np.arange(.3,END,float(sys.argv[4])): a=cv2.resize(np.clip(frame(t),0,255).astype('u1'),(270,480),interpolation=cv2.INTER_AREA);cv2.putText(a,f'{t:.1f}',(4,18),0,.5,(0,255,255),1);o.append(a)
        while len(o)%9:o.append(o[0]*0)
        cv2.imwrite(sys.argv[3],np.vstack([np.hstack(o[i:i+9]) for i in range(0,len(o),9)]))
    if m=='make':
        w=int(sys.argv[4]) if len(sys.argv)>4 else 1080;h=w*16//9;p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{HH}','-r',str(FPS),'-i','-','-i',os.environ.get('THREE_WAV',str(OUT/f'{NAME}.wav')),'-vf',f'scale={w}:{h}:flags=area','-c:v','libx264','-preset','fast','-crf','18' if w==1080 else '21','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[3]],stdin=sp.PIPE)
        for n in range(int(END*FPS)): p.stdin.write((np.clip(frame(n/FPS),0,255)+.5).astype('u1').tobytes())
        p.stdin.close();p.wait()
if __name__=='__main__': main()
