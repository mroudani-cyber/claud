"""the map as a place: every square is a piece of the world, it stands up when the server loads it.  sections b (the clicks, the crash, the repair) and d (the spiral)"""
from stage import *
from stage import _h,_dir
from cues import *
SEC='b'
C=8;R=17                                                                     # blocks per square, squares to each side
def biome(i,j): return fbm(i*.13+3,j*.13+9,71),fbm(i*.17,j*.17,72)
from functools import lru_cache
def clear_at(x,y):
    """places where somebody walks or the camera stands: no trees, no water"""
    return 1. if -34<x<44 and -9<y<9 else clamp(1-(math.hypot(x-42,y-30)-13)/3)
@lru_cache(None)
def height(x,y):
    h=int(1+5.2*fbm(x*.045+5,y*.045,73)**1.6*1.9)
    return max(3,min(h,4 if abs(y-4)<5 else 5)) if clear_at(x,y)>.5 else h
ROCK=['stone']*14+['andesite']*4+['cobblestone']*3+['gravel']*2+['coal_ore','iron_ore']
def tile(i,j):
    """the blocks of one square"""
    Bk={};a,b=biome(i,j);P=[]
    for u in range(C):
        for v in range(C):
            x,y=i*C+u,j*C+v;h=height(x,y);t=fbm(x*.05+3,y*.05+9,71);w=h<=2 and b<.52
            top='sand' if (t>.60 and not w) else 'snow' if t<.36 else 'grass'
            if w: top='_water'
            elif h>=6: top='stone' if _h(x,y)<.7 else 'andesite'
            lo=-3 if u in(0,C-1) or v in(0,C-1) else min(h,height(x-1,y),height(x+1,y),height(x,y-1),height(x,y+1))-1
            for z in range(lo,h): Bk[u,v,z]=(top if z==h-1 else ('sand' if top=='sand' else 'dirt') if z>=h-3 and top!='stone' else ROCK[int(_h(x,y,z)*.999*len(ROCK))])
            path=-34<x<44 and abs(y-4-1.5*math.sin(x*.21))<1.6 and _h(x,y,12)<.86;top='grass_path' if path and top=='grass' else top;free=clear_at(x,y)>.1;Bk[u,v,h-1]=top
            if top=='grass' and not(SEC=='b' and 5<x<26 and 1.5<y<6.5) and _h(x,y,5)<(.05 if free else .13): P.append((u,v,h,'grass' if _h(x,y,6)<.8 else 'poppy'))
            if not free and top=='grass' and 1<u<6 and 1<v<6 and _h(x,y,7)<(.055 if b>.5 else .015):
                th=3+int(2*_h(x,y,8))
                for z in range(h,h+th): Bk[u,v,z]='oak_log'
                for p in range(-2,3):
                    for q in range(-2,3):
                        for z in range(th-2,th+2):
                            if p*p+q*q+(z-th+.5)**2*1.3<5.2+_h(x+p,y+q,z) and (u+p,v+q,h+z) not in Bk: Bk[u+p,v+q,h+z]='_oak'
            if not free and top=='sand' and _h(x,y,9)<.02:
                for z in range(h,h+2+int(2*_h(x,y,10))): Bk[u,v,z]='cactus'
    return Bk,P
import base as BB
_M={}
def chunk(Bk):
    V=[];U=[];I=[];loc={};SO=K.SOFT
    for (x,y,z),k in Bk.items():
        for (a,b,e),q,w in S.DIR:
            n=Bk.get((x+a,y+b,z+e))
            if e<0 and (z==-3 or n is None and k!='_oak') or n is not None and (n not in SO or k in SO) and not(n=='_water' and k!='_water') or k=='_water' and e!=1: continue
            m=(k,1 if e else 0)
            if m not in _M: _M[m]=K.material(*m)
            I.append(loc.setdefault(_M[m].name,len(loc)));V+=[(x+c[0],y+c[1],z+c[2]-(.12 if k=='_water' else 0)) for c in q];U+=[(0,0),(1,0),(1,1),(0,1)]
    n=len(I);me=bpy.data.meshes.new('c');me.from_pydata(V,[],[(4*i,4*i+1,4*i+2,4*i+3) for i in range(n)]);me.polygons.foreach_set('material_index',I);me.uv_layers.new().data.foreach_set('uv',np.asarray(U,np.float32).ravel());[me.materials.append(bpy.data.materials[q]) for q in loc];me.update();return S.link(bpy.data.objects.new('c',me))
def setup():
    start(exposure=.55,top=(.012,.018,.035),bottom=(.02,.03,.055),strength=1.2,look='AgX - Punchy');K.material=BB.material;c={};T=c['T']={}
    for i in range(-R,R+1):
        for j in range(-R,R+1):
            Bk,P=tile(i,j);o=T[i,j]=chunk(Bk);o.location=(i*C,j*C,0)
            if P and max(abs(i),abs(j))<9: S.plants('p',[(*p,None if p[3]=='poppy' else S.GT) for p in P],parent=o)
    black()
    S.light('SUN',(0,0,0),3.4,(1,.86,.70),.02,to=(.55,.62,-.60));S.light('SUN',(0,0,0),.7,(.45,.62,1.),.2,to=(-.6,-.3,-.5))
    for k in('b1','b2'): c[k]=chunk({(0,0,0):'dirt'});c[k].location=(0,0,-999)
    c['mark']=asks(40);c['cold']=asks(60)
    c['x']=Actor('nc_0x22',(0,0,0),0);c['y']=Actor('nc_Babbaj',(0,0,0),0);c['s']=Actor('Steve',(0,0,0),0);c['l']=Actor('nc_leijurv',(0,0,0),0);c['sun']=[o for o in S.sc.objects if o.type=='LIGHT'];c['key']=S.light('AREA',(0,0,-99),260,(1,.80,.60),1.5,to=(0,0,-100));return c
def spot(i,j): x,y=i*C+4,j*C+4;return x,y,height(x,y)
def click_swing(t,s=0): q=(t/1.25+s)%1;return .86*(smooth(q/.15) if q<.15 else 1-smooth(clamp((q-.15)/.33)))   # one punch, then the arm rests
def stand(a,t,p,yaw,s=0,hit=0.,talk=0.,look=(0,0),**k):
    q=dict(bend=.04+wob(t,s,.23,.012),sway=wob(t,s+1,.11,.012),head=(wob(t,s+2,.17,.05)+.05*talk,0,wob(t,s+3,.13,.18)),ra=(.10+1.25*hit,.08,-.15*hit,.25+.35*hit),la=(.02+wob(t,s+4,.2,.05),-.07,0,.25),rl=(.05,-.03,0,.05),ll=(-.06,.03,0,.05),look=look,lid=blink(t,s+5),mouth=talk,wide=.5);q.update(k);a.pose(pos=p,yaw=yaw,**q)
def gone(a): a.root.location=(0,0,-900)
def act(c,t): (act_b if SEC=='b' else act_i if SEC=='i' else act_d)(c,t)
def shot(c,t): (shot_b if SEC=='b' else shot_i if SEC=='i' else shot_d)(c,t)
def clear(c):
    for k in('mark','cold'):
        for o in c[k]: o.location=(0,0,-999)
    for k in 'xysl': gone(c[k])
    for k in('b1','b2'): k in c and setattr(c[k],'location',(0,0,-999))
def lift(c,f,z=0.):
    for (i,j),o in c['T'].items():
        q=f(i,j);o.location.z=-14*(1-q)+z if q<1 or z else 0.
        h=q<=0
        if o.hide_render!=h:
            o.hide_render=h
            for k in o.children: k.hide_render=h
def beams(c,L,t,life=.7):
    """L: (time, square)"""
    n=0
    for t0,(i,j) in L:
        u=(t-t0)/life
        if 0<=u<1 and n<40: x,y,h=spot(i,j);r=back(min(1,u*3.5))*(1-smooth(seg(u,.6,1)));c['mark'][n].location=(x,y,h+3.2);c['mark'][n].scale=(5.2*r,)*2+(1,);n+=1
order=sorted([(i,j) for i in range(-R,R+1) for j in range(-R,R+1) if max(abs(i),abs(j))>1],key=lambda p:_h(p[0],p[1],91)+.012*math.hypot(*p))
B2,B3=S_('b2'),S_('b3');CR=at('b3','crashes')
def when(n,a,b,N=len(order)): return a+(b-a)*(n/N)**.42
WH={p:when(n,B2+1.0,CR-.4) for n,p in enumerate(order)}
def act_b(c,t):
    clear(c);home=lambda i,j:1. if max(abs(i),abs(j))<=1 else 0.;L=c['sun'];pw=1.
    b5,b6,b7,b8,b9=(S_(k,-.2) for k in('b5','b6','b7','b8','b9'))
    if t<b5:                                                                 # they click, the server loads, until it cannot
        f=min(t,CR) if t<CR else CR;st=lambda x:x if x<CR-1.6 else CR-1.6+math.floor((x-CR+1.6)*4)/4   # it starts to stutter
        q=st(f);lift(c,lambda i,j:home(i,j) or back(clamp((q-WH[i,j])/.55),1.1));beams(c,[(WH[p]-.12,p) for p in order if q-1<WH[p]-.12<=q],q)
        pw=1. if t<CR+.05 else 0.
        c['b1'].location,c['b2'].location=(0,3,3),(3,3,3)                      # what they hit
        for a,x,s in(('x',.55,0),('y',3.45,.45)): stand(c[a],q,(x,5.05,3),.04 if a=='x' else -.04,s,hit=click_swing(q,s) if q>B2 else 0.)
        c['key'].location=(1.,1.,9);c['key'].rotation_euler=Vector((3,5,-6)).to_track_quat('-Z','Y').to_euler()
    elif t<b7:                                                              # the repair: only what is already loaded answers.  loaded = somebody is there
        w=(t-b5)*3.2;x=-26+w;ci,cj=math.floor(x/C),0;A0=lambda i,j:smooth(clamp((4.6*C-max(abs(i*C+4-x),abs(j*C+4-4)))/6))
        lift(c,A0);import scene_e;y0=height(int(x),4);scene_e.run(c['s'],t,4.,x=x,yaw=PI/2,f=1.7);c['s'].root.location.z+=lerp(height(math.floor(x),4),height(math.floor(x)+1,4),smooth(x%1));E_l=[]
        for n in range(200):
            t0=b5+.8+n*.17;i,j=int(_h(n,1,92)*24-12),int(_h(n,2,92)*18-7);u=(t-t0)/1.0
            if 0<=u<1:
                xx,yy,h=spot(i,j)
                if t>b6 and math.hypot(xx-x-4.8,yy+1.4)<30: continue               # none right in front of the lens
                if max(abs(i-ci),abs(j-cj))<=4: E_l.append((t0,(i,j)))
                else: o=c['cold'][n%60];o.location=(xx,yy,2.6);w=4.2*back(min(1,u*4));o.scale=(w*(1-smooth(seg(u,.5,1))),)*2+(1,)
        beams(c,E_l,t,1.)
    elif t<b8:                                                              # again and again: it loads, it stops, it loads
        per=1.15;q=(t-b7)%per;g=math.floor((t-b7)/per);on=t<at('b7','owner',0,-.1);k=q/per;pw=1. if k<.80 and on else 0.;lift(c,lambda i,j:home(i,j) or (back(clamp((k*1.5-_h(i,j,g)*.95)/.16),1.) if on else 0.))
    elif t<b9:                                                              # one player far out in the dark; the clicks look for him
        hit=at('b8','somebody');P=(5,4);lift(c,lambda i,j:smooth(clamp((t-hit)/.5)) if max(abs(i-P[0]),abs(j-P[1]))<=1 else home(i,j)) ;E_l=[];W2=(('x',1.4,3.,0),('y',5.4,4.2,.45));c['b1'].location,c['b2'].location=(1,4,height(1,4)),(5,5,height(5,5))
        c['key'].location=(2.,-3.,10.);c['key'].rotation_euler=Vector((1.5,7,-7)).to_track_quat('-Z','Y').to_euler()
        for a,x,y,s in W2: stand(c[a],t,(x,y,max(height(int(x)-1,int(y)),height(int(x),int(y)),height(int(x),int(y)-1))),PI-.05,s,hit=click_swing(t,s) if t<hit else 0.)
        for n in range(300):                                                 # every click sends a question out into the dark; it waits there, and nothing comes back
            t0=b8-1.2+n*.11;u=(t-t0)/2.;i,j=2+int(_h(n,3,93)*6.99),2+int(_h(n,4,93)*6.99)
            if 0<=u<1 and max(abs(i-P[0]),abs(j-P[1]))>1:
                w=W2[n%2];xx,yy,h=spot(i,j);xx+=_h(n,5,93)*6-3;yy+=_h(n,6,93)*6-3;k=out(min(1,u/.32),2);o=c['cold'][n%60];o.location=(lerp(w[1]+.5,xx,k),lerp(w[2]+.6,yy,k),lerp(height(4,4)+1.6,3.4+_h(n,7,93)*5,k)+3*math.sin(k*PI));o.scale=(lerp(.35,3.4,k)*min(1,u*12)*(1-smooth(seg(u,.55,1))),)*2+(1,)
        beams(c,[(hit,P)],t,1.6);x,y,h=spot(*P);t>=hit-.02 and stand(c['s'],t,(x,y-2,lerp(0,height(x,y-2),smooth(clamp((t-hit)/.5)))),.3,2,look=(0,.4*seg(t,hit,hit+.3)))
    else:                                                                    # leijurv on the map, explaining
        lift(c,home);m=loud('b9',t) if t>at('b9','says')-.0 else 0.;h=height(4,3);g=lambda *k:track(t,*k,ease=back);p=at('b9','nothing');d=at('b9','door');e=at('b9','exactly')
        stand(c['l'],t,(4,3,h),.18,3,talk=m,head=(.05*m+g((d-.2,0.),(d,.08),(e,0.)),0,wob(t,3,.2,.08)+g((d-.4,0.),(d-.2,.22),(d,-.22),(d+.25,.16),(d+.5,0.))),ra=(g((p-.5,.1),(p-.1,.75),(p+.8,.55),(e-.3,.45),(e,.95),(e+.7,.6)),.16,-.2,g((p-.5,.25),(p-.1,1.1),(e-.3,.9),(e,1.35),(e+.7,1.))),la=(g((p-.3,.05),(p+.1,.7),(p+.8,.5),(e+.9,.12)),-.16,.2,g((p-.3,.25),(p+.1,1.1),(e+.9,.35))),brow=g((p-.4,0.),(p,.6),(e+1,.2)))
        c['key'].location=(1.4,-.4,h+3.6);c['key'].rotation_euler=Vector((2.6,3.4,-2.6)).to_track_quat('-Z','Y').to_euler();c['key'].data.energy=330
        w=at('b9','server');T0=w+.15;u=(t-T0)/1.7;o=c['cold'][0]              # one question comes out of the dark and lands on the grass
        if u>=0: k=smooth(clamp(u));o.location=(lerp(-7,.2,k),lerp(19,7.6,k),lerp(9.5,height(0,7)+2.0,k));o.scale=(1.9,1.9,1)
    L[0].data.energy=3.4*pw+(.0);L[1].data.energy=.7*pw+.25
    if t<b9: c['key'].data.energy=(700 if t<B3 else 700*(1-smooth(seg(t,B3,B3+2))))*pw
def shot_b(c,t):
    d=hand(t,.05);b5,b6,b7,b8,b9=(S_(k,-.2) for k in('b5','b6','b7','b8','b9'));P=lambda p,q,l,f=None,s=3.,r=0.:cam(Vector(p)+d,q,l,f,s,r);v=lambda a,b,q:tuple(lerp(x,y,q) for x,y in zip(a,b))
    if t<B2+3.6: q=smooth(seg(t,B2-1,B2+4));P(v((9.5,-4.5,7.2),(10.5,-8,8.2),q),v((4,6,4.),(3,12,3.2),q),26,(4.3,5,4.),4.)
    elif t<b5: q=out(seg(t,B2+3.6,CR+.2),2);P(v((26,-34,19),(52,-108,74),q),v((4,10,2),(0,6,0),q),30)
    elif t<b6: x=-26+(t-b5)*3.2;q=seg(t,b5,b6);P((x-13-6*q,-24-14*q,15+13*q),(x+5,6,2),27)
    elif t<b7: x=-26+(t-b5)*3.2;q=smooth(seg(t,b6,b7));P((x+4.8,-1.4-1.2*q,height(int(x)+5,-2)+3.4),(x-.3,4.2,height(int(x),4)+1.3),30,(x,4,height(int(x),4)+1.4),2.2)
    elif t<b8: q=seg(t,b7,b8);P(v((-58,-92,52),(-46,-84,60),q),(0,2,0),30)
    elif t<at('b8','somebody'): q=seg(t,b8,b9);P(v((-6.5,-8.5,height(4,3)+5.4),(-4.6,-6.4,height(4,3)+4.5),q),(12,15,height(4,3)+1.2),30)
    elif t<b9: x,y,h=spot(5,4);q=smooth(seg(t,at('b8','somebody'),b9+1));P(v((x-11,y-17,h+7),(x-8,y-13,h+5),q),(x,y-1,h+.6),32,(x,y-2,h+1),3.5)
    elif t>=at('b9','server',0,-.12): h=height(4,3);q=smooth(seg(t,at('b9','server')-.5,END['b']+1.2));P(v((-4.6,-7.2,h+3.9),(-3.4,-5.4,h+3.1),q),(1.3,4.2,h+1.5),32,(3,3,h+1.),5.)
    else: h=height(4,3);q=smooth(seg(t,b9,END['b']+1));P(v((3.0,-3.6,h+1.85),(3.3,-1.9,h+1.7),q),(4.35,3,h+1.38),34,(4,3,h+1.5),2.0)
# ---- i: the last day of it.  every answer lights a place; then there is no answer any more
PL_=[(-8,-3),(-5,5),(-2,-5),(1,3),(4,-2),(7,4),(9,-4),(-9,3),(3,8),(-4,1),(6,10),(-7,9),(0,-1),(10,1)]
def act_i(c,t):
    clear(c);t0=S_('i5',-.3);OFF=at('i5','stops',0,.35);L=c['sun'];up=lambda n:smooth(clamp((t-t0-.0-n*.06)/.6)) if t<OFF+n*.07 else 1-smooth(clamp((t-OFF-n*.07)/.7))
    def f(i,j):
        for n,p in enumerate(PL_):
            if max(abs(i-p[0]),abs(j-p[1]))<=1: return up(n)
        return 0.
    lift(c,f);E_l=[(t0+k*.13,PL_[(k*5)%len(PL_)]) for k in range(60) if t0+k*.13<OFF];beams(c,E_l,t,1.2)
    for n in range(320):                                                     # the clicks go on for a while
        a=t0-1+n*.05;i,j=int(_h(n,1,95)*26-13),int(_h(n,2,95)*24-9);u=(t-a)/1.1
        if a>OFF+5.: break
        if 0<=u<1 and (f(i,j)<.05): xx,yy,h=spot(i,j);o=c['cold'][n%60];o.location=(xx,yy,2.6);o.scale=(4.2*back(min(1,u*4))*(1-smooth(seg(u,.5,1))),)*2+(1,)
    q=smooth(seg(t,OFF,OFF+1.8));L[0].data.energy=3.0*(1-.75*q);L[1].data.energy=.8*(1-.55*q);c['key'].data.energy=0
def shot_i(c,t): q=smooth(seg(t,S_('i5',-1.),END['i']+.6));cam(Vector((lerp(-30,-8,q),lerp(-70,-88,q),lerp(40,72,q)))+hand(t,.06),(lerp(2,3,q),lerp(8,12,q),0),29)
# ---- d: the spiral
def spiral():
    x=y=0;dx,dy=1,0;n=1;k=0;L=[(0,0)]
    while len(L)<(2*R+1)**2:
        for _ in range(2):
            for _ in range(n): x+=dx;y+=dy;L.append((x,y))
            dx,dy=-dy,dx
        n+=1
    return [p for p in L if max(abs(p[0]),abs(p[1]))<=R]
SP=spiral()
def act_d(c,t):
    clear(c);D4,D5=S_('d4',-.2),S_('d5',-.2);LIM=at('d5','five');N=len(SP);L=c['sun'];L[0].data.energy=2.6;L[1].data.energy=.8;c['key'].data.energy=0
    n=lambda t:N*(.030*seg(t,.9,S_('d2'))+.30*seg(t,S_('d2'),D4)**1.6+.20*seg(t,D4,D5)+.25*(seg(t,D5,LIM)-.0))+0
    k=n(min(t,LIM));ON={p:_h(p[0],p[1],95)<.10 for p in SP};MISS=(4,-3);ON[MISS]=False;ix={p:i for i,p in enumerate(SP)}
    def f(i,j):
        a=ix.get((i,j),9e9)
        if (i,j)==MISS and t>D4: return smooth(clamp((t-at('d4','missed'))/.6))
        return back(clamp((k-a)/lerp(1.5,14,seg(t,2,D4))),1.) if ON.get((i,j)) and k>a else 0.
    lift(c,f)
    for q in range(60):
        a=int(k)-q
        if 0<=a<N: i,j=SP[a];x,y,_=spot(i,j);o=c['cold'][q];w=7.0*(1-(q/60))**.6;o.location=(x,y,3.);o.scale=(w,w,1)
    if t<LIM: a=min(N-1,int(k));i,j=SP[a];x,y,_=spot(i,j);c['mark'][0].location=(x,y,4.);c['mark'][0].scale=(9.5,9.5,1)
    if t>at('d4','missed'): x,y,h=spot(*MISS);stand(c['s'],t,(x,y,h),-.3,1)
def shot_d(c,t):
    d=hand(t,.08);v=lambda a,b,q:tuple(lerp(x,y,q) for x,y in zip(a,b));D3,D4,D5=S_('d3',-.2),S_('d4',-.2),S_('d5',-.2);x,y,h=spot(4,-3)
    if t<D3: q=smooth(seg(t,0,D3));cam(Vector(v((16,-22,20),(34,-58,58),q))+d,(4,4,0),30)
    elif t<D4: q=smooth(seg(t,D3,D4));cam(Vector(v((-70,-90,34),(-40,-128,96),q))+d,(0,4,0),32)
    elif t<D5: q=smooth(seg(t,D4,D5));cam(Vector(v((x+22,y-34,24),(x+7,y-15,h+7),q))+d,(x,y,h*q+.4),30)
    else: q=smooth(seg(t,D5,END['d']));cam(Vector(v((8,-150,120),(8,-120,150),q))+d,(4,2,0),33)
if __name__=='__main__':
    if len(sys.argv)>2 and sys.argv[1]!='frames': SEC=sys.argv.pop(2)
    elif sys.argv[1]=='frames': SEC=sys.argv.pop()
    main(setup,act,shot,END[SEC])
