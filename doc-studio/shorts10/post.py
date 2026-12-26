"""what goes with each film: title, facts, credits"""
T="The narrator is the channel owner's own voice, made with an AI voice tool."
def mus(n): return f'Music: "{n}" by Scott Buckley, scottbuckley.com.au, CC BY 4.0'
P=dict(
far=('He Walked 14 Years in One Direction in Minecraft',"KurtJMac reached the Far Lands on October 4, 2025, after 853 episodes. The series raised more than $500,000 for charity.",'Wikipedia (Far Lands or Bust), GamesRadar','farlands',),
hero=('The Painting That Made Herobrine Famous',"Copeland's 2010 stream was lost until July 2024, when a viewer uploaded a saved copy.",'Wikipedia (Herobrine), PC Gamer','herobrine'),
pig=('The Creeper Is a Broken Pig',"In 2009 Notch mixed up two numbers in the pig model. That is how the creeper was made.",'minecraft.net','creeper'),
poem=('The Man Who Never Sold the Minecraft Ending',"Julian Gough wrote the End Poem in 2011, never signed the contract, and made it free for everyone in December 2022.","Julian Gough's own post, 2022",'endpoem'),
alpha=('This Minecraft Version Was Online for 3.5 Hours',"Alpha 1.1.1 came out on September 18, 2010 and was replaced the same day. It was found again in June 2021 on an old USB drive.",'PC Gamer, Omniarchive','lostmedia'),
title=('Where the Minecraft Title Screen Really Is',"Seed 2151901553968352745, Beta 1.7.3, X 61 Y 75 Z -68. Found in July 2020 by Minecraft@Home. The view in this video is a recreation.",'PC Gamer, GamesRadar','minecraftseed'),
aut=('He Quit His Job to Run a Minecraft Server',"Stuart Duncan opened Autcraft in June 2013 for autistic children and their families.",'Wikipedia (Autcraft), PC Gamer','autcraft'),
phil=('Philza Lost a 5 Year Old World to a Baby Zombie',"April 2019: a hardcore world of five years ends in one fight.",'PC Gamer, BBC News','philza'),
pot=('Technoblade Farmed 500 Million Potatoes',"The Great Potato War on Hypixel SkyBlock, 2019 to 2020. The totals are approximate.",'Hypixel SkyBlock wiki','technoblade'),
red=('Minecraft Running Inside Minecraft',"CHUNGUS 2 by sammyuri, with Uwerta and StackDoubleFlow. The server runs thousands of times faster than normal so that it can be played.",'minecraft.net, PCWorld, PC Gamer','redstone'),
match=('The Player Who Did Not Load the Crossbow',"Round six of Matchbox season two. The full film is on MC Case. Footage: the Matchbox players and Wifies, \"Solving the M4TCHB0X Mystery 2\".",'the original recordings','wifies'))
def yt(k,m): t,f,s,h=P[k];return t,f'{f}\n\nSource: {s}\n{m}\n{T}\n\n#minecraft #{h}'
def tk(k): t,f,s,h=P[k];return f'{f} #minecraft #{h}'
