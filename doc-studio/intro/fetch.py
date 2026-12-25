"""Downloads the CC0 props and materials from Poly Haven."""
import json,urllib.request as u,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
A=Path(__file__).parent/'assets';J=lambda x:json.load(u.urlopen(u.Request('https://api.polyhaven.com/files/'+x,headers={'User-Agent':'doc-studio'}),timeout=40))
def get(a):
    url,p=a
    if p.exists(): return
    p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(u.urlopen(u.Request(url,headers={'User-Agent':'doc-studio'}),timeout=120).read())
M='Television_01 television_02 vintage_cabinet_01 drawer_cabinet desk_lamp_arm_01 industrial_wall_lamp ArmChair_01 mid_century_lounge_chair magnifying_glass_01 book_encyclopedia_set_01 decorative_book_set_01 potted_plant_01 potted_plant_04 Camera_01 alarm_clock_01 cassette_player metal_office_desk WoodenTable_01 modern_wooden_cabinet gaming_console'.split()
T='dark_paneled_wood wood_table_worn wood_table_001 painted_plaster_wall plastered_wall_04 dark_wooden_planks cardboard_box_01'.split()
Q=[]
def m(i):
    if 'gltf' not in J(i): print('no gltf',i);return
    d=J(i)['gltf'];d=d.get('2k') or d['1k'];d=d['gltf'];Q.append((d['url'],A/'m'/i/(i+'.gltf')));Q.extend((v['url'],A/'m'/i/k) for k,v in d['include'].items())
def t(i):
    try:
        d=J(i)
        for k in('Diffuse','nor_gl','Rough'): Q.append((d[k]['2k']['jpg']['url'],A/'t'/f'{i}_{k}.jpg'))
    except Exception as e: print('no',i,e)
with ThreadPoolExecutor(12) as P: list(P.map(m,M));list(P.map(t,T));list(P.map(get,Q))
print(len(Q),'files')
