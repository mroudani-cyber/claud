// Reads Roblox model files: the binary format (.rbxm) and the older XML one. Returns root instances:
// { class, props, children }. Only the property types that avatars use are decoded.
const td = new TextDecoder();

function lz4(src, n) {
  const out = new Uint8Array(n); let i = 0, o = 0;
  while (i < src.length) {
    const tk = src[i++]; let len = tk >> 4; if (len === 15) { let b; do { b = src[i++]; len += b; } while (b === 255); }
    for (let k = 0; k < len; k++) out[o++] = src[i++]; if (i >= src.length) break;
    const off = src[i] | src[i + 1] << 8; i += 2; let m = tk & 15; if (m === 15) { let b; do { b = src[i++]; m += b; } while (b === 255); } m += 4;
    for (let k = 0; k < m; k++, o++) out[o] = out[o - off];
  }
  return out;
}

class Rd {
  constructor(u8) { this.b = u8; this.d = new DataView(u8.buffer, u8.byteOffset, u8.byteLength); this.p = 0; }
  u8() { return this.b[this.p++]; } u16() { const v = this.d.getUint16(this.p, true); this.p += 2; return v; }
  u32() { const v = this.d.getUint32(this.p, true); this.p += 4; return v; } i32() { const v = this.d.getInt32(this.p, true); this.p += 4; return v; }
  f32() { const v = this.d.getFloat32(this.p, true); this.p += 4; return v; } str() { const n = this.u32(), s = this.b.subarray(this.p, this.p + n); this.p += n; return td.decode(s); }
  raw4(n) { const a = new Array(n), p = this.p, b = this.b; for (let i = 0; i < n; i++) a[i] = (b[p + i] << 24 | b[p + n + i] << 16 | b[p + 2 * n + i] << 8 | b[p + 3 * n + i]) >>> 0; this.p += n * 4; return a; }
  ints(n) { return this.raw4(n).map(v => v >>> 1 ^ -(v & 1)); }
  refs(n) { let s = 0; return this.ints(n).map(v => s += v); }
  floats(n) { const t = new DataView(new ArrayBuffer(4)); return this.raw4(n).map(v => { t.setUint32(0, (v >>> 1 | v << 31) >>> 0); return t.getFloat32(0); }); }
  v3s(n) { const x = this.floats(n), y = this.floats(n), z = this.floats(n); return x.map((_, i) => [x[i], y[i], z[i]]); }
}

const AX = [[1, 0, 0], [0, 1, 0], [0, 0, 1], [-1, 0, 0], [0, -1, 0], [0, 0, -1]];
function rotId(id) { id--; const r = AX[Math.floor(id / 6)], u = AX[id % 6]; if (!r || !u) return [1, 0, 0, 0, 1, 0, 0, 0, 1]; const b = [r[1] * u[2] - r[2] * u[1], r[2] * u[0] - r[0] * u[2], r[0] * u[1] - r[1] * u[0]]; return [r[0], u[0], b[0], r[1], u[1], b[1], r[2], u[2], b[2]]; }

function values(r, type, n) {
  const all = f => Array.from({ length: n }, f);
  switch (type) {
    case 0x01: return all(() => r.str()); case 0x02: return all(() => !!r.u8()); case 0x03: return r.ints(n); case 0x04: return r.floats(n);
    case 0x0b: case 0x12: return r.raw4(n);
    case 0x0c: return r.v3s(n); case 0x0e: return r.v3s(n);
    case 0x10: { const rot = all(() => { const id = r.u8(); return id ? rotId(id) : Array.from({ length: 9 }, () => r.f32()); }), p = r.v3s(n); return rot.map((m, i) => ({ r: m, p: p[i] })); }
    case 0x13: return r.refs(n);
    case 0x1a: { const a = r.p; r.p += n * 3; return all((_, i) => [r.b[a + i] / 255, r.b[a + n + i] / 255, r.b[a + 2 * n + i] / 255]); }
    case 0x22: { const src = r.ints(n), m = r.u32(), uris = Array.from({ length: m }, () => r.str()); let k = 0; return src.map(s => s === 1 ? uris[k++] : ''); }
  }
  return null;
}

function binary(u8) {
  const r = new Rd(u8); r.p = 16; r.i32(); r.i32(); r.p += 8; const cls = {}, inst = {}, roots = [];
  while (r.p < u8.length) {
    const name = td.decode(u8.subarray(r.p, r.p + 4)).replace(/\0/g, ''); r.p += 4; const cl = r.u32(), dl = r.u32(); r.u32();
    let data = u8.subarray(r.p, r.p + (cl || dl)); r.p += cl || dl; if (name === 'END') break;
    if (cl) { if (data[0] === 0x28 && data[1] === 0xb5 && data[2] === 0x2f && data[3] === 0xfd) throw Error('zstd-compressed model'); data = lz4(data, dl); }
    const c = new Rd(data);
    if (name === 'INST') { const id = c.i32(), cn = c.str(); c.u8(); const n = c.i32(), refs = c.refs(n); cls[id] = refs; refs.forEach(x => inst[x] = { class: cn, props: {}, children: [] }); }
    else if (name === 'PROP') { const refs = cls[c.i32()], pn = c.str(), v = values(c, c.u8(), refs.length); v && refs.forEach((x, i) => inst[x].props[pn] = v[i]); }
    else if (name === 'PRNT') { c.u8(); const n = c.i32(), a = c.refs(n), b = c.refs(n); a.forEach((x, i) => b[i] >= 0 ? inst[b[i]].children.push(inst[x]) : roots.push(inst[x])); }
  }
  return roots;
}

function xml(s) {
  const un = t => t.replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&amp;/g, '&').trim();
  const root = { tag: '', kids: [], text: '', at: {} }, st = [root], re = /<(\/?)([\w:]+)([^>]*?)(\/?)>|<!\[CDATA\[[\s\S]*?\]\]>|[^<]+|<[^>]*>/g; let m;
  while ((m = re.exec(s))) { if (!m[2]) { st.at(-1).text += m[0]; continue; } if (m[1]) { if (st.length > 1) st.pop(); continue; } const n = { tag: m[2], kids: [], text: '', at: {} }; m[3].replace(/(\w+)="([^"]*)"/g, (_, k, v) => { n.at[k] = v; }); st.at(-1).kids.push(n); if (!m[4]) st.push(n); }
  const conv = n => { const o = { class: n.at.class, props: {}, children: [] }; for (const k of n.kids) { if (k.tag === 'Item') o.children.push(conv(k)); if (k.tag === 'Properties') for (const p of k.kids) { const f = {}; p.kids.forEach(q => f[q.tag] = q.tag === 'url' || q.tag === 'uri' ? un(q.text) : +q.text); const t = un(p.text), g = p.tag;
    o.props[p.at.name] = g === 'Content' ? f.url || f.uri || '' : g === 'Vector3' ? [f.X, f.Y, f.Z] : g === 'CoordinateFrame' ? { p: [f.X, f.Y, f.Z], r: [f.R00, f.R01, f.R02, f.R10, f.R11, f.R12, f.R20, f.R21, f.R22] } : g === 'string' ? t : g === 'bool' ? t === 'true' : g === 'Color3uint8' ? [t >> 16 & 255, t >> 8 & 255, t & 255].map(x => x / 255) : g === 'Color3' && 'R' in f ? [f.R, f.G, f.B] : isNaN(+t) ? t : +t; } } return o; };
  const rb = root.kids.find(k => k.tag === 'roblox'); return (rb ? rb.kids : []).filter(k => k.tag === 'Item').map(conv);
}
export function parseModel(buf) { const u = new Uint8Array(buf), h = td.decode(u.subarray(0, 8)); if (h === '<roblox!') return binary(u); if (/^\s*<(roblox|\?xml)/.test(td.decode(u.subarray(0, 40)))) return xml(td.decode(u)); throw Error('not a model: ' + h); }
export const walk = (roots, f) => roots.forEach(function g(i) { f(i); i.children.forEach(g); });
