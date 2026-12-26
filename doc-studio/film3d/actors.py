"""Players, a piglin and a boat as real boxes, with the game's own skins, and the tower in the sea."""
import numpy as np,cv2,math,sys
from pathlib import Path
import r3d as R3
from kit import clamp,lerp,out,DREAM,INTRO
HERE=Path(__file__).parent;PX=1.8/32;_c={}
def rot(ax,ay,az):
    a,b,g=ax,ay,az;ca,sa,cb,sb,cg,sg=math.cos(a),math.sin(a),math.cos(b),math.sin(b),math.cos(g),math.sin(g);return np.array([[cg,-sg,0],[sg,cg,0],[0,0,1.]])@np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]])@np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]])
def boxv(uv,size,off=(0,0,0),grow=0,sz=(64,64),mir=False):
    w,h,d=size;u,v=uv;x,y,z=[(s+grow)/2 for s in(w,d,h)];mx=-1 if mir else 1;e=.03
    R=[([(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)],(u+d,v+d,w,h),(0,-1,0)),([(1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)],(u+2*d+w,v+d,w,h),(0,1,0)),([(-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1)],(u,v+d,d,h),(-1,0,0)),([(1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)],(u+d+w,v+d,d,h),(1,0,0)),([(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],(u+d,v,w,d),(0,0,1)),([(-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)],(u+d+w,v,w,d),(0,0,-1))];o=[]
    for q,(a,b,c,f),n in R:
        P=[(off[0]+mx*X*x,off[1]+Y*y,off[2]+Z*z) for X,Y,Z in q];t=[((a+e)/sz[0],1-(b+f-e)/sz[1]),((a+c-e)/sz[0],1-(b+f-e)/sz[1]),((a+c-e)/sz[0],1-(b+e)/sz[1]),((a+e)/sz[0],1-(b+e)/sz[1])]
        for i in(0,1,2,0,2,3): o.append((*P[i],mx*n[0],n[1],n[2],*t[i],0,0))
    return np.float32(o)
def player(name,armor):
    k=('p',name,armor)
    if k in _c: return _c[k]
    p=INTRO/f'assets/skin/{name}.png';h=cv2.imread(str(p),-1).shape[0];old=h==32;aw=3 if name in('Dream','Sapnap','CaptainPuffy') else 4;sz=(64,h);A=[]
    J={'head':(0,0,24),'body':(0,0,12),'ra':(-4-aw/2,0,22),'la':(4+aw/2,0,22),'rl':(-2,0,12),'ll':(2,0,12)}
    A+=[(p,'head',boxv((0,0),(8,8,8),(0,0,4),0,sz)),(p,'head',boxv((32,0),(8,8,8),(0,0,4),1,sz)),(p,'body',boxv((16,16),(8,12,4),(0,0,6),0,sz)),(p,'ra',boxv((40,16),(aw,12,4),(0,0,-4),0,sz)),(p,'la',boxv((40,16) if old else (32,48),(aw,12,4),(0,0,-4),0,sz,old)),(p,'rl',boxv((0,16),(4,12,4),(0,0,-6),0,sz)),(p,'ll',boxv((0,16) if old else (16,48),(4,12,4),(0,0,-6),0,sz,old))]
    if not old: A+=[(p,'body',boxv((16,32),(8,12,4),(0,0,6),.5,sz)),(p,'ra',boxv((40,32),(aw,12,4),(0,0,-4),.5,sz)),(p,'la',boxv((48,48),(aw,12,4),(0,0,-4),.5,sz)),(p,'rl',boxv((0,32),(4,12,4),(0,0,-6),.5,sz)),(p,'ll',boxv((0,48),(4,12,4),(0,0,-6),.5,sz))]
    if armor:
        a1,a2=[INTRO/f'assets/mca/armor/iron_layer_{i}.png' for i in(1,2)];z=(64,32);A+=[(a1,'head',boxv((0,0),(8,8,8),(0,0,4),2,z)),(a1,'body',boxv((16,16),(8,12,4),(0,0,6),2,z)),(a2,'body',boxv((16,16),(8,12,4),(0,0,6),1,z))]
        for j,q in(('ra',0),('la',1)): A.append((a1,j,boxv((40,16),(4,12,4),(0,0,-4),2,z,q)))
        for j,q in(('rl',0),('ll',1)): A+=[(a2,j,boxv((0,16),(4,12,4),(0,0,-6),1-.12*q,z,q)),(a1,j,boxv((0,16),(4,12,4),(0,0,-6),2-.12*q,z,q))]
    _c[k]=(A,J);return _c[k]
_T={}
def tex(g,p):
    k=(id(g),str(p))
    if k not in _T:
        a=cv2.imread(str(p),-1);a=cv2.cvtColor(a,cv2.COLOR_BGR2BGRA) if a.shape[2]==3 else a;a=cv2.resize(a,None,fx=8,fy=8,interpolation=cv2.INTER_NEAREST) if a.shape[1]<=64 else a;t=g.x.texture((a.shape[1],a.shape[0]),4,np.ascontiguousarray(a[::-1]).tobytes(),internal_format=0x8C43);t.swizzle='BGRA';t.build_mipmaps();t.filter=(R3.mg.LINEAR_MIPMAP_LINEAR,R3.mg.NEAREST);_T[k]=t
    return _T[k]
def ramp(g):
    k=(id(g),'ramp')
    if k not in _T: a=np.zeros((1,256,4),np.float32);a[0,:,:3]=(np.linspace(0,1,256)*2.4)[:,None];_T[k]=g.tex(a.astype(np.float16),False,f2=True)
    return _T[k]
def emit(g,parts,sun,key,amb,scale,M,eye,sc,mirror):
    """parts: (texture path, verts n×10 already in world space)"""
    P=g.P;f=lambda k,v:P.__setitem__(k,v) if k in P else None;r=ramp(g);r.use(1);r.use(2);f('g0',tuple(key));f('g1',(0,0,0));f('asat',1.);f('hasT',1);f('cut',1);f('tint',(1,1,1));f('emit',(0,0,0));f('scale',(1,1));f('rough',.8);f('metal',0.);f('wet',0.);by={}
    for p,v in parts: by.setdefault(str(p),[]).append(v)
    for p,L in by.items():
        v=np.concatenate(L).astype(np.float32);l=np.clip(v[:,3:6]@np.float32(sun),0,1)*.75+amb*(.8+.2*v[:,5]);v[:,8]=np.clip(l/2.4,0.002,.998);v[:,9]=.5;b=g.x.buffer(v.tobytes());tex(g,p).use(0);a=g.x.vertex_array(P,[(b,'3f 3f 2f 2f','p','n','u','l')]);a.render();a.release();b.release()
def place(v,B,pos,k): o=v.copy();o[:,:3]=(v[:,:3]@B.T)*k+np.float32(pos);o[:,3:6]=v[:,3:6]@B.T;return o
def pose(name,pos,yaw,J_={},k=PX,tilt=(0,0),armor=False,axe=False):
    A,J=player(name,armor);R=rot(tilt[0],tilt[1],0);R=rot(0,0,yaw)@R;o=[]
    for p,j,v in A: a=J_.get(j,(0,0,0));q=v.copy();B=rot(*a);q[:,:3]=v[:,:3]@B.T.astype(np.float32)+np.float32(J[j]);q[:,3:6]=v[:,3:6]@B.T.astype(np.float32);o.append((p,place(q,R.astype(np.float32),pos,k)))
    return o
def drawer(L):
    def f(g,sc,M,eye,mirror):
        for kd,pos,yaw,size,tilt in L:
            if kd=='piglin':
                p=DREAM/'assets/mc/entity/piglin/piglin.png';B=rot(tilt,0,yaw).astype(np.float32);k=size/9;V=[boxv((0,0),(10,8,8)),boxv((31,1),(4,4,1),(0,-4.5,-2)),boxv((2,4),(1,2,1),(2.5,-4.5,-3)),boxv((2,0),(1,2,1),(-2.5,-4.5,-3))]
                for sx,u in((-1,51),(1,39)): e=boxv((u,6),(1,5,4),(0,0,-2.5));E_=rot(0,sx*-.52,0).astype(np.float32);e[:,:3]=e[:,:3]@E_.T+np.float32([sx*5.2,0,2.4]);e[:,3:6]=e[:,3:6]@E_.T;V.append(e)
                n=np.array(B@np.float32([.35,-.75,.55]));emit(g,[(p,place(v,B,pos,k)) for v in V],n/np.linalg.norm(n),tuple(np.array(sc.g0)*1.1),.32,k,M,eye,sc,mirror)
    return f
# ───────────── the jump
class Sea:
    """a tower in the water.  up, over the edge, a boat in mid-air, and down"""
    def __init__(s,sc): s.sc=sc;s.S=sc.q['S'];s.T=[(x['a'],x['o'].m,x['e']-x['a']) for x in s.S];s.T[0]=(sc.a,)+s.T[0][1:];s.top=34.;s.J=next((a for a,m,_ in s.T if m=='jump'),sc.a);s.C=next((a for a,m,_ in s.T if m=='craft'),s.J+1.6);s.Ld=next((a for a,m,_ in s.T if m=='land'),s.C+2.)+.35;s.has={m for _,m,_ in s.T};s.wl=.92
    def him(s,t):
        if 'jump' in s.has or 'tower' in s.has:
            if t<s.J: return np.array([.5,6.35,s.top])
        u=clamp((t-s.J)/(s.Ld-s.J));z=lerp(s.top+.6*math.sin(min(u*6,1)*math.pi)*(u<.17),s.wl,u**1.35);x=.5+lerp(0,3.6,out(u,2));y=6.35-lerp(0,3.4,out(u,2))
        if t>s.Ld: z=s.wl+.03+.045*math.sin((t-s.Ld)*2.6)*math.exp(-(t-s.Ld)*.25)-.45*math.exp(-(t-s.Ld)*3.5)*math.sin((t-s.Ld)*8)
        return np.array([x,y,z])
    def cam(s,t):
        h=s.him(t);from_=lambda m:next((a for a,k,_ in s.T if k==m),None);t0=s.T[0][0]
        def P(m,t):
            if m=='tower': u=t-t0;a=math.radians(-52+9*u);d=lerp(17,6.2,out(u/3.2,2));return h+np.array([math.sin(a)*d,-math.cos(a)*d,lerp(9.,1.6,out(u/3.0,2))]),h+np.array([0,0,.9]),0.
            if m=='jump': return h+np.array([-1.3,-3.9,5.2]),h+np.array([.35,.2,-.1]),7*math.sin((t-s.J)*2.2)
            if m=='craft': return h+np.array([.85,-4.6,.6]),h+np.array([1.5,0,.95]),-4.
            u=t-s.Ld;a=math.radians(28+7*u);d=lerp(10,5.4,out(u/2.5,2));return np.array([h[0]+math.sin(a)*d,h[1]-math.cos(a)*d,s.wl+lerp(3.2,1.7,out(u/2.5))]),h+np.array([0,0,.5]),0.
        M=[(a if i else -1e9,m) for i,(a,m,_) in enumerate(s.T)];e,p,r=P(M[0][1],t)
        for a,m in M[1:]:
            q=clamp((t-a+.25)/.7);w=q*q*(3-2*q)
            if w>0: e2,p2,r2=P(m,t);e,p,r=e+(e2-e)*w,p+(p2-p)*w,r+(r2-r)*w
        return e,p,r
    def parts(s,t):
        h=s.him(t);w=t*13;o=[];fall=s.J<t<s.Ld;boat=t>s.C+1.15
        if fall: j=dict(ra=(2.6+.4*math.sin(w),0,-.3),la=(2.6-.4*math.sin(w),0,.3),rl=(.7*math.sin(w),0,0),ll=(-.7*math.sin(w),0,0));o+=pose('Dream',h,math.radians(18)+.5*math.sin(t*1.7),j,tilt=(.35*math.sin(t*2),.1))
        elif t>=s.Ld: o+=pose('Dream',h+np.array([0,.1,-.42]),math.radians(28),dict(rl=(-1.45,0,.12),ll=(-1.45,0,-.12),ra=(-.5,0,0),la=(-.5,0,0)))
        else: q=max(0,t-s.T[0][0]);o+=pose('Dream',h,math.radians(-30)+.6*math.sin(t*.9),dict(head=(.25*math.sin(t*1.3),0,.4*math.sin(t*.8)),ra=(.15*math.sin(t*2),0,0),la=(-.15*math.sin(t*2),0,0)))
        if t<s.J+1.2:
            for i,(n,a,b) in enumerate((('Sapnap',(-.75,6.5),-1.57),('GeorgeNotFound',(1.75,6.5),1.57),('BadBoyHalo',(.5,5.3),0))): z=s.top-9+2.2*(t-s.T[0][0])*.55-i*1.5;c=t*7+i;o+=pose(n,np.array([*a,z]),b,dict(ra=(2.7+.35*math.sin(c),0,0),la=(2.7-.35*math.sin(c),0,0),rl=(.5*math.sin(c),0,0),ll=(-.5*math.sin(c),0,0)),armor=True)
        if boat:
            p=DREAM/'assets/mc/block/oak_planks.png';b=h+np.array([0,0,-.12 if t>=s.Ld else -.62]);a=rot(0,0,math.radians(28));u=out((t-s.C-1.15)/.25) if t<s.Ld else 1
            for c,z in(((0,0,.23),(1.4,.10,2.3)),((-.72,0,.28),(.13,.62,2.4)),((.72,0,.28),(.13,.62,2.4)),((0,-1.18,.28),(1.4,.62,.13)),((0,1.18,.28),(1.4,.62,.13)),((0,.25,.34),(1.35,.08,.35))): v=boxv((0,0),(1,1,1),sz=(2,2));v[:,:3]=v[:,:3]*np.float32([z[0],z[2],z[1]])+np.float32(c);v[:,6:8]=(v[:,6:8]*2)%1;o.append((p,place(v,a.astype(np.float32),b,u)))
        if t>s.Ld:                                                      # splash
            u=t-s.Ld;r=np.random.default_rng(3);p=DREAM/'assets/mc/block/snow.png'
            if u<1.5:
                for i in range(60):
                    a,v,z0=r.uniform(0,6.3),r.uniform(1.4,4.4),r.uniform(3,7.5);z=s.wl+z0*u-9.8*u*u*.7;k=r.uniform(.07,.17)
                    if z>s.wl-.1: b=boxv((0,0),(1,1,1),sz=(4,4))*1.;o.append((p,place(b,rot(a+u*5,u*4,a).astype(np.float32),(h[0]+math.cos(a)*v*u,h[1]+math.sin(a)*v*u,z),k)))
        return o
    def frame(s,t,V,e,f,V1):
        if s.J<t<s.Ld: V1=V+(V1-V)*.05                                  # he falls together with the camera: the blur of the fall belongs to the world behind him, and that is far away
        g=s.sc.g;room=s.sc.room;o=s.parts(t);sun=np.float32([.62,-.40,.68]);sun/=np.linalg.norm(sun);sky=room.meta['sky'][1]
        def act(g,sc,M,eye,mirror): emit(g,o,sun,(1.9,1.72,1.45),.55,1,M,eye,sc,mirror)
        I=[]
        if s.C+.1<t<s.Ld and 'craft' in s.has: I=s.grid(t,V)
        sc=R3.Scene(room,(V,e),I,(1.,1.,1.),(1.,1.,1.),(tuple(sky),46.,.80),.80,f,16.,.0,act);return R3.render(g,sc,V1)
    def grid(s,t,V):
        """the crafting table's window hangs beside him while he falls"""
        import shots as O
        g=s.sc.g;T=clamp((t-s.C-.1)/.25);n=int(clamp((t-s.C-.35)/.8)*5+.01);done=t>s.C+1.15;k=(id(g),'grid',n,done)
        if k not in _T:
            a=cv2.resize(O.arr('mc/gui/container/crafting_table.png')[:76,:176],(1056,456),interpolation=cv2.INTER_NEAREST).copy();pl=cv2.resize(O.arr('mc/block/oak_planks.png')[:16,:16],(84,84),interpolation=cv2.INTER_NEAREST)
            for u,v in((30,17),(66,17),(30,35),(48,35),(66,35))[:n]: a[v*6+6:v*6+90,u*6+6:u*6+90]=pl
            if done: b=cv2.resize(O.arr('mc/item/oak_boat.png'),(96,96),interpolation=cv2.INTER_NEAREST);q=b[...,3:]>0;r=a[210:306,744:840];r[:]=np.where(q,b,r)
            a[...,3]=255;t_=g.x.texture((1056,456),4,np.ascontiguousarray(a).tobytes(),internal_format=0x8C43);t_.swizzle='BGRA';t_.build_mipmaps();t_.filter=(R3.mg.LINEAR_MIPMAP_LINEAR,R3.mg.LINEAR);_T[k]=t_
        R=V[:3,:3];h=s.him(t);w=2.7*out(T,4);return [dict(tex=_T[k],o=h+np.array([2.45,-.2,1.0]),x=(R[0]*.94+R[2]*-.34)*w/2,y=R[1]*w*76/176/2,kind=2,gain=1.0,a=T)]
