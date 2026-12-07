import zipfile,zlib,struct,sys,json,os
sys.path.insert(0,os.path.dirname(__file__))
from signs import rd
from multiprocessing import Pool
ZIP=sys.argv[1]
def region(name):
    out=[]
    with zipfile.ZipFile(ZIP) as z: data=z.read(name)
    if len(data)<8192: return out
    for idx in range(1024):
        off=struct.unpack('>I',b'\0'+data[idx*4:idx*4+3])[0]
        if off==0: continue
        o=off*4096
        if o+5>len(data) or data[o+4]!=2: continue
        ln=struct.unpack('>I',data[o:o+4])[0]
        try: raw=zlib.decompress(data[o+5:o+4+ln])
        except Exception: continue
        if b'Command' not in raw: continue
        try: root,_=rd(raw,3+struct.unpack('>H',raw[1:3])[0],10)
        except Exception: continue
        for be in root.get('block_entities') or []:
            if isinstance(be,dict) and be.get('Command'): out.append((name.split('/')[0],be.get('x'),be.get('y'),be.get('z'),be['Command'][:200]))
    return out
if __name__=='__main__':
    with zipfile.ZipFile(ZIP) as z:
        names=[i.filename for i in z.infolist() if i.filename.endswith('.mca') and (i.filename.startswith('region/') or i.filename.startswith('DIM-1/region/') or i.filename.startswith('DIM1/region/'))]
    res=[]
    with Pool(os.cpu_count()) as p:
        for o in p.imap_unordered(region,names,chunksize=4): res+=o
    json.dump(res,open(sys.argv[2],'w')); print(len(res))
