// Home scroll scenes, right after the hero: Live Dashboard, Ping Globe, Pixel Forge.
// Each one loops on its own while you look at it, and is pinned and scrubbed by the scroll.
// Scenes never cut to each other:
//   hero -> dashboard   the dashboard comes up small and grows to its normal size
//   dashboard -> globe  the "Playing now" card grows until it fills the screen black,
//                       then the black shrinks into the first ping row on the globe's list
//   globe -> forge      the globe explodes into dots, and blocks fly in from both sides to forge the sword
(() => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const root = $('#scenes');
if (!root) return;
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const rnd = (a, b) => a + Math.random() * (b - a), pick = a => a[Math.floor(Math.random() * a.length)];
const el = (h, parent) => { const t = document.createElement('template'); t.innerHTML = h.trim(); const n = t.content.firstChild; parent && parent.appendChild(n); return n; };
const M = () => (window.APP && APP.M) || {};
const num = v => { const n = parseInt(v, 10); return isNaN(n) ? '–' : n.toLocaleString('en'); };
const KITS = CM.roleKits;
// real counts: Discord members with each kit role
const KITN = Object.fromEntries(CM.roleKits.map(k => [k.id, ((window.CMDATA || {}).players || []).filter(p => (p.kits || []).includes(k.id)).length]));
const LOC = CM.location;
const css = `
#scenes{position:relative}
.scn{position:relative;height:100vh;min-height:560px;overflow:hidden;background:#000}
.scn-art{position:absolute;left:0;top:0;transform-origin:0 0}
.sc-cap{position:absolute;left:6vw;bottom:9vh;z-index:20;max-width:440px}
.sc-cap h2{font:700 clamp(52px,6vw,96px)/.86 Teko;margin:0;text-transform:uppercase;letter-spacing:.005em}
.sc-cap p{margin:10px 0 0;color:#d4d4d8;font-size:17px;max-width:36ch}
.sc-cap .sc-steps{display:flex;gap:6px;margin-bottom:18px}.sc-cap .sc-steps i{width:28px;height:3px;border-radius:3px;background:#ffffff22;overflow:hidden;position:relative}.sc-cap .sc-steps i::after{content:"";position:absolute;inset:0;background:#E3172B;transform:scaleX(var(--p,0));transform-origin:left}
.sc-cap .acts{display:flex;gap:10px;margin-top:20px;flex-wrap:wrap}
.sc-note{position:absolute;right:6vw;bottom:9vh;z-index:20;font:600 12px Inter;color:#a1a1aa;letter-spacing:.08em;text-transform:uppercase}
.sc-win{border-radius:18px;background:#0f0f11;border:1px solid #ffffff24;box-shadow:0 40px 80px -30px #000}
.sc-k{font:700 12px Inter;color:#a1a1aa;text-transform:uppercase;letter-spacing:.08em}
.sc-px{image-rendering:pixelated}
.sc-twin{position:absolute;z-index:30;pointer-events:none;overflow:hidden;border:1px solid #ffffff24}
.sc-sample{font:600 10px Inter;color:#a1a1aa;border:1px solid #ffffff24;border-radius:5px;padding:2px 6px;margin-left:8px;letter-spacing:.06em}
@media (max-width:860px){.sc-cap{left:18px;right:18px;bottom:6vh}.sc-cap h2{font-size:54px}.sc-cap p{font-size:15px}.sc-note{display:none}}
`;
document.head.appendChild(el(`<style>${css}</style>`));

// three-step caption with progress bars
function caption(scn, steps, extra = '') {
  const c = el(`<div class="sc-cap"><div class="sc-steps">${steps.map(() => '<i></i>').join('')}</div><h2></h2><p></p>${extra}</div>`, scn);
  const h = $('h2', c), p = $('p', c), bars = $$('.sc-steps i', c); let cur = -1;
  const set = i => { if (i === cur) return; cur = i; h.textContent = steps[i][0]; p.textContent = steps[i][1]; if (!still) gsap.fromTo([h, p], { y: 18, opacity: 0, filter: 'blur(6px)' }, { y: 0, opacity: 1, filter: 'blur(0px)', duration: .5, stagger: .06, ease: 'expo.out', overwrite: true }); };
  set(0);
  return prog => { const n = steps.length, i = Math.min(n - 1, Math.floor(prog * n * .999)); set(i); bars.forEach((b, j) => b.style.setProperty('--p', Math.max(0, Math.min(1, prog * n - j)))); };
}

// art is drawn at a fixed design size and scaled to fit; on phones it sits above the caption
const fits = [];
function fit(art, w, h, cx = .6, cy = .5, mw = w, mh = h, mcy = .36, mfrac = .5) {
  const f = () => { const W = innerWidth, H = Math.max(innerHeight, 560), wide = W > 860;
    const s = wide ? Math.min(W * .66 / w, H * .78 / h, 1.15) : Math.min((W - 24) / mw, H * mfrac / mh);
    const x = wide ? W * cx - w * s / 2 : (W - mw * s) / 2, y = wide ? H * cy - h * s / 2 : Math.max(72, H * mcy - mh * s / 2);
    art.style.width = w + 'px'; art.style.height = h + 'px'; art.style.transform = `translate(${x}px,${y}px) scale(${s})`; art._s = s; art._x = x; art._y = y; };
  f(); fits.push(f);
}
addEventListener('resize', () => fits.forEach(f => f()));

const triggers = [];
const pin = (scn, tl, cap, len) => {
  const st = ScrollTrigger.create({ trigger: scn, pin: true, invalidateOnRefresh: true, start: 'top top', end: '+=' + len, scrub: .8, animation: tl, onUpdate: s => cap(Math.min(1, s.progress / .82)) });
  triggers.push(st);
};

/* ───────── 1. LIVE DASHBOARD ───────── */
function dashboard() {
  const scn = el(`<section class="scn" id="scDash" aria-label="Server dashboard"></section>`, root);
  const art = el(`<div class="scn-art" style="perspective:1600px"></div>`, scn); fit(art, 900, 540, .62);
  const w = el(`<div class="sc-win" style="position:absolute;inset:0;display:grid;grid-template-columns:180px 1fr;overflow:hidden;transform-origin:50% 0%">
    <div style="border-right:1px solid #ffffff14;padding:18px;display:flex;flex-direction:column;gap:10px;color:#a1a1aa;font:600 13px Inter"><img src="assets/logo-wide.png" alt="" style="width:120px;margin-bottom:10px"><span style="color:#fff;background:#E3172B22;padding:8px 10px;border-radius:8px;display:flex;align-items:center;gap:8px"><i class="dot on"></i>Live</span><span style="padding:0 10px">Queues</span><span style="padding:0 10px">Tiers</span><span style="padding:0 10px">Events</span></div>
    <div style="padding:20px;display:grid;grid-template-rows:auto 1fr;gap:16px;min-height:0"><div class="stats" style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;transform-style:preserve-3d"></div>
    <div style="display:grid;grid-template-columns:1.3fr 1fr;gap:12px;min-height:0"><div class="sc-win" style="padding:14px;overflow:hidden;background:#141417"><div class="sc-k" style="margin-bottom:10px">Kits</div><div class="rows"></div></div>
    <div class="sc-win" style="padding:14px;background:#141417"><div class="sc-k">Players by kit</div><div class="bars" style="display:flex;align-items:flex-end;gap:8px;height:250px;margin-top:14px"></div></div></div></div></div>`, art);
  // real numbers: Minecraft players, Discord online, Discord members
  const stats = [['Playing now', 'players'], ['Discord online', 'online'], ['Members', 'members']].map(([l, k]) => { const c = el(`<div class="sc-win" style="padding:14px;background:#141417"><div class="sc-k">${l}</div><div style="font:700 48px/1 Teko;margin-top:4px">–</div></div>`, $('.stats', w)); c.k = k; return c; });
  const tick = () => stats.forEach(c => { const v = num(M()[c.k]); if (c.lastChild.textContent !== v) { c.lastChild.textContent = v; if (!still) gsap.fromTo(c.lastChild, { y: -8, opacity: .3 }, { y: 0, opacity: 1, duration: .4 }); } });
  tick(); setInterval(tick, 2000);
  const rows = $('.rows', w), item = id => 'assets/items/' + id + '.png';
  // each kit with its real player count; the highlight walks down the list
  let kr = [], bs = [], hi = 0;
  const step = () => { hi %= kr.length; kr.forEach((r, i) => { r.style.background = i === hi ? '#E3172B22' : '#0f0f11'; r.style.boxShadow = i === hi ? 'inset 0 0 0 1px #E3172B88' : 'none'; }); hi++; };
  const board = (kits, n) => {
    const top = Math.max(1, ...kits.map(k => n[k.id] || 0)); kr.forEach(r => r.remove()); bs.forEach(b => b.parentNode.remove());
    kr = kits.map(k => el(`<div style="display:flex;align-items:center;gap:10px;padding:9px 10px;border-radius:10px;background:#0f0f11;margin-bottom:7px;font:600 14px Inter;transition:background .4s,box-shadow .4s"><img class="sc-px" src="${CM.item(k.id)}" alt="" style="width:22px"><span>${k.name}</span><span style="margin-left:auto;color:#a1a1aa;font-size:12px">${n[k.id] || 0} player${n[k.id] === 1 ? '' : 's'}</span></div>`, rows));
    bs = kits.map(k => el(`<div style="flex:1;display:flex;flex-direction:column;align-items:center;gap:6px;height:100%;justify-content:flex-end"><i style="width:100%;border-radius:6px 6px 2px 2px;background:linear-gradient(#ff3b4e,#9f0f1c);height:${Math.max(4, (n[k.id] || 0) / top * 92)}%"></i><img class="sc-px" src="${CM.item(k.id)}" alt="" style="width:18px"></div>`, $('.bars', w)).firstChild);
    step();
  };
  board(KITS, KITN);
  // the server's own ladders: the eight kits with the most ranked players
  addEventListener('cm-ladders', e => board([...CM.kits].sort((a, b) => (e.detail[b.id] || 0) - (e.detail[a.id] || 0)).slice(0, 8), e.detail));
  if (!still) setInterval(step, 1400);
  const cap = caption(scn, [['Live, all the time', 'Who is playing and who is on the Discord, right now.'], [CM.words(CM.kits.length) + ' kits', 'Each kit has its own ladder, from LT5 to HT1.'], ['Find your kit', 'See which kits the community plays most.']]);
  el(`<div class="sc-note">Live data · refreshes every minute</div>`, scn);
  if (still) return;

  // entry: the dashboard comes up small and grows to its normal size as the scene scrolls into view
  const c0 = stats[0];
  const inn = gsap.timeline({ scrollTrigger: { trigger: scn, start: 'top bottom', end: 'top top', scrub: .6, invalidateOnRefresh: true } })
    .fromTo(w, { scale: .18, y: 260, rotationX: 0, borderRadius: 40 }, { scale: .86, y: 60, rotationX: 22, borderRadius: 18, ease: 'power3.out', duration: 1 }, 0);
  triggers.push(inn.scrollTrigger);

  // exit: a twin of the "Playing now" card, laid exactly over it, grows until it fills the screen black
  //       once it is full screen it becomes a live board: the number big and centred, the other two
  //       live stats and the host city rise under it, and a dotted globe fades in behind (the next scene)
  const tw = el(`<div class="sc-twin" style="opacity:0;background:#141417;border-radius:14px">
    <div class="sc-dg" style="position:absolute;left:50%;top:46%;width:min(120vw,900px);aspect-ratio:1;translate:-50% -50%;border-radius:50%;opacity:0;
      background:radial-gradient(circle,#ffffff2e 1.2px,transparent 1.6px) 0 0/18px 18px;
      -webkit-mask:radial-gradient(circle,#000 30%,transparent 68%);mask:radial-gradient(circle,#000 30%,transparent 68%)"></div>
    <div class="in" style="position:absolute;left:0;top:0;padding:14px;transform-origin:0 0;width:${c0.offsetWidth}px;height:${c0.offsetHeight}px;box-sizing:border-box">${c0.innerHTML}</div>
    <div class="ex" style="position:absolute;left:50%;translate:-50% 0;width:min(560px,92vw);display:flex;flex-direction:column;align-items:center;gap:18px;text-align:center">
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;width:100%">${stats.slice(1).map(c => `<div class="sc-win xs" style="padding:14px 16px;background:#0f0f11"><div class="sc-k">${c.firstChild.textContent}</div><div class="v" style="font:700 40px/1 Teko;margin-top:4px">–</div></div>`).join('')}</div>
      <div class="sc-k" style="display:flex;align-items:center;gap:8px;color:#d4d4d8"><i class="dot on"></i>Live · hosted in ${[LOC.city, LOC.country].filter(Boolean).join(', ')}</div>
    </div></div>`, scn);
  const twIn = tw.querySelector('.in'), ex = tw.querySelector('.ex'), dg = tw.querySelector('.sc-dg'), xs = [...ex.querySelectorAll('.xs')];
  const F = () => rel().width / c0.offsetWidth, BIG = () => Math.min(innerWidth * .62 / c0.offsetWidth, innerHeight * .26 / c0.offsetHeight);
  const CY = () => scn.offsetHeight * .36;
  // the twin always shows the current live numbers
  const sync = () => { twIn.lastElementChild.textContent = c0.lastChild.textContent; xs.forEach((x, i) => x.lastElementChild.textContent = stats[i + 1].lastChild.textContent); };
  sync(); setInterval(sync, 2000);
  const rel = () => { const r = c0.getBoundingClientRect(), b = scn.getBoundingClientRect(); return { left: r.left - b.left, top: r.top - b.top, width: r.width, height: r.height }; };
  const tl = gsap.timeline()
    .to(w, { rotationX: 0, scale: 1, y: 0, duration: 1, ease: 'none' })
    .to(stats, { z: 120, y: -30, scale: 1.08, boxShadow: '0 40px 60px -20px #000', stagger: .1, duration: .6 }, 1.1)
    .to(stats.slice(1), { z: 0, y: 0, scale: 1, boxShadow: '0 0 0 0 #0000', duration: .5 }, 2)
    .to(art, { scale: () => art._s * 1.18, duration: 1 }, 2.2)
    .set(tw, { left: () => rel().left, top: () => rel().top, width: () => rel().width, height: () => rel().height, opacity: 1 }, 3.1)
    .to(tw, { left: 0, top: 0, width: () => innerWidth, height: () => scn.offsetHeight, borderRadius: 0, backgroundColor: '#000', borderColor: '#00000000', duration: .9, ease: 'expo.inOut' }, 3.1)
    .fromTo(twIn, { x: 0, y: 0, scale: F }, { x: () => innerWidth / 2 - c0.offsetWidth * BIG() / 2, y: () => CY() - c0.offsetHeight * BIG() / 2, scale: BIG, duration: .9, ease: 'expo.inOut', immediateRender: false }, 3.1)
    .set(twIn, { textAlign: 'center' }, 3.45).set(twIn, { textAlign: 'left' }, 3.1)
    .to(scn.querySelector('.sc-cap'), { opacity: 0, duration: .3 }, 3.3)
    .fromTo(dg, { opacity: 0, scale: .55, rotation: -20 }, { opacity: 1, scale: 1, rotation: 0, duration: 1.1, ease: 'expo.out', immediateRender: false }, 3.7)
    .set(ex, { top: () => CY() + c0.offsetHeight * BIG() / 2 + 18 }, 3.7)
    .fromTo(ex.children, { y: 40, opacity: 0 }, { y: 0, opacity: 1, stagger: .12, duration: .6, ease: 'back.out(1.5)', immediateRender: false }, 3.8)
    .to({}, { duration: .3 });
  gsap.set(ex.children, { opacity: 0 });
  pin(scn, tl, cap, innerHeight * 3);
}

/* ───────── 2. PING GLOBE ───────── */
function globe() {
  const scn = el(`<section class="scn" id="scGlobe" aria-label="Where the server is hosted"></section>`, root);
  const wide = innerWidth > 860;
  const art = el(`<div class="scn-art"></div>`, scn); fit(art, 1040, 680, .58, .5, 680, 680, .3, .4);
  const D = 1040, P = (D - 680) / 2, dpr = Math.min(2, devicePixelRatio || 1);
  const cv = el(`<canvas style="position:absolute;left:${-P}px;top:${-P}px;width:${D}px;height:${D}px"></canvas>`, art); cv.width = cv.height = D * dpr;
  const g = cv.getContext('2d'); g.scale(dpr, dpr);
  const pts = []; for (let i = 0; i < 1400; i++) { const y = 1 - (i / 1399) * 2, r = Math.sqrt(1 - y * y), t = i * 2.39996; pts.push([Math.cos(t) * r, y, Math.sin(t) * r, rnd(1, 3.2)]); }
  const REG = (window.APP && APP.REG) || {}, rad = d => d * Math.PI / 180;
  const cities = Object.values(REG).map(([lo, la]) => [rad(la), rad(lo)]);
  const srv = [rad(LOC.lat), rad(LOC.lon)];
  const ll = ([la, lo]) => [Math.cos(la) * Math.cos(lo), Math.sin(la), -Math.cos(la) * Math.sin(lo)];
  const o = { rot: 0, zoom: 1, arcs: 0, boom: 0 }; let spin = 0;
  // turn the globe so the server faces the viewer at rest
  const face = Math.PI / 2 - Math.atan2(ll(srv)[2], ll(srv)[0]);
  const proj = (p, a, k = 1) => { const c = Math.cos(a), s = Math.sin(a); const x = p[0] * c - p[2] * s, z = p[0] * s + p[2] * c; const tilt = .35, y = p[1] * Math.cos(tilt) - z * Math.sin(tilt), z2 = p[1] * Math.sin(tilt) + z * Math.cos(tilt); const R = 260 * o.zoom * k; return [D / 2 + x * R, D / 2 - y * R, z2]; };
  const draw = () => { if (!scn.isConnected || !scn.closest('.view.on')) return;
    spin += still ? 0 : .0035; const a = face + Math.sin(spin) * .9 + o.rot; g.clearRect(0, 0, D, D); const B = o.boom;
    for (const p of pts) { const [x, y, z] = proj(p, a, 1 + B * p[3] * .55); if (z < -.1 && B < .05) continue;
      const edge = Math.max(0, 1 - Math.hypot(x - D / 2, y - D / 2) / (D * .48));
      g.fillStyle = B > .05 ? `rgba(227,23,43,${(1 - B) * .9 * edge})` : `rgba(255,255,255,${.22 + z * .6})`; const s = 2.6 + B * 5; g.fillRect(x, y, s, s); }
    if (B > .3) return;
    const sp = proj(ll(srv), a);
    cities.forEach((c, i) => { const p = ll(c), q = ll(srv); const t0 = (performance.now() / 1400 + i * .37) % 1; g.beginPath(); let vis = false;
      for (let k = 0; k <= 40; k++) { const t = k / 40; let m = [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t]; const L = Math.hypot(...m), h = 1 + Math.sin(t * Math.PI) * .25; m = m.map(v => v / L * h); const [x, y, z] = proj(m, a); if (z > -.05) vis = true; k ? g.lineTo(x, y) : g.moveTo(x, y); }
      if (!vis) return; g.strokeStyle = `rgba(227,23,43,${.3 + o.arcs * .5})`; g.lineWidth = 1.5; g.stroke();
      const m0 = [p[0] + (q[0] - p[0]) * t0, p[1] + (q[1] - p[1]) * t0, p[2] + (q[2] - p[2]) * t0], L = Math.hypot(...m0), h = 1 + Math.sin(t0 * Math.PI) * .25; const [x, y, z] = proj(m0.map(v => v / L * h), a); if (z > -.05) { g.fillStyle = '#ff3b4e'; g.beginPath(); g.arc(x, y, 3.5, 0, 7); g.fill(); } });
    if (sp[2] > -.1) { g.fillStyle = '#E3172B'; g.beginPath(); g.arc(sp[0], sp[1], 7, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 2; g.stroke(); const pr = (performance.now() / 900) % 1; g.strokeStyle = `rgba(227,23,43,${1 - pr})`; g.beginPath(); g.arc(sp[0], sp[1], 7 + pr * 30, 0, 7); g.stroke(); } };
  gsap.ticker.add(draw);
  // real estimated ping per region, nearest first
  const pingTo = window.APP && APP.pingTo;
  const regs = Object.entries(REG).map(([n, c]) => [n, pingTo ? pingTo(c) : 0]).sort((a, b) => a[1] - b[1]);
  const list = wide ? el(`<div style="position:absolute;left:740px;top:50%;translate:0 -50%;width:300px;display:flex;flex-direction:column;gap:10px"></div>`, art)
    : el(`<div class="sc-plm" style="position:absolute;left:16px;right:16px;display:grid;grid-template-columns:1fr 1fr;gap:6px;z-index:21"></div>`, scn);
  const rows = regs.map(([n, ms]) => el(`<div class="sc-win" style="display:flex;justify-content:space-between;align-items:center;${wide ? 'padding:12px 16px' : 'padding:6px 10px;font-size:12px;border-radius:10px'}"><span style="font-weight:600">${n}</span><span style="font:700 ${wide ? 26 : 17}px Teko;color:${ms < 60 ? '#fff' : '#a1a1aa'}">~<b>${ms}</b> ms</span></div>`, list));
  if (!wide) { const place = () => { list.style.top = (art._y + 680 * art._s + 10) + 'px'; }; place(); fits.push(place); }
  const where = [LOC.city, LOC.country].filter(Boolean).join(', ');
  const cap = caption(scn, [[`Hosted in ${LOC.country}`, `${where}. Close to most players.`], ['Low ping everywhere', 'Fair fights from every region.'], ['Check your ping', 'Estimated ping from each region to the server.']]);
  el(`<div class="sc-note">${LOC.sample ? 'Sample location until the host is set' : where}</div>`, scn);
  if (still) return;
  gsap.set(rows.slice(1), { x: 40, opacity: 0 }); gsap.set(rows[0], { opacity: 0 });
  // entry: the black from the dashboard shrinks into the first ping row, then that row is real
  const r0 = rows[0];
  const tw = el(`<div class="sc-twin" style="left:0;top:0;width:100%;height:100%;background:#000;border-color:#00000000"><div class="in" style="position:absolute;left:0;top:0;transform-origin:0 0;display:flex;justify-content:space-between;align-items:center;padding:12px 16px;box-sizing:border-box;width:${r0.offsetWidth}px;height:${r0.offsetHeight}px">${r0.innerHTML}</div></div>`, scn);
  const twIn = tw.firstChild, BIG = () => Math.min(innerWidth * .6 / r0.offsetWidth, innerHeight * .4 / r0.offsetHeight);
  gsap.set(twIn, { x: () => innerWidth / 2 - r0.offsetWidth * BIG() / 2, y: () => scn.offsetHeight / 2 - r0.offsetHeight * BIG() / 2, scale: BIG });
  const at = () => { const r = r0.getBoundingClientRect(), b = scn.getBoundingClientRect(); return { left: r.left - b.left, top: r.top - b.top, width: r.width, height: r.height }; };
  // exit: the globe explodes into red dots
  const tl = gsap.timeline()
    .to(tw, { left: () => at().left, top: () => at().top, width: () => at().width, height: () => at().height, borderRadius: 14, backgroundColor: '#0f0f11', borderColor: '#ffffff24', duration: .7, ease: 'expo.inOut' }, 0)
    .to(twIn, { x: 0, y: 0, scale: () => at().width / r0.offsetWidth, duration: .7, ease: 'expo.inOut' }, 0)
    .set(r0, { opacity: 1, x: 0 }, .7).set(tw, { opacity: 0 }, .7)
    .fromTo(cv, { scale: 1.3 }, { scale: 1, duration: .8, ease: 'expo.out' }, .1)
    .to(o, { rot: 1.6, zoom: 1.15, arcs: 1, duration: 1.4, ease: 'none' }, .5)
    .to(rows.slice(1), { opacity: 1, x: 0, stagger: .07, duration: .3 }, .8)
    .to(o, { boom: 1, duration: .9, ease: 'power2.in' }, 2.3)
    .to(rows, { x: 160, opacity: 0, stagger: .04, duration: .35, ease: 'power2.in' }, 2.3)
    .to(scn.querySelector('.sc-cap'), { opacity: 0, duration: .3 }, 2.8);
  pin(scn, tl, cap, innerHeight * 2.4);
}

/* ───────── 3. PIXEL FORGE ───────── */
function forge() {
  const scn = el(`<section class="scn" id="scForge" aria-label="Pick up the sword"></section>`, root);
  const field = el(`<div style="position:absolute;inset:0"></div>`, scn);
  const cap = caption(scn, [['Built block by block', 'A server made by PvP players, for PvP players.'], ['Forged in fights', 'Every kit balanced around real duels.'], ['Pick up the sword', 'Copy the IP and start your first queue.']],
    `<div class="acts"><button class="btn r" data-copy-ip><span data-label>Copy IP</span>${CM.ip ? `<span class="ip">${CM.ip}</span>` : ''}</button><a class="btn g" href="#tiers">See the tiers</a></div>`);
  const img = new Image(); img.src = CM.item('sword');
  img.onload = () => {
    const N = 16, cv = document.createElement('canvas'); cv.width = cv.height = N; const c2 = cv.getContext('2d'); c2.imageSmoothingEnabled = false; c2.drawImage(img, 0, 0, N, N);
    const px = c2.getImageData(0, 0, N, N).data, target = [];
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = (y * N + x) * 4; if (px[i + 3] > 128) target.push([x, y, `rgb(${px[i]},${px[i + 1]},${px[i + 2]})`]); }
    const W = innerWidth, H = Math.max(innerHeight, 560), wide = W > 860;
    const cols = wide ? 34 : 14, rows = wide ? 18 : 22, cw = W / cols, ch = H / rows, cells = [];
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) cells.push(el(`<i style="position:absolute;left:${c * cw + cw / 2 - 6}px;top:${r * ch + ch / 2 - 6}px;width:12px;height:12px;border-radius:3px;background:#ffffff14"></i>`, field));
    const size = wide ? Math.min(30, H / 28) : (W - 40) / 20, gap = size * .14;
    const ox = (wide ? W * .62 : W / 2) - N * (size + gap) / 2, oy = (wide ? H / 2 : H * .36) - N * (size + gap) / 2;
    const movers = gsap.utils.shuffle(cells.slice()).slice(0, target.length), rest = cells.filter(c => !movers.includes(c));
    if (still) { movers.forEach((m, i) => { const [x, y, col] = target[i]; Object.assign(m.style, { left: ox + x * (size + gap) + 'px', top: oy + y * (size + gap) + 'px', width: size + 'px', height: size + 'px', background: col }); }); cap(1); return; }
    gsap.to(rest, { scale: 1.8, background: '#E3172B', duration: .8, ease: 'sine.inOut', stagger: { grid: [rows, cols], from: 'center', each: .06, repeat: -1, yoyo: true } });
    gsap.to(movers, { opacity: .6, duration: 1.4, yoyo: true, repeat: -1, ease: 'sine.inOut', stagger: { each: .05, from: 'random' } });
    // entry: the whole grid flies in from both sides, left half from the left and right half from the right
    const inn = gsap.timeline({ scrollTrigger: { trigger: scn, start: 'top bottom', end: 'top top', scrub: .6 } })
      .fromTo(cells, { x: (i) => (cells[i].offsetLeft < W / 2 ? -1 : 1) * rnd(W * .4, W * .9), rotation: () => rnd(-90, 90) }, { x: 0, rotation: 0, ease: 'expo.out', duration: 1, stagger: { each: .0015, from: 'edges' } });
    triggers.push(inn.scrollTrigger);
    const tl = gsap.timeline();
    movers.forEach((m, i) => { const [x, y, col] = target[i]; tl.to(m, { left: ox + x * (size + gap), top: oy + y * (size + gap), width: size, height: size, borderRadius: 4, background: col, scale: 1, duration: .8, ease: 'expo.inOut' }, rnd(0, .4)); });
    tl.to(rest, { opacity: .15, duration: .5 }, 0).to(movers, { opacity: 1, duration: .3 }, 0)
      .to(movers, { rotation: () => rnd(-8, 8), duration: .2, yoyo: true, repeat: 1 }, 1.3)
      .to(field, { scale: 1.06, duration: .5 }, 1.4).to({}, { duration: .4 });
    movers.forEach(m => m.addEventListener('mouseenter', () => gsap.fromTo(m, { scale: 1.4 }, { scale: 1, duration: .5 })));
    pin(scn, tl, cap, innerHeight * 2);
    ScrollTrigger.sort(); ScrollTrigger.refresh();
  };
}

let built = false;
window.SCENES = {
  on() {
    if (!window.gsap || document.documentElement.classList.contains('calm')) return;
    if (!built) { built = true; dashboard(); globe(); forge(); if (!still) { ScrollTrigger.sort(); ScrollTrigger.refresh(); } }
    else { triggers.forEach(t => t.enable()); ScrollTrigger.refresh(); }
  },
  off() { triggers.forEach(t => t.disable()); },
  kill() { triggers.forEach(t => t.kill(true)); triggers.length = 0; }
};
if (window.APP && APP.view && APP.view() === 'home') SCENES.on();
})();
