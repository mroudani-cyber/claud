"""small things several parts use: a thread, the channel card, handwriting"""
import math;import paper as P;from p1 import sm,eo,lp,path,drop
def thread(v): i=P.Image.new('RGBA',(128,20),(0,0,0,0));P.ImageDraw.Draw(i).rounded_rectangle((0,5,128,15),4,fill=(*P.RED,255));v.tex('thr',i)
def rope(o,p,q,sag,u=1.,z=.35,n=24,at=None,w=.05):
    """a thread from p to q that hangs through by sag; u: how much of it is there"""
    f=lambda s:(lp(p[0],q[0],s),lp(p[1],q[1],s)-sag*4*s*(1-s));m=max(1,int(n*u+.999))
    for k in range(m):
        a,b=f(k/n),f(min(u,(k+1)/n));L=math.hypot(b[0]-a[0],b[1]-a[1])
        if L>1e-4: o.append(dict(k='thr',x=(a[0]+b[0])/2,y=(a[1]+b[1])/2,z=z,w=L*1.08,h=w,r=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),o=6,**({'at':at} if at else {})))
def card(n,i,seed,rows=('Created','Built by')):
    g=P.PR.paper(900,1060,(240,234,218),seed,False);d=P.ImageDraw.Draw(g)
    if i: g.paste(P.printed(P.thumb(i),780),(60,60))
    else: d.rectangle((60,60,840,498),fill=(28,27,30))
    d.text((60,560),n,font=P.F('oswald-600',78),fill=P.INK)
    for j,s in enumerate(rows): d.text((60,720+j*150),s,font=P.F('special-elite-400',54),fill=(110,102,94));d.line((330,776+j*150,840,776+j*150),fill=P.INK,width=4)
    return P.tear(g,150+seed,7,10)
def pen(s,z=120,c=P.RED): return P.words(s,'permanent-marker-400',z,c)
def ink(o,c,k,row,w,t,t0,cw=2.75,r=2.):
    """written on a line of a card c=(x,y,z)"""
    s=cw/960;drop(o,t,t0,k,c[0]+(585-450)*s,c[1]+(560-(770+row*150))*s+.16*cw/2.75,c[2]+.05,w,r,d=.25,at=c,o=3)
