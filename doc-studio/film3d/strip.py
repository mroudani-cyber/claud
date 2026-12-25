"""strip.py OUT t…   small stills of the film in one sheet, four processes"""
import sys,os,cv2,numpy as np,multiprocessing as mp
def go(a):
    import film;F=film.Film(360);F.sub=7;return [(t,F.frame(t)) for t in a]
if __name__=='__main__':
    T=[float(t) for a in sys.argv[2:] for t in ([a] if ':' not in a else np.arange(*map(float,a.split(':'))))];n=-(-len(T)//4)
    with mp.get_context('spawn').Pool(4) as p: R=sorted(sum(p.map(go,[T[i:i+n] for i in range(0,len(T),n)]),[]),key=lambda q:q[0])
    I=[]
    for t,b in R: b=np.ascontiguousarray(b).copy();cv2.putText(b,f'{t:.2f}',(6,20),0,.6,(0,255,255),2);I.append(b)
    while len(I)%6: I.append(I[0]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+6]) for i in range(0,len(I),6)]),[1,88])
