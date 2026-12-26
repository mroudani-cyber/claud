"""a small block-world camera: real textures, sun shadows, torch and sky light, fog, players and animals from boxes, pictures in the world"""
import os;os.environ.setdefault('LP_NUM_THREADS','1')
import moderngl as mg,numpy as np,cv2,math
from pathlib import Path;from PIL import Image
H=Path(__file__).resolve().parent;MC=H.parent/'dream/assets/mc';W,HH=1080,1920
clamp=lambda x,a=0.,b=1.:min(b,max(a,x))
def ss(a,b,x): x=clamp((x-a)/(b-a) if b!=a else float(x>=a));return x*x*(3-2*x)
def eo(a,b,x,k=3): return 1-(1-clamp((x-a)/(b-a)))**k
lerp=lambda a,b,u:np.asarray(a,float)*(1-u)+np.asarray(b,float)*u
GR=(.50,.74,.32);LF=(.36,.62,.20)
# name: (top, side, bottom, kind, tint)   kind s solid, l leaves, x plant, w water, g glass, e glowing
T={'grass':('grass_block_top','@gside','dirt','s'),'snowy':('snow','grass_block_snow','dirt','s'),'log':('oak_log_top','oak_log','oak_log_top','s'),'birch':('birch_log_top','birch_log','birch_log_top','s'),'spruce':('spruce_log_top','spruce_log','spruce_log_top','s'),
'leaves':('oak_leaves',)*3+('l',),'sleaves':('spruce_leaves',)*3+('l',),'bleaves':('birch_leaves',)*3+('l',),'water':('water_still',)*3+('w',),'glass':('glass',)*3+('g',),'lamp':('redstone_lamp_on',)*3+('e',),'glow':('glowstone',)*3+('e',),'sealamp':('sea_lantern',)*3+('e',),'lava':('lava_still',)*3+('e',),
'path':('grass_path_top','grass_path_side','dirt','s'),'farm':('farmland_moist','dirt','dirt','s'),'craft':('crafting_table_top','crafting_table_side','oak_planks','s'),'furnace':('furnace_top','furnace_front','furnace_top','s'),'sandstone':('sandstone_top','sandstone','sandstone_bottom','s'),'tnt':('tnt_top','tnt_side','tnt_bottom','s'),
'hay':('hay_block_top','hay_block_side','hay_block_top','s'),'shelf':('oak_planks','bookshelf','oak_planks','s'),'slab':('smooth_stone','smooth_stone_slab_side','smooth_stone','s'),'quartz':('quartz_block_top','quartz_block_side','quartz_block_bottom','s'),'barrel':('barrel_top','barrel_side','barrel_bottom','s')}
for n in 'tall grass_ poppy dandelion fern cornflower oxeye_daisy azure_bluet dead_bush red_tulip'.split():
    if n not in('tall','grass_'): T[n]=(n,)*3+('x',)
T['cobweb']=('cobweb',)*3+('x',)
T['tallgrass']=('grass',)*3+('x',)
for i in range(4): T[f'pot{i}']=(f'potatoes_stage{i}',)*3+('x',)
VS='''#version 330
in vec3 p;in vec2 uv;in float lay;in vec3 n;in vec3 lt;in vec3 tn;uniform mat4 M;uniform mat4 S;out vec3 v;out vec2 u;flat out float L;out vec3 N;out vec3 l_;out vec3 t;out vec4 s;
void main(){v=p;u=uv;L=lay;N=n;l_=lt;t=tn;s=S*vec4(p,1);gl_Position=M*vec4(p,1);}'''
FS='''#version 330
in vec3 v;in vec2 u;flat in float L;in vec3 N;in vec3 l_;in vec3 t;in vec4 s;out vec4 o;uniform sampler2DArray A;uniform sampler2DShadow D;uniform vec3 eye,sun,sunc,sky,gnd,torch,fogc,fogs;uniform vec2 fog;uniform float al,cut,time,amb;uniform vec4 pl[4];uniform vec3 pc[4];
void main(){vec3 l=vec3(clamp(l_.x,0.,1.),clamp(l_.y,0.,1.),max(l_.z,0.));vec4 c=texture(A,vec3(u,L));if(c.a<cut)discard;vec3 k=pow(c.rgb*t,vec3(2.2));vec3 n=normalize(N);float nl=max(dot(n,sun),0.);vec3 q=s.xyz/s.w*.5+.5;float sh=0.;
if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){float b=.0007+.0012*(1.-nl);float r=.00045;sh=(texture(D,vec3(q.xy+vec2(r,r*.3),q.z-b))+texture(D,vec3(q.xy+vec2(-r,-r*.3),q.z-b))+texture(D,vec3(q.xy+vec2(r*.3,-r),q.z-b))+texture(D,vec3(q.xy+vec2(-r*.3,r),q.z-b)))*.25;}else sh=l.y;
float ao=.30+.70*l.x;vec3 e=sunc*nl*sh*smoothstep(.05,.5,l.y)+mix(gnd,sky,n.y*.5+.5)*l.y*l.y*ao*(1.-.14*abs(n.x))+torch*pow(l.z,2.2)*ao*(.95+.05*sin(time*9.));
e+=amb*vec3(.8,.9,1.1)*ao*(.75+.25*n.y);for(int i=0;i<4;i++){vec3 d=pl[i].xyz-v;float r=length(d);e+=pc[i]*max(dot(n,d/r)*.75+.25,0.)*pow(max(1.-r/pl[i].w,0.),2.)*ao;}
if(l.z>1.5)e=vec3(l.z-1.);vec3 x=k*e;vec3 dv=v-eye;float d=length(dv);float f=1.-exp(-pow(max(d-fog.x,0.)/fog.y,1.5));float g=pow(max(dot(dv/d,sun),0.),6.);x=mix(x,mix(fogc,fogs,g),f);o=vec4(x,al<1.?al:1.);}'''
BG='''#version 330
in vec2 a;out vec2 q;void main(){q=a;gl_Position=vec4(a,.99999,1);}'''
BF='''#version 330
in vec2 q;out vec4 o;uniform mat4 I;uniform vec3 eye,sun,zen,fogc,fogs;uniform float star,disc;float h(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453);}
void main(){vec4 w=I*vec4(q,1,1);vec3 d=normalize(w.xyz/w.w-eye);float u=pow(clamp(d.y*1.6,0.,1.),.7);vec3 c=mix(mix(fogc,fogs,pow(max(dot(d,sun),0.),6.)),zen,u);
if(star>0.&&d.y>0.){vec3 g=floor(d*90.);if(h(g)>.9965)c+=star*(.4+.6*h(g+3.));}
vec3 x=normalize(cross(vec3(0,1,0),sun)),y=cross(sun,x);if(disc>0.&&dot(d,sun)>0.){vec2 e=vec2(dot(d,x),dot(d,y));float m=max(abs(e.x),abs(e.y));if(m<.075)c=mix(c,vec3(3.2,3.,2.4)*disc,1.);}o=vec4(c,1);}'''
PF='''#version 330
in vec3 v;in vec2 u;flat in float L;in vec3 N;in vec3 l_;in vec3 t;in vec4 s;out vec4 o;uniform sampler2D P;uniform float gain,op,rev;uniform vec4 lamp;uniform vec3 lampc;uniform vec3 eye,fogc;uniform vec2 fog;
void main(){if(u.x>rev)discard;vec4 c=texture(P,u);c.a*=op;if(c.a<.02)discard;vec3 x=pow(c.rgb,vec3(2.2))*gain*t;if(lamp.w>0.){vec3 q=lamp.xyz-v;float r=length(q);x*=lampc*(max(dot(normalize(N),q/r),0.)*pow(max(1.-r/lamp.w,0.),1.4)*3.2)+vec3(.045,.05,.065);}float d=length(v-eye);float f=1.-exp(-pow(max(d-fog.x,0.)/fog.y,1.5));o=vec4(mix(x,fogc,f),c.a);}'''
F9='3f 2f 1f 3f 3f 3f';A9=('p','uv','lay','n','lt','tn')
DIR=[((0,1,0),(1,0,0),(0,0,-1)),((0,-1,0),(1,0,0),(0,0,1)),((0,0,1),(1,0,0),(0,1,0)),((0,0,-1),(-1,0,0),(0,1,0)),((1,0,0),(0,0,-1),(0,1,0)),((-1,0,0),(0,0,1),(0,1,0))]
def persp(f,a,n=.05,z=900.): t=1/math.tan(math.radians(f)/2);return np.array([[t/a,0,0,0],[0,t,0,0],[0,0,(z+n)/(n-z),2*z*n/(n-z)],[0,0,-1,0]])
def look(e,c,roll=0):
    e=np.asarray(e,float);f=np.asarray(c,float)-e;f/=np.linalg.norm(f);r=np.cross(f,(0,1,0));r/=np.linalg.norm(r)+1e-9;u=np.cross(r,f);a=math.radians(roll);r,u=r*math.cos(a)+u*math.sin(a),u*math.cos(a)-r*math.sin(a);M=np.eye(4);M[0,:3]=r;M[1,:3]=u;M[2,:3]=-f;M[:3,3]=-M[:3,:3]@e;return M
def rot(rx=0,ry=0,rz=0):
    a,b,c=(math.radians(x) for x in(rx,ry,rz));X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]);Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]);Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]);return Y@X@Z
LOOK=dict(day=dict(sun=(.45,.72,.38),sunc=(2.5,2.2,1.75),sky=(.62,.80,1.12),gnd=(.30,.29,.26),torch=(1.5,.85,.40),fogc=(.55,.74,.98),fogs=(.98,.90,.74),zen=(.13,.33,.80),fog=(45.,110.),star=0.,disc=1.),
 dusk=dict(sun=(.80,.22,.30),sunc=(3.1,1.55,.72),sky=(.42,.46,.80),gnd=(.22,.17,.17),torch=(1.8,.95,.42),fogc=(.62,.44,.50),fogs=(1.7,.82,.36),zen=(.10,.14,.38),fog=(30.,95.),star=.25,disc=1.),
 night=dict(sun=(-.35,.75,.45),sunc=(.20,.27,.46),sky=(.075,.10,.20),gnd=(.02,.025,.04),torch=(2.1,1.05,.42),fogc=(.012,.018,.040),fogs=(.03,.04,.08),zen=(.004,.007,.02),fog=(18.,60.),star=.9,disc=.35),
 cave=dict(sun=(.2,.9,.3),sunc=(0,0,0),sky=(.10,.12,.17),gnd=(.03,.03,.04),torch=(2.2,1.12,.46),fogc=(.004,.005,.008),fogs=(.004,.005,.008),zen=(0,0,0),fog=(9.,26.),star=0.,disc=0.),
 end=dict(sun=(.3,.85,-.4),sunc=(.95,.80,1.15),sky=(.40,.33,.55),gnd=(.14,.10,.20),torch=(1.2,.7,1.6),fogc=(.018,.010,.030),fogs=(.03,.015,.05),zen=(.004,.002,.010),fog=(35.,75.),star=.12,disc=0.),
 studio=dict(sun=(.5,.8,.6),sunc=(2.6,2.4,2.1),sky=(.55,.58,.68),gnd=(.12,.12,.14),torch=(1.8,.95,.42),fogc=(.004,.004,.005),fogs=(.004,.004,.005),zen=(.004,.004,.005),fog=(16.,26.),star=0.,disc=0.))
class Eng:
    def __init__(s,w=W,h=HH,ms=4):
        s.c=c=mg.create_context(standalone=True,backend='egl');s.w,s.h=w,h;c.enable(mg.DEPTH_TEST);s.P=c.program(VS,FS);s.B=c.program(BG,BF);s.Q=c.program(VS,PF);s.ms=ms
        s.fm=c.framebuffer([c.renderbuffer((w,h),4,ms,dtype='f2')],c.depth_renderbuffer((w,h),ms)) if ms else None;s.tx=c.texture((w,h),4,dtype='f2');s.dt=c.depth_texture((w,h));s.fb=c.framebuffer([s.tx],s.dt)
        s.sd=c.depth_texture((3072,3072));s.sd.compare_func='<=';s.sf=c.framebuffer([],s.sd);s.bv=c.vertex_array(s.B,[(c.buffer(np.array([-1,-1,3,-1,-1,3],'f4').tobytes()),'2f','a')]);s.lay={};s.im=[];s.ent={};s.ei=[];s.arr=s.ea=None;s.pics={};s.dyn=c.buffer(reserve=24_000_000,dynamic=True);s.dv=c.vertex_array(s.P,[(s.dyn,F9,*A9)]);s.qb=c.buffer(reserve=6*15*4,dynamic=True);s.qv=c.vertex_array(s.Q,[(s.qb,'3f 2f 1f 3f 3f 3f',*[a if a in s.Q else a for a in A9])]) if all(a in s.Q for a in A9) else None
        if s.qv is None: f=[];a=[];[(f.append(x if n in s.Q else x[0]+'x4' if n!='lay' else '1x4'),a.append(n) if n in s.Q else None) for x,n in zip(F9.split(),A9)];f=[('%dx4'%int(x[0])) if x.endswith('x4') else x for x in f];s.qv=c.vertex_array(s.Q,[(s.qb,' '.join(f),*a)])
        s.static=[]
    def tex(s,n):                                                             # a block or item picture → its layer
        if n in s.lay: return s.lay[n]
        if n=='@gside':
            a=Image.open(MC/'block/grass_block_side.png').convert('RGBA');b=np.array(Image.open(MC/'block/grass_block_side_overlay.png').convert('RGBA')).astype(float);b[...,:3]*=GR;a.alpha_composite(Image.fromarray(b.astype(np.uint8)));i=a
        elif n.startswith('#'): i=Image.new('RGBA',(16,16),tuple(int(n[k:k+2],16) for k in(1,3,5))+(255,))
        else:
            f=MC/f'block/{n}.png';f=f if f.exists() else MC/f'item/{n}.png';i=Image.open(f).convert('RGBA');i=i.crop((0,0,i.width,i.width)).resize((16,16),0)
        a=np.array(i);m=a[...,3]>0
        if m.any() and not m.all(): a[~m,:3]=a[m,:3].mean(0)
        s.lay[n]=len(s.im);s.im.append(a);s.arr=None;return s.lay[n]
    def skin(s,n): return s.etex(n,H/f'assets/skin/{n}.png')
    def etex(s,n,f=None):
        if n in s.ent: return s.ent[n]
        i=Image.open(f or MC/f'entity/{n}.png').convert('RGBA');q=Image.new('RGBA',(64,64));q.paste(i.crop((0,0,64,min(64,i.height))),(0,0))
        if i.height==32 and (f or n in('steve',)):                                 # an old skin: the left arm and leg are the right ones, turned over
            for (a,b),(c,d),wd in(((0,16),(16,48),4),((40,16),(32,48),4)):
                for x0,y0,w_,h_,x1 in((wd,0,wd,wd,wd),(2*wd,0,wd,wd,2*wd),(0,wd,wd,12,2*wd),(wd,wd,wd,12,wd),(2*wd,wd,wd,12,0),(3*wd,wd,wd,12,3*wd)): q.paste(i.crop((a+x0,b+y0,a+x0+w_,b+y0+h_)).transpose(Image.FLIP_LEFT_RIGHT),(c+x1,d+y0))
            k=np.array(q)[:16,32:,3]
            if (k[8:]>0).all(): q.paste((0,0,0,0),(32,0,64,16))
        s.ent[n]=len(s.ei);s.ei.append(np.array(q));s.ea=None;return s.ent[n]
    def ready(s):
        if s.arr is None:
            s.arr=s.c.texture_array((16,16,len(s.im)),4,np.stack(s.im).tobytes());s.arr.build_mipmaps();s.arr.filter=(mg.NEAREST_MIPMAP_LINEAR,mg.NEAREST);s.arr.repeat_x=s.arr.repeat_y=True
        if s.ea is None and s.ei: s.ea=s.c.texture_array((64,64,len(s.ei)),4,np.stack(s.ei).tobytes());s.ea.filter=(mg.NEAREST,mg.NEAREST)
    def world(s,w): s.static=[(k,s.c.vertex_array(s.P,[(s.c.buffer(v.astype('f4').tobytes()),F9,*A9)]),len(v)) for k,v in w.mesh(s).items() if len(v)];s.cur=w;return s
    def pic(s,n,img=None,mip=True):
        if img is not None or n not in s.pics:
            a=np.array(img.convert('RGBA')) if isinstance(img,Image.Image) else img;o=s.pics.get(n)
            if o and o.size==(a.shape[1],a.shape[0]): o.write(a.tobytes());o.build_mipmaps();return
            t=s.c.texture((a.shape[1],a.shape[0]),4,a.tobytes());t.build_mipmaps();t.filter=(mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR);t.anisotropy=8;s.pics[n]=t
    def frame(s,cam,look,ents=(),pics=(),lights=(),time=0.,shad=60.,over=None,lamp=None):
        """cam (eye, target, fov[, roll]); ents vertex arrays; pics (name, 4 corners from lower left round, gain, opacity) → linear rgb f16, depth"""
        s.ready();c=s.c;L=dict(LOOK[look]) if isinstance(look,str) else dict(look);L.update(over or {});e,t,f=cam[:3];V=look_=globals()['look'](e,t,cam[3] if len(cam)>3 else 0);M=persp(f,s.w/s.h)@V;sun=np.array(L['sun'],float);sun/=np.linalg.norm(sun)
        q=np.array(t,float);d=q-np.array(e,float);n=np.linalg.norm(d);mid=np.array(e,float)+d/n*min(n,shad*.6);r=shad/1536*2;SV=globals()['look'](sun*200,(0,0,0));m=SV[:3,:3]@mid;m[:2]=np.round(m[:2]/r)*r;O=np.eye(4);O[0,0]=O[1,1]=1/shad;O[2,2]=-1/200.;SV[:2,3]-=m[:2];SV[2,3]=-m[2];S=O@SV
        E=[x for x in ents if len(x[1])];off={};k=0
        for kind in('b','e'):
            D=[x[1] for x in E if x[0]==kind];D=np.concatenate(D).astype('f4') if D else np.zeros((0,15),'f4');s.dyn.write(D.tobytes(),k*60);off[kind]=(k,len(D));k+=len(D)
        P=s.P
        def draw(sh):
            s.arr.use(0);P['cut'].value=.5
            for kd,va,cnt in s.static:
                if kd=='o' or (kd=='c'): va.render(vertices=cnt)
            if off['b'][1]: s.dv.render(vertices=off['b'][1],first=off['b'][0])
            if off['e'][1]: s.ea.use(0);P['cut'].value=.1;s.dv.render(vertices=off['e'][1],first=off['e'][0]);s.arr.use(0);P['cut'].value=.5
        P['A'].value=0;P['D'].value=1;P['S'].write(S.T.astype('f4').tobytes());P['al'].value=1.
        if max(L['sunc'])>0: s.sf.use();s.sf.clear(depth=1.);P['M'].write(S.T.astype('f4').tobytes());draw(1)
        else: s.sf.use();s.sf.clear(depth=1.)
        tgt=s.fm or s.fb;tgt.use();tgt.clear(depth=1.)
        for p in(s.B,P,s.Q):
            for k_,v in dict(eye=tuple(e),sun=tuple(sun),fogc=L['fogc'],fogs=L['fogs'],zen=L['zen'],star=L['star'],disc=L['disc'],sunc=L['sunc'],sky=L['sky'],gnd=L['gnd'],torch=L['torch'],fog=L['fog'],time=time,amb=L.get('amb',0.)).items():
                if k_ in p: p[k_].value=v
        s.B['I'].write(np.linalg.inv(M).T.astype('f4').tobytes());s.bv.render(vertices=3);P['M'].write(M.T.astype('f4').tobytes());s.sd.use(1)
        l=[(*a,b,*k_) for a,b,k_ in lights][:4]+[(0,-999,0,1,0,0,0)]*4;P['pl'].write(np.array([x[:4] for x in l[:4]],'f4').tobytes());P['pc'].write(np.array([x[4:] for x in l[:4]],'f4').tobytes());draw(0)
        c.enable(mg.BLEND);P['al'].value=.80;P['cut'].value=.0
        for kd,va,cnt in s.static:
            if kd=='w': va.render(vertices=cnt)
        P['al'].value=1.;s.Q['M'].write(M.T.astype('f4').tobytes());s.Q['P'].value=0
        for n,q,*g in pics:
            q=np.asarray(q,float);uv=[(0,1),(1,1),(1,0),(0,0)];v=np.zeros((6,15),'f4');
            for j,i in enumerate((0,1,2,0,2,3)): v[j,:3]=q[i];v[j,3:5]=uv[i];v[j,12:]=g[2] if len(g)>2 and g[2] is not None else 1;v[j,6:9]=np.cross(q[1]-q[0],q[3]-q[0])/(np.linalg.norm(np.cross(q[1]-q[0],q[3]-q[0]))+1e-9)
            s.qb.write(v.tobytes());s.pics[n].use(0);s.Q['gain'].value=g[0] if g else 1.;s.Q['op'].value=g[1] if len(g)>1 else 1.;s.Q['rev'].value=g[3] if len(g)>3 else 2.;ink=str(n).endswith('_hl');c.blend_func=(mg.DST_COLOR,mg.ZERO) if ink else (mg.SRC_ALPHA,mg.ONE_MINUS_SRC_ALPHA);s.Q['gain'].value=1. if ink else s.Q['gain'].value;s.Q['lamp'].value=tuple(lamp[0]) if lamp and not ink else (0,0,0,0);s.Q['lampc'].value=tuple(lamp[1]) if lamp else (1,1,1);s.qv.render(vertices=6)
        c.blend_func=(mg.SRC_ALPHA,mg.ONE_MINUS_SRC_ALPHA);c.disable(mg.BLEND)
        if s.fm: c.copy_framebuffer(s.fb,s.fm)
        a=np.frombuffer(s.tx.read(),'f2').reshape(s.h,s.w,4)[::-1,:,:3].astype(np.float32);z=np.frombuffer(s.dt.read(),'f4').reshape(s.h,s.w)[::-1] if s.wantz else None;s.M=M;return a,(2*900*.05/(900.05-(2*z-1)*899.95) if z is not None else None)
    wantz=False
    def scr(s,p): q=s.M@np.array([*p,1.]);return (q[0]/q[3]*.5+.5)*W,(.5-q[1]/q[3]*.5)*HH,q[3]
class World:
    def __init__(s,x,y,z): s.n=['air'];s.b=np.zeros((x,y,z),np.uint8);s.bx=[];s.lamps=[];s.o=np.zeros(3)
    def id(s,n):
        if n is None or n=='air': return 0
        if n not in s.n: s.n.append(n)
        return s.n.index(n)
    def fill(s,a,b,n): x0,y0,z0=(max(0,int(v)) for v in a);x1,y1,z1=(int(v) for v in b);s.b[x0:x1+1,y0:y1+1,z0:z1+1]=s.id(n)
    def set(s,x,y,z,n):
        if all(0<=v<m for v,m in zip((x,y,z),s.b.shape)): s.b[int(x),int(y),int(z)]=s.id(n)
    def get(s,x,y,z): return s.n[s.b[int(x),int(y),int(z)]]
    def box(s,lo,hi,t,tint=1.,glow=0.,uv=None): s.bx.append((lo,hi,t,tint,glow,uv))                   # a piece smaller than a block
    def torch(s,x,y,z,n=14,wall=None): s.box((x+.4375,y,z+.4375),(x+.5625,y+.625,z+.5625),'torch',glow=1.6,uv=(7,6,9,16));s.lamps.append((int(x),int(y),int(z),n))
    def top(s,x,z): c=np.nonzero(s.b[int(x),:,int(z)])[0];return int(c.max())+1 if len(c) else 0
    def tree(s,x,z,h=5,log='log',lf='leaves',y=None):
        y=s.top(x,z) if y is None else y
        for k in range(-3,1):
            r=2 if k<-1 else 1
            for i in range(-r,r+1):
                for j in range(-r,r+1):
                    if abs(i)==r and abs(j)==r and (k==0 or (x*7+z*3+k+i*j)%3==0): continue
                    if 0<=x+i<s.b.shape[0] and 0<=z+j<s.b.shape[2] and 0<=y+h+k<s.b.shape[1] and s.b[x+i,y+h+k,z+j]==0: s.set(x+i,y+h+k,z+j,lf)
        s.fill((x,y,z),(x,y+h-1,z),log)
    def info(s,e):
        I=[]
        for n in s.n:
            if n=='air': I.append(None);continue
            t=T.get(n) or (n,n,n,'s');I.append((e.tex(t[0]),e.tex(t[1]),e.tex(t[2]),t[3]))
        return I
    def mesh(s,e):
        I=s.info(e);b=np.pad(s.b,1);K=np.array([' ' if i is None else i[3] for i in I]);op=np.isin(K,['s','e'])[b];n3=b.shape
        lamp=np.zeros(n3,np.float32);lamp[(K=='e')[b]]=15
        for x,y,z,v in s.lamps: lamp[x+1,y+1,z+1]=max(lamp[x+1,y+1,z+1],v)
        tr=~op
        def flood(L,k):
            for _ in range(k):
                m=L.copy()
                for ax in range(3): r=np.roll(L,1,ax);np.maximum(m,r-1,m);r=np.roll(L,-1,ax);np.maximum(m,r-1,m)
                m[~tr&(L<15)]=0;L=np.maximum(m,L)
            return L
        blk=flood(lamp,14)/15;sk=np.where(np.cumprod(~op[:,::-1],1)[:,::-1]>0,15.,0.).astype(np.float32);sk[(K=='l')[b]]=np.minimum(sk[(K=='l')[b]],13);sky=flood(sk,13)/15;s.sky,s.blk=sky,blk
        R=dict(o=[],w=[]);tint=np.ones((len(I),6,3),np.float32)
        for i,n in enumerate(s.n):
            if n in('grass',): tint[i,0]=GR
            if n in('tallgrass','fern'): tint[i]=GR
            if n in('leaves','sleaves','bleaves'): tint[i]={'leaves':LF,'sleaves':(.38,.56,.36),'bleaves':(.50,.66,.32)}[n]
            if n=='water': tint[i]=(.17,.36,.74)
        ly=np.array([[0]*6 if i is None else [i[0],i[2],i[1],i[1],i[1],i[1]] for i in I],np.float32)
        for f,(n,u,v) in enumerate(DIR):
            nb=np.roll(b,tuple(-k for k in n),(0,1,2));no=np.roll(op,tuple(-k for k in n),(0,1,2));kb=K[b]
            for key,mask in(('o',np.isin(kb,['s','e'])&~no|(np.isin(kb,['l','g'])&~no&(nb!=b))),('w',(kb=='w')&(K[nb]!='w')&~no)):
                mask=mask.copy();mask[0]=mask[-1]=False;mask[:,0]=mask[:,-1]=False;mask[:,:,0]=mask[:,:,-1]=False
                P=np.argwhere(mask)
                if not len(P): continue
                ids=b[P[:,0],P[:,1],P[:,2]];n_,u_,v_=(np.array(k) for k in(n,u,v));F=P+n_;C=[]
                g=lambda A,Q:A[np.clip(Q[:,0],0,n3[0]-1),np.clip(Q[:,1],0,n3[1]-1),np.clip(Q[:,2],0,n3[2]-1)]
                for a,c_ in((-1,-1),(1,-1),(1,1),(-1,1)):
                    q=[F,F+a*u_,F+c_*v_,F+a*u_+c_*v_];o=[g(op,k).astype(np.float32) for k in q];ao=1-(o[1]+o[2]+np.maximum(o[3],o[1]*o[2]))/3;w=[1-k for k in o];w[3]=w[3]*(1-o[1]*o[2]);tt=sum(w)+1e-6
                    p=(P-1)+.5+.5*n_+.5*a*u_+.5*c_*v_;V=np.zeros((len(P),15),np.float32);V[:,:3]=p;V[:,3]=(a+1)/2;V[:,4]=(1-c_)/2;V[:,5]=ly[ids,f];V[:,6:9]=n;V[:,9]=ao;V[:,10]=sum(g(sky,k)*x for k,x in zip(q,w))/tt;V[:,11]=sum(g(blk,k)*x for k,x in zip(q,w))/tt;V[:,12:]=tint[ids,f]
                    V[K[ids]=='e',11]=2.5
                    if key=='w' and f==0: V[:,1]-=.12
                    C.append(V)
                C=np.stack(C,1);fl=(C[:,0,9]+C[:,2,9]<C[:,1,9]+C[:,3,9]);i1=np.array([0,1,2,0,2,3]);i2=np.array([1,2,3,1,3,0]);R[key].append(np.where(fl[:,None,None],C[:,i2],C[:,i1]).reshape(-1,15))
        P=np.argwhere(K[b]=='x')
        if len(P):
            ids=b[P[:,0],P[:,1],P[:,2]]
            for (x0,z0),(x1,z1) in(((.1,.1),(.9,.9)),((.1,.9),(.9,.1))):
                C=[]
                for (x,z,y,uu,vv) in((x0,z0,0,0,1),(x1,z1,0,1,1),(x1,z1,1,1,0),(x0,z0,1,0,0)):
                    V=np.zeros((len(P),15),np.float32);V[:,:3]=P-1+np.array([x,y,z]);V[:,3]=uu;V[:,4]=vv;V[:,5]=ly[ids,2];V[:,6:9]=(0,1,0);V[:,9]=.75+.25*y;V[:,10]=sky[P[:,0],P[:,1],P[:,2]];V[:,11]=blk[P[:,0],P[:,1],P[:,2]];V[:,12:]=tint[ids,2];C.append(V)
                R['o'].append(np.stack(C,1)[:,[0,1,2,0,2,3]].reshape(-1,15))
        for q in s.bx: R['o'].append(bx(e,*q,at=s))
        return {k:np.concatenate(v) if v else np.zeros((0,15)) for k,v in R.items()}
    def light(s,p):
        i=tuple(int(np.clip(math.floor(v)+1,0,m-1)) for v,m in zip(p,s.sky.shape));return float(s.sky[i]),float(s.blk[i])
def quad(p,uv,lay,n,lt,tn=1.):
    v=np.zeros((6,15),np.float32)
    for j,i in enumerate((0,1,2,0,2,3)): v[j,:3]=p[i];v[j,3:5]=uv[i];v[j,5]=lay
    v[:,6:9]=n;v[:,9:12]=lt;v[:,12:]=tn;return v
def bx(e,lo,hi,t,tint=1.,glow=0.,uv=None,at=None,R=None,piv=None,lt=None):
    """a textured box anywhere; the picture lies on it as on a block"""
    lo,hi=np.array(lo,float),np.array(hi,float);c=(lo+hi)/2;h=(hi-lo)/2;o=[];L=lt or ((1.,*at.light(c)) if at is not None and hasattr(at,'sky') else (1.,1.,0.))
    if glow: L=(1.,1.,1.+glow)
    for f,(n,u,v) in enumerate(DIR):
        n,u,v=(np.array(k,float) for k in(n,u,v));P=[c+n*h+a*u*h+b*v*h for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];tt=t if isinstance(t,str) else t[0 if f==0 else 2 if f==1 else 1]
        if uv: a,b,g,d=[k/16 for k in uv];U=[(a,d),(g,d),(g,b),(a,b)] if f>1 else [(a,b+(g-a)),(g,b+(g-a)),(g,b),(a,b)]
        else:
            fu=lambda p:(p@np.abs(u));fv=lambda p:(p@np.abs(v));bu,bv=math.floor(min(fu(lo),fu(hi))+1e-6),math.floor(min(fv(lo),fv(hi))+1e-6);U=[((fu(p)-bu) if u.sum()>0 else 1-(fu(p)-bu),1-(fv(p)-bv) if v.sum()>0 else (fv(p)-bv)) for p in P]
        if R is not None: P=[R@(p-piv)+piv for p in P];n=R@n
        o.append(quad(P,U,e.tex(tt),n,L,tint))
    return np.concatenate(o)
# characters: part = (u, v, (w,h,d) texture size, (x,y,z) lowest corner from the joint, joint, inflate) in pixels, facing +z
def part(lay,uv,sz,lo,piv,R,inf=0.,mir=False,wh=(64,64)):
    (u,v),(w,h,d)=uv,sz;x0,y0,z0=(lo[0]-inf,lo[1]-inf,lo[2]-inf);x1,y1,z1=lo[0]+w+inf,lo[1]+h+inf,lo[2]+d+inf;q=lambda a,b,c,e:[(a/64,(b+e)/64),((a+c)/64,(b+e)/64),((a+c)/64,b/64),(a/64,b/64)];o=[];EPS=.02
    for n,P,(a,b,c,e) in(((0,0,1),[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],(u+d,v+d,w,h)),((0,0,-1),[(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],(u+2*d+w,v+d,w,h)),((-1,0,0),[(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],(u,v+d,d,h)),((1,0,0),[(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)],(u+d+w,v+d,d,h)),
        ((0,1,0),[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],(u+d,v,w,d)),((0,-1,0),[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],(u+d+w,v,w,d))):
        o.append(([R@np.array(p,float)+piv for p in P],[(k+(EPS if k<(a+c/2)/64 else -EPS)/64,m+(EPS if m<(b+e/2)/64 else -EPS)/64) for k,m in q(a,b,c,e)],R@np.array(n,float)))
    return [(p,k,lay,n) for p,k,n in o]
def human(e,skin,arms=(0,0),legs=(0,0),head=(0,0),bend=0,armz=(0,0),layer2=True,kid=False,hr=0):
    l=e.ent[skin];o=[];B=rot(bend)
    def add(uv,sz,lo,piv,R,inf=0.): p=B@np.array(piv,float) if piv[1]>12 else np.array(piv,float);o.extend(part(l,uv,sz,lo,p+np.array([0,12,0])-B@np.array([0,12,0]) if piv[1]>12 else p,(B if piv[1]>12 else np.eye(3))@R,inf))
    hd=rot(head[0],head[1],hr);a=rot(arms[0],0,-armz[0]);b=rot(arms[1],0,armz[1])
    add((0,0),(8,8,8),(-4,0,-4),(0,24,0),hd);add((16,16),(8,12,4),(-4,-12,-2),(0,24,0),np.eye(3));add((40,16),(4,12,4),(-2,-10,-2),(-6,22,0),a);add((32,48),(4,12,4),(-2,-10,-2),(6,22,0),b);add((0,16),(4,12,4),(-2,-12,-2),(-2,12,0),rot(legs[0]));add((16,48),(4,12,4),(-2,-12,-2),(2,12,0),rot(legs[1]))
    if layer2: add((32,0),(8,8,8),(-4,0,-4),(0,24,0),hd,.5);add((16,32),(8,12,4),(-4,-12,-2),(0,24,0),np.eye(3),.25);add((40,32),(4,12,4),(-2,-10,-2),(-6,22,0),a,.25);add((48,48),(4,12,4),(-2,-10,-2),(6,22,0),b,.25);add((0,32),(4,12,4),(-2,-12,-2),(-2,12,0),rot(legs[0]),.25);add((0,48),(4,12,4),(-2,-12,-2),(2,12,0),rot(legs[1]),.25)
    return o
def quadr(e,t,legs=0.,head=(0,0),body='pig'):
    l=e.ent[t];o=[]
    if body=='pig': H_,bs,by,lg,hp=((0,0),(8,8,8),(-4,-4,0)),((28,8),(10,16,8)),6,6,(0,12,6)
    else: H_,bs,by,lg,hp=((0,0),(8,8,6),(-4,-4,0)),((18,4),(12,18,10)),12,12,(0,20,8)
    o+=part(l,*H_,np.array(hp,float),rot(*head));w,h,d=bs[1];o+=part(l,bs[0],bs[1],(-w/2,-h/2,-d/2),np.array([0,by+d/2,0.]),rot(90))
    if body=='pig': o+=part(l,(16,16),(4,3,1),(-2,-3,8),np.array(hp,float),rot(*head))
    for x,z,s in((-3,5,1),(3,5,-1),(-3,-7+2,-1),(3,-7+2,1)): o+=part(l,(0,16),(4,lg,4),(-2,-lg,-2),np.array([x if body=='pig' else x*1.33,lg,z]),rot(legs*s))
    return o
def creeper(e,legs=0.,head=(0,0),inf=0.):
    l=e.ent['creeper/creeper'];o=part(l,(0,0),(8,8,8),(-4,0,-4),np.array([0,18.,0]),rot(*head),inf)+part(l,(16,16),(8,12,4),(-4,-12,-2),np.array([0,18.,0]),np.eye(3),inf)
    for x,z,s in((-2,4,1),(2,4,-1),(-2,-4,-1),(2,-4,1)): o+=part(l,(0,16),(4,6,4),(-2,-6,-2),np.array([x,6.,z]),rot(legs*s),inf)
    return o
def spider(e,t=0.):
    l=e.ent['spider/spider'];o=part(l,(32,4),(8,8,8),(-4,-4,0),np.array([0,9.,3]),np.eye(3))+part(l,(0,0),(6,6,6),(-3,-3,-3),np.array([0,9.,0]),np.eye(3))+part(l,(0,12),(10,8,12),(-5,-4,-12),np.array([0,9.,-3]),np.eye(3))
    for i in range(4):
        for s in(-1,1): a=(45,15,-15,-45)[i]+14*math.sin(t*14+i*1.6)*s;o+=part(l,(18,0),(16,2,2),((0 if s>0 else -16),-1,-1),np.array([4.*s,9.,1.5-i]),rot(0,-a*s,0)@rot(0,0,-34*s))
    return o
def place(P,pos,yaw=0,size=1.,lt=(1.,1.,0.),tn=1.,R=None):
    """model pixels → the world"""
    if R is None: R=rot(0,yaw)
    R=R*(size/16);p=np.array(pos,float);return ('e',np.concatenate([quad([R@np.asarray(k)+p for k in q],u,l,(R@n)/np.linalg.norm(R@n),lt,tn) for q,u,l,n in P]))
def item(e,n,pos,size=.6,yaw=0,lt=(1.,1.,0.),R=None,thick=1/16):
    """an item as the game shows it: a flat picture one pixel thick"""
    l=e.tex(n);a=e.im[l][...,3]>127;R=(rot(0,yaw) if R is None else R)*size;p0=np.array(pos,float);o=[];t=thick/2;f=lambda x,y,z:R@np.array([x-.5,.5-y,z])+p0;N=R/size
    o.append(quad([f(0,1,t),f(1,1,t),f(1,0,t),f(0,0,t)],[(0,1),(1,1),(1,0),(0,0)],l,N@np.array([0,0,1.]),lt));o.append(quad([f(1,1,-t),f(0,1,-t),f(0,0,-t),f(1,0,-t)],[(1,1),(0,1),(0,0),(1,0)],l,N@np.array([0,0,-1.]),lt))
    for y in range(16):
        for x in range(16):
            if not a[y,x]: continue
            u=[((x+.5)/16,(y+.5)/16)]*4;X,Y,x1,y1=x/16,y/16,(x+1)/16,(y+1)/16
            if x==0 or not a[y,x-1]: o.append(quad([f(X,y1,-t),f(X,y1,t),f(X,Y,t),f(X,Y,-t)],u,l,N@np.array([-1.,0,0]),lt))
            if x==15 or not a[y,x+1]: o.append(quad([f(x1,y1,t),f(x1,y1,-t),f(x1,Y,-t),f(x1,Y,t)],u,l,N@np.array([1.,0,0]),lt))
            if y==0 or not a[y-1,x]: o.append(quad([f(X,Y,t),f(x1,Y,t),f(x1,Y,-t),f(X,Y,-t)],u,l,N@np.array([0,1.,0]),lt))
            if y==15 or not a[y+1,x]: o.append(quad([f(X,y1,-t),f(x1,y1,-t),f(x1,y1,t),f(X,y1,t)],u,l,N@np.array([0,-1.,0]),lt))
    return ('b',np.concatenate(o))
def noise(w,d,sc,seed): r=np.random.default_rng(seed);g=r.random((int(d/sc)+4,int(w/sc)+4)).astype(np.float32);return cv2.resize(g,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)[:d,:w].T
def hills(x,z,seed,base=20,amp=14): return (base+amp*(noise(x,z,34,seed)-.5)*1.6+amp*.35*(noise(x,z,13,seed+1)-.5)+1.6*(noise(x,z,6,seed+2)-.5)).astype(int)
def land(w,h,water=None,top='grass',under='dirt',flowers=.05,seed=1):
    X,Y,Z=w.b.shape;y=np.arange(Y)[None,:,None];hh=h[:,None,:];r=np.random.default_rng(seed);w.b[np.broadcast_to(y<hh-4,w.b.shape)]=w.id('stone');w.b[np.broadcast_to((y>=hh-4)&(y<hh),w.b.shape)]=w.id(under);w.b[np.broadcast_to(y==hh,w.b.shape)]=w.id(top)
    if water is not None: w.b[np.broadcast_to((y==hh)&(hh<=water),w.b.shape)]=w.id('sand');w.b[np.broadcast_to((y>hh)&(y<=water),w.b.shape)]=w.id('water')
    if flowers:
        q=r.random((X,Z))
        for i,j in np.argwhere(q<flowers+.12):
            if h[i,j]+1<Y and (water is None or h[i,j]>water): w.b[i,h[i,j]+1,j]=w.id('tallgrass' if q[i,j]<.12 else ['poppy','dandelion','oxeye_daisy','cornflower'][int(q[i,j]*9999)%4]) if q[i,j]<.12 or q[i,j]>.12+flowers*.6 else 0
