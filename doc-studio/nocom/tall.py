"""the 2b2t short drawn upright: every picture is made for a tall screen, nothing is cut out of the wide film.
tall.py draw N — a worker (Blender) · still DIR W H SPP t t t · tall.py cut OUT — words, falloff, sound"""
import sys,os,time;from pathlib import Path
H=Path(__file__).resolve().parent;A=sys.argv[1:];sys.argv=['tall.py','-'];sys.path[:0]=[str(H.parent/'shorts'),str(H)]
import bases_plan as B
FPS=30;FR=Path(os.environ.get('TALL',H/'out/tall'));N=min(int(os.environ.get('TALL_N',10**6)),int(B.END*FPS))
def place(n):
    """(scene, part, second of the part, middle of the view, share of the wide picture's width)"""
    t=n/FPS
    if t>=B.CARD-.07: u=t-B.CARD+.07;return 'a','a',30.0+min(u*.5,1.5),.5,.97
    s=next(s for s in B.S if t<s['to']);tf=s['see'][0]+(t-s['cut'])*s['see'][1] if 'see' in s else t-s['t']+s['v'][0]
    cx,_,fw=B.key(s['p'],tf);p=next(p for p in s['in'] if tf<p[0]);return p[1],p[2],tf-B.OFF[p[2]],cx,fw
def show(m,c,t,cx,fw,path,w,h,spp):
    m.act(c,t);m.shot(c,t);q=m.S.sc.camera.data;k=.5625/fw;q.lens*=k;q.shift_x=q.shift_x*k+(cx-.5)*k;q.shift_y*=k;m.draw(path,w,h,spp)
def scene(a,s):
    import importlib;m=importlib.import_module('scene_'+a);m.SEC=s;return m,m.setup()
def name(n): return FR/f'{n:05d}.jpg'
def draw():
    W,HH,SPP=(int(os.environ.get(a,b)) for a,b in(('NC_W',1080),('NC_H',1920),('NC_SPP',12)));FR.mkdir(parents=True,exist_ok=True);J={}
    for n in range(N): J.setdefault(place(n)[:2],[]).append(n)
    L=[(k,v[i:i+10]) for k,v in J.items() for i in range(0,len(v),10)];cur=None
    if A[1]=='1': L=[x for k in list(J)[::-1] for x in L if x[0]==k]                       # the second worker starts at the other end
    for k,v in L:
        if cur and k!=cur:
            if any(not name(n).exists() for n in v): sys.exit(7)                            # the next place, in a clean program
            continue
        T=[n for n in v if not name(n).exists()];l=FR/f'{v[0]:05d}.lock'
        if not T: continue
        try: os.close(os.open(l,os.O_CREAT|os.O_EXCL))
        except OSError: continue
        if not cur: m,c=scene(*k);cur=k;r=m.S.sc.render.image_settings;r.file_format='JPEG';r.quality=95;r.color_mode='RGB'
        for n in T: _,_,t,cx,fw=place(n);p=FR/f'_{n:05d}.jpg';show(m,c,t,cx,fw,p,W,HH,SPP);os.replace(p,name(n))
        l.unlink(missing_ok=True)
def still():
    D=Path(A[1]);D.mkdir(parents=True,exist_ok=True);cur=None
    for x in A[5:]:
        a,s,t,cx,fw=place(int(float(x)*FPS))
        if cur!=(a,s): m,c=scene(a,s);cur=(a,s)
        q=time.time();show(m,c,t,cx,fw,D/f'{float(x):05.1f}.png',*map(int,A[2:5]));print(x,a,s,round(t,2),round(time.time()-q,1),flush=True)
def frame(n,im=None):
    import cv2,numpy as np,three as M
    t=n/FPS;o=cv2.imread(str(name(n))) if im is None else im
    if o.shape[:2]!=(1920,1080): o=cv2.resize(o,(1080,1920),interpolation=cv2.INTER_CUBIC)
    y=np.arange(1920)/1920;st=lambda a,b:np.clip((y-a)/(b-a),0,1)**1.0*1;sm=lambda q:q*q*(3-2*q);s=None
    if t<B.CARD-.07: s=next(s for s in B.S if t<s['to'])
    first=s is B.S[0];g=(1-.93*sm(st(.70,.80)))*(1-.88*sm(1-st(.10,.27)) if first else 1);o=o.astype('f4')*g[:,None,None].astype('f4')
    if s is None: u=t-B.CARD+.07;M.text(o,B.LAST,1500,58,min(1,max(0,(u-.35)/.3)));return o*(1-np.clip((t-B.END+.35)/.3,0,1))
    q=t-s['cut']
    if q<.4: k=1+.08*np.exp(-q*10);o=cv2.warpAffine(o,np.float32([[k,0,540*(1-k)],[0,k,960*(1-k)]]),(1080,1920))
    u=t-s['t']+s['v'][0]
    if first: a=min(1,.4+t/.25);M.text(o,B.TITLE[0],235,104,a,font='anton');M.text(o,B.TITLE[1],345,62,a)
    if s is B.S[1] and u>20.9: e=min(1,(u-20.9)/2.6);v=int(round(15000*(1-(1-e)**3)));M.text(o,f'{v:,}',1290,190,min(1,(u-20.9)/.25),(255,236,170),'anton')
    c=[x for x in s['c'] if x[1]-.05<=u]
    if c: M.text(o,c[-1][0],1555,76,min(1,(u-c[-1][1]+.05)/.1+.25))
    return o
def cut():
    import subprocess as sp,numpy as np
    p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r',str(FPS),'-i','-','-i',str(A[2]),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',A[1]],stdin=sp.PIPE)
    for n in range(N): p.stdin.write((np.clip(frame(n),0,255)+.5).astype('u1').tobytes())
    p.stdin.close();sys.exit(p.wait())
if __name__=='__main__': dict(draw=draw,still=still,cut=cut)[A[0]]()
