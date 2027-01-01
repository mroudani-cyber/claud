// Reads Roblox mesh files v1 to v5 and the chunked v6/v7: geometry, skinning bones and the FACS face rig.
const td = new TextDecoder();
const zs = (u, p) => { let e = p; while (u[e]) e++; return td.decode(u.subarray(p, e)); };

function v1(s) {
  const k = /^version 1\.00/.test(s) ? .5 : 1, a = (s.match(/\[[^\]]*\]/g) || []).map(t => t.slice(1, -1).split(',').map(Number)), n = a.length / 3 | 0;
  const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv = new Float32Array(n * 2), idx = new Uint32Array(n);
  for (let i = 0; i < n; i++) { const [p, q, t] = [a[i * 3], a[i * 3 + 1], a[i * 3 + 2]]; for (let j = 0; j < 3; j++) { pos[i * 3 + j] = p[j] * k; nor[i * 3 + j] = q[j]; } uv[i * 2] = t[0]; uv[i * 2 + 1] = 1 - t[1]; idx[i] = i; }
  return { pos, nor, uv, idx };
}
function verts(d, p, n, size) {
  const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv = new Float32Array(n * 2);
  for (let i = 0; i < n; i++, p += size) { for (let j = 0; j < 3; j++) { pos[i * 3 + j] = d.getFloat32(p + j * 4, true); nor[i * 3 + j] = d.getFloat32(p + 12 + j * 4, true); } uv[i * 2] = d.getFloat32(p + 24, true); uv[i * 2 + 1] = d.getFloat32(p + 28, true); }
  return { pos, nor, uv };
}
const faces = (d, p, n) => { const a = new Uint32Array(n * 3); for (let i = 0; i < a.length; i++) a[i] = d.getUint32(p + i * 4, true); return a; };
const lodCut = (idx, l) => l.length > 1 && l[1] > 0 ? idx.subarray(l[0] * 3, l[1] * 3) : idx;

function skin(u, d, p, nv, nb, nameSize, nsub, env) {
  const names = p + nb * 60, bones = []; for (let i = 0; i < nb; i++) { const q = p + i * 60, f = k => d.getFloat32(q + k, true); bones.push({ name: zs(u, names + d.getUint32(q, true)), parent: d.getUint16(q + 4, true), r: [12, 16, 20, 24, 28, 32, 36, 40, 44].map(f), p: [48, 52, 56].map(f) }); }
  const sub = names + nameSize, si = new Uint16Array(nv * 4), sw = new Float32Array(nv * 4);
  for (let s = 0; s < nsub; s++) { const q = sub + s * 72, b = d.getUint32(q + 8, true), n = d.getUint32(q + 12, true); for (let v = b; v < b + n && v < nv; v++) { let t = 0; for (let j = 0; j < 4; j++) { const w = u[env + v * 8 + 4 + j], x = d.getUint16(q + 20 + u[env + v * 8 + j] * 2, true); if (w && x !== 65535) { si[v * 4 + j] = x; sw[v * 4 + j] = w; t += w; } } for (let j = 0; j < 4; j++) sw[v * 4 + j] /= t || 1; } }
  return { bones, si, sw, end: sub + nsub * 72 };
}
function facs(u, d, p) {
  const a = d.getUint32(p, true), b = d.getUint32(p + 4, true), c = d.getUint32(p + 8, true), two = d.getUint32(p + 16, true), three = d.getUint32(p + 20, true); p += 24;
  const list = (q, n) => td.decode(u.subarray(q, q + n)).split('\0').filter(Boolean), bones = list(p, a), controls = list(p + a, b); let q = p + a + b; const m = [];
  for (let k = 0; k < 6; k++) { const ver = d.getUint16(q, true), rows = d.getUint32(q + 2, true), cols = d.getUint32(q + 6, true); q += 10; const o = new Float32Array(rows * cols); if (ver === 1) for (let i = 0; i < o.length; i++, q += 4) o[i] = d.getFloat32(q, true); else { const lo = d.getFloat32(q, true), hi = d.getFloat32(q + 4, true); q += 8; for (let i = 0; i < o.length; i++, q += 2) o[i] = lo + d.getUint16(q, true) * (hi - lo) / 65535; } m.push({ rows, cols, o }); }
  q = p + a + b + c; const pairs = [], tri = []; for (let i = 0; i < two; i += 4) pairs.push([d.getUint16(q + i, true), d.getUint16(q + i + 2, true)]); q += two; for (let i = 0; i < three; i += 6) tri.push([0, 2, 4].map(j => d.getUint16(q + i + j, true)));
  return { bones, controls, m, pairs, tri };
}
let draco; const dracoLib = () => draco ??= new Promise((ok, no) => { const base = new URL('../../vendor/', import.meta.url).href, s = document.createElement('script'); s.src = base + 'draco_wasm_wrapper.js'; s.onload = () => self.DracoDecoderModule({ locateFile: f => base + f }).then(ok, no); s.onerror = () => no(Error('draco')); document.head.append(s); });
async function unpack(bytes) {
  const D = await dracoLib(), b = new D.DecoderBuffer(), dec = new D.Decoder(), m = new D.Mesh(); b.Init(new Int8Array(bytes), bytes.length); const st = dec.DecodeBufferToMesh(b, m); if (!st.ok()) throw Error('draco: ' + st.error_msg());
  const n = m.num_points(), f = m.num_faces(), read = (kind, k) => { const id = dec.GetAttributeId(m, kind), o = new Float32Array(n * k); if (id < 0) return o; const a = new D.DracoFloat32Array(); dec.GetAttributeFloatForAllPoints(m, dec.GetAttribute(m, id), a); for (let i = 0; i < o.length; i++) o[i] = a.GetValue(i); D.destroy(a); return o; };
  const idx = new Uint32Array(f * 3), t = new D.DracoInt32Array(); for (let i = 0; i < f; i++) { dec.GetFaceFromMesh(m, i, t); for (let j = 0; j < 3; j++) idx[i * 3 + j] = t.GetValue(j); }
  const r = { pos: read(D.POSITION, 3), nor: read(D.NORMAL, 3), uv: read(D.TEX_COORD, 2), idx }; [t, m, dec, b].forEach(x => D.destroy(x)); return r;
}
export async function parseMesh(buf) {
  const u = new Uint8Array(buf), d = new DataView(buf), ver = td.decode(u.subarray(8, 12)); if (td.decode(u.subarray(0, 7)) !== 'version') throw Error('not a mesh');
  if (ver[0] === '1') return v1(td.decode(u)); let p = u[12] === 13 ? 14 : 13; const h = p, V = +ver[0];
  if (V === 2 || V === 3) {
    const hs = d.getUint16(p, true), vs = u[p + 2], fs = u[p + 3]; let nl = 0, nv, nf; if (V === 2) { nv = d.getUint32(p + 4, true); nf = d.getUint32(p + 8, true); } else { nl = d.getUint16(p + 6, true); nv = d.getUint32(p + 8, true); nf = d.getUint32(p + 12, true); }
    p += hs; const m = verts(d, p, nv, vs); p += nv * vs; let idx = faces(d, p, nf); p += nf * fs; const l = []; for (let i = 0; i < nl; i++) l.push(d.getUint32(p + i * 4, true)); return { ...m, idx: lodCut(idx, l) };
  }
  if (V === 4 || V === 5) {
    const hs = d.getUint16(p, true), nv = d.getUint32(p + 4, true), nf = d.getUint32(p + 8, true), nl = d.getUint16(p + 12, true), nb = d.getUint16(p + 14, true), ns = d.getUint32(p + 16, true), nsub = d.getUint16(p + 20, true), ff = V === 5 ? d.getUint32(h + 24, true) : 0;
    p += hs; const m = verts(d, p, nv, 40); p += nv * 40; const env = p; if (nb) p += nv * 8; const idx = faces(d, p, nf); p += nf * 12; const l = []; for (let i = 0; i < nl; i++, p += 4) l.push(d.getUint32(p, true));
    const o = { ...m, idx: lodCut(idx, l) }; if (nb) { o.skin = skin(u, d, p, nv, nb, ns, nsub, env); if (ff === 1) o.facs = facs(u, d, o.skin.end); } return o;
  }
  let out = {}, lods = []; // chunked formats
  while (p + 16 <= u.length) { const n = td.decode(u.subarray(p, p + 8)).replace(/\0/g, ''), cv = d.getUint32(p + 8, true), sz = d.getUint32(p + 12, true); p += 16;
    if (n === 'COREMESH') { if (cv === 2) { Object.assign(out, await unpack(u.subarray(p + 4, p + 4 + d.getUint32(p, true)))); p += sz; continue; } const nv = d.getUint32(p, true), m = verts(d, p + 4, nv, 40), q = p + 4 + nv * 40; Object.assign(out, m, { idx: faces(d, q + 4, d.getUint32(q, true)) }); }
    if (n === 'LODS') { const k = d.getUint32(p + 3, true); for (let i = 0; i < k; i++) lods.push(d.getUint32(p + 7 + i * 4, true)); } p += sz; }
  if (!out.pos) throw Error('mesh ' + ver); out.idx = lodCut(out.idx, lods); return out;
}
