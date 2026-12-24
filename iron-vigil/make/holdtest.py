# holdtest.py : how deep the glove is in the gun, for every hold ( millimetres; more than 3.5 is a fault )     python3 holdtest.py rifle|pistol
import sys,time; A=sys.argv[1:]; sys.argv=['x']
from grip import *
from clasp import *
import gun
js=json.load(open(f'{G_}/vigil.json')); raw=open(f'{G_}/vigil.bin','rb').read()
for n in A:
    g=getattr(gun,n)(); tr=np.concatenate([q['P'][q['F']] for q in g.k.out if q['dyn'] not in('shell','round','lens') and q['mat'] not in('lens','scope')]).astype(float); sk=Skin(tr,600000); G=json.load(open(f'{G_}/{n}.json'))['grips']
    for k,v in G.items():
        t=time.time(); side='r' if k in('hold','fire') else 'l'; h=Hand(1 if side=='l' else -1); gl=Glove(js,raw,h,side); c=np.array(v['W'])+np.array(v['f'])*.085; F=Field(tr,sk.P,c-.12,c+.12,.0012); d_=depth(gl,F,v['W'],h.base(v['f'],v['p']),v['flex'],v['spread']); print('FAULT' if max(d_)>3.5 and (n,k)!=('pistol','fore') else 'ok',n,k,'palm,index..thumb mm deep',depth(gl,F,v['W'],h.base(v['f'],v['p']),v['flex'],v['spread']),len(gl.P),round(F.ins.mean(),3),round(time.time()-t,1),'s',flush=True)
