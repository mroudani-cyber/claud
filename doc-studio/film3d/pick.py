"""which picture each shot gets.  A picture does not come back for three minutes, is not used more than four times, and a word only gets a picture with something solid to stand behind."""
import json,sys,os,numpy as np,multiprocessing as mp;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import plates
W_='day_0 day_1 day_2 day_3 day_5 day_6 night_1 night_2 night_3 night_4 night_5 mesa_0 mesa_1 mesa_2 mesa_3 mesa_5 mesa_7 snow_0 snow_1 snow_2 snow_4 snow_6 snow_7 desert_0 desert_2 desert_6 theend_0 theend_1 theend_4 theend_5 theend_6 theend_7'.split();NE='nether_0 nether_1 nether_2 nether_3 nether_4 nether_5 nether_6'.split()
G=sorted(set(v for k,v in plates.N.items() if k not in('mask',)))+['Q934KcLk9gM_3']
PIN=set('Title|THE MASK|SEEDS|JULY 2019|42|FORTY-TWO PEARLS|LUCK|50 / 50|THE BOAT|THE HUNGER BAR|THE DEAL|FURNACE|FIVE|THE RAW FILES|HIS WORD|APRIL 23, 2021|14164|CLOSED|ONE CUT|HIS ANSWER|IS THIS REAL|UNCUT_'.split('|'));SAY=('Dream would get trapped','The team also says that a furnace','In the third recording, Sapnap','In the middle of the chase','Dart Spark thinks','In the second one, he takes')
def fam(p): return p.rsplit('_',1)[0]
def score(a):
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import film as F,plate
    f=F.Film(180);o=[]
    for ix,pics in a:
        q=f.Q[ix]
        for p in pics:
            q['plate']['pic']=p
            try: s=plate.PlateScene(f.g,q);o.append((ix,p,s.score,s.behind));s.free()
            except Exception as e: o.append((ix,p,-9.,'none'))
    return o
if __name__=='__main__':
    plates.PICK.unlink(missing_ok=True);import film as F
    S=F.scenes()[0];A=W_+G;J=[]
    # every word tries a dozen pictures
    r=np.random.default_rng(5)
    for ix,q in enumerate(S):
        if q['room']=='plate' and q['plate'].get('key') and q['plate']['old'] not in PIN and not(q['plate']['old']=='UNCUT' and q['a']>1600):
            p=q['plate']['pic'];ne=p in NE;c=NE if ne else [p]+[x for x in A if fam(x)==fam(p) and x!=p][:3]+list(r.permutation([x for x in A if fam(x)!=fam(p)])[:16]);J.append((ix,c))
    J=sorted(J,key=lambda j:j[0]);n=4
    with mp.get_context('spawn').Pool(n) as P: R=sum(P.map(score,[J[i::n] for i in range(n)]),[])
    json.dump(R,open('out/scores.json','w'))
    SC={(i,p):(s,b) for i,p,s,b in R};last={};cnt={};K={};prev=[];tot=0
    # pinned uses are known beforehand
    PU=[]
    for ix,q in enumerate(S):
        if q['room']!='plate': continue
        p=q['plate']
        if ix not in dict(J) and (p.get('key') or (p['pic'] not in G) or any(getattr(q['S'][0]['o'],'say','').startswith(x) for x in SAY)): PU.append((q['a'],p['pic'],ix))
    pin={i for _,_,i in PU}
    for ix,q in enumerate(S):
        if q['room']!='plate': continue
        t=q['a'];p=q['plate'];o=p['pic']
        if ix in pin: c=o
        else:
            D=dict(J).get(ix) or ([o]+G+W_)
            def cost(x):
                g=min([t-last.get(x,-999)]+[abs(a-t) for a,y,_ in PU if y==x]);sc,b=SC.get((ix,x),(0.,'figure'));k=max(0,200-g)*.05+max(0,cnt.get(x,0)-2)*2.5+(3. if x in W_ and not p.get('key') else 0)-(1.2 if x==o else 0)+(4 if fam(x) in prev[-1:] else 1.5 if fam(x) in prev[-3:] else 0)
                if p.get('key'): k+=max(0,-sc-.4)*2.2+(6 if b!='figure' and not p.get('item') else 0)
                return k
            c=min(D,key=cost);tot+=cost(c)
        if c!=o: K[p['sid']]=c
        last[c]=t;cnt[c]=cnt.get(c,0)+1;prev.append(fam(c))
    plates.PICK.write_text(json.dumps(K,indent=0,sort_keys=True));print(len(K),'changed; most used',sorted(cnt.items(),key=lambda x:-x[1])[:8],'cost',round(tot,1))
