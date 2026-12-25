"""Independent re-check of the published jolt data: Minecraft's hunger bar = java.util.Random(tick * 312871)."""
import json,re
from pathlib import Path
M=(1<<48)-1;D=[json.load(open(Path(__file__).parent/f'jolt{i}.json')) for i in range(3)]
def i32(x): x&=0xffffffff; return x-(1<<32) if x>>31 else x
def jolt(t,low=False):
    s=(i32(t*312871)^0x5DEECE66D)&M;o=[]
    if low:                                  # at 2 hearts or less the health bar shakes first: 10 extra draws
        for _ in range(10): s=(s*0x5DEECE66D+0xB)&M
    while len(o)<10:
        s=(s*0x5DEECE66D+0xB)&M;b=s>>17;v=b%3
        if b-v+2<(1<<31): o.append('+0-'[v])
    return ''.join(o[::-1])
def sec(tc): a,f=tc.split('|');h,m,s=map(int,a.split(':'));return h*3600+m*60+s+int(f)/60
if __name__=='__main__':
    ok=n=ctl=0;gui=lag=tot=0
    for d in D:
        for j in d['jolts']:
            lv,c=j['joltCode'].split(' ');n+=1;ok+=jolt(j['uptime'],'H' in lv)==c;ctl+=jolt(j['uptime']+1,'H' in lv)==c
        for a in d['annotations']:
            if a['type']=='cut':
                tot+=1;t=json.dumps(a.get('content') or '').lower();g=bool(re.search(r'(clos|opens).{0,60}(inventory|crafting|chest|furnace|gui)',t));l='lag' in a['name'].lower() or 'lagspike' in t or 'fake lag spike' in t[:300]
                gui+=g and not('lag spike' in a['name'].lower());lag+=l
                if not g and not l:print('  other:',d['shortName'],a['name'])
    print('match',ok,'of',n,'| shifted one tick',ctl,'| cuts',tot,'gui',gui,'lag',lag)
    for name,code,food,lo,hi in(('patch','-00+00----',16,0,72000*12),):
        c=[t for t in range(0,hi,food*3+1) if jolt(t)==code];print(name,'candidate clock values under 12h:',[(t,round(t/72000,3)) for t in c])
