"""share.py FOLDER A-B…: 5-second pieces (pictures A to B, or B down to A), each taken by whoever is free"""
import sys,os,movie
d=sys.argv[1];os.makedirs(d,exist_ok=True)
for r in sys.argv[2:]:
    a,b=map(int,r.split('-'))
    for q in(range(a,b,150) if a<b else range(a,b-1,-150)):
        o=f'{d}/{q:06d}.mp4'
        try: os.close(os.open(o+'.mine',os.O_CREAT|os.O_EXCL))
        except FileExistsError: continue
        movie.film(q,q+150,o);print('done',q,flush=True)
