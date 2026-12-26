"""every keyword moment of the film: old card | picture | keyword | lettering | motion | small line | said on this word | extras"""
import re,json
from pathlib import Path
N=dict(LN1='LNsxw4VRTgQ_1',LN2='LNsxw4VRTgQ_2',LN3='LNsxw4VRTgQ_3',km1='km1IlBAZJH0_1',km2='km1IlBAZJH0_2',km3='km1IlBAZJH0_3',kmd='km1IlBAZJH0_default',y1='y9TgiCIw9lQ_1',y2='y9TgiCIw9lQ_2',Wt1='Wt1J9FGGqOU_1',Wt2='Wt1J9FGGqOU_2',Wt3='Wt1J9FGGqOU_3',WJ1='WJw_PtZpnnQ_1',WJ2='WJw_PtZpnnQ_2',WJ3='WJw_PtZpnnQ_3',qv1='qvcnEsA2mL8_1',qv2='qvcnEsA2mL8_2',qv3='qvcnEsA2mL8_3',rW2='rWiZqBjyMEA_2',a1='3y7FBN-NuAc_1',a2='3y7FBN-NuAc_2',a3='3y7FBN-NuAc_3',B3='B3AUMY5IVLo_3',Sd3='Sd5SQ40sCoI_3',mask='CtpdMkKvB6U_default',h2='h1t5c2UGWec_2',pig='WsWNWzSwVUA_3')
T='''
Title | kmd | uncut | fine | open | The Dream investigation | 0.5 | size=.44 move=push
THE MASK | mask | the mask | italic | rise | part one | 0.5 | size=.50
JULY 2019 | WJ2 | PewDiePie’s world | tall | slide | July 2019 | exact | size=.46
SEEDS | day_0 | seeds | mcb | rise | | seeds | size=.34
DECEMBER 26, 2019 | rW2 | the format | serif | turn | December 26, 2019 | format |
12000000 | Sd3 | 12 million | osw | count | new subscribers, January to November 2020 | 12/twelve | fmt=N0m v=12
No. 1 | km3 | number one | display | wave | YouTube’s breakout creator of 2020, United States | number |
1000000 | LN1 | 1,000,000 | ui | count | people watching in one month, January 2021 | million | v=1000000
THE DEAL | km1 | no reason to doubt it | bookit | rise | | reason | size=.52
OCTOBER 2020 | theend_5 | something strange | typed | type | October 2020 | strange |
42 | nether_3 | 42 | tall | rise | successful pearl trades | 42/times/forty | item=ender_pearl size=.20
FORTY-TWO PEARLS | nether_2 | forty-two pearls | slab | open | part two | 0.4 | item=ender_pearl size=.50
LUCK | nether_6 | lucky | pen | wave | | lucky | item=gold_ingot
4.73 | mesa_5 | 4.73% | code | count | a pearl, per trade | under | fmt={:.2f}% v=4.73 item=ender_pearl
50 / 50 | Wt2 | 50% | serif | turn | chance of a blaze rod | 50/fifty | item=blaze_rod size=.24
7500000000000 | theend_1 | 7.5 trillion | tall | push | one in 7,500,000,000,000 | 7.5/7/seven |
179000000000 | mesa_0 | 179 billion | ui | count | one in… our own calculation, pearls only | 179 | fmt=N0b v=179
THE DUMB WAY | WJ3 | hard to imagine | pen | fall | | imagine |
4000000000 | Wt3 | 4 billion | news | count | simulated runs with normal luck | 4/four | fmt=N0b v=4
SETTINGS | qv3 | the settings | mcb | type | | settings |
DECEMBER 23, 2020 | y1 | he answers | bookit | slide | December 23, 2020 | answered |
ONE FAIR POINT | y2 | one good point | fine | open | | point |
CAUGHT SPEEDING | desert_0 | speeding | osw | slide | | speeding |
BUT I WAS PARKED | snow_0 | parked | osw | push | | parked |
10000000 | h2 | 10 million | serif | count | one in… according to Dream’s own report | 10/ten | fmt=N0m v=10
2e+22 | theend_6 | 20 sextillion | display | open | one in 20,000,000,000,000,000,000,000 · Stand-up Maths | 20/twenty |
ACCEPTED | qv1 | accepted | typed | type | | accept |
VOLUNTEERS | LN1 | volunteers | italic | rise | | volunteers |
FEBRUARY 2021 | a2 | he finds out | fine | turn | February 2021 | found |
Black | night_1 | three months | bookit | open | | three/3 | dim=.62
“ABOUT SPEEDRUNNING” | WJ2 | the confession | typed | type | part three | 0.4 | size=.50
MAY 30, 2021 | a3 | May 30th | serif | rise | 2021 | 0.1 |
HE DIDN’T KNOW | qv3 | no idea | pen | wave | what he says, then and now | idea |
CREDIT WHERE | day_6 | a real apology | italic | open | | apology |
HIS WORD | km2 | his word | news | slide | | word |
THE BOAT | a3 | the boat | display | wave | part four | 0.5 | item=birch_boat size=.42
APRIL 23, 2021 | rW2 | his best one | osw | rise | April 23, 2021 | best |
250000 | snow_2 | 250,000 | tall | count | people watching live, February 2021 | quarter/250000 | v=250000
PROOF | qv1 | a better way | bookit | open | | better |
APRIL 24, 2021 | kmd | the full session | fine | turn | April 24, 2021 | full |
7992 | B3 | 2:13:12 | code | push | the full recording | 0.3 |
25185 | LN3 | 7 hours | tall | rise | all three recordings together | seven/7 |
SEE FOR YOURSELF | Wt1 | see for yourself | italic | slide | | see |
THE HUNGER BAR | qv3 | the hunger bar | serif | turn | part five | 0.5 | item=cooked_chicken size=.48
IT ISN’T | a2 | calculated | pen | push | | calculated |
14164 | LN2 | 14,164 | code | count | shakes in the first twelve hours of a game | 0.3 | v=14164
78 | WJ3 | 78% | tall | count | of single patterns fit only one moment | 78 | fmt={:.0f}% v=78 size=.24
99.99 | WJ1 | 99.99% | ui | count | with two in a row | 99 | fmt={:.2f}% v=99.99
THOUSANDS | theend_5 | thousands | display | rise | of readings in these videos | thousands |
9944265 | km3 | 10 million | news | count | views in about eleven weeks | 10/ten | fmt=N0m v=10
OCTOBER 6, 2026 | night_4 | three days earlier | fine | slide | October 6, 2026 · masterwyatt’s investigation | earlier |
FORTY-SIX | Wt3 | forty-six cuts | slab | open | part six | 0.4 | size=.48
4587 | y1 | 4,587 | code | count | published readings | 0.1 | v=4587
HOW MANY | mesa_1 | all of them? | pen | wave | | compared |
4587 | km1 | every single one | italic | open | 4,587 out of 4,587 | 0.2 |
0 | snow_1 | zero | tall | fall | matches, when the time is shifted | zero | size=.30
46 | day_1 | the same places | osw | slide | | same |
WHAT WE DIDN’T CHECK | h2 | not checked | bookit | rise | the original video, frame by frame | check |
0 OF 4,587 | desert_0 | no difference | serif | turn | 0 of 4,587 readings change | difference |
6724 | LN2 | 1 h 52 min | code | push | missing at the food break | hour |
THE CLOCK WORKS | Wt1 | it works | mcb | rise | | works | item=clock_16
45 | a1 | 45 | tall | push | other jumps left to explain | 45/forty | size=.20
A SHORT TOUR | y1 | a few examples | italic | slide | | examples |
1:20:02 | mesa_5 | pretty funny | pen | open | second recording, at 1:20:02 | funny |
THE INNOCENT ONE | y2 | innocent | fine | turn | | innocent |
ONE CUT | km2 | one cut | news | rise | “the first uncut” | one |
CLOCKS DON’T | snow_2 | backwards | display | slide | | backwards | item=clock_40
NOT THE ONLY ONE | a3 | not the only one | italic | open | | only |
CLOSED | qv3 | closed. | typed | type | and opened again | closed |
NOT PROOF | night_2 | no proof | serif | rise | of a second try | prove |
PROOF | B3 | not one recording | osw | slide | | unbroken |
A LEAD | theend_6 | if that’s true | bookit | open | based on one single reading | true |
THE OPPOSITE | qv1 | to be fair | fine | rise | | fair |
9 | day_6 | 9 minutes | tall | count | between two jumps, on average | nine/9 | fmt=N0min v=9
UNCUT | km3 | supposed to be uncut | pen | wave | | supposed | size=.5
HIS ANSWER | km1 | his answer | news | slide | part seven | 0.5 | size=.46
OCTOBER 10, 2026 | night_4 | October 10th | typed | type | Dream’s comment on Reddit | october |
“NOT LITERALLY | a2 | a raw file | code | push | “not literally” · Dream, October 10, 2026 | raw |
IN HIS FAVOUR | y2 | real support | serif | open | | support |
FAIR HIT | WJ1 | he was right | italic | rise | one cut was marked in the wrong place | right |
ONE WAY TO CHECK | mesa_0 | one occasion | display | turn | | occasion |
IT’S RIGHT | mesa_1 | it’s right | pen | push | | right |
SHOW THE MOD | LN2 | show the mod | tall | rise | | show |
… | night_1 | nobody | fine | open | as far as we could find | nobody | dim=.62
DISGUISE | rW2 | disguise | bookit | slide | | disguise |
not “trim” | B3 | not “trim” | typed | type | | trims |
WHAT WE DON’T KNOW | a1 | what we don’t know | italic | open | part eight | 0.4 | size=.54
WHAT THIS DOESN’T | snow_1 | not proven | osw | push | | not |
Black | nether_6 | left out | fine | fall | | left | dim=.62
READ THE SMALL | qv1 | the description | typed | type | jolt-scan, on GitHub | description |
THE INNOCENT VERSION | km3 | innocent | serif | rise | | innocent |
WE CAN’T RULE | snow_0 | we can’t rule it out | tall | slide | | rule | size=.5
ONE THING LEFT | theend_1 | one question | bookit | turn | | question |
FIVE YEARS | Wt1 | five years | display | open | | five/5 |
NOT EVERYTHING | desert_0 | didn’t hold up | news | fall | | held |
GOOD NEWS | day_1 | good news | italic | rise | | good |
…AND A PROBLEM | day_0 | back in 2021 | pen | slide | | 2021 |
NOVEMBER 2025 | LN1 | a difficult year | serif | open | November 2025 | difficult |
A SEPARATE | theend_1 | | ui | open | Allegations denied, and not proven | 0.2 | dim=.55
Black | theend_6 | | ui | open | | 0.2 | dim=.50
NOT OUR STORY | night_2 | | ui | open | | 0.2 | dim=.62
140000 | LN1 | $140,000 | ui | count | raised for The Trevor Project | 140/hundred | fmt=${:,.0f} v=140000
THE CONCLUSION | y1 | the conclusion | osw | rise | part nine | 0.5 | size=.48
WE DON’T KNOW | a2 | we don’t know | italic | open | | know |
IT’S JUST | WJ3 | a video game | mcb | wave | | video |
IS THIS REAL | km2 | is this real? | bookit | slide | | real |
“UNCUT” | rW2 | his answer | tall | push | | answer |
HOW THIS ENDS | mesa_0 | a way to end this | fine | rise | | end |
THE RAW FILES | qv3 | the original files | code | type | | original |
NONE OF IT | WJ2 | not necessary | serif | open | | necessary |
“EXTENDED” | LN3 | extended | display | slide | | extended |
UNCUT | kmd | uncut | fine | open | April 24, 2021 | uncut | size=.44
'''
# pictures with writing or diagrams on them: they stay on paper or on a screen, where writing belongs
FLAT=set('4suO--caPRQ_2 4suO--caPRQ_3 4suO--caPRQ_default 6RGqs-Nyhq8_default 8Ko3TdPy0TU_default B3AUMY5IVLo_1 B3AUMY5IVLo_2 B3AUMY5IVLo_default BAa4u4B2Gjg_default G3Yzk-3SZfs_default Ik2lydPl8cs_3 Ik2lydPl8cs_default Nc8a3W5crJg_default Q934KcLk9gM_1 Q934KcLk9gM_default S5d5FMmMo-U_2 S5d5FMmMo-U_default Sd5SQ40sCoI_default VczZCoZ21jk_2 VczZCoZ21jk_3 VczZCoZ21jk_default WsWNWzSwVUA_1 WsWNWzSwVUA_default e7XVFBCM43Q_default f_0F8P9N_t8_3 f_0F8P9N_t8_default gMYw9LcLCb4_1 gMYw9LcLCb4_2 gMYw9LcLCb4_3 gMYw9LcLCb4_default h1t5c2UGWec_3 h1t5c2UGWec_default hgXOkCjGBf4_1 hgXOkCjGBf4_2 hgXOkCjGBf4_3 hgXOkCjGBf4_default lBauWJX3aAo_default rWiZqBjyMEA_default y9TgiCIw9lQ_3 y9TgiCIw9lQ_default yFKu2-q65Jw_1 yFKu2-q65Jw_2 yFKu2-q65Jw_default'.split())
PICK=Path(__file__).parent/'picks.json'                                  # which picture each shot really gets (pick.py works it out: no picture comes back soon)
def rows():
    o=[]
    for l in T.strip().split('\n'):
        f=[x.strip() for x in l.split(' | ')] if ' | ' in l else [l];f=[x.strip(' |') for x in l.split('|')];x={}
        for a in f[7].split() if len(f)>7 else []: k,v=a.split('=',1);x[k]=v if k in('fmt','item','move') else float(v)
        o.append(dict(old=f[0],pic=N.get(f[1],f[1]),key=f[2],style=f[3],how=f[4],cap=f[5],on=f[6],**x))
    return o
def assign(S,VC,DF):
    """hang each row on its shot; the keyword arrives on the word itself"""
    W=[]
    for t,k,a,e in VC:
        for w in json.load(open(DF.VO/f'{k}.json'))['words']:
            if a-.2<=w['start']<e: W.append((t+w['start']-a,re.sub(r'[^\w.’]','',w['word'].lower().replace("'",'’')).strip('.')))
    R=rows();i=0;n=0;K_=json.loads(PICK.read_text()) if PICK.exists() else {};j=next((x for x,q in enumerate(S) if getattr(q['o'],'say','').startswith('One player tries')),-9)
    for x_,q in enumerate(S):
        o=q['o'];k=type(o).__name__
        if k=='S' and getattr(o,'mv','')!='hud' and not j<=x_<=j+2 and q['e']-q['a']>.7:          # a plain picture: all of an opening, and every second one after it
            h=getattr(o,'hook',0);n+=1;q['sid']=f's{n}';pic=K_.get(q['sid'],o.n[3:-4])
            if h or pic not in FLAT: q['plate']=dict(sid=q['sid'],pic=pic,key='',cap='',t=0.,hit=1,dim=.96,blur=15.,dust=.25,hz=.03,move=['push','arc','slide','back'][x_%4])
        if k not in('T','N','Y','X','Title','Black'): continue
        x=str(getattr(o,'x',None) or getattr(o,'v',None) or '');r=R[i];ok=(r['old']==k) if k in('Title','Black') else x.upper().startswith(r['old'].upper()) or x.split('.')[0]==r['old']
        if not ok: raise SystemExit(f'plates: "{r["old"]}" should be {k} "{x}" at {q["a"]:.1f}')
        i+=1;p=dict(r);q['sid']=f'w{i}';p['sid']=q['sid'];p['pic']=K_.get(q['sid'],p['pic']);on=p['on']
        try: p['t']=float(on) if '.' in on and float(on)<1 else None
        except ValueError: p['t']=None
        if p['t'] is None: h=[t for t,w in W if q['a']-.15<=t<q['e']-.35 and any(w.startswith(o_) for o_ in on.lower().split('/'))];p['t']=max(.05,h[0]-q['a']-.10) if h else .3;p['hit']=bool(h)
        else: p['hit']=True
        p['t']=min(p['t'],max(.05,q['e']-q['a']-1.1))
        fm=p.get('fmt')
        if fm and fm.startswith('N0'): p['fmt']='{:.0f} '+{'m':'million','b':'billion','min':'minutes'}[fm[2:]]
        q['plate']=p
    assert i==len(R),('rows left over',R[i]['old']);return S
