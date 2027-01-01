// Everything that decorates a profile. SVG frames are drawn around an avatar of radius 42 centred at 60,60.
const ring = (n, f) => Array.from({ length: n }, (_, i) => f(i, i / n * Math.PI * 2)).join('');
const petal = (x, y, r, c, s = 1) => `<path transform="translate(${x} ${y}) rotate(${r}) scale(${s})" d="M0-7C5-5 5 3 0 7-5 3-5-5 0-7Z" fill="${c}"/>`;
const P = (a, r) => [60 + Math.cos(a) * r, 60 + Math.sin(a) * r].map(x => +x.toFixed(1));
export const DECOS = {
  none: { name: 'None', price: 0 },
  orbit: { name: 'Orbit', price: 1.99, set: 'space', svg: `<g class="spin slow"><circle cx="60" cy="60" r="50" fill="none" stroke="#5a8bff" stroke-width="2.5" stroke-dasharray="70 18 6 18"/><circle cx="110" cy="60" r="6.5" fill="#ffc83d"/><circle cx="108" cy="58" r="2" fill="#fff3c9"/></g><g class="spin rev"><circle cx="60" cy="60" r="55" fill="none" stroke="#a9c2ff" stroke-width="1.2" stroke-dasharray="30 60"/><circle cx="60" cy="5" r="3.5" fill="#ff6b8b"/></g>` },
  halo: { name: 'Halo', price: 1.99, set: 'space', svg: `<g class="bob"><ellipse cx="60" cy="12" rx="30" ry="8" fill="none" stroke="#b07a00" stroke-width="5"/><ellipse cx="60" cy="11" rx="30" ry="8" fill="none" stroke="#ffd34d" stroke-width="4"/><path d="M36 7a30 8 0 0 1 16-3.500" stroke="#fff6d6" stroke-width="2" fill="none" stroke-linecap="round"/></g>` },
  bolt: { name: 'Live wire', price: 2.99, set: 'arcade', svg: `<g class="flick"><path d="M60 12 48 16 54 20 36 27 42 32 24 42 30 46 14 60 22 64 15 78" fill="none" stroke="#37d6ff" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/><path d="M60 108 72 104 66 100 84 93 78 88 96 78 90 74 106 60 98 56 105 42" fill="none" stroke="#37d6ff" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/></g><path d="M88 4 74 24h10l-5 16 18-22H86Z" fill="#ffe14d" stroke="#1b1c22" stroke-width="2.500" stroke-linejoin="round"/>` },
  pixel: { name: 'High score', price: 2.99, set: 'arcade', svg: `<g class="spin step">${ring(20, (i, a) => { const [x, y] = P(a, 52); return `<rect x="${x - 4}" y="${y - 4}" width="8" height="8" fill="${['#ff4d6d', '#ffd23f', '#3ddc97', '#4d9dff'][i % 4]}"/>`; })}</g>` },
  crown: { name: 'Champion', price: 4.99, set: 'arcade', svg: `<g class="bob"><path d="M32 24 28-1 45 11 60-6 75 11 92-1 88 24Z" fill="#ffc83d" stroke="#9a6400" stroke-width="2.500" stroke-linejoin="round"/><path d="M33 18h54" stroke="#9a6400" stroke-width="2"/><circle cx="60" cy="10" r="4" fill="#ff3d5a"/><circle cx="44" cy="14" r="2.500" fill="#fff3c9"/><circle cx="76" cy="14" r="2.500" fill="#fff3c9"/></g>` },
  petals: { name: 'Blossom', price: 2.99, set: 'garden', svg: `<circle cx="60" cy="60" r="48" fill="none" stroke="#7a5236" stroke-width="3" stroke-dasharray="120 24"/><g class="sway">${[[24, 24], [98, 88], [14, 74], [84, 14]].map(([x, y], k) => ring(5, (i, a) => petal(+(x + Math.cos(a) * 7).toFixed(1), +(y + Math.sin(a) * 7).toFixed(1), i * 72 + 90, k % 2 ? '#ff8fb5' : '#ffb7d0', 1)) + `<circle cx="${x}" cy="${y}" r="3" fill="#ffd34d"/>`).join('')}</g>` },
  leaves: { name: 'Laurel', price: 1.99, set: 'garden', svg: `${[0, 1].map(s => ring(9, (i) => { const a = Math.PI / 2 + (s ? 1 : -1) * (.25 + i * .27), [x, y] = P(a, 50); return petal(x, y, a * 57.3 + (s ? 30 : 150), i % 2 ? '#2f9e5f' : '#54c47c', 1.15); })).join('')}` },
  ears: { name: 'Bun ears', price: 1.99, set: 'garden', svg: `<g class="bob"><path d="M30 24C18-4 26-14 36-8c8 5 12 16 12 24Z" fill="#fff" stroke="#d9c4cf" stroke-width="2"/><path d="M34 16c-6-14-4-19 0-17 4 3 7 10 8 15Z" fill="#ffb0c8"/><path d="M90 24c12-28 4-38-6-32-8 5-12 16-12 24Z" fill="#fff" stroke="#d9c4cf" stroke-width="2"/><path d="M86 16c6-14 4-19 0-17-4 3-7 10-8 15Z" fill="#ffb0c8"/></g>` },
  ice: { name: 'Ice crown', price: 4.99, set: 'winter', svg: `<g stroke="#eafaff" stroke-width="1.500" stroke-linejoin="round">${[-64, -40, -18, 0, 18, 40, 64].map((d, i) => { const h = [13, 19, 24, 30, 24, 19, 13][i]; return `<path transform="rotate(${d} 60 60)" d="M53 17 60 ${17 - h} 67 17 60 21Z" fill="${i % 2 ? '#8fdcff' : '#4fb9f5'}"/><path transform="rotate(${d} 60 60)" d="M60 ${17 - h} 60 21 67 17Z" fill="#c9f1ff" stroke="none"/>`; }).join('')}</g>` },
  lights: { name: 'String lights', price: 2.99, set: 'winter', svg: `<circle cx="60" cy="60" r="48" fill="none" stroke="#2e5d46" stroke-width="2.500"/>${ring(14, (i, a) => { const [x, y] = P(a, 51); return `<circle class="tw" style="animation-delay:${-i * .31}s" cx="${x}" cy="${y}" r="4.600" fill="${['#ff4d5e', '#ffd23f', '#3ddc97', '#4d9dff'][i % 4]}"/>`; })}` },
};
export const PLATES = {
  none: { name: 'None', price: 0 },
  aurora: { name: 'Aurora', price: 1.99, set: 'space', css: 'background:radial-gradient(60% 160% at 100% 0,#22d3aacc,transparent),radial-gradient(70% 180% at 70% 120%,#4f6bffcc,transparent)' },
  carbon: { name: 'Carbon', price: 1.99, set: 'arcade', css: 'background:linear-gradient(90deg,transparent 20%,#0007),repeating-linear-gradient(45deg,#8883 0 4px,transparent 4px 8px)' },
  sunset: { name: 'Sunset', price: 1.99, set: 'space', css: 'background:linear-gradient(90deg,transparent 15%,#ff7a4dcc 70%,#ffc24dcc)' },
  meadow: { name: 'Meadow', price: 1.99, set: 'garden', css: 'background:linear-gradient(90deg,transparent 15%,#3fb56fbb 75%,#b9e86acc)' },
  frost: { name: 'Frost', price: 1.99, set: 'winter', css: 'background:linear-gradient(90deg,transparent 15%,#62c2f5bb 75%,#d8f4ffcc)' },
};
export const EFFECTS = {
  none: { name: 'None', price: 0 },
  sparkles: { name: 'Sparkles', price: 2.99, set: 'space' }, bubbles: { name: 'Bubbles', price: 1.99, set: 'space' },
  petals: { name: 'Falling petals', price: 2.99, set: 'garden' }, lights: { name: 'Fairy lights', price: 2.99, set: 'winter' }, confetti: { name: 'Confetti', price: 1.99, set: 'arcade' },
};
const css = (name, v, x = {}) => ({ name, price: 0, css: 'background:' + v, ...x });
export const BANNERS = {
  sky: css('Sky', 'linear-gradient(180deg,#4aa3ff,#bfe3ff)'), dusk: css('Dusk', 'linear-gradient(180deg,#3b2f78,#ff9a73)'), field: css('Field', 'linear-gradient(180deg,#2fa873,#c6f08a)'), rose: css('Rose', 'linear-gradient(180deg,#ff6f9c,#ffd3c2)'),
  coral: { name: 'Coral', price: 0, css: 'background:#ff6a4d' }, ink: { name: 'Ink', price: 0, css: 'background:#1d2130' }, lemon: { name: 'Lemon', price: 0, css: 'background:#ffd23f' },
  tide: { name: 'Moving tide', price: 1.99, set: 'space', css: 'background:linear-gradient(120deg,#0b5cff,#19c2c9,#b8f5d8,#0b5cff);background-size:300% 100%', cls: 'flow' },
  ember: { name: 'Slow ember', price: 1.99, set: 'winter', css: 'background:linear-gradient(120deg,#3a1230,#ff5a3c,#ffc24d,#3a1230);background-size:300% 100%', cls: 'flow' },
};
export const THEMES = {
  default: { name: 'System', price: 0 },
  berry: { name: 'Berry', price: 0, v: ['#4a1030', '#63193f', '#ffeaf2', '#ff7fb0'] }, midnight: { name: 'Midnight', price: 0, v: ['#0b1330', '#16214a', '#e9eeff', '#6f9bff'] },
  ember: { name: 'Ember', price: 0, v: ['#3b1a12', '#55281b', '#fff0e6', '#ff9c5b'] }, moss: { name: 'Moss', price: 0, v: ['#12291f', '#1d3c2e', '#eafaf0', '#6fd99c'] },
  paper: { name: 'Paper', price: 0, v: ['#fff7e8', '#fffdf8', '#2b2218', '#d9652b'] }, sky: { name: 'Clear sky', price: 0, v: ['#dff0ff', '#ffffff', '#0d2440', '#1673e6'] },
};
export const FONTS = {
  clean: { name: 'Clean', price: 0, css: '' }, round: { name: 'Round', price: 0, css: "font-family:Fredoka;font-weight:600" }, serif: { name: 'Serif', price: 0, css: "font-family:'DM Serif Display';font-weight:400" },
  pixel: { name: 'Pixel', price: 0, css: "font-family:'Pixelify Sans';font-weight:600" }, sign: { name: 'Sign', price: 0, css: "font-family:Bungee;font-weight:400;font-size:.9em" },
};
export const SETS = {
  winter: { name: 'Winter lights', about: 'Ice, string lights and a slow ember.', c: '#173a5e' },
  arcade: { name: 'Arcade', about: 'For people who check the leaderboard.', c: '#3a1456' },
  garden: { name: 'Garden', about: 'Petals, leaves, one pair of ears.', c: '#12503c' },
  space: { name: 'Orbit', about: 'Things that go round.', c: '#101d4a' },
};
export const KINDS = { deco: ['Avatar frame', DECOS], plate: ['Nameplate', PLATES], effect: ['Profile effect', EFFECTS], banner: ['Banner', BANNERS] };
export const catalog = () => Object.entries(KINDS).flatMap(([kind, [label, all]]) => Object.entries(all).filter(([, x]) => x.price).map(([id, x]) => ({ kind, id, label, key: kind + ':' + id, ...x })));

/** Profile effect drawn on a canvas that covers the card. Stops itself when removed. */
export function runEffect(cv, type, still) {
  const g = cv.getContext('2d'); let W, H, last = 0; const R = Math.random;
  const fit = () => { const d = Math.min(devicePixelRatio || 1, 2); W = cv.clientWidth; H = cv.clientHeight; cv.width = W * d; cv.height = H * d; g.setTransform(d, 0, 0, d, 0, 0); }; fit();
  const N = { sparkles: 26, bubbles: 18, petals: 20, lights: 22, confetti: 34 }[type] || 0; if (!N) return;
  const C = { petals: ['#ffb7d0', '#ff8fb5', '#ffd9e6'], confetti: ['#ff4d6d', '#ffd23f', '#3ddc97', '#4d9dff'], lights: ['#ffd97a', '#ffb6c9', '#a7e3ff', '#c9ffb0'] }[type] || ['#fff'];
  const A = Array.from({ length: N }, (_, i) => ({ x: R(), y: R(), r: R(), v: .5 + R(), p: R() * 7, c: C[i % C.length] }));
  const draw = t => {
    if (cv.clientWidth !== W || cv.clientHeight !== H) fit(); g.clearRect(0, 0, W, H);
    if (type === 'lights') { g.strokeStyle = '#0006'; g.lineWidth = 1.5; for (let row = 0; row < 2; row++) { g.beginPath(); for (let x = 0; x <= W; x += 6) { const y = 16 + row * 26 + Math.abs(Math.sin(x / W * Math.PI * (2 + row))) * 26; x ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); } A.forEach((a, i) => { const row = i % 2, x = (Math.floor(i / 2) + .5) / (N / 2) * W, y = 20 + row * 26 + Math.abs(Math.sin(x / W * Math.PI * (2 + row))) * 26, k = .55 + .45 * Math.sin(t * 2 + a.p); g.globalAlpha = k * .35; g.fillStyle = a.c; g.beginPath(); g.arc(x, y, 11, 0, 7); g.fill(); g.globalAlpha = k; g.beginPath(); g.arc(x, y, 4, 0, 7); g.fill(); }); g.globalAlpha = 1; return; }
    for (const a of A) {
      if (type === 'sparkles') { const k = Math.max(0, Math.sin(t * 1.6 * a.v + a.p)), s = (4 + a.r * 9) * k, x = a.x * W, y = a.y * H; g.globalAlpha = k; g.fillStyle = '#fff'; g.beginPath(); g.moveTo(x, y - s); g.quadraticCurveTo(x, y, x + s, y); g.quadraticCurveTo(x, y, x, y + s); g.quadraticCurveTo(x, y, x - s, y); g.quadraticCurveTo(x, y, x, y - s); g.fill(); }
      if (type === 'bubbles') { const y = H - ((a.y * H + t * 26 * a.v) % (H + 60)) + 30, x = a.x * W + Math.sin(t + a.p) * 12, s = 5 + a.r * 15; g.globalAlpha = .75; g.strokeStyle = '#fff'; g.lineWidth = 1.5; g.beginPath(); g.arc(x, y, s, 0, 7); g.stroke(); g.globalAlpha = .12; g.fillStyle = '#fff'; g.fill(); g.globalAlpha = .9; g.beginPath(); g.arc(x - s * .35, y - s * .35, s * .16, 0, 7); g.fill(); }
      if (type === 'petals' || type === 'confetti') { const y = ((a.y * H + t * 34 * a.v) % (H + 40)) - 20, x = a.x * W + Math.sin(t * .9 + a.p) * 26; g.save(); g.translate(x, y); g.rotate(t * a.v + a.p); g.scale(1, Math.cos(t * 1.7 * a.v + a.p)); g.globalAlpha = .95; g.fillStyle = a.c; g.beginPath(); if (type === 'petals') { g.moveTo(0, -8); g.bezierCurveTo(7, -5, 6, 5, 0, 8); g.bezierCurveTo(-6, 5, -7, -5, 0, -8); } else g.rect(-3.5, -6, 7, 12); g.fill(); g.restore(); }
    } g.globalAlpha = 1;
  };
  if (still) return draw(2);
  (function f(n) { if (last && !cv.isConnected) return; last = n || 0; if (cv.isConnected && cv.offsetParent) draw((n || 0) / 1000); requestAnimationFrame(f); })();
}

const cube = (top, l, r, ink, sk = '') => `<g ${sk}><path d="M60 24 90 41 60 58 30 41Z" fill="${top}"/><path d="M30 41 60 58V94L30 77Z" fill="${l}"/><path d="M90 41 60 58V94L90 77Z" fill="${r}"/></g><g fill="${ink}" font-family="Figtree,sans-serif" font-weight="900" font-size="27" text-anchor="middle"><text transform="matrix(1 .567 0 1 45 77)">R</text><text transform="matrix(1 -.567 0 1 75 77)">B</text></g><path d="M52 36.500 70 41 56 46.500Z" fill="${ink}"/>`;
export const ICONS = {
  glass: { name: 'Classic', bg: ['#5b94ff', '#1f55ee'], body: cube('#ffffff', '#e3ecff', '#b9ceff', '#1d4fe0') },
  neon: { name: 'Dark', bg: ['#23252e', '#0b0c10'], body: cube('#3b3f4d', '#2a2d38', '#1d2028', '#ffffff', 'stroke="#7fb0ff" stroke-width="1.500" stroke-linejoin="round"') },
  gold: { name: 'Gold', bg: ['#3a2c10', '#171004'], body: cube('#ffe6a1', '#f4c04a', '#c98f1e', '#3a2605'), plan: 'plus' },
  ice: { name: 'Ice', bg: ['#ffffff', '#cfe9fa'], body: cube('#d8f3ff', '#7fcdf5', '#3c9fdd', '#ffffff') },
};
export const logo = (k = 'glass', s = 64, square) => { const i = ICONS[k] || ICONS.glass, id = 'lg' + k; return `<svg class="logo" width="${s}" height="${s}" viewBox="0 0 120 120" role="img" aria-label="RB App"><defs><linearGradient id="${id}" x2="0" y2="1"><stop stop-color="${i.bg[0]}"/><stop offset="1" stop-color="${i.bg[1]}"/></linearGradient></defs><rect width="120" height="120" rx="${square ? 0 : 29}" fill="url(#${id})"/>${square ? '' : '<rect x="1" y="1" width="118" height="118" rx="28" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2"/>'}${i.body}</svg>`; };
