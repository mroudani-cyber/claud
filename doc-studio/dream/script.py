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
# the first 15 seconds are told by the intro (intro/line.txt); the film picks up on the food icons
b("The row of food icons at the bottom of the screen shakes when a player gets hungry. | And the way it shakes depends on exactly how long the game has been open.",HUD('wide'),HUD('clock'))
b("So by reading those icons frame by frame, a group of researchers could work out what time it was inside Dream's game. | And across three videos that were called uncut or unedited, more than twelve hours of playing time are missing.",
  HUD('decode'),CLOCK('all'))
b("This is the story of Dream, who went from an unknown channel to one of the biggest creators in the world in about a year. | In that time, he was accused of cheating in a speedrun, | and he denied it for months, before admitting that his game had been modified. | And now, in late 2026, the same questions have come back, about the videos that made him famous.",
  S('CtpdMkKvB6U_default','in'),D('report',22,'This is about 1 in 7.5 trillion'),P('pcg_admit','title'),CLOCK('5h'))
b("We're going to go through the evidence against him, | and we're also going to go through his own answer, because he wrote a long one. | The people who made this discovery published all of their data, | so for this video, we downloaded it and checked the numbers ourselves.",
  V('The evidence','His answer'),R('full'),P('jolt5h','chart'),MATCH())
B.append(('',[Title()],'title'))

# ───────────── 1
ch(1,'THE MASK','rise',
  "In the summer of 2019, almost nobody knew who Dream was. | He never showed his face, | and the only thing people saw was a smile, drawn on a white circle. | By the end of the next year, around twelve million people had subscribed to him.",
  S('km1IlBAZJH0_2','in'),S('WJw_PtZpnnQ_2','left'),S('CtpdMkKvB6U_default','in'),S('Wt1J9FGGqOU_1','right'))
b("Dream started uploading regularly in July of 2019. | He told his viewers very little about himself. | There was no face and no real name, just that smile, which he used as his profile picture.",
  W('dream'),P('yt_channel','top'),P('yt_channel','avatar'))
b("That same month, PewDiePie was playing Minecraft in front of millions of people, and Dream made a video where he found the exact world that PewDiePie was playing in. | He did it by working out the seed, which is the number that Minecraft uses to generate the entire map. | We'll come back to seeds later, because they end up being used to investigate Dream himself.",
  Y('JULY 2019','He cracks the seed of PewDiePie’s world'),SEED(),T('SEEDS','come back later'))
b("Then in December, he uploaded the first video in the format that made him famous. | One player tries to beat the game, while his friends hunt him down and try to kill him. | If he dies even once, the hunters win. | The series was called Minecraft Manhunt.",
  Y('DECEMBER 26, 2019','The first Manhunt goes up'),S('WJw_PtZpnnQ_1','right'),S('Wt1J9FGGqOU_2','in'),P('wp_manhunt','title'))
b("And the videos were really good. There's a reason why so many people watched them for years. | Dream would get trapped on a cliff with the hunters right behind him, jump off, | and somehow survive in a way that looked impossible.",
  S('WJw_PtZpnnQ_2','in'),S('WJw_PtZpnnQ_3','down'),S('Wt1J9FGGqOU_3','in'))
b("After that, the channel grew incredibly fast. | In 2020 alone, around twelve million people subscribed to him. | YouTube named him its number one breakout creator in the United States that year, | and one of his Manhunts later got a Guinness World Record, as the most watched Minecraft gameplay video on the site, with a hundred and thirteen million views.",
  GROW(),N(12000000,'new subscribers, January to November 2020'),T('No. 1','YouTube Breakout Creator, United States, 2020'),P('gwr','title'))
b("At the same time, he had a private server called the Dream SMP, where he and his friends acted out a story live on Twitch, almost like a TV show. | In January of 2021, more than a million people watched it in a single month. | Soon there were songs, there was a burger with his name on it, and later there was an EP that reached the Billboard chart. | And all of that was built on the idea that he was one of the best Minecraft players in the world.",
  S('f_0F8P9N_t8_default','in'),N(1000000,'viewers across Dream SMP streams, January 2021'),LINE([('FEB 2021','“Roadtrip”'),('APR 2021','the Dream Burger'),('SEP 2023','EP hits the Billboard 200')]),S('km1IlBAZJH0_2','in'))
b("But that idea only works if what you're watching is real. | A Manhunt is exciting because you believe that he could actually lose. | And for a long time, almost nobody had a reason to doubt it.",
  S('km1IlBAZJH0_3','in'),S('Wt1J9FGGqOU_1','left'),T('THE DEAL','attention, in exchange for the truth'))
b("That changed in October of 2020, when people who were watching his speedruns noticed something strange. | He kept getting the items that he needed, and he got them much more often than other players did.",
  Y('OCTOBER 2020','Someone starts counting'),BARTER('one'))

# ───────────── 2
ch(2,'FORTY-TWO PEARLS','tension',
  "Over six livestreams, | Dream traded for ender pearls, and he got them forty-two times. | Viewers who compared that with other runners said that it shouldn't be possible, | so the people who run the leaderboards opened an investigation.",
  S('Wt1J9FGGqOU_2','in'),N(42,'successful pearl trades'),D('report',3,'The data were originally reported'),D('report',1,'Dream Investigation Results'))
b("To understand the accusation, you need to know a little bit about speedrunning. | The goal is to finish Minecraft as fast as you can, and for that, every runner needs two items. | They need ender pearls, and they need blaze rods. | You can't control when you get them, so a big part of every run is just getting lucky.",
  D('report',3,'Speedrunning is a hobby'),ITEMS('goal'),ITEMS('two'),T('LUCK','is the whole game'))
b("You get pearls by trading gold with a creature called a piglin, which gives you back a random item. | In the game's code, pearls have twenty chances out of four hundred and twenty-three, | so on average, a little under five percent of those trades should give you pearls.",
  BARTER('explain'),ODDS(20,423,'ender pearls per piglin trade'),N(4.73,'chance of pearls, per trade',fmt='{:.2f}%'))
b("Blaze rods work in a similar way. | When you kill a blaze, there's a fifty percent chance that it drops one.",ITEMS('blaze'),T('50 / 50','blaze rod drop rate'))
b("Across those six streams, Dream made two hundred and sixty-two trades. | With normal luck, you would expect about twelve of them to give him pearls. | He got them forty-two times.",
  BARTER('many'),BARS('exp'),BARS('pearl'))
b("The blaze rods had the same problem. He killed three hundred and five blazes, which should have given him around a hundred and fifty-three rods, | and he got two hundred and eleven.",BARS('rodexp'),BARS('rod'))
b("Two community members, known as MinecrAvenger and danhem nine, were the first to put these numbers together. In 2022, MinecrAvenger was banned for cheating as well. | But the numbers in this case were counted from Dream's own public streams. The leaderboard moderators, who are all volunteers, then spent about two months looking for another explanation.",
  D('report',3,'The data were originally reported'),D('report',3,'six consecutive livestreams'))
b("On December 11th, they published a twenty-nine page report. | And a lot of that report is about being fair to him. | They corrected for the streams where he wasn't lucky, for every other runner who could have had the same luck, and for the chance that they only saw a pattern because they were looking for one. | All of those corrections made the result look better for Dream.",
  D('report',1,'Dream Investigation Results'),D('report',4,'these corrections inherently skew the analysis'),D('report',10,'Addressing Bias'),D('report',21,'extremely biased in'))
b("Even after all of that, the chance that anybody in the whole community would ever get this lucky, | was one in seven point five trillion.",
  D('report',22,'loose (i.e., almost certainly'),N(7500000000000,'one in…'))
b("The report ends by calling the chance of this happening unfathomably small, | and it says that the only sensible conclusion is that Dream's game was modified.",
  D('report',23,'unfathomably small'),D('report',23,'The only sensible conclusion that can be drawn'))
b("The report also includes all of the raw data, which means every trade from every run. | So we entered it ourselves, and calculated the odds for the pearls again from the beginning. | We got one in a hundred and seventy-nine billion. | The moderators had one in a hundred and seventy-seven billion, so their math holds up.",
  D('report',24,'Raw Data'),CODE('odds'),N(179000000000,'one in… (our recalculation, pearls only)'),V('177 billion','179 billion',sub=('the moderators','our recalculation')))
b("Numbers like that are hard to imagine, so we also tried something simpler. | We wrote a program that makes the same two hundred and sixty-two trades with the normal settings of the game, | and we let it do that four billion times.",
  T('THE DUMB WAY','brute force'),BARTER('fair'),N(4000000000,'simulated Dreams'))
b("Most of those runs ended up with around twelve successful trades. | The luckiest one, out of four billion, got forty. | Not a single one of them reached forty-two, which is what Dream got.",HIST('build'),HIST('best'),HIST('gap'))
b("There's another way to look at it, which is to ask what the chances in his game must have been. | For the pearls, the normal rate is a little under five percent, and on those streams, his was around sixteen. | For the blaze rods it should be fifty percent, and his was sixty-nine. | So it looked like somebody had changed the settings of the game.",
  BARTER('one'),V('4.7%','16%',sub=('normal rate','on those streams')),V('50%','69%',sub=('normal rate','on those streams')),T('SETTINGS','not luck'))
b("Dream said that he hadn't cheated. | He argued that he had no reason to do it, and that the moderators had picked the data that looked the worst. | Then on December 23rd, he answered them with a video, | and with a scientific paper that he had commissioned himself.",
  V('The evidence','His answer',win=1),Q('Dream’s position, October 2020','He had no reason to cheat, and the data was cherry-picked.','paraphrase, via Wikipedia','D'),Y('DECEMBER 23, 2020','Dream answers'),D('critique',1,'Commissioned by Dream'))
b("The paper is nineteen pages long, and the author is anonymous. Dream described the author as an astrophysicist. | And it does make one point that sounds reasonable. | It says that if you look at all eleven of his streams, and not only at the six lucky ones, the results could be explained by chance.",
  D('critique',2,'Who wrote this document'),T('ONE FAIR POINT',''),D('critique',1,'then the low probability events are consistent with'))
b("The problem is that nobody had accused him of cheating in the first five streams. | The question was only about the last six, because that's where the numbers changed. | It's a bit like getting caught speeding, | and then asking the police to also count the time when your car was parked.",
  V('5 streams','6 streams',sub=('nobody questioned these','the ones in question')),STREAMS(),T('CAUGHT SPEEDING',''),T('BUT I WAS PARKED EARLIER',''))
b("And when his own expert looked at just those six streams, | the answer was still about one in ten million. | The moderators then wrote a reply to the paper. | They said that even if you accept that number, the chance that he cheated would still be higher than 99.99 percent.",
  D('critique',1,'The odds are about 1 in'),N(10000000,'one in… (Dream’s own report)'),D('rebuttal',1,'Response to Critique'),D('rebuttal',5,'99.99999% chance'))
b("Later, a mathematician named Matt Parker went through all of it in a forty-minute video. | The number that he got was one in twenty sextillion, | which is a two with twenty-two zeros behind it.",
  S('8Ko3TdPy0TU_1','in'),N(2e22,'one in… (Stand-up Maths)'),S('8Ko3TdPy0TU_default','in'))
b("Dream also claimed that some of the moderators were threatening to quit over the decision. | One of them, Geosquare, answered in public that the vote had been unanimous, and that no one was threatening to leave.",
  T('CLICKBAIT','what Dream called the investigation, via Wikipedia'),Q('Geosquare, moderator','All moderators voted unanimously in our decision and no one is threatening to leave in protest.','December 2020, via Wikipedia','P'))
b("In the end, Dream said that he would accept the decision, but he still didn't say that he had cheated. | He had already told his followers that the investigation was clickbait, | and the people on the other side of that were a handful of volunteers.",
  T('ACCEPTED.','not admitted'),W('verdict'),T('VOLUNTEERS','that’s who they were'))
b("For most people, the story ended there. | But in February of 2021, according to Dream himself, he found out that there really had been a mod in his game. | And he didn't tell the public for about three months.",S('G3Yzk-3SZfs_1','in'),Y('FEBRUARY 2021','He finds out'),Black('…'))

# ───────────── 3
ch(3,'“ABOUT SPEEDRUNNING”','sad',
  "For five months, Dream had been telling people that the numbers were wrong. | Then at the end of May, | without a video or any kind of announcement, | he posted a link to a page of plain text.",
  D('report',1,'Dream Investigation Results'),S('WJw_PtZpnnQ_3','left'),S('km1IlBAZJH0_3','right'),P('pastebin','title'))
b("It was May 30th, 2021. | The tweet just said, about speedrunning, and the link went to a long written statement. | The page got reported and taken down, and he deleted the tweet, | but by that point, people had already read it.",
  Y('MAY 30, 2021',''),TW('About speedrunning'),P('pastebin','title'),P('pcg_admit','title'))
b("In that statement, he said that he had been using a disallowed modification during around six of his livestreams. | Those were the same six streams that the moderators had investigated.",
  Q('Dream','I ended up finding out that I had actually been using a disallowed modification during ~6 of my live streams on Twitch.','statement of May 30, 2021, quoted by Happy Mag','P'),STREAMS())
b("He explained that he had a mod for his challenge videos, which raised the chance of getting rare items, so that viewers wouldn't have to watch him collect them for hours. | According to him, a developer had added the same change to the mod on his own computer, | and he says that he had no idea it was running during his speedruns.",
  Q('Dream','He had added the same improvements from our challenge servers to the client side mod.','quoted by PC Gamer, June 1, 2021','D'),FOLDER(),T('HE DIDN’T KNOW','his position, then and now'))
b("Some people believe him, and some people don't, and there's no proof either way. | But the timing is a problem. He said that he found out in February, and that's when he took down his response video, | but he only told the public at the end of May.",
  V('By accident','On purpose',sub=('what he says','never proven')),LINE([('DEC 11','the report'),('DEC 23','he denies it'),('FEB','he finds out'),('MAY 30','he tells us')]),T('MONTHS',''))
b("He wrote that he thought it would be a story he would tell in a few years, when no one really cared.",
  Q('Dream','It would be a story I would tell in a few years when no one really cared.','quoted by PC Gamer, June 1, 2021','P'))
b("He also wrote about the moderators, who he had criticized in public for months. | He said, I felt really terrible for the mods, because I dragged them through the mud, even though they were mostly right.",
  S('gMYw9LcLCb4_1','in'),Q('Dream','I felt really terrible for the mods because I dragged them through the mud even though they were mostly right.','quoted by Happy Mag, June 3, 2021','D'))
b("That was a real apology, and he deserves credit for it. | Geosquare, who had presented the case against him, said that the two of them were cool again. | And in a long video two years later, Dream said that he was still fully responsible for how he had treated the moderators.",
  T('CREDIT WHERE IT’S DUE',''),S('gMYw9LcLCb4_default','in'),Q('Dream','I’m still fully responsible for my behavior towards the moderators, regardless of my intentions.','December 2023, quoted by Dexerto','D'))
b("So this is what we know about the speedruns. | His game was modified, and he has admitted that. | What has never been proven is whether he knew about it at the time. | But the whole thing did change how people looked at him. | After that, a lot of them weren't willing to just take his word for it anymore.",
  SCORE(1),SCORE(2),SCORE(3),S('e7XVFBCM43Q_default','in'),T('HIS WORD','was no longer enough'))

# ───────────── 4
ch(4,'THE BOAT','chase',
  "About a month before he posted that statement, Dream had uploaded a Manhunt against five hunters. | In the middle of the chase, he gets trapped on top of a tower, | and there's nowhere left for him to go. | So he jumps.",
  S('qvcnEsA2mL8_1','right'),S('qvcnEsA2mL8_3','in'),S('Wt1J9FGGqOU_3','left'),FALL('jump'))
b("The video came out on April 23rd, 2021, and a lot of his fans still call it his best one. | It's called Minecraft Speedrunner versus 5 Hunters. | And around fifteen minutes in, they have him surrounded.",
  Y('APRIL 23, 2021','Minecraft Speedrunner VS 5 Hunters'),P('yt_videos','grid'),S('qvcnEsA2mL8_3','in'))
b("He's standing on the tower, and the hunters are getting closer. | He jumps off, | and while he's falling, he crafts a boat, and lands in it. | In Minecraft, a boat protects you from the fall, so he takes no damage at all.",
  FALL('tower'),FALL('jump'),FALL('craft'),FALL('land'))
b("That clip went everywhere, and people started calling it the boat clutch. | But almost immediately, somebody noticed something odd about it.",T('THE BOAT CLUTCH',''),FALL('hotbar'))
b("For four frames, the boat is already in his hotbar, before he has taken it out of the crafting table. | That shouldn't be possible in Minecraft, because it's the same item, shown in two places at once. | When Dream was asked about it, he said that it was just Minecraft being confused, like it always is.",
  FRAMES(),FALL('hotbar'),Q('Dream','Just minecraft being confused like it always is.','Reddit reply, as linked by Dart Spark','D'))
b("He was already used to accusations like this. In February, he had gone live in front of about a quarter of a million people, | to respond to claims that his videos were fake. | And some of those claims really were bad, so he had a point.",
  N(250000,'peak live viewers, February 2021'),S('3y7FBN-NuAc_default','in'),S('3y7FBN-NuAc_3','in'))
b("But this time, he had a better way to answer them. | He had a recording of the whole thing. | The very next day, on April 24th, he uploaded the full session to his second channel. | It was two hours and thirteen minutes long, and he put the word uncut in the title.",
  T('PROOF',''),S('qvcnEsA2mL8_1','in'),Y('APRIL 24, 2021','UNCUT Minecraft Manhunt VS 5 Hunters'),N(7992,'the full recording',fmt='clock'))
b("There are two more recordings like that, and both of them were called unedited. | Together, the three videos are almost seven hours long. | So if you didn't believe that Manhunt was real, | you could go there and see for yourself.",
  W('uncut'),N(25185,'the three recordings, end to end',fmt='clock'),S('Wt1J9FGGqOU_1','in'),T('SEE FOR YOURSELF',''))
b("For almost five years, that was a pretty good answer. | Then in January of 2026, Dream made a video about how a Manhunt is made. | In that video, he says that somebody scouts the map before they start, and that if the hunters kill him too early, they get a cash prize, and everybody starts over.",
  LINE([('2021','uncut'),('2022','113M views'),('2023','“The Truth”'),('2026','“How Manhunt is Made”')]),S('km1IlBAZJH0_default','in'),P('dex_pay','title'))
b("So the version that you see isn't always the first attempt, and he was open about that. | He had said something similar to WIRED in 2023, when he explained that if he had already done a trick before, he might use the audio from the first time.",
  Q('Dream','If the hunters kill the runner at any point before the video would be a good video, like right off spawn, they get a cash prize of an undisclosed amount.','January 2026, quoted by Dexerto','D'),Q('Dream','If we’re recording and I’ve already done a trick or something, I have the audio recording from when I did that trick the first time. And so that will be in the video.','WIRED, 2023, as captioned by Patches','P'))
b("But all of that was about the edited videos, and everybody knows that those are edited. | The uncut recordings were supposed to show everything, from start to finish. | And in October of 2026, somebody found a way to check that.",
  S('km1IlBAZJH0_1','in'),S('qvcnEsA2mL8_2','in'),HUD('clock'))

# ───────────── 5
ch(5,'THE HUNGER BAR','mystery',
  "The answer was in the hunger bar, the ten little drumsticks that show how much food you have left. | It's on the screen for almost the entire recording, | and the videos had been online for years, | but almost nobody knew that it could be used as evidence.",
  S('qvcnEsA2mL8_2','hud'),S('LNsxw4VRTgQ_1','left'),S('LNsxw4VRTgQ_3','right'),S('LNsxw4VRTgQ_2','in'))
b("This part gets a little bit technical, so we'll go through it step by step. | When you get hungry in Minecraft, those ten icons start to shake up and down. | It looks completely random, | but it's actually calculated by the game.",
  HUD('wide'),HUD('jitter'),HUD('macro'),T('IT ISN’T.',''))
b("A computer can't really come up with a random number on its own. It takes one number to start with, and it calculates everything else from that. | So if you start with the same number again, you get exactly the same result. | That's also why two people who type in the same seed get the same Minecraft world.",
  SEED(),HUD('repeat'),HUD('repeat'))
b("For the hunger bar, the number that Minecraft starts with is called the tick counter. | It's basically how long the game has been running. | It starts when you open the game, and it goes up twenty times every second, until you close it again.",
  CODE('jolt'),HUD('ticks'),HUD('ticks'))
b("So every time those icons move, the pattern depends on that exact moment. | If you can see which icons moved up, and which ones moved down, | you can calculate how long the game had been open, down to a twentieth of a second.",
  HUD('decode'),HUD('macro'),HUD('decode'))
b("Of course, two different moments could create the same pattern by accident, so we tested how often that happens. | We calculated every time that a full hunger bar would shake in the first twelve hours of a game. | That's a little over fourteen thousand times. | If you only have one of those patterns, there's about a seventy-eight percent chance that it fits just one moment, which is good, but it isn't enough.",
  HUD('jitter'),CODE('uniq'),N(14164,'possible twitches in the first 12 hours, full food bar'),N(78,'of single twitches fit only one moment (our calculation)',fmt='{:.0f}%'))
b("But when you have two of them in a row, | it goes up to ninety-nine point nine nine percent. | So with just two readings, you can be almost certain about the time. | And in these videos, there are thousands of them.",
  HUD('repeat'),N(99.99,'of back-to-back pairs fit only one moment (our calculation)',fmt='{:.2f}%'),HUD('decode'),T('THOUSANDS','of readings, one after another'))
b("This method is called jolt cracking. It was developed by someone known as Dart Spark, together with a programmer named Fanda and a group of volunteers. | According to Dart, the people who investigated the speedruns had already discovered it years earlier, but they kept it private.",
  S('WsWNWzSwVUA_1','in'),S('WsWNWzSwVUA_default','in'))
b("If a video really is uncut, then the time in the video and the time in the game have to match. | When ten seconds go by in the video, ten seconds also have to go by in the game. | If you draw that on a graph, you get one straight line. | And if something was cut out, the line jumps at that point.",
  CLOCK('ideal0'),CLOCK('ideal1'),CLOCK('ideal2'),CLOCK('idealcut'))
b("So they tested the recordings that Dream had called uncut. | On October 9th, they published the results, in a video that's an hour and forty-two minutes long. | By now, almost ten million people have watched it.",
  HUD('macro'),P('yt_mw','sidebar'),N(9944265,'views in about eleven weeks'))
b("This is the graph for the first recording. | It should be one straight line, but it's broken into pieces.",CLOCK('5hempty'),CLOCK('5h'))
b("Three days earlier, someone else had published an investigation too, under the name masterwyatt. | They say that they spent a year finding the seed of every Manhunt, so that they could compare the real worlds with what you see in the videos. | That's the same trick that Dream used back in 2019, | when he found the world that PewDiePie was playing in.",
  Y('OCTOBER 6, 2026','masterwyatt publishes'),P('yt_mw','title'),S('Q934KcLk9gM_default','in'),SEED())

# ───────────── 6
ch(6,'FORTY-SIX','clock',
  "So there are three recordings, | with almost seven hours of video in total, | and all of them were called either uncut or unedited. | The next step was to count how many times the clock jumps.",
  S('qvcnEsA2mL8_1','in'),S('WJw_PtZpnnQ_1','left'),S('LNsxw4VRTgQ_default','right'),P('jolt5h','chart'))
b("Dart Spark's team went through all three of them. | They found fourteen jumps in the first recording, | twenty-one in the second one, | and eleven in the third one. | That makes forty-six places where the time in the game doesn't match the time in the video.",
  P('jolt','list'),CLOCK('5h'),CLOCK('5hfr'),CLOCK('4hf'),T('46','jumps',style='slam'))
b("We didn't want to just repeat that number without checking it. | The team has published its data, including every single reading of the hunger bar, | so we downloaded it, and we wrote our own version of the hunger bar code to test it.",
  W('verdict'),P('jolt5h','top'),CODE('jolt'))
b("There are four thousand, five hundred and eighty-seven readings in total. | If somebody had made them up, or if the method didn't work, then most of them wouldn't fit with what the game would really show. | So we compared all of them.",
  N(4587,'published readings'),MATCH(),T('HOW MANY?',''))
b("And every single one of them was correct. | That's four thousand, five hundred and eighty-seven out of four thousand, five hundred and eighty-seven. | To make sure that our test actually works, we also shifted the time by a twentieth of a second, and ran it again. | And then the number of matches was zero.",
  MATCH(done=1),N(4587,'exact matches, out of 4,587'),MATCH(ctl=1),T('0','matches when the clock is wrong by 1/20 s',style='slam'))
b("After that, we ignored their list of cuts, and searched for the jumps ourselves. | We also found forty-six of them, | and they were all in the same places.",
  CLOCK('5hfr'),CLOCK('all'),T('46','the same 46',style='slam'))
b("There's one thing that we didn't check. We used their readings, so we didn't go through seven hours of video ourselves to read the icons again. | But other people have written their own programs for this, and the recordings are still public, so anyone can repeat it.",
  T('WHAT WE DIDN’T CHECK','the original pixels, frame by frame'),S('B3AUMY5IVLo_2','in'))
b("You might have heard that there was a mistake in the code. That's partly true, because there's a rare case where the game has to pick its random number a second time. | So we ran the whole test with that case, and without it. | It made no difference for any of the readings.",
  S('B3AUMY5IVLo_default','in'),CODE('jolt'),T('0 OF 4,587','readings change'))
b("But the best evidence that this method works comes from Dream himself. | In the third recording, the server crashes, and a caption says that they took a food break, because George had cup noodles. | And at that exact point in the video, the game clock jumps forward, | by an hour and fifty-two minutes.",
  CLOCK('4hf'),S('WJw_PtZpnnQ_1','in'),CLOCK('crash'),N(6724,'missing, at the break he disclosed',fmt='clock'))
b("So in the one place where he tells you that there was a break, the clock shows a break. | That's a good sign that the method works. | But it also means that there are forty-five other jumps left to explain.",CLOCK('crash'),T('THE CLOCK WORKS',''),T('45','to go',style='slam'))
b("And when you look at where those jumps happen, you can see a pattern. | According to the team's notes, around thirty of them are at the moment when Dream opens or closes a menu, | and about another twelve are during a short freeze that looks like lag. | Apart from the food break, none of them are announced as a cut.",
  CLOCK('5hfr'),MENU(),LAG(),T('NOT ANNOUNCED','apart from that food break'))
b("Here are a few examples. | In the first recording, a caption says that Dream switched to full screen, and at that moment, the clock jumps by thirty-nine minutes. | In the second one, he takes the same six iron ingots out of the same furnace twice. For years, people thought that it was a glitch, | but the clock jumps by thirty-seven minutes right at that point.",
  T('A SHORT TOUR',''),CLOCK('full'),S('Wt1J9FGGqOU_1','in'),CLOCK('iron'))
b("And then there's one that's actually pretty funny. | About an hour and twenty minutes into the second recording, GeorgeNotFound is messing around, and he asks Dream to leave it out of the video. | Dream says, we're doing an uncut, right? I'm pretty sure. | And George answers, just edit that bit out. The first uncut with one cut in it. | They laugh about it, and Dream closes his inventory. | And right there, the clock jumps by three minutes and fifteen seconds.",
  T('1:20:02','recording two'),S('Wt1J9FGGqOU_1','in'),Q('Dream','We’re doing an uncut, right? I’m pretty sure.','exchange as transcribed in Dart Spark’s notes','D'),Q('GeorgeNotFound','Just edit that bit out. The first uncut with one cut in it.','exchange as transcribed in Dart Spark’s notes','P'),MENU(),CLOCK('george'))
b("That's probably the most innocent cut in all three videos, because a friend asked him for it. | And the joke has been in there for almost five years, where everybody could hear it. | George was joking about one cut, | but according to the clock, it was already the fourteenth one in that recording.",
  T('THE INNOCENT ONE?',''),S('Wt1J9FGGqOU_3','in'),T('ONE CUT?',''),CLOCK('5hfr'))
b("Now let's go back to the boat clutch. | We can read the clock shortly before the jump, and again shortly after it. | In the video, fifty-eight seconds go by between those two readings, so the game clock should also go up by fifty-eight seconds. | But instead, it goes down by fifty-two.",
  FALL('craft'),CLOCK('boat'),CLOCK('boat'),V('+58 s','−52 s',sub=('the video','the game clock')))
b("The clock can't go backwards while the game is running. | So the footage from before the jump, and the footage from after it, can't come from one continuous recording. | The team also says that a furnace on that tower finishes about nine seconds too early, which would point to the same thing.",
  T('CLOCKS DON’T RUN BACKWARDS',''),FALL('jump'),S('h1t5c2UGWec_2','in'))
b("And that's not the only famous moment where this happens. | In the third recording, Sapnap knocks Dream off a tower, and Dream saves himself with a ladder at the very last second. | That's another clip that people still share today. | And about a minute before it, the game clock goes back by fifty-eight minutes.",
  T('NOT THE ONLY ONE',''),S('WJw_PtZpnnQ_2','down'),S('WJw_PtZpnnQ_1','in'),CLOCK('ladder'))
b("The clock only goes back like that if the game was closed and then opened again. | So that happened twice, and both times it was shortly before one of the biggest moments in the video. | That doesn't prove that he needed more than one try. | But it does mean that what you're watching isn't one unbroken recording.",
  T('CLOSED.','and opened again'),V('The boat','The ladder',sub=('the clock drops shortly before','the clock drops shortly before')),T('NOT PROOF','of a second try'),T('PROOF','that it wasn’t one take'))
b("There's also one reading that's really strange. | At one hour and nineteen minutes, the clock jumps ahead by more than an hour and a half, and a moment later, it jumps back again. | Dart Spark thinks that this is a short clip that was recorded much later, and then edited in to cover up a mistake.",
  CLOCK('patch0'),CLOCK('patch'),S('WsWNWzSwVUA_3','in'))
b("If that's true, it would be hard to explain with a bathroom break. | But it's based on one single reading, and the other jumps have a lot more evidence behind them. | So we're not going to count it as proof.",
  T('A LEAD,','not a verdict'),CLOCK('patch'),V('46 jumps','1 reading',sub=('a lot of evidence','not enough')))
b("To be fair to Dream, we also looked for things that support his side. | We searched for the longest part of those seven hours that doesn't have a single jump in it. | It's in the third recording, and it's fifty-four minutes and twenty-six seconds long. | So these videos aren't just stitched together from small pieces, and a lot of what you saw really did happen that way.",
  T('THE OPPOSITE QUESTION',''),CLOCK('4hf'),CLOCK('long'),S('WJw_PtZpnnQ_3','in'))
b("But the other two recordings never go longer than half an hour without a jump. | On average, there's one about every nine minutes. | And these were the videos that were supposed to be uncut.",
  CLOCK('5hfr'),N(9,'minutes between breaks, on average',fmt='{:.0f}'),T('UNCUT',style='slam'))
b("If you add up all of the jumps forward, and you leave out the food break and that one strange reading, | you get more than twelve hours of game time that you never see in the videos. | Some of that is probably just people having dinner. | The question is what happened during the rest of it.",
  CLOCK('all'),V('7 h','12+ h',sub=('of video','of game time missing')),S('Wt1J9FGGqOU_1','in'),T('WHAT’S THE REST?',''))

# ───────────── 7
ch(7,'HIS ANSWER','defence',
  "Dream answered within a day. | He wrote a long comment on Reddit with his side of the story, | and most of it was about a mod that he uses. | But there's also one sentence near the end of it that's hard to ignore.",
  S('Wt1J9FGGqOU_1','in'),R('full'),S('qvcnEsA2mL8_3','right'),R('scroll'))
b("The comment is from October 10th. | We want to go through all of it, because he should get a fair chance to explain himself. | And everything that you see here is from his real comment.",
  Y('OCTOBER 10, 2026','He replies'),V('The evidence','His answer',win=1),R('full'))
b("First, he says that he has a mod that takes screenshots while he's playing, so that he can find important moments later, when the video gets edited. | To get a clean picture, the mod hides the interface for a moment, and he says that's why the fog flickers and the text disappears. | It usually goes off when he closes his inventory. | And that would explain why so many of the jumps happen exactly there.",
  R('mod'),R('clear'),R('queue'),MENU())
b("He also talks about the moment with George. | He says it makes a lot of sense, because it happens right after George asks him to cut something out. | According to him, that wasn't a cut. He was pressing a button, so that he could find that spot again later. | And that does fit the situation, but it doesn't explain where the three minutes and fifteen seconds went.",
  R('sense'),R('george'),MENU(),CLOCK('george'))
b("Then he talks about the lag. He says that the mod was badly written, and that it froze the game while it was saving the picture. | And sometimes, he would cut that freeze out.",R('lag'),R('lag2'))
b("He also says that some of the cuts are genuine, because of bathroom breaks, or a server crash, or because somebody's mom was calling. | And he says that the videos were meant to be the full runs, | but not literally a raw file.",
  R('genuine'),R('full runs'),T('“NOT LITERALLY A RAW FILE”','Dream, October 10, 2026'))
b("And there's some real support for that. | The description of the video from 2020 mentions phones, snacks, and bathroom breaks, | and it even gives the time of the food break, which you probably wouldn't do if you were trying to hide everything.",
  T('IN HIS FAVOUR',''),S('WJw_PtZpnnQ_2','in'),CLOCK('crash'))
b("He also found a mistake in the investigation. He told the team that one of the cuts on their list was in the wrong place, so they went back, looked at it again, and moved it. | The cut stayed on the list, but he was right about that.",
  S('h1t5c2UGWec_default','in'),T('FAIR HIT','one cut was marked in the wrong spot'))
b("But there's a problem with the screenshot explanation. | If the game freezes, the clock can fall behind a little, or the video can stutter. | What a freeze can't easily do is add thirty-nine minutes to the clock, | or thirty-one minutes, | or an hour and three minutes, and all of those jumps are in the recordings.",
  V('THE CLAIM','THE TEST'),LAG(),CLOCK('ideal2'),CLOCK('5hj'),CLOCK('5hfrj'))
b("In theory, somebody could write a mod that changes that number on purpose. | But then you would expect the clock to be wrong afterwards. | Instead, it keeps running at its normal speed after every single jump, the way it would if that time had really passed.",
  CODE('jolt'),CLOCK('zoom'),CLOCK('zoom'))
b("And we can also go back to the food break. | If the mod was messing up the clock, then the clock shouldn't be reliable anywhere. | But on the one occasion where we can compare it with something that Dream told us himself, | the clock is right.",
  CLOCK('crash'),HUD('ticks'),T('ONE WAY TO CHECK',''),T('IT’S RIGHT.',''))
b("The easiest way to settle this would be to show people the mod. | As far as we could find, nobody outside of his team has been able to look at it. | Another creator, called scriptline, went through the source code of the game, and argued that the explanation doesn't fit.",
  T('SHOW THE MOD','an afternoon’s work'),T('…',''),S('lBauWJX3aAo_1','in'))
b("And then there's that sentence near the end of his comment. | He writes that breaks just get cut out, if there's an easy way to do it without it being suspicious. | And then he adds, the same way I disguise cuts in the main video.",
  R('scroll'),R('suspicious'),R('disguise'))
b("So the word that he used was disguise. | He could have said that he trims them, or that he cleans them up. | But that's how he describes it himself, in his own comment, | and it's probably the clearest answer that anybody has gotten so far.",
  T('DISGUISE',style='slam',sub=''),T('not “trim”','not “tidy up”'),R('disguise'),S('CtpdMkKvB6U_3','in'))

# ───────────── 8
ch(8,'WHAT WE DON’T KNOW','sad',
  "So we know that there are cuts in these recordings, because Dream has confirmed that himself. | But that doesn't tell you why they were made, | or what was going on in the parts that are missing. | And there are some things that this evidence just can't show.",
  S('qvcnEsA2mL8_2','hud'),S('LNsxw4VRTgQ_3','left'),S('WJw_PtZpnnQ_2','right'),S('Wt1J9FGGqOU_2','in'))
b("It does not prove that Manhunt is scripted. | It doesn't prove that the ending was decided in advance, | and it doesn't prove that the hunters knew about any of this. | We also can't show you a single second of what was left out.",
  T('WHAT THIS DOESN’T PROVE',''),S('km1IlBAZJH0_2','in'),S('LNsxw4VRTgQ_1','in'),Black('?'))
b("The people behind one of the public tools say the same thing in their description. | They write that a jump in the chart is evidence to check by eye, and not proof by itself. | It can show you when something happened, but it can't tell you why.",
  T('READ THE SMALL PRINT',''),Q('jolt-scan, project disclaimer','A jump in the chart is evidence to check by eye, not proof by itself.','github.com/KillerKingSolo/jolt-scan','D'),V('When','Why',sub=('the hunger bar shows it','it can’t tell you')))
b("So let's take the innocent explanation seriously for a moment. | You have six people, and they've been playing for hours. Somebody gets hungry, somebody's mom calls, and at some point the server crashes. | The game has to be restarted, because Minecraft with that many mods isn't very stable, and later an editor takes out the gaps, so that nobody has to look at a chat screen for half an hour. | Every single jump on that chart could have a boring reason like that.",
  T('THE INNOCENT VERSION',''),S('km1IlBAZJH0_3','in'),LAG(),CLOCK('all'))
b("We can't rule that out, and nobody else can either. | But it does leave one question open. | If that's all it was, you could simply call it an extended version, and write that the breaks were removed. | Instead, for almost five years, the titles said uncut and unedited.",
  T('WE CAN’T RULE IT OUT',''),T('ONE THING LEFT OVER',''),P('yt_videos','grid'),T('FIVE YEARS',''))
b("It's also important to say that some of the other accusations against Dream haven't held up. | A creator named Christopher Norton made a video that's about an hour long, where he goes through six rounds of them. | He says that nobody has proven the claims about his tournament parkour, and that the one about his duel with Technoblade doesn't hold up. | And that video isn't friendly to Dream at all.",
  T('NOT EVERYTHING STUCK',''),S('BAa4u4B2Gjg_default','in'),S('S5d5FMmMo-U_1','in'),S('BAa4u4B2Gjg_2','in'))
b("Dream has also uploaded newer full recordings, called the Manhunt Revivals. | When people tested those with the same method, they reportedly got a straight line, without any jumps. | If that's correct, it's good news for him. | But it also means that he could have recorded a video like that back in 2021.",
  S('LNsxw4VRTgQ_default','in'),CLOCK('ideal2'),T('GOOD NEWS',''),T('…AND A PROBLEM',''))
b("And it's been a difficult year for him. In November of 2025, he told his viewers that a broken bone in his wrist wasn't healing, and that it might change what kind of videos he can make. | This October, Karl Jobst, who has covered him for years, uploaded a video called Dream Needs To Stop Lying, and more than four million people have watched it. | And just this week, Internet Anarchist released The Never-Ending Downfall of Dream. | That one covers a lot more of his history, so if you want the full story, you should watch it.",
  Y('NOVEMBER 2025','A broken scaphoid that won’t heal'),S('Sd5SQ40sCoI_default','in'),S('Nc8a3W5crJg_default','in'),P('yt_mw','anarchist'))
b("There are also separate allegations about Dream's private life. He has denied them, and he responded to them in an eighty-two minute video in 2023. They haven't been proven. | The recordings that we're looking at have nothing to do with that, | so we're not going to speculate about it here.",
  T('A SEPARATE MATTER','allegations denied, and not proven'),Black(''),T('NOT OUR STORY','and not a joke'))
b("And whatever you think about his videos, he's still a person. He helped to raise a hundred and forty thousand dollars for The Trevor Project. | At one point, strangers figured out where he lived, from a photo of his kitchen. | And when he finally showed his face, | a lot of people were really cruel about it.",
  N(140000,'raised for The Trevor Project, June 2021',fmt='${:,.0f}'),S('CtpdMkKvB6U_default','in'),S('CtpdMkKvB6U_1','in'),S('e7XVFBCM43Q_1','in'))

# ───────────── 9
ch(9,'THE CONCLUSION','final',
  "So on one side, there's the word uncut in the title of a video. | On the other side, there's a hunger bar that shows something else. | And people have been arguing about it for years. | So let's go through what we actually know.",
  S('LNsxw4VRTgQ_default','in'),S('qvcnEsA2mL8_2','hud'),S('Wt1J9FGGqOU_1','right'),V('The evidence','His answer'))
b("After everything that we've looked at, some of these questions have an answer. | Was his game modified in 2020? Yes, and he said so himself, but it's still disputed whether he knew about it at the time. | Were the uncut videos really uncut? No, and he has said that himself, too.",
  SCORE(0),SCORE(4),SCORE(5))
b("Were the cuts hidden from the viewers? In his own words, he disguised them. | Was the boat clutch recorded in one continuous take? According to the clock, it wasn't, and Dream says that the reason is his screenshot mod. | And is Manhunt scripted? | We don't know, and nobody has been able to prove it.",
  SCORE(6),SCORE(7),SCORE(8),T('WE DON’T KNOW',''))
b("You could say that none of this matters, because it's just a video game. | But what matters here is what those recordings were for. | People were asking him if this is real, | and the uncut videos were his answer. | So I don't think that it's silly when people check if that answer is true.",
  T('IT’S JUST A GAME',''),S('3y7FBN-NuAc_default','in'),T('IS THIS REAL?',''),T('“UNCUT”','was the answer'),R('silly'))
b("There is a way to end this argument, and it's pretty simple. | Dream could release the original files, and so could the other players. | There were five hunters in that video, so that would be five more hunger bars that everybody could check. | And if all of those show a straight line, then he deserves an apology, and we would be happy to make it.",
  T('HOW THIS ENDS',''),T('THE RAW FILES',''),S('km1IlBAZJH0_default','in'),CLOCK('ideal2'))
b("When you put the two stories next to each other, they're surprisingly similar. | In 2020, there was a number that couldn't be explained with luck. He denied it, and he said that the investigators were wrong. | A few months later, he said that it was a mod, and that he didn't know about it.",
  TWO(0),TWO(1),TWO(2))
b("In 2026, there's a clock that doesn't fit with an uncut recording. He says that important context was left out, and that it was a mod. | And he also says that some of the cuts were real.",TWO(3),TWO(4))
b("And I think the sad part about this, | is that it wasn't even necessary. | He's a really good Minecraft player, and people would have watched those videos either way. | If he had just called them the extended versions, nobody would have made a documentary about it.",
  S('CtpdMkKvB6U_2','in'),T('NONE OF IT WAS NECESSARY',''),S('WJw_PtZpnnQ_3','in'),T('“EXTENDED”','one different word'))
b("But he called them uncut. | Millions of people watched those recordings, and for almost five years, most of them had no reason to question it. | And the whole time, the answer was right there on the screen, in the hunger bar.",
  T('UNCUT','April 24, 2021'),W('dream'),HUD('macro'))
b("All of the recordings are still online, and so is the data, so you can check everything yourself. | You'll find the links in the description, together with the videos of all the people who worked on this. | Thank you for watching.",HUD('clock'),HUD('macro'),HUD('last'))
B.append(('',[Credits()],'credits'))
