// CMCPVP site: router, pages, widgets, live metrics and Discord login.
(() => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const D = window.CMDATA || { players: [], news: [], roles: {} };
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
if (window.dayjs && window.dayjs_plugin_relativeTime) dayjs.extend(dayjs_plugin_relativeTime);

/* ---------- tiers, colours, points ---------- */
const LADDER = CM.tiers.filter(t => t !== 'LT6');                    // HT1 … LT5
// two tones only: red for the top tiers, white and greys below
const GROUP_COL = ['#E3172B', '#8f0c18', '#f4f4f5', '#a1a1aa', '#3f3f46'];
const LIGHT = g => g === 3 || g === 4;
const tierGroup = t => t ? Math.min(+t[2], 5) : 0;                    // 1–5
const tierCol = t => {
  if (!t) return '#3f3f46';
  const g = tierGroup(t), base = GROUP_COL[g - 1], k = { H: 1, M: .82, L: .66 }[t[0]] ?? .66;
  if (LIGHT(g)) return `color-mix(in srgb, ${base} ${Math.round(k * 100)}%, #3f3f46)`;
  return `color-mix(in srgb, ${base} ${Math.round(k * 100)}%, #111)`;
};
const points = t => { const i = CM.tiers.indexOf(t); return i < 0 ? 0 : (CM.tiers.length - i) * 10; };
const tierTag = t => t ? `<span class="tier" style="--tc:${tierCol(t)};color:${LIGHT(tierGroup(t)) ? '#0a0a0a' : '#fff'}">${t}</span>` : `<span class="tier none">UNTESTED</span>`;
const kitName = id => (CM.kits.find(k => k.id === id) || {}).name || id;
const kitImg = (id, w) => `<img class="px" src="${CM.item(id)}" alt="${kitName(id)}" data-tip="${kitName(id)}"${w ? ` style="width:${w}px"` : ''}>`;
const hue = s => [...s].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 360, 7);
const initial = n => ([...n.replace(/[^\p{L}\p{N}]/gu, '')][0] || '?').toUpperCase();
const ava = p => {
  const bg = ['#E3172B', '#8f0c18', '#27272a', '#3f3f46'][hue(p.name) % 4];
  const img = p.id && p.avatar ? `<img src="https://cdn.discordapp.com/avatars/${p.id}/${p.avatar}.png?size=96" alt="" loading="lazy" onerror="this.remove()">` : '';
  return `<span class="ava" style="--c:${bg}">${img || ''}<span style="position:absolute;z-index:-1">${esc(initial(p.name))}</span></span>`;
};
const real = D.players.map(p => ({ ...p, kits: p.kits || [] }));
const tested = real.filter(p => p.tier);
const sample = CM.sample.map((p, i) => ({ ...p, id: 's' + i, badges: [] }));

/* ---------- small helpers ---------- */
const fill = (root = document) => {
  $$('[data-ip]', root).forEach(e => e.textContent = CM.ip);
  $$('[data-discord]', root).forEach(e => e.href = CM.discord);
  $$('[data-versions]', root).forEach(e => e.textContent = CM.versions);
  $$('[data-goal]', root).forEach(e => e.textContent = CM.goal);
  $$('[data-city]', root).forEach(e => e.textContent = [CM.location.city, CM.location.country].filter(Boolean).join(', '));
  $$('[data-client-name]', root).forEach(e => e.textContent = CM.client.name);
  $$('[data-client-by]', root).forEach(e => e.textContent = CM.client.by);
  $$('[data-client-dl]', root).forEach(e => e.href = CM.client.download);
  $$('[data-client-site]', root).forEach(e => e.href = CM.client.site || CM.client.download);
  $$('[data-client-discord]', root).forEach(e => e.href = CM.client.discord || CM.discord);
  $$('[data-client-yt]', root).forEach(e => e.href = 'https://www.youtube.com/watch?v=' + CM.client.video);
  $$('[data-locnote]', root).forEach(e => e.textContent = CM.location.sample ? 'Sample location: set the real one in assets/cm.js.' : '');
  $$('[data-ipnote]', root).forEach(e => e.textContent = 'Paste it in Multiplayer, Add Server. Cracked and premium accounts both work.');
  $$('[data-clientnote]', root).forEach(e => e.textContent = CM.client.sample ? 'The download button opens the Discord until the real download link is set.' : '');
  if (window.lucide) lucide.createIcons();
  tips(root);
};
const tips = (root = document) => {
  if (!window.tippy) return;
  $$('[data-tip]', root).forEach(el => { if (!el._tippy) tippy(el, { content: el.dataset.tip, theme: 'cm', animation: 'shift-away', delay: [120, 0] }); });
  $$('[data-mctip]', root).forEach(el => { if (!el._tippy) tippy(el, { content: el.dataset.mctip, allowHTML: true, theme: 'mc', animation: 'shift-away', offset: [0, 8] }); });
};
const notyf = window.Notyf ? new Notyf({ duration: 2600, position: { x: 'center', y: 'bottom' }, types: [{ type: 'info', background: '#111114', icon: false }] }) : null;
const toast = (msg, type = 'success') => notyf && notyf.open({ type, message: msg });
const burst = (el, colors = ['#E3172B', '#ffffff', '#8f0c18']) => {
  if (!window.confetti || still) return;
  const r = el.getBoundingClientRect();
  confetti({ particleCount: 70, spread: 70, startVelocity: 38, scalar: .9, shapes: ['square'], colors, origin: { x: (r.left + r.width / 2) / innerWidth, y: (r.top + r.height / 2) / innerHeight } });
};
document.addEventListener('cm:copied', e => { toast(`Copied <b>${esc(CM.ip)}</b>. Paste it in Multiplayer.`); burst(e.detail); });

/* ---------- smooth scroll ---------- */
let lenis = null;
if (window.Lenis && window.gsap && !still) {
  gsap.registerPlugin(ScrollTrigger, Flip);
  lenis = new Lenis({ lerp: .085 }); window.lenis = lenis;
  lenis.on('scroll', ScrollTrigger.update);
  gsap.ticker.add(t => lenis.raf(t * 1000)); gsap.ticker.lagSmoothing(0);
} else if (window.gsap) gsap.registerPlugin(ScrollTrigger, Flip);
addEventListener('scroll', () => { const h = document.documentElement.scrollHeight - innerHeight; $('#bar').style.width = (h > 0 ? scrollY / h * 100 : 0) + '%'; }, { passive: true });

/* ---------- live metrics (Minecraft server + Discord invite), every 60 s ---------- */
const M = {};
const setM = (k, v) => {
  M[k] = v;
  $$(`[data-m="${k}"]`).forEach(el => {
    const n = parseInt(v, 10), old = parseInt(el.textContent, 10);
    if (window.countUp && !isNaN(n) && !still) { const c = new countUp.CountUp(el, n, { startVal: isNaN(old) ? 0 : old, duration: 1.2, separator: ',' }); c.start(); }
    else el.textContent = v;
  });
  if (k === 'members') goal();
};
const goal = () => {
  const n = +M.members || 0, pct = Math.min(100, n / CM.goal * 100);
  if (window.gsap) gsap.to('#xpbar', { width: pct + '%', duration: 1.4, ease: 'power3.out' }); else $('#xpbar').style.width = pct + '%';
  $('#goaltxt').textContent = n >= CM.goal ? 'Goal reached. The server is opening.' : `${CM.goal - n} more to open the server.`;
};
const SRV_D = { online: false, count: 0, max: 0, version: '', list: [], checked: false };
const live = async () => {
  try {
    const d = await (await fetch('https://api.mcsrvstat.us/3/' + encodeURIComponent(CM.ip))).json();
    setM('status', d.online ? 'Online' : 'Offline'); setM('players', d.online ? String(d.players?.online ?? 0) : '0');
    SRV_D.online = !!d.online; SRV_D.count = d.players?.online ?? 0; SRV_D.max = d.players?.max ?? 0; SRV_D.version = d.version || ''; SRV_D.list = d.players?.list || []; SRV_D.checked = true;
    if (rendered.tiers) drawSrc();
    $$('[data-dot]').forEach(x => x.className = 'dot ' + (d.online ? 'on' : 'off'));
  } catch { if (!M.status) { setM('status', 'Unknown'); setM('players', '0'); } }
  try {
    const d = await (await fetch('https://discord.com/api/v10/invites/' + CM.discord.split('/').pop() + '?with_counts=true')).json();
    if (d.approximate_member_count != null) { setM('members', String(d.approximate_member_count)); setM('online', String(d.approximate_presence_count)); return; }
    throw 0;
  } catch { if (!M.members) { setM('members', String(real.length + 1)); setM('online', '–'); } }   // fallback: the last Discord export
};
const clock = () => { try { $('#clock').textContent = new Intl.DateTimeFormat('en-GB', { hour: '2-digit', minute: '2-digit', timeZone: CM.location.tz }).format(new Date()); } catch { } };

/* ---------- hotbars ---------- */
const hotbar = (el, hideHero) => {
  const hot = ['sword', 'axe', 'mace', 'crystal', 'uhc', 'pot', 'nethpot', 'sumo', ''];
  el.innerHTML = hot.map((k, i) => {
    const kit = CM.kits.find(x => x.id == k);
    const tip = kit ? `<div class="mctip">${kit.name}<em>${kit.tag}</em></div>` : '';
    return `<div class="sl${i == 0 ? ' sel' : ''}" data-i="${i}"${kit ? ` data-mctip="${esc(tip)}"` : ''}>${k ? `<img src="${CM.item(k)}" alt="${kit.name}"${hideHero && (i == 0 || i == 2) ? ' style="opacity:0"' : ''}>` : ''}<i class="slf"></i></div>`;
  }).join('');
  // number keys and clicks select a slot, like in game
  el.addEventListener('click', e => { const s = e.target.closest('.sl'); if (!s) return; $$('.sl', el).forEach(x => x.classList.toggle('sel', x === s)); });
};
hotbar($('#hot'), true); hotbar($('#hot2'));

/* ---------- stat strips and scroll motion hook ---------- */
const stats = (box, items) => { if (!box) return; box.innerHTML = items.map(([k, v, sub, ic]) => `<div class="stat"><span class="k"><i data-lucide="${ic}"></i>${k}</span><b>${v}</b><span class="s">${sub}</span></div>`).join(''); if (window.lucide) lucide.createIcons(); tips(box);
  // only play a stat whose value changed, so the minute-by-minute refresh does not replay them all
  const prev = box._prev || {}; box._prev = {};
  $$('.stat', box).forEach((c, i) => { const k = items[i][0], v = String(items[i][1]); box._prev[k] = v; if (prev[k] !== v) statIn(c, prev[k]); }); };
/* stats play in when they scroll into view: numbers count up, words decode letter by letter */
const onSeen = (el, fn) => { if (still || !('IntersectionObserver' in window)) return fn(); const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { io.disconnect(); fn(); } }, { threshold: .35 }); io.observe(el); };
const statIn = (card, was) => {
  const b = card.querySelector('b'); if (!b || still || !window.gsap) return;
  const txt = b.textContent, n = Number(txt.replace(/,/g, '')), num = txt.trim() !== '' && !isNaN(n), first = was === undefined, from = first || isNaN(Number(was)) ? 0 : Number(was);
  if (first) gsap.set(card, { opacity: 0, y: 24, scale: .96 }); if (num) b.textContent = String(from);
  onSeen(card, () => {
    const i = first ? [...card.parentElement.children].indexOf(card) : 0;
    if (first) gsap.to(card, { opacity: 1, y: 0, scale: 1, duration: .7, delay: i * .09, ease: 'back.out(1.6)', clearProps: 'transform,opacity' });
    if (num) { const o = { v: from }; gsap.to(o, { v: n, duration: 1.4, delay: i * .09 + .1, ease: 'power3.out', onUpdate: () => b.textContent = Math.round(o.v).toLocaleString('en-US') }); return; }
    const G = 'ABCDEFGHJKLMNOPQRSTUVWXYZ0123456789#%&', o = { p: 0 };
    gsap.to(o, { p: 1, duration: .9, delay: i * .09 + .1, ease: 'none', onUpdate: () => { const k = Math.floor(o.p * txt.length); b.textContent = txt.slice(0, k) + [...txt.slice(k)].map(c => c === ' ' ? ' ' : G[Math.random() * G.length | 0]).join(''); }, onComplete: () => b.textContent = txt });
  });
};
/* ---------- card designs: every box gets its own decoration layer behind its content ---------- */
const SKIN = [
  ['.stat, .wd', 'icon bars grid'], ['.feat', 'num hatch'], ['.js', 'hatch'], ['.step', 'icon hatch'], ['.kitc', 'item pixels'],
  ['.tx', 'big hatch'], ['.pcard', 'burst'], ['.plc, .col', 'pixels'], ['.ncard', 'hatch tag'], ['.fact', 'corners'],
  ['.panel, .table, .ipcard, .mapcard', 'corners grid'], ['.faq details, .rules li', 'hatch'], ['.emptybox', 'radar grid'],
  ['.band, .end', 'streak grid'], ['.sampleflag', 'hatch']
];
const deco = (root = document) => {
  SKIN.forEach(([sel, kinds]) => $$(sel, root).forEach((el, i) => {
    if (el.querySelector(':scope > .dk')) return;
    const k = kinds.split(' '), dk = document.createElement('i');
    dk.className = 'dk ' + k.map(x => 'k-' + x).join(' '); dk.setAttribute('aria-hidden', 'true');
    let h = '<u class="tex"></u><b class="cn"></b>';
    if (k.includes('icon')) { const ic = el.querySelector('.k svg, .k .lucide, svg.lucide'); if (ic) h += `<span class="wm">${ic.outerHTML}</span>`; }
    if (k.includes('num')) h += `<span class="wn">${String([...el.parentElement.children].filter(c => c.matches(sel)).indexOf(el) + 1).padStart(2, '0')}</span>`;
    if (k.includes('big')) { const t = (el.querySelector('h3') || {}).textContent || ''; h += `<span class="wn big">${esc(t.replace(/\D/g, '') || '')}</span>`; }
    if (k.includes('item')) { const im = el.querySelector('img'); if (im) h += `<img class="wi px" src="${im.getAttribute('src')}" alt="">`; }
    if (k.includes('bars')) h += `<span class="eq">${Array.from({ length: 14 }, (_, j) => `<s style="--h:${18 + ((j * 37 + i * 11) % 70)}%;--d:${(j % 5) * .15}s"></s>`).join('')}</span>`;
    if (k.includes('radar')) h += '<span class="rd"><s></s><s></s><s></s></span>';
    if (k.includes('burst')) h += '<span class="bs"></span>';
    if (k.includes('streak')) h += '<span class="st"></span>';
    if (k.includes('tag')) h += '<span class="tg"></span>';
    dk.innerHTML = h; el.classList.add('skin'); el.prepend(dk);
  }));
};
// soft light that follows the pointer inside a card
document.addEventListener('pointermove', e => {
  const c = e.target.closest && e.target.closest('.skin'); if (!c) return;
  const r = c.getBoundingClientRect(); c.style.setProperty('--mx', (e.clientX - r.left) + 'px'); c.style.setProperty('--my', (e.clientY - r.top) + 'px');
}, { passive: true });
const motion = el => { deco(el); window.MOTION && MOTION.scan(el); };

/* ---------- sample flag ---------- */
const sampleFlag = (box, on, label, cb) => {
  if (tested.length) { box.innerHTML = ''; return; }
  box.innerHTML = `<div class="sampleflag"><i data-lucide="info"></i><span>No official tier tests are posted yet. ${on ? 'Showing sample players so you can see how it looks.' : 'Showing real members.'}</span><span class="sp"></span><label class="switch"><input type="checkbox" ${on ? 'checked' : ''}><span class="sw"></span>${label}</label></div>`;
  $('input', box).addEventListener('change', e => cb(e.target.checked));
  if (window.lucide) lucide.createIcons();
};

/* ---------- home: podium, ladder, news, launcher ---------- */
let lbSample = !tested.length;
const ranked = (list, kit) => list.filter(p => !kit || p.kits.includes(kit)).sort((a, b) => points(b.tier) - points(a.tier) || b.kits.length - a.kits.length || a.name.localeCompare(b.name));
const podium = () => {
  const top = ranked(lbSample ? sample : (tested.length ? tested : real)).slice(0, 3);
  const order = [1, 0, 2].filter(i => top[i]);
  $('#podium').innerHTML = order.map(i => { const p = top[i]; return `<div class="pcard p${i + 1}" data-name="${esc(p.name)}" tabindex="0" role="button" data-tilt data-tilt-max="8" data-tilt-glare data-tilt-max-glare=".12"><span class="place">#${i + 1}</span>${ava(p)}<span class="nm">${esc(p.name)}</span>${tierTag(p.tier)}<span class="kits">${p.kits.map(k => kitImg(k)).join('')}</span><span class="note">${esc(p.region || 'Region not set')}</span></div>`; }).join('');
  sampleFlag($('#sampleTop'), lbSample, 'Sample players', v => { lbSample = v; podium(); if (rendered.leaderboard) pages.leaderboard(); });
  if (window.VanillaTilt && !still) VanillaTilt.init($$('#podium [data-tilt]'));
  tips($('#podium'));
};
$('#ladder').innerHTML = [...LADDER].reverse().map(t => `<span style="--tc:${tierCol(t)};color:${LIGHT(tierGroup(t)) ? '#0a0a0a' : '#fff'}" data-tip="${t}: ${points(t)} points">${t}</span>`).join('');
const newsCard = n => `<article class="ncard"><div class="meta"><span class="chip ${n.type === 'Announcement' ? 'r' : ''}">${esc(n.type)}</span><span data-tip="${esc(n.date)}">${window.dayjs ? dayjs(n.date).fromNow() : n.date}</span></div><h3>${esc(n.title)}</h3><p>${esc(n.body)}</p></article>`;
const news = D.news.length ? D.news : [{ date: D.updated || '', type: 'Update', title: 'News coming soon', body: 'Posts from the Discord appear here.' }];
$('#newsSlides').innerHTML = news.map(n => `<div class="swiper-slide">${newsCard(n)}</div>`).join('');
if (window.Swiper) new Swiper('#newsSwiper', { slidesPerView: 1.1, spaceBetween: 14, grabCursor: true, navigation: { nextEl: '.snav .nn', prevEl: '.snav .np' }, breakpoints: { 700: { slidesPerView: 2.1 }, 1000: { slidesPerView: 3 } } });
// the real launcher: a frame from the client's own showcase video
const launcherHTML = `<img class="shot" src="assets/brand/matrex-app.jpg" alt="The ${esc(CM.client.name)} launcher, Play screen" width="1160" height="649" loading="lazy">`;
$$('.launcher').forEach(l => l.innerHTML = launcherHTML);
if (window.VanillaTilt && !still) VanillaTilt.init($$('.launcher'));

/* ---------- globe (d3-geo) ---------- */
const REG = { 'Europe': [10, 50], 'North America': [-98, 40], 'South America': [-60, -15], 'Asia': [105, 35], 'Oceania': [134, -25], 'Middle East': [45, 27], 'Africa': [15, 5] };
const SRV = [CM.location.lon, CM.location.lat];
const pingTo = c => Math.round(d3.geoDistance(c, SRV) * 6371 * .014 + 12);
const pings = () => {
  if (!window.d3 || !d3.geoDistance) return;
  const rows = Object.entries(REG).map(([n, c]) => [n, pingTo(c)]).sort((a, b) => a[1] - b[1]);
  $$('[data-pings]').forEach(el => el.innerHTML = rows.map(([n, ms]) => `<div class="pingrow"><span>${n}</span><span class="t"><i style="width:${Math.min(100, ms / 2.6)}%;background:${ms < 60 ? '#ffffff' : ms < 130 ? '#a1a1aa' : '#E3172B'}"></i></span><b>~${ms} ms</b></div>`).join(''));
};
const globes = {};
const globe = id => {
  const svg = $('#' + id);
  if (!svg || !window.d3 || !window.topojson || !window.WORLD || globes[id]) return;
  const land = topojson.feature(WORLD, WORLD.objects.countries);
  const NS = 'http://www.w3.org/2000/svg', mk = (t, a) => { const e = document.createElementNS(NS, t); for (const k in a) e.setAttribute(k, a[k]); svg.appendChild(e); return e; };
  const defs = mk('defs', {}); defs.innerHTML = `<radialGradient id="g${id}" cx="40%" cy="35%"><stop offset="0" stop-color="#1c1c22"/><stop offset="1" stop-color="#0a0a0c"/></radialGradient>`;
  const sphere = mk('path', { fill: `url(#g${id})`, stroke: '#ffffff1f' });
  const grat = mk('path', { fill: 'none', stroke: '#ffffff0d' });
  const lands = mk('path', { fill: '#2b2b31', stroke: '#0a0a0c', 'stroke-width': .5 });
  const arcs = Object.values(REG).map(() => mk('path', { fill: 'none', stroke: '#E3172B', 'stroke-width': 1.4, 'stroke-dasharray': '3 4', opacity: .8 }));
  const dots = Object.keys(REG).map(n => mk('circle', { r: 3.5, fill: '#fff' }));
  const ring = mk('circle', { fill: 'none', stroke: '#E3172B', 'stroke-width': 2 });
  const pin = mk('circle', { r: 6, fill: '#E3172B', stroke: '#fff', 'stroke-width': 2 });
  const g = { rot: [-SRV[0] + 30, -SRV[1] + 15], drag: false, t: 0 };
  const proj = d3.geoOrthographic().clipAngle(90), path = d3.geoPath(proj), graticule = d3.geoGraticule10();
  const draw = () => {
    const w = svg.clientWidth || 500, h = svg.clientHeight || 360, s = Math.min(w, h) / 2 - 14;
    proj.translate([w / 2, h / 2]).scale(s).rotate(g.rot);
    sphere.setAttribute('d', path({ type: 'Sphere' })); grat.setAttribute('d', path(graticule)); lands.setAttribute('d', path(land));
    Object.values(REG).forEach((c, i) => {
      arcs[i].setAttribute('d', path({ type: 'LineString', coordinates: [c, SRV] }) || '');
      const vis = d3.geoDistance(c, [-g.rot[0], -g.rot[1]]) < Math.PI / 2, p = proj(c);
      dots[i].setAttribute('cx', p[0]); dots[i].setAttribute('cy', p[1]); dots[i].style.display = vis ? '' : 'none';
    });
    const vis = d3.geoDistance(SRV, [-g.rot[0], -g.rot[1]]) < Math.PI / 2, p = proj(SRV);
    [pin, ring].forEach(e => { e.setAttribute('cx', p[0]); e.setAttribute('cy', p[1]); e.style.display = vis ? '' : 'none'; });
    g.t = (g.t + .02) % 1; ring.setAttribute('r', 6 + g.t * 22); ring.setAttribute('opacity', 1 - g.t);
    arcs.forEach(a => a.setAttribute('stroke-dashoffset', -g.t * 70));
  };
  let lx, ly;
  svg.addEventListener('pointerdown', e => { g.drag = true; lx = e.clientX; ly = e.clientY; svg.setPointerCapture(e.pointerId); });
  svg.addEventListener('pointermove', e => { if (!g.drag) return; g.rot[0] += (e.clientX - lx) * .35; g.rot[1] = Math.max(-60, Math.min(60, g.rot[1] - (e.clientY - ly) * .35)); lx = e.clientX; ly = e.clientY; });
  svg.addEventListener('pointerup', () => g.drag = false);
  globes[id] = { step: () => { if (!g.drag && !still) g.rot[0] += .12; draw(); } };
  draw();
};
const spin = () => { Object.entries(globes).forEach(([id, g]) => { const el = $('#' + id); if (el && el.getBoundingClientRect().height && el.closest('.view.on')) g.step(); }); requestAnimationFrame(spin); };

/* ---------- pages ---------- */
const rendered = {};
const state = { q: '', kit: '', region: '', cols: false, src: 'discord' };
const norm = n => String(n || '').toLowerCase().replace(/[^a-z0-9_]/g, '');
const segInd = () => { const b = $('#tierSrc .on'), i = $('#tierSrc .segind'); if (b && i) { i.style.left = b.offsetLeft + 'px'; i.style.width = b.offsetWidth + 'px'; } };
// Discord members and Minecraft server players are two separate lists
const drawSrc = (animate) => {
  const srv = state.src === 'server', page = $('.view[data-view="tiers"]');
  $('#cntD').textContent = real.length; $('#cntS').textContent = SRV_D.count;
  $$('#tierSrc [data-src]').forEach(b => { b.classList.toggle('on', b.dataset.src === state.src); b.setAttribute('aria-selected', b.dataset.src === state.src); });
  segInd();
  $('#tierLead').textContent = srv ? 'Everyone playing on the Minecraft server right now. Players whose Minecraft name matches a Discord member show their tier.' : 'Everyone in the CMCPVP Discord with their official tier, kits and region. Tiers come from tier tests and update with the Discord.';
  $$('.tools > :not(.search), #fkit, #tierSample, #tierOut', page).forEach(el => el.hidden = srv);
  $('#srvOut').hidden = !srv;
  if (srv) {
    const byName = new Map(real.map(p => [norm(p.name), p]));
    const list = SRV_D.list.filter(p => !state.q || norm(p.name).includes(norm(state.q)));
    const linked = SRV_D.list.filter(p => byName.has(norm(p.name))).length;
    stats($('#tierStats'), [
      ['Online now', SRV_D.count, SRV_D.checked ? (SRV_D.online ? 'On the Minecraft server' : 'The server is offline') : 'Checking the server…', 'activity'],
      ['Slots', SRV_D.max || '–', 'Maximum players', 'users'],
      ['Version', esc(SRV_D.version || CM.versions), 'Server software', 'box'],
      ['On Discord too', linked, 'Same name in the Discord', 'link']
    ]);
    let h;
    if (!SRV_D.checked) h = `<div class="emptybox">Checking who is on the server…</div>`;
    else if (!SRV_D.online) h = `<div class="emptybox"><b>The Minecraft server is offline.</b><br>Players show up here live while they are online. The server opens at ${CM.goal} Discord members.</div>`;
    else if (!SRV_D.list.length) h = `<div class="emptybox">${SRV_D.count} player${SRV_D.count === 1 ? '' : 's'} online. The server does not share their names.</div>`;
    else if (!list.length) h = `<div class="emptybox">No online player matches that name.</div>`;
    else h = `<div class="cards">${list.map(p => { const d = byName.get(norm(p.name)); return `<div class="plc" data-name="${esc(p.name)}" tabindex="0" role="button"><span class="ava mc"><img src="https://mc-heads.net/avatar/${encodeURIComponent(p.name)}/96" alt="" loading="lazy" onerror="this.src='https://mc-heads.net/avatar/MHF_Steve/96'"></span><span class="nm">${esc(p.name)}</span>${d ? tierTag(d.tier) : '<span class="chip">Not on Discord</span>'}<span class="sub"><i class="dot on"></i>Online now${d ? `<span>·</span>Discord: ${esc(d.name)}` : ''}</span></div>`; }).join('')}</div>`;
    $('#srvOut').innerHTML = h;
  } else {
    const regions = new Set(real.map(p => p.region).filter(Boolean)), kitsUsed = new Set(real.flatMap(p => p.kits));
    stats($('#tierStats'), [
      ['Members', real.length, 'Everyone in the Discord', 'users'],
      ['Tested', tested.length, tested.length ? 'With an official tier' : 'First tests coming soon', 'badge-check'],
      ['Kits played', `${kitsUsed.size}<small>/ ${CM.kits.length}</small>`, 'From members\' kit roles', 'swords'],
      ['Regions', `${regions.size}<small>/ ${CM.regions.length}</small>`, [...regions].slice(0, 3).join(', ') || 'None set yet', 'globe']
    ]);
  }
  if (animate && window.gsap && !still) gsap.fromTo([$('#tierStats'), srv ? $('#srvOut') : $('#tierOut')], { opacity: 0, y: 16, filter: 'blur(10px)' }, { opacity: 1, y: 0, filter: 'blur(0px)', duration: .55, ease: 'power3.out', clearProps: 'all' });
  motion(page);
};
const pages = {
  tiers() {
    if (!rendered.tiers) {
      $('#fkit').innerHTML = `<button class="fbtn on" data-kit="">All kits</button>` + CM.kits.map(k => `<button class="fbtn" data-kit="${k.id}"><img class="px" src="${CM.item(k.id)}" alt="">${k.name}</button>`).join('');
      $('#freg').innerHTML = `<option value="">All regions</option>` + CM.regions.map(r => `<option>${r}</option>`).join('');
      $('#fkit').addEventListener('click', e => { const b = e.target.closest('[data-kit]'); if (!b) return; state.kit = b.dataset.kit; $$('#fkit .fbtn').forEach(x => x.classList.toggle('on', x === b)); drawTiers(); });
      $('#freg').addEventListener('change', e => { state.region = e.target.value; drawTiers(); });
      $('#q').addEventListener('input', e => { state.q = e.target.value.trim(); if (state.src === 'server') drawSrc(); else drawTiers(); });
      $('#colsw').addEventListener('change', e => { state.cols = e.target.checked; drawTiers(true); });
      $('#tierSrc').addEventListener('click', e => { const b = e.target.closest('[data-src]'); if (!b || b.dataset.src === state.src) return; state.src = b.dataset.src; drawSrc(true); });
      addEventListener('resize', segInd);
      $('#tierX').innerHTML = [1, 2, 3, 4, 5].map(g => `<div class="tx" style="--tc:${GROUP_COL[g - 1]}"><h3>Tier ${g}</h3><div class="rk">${['HT', 'MT', 'LT'].map(r => { const t = r + g; return `<span><b style="background:${tierCol(t)};color:${LIGHT(g) ? '#0a0a0a' : '#fff'}">${t}</b><em>${points(t)} pts</em></span>`; }).join('')}</div><p>${['The best in the server. Few ever get here.', 'Top fighters who win most of their games.', 'Strong players with clean fundamentals.', 'Solid players still sharpening their game.', 'Where everyone starts after their first test.'][g - 1]}</p></div>`).join('');
    }
    drawSrc();
    drawTiers(true);
  },
  leaderboard() {
    if (!rendered.leaderboard) {
      $('#lbkits').innerHTML = `<button class="fbtn on" data-kit="">Overall</button>` + CM.kits.map(k => `<button class="fbtn" data-kit="${k.id}"><img class="px" src="${CM.item(k.id)}" alt="">${k.name}</button>`).join('');
      $$('#lbkits .fbtn').forEach(x => x.classList.toggle('on', x.dataset.kit === lbKit));
      $('#lbkits').addEventListener('click', e => { const b = e.target.closest('[data-kit]'); if (!b) return; lbKit = b.dataset.kit; $$('#lbkits .fbtn').forEach(x => x.classList.toggle('on', x === b)); drawLB(); });
    }
    sampleFlag($('#lbSample'), lbSample, 'Sample players', v => { lbSample = v; drawLB(); podium(); });
    drawLB();
  },
  news() {
    const types = [...new Set(news.map(n => n.type))];
    const draw = t => { $('#newsList').innerHTML = news.filter(n => !t || n.type === t).map(newsCard).join(''); fill($('#newsList')); motion($('#newsList')); };
    if (!rendered.news) {
      $('#newsF').innerHTML = `<button class="fbtn on" data-t="">All</button>` + types.map(t => `<button class="fbtn" data-t="${esc(t)}">${esc(t)}</button>`).join('');
      $('#newsF').addEventListener('click', e => { const b = e.target.closest('[data-t]'); if (!b) return; $$('#newsF .fbtn').forEach(x => x.classList.toggle('on', x === b)); draw(b.dataset.t); });
    }
    draw($('#newsF .fbtn.on').dataset.t);
  },
  server() {
    pings(); globe('globe2');
    if (!rendered.server) {
      $('#kitGrid').innerHTML = CM.kits.map((k, i) => { const n = real.filter(p => p.kits.includes(k.id)).length; return `<a class="kitc" href="#leaderboard" data-kitc="${k.id}" data-i="${i}"><img class="px" src="${CM.item(k.id)}" alt=""><b>${k.name}</b><span>${k.tag}</span><em>${n} player${n === 1 ? '' : 's'} on Discord</em></a>`; }).join('');
      const pick = i => $$('#kitGrid .kitc').forEach(c => c.classList.toggle('on', c.dataset.i == i));
      $('#hot2').addEventListener('mouseover', e => { const s = e.target.closest('.sl'); if (s) pick(s.dataset.i); });
      $('#hot2').addEventListener('click', e => { const s = e.target.closest('.sl'); if (s) pick(s.dataset.i); });
      $('#kitGrid').addEventListener('click', e => { const c = e.target.closest('.kitc'); if (c) { lbKit = c.dataset.kitc; if (rendered.leaderboard) $$('#lbkits .fbtn').forEach(x => x.classList.toggle('on', x.dataset.kit === lbKit)); } });
      pick(0);
    }
  },
  client() {
    const v = $('#clientVid'); if (!v || v._set) return; v._set = true;
    v.style.backgroundImage = `url(https://i.ytimg.com/vi/${CM.client.video}/maxresdefault.jpg)`;
    // the YouTube player only loads when someone presses play
    v.addEventListener('click', () => { v.innerHTML = `<iframe src="https://www.youtube-nocookie.com/embed/${CM.client.video}?autoplay=1&rel=0" title="Matrex Client showcase" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>`; v.classList.add('on'); }, { once: true });
  },
  login() { drawLogin(); },
  home() { pings(); globe('globe1'); }
};
const fuse = window.Fuse ? new Fuse(real, { keys: ['name'], threshold: .35 }) : null;
const drawTiers = (instant) => {
  let list = state.q && fuse ? fuse.search(state.q).map(r => r.item) : [...real];
  list = list.filter(p => (!state.kit || p.kits.includes(state.kit)) && (!state.region || p.region === state.region));
  const out = $('#tierOut');
  const flipState = window.Flip && !instant && !still ? Flip.getState('#tierOut .plc, #tierOut .col li') : null;
  if (!list.length) out.innerHTML = `<div class="emptybox">No players match. Try another kit or region.</div>`;
  else if (state.cols) {
    const cols = [1, 2, 3, 4, 5].map(g => ({ g, ps: ranked(list.filter(p => tierGroup(p.tier) === g)) }));
    const un = list.filter(p => !p.tier);
    out.innerHTML = `<div class="cols">${cols.map(c => `<div class="col" style="--tc:${GROUP_COL[c.g - 1]}"><h3>Tier ${c.g}<small>${c.ps.length}</small></h3><ul>${c.ps.map(p => `<li data-flip-id="${p.id}">${ava(p)}<span>${esc(p.name)}</span>${tierTag(p.tier)}</li>`).join('') || '<li class="empty">No one yet</li>'}</ul></div>`).join('')}</div>` +
      (un.length ? `<div class="col" style="--tc:#3f3f46;margin-top:12px"><h3>Untested<small>${un.length}</small></h3><ul class="cards" style="padding:8px">${un.map(p => `<li data-flip-id="${p.id}">${ava(p)}<span>${esc(p.name)}</span></li>`).join('')}</ul></div>` : '');
  } else {
    out.innerHTML = `<div class="cards">${ranked(list).map(p => `<div class="plc" data-flip-id="${p.id}" data-name="${esc(p.name)}" tabindex="0" role="button">${ava(p)}<span class="nm">${esc(p.name)}</span>${tierTag(p.tier)}<span class="sub">${p.kits.map(k => kitImg(k)).join('') || 'No kits picked'}<span>·</span>${esc(p.region || 'Region not set')}</span>${p.badges.length ? `<span class="badges">${p.badges.map(b => `<span class="chip ${/Owner|Admin|Manager|Developer/.test(b) ? 'r' : ''}">${esc(b)}</span>`).join('')}</span>` : ''}</div>`).join('')}</div>`;
  }
  $('#tierSample').innerHTML = tested.length ? '' : `<div class="sampleflag"><i data-lucide="info"></i><span>${real.length} members, no official tier tests posted yet. Tiers appear here as soon as testers post results.</span></div>`;
  if (flipState) Flip.from(flipState, { duration: .5, ease: 'power3.inOut', absolute: true, onEnter: els => gsap.fromTo(els, { opacity: 0, scale: .9 }, { opacity: 1, scale: 1, duration: .4, clearProps: 'opacity,scale' }) });
  fill(out); if (window.lucide) lucide.createIcons();
  motion(out);
};
let lbKit = '', charts = {};
const drawLB = () => {
  const list = ranked(lbSample ? sample : real, lbKit);
  $('#lbt').innerHTML = `<div class="trow th"><span>#</span><span>Player</span><span>Kits</span><span>Tier</span><span style="text-align:right">Points</span></div>` +
    (list.length ? list.slice(0, 50).map((p, i) => `<div class="trow" data-id="${p.id}" data-name="${esc(p.name)}" tabindex="0" role="button"><span class="rk">${i + 1}</span><span class="who">${ava(p)}<span>${esc(p.name)}</span></span><span class="ks">${p.kits.map(k => kitImg(k)).join('')}</span><span>${tierTag(p.tier)}</span><span class="pts">${points(p.tier)}</span></div>`).join('') : `<div class="trow"><span></span><span class="muted">No players in this kit yet.</span></div>`);
  fill($('#lbt'));
  const all = lbSample ? sample : real, best = list[0], kc = CM.kits.map(k => [k, all.filter(p => p.kits.includes(k.id)).length]).sort((a, b) => b[1] - a[1])[0];
  stats($('#lbStats'), [
    ['Ranked', list.length, lbKit ? `In ${kitName(lbKit)}` : 'Across all kits', 'list-ordered'],
    ['Number one', best ? esc(best.name) : '–', best ? `${best.tier || 'Untested'} · ${points(best.tier)} pts` : 'No one yet', 'crown'],
    ['Tier 1 players', all.filter(p => tierGroup(p.tier) === 1).length, 'HT1, MT1 and LT1', 'flame'],
    ['Most played', kc && kc[1] ? kc[0].name : '–', kc && kc[1] ? `${kc[1]} player${kc[1] > 1 ? 's' : ''}` : 'No kits yet', 'swords']
  ]);
  motion($('.view[data-view="leaderboard"]'));
  if (!window.Chart) return;
  Chart.defaults.color = '#a1a1aa'; Chart.defaults.font.family = 'Inter'; Chart.defaults.borderColor = '#ffffff12';
  const src = lbSample ? sample : real;
  const spread = [1, 2, 3, 4, 5].map(g => src.filter(p => tierGroup(p.tier) === g).length).concat(src.filter(p => !p.tier).length);
  const kitCount = CM.kits.map(k => real.filter(p => p.kits.includes(k.id)).length);
  charts.t && charts.t.destroy(); charts.k && charts.k.destroy(); charts.t = charts.k = null;
  // each chart is built when it scrolls into view, so its grow animation is actually seen
  const delay = c => c.type === 'data' && c.mode === 'default' ? c.dataIndex * 110 : 0;
  onSeen($('#chTiers'), () => charts.t = new Chart($('#chTiers'), { type: 'bar', data: { labels: ['Tier 1', 'Tier 2', 'Tier 3', 'Tier 4', 'Tier 5', 'Untested'], datasets: [{ data: spread, backgroundColor: [...GROUP_COL, '#3f3f46'], borderRadius: 6 }] }, options: { animation: { duration: 1100, easing: 'easeOutBack', delay }, plugins: { legend: { display: false } }, scales: { y: { ticks: { precision: 0 } }, x: { grid: { display: false } } } } }));
  onSeen($('#chKits'), () => charts.k = new Chart($('#chKits'), { type: 'doughnut', data: { labels: CM.kits.map(k => k.name), datasets: [{ data: kitCount, backgroundColor: ['#E3172B', '#ffffff', '#8f0c18', '#d4d4d8', '#ff3b4e', '#71717a', '#5c0710', '#3f3f46'], borderColor: '#0f0f11', borderWidth: 3 }] }, options: { cutout: '62%', animation: { animateRotate: true, animateScale: true, duration: 1400, easing: 'easeOutQuart' }, plugins: { legend: { position: 'right', labels: { boxWidth: 10, boxHeight: 10 } } } } }));
};

/* ---------- Discord login (OAuth2 implicit grant, runs fully in the browser) ---------- */
const AUTH = 'cm_auth', PROF = 'cm_profile';
// Always the site root (https://your-site.netlify.app/), so it matches the one redirect added in Discord
const redirectUri = () => location.origin + location.pathname.replace(/index\.html$/, '');
const auth = () => { try { const a = JSON.parse(localStorage.getItem(AUTH)); return a && a.exp > Date.now() ? a : null; } catch { return null; } };
const loginUrl = () => {
  const st = (crypto.randomUUID ? crypto.randomUUID() : String(Math.random()).slice(2));
  sessionStorage.setItem('cm_state', st);
  return 'https://discord.com/oauth2/authorize?' + new URLSearchParams({ client_id: CM.oauthClient, response_type: 'token', redirect_uri: redirectUri(), scope: 'identify guilds.members.read', state: st });
};
const takeToken = () => {
  const h = new URLSearchParams(location.hash.slice(1));
  if (h.get('error')) {
    const why = h.get('error') === 'access_denied' ? 'Discord login was cancelled.' : 'Discord refused the login: ' + (h.get('error_description') || h.get('error')).replace(/\+/g, ' ');
    history.replaceState(null, '', location.pathname + '#login'); setTimeout(() => toast(esc(why), 'error'), 300); return;
  }
  if (!h.get('access_token')) return;
  const ok = h.get('state') && h.get('state') === sessionStorage.getItem('cm_state');
  sessionStorage.removeItem('cm_state');
  history.replaceState(null, '', location.pathname + '#login');
  if (!ok) { setTimeout(() => toast('Login check failed. Please try again.', 'error'), 300); return; }
  localStorage.setItem(AUTH, JSON.stringify({ token: h.get('access_token'), exp: Date.now() + (+h.get('expires_in') || 3600) * 1000, fresh: true }));
  localStorage.removeItem(PROF);
};
const api = async (path, token) => { const r = await fetch('https://discord.com/api/v10' + path, { headers: { Authorization: 'Bearer ' + token } }); if (r.status === 401) throw new Error('expired'); return r; };
const loadProfile = async () => {
  const a = auth(); if (!a) return null;
  try { const c = JSON.parse(localStorage.getItem(PROF)); if (c) return c; } catch { }
  const user = await (await api('/users/@me', a.token)).json();
  const r = await api(`/users/@me/guilds/${CM.guild}/member`, a.token);
  const member = r.ok ? await r.json() : null;
  const names = (member?.roles || []).map(id => D.roles?.[id]).filter(Boolean);
  const prof = {
    id: user.id, avatar: user.avatar, name: member?.nick || user.global_name || user.username, user: user.username, inGuild: !!member,
    joined: member?.joined_at?.slice(0, 10) || '',
    tier: CM.tiers.find(t => names.includes(t)) || null,
    kits: CM.kits.filter(k => names.includes(k.name)).map(k => k.id),
    region: CM.regions.find(x => names.includes(x)) || null,
    badges: names.filter(n => !CM.tiers.includes(n) && !CM.kits.some(k => k.name === n) && !CM.regions.includes(n))
  };
  localStorage.setItem(PROF, JSON.stringify(prof));
  return prof;
};
const logout = () => { localStorage.removeItem(AUTH); localStorage.removeItem(PROF); navMe(null); drawLogin(); toast('Logged out.', 'info'); };
const navMe = p => {
  $('#navme').innerHTML = p ? `<a class="me" href="#login" data-tip="Your profile">${ava(p)}<span>${esc(p.name)}</span></a>` : `<a class="btn discord sm" href="#login"><i data-lucide="log-in"></i>Login</a>`;
  fill($('#navme'));
  const s = $('.sheet a[data-tab="login"]'); if (s) s.innerHTML = `<i data-lucide="${p ? 'user' : 'log-in'}"></i>${p ? 'Profile' : 'Login'}`;
  if (window.lucide) lucide.createIcons();
};
const DISCORD_SVG = '<svg viewBox="0 0 24 24" fill="#fff" aria-hidden="true"><path d="M20.3 4.4A19.6 19.6 0 0 0 15.4 3l-.6 1.2a18 18 0 0 0-5.6 0L8.6 3a19.6 19.6 0 0 0-4.9 1.5C.6 9.1-.3 13.6.1 18.1a19.8 19.8 0 0 0 6 3l1.3-2a12.8 12.8 0 0 1-2-1l.5-.4a14 14 0 0 0 12.2 0l.5.4c-.6.4-1.3.7-2 1l1.3 2a19.7 19.7 0 0 0 6-3c.5-5.2-.9-9.7-3.6-13.7ZM8 15.3c-1.2 0-2.2-1.1-2.2-2.4s1-2.4 2.2-2.4 2.2 1.1 2.2 2.4-1 2.4-2.2 2.4Zm8 0c-1.2 0-2.2-1.1-2.2-2.4s1-2.4 2.2-2.4 2.2 1.1 2.2 2.4-1 2.4-2.2 2.4Z"/></svg>';
let setupMode = false;
const drawLogin = async () => {
  const box = $('#loginBox');
  if (!auth()) {
    const framed = window.top !== window.self;
    box.innerHTML = `<div class="auth"><span class="logo">${DISCORD_SVG}</span><h1 class="h2" style="margin:6px 0 0">Log in with Discord</h1><p class="muted" style="margin:0">Use your CMCPVP Discord account. We never see your password.</p>
      <ul><li><i data-lucide="check"></i>See your tier, kits and region</li><li><i data-lucide="check"></i>Your name and avatar in the menu</li><li><i data-lucide="check"></i>Request a tier test in one click</li></ul>
      <a class="btn discord" style="width:100%" id="loginBtn" href="#login" ${framed ? 'target="_blank" rel="noopener"' : ''}>${DISCORD_SVG.replace('<svg', '<svg style="width:20px;height:20px"')}Continue with Discord</a>
      <p class="note" style="margin:0">${framed ? 'Login opens in a new tab here. It works fully once the site is on its own address.' : 'Reads only your Discord name, avatar and your roles in the CMCPVP server.'}</p>
      ${setupMode ? `<div class="setup"><b>Site owner setup</b><span>In the Discord Developer Portal, open your app, then OAuth2, then Redirects, and add exactly:</span><code>${esc(redirectUri())}</code></div>` : ''}</div>`;
    $('#loginBtn').addEventListener('click', e => { if (!framed) { e.preventDefault(); location.href = loginUrl(); } else e.currentTarget.href = loginUrl(); });
    fill(box); motion(box);
    return;
  }
  box.innerHTML = `<div class="auth"><div class="loader"></div><p class="muted" style="margin:0">Loading your profile…</p></div>`;
  let p;
  try { p = await loadProfile(); }
  catch (e) {
    if (e.message === 'expired') { logout(); return; }
    box.innerHTML = `<div class="auth"><h2 class="h2" style="margin:0">Can't reach Discord</h2><p class="muted" style="margin:0">Your browser blocked the request to Discord. Try again, or open the site on its own address.</p><button class="btn r" id="retry">Try again</button><button class="btn g" id="lo">Log out</button></div>`;
    $('#retry').onclick = drawLogin; $('#lo').onclick = logout; return;
  }
  navMe(p);
  const a = auth();
  if (a?.fresh) { a.fresh = false; localStorage.setItem(AUTH, JSON.stringify(a)); toast(`Welcome, <b>${esc(p.name)}</b>!`); setTimeout(() => burst($('#navme')), 300); }
  box.innerHTML = `<div class="profile">
    <div class="pbanner">${ava(p)}<div><span class="eyebrow">${p.inGuild ? 'CMCPVP member' : 'Not in the Discord yet'}</span><div class="nm">${esc(p.name)}</div><div class="muted" style="margin-bottom:10px">@${esc(p.user)}</div><div class="badges">${p.badges.map(b => `<span class="chip">${esc(b)}</span>`).join('')}</div></div>
     <div class="bigtier"><b style="--tc:${tierCol(p.tier)};color:${p.tier && LIGHT(tierGroup(p.tier)) ? '#0a0a0a' : '#fff'}">${p.tier || '–'}</b><span>${p.tier ? points(p.tier) + ' points' : 'Untested'}</span></div></div>
    ${p.inGuild ? '' : `<div class="sampleflag"><i data-lucide="info"></i><span>Join the CMCPVP Discord to get tested and show your tier here.</span><span class="sp"></span><a class="btn r sm" data-discord href="#">Join the Discord</a></div>`}
    <div class="pgrid">
     <div class="panel"><span class="eyebrow">Kits</span><div style="display:flex;flex-wrap:wrap;gap:8px">${p.kits.map(k => `<span class="chip">${kitImg(k, 18)}${kitName(k)}</span>`).join('') || '<span class="muted">Pick kit roles in the Discord</span>'}</div></div>
     <div class="panel"><span class="eyebrow">Region</span><b class="h3" style="margin:0">${esc(p.region || 'Not set')}</b>${p.region && REG[p.region] && window.d3 ? `<span class="note">~${pingTo(REG[p.region])} ms to the server</span>` : ''}</div>
     <div class="panel"><span class="eyebrow">Joined</span><b class="h3" style="margin:0">${p.joined ? (window.dayjs ? dayjs(p.joined).format('D MMM YYYY') : p.joined) : '–'}</b>${p.joined && window.dayjs ? `<span class="note">${dayjs(p.joined).fromNow()}</span>` : ''}</div>
    </div>
    <div style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn r" data-discord href="#">${p.tier ? 'Request a retest' : 'Request a tier test'}<i data-lucide="arrow-right" class="go"></i></a><button class="btn g" data-copy-ip><span data-label>Copy IP</span></button><button class="btn g" id="lo"><i data-lucide="log-out"></i>Log out</button></div>
  </div>`;
  $('#lo').onclick = logout; fill(box); motion(box);
};

/* ---------- player sheet: press a player and their card opens into a full view ----------
   Everything you can see flies into place: the avatar, the name and the tier tag leave the
   card you pressed, and each kit icon leaves the kit bar at the top (or the card) and lands
   on its own row. Per-kit ranks come from the CMCPvP server's web API (CM.api). */
const gameCache = new Map();
const gamePlayer = name => {
  if (!CM.api) return Promise.resolve(null);
  const key = norm(name);
  if (!gameCache.has(key)) {
    const ac = new AbortController(); setTimeout(() => ac.abort(), 6000);
    gameCache.set(key, fetch(`${CM.api}/api/player?name=${encodeURIComponent(name)}`, { signal: ac.signal })
      .then(r => r.ok ? r.json() : null).catch(() => { gameCache.delete(key); return null; }));
  }
  return gameCache.get(key);
};
const gameTier = t => {
  if (!t || t.index < 0 || !t.label) return null;
  const lbl = String(t.label).toUpperCase().replace(/\s+/g, '');
  return CM.tiers.includes(lbl) ? tierTag(lbl) : `<span class="tier" style="--tc:${esc(t.color || '#3f3f46')}">${esc(t.label)}</span>`;
};
const visKitIcon = (id, card) => {
  const ok = e => e && onScreen(e);
  const bar = $$(`#fkit [data-kit="${id}"] img, #lbkits [data-kit="${id}"] img, .view.on [data-kit="${id}"] img`).find(ok);
  return bar || [...(card ? card.querySelectorAll('img.px') : [])].find(i => i.alt === kitName(id) && ok(i)) || null;
};
const onScreen = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.bottom > 0 && r.top < innerHeight; };
let psOpen = null;
const openPlayer = (name, card) => {
  if (psOpen) return;
  const p = real.find(x => norm(x.name) === norm(name)) || sample.find(x => norm(x.name) === norm(name)) || { name, kits: [], mc: true };
  const online = SRV_D.list.some(x => norm(x.name) === norm(name));
  const head = card && card.querySelector('.ava.mc') || p.mc
    ? `<span class="ava mc"><img src="https://mc-heads.net/avatar/${encodeURIComponent(name)}/128" alt="" onerror="this.src='https://mc-heads.net/avatar/MHF_Steve/128'"></span>` : ava(p);
  const tierSrc = card && card.querySelector('.tier, .chip');
  const tagHTML = tierSrc ? tierSrc.outerHTML : tierTag(p.tier);

  // 1. remember where every piece is right now
  const marks = [];
  const srcIds = [];
  const mark = (el, id) => { if (el) { marks.push([el, el.getAttribute('data-flip-id')]); srcIds.push([el, id]); el.setAttribute('data-flip-id', id); } };
  if (card) { mark(card.querySelector('.ava'), 'ps-a'); mark(card.querySelector('.nm, .who > span:last-child'), 'ps-n'); mark(tierSrc, 'ps-t'); }
  CM.kits.forEach(k => mark(visKitIcon(k.id, card), 'ps-k-' + k.id));
  const state = window.Flip && !still && marks.length ? Flip.getState(marks.map(m => m[0])) : null;
  marks.forEach(([el, old]) => old === null ? el.removeAttribute('data-flip-id') : el.setAttribute('data-flip-id', old));
  const from = card ? card.getBoundingClientRect() : null;

  // 2. build the sheet
  const el = document.createElement('div');
  el.id = 'psheet'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-labelledby', 'psName');
  el.innerHTML = `<div class="psbg"><i></i><i></i></div>
  <div class="ps">
    <div class="pscard"></div>
    <button class="psx" type="button" aria-label="Close"><i data-lucide="x"></i></button>
    <header class="psh">
      ${head.replace('<span class="ava', '<span data-flip-id="ps-a" class="ava')}
      <div class="psw"><h2 id="psName" data-flip-id="ps-n">${esc(name)}</h2>
        <p class="psm fade">${online ? '<i class="dot on"></i>Online now' : '<i class="dot"></i>Offline'}${p.region ? `<span>·</span>${esc(p.region)}` : ''}</p></div>
      <span class="pstag">${tagHTML.replace(/^<span /, '<span data-flip-id="ps-t" ')}</span>
    </header>
    <div class="pslab fade">Rank in each kit</div>
    <div class="pskits">${CM.kits.map(k => `<div class="pk${p.kits.includes(k.id) ? ' main' : ''}" data-k="${k.id}">
      <img class="px" data-flip-id="ps-k-${k.id}" src="${CM.item(k.id)}" alt="">
      <span class="kn fade">${esc(k.name)}</span>
      <span class="kt fade">${CM.api ? '<i class="skel"></i>' : '<span class="tier none">–</span>'}</span>
      <span class="ke fade"></span></div>`).join('')}</div>
    <p class="psnote fade"></p>
  </div>`;
  document.body.appendChild(el);
  if (window.lucide) lucide.createIcons({ nodes: [el] });
  const ps = $('.ps', el), bgc = $('.pscard', el), back = $('.psbg', el), fades = $$('.fade, .psx', el);
  const prevFocus = document.activeElement;
  window.lenis && lenis.stop();
  document.documentElement.classList.add('psopen');
  psOpen = { el, card, prevFocus, from, sources: srcIds.map(([src, id]) => [src, $(`[data-flip-id="${id}"]`, el)]).filter(x => x[1]) };
  if (!still) psOpen.sources.forEach(([src]) => src.style.visibility = 'hidden');

  // 3. fly everything into place
  if (!still && window.gsap) {
    ps.classList.add('flying');
    gsap.fromTo(back, { opacity: 0 }, { opacity: 1, duration: .45, ease: 'power2.out' });
    if (from) {
      const t = bgc.getBoundingClientRect();
      const inset = `${from.top - t.top}px ${t.right - from.right}px ${t.bottom - from.bottom}px ${from.left - t.left}px`;
      bgc.animate([{ clipPath: `inset(${inset} round 14px)`, opacity: .6 }, { clipPath: 'inset(0px 0px 0px 0px round 26px)', opacity: 1 }], { duration: 640, easing: 'cubic-bezier(.32,.72,0,1)' });
    } else gsap.from(bgc, { scale: .9, opacity: 0, duration: .5, ease: 'expo.out' });
    if (state) Flip.from(state, { targets: $$('[data-flip-id^="ps-"]', el), duration: .72, ease: 'expo.out', scale: true, stagger: { each: .025, from: 'start' }, onComplete: () => ps.classList.remove('flying') });
    else ps.classList.remove('flying');
    gsap.from(fades, { opacity: 0, y: 10, duration: .5, ease: 'power3.out', stagger: .018, delay: .22 });
    if (!state) gsap.from($$('[data-flip-id^="ps-"]', el), { opacity: 0, scale: .8, duration: .5, ease: 'expo.out', stagger: .02 });
    setTimeout(() => ps.classList.remove('flying'), 900);
  }
  $('.psx', el).focus({ preventScroll: true });
  const close = () => closePlayer();
  $('.psx', el).addEventListener('click', close);
  back.addEventListener('click', close);
  el.addEventListener('keydown', e => {
    if (e.key === 'Escape') close();
    if (e.key === 'Tab') { const f = $$('button, a[href]', el); if (!f.length) return; const a = f[0], z = f[f.length - 1]; if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); } }
  });

  // 4. fill in the in-game ranks
  const note = $('.psnote', el);
  if (!CM.api) { note.textContent = 'Kit ranks come from the CMCPvP server and show here once the site is linked to it.'; return; }
  gamePlayer(name).then(g => {
    if (psOpen?.el !== el) return;
    const kits = g && Array.isArray(g.kits) ? g.kits : [];
    let any = false;
    CM.kits.forEach(k => {
      const row = $(`.pk[data-k="${k.id}"]`, el);
      const gk = kits.find(x => norm(x.id) === norm(k.id) || norm(x.name) === norm(k.name));
      const tag = gk && gameTier(gk.tier);
      if (tag) any = true;
      $('.kt', row).innerHTML = tag || '<span class="tier none">Unranked</span>';
      $('.ke', row).innerHTML = gk && (gk.wins || gk.losses) ? `<b>${gk.elo ?? 0}</b> elo<span>${gk.wins ?? 0}W ${gk.losses ?? 0}L</span>` : '';
      row.classList.toggle('ranked', !!tag);
      if (tag && !still && window.gsap) gsap.from($('.kt > *', row), { scale: .6, opacity: 0, duration: .45, ease: 'back.out(2)' });
    });
    // the header shows the best in-game rank across all kits, not the Discord role
    const best = kits.filter(k => k.tier && k.tier.index >= 0 && gameTier(k.tier)).sort((x, y) => y.tier.index - x.tier.index)[0];
    const tagBox = $('.pstag', el);
    if (best) {
      tagBox.innerHTML = gameTier(best.tier) + `<small>Best · ${esc(best.name || kitName(best.id))}</small>`;
      if (!still && window.gsap) gsap.from(tagBox.children, { scale: .6, opacity: 0, duration: .5, ease: 'back.out(2)', stagger: .06 });
    } else if (g) tagBox.innerHTML = '<span class="tier none">UNRANKED</span>';
    if (g && g.online != null) $('.psm', el).firstChild.className = 'dot' + (g.online ? ' on' : '');
    note.textContent = !g ? 'Could not reach the CMCPvP server right now. Try again in a moment.' : any ? '' : `${name} has no rank in any kit yet. Ranks appear after ranked fights on the server.`;
  });
};
const closePlayer = () => {
  if (!psOpen) return;
  const { el, prevFocus, sources, card } = psOpen; psOpen = null;
  document.documentElement.classList.remove('psopen');
  window.lenis && lenis.start();
  const show = () => sources.forEach(([src]) => src.style.visibility = '');
  const done = () => { show(); el.remove(); prevFocus && prevFocus.focus && prevFocus.focus({ preventScroll: true }); };
  if (still || !window.gsap) return done();
  el.style.pointerEvents = 'none'; el.classList.add('closing');
  const ps = $('.ps', el), bgc = $('.pscard', el), D = .6, E = 'expo.inOut';
  // everything flies back to where it came from: pieces to the card and the kit bar
  const live = sources.filter(([src]) => src.isConnected && onScreen(src));
  if (live.length && window.Flip) {
    ps.classList.add('flying'); ps.scrollTop = 0;
    live.forEach(([src, piece]) => Flip.fit(piece, src, { scale: true, duration: D, ease: E }));
  }
  const back = new Set(live.map(x => x[1]));
  const rest = $$('[data-flip-id^="ps-"]', el).filter(x => !back.has(x));
  gsap.to([...$$('.fade, .psx', el), ...rest], { opacity: 0, y: 6, duration: .2, ease: 'power2.in', stagger: .01 });
  // the panel shrinks back into the card it came out of
  const to = card && card.isConnected ? card.getBoundingClientRect() : null;
  if (to && onScreen(card)) {
    const t = bgc.getBoundingClientRect();
    bgc.animate([{ clipPath: 'inset(0px 0px 0px 0px round 26px)', opacity: 1 }, { clipPath: `inset(${to.top - t.top}px ${t.right - to.right}px ${t.bottom - to.bottom}px ${to.left - t.left}px round 14px)`, opacity: 0 }], { duration: D * 1000, easing: 'cubic-bezier(.65,0,.35,1)', fill: 'forwards' });
  } else gsap.to(bgc, { scale: .92, opacity: 0, duration: .3, ease: 'power2.in' });
  gsap.to($('.psbg', el), { opacity: 0, duration: D * .8, delay: D * .2, ease: 'power2.inOut' });
  gsap.delayedCall(D + .02, done);
};
document.addEventListener('click', e => {
  const c = e.target.closest('[data-name]');
  if (!c || e.target.closest('a, button')) return;
  openPlayer(c.dataset.name, c);
});
document.addEventListener('keydown', e => {
  if (e.key !== 'Enter' && e.key !== ' ') return;
  const c = e.target.closest && e.target.closest('[data-name]');
  if (!c || c !== e.target) return;
  e.preventDefault(); openPlayer(c.dataset.name, c);
});

/* ---------- router ---------- */
const VIEWS = ['home', 'tiers', 'leaderboard', 'client', 'server', 'news', 'login'];
let cur = null;
const moveInd = () => {
  const a = $(`#tabs a[data-tab="${cur}"]`), ind = $('#ind');
  if (!a) { ind.style.opacity = 0; return; }
  ind.style.opacity = 1; ind.style.left = a.offsetLeft + 'px'; ind.style.width = a.offsetWidth + 'px';
};
const show = v => {
  if (v === cur) return;
  const prev = cur; cur = v;
  $('#sheet').classList.remove('open');
  if (prev === 'home' && window.HERO) HERO.off();
  if (prev === 'home' && window.SCENES) SCENES.off();
  $$('.view').forEach(s => s.classList.toggle('on', s.dataset.view === v));
  $$('[data-tab]').forEach(a => { a.classList.toggle('on', a.dataset.tab === v); a.toggleAttribute('aria-current', a.dataset.tab === v); });
  moveInd();
  if (lenis) lenis.scrollTo(0, { immediate: true }); else scrollTo(0, 0);
  pages[v] && pages[v](); rendered[v] = true;
  if (v === 'home' && window.HERO) HERO.on();
  if (v === 'home' && window.SCENES) SCENES.on();
  document.title = v === 'home' ? 'CMCPVP' : `${v[0].toUpperCase() + v.slice(1)} · CMCPVP`;
  motion($(`.view[data-view="${v}"]`));
  if (window.ScrollTrigger) ScrollTrigger.refresh();
};
const route = () => {
  if (/access_token=|error=/.test(location.hash)) takeToken();
  let v = location.hash.slice(1);
  if (v === 'setup') { setupMode = true; v = 'login'; }
  show(VIEWS.includes(v) ? v : 'home');
};

/* ---------- client ad pop-ups (once per visit) ---------- */
const ads = () => {
  if (!window.MicroModal) return;
  MicroModal.init({ disableScroll: true, awaitCloseAnimation: false, onClose: () => { sessionStorage.setItem('cm_ad', '1'); setTimeout(corner, 9000); } });
  const corner = () => { if (sessionStorage.getItem('cm_adc') || cur === 'client') return; const c = $('#adCard'); c.classList.add('show', 'animate__fadeInUp'); };
  $('#adX').addEventListener('click', e => { e.stopPropagation(); sessionStorage.setItem('cm_adc', '1'); $('#adCard').classList.remove('show'); });
  $('#adCard a').addEventListener('click', () => { sessionStorage.setItem('cm_adc', '1'); $('#adCard').classList.remove('show'); });
  if (!sessionStorage.getItem('cm_ad')) setTimeout(() => { if (cur !== 'client' && !document.querySelector('.modal.is-open')) MicroModal.show('adModal'); }, 14000);
  else setTimeout(corner, 6000);
};

/* ---------- background: floating pixel items and blocks, parallax with scroll ---------- */
/* ---------- start ---------- */
window.APP = {
  start() {
    fill(); podium(); pings(); clock(); setInterval(clock, 15000);
    live(); setInterval(live, 60000);
    $('#burger').addEventListener('click', () => $('#sheet').classList.toggle('open'));
    $('#sheet').addEventListener('click', e => { if (e.target === $('#sheet')) $('#sheet').classList.remove('open'); });
    addEventListener('hashchange', () => window.XFER ? XFER.run(route) : route()); addEventListener('resize', moveInd);
    if (window.Typed && !still) new Typed('#typed', { strings: CM.kits.map(k => k.name), typeSpeed: 55, backSpeed: 30, backDelay: 1300, loop: true, showCursor: false });
    else $('#typed').textContent = 'eight kits';
    if (window.tsParticles && !still) tsParticles.load({ id: 'embers', options: { fullScreen: { enable: false }, detectRetina: true, fpsLimit: 60, particles: { number: { value: 46 }, color: { value: ['#ff3b4e', '#ffffff', '#E3172B'] }, shape: { type: 'square' }, size: { value: { min: 1, max: 3 } }, opacity: { value: { min: .15, max: .7 } }, move: { enable: true, direction: 'top', speed: { min: .4, max: 1.4 }, outModes: 'out', random: true } } } });
    route();
    if (auth()) loadProfile().then(navMe).catch(() => { });
    requestAnimationFrame(spin);
    document.fonts && document.fonts.ready.then(moveInd);
    ads();
  },
  pings, globe, M, pingTo, REG, view: () => cur
};
})();
