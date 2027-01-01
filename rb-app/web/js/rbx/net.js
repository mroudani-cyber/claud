// Talks to Roblox's public endpoints. Those don't send CORS headers, so requests go through /rbx,
// which the Android app (MainActivity) and the dev server (tools/serve.mjs) both answer.
const mem = new Map(); let n = 0; const wait = [];
const gate = async f => { if (n >= 6) await new Promise(r => wait.push(r)); n++; try { return await f(); } finally { n--; wait.shift()?.(); } };
export class Locked extends Error {}
export const via = (url, fmt) => `/rbx?u=${encodeURIComponent(url)}${fmt ? '&f=' + fmt : ''}`;
async function go(url, fmt) {
  for (let k = 0; ; k++) {
    const r = await fetch(via(url, fmt)).catch(() => null);
    if (r?.ok) return r.arrayBuffer(); if (r && (r.status === 401 || r.status === 403)) throw new Locked('needs Roblox sign-in');
    if (r?.status === 404 || k >= 2) throw Error(r ? 'Roblox answered ' + r.status : 'offline'); await new Promise(x => setTimeout(x, 350 * 2 ** k));
  }
}
export const bytes = (url, fmt = '') => { const k = url + '|' + fmt; if (!mem.has(k)) mem.set(k, gate(() => go(url, fmt)).catch(e => { mem.delete(k); throw e; })); return mem.get(k); };
export const json = async u => JSON.parse(new TextDecoder().decode(await bytes(u)));
export const idOf = s => (String(s || '').match(/\d{4,}/) || [])[0];
export const asset = (id, fmt) => bytes('https://assetdelivery.roblox.com/v1/asset/?id=' + id, fmt);
export async function image(src) { const b = typeof src === 'string' && /^http/.test(src) ? await bytes(src) : await asset(src); return createImageBitmap(new Blob([b])); }
export const thumbs = async ids => ids.length ? Object.fromEntries((await json(`https://thumbnails.roblox.com/v1/assets?assetIds=${ids.join()}&size=420x420&format=Png`)).data.map(d => [d.targetId, d.imageUrl])) : {};
export async function findUser(name) { const r = (await json('https://users.roblox.com/v1/usernames/users?rb_name=' + encodeURIComponent(name))).data[0]; if (!r) throw Error('not found'); const h = (await json(`https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds=${r.id}&size=150x150&format=Png&isCircular=false`)).data[0]; return { id: r.id, name: r.name, display: r.displayName, head: h?.imageUrl || '' }; }
export const avatarOf = id => json(`https://avatar.roblox.com/v2/avatar/users/${id}/avatar`);
