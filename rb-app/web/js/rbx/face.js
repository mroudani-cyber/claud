// Expressions. Roblox heads that carry a face rig (FACS) are driven directly; every other head gets a drawn face.
import * as T from '../../vendor/three.module.min.js';

/** ARKit-style score -> Roblox FACS control */
const MAP = { jawOpen: 'c_JD', jawLeft: 'c_JL', jawRight: 'c_JR', mouthFunnel: 'c_FN', mouthPucker: 'c_PK', mouthLeft: 'c_ML', mouthRight: 'c_MR', mouthRollLower: 'c_LLS', mouthRollUpper: 'c_ULS', mouthShrugLower: 'c_CR', cheekPuff: 'l_CHP r_CHP', browInnerUp: 'l_IBR r_IBR' };
for (const [k, v] of Object.entries({ eyeBlink: 'EC', eyeWide: 'EULR', mouthSmile: 'LCP', mouthFrown: 'LCD', mouthStretch: 'LS', mouthDimple: 'DM', mouthUpperUp: 'ULR', mouthLowerDown: 'LLD', browDown: 'BL', browOuterUp: 'OBR', cheekSquint: 'CHR', noseSneer: 'NW' })) { MAP[k + 'Left'] = 'l_' + v; MAP[k + 'Right'] = 'r_' + v; }
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));

export function facsFace(f, bones) {             // bones: Map name -> { node, rest: Matrix4 }
  const ix = Object.fromEntries(f.controls.map((c, i) => [c, i])), n = f.m[0].cols, w = new Float32Array(n), e = new T.Euler(), q = new T.Quaternion(), p = new T.Vector3(), one = new T.Vector3(1, 1, 1), m = new T.Matrix4(), D = Math.PI / 180;
  const list = f.bones.map((b, r) => ({ r, b: bones.get(b) })).filter(x => x.b);
  return { kind: 'rig', set(s) {
    w.fill(0); const put = (k, v) => { if (k in ix) w[ix[k]] = clamp(v); };
    for (const k in MAP) for (const c of MAP[k].split(' ')) put(c, s[k] || 0);
    const h = (s.lookX || 0), v = (s.lookY || 0); put('c_ELL', -h); put('c_ELR', h); put('c_ELU', v); put('c_ELD', -v);
    const nc = f.controls.length; f.pairs.forEach(([a, b], i) => { if (nc + i < n) w[nc + i] = w[a] * w[b]; }); f.tri.forEach(([a, b, c], i) => { const j = nc + f.pairs.length + i; if (j < n) w[j] = w[a] * w[b] * w[c]; });
    for (const { r, b } of list) { const a = [0, 0, 0, 0, 0, 0]; for (let k = 0; k < 6; k++) { const M = f.m[k].o; for (let c = 0; c < n; c++) if (w[c]) a[k] += M[r * n + c] * w[c]; }
      m.compose(p.set(a[0], a[1], a[2]), q.setFromEuler(e.set(a[3] * D, a[4] * D, a[5] * D, 'XYZ')), one); b.node.matrix.multiplyMatrices(b.rest, m); b.node.matrixWorldNeedsUpdate = true; }
  } };
}

export function drawnFace() {
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'), t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4;
  const ink = '#16151a'; let last = '';
  const api = { kind: 'drawn', texture: t, set(s) {
    const r = k => Math.round((s[k] || 0) * 40) / 40, key = ['eyeBlinkLeft', 'eyeBlinkRight', 'eyeWideLeft', 'jawOpen', 'mouthSmileLeft', 'mouthSmileRight', 'mouthFrownLeft', 'mouthPucker', 'mouthFunnel', 'browInnerUp', 'browDownLeft', 'browDownRight', 'browOuterUpLeft', 'browOuterUpRight', 'lookX', 'lookY', 'cheekPuff', 'mouthLeft', 'mouthRight'].map(r).join(); if (key === last) return; last = key;
    g.clearRect(0, 0, 512, 512); g.lineCap = g.lineJoin = 'round';
    const lx = (s.lookX || 0) * 15, ly = -(s.lookY || 0) * 12; // the character's right eye is on the viewer's left
    for (const [sd, x] of [['Right', 160], ['Left', 352]]) {
      const open = clamp(1 - (s['eyeBlink' + sd] || 0) * 1.25) * (1 + .3 * (s['eyeWide' + sd] || 0)), sq = s['cheekSquint' + sd] || 0, h = 47 * open * (1 - sq * .25);
      g.fillStyle = g.strokeStyle = ink; if (h < 8) { g.lineWidth = 13; g.beginPath(); g.moveTo(x - 27, 210); g.quadraticCurveTo(x, 223, x + 27, 210); g.stroke(); }
      else { g.beginPath(); g.ellipse(x + lx, 208 + ly, 25, h, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(x + lx + 8, 208 + ly - h * .38, 7.5, Math.min(9, h * .25), 0, 0, 7); g.fill(); }
      const up = (s['browOuterUp' + sd] || 0) * 34 + (s.browInnerUp || 0) * 20, dn = (s['browDown' + sd] || 0) * 30, k = sd === 'Right' ? 1 : -1, y = 126 - up + dn * .6; g.strokeStyle = ink; g.lineWidth = 15; g.beginPath(); g.moveTo(x - k * 36, y + 6); g.quadraticCurveTo(x, y - 12 - up * .15, x + k * 34, y + dn - (s.browInnerUp || 0) * 22 + (s['browOuterUp' + sd] || 0) * 8); g.stroke();
    }
    const sr = (s.mouthSmileRight || 0) - (s.mouthFrownRight || 0), sl = (s.mouthSmileLeft || 0) - (s.mouthFrownLeft || 0), pk = Math.max(s.mouthPucker || 0, (s.mouthFunnel || 0) * .8), w = (62 + 24 * Math.max(0, (sl + sr) / 2) + 16 * (s.mouthStretchLeft || 0)) * (1 - pk * .6), jaw = clamp((s.jawOpen || 0) * 1.5), cx = 256 + ((s.mouthRight || 0) - (s.mouthLeft || 0)) * -30, cy = 344, yr = cy - sr * 30 - 4, yl = cy - sl * 30 - 4, mid = cy + 8 + (sl + sr) * 11;
    if (jaw > .07) { const b = mid + 18 + jaw * 92; const path = () => { g.beginPath(); g.moveTo(cx - w, yr); g.quadraticCurveTo(cx, mid, cx + w, yl); g.bezierCurveTo(cx + w * .92, b, cx - w * .92, b, cx - w, yr); g.closePath(); }; path(); g.fillStyle = '#3a1016'; g.fill(); g.save(); path(); g.clip(); g.fillStyle = '#f0606c'; g.beginPath(); g.ellipse(cx, mid + 30 + jaw * 62, w * .62, 30, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(cx - w, yr - 30); g.lineTo(cx + w, yl - 30); g.lineTo(cx + w, yl); g.quadraticCurveTo(cx, mid + 15, cx - w, yr); g.fill(); g.restore(); path(); g.strokeStyle = ink; g.lineWidth = 9; g.stroke(); }
    else { g.strokeStyle = ink; g.lineWidth = 14 + pk * 10; g.beginPath(); g.moveTo(cx - w, yr); g.quadraticCurveTo(cx, mid + 6, cx + w, yl); g.stroke(); }
    if ((s.cheekPuff || 0) > .2) { g.fillStyle = '#ff6b6b44'; for (const x of [110, 402]) { g.beginPath(); g.arc(x, 320, 40 * s.cheekPuff, 0, 7); g.fill(); } }
    t.needsUpdate = true;
  } }; api.set({ mouthSmileLeft: .45, mouthSmileRight: .45 }); return api;
}
