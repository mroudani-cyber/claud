// All app state lives on this device. Small JSON in localStorage, media blobs in IndexedDB.
const KEY = 'rb-app-v2';
export const PLANS = {
  free: { name: 'Free', price: 0, file: 100, lines: ['Record as your Roblox character', 'Videos up to 100 MB', 'Hubs and channels'] },
  plus: { name: 'RB+', price: 5.99, file: 1024, lines: ['Videos up to 1 GB', '1080p character recording', 'Gold app icon'] },
  ultra: { name: 'RB+ Ultra', price: 11.99, file: 5120, lines: ['Videos up to 5 GB', 'Everything in RB+'] },
};
const fresh = () => ({
  v: 2, ready: false, age: '', plan: 'free', owned: [], roblox: null, hair: 'auto', colors: { skin: '#f2c6a0', shirt: '#2f6bff', pants: '#2a2e3a' },
  me: { id: 'me', name: '', bio: '', note: '', status: 'online', font: 'clean', deco: 'none', plate: 'none', effect: 'none', banner: 'sky', theme: 'default', photo: '' },
  posts: [], likes: {}, comments: {}, hubs: [], msgs: {},
  cam: { bg: 'studio', mirror: true, peek: true, frame: 'auto', face: 'user' },
  set: { look: 'system', accent: 'cobalt', blur: 28, labels: false, motion: !matchMedia('(prefers-reduced-motion: reduce)').matches, icon: 'glass', sound: false, restricted: false },
});
function merge(a, b) { for (const k in b) a[k] = b[k] && typeof b[k] === 'object' && !Array.isArray(b[k]) && a[k] && typeof a[k] === 'object' ? merge(a[k], b[k]) : b[k]; return a; }
let raw = null; try { raw = JSON.parse(localStorage.getItem(KEY)); } catch {}
export const S = merge(fresh(), raw || {});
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
