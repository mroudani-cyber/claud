"""distances of every picture of the film, worked out beforehand (four at a time)"""
import json,multiprocessing as mp,cv2;cv2.setNumThreads(1)
def go(n):
    import film,plate;plate.load(n)
if __name__=='__main__':
    L=list(json.load(open('picks.json')).values())
    with mp.get_context('spawn').Pool(3) as P: P.map(go,L,6)
    print('ok',len(L))
