"""type kit: open-licence families (SIL OFL / Apache, via Fontsource), set with real tracking.  text -> alpha mask"""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
F=Path(__file__).parent/'assets/fonts'
STYLE=dict(poster='anton-400',tall='league-gothic-400',caps='bebas-neue-400',slab='archivo-black-400',serif='playfair-display-900',display='dm-serif-display-400',fine='instrument-serif-400',italic='instrument-serif-400-italic',book='cormorant-garamond-500',news='abril-fatface-400',typed='special-elite-400',pen='permanent-marker-400',ui='space-grotesk-500',code='jetbrains-mono-500')
def mask(txt,style,size,track=0,pad=.25):
    """white-on-black mask, float 0..1, cropped to the letters plus padding"""
    f=ImageFont.truetype(str(F/f'{STYLE[style]}.ttf'),size);x=0;P=[]
    for i,c in enumerate(txt):
        P.append(x);k=f.getlength(txt[i:i+2])-f.getlength(txt[i+1:i+2]) if i+1<len(txt) else f.getlength(c);x+=k+track*size
    W=int(x-track*size+2*size);im=Image.new('L',(W,int(size*2.2)),0);d=ImageDraw.Draw(im)
    for c,q in zip(txt,P):d.text((size+q,size*.4),c,font=f,fill=255)
    a=np.asarray(im,np.float32)/255;ys,xs=np.where(a>.02);p=int(size*pad);return np.pad(a[ys.min():ys.max()+1,xs.min():xs.max()+1],p)
