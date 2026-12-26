"""lineup.py [id] : the order the shorts go out (one a day, the free limit for YouTube uploads) and everything a post needs"""
import sys,json,post
RAW='https://raw.githubusercontent.com/mroudani-cyber/claud/claude/ecstatic-maxwell-fvpfk0/doc-studio/shorts/post/'
Q=[('match','2026-12-27 16:00','the-long-dark','wifies,matchbox'),('far','2026-12-27 19:00','i-walk-with-ghosts','far lands,kurtjmac'),('hero','2026-12-28 16:00','nightfall','herobrine,copeland'),('pot','2026-12-29 16:00','vanguard','technoblade,hypixel skyblock'),('alpha','2026-12-30 16:00','signal-to-noise','lost media,minecraft alpha'),('pig','2026-12-31 16:00','computations','creeper,notch'),('phil','2027-01-01 16:00','the-long-dark','philza,hardcore'),('title','2027-01-02 16:00','discovery','minecraft seed,title screen'),('red','2027-01-03 16:00','machina','redstone,chungus 2'),('poem','2027-01-04 16:00','tears-in-rain','end poem,julian gough'),('aut','2027-01-05 16:00',None,'autcraft,minecraft server')]
def item(k):
    k,when,m,tags=next(q for q in Q if q[0]==k);t,d=post.yt(k,post.mus(m) if m else 'Music: "Dreamy Flashback" by Kevin MacLeod, incompetech.com, CC BY 4.0')
    return dict(id=k,when_utc=when,video_url=RAW+k+'.mp4',title=t,description=d,tags=['minecraft']+tags.split(','),tiktok=post.tk(k))
if __name__=='__main__':
    if len(sys.argv)>1: print(json.dumps(item(sys.argv[1]),indent=1,ensure_ascii=False))
    else: [print(*q[:2]) for q in Q]
