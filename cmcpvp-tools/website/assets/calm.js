// Normal mode. The first time a visitor scrolls the whole home intro (hero + the three scenes)
// to the end, a splash potion is thrown at the screen: it shatters, its splash spreads over the
// page pixel by pixel, and while it covers everything the site switches to a normal page with no
// scroll animations. The splash then breaks apart outward and the new page is underneath.
// Remembered in localStorage; "Replay intro" brings the scroll intro back.
(() => {
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const root = document.documentElement, KEY = 'cm_calm';
const isCalm = () => root.classList.contains('calm');
const rnd = (a, b) => a + Math.random() * (b - a);

const css = document.createElement('style');
css.textContent = `
.calm #scenes{display:none}
.calm #stage .half,.calm #smash,.calm #sw,.calm #mc,.calm #hint,.calm #flash{display:none!important}
.calm #stage{transform:none!important;background:transparent;height:92vh;height:92svh}
@media (max-width:860px){.calm #info p{display:block;font-size:15px;margin:0 auto 18px;max-width:340px}}
.calm #info{opacity:1!important;visibility:visible!important}
.calm #info > *{transform:none!important}
.calm #hot .sl img{opacity:1!important;transform:none!important}
.calm #hot .slf{opacity:0!important}
.calm .mo{opacity:1;filter:none;translate:none;scale:none;rotate:none}
#potfx{position:fixed;inset:0;z-index:9999;overflow:hidden;cursor:wait}
#potfx i{position:absolute;left:0;top:0;display:block}
#potfx .pot{width:64px;height:64px;image-rendering:pixelated;position:absolute;left:0;top:0;filter:drop-shadow(0 6px 10px #0009)}
.calmtoast{position:fixed;left:50%;bottom:22px;z-index:9000;translate:-50% 0;display:flex;align-items:center;gap:12px;padding:10px 10px 10px 16px;
  border-radius:14px;background:#0f0f11;border:1px solid #ffffff1f;box-shadow:0 20px 40px -12px #000;font:500 14px Inter;color:#d4d4d8;white-space:nowrap}
.calmtoast img{width:22px;image-rendering:pixelated}
.calmtoast button{font:600 13px Inter;color:#fff;background:#E3172B;border:0;border-radius:9px;padding:8px 12px;cursor:pointer}
@media (max-width:520px){.calmtoast{white-space:normal;width:calc(100vw - 24px);bottom:12px}}
.replay-intro{margin-top:14px;font:600 13px Inter;color:#a1a1aa;background:none;border:1px solid #ffffff1f;border-radius:9px;padding:8px 12px;cursor:pointer}
.replay-intro:hover{color:#fff;border-color:#ffffff40}`;
document.head.appendChild(css);

const replay = () => { try { localStorage.removeItem(KEY); } catch { } location.hash = '#home'; location.reload(); };
const footerLink = () => {
  if (document.querySelector('.replay-intro')) return;
  const f = document.querySelector('footer .wrap'); if (!f) return;
  const b = document.createElement('button'); b.className = 'replay-intro'; b.textContent = 'Replay the scroll intro'; b.onclick = replay; f.appendChild(b);
};

// switch everything to the normal page (runs while the splash covers the screen)
const goCalm = () => {
  try { localStorage.setItem(KEY, '1'); } catch { }
  root.classList.add('calm');
  window.HERO && HERO.kill && HERO.kill();
  window.SCENES && SCENES.kill && SCENES.kill();
  window.MOTION && MOTION.stop && MOTION.stop();
  if (window.ScrollTrigger) ScrollTrigger.refresh();
  window.lenis ? lenis.scrollTo(0, { immediate: true, force: true }) : scrollTo(0, 0);
  footerLink();
};

const toast = () => {
  const t = document.createElement('div'); t.className = 'calmtoast'; t.setAttribute('role', 'status');
  t.innerHTML = `<img src="assets/items/pot.png" alt=""><span>Intro done. Scroll animations are off.</span><button type="button">Replay intro</button>`;
  t.querySelector('button').onclick = replay; document.body.appendChild(t);
  gsap.fromTo(t, { y: 140, rotation: -4 }, { y: 0, rotation: 0, duration: .7, ease: 'back.out(1.7)' });
  gsap.to(t, { y: 160, duration: .5, ease: 'power3.in', delay: 7, onComplete: () => t.remove() });
};

// the splash potion
const RED = ['#E3172B', '#ff3b4e', '#c20e1e', '#9c0b18', '#ff5a6a', '#b5121f'];
const throwPotion = () => {
  const L = document.createElement('div'); L.id = 'potfx'; L.setAttribute('aria-hidden', 'true'); document.body.appendChild(L);
  window.lenis && lenis.stop();
  const W = innerWidth, H = innerHeight, ix = W / 2, iy = H * .5;
  const pot = document.createElement('img'); pot.className = 'pot'; pot.src = 'assets/items/pot.png'; L.appendChild(pot);
  const px = (x, y, s, c) => { const p = document.createElement('i'); Object.assign(p.style, { width: s + 'px', height: s + 'px', background: c }); L.appendChild(p); gsap.set(p, { x, y }); return p; };

  const tl = gsap.timeline({ onComplete: () => { L.remove(); window.lenis && lenis.start(); toast(); } });
  // 1. the throw: an arc from the bottom right corner, spinning, dropping swirl particles behind it
  let f = 0;
  tl.set(pot, { x: W * .86, y: H + 20, rotation: 0 })
    .to(pot, { x: ix - 32, duration: .95, ease: 'none', onUpdate: () => {
      if (f++ % 3) return; const r = pot.getBoundingClientRect(), p = px(r.left + 28, r.top + 28, rnd(4, 8), RED[f % RED.length]);
      gsap.to(p, { y: '-=' + rnd(10, 40), x: '+=' + rnd(-14, 14), scale: 0, duration: rnd(.5, .9), ease: 'power1.out', onComplete: () => p.remove() });
    } }, 0)
    .to(pot, { y: H * .16, duration: .5, ease: 'power2.out' }, 0)
    .to(pot, { y: iy - 32, duration: .45, ease: 'power2.in' }, .5)
    .to(pot, { rotation: -620, duration: .95, ease: 'none' }, 0)
    .to(pot, { scale: 1.35, duration: .06 }, .95).set(pot, { display: 'none' }, 1.01);

  // 2. the bottle shatters into glass shards
  for (let i = 0; i < 22; i++) {
    const s = px(ix, iy, rnd(5, 11), ['#e8f3ff', '#ffffff', '#cfe0f5', '#f6b8c0'][i % 4]); gsap.set(s, { opacity: 0 });
    const vx = rnd(-1, 1) * Math.min(W, 700) * .32, up = rnd(60, 220);
    tl.set(s, { opacity: 1 }, 1)
      .to(s, { x: ix + vx, duration: 1, ease: 'none' }, 1)
      .to(s, { y: iy - up, rotation: rnd(-360, 360), duration: .38, ease: 'power2.out' }, 1)
      .to(s, { y: H + 30, duration: .62, ease: 'power2.in' }, 1.38);
  }

  // 3. the splash spreads over the screen pixel by pixel, outward from where the bottle broke
  const S = Math.max(34, Math.round(Math.min(W, H) / 13)), cols = Math.ceil(W / S), rows = Math.ceil(H / S), cells = [];
  let far = 0;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const x = c * S, y = r * S, d = Math.hypot(x + S / 2 - ix, y + S / 2 - iy); far = Math.max(far, d);
    const e = px(x, y, S + 1, RED[(r * 7 + c * 3 + (r * c) % 5) % RED.length]); e.d = d; cells.push(e);
  }
  gsap.set(cells, { scale: 0, rotation: 45 });
  cells.forEach(e => tl.to(e, { scale: 1, rotation: 0, duration: .32, ease: 'back.out(2)' }, 1.02 + e.d / far * .6 + rnd(0, .06)));
  // the splash settles into one colour so the swap underneath is never seen
  tl.to(cells, { background: '#b5121f', duration: .25 }, 1.75)
    .call(goCalm, null, 2.02)
  // 4. it breaks apart outward and the normal page is underneath
    .addLabel('open', 2.15);
  cells.forEach(e => tl.to(e, { scale: 0, rotation: -45, duration: .38, ease: 'power3.in' }, 'open+=' + (e.d / far * .55 + rnd(0, .05))));
  // swirl particles rising off the page, like a potion effect
  for (let i = 0; i < 34; i++) {
    const p = px(rnd(0, W), rnd(H * .3, H), rnd(5, 10), RED[i % RED.length]); gsap.set(p, { scale: 0 });
    tl.to(p, { scale: 1, duration: .2 }, 'open+=' + rnd(.1, .7))
      .to(p, { y: '-=' + rnd(80, 220), x: '+=' + rnd(-30, 30), rotation: rnd(-90, 90), duration: rnd(.9, 1.4), ease: 'power1.out' }, '<')
      .to(p, { scale: 0, duration: .35, ease: 'power2.in' }, '>-.35');
  }
};

// already in normal mode from an earlier visit
if (isCalm()) { addEventListener('DOMContentLoaded', footerLink); footerLink(); return; }
if (still || !window.gsap || !window.ScrollTrigger) return;

// watch for the end of the intro: the sword forge scene scrolled to its last frame
let fired = false;
const check = () => {
  if (fired || isCalm() || !(window.APP && APP.view && APP.view() === 'home')) return;
  const t = ScrollTrigger.getAll().find(s => s.pin && s.pin.id === 'scForge');
  if (t && t.progress > .985) { fired = true; throwPotion(); }
};
addEventListener('scroll', check, { passive: true });
window.lenis && lenis.on('scroll', check);
})();
