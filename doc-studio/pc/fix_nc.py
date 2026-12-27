"""puts corrected scenes into the Nocom folder, removes only the pictures drawn with the old ones, then goes on rendering"""
import json,shutil,sys,subprocess;from pathlib import Path
H=Path(__file__).resolve().parent;J=json.loads((H/'fix.json').read_text())
R=next((p for p in(H,H.parent,H/'Nocom',H.parent/'Nocom',H.parent.parent) if (p/'render_nc.py').exists()),None)
if R is None: print('\nThis folder is in the wrong place.\nMove the folder "Nocom-FIX" into your "Nocom" folder (next to RENDER.bat) and start FIX.bat again.');sys.exit(1)
O=(R/'fixes.txt').read_text() if (R/'fixes.txt').exists() else '';D=[p for p in J if p['id'] not in O.split()]
if D:
    G=[];M=[]
    for j in D: G+=[p for k,L in j['pictures'].items() for a,b in L for q in range(a,b) if (p:=R/'pictures'/k/f'{q:05d}.jpg').exists()];M+=[R/'pieces'/f'{n:04d}.mp4' for n in j['pieces']]+[R/'Nocom - first 2 minutes.mp4',R/'Nocom.mp4']
    try:
        for p in dict.fromkeys(G+M): p.unlink(missing_ok=True)
    except PermissionError: print('\nThe render window (or the video) is still open. Close it, then start FIX.bat again.');sys.exit(1)
    for f in (H/'new').glob('*.py'): shutil.copyfile(f,(R if f.name in('render_nc.py','nc_work.py') else R/'film/doc-studio/nocom')/f.name)
    if (H/'new/sound.m4a').exists(): shutil.copyfile(H/'new/sound.m4a',R/'data/sound.m4a')
    with open(R/'fixes.txt','a') as o: o.write(''.join(j['id']+'\n' for j in D))
    print(f'\nFixed. {len(set(G))} old pictures will be drawn again, everything else is kept.\n')
else: print('\nThis fix is already in. Going on.\n')
if '--smooth' in sys.argv: import os;os.environ['NC_FPS']='60'
if '--no-render' not in sys.argv: sys.exit(subprocess.call([sys.executable,'-X','utf8',str(R/'render_nc.py')],cwd=R))
