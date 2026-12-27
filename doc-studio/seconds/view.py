"""flat pictures standing in a dark room, seen by a real camera: depth, lens blur, soft shadows, an open shutter"""
import math,numpy as np,moderngl
import os
OUT=int(os.environ.get('TS_OUT',30));MAXS=int(os.environ.get('TS_SUB',24))
W,HH,FPS=int(os.environ.get('TS_W',1920)),int(os.environ.get('TS_H',1080)),60
VS='''#version 330
uniform mat4 M;in vec2 p;out vec2 uv;void main(){uv=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=M*vec4(p,0,1);}'''
FS='''#version 330
uniform sampler2D T;uniform float blur,al,gain,reveal,shadow;uniform vec3 tint;uniform vec2 sz,win;uniform float NS,ph;in vec2 uv0;out vec4 o;vec2 uv;
vec4 S(vec2 u,float l){vec4 c=textureLod(T,u,l);vec2 b=step(vec2(0),u)*step(u,vec2(1));return c*b.x*b.y;}
void main(){uv=vec2(uv0.x,win.x+uv0.y*win.y);vec4 c;if(blur<.6){c=texture(T,uv);vec2 b=step(vec2(0),uv)*step(uv,vec2(1));c*=b.x*b.y;}else{c=vec4(0);float w=0.,l=max(0.,log2(blur*.42));l+=.5*log2(40./NS)*.5;int n=int(NS);for(int i=0;i<n;i++){float r=sqrt((float(i)+.5)/NS),a=float(i)*2.399963+ph;c+=S(uv+vec2(cos(a),sin(a))*r*blur/sz,l);w+=1.;}c/=w;}
 if(reveal<1.)c*=smoothstep(uv.x-.02,uv.x+.02,reveal*1.04-.02);if(shadow>.5)o=vec4(0,0,0,c.a*al);else o=vec4(c.rgb*gain*tint,c.a)*al;}'''
F2='''#version 330
uniform sampler2D T;uniform float t,n,fade;in vec2 uv;out vec4 o;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+t)*43758.5453);}
void main(){vec2 u=vec2(uv.x,1.-uv.y);vec3 c=texture(T,u).rgb/n;c=pow(max(c,0.),vec3(1./2.2));vec2 d=uv-.5;c*=1.-.42*pow(length(d*vec2(1.05,1.))*1.28,2.6);c+=(h(floor(uv*vec2(1280,720)))-.5)*.022*(.35+c);o=vec4(c*fade,1);}'''
def look(e,a,fov,roll=0.):
    e,a=np.array(e,float),np.array(a,float);f=a-e;f/=np.linalg.norm(f);up=np.array([math.sin(roll),math.cos(roll),0.]);s=np.cross(f,up);s/=np.linalg.norm(s);u=np.cross(s,f);V=np.eye(4);V[0,:3],V[1,:3],V[2,:3]=s,u,-f;V[:3,3]=-V[:3,:3]@e;t=1/math.tan(math.radians(fov)/2);n,k=.05,200.;P=np.zeros((4,4));P[0,0]=t*HH/W;P[1,1]=t;P[2,2]=(k+n)/(n-k);P[2,3]=2*k*n/(n-k);P[3,2]=-1;return P@V,V
class View:
    def __init__(s):
        s.c=moderngl.create_standalone_context(backend='egl');c=s.c;s.p=c.program(vertex_shader=VS.replace('uv','uv0'),fragment_shader=FS);s.f=c.program(vertex_shader=VS,fragment_shader=F2);b=c.buffer(np.array([-1,-1,1,-1,-1,1,1,1],np.float32).tobytes());s.v=c.vertex_array(s.p,[(b,'2f','p')]);s.w=c.vertex_array(s.f,[(b,'2f','p')]);s.acc=c.texture((W,HH),4,dtype='f2');s.one=c.texture((W,HH),4,dtype='f2');s.fa,s.fo=c.framebuffer([s.acc]),c.framebuffer([s.one]);s.out=c.framebuffer([c.texture((W,HH),3)]);s.T={}
    def tex(s,k,im):
        if k in s.T: return
        a=np.asarray(im.convert('RGBA'),np.float32)/255;a=np.dstack([a[...,:3]**2.2*a[...,3:],a[...,3]]);t=s.c.texture((im.width,im.height),4,a.astype(np.float16).tobytes(),dtype='f2');t.build_mipmaps();t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR);t.anisotropy=8.;s.T[k]=t
    def draw(s,cam,L,scale=1.):
        """cam: eye, look at, fov, roll, focus distance, aperture.   L: dicts k x y z w (r tilt turn a g reveal sh)"""
        e,a,fov,roll,foc,ap=cam;P,V=look(e,a,fov,roll);c=s.c;c.enable(moderngl.BLEND);c.blend_func=(moderngl.ONE,moderngl.ONE_MINUS_SRC_ALPHA);O=[]
        for l in L:
            if l.get('a',1.)<=.002: continue
            p=l.get('at');O.append((-(V@np.array([l['x'],l['y'],l['z'],1.]))[2],l,-(V@np.array([*p,1.]))[2] if p else None))
        O.sort(key=lambda q:(-round(q[0] if q[2] is None else q[2],2),q[1].get('o',0)))                       # 'at': it lies on something, and is painted right after it
        for d,l,_ in O:
            if d<.12: continue
            t=s.T[l['k']];w,h=t.size;ww=l['w']/2;wn=l.get('win',(0.,1.));hw=l['h']/2 if 'h' in l else ww*h*wn[1]/w;m=np.eye(4);r,ti,tu=(math.radians(l.get(k,0.)) for k in('r','tilt','turn'));cr,sr=math.cos(r),math.sin(r);R=np.array([[cr,-sr,0],[sr,cr,0],[0,0,1.]]);ct,st=math.cos(ti),math.sin(ti);cu,su=math.cos(tu),math.sin(tu);R=np.array([[cu,0,su],[0,1,0],[-su,0,cu]])@np.array([[1,0,0],[0,ct,-st],[0,st,ct]])@R;pw=HH/(2*math.tan(math.radians(fov)/2))*l['w']/d
            near=max(0.,min(1.,(d-.25)/.5));co=abs(1/d-1/foc)*ap*HH/900;bl=co*w/max(pw,1.);s.p['sz'].value=(w,h);s.p['win'].value=wn;s.p['tint'].value=l.get('tint',(1,1,1));s.p['reveal'].value=l.get('reveal',1.)
            def go(dx,dy,dz,k,b,al,sh):
                m=np.eye(4);m[:3,0]=R[:,0]*ww*k;m[:3,1]=R[:,1]*hw*k;m[:3,2]=R[:,2];m[:3,3]=(l['x']+dx,l['y']+dy,l['z']+dz);s.p['M'].write((P@m).T.astype(np.float32).tobytes());s.p['blur'].value=b;s.p['al'].value=al;s.p['shadow'].value=sh;t.use(0);s.v.render(moderngl.TRIANGLE_STRIP)
            sh=l.get('sh',0.)
            if sh: q=l.get('lift',.10);go(q*.55,-q*.9,-min(q,.02),1.,bl+(.03+q*.55)*w/l['w'],.62*sh*l.get('a',1.)*near,1.)
            s.p['gain'].value=l.get('g',1.);go(0,0,0,1.,bl,l.get('a',1.)*near,0.)
    def frame(s,scene,t,sub=5,fade=1.):
        """scene(t) → cam, layers"""
        SH=.5/OUT;(c0,l0),(c1,l1)=scene(t-SH/2),scene(t+SH/2);mv=0.;W0={}
        for c,L,first in((c0,l0,1),(c1,l1,0)):
            V=look(c[0],c[1],c[2],c[3]);M=V[0];S={}
            for i,l in enumerate(L):
                if l.get('a',1.)<=.01: continue
                r=math.radians(l.get('r',0.));u,v=l['w']/2*math.cos(r),l['w']/2*math.sin(r)
                for e,(x,y) in enumerate(((l['x']-u,l['y']-v),(l['x']+u,l['y']+v),(l['x'],l['y']))):
                    p=M@np.array([x,y,l['z'],1.])
                    if p[3]>.3 and abs(p[0])<p[3]*1.3 and abs(p[1])<p[3]*1.3: S[(l['k'],i if len(l0)==len(l1) else 0,e)]=(p[0]/p[3]*960,p[1]/p[3]*540)
            if first: W0=S
            else: mv=max([math.hypot(S[k][0]-W0[k][0],S[k][1]-W0[k][1]) for k in S if k in W0] or [0.])
        s.mv=mv;sub=int(min(MAXS,max(1,math.ceil(mv/3.5))));s.fa.use();s.c.clear(0,0,0,0);n=0                  # as many exposures as the movement needs: a still picture one, a fast pan twenty-four
        s.p['NS'].value=max(12.,round(40/math.sqrt(sub)))                                                        # many exposures share the work of the lens blur, each from other points
        for i in range(sub):
            s.p['ph'].value=i*1.7
            x=t+((i+.5)/sub-.5)*SH;cam,L=scene(x);s.fo.use();s.c.clear(0,0,0,1);s.draw(cam,L);s.fa.use();s.c.enable(moderngl.BLEND);s.c.blend_func=(moderngl.ONE,moderngl.ONE);s.one.use(0);s.f['T'].value=0;s.add();n+=1
        s.out.use();s.c.disable(moderngl.BLEND);s.acc.use(0);s.f['t'].value=(t*7.13)%6.28;s.f['n'].value=float(n);s.f['fade'].value=fade;s.w.render(moderngl.TRIANGLE_STRIP) if s._id() else 0;return np.frombuffer(s.out.read(components=3),np.uint8).reshape(HH,W,3)[::-1]
    def _id(s): s.f['M'].write(np.eye(4,dtype=np.float32).tobytes());return 1
    def add(s):
        if not hasattr(s,'ap'): s.ap=s.c.program(vertex_shader=VS,fragment_shader='#version 330\nuniform sampler2D T;in vec2 uv;out vec4 o;void main(){o=vec4(texture(T,vec2(uv.x,1.-uv.y)).rgb,1);}');s.ap['M'].write(np.eye(4,dtype=np.float32).tobytes());b=s.c.buffer(np.array([-1,-1,1,-1,-1,1,1,1],np.float32).tobytes());s.av=s.c.vertex_array(s.ap,[(b,'2f','p')])
        s.av.render(moderngl.TRIANGLE_STRIP)
