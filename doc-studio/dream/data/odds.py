"""Recomputes the 2020 odds from the raw table in Appendix A of the moderators' report, plus a brute-force simulation."""
import numpy as np, time
from scipy.stats import binom
from multiprocessing import Pool
B=[(22,3),(5,2),(24,2),(18,2),(4,0),(1,1),(7,2),(12,5),(26,3),(8,2),(5,2),(20,2),(2,0),(13,1),(10,2),(10,2),(21,2),(20,2),(10,2),(3,1),(18,2),(3,2)]
n=sum(a for a,_ in B);k=sum(b for _,b in B);p=20/423
def sim(seed):
    r=np.random.default_rng(seed);best=0;h=np.zeros(64,np.int64);br=0
    for _ in range(25):
        x=r.binomial(262,p,10_000_000);h+=np.bincount(x,minlength=64)[:64];best=max(best,x.max())
        y=r.binomial(305,.5,10_000_000);br=max(br,y.max())
    return best,br,h
if __name__=='__main__':
    print('barters',n,'pearls',k,'expected',n*p,'rate',k/n,'x',k/n/p)
    print('P pearls>=42: 1 in %.3g'%(1/binom.sf(41,262,p)),' rods>=211: 1 in %.3g'%(1/binom.sf(210,305,.5)),'exp rods',152.5, 211/305)
    t=time.time()
    with Pool(4) as P:R=P.map(sim,range(16))
    H=sum(r[2] for r in R);print('sims',H.sum(),'best pearls',max(r[0] for r in R),'best rods',max(r[1] for r in R),time.time()-t)
    h={i:int(H[i]) for i in range(64) if H[i]};print(h)
    import json,pathlib;json.dump({'runs':int(H.sum()),'trades':n,'hist':h},open(pathlib.Path(__file__).parent/'sim.json','w'))
    print('P(all 11 streams) context: worst run-level', [(a,b) for a,b in B if b>=5])
