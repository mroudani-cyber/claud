"""One camera, five sets. Every move is eased like After Effects' 65% keyframes and starts before the last one ends."""
import math
FPS=24;DUR=15.4;N=int(DUR*FPS);LENS=28
def bez(p,x1=.65,x2=.35):
    if p<=0:return 0.
    if p>=1:return 1.
    lo,hi=0.,1.
    for _ in range(40):
        s=(lo+hi)/2;x=3*(1-s)**2*s*x1+3*(1-s)*s*s*x2+s**3
        if x<p:lo=s
        else:hi=s
    return 3*(1-s)*s*s+s**3
def E(t,a,b,i=.65,o=.65): return bez((t-a)/(b-a),i,1-o)
L=lambda a,b,p:a+(b-a)*p
lg=lambda a,b,p:math.exp(L(math.log(a),math.log(b),p))
# --- portal 1: a video on the monitor (room 1) = a window into world 1
SCR=(0.,0.,1.12,.66,.37125)                      # monitor screen: centre, width, height
TH=(530/3200,1200/1800,1370/3200,1668/1800)      # first video on the real channel page
P1=(SCR[0]+((TH[0]+TH[2])/2-.5)*SCR[3],0.,SCR[2]+(.5-(TH[1]+TH[3])/2)*SCR[4]);P1w=(TH[2]-TH[0])*SCR[3];P1h=(TH[3]-TH[1])*SCR[4]
K1=27.;W1=(0.,0.,2.34);DY=9.                      # window centre in world 1; the runner stands at y=DY
# --- portal 2: the television (room 2) = a window into world 3
X2=8.;TVc=(-.065,-.3915,1.045);TVw,TVh=.3685,.28;K2=13.;W2=(X2,-.4,2.6)
def world(t):
    """camera in world units, valid from the dive to the pull-back"""
    d=E(t,1.45,4.55,.58,.68);D=lg(1.62*K1+DY,7.2,d)-.5*E(t,4.0,6.6,.5,.5)-.0
    a=E(t,.0,3.5,.35,.6);dx=L(.30,0,a);dz=L(.13,0,E(t,.3,3.6,.4,.7))
    y=DY-D;x=dx*D;z=W1[2]+dz*D-.49*E(t,2.9,4.6)
    yaw=math.atan(dx)*1.02+.075*(1-E(t,1.2,3.4));pitch=-math.atan(dz)*.98+.028*(1-E(t,1.2,3.4));roll=0.
    x+=X2*E(t,3.75,6.15,.55,.6);y+=.5*E(t,6.6,8.4,.5,.6)
    if t>8.0:
        q=E(t,8.05,10.55,.6,.75);D0=DY-y;y=DY-lg(D0,K2*2.05+DY+.4,q);z=L(z,W2[2]-K2*.02,E(t,8.05,10.0));x+=K2*.10*q
    return x,y,z,yaw,pitch,roll
def room1(t): x,y,z,*r=world(t);return (P1[0]+(x-W1[0])/K1,P1[1]+(y-W1[1])/K1,P1[2]+(z-W1[2])/K1,*r)
BOARD=(-1.62,.0,1.60);PRINT=(-1.50,-.03,1.47)
T2=8.3                                             # the flat chapter ends inside a photo; that photo is the television picture
def room2(t):
    q=E(t,T2,10.5,.55,.75);D=lg(.262,2.05,q);x,y,z=TVc[0]+.085*q,TVc[1]-D,TVc[2]-.04*q;yw=p=r=0.
    a=E(t,9.75,12.25,.65,.7);b=E(t,11.55,14.6,.6,.85)
    x+=(BOARD[0]-TVc[0]-.08)*a;z+=(BOARD[2]-1.0)*a;y+=.72*a
    x+=(PRINT[0]-BOARD[0])*b;y=L(y,PRINT[1]-.335,b);z=L(z,PRINT[2],b)
    return x,y,z,yw+.10*a*(1-b),p,r-.055*a*(1-b)-.035*b
def project(cam,P,asp=16/9):
    x,y,z,yw,pt,ro=cam;dx,dy,dz=P[0]-x,P[1]-y,P[2]-z
    # yaw>0 turns left (camera sits to the right and looks back at the subject)
    c,s=math.cos(-yw),math.sin(-yw);dx,dy=c*dx-s*dy,s*dx+c*dy
    c,s=math.cos(-pt),math.sin(-pt);dy,dz=c*dy-s*dz,s*dy+c*dz
    if dy<1e-4:return None
    u,v=dx/dy*LENS/36,-dz/dy*LENS/36;c,s=math.cos(ro),math.sin(ro);u,v=c*u-s*v*1,s*u+c*v
    return (u+.5)*1920,540+v*1920
if __name__=='__main__':
    for i in range(0,N,8):
        t=i/FPS;print(round(t,2),[round(v,2) for v in world(t)],'|',[round(v,2) for v in room1(t)] if t<5 else '', [round(v,2) for v in room2(t)] if t>8 else '')
