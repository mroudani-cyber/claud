import json,sys,collections
d=json.load(open(sys.argv[1])); MIN=int(sys.argv[2]) if len(sys.argv)>2 else 4
for dim in ['region/','DIM-1/region/','DIM1/region/']:
    pts={}
    for n,v in d.items():
        if not n.startswith(dim): continue
        for t in v:
            if t[0]=='err': continue
            if t[2]>=MIN: pts[(t[0],t[1])]=t[2]
    seen=set(); cl=[]
    for p in pts:
        if p in seen: continue
        st=[p]; seen.add(p); mem=[]
        while st:
            q=st.pop(); mem.append(q)
            for dx in range(-2,3):
                for dz in range(-2,3):
                    r=(q[0]+dx,q[1]+dz)
                    if r in pts and r not in seen: seen.add(r); st.append(r)
        xs=[m[0] for m in mem]; zs=[m[1] for m in mem]
        cl.append((len(mem),min(xs)*16,min(zs)*16,(max(xs)+1)*16,(max(zs)+1)*16,max(pts[m] for m in mem)))
    cl.sort(reverse=True)
    print('==',dim,len(pts),'built chunks',len(cl),'clusters')
    for c in cl[:40]: print('  chunks=%d  x %d..%d  z %d..%d  maxUnique=%d'%(c[0],c[1],c[3],c[2],c[4],c[5]))
