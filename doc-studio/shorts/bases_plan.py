"""the plan of the 2b2t short for the upright version: words, times, which place is seen and how much of its width"""
OFF=dict(a=0.,b=32.382,e=167.,q=167.)
TITLE=("15,000 HIDDEN BASES","and how they were found");LAST="Full story soon on the channel"
S=[
 dict(**{'in':[(99,'g','a')]},v=(1.55,10.2),gap=.30,see=(3.4,.78),p=[(3.4,.50,.5,.50),(10.2,.47,.5,.50)],c=[('On 2b2t',1.6),('players hide',3.48),('The server has no rules',4.94),('so a base survives',6.86),('only as long as nobody knows',7.86),('where it is',9.46)]),
 dict(**{'in':[(99,'a','a')]},v=(18.48,26.35),gap=.35,see=(19.3,.92),p=[(19.3,.5,.5,.52),(23,.5,.5,.50),(27,.5,.5,.50)],c=[('Between 2018 and 2021',18.52),('about 15,000',21.57),('of those places were found',22.51),('from far away',23.93),('by clicking on blocks',25.33)]),
 dict(**{'in':[(99,'w','b')]},v=(33.05,40.55),gap=.35,p=[(33,.50,.5,.50),(37.3,.50,.5,.56),(37.3,.485,.5,.70),(39.1,.485,.5,.70),(39.7,.48,.5,.95),(40.6,.47,.5,.97)],c=[('In Minecraft, breaking a block',33.08),('starts with a click',35.18),('Your game tells the server',36.98),('which block you touched',38.14),('and the server answers',39.56)]),
 dict(**{'in':[(99,'m','b')]},v=(41.06,48.1),gap=.32,see=(41.4,.96),p=[(41.4,.36,.52,.42),(44.2,.36,.52,.44),(46,.50,.5,.50),(48.3,.50,.5,.50)],c=[('In 2018, two players',41.1),('0x22 and Babbaj',43.41),('send that message',44.87),('for blocks they cannot see',45.55),('all over the map',47.27)]),
 dict(**{'in':[(99,'m','b')]},v=(48.68,55.3),gap=.40,p=[(48.6,.5,.5,.50),(55.8,.5,.5,.50)],c=[('The server has to load',48.72),('every one of those places',49.73),('With thousands at once',51.57),('it slows down',53.27),('and then it crashes',54.55)]),
 dict(**{'in':[(99,'w','b')]},v=(70.30,74.45),gap=.35,see=(69.4,.98),p=[(69.4,.50,.5,.94),(74.2,.50,.5,1.0)],c=[('The repair is to answer only',70.39),('when that part of the world',72.25),('is already loaded',73.45)]),
 dict(**{'in':[(99,'m','b')]},v=(74.80,78.05),gap=.40,see=(75.08,1.),p=[(75.,.52,.5,.50),(78.8,.52,.5,.50)],c=[('Part of the world is loaded',74.98),('when a player is near it',76.38)]),
 dict(**{'in':[(999,'m','b')]},v=(95.12,99.70),gap=.40,p=[(95,.50,.5,.50),(98.458,.50,.5,.50),(98.458,.53,.5,.50),(100.2,.52,.5,.50)],c=[('If nobody is near it',95.2),('the server stays silent',96.5),('If somebody is',98.32),('it answers',99.24)]),
 dict(**{'in':[(999,'e','e')]},v=(174.45,179.5),gap=.35,p=[(174.4,.60,.5,.60),(176,.545,.5,.60),(177.8,.5,.5,.5625)],c=[('The new plan: stop searching for bases',174.55),('and follow the people',177.24),('on their way to one',178.56)]),
 dict(**{'in':[(999,'x','q')]},v=(220.05,224.85),gap=.55,p=[(220,.56,.5,1.0),(222,.53,.5,1.04)],c=[('90 minutes in one place',220.1),('far from the roads',221.7),('and the program',223.24),('calls it a base',223.82)]),
]
t=.12
for s in S: s['t']=t;a,b=s['v'];t+=b-a+s['gap']
CARD=t;END=CARD+3.0
for i,s in enumerate(S): s['cut']=max(0,s['t']-.07);s['to']=(S[i+1]['t'] if i+1<len(S) else CARD)-.07
def key(k,t):
    if t<=k[0][0]: return k[0][1:]
    for a,b in zip(k,k[1:]):
        if t<=b[0]: u=(t-a[0])/(b[0]-a[0]);u=u*u*(3-2*u);return tuple(x+(y-x)*u for x,y in zip(a[1:],b[1:]))
    return k[-1][1:]
