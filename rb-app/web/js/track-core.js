// The models. Takes a camera frame, returns plain numbers. Runs in a worker (track-worker.js), or on the page if workers can't.
const ROT = [[(x, y) => [x, y], (x, y) => [x, y]], [(x, y) => [y, 1 - x], (x, y) => [y, -x]], [(x, y) => [1 - x, 1 - y], (x, y) => [-x, -y]], [(x, y) => [1 - y, x], (x, y) => [-y, x]]]; // detector space back to camera space: [picture, metres]
export class Core {
  async init(mask) {
    const { PoseLandmarker, FaceLandmarker } = await import('../vendor/mp/vision_bundle.mjs'), base = new URL('../vendor/mp/', import.meta.url).href, fs = { wasmLoaderPath: base + 'vision_wasm_internal.js', wasmBinaryPath: base + 'vision_wasm_internal.wasm' };
    const mk = async (K, file, o) => { for (const delegate of ['GPU', 'CPU']) try { return await K.createFromOptions(fs, { baseOptions: { modelAssetPath: base + file, delegate }, runningMode: 'VIDEO', ...o }); } catch (e) { if (delegate === 'CPU') throw e; } };
    this.pose = await mk(PoseLandmarker, 'pose.task', { numPoses: 1, minPoseDetectionConfidence: .5, minPosePresenceConfidence: .55, minTrackingConfidence: .55, outputSegmentationMasks: !!mask }); this.mask = !!mask;
    this.face = await mk(FaceLandmarker, 'face.task', { numFaces: 1, outputFaceBlendshapes: true, outputFacialTransformationMatrixes: true });
    this.cv = new OffscreenCanvas(8, 8); this.g = this.cv.getContext('2d', { willReadFrequently: false }); this.fc = new OffscreenCanvas(320, 320); this.fg = this.fc.getContext('2d'); this.sm = new OffscreenCanvas(8, 8); this.sg = this.sm.getContext('2d', { willReadFrequently: true }); this.k = 0; this.lost = 0; this.t = 0;
  }
  async want(mask) { if (this.mask === !!mask) return; this.mask = !!mask; await this.pose.setOptions({ outputSegmentationMasks: this.mask }); }
  turn(g, c, w, h, k, im, x0 = 0, y0 = 0, iw = im.width, ih = im.height) { c.width = k & 1 ? h : w; c.height = k & 1 ? w : h; g.setTransform(...[[1, 0, 0, 1, 0, 0], [0, 1, -1, 0, h, 0], [-1, 0, 0, -1, w, h], [0, -1, 1, 0, 0, w]][k]); g.drawImage(im, x0, y0, iw, ih, 0, 0, w, h); g.setTransform(1, 0, 0, 1, 0, 0); }
  /** hint: quarter turns the body is expected to be rotated by, used to find it again in the middle of a flip */
  run(im, t, hint = 0) {
    t = this.t = Math.max(t, this.t + 1); const s = Math.min(1, 640 / Math.max(im.width, im.height)), w = Math.round(im.width * s), h = Math.round(im.height * s), out = { w: im.width, h: im.height, t };
    if (this.lost) this.k = this.lost === 1 ? (4 - hint) % 4 : (this.k + 1) % 4;
    this.turn(this.g, this.cv, w, h, this.k, im); const k = this.k, r = this.pose.detectForVideo(this.cv, t), n = r.landmarks?.[0], wl = r.worldLandmarks?.[0], [P, M] = ROT[k];
    if (n) { this.lost = 0; out.n = new Float32Array(132); out.p = new Float32Array(132); n.forEach((a, i) => { const [x, y] = P(a.x, a.y), b = wl[i], [X, Y] = M(b.x, b.y); out.n.set([x, y, a.z, a.visibility ?? 1], i * 4); out.p.set([X, Y, b.z, b.visibility ?? 1], i * 4); }); } else this.lost++;
    const seg = r.segmentationMasks?.[0]; if (seg) { const a = seg.getAsUint8Array(), sw = seg.width, sh = seg.height, W = k & 1 ? sh : sw, H = k & 1 ? sw : sh, q = Math.max(1, Math.round(Math.max(W, H) / 320)), mw = W / q | 0, mh = H / q | 0, m = new Uint8Array(mw * mh); for (let y = 0; y < mh; y++) for (let x = 0; x < mw; x++) { const X = x * q, Y = y * q, dx = [X, H - 1 - Y, W - 1 - X, Y][k], dy = [Y, X, H - 1 - Y, W - 1 - X][k]; m[y * mw + x] = a[dy * sw + dx]; } out.mask = { w: mw, h: mh, d: m }; } r.close?.();
    this.faceIn(im, t, k, out); if (this.mask) { out.shift = this.motion(im, out.mask); out.tone = this.tone; } return out;
  }
  faceIn(im, t, k, out) {
    // a small, far-away face is cropped from the full camera picture, so expressions stay readable at full-body distance
    const W = im.width, H = im.height; let c = null; if (out.n) { const g = i => [out.n[i * 4] * W, out.n[i * 4 + 1] * H], d = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), no = g(0), sh = [(g(11)[0] + g(12)[0]) / 2, (g(11)[1] + g(12)[1]) / 2], z = Math.max(d(g(7), g(8)), d(no, sh) * .85, d(g(2), g(5)) * 2) * 2.7, cx = (g(7)[0] + g(8)[0] + no[0]) / 3, cy = (g(7)[1] + g(8)[1] + no[1]) / 3; if (z < Math.min(W, H) * .8) { const o = this.crop; c = o && Math.hypot(o.x - cx, o.y - cy) < o.s * .13 && o.s / z < 1.35 && o.s / z > .75 ? o : { x: cx, y: cy, s: z }; } }
    this.crop = c; let src = this.cv; if (c) { this.turn(this.fg, this.fc, 320, 320, k, im, c.x - c.s / 2, c.y - c.s / 2, c.s, c.s); src = this.fc; }
    const r = this.face.detectForVideo(src, t), b = r.faceBlendshapes?.[0]?.categories, L = r.faceLandmarks?.[0]; if (!b) return; const a = src.width / src.height, D = (i, j) => Math.hypot((L[i].x - L[j].x) * a, L[i].y - L[j].y), gz = (o, i, c0) => { const ux = (L[c0].x - L[o].x) * a, uy = L[c0].y - L[o].y, l = ux * ux + uy * uy || 1; return (((L[i].x - L[o].x) * a) * ux + (L[i].y - L[o].y) * uy) / l - .5; };
    out.face = { b: Object.fromEntries(b.map(x => [x.categoryName, x.score])), m: Array.from(r.facialTransformationMatrixes[0].data), k, gaze: (gz(33, 468, 133) + gz(362, 473, 263)) / 2, gap: D(13, 14) / (D(61, 291) || 1), dir: c ? [(c.x / W - .5) * W / H, c.y / H - .5] : null };
  }
  /** how far the whole picture moved since the last frame, so a hand-held phone keeps a steady background */
  motion(im, mask) {
    const w = 80, h = Math.round(80 * im.height / im.width); if (this.sm.width !== w || this.sm.height !== h) { this.sm.width = w; this.sm.height = h; this.old = null; } this.sg.drawImage(im, 0, 0, w, h); const d = this.sg.getImageData(0, 0, w, h).data, a = new Uint8Array(w * h); for (let i = 0; i < a.length; i++) a[i] = (d[i * 4] * 3 + d[i * 4 + 1] * 6 + d[i * 4 + 2]) / 10; const c = [0, 0, 0]; for (let i = 0; i < d.length; i += 4) for (let j = 0; j < 3; j++) c[j] += d[i + j]; this.tone = c.map(x => x / a.length / 255);
    const o = this.old; this.old = a; if (!o) return [0, 0, 0]; const R = 6, skip = new Uint8Array(w * h); if (mask) for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) skip[y * w + x] = mask.d[(y * mask.h / h | 0) * mask.w + (x * mask.w / w | 0)] > 40;
    const E = (dx, dy) => { let s = 0, n = 0; for (let y = R; y < h - R; y += 2) for (let x = R; x < w - R; x += 2) { const i = y * w + x; if (skip[i]) continue; s += Math.abs(a[i] - o[(y + dy) * w + x + dx]); n++; } return n > 40 ? s / n : 1e3; };
    let bx = 0, by = 0, be = E(0, 0) - .15; for (let st = 3; st; st = st >> 1) for (let go = true, g = 0; go && g < 4; g++) { go = false; for (const [ux, uy] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, -1], [1, -1], [-1, 1]]) { const x = bx + ux * st, y = by + uy * st; if (Math.abs(x) > R || Math.abs(y) > R) continue; const e = E(x, y); if (e < be) { be = e; bx = x; by = y; go = true; } } }
    const sub = (l, c, r) => { const q = l - 2 * c + r; return q > .01 ? Math.max(-.5, Math.min(.5, .5 * (l - r) / q)) : 0; }; if (bx || by) { const c = E(bx, by); if (Math.abs(bx) < R) bx += sub(E(bx - 1, by), c, E(bx + 1, by)); if (Math.abs(by) < R) by += sub(E(Math.round(bx), by - 1), c, E(Math.round(bx), by + 1)); } return [bx / w, by / h, be];
  }
}
