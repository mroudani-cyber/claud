"""other people's videos on the same subject: which frame comes in, where, and how it is credited.
(shot type, text to find in the shot, which one, 'rep' = instead of it | 'half' = second half of it, frame).
A real clip at assets/clips/<video id>*.mp4 plays in place of that video's still."""
import json,copy
from pathlib import Path
H=Path(__file__).parent;TT=json.loads((H.parent/'dream/data/titles.json').read_text())
R=[('D','Contents',0,'rep','gMYw9LcLCb4_1'),('BARTER','explain',0,'half','gMYw9LcLCb4_3'),('D','Addressing Bias',0,'half','gMYw9LcLCb4_2'),
('D','unfathomably small',0,'rep','6RGqs-Nyhq8_default'),('BARTER','one',1,'rep','VczZCoZ21jk_default'),('T','CLICKBAIT',0,'rep','gMYw9LcLCb4_default'),
('Q','disallowed modification',0,'half','rWiZqBjyMEA_default'),('T','MONTHS',0,'rep','G3Yzk-3SZfs_default'),
('P','dex_pay',0,'half','y9TgiCIw9lQ_3'),('HUD','wide',1,'half','4suO--caPRQ_2'),('T','46',0,'rep','hgXOkCjGBf4_1'),
('T','NOT ANNOUNCED',0,'rep','4suO--caPRQ_default'),('T','WHAT’S THE REST',0,'rep','hgXOkCjGBf4_2'),('V','THE CLAIM',0,'rep','h1t5c2UGWec_default'),
('S','km1IlBAZJH0_2',1,'rep','y9TgiCIw9lQ_default'),('P','anarchist',0,'rep','Nc8a3W5crJg_3'),('N','4587',0,'half','B3AUMY5IVLo_1')]
# the actors: (shot type, text, which one, 'rep' | 'first' = first half of it, host/hands, where, item, gestures)
CAST=[('HUD','clock',0,'rep','hands','night','clock',''),('V','THE CASE',0,'rep','host','cork','','open one'),('W','dream',0,'first','host','desk','','open chop'),
('D','Speedrunning is a hobby',0,'rep','host','night','','one open'),('ITEMS','two',0,'rep','hands','nether','two',''),('ITEMS','blaze',0,'rep','hands','nether','rod',''),('D','Raw Data',0,'first','host','desk2','','self_ open chop')]
def text(o): return ' '.join(str(v) for k,v in vars(o).items() if k not in('ctx','sfx','seed','sub','src','look') and isinstance(v,(str,int,float)))
def put(S,mk):
    from cast import H_
    n={};todo=list(R)+list(CAST);out=[]
    for q in S:
        o=q['o'];ty=type(o).__name__;tx=text(o);hit=None
        for r in [r for r in R+CAST if r[0]==ty and r[1] in tx]:
            c=n[r]=n.get(r,-1)+1
            if c==r[2] and hit is None: hit=r
        if not hit: out.append(q);continue
        todo.remove(hit);s=mk(hit[4],'in') if len(hit)==5 else H_(*hit[4:]);s.seed=o.seed+5000;s.ctx=o.ctx
        if hit[3]=='rep': out.append(dict(q,o=s));continue
        m=q['a']+(q['e']-q['a'])*.5
        if hit[3]=='first': out+=[dict(q,e=m,o=s),dict(q,a=m)];continue
        out+=[dict(q,e=m),dict(q,a=m,o=s)]
    assert not todo,('refs not placed',todo);return out
def credit(id_,ch):
    t=TT.get(id_);return f'{t[0]}, “{t[1]}” · YouTube' if t else f'{ch} · YouTube'
def clip(id_):
    L=sorted((H/'assets/clips').glob(id_+'*.mp4'));return L[0] if L else None
