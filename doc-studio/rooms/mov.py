"""the recordings inside the photographs: the walk through the door, and the same steps in two worlds"""
import sys,json,cv2;from pathlib import Path;import film as M;H=Path(__file__).resolve().parent;c=json.load(open(H/'out/cue2.json'))['cue'];O=H/'out/mov';O.mkdir(exist_ok=True);g=M.G()
w=lambda n,k,a:cv2.imwrite(str(O/f'{n}{k:04d}.jpg'),cv2.resize((M.video(a)*255).astype('u1'),(1600,900),interpolation=cv2.INTER_CUBIC)[...,::-1],[1,94])
for k in range(int((c['back']-c['port'])*24)+4): w('ph_rooms',k,M.hud(M.view(g,k/24,[(-1,c['back']-c['port']+.02,(32.0,39.8,12),(32.45,34.2,12))],[(0,0,180,-2),(.12,.42,180,-8)])))
def two(t,late,full):
    u=t-(.14 if late else 0);return M.hud(M.view(g,u,[(-1,0,(32.45,24.6,12),(32.45,24.6,12))],[(0,0,-4,-7)]))
for k in range(int((c['dark']-c['then']+.2)*24)+3): w('live_a',k,two(k/24,False,True));w('live_b',k,two(k/24,True,False))
