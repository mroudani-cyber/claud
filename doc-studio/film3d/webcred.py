import json
from pathlib import Path
_w={}
def webcred(n):
    """who made a picture that came from the web"""
    if n[0]!='w' or not n[1:].isdigit(): return ''
    if not _w: _w.update({x['file'][:3]:x for x in json.load(open(Path(__file__).parent/'assets/web/list.json'))})
    x=_w[n[1:]];return 'Minecraft Wiki' if x['site']=='Minecraft Wiki' else f"{x['by']} / Modrinth"
