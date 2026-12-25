"""Thumbnails, 1280x720 (drawn at 2x). The mask is drawn from scratch; no real face is edited."""
from gfx import *
import gfx,sys
from data.clock import jolt
OUT=Path(__file__).parent/'out';OUT.mkdir(exist_ok=True)
def mask(c,x,y,r,rz=0,crack=True,smile=1):
    """round white mask, lit from the upper left, with the famous line smile"""
    c.save();c.translate(x,y);c.rotate(rz)
    c.drawCircle(18,34,r*1.02,paint(0xFF000000,.75,blur=50))
    c.drawCircle(0,0,r,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((-r*.38,-r*.45),r*1.75,[0xFFFFFFFF,0xFFF3F4F0,0xFFB9BDB8,0xFF5A605C],[0,.42,.75,1])))
    c.drawCircle(0,0,r-5,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=13,Shader=skia.GradientShader.MakeLinear([(-r,-r),(r,r)],[0x00FFFFFF,0x00FFFFFF,0xFF9BE80C],[0,.55,1]),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,7)))
    K=paint(0xFF0B0C0D);c.drawOval(skia.Rect.MakeXYWH(-r*.40-r*.055,-r*.26,r*.115,r*.185),K);c.drawOval(skia.Rect.MakeXYWH(r*.34-r*.055,-r*.30,r*.115,r*.185),K)
    p=skia.Path();p.moveTo(-r*.60,r*.17);p.cubicTo(-r*.34,r*.58,r*.36,r*.56,r*.62,r*.09);c.drawPath(p,paint(0xFF0B0C0D,w=r*.072))
    if crack:
        q=skia.Path();q.moveTo(r*.16,-r*.985);
        for a,b in((.08,-.80),(.21,-.66),(.10,-.50),(.24,-.36),(.17,-.20),(.30,-.05)): q.lineTo(r*a,r*b)
        c.drawPath(q,paint(0xFF0B0C0D,w=9));q2=skia.Path();q2.moveTo(r*.21,-r*.66);q2.lineTo(r*.40,-r*.56);q2.lineTo(r*.44,-r*.42);q2.moveTo(r*.10,-r*.50);q2.lineTo(-r*.05,-r*.42);c.drawPath(q2,paint(0xFF0B0C0D,w=6));c.save();c.translate(4,4);c.drawPath(q,paint(0xFFFFFFFF,.55,w=2.5));c.restore()
    c.restore()
def stroke_text(c,s,x,y,z,col,al=0,w=26,rz=0):
    c.save();c.translate(x,y);c.rotate(rz);text(c,s,0,0,'big',z,0xFF000000,1,al,p=paint(0xFF000000,.8,w=w*1.6,blur=26));text(c,s,0,0,'big',z,0xFF000000,1,al,p=paint(0xFF050505,1,w=w));text(c,s,0,0,'big',z,col,1,al);c.restore()
def food(c,x,y,k,off,lv=20):
    for i in range(10):
        for u in(16,52): c.drawImageRect(tex('mc/gui/icons.png',u,27,9,9),skia.Rect.MakeXYWH(x+(9-i)*8*k,y+off[i]*k,9*k,9*k),NEAR)
def base(c,a,b,cx=.68,cy=.42):
    c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=skia.GradientShader.MakeRadial((W*cx,H*cy),W*.72,[a,b,0xFF030403],[0,.45,1])))
def rays(c,x,y,col,n=22,a=.10):
    for i in range(n): t=i*2*math.pi/n+.1;p=skia.Path();p.addPoly([(x,y),(x+2600*math.cos(t),y+2600*math.sin(t)),(x+2600*math.cos(t+.11),y+2600*math.sin(t+.11))],True);c.drawPath(p,paint(col,a))
def A1(c):                                  # the mask on a clock dial, one impossible word
    base(c,0xFF7CCB0C,0xFF1B3A0B,.755,.49);rays(c,W*.755,H*.49,0xFFE6FF9A,24,.09);x,y,r=W*.755,H*.49,365
    for i in range(60):
        a=i*math.pi/30;l=62 if i%5==0 else 30;c.drawLine(x+math.cos(a)*(r+58),y+math.sin(a)*(r+58),x+math.cos(a)*(r+58+l),y+math.sin(a)*(r+58+l),paint(INK if i%5 else GRN,.9,w=15 if i%5==0 else 7))
    mask(c,x,y,r,-5)
    def hand(a,l,w,col): c.save();c.translate(x,y);c.rotate(a);c.drawRoundRect(skia.Rect.MakeXYWH(-w/2+7,-l+12,w,l+50),w/2,w/2,paint(0xFF000000,.6,blur=12));c.drawRoundRect(skia.Rect.MakeXYWH(-w/2,-l,w,l+50),w/2,w/2,paint(col));c.restore()
    hand(38,430,30,RED);c.drawCircle(x,y,34,paint(RED))
    stroke_text(c,'“UNCUT”',56,400,318,INK);stroke_text(c,'12 HOURS',60,690,262,0xFFFFE23A);stroke_text(c,'MISSING',60,955,262,0xFFFFE23A)
def A2(c):                                  # the thing nobody looked at
    draw(c,'th/qvcnEsA2mL8_1.jpg',(-560,-640,W*1.8,H*1.8),blur=13,cf=skia.ColorFilters.Matrix([.50,0,0,0,0,0,.66,0,0,0,0,0,.42,0,0,0,0,0,1,0]));c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(W,0)],[0xCC000000,0x33000000,0x00000000],[0,.55,1])))
    rays(c,W*.79,360,0xFFD9FF7A,20,.10);mask(c,W*.785,372,366,9)
    o=[-1,0,1,1,-1,0,1,-1,-1,1];k=19.6
    with plane(c,Cam(0,0,0),(-6,316,-30),(6,-7,-1.6)):
        c.translate(-40.5*k,-4.5*k);R=skia.Rect.MakeXYWH(-40,-58,81*k+80,9*k+116);c.drawRoundRect(R.makeOffset(10,26),26,26,paint(0xFF000000,.85,blur=34));c.drawRoundRect(R,26,26,paint(RED,.8,w=40,blur=28));c.drawRoundRect(R,26,26,paint(0xFF14100F));c.drawRoundRect(R,26,26,paint(RED,1,w=17));food(c,0,0,k,o)
    stroke_text(c,'HE FORGOT',52,298,268,INK);stroke_text(c,'THIS MOVES',52,560,268,0xFFFFE23A)
    p=skia.Path();p.moveTo(1010,600);p.cubicTo(1120,560,1130,640,1100,690);
def A3(c):
    base(c,0xFF8A150E,0xFF1F0706,.5,.42);rays(c,W/2,H*.42,0xFFFF7A5C,24,.06);mask(c,W*.5,H*.44,390,-4)
    stroke_text(c,'“UNCUT”',W/2,H-56,340,INK,.5,34);text(c,'HE SHOWED',64,150,'heavy',62,INK,sh=12);stroke_text(c,'7 HOURS',50,350,212,GRN);text(c,'THE CLOCK SAYS',W-64,150,'heavy',62,INK,1,1,sh=12);stroke_text(c,'19 HOURS',W-50,350,212,0xFFFFE23A,1)
if __name__=='__main__':
    small=[]
    for n,f in(('a',A1),('b',A2),('c',A3)):
        b=np.zeros((H,W,4),np.uint8);s=skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W,H,skia.kBGRA_8888_ColorType,skia.kPremul_AlphaType),b);c=s.getCanvas();c.clear(0xFF000000);f(c)
        im=b[...,:3].astype(np.float32);bl=cv2.GaussianBlur(im,(0,0),24);im=np.clip(im*1.02+bl*.10,0,255).astype(np.uint8);cv2.imwrite(str(OUT/f'thumbnail_{n}.png'),cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA));small.append(im)
    L=np.hstack([cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA) for i in small]);s=np.full((110,1920,3),24,np.uint8)
    for i,q in enumerate(small): s[8:102,20+i*640:20+i*640+168]=cv2.resize(q,(168,94),interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(OUT/'thumb_test.png'),np.vstack([L,s]))
