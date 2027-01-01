// All app state lives on this device. Small JSON in localStorage, media blobs in IndexedDB.
const KEY = 'rb-app-v2';
export const PLANS = {
  free: { name: 'Free', price: 0, file: 100, chars: 2000, lines: ['Become your Roblox character, live', 'Videos up to 100 MB', 'Photo avatar, banner colour, bio, status', 'Everything you get from the shop'] },
  plus: { name: 'RB+', price: 5.99, file: 1024, chars: 2000, lines: ['Your own emoji and stickers in every hub', 'Super reactions', 'Your own picture as a camera background', '1080p recording and 1 GB videos', 'App icons and the RB+ badge'] },
  ultra: { name: 'RB+ Ultra', price: 11.99, file: 5120, chars: 4000, lines: ['Everything in RB+', 'Animated avatar, your own banner', 'Name styles: fonts, colours, effects', 'Profile colours, and a profile per hub', 'App themes you can build yourself', 'Soundboard, voice filters, typing style', 'Two hub boosts, 4,000 character messages', '5 GB videos'] },
};
const fresh = () => ({
  v: 2, ready: false, age: '', plan: 'free', owned: [], roblox: null, hair: 'auto', colors: { skin: '#f2c6a0', shirt: '#2f6bff', pants: '#2a2e3a' },
  me: { id: 'me', name: '', bio: '', note: '', pronouns: '', status: 'online', until: 0, emo: '', ns: { font: 'clean', fx: 'solid', c: ['', '', '', '', ''] }, own: ['#2b3a8f', '#b04fd1'], avatar: '', recent: [], widgets: [], links: [], tag: '', hide: [], deco: 'none', dm: { e: ['⭐', '🔥', '', ''], n: 10, s: 22, how: 'ring' }, em: { e: ['🎮', '⭐', ''], how: 'fall' }, plate: 'none', effect: 'none', banner: 'sky', theme: 'default', photo: '' },
  hubMe: {}, emojis: [], stickers: [], sounds: [], boosts: [], wish: [], mine: '', frequent: [],
  posts: [], likes: {}, comments: {}, hubs: [], msgs: {},
  cam: { bg: 'real', mirror: true, voice: 'none', frame: 'auto', face: 'user' },
  set: { look: 'system', accent: 'cobalt', blur: 28, glass: 'clear', labels: false, motion: !matchMedia('(prefers-reduced-motion: reduce)').matches, icon: 'glass', sound: false, restricted: false, app: '', own: { c: ['#31206e', '#0b4a78'], a: 160, i: 70, dark: true }, density: 'default', msgs: 'cozy', text: 16, gap: 12, sat: 100, names: true, e3: true, typing: { e: ['', '', ''], an: 'pulse', w: 'typing' } },
});
function merge(a, b) { for (const k in b) a[k] = b[k] && typeof b[k] === 'object' && !Array.isArray(b[k]) && a[k] && typeof a[k] === 'object' ? merge(a[k], b[k]) : b[k]; return a; }
let raw = null; try { raw = JSON.parse(localStorage.getItem(KEY)); } catch {}
export const S = merge(fresh(), raw || {});
if (raw?.me && !raw.me.ns) S.me.ns.font = { round: 'round', serif: 'diary', pixel: 'pixel', sign: 'wide' }[raw.me.font] || 'clean'; if (typeof S.me.banner !== 'string') S.me.banner = 'sky';
let tm; const subs = new Set();
const write = () => { clearTimeout(tm); tm = 0; try { localStorage.setItem(KEY, JSON.stringify(S)); } catch {} };
export function save(what) { clearTimeout(tm); tm = setTimeout(write, 120); subs.forEach(f => f(what)); }
addEventListener('pagehide', () => tm && write());
export const onSave = f => (subs.add(f), () => subs.delete(f));
export const toggle = (arr, x) => { const i = arr.indexOf(x); i < 0 ? arr.push(x) : arr.splice(i, 1); save(); return i < 0; };
export const isKid = () => S.age === 'u13';
export const has = tier => ({ free: 0, plus: 1, ultra: 2 })[S.plan] >= ({ free: 0, plus: 1, ultra: 2 })[tier];

const db = () => new Promise((ok, no) => { const r = indexedDB.open(KEY, 1); r.onupgradeneeded = () => r.result.createObjectStore('media'); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
const tx = async (mode, f) => { const d = await db(); return new Promise((ok, no) => { const t = d.transaction('media', mode), r = f(t.objectStore('media')); t.oncomplete = () => ok(r.result); t.onerror = t.onabort = () => no(t.error); }); };
export const media = { put: (k, b) => tx('readwrite', s => s.put(b, k)), get: k => tx('readonly', s => s.get(k)), del: k => tx('readwrite', s => s.delete(k)) };
export async function wipe() { clearTimeout(tm); tm = 0; subs.clear(); try { localStorage.removeItem(KEY); } catch {} try { await tx('readwrite', s => s.clear()); } catch {} location.reload(); }
