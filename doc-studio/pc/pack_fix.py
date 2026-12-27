"""pack_fix.py OUT scene.py… — corrections for a Nocom folder that is already rendering (fix_ranges.json: what each one touches; a correction that is already in is skipped)"""
import sys,json,zipfile;from pathlib import Path
P=Path(__file__).resolve().parent;D=P.parent;sys.path.insert(0,str(D/'nocom'));import film
J=json.loads((P/'fix_ranges.json').read_text());o,*S=sys.argv[1:];N=int(film.TOTAL*24)
for j in J:
    bad=lambda c,q:any(a<=q<b for a,b in j['pictures'].get(f'{c[1]}_{c[2]}',[]));j['pieces']=sorted({n//240 for n in range(N) if any(bad(c,q) for c,q in film.wants(n))});print(j['id'],'pieces',j['pieces'],'pictures',len({(c[1],c[2],q) for n in range(N) for c,q in film.wants(n) if bad(c,q)}))
with zipfile.ZipFile(o,'w',zipfile.ZIP_DEFLATED) as z:
    z.write(P/'FIX.bat','Nocom-FIX/FIX.bat');z.write(P/'fix_nc.py','Nocom-FIX/fix_nc.py');z.writestr('Nocom-FIX/fix.json',json.dumps(J))
    z.write(P/'SMOOTH.bat','Nocom-FIX/SMOOTH 60.bat');z.write(P/'render_nc.py','Nocom-FIX/new/render_nc.py');z.write(P/'nc_work.py','Nocom-FIX/new/nc_work.py')
    for s in S: z.write(D/'nocom'/s if s.endswith('.py') else s,f'Nocom-FIX/new/{Path(s).name}')
