// Camera -> landmarks -> character pose. Everything runs on the device; frames are never stored or sent.
import * as T from '../vendor/three.module.min.js';
import { TREE } from './rbx/character.js';

let models;
export async function loadModels() {
  return models ??= (async () => {
    const { PoseLandmarker, FaceLandmarker } = await import('../vendor/mp/vision_bundle.mjs'), base = new URL('../vendor/mp/', import.meta.url).href, fs = { wasmLoaderPath: base + 'vision_wasm_internal.js', wasmBinaryPath: base + 'vision_wasm_internal.wasm' };
    const mk = async (K, file, o) => { for (const delegate of ['GPU', 'CPU']) try { return await K.createFromOptions(fs, { baseOptions: { modelAssetPath: base + file, delegate }, runningMode: 'VIDEO', ...o }); } catch (e) { if (delegate === 'CPU') throw e; } };
    return { pose: await mk(PoseLandmarker, 'pose.task', { numPoses: 1 }), face: await mk(FaceLandmarker, 'face.task', { numFaces: 1, outputFaceBlendshapes: true, outputFacialTransformationMatrixes: true }) };
  })().catch(e => { models = null; throw e; });
}

/** One Euro filter: steady when you hold still, quick when you move. */
class Euro { constructor(min = 1.4, beta = .5) { this.min = min; this.beta = beta; } a(c, dt) { const r = 2 * Math.PI * c * dt; return r / (r + 1); } next(x, dt) { if (this.x === undefined) { this.x = x; this.d = 0; return x; } const d = (x - this.x) / dt; this.d += this.a(1, dt) * (d - this.d); this.x += this.a(this.min + this.beta * Math.abs(this.d), dt) * (x - this.x); return this.x; } }
const V = () => new T.Vector3(), Q = () => new T.Quaternion(), ID = Q();
const SWAP = [0, 4, 5, 6, 1, 2, 3, 8, 7, 10, 9, 12, 11, 14, 13, 16, 15, 18, 17, 20, 19, 22, 21, 24, 23, 26, 25, 28, 27, 30, 29, 32, 31];
const flipName = k => k.replace(/Left|Right/, s => s === 'Left' ? 'Right' : 'Left');

export class Tracker {
  constructor() { this.f = Array.from({ length: 99 }, () => new Euro(1.5, 3)); this.fx = new Euro(1, 1); this.ff = {}; this.q = {}; this.mirror = true; this.seen = { body: false, face: false, legs: false }; this.expr = {}; this.last = 0; this.x = 0; }
  /** run the models on a video frame */
  read(video, now, M) {
    if (video.currentTime === this.vt || !video.videoWidth) return false; this.vt = video.currentTime; now = Math.max(now, (this.stamp || 0) + 1); this.stamp = now; const dt = Math.min(.2, Math.max(.008, (now - this.last) / 1000)); this.last = now;
    this.body(M.pose.detectForVideo(video, now), dt); this.faceIn(M.face.detectForVideo(video, now), dt); return true;
  }
  body(r, dt) {
    const w = r.worldLandmarks?.[0], n = r.landmarks?.[0]; this.seen.body = !!w; if (!w) { this.seen.legs = false; return; }
    const m = this.mirror; this.p = w.map((_, i) => { const s = w[m ? SWAP[i] : i], v = V(); v.set(this.f[i * 3].next((m ? 1 : -1) * s.x, dt), this.f[i * 3 + 1].next(-s.y, dt), this.f[i * 3 + 2].next(s.z, dt)); v.vis = s.visibility ?? 1; return v; });
    const q = i => n[i].x > -.02 && n[i].x < 1.02 && n[i].y > -.02 && n[i].y < 1.02; this.inside = n.map((_, i) => q(m ? SWAP[i] : i)); this.seen.hips = this.inside[23] && this.inside[24] && this.p[23].vis > .5 && this.p[24].vis > .5; this.seen.legs = this.seen.hips && [25, 26].every(i => this.inside[i] && this.p[i].vis > .5);
    const c = this.seen.hips ? (n[23].x + n[24].x) / 2 : (n[11].x + n[12].x) / 2; this.x = this.fx.next((c - .5) * (m ? 1 : -1), dt);
  }
  faceIn(r, dt) {
    const b = r.faceBlendshapes?.[0]?.categories, mx = r.facialTransformationMatrixes?.[0]?.data; this.seen.face = !!b; if (!b) return; const s = {}; for (const c of b) s[this.mirror ? flipName(c.categoryName) : c.categoryName] = c.score;
    s.lookX = (((s.eyeLookOutRight || 0) - (s.eyeLookInRight || 0)) + ((s.eyeLookInLeft || 0) - (s.eyeLookOutLeft || 0))) / 2; s.lookY = ((s.eyeLookUpLeft || 0) + (s.eyeLookUpRight || 0) - (s.eyeLookDownLeft || 0) - (s.eyeLookDownRight || 0)) / 2;
    for (const d of ['Left', 'Right']) s['browDown' + d] = Math.max(0, (s['browDown' + d] || 0) - .18 - .6 * (s['mouthSmile' + d] || 0)) * 1.25; // smiling also lowers the brows a little; don't read it as a frown
    for (const k in s) this.expr[k] = (this.ff[k] ??= new Euro(3, 3)).next(s[k], dt);
    if (mx) { const q = Q().setFromRotationMatrix(new T.Matrix4().extractRotation(new T.Matrix4().fromArray(mx))); /* face space (+z to camera) to character space (-z forward) */ this.head = this.mirror ? new T.Quaternion(-q.x, -q.y, q.z, q.w) : new T.Quaternion(-q.x, q.y, -q.z, q.w); }
  }
  /** world-space turn of every joint away from its rest pose */
  solve(ch) {
    const g = { LowerTorso: ID, UpperTorso: ID }, p = this.p, basis = (r, l, up) => { const x = V().subVectors(r, l).normalize(), y = up.clone().addScaledVector(x, -up.dot(x)).normalize(); return Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, V().crossVectors(x, y))); };
    if (this.seen.body && p) {
      const sm = V().addVectors(p[11], p[12]).multiplyScalar(.5), hm = V().addVectors(p[23], p[24]).multiplyScalar(.5), up = this.seen.hips ? V().subVectors(sm, hm).normalize() : new T.Vector3(0, 1, 0); g.UpperTorso = basis(p[12], p[11], up); g.LowerTorso = this.seen.hips ? basis(p[24], p[23], up) : Q().slerpQuaternions(ID, g.UpperTorso, .4);
      const limb = (s, a, b, c, d, e, names, ok, parent) => { let base = parent; const seg = [[a, b], [b, c], [d, e]]; names.forEach((nm, i) => { const n = s + nm, [f, t] = seg[i], see = ok && this.inside[t] && p[t].vis > .35; if (!see && i < 2) { g[n] = base; return; } const dir = (i === 2 && nm === 'Hand' ? V().addVectors(p[d], p[e]).multiplyScalar(.5).sub(p[c]) : V().subVectors(p[t], p[f])).normalize(); if (i === 2 && !see) { g[n] = base; return; } const r = ch.aim[n].clone().applyQuaternion(base); g[n] = Q().setFromUnitVectors(r, dir).multiply(base); if (nm === 'Hand') g[n] = Q().slerpQuaternions(base, g[n], .7); base = g[n]; }); };
      limb('Left', 11, 13, 15, 17, 19, ['UpperArm', 'LowerArm', 'Hand'], true, g.UpperTorso); limb('Right', 12, 14, 16, 18, 20, ['UpperArm', 'LowerArm', 'Hand'], true, g.UpperTorso);
      limb('Left', 23, 25, 27, 29, 31, ['UpperLeg', 'LowerLeg', 'Foot'], this.seen.legs, Q()); limb('Right', 24, 26, 28, 30, 32, ['UpperLeg', 'LowerLeg', 'Foot'], this.seen.legs, Q());
    } else { for (const s of ['Left', 'Right']) { for (const k of ['UpperLeg', 'LowerLeg', 'Foot']) g[s + k] = ID; const d = new T.Vector3(s === 'Left' ? -.14 : .14, -1, 0).normalize(); g[s + 'UpperArm'] = g[s + 'LowerArm'] = g[s + 'Hand'] = Q().setFromUnitVectors(ch.aim[s + 'UpperArm'], d); } }
    if (this.seen.body && !this.seen.face && p[0].vis > .5) { const mid = V().addVectors(p[7], p[8]).multiplyScalar(.5), f = V().subVectors(p[0], mid), yaw = Math.atan2(-f.x, -f.z); g.Head = Q().setFromEuler(new T.Euler(0, Math.max(-1.3, Math.min(1.3, yaw)), 0)); }
    else g.Head = this.seen.face && this.head ? this.head : Q().slerpQuaternions(ID, g.UpperTorso, .8); return g;
  }
  apply(ch, dt) {
    const g = this.solve(ch), k = 1 - Math.exp(-dt * 18), order = ['LowerTorso', ...TREE.map(t => t[0])], up = Object.fromEntries(TREE.map(t => [t[0], t[1]]));
    for (const n of order) { const t = g[n] || ID, c = this.q[n] ??= t.clone(); c.slerp(t, n === 'Head' || this.seen.body ? k : k * .4); const par = this.q[up[n]]; ch.joints[n].quaternion.copy(par ? par.clone().invert().multiply(c) : c); }
    if (!this.seen.face) for (const e in this.expr) this.expr[e] *= 1 - k * .3; ch.face.set(this.expr);
    // plant the lower foot on the floor, so squats and lifted knees read correctly
    const hip = ch.joints.LowerTorso; hip.position.copy(ch.rest.LowerTorso); hip.position.y = 0; ch.root.updateMatrixWorld(true); let low = Infinity; const v = V(), m = ch.root.matrixWorld.clone().invert(); for (const f of ch.feet) { v.setFromMatrixPosition(ch.joints[f.n].matrixWorld).applyMatrix4(m); low = Math.min(low, v.y - f.drop); }
    hip.position.y = -low; hip.position.x = this.x0 = (this.x0 ?? 0) + ((this.seen.body ? this.x * 4.5 : 0) - (this.x0 ?? 0)) * k;
  }
}
