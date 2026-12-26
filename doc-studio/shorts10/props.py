"""things several stories use"""
from short import *;import colorsys;sys.path.insert(1,str(H.parent/'nocom'));import prints as PR
OS='oswald-700.ttf'
def studio(e,n=40,floor='black_concrete'): w=World(n,24,n);w.fill((0,0,0),(n-1,3,n-1),floor);return w     # black ground, floor top at y=4
def variants(e,k=6):
    """ordinary players: Steve with other shirts and hair"""
    a0=np.array(Image.open(MC/'entity/steve.png').convert('RGBA'));N=[]
    for i in range(k):
        n=f'v{i}'
        if n not in e.ent:
            a=a0.copy();h=cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2HSV).astype(int);c=(h[...,0]>80)&(h[...,0]<100);p=(h[...,0]>=100)&(h[...,1]>60);h[c,0]=(h[c,0]+[0,75,118,40,150,20][i%6])%180;h[p,0]=(h[p,0]+[0,60,120,0,90,30][i%6])%180;h[c,1]=np.clip(h[c,1]*[1,.8,1,.7,.9,.35][i%6],0,255);hr=np.zeros_like(c);hr[:16]=(h[:16,:,2]<75);h[hr,2]=np.clip(h[hr,2]*[1,2.6,1.6,3.2,.7,2.][i%6],0,235)
            a[...,:3]=cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_HSV2RGB);e.ent[n]=len(e.ei);e.ei.append(a);e.ea=None
        N.append(n)
    return N
def body2d(e,skin,z=20,eyes=None):
    """a skin seen from the front, flat"""
    a=Image.fromarray(e.ei[e.ent[skin]]);h=Image.new('RGBA',(16,32));c=lambda b,p:h.alpha_composite(a.crop(b),p);c((8,8,16,16),(4,0));c((20,20,28,32),(4,8));c((44,20,48,32),(0,8));c((36,52,40,64),(12,8));c((4,20,8,32),(4,20));c((20,52,24,64),(8,20))
    if eyes: [h.putpixel(p,(*eyes,255)) for p in((5,4),(6,4),(9,4),(10,4))]
    return h.resize((16*z,32*z),0)
def white_eyes(e):
    if 'hero' not in e.ent: a=np.array(e.ei[e.ent['steve']]);a[12,9:11,:3]=255;a[12,13:15,:3]=255;e.ent['hero']=len(e.ei);e.ei.append(a);e.ea=None
def up(cx,y,z,w,h): return [[cx-w/2,y,z],[cx+w/2,y,z],[cx+w/2,y+h,z],[cx-w/2,y+h,z]]                       # a picture that stands and faces +z
def chest(pos,yaw,op,e,lt=(1.,1.,0.)):
    l=e.etex('chest/normal');i=e.ei[l]
    if not getattr(e,'_ch',0):                                                 # this picture is stored upside down in the game's files; turn each side over
        a=i.copy()
        for (u,v,h) in((0,14,5),(0,33,10)): a[v:v+h,:56]=i[v:v+h,:56][::-1]
        e.ei[l]=a;e.ea=None;e._ch=1
    P=part(l,(0,19),(14,10,14),(-7,0,-7),np.zeros(3),np.eye(3))+part(l,(0,0),(14,5,14),(-7,0,0),np.array([0,9.,-7]),rot(-op))+part(l,(0,0),(2,4,1),(-1,-2,14),np.array([0,9.,-7]),rot(-op));return place(P,pos,yaw,1.,lt)
def sheet(ls,w=900,h=1100,seed=1,f='special-elite-400.ttf',tone=(236,229,212),draw=None):
    """a printed page. ls: (y, text, size[, colour])"""
    i=PR.paper(w,h,tone,seed);d=ImageDraw.Draw(i)
    for y,t,z,*c in ls: d.text((w/2,y),t,font=font(c[1] if len(c)>1 else f,z),fill=(*(c[0] if c else (30,28,30)),255),anchor='mm')
    if draw: draw(d,i)
    return i
def plate(ls,w=800,h=400,c=(28,18,8)):
    """black writing for a wooden board"""
    i=Image.new('RGBA',(w,h),(*c,0));d=ImageDraw.Draw(i);[d.text((w/2,y),t,font=font('special-elite-400.ttf',z),fill=(*c,255),anchor='mm') for y,t,z in ls];return i
def board(w,cx,y,z,bw,bh,post=True): w.box((cx-bw/2,y,z-.12),(cx+bw/2,y+bh,z),'oak_planks');[w.box((cx+s*bw*.36-.09,w_y,z-.10),(cx+s*bw*.36+.09,y+.05,z-.02),'oak_log') for s in(-1,1) for w_y in(int(y),)] if post else None
def house(w,x,y,z,sx=7,sz=7,h=4,wall='oak_planks',beam='log',roof='spruce_planks',glass=True,lit=True,door=0):
    w.fill((x,y-1,z),(x+sx-1,y-1,z+sz-1),'cobblestone');w.fill((x,y,z),(x+sx-1,y+h-1,z+sz-1),wall);w.fill((x+1,y,z+1),(x+sx-2,y+h-1,z+sz-2),None);w.fill((x,y,z),(x+sx-1,y,z+sz-1),'cobblestone');w.fill((x+1,y,z+1),(x+sx-2,y,z+sz-2),None)
    for a in(x,x+sx-1):
        for b in(z,z+sz-1): w.fill((a,y,b),(a,y+h-1,b),beam)
    for i in range((sx+3)//2+1):
        if x-1+i>x+sx-i: break
        w.fill((x-1+i,y+h+i,z-1),(x+sx-i,y+h+i,z+sz),roof)
        if i: w.fill((x+i,y+h+i-1,z),(x+sx-1-i,y+h+i-1,z),wall);w.fill((x+i,y+h+i-1,z+sz-1),(x+sx-1-i,y+h+i-1,z+sz-1),wall)
    if glass:
        for b in(z,z+sz-1): w.set(x+1+(sx>6),y+1,b,'glass');w.set(x+sx-2-(sx>6),y+1,b,'glass')
        for a in(x,x+sx-1): w.fill((a,y+1,z+sz//2),(a,y+1,z+sz//2),'glass')
    m=x+sx//2;w.fill((m,y,z+sz-1),(m,y+1,z+sz-1),None);w.box((m,y,z+sz-.98),(m+1,y+1,z+sz-.80),'oak_door_bottom');w.box((m,y+1,z+sz-.98),(m+1,y+2,z+sz-.80),'oak_door_top')
    if lit: w.torch(x+sx//2,y,z+1)
def walkp(e,skin,p,G,yaw=0,v=1.,size=1.,lt=(1.,1.,0.),head=None,arms=None): s=math.sin(G*7.5)*34*v;return place(human(e,skin,arms=arms or (s*.8,-s*.8),legs=(-s,s),head=head or (3*math.sin(G*.7),9*math.sin(G*.9))),(p[0],p[1]+abs(math.cos(G*7.5))*.04*v,p[2]),yaw,size,lt)
def idle(e,skin,p,G,yaw=0,size=1.,lt=(1.,1.,0.),head=(0,0),arms=(0,0),legs=(0,0),ph=0.): return place(human(e,skin,arms=(arms[0]+3*math.sin(G*1.7+ph),arms[1]-3*math.sin(G*1.7+ph)),legs=legs,head=(head[0]+2*math.sin(G*1.1+ph),head[1]+5*math.sin(G*.6+ph))),p,yaw,size,lt)
def bits(e,t,p,tex,n=60,seed=1,v=6.,sz=.16,g=14.,lt=(1.,1.,0.)):
    """pieces of blocks that fly"""
    if t<0 or t>2.4: return []
    r=np.random.default_rng(seed);o=[]
    for i in range(n):
        d=r.normal(0,1,3);d/=np.linalg.norm(d);s=v*r.uniform(.4,1.2);q=np.array(p)+d*s*t+np.array([0,3.5*t-g/2*t*t*.8,0]);k=sz*r.uniform(.5,1.3)*(1-t/2.6);u=r.integers(0,12);o.append(bx(e,q-k/2,q+k/2,tex[i%len(tex)],uv=(u,u,u+4,u+4),lt=lt,R=rot(t*300*r.uniform(-1,1),t*300*r.uniform(-1,1)),piv=q))
    return [('b',np.concatenate(o))]
def heads(e,names,P,sz=.5,yaw=0,lt=(1.,1.,0.),jig=None):
    o=[]
    for i,p in enumerate(P): l=e.ent[names[i%len(names)]];q=part(l,(0,0),(8,8,8),(-4,0,-4),np.zeros(3),np.eye(3))+part(l,(32,0),(8,8,8),(-4,0,-4),np.zeros(3),np.eye(3),.4);o.append(place(q,p,yaw+(jig(i) if jig else 0),sz*2,lt)[1])
    return ('e',np.concatenate(o))
def old_video(im,n=[0]):
    """an old, low stream"""
    s=cv2.resize(cv2.resize(im,(230,408),interpolation=cv2.INTER_AREA),(W,HH),interpolation=cv2.INTER_LINEAR);l=s.mean(2,keepdims=True);s=l+(s-l)*.72;n[0]+=1;g=cv2.resize(np.random.default_rng(n[0]).normal(0,7,(408,230)).astype(np.float32),(W,HH));s=s*np.array([1.02,1.,.92],np.float32)+g[...,None];s[::6]*=.86;return np.clip(s+4,0,255)
def static_noise(n,w=270,h=480): g=np.random.default_rng(n).random((h,w));g=(g**1.6*210).astype(np.uint8);return np.dstack([g,g,g,np.full_like(g,255)])
def fnt(a,b,x,y,f,z,s,c=(255,255,255)): return (a,b,s if callable(s) or isinstance(s,list) else [s],f,z,c,x,y)
