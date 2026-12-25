"""low, close pictures taken inside our own Minecraft places, each with its exact depth → assets/plates/<room>_<n>.png + _d.png"""
import film as F,r3d as R3,numpy as np,cv2,sys,math
from pathlib import Path
OUT=Path(__file__).parent/'assets/plates';OUT.mkdir(exist_ok=True,parents=True)
def shoot(g,room,seed,fin=False):
    r=np.random.default_rng(seed);R=g.room(room);z=None
    for _ in range(40):
        x,y=r.uniform(-14,14),r.uniform(-14,34);gz=R.ground(x,y,1);e=np.array([x,y,gz+r.uniform(.7,2.1)]);a=r.uniform(0,2*math.pi);p=e+np.array([math.cos(a),math.sin(a),r.uniform(-.10,.16)])*6
        sc=R3.Scene(R,(R3.look(e,p,math.radians(r.uniform(-3,3))),e),[],(1.,1.,1.),(1.,1.,1.),F_fog(R,room),F.WEXP.get(room,.7),4.,0.,0.,None);a_=R3.render(g,sc);z=np.frombuffer(g.dt.read(),np.float32).reshape(g.h,g.w)[::-1];n,f=g.near,g.far;z=2*n*f/(f+n-(2*z-1)*(f-n))
        q=np.percentile(z,[3,12,50,85]);c=z[int(g.h*.25):int(g.h*.75),int(g.w*.25):int(g.w*.75)];near=(z<5).mean()
        if q[0]>1.1 and q[3]>22 and .08<near<.42 and (c>9).mean()>.45: break
    h=1/np.clip(z,1.2,60);h=(h-1/60)/(1/1.2-1/60);h=np.clip(h,0,1)**.55;return R3.finish(a_,seed,glow=.08),(h*255).astype(np.uint8)
def F_fog(R,room): return R.meta.get('_fog') or ((.55,.62,.70) if room in('day','snow') else (.70,.62,.48) if room=='desert' else (.62,.36,.20) if room=='mesa' else (.22,.03,.02) if room=='nether' else (.05,.03,.08) if room=='theend' else (.012,.02,.045),150.,.8)
if __name__=='__main__':
    import multiprocessing as mp
    def one(rm,n,h):
        g=R3.GL(h*16//9,h);return [(rm,i,*shoot(g,rm,i)) for i in range(n)]
    if sys.argv[1]=='sheet':
        T=[]
        for rm in sys.argv[2:]:
            for _,i,b,h in one(rm,8,180): b=cv2.resize(b,(320,180));cv2.putText(b,f'{rm}_{i}',(4,14),0,.45,(0,255,255),1);T.append(np.vstack([b,cv2.cvtColor(cv2.resize(h,(320,180)),cv2.COLOR_GRAY2BGR)]))
        cv2.imwrite(str(OUT/f'sheet_{"_".join(sys.argv[2:])}.jpg'),np.vstack([np.hstack(T[i:i+8]) for i in range(0,len(T),8)]))
    else:
        g=R3.GL(1920,1080)
        for k in sys.argv[2:]: rm,i=k.split('_');b,h=shoot(g,rm,int(i));cv2.imwrite(str(OUT/f'{k}.png'),b);cv2.imwrite(str(OUT/f'{k}_d.png'),h);print(k,flush=True)
