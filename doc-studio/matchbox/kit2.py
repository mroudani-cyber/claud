"""shared by the later parts: captions, tags, coloured light, marks on the floor, changing one place for another, and the renderer that writes finished pieces of film"""
from kitmb import *
import subprocess as sp
WARM=[((-.4,-.7,.5),(1.6,.62,.20),.45),((0,0,1),(.62,.28,.14),.9)];GRN=[((-.4,-.7,.5),(.45,1.25,.60),.45),((0,0,1),(.22,.52,.30),.9)];GOLD=[((-.4,-.7,.5),(1.1,.95,.70),.35),((0,0,1),(.42,.38,.34),.9)]
ORA=(255,150,60);BLU=(120,170,235);GRE=(110,215,130);WHI=(235,235,235)
def mixL(A,B,z): return [(tuple(lerp(np.array(A[j][0],float),np.array(B[j][0],float),z)),tuple(lerp(np.array(A[j][1],float),np.array(B[j][1],float),z)),lerp(A[j][2],B[j][2],z)) for j in(0,1)]
def toward(c,e): return math.atan2(e[0]-c[0],-(e[1]-c[1]))
def cap(g,w,txt,c,wd,yaw,t,size=.03):
    """whose recording this is, under the picture"""
    ux=np.array([math.cos(yaw),math.sin(yaw),0]);k=size*wd;n=np.array([math.sin(yaw),-math.cos(yaw),0]);return words(g,txt,np.array(c,float)-np.array([0,0,wd*9/32+k*1.9])-ux*wd/2+n*.02,k,t,'ui',yaw=yaw,expo=w.x,gap=.008,dur=.4,mode='near',align=-.5)
def screenat(g,w,name,ct,c,wd,e,t,t0,t1,caption='',crop=None,yaw=None,fps=24,rim=.05,size=.03,title='',tk=.42):
    """an original recording that unfolds at t0 and folds away at t1, turned to the point e"""
    if not t0-.05<t<t1: return []
    c=np.array(c,float);y=toward(c,e) if yaw is None else yaw;z=out(seg(t,t0,t0+.8),4)*(1-smooth(seg(t,t1-.45,t1-.03)));I=panel(g,clip(g,name,ct,fps,crop),c,wd,y,z,rim=rim)
    if caption and z>.9: I+=cap(g,w,caption,c,wd,y,min(t-t0-.7,(t1-.5-t)*2),size)
    if title: I+=words(g,title,c+np.array([0,0,wd*9/32+tk*.62]),tk,min(t-t0-.5,(t1-.45-t)*2),yaw=y,expo=w.x,gap=.02,dur=.6)
    return I
def say(g,w,txt,at,size,t,t0,t1=1e9,**k): return words(g,txt,at,size,min(t-t0,(t1-t)*2),expo=w.x,**{'gap':.02,'dur':.6,**k}) if t0-.05<t<t1 else []
def tag(g,w,txt,at,e,t,k=.30,z=2.22): p=np.array(at,float)+[0,0,z];return words(g,txt,p,k,t,yaw=toward(p,e),expo=w.x,gap=.02,dur=.5)
def bar(g,c,wx,wy,col=WHI,k=1.,up=False,yaw=0.):
    """a lit stripe, on the floor or (up) standing"""
    if wx<=0 or wy<=0: return []
    ux=np.array([math.cos(yaw),math.sin(yaw),0.]);uy=np.array([0,0,1.]) if up else np.array([-math.sin(yaw),math.cos(yaw),0.]);return [dict(kind=4,o=np.array(c,float),x=ux*wx/2,y=uy*wy/2,tex=flat1(g,col),uv=(0,0,1,1),mul=(k,)*3)]
def arrowat(p,d,k=.9,roll=0.):
    d=np.array(d,float);d/=np.linalg.norm(d);u=np.array([0,0,1.]) if abs(d[2])<.95 else np.array([0,1.,0]);r=np.cross(d,u);r/=np.linalg.norm(r);u=np.cross(r,d);F=np.stack([r,d,u],1);q=AC.rot(0,math.radians(45)+roll,0);B=F@np.array([[0,1.,0],[1.,0,0],[0,0,1.]])@q;return turn(item(IT/'arrow.png'),B,p,k)
def fall(P,at,q): return [(p,v) for p,v in turn(P,AC.rot(0,-math.pi/2*q,0),at,1.,at)] if q>0 else P
def cube(name,at,k=1.):
    p=MC/f'block/{name}.png';v=AC.boxv((0,0),(16,16,16),(0,0,0),0,(16,16)) if 0 else None
    return turn(blocks({(0,0,0):name}),np.eye(3),np.array(at,float)-np.array([k/2,k/2,0]),k)
def near(g,w,c,jag=1.6):
    """distance of everything in the picture from c in whole blocks, so the edge of a change is made of blocks"""
    k=3;D=w.D[::k,::k];h,wd=D.shape;y,x=np.mgrid[0:h,0:wd].astype(np.float32);n=np.stack([(x*k+.5)/g.w*2-1,1-(y*k+.5)/g.h*2,D*2-1,np.ones_like(D)],-1)@np.linalg.inv(w.M).T.astype(np.float32);p=n[...,:3]/n[...,3:];b=np.floor(p-np.float32(c)+1e-3)+.5;r=np.linalg.norm(b,axis=-1);j=np.sin(b[...,0]*12.9+b[...,1]*78.2+b[...,2]*37.7)*43758.5;return cv2.resize(r+(j-np.floor(j))*jag,(g.w,g.h),interpolation=cv2.INTER_NEAREST)
def spread(g,w,c,new,old,q): return np.where(near(g,w,c)[...,None]<q,new,old)
class Shift:
    """the same ride somewhere else"""
    def __init__(s,p,o): s.p,s.o=p,np.array(o,float)
    def at(s,t): a=s.p.at(t).copy();a[:3]+=s.o;a[3:6]+=s.o;return a
    view=Path3.view
_c={}
def chattex(g,name):
    k=(id(g),name)
    if k not in _c:
        a=INV[cv2.imread(str(M_/'out/chat'/f'{name}.png'))[...,::-1]];q=g.x.texture((a.shape[1],a.shape[0]),4,np.ascontiguousarray(np.dstack([a,np.ones(a.shape[:2]+(1,),np.float32)]).astype(np.float16)).tobytes(),dtype='f2');q.repeat_x=q.repeat_y=False;q.build_mipmaps();q.filter=(R3.mg.LINEAR_MIPMAP_LINEAR,R3.mg.LINEAR);q.anisotropy=8.;_c[k]=(q,a.shape[0]/a.shape[1])
    return _c[k]
def chatat(g,w,name,c,wd,e,t,t0,t1,caption='',yaw=None,size=.034):
    """the original chat line, on its own card; unfolds from the left"""
    if not t0-.05<t<t1: return []
    tx,r=chattex(g,name);c=np.array(c,float);y=toward(c,e) if yaw is None else yaw;z=max(.004,out(seg(t,t0,t0+.7),4)*(1-smooth(seg(t,t1-.4,t1-.03))));ux=np.array([math.cos(y),math.sin(y),0]);n=np.array([math.sin(y),-math.cos(y),0]);h=wd*r;L=c-ux*wd/2;m=L+ux*wd*z/2
    I=[dict(kind=0,o=m-n*.03,x=ux*(wd*z/2+.045),y=np.array([0,0,h/2+.045]),tex=flat1(g,(225,225,225)),gain=0.,back=.55,a=1.),dict(kind=4,o=m,x=ux*wd*z/2,y=np.array([0,0,h/2]),tex=tx,uv=(0,0,float(z),1),mul=(1.,)*3)]
    if caption: I+=words(g,caption,L-np.array([0,0,h/2+size*wd*1.9])+n*.02,size*wd,min(t-t0-.6,(t1-.45-t)*2),'ui',yaw=y,expo=w.x,gap=.008,dur=.4,mode='near',align=-.5)
    return I
def along(P,q):
    """where somebody is on a path, q 0 → 1, and which way they look"""
    P=[np.array(p,float) for p in P];d=np.array([np.linalg.norm(b-a) for a,b in zip(P,P[1:])]);s=clamp(q,0,1)*d.sum()
    for i,x in enumerate(d):
        if s<=x or i==len(d)-1: v=P[i+1]-P[i];return P[i]+v*min(1,s/max(x,1e-6)),math.atan2(v[0],-v[1])
        s-=x
def trail(g,P,q,col=WHI,wd=.35,k=1.,z=.06,q0=0.):
    P=[np.array(p,float) for p in P];d=np.array([np.linalg.norm(b-a) for a,b in zip(P,P[1:])]);T=d.sum();a,b=clamp(q0,0,1)*T,clamp(q,0,1)*T;I=[];s=0
    for i,x in enumerate(d):
        u,v=max(a,s),min(b,s+x)
        if v>u+1e-3: e=(P[i+1]-P[i])/x;A,B=P[i]+e*(u-s),P[i]+e*(v-s);I+=bar(g,(A+B)/2+[0,0,z],v-u+wd,wd,col,k,yaw=math.atan2(e[1],e[0]))
        s+=x
    return I
def flash(t,t0,k=5.): return math.exp(-k*max(0,t-t0))*(t>=t0)
def cutin(f,t,t0,n=.18): return f*(1-smooth(seg(t,t0-n,t0))) if t<t0 else f*smooth(seg(t,t0,t0+n*1.4))
GROUP={}
def keys(*K,soft=.13):
    """camera stops in the order written; two stops that fall on top of each other are pulled .4 s apart (and named when the file is checked)"""
    o=[]
    for i,k in enumerate(K):
        if o and k[0]<o[-1][0]+.3:
            if '-v' in sys.argv: print(f'stop {i} at {k[0]:.2f}, before it {o[-1][0]:.2f}')
            k=(o[-1][0]+.4,*k[1:])
        o.append(k)
    return Path3(o,soft)
# ───────────── finished pieces: ten seconds each, joined without a second encode
ENC=['-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','22','-maxrate','11M','-bufsize','22M','-g','48','-threads','1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale','12288']
N_=240
def pieces(a):
    frame,part,J,END,ss,k=a;import os
    os.nice(3);g=R3.GL(1920*ss//2,1080*ss//2);O=M_/'out/seg'/part
    for j in J:
        f=O/f'{j:04d}.mp4'
        if f.exists(): continue
        t_=O/f'{j:04d}.tmp.mp4';p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-',*ENC,str(t_)],stdin=sp.PIPE)
        for n in range(j*N_,min((j+1)*N_,int(END*FPS))): p.stdin.write(np.ascontiguousarray(film(frame(g,n/FPS),n)).astype(np.uint8).tobytes())
        p.stdin.close();assert p.wait()==0;t_.replace(f);print(part,j,flush=True)
_F=None
def _one(T):
    g=R3.GL(960,540);o=[]
    for t in T: b=film(_F(g,t),int(t*24),960,540);b=cv2.resize(b,(640,360),interpolation=cv2.INTER_AREA);cv2.putText(b,f'{t:.2f}',(6,20),0,.6,(0,0,255),2);o.append((t,b))
    return o
def main(frame,part,END):
    """sheet t0 t1 n OUT [workers] | render [workers] | patch t0 t1 … (throws those pieces away, then render)"""
    global _F;_F=frame;v=sys.argv
    if v[1]=='at':                                                             # at OUT t t t …
        T=[float(x) for x in v[3:]]
        with mp.get_context('fork').Pool(3) as p: I=[b for _,b in sorted(sum(p.map(_one,[T[i::3] for i in range(3)]),[]),key=lambda q:q[0])]
        while len(I)%4: I.append(I[0]*0)
        cv2.imwrite(v[2],np.vstack([np.hstack(I[i:i+4]) for i in range(0,len(I),4)]))
    elif v[1]=='sheet':
        NW=int(v[6]) if len(v)>6 else 2;T=np.linspace(float(v[2]),float(v[3]),int(v[4]))
        with mp.get_context('fork').Pool(NW) as p: I=[b for _,b in sorted(sum(p.map(_one,[T[i::NW] for i in range(NW)]),[]),key=lambda q:q[0])]
        while len(I)%4: I.append(I[0]*0)
        cv2.imwrite(v[5],np.vstack([np.hstack(I[i:i+4]) for i in range(0,len(I),4)]))
    else:
        O=M_/'out/seg'/part;O.mkdir(parents=True,exist_ok=True);n=math.ceil(int(END*FPS)/N_)
        if v[1]=='patch':
            for a,b in zip(v[2::2],v[3::2]):
                for j in range(int(float(a)*FPS)//N_,int(float(b)*FPS)//N_+1): (O/f'{j:04d}.mp4').unlink(missing_ok=True)
        NW=int(v[2]) if v[1]=='render' and len(v)>2 else 4;J=[j for j in range(n) if not (O/f'{j:04d}.mp4').exists()];P=[mp.get_context('fork').Process(target=pieces,args=((frame,part,J[i::NW],END,2,i),)) for i in range(NW)];[p.start() for p in P];[p.join() for p in P];print('pieces',len(list(O.glob('[0-9]*[0-9].mp4'))),'of',n)
