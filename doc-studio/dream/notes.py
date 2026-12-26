"""captions (srt) + YouTube description, both made from the real timeline"""
import json,re
import sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H.parent/'film3d'),str(H.parent/'film'),str(H)]           # run with the GL python: the timeline is the 3-D film's
import importlib.util as iu
_s=iu.spec_from_file_location('film3',H.parent/'film3d/film.py');F3=iu.module_from_spec(_s);_s.loader.exec_module(F3);S_,V,M,T=F3.plan();OUT=H.parent/'film3d/out'
F=[dict(t=q['a'],s=q['o']) for q in S_]
import score;T_=lambda x:' '.join(w if w in('to','in','with','of') and i else w.capitalize() for i,w in enumerate(re.split('[-_]',x)));mu=lambda f:', '.join(dict.fromkeys(f'“{T_(c[1])}”' for c in score.CUES))
from script import B
f=lambda s:f'{int(s//3600):02d}:{int(s//60)%60:02d}:{int(s%60):02d},{int(s%1*1000):03d}'
# captions: the script's own words (correct spelling), spread over each spoken segment
import voice,difflib,importlib.util as iu_
_m=iu_.spec_from_file_location('mix3',H.parent/'film3d/mix.py');MIX=iu_.module_from_spec(_m);_m.loader.exec_module(MIX)
o=[];n=0
IW=json.load(open(H.parent/'intro/assets/vo_words.json'));IT=(H.parent/'intro/line.txt').read_text().split();j=0
for l in re.findall(r'.{1,58}(?:\s|$)',' '.join(IT)):
    k=len(l.split());a,e=IW[min(j,len(IW)-1)][1],IW[min(j+k-1,len(IW)-1)][2];j+=k;n+=1;o.append(f'{n}\n{f(a+.1)} --> {f(e+.15)}\n{l.strip()}\n')
nz=lambda w:re.sub(r'[^a-z0-9]','',w.lower())
KEY={voice.one(t)[0]:t for t in voice.beats()};P={};WT=[]
for t,k,a,e in V: P.setdefault(k,[]).append((t,a,e))
for k,pc in P.items():
    w=' '.join(x.strip() for x in KEY[k].split('|')).split();J=json.load(open(F3.DF.VO/f'{k}.json'))['words'];m=difflib.SequenceMatcher(None,[nz(x) for x in w],[nz(x['word']) for x in J],autojunk=False);A=[(-1,pc[0][1]),(len(w),pc[-1][2])]
    for i,j,z in m.get_matching_blocks(): A+=[(i+q,J[j+q]['start']) for q in range(z)]
    A=sorted(dict(A).items());ts=[]
    for i in range(len(w)+1):                                              # the script's own spelling, at the times the words are really said
        lo=max(x for x in A if x[0]<=i);hi=min(x for x in A if x[0]>=i);v=lo[1] if hi[0]==lo[0] else lo[1]+(hi[1]-lo[1])*(i-lo[0])/(hi[0]-lo[0]);q=max((p for p in pc if p[1]<=v+.12),default=pc[0]);ts.append(q[0]+min(max(v,q[1]),q[2])-q[1])
    for a_,b_,c_,sh in MIX.DROP:                                          # words left out of the sound are left out here too
        kp=[i for i in range(len(w)) if not a_-.05<=(ts[i]+ts[i+1])/2<b_-.05]
        if len(kp)<len(w): ts=[ts[i]-(sh if b_-.05<=ts[i]<c_+.2 else 0) for i in kp]+[ts[-1]];w=[w[i] for i in kp]
    WT+=[(round(ts[i],3),round(ts[i+1],3),x) for i,x in enumerate(w)]
    c=[];st=0
    for i,x in enumerate(w):
        c.append(x);rest=len(' '.join(w[i+1:]))
        if i==len(w)-1 or (len(' '.join(c))>54 and rest>12) or (x[-1] in '.?!' and len(' '.join(c))>22) or (x[-1]==',' and len(' '.join(c))>40 and rest>12): n+=1;o.append(f'{n}\n{f(ts[st])} --> {f(max(ts[st]+.4,ts[i+1]-.04))}\n{" ".join(c)}\n');c=[];st=i+1
(OUT/'captions.srt').write_text('\n'.join(o));json.dump(dict(words=sorted(WT),voice=[(t,k,a,e) for t,k,a,e in V]),open(OUT/'words.json','w'))                    # word times on the film's clock, for the short clips
TT={'THE MASK':'From zero to 12 million subscribers','FORTY-TWO PEARLS':'The 2020 speedrun investigation','“ABOUT SPEEDRUNNING”':'Dream’s statement, May 2021','THE BOAT':'The boat clutch, April 2021','THE HUNGER BAR':'How a hunger bar tells the time','FORTY-SIX':'46 jumps in the game clock','HIS ANSWER':'Dream’s side of the story','WHAT WE DON’T KNOW':'What the evidence does not show','THE CONCLUSION':'What we know'}
ch=[(q['t'],TT[q['s'].x]) for q in F if type(q['s']).__name__=='X']
C='\n'.join(['0:00 Introduction']+[f'{int(t//60)}:{int(t%60):02d} {x}' for t,x in ch]+[f'{int(F[-1]["t"]//60)}:{int(F[-1]["t"]%60):02d} Sources and credits'])
u=lambda i:f'https://www.youtube.com/watch?v={i}'
def webc():
    import sys;sys.path.append(str(Path(__file__).parent.parent/'film3d'));from webcred import webcred
    P=json.load(open(Path(__file__).parent.parent/'film3d/picks.json')).values();N=sorted({webcred(n).split(' / ')[0] for n in P if webcred(n) and webcred(n)!='Minecraft Wiki'},key=str.lower)
    return 'PICTURES\nMinecraft Wiki (minecraft.wiki), and the Minecraft shader authors on Modrinth: '+', '.join(N)
D=f'''# Upload kit

## Title options
1. The 12 Missing Hours in Dream's "Uncut" Minecraft Videos
2. Dream's "Uncut" Manhunts: The Full Investigation
3. How Dream's "Uncut" Manhunts Were Cut

## Description (paste this)

In 2021, Dream uploaded three recordings that he called uncut and unedited. Five years later, a group of people looked at the hunger bar in those videos, and found 46 places where the recording had been cut.
This video explains how that works, what Dream says about it, and what we still don't know. We also checked the evidence ourselves.

CHAPTERS
{C}

WHAT WE CHECKED OURSELVES
• 4,587 of 4,587 published hunger bar readings match Minecraft's own formula. If the time is shifted by a twentieth of a second, none of them match.
• We found the same 46 clock breaks without using anyone's list of cuts.
• 4 billion simulated fair runs of the 2020 pearl trades: the luckiest one got 40 pearls. Dream got 42.
• With a full hunger bar, a single reading fits only one moment in the first 12 hours about 78% of the time. With two readings in a row it is 99.99%.
• In Dream's favor: 54 min 26 s of the third recording has no break at all.
We checked the published readings, not every frame of the original recordings.

PLEASE WATCH THE PEOPLE WHO DID THE WORK
Dart Spark, "Dream's 'UNCUT' Manhunts Are a Lie": {u('WsWNWzSwVUA')}
Dart Spark's raw data: https://dartjs.com/joltcracker/dream
masterwyatt: {u('Q934KcLk9gM')}
scriptline: {u('lBauWJX3aAo')}
reefwon: {u('h1t5c2UGWec')}
Cheeseburger: {u('B3AUMY5IVLo')}
Karl Jobst: {u('Sd5SQ40sCoI')} and {u('G3Yzk-3SZfs')}
Christopher Norton: {u('BAa4u4B2Gjg')}
Internet Anarchist, "The Never-Ending Downfall of Dream": {u('Nc8a3W5crJg')}
Stand-up Maths: {u('8Ko3TdPy0TU')}
Geosquare, the moderators' findings: {u('-MYw9LcLCb4')}
SunnyV2: {u('e7XVFBCM43Q')}
Amanda Todhunter: {u('f_0F8P9N_t8')}
Patches: {u('rWiZqBjyMEA')}

DREAM'S SIDE
The recordings: {u('qvcnEsA2mL8')} · {u('Wt1J9FGGqOU')} · {u('WJw_PtZpnnQ')}
How Minecraft Manhunt is Made: {u('km1IlBAZJH0')}
Face reveal: {u('CtpdMkKvB6U')}
His reply on Reddit, October 10, 2026 (u/dreamistaken)
His statement of May 30, 2021, as quoted by PC Gamer and Happy Mag

DOCUMENTS
Dream Investigation Results, Minecraft Speedrunning Team, December 2020
Critique of Dream Investigation Results, Photoexcitation, December 2020 (commissioned by Dream)
Response to Critique, Minecraft Speedrunning Team, December 2020
jolt-scan project notes: https://github.com/KillerKingSolo/jolt-scan
PC Gamer (also December 1, 2022, on MinecrAvenger’s ban) · Dexerto · Happy Mag · Screen Rant · Wikipedia · Guinness World Records

MUSIC
{mu(0)} by Scott Buckley – released under CC-BY 4.0. www.scottbuckley.com.au
“The Complex” by Kevin MacLeod (incompetech.com)
Licensed under Creative Commons: By Attribution 4.0 https://creativecommons.org/licenses/by/4.0/

Narrated with a synthetic voice. Not an official Minecraft product; not approved by or associated with Mojang or Microsoft.
{webc()}
Charts, game interfaces and the boat jump were rebuilt for this film.
Stills belong to their creators and are shown for commentary and criticism.

## Before you publish

- **Tick "altered or synthetic content"** in YouTube Studio if it asks: the narrator is a synthetic voice.
- **Dream was not contacted.** If you can, email him and add any answer to the description.
- **Second-hand points** (the film says so out loud): the newer recordings scanning clean, scriptline's source-code argument, and Dart Spark's furnace count. We did not re-test those three.
- **One private allegation is mentioned in a single neutral sentence** (denied, not proven). Keep it neutral in the title, tags and comments too.
'''
(OUT/'upload-kit.md').write_text(D);(H/'SOURCES.md').write_text(D);print(C)
