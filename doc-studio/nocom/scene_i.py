"""the same kind of base with people in it.  section h: the stores are carried away.  section i: TNT is placed, and it is seen"""
from stage import *
from stage import _h,_dir
from cues import *
import base as BB
SEC='h';F0=BB.F0
TNT=[(x,y,z) for y in(1,0) for z in range(F0,F0+3) for x in range(-7,8,1) if (x+y+z)%2==0 and z-F0<3-abs(x)*.22]
def setup():
    night=SEC=='i';start(exposure=.35 if not night else .55,top=(.10,.20,.52) if not night else (.03,.05,.13),bottom=(1.,.62,.40) if not night else (.12,.15,.28),mid=(.40,(.55,.55,.70)) if not night else (.45,(.07,.10,.21)),strength=1.,look='AgX - Punchy');K.material=BB.material
    c=dict(L=[]);L=build(lambda W:BB.build(True),(300,(.74,.60,.55) if not night else (.10,.14,.26),.45))
    lamps(L,60 if not night else 120,near=(-1,0,F0+1))
    S.light('SUN',(0,0,0),5. if not night else 1.1,(1,.74,.50) if not night else (.45,.60,1.),.012,to=(.62,.66,-.36) if not night else (.4,.7,-.6))
    if SEC=='h':
        c['a']=[Actor(n,(0,0,0),0) for n in('PlayerOne','Steve','PlayerTwo','Steve','PlayerOne')];m=[K.material('barrel',0),K.material('barrel',1)];c['b']=[]
        for i in range(5): V=[];o=K.S.mesh('bar',[tuple(q) for _,f,_ in S.DIR for q in f],[tuple(range(4*k,4*k+4)) for k in range(6)],[(0,0),(1,0),(1,1),(0,1)]*6,m,[1 if d[2] else 0 for d,_,_ in S.DIR]);c['b'].append(o)
        c['key']=S.light('AREA',(-3,-6,F0+5),420,(1,.80,.60),3,to=(0,3,F0+1))
    else:
        import castle;m=[S.mat('tnt'+s,S.B('tnt_'+s),fog=K.HAZE) for s in('side','top')];c['t']=[]
        for p in TNT: o=S.mesh('tnt',[tuple(q) for _,f,_ in S.DIR for q in f],[tuple(range(4*k,4*k+4)) for k in range(6)],[(0,0),(1,0),(1,1),(0,1)]*6,m,[1 if d[2] else 0 for d,_,_ in S.DIR]);c['t'].append(o)
        g=S.mat('edge',col=(1,.3,.1),emit=9,emitcol=(1,.32,.12));c['e']=[[S.box('e',s,l,g) for s,l in edges()] for _ in range(14)];c['f']=Actor('nc_FitMC',(0,0,0),0);c['g']=Actor('PlayerTwo',(0,0,0),0);c['key']=S.light('AREA',(3,-6,F0+4),380,(1,.70,.42),2,to=(0,1,F0+1))
    return c
def edges():
    a=.055;L=[]
    for i in(0,1):
        for j in(0,1): L+=[((1.02,a,a),(.5,i,j)),((a,1.02,a),(i,.5,j)),((a,a,1.02),(i,j,.5))]
    return L
def walk(a,t,p,yaw,f=1.25,s=0.,carry=False,st=.62):
    w=t*TAU*f+s;q=math.sin(w);k=lambda u:.10+.85*max(0,math.cos(u+.25))**1.4
    a.pose(pos=p,ground=1,yaw=yaw+.03*q,lean=.02 if not carry else -.05,bend=.05,sway=.03*math.cos(w),twist=.05*q,head=(.02+.02*math.cos(2*w),0,-.04*q+.12*math.sin(t*.7+s)),rl=(.06+st*q,0,0,k(w)),ll=(.06-st*q,0,0,k(w+PI)),
      ra=(-.45*q,.05,0,.30+.15*q) if not carry else (1.18,.05,-.12,.42),la=(.45*q,-.05,0,.30-.15*q) if not carry else (1.18,-.05,.12,.42),lid=blink(t,s),wide=.4,mouth=0)
def act_h(c,t):
    v=2.55
    for i,(a,b) in enumerate(zip(c['a'],c['b'])):                            # out of the hall, over the road, with a barrel; and back for the next
        L=17.;per=2*L/v;u=((t+i*per/5+1.3)%per)/per;out_=u<.5;q=u*2 if out_ else 2-2*u;y=6.5-L*q;x=-.4+(1.1 if out_ else -1.)+.5*math.sin(y*.35+i);x+=-2.2*smooth(seg(-y,-1,10));y_=y;z=F0 if y>3 else BB.TOP.get((math.floor(x),math.floor(y)),3)+1
        dx=(-.18 if out_ else .18);yaw=(0 if out_ else PI)
        walk(a,t,(x,y,z),PI*0+(0. if out_ else PI),s=i*1.3,carry=out_);b.location=(x-.39,y-1.16,z+1.0) if out_ else (0,0,-99);b.scale=(.78,.78,.78)
def act_i(c,t):
    T0_=S_('i1');P0=T0_-.5;P1=at('i1','placed',0,1.3) if any('placed' in w[0].lower() for w in __import__('cues')._J['i1']['w']) else E_('i1');K_=at('i1','see');n=len(TNT)*seg(t,P0,P1)
    for i,(o,p) in enumerate(zip(c['t'],TNT)):
        q=back(clamp((n-i)*1.2),2.);o.location=(p[0]+.5-.5*q,p[1]+.5-.5*q,p[2]) if q>0 else (0,0,-99);o.scale=(max(q,.001),)*3
    for i,E in enumerate(c['e']):                                            # what the other side gets: the outline of the newest blocks
        k=int(n)-i;on=t>K_ and 0<=k<len(TNT);r=max(0,1-i/14)
        for (s,l),o in zip(edges(),E): o.location=tuple(TNT[k][d]+l[d] for d in range(3)) if on else (0,0,-99)
    j=min(len(TNT)-1,int(n));tx,ty,tz=TNT[j];x=track(t,(0,-4.),(P1,5.));h=math.sin(min(1,(n%1)*2)*PI);import scene_m
    aim=math.atan2(tx-x,-(ty-(-1.6)))
    c['f'].pose(pos=(x,-1.5,F0),yaw=PI+wob(t,1,.2,.15)+.35*math.tanh((x-tx)*.25),bend=.08,head=(-.05+.15*h,0,.15*math.tanh((tx-x)*-.3)),ra=(.35+1.05*h,.05,-.1,.35+.2*h),la=(.55,-.1,.25,1.0),rl=(.12*math.sin(t*4),0,0,.12),ll=(-.12*math.sin(t*4),0,0,.12),look=(0,0),lid=blink(t,2))
    w=math.sin(t*2.1+1);c['g'].pose(pos=(7.4,-1.2,F0),yaw=PI+.75+.1*w,bend=.12,head=(.15,0,.1*w),ra=(.55+.55*max(0,math.sin(t*5.2)),.06,-.1,.5),la=(.2,-.08,0,.4),rl=(.05,0,0,.06),ll=(-.08,0,0,.06),lid=blink(t,3))
def act(c,t): (act_h if SEC=='h' else act_i)(c,t)
V_=lambda a,b,q:tuple(lerp(x,y,q) for x,y in zip(a,b))
def shot(c,t):
    d=hand(t,.03)
    if SEC=='h':
        if t<6.: q=smooth(seg(t,-1,7));cam(Vector(V_((5.6,-9.5,F0+1.0),(4.2,-7.2,F0+1.5),q))+d,V_((-1.5,3,F0+2.4),(-1.5,3,F0+2.0),q),26,(-.6,-2.5,F0+1.2),3.2)
        elif t<S_('h2',-.2): q=seg(t,6,8.4);cam(Vector((-5.4+.8*q,-4.5,F0+1.75))+d,(-.3,-2.0,F0+1.45),42,(-1.,-2.4,F0+1.4),2.2)
        else: q=smooth(seg(t,8.2,14));cam(Vector(V_((-9,-22,F0+7),(-13,-31,F0+13),q))+d,(0,2,F0+3),30)
    else:
        S2=at('i1','see',0,-.15)
        if t<S_('i1')+4.2: q=smooth(seg(t,-.5,6));cam(Vector(V_((-10,-10.5,F0+1.2),(-6.5,-8.5,F0+1.7),q))+d,(0.,1,F0+2.),28,(-2,0,F0+1.3),3.2)
        elif t<S2: q=seg(t,4.9,S2);cam(Vector((3.4-.8*q,-5.4,F0+1.9))+d,(0.6,.4,F0+1.2),36,(0.5,0,F0+1.2),2.4)
        else: q=smooth(seg(t,S2,END['i']*0+S2+4));cam(Vector(V_((-1,-15,F0+8),(-1,-24,F0+16),q))+d,(0,2,F0+2.5),31)
if __name__=='__main__': SEC=sys.argv.pop(2) if sys.argv[1]!='frames' else sys.argv.pop();main(setup,act,shot,END[SEC])
