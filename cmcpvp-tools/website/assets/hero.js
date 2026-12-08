// Home hero: the mace charges, smashes the seam and sets off a Minecraft TNT explosion,
// which opens onto the replay; then the sword and mace drop into the hotbar.
(() => {
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const vid = $('#vid'), rnd = (a, b) => a + Math.random() * (b - a);

// explosion sprites (16-frame sheet from the game) and block debris
const booms = [['46vmin', 0, 0], ['28vmin', -14, -8], ['26vmin', 15, -10], ['22vmin', 10, 8], ['24vmin', -10, 9], ['20vmin', -22, 1], ['21vmin', 23, 2], ['18vmin', 2, -18], ['20vmin', -3, 15]];
const blocks = ['dirt', 'grass', 'stone'];
$('#smash').innerHTML =
  booms.map(([sz, x, y]) => `<i class="fx boom" style="--s:${sz};left:calc(50% + ${x}vmin);top:calc(60% + ${y}vmin)"></i>`).join('') +
  Array.from({ length: 30 }, (_, i) => `<i class="fx deb" style="--d:${12 + (i % 4) * 5}px;background-image:url(assets/fx/${blocks[i % 3]}.png);background-position:${(i * 37 % 4) * 33.33}% ${(i * 53 % 4) * 33.33}%"></i>`).join('');
$('#mgs').innerHTML = Array.from({ length: 12 }, () => '<i class="mg"></i>').join('');

let built = false, triggers = [];
const build = () => {
  built = true;
  const W = () => innerWidth, H = () => innerHeight, wide = () => innerWidth > 860, sw = $('#sw'), mc = $('#mc');
  const iw = el => el.offsetWidth;
  const home = {
    sw: () => wide() ? { x: W() * .43 - iw(sw) / 2, y: H() * .76 - iw(sw) / 2, r: -24 } : { x: W() - iw(sw) - 22, y: H() * .3, r: -18 },
    mc: () => wide() ? { x: W() * .57 - iw(mc) / 2, y: H() * .76 - iw(mc) / 2, r: 24 } : { x: W() - iw(mc) - 22, y: H() * .5, r: 18 }
  };
  const slot = i => { const s = $(`#hot .sl[data-i="${i}"]`), r = s.getBoundingClientRect(), st = $('#stage').getBoundingClientRect(); return { x: r.left - st.left + r.width / 2, y: r.top - st.top + r.height / 2, w: r.width }; };
  const place = (el, p) => gsap.set(el, { x: p.x, y: p.y, rotate: p.r });
  place(sw, home.sw()); place(mc, home.mc());
  gsap.set('#player', { xPercent: -50, yPercent: () => wide() ? -54 : -50 });

  // entrance
  gsap.from('.a', { xPercent: -100, duration: 1, ease: 'expo.out' }); gsap.from('.b', { xPercent: 100, duration: 1, ease: 'expo.out' });
  gsap.from('.half > *', { y: 24, opacity: 0, stagger: .06, delay: .45, duration: .7, ease: 'power3.out' });
  gsap.from('#sw img', { x: -160, rotate: -200, opacity: 0, duration: 1.1, delay: .5, ease: 'back.out(1.4)' });
  gsap.from('#mc img', { x: 160, rotate: 200, opacity: 0, duration: 1.1, delay: .6, ease: 'back.out(1.4)' });
  gsap.to('.it img', { y: -8, duration: 2.2, ease: 'sine.inOut', yoyo: true, repeat: -1, stagger: .4 });

  const p = { t: 0 }, vt = () => vid.duration || 9.6;
  const box2 = () => { if (wide()) { const w = W() * .48; return { w, x: W() * .05 + w / 2 - W() / 2, y: 0 }; } const w = W() - 24; return { w, x: 0, y: -H() * .14 }; };
  const tl = gsap.timeline({ defaults: { ease: 'power2.inOut' }, scrollTrigger: { trigger: '#stage', start: 'top top', end: '+=800%', pin: true, scrub: 1, invalidateOnRefresh: true } });
  // 1. the mace charges: it rises over the seam while enchant and crit particles gather
  tl.to('#hint', { opacity: 0, duration: .2 }, 0)
    .to(sw, { x: () => home.sw().x - W() * .08, rotate: -45, duration: .8 }, 0)
    .to(mc, { x: () => W() / 2 - iw(mc) / 2, y: () => H() * .14 - iw(mc) / 2, rotate: -150, scale: 1.25, duration: 1 }, 0)
    .fromTo('.mg', { x: () => rnd(-110, 110), y: () => rnd(-110, 110), opacity: 0 }, { x: 0, y: 0, opacity: 1, duration: .28, stagger: { each: .025, repeat: 2 }, ease: 'power1.in', immediateRender: false }, .2)
  // 2. the smash
    .to(mc, { y: () => H() * .6 - iw(mc) * .85, rotate: -30, scale: 1.4, duration: .22, ease: 'power4.in' }, 1.05)
    .addLabel('hit', 1.3)
    .to('#flash', { opacity: .55, duration: .02 }, 'hit').to('#flash', { opacity: 0, duration: .25, ease: 'steps(4)' }, 'hit+=.04')
    .to('.mg', { opacity: 0, duration: .05 }, 'hit')
    .fromTo('.boom', { opacity: 1, backgroundPosition: '0% 0%' }, { backgroundPosition: '100% 0%', duration: .5, ease: 'steps(15)', stagger: .035, immediateRender: false }, 'hit')
    .to('.boom', { opacity: 0, duration: .01, stagger: .035 }, 'hit+=.51')
    .fromTo('#stage', { x: 0 }, { x: 12, duration: .03, repeat: 9, yoyo: true, ease: 'steps(1)' }, 'hit')
  // 3. the split screen is blown apart onto the replay
    .to('.a', { xPercent: -115, rotate: -3, duration: .9, ease: 'power3.in' }, 'hit+=.1')
    .to('.b', { xPercent: 115, rotate: 3, duration: .9, ease: 'power3.in' }, 'hit+=.1')
    .to(sw, { x: () => -iw(sw) * 1.4, y: () => H() * .1, rotate: -260, duration: .8, ease: 'power2.in' }, 'hit+=.08')
    .to(mc, { x: () => W() + iw(mc) * .4, y: () => H() * .05, rotate: 200, scale: 1, duration: .9, ease: 'power2.in' }, 'hit+=.12');
  $$('.deb').forEach(d => {
    const vx = () => rnd(-42, 42) * Math.min(W(), H()) / 100, up = () => rnd(10, 34) * Math.min(W(), H()) / 100;
    tl.fromTo(d, { x: 0, opacity: 1 }, { x: vx, duration: .95, ease: 'none', immediateRender: false }, 'hit')
      .fromTo(d, { y: 0, rotate: 0 }, { y: () => -up(), rotate: () => rnd(-180, 180), duration: .35, ease: 'power2.out', immediateRender: false }, 'hit')
      .to(d, { y: () => H() * .5, duration: .6, ease: 'power2.in' }, 'hit+=.35')
      .to(d, { opacity: 0, duration: .01 }, 'hit+=.95');
  });
  tl.fromTo('#player', { opacity: 0, scale: .8 }, { opacity: 1, scale: 1, duration: .7, ease: 'power3.out' }, 'hit+=.5')
    .to('#tc', { opacity: 1, duration: .3 }, 'hit+=.85')
  // 4. scroll drives the replay frame by frame
    .to(p, { t: 1, duration: 5.4, ease: 'none', onUpdate: () => { const t = p.t * (vt() - .05); if (Math.abs(vid.currentTime - t) > .01) vid.currentTime = t; $('#tcode').textContent = '0:0' + Math.floor(t); $('#tcbar').style.width = p.t * 100 + '%'; } }, 2.4);
  [['#c1', 2.6], ['#c2', 4.4], ['#c3', 6.2]].forEach(([c, t]) => tl.fromTo(c, { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: .35, ease: 'power3.out', immediateRender: false }, t).to(c, { opacity: 0, y: -14, duration: .3, ease: 'power2.in' }, t + 1.3));
  // 5. the replay moves aside; the server info and the hotbar come in
  tl.to('#tc', { opacity: 0, duration: .3 }, 8)
    .to('#player', { x: () => box2().x, y: () => box2().y, width: () => box2().w, scale: 1, duration: 1, ease: 'power3.inOut' }, 8)
    .set('#info', { visibility: 'visible' }, 8.3)
    .fromTo('#info', { opacity: 0 }, { opacity: 1, duration: .5, immediateRender: false }, 8.3)
    .fromTo('#info > *', { y: 24 }, { y: 0, stagger: .05, duration: .5, immediateRender: false }, 8.3)
  // 6. the sword and the mace drop into their hotbar slots
    .fromTo(sw, { x: () => -iw(sw) * 1.4, y: () => slot(0).y - H() * .35, rotate: -200, scale: 1 }, { x: () => slot(0).x - iw(sw) / 2, y: () => slot(0).y - iw(sw) / 2, rotate: 0, scale: () => slot(0).w * .78 / iw(sw), duration: .8, ease: 'power3.out', immediateRender: false }, 9)
    .set('#hot .sl[data-i="0"] img', { opacity: 1 }, 9.8).set(sw, { opacity: 0 }, 9.8)
    .fromTo('#hot .sl[data-i="0"] .slf', { opacity: .9 }, { opacity: 0, duration: .3, immediateRender: false }, 9.8)
    .fromTo('#hot .sl[data-i="0"] img', { scale: 1.5 }, { scale: 1, duration: .3, ease: 'back.out(3)', immediateRender: false }, 9.8)
    .fromTo(mc, { x: () => W() + iw(mc) * .4, y: () => slot(2).y - H() * .4, rotate: 220, scale: 1 }, { x: () => slot(2).x - iw(mc) / 2, y: () => slot(2).y - iw(mc) / 2, rotate: 0, scale: () => slot(2).w * .78 / iw(mc), duration: .8, ease: 'power3.out', immediateRender: false }, 9.4)
    .set('#hot .sl[data-i="2"] img', { opacity: 1 }, 10.2).set(mc, { opacity: 0 }, 10.2)
    .fromTo('#hot .sl[data-i="2"] .slf', { opacity: .9 }, { opacity: 0, duration: .3, immediateRender: false }, 10.2)
    .fromTo('#hot .sl[data-i="2"] img', { scale: 1.5 }, { scale: 1, duration: .3, ease: 'back.out(3)', immediateRender: false }, 10.2)
    .to({}, { duration: .7 });
  triggers.push(tl.scrollTrigger);
  vid.load();

  // below the hero
  const rev = (sel, trig, vars) => { const t = gsap.from(sel, { y: 36, opacity: 0, stagger: .08, duration: .7, ease: 'power3.out', ...vars, scrollTrigger: { trigger: trig, start: 'top 82%' } }); triggers.push(t.scrollTrigger); };
  rev('.wd', '#widgets');
  rev('.pcard', '#podium', { y: 60 });
  rev('.js', '#journey');
  rev('.ladder span', '.ladder', { y: 16, stagger: .03 });
  rev('.ncard', '#newsSwiper');
  rev('.band > *', '.band');
  rev('.end > *', '.end');

  // journey: a path through the five steps that draws as you scroll
  const jpath = () => {
    const box = $('#journey').getBoundingClientRect(), pts = $$('.js .n').map(n => { const r = n.getBoundingClientRect(); return [r.left - box.left + r.width / 2, r.top - box.top + r.height / 2]; });
    if (!pts.length) return 0;
    let d = `M${pts[0][0]},${pts[0][1]}`;
    for (let i = 1; i < pts.length; i++) { const [x0, y0] = pts[i - 1], [x1, y1] = pts[i], mx = (x0 + x1) / 2; d += ` C${mx},${y0} ${mx},${y1} ${x1},${y1}`; }
    $('#jline').setAttribute('d', d); $('#jbg').setAttribute('d', d);
    const L = $('#jline').getTotalLength(); $('#jline').style.strokeDasharray = L; return L;
  };
  const jt = gsap.fromTo('#jline', { strokeDashoffset: () => jpath() }, { strokeDashoffset: 0, ease: 'none', scrollTrigger: { trigger: '#journey', start: 'top 75%', end: 'bottom 55%', scrub: true, invalidateOnRefresh: true } });
  triggers.push(jt.scrollTrigger);
  ScrollTrigger.refresh();
};

window.HERO = {
  on() {
    if (still || !window.gsap) { const i = $('#info'); i.style.opacity = 1; i.style.visibility = 'visible'; vid.controls = true; $$('#hot .sl img').forEach(x => x.style.opacity = 1); return; }
    if (!built) build(); else { triggers.forEach(t => t && t.enable()); ScrollTrigger.refresh(); }
  },
  off() { triggers.forEach(t => t && t.disable()); }
};
window.APP && APP.start();
})();
