"""trs.py OUT first last : five moments of each designed move, in the film itself"""
import sys,cv2,numpy as np,multiprocessing as mp
def go(L):
    import film,trans as TR;F=film.Film(360);F.sub=4;R=[]
    for t,n in L:
        c=min((q['a'] for q in F.Q),key=lambda a:abs(a-t));r=[]
        for u in(.05,.27,.47,.67,.95): x=c-TR.PRE[n]+u*(TR.PRE[n]+TR.POST[n]);b=np.ascontiguousarray(cv2.resize(F.frame(x),(512,288),interpolation=cv2.INTER_AREA));r.append(b)
        cv2.putText(r[0],f'{n} {c:.1f}',(8,24),0,.7,(0,255,255),2);R.append((t,np.hstack(r)))
    return R
if __name__=='__main__':
    import re;L=sorted((float(a),b) for a,b in re.findall(r"([\d.]+):'(\w+)'",open('trans.py').read()))[int(sys.argv[2]):int(sys.argv[3])]
    with mp.get_context('spawn').Pool(3) as P: R=sorted(sum(P.map(go,[L[i::3] for i in range(3)]),[]),key=lambda r:r[0])
    cv2.imwrite(sys.argv[1],np.vstack([r for _,r in R]),[1,88])
