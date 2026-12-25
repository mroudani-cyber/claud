"""The music, cue by cue: it changes when the story changes.  (words in the narration, track, from second, level dB, how it comes in)
in: 'x' crossfade · 'hit' at full level on the cut · 'soft' rises slowly · 'hush' the music thins out to almost nothing.   All SB_ tracks: Scott Buckley, CC BY 4.0"""
CUES=[('Down here','signal-to-noise',0,0,'soft'),('This is the story of Dream','emergent',22,0,'x'),('We downloaded the evidence','emergent',120,1,'x'),('#title0','emergent',152,3,'hit'),
# 1 the mask: light, then bigger and bigger, then a shadow over it
('#hook1','vanguard',22,1,'hit'),('#title1','vanguard',182,2,'hit'),('To understand why','discovery',4,-1,'soft'),('Then, the day after Christmas','catalyst',22,0,'x'),('And it\'s brilliant','catalyst',84,1,'x'),('The numbers stop making sense','discovery',118,2,'x'),('And around him','convergence',62,0,'x'),('But a chase only works','the-vision',62,-1,'x'),
# 2 pearls: curiosity, then the numbers close in
('#hook2','nightfall',10,2,'hit'),('#title2','nightfall',152,2,'hit'),('Before the pearls','tears-in-rain',40,-1,'soft'),('Now, over six','nightfall',12,0,'x'),('Two community members','signal-to-noise',52,-1,'x'),('And after all of that','the-vision',4,0,'x'),('Their last line','the-vision',100,0,'x'),("We didn't want to just",'machina',4,-1,'x'),('Four billion fair','machina',196,1,'x'),('Or look at it','resonance',12,0,'x'),("So that's the case",'intervention',22,-1,'x'),("And even Dream's own",'intervention',150,0,'x'),('A mathematician named','machina',62,-1,'x'),("Dream says he'll accept",'the-long-dark',42,-1,'x'),
# 3 the confession: quiet
('#hook3','i-walk-with-ghosts',92,1,'hit'),('#title3','i-walk-with-ghosts',352,1,'hit'),('May thirtieth','the-long-dark',62,-1,'soft'),('His explanation goes','phase-shift',42,-1,'x'),('Now, you can believe','the-vision',12,-1,'x'),("And about the volunteers",'phase-shift',192,-1,'x'),('So keep score','intervention',92,-1,'x'),
# 4 the boat: a chase that lands, then doubt
('#hook4','simulacra',2,2,'hit'),('#title4','simulacra',142,3,'hit'),('Rewind a few weeks','resonance',12,0,'soft'),("He's up on a tower",'simulacra',52,1,'x'),('People lost their minds','convergence',112,1,'x'),('For four frames','signal-to-noise',2,0,'x'),("He'd already faced",'resonance',72,0,'x'),('And this time','catalyst',62,1,'x'),('For five years, that worked','tears-in-rain',52,-1,'x'),('But those were the edited','emergent',12,0,'x'),
# 5 the clock: something ticking, patience, wonder
('#hook5','machina',2,2,'hit'),('#title5','machina',202,2,'hit'),('This is the strangest','computations',12,-1,'soft'),("Computers can't",'machina',42,-1,'x'),('So what does Minecraft','signal-to-noise',2,0,'x'),('Now, a fair question','computations',102,-1,'x'),('But take two in a row','convergence',62,0,'x'),('They call it jolt','resonance',22,-1,'x'),('Now think about what','intervention',32,-1,'x'),('So they pointed it','emergent',42,1,'x'),("Here's the first recording",'nightfall',122,1,'x'),('Three days before','resonance',92,-1,'x'),
# 6 forty-six: pressure, release, pressure
('#hook6','nightfall',22,2,'hit'),('#title6','nightfall',192,3,'hit'),("Dart Spark's team",'machina',22,0,'soft'),("But we've already seen",'intervention',22,-1,'x'),('All of them','the-vision',62,1,'x'),('Then we ignored','signal-to-noise',222,-1,'x'),('One limit','the-long-dark',82,-1,'x'),('But the most convincing','resonance',42,0,'x'),("That's our control",'resonance',162,0,'x'),("Let's take a walk",'nightfall',12,0,'x'),("Then there's my favourite",'tears-in-rain',52,0,'x'),('Now, to be fair','tears-in-rain',122,-1,'x'),('Now go back to the boat','emergent',62,0,'x'),("The clock can't run",'emergent',142,1,'x'),("And here's the thing about",'simulacra',52,-1,'x'),('A clock can only drop','the-vision',92,0,'x'),("Then there's the oddest",'machina',62,0,'x'),('Since we had all the data','discovery',4,0,'x'),('But the other two','intervention',62,-1,'x'),('So, the total','passage-of-time',62,1,'x'),
# 7 the defence: open, fair, then one word
('#hook7','catalyst',12,2,'hit'),('#title7','catalyst',182,2,'hit'),('Dream answered the same','convergence',12,0,'soft'),('First. He says','tears-in-rain',52,-1,'x'),('Second. The lag','computations',62,-1,'x'),("And there's real support",'convergence',52,0,'x'),('So. Does the screenshot','signal-to-noise',62,0,'x'),('Could a custom mod','intervention',102,-1,'x'),('If that mod exists','resonance',62,-1,'x'),('And then, there','the-vision',2,-3,'x'),('Not trim','passage-of-time',162,1,'soft'),
# 8 what it cannot see: human
('#hook8','i-walk-with-ghosts',62,1,'hit'),('#title8','i-walk-with-ghosts',362,1,'hit'),('Now, the most important','phase-shift',62,-1,'soft'),("So let's build the innocent",'the-long-dark',102,-1,'x'),('It also matters','convergence',22,-1,'x'),("It's been a brutal",'i-walk-with-ghosts',112,-1,'x'),('There is also a separate','decoherence',62,-6,'hush'),("And he's a person",'the-long-dark',322,0,'soft'),
# 9 the score
('#hook9','aphelion',42,2,'hit'),('#title9','aphelion',182,2,'hit'),("So here's where we land",'intervention',92,-1,'soft'),('Were the cuts hidden','emergent',62,0,'x'),('So why does a word','phase-shift',202,0,'x'),("And there's a way",'convergence',92,0,'x'),('But look at the two','passage-of-time',52,0,'x'),("Here's what gets me",'aphelion',22,0,'x'),("But he didn't",'aphelion',122,2,'x'),('Every second','signal-to-noise',2,-2,'x'),('#credits','aphelion',242,2,'soft')]
def names(): return ', '.join(dict.fromkeys('“'+c[1].replace('-',' ').title().replace('To','to').replace('With','with').replace('Of','of').replace('In R','in R')+'”' for c in CUES))
def place(S):
    """where each cue falls: [(time, track, from, dB, how)]"""
    say=[(q['a'],getattr(q['o'],'say',''),q['o']) for q in S];o=[];n=0;t0=0
    M={'#credits':next(q['a'] for q in S if type(q['o']).__name__=='Credits'),'#title0':next(q['a'] for q in S if type(q['o']).__name__=='Title')}
    for i,q in enumerate(S):
        if type(q['o']).__name__=='X':
            k=q['o'].n;M[f'#title{k}']=q['a'];j=i-1
            while j>=0 and getattr(S[j]['o'],'hook',0): j-=1
            M[f'#hook{k}']=S[j+1]['a']
    for w,tr,off,db,how in CUES:
        if w[0]=='#': t=M[w]
        else: L=[a for a,s,_ in say if w.lower() in s.lower() and a>=t0-.01];assert L,('no such words',w);t=L[0]
        assert t>=t0-.01,('out of order',w);t0=t
        if how=='x' and o and (t-o[-1][0]<21 or tr==o[-1][1]): continue        # hold a mood: a new cue only once the last one has had its time
        o.append((t,tr,off,db,how))
    return o
