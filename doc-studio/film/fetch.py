"""CC0 surfaces from ambientCG and Poly Haven → one lit colour picture each (colour × raking light from the normal map)."""
import json,urllib.request as u,zipfile,io,cv2,numpy as np
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
A=Path(__file__).parent/'assets/t';A.mkdir(parents=True,exist_ok=True);G=lambda x:u.urlopen(u.Request(x,headers={'User-Agent':'doc-studio'}),timeout=120).read()
AC=['Paper001','Paper005','Cork001','Cork004','Fabric030','Fabric062','Cardboard001'];PH=['black_walnut_veneer_01','brushed_concrete','brown_leather','concrete_wall_008','rough_linen','wood_table_worn','dark_wooden_planks','chipped_concrete']
def lit(name,c,n):
    c=cv2.imdecode(np.frombuffer(c,np.uint8),1);n=cv2.imdecode(np.frombuffer(n,np.uint8),1).astype(np.float32)/127.5-1;n=cv2.resize(n,c.shape[1::-1]);s=np.clip(1+.9*(-.6*n[...,2]+.8*n[...,1]),.45,1.6)
    cv2.imwrite(str(A/f'{name}.jpg'),np.clip(c*s[...,None],0,255).astype(np.uint8),[1,94]);print(name,c.shape,flush=True)
def one(q):
    if (A/f'{q}.jpg').exists(): return
    try:
        if q in AC: z=zipfile.ZipFile(io.BytesIO(G(f'https://ambientcg.com/get?file={q}_2K-JPG.zip')));g=lambda k:z.read(next(n for n in z.namelist() if k in n));lit(q,g('_Color'),g('_NormalGL'))
        else: d=json.loads(G('https://api.polyhaven.com/files/'+q));lit(q,G(d['Diffuse']['2k']['jpg']['url']),G(d['nor_gl']['2k']['jpg']['url']))
    except Exception as e: print('no',q,e)
if __name__=='__main__':
    with ThreadPoolExecutor(4) as P: list(P.map(one,AC+PH))
