"""the players: own skins painted here, limbs that bend, faces that act"""
import numpy as np,math;from PIL import Image,ImageDraw
PX=1.8/32
def rx(a): c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def skin(k):
    if k[0]=='z':
        from pics import MC
        S=np.asarray(Image.open(MC/'entity/zombie/zombie.png').convert('RGBA')).copy();S[48:64,32:48]=S[16:32,40:56];S[48:64,16:32]=S[16:32,0:16];S[0:16,32:64]=0;S[32:48]=0;S[48:64,0:16]=0;S[48:64,48:64]=0
        if k[1] in 'ie':                                                        # iron over it, in the second layer
            q=np.random.default_rng(ord(k[-1]));c=(128,132,142) if k[1]=='i' else (112,84,176)
            def f(x,y,w,h,d=0): S[y:y+h,x:x+w,:3]=np.clip(np.array(c)-d+q.normal(0,5,(h,w,1))+np.linspace(10,-16,h)[:,None,None],0,255);S[y:y+h,x:x+w,3]=255
            f(40,0,8,8);f(32,8,32,5);f(40,12,8,1,40);f(43,9,2,4,18);f(32,13,8,2,30);f(48,13,16,2,30)
            f(16,32,24,4);f(16,36,24,10);f(20,36,8,1,60);f(23,37,2,9,14);f(16,45,24,1,50);f(20,40,8,1,24);f(20,43,8,1,24);f(20,37,1,8,34);f(27,37,1,8,34);f(40,8,8,1,-26);f(40,11,8,1,34);f(32,12,8,1,34);f(48,12,16,1,34);f(40,32,16,16);f(40,41,16,1,40);S[42:48,40:56]=0;f(48,48,16,10);f(48,57,16,1,40)
        return S
    r=np.random.default_rng(dict(eli=3,noah=8,it=5)[k]);S=np.zeros((64,64,4),np.uint8)
    def f(x,y,w,h,c,n=9,g=0):                                                   # a patch with the small unevenness painted skins have
        c=np.array(c,float);a=c+r.normal(0,n,(h,w,1))+np.linspace(g,-g,h)[:,None,None];S[y:y+h,x:x+w,:3]=np.clip(a,0,255);S[y:y+h,x:x+w,3]=255
    def box(u,v,w,h,d,c,n=9,g=0): f(u,v+d,2*(w+d),h,c,n,g);f(u+d,v,2*w,d,c,n)
    if k=='it':
        for q in((0,0,8,8,8),(16,16,8,12,4),(40,16,4,12,4),(32,48,4,12,4),(0,16,4,12,4),(16,48,4,12,4)): box(*q,(13,14,18),2)
        return S
    P=dict(eli=dict(sk=(226,178,142),hair=(92,58,34),top=(58,104,84),top2=(44,80,66),leg=(52,58,78),shoe=(206,204,198),in_=(214,210,200)),noah=dict(sk=(232,190,158),hair=(196,156,88),top=(176,112,44),top2=(136,82,30),leg=(46,42,44),shoe=(70,48,34),in_=(46,48,56)))[k];h=P['hair']
    box(0,0,8,8,8,P['sk'],4);f(0,8,32,2,h,8);f(8,0,8,8,h,9);f(0,8,8,5 if k=='eli' else 4,h,8);f(16,8,8,5 if k=='eli' else 4,h,8);f(24,8,8,7,h,8);f(8,8,8,1,h,8)
    for x,n in(((8,2),(9,1),(14,1),(15,3)) if k=='eli' else ((8,3),(12,1),(13,1),(15,2))): f(x,8,1,n,h,7)
    box(16,16,8,12,4,P['top'],7,8);f(20,20,8,12,P['top'],7,8);f(23,20,2,3,P['in_'],4);f(16,30,24,2,P['top2'],6)
    if k=='eli': f(21,21,1,4,(226,222,212),4);f(26,21,1,4,(226,222,212),4);f(22,26,4,3,P['top2'],5)
    else: f(23,20,2,12,P['in_'],5);f(22,20,1,12,P['top2'],5);f(25,20,1,12,P['top2'],5)
    for u,v in((40,16),(32,48)): box(u,v,4,12,4,P['top'],7,8);f(u,v+4+9,16,1,P['top2'],5);f(u,v+4+10,16,2,P['sk'],4);f(u+8,v,4,4,P['sk'],4)
    for u,v in((0,16),(16,48)): box(u,v,4,12,4,P['leg'],6,6);f(u,v+4+10,16,2,P['shoe'],5);f(u+8,v,4,4,P['shoe'],5)
    # second layer: hair with volume; a hood lying on the back
    box(32,0,8,8,8,(0,0,0));S[0:16,32:64,3]=0;f(40,0,8,8,h,10);f(32,8,8,4,h,9);f(48,8,8,4,h,9);f(56,8,8,6,h,9);f(40,8,8,1,h,9)
    for x,n in(((40,3),(41,2),(42,2),(46,2),(47,4)) if k=='eli' else ((40,2),(43,2),(44,2),(45,2),(47,3))): f(x,8,1,n,h,8)
    if k=='eli': f(32,36,8,3,P['top2'],6)
    return S
SK=dict(eli=(226,178,142),noah=(232,190,158),it=(13,14,18));HR=dict(eli=(70,44,26),noah=(128,94,48),it=(13,14,18));IR=dict(eli=(70,128,96),noah=(74,110,158),it=(255,255,255))
def face(k,S,look=(0,0),lid=0.,brow=0.,tilt=0.,mouth=0.,wide=0.,glow=0.,z=20):
    """the front of the head, z dots to a skin pixel; the last channel is light of its own"""
    f=np.repeat(np.repeat(S[8:16,8:16],z,0),z,1).copy();f[...,3]=0;i=Image.fromarray(f);d=ImageDraw.Draw(i);sk=tuple(int(v) for v in S[13,11,:3]);R=lambda x0,y0,x1,y1,c:d.rectangle((round(x0*z),round(y0*z),round(x1*z)-1,round(y1*z)-1),fill=(*c,0)) if x1*z-x0*z>=1 and y1*z-y0*z>=1 else None
    if k[0]=='z': return np.asarray(i)
    if k=='it':
        o=(1-lid)
        for x in(1,5): 
            if o>.02: d.rectangle((round(x*z),round((4.9-1.0*o)*z),round((x+2)*z)-1,round((4.9+.55*o)*z)-1),fill=(255,250,240,int(255*glow)))
        return np.asarray(i)
    for x,sd in((1,-1),(5,1)):
        R(x,4,x+2,5.6,(238,236,230));px=x+.5+.5*look[0];py=4.0-.25*look[1];R(px,py+.05,px+1,min(5.6,py+1.55),IR[k]);R(px+.25,py+.35,px+.75,min(5.6,py+1.2),(16,14,16));R(px+.58,py+.2,px+.86,py+.5,(255,255,255));R(x,4,x+2,4.16,tuple(int(v*.55) for v in sk))
        l=1.6*lid
        if lid>.02: R(x,4,x+2,4+l,tuple(int(v*.88) for v in sk));R(x,4+l-.14,x+2,4+l,tuple(int(v*.42) for v in sk))
        y=3.15-.55*brow;t=tilt*sd;d.polygon([((x-.15)*z,(y+t*.45)*z),((x+2.15)*z,(y-t*.45)*z),((x+2.15)*z,(y-t*.45+.55)*z),((x-.15)*z,(y+t*.45+.55)*z)],fill=(*HR[k],0))
    w=1.15+.45*wide-.20*mouth;h=.16+1.05*mouth;R(4-w,6.55,4+w,6.55+h,(58,22,22))
    if mouth>.25: R(4-w*.8,6.55,4+w*.8,6.55+.2,(232,226,216))
    if mouth>.45: R(4-w*.6,6.55+h-.28,4+w*.6,6.55+h,(168,72,68))
    R(4-w,6.55+h,4+w,6.55+h+.12,tuple(int(v*.80) for v in sk));return np.asarray(i)
class Limb:
    def __init__(s,uv,size,grow=0.,n=14,up=False):
        w,h,d=size;u,v=uv;x,y=w/2+grow/2,d/2+grow/2;P=[];N=[];T=[];g=grow/2;zs=[(-g+(h+grow)*i/n) for i in range(n+1)]
        if not up: zs=[a-h for a in zs]
        def q(a,b,c,e,nn,ua,ub,va,vb):
            for i,(o,uu,vv) in zip((0,1,2,0,2,3),[(a,ua,vb),(b,ub,vb),(c,ub,va),(a,ua,vb),(c,ub,va),(e,ua,va)]): P.append(o);N.append(nn);T.append((uu/64,vv/64))
        E=.02
        for a,b,nn,ua in(((-x,-y),(x,-y),(0,-1,0),u+d),((x,-y),(x,y),(1,0,0),u+d+w),((x,y),(-x,y),(0,1,0),u+2*d+w),((-x,y),(-x,-y),(-1,0,0),u)):
            ww=w if nn[1] else d
            for i in range(n): q((*a,zs[i]),(*b,zs[i]),(*b,zs[i+1]),(*a,zs[i+1]),nn,ua+E,ua+ww-E,v+d+h*(1-(i+1)/n)+E,v+d+h*(1-i/n)-E)
        q((-x,-y,zs[-1]),(x,-y,zs[-1]),(x,y,zs[-1]),(-x,y,zs[-1]),(0,0,1),u+d+E,u+d+w-E,v+E,v+d-E);q((-x,y,zs[0]),(x,y,zs[0]),(x,-y,zs[0]),(-x,-y,zs[0]),(0,0,-1),u+d+w+E,u+d+2*w-E,v+E,v+d-E)
        s.P,s.N,s.T=np.array(P),np.array(N,float),np.array(T);s.h=h;s.up=up
    def bend(s,a,at=.5,soft=.13):
        """bends the part at its middle; a: angle forwards"""
        if abs(a)<1e-3: return s.P,s.N
        z0=s.h*at if s.up else -s.h*at;t=((s.P[:,2]-z0) if s.up else (z0-s.P[:,2]))/s.h;k=np.clip(t/(2*soft)+.5,0,1);k=k*k*(3-2*k)*a;c,n=np.cos(k),np.sin(k);p=s.P.copy();y,z=p[:,1],p[:,2]-z0;p[:,1]=y*c-z*n;p[:,2]=y*n+z*c+z0;m=s.N.copy();m[:,1],m[:,2]=s.N[:,1]*c-s.N[:,2]*n,s.N[:,1]*n+s.N[:,2]*c;return p,m
class Actor:
    """faces −y. pose keys: pos, yaw, hip(lift px), lean, sway, twist, head(pitch,yaw,roll), ra la(swing forward, out, twist, elbow), rl ll(swing, out, knee), look lid brow tilt mouth wide glow"""
    def __init__(s,k):
        s.k=k;s.S=skin(k);g=.55;s.L=dict(head=[Limb((0,0),(8,8,8),0,1,True)],body=[Limb((16,16),(8,12,4),0,10,True)],ra=[Limb((40,16),(4,12,4))],la=[Limb((32,48),(4,12,4))],rl=[Limb((0,16),(4,12,4))],ll=[Limb((16,48),(4,12,4))])
        if k!='it': s.L['head'].append(Limb((32,0),(8,8,8),1.,1,True));s.L['body'].append(Limb((16,32),(8,12,4),g,10,True))
    def build(s,p):
        """→ vertices (pos3, normal3, uv2, kind) in the world; and where hands and eyes are"""
        G=lambda k,d:p.get(k,d);R0=rz(G('yaw',0));O=np.array(G('pos',(0,0,0)),float);out=[];hip=np.array([0,0,(12+G('hip',0.))*PX]);TR=R0@rz(G('twist',0)*.35);TB=R0@rz(G('twist',0))@ry(G('sway',0))@rx(G('lean',0));base=O+R0@hip;s.at={}
        def add(P,N,T,M,o,kd=0.): out.append(np.hstack([(P*PX)@M.T+o,N@M.T,T,np.full((len(P),1),kd)]))
        bb=G('bend',0.)
        for L in s.L['body']: P,N=L.bend(-bb,.5,.3);add(P,N,L.T,TB,base)
        kc=np.array([0,0,12.]);z0=6;y,z=0,12-z0;kc=np.array([0,-(z*math.sin(-bb)),z*math.cos(bb)+z0]);TS=TB@rx(-bb);neck=base+TB@(kc*PX);h=G('head',(0,0,0));TH=TS@rz(h[1])@rx(h[0])@ry(h[2])
        for i,L in enumerate(s.L['head']):
            m=~((i==0)&(np.abs(L.N[:,1]+1)<1e-6)) if i==0 else np.ones(len(L.P),bool);add(L.P[m],L.N[m],L.T[m],TH,neck)
        q=np.array([(-4,-4.0,0),(4,-4.0,0),(4,-4.0,8),(-4,-4.0,0),(4,-4.0,8),(-4,-4.0,8)],float);add(q,np.tile((0,-1.,0),(6,1)),np.array([(0,1),(1,1),(1,0),(0,1),(1,0),(0,0)],float),TH,neck,1.);s.at['eye']=neck+TH@(np.array([0,-4.4,3.6])*PX);s.at['head']=neck+TH@(np.array([0,0,4.])*PX);s.at['TH']=TH
        for k,x in(('ra',-6),('la',6)):
            a=G(k,(0,0,0,0));sg=-1 if k=='ra' else 1;J=neck+TS@(np.array([x,0,-2.])*PX);M=TS@rx(-a[0])@ry(-sg*a[1])@rz(sg*a[2])
            for L in s.L[k]: P,N=L.bend(-a[3]);P=P+np.array([0,0,2.]);add(P,N,L.T,M,J)
            e=a[3];hy,hz=-(-4.5)*0-(4.5*math.sin(e)),-(6+4.5*math.cos(e))+2;s.at[k]=J+M@(np.array([0,hy,hz])*PX);s.at['M'+k]=M@rx(-e)
        for k,x in(('rl',-2),('ll',2)):
            a=G(k,(0,0,0));sg=-1 if k=='rl' else 1;M=TR@rx(-a[0])@ry(-sg*a[1])
            for L in s.L[k]: P,N=L.bend(a[2]);add(P*np.array([.996,.996,1]),N,L.T,M,base+TR@(np.array([x,0,0])*PX))
        return np.concatenate(out).astype('f4')
def walk(ph,amp=.55,arm=.45):
    """legs, arms and the rise of the hip for a step at phase ph; the lower foot stays on the floor"""
    s,c=math.sin(ph),math.cos(ph);k=lambda q:max(0.,math.sin(q+1.9))**1.5*.9;rl,ll=(amp*s,.0,k(ph)),(-amp*s,.0,k(ph+math.pi));low=max(6*math.cos(a[0])+6*math.cos(a[0]-a[2]) for a in(rl,ll));return dict(rl=rl,ll=ll,ra=(-arm*s,.06,0,.25+.15*max(0,-s)),la=(arm*s,.06,0,.25+.15*max(0,s)),hip=low-12.,twist=.10*s,sway=.02*c)
