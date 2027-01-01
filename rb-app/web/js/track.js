// Landmarks -> a believable character pose: filtering, joint limits, collisions, jumps and flips. Frames never leave the device.
import * as T from '../vendor/three.module.min.js';
import { TREE } from './rbx/character.js';

/* ---------- running the models ---------- */
let eng, page; // one engine for the whole app
export async function loadModels(mask) {
  if (eng) { eng.mask(mask); return eng; } const wait = {};
  try {
    const w = new Worker(new URL('./track-worker.js', import.meta.url)); await new Promise((ok, no) => { const tm = setTimeout(() => no(Error('slow')), 45000); w.onmessage = ({ data }) => { clearTimeout(tm); data.ready ? ok() : no(Error(data.error)); }; w.onerror = e => { clearTimeout(tm); no(Error(e.message)); }; w.postMessage({ init: true, mask }); });
    w.onmessage = ({ data }) => { const f = wait.f; wait.f = null; f?.(data.error ? null : data); if (data.error) console.warn('tracking', data.error); };
    return eng = { run: (im, t, hint) => new Promise(ok => { wait.f = ok; w.postMessage({ im, t, hint }, [im]); }), mask: m => w.postMessage({ mask: !!m }) };
  } catch (e) { console.info('tracking on the page', e.message); }
  const { Core } = await import('./track-core.js'); page = new Core(); await page.init(mask); return eng = { run: async (im, t, hint) => ({ ...page.run(im, t, hint), im }), mask: m => page.want(m) };
}

/* ---------- helpers ---------- */
/** One Euro filter: steady when you hold still, quick when you move. */
class Euro { constructor(min = 1.4, beta = .5) { this.min = min; this.beta = beta; } a(c, dt) { const r = 2 * Math.PI * c * dt; return r / (r + 1); } next(x, dt) { if (this.x === undefined || !isFinite(this.x)) { this.x = x; this.d = 0; return x; } const d = (x - this.x) / dt; this.d += this.a(1.5, dt) * (d - this.d); this.x += this.a(this.min + this.beta * Math.abs(this.d), dt) * (x - this.x); return this.x; } }
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), Q = () => new T.Quaternion(), ID = Q(), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (x, a, b) => { const t = cl((x - a) / (b - a)); return t * t * (3 - 2 * t); }, mid = (a, b) => V().addVectors(a, b).multiplyScalar(.5);
const SWAP = [0, 4, 5, 6, 1, 2, 3, 8, 7, 10, 9, 12, 11, 14, 13, 16, 15, 18, 17, 20, 19, 22, 21, 24, 23, 26, 25, 28, 27, 30, 29, 32, 31], flipName = k => k.replace(/Left|Right/, s => s === 'Left' ? 'Right' : 'Left');
const UP = Object.fromEntries(TREE.map(t => [t[0], t[1]])), ORDER = ['LowerTorso', ...TREE.map(t => t[0])];
/** raw model score -> full range of motion: [nothing below, full above] */
const GAIN = { eyeBlink: [.22, .62], eyeWide: [.04, .5], eyeSquint: [.35, .8], jawOpen: [.03, .55], mouthSmile: [.08, .75], mouthFrown: [.05, .4], mouthPucker: [.25, .9], mouthFunnel: [.08, .6], mouthStretch: [.15, .6], mouthUpperUp: [.12, .6], mouthLowerDown: [.12, .6], mouthPress: [.15, .7], mouthRoll: [.15, .7], browInnerUp: [.06, .7], browDown: [.12, .6], browOuterUp: [.08, .65], noseSneer: [.05, .4], cheekPuff: [.05, .4], cheekSquint: [.1, .6], mouthLeft: [.06, .5], mouthRight: [.06, .5], jawLeft: [.05, .5], jawRight: [.05, .5] };
export const FOV = 63;

export class Tracker {
  constructor() { this.mirror = true; this.ar = false; this.expr = {}; this.q = {}; this.base = {}; this.voice = 0; this.size = .22; this.reset(); }
  reset() { this.f = Array.from({ length: 99 }, () => new Euro(1.7, 3.2)); this.ff = {}; this.fx = new Euro(1, 1); this.ft = [new Euro(2, 3), new Euro(2, 3), new Euro(.7, .6)]; this.seen = { body: false, face: false, legs: false, hips: false }; this.head = null; this.g = null; this.spin = V(); this.x = 0; this.air = 0; this.vy = 0; this.floor = null; this.gone = 9; this.t = null; this.inside = []; }
  /** quarter turns to try first when the body was lost mid-flip */
  get hint() { if (!this.g) return 0; const u = V(0, 1, 0).applyQuaternion(this.g.LowerTorso), a = Math.atan2(u.x * (this.mirror ? 1 : -1), u.y); return ((Math.round(a / (Math.PI / 2)) % 4) + 4) % 4; }

  take(r, dt) {
    this.aspect = r.w / r.h; this.body(r, dt); this.faceIn(r.face, dt);
  }
  body(r, dt) {
    const { n, p: w } = r; if (!n) { this.seen.body = this.seen.legs = this.seen.hips = false; return; } const m = this.mirror, old = this.g;
    if (this.gone > .25) { this.f.forEach(f => { f.x = undefined; }); this.ft.forEach(f => { f.x = undefined; }); this.floor = null; } this.gone = 0; this.seen.body = true;
    this.p = Array.from({ length: 33 }, (_, i) => { const j = (m ? SWAP[i] : i) * 4, v = V((m ? 1 : -1) * w[j], -w[j + 1], w[j + 2]); v.x = this.f[i * 3].next(v.x, dt); v.y = this.f[i * 3 + 1].next(v.y, dt); v.z = this.f[i * 3 + 2].next(v.z, dt); v.vis = w[j + 3]; return v; });
    this.inside = this.p.map((_, i) => { const j = (m ? SWAP[i] : i) * 4; return n[j] > -.02 && n[j] < 1.02 && n[j + 1] > -.02 && n[j + 1] < 1.02; });
    const ok = (i, v = .5) => this.inside[i] && this.p[i].vis > v; this.seen.hips = ok(23) && ok(24); this.seen.legs = this.seen.hips && ok(25) && ok(26); this.seen.feet = this.seen.legs && (ok(27) || ok(28));
    const cx = this.seen.hips ? (n[92] + n[96]) / 2 : (n[44] + n[48]) / 2; this.x = this.fx.next((cx - .5) * (m ? 1 : -1), dt); this.place(n, dt); this.g = this.solve(); this.fresh = true;
    if (old) { const d = this.g.LowerTorso.clone().multiply(old.LowerTorso.clone().invert()); if (d.w < 0) d.set(-d.x, -d.y, -d.z, -d.w); const a = 2 * Math.acos(cl(d.w, -1, 1)), s = Math.sqrt(1 - d.w * d.w); const v = s > 1e-4 ? V(d.x / s, d.y / s, d.z / s).multiplyScalar(a / dt) : V(); if (v.length() < 25) this.spin.lerp(v, .45); }
  }
  /** where the body is in metres, by matching the 3D body to its picture */
  place(n, dt) {
    const f = .5 / Math.tan(FOV * Math.PI / 360), m = this.mirror, P = []; for (let i = 0; i < 33; i++) { const j = (m ? SWAP[i] : i) * 4, p = this.p[i]; if (!this.inside[i] || p.vis < .4 || this.seen.legs && i > 0 && i < 11) continue; P.push({ u: (n[j] - .5) * this.aspect * (m ? -1 : 1), v: .5 - n[j + 1], X: -p.x, Y: p.y, Z: p.z, w: p.vis * (i > 10 && i < 13 || i > 22 && i < 25 ? 3 : 1) }); } if (P.length < 4) return;
    // f(X+a) = u(Z+d), f(Y+b) = v(Z+d): eliminate a and b, solve for the distance d
    let W = 0, u = 0, v = 0, A = 0, B = 0; for (const p of P) { W += p.w; u += p.w * p.u; v += p.w * p.v; A += p.w * (p.u * p.Z - f * p.X); B += p.w * (p.v * p.Z - f * p.Y); } u /= W; v /= W; A /= W; B /= W; let num = 0, den = 1e-6; for (const p of P) { const du = p.u - u, dv = p.v - v; num -= p.w * (du * (p.u * p.Z - f * p.X - A) + dv * (p.v * p.Z - f * p.Y - B)); den += p.w * (du * du + dv * dv); }
    const d = this.ft[2].next(cl(num / den, .35, 12), dt); this.t = V(this.ft[0].next((A + u * d) / f, dt), this.ft[1].next((B + v * d) / f, dt), -d);
    // the floor is the lowest place the feet keep coming back to; anything above it is a jump
    if (this.seen.feet) { const low = Math.min(...[27, 28, 31, 32, 15, 16, 0].map(i => this.p[i].y - (i ? .04 : .12))) + this.t.y; this.floor = this.floor === null ? low : low < this.floor ? this.floor + (low - this.floor) * .5 : this.floor + Math.min(low - this.floor, dt * .06); const up = Math.max(0, low - this.floor - .05), was = this.air; this.air = up; this.vy += ((up - was) / dt - this.vy) * .5; } else this.air *= .8;
  }
  faceIn(c, dt) {
    this.seen.face = !!c; if (!c) return; const m = this.mirror, s = {};
    for (const k in c.b) s[m ? flipName(k) : k] = c.b[k];
    const look = ((s.eyeLookOutRight - s.eyeLookInRight) + (s.eyeLookInLeft - s.eyeLookOutLeft)) / 2, lookY = (s.eyeLookUpLeft + s.eyeLookUpRight - s.eyeLookDownLeft - s.eyeLookDownRight) / 2; for (const d of ['Left', 'Right']) s['browDown' + d] -= .5 * s['mouthSmile' + d];
    // learn your resting face, then stretch each movement to its full range
    for (const k in s) { const r = GAIN[k.replace(/(Left|Right|Lower|Upper)$/, '')] || GAIN[k]; if (!r) continue; let b = this.base[k] ?? Math.min(s[k], r[0]); b += (s[k] - b) * (s[k] < b ? .08 : .0015); this.base[k] = b = Math.min(b, r[0] + .12); s[k] = cl((s[k] - Math.max(b, r[0] * .5) - .02) / (r[1] - r[0])); }
    s.jawOpen = Math.max(s.jawOpen, cl((c.gap - .04) * 1.5)); if (Math.abs(s.eyeBlinkLeft - s.eyeBlinkRight) < .35) s.eyeBlinkLeft = s.eyeBlinkRight = Math.max(s.eyeBlinkLeft, s.eyeBlinkRight) * .6 + Math.min(s.eyeBlinkLeft, s.eyeBlinkRight) * .4; // small differences are noise, big ones are winks
    s.lookX = cl(look * .7 + c.gaze * (m ? 1 : -1) * 2.2, -1, 1); s.lookY = cl(lookY * 1.3, -1, 1); for (const k in s) this.expr[k] = (this.ff[k] ??= /Blink|jaw|Funnel|Pucker|Lower|Upper/.test(k) ? new Euro(5, 8) : new Euro(3, 4)).next(s[k], dt);
    const q = Q().setFromRotationMatrix(new T.Matrix4().extractRotation(new T.Matrix4().fromArray(c.m))); if (c.k) q.premultiply(Q().setFromAxisAngle(V(0, 0, 1), c.k * Math.PI / 2)); if (c.dir && this.ar) { const f = .5 / Math.tan(FOV * Math.PI / 360); q.premultiply(Q().setFromEuler(new T.Euler(Math.atan(-c.dir[1] / f), -Math.atan(c.dir[0] / f), 0, 'YXZ'))); }
    const h = m ? new T.Quaternion(-q.x, -q.y, q.z, q.w) : new T.Quaternion(-q.x, q.y, -q.z, q.w); this.head = this.head && this.headAge < .3 ? this.head.clone().slerp(h, cl(.35 + this.head.angleTo(h) * 3)) : h; this.headAge = 0; // picture space to character space
  }

  /** world-space turn of every joint away from its rest pose */
  solve() {
    const g = {}, p = this.p, s = this.seen, basis = (r, l, up) => { const x = V().subVectors(r, l).normalize(), y = up.clone().addScaledVector(x, -up.dot(x)).normalize(); return Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, V().crossVectors(x, y))); };
    // trust the hips only as far as the camera really sees them; a guessed hip used to tip the whole chest over
    const conf = s.hips ? ss(Math.min(p[23].vis, p[24].vis), .5, .9) * (s.legs ? 1 : .55) : 0, up = V().subVectors(mid(p[11], p[12]), mid(p[23], p[24])).normalize(); if (!s.legs) up.z *= .5; up.lerp(V(0, 1, 0), 1 - conf).normalize();
    g.UpperTorso = basis(p[12], p[11], up); g.LowerTorso = s.hips ? basis(p[24], p[23], up) : Q().slerpQuaternions(ID, g.UpperTorso, .4);
    const limb = (side, a, b, c, d, e, names, ok, base) => { const seg = [[a, b], [b, c], [d, e]]; names.forEach((nm, i) => { const n = side + nm, [f, t] = seg[i], see = ok && this.inside[t] && p[t].vis > .35; if (!see) { g[n] = base; return; } const dir = (nm === 'Hand' ? mid(p[d], p[e]).sub(p[c]) : V().subVectors(p[t], p[f])).normalize(); g[n] = { dir, base }; base = n; g[n].soft = nm === 'Hand' ? .7 : nm === 'Foot' ? .85 : 1; }); };
    limb('Left', 11, 13, 15, 17, 19, ['UpperArm', 'LowerArm', 'Hand'], true, 'UpperTorso'); limb('Right', 12, 14, 16, 18, 20, ['UpperArm', 'LowerArm', 'Hand'], true, 'UpperTorso');
    limb('Left', 23, 25, 27, 29, 31, ['UpperLeg', 'LowerLeg', 'Foot'], s.legs, 'LowerTorso'); limb('Right', 24, 26, 28, 30, 32, ['UpperLeg', 'LowerLeg', 'Foot'], s.legs, 'LowerTorso');
    if (p[0].vis > .5) { const q = g.UpperTorso.clone().invert(), f = V().subVectors(p[0], mid(p[7], p[8])).applyQuaternion(q), ears = V().subVectors(p[8], p[7]).applyQuaternion(q); this.guess = g.UpperTorso.clone().multiply(Q().setFromEuler(new T.Euler(cl(f.y / .1 * .5 + .15, -.5, .5), cl(Math.atan2(-f.x, -f.z), -1.2, 1.2), cl(Math.atan2(ears.y, Math.abs(ears.x) + .03), -.5, .5), 'YXZ'))); } return g;
  }
  /** turn limb directions into rotations for this character, then keep hands out of the chest and head */
  fit(ch, src) {
    const g = { LowerTorso: src.LowerTorso, UpperTorso: src.UpperTorso }, R = ch.rest, pos = {}; for (const n of ORDER) { if (g[n] || n === 'Head') continue; let e = src[n]; if (typeof e === 'string') g[n] = /UpperLeg/.test(n) && !this.seen.legs ? Q().setFromAxisAngle(V(0, 1, 0), 0) : (g[e] || ID).clone(); else if (e) { const b = g[e.base] || ID, r = ch.aim[n].clone().applyQuaternion(b); g[n] = Q().setFromUnitVectors(r, e.dir).multiply(b); if (e.soft < 1) g[n] = Q().slerpQuaternions(b, g[n], e.soft); } else g[n] = (g[UP[n]] || ID).clone(); }
    const raw = this.seen.face && this.head ? this.head : this.headAge < .25 && this.head ? this.head : this.seen.body ? this.guess || g.UpperTorso : ID, e = new T.Euler().setFromQuaternion(g.UpperTorso.clone().invert().multiply(raw), 'YXZ'); g.Head = g.UpperTorso.clone().multiply(Q().setFromEuler(new T.Euler(cl(e.x, -.62, .62), cl(e.y, -1.25, 1.25), cl(e.z, -.55, .55), 'YXZ')));
    const at = n => pos[n] ??= n === 'LowerTorso' ? V() : at(UP[n]).clone().add(V().subVectors(R[n], R[UP[n]]).applyQuaternion(g[UP[n]]));
    for (const s of ['Left', 'Right']) { const S = at(s + 'UpperArm').clone(), E = at(s + 'LowerArm').clone(), W = at(s + 'Hand').clone(), L1 = S.distanceTo(E), L2 = E.distanceTo(W); let hit = false, t = W.clone();
      for (const [n, c, h] of [['UpperTorso', V(0, .75, 0), V(1.34, 1.15, .92)], ['Head', V(0, .6, 0), V(1, .98, 1.02)]]) { const q = g[n], o = at(n).clone().add(c.clone().applyQuaternion(q)), l = t.clone().addScaledVector(V(0, -.25, 0).applyQuaternion(g[s + 'Hand']), .6).sub(o).applyQuaternion(q.clone().invert()), d = [h.x - Math.abs(l.x), h.y - Math.abs(l.y), h.z - Math.abs(l.z)]; if (d.some(x => x <= 0)) continue; const k = d[2] < d[0] + .5 ? 2 : 0, ax = k ? V(0, 0, l.z > .35 ? 1 : -1) : V(Math.sign(l.x) || 1, 0, 0), push = k ? h.z + (l.z > .35 ? -l.z : l.z) : d[0]; t.add(ax.applyQuaternion(q).multiplyScalar(push)); hit = true; }
      if (!hit) continue; const d = cl(t.distanceTo(S), Math.abs(L1 - L2) + .05, (L1 + L2) * .995), dir = V().subVectors(t, S).normalize(), pole = V().subVectors(E, S); pole.addScaledVector(dir, -pole.dot(dir)); if (pole.length() < .05) pole.set(s === 'Left' ? -.3 : .3, -1, .3); pole.normalize(); const a = (L1 * L1 - L2 * L2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, L1 * L1 - a * a)), E2 = S.clone().addScaledVector(dir, a).addScaledVector(pole, h), W2 = S.clone().addScaledVector(dir, d); const turn = (n, a0, a1, b0, b1) => { const q = Q().setFromUnitVectors(V().subVectors(a1, a0).normalize(), V().subVectors(b1, b0).normalize()); g[n] = q.multiply(g[n]); }; turn(s + 'UpperArm', S, E, S, E2); turn(s + 'LowerArm', E, W, E2, W2); }
    return g;
  }
  idle(ch) { const g = { LowerTorso: ID, UpperTorso: ID, Head: this.seen.face && this.head ? this.head : ID }; for (const s of ['Left', 'Right']) { for (const k of ['UpperLeg', 'LowerLeg', 'Foot']) g[s + k] = ID; g[s + 'UpperArm'] = g[s + 'LowerArm'] = g[s + 'Hand'] = Q().setFromUnitVectors(ch.aim[s + 'UpperArm'], V(s === 'Left' ? -.14 : .14, -1, 0).normalize()); } return g; }

  apply(ch, dt) {
    dt = Math.max(dt, 1e-3); this.headAge = (this.headAge ?? 9) + dt; if (!this.seen.body) this.gone += dt; let want;
    if (this.seen.body) { if (this.fresh || this.fitFor !== ch) { this.now = this.fit(ch, this.g); this.fresh = false; this.fitFor = ch; } else this.now.Head = this.fit(ch, this.g).Head; want = this.now; }
    else if (this.now && this.fitFor === ch && this.gone < .7 && (this.spin.length() > 3 || this.air > .08)) { // lost in the air: keep the spin going and let gravity act until the camera finds you again
      const a = this.spin.length() * dt; if (a > 1e-4) { const q = Q().setFromAxisAngle(this.spin.clone().normalize(), a); for (const n in this.now) this.now[n] = q.clone().multiply(this.now[n]); if (this.g) this.g = { ...this.g, LowerTorso: q.clone().multiply(this.g.LowerTorso) }; } this.vy -= 9.81 * dt; this.air = Math.max(0, this.air + this.vy * dt); if (!this.air) this.vy = 0; want = this.now; }
    else { want = this.idle(ch); if (this.gone > .7) { this.air = 0; this.spin.set(0, 0, 0); } }
    const sharp = this.ar ? 48 : 24, k = 1 - Math.exp(-dt * sharp), kk = this.seen.body || want === this.now ? k : 1 - Math.exp(-dt * 7);
    for (const n of ORDER) { const t = want[n] || ID, c = this.q[n] ??= t.clone(); c.slerp(t, n === 'Head' && this.seen.face ? k : kk); const par = this.q[UP[n]]; ch.joints[n].quaternion.copy(par ? par.clone().invert().multiply(c) : c); }
    // blocky heads are as deep as they are tall: lift the head as it tips so the chin rests on the chest instead of sinking in
    const hq = ch.joints.Head.quaternion, e = new T.Euler().setFromQuaternion(hq, 'YXZ'); ch.joints.Head.position.subVectors(ch.rest.Head, ch.rest[UP.Head]); ch.joints.Head.position.y += .52 * Math.abs(Math.sin(e.x)) + .46 * Math.abs(Math.sin(e.z)); ch.joints.Head.position.z -= .16 * Math.max(0, -Math.sin(e.x));
    if (!this.seen.face) { const d = Math.exp(-dt * 6); for (const x in this.expr) this.expr[x] *= d; if (this.seen.body) this.expr.jawOpen = Math.max(this.expr.jawOpen || 0, this.voice); } ch.face.set(this.expr);
    // rest the lowest point on the floor, then lift by the height of the jump
    const hip = ch.joints.LowerTorso; hip.position.set(ch.rest.LowerTorso.x, 0, ch.rest.LowerTorso.z); ch.root.updateMatrixWorld(true); const inv = ch.root.matrixWorld.clone().invert(), v = V(); let low = Infinity; for (const f of ch.feet) { v.setFromMatrixPosition(ch.joints[f.n].matrixWorld).applyMatrix4(inv); low = Math.min(low, v.y - f.drop); } const tip = V(0, 1, 0).applyQuaternion(this.q.LowerTorso).y; if (tip < .5) for (const [n, y, r] of [['LeftHand', -.3, .3], ['RightHand', -.3, .3], ['Head', .6, .62]]) { v.set(0, y, 0).applyMatrix4(ch.joints[n].matrixWorld).applyMatrix4(inv); low = Math.min(low, v.y - r); }
    this.low = this.low === undefined ? low : this.low + (low - this.low) * (1 - Math.exp(-dt * 30)); hip.position.y = -this.low + (this.ar ? 0 : Math.min(3.2, this.air / .3)); hip.position.x = this.x0 = (this.x0 ?? 0) + ((this.seen.body && !this.ar ? this.x * 4.5 : 0) - (this.x0 ?? 0)) * (1 - Math.exp(-dt * 14)); this.sway(ch, dt);
  }
  /** put the character exactly where you are in the picture */
  stand(ch, dt) {
    if (!this.t || !this.p) return false; const s = this.size += ((this.seen.legs ? .318 : this.seen.hips ? .215 : .18) - this.size) * (1 - Math.exp(-dt * 3)); ch.root.scale.setScalar(s); ch.root.position.set(0, 0, 0); ch.root.updateMatrixWorld(true); const at = (n, y = 0) => V(0, y, 0).applyMatrix4(ch.joints[n].matrixWorld), P = this.p, deep = this.seen.legs ? 1 : .2, real = v => V(-v.x + this.t.x, v.y + this.t.y, -v.z * deep + this.t.z), L = [[mid(P[7], P[8]), at('Head', .6), this.inside[0] ? this.seen.legs ? 1 : 3 : .2], [mid(P[11], P[12]), at('Head', -.1), 1]]; if (this.seen.hips) L.push([mid(P[23], P[24]), at('LowerTorso'), 2]); if (this.seen.legs) L.push([mid(P[27], P[28]), mid(at('LeftFoot'), at('RightFoot')), 1.5]);
    const o = V(); let w = 0; for (const [r, c, k] of L) { o.addScaledVector(real(r).sub(c), k); w += k; } o.multiplyScalar(1 / w); this.o = this.o && this.gone < .3 ? this.o.lerp(o, 1 - Math.exp(-dt * 48)) : o; ch.root.position.copy(this.o); return true;
  }
  /** springs for anything that hangs off the body */
  sway(ch, dt) {
    for (const s of ch.soft || []) { const q = ch.joints[s.joint].getWorldQuaternion(Q()), p = ch.joints[s.joint].getWorldPosition(V()).multiplyScalar(1 / ch.root.scale.x); if (s.q && dt < .09) { const d = q.clone().multiply(s.q.clone().invert()); if (d.w < 0) d.set(-d.x, -d.y, -d.z, -d.w); const w = V(d.x, d.y, d.z).multiplyScalar(2 / dt), lin = p.clone().sub(s.p).multiplyScalar(1 / dt), acc = w.clone().sub(s.w), la = lin.clone().sub(s.l); s.w = w; s.l = lin; const inv = q.clone().invert(), kick = acc.applyQuaternion(inv).multiplyScalar(-.55); la.applyQuaternion(inv); kick.x -= la.z * .09; kick.z += la.x * .09; kick.clampLength(0, 6); s.v.add(kick); const n = Math.ceil(dt / .008), h = dt / n; for (let i = 0; i < n; i++) { s.v.addScaledVector(s.a, -140 * h).multiplyScalar(1 - 9 * h); s.a.addScaledVector(s.v, h); } s.a.clampLength(0, s.max); const a = s.a.length(); s.node.quaternion.setFromAxisAngle(a > 1e-5 ? s.a.clone().divideScalar(a) : V(1, 0, 0), a); } else { s.w = V(); s.l = V(); s.v ??= V(); s.a ??= V(); } s.q = q; s.p = p; }
  }
}
