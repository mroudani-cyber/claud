"""the narrator at the table: four rooms to choose from.   studio.py OUTDIR"""
import numpy as np,math,random,sys,time,gl,world as W,cast3d as C,pics;from PIL import Image
B=W.box;WOOD=(.75,.75,.75)
def table():
    """table, broadcast microphone on its arm, a cup, papers"""
    T=.93;o=[];R=lambda z:C.rz(z);n=20
    for i in range(-3,3): o.append(B((i*.5+.25,-.62,T-.04),(.25,.38,.04),(.55,.48,.42),tex='dark_oak_planks'))
    o+=[B((0,-.98,T-.13),(1.5,.02,.13),(.4,.35,.3),tex='dark_oak_planks')]
    dk=(.012,.012,.014);md=(.05,.05,.055);m=np.array([.30,-.50,1.33]);A=C.rz(.42)@C.rx(-.18)                                 # the microphone lies towards the mouth
    for a in range(4): Q=A@C.ry(a*math.pi/8);o.append(B(m,(.052,.085,.052*.42),dk,Q));o.append(B(m+A@np.array([0,.098,0]),(.047,.018,.047*.42),md,Q));o.append(B(m-A@np.array([0,.03,0]),(.0535,.006,.0535*.42),(.35,.33,.3),Q))
    def bar(p,q,w,c): p,q=np.array(p,float),np.array(q,float);d=q-p;l=np.linalg.norm(d);d/=l;u=np.cross(d,[0,1,0]);u/=np.linalg.norm(u);v=np.cross(d,u);o.append(B((p+q)/2,(w,w,l/2),c,np.stack([u,v,d],1)))
    j=m+np.array([.03,-.02,-.06]);k=np.array([.62,-.5,1.06]);e=np.array([.98,-.5,T]);z=np.array([.86,-.5,1.32]);bar(j,(.42,-.52,1.24),.01,md);bar((.42,-.52,1.24),z,.013,dk);bar(z,e,.013,dk);bar((.42,-.52,1.215),z-np.array([0,0,.03]),.005,md);o.append(B(z,(.022,.022,.022),md));o.append(B(e,(.05,.05,.02),dk))
    for a in range(4): o.append(B((-.72,-.6,T+.06),(.055,.055*.42,.06),(.30,.055,.035),C.rz(a*math.pi/4)))
    o+=[B((-.36,-.72,T+.004),(.13,.17,.004),(.30,.27,.22),C.rz(.2)),B((-.33,-.70,T+.011),(.13,.17,.003),(.36,.33,.27),C.rz(-.06))];return o
def room(k):
    """→ blocks, own light (quads), lamps, colours"""
    o=[];x=[];L=[];r=random.Random(7);q=dict(amb=(.075,.08,.10),ambg=(.05,.045,.045),fogc=(.012,.012,.016),fog=(.02,1.4,0.,1.),dens=.012,sky=dict(top=(.002,.002,.003),hor=(.002,.002,.003)),rim=(.35,.45,.7))
    key=dict(p=(-2.5,-1.75,2.55),at=(0,0,1.5),c=(2.5,2.05,1.6),cone=(20,9),fall=.05,near=.5,far=20);edge=dict(p=(1.7,1.75,2.7),at=(0,0,1.4),c=(3.2,4.4,7.),cone=(38,22),fall=.12,near=.3,far=20,shaft=.10)
    v=np.zeros((16,3,7),'u1')
    if k=='library':
        t='bookshelf' if (W.MC/'block/bookshelf.png').exists() else 'oak_planks';W.B[30]=('oak_planks',t,'oak_planks')
        for a in range(16):
            for z in range(7): v[a,1,z]=16 if a%4==0 or z in(0,6) else 30
        o.append(W.mesh(v,(-8,2.2,-.6)));edge['c']=(4.6,2.9,1.5)
        for a in(-2.05,2.05): o.append(B((a,3.05,2.62),(.09,.09,.13),(1,.62,.28)));x+=gl.quad((a,2.94,2.62),(.09,0,0),(0,0,.13),col=(5,2.7,1,1));x+=gl.quad((a,2.9,2.62),(.75,0,0),(0,0,.75),col=(1.1,.55,.2,1),l=3);L.append(dict(p=(a,2.62,2.62),at=(a,3.6,2.1),c=(.85,.45,.18),cone=(180,179),fall=1.))
        q.update(rim=(.7,.4,.2),fogc=(.02,.013,.009))
    if k=='map':
        for a in range(16):
            for z in range(7): v[a,1,z]=22 if a in(3,12) else 16
        o.append(W.mesh(v,(-8,2.2,-.6)));x+=gl.quad((0,3.12,2.),(2.5,0,0),(0,0,1.36),(0,.24,1,.784),(.42,.46,.5,1),1);o.append(B((0,3.16,2.),(2.58,.03,1.44),(.02,.018,.016)));L.append(dict(p=(0,2.2,2.2),at=(0,3,2.),c=(.5,.6,.8),cone=(180,179),fall=.6));edge['c']=(5.,2.,1.4);q.update(rim=(.8,.3,.2))
    if k=='window':
        for a in range(16):
            for z in range(7): v[a,1,z]=16 if not(4<=a<=11 and 2<=z<=5) else 0
        o.append(W.mesh(v,(-8,2.2,-.6)))
        for a in range(-4,5): o.append(B((a,3.7,3.4),(.035,.05,2.),(.05,.035,.025)))
        for z in(1.4,2.4,3.4,4.4,5.4): o.append(B((0,3.7,z),(4,.05,.035),(.05,.035,.025)))
        f=np.zeros((60,44,28),'u1');f[...,0]=1
        for _ in range(42): W.spruce(f,r.randint(4,55),r.randint(6,40),1,r,r.randint(12,20),5)
        o.append(W.mesh(f,(-30,4,-3)));edge.update(p=(6,14,10),c=(3.6,5.2,8),cone=(20,14),fall=0,shaft=.55,near=3,far=40);q.update(sky=dict(top=(.006,.012,.03),hor=(.04,.07,.12),moon=(.35,1,.33),moonc=(.8,1,1.3),stars=.5),fogc=(.02,.034,.06),fog=(.03,1.7,0,1),dens=.013,rim=(.4,.65,1.1))
    if k=='black': edge.update(c=(6,6.6,8),shaft=.35,cone=(30,18));key.update(c=(2.7,2.25,1.8));q.update(amb=(.05,.055,.07),dens=.022,fogc=(0,0,0),rim=(.7,.85,1.2))
    return o,x,[key,edge]+L,q
POSE=dict(pos=(0,.16,-.02),yaw=0.,head=(-.02,.0,0),ra=(.34,.10,.42,1.05),la=(.42,.06,.55,.95),rl=(1.4,.1,1.4),ll=(1.4,.1,1.4),look=(0,.1),brow=.15,lean=.06)
def scene(k,q,pose=POSE,eye=(-.34,-2.85,1.62),at=(.10,0,1.45),fov=30,**u): o,x,L,z=q;return dict(eye=eye,at=at,fov=fov,static=['room_'+k,'table'],actors=dict(host=pose),lights=L,extra=x,focus=2.95,**{**z,**u})
def lens(sc,n,ap,i0=0):
    S=[]
    for i in range(n): a=i*2.39996+i0;q=ap*((i+.5)/n)**.5;S.append(dict(sc,lens=(q*math.cos(a),q*math.sin(a)),jx=(i*.618034)%1-.5,jy=(i*.414214)%1-.5,jit=i*.37))
    return S
if __name__=='__main__':
    s=gl.Stage(1280,720);R={}
    for k in('library','map','window','black'):
        R[k]=room(k);o=R[k][0]
        if o: s.static('room_'+k,np.concatenate(o))
        else: s.static('room_'+k,B((0,5,-30),(.1,.1,.1),(0,0,0)))
    s.static('table',np.concatenate(table()));s.blocks();s.actor(C.Actor('host'));s.ax[0]=s.pic(pics.chart(),True)
    for n,k in enumerate(R):
        t=time.time();x=s.expose(lens(scene(k,R[k],dict(POSE,mouth=.45,head=(-.02,(.12,-.1,.08,-.06)[n],0))),40,.05));Image.fromarray(gl.grade(x,seed=n,expo=1.15)).save(f'{sys.argv[1]}/room{n+1}_{k}.png');print(k,round(time.time()-t,1),flush=True)
