import zipfile, zlib, struct, sys, json, os, re
from multiprocessing import Pool
ZIP=sys.argv[1]; OUT=sys.argv[2]
def rd(b,i,t):
    if t==1: return b[i],i+1
    if t==2: return struct.unpack('>h',b[i:i+2])[0],i+2
    if t==3: return struct.unpack('>i',b[i:i+4])[0],i+4
    if t==4: return struct.unpack('>q',b[i:i+8])[0],i+8
    if t==5: return struct.unpack('>f',b[i:i+4])[0],i+4
    if t==6: return struct.unpack('>d',b[i:i+8])[0],i+8
    if t==7: n=struct.unpack('>i',b[i:i+4])[0]; return None,i+4+n
    if t==8: n=struct.unpack('>H',b[i:i+2])[0]; return b[i+2:i+2+n].decode('utf8','replace'),i+2+n
    if t==9:
        et=b[i]; n=struct.unpack('>i',b[i+1:i+5])[0]; i+=5; out=[]
        for _ in range(n): v,i=rd(b,i,et); out.append(v)
        return out,i
    if t==10:
        o={}
        while True:
            tt=b[i]; i+=1
            if tt==0: return o,i
            n=struct.unpack('>H',b[i:i+2])[0]; k=b[i+2:i+2+n].decode('utf8','replace'); i+=2+n
            v,i=rd(b,i,tt); o[k]=v
    if t==11: n=struct.unpack('>i',b[i:i+4])[0]; return None,i+4+4*n
    if t==12: n=struct.unpack('>i',b[i:i+4])[0]; return None,i+4+8*n
    raise Exception('tag %d'%t)
def txt(v):
    if isinstance(v,str):
        s=v
        try:
            j=json.loads(v)
            if isinstance(j,str): return j
            if isinstance(j,dict): return j.get('text','')+''.join(txt(x) if isinstance(x,dict) else str(x) for x in j.get('extra',[]))
        except Exception: pass
        return s
    if isinstance(v,dict): return (v.get('text','') or '')+''.join(txt(x) for x in (v.get('extra') or []))
    return ''
def region(name):
    out=[]
    try:
        with zipfile.ZipFile(ZIP) as z: data=z.read(name)
    except Exception: return name,out
    if len(data)<8192: return name,out
    for idx in range(1024):
        off=struct.unpack('>I',b'\0'+data[idx*4:idx*4+3])[0]
        if off==0: continue
        o=off*4096
        if o+5>len(data): continue
        ln=struct.unpack('>I',data[o:o+4])[0]
        if data[o+4]!=2: continue
        try: raw=zlib.decompress(data[o+5:o+4+ln])
        except Exception: continue
        if b'sign' not in raw and b'CustomName' not in raw: continue
        try: root,_=rd(raw,3+struct.unpack('>H',raw[1:3])[0],10)
        except Exception: continue
        for be in root.get('block_entities') or []:
            if not isinstance(be,dict): continue
            lines=[]
            for side in ('front_text','back_text'):
                ft=be.get(side)
                if isinstance(ft,dict):
                    lines+= [txt(m) for m in (ft.get('messages') or [])]
            if be.get('CustomName'): lines.append('NAME:'+txt(be['CustomName']))
            s=' | '.join(l.strip() for l in lines if l and l.strip() and l.strip()!='""')
            if s: out.append((be.get('x'),be.get('y'),be.get('z'),s[:160]))
    return name,out
if __name__=='__main__':
    with zipfile.ZipFile(ZIP) as z:
        names=[i.filename for i in z.infolist() if i.filename.endswith('.mca') and (i.filename.startswith('region/') or i.filename.startswith('DIM-1/region/') or i.filename.startswith('DIM1/region/'))]
    res={}
    with Pool(max(1,os.cpu_count()-1)) as p:
        for k,(n,o) in enumerate(p.imap_unordered(region,names,chunksize=4)):
            if o: res[n]=o
            if k%200==0: print(k,len(names),flush=True)
    json.dump(res,open(OUT,'w')); print('done',flush=True)
