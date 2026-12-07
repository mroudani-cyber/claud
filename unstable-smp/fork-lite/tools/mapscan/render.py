import zipfile,zlib,struct,sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import nbt
from nat import NAT
from PIL import Image
ZIP,dim=sys.argv[1],sys.argv[2]; x0,z0,x1,z1=map(int,sys.argv[3:7]); OUT=sys.argv[7]; YMAX=int(sys.argv[8]) if len(sys.argv)>8 else 9999
pre={'o':'region/','n':'DIM-1/region/','e':'DIM1/region/'}[dim]
W,H=x1-x0,z1-z0; img=Image.new('RGB',(W,H),(15,15,15)); px=img.load()
def col(name,y):
    h=(hash(name)*2654435761)&0xffffff; r,g,b=(h>>16)&255,(h>>8)&255,h&255
    k=0.35+0.65*max(0,min(1,(y+64)/384.0)); return (int(80+r*.68*k),int(80+g*.68*k),int(80+b*.68*k))
z=zipfile.ZipFile(ZIP)
def states(s):
    bs=nbt.g(s,'block_states',{}); pal=nbt.g(bs,'palette',[]); dat=nbt.g(bs,'data')
    names=[nbt.g(p,'Name','')[10:] for p in pal]
    if len(pal)<=1: return names,None,0
    bits=max(4,math.ceil(math.log2(len(pal)))); return names,dat,bits
for rx in range(x0>>9,((x1-1)>>9)+1):
  for rz in range(z0>>9,((z1-1)>>9)+1):
    try: data=z.read(pre+'r.%d.%d.mca'%(rx,rz))
    except KeyError: continue
    if len(data)<8192: continue
    for idx in range(1024):
        cx=rx*32+idx%32; cz=rz*32+idx//32
        if cx*16+16<=x0 or cx*16>=x1 or cz*16+16<=z0 or cz*16>=z1: continue
        off=struct.unpack('>I',b'\0'+data[idx*4:idx*4+3])[0]
        if off==0: continue
        o=off*4096; ln=struct.unpack('>I',data[o:o+4])[0]
        if o+5>len(data) or data[o+4]!=2: continue
        root=nbt.read(zlib.decompress(data[o+5:o+4+ln]))
        top={}
        for s in sorted(nbt.g(root,'sections',[]),key=lambda s:-nbt.g(s,'Y',0)):
            names,dat,bits=states(s)
            if all(n in NAT for n in names): continue
            sy=nbt.g(s,'Y')*16
            if sy>YMAX: continue
            per=64//bits if bits else 0
            for i in range(4095,-1,-1):
                yy=sy+(i>>8)
                if yy>YMAX: continue
                c=i&255
                if c in top: continue
                v=0 if not bits else (dat[i//per]>>((i%per)*bits))&((1<<bits)-1)
                nm=names[v] if v<len(names) else 'air'
                if nm not in NAT: top[c]=(nm,yy)
        for c,(nm,yy) in top.items():
            X=cx*16+(c&15)-x0; Z=cz*16+(c>>4)-z0
            if 0<=X<W and 0<=Z<H: px[X,Z]=col(nm,yy)
img.save(OUT); print('ok',OUT)
