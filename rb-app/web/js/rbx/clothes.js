// Paints shirt and pants templates (585x559) into the texture layout that body meshes use:
// torso 388x272, limbs 264x284. Locked items are approximated from Roblox's public preview picture.
import { image } from './net.js';
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const TORSO = [[231, 8, 128, 64, 2, 8], [231, 74, 128, 128, 2, 74], [361, 74, 64, 128, 130, 74], [427, 74, 128, 128, 194, 74], [165, 74, 64, 128, 322, 74], [231, 204, 128, 64, 2, 202]];
const limb = (r, f, l, b, u) => [[u, 289, 64, 64, 2, 2], [r, 355, 64, 116, 2, 66], [f, 355, 64, 116, 66, 66], [l, 355, 64, 116, 130, 66], [b, 355, 64, 116, 194, 66]];
const LIMB = { L: limb(506, 308, 374, 440, 308), R: limb(151, 217, 19, 85, 217) };
const FRONT = { L: 308, R: 217 };
const K = 2;
function comp(w, h, skin, draw) { const c = cv(w * K, h * K), g = c.getContext('2d'); g.scale(K, K); g.fillStyle = skin; g.fillRect(0, 0, w, h); draw(g); return c; }
function lay(g, t, rects) { if (t) for (const [x, y, w, h, X, Y] of rects) g.drawImage(t, x, y, w, h, X - .6, Y - .6, w + 1.2, h + 1.2); }
function tail(g, t, side) { if (t) g.drawImage(t, FRONT[side], 474, 64, 9, 0, 178, 264, 106); } // hands and feet take the cuff or shoe colour
function caps(g, t, side) { if (t) { g.drawImage(t, FRONT[side] + 8, 405, 48, 16, 0, 181, 264, 36); g.drawImage(t, FRONT[side] + 8, 405, 48, 16, 67, 27, 40, 37); } } // joint caps of sculpted limbs
export function paint({ shirt, pants, tee, skin, mesh }) {
  return {
    torso: comp(388, 272, skin.torso, g => { lay(g, pants, TORSO); lay(g, shirt, TORSO); if (tee) g.drawImage(tee, 2, 74, 128, 128); }),
    LeftArm: comp(264, 284, skin.leftArm, g => { lay(g, shirt, LIMB.L); tail(g, shirt, 'L'); mesh('LeftArm') && caps(g, shirt, 'L'); }), RightArm: comp(264, 284, skin.rightArm, g => { lay(g, shirt, LIMB.R); tail(g, shirt, 'R'); mesh('RightArm') && caps(g, shirt, 'R'); }),
    LeftLeg: comp(264, 284, skin.leftLeg, g => { lay(g, pants, LIMB.L); tail(g, pants, 'L'); mesh('LeftLeg') && caps(g, pants, 'L'); }), RightLeg: comp(264, 284, skin.rightLeg, g => { lay(g, pants, LIMB.R); tail(g, pants, 'R'); mesh('RightLeg') && caps(g, pants, 'R'); }),
  };
}

// corners (top-left, top-right, bottom-right, bottom-left) of each front face in the 420px preview
const Q = { torso: [[149, 130], [257, 137], [250, 254], [157, 233]], RA: [[104, 127], [145, 132], [151, 229], [116, 220]], LA: [[261, 142], [328, 149], [310, 268], [256, 257]], RL: [[159, 240], [196, 252], [198, 322], [163, 309]], LL: [[203, 252], [248, 264], [242, 339], [203, 324]] };
function lift(src, q, w, h) {
  const o = new ImageData(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const u = (x + .5) / w, v = (y + .5) / h, at = i => (q[0][i] * (1 - u) + q[1][i] * u) * (1 - v) + (q[3][i] * (1 - u) + q[2][i] * u) * v, k = (Math.round(at(1)) * 420 + Math.round(at(0))) * 4, j = (y * w + x) * 4, [r, g, b, a] = src.data.subarray(k, k + 4);
    const bare = Math.max(r, g, b) - Math.min(r, g, b) < 12 && r > 150 && r < 186 && r >= b; // mannequin showing through
    o.data.set([r * 1.12, g * 1.12, b * 1.12, bare ? 0 : a], j);
  }
  const c = cv(w, h); c.getContext('2d').putImageData(o, 0, 0); return c;
}
export async function fromPreview(url, kind) {
  const im = await image(url), a = cv(420, 420), g = a.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0, 420, 420); const px = g.getImageData(0, 0, 420, 420), t = cv(585, 559), d = t.getContext('2d');
  const put = (c, f, sides, y, w, h) => { d.drawImage(c, f, y); for (const [x, sw] of sides) for (let i = 0; i < sw / 32; i++) { d.save(); d.translate(x + i * 32 + (i % 2 ? 32 : 0), y); d.scale(i % 2 ? -1 : 1, 1); d.drawImage(c, 0, 0, w / 4, h, 0, 0, 32, h); d.restore(); } };
  const T = lift(px, Q.torso, 128, 128); put(T, 231, [[165, 64], [361, 64], [427, 128]], 74, 128, 128); d.drawImage(T, 0, 3, 128, 3, 231, 8, 128, 66); d.drawImage(T, 0, 118, 128, 8, 231, 204, 128, 64);
  const [R, L] = (kind === 'pants' ? ['RL', 'LL'] : ['RA', 'LA']).map(k => lift(px, Q[k], 64, 128)); put(R, 217, [[19, 64], [85, 64], [151, 64]], 355, 64, 128); put(L, 308, [[374, 64], [440, 64], [506, 64]], 355, 64, 128);
  d.drawImage(R, 0, 0, 64, 5, 217, 289, 64, 64); d.drawImage(L, 0, 0, 64, 5, 308, 289, 64, 64); return t;
}
/** average colour and height/width of an item in its preview picture */
export async function colourOf(url) {
  const im = await image(url), c = cv(64, 64), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0, 64, 64); const d = g.getImageData(0, 0, 64, 64).data, px = []; let x0 = 64, x1 = 0, y0 = 64, y1 = 0;
  for (let y = 0; y < 64; y++) for (let x = 0; x < 64; x++) { const i = (y * 64 + x) * 4; if (d[i + 3] < 200) continue; px.push([d[i], d[i + 1], d[i + 2]]); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  px.sort((a, b) => a[0] + a[1] + a[2] - b[0] - b[1] - b[2]); const mid = px.slice(px.length * .25 | 0, Math.max(1, px.length * .75 | 0)), rgb = [0, 1, 2].map(i => mid.reduce((n, p) => n + p[i], 0) / (mid.length || 1)); return { rgb, tall: (y1 - y0 + 1) / (x1 - x0 + 1) };
}
export function tint(im, rgb) {
  const c = cv(im.width, im.height), g = c.getContext('2d'); g.drawImage(im, 0, 0); const d = g.getImageData(0, 0, c.width, c.height), a = d.data; let sum = 0, n = 0; for (let i = 0; i < a.length; i += 4) if (a[i + 3] > 128) { sum += a[i] * .3 + a[i + 1] * .59 + a[i + 2] * .11; n++; } const avg = Math.max(8, sum / (n || 1));
  for (let i = 0; i < a.length; i += 4) { const k = Math.min(1.7, Math.max(.45, .35 + .65 * (a[i] * .3 + a[i + 1] * .59 + a[i + 2] * .11) / avg)); for (let j = 0; j < 3; j++) a[i + j] = rgb[j] * k; } g.putImageData(d, 0, 0); return c;
}
/** uv for a blocky part: face = front|back|left|right|top|bottom, v runs 0..1 down the whole limb or torso */
export const faceRect = (torso, f) => torso ? { top: [2, 8, 128, 64], front: [2, 74, 128, 128], left: [130, 74, 64, 128], back: [194, 74, 128, 128], right: [322, 74, 64, 128], bottom: [2, 202, 128, 64] }[f] : { top: [2, 2, 64, 64], right: [2, 66, 64, 128], front: [66, 66, 64, 128], left: [130, 66, 64, 128], back: [194, 66, 64, 128], bottom: [2, 200, 64, 64] }[f];
