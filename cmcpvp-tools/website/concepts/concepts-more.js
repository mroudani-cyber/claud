/* 35 more scroll concepts: five for each topic that is still open.
   Same rules as concepts.html: an idle loop that never stops, a pinned section the scroll scrubs, and a three-step caption. */

const CAP = {
  kits: [['8 kits', 'Sword to Sumo, all on one server.'], ['One queue', 'Pick a kit and you are in a fight in seconds.'], ['Pick your fight', 'Every kit has its own ladder and tier.']],
  tiers: [['Start at LT5', 'Every new player gets placed after their first test.'], ['Climb the ladder', 'Win ranked duels, earn points, move up.'], ['Reach HT1', 'The top tier in each kit. Posted for everyone.']],
  activity: [['Always moving', 'Hundreds of duels a day across every kit.'], ['Your name here', 'Every tier test is posted for the whole server.'], ['Jump in', 'Copy the IP and queue from any version.']],
  duels: [['Find a fight', 'Matched with someone at your level.'], ['First to two', 'Every hit counts. Every round is logged.'], ['Take the points', 'Wins move you up the ladder.']],
  elo: [['Every match counts', 'Ranked wins add points. Losses take a few away.'], ['Watch it climb', 'Cross a line on the chart and your tier changes.'], ['Your history', 'Every rank-up is saved on your profile.']],
  loop: [['Queue.', 'Any kit, any version, no premium needed.'], ['Fight.', 'First to two. Fair ping. Real players.'], ['Rank up.', 'LT5 to HT1, posted for everyone.']],
  modes: [['Five ways to play', 'Ranked, unranked, FFA, parties and tournaments.'], ['Pick one', 'Every mode has its own queue and stats.'], ['Or play them all', 'Your profile tracks everything.']],
};
const MODES = [['Ranked', 'Win to climb from LT5 to HT1.', 'crystal'], ['Unranked', 'Warm up with no points on the line.', 'sword'], ['FFA', 'Drop in, fight everyone, keep your streak.', 'axe'], ['Parties', 'Queue with friends, split teams.', 'pot'], ['Tournaments', 'Weekly cups with a champion role.', 'mace']];
const pick = a => a[Math.floor(Math.random() * a.length)];
const two = () => { const a = pick(NAMES); return [a, pick(NAMES.filter(x => x !== a))]; };
const LBL = 'font:700 12px Inter;color:#a1a1aa;text-transform:uppercase;letter-spacing:.08em';
const lerp = (a, b, t) => a + (b - a) * t;
const clamp01 = v => Math.max(0, Math.min(1, v));

// the eight kit cards several concepts deal out at the end
function kitCards(pad = '18vw') {
  const grid = $(`<div style="position:absolute;inset:0;display:grid;grid-template-columns:repeat(4,200px);gap:16px;place-content:center;padding-left:${pad};perspective:1200px;pointer-events:none"></div>`);
  return KITS.map(([k, n, t]) => $(`<div class="win" style="padding:18px;opacity:0"><img class="pix" src="${item(k)}" style="width:44px"><div style="font:700 30px/.9 Teko;text-transform:uppercase;margin-top:10px">${n}</div><div style="color:#a1a1aa;font-size:13px">${t}</div></div>`, grid));
}
const deal = (tl, cards, at) => tl.fromTo(cards, { y: 120, opacity: 0, rotationX: -50, scale: .8 }, { y: 0, opacity: 1, rotationX: 0, scale: 1, stagger: .08, duration: .8, ease: 'expo.out' }, at);

// reads an item texture into an N×N grid of colours (null where transparent)
function sprite(k, N = 16) {
  return new Promise(res => { const img = new Image(); img.onload = () => { const cv = document.createElement('canvas'); cv.width = cv.height = N; const g = cv.getContext('2d'); g.imageSmoothingEnabled = false; g.drawImage(img, 0, 0, N, N); const d = g.getImageData(0, 0, N, N).data, out = [];
    for (let i = 0; i < N * N; i++) out.push(d[i * 4 + 3] > 128 ? `rgb(${d[i * 4]},${d[i * 4 + 1]},${d[i * 4 + 2]})` : null); res(out); }; img.src = item(k); });
}

// rolling number: one reel per digit
function odo(parent, digits, size) {
  const box = $(`<div style="display:flex;font:700 ${size}px/${size}px Teko;height:${size}px;overflow:hidden;font-variant-numeric:tabular-nums"></div>`, parent);
  const reels = Array.from({ length: digits }, () => { const r = $(`<div style="display:flex;flex-direction:column"></div>`, $(`<div style="width:.52em;height:${size}px"></div>`, box)); r.innerHTML = '0123456789'.split('').map(d => `<span style="height:${size}px;text-align:center">${d}</span>`).join(''); return r; });
  return n => String(Math.max(0, Math.round(n))).padStart(digits, '0').slice(-digits).split('').forEach((d, i) => gsap.to(reels[i], { y: -d * size, duration: .6, ease: 'expo.out', overwrite: true }));
}

const pixHeart = (fill, size = 34) => { const m = ['0110110', '1111111', '1111111', '0111110', '0011100', '0001000']; let r = '';
  m.forEach((row, y) => [...row].forEach((c, x) => { if (c === '1') r += `<rect x="${x}" y="${y}" width="1.02" height="1.02" fill="${y === 1 && x === 1 ? '#fff' : fill}"/>`; }));
  return `<svg viewBox="0 0 7 6" width="${size}" height="${size * 6 / 7}" shape-rendering="crispEdges">${r}</svg>`; };

/* ══════════ KITS ══════════ */

C[11] = { topic: 'Kits', name: 'Kit Carousel', run() {
  const st = $(`<div style="position:absolute;inset:0;perspective:1500px;display:grid;place-items:center;padding-left:22vw"></div>`);
  const tilt = $(`<div style="position:relative;width:230px;height:310px;transform-style:preserve-3d"></div>`, st);
  const cyl = $(`<div style="position:absolute;inset:0;transform-style:preserve-3d"></div>`, tilt);
  KITS.forEach(([k, n, t], i) => $(`<div class="win" style="position:absolute;inset:0;padding:22px;display:flex;flex-direction:column;justify-content:space-between;transform:rotateY(${i * 45}deg) translateZ(340px);background:linear-gradient(160deg,${i % 3 ? '#1a1a1d,#0d0d0f' : '#e3172b,#7d0a14'})"><img class="pix" src="${item(k)}" style="width:64px"><div><div style="font:700 50px/.85 Teko;text-transform:uppercase">${n}</div><div style="color:#ffffffaa;font-size:13px;margin-top:6px">${t}</div></div></div>`, cyl));
  gsap.to(cyl, { rotationY: -360, duration: 26, repeat: -1, ease: 'none' });
  gsap.set(tilt, { rotationX: -14, scale: .8 });
  const cards = kitCards();
  const tl = gsap.timeline().to(tilt, { rotationY: -540, rotationX: 0, scale: 1.05, duration: 1.2, ease: 'none' })
    .to(st, { opacity: 0, scale: 1.4, filter: 'blur(10px)', duration: .5 }, 1.25);
  deal(tl, cards, 1.4);
  pin(tl, caption(CAP.kits));
}};

C[12] = { topic: 'Kits', name: 'Pixel Morph', run() {
  const N = 16, sz = 26, gp = 3;
  const wrap = $(`<div style="position:absolute;left:62%;top:50%;translate:-50% -50%;width:${N * (sz + gp)}px;height:${N * (sz + gp)}px"></div>`);
  const nameBox = $(`<div style="position:absolute;right:6vw;top:16vh"></div>`), name = $(`<div style="font:700 120px/.8 Teko;text-transform:uppercase;text-align:right">Sword</div>`, nameBox);
  const cells = Array.from({ length: N * N }, (_, i) => $(`<i style="position:absolute;left:${(i % N) * (sz + gp)}px;top:${Math.floor(i / N) * (sz + gp)}px;width:${sz}px;height:${sz}px;border-radius:4px;background:#ffffff08"></i>`, wrap));
  Promise.all(KITS.map(([k]) => sprite(k, N))).then(sps => {
    const loop = gsap.timeline({ repeat: -1 });
    sps.forEach((sp, s) => { loop.add(() => { name.textContent = KITS[s][1]; gsap.fromTo(name, { yPercent: 40, opacity: 0 }, { yPercent: 0, opacity: 1, duration: .5, ease: 'expo.out' }); });
      loop.to(cells, { backgroundColor: i => sp[i] || '#ffffff08', scale: i => sp[i] ? 1 : .35, duration: .5, ease: 'expo.out', stagger: { each: .0025, from: 'random' } }).to({}, { duration: 1.1 }); });
  });
  const cards = kitCards();
  const tl = gsap.timeline().to(wrap, { scale: 1.25, rotation: -8, duration: .6 })
    .to(cells, { x: () => rnd(-700, 500), y: () => rnd(-500, 500), rotation: () => rnd(-120, 120), opacity: 0, duration: .8, stagger: { each: .001, from: 'center' } }, .6)
    .to(nameBox, { opacity: 0, duration: .3 }, .6);
  deal(tl, cards, 1.3);
  pin(tl, caption(CAP.kits));
}};

C[13] = { topic: 'Kits', name: 'Hotbar', run() {
  const st = $(`<div style="position:absolute;left:60%;top:50%;translate:-50% -50%;display:flex;flex-direction:column;align-items:center;gap:34px"></div>`);
  const big = $(`<div style="height:300px;display:grid;place-items:center"><img class="pix" src="${item('sword')}" style="width:230px;filter:drop-shadow(0 30px 40px #000)"></div>`, st);
  const nm = $(`<div style="font:700 40px/1 Teko;text-transform:uppercase;letter-spacing:.04em;margin-top:-20px">Sword</div>`, st);
  const bar = $(`<div style="position:relative;display:flex;gap:6px;padding:8px;border-radius:14px;background:#0d0d0f;border:1px solid #ffffff24"></div>`, st);
  const slots = [...KITS, null].map(kt => $(`<div style="width:64px;height:64px;border-radius:8px;background:#18181b;display:grid;place-items:center">${kt ? `<img class="pix" src="${item(kt[0])}" style="width:42px">` : ''}</div>`, bar));
  const sel = $(`<i style="position:absolute;left:4px;top:4px;width:72px;height:72px;border-radius:11px;border:3px solid #fff;box-shadow:0 0 0 2px #E3172B"></i>`, bar);
  const loop = gsap.timeline({ repeat: -1 });
  KITS.forEach(([k, n], i) => loop.to(sel, { x: i * 70, duration: .35, ease: 'expo.out', onStart() { big.firstChild.src = item(k); nm.textContent = n; gsap.fromTo(big.firstChild, { scale: .6, rotation: -25, y: 30 }, { scale: 1, rotation: 0, y: 0, duration: .6, ease: 'expo.out' }); } }, '+=1'));
  gsap.to(big, { y: -12, duration: 1.6, yoyo: true, repeat: -1, ease: 'sine.inOut' });
  const cards = kitCards();
  const tl = gsap.timeline().to(st, { scale: 1.15, duration: .6 })
    .to(slots, { y: () => rnd(-300, -100), x: () => rnd(-200, 200), opacity: 0, rotation: () => rnd(-40, 40), stagger: .04, duration: .6 }, .7)
    .to([big, nm, sel, bar], { opacity: 0, duration: .4 }, .8);
  deal(tl, cards, 1.2);
  pin(tl, caption(CAP.kits));
}};

C[14] = { topic: 'Kits', name: 'Kit Bento', run() {
  const g = $(`<div style="position:absolute;right:5vw;top:50%;translate:0 -50%;width:860px;display:grid;grid-template-columns:repeat(4,1fr);grid-auto-rows:150px;gap:12px;perspective:1400px"></div>`);
  const spans = ['grid-column:span 2;grid-row:span 2', '', '', 'grid-column:span 2', '', '', '', ''];
  const tiles = KITS.map(([k, n], i) => {
    const t = $(`<div class="win" style="${spans[i]};padding:16px;display:flex;flex-direction:column;justify-content:space-between;overflow:hidden;position:relative;${i === 0 ? 'background:linear-gradient(160deg,#e3172b,#7d0a14)' : ''}">
      <div style="display:flex;align-items:center;gap:10px"><img class="pix" src="${item(k)}" style="width:${i ? 28 : 56}px"><span style="font:700 ${i ? 26 : 56}px/.85 Teko;text-transform:uppercase">${n}</span></div>
      <svg viewBox="0 0 100 30" preserveAspectRatio="none" style="width:100%;height:${i ? 40 : 120}px;overflow:visible"><polyline fill="none" stroke="${i ? '#E3172B' : '#fff'}" stroke-width="1.6" vector-effect="non-scaling-stroke"/></svg>
      <div style="display:flex;justify-content:space-between;font-size:12px;color:#ffffffaa"><span>In queue</span><b class="q" style="color:#fff">${Math.floor(rnd(2, 14))}</b></div></div>`, g);
    t.pts = Array.from({ length: 20 }, () => rnd(5, 25)); return t; });
  const draw = () => tiles.forEach(t => { t.pts.shift(); t.pts.push(Math.max(2, Math.min(28, t.pts[t.pts.length - 1] + rnd(-7, 7)))); t.querySelector('polyline').setAttribute('points', t.pts.map((v, i) => `${i * 100 / 19},${30 - v}`).join(' ')); t.querySelector('.q').textContent = Math.round(t.pts[19] / 2); });
  draw(); setInterval(draw, 700);
  gsap.set(g, { rotationX: 28, scale: .88, transformOrigin: '50% 100%' });
  const tl = gsap.timeline().to(g, { rotationX: 0, scale: 1, duration: .6, ease: 'none' }).fromTo(tiles, { y: 0 }, { y: -18, yoyo: true, repeat: 1, stagger: .06, duration: .25 }, .4)
    .to(g, { scale: .92, x: -30, duration: .6 }, 1.1)
    .to(tiles[0], { scale: 1.04, boxShadow: '0 50px 80px -30px #000', duration: .4 }, 1.4);
  pin(tl, caption(CAP.kits));
}};

C[15] = { topic: 'Kits', name: 'Kit Radar', run() {
  const ax = ['Speed', 'Aim', 'Burst', 'Sustain', 'Range'], R = 220, c = 280;
  const stats = { sword: [7, 9, 5, 4, 3], axe: [5, 7, 8, 5, 3], mace: [6, 6, 10, 3, 4], crystal: [10, 6, 10, 2, 5], uhc: [5, 7, 6, 8, 8], pot: [6, 8, 4, 10, 4], nethpot: [5, 8, 6, 9, 4], sumo: [9, 5, 2, 3, 2] };
  const P = v => v.map((s, i) => { const a = -Math.PI / 2 + i * Math.PI * 2 / 5; return `${(c + Math.cos(a) * R * s / 10).toFixed(1)},${(c + Math.sin(a) * R * s / 10).toFixed(1)}`; }).join(' ');
  let svg = `<svg width="560" height="560" style="overflow:visible">`;
  for (let k = 1; k <= 4; k++) svg += `<polygon points="${P(Array(5).fill(k * 2.5))}" fill="none" stroke="#ffffff14"/>`;
  ax.forEach((a, i) => { const an = -Math.PI / 2 + i * Math.PI * 2 / 5; svg += `<line x1="${c}" y1="${c}" x2="${c + Math.cos(an) * R}" y2="${c + Math.sin(an) * R}" stroke="#ffffff14"/><text x="${c + Math.cos(an) * (R + 30)}" y="${c + Math.sin(an) * (R + 30) + 5}" fill="#a1a1aa" font-family="Inter" font-size="13" font-weight="600" text-anchor="middle">${a}</text>`; });
  KITS.forEach(([k]) => svg += `<polygon class="ghost" points="${P(stats[k])}" fill="none" stroke="#ffffff" stroke-opacity="0" stroke-width="1"/>`);
  svg += `<polygon id="rp" points="${P(stats.sword)}" fill="#E3172B44" stroke="#E3172B" stroke-width="2.5"/></svg>`;
  const box = $(`<div style="position:absolute;left:58%;top:50%;translate:-50% -50%">${svg}</div>`);
  const tag = $(`<div style="position:absolute;right:6vw;top:18vh;text-align:right"><img class="pix" src="${item('sword')}" style="width:64px"><div style="font:700 90px/.8 Teko;text-transform:uppercase">Sword</div></div>`);
  const rp = box.querySelector('#rp'), loop = gsap.timeline({ repeat: -1 });
  KITS.forEach(([k, n], i) => loop.to(rp, { attr: { points: P(stats[KITS[(i + 1) % 8][0]]) }, duration: .8, ease: 'expo.inOut', onStart() { const [kk, nn] = KITS[(i + 1) % 8]; tag.firstChild.src = item(kk); tag.lastChild.textContent = nn; gsap.fromTo(tag, { opacity: 0, x: 20 }, { opacity: 1, x: 0, duration: .5 }); } }, '+=1.2'));
  gsap.to(box.firstChild, { rotation: 4, duration: 3, yoyo: true, repeat: -1, ease: 'sine.inOut', transformOrigin: '50% 50%' });
  const tl = gsap.timeline().fromTo(box, { scale: .85 }, { scale: 1, duration: .7 })
    .to(box.querySelectorAll('.ghost'), { attr: { 'stroke-opacity': .35 }, stagger: .06, duration: .3 }, .8)
    .to(box, { scale: 1.12, duration: .6 }, 1.5);
  pin(tl, caption(CAP.kits));
}};

/* ══════════ TIERS ══════════ */

C[16] = { topic: 'Tiers', name: 'Tier Pyramid', run() {
  const W = 720, H = 52;
  const pyr = $(`<div style="position:absolute;left:60%;top:50%;translate:-50% -50%;width:${W}px;height:${H * 10}px"></div>`);
  const rows = TIERS.map((t, i) => $(`<div style="position:absolute;left:50%;bottom:${i * H}px;translate:-50% 0;width:${W - i * 62}px;height:${H - 6}px;border-radius:8px;background:#141417;border:1px solid #ffffff14;display:flex;align-items:center;justify-content:space-between;padding:0 14px;font:700 26px Teko;color:#52525b"><span>${t}</span><span style="font:600 11px Inter">${[3200, 2400, 1800, 1200, 800, 520, 300, 160, 70, 18][i]}</span></div>`, pyr));
  const spawn = () => { const d = $(`<i style="position:absolute;left:${W / 2 + rnd(-200, 200)}px;bottom:${H / 2}px;width:6px;height:6px;border-radius:50%;background:#fff;opacity:.7"></i>`, pyr);
    let lv = 0; while (lv < 9 && Math.random() < .62) lv++;
    gsap.to(d, { bottom: lv * H + H / 2, left: W / 2 + rnd(-(W - lv * 62) / 2 + 30, (W - lv * 62) / 2 - 30), duration: .4 + lv * .25, ease: 'power1.out' });
    gsap.to(d, { opacity: 0, delay: .5 + lv * .25, duration: .5, onComplete: () => d.remove() }); };
  setInterval(spawn, 90);
  const you = $(`<div style="position:absolute;left:50%;bottom:${H / 2}px;translate:-50% 50%;z-index:2"><div style="width:16px;height:16px;border-radius:50%;background:#E3172B;border:3px solid #fff;margin:auto"></div><div style="font:700 13px Inter;background:#E3172B;padding:3px 8px;border-radius:6px;margin-top:6px">You</div></div>`, pyr);
  const o = { v: 0 };
  const tl = gsap.timeline().to(o, { v: 1, duration: 1, ease: 'none', onUpdate() { const lv = Math.min(9, Math.floor(o.v * 10)); you.style.bottom = (o.v * 9.5 * H + H / 2 - 8) + 'px'; rows.forEach((r, i) => { r.style.color = i <= lv ? '#fff' : '#52525b'; r.style.background = i === lv ? '#E3172B' : '#141417'; }); } });
  pin(tl, caption(CAP.tiers));
}};

C[17] = { topic: 'Tiers', name: 'Tier Badge', run() {
  const hex = (r, cx = 220, cy = 220) => Array.from({ length: 6 }, (_, i) => { const a = Math.PI / 6 + i * Math.PI / 3; return `${cx + Math.cos(a) * r},${cy + Math.sin(a) * r}`; }).join(' ');
  const b = $(`<div style="position:absolute;left:60%;top:47%;translate:-50% -50%;width:440px;height:440px">
    <svg width="440" height="440" style="position:absolute;inset:0;overflow:visible"><defs><linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><clipPath id="hc"><polygon points="${hex(170)}"/></clipPath></defs>
    <g class="ring"><circle cx="220" cy="220" r="214" fill="none" stroke="#E3172B" stroke-width="2" stroke-dasharray="2 10"/></g>
    <polygon points="${hex(196)}" fill="none" stroke="#ffffff24" stroke-width="2"/>
    <polygon class="fill" points="${hex(170)}" fill="#27272a"/>
    <g clip-path="url(#hc)"><rect class="shine" x="-200" y="0" width="140" height="440" fill="url(#sh)" transform="skewX(-20)"/></g></svg>
    <div class="t" style="position:absolute;inset:0;display:grid;place-items:center;font:700 150px/1 Teko;padding-top:20px">LT5</div></div>`);
  const pips = $(`<div style="position:absolute;left:60%;top:85%;translate:-50% 0;display:flex;gap:6px"></div>`);
  const ps = TIERS.map(t => $(`<i style="width:34px;height:6px;border-radius:4px;background:#ffffff18"></i>`, pips));
  gsap.to(b.querySelector('.ring'), { rotation: 360, duration: 30, repeat: -1, ease: 'none', transformOrigin: '50% 50%' });
  gsap.to(b.querySelector('.shine'), { attr: { x: 600 }, duration: 1.6, repeat: -1, repeatDelay: 1.4, ease: 'power2.inOut' });
  gsap.to(b, { y: -10, duration: 2, yoyo: true, repeat: -1, ease: 'sine.inOut' });
  const t = b.querySelector('.t'), f = b.querySelector('.fill'), o = { v: 0 }, mix = gsap.utils.interpolate('#27272a', '#E3172B');
  const tl = gsap.timeline().to(o, { v: 1, duration: 1, ease: 'none', onUpdate() { const i = Math.min(9, Math.floor(o.v * 10)); if (t.textContent !== TIERS[i]) { t.textContent = TIERS[i]; gsap.fromTo(b, { scale: 1.08 }, { scale: 1, duration: .4, ease: 'expo.out' }); } f.setAttribute('fill', mix(i / 9)); ps.forEach((p, j) => p.style.background = j <= i ? '#E3172B' : '#ffffff18'); } });
  pin(tl, caption(CAP.tiers));
}};

C[18] = { topic: 'Tiers', name: 'Tier Curve', run() {
  const dist = [14, 22, 30, 34, 31, 24, 16, 10, 5, 2];
  const box = $(`<div class="win" style="position:absolute;right:6vw;top:50%;translate:0 -50%;width:820px;padding:26px"><div style="display:flex;justify-content:space-between"><span style="${LBL}">Players by tier · Crystal</span><span style="${LBL}">You are in the <b class="pc" style="color:#fff">top 100%</b></span></div><div class="bars" style="position:relative;display:flex;align-items:flex-end;gap:10px;height:380px;margin-top:24px"></div><div style="display:flex;gap:10px;margin-top:10px">${TIERS.map(t => `<span style="flex:1;text-align:center;font:700 20px Teko;color:#a1a1aa">${t}</span>`).join('')}</div></div>`);
  const bars = TIERS.map((_, i) => $(`<i style="flex:1;border-radius:8px 8px 3px 3px;background:#27272a;height:${dist[i] * 2.6}%"></i>`, box.querySelector('.bars')));
  setInterval(() => bars.forEach((b, i) => gsap.to(b, { height: (dist[i] + rnd(-2, 2)) * 2.6 + '%', duration: .8, ease: 'sine.inOut' })), 900);
  const you = $(`<div style="position:absolute;bottom:0;left:0;width:10%;height:100%;pointer-events:none"><div style="position:absolute;top:-6px;left:50%;translate:-50% 0;font:700 12px Inter;background:#E3172B;padding:3px 8px;border-radius:6px">You</div><i style="position:absolute;top:18px;bottom:0;left:50%;border-left:2px dashed #E3172B"></i></div>`, box.querySelector('.bars'));
  const pc = box.querySelector('.pc'), o = { v: 0 }, cum = dist.map((_, i) => dist.slice(i).reduce((a, b) => a + b, 0) / dist.reduce((a, b) => a + b, 0) * 100);
  const tl = gsap.timeline().fromTo(box, { rotationX: 24, y: 40, opacity: .75 }, { rotationX: 0, y: 0, opacity: 1, duration: .4, ease: 'none' })
    .to(o, { v: 1, duration: 1, ease: 'none', onUpdate() { const i = Math.min(9, Math.floor(o.v * 10)); you.style.left = (o.v * 90) + '%'; bars.forEach((b, j) => b.style.background = j === i ? 'linear-gradient(#ff3b4e,#9f0f1c)' : j < i ? '#3f3f46' : '#27272a'); pc.textContent = 'top ' + (cum[i] < 1 ? cum[i].toFixed(1) : Math.round(cum[i])) + '%'; } });
  pin(tl, caption(CAP.tiers));
}};

C[19] = { topic: 'Tiers', name: 'Live Tier Table', run() {
  const w = $(`<div class="win" style="position:absolute;right:6vw;top:50%;translate:0 -50%;width:760px;padding:20px;overflow:hidden"><div class="tabs" style="display:flex;gap:6px;margin-bottom:14px"></div><div style="display:grid;grid-template-columns:50px 1fr 90px 90px;padding:0 14px 8px;${LBL}"><span>#</span><span>Player</span><span>Tier</span><span style="text-align:right">Points</span></div><div class="tb" style="position:relative;height:${8 * 54}px"></div></div>`);
  const tabs = ['Crystal', 'Sword', 'Mace'].map((n, i) => $(`<span style="padding:7px 14px;border-radius:8px;font:600 13px Inter;${i ? 'color:#a1a1aa' : 'background:#E3172B'}">${n}</span>`, w.querySelector('.tabs')));
  const tb = w.querySelector('.tb');
  let data = NAMES.slice(0, 8).map((n, i) => ({ n, p: 1300 - i * 90 - Math.floor(rnd(0, 60)) }));
  const tierOf = p => TIERS[Math.max(0, Math.min(9, Math.floor(p / 130)))];
  const rows = data.map(d => { d.el = $(`<div style="position:absolute;left:0;right:0;height:48px;display:grid;grid-template-columns:50px 1fr 90px 90px;align-items:center;padding:0 14px;border-radius:10px;background:#141417;font:600 15px Inter"><span class="r" style="color:#a1a1aa"></span><span>${d.n}</span><span><b class="tier"></b></span><b class="pt" style="text-align:right;font:700 24px Teko"></b></div>`, tb); return d; });
  const sort = (anim = true) => { data.sort((a, b) => b.p - a.p); data.forEach((d, i) => { d.el.querySelector('.r').textContent = i + 1; d.el.querySelector('.pt').textContent = d.p; const t = tierOf(d.p), e = d.el.querySelector('.tier'); e.textContent = t; e.className = 'tier' + (t.startsWith('HT') && +t[2] <= 2 ? '' : t.startsWith('HT') ? ' w' : ' k'); gsap.to(d.el, { top: i * 54, duration: anim ? .7 : 0, ease: 'expo.inOut' }); }); };
  sort(false);
  setInterval(() => { const d = pick(data); const delta = Math.round(rnd(-60, 140)); d.p = Math.max(0, d.p + delta); gsap.fromTo(d.el, { background: delta > 0 ? '#E3172B55' : '#27272a' }, { background: '#141417', duration: 1.2 }); sort(); }, 1300);
  let cur = 0; const tl = gsap.timeline({ onUpdate() { const i = Math.min(2, Math.floor(this.progress() * 3 * .999)); if (i !== cur) { cur = i; tabs.forEach((t, j) => t.style.cssText = `padding:7px 14px;border-radius:8px;font:600 13px Inter;${j === i ? 'background:#E3172B' : 'color:#a1a1aa'}`); data.forEach(d => d.p = Math.floor(rnd(200, 1400))); sort(); } } })
    .fromTo(w, { rotationY: -24, x: 80, opacity: .8 }, { rotationY: 0, x: 0, opacity: 1, duration: 1, ease: 'none' }).to({}, { duration: 2 });
  gsap.set(S, { perspective: 1400 });
  pin(tl, caption(CAP.tiers));
}};

C[20] = { topic: 'Tiers', name: 'Tier Tower', run() {
  const st = $(`<div style="position:absolute;left:60%;top:62%;width:0;height:0;perspective:1800px"></div>`);
  const iso = $(`<div style="position:absolute;width:0;height:0;transform-style:preserve-3d;transform:rotateX(60deg) rotateZ(-45deg)"></div>`, st);
  const slabs = TIERS.map((t, i) => $(`<div style="position:absolute;left:-130px;top:-130px;width:260px;height:260px;border-radius:14px;background:${i === 9 ? '#E3172B' : '#18181b'};border:1px solid #ffffff30;transform:translateZ(${i * 26}px);display:grid;place-items:center;font:700 60px Teko;color:#ffffff30;box-shadow:0 0 0 1px #000">${t}</div>`, iso));
  gsap.to(iso, { rotationZ: '+=360', duration: 40, repeat: -1, ease: 'none' });
  const you = $(`<div style="position:absolute;left:62%;top:20%;font:700 15px Inter;background:#fff;color:#0a0a0a;padding:6px 12px;border-radius:8px">Kairo_ · <span>LT5</span></div>`);
  const o = { v: 0 };
  const tl = gsap.timeline().to(slabs, { z: i => i * 40, duration: 1, ease: 'none' }, 0)
    .to(o, { v: 1, duration: 1, ease: 'none', onUpdate() { const k = Math.min(9, Math.floor(o.v * 10)); slabs.forEach((s, i) => { s.style.background = i === k ? '#E3172B' : '#18181b'; s.style.color = i === k ? '#fff' : '#ffffff30'; }); you.lastChild.textContent = TIERS[k]; } }, 0)
    .to(st, { top: '70%', duration: 1, ease: 'none' }, 0);
  pin(tl, caption(CAP.tiers));
}};

/* ══════════ ACTIVITY ══════════ */

C[21] = { topic: 'Activity', name: 'Match Heatmap', run() {
  const box = $(`<div class="win" style="position:absolute;right:5vw;top:50%;translate:0 -50%;padding:24px;transform-style:preserve-3d"><div style="display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:16px"><span style="${LBL}">Duels this week, by hour</span><b class="n" style="font:700 54px/1 Teko">12,906</b></div><div class="g" style="display:grid;grid-template-columns:40px repeat(24,26px);gap:4px;transform-style:preserve-3d"></div></div>`);
  const g = box.querySelector('.g'), cells = [];
  ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].forEach((d, r) => { $(`<span style="font:600 11px Inter;color:#71717a;align-self:center">${d}</span>`, g); for (let h = 0; h < 24; h++) { const v = clamp01(Math.sin((h - 6) / 24 * Math.PI) * .9 + (r > 4 ? .2 : 0) + rnd(-.2, .2)); cells.push($(`<i style="height:26px;border-radius:5px;background:rgba(227,23,43,${(.08 + v * .9).toFixed(2)})" data-v="${v}"></i>`, g)); } });
  setInterval(() => { const c = pick(cells); gsap.fromTo(c, { scale: 1.5, backgroundColor: '#ffffff' }, { scale: 1, backgroundColor: `rgba(227,23,43,${(.08 + c.dataset.v * .9).toFixed(2)})`, duration: .9, ease: 'expo.out' }); }, 120);
  const n = box.querySelector('.n'), o = { v: 12906 };
  const tl = gsap.timeline().to(o, { v: 14382, duration: 1, ease: 'none', onUpdate: () => n.textContent = Math.round(o.v).toLocaleString('en') })
    .to(box, { rotationX: 50, rotationZ: -18, scale: .9, duration: 1, ease: 'none' }, .8)
    .to(cells, { y: i => -cells[i].dataset.v * 26, boxShadow: i => `0 ${cells[i].dataset.v * 26}px 0 #4a0710`, duration: .8, stagger: .002 }, 1.1);
  gsap.set(S, { perspective: 1600 });
  pin(tl, caption(CAP.activity));
}};

C[22] = { topic: 'Activity', name: 'Server Log', run() {
  const term = (x, title) => $(`<div class="win" style="position:absolute;left:${x};top:50%;translate:-50% -50%;width:640px;height:430px;overflow:hidden;font:500 14px/1.9 ui-monospace,Menlo,monospace;background:#0b0b0d"><div style="display:flex;gap:6px;padding:12px 14px;border-bottom:1px solid #ffffff14"><i style="width:10px;height:10px;border-radius:50%;background:#E3172B"></i><i style="width:10px;height:10px;border-radius:50%;background:#3f3f46"></i><i style="width:10px;height:10px;border-radius:50%;background:#3f3f46"></i><span style="margin-left:10px;font:600 12px Inter;color:#71717a">${title}</span></div><div class="lg" style="padding:12px 16px;display:flex;flex-direction:column-reverse;height:380px;overflow:hidden"></div></div>`);
  const back = [term('46%', 'tier-tests'), term('74%', 'tournaments')], main = term('60%', 'live · all kits');
  back.forEach((b, i) => gsap.set(b, { opacity: 0, scale: .8, x: i ? 120 : -120 }));
  const ev = () => { const [a, b] = two(), k = pick(KITS)[1], t = new Date().toTimeString().slice(0, 8);
    return pick([`<span style="color:#71717a">${t}</span> <b>${a}</b> beat ${b} in ${k} <span style="color:#E3172B">2-${Math.floor(rnd(0, 2))}</span>`, `<span style="color:#71717a">${t}</span> <b>${a}</b> joined the ${k} queue`, `<span style="color:#71717a">${t}</span> <b style="color:#E3172B">${a}</b> reached ${pick(TIERS.slice(4))} in ${k}`, `<span style="color:#71717a">${t}</span> ${a} vs ${b} · ${k} · ${Math.floor(rnd(14, 60))} ms`]); };
  const push = (tm) => { const l = $(`<div style="white-space:nowrap">${ev()}</div>`, tm.querySelector('.lg')); tm.querySelector('.lg').prepend(l); gsap.from(l, { opacity: 0, x: -14, duration: .4 }); const ls = tm.querySelector('.lg'); while (ls.children.length > 22) ls.lastChild.remove(); };
  for (let i = 0; i < 14; i++) [main, ...back].forEach(push);
  setInterval(() => push(main), 420); setInterval(() => back.forEach(push), 900);
  main.style.zIndex = 3;
  const tl = gsap.timeline().fromTo(main, { scale: 1.3, opacity: .5 }, { scale: 1, opacity: 1, duration: .6, ease: 'none' })
    .to(back, { opacity: .55, scale: .82, x: (i) => i ? 190 : -190, y: -40, duration: .8 }, .7).to(main, { y: 30, duration: .8 }, .7);
  pin(tl, caption(CAP.activity));
}};

C[23] = { topic: 'Activity', name: 'Player Swarm', run() {
  const cv = $(`<canvas style="position:absolute;inset:0"></canvas>`), W = innerWidth, H = innerHeight, dpr = 1.5; cv.width = W * dpr; cv.height = H * dpr; cv.style.width = W + 'px'; cv.style.height = H + 'px';
  const g = cv.getContext('2d'); g.scale(dpr, dpr);
  const ps = Array.from({ length: 900 }, () => ({ x: rnd(0, W), y: rnd(0, H), vx: rnd(-.4, .4), vy: rnd(-.4, .4), tx: W / 2, ty: H / 2, red: false }));
  const img = new Image(); img.src = '../assets/logo-wide.png';
  img.onload = () => { const c = document.createElement('canvas'), w = 260, h = Math.round(260 * img.height / img.width); c.width = w; c.height = h; const x = c.getContext('2d'); x.drawImage(img, 0, 0, w, h); const d = x.getImageData(0, 0, w, h).data, pts = [];
    for (let y = 0; y < h; y += 2) for (let X = 0; X < w; X += 2) { const i = (y * w + X) * 4; if (d[i + 3] > 140) pts.push([X, y, d[i] > 150 && d[i + 1] < 90]); }
    const sc = 3.4, ox = W * .6 - w * sc / 2, oy = H * .45 - h * sc / 2; gsap.utils.shuffle(pts);
    ps.forEach((p, i) => { const q = pts[i % pts.length]; p.tx = ox + q[0] * sc; p.ty = oy + q[1] * sc; p.red = q[2]; }); };
  const o = { f: 0 };
  gsap.ticker.add(() => { g.clearRect(0, 0, W, H); const f = o.f, e = f * f * (3 - 2 * f);
    for (const p of ps) { p.x += p.vx; p.y += p.vy; if (p.x < 0 || p.x > W) p.vx *= -1; if (p.y < 0 || p.y > H) p.vy *= -1; p.dx = lerp(p.x, p.tx, e); p.dy = lerp(p.y, p.ty, e); }
    g.strokeStyle = `rgba(227,23,43,${.22 * (1 - e)})`; g.lineWidth = 1; g.beginPath();
    for (let i = 0; i < 260; i++) for (let j = i + 1; j < 260; j++) { const a = ps[i], b = ps[j], dx = a.dx - b.dx, dy = a.dy - b.dy; if (dx * dx + dy * dy < 7000) { g.moveTo(a.dx, a.dy); g.lineTo(b.dx, b.dy); } } g.stroke();
    for (const p of ps) { g.fillStyle = p.red && e > .5 ? '#E3172B' : `rgba(255,255,255,${.35 + e * .6})`; g.fillRect(p.dx, p.dy, 2.4, 2.4); } });
  const tl = gsap.timeline().to(o, { f: 1, duration: 1, ease: 'none' }).to({}, { duration: .4 });
  pin(tl, caption(CAP.activity));
}};

C[24] = { topic: 'Activity', name: 'Notification Stack', run() {
  const col = $(`<div style="position:absolute;left:62%;top:50%;translate:-50% -50%;width:440px;height:520px;perspective:1400px"></div>`);
  const stack = $(`<div style="position:relative;height:100%;transform-style:preserve-3d"></div>`, col);
  const msgs = () => { const [a, b] = two(), [k, n] = pick(KITS); return pick([[k, `${a} reached ${pick(TIERS.slice(3))}`, `${n} tier test passed`], [k, `${a} beat ${b} 2-1`, `${n} ranked · +${Math.floor(rnd(12, 30))} points`], ['mace', `Weekly cup starts in 10 min`, `${Math.floor(rnd(40, 90))} players signed up`], [k, `${a} is on a ${Math.floor(rnd(5, 15))} win streak`, `${n} unranked`]]); };
  const add = () => { const [k, t, s] = msgs(); const n = $(`<div class="win" style="position:absolute;left:0;right:0;top:0;display:flex;gap:14px;align-items:center;padding:14px 16px;background:#141417cc;backdrop-filter:blur(10px)"><div style="width:44px;height:44px;border-radius:10px;background:#E3172B;display:grid;place-items:center;flex:none"><img class="pix" src="${item(k)}" style="width:28px"></div><div style="min-width:0"><div style="font:700 15px Inter">${t}</div><div style="color:#a1a1aa;font-size:13px">${s}</div></div><span style="margin-left:auto;font-size:12px;color:#71717a">now</span></div>`, stack);
    stack.prepend(n); [...stack.children].forEach((c, i) => gsap.to(c, { y: i * 84, opacity: i > 5 ? 0 : 1 - i * .08, scale: 1 - i * .02, duration: .6, ease: 'expo.out', onComplete: () => i > 6 && c.remove() })); gsap.from(n, { y: -60, opacity: 0, scale: .9, duration: .6, ease: 'expo.out' }); };
  for (let i = 0; i < 5; i++) add(); setInterval(add, 1500);
  const tl = gsap.timeline().to(stack, { rotationX: 48, rotationZ: -10, y: 60, scale: 1.1, duration: 1, ease: 'none' }).to(stack, { rotationX: 0, rotationZ: 0, y: 0, scale: 1, duration: 1, ease: 'none' }, 1.4);
  pin(tl, caption(CAP.activity));
}};

C[25] = { topic: 'Activity', name: 'Odometer', run() {
  const main = $(`<div style="position:absolute;left:60%;top:46%;translate:-50% -50%;text-align:center"><div style="${LBL}">Duels played today</div></div>`);
  let total = 4821; const setMain = odo(main, 5, 220); setMain(total);
  setInterval(() => setMain(total += Math.floor(rnd(1, 4))), 700);
  const row = $(`<div style="position:absolute;left:60%;top:72%;translate:-50% 0;display:flex;gap:16px"></div>`);
  const subs = [['Players online', 61, 3], ['Tier tests today', 37, 3], ['Kits', 8, 2]].map(([l, v, d]) => { const c = $(`<div class="win" style="padding:16px 22px;opacity:0"><div style="${LBL}">${l}</div></div>`, row); const s = odo(c, d, 64); s(v); c.s = s; c.v = v; return c; });
  setInterval(() => subs.slice(0, 2).forEach(c => c.s(c.v + Math.round(rnd(-2, 3)))), 1100);
  const tl = gsap.timeline().to(main, { top: '34%', scale: .7, duration: .8 }).fromTo(subs, { y: 60, opacity: 0 }, { y: 0, opacity: 1, stagger: .12, duration: .5, ease: 'expo.out' }, .6).to({}, { duration: .6 });
  pin(tl, caption(CAP.activity));
}};

/* ══════════ DUELS ══════════ */

C[26] = { topic: 'Duels', name: 'Split Screen', run() {
  const mk = (side, nm, t, bg, fg) => $(`<div style="position:absolute;top:0;bottom:0;${side}:0;width:50%;background:${bg};color:${fg};display:flex;flex-direction:column;justify-content:center;align-items:${side === 'left' ? 'flex-end' : 'flex-start'};padding:0 9vw;overflow:hidden"><div style="font:700 15px Inter;opacity:.7">${t}</div><div style="font:700 140px/.8 Teko;text-transform:uppercase">${nm}</div><div style="width:320px;height:12px;border-radius:8px;background:#00000033;margin-top:18px;overflow:hidden"><i class="hp" style="display:block;height:100%;width:100%;background:${fg}"></i></div></div>`);
  const L = mk('left', 'Kairo_', 'HT3 · Crystal', 'linear-gradient(120deg,#7d0a14,#E3172B)', '#fff'), R = mk('right', 'Rift', 'HT3 · Crystal', '#f4f4f5', '#0a0a0a');
  const vs = $(`<div style="position:absolute;left:50%;top:50%;translate:-50% -50%;width:130px;height:130px;border-radius:50%;background:#060607;border:3px solid #fff;display:grid;place-items:center;font:700 64px Teko;z-index:5">VS</div>`);
  gsap.to(vs, { scale: 1.08, duration: .6, yoyo: true, repeat: -1, ease: 'sine.inOut' });
  const hp = [L, R].map(s => s.querySelector('.hp'));
  setInterval(() => hp.forEach(h => gsap.to(h, { width: rnd(35, 100) + '%', duration: .4, ease: 'expo.out' })), 700);
  const flash = $(`<div style="position:absolute;inset:0;background:#fff;opacity:0;z-index:6;pointer-events:none"></div>`);
  const res = $(`<div style="position:absolute;left:50%;top:50%;translate:-50% -50%;z-index:7;text-align:center;opacity:0"><div style="font:700 220px/.8 Teko">2-1</div><div style="font:700 20px Inter">Kairo_ wins · +24 points</div></div>`);
  const tl = gsap.timeline().fromTo(L, { xPercent: -10 }, { xPercent: 0, duration: .6 }).fromTo(R, { xPercent: 10 }, { xPercent: 0, duration: .6 }, 0)
    .to(vs, { scale: 2.2, duration: .3 }, .7).to(flash, { opacity: 1, duration: .08 }, .95).to(flash, { opacity: 0, duration: .3 })
    .to(L, { width: '100%', duration: .5, ease: 'expo.inOut' }, 1.05).to(R, { xPercent: 100, duration: .5, ease: 'expo.inOut' }, 1.05).to(vs, { opacity: 0, duration: .2 }, 1.05)
    .to(L.children, { opacity: 0, duration: .2 }, 1.05).to(res, { opacity: 1, scale: 1, duration: .4 }, 1.4);
  pin(tl, caption(CAP.duels));
}};

C[27] = { topic: 'Duels', name: 'Combo Counter', run() {
  const box = $(`<div style="position:absolute;left:60%;top:48%;translate:-50% -50%;text-align:center"><div class="n" style="font:700 300px/.8 Teko">0</div><div style="font:700 44px/1 Teko;text-transform:uppercase;color:#E3172B;letter-spacing:.1em">Hit combo</div></div>`);
  const sb = $(`<div class="win" style="position:absolute;left:60%;top:12%;translate:-50% 0;display:flex;align-items:center;gap:22px;padding:12px 22px;font:700 18px Inter"><span>Kairo_</span><b class="s" style="font:700 48px/1 Teko">0 - 0</b><span>Rift</span></div>`);
  const n = box.querySelector('.n'); let c = 0;
  const hit = () => { c = c > 18 ? 0 : c + 1; n.textContent = c; gsap.fromTo(n, { scale: 1.18, color: '#ff3b4e' }, { scale: 1, color: '#fff', duration: .3, ease: 'expo.out' });
    const x = innerWidth * .6 + rnd(-380, 380), y = innerHeight * .48 + rnd(-260, 260);
    const m = $(`<div style="position:absolute;left:${x}px;top:${y}px;width:0;height:0;pointer-events:none"><i style="position:absolute;left:-18px;top:-2px;width:36px;height:4px;background:#fff;rotate:45deg"></i><i style="position:absolute;left:-18px;top:-2px;width:36px;height:4px;background:#fff;rotate:-45deg"></i></div>`);
    for (let k = 0; k < 7; k++) { const p = $(`<i style="position:absolute;left:0;top:0;width:6px;height:6px;background:#E3172B"></i>`, m); gsap.to(p, { x: rnd(-60, 60), y: rnd(-60, 60), opacity: 0, duration: .6, ease: 'expo.out' }); }
    gsap.fromTo(m, { scale: 1.6 }, { scale: .6, opacity: 0, duration: .6, ease: 'expo.out', onComplete: () => m.remove() }); };
  setInterval(hit, 260);
  const s = sb.querySelector('.s'), scores = ['0 - 0', '1 - 0', '1 - 1', '2 - 1'];
  const tl = gsap.timeline({ onUpdate() { const i = Math.min(3, Math.floor(this.progress() * 4)); if (s.textContent !== scores[i]) { s.textContent = scores[i]; gsap.fromTo(s, { scale: 1.4, color: '#E3172B' }, { scale: 1, color: '#fff', duration: .4 }); } } })
    .fromTo(box, { scale: .7 }, { scale: 1.1, duration: 1, ease: 'none' }).fromTo(sb, { y: -40, opacity: 0 }, { y: 0, opacity: 1, duration: .2 }, 0);
  pin(tl, caption(CAP.duels));
}};

C[28] = { topic: 'Duels', name: 'Heart Bars', run() {
  const side = (nm, t, top) => { const r = $(`<div style="position:absolute;left:60%;top:${top};translate:-50% 0;display:flex;align-items:center;gap:22px"><div style="width:180px;text-align:right"><div style="font:700 44px/.9 Teko;text-transform:uppercase">${nm}</div><div style="color:#a1a1aa;font-size:13px">${t}</div></div><div class="hs" style="display:flex;gap:6px"></div></div>`);
    return [...Array(10)].map(() => $(`<div style="position:relative">${pixHeart('#27272a', 48)}<div class="f" style="position:absolute;inset:0;overflow:hidden">${pixHeart('#E3172B', 48)}</div></div>`, r.querySelector('.hs')).querySelector('.f')); };
  const a = side('Kairo_', 'HT3 · NethPot', '30%'), b = side('Rift', 'HT3 · NethPot', '52%');
  const vs = $(`<div style="position:absolute;left:60%;top:44%;translate:-50% -50%;font:700 30px Teko;color:#E3172B">VS</div>`);
  [...a, ...b].forEach(f => gsap.to(f, { opacity: .55, duration: .18, repeat: -1, yoyo: true, repeatDelay: rnd(1, 5), delay: rnd(0, 3) }));
  const win = $(`<div style="position:absolute;left:60%;top:72%;translate:-50% 0;font:700 64px/1 Teko;text-transform:uppercase;opacity:0">Kairo_ wins <span style="color:#E3172B">2-1</span></div>`);
  const o = { a: 10, b: 10 };
  const draw = () => { [[a, o.a], [b, o.b]].forEach(([hs, v]) => hs.forEach((f, i) => f.style.width = Math.max(0, Math.min(1, v - i)) * 100 + '%')); };
  const tl = gsap.timeline({ onUpdate: draw }).to(o, { a: 6.5, b: 4, duration: .5, ease: 'none' }).to(o, { a: 3, b: 1.5, duration: .5, ease: 'none' }).to(o, { b: 0, duration: .3, ease: 'none' }).to(win, { opacity: 1, y: -10, duration: .3 });
  pin(tl, caption(CAP.duels));
}};

C[29] = { topic: 'Duels', name: 'Matchmaking Radar', run() {
  const R = 270;
  const rd = $(`<div style="position:absolute;left:60%;top:50%;translate:-50% -50%;width:${R * 2}px;height:${R * 2}px;border-radius:50%;border:1px solid #ffffff24;overflow:hidden;background:radial-gradient(#140608,#060607)">
    ${[.25, .5, .75].map(k => `<i style="position:absolute;inset:${R * (1 - k)}px;border-radius:50%;border:1px solid #ffffff12"></i>`).join('')}
    <i style="position:absolute;left:50%;top:0;bottom:0;border-left:1px solid #ffffff10"></i><i style="position:absolute;top:50%;left:0;right:0;border-top:1px solid #ffffff10"></i>
    <div class="sw" style="position:absolute;inset:0;background:conic-gradient(from 0deg,#E3172B88,#E3172B00 70deg,#0000 360deg)"></div>
    <div style="position:absolute;left:50%;top:50%;width:14px;height:14px;translate:-50% -50%;border-radius:50%;background:#fff"></div></div>`);
  gsap.to(rd.querySelector('.sw'), { rotation: 360, duration: 2.6, repeat: -1, ease: 'none' });
  const dots = Array.from({ length: 14 }, (_, i) => { const a = rnd(0, 7), r = rnd(.2, .92) * R; return $(`<i style="position:absolute;left:${R + Math.cos(a) * r - 5}px;top:${R + Math.sin(a) * r - 5}px;width:10px;height:10px;border-radius:50%;background:#fff;opacity:0"></i>`, rd); });
  dots.forEach(d => gsap.to(d, { opacity: .8, duration: .2, yoyo: true, repeat: -1, repeatDelay: rnd(1, 2.4), delay: rnd(0, 2.6) }));
  const tm = $(`<div style="position:absolute;left:60%;top:calc(50% + ${R + 24}px);translate:-50% 0;font:700 15px Inter;color:#a1a1aa">Searching · <span style="color:#fff;font-variant-numeric:tabular-nums">00:00</span></div>`);
  let s = 0; setInterval(() => tm.lastChild.textContent = '00:0' + (s = (s + 1) % 10), 1000);
  const tgt = dots[3]; const card = $(`<div class="win" style="position:absolute;right:5vw;top:50%;translate:0 -50%;width:300px;padding:20px;opacity:0"><div style="${LBL}">Match found</div><div style="font:700 56px/.9 Teko;margin-top:8px;text-transform:uppercase">Rift</div><div style="display:flex;gap:8px;margin-top:10px"><b class="tier">HT3</b><span style="color:#a1a1aa">Crystal · 24 ms</span></div><div class="cd" style="font:700 90px/1 Teko;color:#E3172B;margin-top:10px">3</div></div>`);
  const cd = card.querySelector('.cd');
  const tl = gsap.timeline({ onUpdate() { const p = this.progress(); cd.textContent = p < .7 ? '3' : p < .8 ? '2' : p < .9 ? '1' : 'Go'; } })
    .to(rd, { scale: 1.15, duration: .5 }).to(tgt, { scale: 3, background: '#E3172B', opacity: 1, duration: .3 }, .5)
    .to(dots.filter(d => d !== tgt), { autoAlpha: 0, duration: .3 }, .5).to(rd, { xPercent: -18, scale: .9, duration: .5 }, .9).to(tm, { opacity: 0, duration: .2 }, .9)
    .fromTo(card, { opacity: 0, x: 40 }, { opacity: 1, x: 0, duration: .4 }, 1).to({}, { duration: 1 });
  pin(tl, caption(CAP.duels));
}};

C[30] = { topic: 'Duels', name: 'Replay Timeline', run() {
  const w = $(`<div class="win" style="position:absolute;right:5vw;top:50%;translate:0 -50%;width:880px;overflow:hidden"><div style="display:flex;justify-content:space-between;align-items:center;padding:16px 20px;border-bottom:1px solid #ffffff14"><span style="font:700 15px Inter">Kairo_ vs Rift · Crystal</span><b class="sc" style="font:700 40px/1 Teko">0 - 0</b><span class="tc" style="font:600 13px Inter;color:#a1a1aa;font-variant-numeric:tabular-nums">00:00</span></div><div class="tr" style="position:relative;padding:14px 0"></div></div>`);
  const tr = w.querySelector('.tr'), tracks = [['Hits', '#ffffff'], ['Crystals', '#E3172B'], ['Totems', '#f4f4f5'], ['Damage', '#E3172B']];
  const lanes = tracks.map(([n, col], ti) => { const l = $(`<div style="display:flex;align-items:center;height:56px"><span style="width:100px;padding-left:20px;${LBL}">${n}</span><div style="position:relative;flex:1;height:34px;overflow:hidden;border-radius:8px;background:#141417"><div class="strip" style="position:absolute;top:0;bottom:0;left:0;width:200%"></div></div></div>`, tr);
    const strip = l.querySelector('.strip'); let html = ''; for (let k = 0; k < 2; k++) for (let i = 0; i < 40; i++) { const x = k * 50 + i * 1.25 + rnd(0, .6); html += ti === 3 ? `<i style="position:absolute;bottom:4px;left:${x}%;width:.7%;height:${rnd(10, 90)}%;background:${col};opacity:.75;border-radius:2px"></i>` : Math.random() < .55 ? `<i style="position:absolute;top:8px;left:${x}%;width:${ti === 1 ? 1.4 : .5}%;height:18px;border-radius:4px;background:${col};opacity:${ti === 2 ? .5 : .9}"></i>` : ''; }
    strip.innerHTML = html; return strip; });
  const loop = gsap.to(lanes, { xPercent: -50, duration: 14, repeat: -1, ease: 'none' });
  const ph = $(`<i style="position:absolute;top:0;bottom:0;left:100px;width:2px;background:#E3172B;box-shadow:0 0 0 4px #E3172B22;z-index:2"></i>`, tr);
  const sc = w.querySelector('.sc'), tc = w.querySelector('.tc'), sco = ['0 - 0', '1 - 0', '1 - 1', '2 - 1'];
  const tl = gsap.timeline({ onUpdate() { const p = this.progress(); const t = Math.round(p * 94); tc.textContent = `0${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}`; sc.textContent = sco[Math.min(3, Math.floor(p * 4))]; } })
    .to(ph, { left: 860, duration: 1, ease: 'none' }).to(loop, { timeScale: .15, duration: .3 }, 0);
  pin(tl, caption(CAP.duels));
}};

/* ══════════ ELO ══════════ */

C[31] = { topic: 'Elo', name: 'Elo Candles', run() {
  const W = 860, H = 460, cv = $(`<canvas class="win" style="position:absolute;right:5vw;top:50%;translate:0 -50%"></canvas>`), dpr = 1.5; cv.width = W * dpr; cv.height = H * dpr; cv.style.width = W + 'px'; cv.style.height = H + 'px';
  const g = cv.getContext('2d'); g.scale(dpr, dpr);
  const cs = []; let v = 300; const add = () => { const o = v; v = Math.max(80, v + rnd(-18, 30)); cs.push([o, v, Math.max(o, v) + rnd(0, 12), Math.min(o, v) - rnd(0, 12)]); };
  for (let i = 0; i < 400; i++) add();
  const st = { zoom: 0, bands: 0 }; let last = 0;
  gsap.ticker.add(t => { if (t - last > .45) { last = t; add(); cs.shift(); }
    g.clearRect(0, 0, W, H); const n = Math.round(lerp(40, 380, st.zoom)), view = cs.slice(-n), lo = Math.min(...view.map(c => c[3])) - 20, hi = Math.max(...view.map(c => c[2])) + 20, Y = val => H - 30 - (val - lo) / (hi - lo) * (H - 70), cw = (W - 80) / n;
    g.font = '600 11px Inter'; g.fillStyle = '#71717a'; g.fillText('POINTS · KAIRO_ · CRYSTAL', 20, 26);
    for (let k = 0; k < 10; k++) { const y = Y(k * 130); if (y < 40 || y > H - 30) continue; g.strokeStyle = `rgba(255,255,255,${.05 + st.bands * .12})`; g.setLineDash([4, 6]); g.beginPath(); g.moveTo(20, y); g.lineTo(W - 60, y); g.stroke(); g.setLineDash([]); g.globalAlpha = st.bands; g.fillStyle = '#fff'; g.font = '700 16px Teko'; g.fillText(TIERS[k], W - 50, y + 5); g.globalAlpha = 1; }
    view.forEach((c, i) => { const x = 20 + i * cw, up = c[1] >= c[0]; g.fillStyle = g.strokeStyle = up ? '#E3172B' : '#a1a1aa'; g.beginPath(); g.moveTo(x + cw / 2, Y(c[2])); g.lineTo(x + cw / 2, Y(c[3])); g.stroke(); g.fillRect(x + cw * .15, Y(Math.max(c[0], c[1])), Math.max(1, cw * .7), Math.max(1, Math.abs(Y(c[0]) - Y(c[1])))); });
    g.fillStyle = '#fff'; g.font = '700 30px Teko'; g.fillText(Math.round(v), W - 76, 36); });
  const tl = gsap.timeline().to(st, { zoom: 1, duration: 1, ease: 'none' }).to(st, { bands: 1, duration: .5 }, .5);
  pin(tl, caption(CAP.elo));
}};

C[32] = { topic: 'Elo', name: 'Elo Gauge', run() {
  const R = 260, cx = 300, cy = 300, arc = (a0, a1, r) => { const p = a => [cx + Math.cos(a) * r, cy + Math.sin(a) * r]; const [x0, y0] = p(a0), [x1, y1] = p(a1); return `M${x0} ${y0}A${r} ${r} 0 0 1 ${x1} ${y1}`; };
  let s = `<svg width="600" height="340" style="overflow:visible">`;
  TIERS.forEach((t, i) => { const a0 = Math.PI + i * Math.PI / 10 + .01, a1 = Math.PI + (i + 1) * Math.PI / 10 - .01, am = (a0 + a1) / 2; s += `<path class="seg" d="${arc(a0, a1, R)}" stroke="#27272a" stroke-width="34" fill="none"/><text x="${cx + Math.cos(am) * (R + 42)}" y="${cy + Math.sin(am) * (R + 42) + 6}" fill="#71717a" font-family="Teko" font-size="20" font-weight="700" text-anchor="middle">${t}</text>`; });
  for (let i = 0; i <= 50; i++) { const a = Math.PI + i * Math.PI / 50, r1 = R - 34, r2 = i % 5 ? R - 42 : R - 52; s += `<line x1="${cx + Math.cos(a) * r1}" y1="${cy + Math.sin(a) * r1}" x2="${cx + Math.cos(a) * r2}" y2="${cy + Math.sin(a) * r2}" stroke="#ffffff30"/>`; }
  s += `<g class="nd"><path d="M${cx - 8} ${cy}L${cx} ${cy - R + 60}L${cx + 8} ${cy}Z" fill="#fff"/></g><circle cx="${cx}" cy="${cy}" r="18" fill="#E3172B" stroke="#fff" stroke-width="4"/></svg>`;
  const box = $(`<div style="position:absolute;left:60%;top:52%;translate:-50% -50%">${s}<div style="text-align:center;margin-top:-10px"><b class="v" style="font:700 110px/1 Teko">0</b><div class="t" style="font:700 30px Teko;color:#E3172B">LT5</div></div></div>`);
  const nd = box.querySelector('.nd'), v = box.querySelector('.v'), t = box.querySelector('.t'), segs = [...box.querySelectorAll('.seg')], o = { p: 0, j: 0 };
  gsap.to(o, { j: 1, duration: .25, repeat: -1, yoyo: true, ease: 'sine.inOut' });
  gsap.ticker.add(() => { gsap.set(nd, { rotation: -90 + o.p * 180 + (o.j - .5) * 3, svgOrigin: `${cx} ${cy}` }); });
  const tl = gsap.timeline().to(o, { p: 1, duration: 1, ease: 'none', onUpdate() { const pts = o.p * 1300, i = Math.min(9, Math.floor(o.p * 10)); v.textContent = Math.round(pts); t.textContent = TIERS[i]; segs.forEach((g, k) => g.setAttribute('stroke', k < i ? '#7d0a14' : k === i ? '#E3172B' : '#27272a')); } });
  pin(tl, caption(CAP.elo));
}};

C[33] = { topic: 'Elo', name: 'Season Rings', run() {
  const rings = [['Wins', '34 / 40', '#E3172B', 230], ['Streak', '7 in a row', '#ffffff', 180], ['Points', '1,240', '#a1a1aa', 130]];
  let s = `<svg width="520" height="520" viewBox="0 0 520 520" style="rotate:-90deg">`;
  rings.forEach(([, , c, r]) => s += `<circle cx="260" cy="260" r="${r}" fill="none" stroke="${c}" stroke-opacity=".12" stroke-width="38"/><circle class="rg" cx="260" cy="260" r="${r}" fill="none" stroke="${c}" stroke-width="38" stroke-linecap="round" stroke-dasharray="${2 * Math.PI * r}" stroke-dashoffset="${2 * Math.PI * r}"/>`);
  const box = $(`<div style="position:absolute;left:52%;top:50%;translate:-50% -50%">${s}</svg></div>`);
  const legend = $(`<div style="position:absolute;right:6vw;top:50%;translate:0 -50%;display:flex;flex-direction:column;gap:18px"></div>`);
  const ls = rings.map(([n, v, c]) => $(`<div style="opacity:.25"><div style="display:flex;align-items:center;gap:10px;${LBL}"><i style="width:12px;height:12px;border-radius:50%;background:${c}"></i>${n}</div><div style="font:700 64px/1 Teko">${v}</div></div>`, legend));
  const rg = [...box.querySelectorAll('.rg')], goal = [.85, .7, .95];
  gsap.to(box.firstChild, { rotation: 12, duration: 3, yoyo: true, repeat: -1, ease: 'sine.inOut' });
  rg.forEach((r, i) => gsap.to(r, { strokeWidth: 44, duration: 1.2, yoyo: true, repeat: -1, ease: 'sine.inOut', delay: i * .3 }));
  const tl = gsap.timeline();
  rg.forEach((r, i) => tl.to(r, { strokeDashoffset: 2 * Math.PI * rings[i][3] * (1 - goal[i]), duration: .7, ease: 'none' }, i * .7).to(ls[i], { opacity: 1, x: -8, duration: .3 }, i * .7));
  pin(tl, caption(CAP.elo));
}};

C[34] = { topic: 'Elo', name: 'Profile History', run() {
  const card = $(`<div class="win" style="position:absolute;left:40%;top:18vh;width:300px;padding:22px"><div style="display:flex;gap:14px;align-items:center"><div style="width:64px;height:64px;border-radius:14px;background:#E3172B;display:grid;place-items:center"><img class="pix" src="${item('crystal')}" style="width:40px"></div><div><div style="font:700 24px Inter">Kairo_</div><div style="color:#a1a1aa;font-size:13px">Crystal · since March</div></div></div><div style="display:flex;justify-content:space-between;margin-top:18px"><div><div style="${LBL}">Tier</div><b style="font:700 54px/1 Teko">HT3</b></div><div><div style="${LBL}">Points</div><b style="font:700 54px/1 Teko">1,240</b></div></div></div>`);
  const strip = $(`<div style="position:absolute;left:62%;right:0;top:22vh;overflow:hidden;-webkit-mask:linear-gradient(90deg,transparent,#000 10%,#000 90%,transparent)"><div class="m" style="display:flex;gap:8px;width:max-content"></div></div>`);
  const m = strip.querySelector('.m'); const res = Array.from({ length: 30 }, () => Math.random() < .68); m.innerHTML = [...res, ...res].map(w => `<span style="width:54px;height:54px;border-radius:10px;display:grid;place-items:center;font:700 26px Teko;background:${w ? '#E3172B' : '#27272a'};color:${w ? '#fff' : '#a1a1aa'}">${w ? 'W' : 'L'}</span>`).join('');
  gsap.to(m, { xPercent: -50, duration: 22, repeat: -1, ease: 'none' });
  $(`<div style="position:absolute;left:62%;top:calc(22vh + 64px);${LBL}">Last 30 matches</div>`);
  const line = $(`<div style="position:absolute;left:40%;right:6vw;top:62vh;height:2px;background:#ffffff18"><i class="fl" style="position:absolute;inset:0;background:#E3172B;transform-origin:left;transform:scaleX(0)"></i></div>`);
  const ups = [['LT5', 'Mar 2'], ['HT5', 'Mar 9'], ['LT4', 'Mar 21'], ['HT4', 'Apr 4'], ['LT3', 'Apr 19'], ['HT3', 'May 6']];
  const ms = ups.map(([t, d], i) => $(`<div style="position:absolute;left:${i * 19}%;top:-9px;opacity:0"><i style="display:block;width:20px;height:20px;border-radius:50%;background:#E3172B;border:4px solid #060607"></i><div style="margin-top:12px;font:700 34px/1 Teko">${t}</div><div style="color:#a1a1aa;font-size:12px">${d}</div></div>`, line));
  const tl = gsap.timeline().to(line.querySelector('.fl'), { scaleX: 1, duration: 1, ease: 'none' }, .3);
  ms.forEach((e, i) => tl.fromTo(e, { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: .15 }, .3 + i * .19));
  tl.fromTo(card, { y: 30, opacity: .3 }, { y: 0, opacity: 1, duration: .3 }, 0);
  pin(tl, caption(CAP.elo));
}};

C[35] = { topic: 'Elo', name: 'Ridgelines', run() {
  const W = 920, H = 640, cv = $(`<canvas style="position:absolute;right:3vw;top:50%;translate:0 -50%"></canvas>`), dpr = 1.5; cv.width = W * dpr; cv.height = H * dpr; cv.style.width = W + 'px'; cv.style.height = H + 'px';
  const g = cv.getContext('2d'); g.scale(dpr, dpr);
  const L = 22, seeds = Array.from({ length: L }, () => [rnd(0, 9), rnd(.6, 1.4), rnd(0, 9)]), st = { hi: 0 }, HL = 13;
  const nm = $(`<div style="position:absolute;right:8vw;top:14vh;text-align:right;opacity:0"><div style="font:700 72px/.8 Teko;text-transform:uppercase">Kairo_</div><div style="font:700 28px Teko;color:#E3172B">+340 this season</div></div>`);
  gsap.ticker.add(t => { g.clearRect(0, 0, W, H);
    for (let l = 0; l < L; l++) { const y0 = 90 + l * 24, [a, b, c] = seeds[l], hot = l === HL; g.beginPath(); g.moveTo(0, y0);
      for (let x = 0; x <= W; x += 6) { const u = x / W, env = Math.exp(-Math.pow((u - .5) / .2, 2)); let h = env * (Math.sin(u * 9 * b + a + t * .6) * .5 + .5) * 60 + Math.sin(u * 23 + c + t) * 4 * env; if (hot) h += st.hi * 220 * Math.exp(-Math.pow((u - .62) / .08, 2)); g.lineTo(x, y0 - h); }
      g.lineTo(W, y0 + 40); g.lineTo(0, y0 + 40); g.closePath(); g.fillStyle = '#060607'; g.fill(); g.strokeStyle = hot && st.hi > .05 ? '#E3172B' : `rgba(255,255,255,${.25 + l / L * .5})`; g.lineWidth = hot ? 2.5 : 1.3; g.stroke(); } });
  const tl = gsap.timeline().to(st, { hi: 1, duration: 1, ease: 'none' }).to(nm, { opacity: 1, duration: .3 }, .6).to({}, { duration: .4 });
  pin(tl, caption(CAP.elo));
}};

/* ══════════ LOOP: queue, fight, rank up ══════════ */

C[36] = { topic: 'Loop', name: 'Loop Circle', run() {
  const R = 230, cx = 300, cy = 300;
  const nodes = [['Queue', 'crystal', -90], ['Fight', 'sword', 30], ['Rank up', 'mace', 150]];
  const cam = $(`<div style="position:absolute;left:60%;top:50%;width:600px;height:600px;translate:-50% -50%"></div>`);
  $(`<svg width="600" height="600" style="position:absolute;inset:0"><circle cx="${cx}" cy="${cy}" r="${R}" fill="none" stroke="#ffffff1a" stroke-width="2"/><circle class="dash" cx="${cx}" cy="${cy}" r="${R}" fill="none" stroke="#E3172B" stroke-width="2" stroke-dasharray="6 14"/></svg>`, cam);
  gsap.to(cam.querySelector('.dash'), { attr: { 'stroke-dashoffset': -200 }, duration: 4, repeat: -1, ease: 'none' });
  const ns = nodes.map(([n, k, a]) => { const r = a * Math.PI / 180; return $(`<div style="position:absolute;left:${cx + Math.cos(r) * R}px;top:${cy + Math.sin(r) * R}px;translate:-50% -50%;text-align:center"><div class="b" style="width:110px;height:110px;border-radius:28px;background:#141417;border:1px solid #ffffff24;display:grid;place-items:center;margin:auto"><img class="pix" src="${item(k)}" style="width:60px"></div><div style="font:700 34px/1 Teko;text-transform:uppercase;margin-top:10px">${n}</div></div>`, cam); });
  const tok = $(`<i style="position:absolute;left:${cx - 10}px;top:${cy - R - 10}px;width:20px;height:20px;border-radius:50%;background:#E3172B;border:3px solid #fff;transform-origin:10px ${R + 10}px"></i>`, cam);
  const lp = gsap.timeline({ repeat: -1 }); nodes.forEach((_, i) => { lp.to(tok, { rotation: (i + 1) * 120, duration: .9, ease: 'expo.inOut' }).add(() => gsap.fromTo(ns[(i + 1) % 3].querySelector('.b'), { scale: 1.2, background: '#E3172B' }, { scale: 1, background: '#141417', duration: .7 })).to({}, { duration: .5 }); });
  const focus = i => { const r = nodes[i][2] * Math.PI / 180; return { x: -Math.cos(r) * R * 1.2, y: -Math.sin(r) * R * 1.2, scale: 1.6 }; };
  const tl = gsap.timeline().to(cam, { ...focus(0), duration: .5 }).to(cam, { ...focus(1), duration: .6 }, '+=.3').to(cam, { ...focus(2), duration: .6 }, '+=.3').to(cam, { x: 0, y: 0, scale: 1, duration: .5 }, '+=.3');
  pin(tl, caption(CAP.loop), 3200);
}};

C[37] = { topic: 'Loop', name: 'Command Bar', run() {
  const pal = $(`<div class="win" style="position:absolute;left:60%;top:42%;translate:-50% -50%;width:620px;overflow:hidden;background:#0f0f11ee;backdrop-filter:blur(10px)"><div style="display:flex;align-items:center;gap:12px;padding:18px 20px;border-bottom:1px solid #ffffff14;font:500 20px Inter"><span style="color:#E3172B;font-weight:700">/</span><span class="in"></span><i class="car" style="width:2px;height:24px;background:#fff"></i><span style="margin-left:auto;font:600 12px Inter;color:#71717a;border:1px solid #ffffff24;border-radius:6px;padding:3px 7px">Enter</span></div><div class="res" style="padding:8px"></div></div>`);
  gsap.to(pal.querySelector('.car'), { opacity: 0, duration: .5, repeat: -1, yoyo: true, ease: 'steps(1)' });
  const inp = pal.querySelector('.in'), res = pal.querySelector('.res');
  const rows = KITS.slice(0, 5).map(([k, n]) => $(`<div style="display:flex;align-items:center;gap:12px;padding:11px 12px;border-radius:10px;font:600 15px Inter"><img class="pix" src="${item(k)}" style="width:24px">Queue ${n}<span style="margin-left:auto;color:#a1a1aa;font-size:13px">${Math.floor(rnd(3, 14))} waiting</span></div>`, res));
  const typer = gsap.timeline({ repeat: -1 });
  KITS.slice(0, 5).forEach(([, n], i) => { const q = 'queue ' + n.toLowerCase(); typer.to({ c: 0 }, { c: q.length, duration: q.length * .06, ease: 'none', onUpdate() { inp.textContent = q.slice(0, Math.round(this.targets()[0].c)); }, onStart: () => rows.forEach((r, j) => r.style.background = j === i ? '#E3172B' : 'transparent') }).to({}, { duration: 1 }); });
  const found = $(`<div class="win" style="position:absolute;left:60%;top:76%;translate:-50% -50%;display:flex;align-items:center;gap:16px;padding:16px 20px;opacity:0"><div style="width:12px;height:12px;border-radius:50%;background:#E3172B"></div><b style="font:700 16px Inter">Match found</b><span style="color:#a1a1aa">Rift · HT3 · 24 ms</span></div>`);
  const up = $(`<div class="win" style="position:absolute;left:60%;top:76%;translate:-50% -50%;display:flex;align-items:center;gap:14px;padding:16px 20px;opacity:0;background:linear-gradient(120deg,#7d0a14,#E3172B)"><b style="font:700 16px Inter">Rank up</b><span class="tier k">LT3</span>→<span class="tier w">HT3</span><b style="font:700 26px Teko">+24</b></div>`);
  const tl = gsap.timeline().fromTo(pal, { scale: .9, opacity: .5 }, { scale: 1, opacity: 1, duration: .3 })
    .to(pal, { top: '34%', scale: .92, duration: .3 }, .4).fromTo(found, { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: .3 }, .45)
    .to(found, { opacity: 0, y: -30, duration: .25 }, 1.1).fromTo(up, { opacity: 0, y: 30, scale: .9 }, { opacity: 1, y: 0, scale: 1.1, duration: .3 }, 1.2).to({}, { duration: .3 });
  pin(tl, caption(CAP.loop));
}};

C[38] = { topic: 'Loop', name: 'Sideways Track', run() {
  const track = $(`<div style="position:absolute;top:0;bottom:0;left:0;display:flex;width:300vw"></div>`);
  const pan = (w, k, extra) => $(`<div style="width:100vw;height:100%;position:relative;display:grid;place-items:center;padding-left:24vw"><div style="position:relative;text-align:center"><div style="font:700 260px/.8 Teko;text-transform:uppercase;color:#ffffff0d;position:absolute;left:50%;top:50%;translate:-50% -50%;white-space:nowrap">${w}</div>${extra}</div></div>`, track);
  const p1 = pan('Queue', 'crystal', `<div class="sp" style="display:flex;gap:14px">${[0, 1, 2, 3, 4].map(() => '<i style="width:22px;height:22px;border-radius:6px;background:#E3172B"></i>').join('')}</div>`);
  const p2 = pan('Fight', 'sword', `<div style="position:relative;width:300px;height:300px"><img class="pix s1" src="${item('sword')}" style="position:absolute;left:40px;top:40px;width:200px"><img class="pix s2" src="${item('axe')}" style="position:absolute;left:60px;top:40px;width:200px;scale:-1 1"></div>`);
  const p3 = pan('Rank up', 'mace', `<div style="display:flex;gap:20px;align-items:flex-end;height:300px">${[0, 1, 2].map(i => `<div class="ar" style="font:700 ${120 + i * 40}px/1 Teko;color:${i === 2 ? '#E3172B' : '#fff'}">↑</div>`).join('')}</div>`);
  gsap.to(p1.querySelectorAll('.sp i'), { y: -40, duration: .4, yoyo: true, repeat: -1, ease: 'sine.inOut', stagger: .1 });
  gsap.to(p2.querySelector('.s1'), { rotation: -30, x: 30, duration: .35, yoyo: true, repeat: -1, ease: 'power2.in' });
  gsap.to(p2.querySelector('.s2'), { rotation: 30, x: -30, duration: .35, yoyo: true, repeat: -1, ease: 'power2.in' });
  gsap.to(p3.querySelectorAll('.ar'), { y: -40, opacity: .3, duration: .8, repeat: -1, ease: 'power1.in', stagger: .15 });
  const bar = $(`<div style="position:absolute;left:6vw;right:6vw;top:14vh;height:2px;background:#ffffff14"><i style="position:absolute;inset:0;background:#E3172B;transform-origin:left;transform:scaleX(0)"></i></div>`);
  const tl = gsap.timeline().to(track, { x: () => -2 * innerWidth, duration: 1, ease: 'none' }).to(bar.firstChild, { scaleX: 1, duration: 1, ease: 'none' }, 0);
  pin(tl, caption(CAP.loop));
}};

C[39] = { topic: 'Loop', name: 'Stripe Type', run() {
  gsap.set(document.head.appendChild(document.createElement('style')), {});
  document.head.lastChild.textContent = `.stw{position:absolute;left:6vw;right:4vw;top:20vh;font:700 clamp(200px,22vw,340px)/.8 Teko;text-transform:uppercase;background:repeating-linear-gradient(115deg,#E3172B 0 40px,#fff 40px 80px,#060607 80px 120px);background-size:400% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;text-align:right}`;
  const ws = ['Queue', 'Fight', 'Rank up'].map((w, i) => $(`<div class="stw" style="clip-path:inset(${i ? '100%' : '0'} 0 0 0)">${w}</div>`));
  gsap.to(ws, { backgroundPosition: '100% 0', duration: 8, repeat: -1, ease: 'none' });
  const outl = $(`<div style="position:absolute;left:6vw;right:4vw;top:20vh;font:700 clamp(200px,22vw,340px)/.8 Teko;text-transform:uppercase;color:transparent;-webkit-text-stroke:1px #ffffff18;text-align:right;pointer-events:none">Queue</div>`);
  const tl = gsap.timeline().to({}, { duration: .3 })
    .to(ws[0], { clipPath: 'inset(0 0 100% 0)', duration: .3 }).to(ws[1], { clipPath: 'inset(0% 0 0 0)', duration: .3 }, '<').add(() => outl.textContent = 'Fight', '<')
    .to(ws[1], { clipPath: 'inset(0 0 100% 0)', duration: .3 }, '+=.3').to(ws[2], { clipPath: 'inset(0% 0 0 0)', duration: .3 }, '<').add(() => outl.textContent = 'Rank up', '<').to({}, { duration: .3 });
  pin(tl, caption(CAP.loop));
}};

C[40] = { topic: 'Loop', name: 'Queue Timer', run() {
  const R = 170, Cc = 2 * Math.PI * R;
  const box = $(`<div style="position:absolute;left:60%;top:48%;translate:-50% -50%;width:420px;height:420px">
    <svg width="420" height="420" style="position:absolute;inset:0;rotate:-90deg"><circle cx="210" cy="210" r="${R}" fill="none" stroke="#ffffff12" stroke-width="14"/><circle class="arc" cx="210" cy="210" r="${R}" fill="none" stroke="#E3172B" stroke-width="14" stroke-linecap="round" stroke-dasharray="${Cc * .22} ${Cc}"/></svg>
    <div style="position:absolute;inset:0;display:grid;place-items:center;text-align:center"><div><div class="st" style="${LBL}">In queue · Crystal</div><div class="big" style="font:700 120px/1 Teko;font-variant-numeric:tabular-nums">00:00</div><div class="sub" style="color:#a1a1aa;font-size:14px">12 players searching</div></div></div></div>`);
  const arc = box.querySelector('.arc'), big = box.querySelector('.big'), stt = box.querySelector('.st'), sub = box.querySelector('.sub');
  const spin = gsap.to(box.querySelector('svg'), { rotation: 270, duration: 1.2, repeat: -1, ease: 'none' });
  let s = 0, state = 0; setInterval(() => { if (state === 0) big.textContent = '00:0' + (s = (s + 1) % 10); }, 1000);
  const set = n => { if (n === state) return; state = n;
    if (n === 0) { stt.textContent = 'In queue · Crystal'; big.textContent = '00:0' + s; big.style.color = '#fff'; sub.textContent = '12 players searching'; spin.play(); gsap.to(arc, { attr: { 'stroke-dasharray': `${Cc * .22} ${Cc}` }, duration: .4 }); }
    if (n === 1) { stt.textContent = 'Match found'; big.textContent = 'Rift'; big.style.color = '#fff'; sub.textContent = 'HT3 · 24 ms · first to two'; spin.pause(); gsap.to(arc, { attr: { 'stroke-dasharray': `${Cc} 0` }, duration: .4 }); gsap.fromTo(box, { scale: 1.08 }, { scale: 1, duration: .5 }); }
    if (n === 2) { stt.textContent = 'You won 2-1'; big.textContent = '+24'; big.style.color = '#E3172B'; sub.textContent = 'LT3 → HT3'; gsap.fromTo(box, { scale: 1.12 }, { scale: 1, duration: .5 }); } };
  const tl = gsap.timeline({ onUpdate() { const p = this.progress(); set(p < .34 ? 0 : p < .67 ? 1 : 2); } }).fromTo(box, { rotation: -6 }, { rotation: 6, duration: 1, ease: 'none' });
  pin(tl, caption(CAP.loop));
}};

/* ══════════ MODES ══════════ */

C[41] = { topic: 'Modes', name: 'Mode Tabs', run() {
  const w = $(`<div class="win" style="position:absolute;right:6vw;top:50%;translate:0 -50%;width:800px;padding:20px"><div class="seg" style="position:relative;display:flex;padding:5px;border-radius:12px;background:#141417"></div><div class="pn" style="position:relative;height:340px;margin-top:20px"></div></div>`);
  const seg = w.querySelector('.seg'), pill = $(`<i style="position:absolute;top:5px;bottom:5px;left:5px;width:calc((100% - 10px)/5);border-radius:8px;background:#E3172B"></i>`, seg);
  MODES.forEach(([n]) => $(`<span style="position:relative;flex:1;text-align:center;padding:10px 0;font:600 14px Inter">${n}</span>`, seg));
  const pns = MODES.map(([n, t, k], i) => $(`<div style="position:absolute;inset:0;display:grid;grid-template-columns:1fr 260px;gap:20px;opacity:${i ? 0 : 1}"><div><div style="font:700 ${n.length > 8 ? 76 : 110}px/.8 Teko;text-transform:uppercase">${n}</div><p style="color:#a1a1aa;font-size:17px;max-width:30ch">${t}</p><div style="display:flex;gap:10px;margin-top:24px">${[['Playing', Math.floor(rnd(8, 40))], ['Matches today', Math.floor(rnd(100, 900))]].map(([l, v]) => `<div class="win" style="padding:12px 16px;background:#141417"><div style="${LBL}">${l}</div><b style="font:700 40px/1 Teko">${v}</b></div>`).join('')}</div></div><div style="border-radius:16px;background:radial-gradient(#2a0a0e,#141417);display:grid;place-items:center"><img class="pix" src="${item(k)}" style="width:150px"></div></div>`, w.querySelector('.pn')));
  let cur = 0, auto = true; const show = i => { if (i === cur) return; pns.forEach((p, j) => j !== i && gsap.to(p, { opacity: 0, y: -16, duration: .3, overwrite: true })); gsap.fromTo(pns[i], { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: .5, ease: 'expo.out', overwrite: true }); gsap.to(pill, { xPercent: 100 * i, duration: .5, ease: 'expo.out' }); cur = i; };
  setInterval(() => auto && show((cur + 1) % 5), 2000);
  const tl = gsap.timeline({ onUpdate() { const p = this.progress(); auto = p < .3; if (!auto) show(Math.min(4, Math.floor((p - .3) / .7 * 5))); } }).fromTo(w, { rotationX: 25, y: 60, opacity: .4 }, { rotationX: 0, y: 0, opacity: 1, duration: .3, ease: 'none' }).to({}, { duration: .7 });
  gsap.set(S, { perspective: 1400 });
  pin(tl, caption(CAP.modes));
}};

C[42] = { topic: 'Modes', name: 'Mode Dial', run() {
  const R = 220, D = 520;
  const dial = $(`<div style="position:absolute;left:46%;top:50%;translate:-50% -50%;width:${D}px;height:${D}px;border-radius:50%;background:radial-gradient(#18181b,#0d0d0f);border:1px solid #ffffff24;box-shadow:0 40px 80px -30px #000"></div>`);
  for (let i = 0; i < 60; i++) $(`<i style="position:absolute;left:50%;top:10px;width:2px;height:${i % 12 ? 8 : 18}px;background:${i % 12 ? '#ffffff20' : '#fff'};transform-origin:1px ${D / 2 - 10}px;rotate:${i * 6}deg"></i>`, dial);
  MODES.forEach(([n, , k], i) => { const a = (-90 + i * 72) * Math.PI / 180; $(`<div style="position:absolute;left:${D / 2 + Math.cos(a) * (R - 40)}px;top:${D / 2 + Math.sin(a) * (R - 40)}px;translate:-50% -50%;text-align:center"><img class="pix" src="${item(k)}" style="width:40px"><div style="font:700 15px Inter">${n}</div></div>`, dial); });
  const knob = $(`<div style="position:absolute;left:50%;top:50%;width:200px;height:200px;translate:-50% -50%;border-radius:50%;background:conic-gradient(#27272a,#3f3f46,#27272a,#18181b,#27272a);border:2px solid #ffffff30"><i style="position:absolute;left:50%;top:10px;width:8px;height:56px;translate:-50% 0;border-radius:6px;background:#E3172B"></i></div>`, dial);
  const out = $(`<div style="position:absolute;right:6vw;top:50%;translate:0 -50%;text-align:right;width:360px"><div class="n" style="font:700 110px/.8 Teko;text-transform:uppercase">Ranked</div><p class="t" style="color:#a1a1aa;font-size:17px">${MODES[0][1]}</p></div>`);
  const setOut = i => { const [n, t] = MODES[i]; if (out.firstChild.textContent === n) return; out.firstChild.textContent = n; out.firstChild.style.fontSize = n.length > 8 ? '76px' : '110px'; out.querySelector('.t').textContent = t; gsap.fromTo(out, { opacity: 0, x: 20 }, { opacity: 1, x: 0, duration: .5, ease: 'expo.out' }); };
  let auto = true, idx = 0; setInterval(() => { if (!auto) return; idx = (idx + 1) % 5; gsap.to(knob, { rotation: idx * 72 + (idx === 0 ? 360 * Math.ceil(gsap.getProperty(knob, 'rotation') / 360) : 0), duration: .8, ease: 'back.out(2)', onComplete() { if (idx === 0) gsap.set(knob, { rotation: 0 }); } }); setOut(idx); }, 1800);
  const o = { a: 0 };
  const tl = gsap.timeline({ onUpdate() { auto = this.progress() < .05; } }).to(o, { a: 288, duration: 1, ease: 'none', onUpdate() { if (auto) return; const i = Math.round(o.a / 72); gsap.to(knob, { rotation: o.a, duration: .3, overwrite: true }); setOut(i); } });
  pin(tl, caption(CAP.modes));
}};

C[43] = { topic: 'Modes', name: 'Mode Strips', run() {
  const row = $(`<div style="position:absolute;right:5vw;top:50%;translate:0 -50%;width:900px;height:540px;display:flex;gap:10px"></div>`);
  const ps = MODES.map(([n, t, k], i) => $(`<div style="position:relative;flex:${i ? 1 : 5};border-radius:18px;overflow:hidden;background:${i % 2 ? '#141417' : 'linear-gradient(160deg,#2a0a0e,#0f0f11)'};border:1px solid #ffffff1f">
    <img class="pix" src="${item(k)}" style="position:absolute;right:30px;top:30px;width:120px;opacity:.9">
    <div class="v" style="position:absolute;left:50%;bottom:24px;translate:-50% 0;writing-mode:vertical-rl;rotate:180deg;font:700 40px/1 Teko;text-transform:uppercase;white-space:nowrap">${n}</div>
    <div class="h" style="position:absolute;left:28px;bottom:28px;width:380px"><div style="font:700 ${n.length > 8 ? 70 : 96}px/.8 Teko;text-transform:uppercase">${n}</div><p style="color:#d4d4d8;margin:8px 0 0">${t}</p></div></div>`, row));
  const open = i => ps.forEach((p, j) => { gsap.to(p, { flexGrow: j === i ? 5 : 1, duration: .7, ease: 'expo.inOut', overwrite: true }); gsap.to(p.querySelector('.h'), { opacity: j === i ? 1 : 0, duration: j === i ? .3 : .15, delay: j === i ? .3 : 0, overwrite: true }); gsap.to(p.querySelector('.v'), { opacity: j === i ? 0 : 1, duration: .3, overwrite: true }); p.style.borderColor = j === i ? '#E3172B' : '#ffffff1f'; });
  open(0); let cur = 0, auto = true; setInterval(() => auto && open(cur = (cur + 1) % 5), 2000);
  const tl = gsap.timeline({ onUpdate() { const p = this.progress(); auto = p < .2; if (!auto) { const i = Math.min(4, Math.floor((p - .2) / .8 * 5)); if (i !== cur) open(cur = i); } } }).fromTo(row, { y: 40 }, { y: 0, duration: .2, ease: 'none' }).to({}, { duration: .8 });
  pin(tl, caption(CAP.modes));
}};

C[44] = { topic: 'Modes', name: 'Floating Islands', run() {
  const st = $(`<div style="position:absolute;left:64%;top:50%;width:0;height:0"></div>`);
  const isl = MODES.map(([n, t, k], i) => { const x = (i - 2) * 190, y = (i % 2 ? 40 : -40);
    const e = $(`<div style="position:absolute;left:${x}px;top:${y}px;width:0;height:0"><div class="pl" style="position:absolute;left:-80px;top:-80px;width:160px;height:160px;transform:rotateX(60deg) rotateZ(45deg);border-radius:16px;background:${i === 0 ? '#E3172B' : '#1c1c20'};box-shadow:0 0 0 1px #ffffff24,10px 10px 0 #0a0a0b,20px 20px 0 #050506"></div><img class="pix" src="${item(k)}" style="position:absolute;left:-36px;top:-110px;width:72px"><div class="lb" style="position:absolute;left:50%;top:70px;translate:-50% 0;font:700 28px/1 Teko;text-transform:uppercase;white-space:nowrap;opacity:.35">${n}</div></div>`, st);
    gsap.to(e, { y: '-=14', duration: 1.6, yoyo: true, repeat: -1, ease: 'sine.inOut', delay: i * .3 }); return e; });
  const tl = gsap.timeline(); gsap.set(S, { perspective: 1400 });
  tl.fromTo(st, { scale: 1 }, { scale: 1.15, duration: 1, ease: 'none' }, 0);
  isl.forEach((e, i) => tl.to(e.querySelector('.pl'), { background: '#E3172B', duration: .1 }, i * .2).to(e.querySelector('img'), { y: -40, scale: 1.3, duration: .15 }, i * .2).to(e.querySelector('.lb'), { opacity: 1, duration: .1 }, i * .2));
  pin(tl, caption(CAP.modes));
}};

C[45] = { topic: 'Modes', name: 'Stacked Cards', run() {
  const box = $(`<div style="position:absolute;right:6vw;top:50%;translate:0 -50%;width:760px;height:460px"></div>`);
  const cs = MODES.map(([n, t, k], i) => $(`<div class="win" style="position:absolute;inset:0;padding:36px;display:grid;grid-template-columns:1fr 240px;gap:24px;align-items:center;transform-origin:50% 0;background:${i % 2 ? 'linear-gradient(160deg,#e3172b,#7d0a14)' : 'linear-gradient(160deg,#1c1c20,#0d0d0f)'}"><div><div style="font:700 14px Inter;color:#ffffffaa">0${i + 1} / 05</div><div style="font:700 120px/.8 Teko;text-transform:uppercase;margin-top:16px">${n}</div><p style="color:#ffffffcc;font-size:17px;max-width:28ch">${t}</p></div><div style="height:240px;border-radius:20px;background:#00000040;display:grid;place-items:center"><img class="pix ic" src="${item(k)}" style="width:140px"></div></div>`, box));
  cs.forEach(c => gsap.to(c.querySelector('.ic'), { rotation: 10, y: -10, duration: 1.4, yoyo: true, repeat: -1, ease: 'sine.inOut' }));
  gsap.set(cs, { filter: 'brightness(1)' }); gsap.set(cs.slice(1), { yPercent: 130 });
  const tl = gsap.timeline();
  cs.slice(1).forEach((c, i) => tl.to(c, { yPercent: 0, duration: 1, ease: 'none' }, i).to(cs.slice(0, i + 1), { scale: j => 1 - (i + 1 - j) * .05, y: j => -(i + 1 - j) * 22, filter: 'brightness(.55)', duration: 1, ease: 'none' }, i));
  pin(tl, caption(CAP.modes), 3400);
}};
