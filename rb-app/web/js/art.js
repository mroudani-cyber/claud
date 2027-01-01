// Emoji pictures: a 3D one for each emoji, and animated ones with a name.
import EMOJI from './emoji.js';
import { PLAIN, MOVING } from './emoji-art.js';
const code = u => [...u].map(c => c.codePointAt(0).toString(16)).filter(x => x !== 'fe0f').join('-'), HAVE = new Set(EMOJI.flatMap(g => g[1]).filter(x => !PLAIN.has(x[0])).map(x => code(x[0])));
/** file of an emoji's picture, or '' */
export const art = u => { const k = code(u); return HAVE.has(k) ? `emoji/3/${k}.webp` : ''; };
/** animated emoji: { id, name, src } */
export const ANIM = MOVING.map(([f, n]) => ({ id: 'a_' + f, name: n.replace(/\W+/g, '_'), src: `emoji/a/${f}.webp` }));
const byId = new Map(ANIM.map(x => [x.id, x])); export const anim = id => byId.get(id);
export const EMOJI_RE = /\p{RI}\p{RI}|[0-9#*]\uFE0F?\u20E3|\p{Extended_Pictographic}(?:\uFE0F|\p{EMod})?(?:\u200D\p{Extended_Pictographic}(?:\uFE0F|\p{EMod})?)*(?:[\u{E0020}-\u{E007F}]+)?/gu;
const pic = (u, x, y, s, r = 0) => `<image href="${art(u)}" x="${(x - s / 2).toFixed(1)}" y="${(y - s / 2).toFixed(1)}" width="${s}" height="${s}"${r ? ` transform="rotate(${r} ${x.toFixed(1)} ${y.toFixed(1)})"` : ''}/>`;
/** a frame of emoji around an avatar. how: 'ring' travels round, 'rest' sits still, 'crown' gathers on top, 'corner' sits at the lower left */
export function wreath(list, { n = 10, s = 22, how = 'ring', line = '' } = {}) {
  list = list.filter(u => u && art(u)); if (!list.length) return ''; const at = (a, u, k = 1) => pic(u, 60 + Math.cos(a) * 51, 60 + Math.sin(a) * 51, s * k, 0), base = line ? `<circle cx="60" cy="60" r="48" fill="none" stroke="${line}" stroke-width="3"/>` : '';
  if (how === 'crown') { const m = Math.min(5, Math.max(3, n)); return base + `<g class="bob">${Array.from({ length: m }, (_, i) => { const q = i - (m - 1) / 2; return at(-Math.PI / 2 + q * .42, list[Math.abs(Math.round(q)) % list.length], 1.25 - Math.abs(q) * .16); }).join('')}</g>`; }
  if (how === 'corner') return base + `<g class="bob">${pic(list[0], 23, 95, s * 1.7, -12)}${list[1] ? pic(list[1], 98, 24, s * 1.25, 12) : ''}</g>`;
  const ring = Array.from({ length: n }, (_, i) => at(i / n * Math.PI * 2 - Math.PI / 2, list[i % list.length])).join(''); return base + (how === 'ring' ? `<g class="spin slow">${ring}</g>` : ring);
}
/** banner background: a loose handful of emoji over a colour */
const SPOTS = [[6, 18, 58], [30, 64, 40], [22, -6, 34], [49, 22, 48], [64, 82, 60], [76, 12, 38], [93, 46, 66], [44, 104, 36], [8, 92, 44]];
export const scatter = (list, bg) => 'background:' + SPOTS.map(([x, y, s], i) => `url(${art(list[i % list.length])}) ${x}% ${y}%/${s}px no-repeat`).join() + ',' + bg;
