"""Three Seconds: every spoken line.  id, words as shown"""
L=[l.split('|',1) for l in '''a1|This Minecraft video is called "playing with alex". It belongs to a player looking for a friend who vanished.
a2|It went online on December 4th, 2024, at forty-four minutes and fifty seconds past midnight.
a3|A second video came at fifty-three seconds. The third came at fifty-six.
a4|Seven months later, a completely different channel posts recordings of a murder game. Fourteen minutes past four in the afternoon, and fifty-two seconds. Fifty-five. Fifty-eight. The last one lands two seconds later.
a5|Two mysteries, on two channels, released in the same rhythm. One YouTuber made both of them famous.
b1|His name is Wifies. Channels like these are where his stories begin. A stranger's recordings, almost no views, and something wrong inside them.
b2|The search for Alex has fourteen million views. The murder game, Matchbox, has nine million. A world that doesn't exist has thirty-four million.
b3|These stories are fiction, and he says so. It's written under the videos, below the point where most people stop reading.
b4|So the question was never whether Alex is real. The question is who built these channels, and how long they existed before he arrived.
c1|Every YouTube channel shows the day it was created. So I put that day next to the day of the Wifies film.
c2|The Nick 56 had existed for more than a year. Old Minecraft Reuploads, almost three. Andrew Gaming, almost eight. Those channels had a life before anyone famous looked at them.
c3|Then the numbers fall. Alex's channel, ninety-seven days. Matchbox, forty-eight days. Avery's channel, the one with the book, twenty-three.
c4|A short number proves nothing by itself. One channel, called Knights, had only eighty-two days, and it posted slowly, for weeks, like a person would.
c5|So I needed something harder to explain. I went down to the seconds.
d1|I took the public feeds of thirteen channels around these stories. That gave me one hundred and twenty-three gaps between one upload and the next.
d2|Most gaps are days or weeks. Only five of them are three seconds or less. Two of the five belong to Alex. The other three belong to Matchbox.
d3|The four Matchbox recordings run for eighty-four minutes together. They became public in eight seconds.
d4|That isn't somebody uploading as they go. The recordings were already finished and waiting, and somebody released them one after another.
d5|And when Matchbox came back for a second season, three rounds in a row went up at thirteen minutes past four. Exactly. To the second.
e1|YouTube lets you release several videos at once. Anyone can do it. So this doesn't prove that one person made both channels.
e2|It shows that both were prepared in advance, and released in the same way. A mystery that is still happening doesn't usually arrive finished.
e3|I couldn't find Wifies ever saying who made Matchbox. For Alex, he wrote that the owner of the channel created the mystery. He didn't say who the owner was. But there is one channel where he did.
f1|Avery's channel was created on October 1st, 2025. Its first video went up seventeen minutes later.
f2|Twenty-three days after that, Avery's story was on Wifies' channel. Under it, below a warning not to read, he wrote: "The ARG in this video is one that I created specifically for this video."
f3|Then came the sequel, on March 30th, 2026, at midnight exactly. Five minutes later, again exactly, a recording appeared on Avery's own channel.
f4|And Avery's voice belongs to somebody. The credits say Andrew Gaming.
f5|In 2024, Wifies made a video about a strange channel run by Andrew Gaming. Two years later, the person behind that mystery was the voice of the lead in his.
g1|None of this was hidden. It was public the whole time.
g2|The original recording of Matchbox round three had thirteen and a half thousand views. The Wifies film about it had nine million. That's one view for every six hundred and sixty-five.
g3|Then there's Navy. The Wifies film about that channel, from 2025, has six million views. Almost nobody stayed.
g4|But the channel didn't stop. The newest video went up on December 11th, 2026. When I looked, it had eight hundred and fifty views.
h1|There will be another one. His shop has a poster with three numbers. Fifty-seven eighteen. Two oh four. And four eighty.
h2|The first two are the ends of two players' names, from stories he has already told. Two YouTubers, Blinder and Rumbler, think four eighty is the next player. They may be right.
h3|If they are, a channel might already be waiting, with recordings nobody has seen.
h4|So when it appears, don't start with the video. Look at the day the channel was created. Then look at the seconds.
h5|Fifty. Fifty-three. Fifty-six.'''.split('\n')]
SAY={'Wifies':'Wi-fies','ARG':'A.R.G.','2024':'twenty twenty-four','2025':'twenty twenty-five','2026':'twenty twenty-six','4th':'fourth','1st':'first','30th':'thirtieth','11th':'eleventh','56':'fifty-six'}
def spoken(s):
    for a,b in SAY.items(): s=s.replace(a,b)
    return s
