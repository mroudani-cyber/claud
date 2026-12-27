"""part 7: the recordings nobody opened"""
import math,json,numpy as np;from cues import *;import paper as P;from kit import *;from datetime import datetime as D
VID=[l.split() for l in (P.H/'assets/yt/ids.txt').read_text().splitlines()];ALL=[v[0] for v in VID][:120];NV=sorted([v for v in VID if v[1]=='navy208'],key=lambda v:v[2]);g1,g2,g3,g4=(S(f'g{k}') for k in range(1,5));GX,NX,LX_=70.,120.,160.;GW,GH=35,19;CE=.36;PUB=at('g1','hidden')
RED1=(9,17);rng=np.random.default_rng(3);ORD=rng.permutation(GW*GH)
def face(c):
    """a plain player's head, eight by eight"""
    m=["hhhhhhhh","hhhhhhhh","hsssssSh","ssssssss","swbssbws","sssnnsss","ssmmmmss","ssmmmmss"];k=dict(h=.30,s=.80,S=.74,w=1.,b=.22,n=.58,m=.40);return np.array([[k[q] for q in r] for r in m])[...,None]*np.array(c)
def setup(v,ids):
    T=v.tex;L=P.label;thread(v)
    for i in ALL: T('w'+i,P.printed(P.thumb(i),360))
    T('raw',P.tear(P.printed(P.thumb('cZJJOsgrEYg'),1300),601,8,11));T('film',P.tear(P.printed(P.thumb(ids['mbfilm']),1300),602,8,11))
    T('l0',L('Matchbox Round 3','special-elite-400',60,sub=('13,558 views','anton-400',120,P.INK),seed=603));T('l1',L('the Wifies film','special-elite-400',60,sub=('9 million views','anton-400',120,P.INK),seed=604));T('l665',L('1 of 665','anton-400',120,seed=605))
    def grid(sel,c):
        a=np.zeros((GH*30,GW*30,4),np.float32);f=np.kron(face(c),np.ones((3,3,1)))
        for q in sel: y,x=divmod(int(q),GW);a[y*30+3:y*30+27,x*30+3:x*30+27,:3]=f*rng.uniform(.80,1.);a[y*30+3:y*30+27,x*30+3:x*30+27,3]=255
        return P.Image.fromarray(np.clip(a,0,255).astype(np.uint8)).resize((GW*60,GH*60),0)
    one=RED1[0]*GW+RED1[1];oth=[q for q in ORD if q!=one]
    for k in range(12): T(f'g{k}',grid(oth[k::12],(196,190,176)))
    T('gone',grid([one],(255,70,56)));T('gw',grid([one],(240,232,214)))
    T('nf',P.tear(P.printed(P.thumb('YhFHoat4PCY'),1300),606,8,11));T('l2',L('the Wifies film about Navy','special-elite-400',60,sub=('6 million views','anton-400',120,P.INK),seed=607))
    for k,q in enumerate(NV): d=D.fromisoformat(q[2]);T(f'n{k}',P.tear(P.printed(P.thumb(q[0]),900),610+k,7,10));T(f'd{k}',L(d.strftime('%B ')+str(d.day)+d.strftime(', %Y'),'oswald-600',64,seed=630+k))
    T('last',L('December 11, 2026','oswald-700',90,seed=650));T('v850',L('850 views','anton-400',130,seed=651));T('who',L('navy208, every upload since the film' if 0 else 'navy208','special-elite-400',80,seed=652))
def P_(k): return (LX_+k*2.7,(.55,-.75,.25,-.35,.8)[k%5],-1.2*(k%3))
Q=len(NV)-1;px,py,pz=P_(Q)
K=[(0,0,0,0,7.,.5,0,.01),(g1-.8,g1+2.6,0,0,11.5,-.3,0,0),(g2-.75,g2+.5,GX-3.4,.1,7.2,.3,0,0),(at('g2','film')-.7,at('g2','film')+.3,GX+.0,.0,10.4,-.2,0,.004),(at('g2',"That's")-.45,at('g2',"That's")+.4,GX+30-6.3+.36*17.5,-.0,2.9,0,0,0),(at('g2','one')+.15,at('g2','sixty')+.2,GX+30,0,10.6,.2,0,.0),
   (g3-.55,g3+.6,NX,.55,7.4,.3,0,0),(at('g3','Almost')-.5,at('g3','nobody')+.4,NX,.2,10.5,-.2,0,.004),(g4-.6,g4+.5,LX_+1.,.0,7.2,.3,0,0),(g4-.1,at('g4','newest')+1.1,px-.2,py+.0,6.4,0,0,0),(at('g4','When')-.3,at('g4','eight')+.4,px+.2,py-.35,5.0,.15,0,.005)]
def heads(o,x,y,w,t,off=None,red=0.,z=0.):
    for k in range(12):
        a=1. if off is None else 1-sm(off+k*.09,off+k*.09+.2,t);o.append(dict(k=f'g{k}',x=x,y=y,z=z,w=w,a=a*(.35+.35*(k%3)/2),o=1))
    o.append(dict(k='gone' if red else 'gw',x=x,y=y,z=z+.01,w=w,o=2,g=1.1))
def scene(t):
    x,y,z,dx,dy,ro=path(K,t);w=lambda s,f,a:a*math.sin(t*f+s);cam=((x+dx*1.6+w(1,.7,.05),y+dy+w(2,.6,.04),z),(x,y,0),42,ro+w(5,.4,.003),z,26.);o=[]
    if t<g2+.4:
        for j,i in enumerate(ALL):
            r,c=divmod(j,15);xx,yy=(c-7)*1.62,(3.5-r)*.98;d=math.hypot(xx,yy*1.4);l=sm(PUB-.15+d*.05,PUB+.35+d*.05,t);o.append(dict(k='w'+i,x=xx,y=yy,z=-.6*((j*7)%5)/5,w=1.5,g=lp(.07,1.,l)))
    if g2-1.<t<at('g2',"That's")+.6:
        drop(o,t,at('g2','original')-.4,'raw',GX-3.4,.6,0,4.8,-1.5);drop(o,t,at('g2','thirteen')-.1,'l0',GX-3.4,-1.75,.4,2.8,1.2);drop(o,t,at('g2','film')-.15,'film',GX+3.4,.6,0,4.8,1.5);drop(o,t,at('g2','nine')-.1,'l1',GX+3.4,-1.75,.4,3.,-1.2)
    if at('g2',"That's")-1.<t<g3+.4: heads(o,GX+30,0,12.6,t,None,1.);drop(o,t,at('g2','six')-.1,'l665',GX+30+2.6,-1.25,.6,2.7,-2.)
    if g3-1.<t<g4+.3:
        heads(o,NX,0,17.,t,at('g3','Almost')-.55,0,-3.2);f=1.;drop(o,t,at('g3','film')-.3,'nf',NX,1.25,0,4.4,-1.2);drop(o,t,at('g3','six')-.1,'l2',NX,-.95,.4,3.1,1.)
    if t>g4-1.:
        for k in range(Q+1):
            if abs(k*2.7+LX_-x)>13: continue
            xx,yy,zz=P_(k);l=1. if k==Q and t>at('g4','newest')-.2 else .32+.68*math.exp(-((xx-x)/2.6)**2);l=l if k==Q or t<at('g4','newest') else l*(1-.6*sm(at('g4','newest'),at('g4','newest')+.8,t));o.append(dict(k=f'n{k}',x=xx,y=yy,z=zz,w=3.0 if k<Q else 3.6,r=(-2,1.5,-1,2.2,-1.6)[k%5]+.5*math.sin(t*.8+k),g=l))
            if k<Q: o.append(dict(k=f'd{k}',x=xx,y=yy-1.05,z=zz+.2,w=1.55,r=(1,-1.5,1.2)[k%3],g=l))
        o.append(dict(k='who',x=LX_-.9,y=1.95,z=.3,w=1.5,r=-2.));drop(o,t,at('g4','December')-.1,'last',px-.35,py-1.25,pz+.3,2.1,-1.2);drop(o,t,at('g4','eight')-.1,'v850',px+1.75,py+.85,pz+.5,1.7,2.)
    return cam,o
