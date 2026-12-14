from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import math
F="/home/user/claud/cmcpvp-tools/bot/assets/fonts/Teko-700.ttf"
W,H=2400,800
font=ImageFont.truetype(F,560)
def word(t):
    b=font.getbbox(t); m=Image.new("L",(b[2]+40,b[3]+40)); ImageDraw.Draw(m).text((20-b[0],20-b[1]),t,font=font,fill=255); return m
a,b=word("CMC"),word("PVP"); gap=30
tw=a.width+b.width+gap; th=max(a.height,b.height)
mask=Image.new("L",(tw,th)); mask.paste(a,(0,0)); mask.paste(b,(a.width+gap,0))
split=a.width+gap//2
def grad(w,h,top,bot):
    g=Image.new("RGB",(w,h)); d=ImageDraw.Draw(g)
    for y in range(h):
        t=y/h; d.line([(0,y),(w,y)],fill=tuple(int(top[i]+(bot[i]-top[i])*t) for i in range(3)))
    return g
fill=Image.new("RGB",(tw,th))
fill.paste(grad(split,th,(255,255,255),(196,196,204)),(0,0))
fill.paste(grad(tw-split,th,(255,70,80),(170,10,24)),(split,0))
# skew
sk=0.14
def skew(im): return im.transform((im.width+int(im.height*sk),im.height),Image.AFFINE,(1,sk,-im.height*sk,0,1,0),Image.BICUBIC)
mask,fill=skew(mask),skew(fill)
canvas=Image.new("RGBA",(W,H),(0,0,0,0))
ox,oy=(W-mask.width)//2,40
# outline + shadow
ol=mask.filter(ImageFilter.MaxFilter(25))
sh=Image.new("RGBA",(W,H),(0,0,0,0)); sh.paste((0,0,0,200),(ox+14,oy+18),ol.filter(ImageFilter.GaussianBlur(6)))
canvas.alpha_composite(sh)
canvas.paste((18,6,8,255),(ox,oy),ol)
canvas.paste(fill,(ox,oy),mask)
# inner top highlight line
hl=ImageChops.subtract(mask,ImageChops.offset(mask,0,10)).filter(ImageFilter.GaussianBlur(1))
canvas.paste((255,255,255,255),(ox,oy),hl.point(lambda v:v*0.5))
# swoosh: crescent under text
sw=Image.new("L",(W,H)); d=ImageDraw.Draw(sw)
cx,cy=W//2,oy+mask.getbbox()[3]+70; L=tw*0.46
pts_top=[];pts_bot=[]
for i in range(201):
    t=i/200; x=cx-L+2*L*t; s=math.sin(math.pi*t)
    y=cy-55*s
    th_=34*s**0.9
    pts_top.append((x,y-th_/2)); pts_bot.append((x,y+th_/2))
d.polygon(pts_top+pts_bot[::-1],fill=255)
canvas.paste((150,8,20,255),(0,10),sw.filter(ImageFilter.MaxFilter(9)))
canvas.paste((235,30,45,255),(0,0),sw)
bb=canvas.getbbox(); canvas=canvas.crop((bb[0]-20,bb[1]-20,bb[2]+20,bb[3]+20))
canvas.save("/home/user/claud/cmcpvp-tools/logo/cmcpvp-wordmark.png")
small=canvas.copy(); small.thumbnail((1200,600),Image.LANCZOS)
for bg,n in [((38,14,16),"dark"),((255,255,255),"light")]:
    p=Image.new("RGBA",(small.width+80,small.height+80),bg+(255,)); p.alpha_composite(small,(40,40)); p.convert("RGB").save(f"/tmp/claude-0/s/022543655453/scratchpad/logo_{n}.png")
print(canvas.size)
