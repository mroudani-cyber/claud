"""the camera and the lamps: every lamp throws real shadows, light stands in the fog, soft focus and motion blur come from many exposures per picture"""
import moderngl,numpy as np,math,world as W
def look(e,t,roll=0.):
    e,t=np.array(e,float),np.array(t,float);f=t-e;f/=np.linalg.norm(f);u=np.array([0,0,1.]) if abs(f[2])<.999 else np.array([0,1.,0]);r=np.cross(f,u);r/=np.linalg.norm(r);u=np.cross(r,f);c,s=math.cos(roll),math.sin(roll);r,u=r*c+u*s,u*c-r*s;M=np.eye(4);M[0,:3],M[1,:3],M[2,:3]=r,u,-f;M[:3,3]=-M[:3,:3]@e;return M,r,u,f
def persp(fov,a,n=.05,f=400.): t=1/math.tan(math.radians(fov)/2);P=np.zeros((4,4));P[0,0]=t/a;P[1,1]=t;P[2,2]=(f+n)/(n-f);P[2,3]=2*f*n/(n-f);P[3,2]=-1;return P
LIT="""
uniform int nL;uniform vec3 Lp[6],Ld[6],Lc[6];uniform vec4 Lk[6];uniform mat4 Lm[6];uniform sampler2DShadow S0,S1,S2;uniform vec2 soft;
float sh(int i,vec3 p,float r){vec4 q=Lm[i]*vec4(p,1);vec3 c=q.xyz/q.w*.5+.5;if(q.w<=0.||any(lessThan(c.xy,vec2(0)))||any(greaterThan(c.xy,vec2(1))))return 1.;vec3 z=vec3(c.xy+soft*r,c.z);return i==0?texture(S0,z):i==1?texture(S1,z):texture(S2,z);}
vec3 lamp(int i,vec3 p,out vec3 l){vec3 d=Lp[i]-p;float r=length(d);l=d/r;float c=dot(-l,Ld[i]),k=smoothstep(Lk[i].x,Lk[i].y,c);return Lc[i]*k*(Lk[i].z>0.?1./(1.+r*r*Lk[i].z):1.);}   // Lk: cos outside, cos inside, falloff, shaft strength
"""
VS="""#version 330
in vec3 p,n;in vec2 t;in float l;in vec3 c;in float ao;uniform mat4 VP;uniform vec3 off;out vec3 P,N,C;out vec2 T;out float L,A;void main(){P=p+off;N=n;T=t;L=l;C=c;A=ao;gl_Position=VP*vec4(P,1);}"""
FS="#version 330\n"+LIT+"""
in vec3 P,N,C;in vec2 T;in float L,A;uniform sampler2DArray tex;uniform vec3 eye,amb,ambg,fogc;uniform vec4 fog;uniform float grid;uniform vec3 gridc;layout(location=0)out vec4 o;layout(location=1)out float z;
void main(){vec4 a=texture(tex,vec3(T,L));if(a.a<.5)discard;vec3 b=pow(a.rgb,vec3(2.2))*C,n=normalize(N),e=mix(ambg,amb,n.z*.5+.5)*A*A;
for(int i=0;i<nL;i++){vec3 l,c=lamp(i,P,l);float d=max(0.,dot(n,l));if(d>0.&&max(c.r,max(c.g,c.b))>1e-4)e+=c*d*(i<3?sh(i,P+n*.03,.0016):1.)*mix(1.,A,.6);}
vec3 k=b*e;if(grid>0.&&n.z>.5){vec2 g=abs(fract(P.xy/16.+.5)-.5)*16.;float w=min(g.x,g.y);k+=gridc*grid*(smoothstep(.14,.04,w)+.25*exp(-w*1.6));}
float r=length(P-eye),f=1.-exp(-pow(r*fog.x,fog.y));f=max(f,(1.-exp(-r*fog.z))*smoothstep(fog.w,0.,P.z));o=vec4(mix(k,fogc,f),1);z=r;}"""
AV="""#version 330
in vec3 p,n;in vec2 t;in float k;uniform mat4 VP;out vec3 P,N;out vec2 T;flat out float K;void main(){P=p;N=n;T=t;K=k;gl_Position=VP*vec4(p,1);}"""
AF="#version 330\n"+LIT+"""
in vec3 P,N;in vec2 T;flat in float K;uniform sampler2D sk,fc;uniform vec3 eye,amb,ambg,fogc,rim;uniform vec4 fog;uniform float glow;layout(location=0)out vec4 o;layout(location=1)out float z;
void main(){vec4 a=K>.5?texture(fc,T):texture(sk,T);if(K<.5&&a.a<.5)discard;vec3 b=pow(a.rgb,vec3(2.2)),n=normalize(N),v=normalize(eye-P),e=mix(ambg,amb,n.z*.5+.5);
for(int i=0;i<nL;i++){vec3 l,c=lamp(i,P,l);float d=max(0.,dot(n,l)*.92+.08);e+=c*d*(i<3?sh(i,P+n*.012,.0011):1.);}
vec3 k=b*e+rim*pow(1.-max(0.,dot(n,v)),3.)*b;if(K>.5)k+=b*a.a*glow;float r=length(P-eye),f=1.-exp(-pow(r*fog.x,fog.y));f=max(f,(1.-exp(-r*fog.z))*smoothstep(fog.w,0.,P.z));if(K>.5)f*=1.-a.a;o=vec4(mix(k,fogc,f),1);z=r;}"""
EV="""#version 330
in vec3 p;in vec2 t;in vec4 c;in float l;uniform mat4 VP;out vec2 T;out vec4 C;out vec3 P;flat out int L;void main(){P=p;T=t;C=c;L=int(l+.5);gl_Position=VP*vec4(p,1);}"""
EF="""#version 330
in vec2 T;in vec4 C;in vec3 P;flat in int L;uniform sampler2D a0,a1,a2;uniform vec3 eye;uniform vec4 fog;layout(location=0)out vec4 o;layout(location=1)out float z;
void main(){vec4 a=L==0?vec4(1):L==1?texture(a0,T):L==2?texture(a1,T):L==4?texture(a2,T):vec4(1,1,1,exp(-dot(T-.5,T-.5)*22.)-.004);float q=a.a*C.a;if(q<.004)discard;float r=length(P-eye),f=exp(-pow(r*fog.x,fog.y));o=vec4(pow(a.rgb,vec3(2.2))*C.rgb*f,q);z=r;}"""
SV="""#version 330
in vec3 p;in vec2 t;in float l;uniform mat4 VP;uniform vec3 off;out vec2 T;out float L;void main(){T=t;L=l;gl_Position=VP*vec4(p+off,1);}"""
SF="""#version 330
in vec2 T;in float L;uniform sampler2DArray tex;uniform sampler2D sk;uniform float cut;void main(){if(cut>.5?texture(tex,vec3(T,L)).a<.5:(L<.5&&texture(sk,T).a<.5))discard;}"""
QV="""#version 330
in vec2 p;out vec2 U;void main(){U=p*.5+.5;gl_Position=vec4(p,0,1);}"""
KF="""#version 330
in vec2 U;uniform vec3 eye,R,Up,F,top,hor,moon,moonc;uniform vec2 T;uniform float stars;layout(location=0)out vec4 o;layout(location=1)out float z;
float h(vec3 p){return fract(sin(dot(p,vec3(12.9,78.2,37.7)))*43758.5);}
void main(){vec2 q=(U*2.-1.)*T;vec3 d=normalize(F+R*q.x+Up*q.y);float a=max(d.z,0.);vec3 k=mix(hor,top,1.-exp(-a*4.));float m=dot(d,moon);k+=moonc*(.35*exp((m-1.)*90.)+.12*exp((m-1.)*12.));
vec3 u=normalize(cross(moon,vec3(0,0,1))),w=cross(u,moon);vec2 s=vec2(dot(d,u),dot(d,w));if(m>0.&&max(abs(s.x),abs(s.y))<.045)k+=moonc*(6.+1.5*step(.5,h(floor(vec3(s*90.,1)))));
vec3 gd=d*70.,g=floor(gd);if(stars>0.&&d.z>.05&&h(g)>.992)k+=stars*h(g+3.)*smoothstep(.16,.04,length(gd-g-.5));o=vec4(k,1);z=300.;}"""
VF="#version 330\n"+LIT+"""
in vec2 U;uniform sampler2D dep;uniform vec3 eye,R,Up,F;uniform vec2 T;uniform float dens,jit,far;out vec4 o;
void main(){vec2 q=(U*2.-1.)*T;vec3 d=normalize(F+R*q.x+Up*q.y);float r=min(texture(dep,U).r,far),n=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5+jit),st=r/16.;vec3 s=vec3(0);
for(int i=0;i<16;i++){vec3 p=eye+d*st*(float(i)+n);for(int j=0;j<nL;j++)if(Lk[j].w>0.){vec3 l,c=lamp(j,p,l);if(max(c.r,max(c.g,c.b))>1e-3)s+=c*Lk[j].w*(j<3?sh(j,p,.002):1.)*(.35+.65*pow(max(0.,dot(d,-l)*-1.)*.5+.5,3.));}}o=vec4(s*st*dens,1);}"""
AD="#version 330\nin vec2 U;uniform sampler2D a;uniform float k;out vec4 o;void main(){o=vec4(texture(a,U).rgb*k,texture(a,U).a*k);}"
class Stage:
    def __init__(s,w,h):
        c=s.c=moderngl.create_standalone_context(**({} if __import__('os').name=='nt' else dict(backend='egl')));s.w,s.h=w,h;s.quad=c.buffer(np.array([-1,-1,1,-1,-1,1,1,1],'f4').tobytes());P=lambda v,f:c.program(vertex_shader=v,fragment_shader=f)
        s.p=dict(w=P(VS,FS),a=P(AV,AF),e=P(EV,EF),s=P(SV,SF),k=P(QV,KF),v=P(QV,VF),d=P(QV,AD),c=P(QV,'#version 330\nin vec2 U;uniform sampler2D a;void main(){gl_FragDepth=texture(a,U).r;}'));s.q={k:c.vertex_array(s.p[k],[(s.quad,'2f','p')]) for k in 'kvdc'}
        T=lambda q,n,t='f2':c.texture(q,n,dtype=t);s.col,s.dep=T((w,h),4),T((w,h),1);s.fb=c.framebuffer([s.col,s.dep],c.depth_renderbuffer((w,h)));s.vt=T((w//4,h//4),4);s.vf=c.framebuffer([s.vt]);s.at=T((w,h),4,'f4');s.adt=T((w,h),1,'f4');s.af=c.framebuffer([s.at])
        s.sm=[];[s.sm.append(c.depth_texture((q,q))) for q in(2048,2048,1024)];[(setattr(t,'compare_func','<='),setattr(t,'filter',(moderngl.LINEAR,)*2)) for t in s.sm];s.sf=[c.framebuffer(depth_attachment=t) for t in s.sm];s.keep=[];[s.keep.append([q:=c.depth_texture(t.size),c.framebuffer(depth_attachment=q),None]) for t in s.sm];[(setattr(k[0],'compare_func',''),setattr(k[0],'filter',(moderngl.NEAREST,)*2)) for k in s.keep];s.act={};s.stat={};s.ax=[s.pic(np.zeros((2,2,4),'u1')) for _ in(0,1,2)]
    def pic(s,a,near=False): t=s.c.texture((a.shape[1],a.shape[0]),4,np.ascontiguousarray(a).tobytes());t.build_mipmaps();t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.NEAREST if near else moderngl.LINEAR);t.anisotropy=8;t.repeat_x=t.repeat_y=False;return t
    def blocks(s):
        a=np.stack(W.TEX);s.arr=s.c.texture_array((16,16,len(a)),4,a.tobytes());s.arr.build_mipmaps();s.arr.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.NEAREST);s.arr.anisotropy=8
    def static(s,k,v): b=s.c.buffer(v.tobytes());s.stat[k]=(s.c.vertex_array(s.p['w'],[(b,'3f 3f 2f 1f 3f 1f','p','n','t','l','c','ao')]),s.c.vertex_array(s.p['s'],[(b,'3f 12x 2f 1f 16x','p','t','l')]),len(v))
    def actor(s,A):
        k=A.k;sk=s.c.texture((64,64),4,A.S.tobytes());sk.filter=(moderngl.NEAREST,)*2;f=s.c.texture((160,160),4);f.filter=(moderngl.LINEAR,)*2;f.repeat_x=f.repeat_y=False;b=s.c.buffer(reserve=20000*36,dynamic=True);s.act[k]=[A,sk,f,b,s.c.vertex_array(s.p['a'],[(b,'3f 3f 2f 1f','p','n','t','k')]),s.c.vertex_array(s.p['s'],[(b,'3f 12x 2f 1f','p','t','l')]),0]
    def put(s,p,**u):
        for k,v in u.items():
            if k in p: p[k].write(np.asarray(v,'f4').T.tobytes() if k=='VP' else np.asarray(v,'f4').tobytes()) if not np.isscalar(v) else setattr(p[k],'value',v)
    def lights(s,p,L):
        if 'nL' in p: p['nL'].value=len(L)
        z=[*L]+[dict(p=(0,0,0),d=(0,0,-1),c=(0,0,0),k=(0,1,0,0),m=np.eye(4))]*(6-len(L))
        for n,k in(('Lp','p'),('Ld','d'),('Lc','c'),('Lk','k')):
            if n in p: p[n].write(np.array([q[k] for q in z][:p[n].array_length],'f4').tobytes())
        if 'Lm' in p: p['Lm'].write(np.stack([q['m'].T for q in z][:p['Lm'].array_length]).astype('f4').tobytes())
        for i in range(3):
            if f'S{i}' in p: p[f'S{i}'].value=4+i;s.sm[i].use(4+i)
    def shot(s,sc):
        """one exposure of a scene: dict(eye,at,fov,roll,static[],actors{},lights[],extra,sky,fog…)"""
        from cast3d import face
        c=s.c
        for k,p in sc['actors'].items():
            a=s.act[k];v=a[0].build(p);a[3].write(v.tobytes());a[6]=len(v);a[2].write(face(k,a[0].S,**{q:p[q] for q in('look','lid','brow','tilt','mouth','wide','glow') if q in p}).tobytes())
        L=[]
        for l in sc['lights']:
            d=np.array(l['at'],float)-np.array(l['p'],float);d/=np.linalg.norm(d);V,*_=look(l['p'],l['at']);o,i=l.get('cone',(35,25));L.append(dict(p=l['p'],d=d,c=np.array(l['c'],float),k=(math.cos(math.radians(o)) if o<179 else -2.,math.cos(math.radians(i)) if o<179 else -1.5,l.get('fall',0.),l.get('shaft',0.)),m=persp(min(150,2*o),1.,l.get('near',.4),l.get('far',90.))@V))
        c.enable(moderngl.DEPTH_TEST);c.disable(moderngl.CULL_FACE|moderngl.BLEND);s.arr.use(0);s.p['s']['tex'].value=0;s.p['s']['sk'].value=1                          # two kinds of picture may never share a place
        off=sc.get('off',{});O=lambda k:tuple(float(v) for v in off.get(k,(0,0,0)))
        so=sc.get('soff',off);SO=lambda k:tuple(float(v) for v in so.get(k,(0,0,0)))
        for i,l in enumerate(L[:3]):
            key=(tuple(sc['static']),l['m'].round(5).tobytes(),tuple(SO(k) for k in sc['static']))
            c.polygon_offset=(1.5,3.);s.put(s.p['s'],VP=l['m'])
            if s.keep[i][2]!=key:
                s.keep[i][1].use();s.keep[i][1].clear(depth=1.);s.put(s.p['s'],cut=1.);s.keep[i][2]=key
                for k in sc['static']: s.p['s']['off'].value=SO(k);s.stat[k][1].render(vertices=s.stat[k][2])
            s.sf[i].use();s.sf[i].clear(depth=1.);c.polygon_offset=(0,0);s.keep[i][0].use(7);s.p['c']['a'].value=7;s.q['c'].render(moderngl.TRIANGLE_STRIP);c.polygon_offset=(1.5,3.);s.put(s.p['s'],cut=0.);s.p['s']['off'].value=(0,0,0);s.p['s']['sk'].value=1
            for k in sc['actors']: s.act[k][1].use(1);s.act[k][5].render(vertices=s.act[k][6])
        c.polygon_offset=(0,0);asp=s.w/s.h;V,r,u,f=look(sc['eye'],sc['at'],sc.get('roll',0.));e=np.array(sc['eye'],float);dx,dy=sc.get('lens',(0,0));fo=sc.get('focus',5.)
        if dx or dy: e2=e+r*dx+u*dy;V=np.eye(4);V[0,:3],V[1,:3],V[2,:3]=r,u,-f;V[:3,3]=-V[:3,:3]@e2;e=e2
        P=persp(sc['fov'],asp);P[0,2]+=-dx/fo*P[0,0]*1.+sc.get('jx',0)/s.w*2;P[1,2]+=-dy/fo*P[1,1]+sc.get('jy',0)/s.h*2;VP=P@V;t=math.tan(math.radians(sc['fov'])/2);U=dict(VP=VP,eye=e,amb=sc['amb'],ambg=sc.get('ambg',sc['amb']),fogc=sc['fogc'],fog=sc['fog'],R=r,Up=u,F=f,T=(t*asp,t),grid=float(sc.get('grid',0.)),gridc=sc.get('gridc',(1,1,1)),rim=sc.get('rim',(0,0,0)),glow=float(sc.get('glow',6.)),soft=(sc.get('jy',0.)*1.6,sc.get('jx',0.)*1.6))
        s.fb.use();s.fb.clear(depth=1.);c.disable(moderngl.DEPTH_TEST);k=sc['sky'];s.put(s.p['k'],**U,top=k['top'],hor=k['hor'],moon=np.array(k.get('moon',(0,0,1)))/np.linalg.norm(k.get('moon',(0,0,1))),moonc=k.get('moonc',(0,0,0)),stars=float(k.get('stars',0)));s.q['k'].render(moderngl.TRIANGLE_STRIP);c.enable(moderngl.DEPTH_TEST)
        p=s.p['w'];p['tex'].value=0;s.put(p,**U);s.lights(p,L)
        for k in sc['static']: p['off'].value=O(k);s.stat[k][0].render(vertices=s.stat[k][2])
        p=s.p['a'];s.put(p,**U);s.lights(p,L);p['sk'].value=1;p['fc'].value=2
        for k in sc['actors']: a=s.act[k];a[1].use(1);a[2].use(2);a[4].render(vertices=a[6])
        if sc.get('blend') is not None:
            c.enable(moderngl.BLEND);c.blend_func=(moderngl.SRC_ALPHA,moderngl.ONE_MINUS_SRC_ALPHA);s.fb.color_mask=((True,)*4,(False,)*4);p=s.p['e'];s.put(p,**U);b=c.buffer(np.asarray(sc['blend'],'f4').tobytes());v=c.vertex_array(p,[(b,'3f 2f 4f 1f','p','t','c','l')]);v.render(vertices=len(sc['blend']));v.release();b.release();s.fb.color_mask=((True,)*4,)*2;c.disable(moderngl.BLEND)
        s.vf.use();c.disable(moderngl.DEPTH_TEST);p=s.p['v'];s.put(p,**U,dens=float(sc.get('dens',.02)),jit=float(sc.get('jit',0.)),far=float(sc.get('far',45.)));s.lights(p,L);s.dep.use(3);p['dep'].value=3;s.q['v'].render(moderngl.TRIANGLE_STRIP)
        s.fb.use();c.enable(moderngl.BLEND);c.blend_func=(moderngl.ONE,moderngl.ONE);s.fb.color_mask=((True,)*4,(False,)*4);s.vt.use(1);s.p['d']['a'].value=1;s.p['d']['k'].value=1.;s.q['d'].render(moderngl.TRIANGLE_STRIP)
        x=sc.get('extra')
        if x is not None and len(x):                                              # signs, numbers, sparks: they bring their own light
            c.enable(moderngl.DEPTH_TEST);s.fb.depth_mask=False;c.blend_func=(moderngl.SRC_ALPHA,moderngl.ONE if sc.get('add',True) else moderngl.ONE_MINUS_SRC_ALPHA);p=s.p['e'];s.put(p,**U);s.ax[0].use(1);s.ax[1].use(2);s.ax[2].use(3);p['a0'].value=1;p['a1'].value=2;p['a2'].value=3;b=c.buffer(np.asarray(x,'f4').tobytes());v=c.vertex_array(p,[(b,'3f 2f 4f 1f','p','t','c','l')]);v.render(vertices=len(x));v.release();b.release();s.fb.depth_mask=True
        s.fb.color_mask=((True,)*4,)*2;c.disable(moderngl.BLEND)
    def expose(s,S,cocs=None):
        """many exposures → one picture in linear light"""
        s.af.clear();n=len(S)
        for i,sc in enumerate(S):
            s.shot(sc);s.af.use();s.c.disable(moderngl.DEPTH_TEST);s.c.enable(moderngl.BLEND);s.c.blend_func=(moderngl.ONE,moderngl.ONE);s.col.use(1);s.p['d']['a'].value=1;s.p['d']['k'].value=1/n;s.q['d'].render(moderngl.TRIANGLE_STRIP);s.c.disable(moderngl.BLEND)
        return np.frombuffer(s.at.read(),'f4').reshape(s.h,s.w,4)[::-1,:,:3].copy()
def quad(c,r,u,uv=(0,0,1,1),col=(1,1,1,1),l=0):
    c,r,u=map(np.asarray,(c,r,u));q=[(c-r-u,uv[0],uv[3]),(c+r-u,uv[2],uv[3]),(c+r+u,uv[2],uv[1]),(c-r+u,uv[0],uv[1])];return [(*q[i][0],q[i][1],q[i][2],*col,l) for i in(0,1,2,0,2,3)]
def grade(x,glow=.16,expo=1.,vig=.32,grain=.012,seed=0,tint=(1,1,1),lift=(.0,.0,.0)):
    import cv2
    x=np.maximum(x,0)*expo*np.array(tint,'f4');h,w=x.shape[:2];b=np.zeros_like(x);hi=np.minimum(np.maximum(x-.9,0),12.)
    for k,a in((4,.5),(8,.3),(16,.2)): q=cv2.resize(hi,(w//k,h//k),interpolation=cv2.INTER_AREA);q=cv2.GaussianBlur(q,(0,0),w/k/90);b+=a*cv2.resize(q,(w,h),interpolation=cv2.INTER_LINEAR)
    x=x+b*glow*4;Y,X=np.mgrid[0:h,0:w];r=((X/w-.5)**2*1.5+(Y/h-.5)**2*1.9);x*=(1-vig*np.clip(r*2.4,0,1)**1.1)[...,None]
    a,bb,c,d,e=2.51,.03,2.43,.59,.14;y=x*.72;y=np.clip(y*(a*y+bb)/(y*(c*y+d)+e),0,1)**(1/2.2);l=y.mean(2,keepdims=True);y=l+(y-l)*.86;y=y+(1-l)**3*np.array(lift);g=np.random.default_rng(seed).normal(0,grain,(h,w,1)).astype('f4');return (np.clip(y+g*(1-.6*l),0,1)*255+.5).astype(np.uint8)
