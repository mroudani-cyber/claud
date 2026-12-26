"""clean.py ROOM… — takes single bright dots out of a room's computed light"""
import sys,numpy as np,cv2
from pathlib import Path
for r in sys.argv[1:]:
    p=Path(__file__).resolve().parent.parent/f'film3d/assets/rooms/{r}/mesh.npz';z=dict(np.load(p));L=z['LM'].astype(np.float32);n=0
    for a in L:
        for _ in range(2):
            m=np.dstack([cv2.medianBlur(a[...,c].copy(),5) for c in range(3)]);l=a[...,:3].max(2);k=(l>m.max(2)*1.6+.02)&(m.max(2)>0);a[...,:3][k]=m[k];n+=int(k.sum())
    z['LM']=L.astype(z['LM'].dtype);np.savez(p,**z);print(r,n)
