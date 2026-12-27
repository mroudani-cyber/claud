/* The home page. Every scene is tied to the scroll: the dive into the castle and the logo built from blocks, the kits on
   their columns, the first five fights, the climb through the tiers, a tier in every kit, and the world. */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], root = document.documentElement;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches, tall = matchMedia('(max-aspect-ratio: 4/5)');
  const lite = navigator.connection && (navigator.connection.saveData || /2g/.test(navigator.connection.effectiveType || ''));
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), seg = (p, a, b) => clamp((p - a) / (b - a)), io = k => k < .5 ? 4 * k * k * k : 1 - (2 - 2 * k) ** 3 / 2, out = k => 1 - (1 - k) ** 4, inn = k => k * k * k;
  const N = 96, R = '#E3172B', K = '#0a0a0a', W = '#fff';

  /* words that arrive in slices, like a sign falling into place */
  const slice = (el, n = 5) => { const t = el.textContent, s = document.createElement('span'); s.className = 'sl4'; s.setAttribute('aria-hidden', 'true'); el.setAttribute('aria-label', t);
    for (let i = 0; i < n; i++) { const c = document.createElement('span'); c.textContent = t; c.style.clipPath = `inset(${i ? i * 100 / n - .3 : -20}% -20% ${i < n - 1 ? 100 - (i + 1) * 100 / n - .3 : -20}% -20%)`; s.append(c); } el.replaceChildren(s); el._s = [...s.children]; };
  const DIR = [1, -.7, .5, -1, .8];
  const set = (el, k) => { if (el._k === k) return; el._k = k; el.style.visibility = k <= 0 || k >= 2 ? 'hidden' : 'visible'; const a = k < 1 ? 1 - k : k - 1, s = k < 1 ? 1 : -1; el._s.forEach((c, i) => c.style.transform = a ? `translate3d(${(DIR[i % 5] * s * (k < 1 ? inn(a) : inn(a)) * 130).toFixed(2)}vw,0,0)` : ''); };
  /* columns that rise one after the other until they are the whole screen */
  const columns = (box, n, c) => { box.innerHTML = '<i></i>'.repeat(n); box.style.setProperty('--c', c); box._i = [...box.children]; };
  const order = (i, n) => ((i * 7 + 3) % n) / n;
  const rise = (box, k) => { if (box._k === k) return; box._k = k; box._i.forEach((e, i) => e.style.transform = `translate3d(0,${(101 * (1 - io(seg(k, order(i, box._i.length) * .5, order(i, box._i.length) * .5 + .5)))).toFixed(2)}%,0)`); };
  const prog = el => { const r = el.getBoundingClientRect(); return { p: clamp(-r.top / Math.max(1, r.height - innerHeight)), on: r.top < innerHeight && r.bottom > 0 }; };

  /* ---------- the dive ---------- */
  const F = { im: [], pos: 0, load(i) { return this.im[i] ||= new Promise(d => { const m = new Image(); m.onload = () => (m.decode ? m.decode().catch(() => { }) : Promise.resolve()).then(() => { m.ok = 1; this.last = -1; d(m); }); m.onerror = () => d(); m.src = `assets/film/${tall.matches ? 'hp' : 'hd'}/${String(i).padStart(3, '0')}.webp`; this.raw[i] = m; }); }, raw: [],
    async all(step, tick) { const q = []; for (let i = 0; i < N; i += step) q.push(i); let n = 0; await Promise.all([1, 2, 3, 4, 5, 6].map(async () => { while (q.length) { await this.load(q.shift()); tick && tick(++n); } })); },
    size() { const c = this.c, d = Math.min(devicePixelRatio || 1, 1.5); c.width = innerWidth * d; c.height = c.clientHeight * d || innerHeight * d; this.last = -1; },
    draw(to) { this.pos += (to - this.pos) * (still ? 1 : .2); if (Math.abs(to - this.pos) < .02) this.pos = to; let i = Math.round(this.pos), m; for (let d = 0; d < N && !m; d++) for (const k of [i - d, i + d]) if (this.raw[k] && this.raw[k].ok) { m = this.raw[k]; break; } if (!m || m === this.last) return; this.last = m;
      const { width: w, height: h } = this.c, s = Math.max(w / m.naturalWidth, h / m.naturalHeight), a = m.naturalWidth * s, b = m.naturalHeight * s; this.g.clearRect(0, 0, w, h); this.g.drawImage(m, (w - a) / 2, (h - b) / 2, a, b); } };
  let born = still ? 1 : 0;
  const dive = () => { const s = $('#dive'), { p, on } = prog(s); if (!on) return; F.draw(seg(p, .02, .84) * (N - 1)); rise(s._b, seg(p, .50, .60));
    const b = 1 - out(seg(born, .15, 1)), k = io(seg(p, .02, .34)); const low = 1 - io(seg(p, 0, .2)); F.c.style.transform = b || low ? `translate3d(0,${(b * 90 + low * (tall.matches ? 4 : 17)).toFixed(2)}%,0) scale(${(1 - b * .3 - low * (tall.matches ? 0 : .16)).toFixed(3)})` : '';
    const [l, r] = $$('#w1 b'), a = out(seg(born, 0, .7)); l.style.transform = `translate3d(${(-k * 78 - (1 - a) * 90).toFixed(2)}vw,0,0) scale(${1 + k * .5})`; r.style.transform = `translate3d(${(k * 78 + (1 - a) * 90).toFixed(2)}vw,0,0) scale(${1 + k * .5})`;
    
    const f = $('.foot', s), q = seg(p, .02, .14); f.style.opacity = (1 - q) * seg(born, .6, 1); f.style.transform = `translate3d(0,${(q * 60).toFixed(1)}px,0)`; f.style.pointerEvents = q > .5 ? 'none' : '';
    rise(s._c, seg(p, .91, 1)); };

  /* ---------- kits: only the items, on columns; the columns become the next colour ---------- */
  let sets = [], cols = [];
  const kits = () => { const n = tall.matches ? 5 : 10, all = [...CM.kits, ...(CM.casual || [])], pages = Math.min(tall.matches ? 4 : 2, Math.ceil(all.length / n)), bg = pages % 2 ? [W, K, W, R].slice(4 - pages - 1) : pages === 2 ? [W, K, R] : [W, K, R, K, R]; if (pages % 2) bg.splice(0, bg.length, ...(pages === 1 ? [W, R] : [W, K, W, R]));
    const pin = $('#kits .pin'); sets = bg; $('#kits').style.setProperty('--h', 130 + pages * 170); pin.innerHTML = ''; cols = [];
    for (let s = 0; s < pages; s++) { const b = document.createElement('div'); b.style.cssText = `position:absolute;inset:0;--c:${bg[s + 1]};--j:${bg[s + 1] === K ? '#2a2a2d' : bg[s + 1] === R ? '#b80f20' : '#dcdce0'};--cw:${100 / n}vw`; for (let i = 0; i < n; i++) { const k = all[s * n + i], c = document.createElement('div'); c.className = 'col1'; c.style.cssText = `left:${i * 100 / n}vw;width:calc(${100 / n}vw + 1px)`; c.innerHTML = `<i></i>${k ? `<img src="${CM.item(k.id)}" alt="${k.name}" title="${k.name}" onerror="this.style.visibility='hidden'">` : ''}`; b.append(c); cols.push({ c, s, i, n, im: $('img', c), f: $('i', c) }); } pin.append(b); } };
  const H = [.34, .52, .24, .46, .62, .3, .56, .4, .2, .5];
  const stand = t => { const s = $('#kits'), { p, on } = prog(s); if (!on) return; const S = sets.length - 1;
    for (const o of cols) { const q = p * S - o.s, d = order(o.i, o.n), up = out(seg(q, .02 + d * .16, .34 + d * .16)), go = io(seg(q, .66 + d * .14, .86 + d * .14)), h = (tall.matches ? .75 : 1) * H[(o.i + o.s * 3) % 10], y = up * h + go * (1.02 - h), v = q > -.02 && (q < 2.3 || o.s === S - 1); o.c.style.visibility = v ? 'visible' : 'hidden'; if (!v) continue;
      o.c.style.transform = `translate3d(0,${((1 - y) * 100).toFixed(2)}%,0)`; o.f.style.setProperty('--jo', (1 - seg(go, .6, 1)).toFixed(2)); if (o.im) { const hop = up < 1 ? Math.sin(clamp(up) * Math.PI) * 60 : Math.sin(t / 900 + o.i * 1.3) * 3; o.im.style.transform = `translate3d(0,${(-hop - go * 90).toFixed(1)}%,0) rotate(${((1 - up) * (o.i % 2 ? -40 : 40)).toFixed(1)}deg)`.replace(/(-?[\d.]+)%,0\)/, (m, a) => `${a}%,0)`); } } };

  /* ---------- the first five fights: two sides, the line between them moves with the score ---------- */
  const HITS = [.2, .31, .42, .53, .64], SC = [[1, 0], [1, 1], [2, 1], [3, 1], [4, 1]], LINE = [50, 56, 47, 58, 68, 78], cube = x => x * x * x;
  let fg;
  const fight = () => { const { p, on } = prog($('#fight')); if (!on) return; fg ||= { l: $('.half.lf'), r: $('.half.rt'), a: $('.it.lf'), b: $('.it.rt'), n: $$('#fight .num'), c: $('#fight .cap') };
    const come = io(seg(p, 0, .12)); let i = HITS.filter(h => p >= h).length, from = LINE[Math.max(0, i - 1)], line = i ? from + (LINE[i] - from) * out(seg(p, HITS[i - 1], HITS[i - 1] + .06)) : 50; const win = cube(seg(p, .76, .95)); line += win * 60;
    const L = line - (1 - come) * 72, Q = line + (1 - come) * 72, s = tall.matches ? 9 : 7; fg.l.style.clipPath = `polygon(-1% 0,${L + s}% 0,${L - s}% 100%,-1% 100%)`; fg.r.style.clipPath = `polygon(${Q + s}% 0,101% 0,101% 100%,${Q - s}% 100%)`;
    let hit = 0; HITS.forEach(h => { const d = p - h; hit = Math.max(hit, d < 0 ? cube(clamp(1 + d / .05)) : 1 - out(clamp(d / .055))); }); const w = tall.matches ? 27 : 17, away = win * 60;
    fg.a.style.transform = `translate3d(${(line - 50 - w + hit * (w * .62) - (1 - come) * 60 + away).toFixed(2)}vw,${(-hit * 4).toFixed(2)}svh,0) rotate(${(-28 + hit * 62).toFixed(1)}deg)`; fg.b.style.transform = `translate3d(${(line - 50 + w - hit * (w * .62) + (1 - come) * 60 + away).toFixed(2)}vw,${(-hit * 4).toFixed(2)}svh,0) scaleX(-1) rotate(${(-28 + hit * 62).toFixed(1)}deg)`;
    const v = i ? SC[i - 1] : [0, 0]; fg.n.forEach((e, k) => { if (e._v !== v[k]) { e._v = v[k]; e.textContent = v[k]; if (!still) e.animate([{ transform: 'translateY(28%)', clipPath: 'inset(0 0 100% 0)' }, { transform: 'none', clipPath: 'inset(-10% 0 -10% 0)' }], { duration: 420, easing: 'cubic-bezier(.16,1,.3,1)' }); } });
    const o = seg(p, .1, .16) * (1 - seg(p, .74, .8)); fg.c.style.opacity = o; fg.c.style.transform = `translate3d(0,${((1 - seg(p, .1, .16)) * 24).toFixed(1)}px,0)`; };

  /* ---------- the climb: fifteen steps, five materials ---------- */
  const MAT = { 5: ['coal_block', '#17171a', '#fff'], 4: ['iron_block', '#d9d9d9', '#0a0a0a'], 3: ['gold_block', '#f7d23e', '#0a0a0a'], 2: ['diamond_block', '#5fe3dc', '#0a0a0a'], 1: ['netherite_block', '#3d3a3d', '#fff'] }, TOOL = { 5: 'sword', 4: 'axe', 3: 'mace', 2: 'crystal', 1: 'nethpot' };
  let st = [], sm = {};
  const block = n => CM.texture('tnt').replace('tnt_side', n);
  const steps = () => { const T = $$('#ladder i').map(i => ({ t: i.dataset.t, p: i.dataset.p })); st = T; sm = { box: $('.steps3'), hop: $('.hop'), now: $('#tNow'), pts: $('#tPts'), cap: $('#stairs .cap'), head: $('.now'), fill: $('.fill'), h: $$('.hills i') };
    sm.box.innerHTML = T.map((x, i) => { const m = MAT[x.t[2]]; return `<i style="--i:${i};background-color:${m[1]};background-image:url(${block(m[0])});color:${m[2]}"><b>${x.t}</b></i>`; }).join(''); };
  const stairs = () => { const { p, on } = prog($('#stairs')); if (!on || !st.length) return; const n = st.length - 1, q = seg(p, .03, .9) * n, i = Math.min(n - 1, Math.floor(q)), f = q - i, k = io(seg(f, .25, .85)), u = i + k, sw = tall.matches ? 46 : 24, sh = tall.matches ? 11 : 17, hop = Math.sin(Math.PI * seg(f, .25, .85));
    sm.box.style.transform = `translate3d(${(-q * sw).toFixed(3)}vw,${(q * sh).toFixed(3)}svh,0)`; const x = (u - q) * sw, y = (q - (i + out(seg(f, .3, .7)))) * sh - hop * 15; sm.hop.style.transform = `translate3d(${x.toFixed(2)}vw,${y.toFixed(2)}svh,0) rotate(${(k * 360).toFixed(1)}deg) scale(${1 - (1 - Math.abs(2 * seg(f, .25, .85) - 1)) * .0})`;
    sm.h[0].style.transform = `translate3d(${(-q * 3.2).toFixed(2)}vw,${(q * 1.4).toFixed(2)}svh,0)`; sm.h[1].style.transform = `translate3d(${(-q * 6).toFixed(2)}vw,${(q * 2.6).toFixed(2)}svh,0)`;
    const c = Math.min(n, i + (f > .6 ? 1 : 0)); if (sm.c !== c) { const g = st[c].t[2]; if (sm.c !== undefined && !still) sm.now.animate([{ clipPath: 'inset(0 0 100% 0)', transform: `translateY(${sm.c < c ? 30 : -30}%)` }, { clipPath: 'inset(-10% 0 -10% 0)', transform: 'none' }], { duration: 420, easing: 'cubic-bezier(.16,1,.3,1)' }); sm.c = c; sm.now.textContent = st[c].t; sm.pts.textContent = `${st[c].p} points`; const s = `assets/items/${TOOL[g]}.png`; if (!sm.hop.src.endsWith(s)) sm.hop.src = s; }
    const e = cube(seg(p, .92, 1)); sm.fill.style.clipPath = e ? `inset(${((1 - e) * 52).toFixed(2)}% ${((1 - e) * (tall.matches ? 50 : 50)).toFixed(2)}% ${((1 - e) * 48).toFixed(2)}%)` : 'inset(50%)'; const o = seg(p, 0, .03) * (1 - seg(p, .92, .96)); sm.head.style.opacity = sm.cap.style.opacity = o; };

  /* ---------- a tier in every kit: the whole screen is made of cells that turn over ---------- */
  let cells = [];
  const mosaic0 = () => { const T = tall.matches, c = T ? 4 : 6, r = T ? 6 : 4, kit = CM.kits.slice(0, 20), P = [[K, '#fff'], [R, '#fff'], ['#fff', K]], G = $('#mosaic .grid'), big = T ? [1, 2] : [2, 1]; G.style.cssText = `--gc:${c};--gr:${r}`; let h = `<div class="cell big2" style="grid-area:${big[1] + 1}/${big[0] + 1}/span 2/span 2"><div><h2>A tier in every kit.</h2></div></div>`, n = 0; const pos = [];
    for (let y = 0; y < r; y++) for (let x = 0; x < c; x++) { if (x >= big[0] && x < big[0] + 2 && y >= big[1] && y < big[1] + 2) continue; const k = kit[n++]; pos.push([x, y]); const f = P[(x + y * 2) % 3], g = P[(x + y * 2 + 1) % 3], t = CM.tiers[(x * 5 + y * 7 + 2) % 15]; h += `<div class="cell" style="grid-area:${y + 1}/${x + 1}"><div class="on" style="background:${f[0]}">${k ? `<img src="${CM.item(k.id)}" alt="${k.name}" title="${k.name}" onerror="this.remove()">` : ''}</div><div style="background:${g[0]};color:${g[1]}"><b>${t}</b></div></div>`; }
    G.innerHTML = h; const E = $$('.cell', G); cells = E.map((e, i) => { const q = i ? pos[i - 1] : [big[0] + .5, big[1] + .5]; return { e, a: e.children[0], b: e.children[1], d: Math.hypot(q[0] - (c - 1) / 2, (q[1] - (r - 1) / 2) * 1.2) / 3.4, d2: (q[0] + q[1]) / (c + r - 2) }; }); };
  const mosaic = () => { const { p, on } = prog($('#mosaic')); if (!on) return; for (const c of cells) { const i = io(seg(p, c.d * .12, c.d * .12 + .14)), m = c.b ? seg(p, .36 + c.d2 * .2, .46 + c.d2 * .2) : 0, o = io(seg(p, .82 + (1 - c.d) * .08, .92 + (1 - c.d) * .08)); const face = m >= .5; if (c.b && c.f !== face) { c.f = face; c.a.classList.toggle('on', !face); c.b.classList.toggle('on', face); }
      const t = Math.abs(Math.cos(Math.PI * m)); c.e.style.transform = `perspective(900px) rotateX(${((m < .5 ? 1 : -1) * (1 - t) * 90).toFixed(1)}deg) scale(${(i * (1 - o)).toFixed(3)})`; } };

  /* ---------- the world: every flag, then the globe behind them ---------- */
  const g3 = { rows: [] };
  const world0 = () => { const d = window.d3; g3.c = $('#world canvas'); g3.g = g3.c.getContext('2d'); $('.flags').innerHTML = Array.from({ length: tall.matches ? 9 : 6 }, (_, i) => `<i style="background-image:url(assets/film/flags${i % 6}.webp)"></i>`).join(''); g3.rows = $$('.flags i'); $('#world')._c = $('#world .top'); columns($('#world')._c, tall.matches ? 6 : 10, W);
    if (d && window.topojson && window.WORLD) { g3.land = topojson.feature(WORLD, WORLD.objects.countries); g3.pr = d.geoOrthographic().clipAngle(90).precision(.6); g3.path = d.geoPath(g3.pr, g3.g); } g3.last = -1; };
  const STOP = ['Europe', 'Africa', 'Middle East', 'Asia', 'Oceania', 'North America', 'South America'];
  const world = () => { const { p, on } = prog($('#world')); if (!on || !g3.c) return; const n = g3.rows.length, open = seg(p, .27, .42);
    g3.rows.forEach((e, i) => { const s = i % 2 ? 1 : -1, k = out(seg(p, (i % 3) * .015, .13 + (i % 3) * .015)), mid = i < n / 2 ? -1 : 1, y = mid * cube(clamp(open * 1.35 - Math.abs(i - (n - 1) / 2) / n * .35)) * 60; e.style.transform = `translate3d(calc(${s < 0 ? '0%' : '-60%'} + ${((1 - k) * s * 110 + s * p * -46).toFixed(2)}vw),${y.toFixed(2)}svh,0)`; });
    $('.flags').style.visibility = open >= 1 ? 'hidden' : 'visible'; if (open > 0 && g3.land) { const RG = window.APP && APP.REG || {}, S = STOP.filter(x => RG[x]), v = seg(p, .4, .88) * (S.length - 1), i = Math.min(S.length - 2, Math.floor(v)), f = io(seg(v - i, .22, .78)), key = p.toFixed(4) + innerWidth;
      if (g3.last !== key && S.length) { g3.last = key; const d = Math.min(devicePixelRatio || 1, 1.5), w = innerWidth, h = innerHeight; if (g3.c.width !== Math.round(w * d) || g3.c.height !== Math.round(h * d)) { g3.c.width = Math.round(w * d); g3.c.height = Math.round(h * d); } const a = RG[S[i]], b = RG[S[i + 1]], ll = d3.geoInterpolate(a, b)(f), T = tall.matches, dip = Math.sin(Math.PI * f), r = (T ? w * .56 : h * .47) * (1.12 - dip * .16) * (.6 + .4 * out(seg(p, .27, .46))), cx = T ? w * .5 : w * .68, cy = T ? h * .4 : h * .53, x = g3.g;
        g3.pr.rotate([-ll[0], -ll[1] * .8]).translate([cx, cy]).scale(r); x.setTransform(d, 0, 0, d, 0, 0); x.clearRect(0, 0, w, h); x.beginPath(); x.arc(cx, cy, r, 0, 7); x.fillStyle = R; x.fill(); x.beginPath(); g3.path(g3.land); x.fillStyle = '#fff'; x.fill(); x.strokeStyle = R; x.lineWidth = .7; x.stroke();
        const srv = [CM.location.lon, CM.location.lat], cur = f < .5 ? S[i] : S[i + 1]; x.lineWidth = 2.5; x.strokeStyle = K; x.beginPath(); g3.path({ type: 'LineString', coordinates: [ll, srv] }); x.stroke(); for (const q of [ll, srv]) if (d3.geoDistance(q, ll.map ? [ll[0], ll[1] * .8] : ll) < 1.5) { const z = g3.pr(q), m = q === ll ? 9 : 7; x.fillStyle = K; x.fillRect(z[0] - m, z[1] - m, m * 2, m * 2); x.fillStyle = q === ll ? R : '#fff'; x.fillRect(z[0] - m + 3, z[1] - m + 3, m * 2 - 6, m * 2 - 6); }
        const ms = Math.round(APP.pingTo(ll)); $('#pgMs').textContent = ms + ' ms'; if (g3.r !== cur) { g3.r = cur; $('#pgRg').textContent = `Estimated ping from ${cur.replace('Middle', 'the Middle')}`; } } }
    const o = seg(p, .36, .44) * (1 - seg(p, .9, .94)); $('.wt').style.opacity = $('.ping').style.opacity = o; $('.wt').style.transform = `translate3d(0,${((1 - seg(p, .34, .46)) * 40).toFixed(1)}px,0)`; $('.wt').style.pointerEvents = o > .5 ? '' : 'none'; rise($('#world')._c, seg(p, .92, 1)); };

  /* ---------- the last screen: the kits run past in one long tail ---------- */
  let tail = [];
  const end = () => { const { p, on } = prog($('#fin')); if (!on) return; set($('#w9'), Math.min(1, seg(p, .06, .3))); const n = tail.length, w = innerWidth, h = innerHeight, T = tall.matches;
    tail.forEach((e, i) => { const u = p * 2.4 - i * .13, v = u > 0 && u < 1.02 || (p >= .985 && 0); e.style.visibility = v ? 'visible' : 'hidden'; if (!v) return; const x = (u - .5) * 1.5 * w, y = Math.sin(u * 7.2 + .4) * h * (T ? .15 : .17) + h * (T ? .04 : .08), z = .5 + .5 * Math.sin(u * Math.PI); e.style.transform = `translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0) scale(${z.toFixed(3)}) rotate(${(Math.cos(u * 7.2 + .4) * 34).toFixed(1)}deg)`; e.style.zIndex = Math.sin(u * 7.2 + 1.6) > 0 ? 3 : 0; });
    const f = $('#fin .foot'); f.style.opacity = seg(p, .2, .36); f.style.pointerEvents = p > .28 ? '' : 'none'; };
  /* the client's picture opens like a window */
  const open = () => { const e = $('.screen'), r = e.getBoundingClientRect(); if (r.top > innerHeight || r.bottom < 0) return; const k = io(clamp((innerHeight - r.top) / (innerHeight * .8))); e.style.clipPath = k < 1 ? `inset(${((1 - k) * 34).toFixed(2)}% ${((1 - k) * 40).toFixed(2)}%)` : 'none'; };

  let on = false, started = false; const run = t => { if (!on) return; requestAnimationFrame(run); dive(); stand(t); fight(); stairs(); mosaic(); world(); end(); open(); };
  const start = async () => { started = true; F.c = $('#dive canvas'); F.g = F.c.getContext('2d'); F.size();
    ['#w9'].forEach(s => slice($(s))); const c = tall.matches ? 6 : 10; $('#dive')._c = $('#dive .top'); columns($('#dive')._c, c, W); $('#dive')._b = $('#dive .back'); columns($('#dive')._b, c, K); kits(); steps(); mosaic0(); world0();
    $('#tail').innerHTML = CM.kits.slice(0, 11).map(k => `<img src="${CM.item(k.id)}" alt="" onerror="this.src='assets/items/sword.png';this.onerror=null">`).join(''); tail = $$('#tail img');
    let t = tall.matches, w = innerWidth; addEventListener('resize', () => { if (innerWidth !== w || F.c.clientHeight * 1.01 > F.c.height) { w = innerWidth; F.size(); } if (t !== tall.matches) { t = tall.matches; F.im = []; F.raw = []; F.all(4).then(() => F.all(1)); kits(); mosaic0(); world0(); } });
    const box = $('#intro'), ds = $$('#ldPct i'); ds.forEach(e => e.innerHTML = '<span>' + [...'0123456789'].map(x => `<b>${x}</b>`).join('') + '</span>'); const count = v => String(v).padStart(3, '0').split('').forEach((x, i) => ds[i].firstChild.style.transform = `translateY(${-x * 10}%)`); await Promise.race([F.all(lite ? 12 : 6, k => count(Math.round(k / Math.ceil(N / (lite ? 12 : 6)) * 100))), new Promise(r => setTimeout(r, 7000))]);
    await new Promise(r => setTimeout(r, still ? 0 : 420)); root.classList.remove('intro'); box.classList.add('go'); setTimeout(() => box.remove(), 700); if (scrollY > 40) born = 1; const t0 = performance.now(), go = () => { born = Math.max(born, clamp((performance.now() - t0) / 1500)); born < 1 && requestAnimationFrame(go); }; go();
    if (!lite) { await F.all(3); await F.all(1); } };

  /* changing page: red columns rise, the page changes behind them, and they leave upwards */
  let busy = false;
  const doors = go => { if (still || !window.gsap) return go(); if (busy) return setTimeout(go, 400); busy = true; const d = $('#doors'), b = d.firstElementChild; if (!b._i) columns(b, tall.matches ? 6 : 10, R); d.style.visibility = 'visible'; b.style.setProperty('--c', $$('.hdr.k').some(e => e.offsetParent) ? R : K); const st = { each: .025, from: 'random' };
    gsap.timeline({ onComplete() { busy = false; d.style.visibility = ''; } }).fromTo(b._i, { y: '101%' }, { y: '0%', duration: .32, ease: 'power3.in', stagger: st }).add(go).to(b._i, { y: '-101%', duration: .5, ease: 'power3.out', stagger: st }, '+=.05')
      .add(() => { const h = $$('.hdr').find(e => e.offsetParent); h && h.children.length && gsap.from(h.children, { yPercent: 110, duration: .9, ease: 'expo.out', stagger: .06, clearProps: 'transform' }); }, '<'); };
  window.CINE = { doors, view(v) { const h = v === 'home'; root.classList.toggle('home', h); const i = $('#intro'); if (!h) { on = false; root.classList.remove('intro'); if (i && !started) i.style.display = 'none'; return; } if (i) i.style.display = ''; if (!started) start(); if (!on) { on = true; requestAnimationFrame(run); } } };
})();
