// Motion and material: springs, refracting glass, and the light effects.
import { S } from './store.js';
const still = () => !S.set.motion, el = h => { const t = document.createElement('template'); t.innerHTML = h.trim(); return t.content.firstElementChild; };

/** a real damped spring, sampled into a CSS easing */
const spring = (z, w) => { const n = 48, T = 1, d = w * Math.sqrt(Math.max(1e-4, 1 - z * z)), f = t => 1 - Math.exp(-z * w * t) * (Math.cos(d * t) + z * w / d * Math.sin(d * t)); return 'linear(' + Array.from({ length: n + 1 }, (_, i) => i === n ? 1 : +f(i / n * T).toFixed(4)).join() + ')'; };
export const EASE = { smooth: spring(.999, 9), bounce: spring(.62, 11), soft: spring(.8, 9.5) };
for (const k in EASE) document.documentElement.style.setProperty('--' + k, EASE[k]);

/* ---------- liquid glass ---------- */
const NS = 'http://www.w3.org/2000/svg', defs = el(`<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs></defs></svg>`), cache = new Map(); document.body.append(defs); const canBend = CSS.supports('backdrop-filter', 'url(#a) blur(1px)') && !/Firefox|^((?!Chrom).)*Safari/.test(navigator.userAgent);
/** Light bends most at the rim of a thick piece of glass. This picture stores, per pixel, how far and which way. */
function rim(w, h, r, b) {
  const c = document.createElement('canvas'), q = w * h > 60000 ? .5 : 1, W = c.width = Math.max(2, Math.round(w * q)), H = c.height = Math.max(2, Math.round(h * q)), g = c.getContext('2d'), im = g.createImageData(W, H), D = im.data, hx = w / 2, hy = h / 2; r = Math.min(r, hx, hy);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const px = (x + .5) / q - hx, py = (y + .5) / q - hy, ax = Math.abs(px) - (hx - r), ay = Math.abs(py) - (hy - r); let nx, ny, d; if (ax > 0 && ay > 0) { const l = Math.hypot(ax, ay); d = r - l; nx = ax / l; ny = ay / l; } else if (ax > ay) { d = r - ax; nx = 1; ny = 0; } else { d = r - ay; nx = 0; ny = 1; } const t = Math.min(1, Math.max(0, 1 - d / b)), m = 1 - Math.sqrt(1 - t * t * .98), i = (y * W + x) * 4; D[i] = 128 - 127 * m * nx * Math.sign(px); D[i + 1] = 128 - 127 * m * ny * Math.sign(py); D[i + 2] = 128; D[i + 3] = 255; }
  g.putImageData(im, 0, 0); return c.toDataURL();
}
function lens(w, h, r, blur, fine) {
  const k = [w, h, r, blur, fine].join('_'); if (cache.has(k)) return cache.get(k); if (cache.size > 40) { const [a, id] = cache.entries().next().value; cache.delete(a); document.getElementById(id)?.remove(); }
  const id = 'gl' + Math.random().toString(36).slice(2, 8), b = Math.min(26, Math.min(w, h) * .42), s = b * 2.1, f = document.createElementNS(NS, 'filter'), ch = (i, k2, m) => `<feDisplacementMap in="b" in2="m" scale="${(s * k2).toFixed(1)}" xChannelSelector="R" yChannelSelector="G" result="d${i}"/><feColorMatrix in="d${i}" values="${m}" result="c${i}"/>`;
  f.id = id; for (const [a, v] of Object.entries({ x: 0, y: 0, width: w, height: h, filterUnits: 'userSpaceOnUse', primitiveUnits: 'userSpaceOnUse', 'color-interpolation-filters': 'sRGB' })) f.setAttribute(a, v);
  f.innerHTML = `<feImage href="${rim(w, h, r, b)}" x="0" y="0" width="${w}" height="${h}" preserveAspectRatio="none" result="m"/><feGaussianBlur in="SourceGraphic" stdDeviation="${blur}" edgeMode="duplicate" result="b"/>` + (fine ? ch(0, 1.12, '1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0') + ch(1, 1, '0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0 0 0 1 0') + ch(2, .88, '0 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0 0 1 0') + '<feBlend in="c0" in2="c1" mode="screen" result="e"/><feBlend in="e" in2="c2" mode="screen" result="o"/>' : `<feDisplacementMap in="b" in2="m" scale="${s.toFixed(1)}" xChannelSelector="R" yChannelSelector="G" result="o"/>`) + '<feColorMatrix in="o" type="saturate" values="1.5"/>';
  defs.firstElementChild.append(f); cache.set(k, id); return id;
}
const ro = new ResizeObserver(es => es.forEach(e => bend(e.target))), on = new Set();
function bend(n) { if (!n.isConnected) return; if (n.closest('.studio')) { n.style.backdropFilter = n.style.webkitBackdropFilter = 'none'; return; } /* live video stays fast */ const w = n.offsetWidth, h = n.offsetHeight; if (!w || !h) return; const v = S.set.glass === 'clear' ? Math.min(3, S.set.blur * .1) : Math.min(14, S.set.blur * .28), r = Math.min(parseFloat(getComputedStyle(n).borderTopLeftRadius) || 0, h / 2, w / 2); const val = canBend && S.set.glass !== 'simple' ? `url(#${lens(w, h, r, +v.toFixed(1), w * h < 90000)})` : `blur(${S.set.blur}px) saturate(1.6)`; if (n.style.backdropFilter !== val) n.style.backdropFilter = n.style.webkitBackdropFilter = val; }
export function glass(root = document) { root.querySelectorAll('.glass').forEach(n => { if (on.has(n)) return; on.add(n); ro.observe(n); }); }
export function reglass() { for (const n of on) n.isConnected ? bend(n) : (on.delete(n), ro.unobserve(n)); }
new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(n => { if (n.nodeType !== 1) return; if (n.classList.contains('glass') && !on.has(n)) { on.add(n); ro.observe(n); } glass(n); }))).observe(document.body, { childList: true, subtree: true });
setInterval(() => { for (const n of on) if (!n.isConnected) { on.delete(n); ro.unobserve(n); } }, 20000);
/** Glass takes its colour and brightness from whatever is really behind it: [r, g, b], 0..1. */
export function light(n, c) {
  if (!n) return; if (!c) { n.style.removeProperty('--lit'); n.classList.remove('sensed', 'bright'); n.lit = n.litShown = null; return; }
  const o = n.lit, k = o ? .35 : 1, q = c.map((x, i) => (o ? o[i] : x) * (1 - k) + x * k); n.lit = q; if (n.litShown && Math.max(...q.map((x, i) => Math.abs(x - n.litShown[i]))) < .025) return; n.litShown = q;
  const l = q[0] * .3 + q[1] * .59 + q[2] * .11; n.style.setProperty('--lit', `rgb(${q.map(x => Math.round(x * 255)).join(' ')})`); n.classList.add('sensed'); n.classList.toggle('bright', l > (n.classList.contains('bright') ? .56 : .66));
}
const eye = document.createElement('canvas'); eye.width = 8; eye.height = 4; const ey = eye.getContext('2d', { willReadFrequently: true });
/** average colour of one band of a playing video */
export function look(v, top = .8, tall = .2) { if (!v?.videoWidth || v.readyState < 2) return null; try { ey.drawImage(v, 0, v.videoHeight * top, v.videoWidth, v.videoHeight * tall, 0, 0, 8, 4); const d = ey.getImageData(0, 0, 8, 4).data, c = [0, 0, 0]; for (let i = 0; i < d.length; i += 4) for (let j = 0; j < 3; j++) c[j] += d[i + j] / 8160; return c; } catch { return null; } }

/* ---------- press ---------- */
// Every button answers the finger the same way: it gives a little, and always springs back, however short the tap or wherever the finger goes.
const live = new Map(), ROW = '.set-r,.menu button,.morph-b button,.chan li button,.grid button,.pinl button,.acc-v button,.sv,.g button';
function spring2(n, to) { const fresh = !live.has(n), a = live.get(n) || { x: 1, v: 0, t: 0 }; a.to = to; live.set(n, a); if (!fresh) return; const go = now => { const dt = Math.min(.032, a.t ? (now - a.t) / 1000 : .016); a.t = now; for (let i = 0; i < 4; i++) { const k = a.to < 1 ? 900 : 480, c = a.to < 1 ? 56 : 23; a.v += ((a.to - a.x) * k - a.v * c) * dt / 4; a.x += a.v * dt / 4; } if (!n.isConnected || a.to === 1 && Math.abs(a.x - 1) < .0015 && Math.abs(a.v) < .02) { live.delete(n); n.style.scale = ''; return; } n.style.scale = a.x.toFixed(4); requestAnimationFrame(go); }; requestAnimationFrame(go); }
let held = null, since = 0; const release = () => { if (!held) return; const n = held, wait = Math.max(0, 85 - (performance.now() - since)); held = null; setTimeout(() => { n.classList.remove('hit'); if (live.has(n)) spring2(n, 1); }, wait); };
addEventListener('pointerdown', e => { release(); const n = e.target.closest?.('button,.press'); if (!n || n.disabled || e.button) return; held = n; since = performance.now(); if (n.matches(ROW)) return n.classList.add('hit'); if (!still()) spring2(n, n.offsetWidth > 200 ? .97 : n.offsetWidth > 90 ? .95 : .88); }, { capture: true, passive: true });
for (const k of ['pointerup', 'pointercancel', 'blur', 'scroll']) addEventListener(k, release, { capture: true, passive: true });
addEventListener('pointermove', e => { if (held && e.pointerType !== 'mouse') { const r = held.getBoundingClientRect(); if (e.clientX < r.left - 24 || e.clientX > r.right + 24 || e.clientY < r.top - 24 || e.clientY > r.bottom + 24) release(); } }, { capture: true, passive: true });

/** emoji explosion for super reactions */
export function burst(from, html) { const a = document.getElementById('app').getBoundingClientRect(), r = from.getBoundingClientRect(), x = r.left - a.left + r.width / 2, y = r.top - a.top + r.height / 2; for (let i = 0; i < (still() ? 0 : 16); i++) { const n = el(`<span class="burst">${html}</span>`), an = Math.random() * 7, d = 60 + Math.random() * 130, dx = Math.cos(an) * d, dy = Math.sin(an) * d - 40, s = .6 + Math.random() * 1.3; n.style.left = x + 'px'; n.style.top = y + 'px'; document.getElementById('app').append(n); n.animate([{ transform: 'translate(-50%,-50%) scale(.2)', opacity: 1 }, { transform: `translate(calc(-50% + ${dx}px),calc(-50% + ${dy}px)) scale(${s}) rotate(${dx / 3}deg)`, opacity: 1, offset: .55, easing: 'ease-in' }, { transform: `translate(calc(-50% + ${dx * 1.15}px),calc(-50% + ${dy + 170}px)) scale(${s * .6}) rotate(${dx}deg)`, opacity: 0 }], { duration: 900 + Math.random() * 600, easing: 'cubic-bezier(.1,.8,.3,1)' }).finished.then(() => n.remove()); } }

/** loudness of a microphone or any audio node, 0..1 */
export function meter(ctx, node) { const an = ctx.createAnalyser(); an.fftSize = 512; node.connect(an); const d = new Float32Array(512); let v = 0; return () => { an.getFloatTimeDomainData(d); let s = 0; for (const x of d) s += x * x; const l = Math.min(1, Math.max(0, Math.sqrt(s / 512) - .012) * 7); v += (l - v) * (l > v ? .6 : .18); return v; }; }
