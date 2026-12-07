import zipfile,zlib,struct,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import nbt
from PIL import Image
Z=zipfile.ZipFile(sys.argv[1]); x0,z0,x1,z1=map(int,sys.argv[2:6]); OUT=sys.argv[6]
W,H=x1-x0,z1-z0; hm=[[None]*W for _ in range(H)]
for rx in range(x0>>9,((x1-1)>>9)+1):
  for rz in range(z0>>9,((z1-1)>>9)+1):
    try: data=Z.read('region/r.%d.%d.mca'%(rx,rz))
    except KeyError: continue
    for idx in range(1024):
        cx=rx*32+idx%32; cz=rz*32+idx//32
        if cx*16+16<=x0 or cx*16>=x1 or cz*16+16<=z0 or cz*16>=z1: continue
        off=struct.unpack('>I',b'\0'+data[idx*4:idx*4+3])[0]
        if off==0: continue
        o=off*4096; ln=struct.unpack('>I',data[o:o+4])[0]
        r=nbt.read(zlib.decompress(data[o+5:o+4+ln]))
        h=nbt.g(nbt.g(r,'Heightmaps',{}) or {},'MOTION_BLOCKING_NO_LEAVES') or nbt.g(nbt.g(r,'Heightmaps',{}) or {},'WORLD_SURFACE')
        if not h: continue
        for i in range(256):
            v=((h[i//7]>>((i%7)*9))&511)-64
            X=cx*16+i%16-x0; Zz=cz*16+i//16-z0
            if 0<=X<W and 0<=Zz<H: hm[Zz][X]=v
img=Image.new('RGB',(W,H)); px=img.load()
for z in range(H):
    for x in range(W):
        v=hm[z][x]
        if v is None: px[x,z]=(255,0,255); continue
        l=hm[z][x-1] if x>0 and hm[z][x-1] is not None else v
        u=hm[z-1][x] if z>0 and hm[z-1][x] is not None else v
        sh=max(-1,min(1,((v-l)+(v-u))/4.0))
        base=int(60+ (v-40)*2.2); base=max(0,min(255,base))
        c=max(0,min(255,int(base+sh*70)))
        px[x,z]=(c,c,int(c*0.9))
img=img.resize((W*2,H*2),Image.NEAREST); img.save(OUT); print('ok')
