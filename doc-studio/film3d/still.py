"""still.py DIR t…   whole frames, 1080"""
import sys,cv2,film
F=film.Film(1080);F.sub=1
for t in map(float,sys.argv[2:]): cv2.imwrite(f'{sys.argv[1]}/s_{t:.1f}.jpg',F.frame(t),[1,93])
