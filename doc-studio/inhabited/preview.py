"""preview.py I N OUT W H EXPOSURES [FROM TO]: every Nth frame from I on, small"""
import sys,os,cv2,film;i,n=map(int,sys.argv[1:3]);o=sys.argv[3];w,h,x=map(int,sys.argv[4:7]);film.setup(w,h);os.makedirs(o,exist_ok=True)
a,b=(int(float(v)*film.FPS) for v in sys.argv[7:9]) if len(sys.argv)>7 else (0,int(film.END*film.FPS))
for k in range(a+(i-a)%n,b,n):
    p=f'{o}/{k:05d}.jpg'
    if not(os.path.exists(p) and os.path.getsize(p)>2000): cv2.imwrite(p+'.tmp.jpg',film.picture(k/film.FPS,x)[...,::-1],[1,94]);os.replace(p+'.tmp.jpg',p)
