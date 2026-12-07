import gzip,os,sys,zipfile
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import nbt
SRC,OUT=sys.argv[1],sys.argv[2]
MOVE={'null_prison':(-1500,-1500)}
z=zipfile.ZipFile(OUT,'w',zipfile.ZIP_STORED)
order=[]
for f in sorted(os.listdir(SRC)):
    if not f.endswith('.nbt.gz'): continue
    r=nbt.read(gzip.open(os.path.join(SRC,f)).read()); name=nbt.g(r,'name')
    if name in MOVE:
        r['dx']=(3,MOVE[name][0]-nbt.g(r,'cx')); r['dz']=(3,MOVE[name][1]-nbt.g(r,'cz'))
    ch=list(nbt.g(r,'chunks'))
    ch.sort(key=lambda c:((nbt.g(c,'x')>>3),(nbt.g(c,'z')>>3)))
    parts=[ch[i:i+200] for i in range(0,len(ch),200)]
    for i,p in enumerate(parts):
        rr=dict(r); rr['chunks']=(9,nbt.TL(10,p)); rr['part']=(3,i); rr['parts']=(3,len(parts))
        z.writestr('%s/%03d.nbt.gz'%(name,i),gzip.compress(nbt.write(rr),9))
    print(name,len(ch),len(parts))
z.close(); print(os.path.getsize(OUT))
