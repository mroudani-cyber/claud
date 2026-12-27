/* The home page film. Our own arenas are rendered from the real map as still frames;
   scrolling moves the camera through them. Also: the loading screen, the map row and the page change. */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), tall = matchMedia('(max-aspect-ratio: 4/5)');
  const lite = navigator.connection && (navigator.connection.saveData || /2g/.test(navigator.connection.effectiveType || ''));
  const HERO = 32;                                   // the frame the drop lands on
  const COUNT = { dragon: 157, griffin: 79 };
  const url = (n, i) => `assets/film/${n}${tall.matches ? '-m' : ''}/${String(i).padStart(3, '0')}.webp`;

  const KITS = [...CM.roleKits, { id: 'customsmp', name: 'Custom SMP', tag: 'Bring your own kit. 1v1, or teams up to 5v5' }], TIERS = CM.tiers.filter(t => t !== 'LT6').reverse();
  /* ---------- the giant words that stand in the scene, behind the build ---------- */
  // [text, its item, which of the item's colours, lift]; the letters take their colours from the item's own pixels
  const pic = id => { const m = new Image(); m.src = `assets/items/${id}.png`; return m; };
  const RED = [[255, 255, 255], [250, 250, 252], [238, 238, 242]], HOT = [[255, 92, 104], [243, 48, 66], [227, 23, 43], [196, 16, 34]];
  const cyan = p => p[2] > p[0] + 30, OWN = { sword: [cyan], axe: [cyan], mace: [p => Math.abs(p[0] - p[2]) < 60, 1.5], crystal: [p => p[0] > p[1] + 24 && p[2] > p[1] + 24], uhc: [], pot: [p => p[0] > p[1] + 50, 1.15], nethpot: [null, 1.9], sumo: [null, 1.25], customsmp: [null, 1.2] };
  const KW = .059, K0 = .19, WORDS = [['', RED], ['JUMP IN', RED], ['GET RANKED', HOT], ...KITS.map(k => [k.name.toUpperCase(), pic(k.id), ...(OWN[k.id] || [])]), ['', RED]];
  // rest, then melt into the next word around each boundary
  const EDGE = [-9, .085, ...KITS.map((k, i) => K0 + i * KW), K0 + KITS.length * KW], HALF = .016;
  const wordAt = p => { let v = 0; EDGE.forEach(b => { const k = clamp((p - b + HALF) / (HALF * 2)); v += k * k * (3 - 2 * k); }); return v; };
  const HEAD_Y = [[0, .315], [.3, .30], [.42, .25], [.52, .19], [.66, .15], [.72, .1], [1, .1]], HEAD_YD = [[0, .27], [.5, .25], [.72, .2], [1, .2]];   // where the dragon's head is
  const at = (t, p) => { for (let i = 1; i < t.length; i++) if (p <= t[i][0]) { const [a, u] = t[i - 1], [b, v] = t[i]; return u + (v - u) * clamp((p - a) / (b - a)); } return t.at(-1)[1]; };
  /* ---------- one film: loads coarse to fine, always shows the nearest frame it has ---------- */
  class Film {
    constructor(n, cv) { this.n = n; this.N = COUNT[n]; this.cv = cv; this.g = cv.getContext('2d', { alpha: false }); this.top = cv.parentNode.querySelector('.fg'); this.t = this.top.getContext('2d'); this.w = new Glass(cv.parentNode.querySelector('.wg'), n === 'dragon' ? WORDS : TIERS.map((t, i) => [t, i === TIERS.length - 1 ? HOT : RED]), () => tall.matches, n === 'dragon'); this.v = 0; this.y = .25; this.im = []; this.pos = 0; this.want = 0; this.drawn = -1; this.size(); }
    size() { const r = this.cv.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, Math.max(1, 1300 / Math.max(r.width, r.height))); this.cv.width = Math.max(2, r.width * d | 0); this.cv.height = Math.max(2, r.height * d | 0); this.top.width = this.cv.width; this.top.height = this.cv.height; this.w.size(this.cv.width, this.cv.height); this.drawn = -1; }
    one(i) { if (this.im[i]) return this.im[i]; const get = u => { const m = new Image(); m.src = u; return m.decode().then(() => m, () => null); };
      const p = this.im[i] = Promise.all([get(url(this.n, i)), get(url(this.n, i).replace('.webp', '-c.webp'))]).then(([m, c]) => { p.m = m; p.c = c; this.drawn = -1; return !!m; }); return p; }
    async load(from, to, step, tick) { const q = []; for (let i = from; i <= to; i += step) q.push(i); let n = 0; const run = async () => { while (q.length) { await this.one(q.shift()); tick && tick(++n); } }; await Promise.all([run(), run(), run(), run(), run(), run()]); }
    near(i) { for (let d = 0; d < this.N; d++) for (const k of [i - d, i + d]) { const p = this.im[k]; if (p && p.m) return p; } }
    put(g, m, a, r = m) { const { width: W, height: H } = this.cv, k = Math.max(W / r.naturalWidth, H / r.naturalHeight), w = r.naturalWidth * k, h = r.naturalHeight * k; g.globalAlpha = a; g.drawImage(m, (W - w) / 2, (H - h) / 2, w, h); }
    draw() {
      // close to stopping it settles on a whole frame, so a still picture is always sharp
      const to = Math.abs(this.want - this.pos) < .75 ? Math.round(this.want) : this.want; this.pos += (to - this.pos) * (still ? 1 : .16); if (Math.abs(to - this.pos) < .02) this.pos = to;
      const p = clamp(this.pos, 0, this.N - 1), key = p.toFixed(2); if (key === this.drawn) return this.w.draw(this.v, this.y, this);
      const a = Math.floor(p), f = clamp((p - a - .3) / .4), A = this.near(a); if (!A) return;
      const B = this.im[a + 1] && this.im[a + 1].m && f > .04 ? this.im[a + 1] : null;
      this.put(this.g, A.m, 1); if (B && B !== A) this.put(this.g, B.m, f);
      // the build again, cut out, over the words
      const t = this.t; t.globalCompositeOperation = 'source-over'; t.clearRect(0, 0, this.cv.width, this.cv.height);
      if (A.c) { this.put(t, A.c, B && B !== A ? 1 - f : 1, A.m); if (B && B !== A && B.c) { t.globalCompositeOperation = 'lighter'; this.put(t, B.c, f, B.m); } t.globalCompositeOperation = 'source-in'; t.globalAlpha = 1; t.drawImage(this.cv, 0, 0); }
      this.g.globalAlpha = 1; this.drawn = key; this.w.draw(this.v, this.y, this);
    }
  }

  /* ---------- kits: a hotbar, like in game ---------- */
  let kit = -1, tier = -1;
  const setKit = i => {
    if (i === kit) return; kit = i; $('#kTag').textContent = KITS[i].tag; $$('#kBar button').forEach((b, k) => { b.classList.toggle('sel', k === i); b.setAttribute('aria-pressed', k === i); });
  };
  const setTier = i => { if (i === tier) return; tier = i; const t = TIERS[i], s = $$('#ladder i').find(e => e.dataset.t === t); $('#tPts').textContent = s ? t + ', ' + s.dataset.p + ' points' : ''; $$('#ladder i').forEach(e => e.classList.toggle('on', TIERS.indexOf(e.dataset.t) <= i)); };

  const MAPS = [['The spawn', 'Where you land', 'spawn'], ['Dragon Crater', 'Mace and spear', 'dragon'], ['Griffinreach', 'Sword and axe', 'griffin'], ['Amber Valley', 'UHC', 'amber'], ['Twin Crowns', 'UHC', 'crowns'], ['Kingsvale', 'Free for all', 'kings'], ['Red Canyon', 'Every kit', 'canyon']];
  const prog = el => { const r = el.getBoundingClientRect(); return (-r.top) / Math.max(1, r.height - innerHeight); };

  /* ---------- the flight: one camera over a wall of arenas. The dragon scene shrinks into the wall, the camera goes past
     every map, and the last picture grows into the next scene. ---------- */
  const ease = k => k * k * (3 - 2 * k), io = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2, seg = (p, a, b) => clamp((p - a) / (b - a));
  let tiles = [];
  const shot = (n, i) => url(n, i);
  const wall = () => {
    const L = MAPS.length + 1, big = c => [c, 0, c ? shot('griffin', 0) : shot('dragon', COUNT.dragon - 1), null, 1], T = [big(0), ...MAPS.map((m, i) => [i + 1, 0, `assets/film/map-${m[2]}.webp`, m]), big(L)];
    const far = [shot('dragon', 32), shot('griffin', 40), 'map-canyon', shot('dragon', 90), 'map-kings', shot('griffin', 60), 'map-amber', shot('dragon', 60), 'map-crowns', shot('griffin', 20), 'map-spawn', shot('dragon', 130)].map(u => u.startsWith('map') ? `assets/film/${u}.webp` : u);
    let n = 0; for (const r of [-1, 1]) for (let c = -2; c <= 3; c++) T.push([c, r, far[n++]]); T.push([-1, 0, 'assets/film/map-griffin.webp'], [-2, 0, 'assets/film/map-dragon.webp']);
    $('#wallx').innerHTML = T.map(([c, r, u, m, b]) => `<figure class="${b ? 'big' : ''}"><img src="${u}" alt="${m ? m[0] : ''}" decoding="async">${m ? `<figcaption><b>${m[0]}</b><span>${m[1]}</span></figcaption>` : ''}</figure>`).join('');
    tiles = $$('#wallx figure').map((el, i) => ({ el, c: T[i][0], r: T[i][1], b: T[i][4], cap: el.querySelector('figcaption') }));
  };
  const flight = () => {
    const m = $('#maps'), r = m.getBoundingClientRect(), H = innerHeight, W = innerWidth, there = r.top <= 1 && r.bottom > 0; m.style.visibility = there ? 'visible' : 'hidden'; if (!there) return;
    const p = clamp(prog(m)), L = MAPS.length + 1, T = tall.matches, far = T ? .37 : .3, close = T ? .84 : .74, out = io(seg(p, 0, .2)), hold = seg(p, .2, .34), into = io(seg(p, .34, .47)), go = seg(p, .45, .87), last = io(seg(p, .87, 1));
    let z = 1 + (far - 1) * out - hold * .025; z += (close - z) * into; z += (1 - z) * last;
    // the camera rests a little on every map
    const g = go * (L - 2), gi = Math.floor(g), x = into * 1 + (gi + io(clamp((g - gi - .16) / .68))) * (go > 0 ? 1 : 0) + last;
    const y = 0, deep = 1 - into, gap = 1.05;
    for (const t of tiles) {
      const near = 1 + Math.abs(t.c) * .05 * deep * (1 - out) * 6 + (t.r ? (1 - out) * .5 : 0), px = (t.c - x) * gap * z * near, py = (t.r - y) * gap * z * near + (t.r ? 0 : 0) + (t.c % 2 ? .035 : -.02) * deep * out * (hold * 1.6 - .5);
      if (Math.abs(px) > .5 + z * .6 || Math.abs(py) > .5 + z * .6) { if (t.on !== 0) { t.el.style.visibility = 'hidden'; t.on = 0; } continue; }
      const s = t.b ? z : z / .74; t.el.style.transform = `translate3d(${(px * W).toFixed(1)}px,${(py * H).toFixed(1)}px,0) translate(-50%,-50%) scale(${s.toFixed(4)})`;
      if (t.on !== 1) { t.el.style.visibility = 'visible'; t.on = 1; }
      t.el.firstElementChild.style.transform = t.b ? '' : `translate3d(${(px * -7).toFixed(2)}%,0,0) scale(1.16)`;
      if (t.b) t.el.style.setProperty('--g', t.c ? last.toFixed(3) : (1 - out).toFixed(3));
      if (t.cap) { const k = into * (1 - clamp(Math.abs(t.c - x) * 2.2 - .25)); t.cap.style.opacity = k.toFixed(3); t.cap.style.transform = `translate3d(0,${((1 - k) * 40).toFixed(1)}px,0)`; }
    }
    const h = $('.mhead', m), show = ease(seg(p, .1, .2)) * (1 - ease(seg(p, .34, .41))); h.style.opacity = show.toFixed(3); h.style.transform = `scale(${(1.5 - .5 * io(seg(p, .06, .22)) + 1.6 * into).toFixed(3)})`; $('.mveil', m).style.opacity = (show * .62).toFixed(3);
  };
  /* the second scene steps back and gets darker while the page slides over it; the last screen opens like a gate */
  const leave = () => {
    const f = $('#film2'), H = innerHeight, r = f.getBoundingClientRect(), s = f.firstElementChild, k = clamp(1 - r.bottom / H); f.style.visibility = r.top <= 1 ? 'visible' : 'hidden';
    if (r.bottom > 0 && r.top < H) { s.style.transform = k ? `translate3d(0,${(k * 38).toFixed(2)}svh,0) scale(${(1 - k * .16).toFixed(4)})` : ''; s.style.opacity = (1 - k * .7).toFixed(3); $('.wg', f).style.opacity = clamp(prog(f) / .035); }
    const e = $('#fin'), b = e.getBoundingClientRect(); if (b.top < H && b.bottom > 0) { const v = ease(clamp((H - b.top) / H)), i = $('.fbg', e); i.style.clipPath = `inset(${((1 - v) * 30).toFixed(2)}% ${((1 - v) * 34).toFixed(2)}%)`; i.firstElementChild.style.transform = `scale(${(1.5 - .5 * v).toFixed(4)})`; }
    const c = $('.screen'), q = c.getBoundingClientRect(); if (q.top < H * 1.4 && q.bottom > -H) { const t = q.top + q.height / 2, v = ease(clamp((H * 1.25 - t) / (H * .7))); c.style.transform = `perspective(1200px) rotateX(${((1 - v) * 24).toFixed(2)}deg) scale(${(.5 + .5 * v).toFixed(4)})`; }
  };

  let born = 0, films = [], on = false, ready = false, drop = null;
  const map1 = p => HERO + clamp(p) * (COUNT.dragon - 1 - HERO);
  const frame = () => {
    if (!on) return; requestAnimationFrame(frame);
    films.forEach((f, i) => {
      const sec = f.cv.closest('.film'), r = sec.getBoundingClientRect(); if (r.bottom < -80 || r.top > innerHeight + 80) return;
      const p = prog(sec);
      if (i === 0) {
        if (drop !== null) f.want = f.pos = drop; else f.want = still ? HERO : map1(p);
        setKit(clamp(Math.floor((p - K0) / KW), 0, KITS.length - 1)); f.y = at(tall.matches ? HEAD_Y : HEAD_YD, p); f.v = ready ? Math.min(born, wordAt(p)) : 0;
      } else { f.want = still ? 32 : clamp(p) * (f.N - 1); const n = TIERS.length, v = clamp(p * 1.03) * n - .5, i = Math.floor(v), k = clamp((v - i - .28) / .44); setTier(clamp(Math.round(v), 0, n - 1)); f.v = clamp(i + k * k * (3 - 2 * k), 0, n - 1); f.y = tall.matches ? .135 : .24; }
      $$('.lay', sec).forEach(l => { const a = +l.dataset.from, z = +l.dataset.to; l.classList.toggle('on', drop === null && ready && p >= a - .001 && p < z); l.style.transform = still ? '' : `translate3d(0,${((clamp((p - a) / (z - a)) - .5) * -5).toFixed(2)}svh,0)`; });
      f.draw();
    });
    if (!still) { flight(); leave(); }
  };

  /* ---------- the loading screen: chunks of the real map appear, then the camera falls into it ---------- */
  const intro = async f => {
    const box = $('#intro'), seen = sessionStorage.getItem('cm_in') || still || lite || scrollY > 40, step = lite ? 8 : 2;
    const cv = $('#chunks'), g = cv.getContext('2d'), N = 25, map = new Image(); map.src = 'assets/film/map.png'; await map.decode().catch(() => { });
    const cells = []; for (let x = 0; x < N; x++) for (let y = 0; y < N; y++) cells.push([x, y, Math.hypot(x - 12, y - 12) + Math.random() * 2.4]); cells.sort((a, b) => a[2] - b[2]);
    let got = 0, shown = 0, fin = false; const t0 = performance.now();
    const paint = () => { shown += (got - shown) * .14; if (got === 1 && shown > .995) shown = 1; const k = shown * cells.length | 0; for (let i = cv._k || 0; i < k; i++) { const [x, y] = cells[i]; map.naturalWidth ? g.drawImage(map, x, y, 1, 1, x, y, 1, 1) : (g.fillStyle = '#7d1420', g.fillRect(x, y, 1, 1)); } cv._k = k; $('#ldPct').textContent = Math.round(shown * 100) + '%'; if (shown < 1 && !fin) requestAnimationFrame(paint); };
    requestAnimationFrame(paint);
    if (seen) await f.load(HERO, HERO, 1); else { const total = Math.floor(HERO / step) + 1; await Promise.race([f.load(0, HERO, step, n => got = n / total), new Promise(r => setTimeout(r, 9000))]); }
    got = 1; if (!seen) await new Promise(r => setTimeout(r, Math.max(450, 1500 - (performance.now() - t0))));
    fin = true; f.size(); document.documentElement.classList.remove('intro'); sessionStorage.setItem('cm_in', '1');
    if (!seen) {
      drop = 0; const skip = () => { t = Math.min(t, performance.now() - 2600); }; let t = performance.now();
      ['wheel', 'touchmove', 'keydown', 'pointerdown'].forEach(e => addEventListener(e, skip, { once: true, passive: true }));
      box.classList.add('go');
      await new Promise(done => { const s = () => { const k = clamp((performance.now() - t) / 2700), e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; drop = e * HERO; k < 1 ? requestAnimationFrame(s) : done(); }; s(); });
      drop = null;
    }
    box.remove(); ready = true; if (still) born = 1; else { const t = performance.now(), s = () => { const k = clamp((performance.now() - t) / 1300); born = k * k * (3 - 2 * k); if (k < 1) requestAnimationFrame(s); else born = 99; }; s(); }
    // the rest, coarse to fine
    if (!still && !lite) { for (const s of [8, 4, 2, 1]) await f.load(HERO, f.N - 1, s); } else if (!still) await f.load(HERO, f.N - 1, 8);
  };

  let started = false;
  const start = () => {
    started = true;
    $('#kBar').innerHTML = KITS.map(k => `<button type="button" aria-label="${k.name}"><img class="px" src="assets/items/${k.id}.png" alt="" width="64" height="64"></button>`).join('');
    $('#kBar').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const i = $$('#kBar button').indexOf(b), s = $('#film1'), y = s.offsetTop + (K0 + (i + .5) * KW) * (s.offsetHeight - innerHeight); window.lenis ? lenis.scrollTo(y, { duration: .9 }) : scrollTo(0, y); });
    wall();
    films = $$('.film').map(s => new Film(s.dataset.film, $('.bk', s))); const fresh = () => films.forEach(f => f.size()); document.fonts.load('900 100px Archivo').then(fresh, fresh); Promise.all(WORDS.map(w => w[1].decode ? w[1].decode().catch(() => { }) : 0)).then(fresh);
    setKit(0); setTier(0);
    intro(films[0]);
    new IntersectionObserver((e, o) => { if (e.some(x => x.isIntersecting)) { o.disconnect(); (async () => { for (const s of lite || still ? [8] : [8, 4, 2, 1]) await films[1].load(0, films[1].N - 1, s); })(); } }, { rootMargin: '250% 0px' }).observe($('#film2'));
    let t = tall.matches; addEventListener('resize', () => { if (tall.matches !== t) { t = tall.matches; wall(); films.forEach(f => { f.im = []; f.load(0, f.N - 1, 4).then(() => f.load(0, f.N - 1, 1)); }); } films.forEach(f => f.size()); });
  };

  /* ---------- changing page: elevator doors, the same way a duel starts ---------- */
  let busy = false;
  const doors = go => {
    if (still || !window.gsap) return go(); if (busy) return setTimeout(() => go(), 420);
    busy = true; const [a, b] = $$('#doors i'); $('#doors').style.visibility = 'visible';
    gsap.timeline({ onComplete() { busy = false; $('#doors').style.visibility = ''; } })
      .fromTo(a, { yPercent: -101 }, { yPercent: 0, duration: .34, ease: 'power3.in' }, 0).fromTo(b, { yPercent: 101 }, { yPercent: 0, duration: .34, ease: 'power3.in' }, 0)
      .add(go).add(() => { const h = $$('.hdr').find(e => e.offsetParent), t = h && h.closest('.view').querySelector('.page'); if (h) gsap.from(h, { scale: 1.55, duration: 1.5, ease: 'expo.out', clearProps: 'transform' }); if (t) gsap.from(t, { scale: .93, opacity: 0, duration: .9, ease: 'expo.out', clearProps: 'transform,opacity', transformOrigin: '50% 0' }); }).to(a, { yPercent: -101, duration: .55, ease: 'power3.out' }, '+=.06').to(b, { yPercent: 101, duration: .55, ease: 'power3.out' }, '<');
  };

  window.CINE = {
    doors,
    view(v) {
      const h = v === 'home'; document.documentElement.classList.toggle('home', h);
      if (!h) { on = false; document.documentElement.classList.remove('intro'); const i = $('#intro'); if (i && !started) i.style.display = 'none'; return; }
      if (!started) { const i = $('#intro'); if (i) i.style.display = ''; start(); } else films.forEach(f => f.size());
      if (!on) { on = true; requestAnimationFrame(frame); }
    }
  };
})();
