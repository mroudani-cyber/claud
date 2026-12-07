import zipfile,zlib,struct,sys,os,math,gzip
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import nbt
BZ,WZ,names=sys.argv[1],sys.argv[2],sys.argv[3].split(',')
bz=zipfile.ZipFile(BZ); wz=zipfile.ZipFile(WZ)
def blocks(sec):
    bs=nbt.g(sec,'block_states',{}); pal=[nbt.g(p,'Name') for p in nbt.g(bs,'palette',[])]; dat=nbt.g(bs,'data')
    if len(pal)<=1: return [pal[0] if pal else 'minecraft:air']*4096
    bits=max(4,math.ceil(math.log2(len(pal)))); per=64//bits; m=(1<<bits)-1
    return [pal[(dat[i//per]>>((i%per)*bits))&m] for i in range(4096)]
def wchunk(dim,cx,cz,cache={}):
    pre={'minecraft:overworld':'region/','minecraft:the_nether':'DIM-1/region/','minecraft:the_end':'DIM1/region/'}[dim]
    k=(pre,cx>>5,cz>>5)
    if k not in cache:
        try: cache[k]=wz.read(pre+'r.%d.%d.mca'%(cx>>5,cz>>5))
        except KeyError: cache[k]=b''
    data=cache[k]
    if len(data)<8192: return None
    idx=(cx&31)+(cz&31)*32; off=struct.unpack('>I',b'\0'+data[idx*4:idx*4+3])[0]
    if off==0: return None
    o=off*4096; ln=struct.unpack('>I',data[o:o+4])[0]
    return nbt.read(zlib.decompress(data[o+5:o+4+ln]))
for name in names:
    tot=same=missing=0; diffs={}
    for e in sorted(n for n in bz.namelist() if n.startswith(name+'/')):
        r=nbt.read(gzip.decompress(bz.read(e))); dim=nbt.g(r,'dim'); dx=nbt.g(r,'dx')>>4; dz=nbt.g(r,'dz')>>4
        for c in nbt.g(r,'chunks'):
            w=wchunk(dim,nbt.g(c,'x')+dx,nbt.g(c,'z')+dz)
            if w is None: missing+=1; continue
            ws={nbt.g(s,'Y'):s for s in nbt.g(w,'sections',[])}
            for s in nbt.g(c,'sections'):
                a=blocks(s); y=nbt.g(s,'Y')
                if y not in ws: missing+=1; continue
                b=blocks(ws[y])
                for i in range(4096):
                    tot+=1
                    if a[i]==b[i]: same+=1
                    else: diffs[(a[i],b[i])]=diffs.get((a[i],b[i]),0)+1
    print(name,'blocks',tot,'identical %.3f%%'%(100*same/max(1,tot)),'missing',missing)
    for k,v in sorted(diffs.items(),key=lambda kv:-kv[1])[:8]: print('   ',v,k)
