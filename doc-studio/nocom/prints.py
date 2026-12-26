"""everything printed, written or drawn: pages, photos, notes, ink. each returns the path of a PNG (made once, in out/pr)"""
import math,random,hashlib;from pathlib import Path;from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
H=Path(__file__).resolve().parent;A=H.parent/'intro/assets';FT=A/'fonts';T=H.parent/'film/assets/t';O=H/'out/pr';O.mkdir(parents=True,exist_ok=True);MC=H.parent/'dream/assets/mc';D=1600   # dots in a metre... of the set
INK=(28,27,30);RED=(176,34,28);BLUE=(32,62,140)
F=lambda n,s:ImageFont.truetype(str(FT/f'{n}.ttf'),int(s))
TYPE='special-elite-400';HAND='permanent-marker-400';SER='cormorant-garamond-600';SANS='oswald-500';MONO='jetbrains-mono-500'
import os
def save(i,k): p=O/f'{k}.png';q=O/f'{k}.{os.getpid()}.tmp';i.save(q,'PNG');q.replace(p);return p
def once(f):
    def g(*a,**k):
        h=f.__name__+hashlib.md5((repr(a)+repr(sorted(k.items()))).encode()).hexdigest()[:10];p=O/f'{h}.png'
        if not p.exists(): save(f(*a,**k),h)
        return p
    return g
def paper(w,h,tone=(238,231,214),seed=0,edge=True):
    t=Image.open(T/('Paper001.jpg' if seed%2 else 'Paper005.jpg')).convert('L').resize((1400,1400));W=Image.new('L',(w,h))
    for x in range(0,w,1400):
        for y in range(0,h,1400): W.paste(t,(x,y))
    m=sum(t.histogram()[i]*i for i in range(256))/1400**2;W=W.point(lambda v:max(0,min(255,int(255+(v-m)*.75-6))));i=ImageChops.multiply(Image.merge('RGB',(W,W,W)),Image.new('RGB',(w,h),tone))
    if edge:
        e=Image.new('L',(w,h),255);ImageDraw.Draw(e).rectangle((0,0,w-1,h-1),outline=150,width=max(2,w//160));e=e.filter(ImageFilter.GaussianBlur(w/70));i=ImageChops.multiply(i,Image.merge('RGB',(e,e,e.point(lambda v:int(v*.97)))))
    return i.convert('RGBA')
def ink(d,xy,s,f,c=INK,a='la',sp=1.25):
    x,y=xy
    for l in s.split('\n'): d.text((x,y),l,font=f,fill=c,anchor=a);y+=f.size*sp
    return y
def worn(i,seed=1,k=.25):
    """printed ink is never perfectly even"""
    r=random.Random(seed);n=Image.effect_noise((i.width//2,i.height//2),60).resize(i.size).point(lambda v:255-int(max(0,v-165)*k*2));a=i.getchannel('A');i.putalpha(ImageChops.multiply(a,n));return i
def tile(n):
    i=Image.open(MC/f'{n}.png').convert('RGBA').crop((0,0,16,16))
    if n=='block/grass_block_top': i=ImageChops.multiply(i,Image.new('RGBA',i.size,(124,189,83,255)))
    return i
def cut(name,z,rot=0,tape=True):
    """a block or an item cut out of a picture with scissors and taped on: name 'dirt', 'top+side', or 'item/diamond'"""
    if name.startswith('item/'): b=tile(name).resize((z,z),0)
    else:
        t,s=(name.split('+')*2)[:2];K=16*24;t,s=(tile('block/'+q).resize((K,K),0) for q in(t,s));k=lambda i,f:Image.merge('RGBA',[*(c.point(lambda v:int(v*f)) for c in i.split()[:3]),i.getchannel('A')]);r=z/2;c=.866*r;q=r/2;x0=(z-2*c)/2;N=K
        def put(i,o,u,v):                                                      # o: corner, u and v: where the sides of the picture go
            a,b_,c_,d_=u[0]/N,v[0]/N,u[1]/N,v[1]/N;D=a*d_-b_*c_;return i.transform((z,z),Image.AFFINE,(d_/D,-b_/D,(b_*o[1]-d_*o[0])/D,-c_/D,a/D,(c_*o[0]-a*o[1])/D),Image.BICUBIC)
        b=Image.new('RGBA',(z,z),(0,0,0,0));b.alpha_composite(put(t,(x0,q),(c,-q),(c,q)));b.alpha_composite(put(k(s,.80),(x0,q),(c,q),(0,r)));b.alpha_composite(put(k(s,.60),(x0+c,2*q),(c,-q),(0,r)))
    m=max(8,z//22);p=3*m;o=Image.new('RGBA',(z+2*p,z+2*p),(0,0,0,0));o.alpha_composite(b,(p,p));a=o.getchannel('A').point(lambda v:255 if v>90 else 0).filter(ImageFilter.MaxFilter(2*m+1)).filter(ImageFilter.GaussianBlur(1.2))
    e=Image.new('RGBA',o.size,(250,248,242,0));e.putalpha(a);e.alpha_composite(o);e=e.rotate(rot,Image.BICUBIC,expand=True);s=Image.new('RGBA',e.size,(30,20,10,0));s.putalpha(ImageChops.offset(e.getchannel('A'),m//2,int(m*.8)).filter(ImageFilter.GaussianBlur(m*.6)).point(lambda v:int(v*.50)));s.alpha_composite(e)
    if tape:
        g=Image.new('RGBA',(int(z*.42),int(z*.15)),(226,214,170,165)).rotate(rot-6,Image.BICUBIC,expand=True);s.alpha_composite(g,(int(s.width/2-g.width/2),max(0,int(p*.2))))
    return s
@once
def glyph(ch,c=(255,255,85)):
    i=mc(ch,1,c).convert('RGBA').getchannel('A').point(lambda v:255 if v>127 else 0);i=i.crop(i.getbbox());n=max(i.size)+2;q=Image.new('L',(n,n));q.paste(i,((n-i.width)//2,(n-i.height)//2));q=q.resize((n*16,n*16),0);o=Image.new('RGBA',q.size,(*c,0));o.putalpha(q);return o
@once
def page(w,h,items,tone=(238,231,214),seed=0,holes=False):
    """items: (x,y,text,font,size,colour,anchor)"""
    i=paper(w,h,tone,seed);L=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(L)
    for q in items:
        if q[0]=='pic': continue
        elif q[0]=='line': d.line(q[1],fill=q[2],width=q[3])
        elif q[0]=='box': d.rectangle(q[1],outline=q[2],width=q[3],fill=q[4] if len(q)>4 else None)
        else: x,y,s,f,z,c,a=q;ink(d,(x,y),s,F(f,z),c,a)
    i.alpha_composite(worn(L,seed))
    for q in items:
        if q[0]=='pic': k=cut(q[1],q[4],*q[5:]);i.alpha_composite(k,(int(q[2]-k.width/2),int(q[3]-k.height/2)))                      # ('pic', what, middle x, y, size, turn)
    if holes:
        m=ImageDraw.Draw(i)
        for y in(h*.2,h*.5,h*.8): m.ellipse((w*.035-11,y-11,w*.035+11,y+11),fill=(0,0,0,0))
    return i
@once
def word(s,f,z,c,pad=20,sp=1.2,a='l',wear=True):
    """only the ink, nothing behind it"""
    ft=F(f,z);L=s.split('\n');w=max(int(ft.getlength(l)) for l in L)+2*pad;h=int(z*sp*(len(L)-1)+z*1.35)+2*pad;i=Image.new('RGBA',(w,h),(*c,0));d=ImageDraw.Draw(i);y=pad
    for l in L: d.text((pad if a=='l' else w/2,y),l,font=ft,fill=(*c,255),anchor='la' if a=='l' else 'ma');y+=z*sp
    return worn(i) if wear else i
def stroke(P,w,c,size,s=2,jit=1.2,seed=3):
    """a pencil or marker line that a hand made"""
    r=random.Random(seed);i=Image.new('RGBA',(size[0]*s,size[1]*s),(*c,0));d=ImageDraw.Draw(i);n=len(P)
    for k in range(n-1):
        q=k/n;ww=w*s*(.8+.35*math.sin(q*9+1)+.1*r.random());a,b=P[k],P[k+1];d.line((a[0]*s,a[1]*s,b[0]*s,b[1]*s),fill=(*c,255),width=max(1,int(ww)));d.ellipse((b[0]*s-ww/2,b[1]*s-ww/2,b[0]*s+ww/2,b[1]*s+ww/2),fill=(*c,255))
    return worn(i.resize(size,Image.LANCZOS),seed,.18)
@once
def ring(w,h,c=RED,t=9,seed=1):
    r=random.Random(seed);p=r.uniform(-.05,.05);P=[]
    for k in range(150): a=-2.2+k/150*(math.tau+.55);q=1-.05*k/150;P.append((w/2+(w/2-t*1.6)*q*math.cos(a+p),h/2+(h/2-t*1.6)*q*math.sin(a)+2*math.sin(a*3)))
    return stroke(P,t,c,(w,h),seed=seed)
@once
def line(w,h,pts,c=RED,t=8,seed=1,wig=2.5):
    r=random.Random(seed);P=[]
    for a,b in zip(pts,pts[1:]):
        n=max(4,int(math.dist(a,b)/8))
        for k in range(n): q=k/n;P.append((a[0]+(b[0]-a[0])*q+wig*math.sin(k*.35+seed),a[1]+(b[1]-a[1])*q+wig*math.cos(k*.29+seed*2)))
    P.append(pts[-1]);return stroke(P,t,c,(w,h),seed=seed)
@once
def marker(w,h,c=(255,214,40)):
    i=Image.new('L',(w,h),0);d=ImageDraw.Draw(i);r=random.Random(w)
    for y in range(h): a=6+5*math.sin(y*.21)+3*r.random();b=w-6-6*math.sin(y*.17+2)-3*r.random();d.line((a,y,b,y),fill=int(196+16*math.sin(y*.5)))
    o=Image.new('RGBA',(w,h),(*c,0));o.putalpha(i.filter(ImageFilter.GaussianBlur(1.2)));return o
@once
def photo(skin,name,grey=False,w=420,h=500,bg=((96,112,128),(38,46,58))):
    """a print of the player's head and shoulders, drawn from the skin"""
    s=Image.open(A/'skin'/f'{skin}.png').convert('RGBA');i=paper(w,h,(246,243,235),1);m=26;pw,ph=w-2*m,h-m-92;B=Image.new('RGB',(pw,ph))
    for y in range(ph): q=y/ph;ImageDraw.Draw(B).line((0,y,pw,y),fill=tuple(int(a+(b-a)*q) for a,b in zip(*bg)))
    z=ph//17;B=B.convert('RGBA');hd=s.crop((8,8,16,16));ov=s.crop((40,8,48,16));bd=s.crop((20,20,28,32));al=s.crop((44,20,48,32));ar=s.crop((36,52,40,64)) if s.height==64 else al
    def put(c,x,y,k):
        c=c.resize((int(c.width*k),int(c.height*k)),0);B.alpha_composite(c,(int(x),int(y))) if y+c.height<=ph else B.alpha_composite(c.crop((0,0,c.width,int(ph-y))),(int(x),int(y)))
    c=pw/2;k=z*1.05;put(al,c-8*k,ph-8.2*k,k);put(ar,c+4*k,ph-8.2*k,k);put(bd,c-4*k,ph-8.2*k,k);sh=Image.new('RGBA',(int(8*k),int(k)),(0,0,0,90));B.alpha_composite(sh,(int(c-4*k),int(ph-8.2*k)));put(hd,c-4*k,ph-16.2*k,k)
    if ov.getextrema()[3][0]==0 and ov.getextrema()[3][1]>0: put(ov,c-4.3*k,ph-16.5*k,k*1.075)
    g=Image.new('L',(pw,ph),255);ImageDraw.Draw(g).rectangle((0,0,pw-1,ph-1),outline=90,width=14);g=g.filter(ImageFilter.GaussianBlur(26));B=ImageChops.multiply(B.convert('RGB'),Image.merge('RGB',(g,g,g)))
    if grey: B=B.convert('L').point(lambda v:int(v*.8+20)).convert('RGB')
    i.paste(B,(m,m));f=F(HAND,40 if len(name)<11 else 32);ImageDraw.Draw(i).text((w/2,h-50),name,font=f,fill=(30,30,36),anchor='mm');return i
@once
def unknown(w=420,h=500):
    i=paper(w,h,(246,243,235),1);d=ImageDraw.Draw(i);d.rectangle((26,26,w-26,h-92),fill=(48,54,62));z=(h-118)//17;c=w/2;b=h-92;col=(84,92,102);d.rectangle((c-8*z,b-8*z,c+8*z,b),fill=col);d.rectangle((c-4*z,b-16*z,c+4*z,b-8*z),fill=(104,113,124));return i
_A=None
def mc(s,k,c=(255,255,255),shadow=False):
    """the game's own letters"""
    global _A
    if _A is None: _A=Image.open(MC/'font/ascii.png').convert('RGBA')
    G=[]
    for ch in s:
        n=ord(ch);x,y=n%16*8,n//16*8;g=_A.crop((x,y,x+8,y+8)).getchannel('A');b=g.getbbox();G.append((g,3 if ch==' ' else (b[2] if b else 3)))
    w=sum(a+1 for _,a in G);i=Image.new('RGBA',(w+2,9),(*c,0));x=0
    for g,a in G: i.paste((*c,255),(x,0),g);x+=a+1
    return i.resize((i.width*k,i.height*k),0)
@once
def game(s,k=8,c=(255,255,255)): return mc(s,k,c)
@once
def chat(L,k=6,w=0):
    """lines of the game's chat, as it looks on screen"""
    G=[mc(s,k,c) for s,c in L];i=Image.new('RGBA',(w or max(g.width for g in G)+7*k,len(L)*11*k+6*k),(30,31,36,255));ImageDraw.Draw(i).rectangle((0,0,i.width-1,i.height-1),outline=(232,228,216),width=2*k)
    for n,g in enumerate(G): i.alpha_composite(g,(k*4,n*11*k+4*k))
    return i
@once
def tex(n,z=16): i=Image.open(MC/f'block/{n}.png').convert('RGBA');i=i.crop((0,0,i.width,i.width));return i.resize((i.width*z,i.width*z),0)
@once
def dots(w,h,P,r=3,c=INK):
    i=Image.new('RGBA',(w*2,h*2),(*c,0));d=ImageDraw.Draw(i)
    for x,y in P: d.ellipse((x*2-r*2,y*2-r*2,x*2+r*2,y*2+r*2),fill=(*c,255))
    return i.resize((w,h),Image.LANCZOS)
@once
def scan(w=640,h=480):
    i=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(i)
    for y in range(0,h,4): d.line((0,y,w,y),fill=(0,0,0,90));d.line((0,y+1,w,y+1),fill=(0,0,0,50))
    return i
@once
def flat(c,w=8,h=8): return Image.new('RGBA',(w,h),(*c,255))
