"""pack_shorts.py NOCOM_ZIP WIFIES_FILM OUT.zip: the two shorts for a Windows PC, on top of the 2b2t package"""
import sys,zipfile,subprocess as sp;from pathlib import Path
D=Path(__file__).resolve().parents[1];src,film,out=sys.argv[1:];N='Shorts/';new={}
for p in (*(D/'nocom').glob('*.py'),D/'nocom/out/vo/words.json',*(D/'nocom/out/pr').glob('*.png'),*(D/'shorts'/n for n in('three.py','bases_plan.py')),*(D/'intro/assets/fonts').glob('*.ttf')): new['film/doc-studio/'+p.relative_to(D).as_posix()]=p
for n in('render_shorts.py','render_nc.py'): new[n]=D/'pc'/n
new|={'data/wifies.mp4':Path(film),'data/bases.wav':D/'shorts/out/bases.wav','data/three.wav':D/'shorts/out/three.wav'}
with zipfile.ZipFile(src) as a,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for i in a.infolist():
        n=i.filename.split('/',1)[1]
        if not n or i.is_dir() or n in new or n in('RENDER.bat','SMOOTH 60.bat','data/sound.m4a','nc_work.py') or n.startswith('film/doc-studio/nocom/out/pr/'): continue
        z.writestr(N+n,a.read(i))
    for n,p in new.items(): z.write(p,N+n)
    z.writestr(N+'RENDER.bat',(D/'pc/RENDER.bat').read_bytes().replace(b'render_pc.py',b'render_shorts.py').replace(b'MC Case - film',b'Shorts'))
print(round(Path(out).stat().st_size/1e6),'MB')
