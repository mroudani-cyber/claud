import sys,glob;from PIL import Image
d,o,n=sys.argv[1],sys.argv[2],int(sys.argv[3]);f=sorted(glob.glob(d+'/[0-9]*.png'));w,h=1920//n,1080//n;s=Image.new('RGB',(1920,h*((len(f)+n-1)//n)));[s.paste(Image.open(p).resize((w,h),Image.LANCZOS),(i%n*w,i//n*h)) for i,p in enumerate(f)];s.save(o)
