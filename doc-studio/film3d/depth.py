"""how far away everything in a picture is: Depth Anything V2 small (Apache 2.0) → assets/depth/<hash>.png, 0 far … 255 near"""
import cv2,numpy as np,hashlib
from pathlib import Path
H=Path(__file__).parent;OUT=H/'assets/depth';OUT.mkdir(parents=True,exist_ok=True);_n=None
def of(im):
    a=np.ascontiguousarray(cv2.resize(im[...,:3],(910,518),interpolation=cv2.INTER_AREA));f=OUT/(hashlib.md5(a.tobytes()).hexdigest()[:16]+'.png')
    if f.exists(): return cv2.imread(str(f),0)
    global _n
    if _n is None:
        import onnxruntime as o;c=o.SessionOptions();c.intra_op_num_threads=2;_n=o.InferenceSession(str(H/'assets/models/da2s.onnx'),c,providers=['CPUExecutionProvider'])
    x=((a[...,::-1]/255.-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None];d=_n.run(None,{_n.get_inputs()[0].name:x})[0].squeeze().astype(np.float32)
    lo,hi=np.percentile(d,[2,98]);d=np.clip((d-lo)/max(1e-6,hi-lo),0,1);d=cv2.resize(d,(800,450),interpolation=cv2.INTER_LINEAR);d=cv2.dilate(d,np.ones((5,5)));d=cv2.GaussianBlur(d,(0,0),2.2);d=(d*255).astype(np.uint8)
    t=f.with_suffix('.tmp.png');cv2.imwrite(str(t),d);t.replace(f);return d
