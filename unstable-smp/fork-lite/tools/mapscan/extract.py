# extract build packs: python extract.py zip scan.json outdir
import zipfile,zlib,struct,sys,os,json,math,gzip
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import nbt
from nat import NAT
from multiprocessing import Pool
ZIP,SCAN,OUTD=sys.argv[1:4]
# name, dim, x, z, title, translate-to (x,z) or None
B=[("zam_empire","o",20158,20292,"Zam Empire",None),("wemmbu_civ","o",17751,21082,"Wemmbu Civ",None),
("clown_vault","n",3271,-634,"Clown Vault",None),("pirate_civ","o",-259173,260342,"Pirate Civ",None),
("parrot_trap","o",30488,-24123,"Parrot Trap",None),("spokes_castle","o",12033,12443,"Spoke's Castle",None),
("jadens_castle","o",-236986,-4172,"Jaden's Castle",None),("spokes_base","o",1651,1129,"Spoke's Base",None),
("manes_tree","o",-35373,-62456,"Mane's Tree",None),("bandit_cave","o",12788,-1466,"Bandit Cave",None),
("mist_cave","o",12322,-107877,"Mist Cave",None),("null_prison","n",9997761,9996763,"Null Prison",None),
("parrot_wifies_base","o",1347,-915,"Parrot & Wifies Base",None),("tavern","o",29960,-20843,"Tavern",None),
("farlands_orbital","o",12567491,-30545,"Farlands Orbital",None),("law_orbital","o",-334462,-3389,"Law Orbital",None),
("law_prison","o",42300,37650,"Law Prison",None),("clown_bedrock_civ","o",48224,-5609,"ClownPierce Bedrock Civ",None),
("proton_control","n",5230,4712,"Prison Control Tower",None),("wifies_cabin","o",1196382,89557,"Wifies & Parrot Cabin",None),
("farlands_portal","o",12805142,-198,"Farlands Portal",None),("linn_tower","o",-436773,-35411,"Linn Tower",None),
("coinmonkes","o",-40135,37159,"CoinMonkes Nautilus Shop",None),("clown_civ","n",2128,2160,"ClownPierce's Nether Kingdom",(32,624)),
("wemmbu_egg_base","o",22955,21474,"Wemmbu & Egg Base",None),("wheat_civ","o",23400,25000,"Wheat Civ",None),
("mist_civ","o",750,-105599,"Mist Civ",None),("warden_civ","o",35081,23754,"Warden Civ",None),
("flames_base","o",5621,8721,"Flame's Base",None),("the_end","e",0,0,"End Island",None)]
PRE={'o':'region/','n':'DIM-1/region/','e':'DIM1/region/'}
CAP=50
def chunks_for(b):
    name,dim,x,z=b[:4]
    d=json.load(open(SCAN)); pts=set()
    for n,v in d.items():
        if n.startswith(PRE[dim]):
            for t in v:
                if t[0]!='err' and t[2]>=3: pts.add((t[0],t[1]))
    cx,cz=x>>4,z>>4
    seen={p for p in pts if abs(p[0]-cx)<=4 and abs(p[1]-cz)<=4}; st=list(seen)
    while st:
        q=st.pop()
        for dx in range(-2,3):
            for dz in range(-2,3):
                r=(q[0]+dx,q[1]+dz)
                if r in pts and r not in seen and abs(r[0]-cx)<=CAP and abs(r[1]-cz)<=CAP: seen.add(r); st.append(r)
    # fill holes: chunks enclosed (gap<=2) and 1-chunk margin
    core=set(seen)
    for (a,c) in list(core):
        for dx in range(-1,2):
            for dz in range(-1,2): seen.add((a+dx,c+dz))
    return core,seen
def heights(root):
    hm=nbt.g(nbt.g(root,'Heightmaps',{}) or {},'WORLD_SURFACE')
    if not hm: return None
    out=[]
    for i in range(256):
        l=hm[i//7]; v=(l>>((i%7)*9))&511; out.append(v-1-64)
    return out
def section_art(s):
    bs=nbt.g(s,'block_states',{}) or {}
    for p in nbt.g(bs,'palette',[]) or []:
        nm=nbt.g(p,'Name','')
        if nm.startswith('minecraft:') and nm[10:] not in NAT: return True
        if not nm.startswith('minecraft:'): return True
    return False
def section_air(s):
    bs=nbt.g(s,'block_states',{}) or {}; pal=nbt.g(bs,'palette',[]) or []
    return all(nbt.g(p,'Name','') in ('minecraft:air','minecraft:cave_air','minecraft:void_air') for p in pal)
def build(b):
    name,dim,x,z,title,tr=b
    core,allc=chunks_for(b)
    z_=zipfile.ZipFile(ZIP)
    byreg={}
    for c in allc: byreg.setdefault((c[0]>>5,c[1]>>5),[]).append(c)
    out=[]; stats=[0,0]
    for (rx,rz),cs in byreg.items():
        try: data=z_.read(PRE[dim]+'r.%d.%d.mca'%(rx,rz))
        except KeyError: continue
        if len(data)<8192: continue
        for (cx,cz) in cs:
            idx=(cx&31)+(cz&31)*32
            off=struct.unpack('>I',b'\0'+data[idx*4:idx*4+3])[0]
            if off==0: continue
            o=off*4096
            if o+5>len(data) or data[o+4]!=2: continue
            ln=struct.unpack('>I',data[o:o+4])[0]
            try: root=nbt.read(zlib.decompress(data[o+5:o+4+ln]))
            except Exception: continue
            if nbt.g(root,'Status','')!='minecraft:full': continue
            secs=[s for s in nbt.g(root,'sections',[]) if nbt.g(s,'block_states') is not None]
            secs.sort(key=lambda s:nbt.g(s,'Y'))
            if dim=='o':
                h=heights(root)
                surf=min(h) if h else 60
                y0=(surf>>4)-1
                if (cx,cz) in core:
                    arts=[nbt.g(s,'Y') for s in secs if section_art(s)]
                    if arts: y0=min(y0,min(arts)-1)
                y0=max(y0,-4)
            else:
                y0=-99
            keep=[s for s in secs if nbt.g(s,'Y')>=y0]
            while keep and section_air(keep[-1]): keep.pop()
            ns=nbt.TL(10,[{'Y':(1,nbt.g(s,'Y')),'block_states':s['block_states']} for s in keep])
            bes=nbt.TL(10,[be for be in (nbt.g(root,'block_entities',[]) or []) if isinstance(be,dict) and nbt.g(be,'y',-999)>=y0*16])
            out.append({'x':(3,cx),'z':(3,cz),'y0':(3,max(y0,-64) if dim!='o' else y0),'core':(1,1 if (cx,cz) in core else 0),'sections':(9,ns),'block_entities':(9,bes)})
            stats[0]+=1; stats[1]+=len(keep)
    root={'name':(8,name),'title':(8,title),'dim':(8,{'o':'minecraft:overworld','n':'minecraft:the_nether','e':'minecraft:the_end'}[dim]),
          'dx':(3,(tr[0]-x) if tr else 0),'dz':(3,(tr[1]-z) if tr else 0),'cx':(3,x),'cz':(3,z),'chunks':(9,nbt.TL(10,out))}
    raw=nbt.write(root)
    with gzip.open(os.path.join(OUTD,name+'.nbt.gz'),'wb',compresslevel=9) as f: f.write(raw)
    return name,len(core),stats[0],stats[1],os.path.getsize(os.path.join(OUTD,name+'.nbt.gz'))
if __name__=='__main__':
    os.makedirs(OUTD,exist_ok=True)
    only=sys.argv[4].split(',') if len(sys.argv)>4 else None
    todo=[b for b in B if not only or b[0] in only]
    with Pool(min(len(todo),os.cpu_count())) as p:
        for r in p.imap_unordered(build,todo): print(*r,flush=True)
