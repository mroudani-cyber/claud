# Fetches the 4096 scans of the city from Poly Haven (CC0): python3 -I city_scans.py <folder> <names listed in city_tex.py LAY>
import json,urllib.request,os,sys,concurrent.futures as cf
O=sys.argv[1]; os.makedirs(O,exist_ok=True); H={'User-Agent':'KnightIsland-asset-fetch/1.0'}; R=lambda u: urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60).read()
def go(k):
    try:
        f=json.loads(R(f'https://api.polyhaven.com/files/{k}')); o=[]
        for m,ks in (('c',('Diffuse','diffuse','col_01','col1','Color')),('n',('nor_gl',)),('r',('Rough','rough')),('a',('AO','ao')),('h',('Displacement','disp')),('m',('Metal','metal')),('arm',('arm',))):
            kk=next((x for x in ks if x in f),None)
            if not kk or (m in 'ra' and False): continue
            if m=='arm' and any(x[0]=='r' for x in o): continue
            u=f[kk]['4k'].get('jpg') or f[kk]['4k'].get('png'); p=f'{O}/{k}_{m}.jpg'
            if not os.path.exists(p): open(p,'wb').write(R(u['url']))
            o.append(m)
        return k,o
    except Exception as e: return k,'ERR '+repr(e)
with cf.ThreadPoolExecutor(6) as ex:
    for x in ex.map(go,sys.argv[2:]): print(*x,flush=True)
