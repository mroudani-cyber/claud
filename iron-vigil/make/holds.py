# holds.py : finds how the glove lies on a gun ( clasp.py ) -> make/holds.json, taken over by grip.py     python3 holds.py rifle|pistol right|fore|mag
import sys,time,os; A=sys.argv[1:]; sys.argv=['x']
from grip import *
from clasp import *
from multiprocessing import Pool
import gun
js=json.load(open(f'{G_}/vigil.json')); raw=open(f'{G_}/vigil.bin','rb').read(); n,part=A; g=getattr(gun,n)(); tr=np.concatenate([q['P'][q['F']] for q in g.k.out if q['dyn'] not in('shell','round','lens') and q['mat'] not in('lens','scope')]).astype(float); sk=Skin(tr,600000); G=json.load(open(f'{G_}/{n}.json'))['grips']
def field(v): c=np.array(v['W'])+np.array(v['f'])*.085; return Field(tr,sk.P,c-.125,c+.125,.0012)
P_=n=='pistol'
TH,TM=(np.array((.0165,-.036,-.012)),np.array((.018,-.040,-.036))) if P_ else (np.array((.019,-.046,-.012)),np.array((.020,-.050,-.036)))
AI=[(6,np.array((.0150,-.074,-.036)),.12),(9,np.array((.0155,-.094,-.042)),.12),(12,np.array((.0150,-.113,-.048)),.12)] if P_ else [(6,np.array((.0155,-.080,-.040)),.12),(9,np.array((.0155,-.101,-.046)),.12),(12,np.array((.0150,-.121,-.053)),.12)]
WAY=(norm(np.array((-.42,-.10,.90))),22.)
T_=[(0,.0006),(5,.0006),(6,.0006),(8,.0006),(9,.0006),(11,.0006),(12,.0006),(14,.001),(15,.0006)]
def right(o):
    yaw,pit,at,gl,F,tp=o; h=gl.h; t=rad(yaw); f=norm(np.array((-np.sin(t),pit,np.cos(t)))); B=h.base(f,(np.cos(t),0,np.sin(t))); W_=hang(h,B,(12,60,8),at); q=(W_,B,[25,60,35, 45,75,40, 50,75,40, 55,70,35, 52,12,6],[0]*5)
    for hd,k,st in ((.12,1.,12),(.35,.6,12),(1.,.35,14),(1.6,.12,22)): q,c=fit(gl,F,*q,touch=T_,aim=[(3,tp,.5*max(k,.5)),(15,TH,.35*k),(14,TM,.25*k)]+[(b,p,w*k) for b,p,w in AI],stay=(.010,12.,25.),steps=st,hard=hd,way=WAY)
    d=depth(gl,F,*q); return c+sum(max(0,x-1.) for x in d)*30,q,d
def _one(o): return one(o)
if __name__=='__main__':
    t=time.time(); out={}
    if part=='right':
        v=G['fire']; F=field(v); gl=Glove(js,raw,Hand(-1),'r'); gl.P,gl.N,gl.a,gl.b,gl.w,gl.bone,gl.pad=(x[::3] for x in (gl.P,gl.N,gl.a,gl.b,gl.w,gl.bone,gl.pad)); tp=np.array((-.001,-.041,.0165 if n=='pistol' else .0145))
        at=[(-.007,-.052,-.067),(-.004,-.046,-.070)] if P_ else [(-.007,-.062,-.074),(-.004,-.056,-.076)]
        with Pool(3) as p: L=p.map(right,[(y,-.12,a,gl,F,tp) for y in (18,27,36) for a in at],1)
        L.sort(key=lambda x:x[0]); print([(round(float(x[0])),x[2]) for x in L]); gl=Glove(js,raw,Hand(-1),'r'); c,q,_=L[0]; q,c=fit(gl,F,*q,touch=T_,aim=[(3,tp,.3),(15,TH,.04)],steps=16,hard=1.5,way=WAY); q,c=fit(gl,F,*q,touch=T_,aim=[(3,tp,.3)],steps=16,hard=4.,way=WAY,stay=(.006,6.,15.)); W_,B,f,s=q; out['fire']=(W_,B,f,s); print('fire',round(c,1),depth(gl,F,*q),f.round().tolist(),s.round(),B[1].round(2),W_.round(3))
        f2=f.copy(); f2[:3]=(4,10,6); s2=s.copy(); s2[0]=10; q2,c=fit(gl,F,W_,B,f2,s2,free=[0],hand=False,touch=[(2,.001),(3,.001)],aim=[(3,np.array((-.016,-.024,.050 if n=='pistol' else .046)),.12)]); print('hold',round(c,1),depth(gl,F,*q2),q2[2][:3].round(),q2[3].round()); out['hold']=q2
    else:
        gl=Glove(js,raw,Hand(1),'l'); h=Hand(1); T=[(0,.0006)]+[(i*3+j,.001) for i in range(4) for j in (2,3)]+[(15,.001)]; best=None; v=dict(G[part]); jobs=[]
        if (n,part)==('rifle','fore'): jobs=[((a,.12,.9),(-.45,.88,.0),(9,62,10),(.006,-.034+dy,.268),[32,38,24]*4+[18,12,8]) for a in (-.45,-.7,-.95) for dy in (-.010,-.018)]
        elif (n,part)==('pistol','mag'): jobs=[((-.12,b,.96),(-.97,.05,-.1),(10,74,12),(.016,dy,-.066),[40,70,40]*4+[30,10,8]) for b in (.05,.28) for dy in (-.148,-.140)]
        t0=np.array(jobs[0][3]) if jobs else 0; F=Field(tr,sk.P,(t0 if jobs else np.array(v['W']))-.125,(t0 if jobs else np.array(v['W']))+.125,.0012,solid=part=='fore')
        def one(o):
            f,p,q0,at,fx=o; B=h.base(f,p); q=(hang(h,B,q0,at),B,fx,[0]*5); WL=(B[1].copy(),12.)
            A_=[(i*3+3,np.array((-.030,.002-.004*(i==3),.352-.023*i)),.3) for i in range(4)]+[(15,np.array((.031,.004,.300)),.3)] if part=='fore' else []
            for hd,st,k in ((.08,12,1.),(.3,12,.7),(1.2,12,.35),(4.,14,.15)): q,c=fit(gl,F,*q,touch=T,steps=st,hard=hd,way=WL,aim=[(b,p,w*k) for b,p,w in A_])
            return c,q
        globals()['one']=one
        with Pool(3) as p: L=p.map(_one,jobs,1)
        L.sort(key=lambda x:x[0]); print([round(float(x[0])) for x in L]); c,q=L[0]
        print(part,round(c,1),depth(gl,F,*q),q[2].round().tolist(),q[3].round()); out[part]=q
    H='holds.json'; a=json.load(open(H)) if os.path.exists(H) else {}; a.setdefault(n,{}).update({k:dict(W=np.round(a_,5).tolist(),f=np.round(B[1],5).tolist(),p=np.round(B[0],5).tolist(),flex=np.round(f,1).tolist(),spread=np.round(s,1).tolist()) for k,(a_,B,f,s) in out.items()}); json.dump(a,open(H,'w'),indent=0); print(n,part,round(time.time()-t,1),'s')
