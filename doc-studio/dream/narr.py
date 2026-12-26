"""The narration as it is given to the narrator: how each beat is said, in pieces of a few minutes.   narr.py → out/narr/NN.txt   (the takes come back through cut.py)"""
import re,sys
from pathlib import Path
H=Path(__file__).parent;sys.path.insert(0,str(H));import voice
SAY={0:'[curious]',2:'[calm, steady]',4:'[storytelling]',8:'[warmly]',11:'[softly]',12:'[curious]',14:'[casual]',17:'[calm, steady]',20:'[fair, measured]',21:'[slowly]',23:'[casual]',25:'[quietly amazed]',27:'[calm, steady]',29:'[dry, slightly amused]',30:'[calm, steady]',
34:'[softly]',36:'[calm, steady]',40:'[quietly]',41:'[sincere]',43:'[calm, steady]',44:'[storytelling]',46:'[building tension]',47:'[curious]',50:'[confident]',52:'[calm, steady]',55:'[curious]',57:'[casual, explaining to a friend]',60:'[calm, steady]',63:'[casual, explaining to a friend]',64:'[serious]',
67:'[calm, steady]',71:'[quietly amazed]',73:'[honest]',75:'[curious]',77:'[calm, steady]',79:'[amused]',80:'[calm, steady]',81:'[building tension]',83:'[serious]',85:'[curious]',86:'[honest]',87:'[warmly]',88:'[calm, steady]',89:'[serious]',90:'[calm, steady]',93:'[casual]',96:'[fair, measured]',98:'[serious]',
101:'[calm, steady]',102:'[slowly]',104:'[honest]',107:'[warmly]',108:'[serious]',109:'[calm, steady]',112:'[serious]',113:'[sincere]',114:'[calm, steady]',117:'[thoughtful]',119:'[calm, steady]',121:'[a little sad]',122:'[softly]',123:'[warmly]'}
HARD={1:[('called uncut or unedited','called UNCUT or unedited')],25:[('Not a single one','Not a SINGLE one')],71:[('every single one of them was correct','EVERY single one of them was correct'),('was zero','was… zero')],81:[('it goes down','it goes DOWN')],102:[('the same way I','the same way… I')],122:[('But he called them uncut.','But he CALLED them uncut.')]}
def said(i,t):
    for a,b in HARD.get(i,[]): assert a in t,(i,a);t=t.replace(a,b,1)
    return (SAY[i]+' ' if i in SAY else '')+t
def pieces(n=2900):
    o=[[]];L=0
    for i,t in enumerate(voice.text(b) for b in voice.beats()):
        if L+len(t)>n: o.append([]);L=0
        o[-1].append(i);L+=len(t)+20
    return o
if __name__=='__main__':
    B=[voice.text(b) for b in voice.beats()];D=H/'out/narr';D.mkdir(parents=True,exist_ok=True);c=0
    for k,p in enumerate(pieces()): t=' [pause]\n\n'.join(said(i,B[i]) for i in p);(D/f'{k:02d}.txt').write_text(t);c+=len(t);print(k,p[0],p[-1],len(t))
    print('credits',c)
