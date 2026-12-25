import * as THREE from 'three';
import { feature } from 'topojson-client';
import { makeFilm } from '../../engine/engine.js';
import { rig, ease, clamp, lerp, ramp, rng } from '../../engine/rig.js';
import * as P from '../../engine/props.js';
import { S, DURATION } from './timeline.js';
const { FONT, RED, canvas, texture, layer, card, text, words, stroke } = P;
const scene = (...o) => { const s = new THREE.Scene(); s.add(...o); return s; };

// Every word a person may want to change. '*' in front of a word makes it red.
export const WORDS = {
  headline: 'NOBODY NOTICED', deck: 'It was in the photograph the whole time', hook: 'Every story starts with *one *detail',
  name: 'Example Creator', handle: '@example_creator', post: 'I never deleted anything.', verdict: 'GONE IN 7 MINUTES', tag: 'FICTIONAL EXAMPLE',
  date: '6 JUNE 1944', big: '156,000 TROOPS', small: 'BY SEA AND AIR, IN ONE DAY', closing: "What's the *story?",
};
let T = WORDS;

/* 1. COLD OPEN: a front page, one overlooked figure ------------------------ */
function open() {
  const street = canvas(1500, 960, (g, w, h) => {
    const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#8d8d8d'); q.addColorStop(.55, '#dcdcdc'); q.addColorStop(1, '#555'); g.fillStyle = q; g.fillRect(0, 0, w, h);
    const r = rng(8);
    for (let i = 0; i < 9; i++) for (const side of [0, 1]) { const d = i / 9, bw = 260 * (1 - d * .8), x = side ? w - d * 640 - bw * .7 : d * 640 - bw * .3, y = d * 330 - 40; const c = 45 + d * 130; g.fillStyle = `rgb(${c},${c},${c})`; g.fillRect(x, y, bw, h * .78 - y * .8); g.fillStyle = `rgba(235,235,235,${.5 - d * .4})`; for (let a = 0; a < 5; a++) for (let b = 0; b < 9; b++) if (r() < .5) g.fillRect(x + 14 + a * bw / 5.4, y + 20 + b * 58 * (1 - d * .6), bw / 9, 26 * (1 - d * .6)); }
    for (let i = 0; i < 26; i++) { const x = r() * w; if (Math.abs(x - 860) < 150) continue; const s = 190 + r() * 180; P.person(g, x, h - s * .55, s, { skin: `hsl(0,0%,${14 + r() * 16}%)`, rim: '#bbbbbb', fill: '#999999' }); }
    P.person(g, 860, 560, 360, { skin: '#050505', rim: '#c8c8c8', fill: '#888888', hood: true });
  });
  const ht = P.halftone(street, 8);
  const page = canvas(2400, 3120, (g, w, h) => {
    P.paper(g, w, h, 21, '#ddd2b8'); g.fillStyle = P.INK; g.textAlign = 'center';
    g.font = FONT.news(150); g.fillText('The Daily Story', w / 2, 230); g.fillRect(120, 285, w - 240, 5); g.fillRect(120, 296, w - 240, 2);
    g.font = FONT.news(38, 400); g.textAlign = 'left'; g.fillText('No. 14,206', 130, 348); g.textAlign = 'center'; g.fillText('MORNING EDITION', w / 2, 348); g.textAlign = 'right'; g.fillText('TWO PENCE', w - 130, 348); g.fillRect(120, 372, w - 240, 3);
    g.textAlign = 'center'; g.font = FONT.news(296); g.letterSpacing = '-6px'; g.fillText(T.headline, w / 2, 660, w - 250); g.letterSpacing = '0px';
    g.font = 'italic ' + FONT.news(76, 400); g.fillText(T.deck, w / 2, 790, w - 300);
    g.drawImage(ht, 450, 880); g.strokeStyle = P.INK; g.lineWidth = 3; g.strokeRect(450, 880, 1500, 960);
    P.columns(g, 130, 885, 280, 950, 1, 3, 25); P.columns(g, 1990, 885, 280, 950, 1, 4, 25); P.columns(g, 130, 1930, w - 260, 1100, 5, 5, 25);
    P.blotch(g, w, h, 6, 77, '#5a3a12', .22, .2);
  });
  const px = (x, y, z = 0) => [(x - 1200) / 240, (1560 - y) / 240, z], [fx, fy] = px(1310, 1440);
  const desk = layer(texture(P.wood()), 34, 34, { reach: 10, ambient: .1 }).at(0, 1, -.5);
  const news = card(page, 10, 13, { lift: .3, reach: 9, ambient: .16, key: [-4, 7, 8] });
  const ring = stroke(Array.from({ length: 40 }, (_, i) => { const a = 1.2 - i / 39 * 6.9, k = 1 + i * .0026; return [fx + Math.cos(a) * .92 * k, fy + .12 + Math.sin(a) * 1.02 * k, .02]; }), .075, { opt: { ambient: .5, reach: 16 } });
  const line = words(T.hook, { h: .40, maxW: 7, font: FONT.title(200, 800), color: '#fff', hot: '#ff3b3b', emissive: 1.25 }); line.position.set(.35, 3.05, 1.7);
  const bar = layer(canvas(8, 8, (g) => { const q = g.createLinearGradient(0, 0, 0, 8); q.addColorStop(0, '#0000'); q.addColorStop(.5, '#000d'); q.addColorStop(1, '#0000'); g.fillStyle = q; g.fillRect(0, 0, 8, 8); }), 16, 2.0).at(.35, 3.05, 1.5);
  bar.position.z = 1.5;
  const motes = P.dust(46, [[-6, 6], [-3, 7], [.6, 7]], 2, .045);
  const pen = card(canvas(1200, 90, (g) => { const q = g.createLinearGradient(0, 0, 0, 90); q.addColorStop(0, '#5a5a60'); q.addColorStop(.3, '#17171a'); q.addColorStop(1, '#000'); g.fillStyle = q; g.beginPath(); g.roundRect(0, 5, 1050, 80, 30); g.fill(); g.fillStyle = '#b08d45'; g.fillRect(690, 5, 18, 80); g.beginPath(); g.moveTo(1050, 20); g.lineTo(1195, 45); g.lineTo(1050, 70); g.fill(); }), 6, .45, { lift: .25 }).at(4.7, -1.4, .7, 0, 0, 1.05);
  return {
    look: 'archive', scene: P.stackByDepth((motes.update(0), scene(desk, news, ring, bar, line, motes, pen))), samples: 18,
    camera: rig({ pos: [-3.2, 1.2, 3.2], rot: [22, -14, -7], mm: 36, focus: 6.4, blur: .10 }, [
      { at: .3, to: 3.1, pose: { pos: [.1, 2.0, 9.2], rot: [5, 1, 1.2], mm: 29, focus: 7.6, blur: .11 } },
      { at: 4.1, to: 5.9, pose: { pos: [fx, fy + .12, 6.4], rot: [0, 0, 0], mm: 45, focus: 6.4, blur: .07 } },
      { at: 5.8, to: 7.9, pose: { pos: [fx, fy + .02, .9], focus: 1.0, blur: .02 }, ease: ease.in, settle: 0 }]),
    update(t) { line.play(t, 2.95, ease.out, .11, .6, 4.35); bar.set(.85 * ramp(t, 2.6, 3.1) * (1 - ramp(t, 4.3, 4.7))); ring.draw(ease.cam(ramp(t, 4.9, 5.45))); motes.update(t); },
  };
}

/* 2. EXPOSÉ: evidence wall --------------------------------------------------- */
const ui = { bg: '#1d212a', line: '#59627a', dim: '#a3acbd' };
function avatar(g, x, y, r) { g.save(); g.beginPath(); g.arc(x, y, r, 0, 7); g.clip(); const q = g.createLinearGradient(x - r, y - r, x + r, y + r); q.addColorStop(0, '#5d2a2f'); q.addColorStop(1, '#1a2f52'); g.fillStyle = q; g.fillRect(x - r, y - r, r * 2, r * 2); P.person(g, x, y + r * .15, r * 1.25, { skin: '#0b0c10' }); g.restore(); }
function expose() {
  const post = canvas(1800, 1150, (g, w, h) => {
    g.fillStyle = ui.bg; g.beginPath(); g.roundRect(0, 0, w, h, 60); g.fill(); g.strokeStyle = ui.line; g.lineWidth = 5; g.stroke(); avatar(g, 190, 190, 95);
    g.fillStyle = '#fff'; g.font = FONT.title(74, 800); g.fillText(T.name, 330, 180, 1300); g.fillStyle = ui.dim; g.font = FONT.title(56, 500); g.fillText(T.handle, 330, 256, 1300);
    g.fillStyle = '#fff'; g.font = FONT.title(104, 700); g.letterSpacing = '-2px'; g.fillText('For the record:', 110, 470); g.fillText(T.post, 110, 610, 1260); g.letterSpacing = '0px';
    g.fillStyle = ui.dim; g.font = FONT.title(60, 500); g.fillText('3:12 AM  ·  14 March', 110, 790); g.fillStyle = ui.line; g.fillRect(110, 850, w - 220, 4);
    g.fillStyle = '#fff'; g.font = FONT.title(60, 800); g.fillText('41.2K', 110, 985); g.fillText('9,877', 640, 985); g.fillText('2.1M', 1150, 985); g.fillStyle = ui.dim; g.font = FONT.title(60, 500); g.fillText('likes', 300, 985); g.fillText('replies', 830, 985); g.fillText('views', 1310, 985);
  });
  const gone = canvas(1800, 900, (g, w, h) => {
    g.fillStyle = ui.bg; g.beginPath(); g.roundRect(0, 0, w, h, 60); g.fill(); g.strokeStyle = '#4a1c20'; g.lineWidth = 6; g.stroke();
    g.fillStyle = '#1b1e24'; g.beginPath(); g.roundRect(110, 150, w - 220, 350, 30); g.fill(); g.fillStyle = '#c9ced8'; g.textAlign = 'center'; g.font = FONT.title(86, 700); g.fillText('This post was deleted', w / 2, 355);
    g.fillStyle = ui.dim; g.font = FONT.title(66, 500); g.fillText('Last seen online 3:19 AM', w / 2, 680);
  });
  const portrait = P.photo(1100, 1360, (g, w, h) => { const q = g.createRadialGradient(w * .55, h * .3, 0, w * .5, h * .4, w); q.addColorStop(0, '#a13a34'); q.addColorStop(.6, '#3c1416'); q.addColorStop(1, '#12080a'); g.fillStyle = q; g.fillRect(0, 0, w, h); });
  const note = (s, seed, c = '#e8d98a') => canvas(620, 520, (g, w, h) => { P.paper(g, w, h, seed, c); g.fillStyle = '#23201a'; g.font = FONT.hand(118); g.textAlign = 'center'; s.split('\n').forEach((l, i, a) => g.fillText(l, w / 2, h / 2 + 36 + (i - (a.length - 1) / 2) * 118)); });
  const clip = (seed) => canvas(1000, 720, (g, w, h) => { P.paper(g, w, h, seed, '#cfc7b6'); g.fillStyle = P.INK; g.font = FONT.news(92); P.wrap(g, seed % 2 ? 'Followers ask questions' : 'Sponsors go quiet', 60, 130, 880, 98); P.columns(g, 60, 350, 880, 320, 3, seed, 22); });
  const wall = layer(texture(P.felt(2048, 2048, 5, '#6a2529')), 48, 28, { reach: 15, ambient: .34, key: [1, 5, 9] }).at(1, 0, 0);
  const c1 = card(portrait, 4.4, 5.44, { lift: .12, key: [-5, 5, 7], reach: 10, power: .62 }).at(-7.2, .6, .2, 0, 0, .05);
  const c2 = card(post, 7.2, 4.6, { lift: .5, emissive: .62 }).at(.4, .5, .9, 0, 0, -.02);
  const c3 = card(gone, 6.4, 3.2, { lift: .4, emissive: .6 }).at(9, .9, .7, 0, 0, .025);
  const bits = [card(note('who is\nhe?', 31), 1.7, 1.42).at(-10.6, 2.2, .12, 0, 0, -.12), card(clip(41), 3.6, 2.6, { ambient: .3 }).at(-3.3, 4.4, .1, 0, 0, .09), card(clip(42), 3.8, 2.7, { ambient: .3 }).at(4.8, -3.7, .1, 0, 0, -.07), card(note('7 min\ngap!', 33, '#e9a2a0'), 1.8, 1.5, { key: [8, 5, 7] }).at(5.4, 3.5, .3, 0, 0, .1), card(clip(44), 3.4, 2.5).at(-4.4, -4, .1, 0, 0, -.1), card(clip(47), 3.6, 2.6, { key: [12, 5, 7] }).at(13.6, 3.6, .1, 0, 0, .12)];
  const near = [layer(note('??', 35), 2.2, 1.85, { ambient: .5 }).at(-3.4, -1.5, 5.4, 0, .3, .2), layer(clip(49), 3.2, 2.3, { ambient: .4, key: [5, 5, 10] }).at(5.1, 2.6, 5.2, 0, -.2, -.15)];
  const pin = (x, y, z) => { const m = new THREE.Mesh(new THREE.SphereGeometry(.13, 20, 14), new THREE.MeshLambertMaterial({ color: '#c8161f', emissive: '#4a0508' })); m.position.set(x, y, z + .1); return m; };
  const A = [-7.1, 3.1, .35], B = [.2, 2.65, 1.05], C = [9, 2.35, .85];
  const sag = (a, b) => [a, a.map((v, i) => (v + b[i]) / 2 - (i === 1 ? .45 : 0) + (i === 2 ? .15 : 0)), b];
  const s1 = stroke(sag(A, B), .055, { opt: { reach: 14, ambient: .4 } }), s2 = stroke(sag(B, C), .055, { opt: { reach: 14, ambient: .4, key: [5, 5, 7] } });
  // Highlighter: the same words again, dark on yellow, wiped in from the left.
  const hl = layer(canvas(1400, 170, (g, w, h) => { const r = rng(5); g.fillStyle = '#ffd52e'; g.beginPath(); g.moveTo(8, 14); for (let x = 0; x <= w; x += 70) g.lineTo(x, 8 + r() * 10); for (let x = w; x >= 0; x -= 70) g.lineTo(x, h - 8 - r() * 10); g.closePath(); g.fill(); g.fillStyle = '#14120c'; g.font = FONT.title(104, 700); g.letterSpacing = '-2px'; g.fillText(T.post, 40, 120, 1260); }), 5.6, .68, { emissive: .66 });
  const ring = stroke(Array.from({ length: 40 }, (_, i) => { const a = 2.6 - i / 39 * 6.8; return [-2.47 + Math.cos(a) * .80, -.20 + Math.sin(a) * (.33 + i * .001), 1.05]; }), .06, { color: '#ff2f3a', opt: { emissive: 1.4 } });
  c2.add(hl.at(-3.6 + .28 + 2.8, (575 - 575) / 250, .03));
  const cut = layer(canvas(1200, 1200, (g) => P.person(g, 600, 620, 820, { skin: '#17181d', rim: '#ff8468' })), 4.9, 4.9, { emissive: 1 }).at(-7.2, .45, .9);
  const red = text(T.verdict, { h: .62, maxW: 8.6, font: FONT.title(200, 900), color: '#ff3338', glow: '#ff0010', box: 'rgba(22,2,4,.93)', emissive: 1.3 });
  const halo = P.glowSprite(13, '#ff1a24', .16);
  const motes = P.dust(40, [[-11, 13], [-3, 5], [2, 9]], 5, .05, '#ffd9d0', .5);
  const sc = scene(wall, c1, ...bits, s1, s2, c2, ring, c3, cut, halo, red, motes, ...near, pin(...A), pin(...B), pin(...C), new THREE.HemisphereLight('#ffe8d8', '#201010', 2.4));
  red.position.z = 1.75; halo.position.z = 1.3; motes.update(0);
  const src = P.lensLabel(sc, T.tag || ' '); P.stackByDepth(sc);
  return {
    look: 'crime', scene: sc,
    camera: rig({ pos: [-7.7, .5, 10.5], rot: [0, 3, 0], mm: 24, focus: 10.2, blur: .11 }, [
      { at: 7.2, to: 9.2, pose: { pos: [-7.3, .5, 9.0], rot: [0, -5, .8], mm: 28, focus: 8.2 } },
      { at: 9.0, to: 10.9, pose: { pos: [-.6, .35, 9.7], rot: [1, -4, -1.5], mm: 27, focus: 8.8 } },
      { at: 10.8, to: 12.6, pose: { pos: [-1.0, .25, 8.4], rot: [0, -1, -1], mm: 32, focus: 7.4, blur: .10 } },
      { at: 12.5, to: 14.4, pose: { pos: [9.0, .4, 10.2], rot: [0, 3, 1.5], mm: 30, focus: 9.4 } },
      { at: 14.7, to: 17.9, pose: { pos: [9.0, .1, 8.7], rot: [0, 0, 0], focus: 7.0 }, ease: ease.soft }]),
    update(t, sub, k) {
      s1.draw(ease.cam(ramp(t, 9.0, 10.5))); s2.draw(ease.cam(ramp(t, 12.4, 14)));
      hl.clip(-1, -1, ease.cam(ramp(t, 10.9, 11.7)), 2); hl.visible = t > 10.9; ring.draw(ease.cam(ramp(t, 11.9, 12.4)));
      cut.position.x = lerp(-7.3, -7.1, ramp(t, 7, 11));
      const u = ease.out(ramp(t, 14.85, 15.35)); red.at(9, -1.35 - (1 - u) * .3, 1.75 + (1 - u) * 1.8).set(clamp(u * 1.5)); halo.at(9, -1.3, 1.3).set(u * (.8 + .2 * Math.sin(t * 7)));
      const gl = t > 14.3 && t < 14.6 ? Math.sin(t * 190) * .12 : 0; c3.position.x = 9 + gl; c3.set(t < 14.3 ? .22 : 1);
      motes.update(t); src.stick(k, ease.out(ramp(t, 8.1, 8.8)));
    },
  };
}

/* 3. GAMING: a block world at golden hour ------------------------------------ */
function game(studio) {
  const N = 96, r = rng(12), sn = (x, z) => Math.sin(x * .11 + 1) * Math.cos(z * .09) * 3.2 + Math.sin(x * .23 + z * .17) * 1.4 + Math.sin(z * .31 - x * .05) * .8;
  const H = (x, z) => { const cx = x - 48, cz = z - 44, flat = Math.exp(-(cx * cx + cz * cz) / 160), far = Math.max(0, 30 - z) * .42; return Math.max(1, Math.round(lerp(6 + sn(x, z) + far, 7, flat) - Math.max(0, 5 - Math.abs(x - 64 + Math.sin(z * .15) * 4)) * 1.2 * (z > 26 ? 1 : .2))); };
  const V = new Map(), key = (x, y, z) => x + y * 256 + z * 65536, put = (x, y, z, c) => V.set(key(x, y, z), c), has = (x, y, z) => V.has(key(x, y, z));
  const C = { grass: '#6da043', dirt: '#7a5636', stone: '#7c7c80', sand: '#d8c88e', log: '#5b4028', leaf: '#3f7a2c', plank: '#a8814c', roof: '#7a3a2c', glass: '#ffbd55', cobble: '#6e6e70', path: '#a58a58', flower: '#e03c3c', flower2: '#f2d23c' };
  for (let x = 0; x < N; x++) for (let z = 0; z < N; z++) { const h = H(x, z); for (let y = Math.max(0, h - 5); y <= h; y++) put(x, y, z, y === h ? (h <= 4 ? 'sand' : h > 15 ? 'stone' : 'grass') : y > h - 3 ? 'dirt' : 'stone'); }
  const tree = (x, z, k = 5) => { const b = H(x, z) + 1; if (b < 6) return; for (let y = 0; y < k; y++) put(x, b + y, z, 'log'); for (let dy = -2; dy <= 1; dy++) for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) { const lim = dy >= 0 ? 1 : 2; if (Math.abs(i) > lim || Math.abs(j) > lim || (Math.abs(i) === lim && Math.abs(j) === lim && r() < .6)) continue; if (!has(x + i, b + k + dy, z + j)) put(x + i, b + k + dy, z + j, 'leaf'); } };
  for (let i = 0; i < 90; i++) { const x = 4 + r() * 88 | 0, z = 4 + r() * 72 | 0; if (Math.hypot(x - 48, z - 44) < 11 || (Math.abs(x - 49) < 9 && z > 44)) continue; tree(x, z, 4 + r() * 3 | 0); }
  tree(39, 52, 5); tree(59, 49, 6);
  const hx = 43, hz = 39, g0 = 8; // house
  for (let x = 0; x < 10; x++) for (let z = 0; z < 7; z++) { for (let y = 0; y < 8; y++) V.delete(key(hx + x, g0 + y, hz + z)); put(hx + x, g0 - 1, hz + z, 'plank'); for (let y = 0; y < 4; y++) { const e = x === 0 || x === 9 || z === 0 || z === 6; if (!e) continue; const corner = (x === 0 || x === 9) && (z === 0 || z === 6), win = y >= 1 && y <= 2 && z === 6 && (x === 2 || x === 7 || x === 3 || x === 6), door = z === 6 && (x === 4 || x === 5) && y < 3; if (door) { if (x === 4 || y === 2) put(hx + x, g0 + y, hz + z, y === 2 ? 'plank' : 'log'); else put(hx + x, g0 + y, hz + z, 'log'); } else put(hx + x, g0 + y, hz + z, corner ? 'log' : win ? 'glass' : y === 0 ? 'cobble' : 'plank'); } }
  for (let k = 0; k < 5; k++) for (let x = -1; x < 11; x++) for (const z of [-1 + k, 7 - k]) { put(hx + x, g0 + 4 + k - (k ? 0 : 0), hz + z, 'roof'); if (x === 0 || x === 9) for (let zz = k; zz < 7 - k; zz++) put(hx + x, g0 + 4 + k, hz + zz, 'plank'); }
  for (let y = 4; y < 11; y++) put(hx + 8, g0 + y, hz + 2, 'cobble');
  for (let z = hz + 7; z < 80; z++) for (const x of [47, 48]) { const h = H(x, z); put(x, h, z, 'path'); }
  const pos = [], nor = [], col = [], uv = [], idx = [], gp = [], gi = []; const cc = new THREE.Color();
  const F = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
  for (const [k, name] of V) { const x = k & 255, y = (k >> 8) & 255, z = k >> 16, glass = name === 'glass';
    for (const n of F) { const [nx, ny, nz] = n; if (has(x + nx, y + ny, z + nz) || (y === 0 && ny < 0)) continue;
      const a = nx ? [0, 1, 0] : [1, 0, 0], b = [ny * a[2] - nz * a[1], nz * a[0] - nx * a[2], nx * a[1] - ny * a[0]], P0 = glass ? gp : pos, I0 = glass ? gi : idx, i0 = P0.length / 3, ao = [];
      for (const [u, v] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { const su = u * 2 - 1, sv = v * 2 - 1; P0.push(x + .5 + nx * .5 + a[0] * su * .5 + b[0] * sv * .5, y + .5 + ny * .5 + a[1] * su * .5 + b[1] * sv * .5, z + .5 + nz * .5 + a[2] * su * .5 + b[2] * sv * .5);
        if (glass) continue;
        const q = (i, j) => has(x + nx + a[0] * i + b[0] * j, y + ny + a[1] * i + b[1] * j, z + nz + a[2] * i + b[2] * j) ? 1 : 0, s1 = q(su, 0), s2 = q(0, sv), o = 1 - (s1 && s2 ? 3 : s1 + s2 + q(su, sv)) * .2; ao.push(o);
        cc.set(name === 'grass' && !ny ? C.dirt : C[name]); const j = .92 + ((x * 73 + y * 31 + z * 57) % 17) / 100; col.push(cc.r * o * j, cc.g * o * j, cc.b * o * j); nor.push(nx, ny, nz); uv.push(u, v); }
      I0.push(...(ao[0] + ao[2] > ao[1] + ao[3] || glass ? [i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3] : [i0 + 1, i0 + 2, i0 + 3, i0 + 1, i0 + 3, i0])); } }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx);
  const px = new THREE.CanvasTexture(canvas(16, 16, (g) => { const q = rng(3); for (let i = 0; i < 256; i++) { const v = 175 + q() * 80 | 0; g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(i % 16, i >> 4, 1, 1); } })); px.colorSpace = THREE.SRGBColorSpace; px.magFilter = THREE.NearestFilter;
  const land = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: px, vertexColors: true, side: THREE.DoubleSide })); land.castShadow = land.receiveShadow = true;
  const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(gp, 3)); gg.setIndex(gi);
  const windows = new THREE.Mesh(gg, new THREE.MeshBasicMaterial({ color: new THREE.Color(1.7, .85, .26), side: THREE.DoubleSide }));
  const water = new THREE.Mesh(new THREE.PlaneGeometry(N, N), new THREE.MeshLambertMaterial({ color: '#3a6f9a', transparent: true, opacity: .82, emissive: '#5a2f1c', emissiveIntensity: .5 })); water.rotation.x = -Math.PI / 2; water.position.set(48, 4.75, 48);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(300, 32, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, vertexShader: 'varying vec3 p; void main(){p=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 p; void main(){ vec3 d=normalize(p); float h=max(d.y,0.); vec3 c=mix(vec3(1.0,.42,.14),vec3(.42,.22,.34),smoothstep(0.,.20,h)); c=mix(c,vec3(.045,.075,.20),smoothstep(.12,.62,h)); float s=max(dot(d,normalize(vec3(-.42,.16,-1.))),0.); c+=vec3(1.1,.55,.2)*pow(s,14.)*.7+vec3(6.,3.6,1.7)*smoothstep(.9985,.9992,s); gl_FragColor=vec4(c*vec3(.70,.60,.66),1.);} ' }));
  const sun = new THREE.DirectionalLight('#ffb070', 5.2); sun.position.set(48 - 38, 7 + 26, 44 - 46); sun.target.position.set(48, 6, 48); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -50, right: 50, top: 40, bottom: -40, near: 1, far: 170 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .06;
  const front = new THREE.DirectionalLight('#9fb0ff', 1.5); front.position.set(80, 40, 120); front.target.position.set(48, 6, 44);
  const lamp = new THREE.PointLight('#ff9a3c', 42, 16, 1.8); lamp.position.set(48.5, 10, 48);
  const clouds = new THREE.Group(); for (let i = 0; i < 16; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(8 + r() * 16, 1.6, 5 + r() * 9), new THREE.MeshBasicMaterial({ color: new THREE.Color(.95, .5, .42), transparent: true, opacity: .55, fog: false })); m.position.set(-70 + r() * 230, 46 + r() * 8, -110 + r() * 90); clouds.add(m); }
  const flowers = new THREE.Group(); for (let i = 0; i < 150; i++) { const x = 40 + r() * 17 | 0, z = 50 + r() * 27 | 0; if (x === 47 || x === 48) continue; const h = H(x, z) + 1; const red = r() < .5; for (const [y, s, c] of [[.2, .09, '#3e7a2a'], [.5, .3, red ? '#e23a34' : '#f4cf3a']]) { const m = new THREE.Mesh(new THREE.BoxGeometry(s, y === .2 ? .45 : s, s), new THREE.MeshLambertMaterial({ color: c, emissive: c, emissiveIntensity: .12 })); m.position.set(x + .5, h + y, z + .5); m.castShadow = true; flowers.add(m); } }
  // Big number standing in the world, behind the trees
  const nc = canvas(2600, 420), nt = texture(nc), num = layer(nt, 41.6, 6.72, { emissive: 1.15 }).at(48.5, 26.6, 24);
  const drawNum = (v) => { const g = nc.getContext('2d'); g.clearRect(0, 0, 2600, 420); g.font = FONT.title(370, 900); g.fontKerning = 'none'; g.letterSpacing = '-8px'; g.fillStyle = '#fff'; const s = v.toLocaleString('en-US'); const full = [...'350,000,000'], f = s.padStart(11, ' '); const W = (c) => (c === ',' ? 105 : 252); let x = (2600 - full.reduce((a, c) => a + W(c), 0)) / 2; g.textAlign = 'center'; [...f].forEach((c, i) => { const w = W(full[i]); if (c !== ' ') g.fillText(c, x + w / 2, 345); x += w; }); nt.needsUpdate = true; };
  const sub = text('COPIES SOLD', { h: 2.0, font: FONT.title(200, 700), track: .28, color: '#ffe3bf', emissive: 1.1 }).at(48.5, 22.6, 24);
  const motes = P.dust(60, [[40, 57], [8, 15], [50, 72]], 9, .11, '#ffd79a', .8);
  const sc = scene(sky, clouds, land, windows, water, flowers, num, sub, motes, sun, sun.target, front, front.target, lamp, new THREE.HemisphereLight('#a99ad8', '#7a4a2a', 1.25)); sc.fog = new THREE.Fog('#c96a3c', 48, 150);
  const src = P.lensLabel(sc, 'MINECRAFT  /  GUINNESS WORLD RECORDS, 2025');
  let first = true;
  return {
    look: 'game', scene: sc, samples: 16,
    camera: rig({ pos: [45.4, 8.95, 74], rot: [3, 2, 0], mm: 32, focus: 6, blur: .16 }, [
      { at: 17.0, to: 20.2, pose: { pos: [48.6, 10.3, 66], rot: [4, 1, 0], mm: 35, focus: 20, blur: .20 } },
      { at: 19.6, to: 22.4, pose: { pos: [49.4, 16.5, 73], rot: [3, 0, 0], mm: 35, focus: 32, blur: .22 } },
      { at: 22.6, to: 26.4, pose: { pos: [49, 17.5, 69], rot: [3.4, 0, 0], focus: 30 }, ease: ease.soft }], { handheld: .02 }),
    update(t, i, k) {
      if (first) { studio.r.shadowMap.needsUpdate = true; first = false; }
      if (i === 0 && t > 19 && t < 26.5) { const u = ease.cam(ramp(t, 20.6, 22.5)); drawNum(u >= 1 ? 350000000 : Math.floor(u * 350000000)); }
      num.set(ramp(t, 20.4, 20.8)); num.position.y = 26.6 - (1 - ease.out(ramp(t, 20.4, 21.4))) * 5; sub.set(ramp(t, 22.3, 22.6)); clouds.position.x = t * .5; motes.update(t); src.stick(k, ease.out(ramp(t, 22.6, 23.3)));
    },
  };
}

/* 4. WORLD WAR: the map becomes the set --------------------------------------- */
function war(studio, data) {
  const W = 4096, HH = 3072, U = 102.4, lon0 = -5.0, k = 500, my = (la) => Math.log(Math.tan(Math.PI / 4 + la * Math.PI / 360)) * 180 / Math.PI, top = my(51.95);
  const px = (lo, la) => [(lo - lon0) * k, (top - my(la)) * k], geoP = (lo, la, y = .3) => { const [a, b] = px(lo, la); return [(a - W / 2) / U, y, (b - HH / 2) / U]; };
  const land = data.land.type === 'Topology' ? feature(data.land, data.land.objects.land) : data.land, path = new Path2D();
  for (const f of land.features || [land]) for (const poly of f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates) for (const ring of poly) { if (!ring.some(([lo, la]) => lo > -12 && lo < 10 && la > 45 && la < 56)) continue; ring.forEach(([lo, la], i) => { const [x, y] = px(lo, Math.min(la, 84)); i ? path.lineTo(x, y) : path.moveTo(x, y); }); path.closePath(); }
  const sea = canvas(W, HH, (g) => {
    P.paper(g, W, HH, 61, '#6f8288'); g.globalCompositeOperation = 'multiply'; g.globalAlpha = .5; g.fillStyle = '#5c7580'; g.fillRect(0, 0, W, HH); g.globalCompositeOperation = 'source-over';
    for (let i = 6; i > 0; i--) { g.globalAlpha = .10; g.strokeStyle = '#dfe6dc'; g.lineWidth = i * 34; g.lineJoin = 'round'; g.stroke(path); }
    g.globalAlpha = .35; g.strokeStyle = '#1e2c32'; g.lineWidth = 2; for (let lo = -5; lo < 4; lo += .5) { const [x] = px(lo, 50); g.beginPath(); g.moveTo(x, 0); g.lineTo(x, HH); g.stroke(); } for (let la = 48; la < 52; la += .5) { const [, y] = px(0, la); g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
    const r = rng(6); g.fillStyle = '#1c2a30'; g.font = FONT.news(26, 400); g.globalAlpha = .55; for (let i = 0; i < 420; i++) { const x = r() * W, y = r() * HH; g.fillText(String(8 + r() * 48 | 0), x, y); }
    g.globalAlpha = .75; g.font = 'italic ' + FONT.news(120, 400); g.letterSpacing = '34px'; g.save(); g.translate(...px(-2.45, 50.02)); g.rotate(-.06); g.fillText('English Channel', 0, 0); g.restore();
  });
  const ground = canvas(W, HH, (g) => {
    g.save(); g.clip(path); P.paper(g, W, HH, 71, '#d9c9a0'); g.globalAlpha = .55; g.strokeStyle = '#8a6d3c'; g.lineWidth = 46; g.filter = 'blur(14px)'; g.stroke(path); g.filter = 'none';
    g.globalAlpha = .2; g.strokeStyle = '#6a4f28'; g.lineWidth = 2.5; const r = rng(4); for (let i = 0; i < 60; i++) { let x = r() * W, y = r() * HH; g.beginPath(); g.moveTo(x, y); for (let j = 0; j < 9; j++) { x += (r() - .5) * 130; y += (r() - .5) * 130; g.lineTo(x, y); } g.stroke(); }
    g.restore(); g.save(); g.globalAlpha = .85; g.fillStyle = '#33260f'; g.font = FONT.news(150); g.letterSpacing = '40px'; g.fillText('ENGLAND', ...px(-2.9, 51.35)); g.fillText('FRANCE', ...px(-.55, 48.62)); g.letterSpacing = '4px';
    g.font = FONT.news(46, 400); for (const [n, lo, la] of [['Plymouth', -4.14, 50.37], ['Weymouth', -2.45, 50.61], ['Southampton', -1.40, 50.90], ['Portsmouth', -1.09, 50.80], ['Cherbourg', -1.62, 49.64], ['Caen', -.37, 49.18], ['Le Havre', .11, 49.49]]) { const [x, y] = px(lo, la); g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); g.textAlign = n === 'Southampton' || n === 'Weymouth' ? 'right' : 'left'; g.fillText(n, x + (g.textAlign === 'right' ? -18 : 18), y + ({ Cherbourg: 48, Portsmouth: -62 }[n] ?? -14)); } g.restore(); g.strokeStyle = '#3a2a12'; g.lineWidth = 4; g.stroke(path);
  });
  const shadowMap = canvas(W / 4, HH / 4, (g) => { g.scale(.25, .25); g.filter = 'blur(5px)'; g.fillStyle = '#000'; g.fill(path); });
  const lay = (c, y, o) => layer(c, 40, 30, { key: [2, 14, 12], reach: 24, ambient: .15, power: 1.0, ...o }).at(0, y, 0, -Math.PI / 2);
  const L = [lay(sea, 0), lay(shadowMap, .03, { opacity: .7 }), lay(ground, .16)]; L[1].position.x = .12; L[1].position.z = .16; L.forEach((m, i) => { m.renderOrder = i - 10; });
  const desk = layer(texture(P.wood(1024, 1024, 8)), 110, 110, { key: [2, 14, 12], reach: 26, ambient: .06 }).at(0, -.4, 0, -Math.PI / 2); desk.renderOrder = -20;
  const Z = [-.95, 50.32], beaches = [['UTAH', -1.17, 49.42], ['OMAHA', -.87, 49.37], ['GOLD', -.57, 49.345], ['JUNO', -.40, 49.335], ['SWORD', -.27, 49.30]];
  const opt = { emissive: .95 };
  const feed = [[-4.14, 50.33, -2.6, 50.05], [-2.45, 50.58, -1.8, 50.42], [-1.35, 50.75, -1.1, 50.6], [-.25, 50.80, -.5, 50.55]].map(([a, b, c, d]) => stroke([geoP(a, b, .24), geoP(c, d, .24), geoP(...Z, .24)], .13, { flat: true, dash: .34, color: '#b3202a', opt }));
  const run = beaches.map(([, lo, la], i) => stroke([geoP(...Z, .25), geoP(lerp(Z[0], lo, .5) + (i - 2) * .06, 49.85, .25), geoP(lo, la + .03, .25)], .17, { flat: true, color: RED, opt }));
  const flags = beaches.map(([n, lo, la], i) => { const g = new THREE.Group(), y = 1.1 + (i % 2 ? .75 : 0), t = text(n, { h: .34, font: FONT.title(200, 900), box: '#c01822', emissive: .95, pad: .4 }); const s = layer(canvas(4, 4, (c) => { c.fillStyle = '#e9e2d2'; c.fillRect(0, 0, 4, 4); }), .035, y, { emissive: .8 }).at(0, y / 2, 0); t.position.y = y; const sh = P.shadow(.9, .3, 1, .6).at(.25, .02, .1, -Math.PI / 2); g.add(sh, s, t); const p = geoP(lo, la - .01, .18); g.position.set(...p); return g; });
  const date = text(T.date, { h: 1.25, maxW: 8.8, font: FONT.news(220), color: '#fff6e2', emissive: 1.15 }), [zx, , zz] = geoP(-1.35, 50.36);
  const big = text(T.big, { h: 1.3, maxW: 12, font: FONT.title(220, 900), color: '#fff', emissive: 1.3 }), small = text(T.small, { h: .52, maxW: 11, font: FONT.title(200, 700), track: .1, color: '#ffd7c4', emissive: 1.2 });
  const nor = geoP(-.7, 49.35), smoke = Array.from({ length: 12 }, (_, i) => { const r = rng(90 + i); return Object.assign(layer(canvas(256, 256, (g) => { for (let j = 0; j < 26; j++) { const x = 128 + (r() - .5) * 110, y = 128 + (r() - .5) * 90, s = 20 + r() * 46, q = g.createRadialGradient(x, y, 0, x, y, s); q.addColorStop(0, 'rgba(150,140,128,.11)'); q.addColorStop(1, 'transparent'); g.fillStyle = q; g.fillRect(0, 0, 256, 256); } }), 7, 4.5, { ambient: .5, reach: 26, key: [2, 14, 12] }), { userData: { x: nor[0] - 8 + r() * 16, y: 1 + r() * 2, z: nor[2] - 3 + r() * 9, v: .15 + r() * .3 } }); });
  const motes = P.dust(50, [[-8, 12], [.6, 7], [-6, 14]], 14, .06, '#ffe2b8', .5);
  const sc = scene(desk, ...L, ...feed, ...run, ...flags, date, big, small, ...smoke, motes), src = P.lensLabel(sc, 'TROOP TOTAL: COUNCIL ON FOREIGN RELATIONS');
  const [cx, , cz] = geoP(-1.35, 50.75);
  return {
    look: 'archive', scene: sc, bg: 0x050403,
    camera: rig({ pos: [cx - 2.5, 13, cz + 6.5], rot: [-62, 0, -6], mm: 42, focus: 14, blur: .16 }, [
      { at: 24.2, to: 28.0, pose: { pos: [cx, 8.2, cz + 9.5], rot: [-44, 0, 0], focus: 11.4, blur: .15 } },
      { at: 27.6, to: 31.2, pose: { pos: [nor[0] - 1.8, 3.9, nor[2] + 5.4], rot: [-29, -15, 2], mm: 38, focus: 6.6, blur: .085 } },
      { at: 31.4, to: 34.0, pose: { pos: [nor[0] + .2, 6.6, nor[2] + 10.0], rot: [-23, 0, 0], mm: 35, focus: 11.2, blur: .11 } },
      { at: 34.0, to: 36.5, pose: { pos: [nor[0] + .4, 6.4, nor[2] + 9.2] }, ease: ease.soft }]),
    update(t, i, k) {
      const d = ease.out(ramp(t, 25.5, 26.4)); date.at(zx, 1.3 + (1 - d) * 1, zz, -.95).set(clamp(d * 1.4) * (1 - ramp(t, 27.8, 28.5)));
      feed.forEach((m, j) => m.draw(ease.cam(ramp(t, 26.6 + j * .12, 28.3 + j * .12)))); run.forEach((m, j) => m.draw(ease.cam(ramp(t, 28.2 + j * .16, 30.7 + j * .16))));
      flags.forEach((f, j) => { const u = ease.out(ramp(t, 30.85 + j * .15, 31.5 + j * .15)); f.visible = u > .001; f.scale.setScalar(Math.max(.001, u)); f.rotation.set(-.25, k.rot[1] * Math.PI / 180, 0); });
      const u = ease.out(ramp(t, 32.55, 33.2)); big.at(nor[0] + .2, 3.75, nor[2] - 2.6 + (1 - u) * 2.5, -.36).set(clamp(u * 1.5)); small.at(nor[0] + .2, 2.7, nor[2] - 2.5, -.36).set(ramp(t, 33.0, 33.4));
      for (const s of smoke) { const q = s.userData; s.position.set(q.x + (t - 28) * q.v, q.y, q.z); s.rotation.x = -.4; s.set(.75 * ramp(t, 28, 31)); }
      motes.update(t); src.stick(k, ease.out(ramp(t, 33.2, 33.9)));
    },
  };
}

/* 5. SOCIETY: a chart you travel through --------------------------------------- */
function society() {
  const D = [[1800, .98], [1804, 1], [1850, 1.26], [1900, 1.65], [1927, 2], [1950, 2.5], [1960, 3], [1974, 4], [1987, 5], [1999, 6], [2011, 7], [2022, 8]];
  const X = (y) => (y - 1800) * .2, Y = (v) => v * 1.75, pts = D.map(([y, v]) => [X(y), Y(v), 0]);
  const line = stroke(pts, .16, { color: '#fff4ec', round: 500, opt: { emissive: 1.5 } }), under = stroke(pts, .5, { color: '#ff2a36', round: 500, opt: { emissive: .55, add: true, opacity: .35 } });
  const tip = P.glowSprite(3.4, '#ff4a40', 1.5), core = P.glowSprite(.9, '#fff1e6', 2.4);
  const grid = layer(texture(canvas(512, 512, (g) => { g.fillStyle = '#0a0b10'; g.fillRect(0, 0, 512, 512); g.strokeStyle = '#59607a'; g.lineWidth = 2.5; g.strokeRect(0, 0, 512, 512); g.globalAlpha = .22; g.lineWidth = 1.5; for (let i = 1; i < 4; i++) { g.beginPath(); g.moveTo(i * 128, 0); g.lineTo(i * 128, 512); g.moveTo(0, i * 128); g.lineTo(512, i * 128); g.stroke(); } }), { repeat: [30, 14] }), 120, 56, { key: [22, 9, 9], reach: 34, ambient: .34, power: 1.1, warm: [1.1, .55, .55] }).at(24, 6, -5);
  const floor = layer(texture(canvas(64, 64, (g) => { g.fillStyle = '#07080c'; g.fillRect(0, 0, 64, 64); g.strokeStyle = '#4a5068'; g.lineWidth = 1.2; g.strokeRect(0, 0, 64, 64); }), { repeat: [60, 14] }), 120, 28, { key: [22, 6, 5], reach: 24, ambient: .08, warm: [1.1, .5, .5] }).at(24, 0, 0, -Math.PI / 2);
  grid.renderOrder = -10; floor.renderOrder = -9;
  const marks = D.filter(([, v]) => v === (v | 0)).map(([y, v]) => {
    const g = new THREE.Group(), n = text(`${v}`, { h: 1.7, font: FONT.title(260, 900), color: '#fff', emissive: v === 8 ? 1.3 : .95 }), b = text('BILLION', { h: .34, font: FONT.title(160, 700), track: .16, color: '#ff7a72', emissive: 1.1 }), yr = text(`${y}`, { h: .55, font: FONT.title(200, 700), color: '#aab2c8', emissive: 1 });
    const st = layer(canvas(4, 128, (c) => { const q = c.createLinearGradient(0, 0, 0, 128); q.addColorStop(0, '#ff5a5a'); q.addColorStop(1, '#ff5a5a22'); c.fillStyle = q; c.fillRect(0, 0, 4, 128); }), .05, Y(v), { emissive: 1 }).at(0, Y(v) / 2, 0);
    const dot = layer(canvas(64, 64, (c) => { c.fillStyle = '#fff'; c.beginPath(); c.arc(32, 32, 30, 0, 7); c.fill(); }), .36, .36, { emissive: 1.4 }).at(0, Y(v), .05);
    n.position.set(-1.05, Y(v) + 1.15, -.7); b.position.set(-1.05, Y(v) + .28, -.7); yr.position.set(0, .42, .9); g.add(st, dot, n, b, yr); g.position.x = X(y); g.userData = { u: 0, parts: [n, b, yr, dot], st }; return g;
  });
  const at = (t) => ease.soft(ramp(t, 35.2, 40.6));
  const lut = Array.from({ length: 501 }, (_, i) => line.curve.getPointAt(i / 500)); const mu = marks.map((m) => lut.findIndex((p) => p.x >= m.position.x - .02) / 500);
  const gap = (s, x, y) => text(s, { h: .5, font: FONT.title(200, 800), color: '#fff', box: 'rgba(150,14,24,.92)', emissive: 1 }).at(x, y, .8);
  const g1 = gap('123 YEARS', X(1865), Y(1.4) + 1.1), g2 = gap('11 YEARS', X(2022) + 2.0, Y(7.35));
  const big = text('IT TOOK ALL OF HISTORY TO REACH ONE BILLION.', { h: .95, font: FONT.title(200, 800), emissive: 1.1 }), big2 = text('THEN 218 YEARS TO REACH EIGHT.', { h: 1.3, font: FONT.title(220, 900), color: '#ff5a55', glow: '#ff0010', emissive: 1.3 });
  const motes = P.dust(70, [[-2, 46], [0, 14], [1, 12]], 23, .07, '#ff9a8a', .7);
  const sc = scene(grid, floor, under, line, ...marks, tip, core, g1, g2, big, big2, motes), src = P.lensLabel(sc, 'UNITED NATIONS, WORLD POPULATION PROSPECTS');
  // Tracking shot: the camera is tied to the tip of the line, slightly late, then lets go and pulls back.
  const wide = rig({ pos: [22.4, 8.6, 47], rot: [0, 0, 0], mm: 29.5, focus: 47, blur: .3 }, [{ at: 41.5, to: 44, pose: { pos: [22.4, 8.6, 45.6], focus: 45.6 }, ease: ease.soft }], { handheld: .02 });
  const follow = (t) => {
    const p = line.curve.getPointAt(at(t - .12)), w = wide(t), u = ease.cam(ramp(t, 40.0, 42.2)), v = ramp(t, 35, 40), m = (a, b) => lerp(a, b, u), d = lerp(7.2, 10.5, v);
    return { pos: [m(p.x - 1.0 - 1.2 * v, w.pos[0]), m(p.y + 1.15 - .5 * v, w.pos[1]), m(d, w.pos[2])], rot: [m(1 - 2 * v, w.rot[0]), m(lerp(-13, 7, ease.soft(v)), w.rot[1]), m(1.5 * Math.sin(t * .8), w.rot[2])], mm: m(27, w.mm), focus: m(d, w.focus), blur: m(.13, w.blur) };
  };
  return {
    look: 'crime', scene: sc, bg: 0x040407, camera: follow,
    update(t, i, k) {
      const u = at(t), p = line.curve.getPointAt(u); line.draw(u + .0001); under.draw(u + .0001, .35); tip.position.set(p.x, p.y, .1); core.position.set(p.x, p.y, .15);
      marks.forEach((m, j) => { const v = ease.out(ramp(u, Math.min(mu[j], .95), Math.min(mu[j], .95) + .05)); m.userData.parts.forEach((q) => q.set(clamp(v * 1.3))); m.userData.st.scale.y = Math.max(.001, v); m.userData.st.position.y = Y(j + 1) * v / 2; m.visible = v > .001; });
      g1.set(ramp(t, 37.0, 37.3)); g2.set(ramp(t, 40.4, 40.7)); const w = ease.out(ramp(t, 40.7, 41.3)); big.at(14.2, 15.8, .5).set(clamp(w * 1.4)); big2.at(14.2, 13.9, .5).set(ramp(t, 41.2, 41.6));
      motes.update(t); src.stick(k, ease.out(ramp(t, 41.5, 42.1)));
    },
  };
}

/* 6. FINALE: pull out, every story was a screen on one wall --------------------- */
function wall(stills) {
  const scr = (tex, w) => { const g = new THREE.Group(), h = w * 9 / 16, f = layer(tex, w, h, { emissive: 1 }), bez = layer(canvas(8, 8, (c) => { c.fillStyle = '#0c0d10'; c.fillRect(0, 0, 8, 8); }), w * 1.025, h * 1.04, { ambient: .8 }); bez.position.z = -.05; const gl = P.glowSprite(1, '#6d7fae', .10); gl.scale.set(w * 1.9, h * 1.9, 1); gl.position.z = -.4; g.add(gl, bez, f); g.f = f; return g; };
  const main = scr(stills[0], 16), rest = [], put = (i, x, y, w) => { const s = scr(stills[i], w), a = -x * .020; s.position.set(x, y, Math.abs(x) ** 1.7 * .020); s.rotation.y = a; rest.push(s); return s; };
  put(1, -17.6, 2.2, 16.4); put(2, 17.6, 2.2, 16.4); put(3, -8.9, 11, 15); put(4, 8.4, 11, 15.6); put(5, -26, 12.4, 14); put(6, 25.6, 12.4, 14); put(7, -18.4, -6.6, 14); put(8, 18.4, -6.6, 14);
  const floor = layer(canvas(64, 64, (g) => { const q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, '#1a1d26'); q.addColorStop(1, '#050507'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); }), 130, 60, { emissive: .5 }).at(0, -12, 20, -Math.PI / 2);
  const back = layer(texture(canvas(1024, 512, (g, w, h) => { g.fillStyle = '#1b1e26'; g.fillRect(0, 0, w, h); P.blotch(g, w, h, 30, 9, '#000', .5); P.speckle(g, w, h, 20000, 3, '#556', .25); })), 130, 70, { reach: 40, ambient: .12, key: [0, 10, 26] }).at(0, 6, -2);
  const dim = layer(canvas(64, 64, (g) => { const q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, '#000e'); q.addColorStop(.6, '#000b'); q.addColorStop(1, '#0000'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); }), 62, 24, {});
  const q = words(T.closing, { h: 4.0, maxW: 30, font: FONT.title(260, 900), color: '#fff', hot: '#ff3540', emissive: 1.35 });
  const motes = P.dust(60, [[-22, 22], [-6, 16], [6, 44]], 31, .12, '#cdd8ff', .5);
  return {
    look: 'clean', scene: P.stackByDepth((dim.at(0, 3, 10.5), q.position.set(0, 2.9, 12), motes.update(0), scene(back, floor, ...rest, main, dim, q, motes))), bg: 0x030304,
    camera: rig({ pos: [0, 0, 9 / .405], rot: [0, 0, 0], mm: 50, focus: 22.22, blur: 0 }, [
      { at: 43.05, to: 46.8, pose: { pos: [0, 2.6, 52], mm: 32, focus: 52, blur: .42 }, ease: ease.heavy },
      { at: 46.2, to: 47.3, pose: { focus: 40 } },
      { at: 47, to: 52, pose: { pos: [0, 2.6, 49], focus: 37 }, ease: ease.soft }], { handheld: 0 }),
    update(t) { dim.at(0, 3, 10.5).set(.95 * ramp(t, 46.0, 47)); q.position.set(0, 2.9, 12); q.play(t, 46.55, ease.out, .16, .6); motes.update(t); motes.visible = t > 44; main.f.material.uniforms.uEmis.value = 1; rest.forEach((s, i) => { s.f.material.uniforms.uEmis.value = .001 + (.95 + .05 * Math.sin(t * 9 + i * 4)) * ramp(t, 43.3 + i * .16, 43.6 + i * .16); }); },
  };
}

export async function build(studio, { noWall = false, land = '/node_modules/world-atlas/land-10m.json', text: own = {}, step = async () => {} } = {}) {
  T = { ...WORDS, ...own };
  const data = { land: await (await fetch(land)).json() };
  await step(.1); const a = open(); await step(.25); const b = expose(); await step(.4); const c = game(studio); await step(.6); const d = war(studio, data); await step(.8); const e = society(); await step(.88);
  const shots = [
    { shot: a, start: S.open },
    { shot: b, start: S.expose, transition: { kind: 'push', dur: .7 } },
    { shot: c, start: S.game, transition: { kind: 'wipe', dur: .9, ease: ease.soft } },
    { shot: d, start: S.war, transition: { kind: 'ink', dur: 1.7, center: [.32, .42], ease: ease.linear } },
    { shot: e, start: S.data, transition: { kind: 'whip', dur: .42, ease: ease.cam } }];
  const pre = makeFilm({ shots, duration: DURATION });
  if (noWall) return pre;
  const stills = [S.wall - .5 / 30, 3.9, 11.9, 9.2, 23.6, 33.9, 16.2, 27.2, 38.4].map((t, i) => studio.still(pre, t, i ? .5 : 1));
  return makeFilm({ shots: [...shots, { shot: wall(stills), start: S.wall }], duration: DURATION, fadeOut: 1 });
}
