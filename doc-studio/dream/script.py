"""The film. Each beat = (narration, [shots]). '|' in the narration moves to the next shot on that exact word.
Every factual line is sourced in SOURCES.md. Shots are built in shots.py."""
from shots import *
W=Wall
B=[]
def b(t,*s): B.append((t,list(s)))
def ch(n,title,mus,hook='',*s):
    """every part opens like a film of its own: a few hard lines over close shots, a breath, then the title"""
    if hook: B.append((hook,list(s),mus,'hook'))
    B.append(('',[X(n,title)],mus))

# ───────────── COLD OPEN
B.append(('',[Black()],'open'))
b("In April of 2021, one of the biggest Minecraft creators on earth uploaded a recording, two hours and thirteen minutes long. | And in the title, he made a one-word promise. | Uncut.",
  S('qvcnEsA2mL8_1','in'),S('qvcnEsA2mL8_2','left'),T('UNCUT','April 24, 2021',style='slam'))
b("Twelve million people pressed play. | No edits. No tricks. Just proof, finally, that he really was that good.",
  N(12045021,'views on the “UNCUT” upload'),S('LNsxw4VRTgQ_default','in'))
b("But there was something on the screen that nobody noticed. | Not the player. Not the hunters. | Down here. In the food bar. It was shaking. | And it turns out, that shake is a clock.",
  S('qvcnEsA2mL8_1','hud'),S('qvcnEsA2mL8_3','hud'),HUD('wide'),HUD('clock'))
b("Five years later, a few people learned how to read it. | And according to that clock, more than twelve hours went by that the videos never show.",
  HUD('decode'),CLOCK('all'))
b("This is the story of Dream. | The run that was too lucky. | The confession nobody expected. | And the recording that told on itself.",
  S('CtpdMkKvB6U_default','in'),D('report',22,'This is about 1 in 7.5 trillion'),P('pcg_admit','title'),CLOCK('5h'))
b("It's also an argument. So we're going to have one. | The case against him, and the case for him, in his own words. | And then we did something we hadn't planned to do. | We downloaded the evidence, and checked it ourselves.",
  V('THE CASE','THE DEFENCE'),R('full'),P('jolt5h','chart'),MATCH())
B.append(('',[Title()],'title'))

# ───────────── 1
ch(1,'THE MASK','rise',
  "No face. | No name. | Just a smile. | And in a single year, twelve million people followed him.",
  S('km1IlBAZJH0_2','in'),S('WJw_PtZpnnQ_2','left'),S('CtpdMkKvB6U_default','in'),S('Wt1J9FGGqOU_1','right'))
b("To understand why any of this matters, you have to remember how fast it happened. | In July of 2019, a channel called Dream starts uploading regularly. No face. No real name. | Just a white blob with a smile.",
  W('dream'),P('yt_channel','top'),P('yt_channel','avatar'))
b("His first big trick is a clever one. PewDiePie is playing Minecraft, and he won't share his world. | So Dream reverse-engineers it, and works out the secret number that generates the whole map. The seed. | Remember that word. Seeds come back.",
  Y('JULY 2019','He cracks the seed of PewDiePie’s world'),SEED(),T('SEEDS','come back later'))
b("Then, the day after Christmas, he posts the format that changes everything. | One player tries to beat the game. His friends try to kill him first. | One life. No second chances. | He calls it Manhunt.",
  Y('DECEMBER 26, 2019','The first Manhunt goes up'),S('WJw_PtZpnnQ_1','right'),S('Wt1J9FGGqOU_2','in'),P('wp_manhunt','title'))
b("And it's brilliant. It really is. It's a chase movie, where the hero is always one block from dying. | He gets cornered on a cliff, he jumps, | and somehow, more often than not, he lands it.",
  S('WJw_PtZpnnQ_2','in'),S('WJw_PtZpnnQ_3','down'),S('Wt1J9FGGqOU_3','in'))
b("The numbers stop making sense. | In twenty twenty alone, he gains around twelve million subscribers. | YouTube names him its number one breakout creator. | Guinness gives one of his videos the record for the most watched Minecraft gameplay on the site. A hundred and thirteen million views.",
  GROW(),N(12000000,'new subscribers, January to November 2020'),T('No. 1','YouTube Breakout Creator, United States, 2020'),P('gwr','title'))
b("And around him, he builds a world. The Dream SMP. A private server where his friends improvise a kind of live soap opera. | In a single month, more than a million people tune in. | There are songs. There's a burger. There's a Billboard chart position, later on. | All of it, resting on one thing. That this kid is unbelievably good at Minecraft.",
  S('f_0F8P9N_t8_default','in'),N(1000000,'viewers across Dream SMP streams, January 2021'),LINE([('FEB 2021','“Roadtrip”'),('APR 2021','the Dream Burger'),('SEP 2023','EP hits the Billboard 200')]),S('km1IlBAZJH0_2','in'))
b("But a chase only works if the danger is real. That's the deal. | The viewer gives you their attention, | and you give them the truth about what they're watching.",
  S('km1IlBAZJH0_3','in'),S('Wt1J9FGGqOU_1','left'),T('THE DEAL','attention, in exchange for the truth'))
b("And in October of twenty twenty, one viewer looks at the screen, | and starts to count.",
  Y('OCTOBER 2020','Someone starts counting'),BARTER('one'))

# ───────────── 2
ch(2,'FORTY-TWO PEARLS','tension',
  "Six livestreams. | Forty-two pearls. | And two viewers, | who started counting.",
  S('Wt1J9FGGqOU_2','in'),N(42,'successful pearl trades'),D('report',3,'The data were originally reported'),D('report',1,'Dream Investigation Results'))
b("Before the pearls, thirty seconds on speedrunning. | The goal is to beat Minecraft as fast as possible, and to do that you need two things. | Ender pearls, and blaze rods. | You can't buy them. You can't aim for them. You have to get lucky.",
  D('report',3,'Speedrunning is a hobby'),ITEMS('goal'),ITEMS('two'),T('LUCK','is the whole game'))
b("To get a pearl, you throw gold at a creature called a piglin, and it throws back something random. | Out of four hundred and twenty-three chances, twenty are pearls. | A little under five percent.",
  BARTER('explain'),ODDS(20,423,'ender pearls per piglin trade'),N(4.73,'chance of pearls, per trade',fmt='{:.2f}%'))
b("Blaze rods are simpler. | You kill the monster, and it's a coin flip.",ITEMS('blaze'),T('50 / 50','blaze rod drop rate'))
b("Now, over six livestreams, Dream makes two hundred and sixty-two trades. | An average player walks away with about twelve successful ones. | Dream gets forty-two.",
  BARTER('many'),BARS('exp'),BARS('pearl'))
b("Then the coin flips. Three hundred and five blazes. You'd expect a hundred and fifty-three rods. | He gets two hundred and eleven.",BARS('rodexp'),BARS('rod'))
b("Two community members, posting as MinecrAvenger and danhem nine, put the numbers together. | And the volunteers who run the leaderboards spend two months trying to explain them.",
  D('report',3,'The data were originally reported'),D('report',2,'Contents'))
b("On December eleventh, they publish twenty-nine pages. | And here's the part people forget. They bent over backwards for him. | They corrected for the streams he didn't get lucky on. For every other runner it might have been. For the chance that they were just hunting for a pattern. | Every correction made him look better.",
  D('report',1,'Dream Investigation Results'),D('report',4,'these corrections inherently skew the analysis'),D('report',10,'Addressing Bias'),D('report',21,'extremely biased in'))
b("And after all of that, the odds that anyone in the community would ever get this lucky | came out at one in seven point five trillion.",
  D('report',22,'loose (i.e., almost certainly'),N(7500000000000,'one in…'))
b("Their last line isn't really about math. | The only sensible conclusion, they write, is that Dream's game was modified.",
  D('report',23,'unfathomably small'),D('report',23,'The only sensible conclusion that can be drawn'))
b("We didn't want to just take their word for it. The raw data is in the back of the report. Every trade, run by run. | So we typed it in, and recalculated the pearls from zero. | One in a hundred and seventy-nine billion. They got a hundred and seventy-seven. | Rounding.",
  D('report',24,'Raw Data'),CODE('odds'),N(179000000000,'one in… (our recalculation, pearls only)'),V('177 billion','179 billion',sub=('the moderators','our recalculation')))
b("Then we did it the dumb way. | We built a fair piglin, and let it play out Dream's exact two hundred and sixty-two trades. | Four billion times.",
  T('THE DUMB WAY','brute force'),BARTER('fair'),N(4000000000,'simulated Dreams'))
b("Four billion fair Dreams. | The luckiest one got forty. | Not one of them reached forty-two.",HIST('build'),HIST('best'),HIST('gap'))
b("Or look at it another way. Forget luck, and ask what the game was actually doing. | The pearl rate is supposed to be under five percent. On those streams, it was sixteen. | Blaze rods should be fifty percent. His came in at sixty-nine. | Those don't look like good days. They look like settings.",
  BARTER('one'),V('4.7%','16%',sub=('what the game should do','what it did for Dream')),V('50%','69%',sub=('fair blaze rods','his blaze rods')),T('SETTINGS','not luck'))
b("So that's the case. Now the defence. | Dream says he has no reason to cheat, and no motive to risk it all for a fifth-place time. | And two days before Christmas, he releases a video, and something nobody expected. | A paper of his own.",
  V('THE CASE','THE DEFENCE',win=1),Q('Dream’s position, October 2020','He had no reason to cheat, and the data was cherry-picked.','paraphrase, via Wikipedia','D'),Y('DECEMBER 23, 2020','Dream answers'),D('critique',1,'Commissioned by Dream'))
b("Nineteen pages, commissioned by Dream, by an author who stays anonymous. Dream describes them as an astrophysicist. | And it makes one point worth taking seriously. | It says that if you count all eleven of his streams, and not just the lucky six, the results are consistent with random chance.",
  D('critique',2,'Who wrote this document'),T('ONE FAIR POINT',''),D('critique',1,'then the low probability events are consistent with'))
b("It's a good argument. Until you think about it for ten seconds. | Nobody accused him of cheating on the first five streams. | It's like being caught speeding, | and asking the police to average in the time you were parked.",
  V('5 STREAMS','6 STREAMS',sub=('nobody accused these','everybody meant these')),STREAMS(),T('CAUGHT SPEEDING',''),T('BUT I WAS PARKED EARLIER',''))
b("And even Dream's own expert, once you look at the six streams in question, | lands on one in ten million. | The moderators replied with one of the coldest sentences ever written about a video game. | Even if his number was right, it would still mean a ninety-nine point nine nine nine nine nine percent chance that he cheated.",
  D('critique',1,'The odds are about 1 in'),N(10000000,'one in… (Dream’s own report)'),D('rebuttal',1,'Response to Critique'),D('rebuttal',5,'99.99999% chance'))
b("A mathematician named Matt Parker made a forty-minute video about it. | He came out at one in twenty sextillion. | That's a two, with twenty-two zeros.",
  S('8Ko3TdPy0TU_1','in'),N(2e22,'one in… (Stand-up Maths)'),S('8Ko3TdPy0TU_default','in'))
b("Dream claimed that some of the moderators were threatening to quit over it. | Geosquare, the one who presented the findings, answered in public. All moderators voted unanimously, and no one is threatening to leave.",
  T('CLICKBAIT','what Dream called the investigation, via Wikipedia'),Q('Geosquare, moderator','All moderators voted unanimously in our decision and no one is threatening to leave in protest.','December 2020, via Wikipedia','P'))
b("Dream says he'll accept the decision. He does not say he cheated. | He'd already called their investigation clickbait. | And his fans vastly outnumber a handful of volunteers.",
  T('ACCEPTED.','not admitted'),W('verdict'),T('VOLUNTEERS','that’s who they were'))
b("And that could have been the end of it. | Except, about two months later, Dream finds out something. | And he keeps it to himself.",S('G3Yzk-3SZfs_1','in'),Y('FEBRUARY 2021','He finds out'),Black('…'))

# ───────────── 3
ch(3,'“ABOUT SPEEDRUNNING”','sad',
  "For five months, he said the numbers were wrong. | Then one day, he posted a link. | No video. No music. | Just a page of plain text.",
  D('report',1,'Dream Investigation Results'),S('WJw_PtZpnnQ_3','left'),S('km1IlBAZJH0_3','right'),P('pastebin','title'))
b("May thirtieth, twenty twenty-one. | Dream posts two words. About speedrunning. And a link to a page of plain text. | The page gets reported, and pulled down, and he deletes the tweet. | But people had already read it.",
  Y('MAY 30, 2021',''),TW('About speedrunning'),P('pastebin','title'),P('pcg_admit','title'))
b("He had been using a disallowed modification. For about six of his livestreams. | The exact six.",
  Q('Dream','I ended up finding out that I had actually been using a disallowed modification during ~6 of my live streams on Twitch.','statement of May 30, 2021, quoted by Happy Mag','P'),STREAMS())
b("His explanation goes like this. For his challenge videos, he used a mod that raised the drop rates, so viewers didn't have to watch him farm. | A developer had added the same boost to the mod on Dream's own computer. | And Dream says he had no idea it was running.",
  Q('Dream','He had added the same improvements from our challenge servers to the client side mod.','quoted by PC Gamer, June 1, 2021','D'),FOLDER(),T('HE DIDN’T KNOW','his position, then and now'))
b("Now, you can believe that. Plenty of people do. | But notice when he says he found out. February. He took down his response video, | and he told almost nobody, for months.",
  V('ACCIDENT','INTENT',sub=('his account','never proven')),LINE([('DEC 11','the report'),('DEC 23','he denies it'),('FEB','he finds out'),('MAY 30','he tells us')]),T('MONTHS',''))
b("In his words, it would be a story he'd tell in a few years, when no one really cared.",
  Q('Dream','It would be a story I would tell in a few years when no one really cared.','quoted by PC Gamer, June 1, 2021','P'))
b("And about the volunteers he'd called biased, he wrote this. | I felt really terrible for the mods, because I dragged them through the mud, even though they were mostly right.",
  S('gMYw9LcLCb4_1','in'),Q('Dream','I felt really terrible for the mods because I dragged them through the mud even though they were mostly right.','quoted by Happy Mag, June 3, 2021','D'))
b("That's a real apology. Credit where it's due. | Geosquare, the moderator who'd presented the case against him, said they were cool again. | Two years later, in a long response video, Dream said he was still fully responsible for how he'd behaved.",
  T('CREDIT WHERE IT’S DUE',''),S('gMYw9LcLCb4_default','in'),Q('Dream','I’m still fully responsible for my behavior towards the moderators, regardless of my intentions.','December 2023, quoted by Dexerto','D'))
b("So keep score. | The charge was that the game was modified. That's now admitted. | What's left is whether he knew. And that has never been proven. | But something else had changed. | People had stopped taking his word for it.",
  SCORE(1),SCORE(2),SCORE(3),S('e7XVFBCM43Q_default','in'),T('HIS WORD','was no longer enough'))

# ───────────── 4
ch(4,'THE BOAT','chase',
  "Five hunters. | One tower. | Nowhere left to run. | So he jumps.",
  S('qvcnEsA2mL8_1','right'),S('qvcnEsA2mL8_3','in'),S('Wt1J9FGGqOU_3','left'),FALL('jump'))
b("Rewind a few weeks, to April. The confession hasn't happened yet. | Dream uploads the video a lot of people still call his best. One runner, five hunters. | And about a quarter of an hour in, he's out of road.",
  Y('APRIL 23, 2021','Minecraft Speedrunner VS 5 Hunters'),P('yt_videos','grid'),S('qvcnEsA2mL8_3','in'))
b("He's up on a tower. The hunters are closing in. | So he jumps. | And in the middle of the fall, he crafts a boat, and lands in it. | Zero damage.",
  FALL('tower'),FALL('jump'),FALL('craft'),FALL('land'))
b("People lost their minds. They called it the boat clutch. | And almost straight away, somebody noticed the hotbar.",T('THE BOAT CLUTCH',''),FALL('hotbar'))
b("For four frames, the boat is already in his hand. Before he's taken it out of the crafting table. | In Minecraft that shouldn't be possible. It's the same slot, drawn in two places. | Dream's answer was short.",
  FRAMES(),FALL('hotbar'),Q('Dream','Just minecraft being confused like it always is.','Reddit reply, as linked by Dart Spark','D'))
b("He'd already faced a wave of this. In February he went live, in front of about a quarter of a million people, | and took the fakery claims apart one at a time. | Some of the accusations were bad. He was right about those.",
  N(250000,'peak live viewers, February 2021'),S('3y7FBN-NuAc_default','in'),S('3y7FBN-NuAc_3','in'))
b("And this time, he had something better than an argument. | He had the recording. | The very next day, on his second channel, he uploaded the whole session. | Two hours, thirteen minutes, and twelve seconds. Uncut.",
  T('PROOF',''),S('qvcnEsA2mL8_1','in'),Y('APRIL 24, 2021','UNCUT Minecraft Manhunt VS 5 Hunters'),N(7992,'the full recording',fmt='clock'))
b("Two more were posted under the word unedited. | Together, that's close to seven hours of video, | all of it saying the same thing. | See for yourself.",
  W('uncut'),N(25185,'the three recordings, end to end',fmt='clock'),S('Wt1J9FGGqOU_1','in'),T('SEE FOR YOURSELF',''))
b("For five years, that worked. | In January of twenty twenty-six, he even made a video explaining how Manhunts are built. | The maps are scouted in advance by somebody else. And if the hunters kill him too early, that attempt doesn't count. They get a cash prize, and everyone starts again.",
  LINE([('2021','uncut'),('2022','113M views'),('2023','“The Truth”'),('2026','“How Manhunt is Made”')]),S('km1IlBAZJH0_default','in'),P('dex_pay','title'))
b("That's honest. It's also a hint. The version you see is never the first try. | He'd told WIRED something similar. That if he'd already done a trick once, he might use the sound from the first time.",
  Q('Dream','If the hunters kill the runner at any point before the video would be a good video, like right off spawn, they get a cash prize of an undisclosed amount.','January 2026, quoted by Dexerto','D'),Q('Dream','If we’re recording and I’ve already done a trick or something, I have the audio recording from when I did that trick the first time. And so that will be in the video.','WIRED, 2023, as captioned by Patches','P'))
b("But those were the edited videos. Everyone knows they're edited. | The uncut ones were supposed to be different. | And in October of twenty twenty-six, somebody finally read the clock.",
  S('km1IlBAZJH0_1','in'),S('qvcnEsA2mL8_2','in'),HUD('clock'))

# ───────────── 5
ch(5,'THE CLOCK','mystery',
  "Ten little drumsticks. | Twenty times a second. | For five years, it was on the screen the whole time. | And almost nobody thought to read it.",
  S('qvcnEsA2mL8_2','hud'),S('LNsxw4VRTgQ_1','left'),S('LNsxw4VRTgQ_3','right'),S('LNsxw4VRTgQ_2','in'))
b("This is the strangest piece of detective work I've ever seen in a video game. So let's take it slowly. | When you're hungry in Minecraft, your food bar jitters. Ten little drumsticks, twitching up and down. | It looks random. | It isn't.",
  HUD('wide'),HUD('jitter'),HUD('macro'),T('IT ISN’T.',''))
b("Computers can't really do random. They fake it. You give them a starting number, and they give you a list that looks like chaos. | But give them the same starting number, and you get the same chaos. | Every time.",
  SEED(),HUD('repeat'),HUD('repeat'))
b("So what does Minecraft use as the starting number for the food bar? | The tick counter. | That's how long the game has been open. It goes up twenty times a second, from the moment you launch it, and it never stops.",
  CODE('jolt'),HUD('ticks'),HUD('ticks'))
b("Which means every twitch is a timestamp. | If you can see which way ten drumsticks moved, | you can work out how long that game had been running. To within a twentieth of a second.",
  HUD('decode'),HUD('macro'),HUD('decode'))
b("Now, a fair question. Couldn't two different moments make the same twitch? | Yes. Sometimes. So we tested it. We listed every possible twitch in the first twelve hours of a game, with a full food bar. | Fourteen thousand of them. | Take one twitch on its own, and about seventy-eight percent of the time, it only fits one moment. That's good. It's not proof.",
  HUD('jitter'),CODE('uniq'),N(14164,'possible twitches in the first 12 hours, full food bar'),N(78,'of single twitches fit only one moment (our calculation)',fmt='{:.0f}%'))
b("But take two in a row, | and it's ninety-nine point nine nine percent. | It's a combination lock. One digit narrows it down. Two of them, and the door opens. | And in these videos, there isn't a pair. There are thousands.",
  HUD('repeat'),N(99.99,'of back-to-back pairs fit only one moment (our calculation)',fmt='{:.2f}%'),HUD('decode'),T('THOUSANDS','of readings, one after another'))
b("They call it jolt cracking. A developer known as Dart Spark, a programmer named Fanda, and a group of volunteers built the tools. | And they weren't even the first. According to Dart, the speedrun investigators had found it years earlier, and kept it private.",
  S('WsWNWzSwVUA_1','in'),S('WsWNWzSwVUA_default','in'))
b("Now think about what an uncut video should look like. | If the recording runs for ten seconds, the game clock runs for ten seconds. | Put one on each axis, and you get a perfectly straight line. | Cut something out, and the line jumps.",
  CLOCK('ideal0'),CLOCK('ideal1'),CLOCK('ideal2'),CLOCK('idealcut'))
b("So they pointed it at Dream's food bar. | On the ninth of October, they published what came out. | An hour and forty-two minutes. And nearly ten million people have watched it.",
  HUD('macro'),P('yt_mw','sidebar'),N(9944265,'views in about eleven weeks'))
b("Here's the first recording. | It should be one line.",CLOCK('5hempty'),CLOCK('5h'))
b("Three days before that, a different investigator, masterwyatt, had come at it from the other side. | He says he spent a year tracking down the seed of every Manhunt, and comparing the real maps with the footage. | Remember seeds? The trick that launched Dream's channel | had just been turned around, and pointed at Dream.",
  Y('OCTOBER 6, 2026','masterwyatt publishes'),P('yt_mw','title'),S('Q934KcLk9gM_default','in'),SEED())

# ───────────── 6
ch(6,'FORTY-SIX','clock',
  "Three recordings. | Nearly seven hours. | All of them called uncut, or unedited. | So we counted the cuts.",
  S('qvcnEsA2mL8_1','in'),S('WJw_PtZpnnQ_1','left'),S('LNsxw4VRTgQ_default','right'),P('jolt5h','chart'))
b("Dart Spark's team counted the jumps. | Fourteen in the first recording. | Twenty-one in the second. | Eleven in the third. | Forty-six, in videos called uncut and unedited.",
  P('jolt','list'),CLOCK('5h'),CLOCK('5hfr'),CLOCK('4hf'),T('46','jumps',style='slam'))
b("But we've already seen in this story what happens when people argue about math they haven't checked. | They publish their raw data. Every single twitch. | So we downloaded it, and wrote our own version of Minecraft's food bar from scratch.",
  W('verdict'),P('jolt5h','top'),CODE('jolt'))
b("Four thousand, five hundred and eighty-seven readings. | If they'd made them up, or got the clock wrong, the patterns wouldn't fit. | So how many matched?",
  N(4587,'published readings'),MATCH(),T('HOW MANY?',''))
b("All of them. | Four thousand five hundred and eighty-seven out of four thousand five hundred and eighty-seven. | Then we moved the clock by one tick. A twentieth of a second. | And the matches dropped to zero.",
  MATCH(done=1),N(4587,'exact matches, out of 4,587'),MATCH(ctl=1),T('0','matches when the clock is wrong by 1/20 s',style='slam'))
b("Then we ignored their list of cuts completely, and just looked for places where the clock breaks. | We found forty-six. | The same forty-six.",
  CLOCK('5hfr'),CLOCK('all'),T('46','the same 46',style='slam'))
b("One limit, and we're going to be straight about it. We checked their numbers. We did not re-read every pixel of seven hours of video. | But other people have built separate scanners, and the recordings are still public. Anyone can do it.",
  T('WHAT WE DIDN’T CHECK','the original pixels, frame by frame'),S('B3AUMY5IVLo_2','in'))
b("You might've heard there was a bug in the code. There was a real one reported. A rare case where the random number has to be rolled again. | So we ran the numbers both ways. | It doesn't change a single reading.",
  S('B3AUMY5IVLo_default','in'),CODE('jolt'),T('0 OF 4,587','readings change'))
b("But the most convincing thing in here is a break that Dream actually told us about. | In the third recording, the server crashes. A caption on screen says they took a food break, because George had cup noodles. | And right there, at one hour and forty-five minutes, the clock jumps. | An hour and fifty-two minutes.",
  CLOCK('4hf'),S('WJw_PtZpnnQ_1','in'),CLOCK('crash'),N(6724,'missing, at the break he disclosed',fmt='clock'))
b("That's our control. The one cut he admits to is exactly where the clock says it is. | So the clock works. | Which leaves forty-five.",CLOCK('crash'),T('THE CLOCK WORKS',''),T('45','to go',style='slam'))
b("And look at how they're hidden. | By the team's own notes, about thirty of them land on the moment that Dream opens or closes a menu. | Roughly another dozen are covered by a stutter, that looks like lag. | Apart from that food break, not one is announced as a cut.",
  CLOCK('5hfr'),MENU(),LAG(),T('NOT ANNOUNCED','apart from that food break'))
b("Let's take a walk through some of them. | Recording one. A caption says Dream went full screen. The clock says thirty-nine minutes went by. | Recording two. He takes the same six iron ingots out of the same furnace, twice. For years people assumed that was a glitch in the game. | The clock jumps thirty-seven minutes, right there.",
  T('A SHORT TOUR',''),CLOCK('full'),S('Wt1J9FGGqOU_1','in'),CLOCK('iron'))
b("Then there's my favourite. | An hour and twenty minutes into the second one, GeorgeNotFound is messing around, and he begs Dream to leave it out. | Dream says, we're doing an uncut, right? I'm pretty sure. | And George says, just edit that bit out. The first uncut, with one cut in it. | They laugh. Dream closes his inventory. | And the clock jumps, three minutes and fifteen seconds.",
  T('1:20:02','recording two'),S('Wt1J9FGGqOU_1','in'),Q('Dream','We’re doing an uncut, right? I’m pretty sure.','exchange as transcribed in Dart Spark’s notes','D'),Q('GeorgeNotFound','Just edit that bit out. The first uncut with one cut in it.','exchange as transcribed in Dart Spark’s notes','P'),MENU(),CLOCK('george'))
b("Now, to be fair, that one might be the most innocent cut in the whole thing. A friend asked for a favour. | But that joke has been sitting in plain sight for almost five years. | The first uncut, with one cut in it. | By the clock's count, it was the fourteenth in that recording.",
  T('THE INNOCENT ONE?',''),S('Wt1J9FGGqOU_3','in'),T('ONE CUT?',''),CLOCK('5hfr'))
b("Now go back to the boat. | We can see the clock on both sides of it. | Between those two readings, the video moves forward fifty-eight seconds. So the clock should gain fifty-eight. | Instead, it loses fifty-two.",
  FALL('craft'),CLOCK('boat'),CLOCK('boat'),V('+58 s','−52 s',sub=('the video','the game clock')))
b("The clock can't run backwards. Not inside one session. | So the footage before the famous jump, and the footage after it, don't come from one continuous take. | And it's not only the food bar. By their count, a furnace on that tower finished an ingot about nine seconds too early.",
  T('CLOCKS DON’T RUN BACKWARDS',''),FALL('jump'),S('h1t5c2UGWec_2','in'))
b("And here's the thing about that. It isn't the only famous escape with a restart in front of it. | In the third recording, Dream gets knocked off a tower by Sapnap, and saves himself with a ladder, at the very last second. | It's another one of those moments. People still clip it. | And about a minute before it, the game clock drops by fifty-eight minutes.",
  T('NOT THE ONLY ONE',''),S('WJw_PtZpnnQ_2','down'),S('WJw_PtZpnnQ_1','in'),CLOCK('ladder'))
b("A clock can only drop like that for one reason. The game was closed, and opened again. | Two famous escapes. Two restarts. Both just before the big moment. | It doesn't prove either jump took more than one try. | It does mean that what you watched wasn't one unbroken take.",
  T('CLOSED.','and opened again'),V('THE BOAT','THE LADDER',sub=('clock drops, then the clutch','clock drops, then the clutch')),T('NOT PROOF','of a second try'),T('PROOF','that it wasn’t one take'))
b("Then there's the oddest reading in the whole set. | At one hour and nineteen minutes, the clock leaps forward by more than an hour and a half. For a moment. And then it comes back. | Dart Spark thinks it's a patch. A few seconds filmed much later, and dropped in to cover a mistake.",
  CLOCK('patch0'),CLOCK('patch'),S('WsWNWzSwVUA_3','in'))
b("A bathroom break can't do that. Time doesn't visit the future, and return. | But careful. That one hangs on a single reading. A strange one. So we'd call it a lead, and not a verdict. | We'd rather lose a good line than give you a bad fact.",
  T('A LEAD,','not a verdict'),CLOCK('patch'),V('46 jumps','1 reading',sub=('solid','thin')))
b("Since we had all the data, we also looked for the opposite. Something in his favour. | What's the longest stretch, in all seven hours, with no break in it at all? | It's in the third recording. Fifty-four minutes, and twenty-six seconds. Perfectly clean. | So nobody can say that it's all stitched together. A lot of what you saw really did happen, exactly the way you saw it.",
  T('THE OPPOSITE QUESTION',''),CLOCK('4hf'),CLOCK('long'),S('WJw_PtZpnnQ_3','in'))
b("But the other two never get past half an hour. | And across all three, there's a break about every nine minutes, on average. | That's roughly once per phone call. In a video called uncut.",
  CLOCK('5hfr'),N(9,'minutes between breaks, on average',fmt='{:.0f}'),T('UNCUT',style='slam'))
b("So, the total. Add up only the forward jumps. Take out that odd one. Take out the food break he disclosed. | You're left with more than twelve hours on the game clock, that never made it into seven hours of uncut video. | Some of that is surely people eating dinner. | The question is, what's the rest?",
  CLOCK('all'),V('7 h','12+ h',sub=('what you were shown','what the clock says is missing')),S('Wt1J9FGGqOU_1','in'),T('WHAT’S THE REST?',''))

# ───────────── 7
ch(7,'THE DEFENCE','defence',
  "He answered the same day. | He had an explanation. | And near the end of it, | one word that changed the argument.",
  S('Wt1J9FGGqOU_1','in'),R('full'),S('qvcnEsA2mL8_3','right'),R('scroll'))
b("Dream answered the same day. On Reddit, before bed. | And because the whole point of this film is to argue it fairly, we're going to go through all of it. | This is his real comment. His real words.",
  Y('OCTOBER 10, 2026','He replies'),V('THE CASE','THE DEFENCE',win=1),R('full'))
b("First. He says he has a mod that takes screenshots when he triggers it, to mark moments for editing. | It hides the interface to get a clean picture. So the fog flickers, the text vanishes, and items jump. | It's usually set to go off as he closes his inventory. | Which would explain why that's where everything happens.",
  R('mod'),R('clear'),R('queue'),MENU())
b("And he brings up the George moment himself. He says it makes a ton of sense when you pay attention to when these happen. | Like, right after George says to cut something out of the video. | In his telling, that's not a cut. That's him pressing a button, to remember where to cut later. | It's a clever answer. And it fits that moment well. It just doesn't explain where three minutes and fifteen seconds went.",
  R('sense'),R('george'),MENU(),CLOCK('george'))
b("Second. The lag. He says the mod was badly written, and it froze the game while it saved the picture. | Sometimes, he'd cut the freeze out.",R('lag'),R('lag2'))
b("Third. He says yes, there are some genuine cuts. Bathroom breaks. A server crash. Somebody's mum calling. | And that the videos were meant to be the full runs. | Not literally a raw file.",
  R('genuine'),R('full runs'),T('“NOT LITERALLY A RAW FILE”','Dream, October 10, 2026'))
b("And there's real support for some of it. | The description on the twenty twenty upload mentions phones, and snacks, and bathroom breaks. | It even marks the timestamp of the pause. That's not how you'd behave if you were hiding everything.",
  T('IN HIS FAVOUR',''),S('WJw_PtZpnnQ_2','in'),CLOCK('crash'))
b("He also caught a mistake. He told the team that one of their cuts was in the wrong place. He was right. They went back, looked closer, and moved it. | The cut stayed on the list. But he was right.",
  S('h1t5c2UGWec_default','in'),T('FAIR HIT','one cut was marked in the wrong spot'))
b("So. Does the screenshot explanation hold up? | Here's our problem with it. | A freeze can make the clock fall behind. Or it can make a stutter. | What it can't easily do is add thirty-nine minutes. | Or thirty-one. Or an hour and three.",
  V('THE CLAIM','THE TEST'),LAG(),CLOCK('ideal2'),CLOCK('5hj'),CLOCK('5hfrj'))
b("Could a custom mod scramble that number on purpose? In theory, yes. A mod can do whatever its author writes. | But look at what happens after every jump. The clock doesn't stay scrambled. It carries on, perfectly, at twenty ticks a second. | The way it would if time had simply passed.",
  CODE('jolt'),CLOCK('zoom'),CLOCK('zoom'))
b("There's another test, too. That break with the cup noodles. | If the mod was scrambling the clock, the clock would be useless everywhere. | But on the one occasion we can check it against something Dream told us himself, | it's right.",
  CLOCK('crash'),HUD('ticks'),T('ONE WAY TO CHECK',''),T('IT’S RIGHT.',''))
b("If that mod exists, showing it would settle a lot of this in an afternoon. | As far as we could find, nobody outside his team has been shown it. | Another creator, scriptline, went through the game's source code, and argued the explanation doesn't fit.",
  T('SHOW THE MOD','an afternoon’s work'),T('…',''),S('lBauWJX3aAo_1','in'))
b("And then, there's this line. It's near the end of the comment. You could scroll right past it. | He's explaining that breaks just get cut out, if there's an easy way to do it without it being suspicious. And he adds | the same way I disguise cuts in the main video.",
  R('scroll'),R('suspicious'),R('disguise'))
b("Disguise. | Not trim. Not tidy up. | That's his word, for his own videos, in his own reply. | And it's the closest thing to an answer that anybody has ever got.",
  T('DISGUISE',style='slam',sub=''),T('not “trim”','not “tidy up”'),R('disguise'),S('CtpdMkKvB6U_3','in'))

# ───────────── 8
ch(8,'WHAT A CLOCK CAN’T SEE','sad',
  "A clock can tell you when. | It can't tell you why. | So before anyone decides, | here is everything we can't prove.",
  S('qvcnEsA2mL8_2','hud'),S('LNsxw4VRTgQ_3','left'),S('WJw_PtZpnnQ_2','right'),S('Wt1J9FGGqOU_2','in'))
b("Now, the most important part. What does this not prove? | It does not prove that Manhunt is scripted. | It doesn't prove the hunters were in on it. | It doesn't show us a single second of what was left out.",
  T('WHAT THIS DOESN’T PROVE',''),S('km1IlBAZJH0_2','in'),S('LNsxw4VRTgQ_1','in'),Black('?'))
b("One of the public scanners says it best. | A jump in the chart is evidence to check by eye. Not proof by itself. | And that the clock in a modded game is honest too. It tells you when. It can't tell you why.",
  T('READ THE SMALL PRINT',''),Q('jolt-scan, project disclaimer','A jump in the chart is evidence to check by eye, not proof by itself.','github.com/KillerKingSolo/jolt-scan','D'),V('WHEN','WHY',sub=('the clock knows','only they know')))
b("So let's build the innocent version. As strong as we can make it. | Six people, playing for hours. Somebody's hungry. Somebody's mum calls. The server falls over. | The game gets restarted, because Minecraft with that many mods crashes. And an editor tidies up the gaps, so that nobody has to watch a chat screen for half an hour. | Every single jump on that chart could have a boring reason behind it.",
  T('THE INNOCENT VERSION',''),S('km1IlBAZJH0_3','in'),LAG(),CLOCK('all'))
b("We can't rule that out. Nobody can. Not from a food bar. | But in that version, there's still one thing left over. | The boring version is easy to say. You put it in the description. You put it in the title. Extended cut. Breaks removed. | And for five years, nobody did.",
  T('WE CAN’T RULE IT OUT',''),T('ONE THING LEFT OVER',''),P('yt_videos','grid'),T('FIVE YEARS',''))
b("It also matters that some of the accusations against him have failed. | A creator named Christopher Norton spent an hour going through six rounds of them. | He says nobody has proven the tournament parkour claims, and that the one about his duel with Technoblade doesn't hold up. | And that video is not a friendly one.",
  T('NOT EVERYTHING STUCK',''),S('BAa4u4B2Gjg_default','in'),S('S5d5FMmMo-U_1','in'),S('BAa4u4B2Gjg_2','in'))
b("His newer full recordings, the Manhunt Revivals, reportedly come back clean. | Same method. Same clock. No jumps. | If that holds, it's good news for him. | It's also a problem. Because it means a clean recording was always possible.",
  S('LNsxw4VRTgQ_default','in'),CLOCK('ideal2'),T('GOOD NEWS',''),T('…AND A PROBLEM',''))
b("It's been a brutal year for him on top of this. Late last year he told his viewers that a broken wrist wasn't healing, and that it might change the kind of videos he can make. | In October, Karl Jobst, who'd covered him for years, posted a video called Dream Needs To Stop Lying. More than four million people watched it. | And just this week, Internet Anarchist released The Never-Ending Downfall of Dream. | If you want the wider story, watch that one. We're staying on the clock.",
  Y('NOVEMBER 2025','A broken scaphoid that won’t heal'),S('Sd5SQ40sCoI_default','in'),S('Nc8a3W5crJg_default','in'),P('yt_mw','anarchist'))
b("There is also a separate set of allegations, about Dream's private life. He's denied them, and he answered them in an eighty-two minute video in twenty twenty-three. They haven't been proven. | A food bar can't settle something like that. | So this film isn't going to pretend to.",
  T('A SEPARATE MATTER','allegations denied, and not proven'),Black(''),T('NOT OUR STORY','and not a joke'))
b("And he's a person. He helped raise a hundred and forty thousand dollars for The Trevor Project. | Strangers once worked out his home address, from a photo of his kitchen. | He showed his face to the world, | and the world was not kind about it.",
  N(140000,'raised for The Trevor Project, June 2021',fmt='${:,.0f}'),S('CtpdMkKvB6U_default','in'),S('CtpdMkKvB6U_1','in'),S('e7XVFBCM43Q_1','in'))

# ───────────── 9
ch(9,'THE SCORE','final',
  "One word in a title. | One number on a clock. | Five years of arguing. | Time to settle it.",
  S('LNsxw4VRTgQ_default','in'),S('qvcnEsA2mL8_2','hud'),S('Wt1J9FGGqOU_1','right'),V('THE CASE','THE DEFENCE'))
b("So here's where we land. | Was his game modified in twenty twenty? Yes. He says so himself. Whether he knew at the time is still disputed. | Were the uncut videos uncut? No. He says that himself, too.",
  SCORE(0),SCORE(4),SCORE(5))
b("Were the cuts hidden from the viewer? By his own word, disguised. | Was the boat clutch a single, continuous take? The clock says no. His answer is the screenshot mod. | Is Manhunt scripted? | We don't know. And neither does anybody else who tells you they do.",
  SCORE(6),SCORE(7),SCORE(8),T('WE DON’T KNOW',''))
b("So why does a word matter? It's a video game. Nobody died. | Well. Because of what the word was for. | In twenty twenty-one, people asked him a direct question. Is this real? | And uncut was the answer. It was offered as evidence. | You don't get to hand over evidence, and then call people silly for reading it.",
  T('IT’S JUST A GAME',''),S('3y7FBN-NuAc_default','in'),T('IS THIS REAL?',''),T('“UNCUT”','was the answer'),R('silly'))
b("And there's a way to end this argument. It isn't a video essay. Not even this one. | It's the raw files. The original recordings, from the hunters' side as well as his. | Five hunters means five more food bars. Five more clocks. | If those lines are straight, he's owed an apology, and we'll be the first to make it.",
  T('HOW THIS ENDS',''),T('THE RAW FILES',''),S('km1IlBAZJH0_default','in'),CLOCK('ideal2'))
b("But look at the two stories, side by side. | Twenty twenty. A number that couldn't be luck. He denies it. He says the investigators are wrong. | And months later, a smaller version of the truth. It was a mod. I didn't know.",
  TWO(0),TWO(1),TWO(2))
b("Twenty twenty-six. A clock that couldn't be continuous. The context was left out. It was a mod. | And some of the cuts were real.",TWO(3),TWO(4))
b("Here's what gets me. | None of it was necessary. | He was good at this. He was genuinely, obviously good. Nobody needed those recordings to be perfect. | If he'd called them the extended version, there'd be no film.",
  S('CtpdMkKvB6U_2','in'),T('NONE OF IT WAS NECESSARY',''),S('WJw_PtZpnnQ_3','in'),T('“EXTENDED”','one different word'))
b("But he didn't. He picked a different word. | And he built one of the biggest channels in the world on a game that he thought he understood better than anyone. | He just didn't know that it was watching him back.",
  T('UNCUT','April 24, 2021'),W('dream'),HUD('macro'))
b("Every second. | In ten little drumsticks. | At the bottom of the screen.",HUD('clock'),HUD('macro'),HUD('last'))
B.append(('',[Credits()],'credits'))
