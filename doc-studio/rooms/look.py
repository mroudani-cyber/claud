import sys,numpy as np,old;from PIL import Image
g=old.Game();S=[((14,40.5,13.62),78,-4),((27.5,41.5,13.62),150,-2),((32.6,22.4,13.62),-9,-12),((32.6,25,13.62),-62,-24),((38.9,52,13.62),0,-9),((38.8,58.4,13.62),2,-3),((12,50,16),110,0)]
o=[Image.fromarray(g.shot(*a)) for a in S]+[Image.fromarray(g.shot((38,62,39),0,-90,ortho=30))]
c=Image.new('RGB',(854*3,480*3));[c.paste(i,(k%3*854,k//3*480)) for k,i in enumerate(o)];c.resize((1920,1080),Image.LANCZOS).save(sys.argv[1])
