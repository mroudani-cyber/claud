"""look.py ROOM OUT.jpg ex,ey,ez,tx,ty,tz[,lens] …  — quick pictures of a place with players in it"""
import sys;from pathlib import Path;H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'flow'))
from flow import *
import world as WD
r=sys.argv[1];g=R3.GL(960,540);w=World(g,r);o=[]
for a in sys.argv[3:]:
    q=[float(v) for v in a.split(',')];p=Path3([(0,q[:3],q[3:6],0,q[6] if len(q)>6 else 1.),(1,q[:3],q[3:6],0,q[6] if len(q)>6 else 1.)])
    P=sum([player('Steve',at,yaw,{}) for at,yaw in WD.STAND.get(r,[])],[]);im=film(w.shot(p,.5,(),P,10,0.),1,960,540);o.append(im)
while len(o)%2: o.append(o[0]*0)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[i:i+2]) for i in range(0,len(o),2)]))
