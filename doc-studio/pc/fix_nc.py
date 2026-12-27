"""puts corrected scenes into the Nocom folder, removes only the pictures drawn with the old ones, then goes on rendering"""
import json,shutil,sys,subprocess;from pathlib import Path
H=Path(__file__).resolve().parent;J=json.loads((H/'fix.json').read_text())
R=next((p for p in(H,H.parent,H/'Nocom',H.parent/'Nocom',H.parent.parent) if (p/'render_nc.py').exists()),None)
if R is None: print('\nThis folder is in the wrong place.\nMove the folder "Nocom-FIX" into your "Nocom" folder (next to RENDER.bat) and start FIX.bat again.');sys.exit(1)
if not (R/'fixes.txt').exists() or J['id'] not in (R/'fixes.txt').read_text():
    P=[R/'pictures'/k/f'{q:05d}.jpg' for k,L in J['pictures'].items() for a,b in L for q in range(a,b)];G=[p for p in P if p.exists()];M=[R/'pieces'/f'{n:04d}.mp4' for n in J['pieces']]+[R/'Nocom - first 2 minutes.mp4',R/'Nocom.mp4']
    try:
        for p in G+[m for m in M if m.exists()]: p.unlink()
    except PermissionError: print('\nThe render window (or the video) is still open. Close it, then start FIX.bat again.');sys.exit(1)
    for f in (H/'new').glob('*.py'): shutil.copyfile(f,R/'film/doc-studio/nocom'/f.name)
    with open(R/'fixes.txt','a') as o: o.write(J['id']+'\n')
    print(f'\nFixed. {len(G)} old pictures will be drawn again, everything else is kept.\n')
else: print('\nThis fix is already in. Going on.\n')
if '--no-render' not in sys.argv: sys.exit(subprocess.call([sys.executable,'-X','utf8',str(R/'render_nc.py')],cwd=R))
