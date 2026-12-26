"""every keyword moment of the film: old card | picture | keyword | lettering | motion | small line | said on this word | extras"""
import re,json
from pathlib import Path
N=dict(LN1='LNsxw4VRTgQ_1',LN2='LNsxw4VRTgQ_2',LN3='LNsxw4VRTgQ_3',km1='km1IlBAZJH0_1',km2='km1IlBAZJH0_2',km3='km1IlBAZJH0_3',kmd='km1IlBAZJH0_default',y1='y9TgiCIw9lQ_1',y2='y9TgiCIw9lQ_2',Wt1='Wt1J9FGGqOU_1',Wt2='Wt1J9FGGqOU_2',Wt3='Wt1J9FGGqOU_3',WJ1='WJw_PtZpnnQ_1',WJ2='WJw_PtZpnnQ_2',WJ3='WJw_PtZpnnQ_3',qv1='qvcnEsA2mL8_1',qv2='qvcnEsA2mL8_2',qv3='qvcnEsA2mL8_3',rW2='rWiZqBjyMEA_2',a1='3y7FBN-NuAc_1',a2='3y7FBN-NuAc_2',a3='3y7FBN-NuAc_3',B3='B3AUMY5IVLo_3',Sd3='Sd5SQ40sCoI_3',mask='CtpdMkKvB6U_default',h2='h1t5c2UGWec_2',pig='WsWNWzSwVUA_3')
T='''
Title | kmd | The 12/Missing Hours | news | rise | An investigation into three recordings that Dream called uncut | 0.5 | size=.60 move=push
THE MASK | mask | From zero to/12 million subscribers | news | rise | How Dream took over YouTube in about a year | 0.5 | size=.60
JULY 2019 | WJ2 |   | tall | rise | July 2019: Dream finds the exact world PewDiePie is playing in | exact | 
SEEDS | day_0 |   | mcb | rise | Seed: the number Minecraft uses to build the whole map | seeds | 
DECEMBER 26, 2019 | rW2 |   | serif | rise | December 26, 2019: the first Minecraft Manhunt | format | 
12000000 | Sd3 | 12 million | osw | count | new subscribers in 2020 alone, January to November | 12/twelve | fmt=N0m v=12 size=.40
No. 1 | km3 | No. 1 breakout creator | serif | rise | YouTube’s own list for 2020, United States | number | size=.52
1000000 | LN1 | 1,000,000 viewers | tall | count | watched the Dream SMP in one month, January 2021 | million | v=1000000 size=.52 fmt={:,.0f}_viewers
THE DEAL | km1 |  | bookit | rise | | reason | size=.52
OCTOBER 2020 | theend_5 |   | typed | rise | October 2020: viewers notice that he keeps getting the items he needs | strange | 
42 | nether_3 | 42 pearl trades | tall | rise | in six live streams. Normal luck gives you about 12. | 42/times/forty | size=.42
FORTY-TWO PEARLS | nether_2 | The 2020 speedrun/investigation | news | rise | How the moderators checked Dream’s record attempts | 0.4 | size=.56
LUCK | nether_6 |   | pen | rise |   | lucky | 
4.73 | mesa_5 | 4.73% | code | count | chance that one piece of gold gets you pearls | under | fmt={:.2f}% v=4.73 size=.30
50 / 50 | Wt2 | 50% | serif | turn | chance that a blaze drops a rod | 50/fifty | size=.24
7500000000000 | theend_1 | 1 in 7.5 trillion | tall | push | the moderators’ estimate of anyone getting this lucky | 7.5/7/seven | size=.46
179000000000 | mesa_0 | 1 in 179 billion | osw | count | our own calculation, for the pearls alone | 179 | fmt=1N0b v=179 size=.46
THE DUMB WAY | WJ3 |  | pen | fall | | imagine |
4000000000 | Wt3 | 4 billion runs | serif | count | simulated on our side, with the game’s normal luck | 4/four | fmt={:.0f}_billion_runs v=4 size=.42
SETTINGS | qv3 |  | mcb | type | | settings |
DECEMBER 23, 2020 | y1 |   | bookit | rise | December 23, 2020: Dream answers with a video and a scientific paper | answered | 
ONE FAIR POINT | y2 |  | fine | open | | point |
CAUGHT SPEEDING | desert_0 |  | osw | slide | | speeding |
BUT I WAS PARKED | snow_0 |  | osw | push | | parked |
10000000 | h2 | 1 in 10 million | serif | count | the estimate in the paper Dream paid for | 10/ten | fmt=1N0m v=10 size=.42
2e+22 | theend_6 | 1 in 20 sextillion | osw | rise | Matt Parker’s estimate, on Stand-up Maths | 20/twenty | size=.46
ACCEPTED | qv1 |  | typed | type | | accept |
VOLUNTEERS | LN1 |  | italic | rise | | volunteers |
FEBRUARY 2021 | a2 |   | fine | rise | February 2021: Dream finds the mod, by his own account | found | 
Black | night_1 |   | bookit | rise |   | three/3 | dim=.62
“ABOUT SPEEDRUNNING” | WJ2 | Dream’s statement,/May 2021 | news | rise | He says his game was modified in six live streams | 0.4 | size=.48
MAY 30, 2021 | a3 |   | serif | rise | May 30, 2021 | 0.1 | 
HE DIDN’T KNOW | qv3 |  | pen | wave | | idea |
CREDIT WHERE | day_6 |  | italic | open | | apology |
HIS WORD | km2 |  | news | slide | | word |
THE BOAT | a3 | The boat clutch,/April 2021 | news | rise | One jump, and the question of how it was filmed | 0.5 | size=.52
APRIL 23, 2021 | rW2 |   | osw | rise | April 23, 2021: “Minecraft Speedrunner VS 5 Hunters” | best | 
250000 | snow_2 | 250,000 people | tall | count | watched live as he answered the claims, February 2021 | quarter/250000 | v=250000 size=.46 fmt={:,.0f}_people
PROOF | qv1 |  | bookit | open | | better |
APRIL 24, 2021 | kmd |   | fine | rise | April 24, 2021: he uploads the full recording | full | 
7992 | B3 | 2 h 13 min | code | push | the full recording, with “UNCUT” in the title | 0.3 | size=.38
25185 | LN3 | Almost 7 hours | serif | rise | three recordings, all called uncut or unedited | seven/7 | size=.44
SEE FOR YOURSELF | Wt1 |  | italic | slide | | see |
THE HUNGER BAR | qv3 | How a hunger bar/tells the time | news | rise | The method behind the whole investigation, step by step | 0.5 | size=.50
IT ISN’T | a2 |  | pen | push | | calculated |
14164 | LN2 | 14,164 shakes | code | count | of a full hunger bar in the first 12 hours of a game | 0.3 | v=14164 size=.42 fmt={:,.0f}_shakes
78 | WJ3 | 78% | tall | count | of the time, one shake is enough to find the exact moment | 78 | fmt={:.0f}% v=78 size=.24
99.99 | WJ1 | 99.99% | tall | count | of the time, two shakes in a row are enough | 99 | fmt={:.2f}% v=99.99 size=.30
THOUSANDS | theend_5 |  | display | rise | | thousands |
9944265 | km3 | 10 million views | serif | count | on the investigation, in about eleven weeks | 10/ten | fmt={:.0f}_million_views v=10 size=.44
OCTOBER 6, 2026 | night_4 |   | fine | rise | October 6, 2026: masterwyatt publishes a separate investigation | earlier | 
FORTY-SIX | Wt3 | 46 jumps in/the game clock | news | rise | Three “uncut” videos, checked against the game’s own clock | 0.4 | size=.38
4587 | y1 | 4,587 readings | code | count | of the hunger bar, all published by the team | 0.1 | v=4587 size=.42 fmt={:,.0f}_readings
HOW MANY | mesa_1 |  | pen | wave | | compared |
4587 | km1 |   | italic | rise | 4,587 of 4,587 readings match our own test | 0.2 | 
0 | snow_1 | 0 matches | tall | rise | when we shift the time by a twentieth of a second | zero | size=.32
46 | day_1 |  | osw | slide | | same |
WHAT WE DIDN’T CHECK | h2 |   | bookit | rise | What we didn’t do: read the icons from the videos again ourselves | check | 
0 OF 4,587 | desert_0 |   | serif | rise | The rare case changes 0 of the 4,587 readings | difference | 
6724 | LN2 | 1 h 52 min | code | push | jump on the game clock, during the food break | hour | size=.38
THE CLOCK WORKS | Wt1 |  | mcb | rise | | works | item=clock_16
45 | a1 | 45 more jumps | tall | push | and none of them is announced as a cut | 45/forty | size=.38
A SHORT TOUR | y1 |  | italic | slide | | examples |
1:20:02 | mesa_5 |  | pen | open | | funny |
THE INNOCENT ONE | y2 |  | fine | turn | | innocent |
ONE CUT | km2 |  | news | rise | | one |
CLOCKS DON’T | snow_2 |  | display | slide | | backwards | item=clock_40
NOT THE ONLY ONE | a3 |  | italic | open | | only |
CLOSED | qv3 |   | typed | rise |   | closed | 
NOT PROOF | night_2 |  | serif | rise | | prove |
PROOF | B3 |  | osw | slide | | unbroken |
A LEAD | theend_6 |  | bookit | open | | true |
THE OPPOSITE | qv1 |  | fine | rise | | fair |
9 | day_6 | 9 minutes | serif | count | average time between two jumps in the other two videos | nine/9 | fmt=N0min v=9 size=.36
UNCUT | km3 |  | pen | wave | | supposed | size=.5
HIS ANSWER | km1 | Dream’s side/of the story | news | rise | What he wrote about the cuts on Reddit | 0.5 | size=.42
OCTOBER 10, 2026 | night_4 |   | typed | rise | October 10, 2026: Dream’s comment on Reddit | october | 
“NOT LITERALLY | a2 |   | code | rise | Dream on Reddit: the full runs, but “not literally” a raw file | raw | 
IN HIS FAVOUR | y2 |  | serif | open | | support |
FAIR HIT | WJ1 |   | italic | rise | Dream was right: one cut was marked in the wrong place | right | 
ONE WAY TO CHECK | mesa_0 |  | display | turn | | occasion |
IT’S RIGHT | mesa_1 |  | pen | push | | right |
SHOW THE MOD | LN2 |  | tall | rise | | show |
… | night_1 |  | fine | open | | nobody | dim=.62
DISGUISE | rW2 |   | bookit | rise | “Disguise” is Dream’s own word, from the same comment | disguise | 
not “trim” | B3 |  | typed | type | | trims |
WHAT WE DON’T KNOW | a1 | What the evidence/does not show | news | rise | Questions that are still open | 0.4 | size=.40
WHAT THIS DOESN’T | snow_1 |  | osw | push | | not |
Black | nether_6 |  | fine | fall | | left | dim=.62
READ THE SMALL | qv1 |   | typed | rise | From the description of jolt-scan, a public tool on GitHub | description | 
THE INNOCENT VERSION | km3 |  | serif | rise | | innocent |
WE CAN’T RULE | snow_0 |  | tall | slide | | rule | size=.5
ONE THING LEFT | theend_1 |  | bookit | turn | | question |
FIVE YEARS | Wt1 |   | display | rise |   | five/5 | 
NOT EVERYTHING | desert_0 |  | news | fall | | held |
GOOD NEWS | day_1 |  | italic | rise | | good |
…AND A PROBLEM | day_0 |  | pen | slide | | 2021 |
NOVEMBER 2025 | LN1 |   | serif | rise | November 2025: a broken bone in his wrist is not healing | difficult | 
A SEPARATE | theend_1 |   | ui | rise | Allegations denied, and not proven | 0.2 | dim=.55
Black | theend_6 | | ui | open | | 0.2 | dim=.50
NOT OUR STORY | night_2 | | ui | open | | 0.2 | dim=.62
140000 | LN1 | $140,000 | serif | count | raised for The Trevor Project | 140/hundred | fmt=${:,.0f} v=140000 size=.36
THE CONCLUSION | y1 | What we know | news | rise | Five questions, and the answers so far | 0.5 | size=.42
WE DON’T KNOW | a2 |  | italic | open | | know |
IT’S JUST | WJ3 |  | mcb | wave | | video |
IS THIS REAL | km2 |  | bookit | slide | | real |
“UNCUT” | rW2 |   | tall | rise |   | answer | 
HOW THIS ENDS | mesa_0 |  | fine | rise | | end |
THE RAW FILES | qv3 |  | code | type | | original |
NONE OF IT | WJ2 |  | serif | open | | necessary |
“EXTENDED” | LN3 |   | display | rise |   | extended | 
UNCUT | kmd |   | fine | rise |   | uncut | 
'''
# pictures with writing or diagrams on them: they stay on paper or on a screen, where writing belongs
FLAT=set('4suO--caPRQ_2 4suO--caPRQ_3 4suO--caPRQ_default 6RGqs-Nyhq8_default 8Ko3TdPy0TU_default B3AUMY5IVLo_1 B3AUMY5IVLo_2 B3AUMY5IVLo_default BAa4u4B2Gjg_default G3Yzk-3SZfs_default Ik2lydPl8cs_3 Ik2lydPl8cs_default Nc8a3W5crJg_default Q934KcLk9gM_1 Q934KcLk9gM_default S5d5FMmMo-U_2 S5d5FMmMo-U_default Sd5SQ40sCoI_default VczZCoZ21jk_2 VczZCoZ21jk_3 VczZCoZ21jk_default WsWNWzSwVUA_1 WsWNWzSwVUA_default e7XVFBCM43Q_default f_0F8P9N_t8_3 f_0F8P9N_t8_default gMYw9LcLCb4_1 gMYw9LcLCb4_2 gMYw9LcLCb4_3 gMYw9LcLCb4_default h1t5c2UGWec_3 h1t5c2UGWec_default hgXOkCjGBf4_1 hgXOkCjGBf4_2 hgXOkCjGBf4_3 hgXOkCjGBf4_default lBauWJX3aAo_default rWiZqBjyMEA_default y9TgiCIw9lQ_3 y9TgiCIw9lQ_default yFKu2-q65Jw_1 yFKu2-q65Jw_2 yFKu2-q65Jw_default'.split())
# a long shot gets a second picture (sid+, sid++ in picks.json) where the next thought begins
SPLIT={'w3': ['and Dream made'], 'w29': ['he found out'], 'w58': ['We used'], 's54': ['and a caption'], 's56': ['For years'], 's57': ['and he asks'], 's62': ['and then edited'], 's63': ['and a lot'], 's71': ['and argued'], 's78': ['somebody’s mom'], 's80': ['that the one'], 'w98': ['he told his', 'and that it'], 'w99': ['and he responded']}
PICK=Path(__file__).parent/'picks.json'                                  # which picture each shot really gets (pick.py works it out: no picture comes back soon)
def rows():
    o=[]
    for l in T.strip().split('\n'):
        f=[x.strip() for x in l.split(' | ')] if ' | ' in l else [l];f=[x.strip(' |') for x in l.split('|')];x={}
        for a in f[7].split() if len(f)>7 else []: k,v=a.split('=',1);x[k]=v.replace('_',' ') if k in('fmt','item','move') else float(v)
        o.append(dict(old=f[0],pic=N.get(f[1],f[1]),key=f[2],style=f[3],how=f[4],cap=f[5],on=f[6],**x))
    return o
def assign(S,VC,DF):
    """hang each row on its shot; the keyword arrives on the word itself"""
    W=[]
    for t,k,a,e in VC:
        for w in json.load(open(DF.VO/f'{k}.json'))['words']:
            if a-.2<=w['start']<e: W.append((t+w['start']-a,re.sub(r'[^\w.’]','',w['word'].lower().replace("'",'’')).strip('.')))
    miss=[];R=rows();i=0;n=0;K_=json.loads(PICK.read_text()) if PICK.exists() else {};j=next((x for x,q in enumerate(S) if getattr(q['o'],'say','').startswith('One player tries')),-9)
    for x_,q in enumerate(S):
        o=q['o'];k=type(o).__name__
        if k=='S' and getattr(o,'mv','')!='hud' and not j<=x_<=j+2 and q['e']-q['a']>.7:          # a plain picture: all of an opening, and every second one after it
            h=getattr(o,'hook',0);n+=1;q['sid']=f's{n}';pic=K_.get(q['sid'],o.n[3:-4]);miss=(miss+[q['sid']]) if q['sid'] not in K_ and pic not in FLAT and not h else miss
            if h or q['sid'] in K_ or pic not in FLAT: q['plate']=dict(sid=q['sid'],pic=pic,key='',cap='',t=0.,hit=1,dim=.96,blur=15.,dust=.25,hz=.03,move=['push','arc','slide','back'][x_%4])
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
        if fm and 'N0' in fm: a,b=fm.split('N0');p['fmt']=('1 in ' if a else '')+'{:.0f} '+{'m':'million','b':'billion','min':'minutes'}[b]
        q['plate']=p
    for q in S:
        P=q.get('plate')
        if P and P['sid'] in SPLIT:
            P['more']=[]
            for i_,say in enumerate(SPLIT[P['sid']]):
                ws=[w.replace('’','') for w in say.lower().split()];w0=[(t,w.replace('’','')) for t,w in W if q['a']-.15<=t<q['e']];t=next((w0[j][0] for j in range(len(w0)) if [x[1] for x in w0[j:j+len(ws)]]==ws),None)
                if t is None: raise SystemExit(f'plates: "{say}" is not said in {P["sid"]}: '+' '.join(x[1] for x in w0))
                P['more'].append((t-.08,K_[P['sid']+'+'*(i_+1)]))
    if K_ and miss: raise SystemExit(f'picks.json is out of step, no picture chosen for {miss}')
    assert i==len(R),('rows left over',R[i]['old']);return S
