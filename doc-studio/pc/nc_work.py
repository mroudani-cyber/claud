"""one of the workers on the PC.   nc_work.py draw N: takes the next pictures nobody has, in the order of the film · nc_work.py cut N: joins finished pictures into ten-second pieces"""
import sys,os,time,importlib
from pathlib import Path
R=Path(__file__).resolve().parent;D=R/'film/doc-studio/nocom';sys.path.insert(0,str(D));what,k=sys.argv[1],int(sys.argv[2]);sys.argv=['nc'];FR=Path(os.environ['NC_FRAMES']);OUT=R/('pieces' if os.environ.get('NC_FPS','24')=='24' else 'pieces'+os.environ['NC_FPS']);Wd,Ht,SPP=(int(os.environ.get(a,b)) for a,b in(('NC_W',1920),('NC_H',1080),('NC_SPP',12)))
def take(l):
    try: os.close(os.open(l,os.O_CREAT|os.O_EXCL));return True
    except OSError: return False
import film
LAST=int(os.environ.get('NC_LAST',10**9))                                     # a short test stops here
def used(n):
    """the pictures that film picture n needs"""
    return [(c[1],c[2],q) for c,q in film.wants(n)]
NF=min(LAST,int(film.TOTAL*film.FPS));P_=10*film.FPS;SMOOTH=film.FPS!=24;PIECE={}                 # sixty a second: a picture is thrown away once its pieces are finished, or the drive fills up
for n in range(NF if SMOOTH else 0):
    for u in used(n): PIECE.setdefault(u,set()).add(n//P_)
gone=lambda u:SMOOTH and all((OUT/f'{j:04d}.mp4').exists() for j in PIECE[u])
have=lambda a,s,q:(FR/f'{a}_{s}'/f'{q:05d}.jpg').exists() or gone((a,s,q))
if what=='draw':
    B=12;J=[];S_=set()
    for n in range(NF):
        for a,s,q in used(n):
            j=(a,s,q//B)
            if j not in S_: S_.add(j);J.append(j)
    need={}
    for n in range(NF):
        for a,s,q in used(n): need.setdefault((a,s,q//B),set()).add(q)
    cur=None;c=m=None
    def do(a,s,b):
        global cur,c,m
        O=FR/f'{a}_{s}';O.mkdir(parents=True,exist_ok=True);l=O/f'{b:04d}.lock';T=[q for q in sorted(need[a,s,b]) if not have(a,s,q)]
        if not T or not take(l): return False
        if cur!=(a,s):
            m=importlib.import_module('scene_'+a);m.SEC=s;c=m.setup();cur=(a,s);r=m.S.sc.render.image_settings;r.file_format='JPEG';r.quality=95;r.color_mode='RGB'
        t0=time.time()
        for q in T: t=q/film.FPS;m.act(c,t);m.shot(c,t);p=O/f'_{q:05d}.jpg';m.draw(p,Wd,Ht,SPP);os.replace(p,O/f'{q:05d}.jpg')
        l.unlink(missing_ok=True);print('drew',a,s,b,round((time.time()-t0)/len(T),2),'s each',flush=True);return True
    # one place per process: a new place starts in a clean program (memory, materials)
    for j in J:
        if cur and j[:2]!=cur:
            if any(not have(j[0],j[1],q) for q in need[j]) and not (FR/f'{j[0]}_{j[1]}'/f'{j[2]:04d}.lock').exists(): sys.exit(7)
            continue
        do(*j)
    sys.exit(0)
os.environ['NC_EXT']='jpg';film.EXT='jpg';import cv2;cv2.setNumThreads(2)
ENC=('-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-maxrate','30M','-bufsize','60M','-g','48','-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale',str(512*film.FPS if film.FPS==24 else 15360))
import math
while True:
    left=0;did=0
    for j in range(math.ceil(NF/P_)):
        f=OUT/f'{j:04d}.mp4';l=OUT/f'{j:04d}.lock';a,b=j*P_,min(NF,j*P_+P_)
        if f.exists(): continue
        left+=1
        if l.exists() or not all((FR/f'{x}_{s}'/f'{q:05d}.jpg').exists() for n in range(a,b) for x,s,q in used(n)): continue
        if not take(l): continue
        t=OUT/f'{j:04d}.tmp.mp4';film.make(a,b,t,ENC);os.replace(t,f);l.unlink(missing_ok=True);did=1
        for x,s,q in {u for n in range(a,b) for u in used(n)} if SMOOTH else (): (FR/f'{x}_{s}'/f'{q:05d}.jpg').unlink(missing_ok=True) if gone((x,s,q)) else None
        print('piece',j,flush=True)
    if not left: break
    if not did: time.sleep(3)
