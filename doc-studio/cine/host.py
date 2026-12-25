"""the narrator: an original clay-toy character.  modelled in code, speaks from the word times and the loudness of the voice.
bv/bin/python host.py SHOT out_dir [first last] | still SHOT t out.png"""
import sys,math,json,os,random,numpy as np
from pathlib import Path
H=Path(__file__).parent;sys.path[:0]=[str(H.parent/'film3d'),str(H.parent/'intro')]
import bpy
from mathutils import Matrix,Vector,Euler
import sets as S
from sets import mat,link
V3=Vector;clamp=lambda x,a=0.,b=1.:max(a,min(b,x));lerp=lambda a,b,q:a+(b-a)*q
def ease(q): q=clamp(q);return q*q*(3-2*q)
HC=V3((0,0,.735));HR=V3((.158,.150,.182))
def hsurf(d):
    """a point of the head for a direction d"""
    d=d.normalized();e=2.35;k=(abs(d.x)**e+abs(d.y)**e+abs(d.z)**e)**(-1/e);p=V3((d.x*k*HR.x,d.y*k*HR.y,d.z*k*HR.z));z=p.z/HR.z
    f=1-.17*clamp(-z)**1.6-.05*clamp(z)**2+.035*math.exp(-((z+.25)/.28)**2);return V3((p.x*f,p.y*(1-.08*clamp(-z)),p.z))
def face(x,z,o=0.):
    """the point of the face in front of (x,z), o metres out of the skin"""
    y=-.15
    for _ in range(14): d=V3((x,y,z));y=min(-.01,y*hsurf(d).length/d.length)
    n=V3((x/HR.x**2,y/HR.y**2,z/HR.z**2)).normalized();return V3((x,y,z))+n*o
def grid(name,f,nu,nv,m,parent=None,smooth=True,sub=0,close=True):
    V=[tuple(f(u/nu,v/nv)) for v in range(nv+1) for u in range(nu)];F=[(v*nu+u,v*nu+(u+1)%nu,(v+1)*nu+(u+1)%nu,(v+1)*nu+u) for v in range(nv) for u in range(nu)]
    if close: F+=[tuple(range(nu))[::-1],tuple(range(nv*nu,nv*nu+nu))]
    U=[]
    for q in F:
        for i in q: U.append((i%nu/nu*4,i//nu/nv*3))
    o=S.mesh(name,V,F,U,[m],parent=parent)
    for p in o.data.polygons: p.use_smooth=smooth
    if sub: k=o.modifiers.new('s','SUBSURF');k.levels=k.render_levels=sub
    return o
def ball(name,r,loc,m,parent=None,s=(1,1,1),rot=(0,0,0),n=28): 
    o=grid(name,lambda u,v:V3((r*math.sin(math.pi*(.02+.96*v))*math.cos(2*math.pi*u),r*math.sin(math.pi*(.02+.96*v))*math.sin(2*math.pi*u),-r*math.cos(math.pi*(.02+.96*v)))),n,n//2,m,parent);o.location=loc;o.scale=s;o.rotation_euler=rot;return o
def limb(name,m,r0,r1,parent=None,bulge=0.,folds=0.,seed=0):
    """unit tube along +Z, rounded at both ends"""
    r=random.Random(seed);ph=[r.uniform(0,6) for _ in range(3)]
    def f(u,v):
        z=(v-.06)/.88;c=1. if 0<=z<=1 else math.sqrt(max(0,1-((z if z<0 else z-1)/.0685)**2))*.98+.02;q=lerp(r0,r1,clamp(z))+bulge*math.sin(math.pi*clamp(z));a=2*math.pi*u
        q*=1+folds*(math.sin(z*34+ph[0]+1.4*math.sin(a+ph[1]))*.5+.5*math.sin(z*19+2*a+ph[2]));return V3((q*c*math.cos(a),q*c*math.sin(a),clamp(z)+(z if z<0 else z-1 if z>1 else 0)*0+(-(1-c)*0)))
    return grid(name,f,28,40,m,parent)
def span(o,a,b,roll=0.):
    d=b-a;q=d.to_track_quat('Z','Y');o.matrix_local=Matrix.Translation(a)@q.to_matrix().to_4x4()@Matrix.Rotation(roll,4,'Z')@Matrix.Diagonal((1,1,d.length,1))
def noise_bump(m,scale,strength,dist=.002,det=6):
    N=m.node_tree.nodes;K=m.node_tree.links;t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=det;tc=N.new('ShaderNodeTexCoord');K.new(tc.outputs['Object'],t.inputs['Vector']);b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=dist;K.new(t.outputs['Fac'] if 'Fac' in t.outputs else t.outputs[0],b.inputs['Height']);K.new(b.outputs[0],N['Principled BSDF'].inputs['Normal'])
def sss(m,w,rad=(1,.35,.2),sc=.02): b=m.node_tree.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=w;b.inputs['Subsurface Radius'].default_value=rad;b.inputs['Subsurface Scale'].default_value=sc
class Host:
    def __init__(s,loc,rot=0.,scale=1.):
        s.root=link(bpy.data.objects.new('host',None));s.root.location=loc;s.root.rotation_euler=(0,0,rot);s.root.scale=(scale,)*3
        sk=s.sk=mat('hskin',col=(.62,.33,.20),rough=.48,spec=.4);sss(sk,.35);noise_bump(sk,160,.10,.0006)
        cl=s.cl=mat('hcloth',col=(.66,.60,.49),rough=.95,spec=.1);noise_bump(cl,170,.9,.004,4);cb=mat('hrib',col=(.56,.50,.40),rough=.95,spec=.1);noise_bump(cb,120,.9,.004,2)
        hr=mat('hhair',col=(.030,.017,.011),rough=.42,spec=.5);noise_bump(hr,60,.35,.003,8);wh=mat('heye',col=(.86,.85,.82),rough=.12,spec=.6,coat=.6);ir=mat('hiris',col=(.10,.045,.018),rough=.2,spec=.6,coat=1.);pu=mat('hpupil',col=(.003,.003,.003),rough=.1,spec=.7,coat=1.)
        bk=mat('hblk',col=(.014,.014,.016),rough=.38,spec=.5);br=mat('hgrey',col=(.25,.25,.26),rough=.35,metal=.0,spec=.6);s.lip=mat('hlip',col=(.46,.17,.12),rough=.45,spec=.4);sss(s.lip,.3);dk=mat('hmouth',col=(.035,.006,.006),rough=.7);tt=mat('hteeth',col=(.84,.81,.74),rough=.25,spec=.5);tg=mat('htongue',col=(.50,.10,.09),rough=.35,spec=.5)
        # body
        R=[(-.42,.200,.150,0),(-.22,.200,.150,0),(-.06,.200,.150,0),(.04,.206,.156,0),(.16,.210,.160,0),(.28,.214,.156,0),(.38,.214,.146,.004),(.445,.186,.130,.008),(.490,.128,.108,.010),(.520,.086,.082,.008)]
        def body(u,v):
            q=v*(len(R)-1);i=min(int(q),len(R)-2);f=ease(q-i);z,a,b,c=[lerp(R[i][k],R[i+1][k],q-i) for k in range(4)];w=2*math.pi*u;e=2.5;k=(abs(math.cos(w))**e+abs(math.sin(w))**e)**(-1/e);fo=1+.012*math.sin(z*52+3*math.sin(w*2))+.010*math.sin(w*5+z*18);return V3((a*k*math.cos(w)*fo,b*k*math.sin(w)*fo+c,z))
        s.chest=link(bpy.data.objects.new('chest',None));s.chest.parent=s.root;grid('body',body,64,56,cl,s.chest,sub=1)
        def hood(u,v):                                                       # the hood lies round the neck, thicker at the back
            a=2*math.pi*u;w=2*math.pi*v;bk_=.5+.5*math.sin(a);r=lerp(.030,.062,bk_**1.4)*(1+.06*math.sin(a*6+w));R0=lerp(.098,.112,bk_);z=lerp(.470,.548,bk_**.8);return V3(((R0+r*math.cos(w))*math.cos(a)*1.12,(R0+r*math.cos(w))*math.sin(a)*1.0+.012,z+r*math.sin(w)*1.05))
        grid('hood',hood,56,24,cl,s.chest,close=False)
        for q in(-1,1):
            c=bpy.data.curves.new('str','CURVE');c.dimensions='3D';c.bevel_depth=.0042;sp=c.splines.new('BEZIER');P=[(q*.045,-.112,.472),(q*.052,-.158,.40),(q*.050,-.166,.315)];sp.bezier_points.add(2)
            for b,p in zip(sp.bezier_points,P): b.co=p;b.handle_left_type=b.handle_right_type='AUTO'
            c.materials.append(cb);o=link(bpy.data.objects.new('str',c));o.parent=s.chest;ball('tip',.0075,(q*.050,-.166,.306),br,s.chest,(1,1,1.7))
        # head
        s.neck=link(bpy.data.objects.new('neck',None));s.neck.parent=s.chest;s.neck.location=(0,.006,.53);o=limb('nk',sk,.060,.058,s.neck);span(o,V3((0,0,-.07)),V3((0,0,.10)));s.head=link(bpy.data.objects.new('head',None));s.head.parent=s.neck;s.head.location=(0,0,HC.z-.53)
        grid('skull',lambda u,v:hsurf(V3((math.sin(math.pi*(.01+.98*v))*math.cos(2*math.pi*u),math.sin(math.pi*(.01+.98*v))*math.sin(2*math.pi*u),-math.cos(math.pi*(.01+.98*v))))),72,48,sk,s.head)
        no=face(0,-.018,.004);ball('nose',.0235,no,sk,s.head,(1.,.95,.86));s.eyes=[]
        for q in(-1,1):
            ball('ear',.034,(q*.158,.012,-.005),sk,s.head,(.42,.8,1.15),(0,0,q*.25));p=face(q*.0615,.030);c=V3((p.x,p.y+.024,p.z));E=link(bpy.data.objects.new('eye',None));E.parent=s.head;E.location=c;ball('ew',.0385,(0,0,0),wh,E,(1,.92,1.12));L=link(bpy.data.objects.new('look',None));L.parent=E
            ball('ei',.0205,(0,-.0262,0),ir,L,(1,.55,1));ball('ep',.0115,(0,-.0332,0),pu,L,(1,.5,1))
            def lid(sg,R=.0412): return grid('lid',lambda u,v:V3((R*math.cos(math.pi*u*1.0*2)*math.sin(math.pi/2*(.001+v)),R*.94*math.sin(math.pi*2*u)*math.sin(math.pi/2*(.001+v)),sg*R*1.10*math.cos(math.pi/2*(.001+v)))),40,14,sk,E,close=False)
            up,lo=lid(1),lid(-1);cu=bpy.data.curves.new('brow','CURVE');cu.dimensions='3D';cu.bevel_depth=.0088;cu.bevel_resolution=4;sp=cu.splines.new('BEZIER');sp.bezier_points.add(2);cu.materials.append(hr);B=link(bpy.data.objects.new('brow',cu));B.parent=s.head
            s.eyes.append(dict(q=q,E=E,L=L,up=up,lo=lo,b=B,sp=sp))
        # hair: clumps melted together
        r=random.Random(3);me=[]
        def clump(p,d,l,w):
            o=ball('cl',1.,p,hr,s.head,(w,w*.72,l),n=16);o.rotation_mode='QUATERNION';o.rotation_quaternion=V3(d).to_track_quat('Z','Y');me.append(o)
        def capf(u,v):
            a=2*math.pi*u;w=math.pi/2*(.02+v*1.28);d=V3((math.sin(w)*math.cos(a),math.sin(w)*math.sin(a),math.cos(w)));fr=clamp(-d.y*1.6);
            lim=lerp(math.cos(math.pi/2*1.26),.60,ease(fr));d.z=max(d.z,lim);return hsurf(d)*1.075
        me.append(grid('cap',capf,60,30,hr,s.head))
        for i in range(17):                                                   # the fringe, swept to one side
            x=lerp(-.128,.128,i/16);p=face(x*.98,.122-.35*x*x,.010);clump((p.x+.010,p.y-.002,p.z+.014+.010*r.random()),(.62+.3*x/.13,-.40,-.62+.5*r.random()),.048+.014*r.random(),.0185)
        for i in range(46):
            a=r.uniform(-.3,math.pi+.3);w=r.uniform(.15,1.35);d=V3((math.sin(w)*math.cos(a),math.sin(w)*math.sin(a),math.cos(w)));p=hsurf(d)*1.07;t=V3((.55,.25+.2*r.random(),-.55*w+.42*(w<.5)))+d*.35;clump(p,t,.050+.018*r.random(),.024)
        for i in range(14):
            x=lerp(-.10,.10,i/13);clump((x,-.045+.05*r.random(),.186+.012*r.random()-.6*x*x),(.55,-.45+.5*r.random(),.52),.050+.016*r.random(),.022)
        for o in me: o.select_set(False)
        bpy.context.view_layer.update();bpy.ops.object.select_all(action='DESELECT')
        for o in me: o.select_set(True)
        bpy.context.view_layer.objects.active=me[0];bpy.ops.object.join();o=me[0];k=o.modifiers.new('r','REMESH');k.mode='VOXEL';k.voxel_size=.0042 if abs(o.scale.x-1)<.01 else .0042/max(1e-3,o.scale.x);k.use_smooth_shade=True;k=o.modifiers.new('sm','SMOOTH');k.factor=.5;k.iterations=3
        # headphones
        def band(u,v): a=math.pi*(-.02+1.04*u);w=2*math.pi*v;r_=.196;return V3(((r_+.010*math.cos(w))*math.cos(a)*.98,.018*math.sin(w)*1.1+.012,(r_*1.03+.010*math.cos(w))*math.sin(a)+.016))
        n=48;V=[tuple(band(i/n,j/14)) for i in range(n+1) for j in range(14)];F=[(i*14+j,i*14+(j+1)%14,(i+1)*14+(j+1)%14,(i+1)*14+j) for i in range(n) for j in range(14)];o=S.mesh('band',V,F,[(0,0)]*4*len(F),[bk],parent=s.head);[setattr(p,'use_smooth',True) for p in o.data.polygons]
        for q in(-1,1): ball('cup',.056,(q*.186,.012,-.004),bk,s.head,(.46,.95,1.12));ball('cup2',.050,(q*.206,.012,-.004),br,s.head,(.30,.86,1.02));ball('pad',.060,(q*.168,.012,-.004),cb,s.head,(.30,.92,1.08))
        # mouth: drawn on the face, frame by frame
        s.M=[S.mesh('mouth%d'%i,[(0,0,0)]*3,[(0,1,2)],[(0,0)]*3,[m],parent=s.head) for i,m in enumerate((dk,tg,tt,s.lip))]
        # arms and hands
        s.arm=[]
        for q in(-1,1):
            up=limb('ua',cl,.070,.058,s.chest,.006,.022,q+5);fo=limb('fa',cl,.058,.046,s.chest,.008,.030,q+9);el=ball('el',.0585,(0,0,0),cl,s.chest);sh=ball('sh',.074,(q*.190,.006,.392),cl,s.chest,(1,.95,.95));cu=limb('cuff',cb,.047,.045,s.chest)
            hd=link(bpy.data.objects.new('hand',None));hd.parent=s.chest;hd.rotation_mode='QUATERNION';ball('palm',.040,(0,0,.050),sk,hd,(1.02,.52,1.10));ball('wr',.029,(0,0,.008),sk,hd,(1,.8,1.2));fg=[]
            for i in range(4): a=limb('f',sk,.0128,.0122,hd);b=limb('f',sk,.0122,.0112,hd);j=ball('fj',.0126,(0,0,0),sk,hd,n=14);e_=ball('ft',.0113,(0,0,0),sk,hd,n=14);fg.append((a,b,j,e_))
            a=limb('f',sk,.0150,.0134,hd);b=limb('f',sk,.0134,.0120,hd);j=ball('fj',.0138,(0,0,0),sk,hd,n=14);e_=ball('ft',.0121,(0,0,0),sk,hd,n=14);fg.append((a,b,j,e_));s.arm.append(dict(q=q,up=up,fo=fo,el=el,cu=cu,hd=hd,fg=fg))
    def mouth(s,o,w,rd,sm):
        """o open 0..1, w wide -1..1, rd round 0..1, sm smile"""
        W=.036*(1+.26*w)*(1-.42*rd);hu=.0035+.0125*o*(1+.25*rd);hl=.0035+.030*o*(1-.15*rd);zc=-.078;N=40;P=[]
        for i in range(N): a=2*math.pi*i/N;c,n=math.cos(a),math.sin(a);x=W*math.copysign(abs(c)**.92,c);z=(hu if n>0 else hl)*math.copysign(abs(n)**.85,n);P.append((x,zc+z+sm*.011*(x/W)**2*(1-.5*rd)))
        def poly(ob,pts,off):
            c=(sum(p[0] for p in pts)/len(pts),sum(p[1] for p in pts)/len(pts));V=[tuple(face(*c,off))];n=len(pts)
            for k in(.5,1.): V+=[tuple(face(c[0]+(x-c[0])*k,c[1]+(z-c[1])*k,off)) for x,z in pts]
            F=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+i,1+n+i,1+n+(i+1)%n,1+(i+1)%n) for i in range(n)];s.set(ob,V,F)
        poly(s.M[0],P,.0012);T=[(x*.72,max(z,zc-hl)) for x,z in P]
        zt=zc-hl+(hu+hl)*.42;poly(s.M[1],[(x*.70,min(zt+.004*math.cos(x/W*3),lerp(z,zc-hl*.5,.12))) for x,z in P],.0018 if o>.16 else -.01)
        th=.0105;poly(s.M[2],[(x*.86,max(z-.0012,zc+hu-th+sm*.011*(x/W)**2*.7)) for x,z in P],.0024 if o>.10 else -.01)
        n=8;V=[];F=[]
        for i,(x,z) in enumerate(P):
            x0,z0=P[i-1];x1,z1=P[(i+1)%N];t=V3((x1-x0,0,z1-z0)).normalized();nr=V3((t.z,0,-t.x));c=face(x,z,.0016);u=V3((x,0,z-zc));f=V3((c.x/HR.x**2,c.y/HR.y**2,c.z/HR.z**2)).normalized();R=.0046+.0014*(z<zc)
            for k in range(n): a=2*math.pi*k/n;V.append(tuple(c+nr*R*math.cos(a)+f*R*.75*math.sin(a)))
        F=[(i*n+k,i*n+(k+1)%n,((i+1)%N)*n+(k+1)%n,((i+1)%N)*n+k) for i in range(N) for k in range(n)];s.set(s.M[3],V,F)
    def set(s,ob,V,F):
        me=ob.data
        if len(me.vertices)!=len(V): 
            m=me.materials[0];me.clear_geometry();me.from_pydata(V,[],F);[setattr(p,'use_smooth',True) for p in me.polygons]
        else: me.vertices.foreach_set('co',np.asarray(V,np.float32).ravel())
        me.update()
    def pose(s,p):
        s.chest.rotation_euler=(p['lean'],p['roll'],p['turn']);s.chest.location=(0,0,.004*math.sin(p['t']*1.7));s.neck.rotation_euler=(p['hx']*.4,0,p['hz']*.35);s.head.rotation_euler=(p['hx']*.6,p['hy'],p['hz']*.65)
        for e in s.eyes:
            q=e['q'];e['L'].rotation_euler=(p['gx'],0,p['gz']);b=p['blink'];e['up'].rotation_euler=(lerp(-.78,1.30,b)+p['squint']*.35,0,q*.06);e['lo'].rotation_euler=(lerp(-.62,-.12,b)*-1 if False else lerp(.80,.12,b)-p['squint']*.3,0,0)
            br=p['brow'];z=.098+.014*br;Q=[(q*.030,z+.001),(q*.062,z+.008),(q*.096,z-.005)]
            for bp,(x,zz) in zip(e['sp'].bezier_points,Q): bp.co=face(x,zz,.005);bp.handle_left_type=bp.handle_right_type='AUTO'
        s.mouth(p['o'],p['w'],p['r'],p['sm'])
        for a,(tg,pn,up,cr) in zip(s.arm,p['hands']):
            q=a['q'];A=V3((q*.205,.004,.388));T=V3(tg);L1,L2=.262,.238;d=T-A;l=min(d.length,L1+L2-.004);T=A+d.normalized()*l;x=(L1*L1-L2*L2+l*l)/(2*l);h=math.sqrt(max(0,L1*L1-x*x));ax=d.normalized();pl=V3((q*.55,.45,-1.));pl=(pl-ax*pl.dot(ax)).normalized();E=A+ax*x+pl*h
            span(a['up'],A,E);span(a['fo'],E,T);a['el'].location=E;f=(T-E).normalized();span(a['cu'],T-f*.030,T+f*.010);z=V3(pn).normalized();y=V3(up);y=(y-z*y.dot(z)).normalized();xx=y.cross(z);a['hd'].matrix_local=Matrix.Translation(T)@Matrix((xx,y,z)).transposed().to_4x4()
            for i,(u,v,j,e_) in enumerate(a['fg']):                                  # z along the fingers, -y = the palm looks this way
                if i<4: c=cr[i];b=V3(((i-1.5)*.0205,0,.084-.004*abs(i-1.4)));l1=.040-.004*abs(i-1.3);sp=(i-1.5)*.10*(1-c);d1=V3((sp,-math.sin(c*1.45),math.cos(c*1.45))).normalized();d2=V3((sp*.6,-math.sin(c*2.9),math.cos(c*2.9))).normalized();l2=.032
                else: c=cr[4];b=V3((-q*.030,-.006,.030));l1,l2=.036,.030;d1=V3((-q*lerp(.85,.35,c),-.35-.5*c,lerp(.55,.75,c))).normalized();d2=V3((-q*lerp(.55,-.5,c),-.35-.5*c,lerp(.8,.6,c))).normalized()
                m_=b+d1*l1;span(u,b,m_);span(v,m_,m_+d2*l2);j.location=m_;e_.location=m_+d2*l2

# ───────────── acting
REST=[((-.150,-.250,.085),(.35,-.75,.05),(0,.3,1.),(.45,.5,.55,.6,.5)),((.150,-.250,.085),(-.35,-.75,.05),(0,.3,1.),(.45,.5,.55,.6,.5))]
GEST=dict(open=[((-.215,-.300,.285),(-.45,-.55,.55),(.2,.75,.6),(.10,.12,.16,.22,.1)),((.215,-.300,.285),(.45,-.55,.55),(-.2,.75,.6),(.10,.12,.16,.22,.1))],
 point=[REST[0],((.200,-.300,.300),(.10,-.55,.80),(-.1,.8,.6),(.02,.95,1.,1.,.9))],
 chop=[((-.120,-.300,.215),(.25,-.85,.35),(1.,.1,.1),(.12,.14,.18,.22,.3)),((.120,-.300,.215),(-.25,-.85,.35),(-1.,.1,.1),(.12,.14,.18,.22,.3))],
 self_=[((-.055,-.225,.300),(.75,-.05,.45),(-.2,-1.,.0),(.2,.2,.25,.3,.3)),REST[1]],
 one=[((-.215,-.285,.290),(-.12,-.30,.95),(.1,.95,.3),(.10,.14,.20,.26,.2)),REST[1]])
def mix(A,B,q): return [tuple(tuple(lerp(x,y,q) for x,y in zip(u,v)) for u,v in zip(a,b)) for a,b in zip(A,B)]
def act(D,i):
    """D = drive.json of the shot; i = frame"""
    f=D['fps'];t=i/f;g=lambda k:D[k][min(i,len(D[k])-1)];r=lambda n,s=0:math.sin(n*12.9898+s*78.233+D['seed'])*43758.5453%1
    H_=[REST,None];hands=REST;E=[(0,'rest')]+[(e,n) for e,n in D['gest']]
    cur=REST
    for k,(e,n) in enumerate(E):
        tg=REST if n=='rest' else GEST[n];q=ease((t-e+.16)/.42);cur=mix(cur,tg,q) if q>0 else cur
    hands=[((p[0][0]+.006*math.sin(t*2.1+j),p[0][1]+.005*math.sin(t*1.7+j*2),p[0][2]+.006*math.sin(t*1.3+j)),)+tuple(p[1:]) for j,p in enumerate(cur)]
    b=0.;n=0;tb=.9+1.2*r(1)
    while tb<t+.3: q=(t-tb)/.17;b=max(b,1-abs(q*2-1) if 0<=q<=1 else 0);n+=1;tb+=1.9+2.2*r(n,2)
    nod=0.
    for e in D['emph']: q=(t-e)/.34;nod+=math.sin(math.pi*q) if 0<q<1 else 0
    slow=lambda s_,k: math.sin(t*k+s_)+.5*math.sin(t*k*1.73+s_*2)
    seg=int(t/1.7);gz=lerp(r(seg,5)-.5,r(seg+1,5)-.5,ease((t/1.7-seg)*7))*.10*(1 if r(seg,9)>.4 else 0)
    return dict(t=t,o=g('o'),w=g('w'),r=g('r'),sm=.35+.25*slow(1,.5),lean=.045+.02*slow(2,.55)-.02*nod,roll=.015*slow(4,.45),turn=.05*slow(3,.4)+D.get('turn',0),hx=-.02+.075*nod+.020*slow(5,.9),hy=.035*slow(6,.6),hz=.075*slow(7,.65)+D.get('look',0),gx=.0,gz=gz-D.get('look',0)*.5,blink=b,squint=.10+.10*g('o'),brow=.25+.8*nod*.6+.25*slow(8,.7),ang=.2,hands=hands)
def cam(e,to,lens,fst=0,focus=None):
    sc=bpy.context.scene;c=sc.camera or link(bpy.data.objects.new('cam',bpy.data.cameras.new('cam')));sc.camera=c;c.location=e;c.rotation_euler=(V3(to)-V3(e)).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;c.data.sensor_width=36;c.data.clip_start=.01;c.data.dof.use_dof=fst>0
    if fst: c.data.dof.aperture_fstop=fst;c.data.dof.focus_distance=focus or (V3(to)-V3(e)).length
def setup(w=1280,h=720,spp=16):
    sc=bpy.context.scene;sc.render.engine='CYCLES';cy=sc.cycles;cy.samples=spp;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.08;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_input_passes='RGB_ALBEDO_NORMAL';cy.max_bounces=4;cy.diffuse_bounces=2;cy.glossy_bounces=2;cy.transmission_bounces=2;cy.transparent_max_bounces=6;cy.sample_clamp_indirect=4;cy.caustics_reflective=cy.caustics_refractive=False;sc.render.use_persistent_data=True;sc.render.resolution_x,sc.render.resolution_y=w,h;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.render.image_settings.file_format='PNG';sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('TH','4'))

if __name__=='__main__':
    import time;L=S.light;S.reset();setup(640,360,12);bpy.context.scene.render.film_transparent=True;S.world((.05,.06,.075),(.02,.018,.016),1.)
    h=Host((0,0,0));L('AREA',(-1.0,-1.2,1.55),30,(1,.84,.66),.6,to=(0,0,.66));L('AREA',(1.0,.75,1.25),34,(.35,.75,.95),.35,to=(0,0,.7));L('AREA',(.8,-1.4,.7),4,(.8,.9,1),1.0,to=(0,0,.6))
    D=dict(fps=24,o=[.7],w=[.1],r=[0.],seed=1,gest=[(0.,'open')],emph=[.3]);cam((0.03,-2.1,.72),(0,0,.545),50)
    for k in map(int,sys.argv[2:]):
        o,w,r,g=((.8,.2,0,'open'),(.0,.1,0,'point'),(.4,-.2,.9,'chop'),(.35,.9,0,'one'))[k];t=time.time();D.update(o=[o],w=[w],r=[r],gest=[(0.,g)]);h.pose(act(D,20+k*30));bpy.context.scene.render.filepath=f'{sys.argv[1]}_{k}.png';bpy.ops.render.render(write_still=True);print('FRAME',time.time()-t,flush=True)
