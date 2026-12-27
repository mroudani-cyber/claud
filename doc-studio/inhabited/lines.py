"""INHABITED TIME, the opening.  fiction; the counter itself is real (InhabitedTime, kept in every chunk, in ticks)"""
# id, who, words, how it is played
L=[
('n1','N',"There's a number hidden inside your Minecraft world, and almost nobody knows it's there."),
('n2','N',"Every chunk keeps count of how long players have been near it, twenty times a second, for as long as that world exists."),
('n3','N',"So when two friends walked forty thousand blocks, into land that no one had ever loaded, that number should have been zero."),
('e1','E',"Wait... that can't be right."),
('o1','O',"What does it say?"),
('e2','E',"It says somebody's been standing here... for eleven years."),
('o2','O',"Eli... this world is nine years old."),
('n4','N',"And it was still counting."),
('w1','W',"Eleven years... and one minute."),
]
ACT=dict(E="Male, early twenties, American, light natural tenor, sounds like a real friend on a call, close microphone. ",O="Male, mid twenties, British, slightly husky lower voice, close microphone. ",W="Male, very old, extremely deep slow bass voice, dry and calm, close to the microphone, almost a whisper. ")
HOW=dict(e1="Confused and quiet, he is reading something that makes no sense, trails off.",o1="Impatient, a little worried, quick.",e2="Low and disbelieving, reading slowly, frightened by the last words.",o2="Very quiet, scared, realising it while he says it.",w1="No emotion at all, patient, long pause in the middle.")

# the narrator, in whole paragraphs: the opening, one line in the scene, and the explanation after the title
PAR=[
('pa',"There's a number hidden inside your Minecraft world, and almost nobody knows it's there. Every chunk keeps count of how long players have been near it, twenty times a second, for as long as that world exists."),
('pb',"So when two friends walked forty thousand blocks, into land that no one had ever loaded, that number should have been zero."),
('pc',"And it was still counting."),
('pd',"Now, that counter is real. The game calls it Inhabited Time, and it's saved inside every single chunk, sixteen blocks by sixteen. Stay near one for an hour, and it goes up by seventy-two thousand."),
('pe',"And the game uses it against you. The longer you live in one place, the harder the nights get there. More zombies show up in armour, and more of that armour is enchanted. That part stops growing at fifty hours, but the counter never does."),
('pf',"So every world remembers where somebody stayed, and for how long. And in a world that only two people had ever played, Eli found a third trail."),
]
