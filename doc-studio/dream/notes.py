"""captions (srt) + YouTube description, both made from the real timeline"""
import json,re
from film import plan,VO,OUT
from mix import music_names
from pathlib import Path
F,V,M,T=plan();H=Path(__file__).parent
from script import B
f=lambda s:f'{int(s//3600):02d}:{int(s//60)%60:02d}:{int(s%60):02d},{int(s%1*1000):03d}'
# captions: the script's own words (correct spelling), spread over each spoken segment
beats=[b[0] for b in B if b[0]];segs=[p.strip() for b in beats for p in b.split('|')];assert len(segs)==len(V)
o=[];n=0
for (t,k,a,e),x in zip(V,segs):
    w=x.split();L=[];c=[]
    for q in w:
        c.append(q)
        if len(' '.join(c))>62 or (q[-1] in '.?!' and len(' '.join(c))>22): L.append(' '.join(c));c=[]
    if c:
        if L and len(' '.join(c))<14: L[-1]+=' '+' '.join(c)
        else: L.append(' '.join(c))
    tot=sum(map(len,L));p=t
    for l in L: d=(e-a)*len(l)/tot;n+=1;o.append(f'{n}\n{f(p)} --> {f(p+d-.04)}\n{l}\n');p+=d
(OUT/'captions.srt').write_text('\n'.join(o))
ch=[(q['t'],q['s'].x.replace('“','').replace('”','').title().replace('’T','’t').replace('Can’T','Can’t')) for q in F if type(q['s']).__name__=='X']
C='\n'.join(['0:00 Cold open']+[f'{int(t//60)}:{int(t%60):02d} {x}' for t,x in ch]+[f'{int(F[-1]["t"]//60)}:{int(F[-1]["t"]%60):02d} Sources and credits'])
u=lambda i:f'https://www.youtube.com/watch?v={i}'
D=f'''# Upload kit

## Title options
1. Dream Promised "Uncut". The Game Kept a Clock.
2. The 12 Hours Missing From Dream's "Uncut" Videos
3. Dream's Hunger Bar Told On Him

## Description (paste this)

Dream uploaded three recordings he called uncut and unedited. His food bar was keeping time.
This is the case against him, and the case for him, in his own words. We also re-checked the evidence ourselves.

CHAPTERS
{C}

WHAT WE CHECKED OURSELVES
• 4,587 of 4,587 published food-bar readings match Minecraft's own formula. Shift the clock by 1/20 second and none do.
• We found the same 46 clock breaks without using anyone's list of cuts.
• 4 billion simulated fair runs of the 2020 pearl trades: the best got 40. Dream got 42.
• With a full food bar, one twitch fits a single moment in the first 12 hours about 78% of the time. Two in a row: 99.99%.
• In Dream's favour: 54 min 26 s of the third recording has no break at all.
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
PC Gamer · Dexerto · Happy Mag · Screen Rant · Wikipedia · Guinness World Records

MUSIC
“Signal to Noise”, “Emergent”, “Vanguard”, “Discovery”, “Catalyst”, “Convergence”, “The Vision”, “Nightfall”, “Tears in Rain”, “Machina”, “Resonance”, “Intervention”, “The Long Dark”, “I Walk with Ghosts”, “Phase Shift”, “Simulacra”, “Computations”, “Passage of Time”, “Decoherence”, “Aphelion” by Scott Buckley – released under CC-BY 4.0. www.scottbuckley.com.au
“The Complex” by Kevin MacLeod (incompetech.com)
Licensed under Creative Commons: By Attribution 4.0 https://creativecommons.org/licenses/by/4.0/

Narrated with a synthetic voice. Not an official Minecraft product; not approved by or associated with Mojang or Microsoft.
Stills belong to their creators and are shown for commentary and criticism.

## Before you publish

- **Tick "altered or synthetic content"** in YouTube Studio if it asks: the narrator is a synthetic voice.
- **Dream was not contacted.** If you can, email him and add any answer to the description.
- **Second-hand points** (the film says so out loud): the newer recordings scanning clean, scriptline's source-code argument, and Dart Spark's furnace count. We did not re-test those three.
- **One private allegation is mentioned in a single neutral sentence** (denied, not proven). Keep it neutral in the title, tags and comments too.
- Thumbnail B is the recommended one. Use YouTube's "Test & compare" with A and C.
'''
(OUT/'upload-kit.md').write_text(D);(H/'SOURCES.md').write_text(D);print(C)
