"""every keyword moment of the film: old card | picture | keyword | lettering | motion | small line | said on this word | extras"""
import re,json
N=dict(LN1='LNsxw4VRTgQ_1',LN2='LNsxw4VRTgQ_2',LN3='LNsxw4VRTgQ_3',km1='km1IlBAZJH0_1',km2='km1IlBAZJH0_2',km3='km1IlBAZJH0_3',kmd='km1IlBAZJH0_default',y1='y9TgiCIw9lQ_1',y2='y9TgiCIw9lQ_2',Wt1='Wt1J9FGGqOU_1',Wt2='Wt1J9FGGqOU_2',Wt3='Wt1J9FGGqOU_3',WJ1='WJw_PtZpnnQ_1',WJ2='WJw_PtZpnnQ_2',WJ3='WJw_PtZpnnQ_3',qv1='qvcnEsA2mL8_1',qv2='qvcnEsA2mL8_2',qv3='qvcnEsA2mL8_3',rW2='rWiZqBjyMEA_2',a1='3y7FBN-NuAc_1',a2='3y7FBN-NuAc_2',a3='3y7FBN-NuAc_3',B3='B3AUMY5IVLo_3',Sd3='Sd5SQ40sCoI_3',mask='CtpdMkKvB6U_default',h2='h1t5c2UGWec_2',pig='WsWNWzSwVUA_3')
T='''
Title | kmd | uncut | fine | open | He called it uncut. The game kept a clock. | 0.6 | size=.44 move=push
THE MASK | mask | the mask | italic | rise | part one | 0.5 | size=.50
JULY 2019 | WJ2 | the seed | tall | slide | July 2019 · PewDiePie’s world | trick | 
SEEDS | day_0 | seeds | mcb | rise | They come back later | seeds | size=.34
DECEMBER 26, 2019 | rW2 | the format | serif | turn | December 26, 2019 · the first Manhunt | format |
12000000 | Sd3 | 12 million | osw | count | new subscribers, January to November 2020 | 12 | fmt=N0m v=12
No. 1 | km3 | number one | display | wave | YouTube’s breakout creator of 2020, United States | number |
1000000 | LN1 | 1,000,000 | ui | count | people watching in one month, January 2021 | million | v=1000000
THE DEAL | km1 | the truth | bookit | rise | attention, in exchange | truth |
OCTOBER 2020 | theend_5 | one viewer | typed | type | October 2020 | one |
42 | nether_3 | 42 | tall | rise | successful pearl trades | pearls | item=ender_pearl size=.20
FORTY-TWO PEARLS | nether_2 | forty-two | slab | open | part two | 0.4 | item=ender_pearl size=.46
LUCK | nether_6 | lucky | pen | wave | You can’t aim for it | lucky | item=gold_ingot
4.73 | mesa_5 | 4.73% | code | count | a pearl, per trade | under | fmt={:.2f}% v=4.73 item=ender_pearl
50 / 50 | Wt2 | a coin flip | serif | turn | a blaze drops its rod half the time | coin | item=blaze_rod
7500000000000 | theend_1 | 7.5 trillion | tall | push | one in 7,500,000,000,000 | 7.5 |
179000000000 | mesa_0 | 179 billion | ui | count | one in… our own recalculation, pearls only | 179 | fmt=N0b v=179
THE DUMB WAY | WJ3 | the dumb way | pen | fall | brute force | dumb |
4000000000 | Wt3 | 4 billion | news | count | fair runs, played by a computer | four | fmt=N0b v=4
SETTINGS | qv3 | settings | mcb | type | not luck | settings |
DECEMBER 23, 2020 | y1 | he answers | bookit | slide | December 23, 2020 | nobody |
ONE FAIR POINT | y2 | one point | fine | open | worth taking seriously | point |
CAUGHT SPEEDING | desert_0 | speeding | osw | slide | | speeding | dir=1
BUT I WAS PARKED | snow_0 | parked | osw | push | | parked |
10000000 | h2 | 10 million | serif | count | one in… according to Dream’s own report | 10 | fmt=N0m v=10
2e+22 | theend_6 | 20 sextillion | display | open | one in 20,000,000,000,000,000,000,000 · Stand-up Maths | 20 |
ACCEPTED | qv1 | accepted | typed | type | not admitted | accept |
VOLUNTEERS | LN1 | volunteers | italic | rise | that’s who the moderators were | volunteers |
FEBRUARY 2021 | a2 | he finds out | fine | turn | February 2021 | finds |
Black | night_1 | to himself | bookit | open | | himself | dim=.62
“ABOUT SPEEDRUNNING” | WJ2 | about speedrunning | typed | type | part three | 0.4 | size=.58
MAY 30, 2021 | a3 | May 30th | serif | rise | 2021 | 0.1 |
HE DIDN’T KNOW | qv3 | no idea | pen | wave | his position, then and now | idea |
CREDIT WHERE | day_6 | a real apology | italic | open | Credit where it’s due | apology |
HIS WORD | km2 | his word | news | slide | was no longer enough | word |
THE BOAT | a3 | the boat | display | wave | part four | 0.5 | item=birch_boat size=.42
APRIL 23, 2021 | rW2 | five hunters | osw | rise | April 23, 2021 | april |
250000 | snow_2 | 250,000 | tall | count | people watching live, February 2021 | quarter | v=250000
PROOF | qv1 | something better | bookit | open | | better |
APRIL 24, 2021 | kmd | the whole session | fine | turn | April 24, 2021 · the very next day | whole |
7992 | B3 | 2:13:12 | code | push | two hours, thirteen minutes, twelve seconds | 0.3 |
25185 | LN3 | 7 hours | tall | rise | three recordings, end to end | seven |
SEE FOR YOURSELF | Wt1 | see for yourself | italic | slide | | see |
THE CLOCK | qv3 | the clock | serif | turn | part five | 0.5 | item=clock_00 size=.44
IT ISN’T | a2 | it isn’t | pen | push | | isn’t |
14164 | LN2 | 14,164 | code | count | possible twitches in the first twelve minutes | 0.1 | v=14164
78 | WJ3 | 78% | tall | count | of single twitches fit only one moment | 78 | fmt={:.0f}% v=78 size=.24
99.99 | WJ1 | 99.99% | ui | count | of back-to-back pairs | 99 | fmt={:.2f}% v=99.99
THOUSANDS | theend_5 | thousands | display | rise | of readings, one after another | thousands |
9944265 | km3 | 10 million | news | count | views in about eleven weeks | 10 | fmt=N0m v=10
OCTOBER 6, 2026 | night_4 | the other side | fine | slide | October 6, 2026 · masterwyatt publishes | side |
FORTY-SIX | Wt3 | forty-six | slab | open | part six | 0.4 | size=.44
4587 | y1 | 4,587 | code | count | published readings | 0.1 | v=4587
HOW MANY | mesa_1 | how many? | pen | wave | | many |
4587 | km1 | all of them | italic | open | 4,587 out of 4,587 | out |
0 | snow_1 | zero | tall | fall | matches, when the clock is moved | zero | size=.30
46 | day_1 | the same 46 | osw | slide | | 46 |
WHAT WE DIDN’T CHECK | h2 | one limit | bookit | rise | we did not re-read the original pixels | limit |
0 OF 4,587 | desert_0 | not a single one | serif | turn | readings that change: 0 of 4,587 | single |
6724 | LN2 | 1 h 52 min | code | push | missing, at the break he disclosed | hour |
THE CLOCK WORKS | Wt1 | it works | mcb | rise | | works | item=clock_16
45 | a1 | 45 | tall | push | still to explain | 45 | size=.20
A SHORT TOUR | y1 | a walk | italic | slide | | walk |
1:20:02 | mesa_5 | my favourite | pen | open | recording two, at 1:20:02 | favorite |
THE INNOCENT ONE | y2 | innocent | fine | turn | maybe the most innocent of them all | innocent |
ONE CUT | km2 | one cut | news | rise | “the first uncut” | one |
CLOCKS DON’T | snow_2 | backwards | display | slide | a clock can’t | backwards | item=clock_40
NOT THE ONLY ONE | a3 | not the only one | italic | open | | only |
CLOSED | qv3 | closed. | typed | type | and opened again | closed |
NOT PROOF | night_2 | no proof | serif | rise | of a second try | prove |
PROOF | B3 | not one take | osw | slide | | unbroken |
A LEAD | theend_6 | the future | bookit | open | a lead, not a verdict | future |
THE OPPOSITE | qv1 | in his favour | fine | rise | the opposite question | favor |
9 | day_6 | 9 minutes | tall | count | between breaks, on average | nine | fmt=N0min v=9
UNCUT | km3 | one phone call | pen | wave | in a video called uncut | phone |
THE DEFENCE | km1 | the defence | news | slide | part seven | 0.5 | size=.48
OCTOBER 10, 2026 | night_4 | the same day | typed | type | October 10, 2026 · Dream replies on Reddit | same |
“NOT LITERALLY | a2 | a raw file | code | push | “not literally” · Dream, October 10, 2026 | raw |
IN HIS FAVOUR | y2 | real support | serif | open | for some of it | support |
FAIR HIT | WJ1 | he was right | italic | rise | one cut was marked in the wrong place | right |
ONE WAY TO CHECK | mesa_0 | one occasion | display | turn | | occasion |
IT’S RIGHT | mesa_1 | it’s right | pen | push | | right |
SHOW THE MOD | LN2 | show it | tall | rise | an afternoon’s work | showing |
… | night_1 | nobody | fine | open | as far as we could find | nobody | dim=.62
DISGUISE | rW2 | disguise | bookit | slide | | disguise |
not “trim” | B3 | not “trim” | typed | type | not “tidy up” | trim |
WHAT A CLOCK CAN’T SEE | a1 | what a clock can’t see | italic | open | part eight | 0.4 | size=.58
WHAT THIS DOESN’T | snow_1 | not proven | osw | push | the most important part | not |
Black | nether_6 | left out | fine | fall | | left | dim=.62
READ THE SMALL | qv1 | small print | typed | type | | says |
THE INNOCENT VERSION | km3 | innocent | serif | rise | as strong as we can make it | innocent |
WE CAN’T RULE | snow_0 | we can’t | tall | slide | rule it out | can’t |
ONE THING LEFT | theend_1 | one thing | bookit | turn | left over | one |
FIVE YEARS | Wt1 | five years | display | open | | five |
NOT EVERYTHING | desert_0 | failed | news | fall | not every accusation held up | failed |
GOOD NEWS | day_1 | good news | italic | rise | | good |
…AND A PROBLEM | day_0 | a problem | pen | slide | | problem |
NOVEMBER 2025 | LN1 | a brutal year | serif | open | November 2025 · a broken scaphoid that won’t heal | brutal |
A SEPARATE | theend_1 | | ui | open | Allegations denied, and not proven | 0.2 | dim=.55
Black | theend_6 | | ui | open | | 0.2 | dim=.50
NOT OUR STORY | night_2 | | ui | open | Not our story, and not a joke | 0.2 | dim=.62
140000 | LN1 | $140,000 | ui | count | raised for The Trevor Project | 140 | fmt=${:,.0f} v=140000
THE SCORE | y1 | the score | osw | rise | part nine | 0.5 | size=.44
WE DON’T KNOW | a2 | we don’t know | italic | open | | know |
IT’S JUST | WJ3 | a video game | mcb | wave | Nobody died | video |
IS THIS REAL | km2 | is this real? | bookit | slide | a direct question, 2021 | real |
“UNCUT” | rW2 | uncut | tall | push | was the answer | uncut |
HOW THIS ENDS | mesa_0 | a way to end this | fine | rise | | end |
THE RAW FILES | qv3 | the raw files | code | type | from the hunters’ side as well | raw |
NONE OF IT | WJ2 | not necessary | serif | open | | necessary |
“EXTENDED” | LN3 | extended | display | slide | one different word | extended |
UNCUT | kmd | uncut | fine | open | April 24, 2021 | word | size=.44
'''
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
    R=rows();i=0;n=0;j=next((x for x,q in enumerate(S) if getattr(q['o'],'say','').startswith('One player tries')),-9)
    for x_,q in enumerate(S):
        o=q['o'];k=type(o).__name__
        if k=='S' and getattr(o,'mv','')!='hud' and not j<=x_<=j+2 and q['e']-q['a']>.7:          # a plain picture: all of an opening, and every second one after it
            h=getattr(o,'hook',0);n+=0 if h else 1
            if h or n%2: q['plate']=dict(pic=o.n[3:-4],key='',cap='',t=0.,hit=1,dim=.96,blur=15.,dust=.25,hz=.03,move=['push','arc','slide','back'][x_%4])
        if k not in('T','N','Y','X','Title','Black'): continue
        x=str(getattr(o,'x',None) or getattr(o,'v',None) or '');r=R[i];ok=(r['old']==k) if k in('Title','Black') else x.upper().startswith(r['old'].upper()) or x.split('.')[0]==r['old']
        if not ok: raise SystemExit(f'plates: "{r["old"]}" should be {k} "{x}" at {q["a"]:.1f}')
        i+=1;p=dict(r);on=p['on']
        try: p['t']=float(on) if '.' in on and float(on)<1 else None
        except ValueError: p['t']=None
        if p['t'] is None: h=[t for t,w in W if q['a']-.15<=t<q['e']-.35 and (w==on.lower() or w.startswith(on.lower()))];p['t']=max(.05,h[0]-q['a']-.10) if h else .3;p['hit']=bool(h)
        else: p['hit']=True
        p['t']=min(p['t'],max(.05,q['e']-q['a']-1.1))
        fm=p.get('fmt')
        if fm and fm.startswith('N0'): p['fmt']='{:.0f} '+{'m':'million','b':'billion','min':'minutes'}[fm[2:]]
        q['plate']=p
    assert i==len(R),('rows left over',R[i]['old']);return S
