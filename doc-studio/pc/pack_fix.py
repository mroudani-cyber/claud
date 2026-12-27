"""pack_fix.py OUT ID scene.py… — a small correction for a Nocom folder that is already rendering.  the ranges are written below"""
import sys,json,zipfile;from pathlib import Path
P=Path(__file__).resolve().parent;D=P.parent;sys.path.insert(0,str(D/'nocom'));import film
RANGES=json.loads((P/'fix_ranges.json').read_text());o,i,*S=sys.argv[1:];bad=lambda c,q:any(a<=q<b for a,b in RANGES.get(f'{c[1]}_{c[2]}',[]));N=int(film.TOTAL*24)
pieces=sorted({n//240 for n in range(N) if any(bad(c,q) for c,q in film.wants(n))})
with zipfile.ZipFile(o,'w',zipfile.ZIP_DEFLATED) as z:
    z.write(P/'FIX.bat','Nocom-FIX/FIX.bat');z.write(P/'fix_nc.py','Nocom-FIX/fix_nc.py');z.writestr('Nocom-FIX/fix.json',json.dumps(dict(id=i,pictures=RANGES,pieces=pieces)))
    for s in S: z.write(D/'nocom'/s,f'Nocom-FIX/new/{s}')
print(o,'pieces',pieces,'pictures',len({(c[1],c[2],q) for n in range(N) for c,q in film.wants(n) if bad(c,q)}))
