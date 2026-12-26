"""finds pictures for the shots: Minecraft Wiki, Wikimedia Commons, Modrinth galleries.  each one is kept with its page and author → assets/web/list.json"""
import json,sys,urllib.request,urllib.parse,concurrent.futures as cf,re
from pathlib import Path
D=Path(__file__).parent/'assets/web';UA={'User-Agent':'doc-pictures/1.0'}
def get(u,t=25): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t).read()
def js(u): return json.loads(get(u))
def mw(api,q,n,site):
    p=dict(action='query',generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=n,prop='imageinfo',iiprop='url|size|extmetadata|user|mime',iiurlwidth=1920,format='json');o=[]
    for x in js(api+'?'+urllib.parse.urlencode(p)).get('query',{}).get('pages',{}).values():
        i=x['imageinfo'][0]
        if i['width']<1500 or not 1.3<i['width']/i['height']<2.5 or i['mime'] not in('image/jpeg','image/png','image/webp'): continue
        m=i.get('extmetadata',{});au=re.sub('<[^>]+>','',m.get('Artist',{}).get('value','')).strip() or i.get('user','');o.append(dict(q=q,title=x['title'],url=i.get('thumburl') or i['url'],page=i['descriptionurl'],by=au[:60],lic=m.get('LicenseShortName',{}).get('value',''),site=site))
    return o
def modrinth(q,n):
    o=[]
    for h in js('https://api.modrinth.com/v2/search?'+urllib.parse.urlencode(dict(query=q,limit=n,facets='[["project_type:shader"]]')))['hits']:
        P=js(f"https://api.modrinth.com/v2/project/{h['slug']}")
        for g in P.get('gallery',[])[:6]: o.append(dict(q='shader '+q,title=f"{P['title']} {g.get('title') or ''}",url=g.get('raw_url') or g['url'],page=f"https://modrinth.com/shader/{h['slug']}",by=h['author'],lic=P.get('license',{}).get('id',''),site='Modrinth'))
    return o
W='https://minecraft.wiki/api.php';C='https://commons.wikimedia.org/w/api.php'
J=[(mw,W,q,30,'Minecraft Wiki') for q in('biome screenshot','nether fortress','bastion remnant','stronghold end portal','village plains','ocean monument','piglin bartering','blaze spawner','ender dragon fight','end city','cave lava','mineshaft','desert temple','snowy taiga','badlands','cherry grove','warped forest','speedrun','boat ice','ruined portal')]+[(mw,C,q,20,'Wikimedia Commons') for q in('Minecraft','computer keyboard gaming dark','YouTube studio','server room','dice','probability','courtroom gavel','newspaper archive','old clock','stopwatch','spreadsheet','film editing timeline','cinema projector','magnifying glass document','Harvard University','podcast microphone','burger','Billboard','concert crowd','MineCon')]+[(modrinth,q,12) for q in('realistic','fantasy','vanilla','cinematic')]
if __name__=='__main__':
    def run(j):
        try: return j[0](*j[1:])
        except Exception as e: print('no',j[1:3],e);return []
    with cf.ThreadPoolExecutor(8) as P: L=[x for l in P.map(run,J) for x in l]
    S={x['url']:x for x in L};L=list(S.values());print(len(L))
    def dl(a):
        i,x=a;e=Path(urllib.parse.urlparse(x['url']).path).suffix.lower() or '.png';p=D/f'{i:03d}{e}'
        try:
            if not p.exists(): p.write_bytes(get(x['url'],40))
            x['file']=p.name;return x
        except Exception as e: return None
    with cf.ThreadPoolExecutor(12) as P: L=[x for x in P.map(dl,enumerate(L)) if x]
    json.dump(L,open(D/'list.json','w'),indent=0);print('have',len(L))
