"""Builds the 5 scroll-effect versions of the Duel design from base.html."""
from pathlib import Path
D = Path(__file__).parent
base = (D / "base.html").read_text()
base = base.replace("<script>for(const i of document.querySelectorAll('img'))i.src=i.getAttribute('src');</script>\n", "")
KITS = [("sword","Sword"),("axe","Axe"),("mace","Mace"),("crystal","Crystal"),("uhc","UHC"),("pot","Pot"),("nethpot","NethPot"),("sumo","Sumo")]
ITEMS = '<div class="it" id="sw"><img src="../assets/items/sword.png" alt=""></div>\n<div class="it" id="mc"><img src="../assets/items/mace.png" alt=""></div>'
grid = '<div class="row8">' + "".join(f'<div class="slot" data-k="{k}"><img src="../assets/items/{k}.png" alt=""><span>{n}</span></div>' for k, n in KITS) + "</div>"
cards = "".join(f'<div class="card"><img src="../assets/items/{k}.png" alt=""><b>{n}</b></div>' for k, n in KITS)
marquee = f'<div class="mq"><div class="trk">{cards}{cards}</div></div><div class="mq"><div class="trk rev">{cards}{cards}</div></div>'
COMMON_CSS = ".it img{width:100%;display:block;image-rendering:pixelated}.it{filter:none}.it img{filter:drop-shadow(0 12px 18px #0006)}"

FX = {
"dock": dict(name="Dock", kits=grid, inside=False, css="", js="""
  const dock=(el,id,turn)=>{const t=document.querySelector(`[data-k="${id}"] img`);gsap.set(t,{opacity:0});
    const tr=()=>{const r=t.getBoundingClientRect();return{x:r.left+scrollX+r.width/2,y:r.top+scrollY+r.height/2,w:r.width}};
    gsap.to(el,{x:()=>tr().x-(el.offsetLeft+el.offsetWidth/2),y:()=>tr().y-(el.offsetTop+el.offsetHeight/2),scale:()=>tr().w/el.offsetWidth,rotate:turn,ease:'power2.inOut',
      scrollTrigger:{trigger:'#vs',start:'top top',endTrigger:'#kits',end:'center 60%',scrub:1.2,invalidateOnRefresh:true,
        onLeave:()=>gsap.to(t.parentNode,{scale:1.12,borderColor:'#E3172B',duration:.25,yoyo:true,repeat:1}) }});};
  dock(sw,'sword',-360);dock(mc,'mace',360);"""),
"clash": dict(name="Clash", kits=grid, inside=True, css=".flash{position:absolute;inset:0;z-index:5;pointer-events:none;opacity:0;background:radial-gradient(circle at 50% 42%,#fff 0,#ff8a95 8%,#E3172B55 25%,transparent 55%)}", js="""
  const cx=el=>innerWidth/2-(el.offsetLeft+el.offsetWidth/2);
  const tl=gsap.timeline({scrollTrigger:{trigger:'#vs',start:'top top',end:'+=130%',pin:true,scrub:1,invalidateOnRefresh:true}});
  tl.to(sw,{x:()=>cx(sw)-30,y:()=>innerHeight*.12,rotate:45,scale:1.25,ease:'power2.in'},0)
    .to(mc,{x:()=>cx(mc)+30,y:()=>innerHeight*.12,rotate:-45,scale:1.25,ease:'power2.in'},0)
    .to('.mid span',{scale:1.4,ease:'power2.in'},0)
    .to('.flash',{opacity:1,duration:.12},'>-0.02').to('.vs',{x:12,duration:.03,repeat:5,yoyo:true},'<')
    .to('.flash',{opacity:0,duration:.3})
    .to([sw,mc],{scale:0,opacity:0,duration:.3},'<')
    .to('.mid span',{scale:6,opacity:0,duration:.4},'<')
    .to('.side>*',{y:-40,opacity:0,stagger:.01,duration:.3},'<');"""),
"follow": dict(name="Follow", kits=grid, inside=False, css="", js="""
  const edge=el=>el===sw?-(el.offsetLeft)+8:innerWidth-(el.offsetLeft+el.offsetWidth)-8;
  [sw,mc].forEach((el,i)=>{
    gsap.to(el,{x:()=>edge(el),scale:.5,rotate:i?-30:30,ease:'power2.inOut',scrollTrigger:{trigger:'#vs',start:'top top',end:'bottom 30%',scrub:1,invalidateOnRefresh:true}});
    gsap.to(el,{y:()=>document.documentElement.scrollHeight-innerHeight+innerHeight*.3,ease:'none',scrollTrigger:{start:0,end:'max',scrub:i?2.2:1.4,invalidateOnRefresh:true}});});
  const tilt=gsap.quickTo('.it img','rotate',{duration:.4,ease:'power3'});
  ScrollTrigger.create({onUpdate:s=>{tilt(gsap.utils.clamp(-35,35,s.getVelocity()/40));clearTimeout(window._t);window._t=setTimeout(()=>tilt(0),120)}});"""),
"marquee": dict(name="Infinite", kits=marquee, inside=False,
  css=".mq{overflow:hidden;margin:0 calc(-1*max(5vw,16px)) 14px;padding:4px 0}.trk{display:flex;gap:14px;width:max-content}.card{width:200px;flex:none;aspect-ratio:1;border:1px solid #27272a;border-radius:14px;background:#0c0c0d;display:grid;place-items:center;align-content:center;gap:8px}.card img{width:46%;image-rendering:pixelated}.card b{font:700 30px Teko;text-transform:uppercase}.mq:nth-child(3) .card{background:#E3172B;border-color:#E3172B}@media(max-width:760px){.card{width:140px}}",
  js="""
  const loops=[...document.querySelectorAll('.trk')].map((t,i)=>gsap.fromTo(t,{xPercent:i?-50:0},{xPercent:i?0:-50,repeat:-1,ease:'none',duration:26}));
  let dir=1;ScrollTrigger.create({onUpdate:s=>{dir=s.direction;const v=Math.abs(s.getVelocity());loops.forEach(l=>{gsap.to(l,{timeScale:dir*(1+v/250),duration:.2,overwrite:true});gsap.to(l,{timeScale:dir,duration:1.2,delay:.25,overwrite:false})})}});
  const tgt=()=>{const r=document.querySelector('.mq').getBoundingClientRect();return r.top+scrollY+r.height/2};
  [sw,mc].forEach((el,i)=>gsap.to(el,{y:()=>tgt()-(el.offsetTop+el.offsetHeight/2),x:()=>(i?-1:1)*innerWidth*.18,scale:.35,rotate:i?-540:540,opacity:0,ease:'power2.in',
    scrollTrigger:{trigger:'#vs',start:'top top',endTrigger:'.mq',end:'center 55%',scrub:1,invalidateOnRefresh:true}}));
  gsap.from('.mq',{scale:.9,opacity:0,stagger:.15,scrollTrigger:{trigger:'#kits',start:'top 75%'}});"""),
"zoom": dict(name="Zoom", kits=grid, inside=True,
  css=".b{z-index:1}.behind{position:absolute;inset:0;z-index:0;display:grid;place-items:center;background:radial-gradient(50% 50% at 50% 50%,#E3172B40,#000)}.behind img{width:min(560px,70vw)}",
  js="""
  const tl=gsap.timeline({scrollTrigger:{trigger:'#vs',start:'top top',end:'+=150%',pin:true,scrub:1}});
  tl.to(sw,{scale:5,x:-innerWidth*.3,y:innerHeight*.2,rotate:-60,opacity:0,ease:'power2.in'},0)
    .to(mc,{scale:5,x:innerWidth*.3,y:innerHeight*.2,rotate:60,opacity:0,ease:'power2.in'},0)
    .to('.mid span',{scale:14,opacity:0,ease:'power2.in'},0)
    .to('.a',{xPercent:-110,ease:'power3.inOut'},.15).to('.b',{xPercent:110,ease:'power3.inOut'},.15)
    .from('.behind img',{scale:.4,opacity:0,ease:'power3.out'},.35);"""),
}
order = ["dock", "clash", "follow", "marquee", "zoom"]
for n, key in enumerate(order, 1):
    f = FX[key]
    html = base.replace("{{NAME}}", f["name"]).replace("{{CSS}}", COMMON_CSS + f["css"]).replace("{{KITS}}", f["kits"]).replace("{{FX}}", f["js"].strip())
    html = html.replace("gsap.from([sw,mc],", "gsap.from(['#sw img','#mc img'],")
    old = '<img class="it" id="sw" src="../assets/items/sword.png" alt="">\n<img class="it" id="mc" src="../assets/items/mace.png" alt="">\n'
    html = html.replace(old, "" if f["inside"] else ITEMS + "\n")
    extra = (ITEMS + ('\n<div class="flash"></div>' if key == "clash" else "") + ('\n<div class="behind"><img src="../assets/logo.png" alt=""></div>' if key == "zoom" else "")) if f["inside"] else ""
    html = html.replace('<section class="vs" id="vs">', '<section class="vs" id="vs">' + extra)
    (D / f"fx{n}-{key}.html").write_text(html)
    print("wrote", f"fx{n}-{key}.html")
