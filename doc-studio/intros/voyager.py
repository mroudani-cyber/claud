"""VOYAGER 1.  one move: over the grooves of the golden record, which become the rings of Saturn, through the ice, past the probe, and out to where the Sun is one star among the others"""
from eng import *
DUR=15.;RP=.44;SUN=nz(V3(-.80,.50,.30))
A=dict(eye=Path_((0,.98,-.20,.040),(1.5,.84,-.50,.080),(2.7,.62,-1.25,.36),(3.7,.10,-2.35,.92),(4.8,-1.15,-2.00,.60),(5.9,-1.42,-.95,.20),(6.75,-1.02,-.50,.045),(7.35,-.82,-.33,-.012),(8.0,-.62,-.12,-.10)),
 to=Path_((0,.70,.05,.0),(1.5,.45,.12,.0),(2.7,.12,.02,.0),(3.7,.0,.0,.0),(4.8,.02,.05,.02),(5.9,-.05,.25,.05),(6.75,-.35,.35,.02),(7.35,-.32,.40,-.03),(8.0,-.1,.8,-.2)),
 lens=Path_((0,26,.36,.0022,-6),(1.5,29,.42,.0024,-2),(2.7,36,1.2,.0012,0),(3.7,38,2.4,.0,0),(4.8,42,2.2,.0,5),(5.9,50,1.3,.0,-6),(6.75,60,.5,.0004,-12),(7.35,66,.4,.0004,-5),(8.0,70,.6,.0,6)))
SKY='''
uniform vec3 SUN;uniform float STARS;
vec3 sky(vec3 d){vec3 c=vec3(0);for(int k=0;k<2;k++){float s=k==0?210.:95.;vec3 a=abs(d);vec3 g=a.x>a.y&&a.x>a.z?vec3(d.yz/a.x,sign(d.x)):a.y>a.z?vec3(d.xz/a.y,sign(d.y)*2):vec3(d.xy/a.z,sign(d.z)*3);vec2 u=g.xy*s;vec2 i=floor(u);float r=h3(vec3(i,g.z+float(k)*9.));
 if(r>.955){vec2 o_=vec2(h3(vec3(i,g.z+20.)),h3(vec3(i,g.z+40.)))*.6+.2;float w=max(cone*s*.75,.045);float m=pow((r-.955)/.045,5.)*(k==0?3.2:7.)+.10;vec2 e=fract(u)-o_;c+=m*exp(-dot(e,e)/(w*w))*min(1.,.0036/(w*w))*mix(vec3(1.,.78,.58),vec3(.66,.80,1.),h3(vec3(i,3.)));}}
 vec3 ax=normalize(vec3(.42,.30,.86));float b=dot(d,ax);float m=exp(-b*b*22.);float f=fb3(d*3.2+3.);float g=fb3(d*8.+9.);c+=m*(f*f*1.5)*mix(vec3(.030,.036,.060),vec3(.085,.060,.045),g)*(1.-.75*smoothstep(.42,.66,g)*exp(-b*b*70.));return c*STARS;}
'''
FA=SKY+'''
uniform float GROW,SW,EDGE,KL;uniform sampler2D LAB;const float RP=.44;
float ringd(float r,float px){                                         // how thick the rings are at this distance from the planet
 float q=(r-.545)/.455;if(q<0.||q>1.)return 0.;float w=1.15*px/.455;
 float d=mix(.10,.26,smoothstep(0.,.27,q));d=mix(d,.92,smoothstep(.270,.282,q));d=mix(d,.035,smoothstep(.695,.705,q));d=mix(d,.62,smoothstep(.780,.792,q));d*=1.-.96*(1.-smoothstep(.0035,.0045+w,abs(q-.945)));d*=1.-.7*smoothstep(.992,1.,q);
 float s=0.;float f=28.;float a=.40;for(int i=0;i<7;i++){float k=1.-smoothstep(.25,.7,f*w);s+=a*(n1(q*f+float(i)*31.)-.5)*k;f*=2.3;a*=.80;}
 return clamp(d*(1.+s*1.25)+s*.06,0.,1.);}
vec3 softbox(vec3 r){                                                    // the studio around the record
 float a=smoothstep(.10,.0,abs(r.x*.9+r.y*.35-KL)-.05)*smoothstep(.05,.45,r.z);float b=smoothstep(.16,.0,abs(r.y-.62)-.03)*smoothstep(.0,.3,r.z)*.5;return vec3(1.,.93,.82)*a*4.6+vec3(.55,.70,1.)*b*1.2+vec3(.05,.055,.07)*(.4+.6*r.z);}
vec3 record(vec3 p,vec3 v,float t){
 float r=length(p.xy),an=atan(p.y,p.x);vec3 rd=vec3(p.xy/r,0),tg=vec3(-rd.y,rd.x,0),N=vec3(0,0,1);float px=t*cone/max(.06,abs(v.z));vec3 gold=vec3(1.,.66,.25);
 float wob=(n2(vec2(an*340.,floor(r*300.)*.37))-.5)*.62+(n2(vec2(an*1100.,floor(r*300.)*.71))-.5)*.30;float ph=(r*300.+wob*.42)*2.*PI;float aa=1.-smoothstep(.10,.42,px*300.);bool gr=r>.36&&r<.975;
 float sec=gr?1.:0.;float bn=n1(r*70.)*.5+n1(r*260.)*.5*(1.-smoothstep(.2,.8,px*260.));float gap=smoothstep(.0035,.002,abs(fract(r*6.2+.13)-.5)/6.2);sec*=1.-gap;
 vec3 c;vec3 nn=normalize(N+rd*cos(ph)*.55*aa*sec);vec3 R_=reflect(v,nn);float cav=mix(1.,.42+.58*smoothstep(-.9,.5,sin(ph)),aa*sec);
 float dst=n2(p.xy*900.)*.5+n2(p.xy*230.)*.5;vec3 flat_=softbox(R_)*gold*cav;
 vec3 L1=normalize(vec3(KL*1.5-.1,.35,.75)),L2=normalize(vec3(-.65,.75,.35));float s1=dot(tg,normalize(L1-v)),s2=dot(tg,normalize(L2-v));float k1=pow(max(0.,1.-s1*s1),70.),k2=pow(max(0.,1.-s2*s2),38.);
 vec3 fan=gold*(k1*2.1*vec3(1.,.95,.86)+k2*.75*vec3(.75,.85,1.1))*(.55+.75*bn)+gold*.045;vec3 grv=mix(fan,flat_*.75+fan*.55,aa);
 vec2 uv=p.xy/.36*.5+.5;vec3 lb=vec3(0);float ink=0.;if(r<.36){ink=texture(LAB,vec2(uv.x,uv.y)).r;}
 vec3 lab=(softbox(reflect(v,normalize(vec3((n2(vec2(an*60.,r*900.))-.5)*.05,(n2(p.xy*300.)-.5)*.05,1.))))*.62+vec3(.10))*vec3(1.,.72,.34)*(1.-.88*ink);
 c=r<.355?lab:sec>0.?grv:flat_*.8+gold*.03;c*=.86+.20*dst;float sp=step(.9975,h2(floor(p.xy*520.)));c+=sp*vec3(.9,.85,.75)*.10*aa*sat(k1*6.+.2);c*=smoothstep(1.,.997,r)*smoothstep(.0215,.023,r);return c;}
vec3 ringlit(vec3 p,vec3 v,float d,float px){float r=length(p.xy);
 float b=dot(p,SUN),h=b*b-dot(p,p)+RP*RP;float sh=1.;if(b<0.){float m=length(p-b*SUN);sh=smoothstep(RP-.004-px,RP+.012+px,m);}
 vec3 tn=mix(vec3(.62,.50,.38),vec3(1.,.86,.66),smoothstep(.62,.80,r));tn=mix(tn,vec3(.80,.77,.72),smoothstep(.88,.90,r));tn*=.86+.28*n1(r*90.);float lit=v.z<0.?1.:.30*(1.-d)*1.8+.05;float fs=pow(sat(dot(v,SUN)),10.)*1.6*(1.-d*.6);return tn*tn*(lit*.86+fs*.8)*sh*mix(.6,1.,d)+tn*.006;}
void main(){lens();vec3 v=dir;float tp=-eye.z/v.z;vec3 p=eye+v*tp;float r=length(p.xy);float dsw=dot(p.xy,normalize(vec2(.86,-.5)))+.10*sin(atan(p.y,p.x)*3.);float k=smoothstep(SW-EDGE*.35,SW+EDGE*.35,dsw);if(tp<0.)k=1.;   // k: 1 where the record has already become the rings
 float bk=smoothstep(-.9,.9,SW*-1.);vec3 c=sky(v)*bk;c+=vec3(.012,.010,.009)*(1.-bk)*(1.-abs(v.z));
 float gl=0.,tb=1e9;if(GROW>0.){float R0=RP*GROW;vec3 sc=vec3(1,1,1.085);vec3 e=eye*sc,d=v*sc;float A=dot(d,d),b=dot(e,d)/A,h=b*b-(dot(e,e)-R0*R0)/A;
  float ip=length(e-b*d)/R0;gl=b<0.?exp(-max(0.,ip-1.)*46.)*.5:0.;
  if(h>0.&&-b-sqrt(h)>0.){tb=-b-sqrt(h);vec3 P=eye+v*tb,n=normalize(P*sc);float la=n.z;float lo_=atan(n.y,n.x)+T*.035;float tw=(fb2(vec2(lo_*5.,la*16.))-.5)*.035;float z=la+tw;
   float bd=n1(z*9.+4.)*.45+n1(z*23.+1.)*.30+n1(z*61.)*.18+n1(z*150.)*.10*(1.-smoothstep(.2,.9,tb*cone*150./RP));vec3 al=mix(vec3(.62,.43,.24),vec3(1.,.83,.57),smoothstep(.22,.80,bd));al=mix(al,vec3(.66,.66,.58),smoothstep(.72,.95,abs(la)));
   float mu=dot(n,SUN);float l=smoothstep(-.10,.35,mu)*(.25+.75*sat(mu));float rs=1.;float ts=-P.z/SUN.z;if(ts>0.){float q=length((P+SUN*ts).xy);rs=1.-.88*ringd(q,.002);}
   float fr=pow(1.-sat(dot(n,-v)),3.);vec3 pl=al*l*rs*1.75+vec3(1.,.80,.52)*fr*smoothstep(-.25,.4,mu)*.55+al*.0035;pl*=1.-.35*pow(1.-sat(dot(n,-v)),2.);c=pl*vec3(.62,.55,.46);}
  else c+=vec3(1.,.82,.55)*gl*sat(.55+dot(normalize(eye-v*b*0.+v*(-b)),SUN))*.35;}
 if(tp>0.&&r<1.0&&tp<tb){float px=tp*cone/max(.05,abs(v.z));vec3 g=k<1.?record(p,v,tp):vec3(0);float d=ringd(r,px);float al=1.-pow(1.-d,min(4.,.55/max(.06,abs(v.z))));vec3 rg=ringlit(p,v,d,px)*al+c*(1.-al*.97);c=mix(g,rg,k);}
 float eg=exp(-pow((dsw-SW)/EDGE,2.));if(tp>0.&&r<1.&&tp<tb)c+=eg*vec3(1.,.80,.50)*2.6*(.4+.6*n1(r*160.));                                                  // the light that changes one into the other
 float sd=dot(v,SUN);c+=vec3(1.,.93,.82)*(smoothstep(.99996,.99999,sd)*30.+pow(sat(sd),2600.)*1.1+pow(sat(sd),180.)*.10)*bk*(tb<1e8?0.:1.);
 o=vec4(c,1);}
'''
ICEV='''in vec3 p;in vec3 n;in vec4 i0;in vec4 i1;uniform float T;out vec3 N,P,W;out float K;
mat3 rot(vec3 a,float t){float c=cos(t),s=sin(t),k=1-c;return mat3(c+a.x*a.x*k,a.y*a.x*k+a.z*s,a.z*a.x*k-a.y*s,a.x*a.y*k-a.z*s,c+a.y*a.y*k,a.z*a.y*k+a.x*s,a.x*a.z*k+a.y*s,a.y*a.z*k-a.x*s,c+a.z*a.z*k);}
void main(){mat3 m=rot(normalize(i1.xyz+.001),i1.w*6.28+T*(i1.x*1.6));vec3 u=i1.xyz*2.-1.;float ct=1.;for(int k=0;k<9;k++){vec3 a=normalize(sin(vec3(k*2.1+1.,k*3.7+2.,k*5.3+.5)+u*4.));float d=dot(p,a);float lim=.62+.22*fract(float(k)*.37+i1.x);if(d>lim)ct=min(ct,lim/d);}vec3 q=p*ct*vec3(1.,.70+.3*i1.x,.78);W=m*q*i0.w+i0.xyz;N=m*n;P=p+i1.xyz*9.;K=i1.y;gl_Position=proj(W);}'''
ICEF='''in vec3 N,P,W;in float K;out vec4 o;uniform vec3 SUN,E;void main(){vec3 fn=normalize(cross(dFdx(W),dFdy(W)));if(dot(fn,W-E)>0.)fn=-fn;vec3 n=normalize(fn*1.2+(vec3(n3(P*4.),n3(P*4.+7.),n3(P*4.+13.))-.5)*.7+(vec3(n3(P*13.),n3(P*13.+7.),n3(P*13.+13.))-.5)*.5);vec3 v=normalize(W-E);float l=sat(dot(n,SUN));float b=pow(sat(dot(v,SUN)),3.);float rim=pow(1.-abs(dot(normalize(N),v)),2.5);vec3 c=mix(vec3(.80,.72,.62),vec3(.92,.95,1.),K)*(l*.95+.010+rim*(.05+b*1.2)*sat(.4+dot(normalize(N),SUN)))+vec3(.05,.045,.035)*.5;float d=length(W-E);o=vec4(c,1);}'''
def ball(n=2):
    p=(1+5**.5)/2;v=[(-1,p,0),(1,p,0),(-1,-p,0),(1,-p,0),(0,-1,p),(0,1,p),(0,-1,-p),(0,1,-p),(p,0,-1),(p,0,1),(-p,0,-1),(-p,0,1)];f=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)];v=[tuple(nz(V3(*q))) for q in v]
    for _ in range(n):
        m={};g=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in m: m[k]=len(v);v.append(tuple(nz(V3(*v[a])+V3(*v[b]))))
            return m[k]
        for a,b,c in f: x,y,z=mid(a,b),mid(b,c),mid(c,a);g+=[(a,x,z),(b,y,x),(c,z,y),(x,y,z)]
        f=g
    v=np.array(v);return np.hstack([v,v]),np.array(f)
# ---- the probe
class Mesh:
    def __init__(s): s.V=[]
    def tri(s,a,b,c,m,n=None):
        a,b,c=map(np.asarray,(a,b,c));k=np.cross(b-a,c-a);l=np.linalg.norm(k)
        if l<1e-12: return
        k=k/l
        for i,q in enumerate((a,b,c)): s.V.append((*q,*(n[i] if n is not None else k),m))
    def quad(s,a,b,c,d,m,n=None): s.tri(a,b,c,m,None if n is None else (n[0],n[1],n[2]));s.tri(a,c,d,m,None if n is None else (n[0],n[2],n[3]))
    def tube(s,a,b,r,m,k=8,r2=None):
        a,b=map(np.asarray,(a,b));r2=r if r2 is None else r2;f=nz(b-a);x=nz(np.cross(f,(0,0,1) if abs(f[2])<.9 else (1,0,0)));y=np.cross(f,x);R=[x*math.cos(2*math.pi*i/k)+y*math.sin(2*math.pi*i/k) for i in range(k+1)]
        for i in range(k): s.quad(a+R[i]*r,a+R[i+1]*r,b+R[i+1]*r2,b+R[i]*r2,m,(R[i],R[i+1],R[i+1],R[i]));s.tri(a,a+R[i+1]*r,a+R[i]*r,m);s.tri(b,b+R[i]*r2,b+R[i+1]*r2,m)
    def box(s,c,h,m,ax=None):
        X,Y,Z=ax if ax is not None else np.eye(3);c=np.asarray(c);P=lambda i,j,k:c+X*h[0]*i+Y*h[1]*j+Z*h[2]*k
        for q in(((-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)),((1,-1,-1),(-1,-1,-1),(-1,1,-1),(1,1,-1)),((1,-1,1),(1,-1,-1),(1,1,-1),(1,1,1)),((-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1)),((-1,1,1),(1,1,1),(1,1,-1),(-1,1,-1)),((-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1))): s.quad(*[P(*u) for u in q],m)
    def lathe(s,pr,m,k=64,flip=1):
        for (r0,z0),(r1,z1) in zip(pr,pr[1:]):
            nr,nzz=(z1-z0)*flip,-(r1-r0)*flip;l=math.hypot(nr,nzz)
            for i in range(k):
                a,b=2*math.pi*i/k,2*math.pi*(i+1)/k;ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b);n=[(nr*c/l,nr*d/l,nzz/l) for c,d in((ca,sa),(cb,sb),(cb,sb),(ca,sa))];s.quad((r0*ca,r0*sa,z0),(r0*cb,r0*sb,z0),(r1*cb,r1*sb,z1),(r1*ca,r1*sa,z1),m,n)
    def truss(s,a,b,r,n,m,t=.006):
        a,b=map(np.asarray,(a,b));f=nz(b-a);x=nz(np.cross(f,(0,0,1) if abs(f[2])<.9 else (1,0,0)));y=np.cross(f,x);C=[(x*math.cos(q)+y*math.sin(q))*r for q in(0,2.0944,4.18879)];L=np.linalg.norm(b-a)
        for c in C: s.tube(a+c,b+c,t,m,5)
        for i in range(n):
            p=a+f*L*i/n;q=a+f*L*(i+1)/n
            for j in range(3): s.tube(p+C[j],q+C[(j+1)%3],t*.6,m,4);s.tube(p+C[j],p+C[(j+1)%3],t*.6,m,4)
def probe():
    m=Mesh();R=1.83;pr=[(R*q,.20+.62*q*q) for q in np.linspace(.08,1,14)];m.lathe(pr,0,72,1);m.lathe([(r,z-.03) for r,z in pr],1,72,-1);m.lathe([(R,.82),(R+.02,.80),(R,.79)],1,72)
    for a in(.5,2.6,4.7): m.tube((R*.62*math.cos(a),R*.62*math.sin(a),.44),(.16*math.cos(a),.16*math.sin(a),1.45),.018,1,6)
    m.tube((0,0,1.32),(0,0,1.50),.20,1,20);m.tube((0,0,1.50),(0,0,1.56),.26,0,20);m.tube((0,0,.2),(0,0,.62),.12,2,14,.17)
    for i in range(10):                                                        # ten-sided body, with its panels and gold foil
        a,b=2*math.pi*i/10,2*math.pi*(i+1)/10;r=.90;A=lambda q,z,k=r:(k*math.cos(q),k*math.sin(q),z);m.quad(A(a,-.32),A(b,-.32),A(b,.14),A(a,.14),2 if i%3 else 3);m.tri(A(a,-.32),(0,0,-.32),A(b,-.32),3);m.tri(A(a,.14),A(b,.14),(0,0,.14),3);c=(a+b)/2;X=V3(-math.sin(c),math.cos(c),0);Z=V3(0,0,1);N=np.cross(X,Z)
        for u in(-.14,.02,.15): m.box(N*.868+X*u+Z*(-.09+.05*(i%2)),(.055,.12,.022),1 if (i+int(u*100))%2 else 3,(X,Z,N))
        m.tube(A(a,-.34,.91),A(a,.16,.91),.016,1,5)
    c=2*math.pi*2.5/10;N=V3(math.cos(c),math.sin(c),0);m.tube(N*.875,N*.93,.17,4,40)                            # the record on its side
    for a in(.35,1.6,2.9,4.1,5.3): m.tube((.8*math.cos(a),.8*math.sin(a),.14),(.95*math.cos(a+.3),.95*math.sin(a+.3),.33),.02,1,5)
    m.truss((-.7,-.35,-.1),(-9.5,-2.6,-.3),.12,46,3,.008);m.tube((-9.5,-2.6,-.3),(-9.75,-2.66,-.3),.09,1,10);m.tube((-6.0,-1.7,-.21),(-6.0,-1.7,.12),.07,1,8)
    m.truss((.75,-.5,-.15),(2.5,-1.7,-.35),.13,7,1,.014)
    for i in range(3): p=V3(2.55+.52*i,-1.74-.36*i,-.37-.05*i);q=p+nz(V3(.52,-.36,-.05))*.50;m.tube(p,q,.20,5,20);[m.box((p+q)/2+(lambda k:np.cross(nz(q-p),k))(nz(V3(math.cos(j),math.sin(j),2*math.sin(j*2)))) *.23,(.02,.02,.2),5) for j in np.linspace(0,6.28,7)[:-1]]
    m.truss((.45,.75,-.1),(1.55,2.45,-.05),.13,8,1,.014)
    for d,h in(((1.62,2.55,.02),(.20,.16,.13)),((1.80,2.35,-.24),(.12,.2,.10)),((1.40,2.70,-.28),(.15,.11,.12)),((1.15,1.85,.16),(.13,.10,.10))): m.box(d,h,2 if h[0]>.14 else 1)
    m.tube((1.62,2.70,.05),(1.62,3.15,.05),.10,1,18,.12);m.tube((1.82,2.66,-.02),(1.82,3.0,-.02),.06,2,14);m.tube((1.45,2.80,-.25),(1.35,3.05,-.25),.13,0,18,.15)
    m.tube((.4,-.8,-.3),(4.2,-5.4,2.6),.008,1,4);m.tube((-.2,-.85,-.3),(-3.2,-6.0,2.4),.008,1,4);return np.array(m.V)
PV='''in vec3 p;in vec3 n;in float m;uniform mat3 MR;uniform vec3 MP;uniform float MS;out vec3 N,W,L;flat out float M;void main(){W=MR*p*MS+MP;N=MR*n;L=p;M=m;gl_Position=proj(W);}'''
PF='''in vec3 N,W,L;flat in float M;out vec4 o;uniform vec3 SUN,E,FILL;uniform float KS;
void main(){vec3 n=normalize(N),v=normalize(W-E);if(dot(n,v)>0.)n=-n;int m=int(M+.5);vec3 b=m==0?vec3(.80,.80,.78):m==1?vec3(.30,.31,.33):m==2?vec3(.07,.075,.085):m==3?vec3(.95,.60,.20):m==4?vec3(1.,.70,.26):vec3(.13,.125,.12);
 if(m==3||m==2){vec3 q=vec3(n3(L*34.),n3(L*34.+5.),n3(L*34.+11.))-.5+(vec3(n3(L*90.),n3(L*90.+5.),n3(L*90.+11.))-.5)*.6;n=normalize(n+q*(m==3?.9:.22));}
 float g=m==3?26.:m==4?60.:m==1?30.:m==0?6.:14.,sp=m==3||m==4?1.8:m==1?.9:.20;float l=sat(dot(n,SUN));vec3 h=normalize(SUN-v);float s=pow(sat(dot(n,h)),g)*(g+8.)/24.*sp;float f=pow(1.-sat(dot(n,-v)),4.);
 if(m==0){float r=length(L.xy);b*=.90+.10*smoothstep(.0,.02,abs(fract(atan(L.y,L.x)/6.2831*12.)-.5)-.004)-.10*step(abs(fract(r*2.7)-.5),.008);b*=.93+.14*n2(L.xy*9.);} if(m==4){float r=length(L-vec3(cos(1.5708)*0.,.0,-.0));}
 vec3 c=b*(l*2.3*vec3(1.,.95,.88)+FILL*(.5+.5*n.z)+.010)+s*l*mix(vec3(1),b,m==3||m==4?1.:0.)*3.2*KS+f*vec3(.6,.7,1.)*.06*KS;float bk=pow(sat(dot(v,SUN)),5.);c+=pow(1.-abs(dot(n,v)),3.)*bk*vec3(1.,.86,.66)*3.*KS;o=vec4(c,1);}'''
FB=SKY+'''
uniform float SZ,GL,PLA,VIS;uniform vec3 PP;
void main(){lens();vec3 v=dir;vec3 c=sky(v);float occ=1.;vec3 e=(eye-PP);
 if(PLA>0.){float b=dot(e,v),h=b*b-dot(e,e)+1.;if(h>0.&&-b>0.){float t=-b-sqrt(h);vec3 n=normalize(e+v*t);float mu=dot(n,SUN);float z=n.z*.94+n.y*.34;float bd=n1(z*9.+4.)*.45+n1(z*23.)*.3+n1(z*61.)*.2;vec3 al=mix(vec3(.62,.43,.24),vec3(1.,.83,.57),bd);c=al*(smoothstep(-.12,.4,mu)*1.5*sat(mu+.12)+.002)+vec3(1.,.72,.42)*pow(1.-sat(dot(n,-v)),7.)*smoothstep(-.6,.5,mu)*1.8;occ=0.;}
  else if(b<0.){float ip=length(e-b*v);vec3 q=normalize(e-b*v);float g=exp(-(ip-1.)*60.);c+=vec3(1.,.70,.40)*g*pow(sat(.5+.5*dot(q,SUN)+.35*sat(dot(v,SUN))),3.)*2.2;}
  vec3 ax=normalize(vec3(.05,.34,.94));float tr=-dot(e,ax)/dot(v,ax);if(tr>0.){vec3 p=e+v*tr;float r=length(p);float q=(r-1.24)/1.03;bool bh=occ<.5&&tr>-dot(e,v)-sqrt(max(0.,h));if(q>0.&&q<1.&&!bh){float d=mix(.2,.85,smoothstep(.27,.29,q))*(1.-.9*smoothstep(.69,.70,q)*(1.-smoothstep(.78,.79,q)));d*=.75+.5*n1(q*60.)*n1(q*190.+3.)+.2*n1(q*400.);float sb=dot(p,SUN);float sh=sb<0.?smoothstep(.98,1.04,length(p-sb*SUN)):1.;float fs=pow(sat(dot(v,SUN)),6.);c=c*(1.-d*.8)+vec3(1.,.74,.48)*d*(.05+fs*.85)*sh;occ*=1.-d*.6;}}}
 float sd=dot(v,SUN);float a=acos(clamp(sd,-1.,1.));vec3 w=vec3(1.,.94,.84);c+=w*occ*smoothstep(SZ*1.15,SZ*.85,a)*60.;c+=w*GL*VIS*(SZ*SZ*1.1/(a*a+SZ*SZ*1.4)+exp(-a*13.)*.07*mix(vec3(1),vec3(1.,.72,.45),.6));vec3 sr=normalize(cross(SUN,vec3(0,0,1)));float sx=dot(v,sr),sy=dot(v,cross(sr,SUN));c+=vec3(.6,.75,1.)*GL*VIS*(exp(-abs(sy)/(SZ*.10+.0008))*exp(-abs(sx)*5.)*.55+exp(-abs(sx)/(SZ*.08+.0007))*exp(-abs(sy)*14.)*.35)*sat(dot(v,SUN)*9.);
 o=vec4(c,1);}
'''
def label():
    z=2048;i=Image.new('L',(z,z),0);d=ImageDraw.Draw(i);c=z/2;f=lambda n,s:ImageFont.truetype(str(FT/f'{n}.ttf'),s)
    for r,w in((.985,5),(.955,2),(.16,3)): d.ellipse((c-r*c,c-r*c,c+r*c,c+r*c),outline=255,width=w)
    for y,s,q in((.40,116,'THE SOUNDS OF EARTH'),(.655,66,'NASA'),(.72,58,'UNITED STATES OF AMERICA'),(.78,58,'PLANET EARTH')): d.text((c,y*z),s and q,font=f('oswald-500',s),fill=255,anchor='mm')
    d.text((.22*z,.5*z),'SIDE 1',font=f('oswald-500',64),fill=255,anchor='mm');d.text((.78*z,.5*z),'1977',font=f('oswald-500',64),fill=255,anchor='mm')
    return i.transpose(Image.FLIP_TOP_BOTTOM)
def make(w,h):
    f=Film(w,h);c=f.c;pa,va=f.ray(FA);pb,vb=f.ray(FB);lt=c.texture((2048,2048),1,label().tobytes());lt.build_mipmaps();lt.anisotropy=8
    r=np.random.default_rng(3);N=26000;q=np.zeros((N,4));e=np.array([A['eye'](6.3+1.8*k) for k in r.random(N)]);a=r.normal(0,1,(N,3));a/=np.linalg.norm(a,axis=1)[:,None];rad=.006+.50*r.random(N)**.62;q[:,:3]=e+a*rad[:,None];q[:,2]=q[:,2]*.0+r.normal(0,.0085,N)-.004;q[:,3]=(.00045+.0042*r.random(N)**7)*np.clip(rad/.04,.45,1.5);j=r.random((N,4))
    near=np.min(np.linalg.norm(q[:,None,:3]-np.array([A['eye'](t) for t in np.linspace(6.2,8.1,60)])[None],axis=2),1);ok=near>q[:,3]*1.6+.0022;V,I=ball(2);pi,vi,_=f.mesh(ICEV,ICEF,V,I,np.hstack([q,j])[ok],('3f 3f',('p','n')),('4f 4f/i',('i0','i1')));NI=int(ok.sum())
    pp,vp,_=f.mesh(PV,PF,probe());T1=type_('VOYAGER 1','oswald-600',150,64,w,h,.5,.60);T2=type_('ONE LIGHT-DAY FROM HOME','oswald-400',40,17,w,h,.5,.69)
    CUT=7.86
    def sceneA(t,lo,jt,seed):
        e=A['eye'](t);k=A['to'](t);L=A['lens'](t);cam=Cam(e,k,L[0],L[3],L[1],L[2]);sw=1.25-2.6*eio((t-2.75)/1.75,2);c.disable(moderngl.DEPTH_TEST);f.cam(pa,cam,(0,0),jt,seed,t);f.set(pa,SUN=SUN,STARS=1.,GROW=max(0.,eio((t-2.72)/1.35,2)),SW=sw,EDGE=.09,KL=-.75+.62*t*.62,LAB=0);lt.use(0);va.render();c.enable(moderngl.DEPTH_TEST)
        if t>5.6: a=cam.ap;f.cam(pi,cam,(lo[0]*a,lo[1]*a),jt,seed,t);f.set(pi,SUN=SUN);vi.render(instances=NI)
    SB=nz(V3(.10,1.,.10))
    eB=Path_((7.8,-2.2,-9.5,-1.6),(9.2,-1.2,-7.2,-.5),(10.6,1.6,-6.2,.9),(11.6,2.6,-8.6,1.5),(12.6,2.2,-17,1.9),(15.1,1.6,-21,2.0));tB=Path_((7.8,.2,0,.6),(9.2,.3,0,.4),(10.6,.4,.5,.5),(11.6,.9,6,1.0),(12.6,3.9,8,3.0),(15.1,3.95,8,3.0))
    pB=Path_((7.8,-1.6,-1.2,-.6),(9.3,-.2,-.4,.1),(10.7,.9,.3,.5),(11.7,3.2,2.0,1.2),(12.7,9.5,9.0,3.4),(15.1,18,40,8.5))
    def sceneB(t,lo,jt,seed):
        cam=Cam(eB(t),tB(t),44+10*(1-ss(7.8,9.2,t))+6*ss(10.8,12.2,t),-7+9*ss(8,11.5,t),7.,.0);c.disable(moderngl.DEPTH_TEST);f.cam(pb,cam,(0,0),jt,seed,t);out=ss(10.9,12.6,t);sz=.030*(1-out)+.0011*out;ds=2.9+17*ss(10.7,12.5,t)**2;ar=math.asin(1/ds);k=Path_((7.8,-.10),(9.4,.55),(10.35,1.0),(11.2,1.45),(12.6,1.9),(15.1,2.2))(t)[0];ax=nz(np.cross(nz(V3(.75,0,-1.)),SB));an=ar*k;PP=cam.e+(SB*math.cos(an)+np.cross(ax,SB)*math.sin(an))*ds;vis=ss(.985,1.05,k)
        f.set(pb,SUN=SB,STARS=1.,SZ=sz,VIS=float(vis),GL=1.1+2.2*math.exp(-((t-10.62)/.28)**2)+.9*out,PLA=1. if t<12.5 else 0.,PP=PP);vb.render();c.enable(moderngl.DEPTH_TEST)
        a=.55+t*.10;b=.35+.05*t;ry=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]);rz=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]);rx=np.array([[1,0,0],[0,math.cos(-1.05),-math.sin(-1.05)],[0,math.sin(-1.05),math.cos(-1.05)]]);M=rz@rx@ry
        f.cam(pp,cam,(0,0),jt,seed,t);f.set(pp,SUN=nz(SB+V3(-1.0,-1.15,.75)*1.0),FILL=(.05,.060,.085),KS=1.,MP=pB(t),MS=.62);pp['MR'].write(M.T.astype('f4').tobytes());vp.render()
    n=int(os.environ.get('N',16));NN=lambda t:n*2 if 6.2<t<8.05 else n
    def fr(t):
        def draw(q,*a): (sceneA if q<CUT else sceneB)(q,*a)
        a=f.frame(draw,t,NN(t),.6)
        # white ice right in front of the lens hides the join
        k=math.exp(-((t-CUT)/.085)**2)
        if k>.01: a=a*(1-k*.75)+np.array([1.5,1.38,1.2],np.float32)*k*1.1
        if t>11.9:
            z=1+.035*(1-eo((t-12.)/3.2,2));M=np.float32([[z,0,w/2*(1-z)],[0,z,h/2*(1-z)]]);sw=(t-12.05)/1.15;X=np.linspace(0,1,w,dtype=np.float32)[None];on=np.clip((sw*1.25-X)/.16,0,1);on=on*on*(3-2*on);gl=np.exp(-((X-sw*1.25)/.05)**2);m=cv2.warpAffine(T1,M,(w,h));a+=(m*on)[...,None]*np.array([.92,.94,.98],np.float32)*1.05+(m*gl)[...,None]*np.array([1.,.86,.62],np.float32)*5.
            k=ss(13.0,13.9,t);a+=(cv2.warpAffine(T2,M,(w,h))*k)[...,None]*np.array([1.,.80,.52],np.float32)*.85
        g=ss(0,.7,t)*(1-ss(14.55,14.97,t));return finish(a*g,t,bloom=.13,th=.75,streak=.10,vig=.55)
    return fr
if __name__=='__main__': main(make,DUR)
