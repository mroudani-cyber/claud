"""the players' own public skins → assets/skin (git-ignored)"""
import json,base64,urllib.request as u;from pathlib import Path
O=Path(__file__).parent/'assets/skin';O.mkdir(parents=True,exist_ok=True);g=lambda x:u.urlopen(u.Request(x,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read()
for n in ['kurtmac','KurtJMac','Technoblade','Ph1LzA','im_a_squid_kid','sammyuri','AutismFather','Uwerta','StackDoubleFlow','notch','jeb_','Copeland']:
    try:
        i=json.loads(g('https://api.mojang.com/users/profiles/minecraft/'+n));p=json.loads(g('https://sessionserver.mojang.com/session/minecraft/profile/'+i['id']));t=json.loads(base64.b64decode(p['properties'][0]['value']))['textures']['SKIN']
        (O/f'{n}.png').write_bytes(g(t['url'].replace('http:','https:')));print(n,i['name'],t.get('metadata'))
    except Exception as e: print(n,repr(e)[:90])
