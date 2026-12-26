"""two players of our own (64x64 skins, drawn here), so nobody real stands in for somebody else"""
import numpy as np,cv2
from pathlib import Path
O=Path(__file__).parent.parent/'intro/assets/skin';h=lambda c:np.array([int(c[i:i+2],16) for i in(4,2,0)]+[255],np.uint8)
def make(name,skin,hair,top,top2,leg,shoe,eye,phones=None,cap=None,seed=1):
    r=np.random.default_rng(seed);a=np.zeros((64,64,4),np.uint8)
    def f(x,y,w,q,c,n=7): b=np.tile(h(c).astype(int),(q,w,1));b[...,:3]+=r.integers(-n,n+1,(q,w,1));a[y:y+q,x:x+w]=np.clip(b,0,255)
    def cube(u,v,w,q,d,c,n=7): f(u+d,v,w*2,d,c,n);f(u,v+d,2*(w+d),q,c,n)
    cube(0,0,8,8,8,skin,4);f(8,0,8,8,hair);f(0,8,8,4,hair);f(16,8,8,4,hair);f(24,8,8,7,hair);f(8,8,8,2,hair);f(8,10,1,1,hair);f(15,10,1,1,hair);f(0,12,3,2,hair);f(21,12,3,2,hair)
    for x in(9,13): f(x,12,2,1,'ffffff',0)
    f(10,12,1,1,eye,0);f(13,12,1,1,eye,0);f(9,11,2,1,hair,2);f(13,11,2,1,hair,2);f(11,13,2,1,'%02x%02x%02x'%tuple(int(int(skin[i:i+2],16)*.86) for i in(0,2,4)),2);f(11,14,2,1,'%02x%02x%02x'%tuple(int(int(skin[i:i+2],16)*.72) for i in(0,2,4)),2)
    cube(16,16,8,12,4,top);f(20,20,8,2,top2);f(23,22,2,6,top2);f(20,30,8,2,top2)
    for u,v in((40,16),(32,48)): cube(u,v,4,12,4,top);f(u,v+14,16,2,skin,4);f(u,v+13,16,1,top2);f(u+8,v,4,4,skin,4)
    for u,v in((0,16),(16,48)): cube(u,v,4,12,4,leg);f(u,v+13,16,3,shoe);f(u+8,v,4,4,shoe)
    if phones: f(35,10,2,4,phones,3);f(53,10,2,4,phones,3);f(35,8,2,2,phones,0);f(53,8,2,2,phones,0)
    if cap: f(40,0,8,8,cap);f(32,8,32,3,cap);f(40,10,8,1,'%02x%02x%02x'%tuple(int(int(cap[i:i+2],16)*.7) for i in(0,2,4)),2)
    cv2.imwrite(str(O/f'{name}.png'),a)
make('PlayerOne','c99872','3b2a20','3a3f4a','d9dde3','2b3a57','1f1f22','3a5f8a',seed=1)
make('PlayerTwo','e0b48c','7a4a26','2f6b5e','f0e9da','4a4038','e8e4da','4a3a26',cap='b5402f',seed=2)
