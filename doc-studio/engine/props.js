// Props: everything that can stand in front of the camera. All drawn in code.
import * as THREE from 'three';
import { lensUniforms } from './engine.js';
import { rng, clamp } from './rig.js';

export const INK = '#1b1815', RED = '#d3202b', PAPER = '#e9e2d2';
export const FONT = {
  title: (px, w = 900) => `${w} ${px}px Archivo`,
  news: (px, w = 900) => `${w} ${px}px "Playfair Display"`,
  hand: (px) => `700 ${px}px Caveat`,
};

export function canvas(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d'); draw?.(g, w, h); return c;
}
export function texture(c, { repeat } = {}) {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.premultiplyAlpha = true; t.anisotropy = 1;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); }
  return t;
}

/* Flat layer material: soft key light plus lens-aware texture filtering, which
 * keeps strong defocus creamy instead of showing the individual lens samples. */
export const light = { uKey: { value: new THREE.Vector3(-3, 5, 7) } };
export function layerMaterial(map, { key = [-3, 5, 7], reach = 9, ambient = .22, warm = [1.12, 1, .86], power = 1.1, emissive = 0, opacity = 1, tint = [1, 1, 1], add = false } = {}) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: add ? THREE.OneFactor : THREE.OneMinusSrcAlphaFactor,
    uniforms: {
      ...lensUniforms, map: { value: map }, uOpacity: { value: opacity }, uEmis: { value: emissive }, uTint: { value: new THREE.Vector3(...tint) },
      uKey: { value: new THREE.Vector3(...key) }, uReach: { value: reach }, uAmb: { value: ambient }, uWarm: { value: new THREE.Vector3(...warm) }, uPow: { value: power },
      uClip: { value: new THREE.Vector4(-1, -1, 2, 2) }, uRep: { value: map?.repeat || new THREE.Vector2(1, 1) },
    },
    // Lighting and defocus vary slowly, so they are solved per vertex: ~5x faster on CPU renderers.
    vertexShader: `varying vec2 vUv, vMap; varying vec4 vLit; uniform vec2 uRep; uniform vec3 uKey,uWarm,uTint; uniform float uOpacity,uEmis,uReach,uAmb,uPow,uFocus,uLens,uProj,uRootN;
      void main(){ vUv=uv; vMap=uv*uRep; vec4 w=modelMatrix*vec4(position,1.); vec3 n=normalize(mat3(modelMatrix)*normal);
      vec3 L=uKey-w.xyz; float d=length(L), at=exp(-d*d/(uReach*uReach)*1.1)*2.2;
      vec3 lit=uEmis>.0001 ? vec3(uEmis) : uAmb*vec3(.72,.86,1.1)+uWarm*uPow*abs(dot(n,L/d))*at;
      vec4 v=viewMatrix*w; float coc=uLens*abs(1./max(-v.z,.05)-1./uFocus)*uProj;
      vLit=vec4(lit*uTint, log2(max(1., 2.6*coc/uRootN))); gl_Position=projectionMatrix*v; }`,
    fragmentShader: `varying vec2 vUv, vMap; varying vec4 vLit; uniform sampler2D map; uniform vec4 uClip; uniform float uOpacity;
      void main(){ if(vUv.x<uClip.x||vUv.y<uClip.y||vUv.x>uClip.z||vUv.y>uClip.w) discard;
        vec4 c=texture2D(map, vMap, vLit.w); gl_FragColor=vec4(c.rgb*vLit.rgb, c.a)*uOpacity; }`,
  });
}

export function layer(src, w, h, opt = {}) {
  const map = src.isTexture ? src : texture(src);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h, opt.seg || (opt.emissive ? 2 : 28), opt.seg || (opt.emissive ? 2 : 28)), layerMaterial(map, opt));
  m.set = (o) => { m.material.uniforms.uOpacity.value = o; m.visible = o > .002; return m; };
  m.clip = (a, b, c, d) => m.material.uniforms.uClip.value.set(a, b, c, d);
  m.at = (x, y, z, rx = 0, ry = 0, rz = 0) => { m.position.set(x, y, z); m.rotation.set(rx, ry, rz); return m; };
  return m;
}

let shadowTex;
export function shadow(w, h, soft = .5, o = .75) {
  shadowTex ||= texture(canvas(256, 256, (g) => { g.filter = 'blur(22px)'; g.fillStyle = '#000'; g.fillRect(64, 64, 128, 128); }));
  return layer(shadowTex, w * 2 * (1 + soft * .12), h * 2 * (1 + soft * .12), { opacity: o });
}
// A card pinned to a surface: the picture plus its own soft contact shadow.
export function card(src, w, h, opt = {}) {
  const g = new THREE.Group(), lift = opt.lift ?? .06;
  g.sh = shadow(w, h, 1, opt.shadow ?? .8).at(.5 * lift + .03, -.8 * lift - .04, -lift); g.face = layer(src, w, h, opt);
  g.add(g.sh, g.face);
  g.at = (x, y, z, rx = 0, ry = 0, rz = 0) => { g.position.set(x, y, z); g.rotation.set(rx, ry, rz); return g; };
  g.set = (o) => { g.face.set(o); g.sh.set(o * (opt.shadow ?? .8)); g.visible = o > .002; return g; };
  return g;
}

/* ---------- surfaces ---------- */
export function speckle(g, w, h, n, seed, col, a = .1, max = 1.6) {
  const r = rng(seed); g.fillStyle = col;
  for (let i = 0; i < n; i++) { g.globalAlpha = r() * a; const s = r() * max + .3; g.fillRect(r() * w, r() * h, s, s); }
  g.globalAlpha = 1;
}
export function blotch(g, w, h, n, seed, col, a = .06, max = .35) {
  const r = rng(seed);
  for (let i = 0; i < n; i++) {
    const x = r() * w, y = r() * h, s = (r() * max + .05) * w, q = g.createRadialGradient(x, y, 0, x, y, s);
    q.addColorStop(0, col); q.addColorStop(1, 'transparent'); g.globalAlpha = r() * a; g.fillStyle = q; g.fillRect(0, 0, w, h);
  }
  g.globalAlpha = 1;
}
export function fibres(g, w, h, n, seed, col, a = .12) {
  const r = rng(seed); g.strokeStyle = col; g.lineWidth = 1;
  for (let i = 0; i < n; i++) {
    const x = r() * w, y = r() * h, d = r() * 6.28, l = 8 + r() * 34;
    g.globalAlpha = r() * a; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(d) * l, y + Math.sin(d) * l, x + Math.cos(d + .7) * l * 1.5, y + Math.sin(d + .7) * l * 1.5); g.stroke();
  }
  g.globalAlpha = 1;
}
export function paper(g, w, h, seed = 1, base = PAPER) {
  g.fillStyle = base; g.fillRect(0, 0, w, h);
  blotch(g, w, h, 22, seed, '#7a5a2c', .16); blotch(g, w, h, 10, seed + 9, '#fffaf0', .3);
  fibres(g, w, h, w * h / 2600, seed + 1, '#5a4630'); speckle(g, w, h, w * h / 220, seed + 2, '#3a2c1c', .16);
  const r = rng(seed + 5); // creases
  for (let i = 0; i < 3; i++) {
    const y = h * (.2 + r() * .6), x = r() < .5 ? 0 : w * r() * .5; g.lineWidth = 2;
    for (const [c, o] of [['rgba(60,40,20,.13)', 0], ['rgba(255,255,255,.28)', 2]]) { g.strokeStyle = c; g.beginPath(); g.moveTo(x, y + o); g.lineTo(x + w * (.3 + r() * .6), y + o + (r() - .5) * h * .06); g.stroke(); }
  }
}
export const wood = (w = 2048, h = 2048, seed = 3, dark = '#241710', mid = '#4a3020') => canvas(w, h, (g) => {
  g.fillStyle = mid; g.fillRect(0, 0, w, h); const r = rng(seed), P = 6;
  for (let p = 0; p < P; p++) {
    const y0 = p * h / P, ph = h / P, s = r();
    g.save(); g.beginPath(); g.rect(0, y0, w, ph); g.clip();
    g.globalAlpha = .25 + s * .35; g.fillStyle = dark; g.fillRect(0, y0, w, ph);
    for (let i = 0; i < 120; i++) {
      g.globalAlpha = .04 + r() * .20; g.strokeStyle = r() < .7 ? '#130b06' : '#8a6040'; g.lineWidth = .6 + r() * 3.2;
      const y = y0 + r() * ph, a = r() * 22, f = 1 + r() * 2, q = r() * 6; g.beginPath();
      for (let x = 0; x <= w; x += 32) g.lineTo(x, y + Math.sin(x / w * 6.28 * f + q) * a * .5 + Math.sin(x / w * 21 + q) * 2); g.stroke();
    }
    g.restore(); g.globalAlpha = .9; g.fillStyle = '#080503'; g.fillRect(0, y0 - 2, w, 5); g.globalAlpha = .16; g.fillStyle = '#c99a6a'; g.fillRect(0, y0 + 3, w, 2);
  }
  g.globalAlpha = 1; speckle(g, w, h, 30000, seed + 7, '#000', .3, 2.2);
});
export const felt = (w = 2048, h = 2048, seed = 5, base = '#23262b') => canvas(w, h, (g) => {
  g.fillStyle = base; g.fillRect(0, 0, w, h); blotch(g, w, h, 18, seed, '#000', .4); fibres(g, w, h, 26000, seed, '#8b93a0', .16); speckle(g, w, h, 60000, seed, '#000', .4, 2);
});

/* ---------- pictures ---------- */
export function wrap(g, text, x, y, maxW, lh) {
  let line = ''; for (const word of text.split(' ')) { const n = line ? line + ' ' + word : word; if (g.measureText(n).width > maxW && line) { g.fillText(line, x, y); y += lh; line = word; } else line = n; }
  g.fillText(line, x, y); return y + lh;
}
export function columns(g, x, y, w, h, n, seed, lh = 15, col = INK) { // greeked body copy
  const r = rng(seed), gap = w * .035, cw = (w - gap * (n - 1)) / n; g.fillStyle = col;
  for (let c = 0; c < n; c++) for (let yy = y; yy < y + h; yy += lh) {
    let xx = x + c * (cw + gap); const end = xx + cw * (r() < .12 ? .3 + r() * .5 : 1);
    while (xx < end - 8) { const ww = Math.min(end - xx, 10 + r() * 46); g.globalAlpha = .62 + r() * .25; g.fillRect(xx, yy, ww - 6, lh * .42); xx += ww; }
  }
  g.globalAlpha = 1;
}
// Head-and-shoulders silhouette: a stand-in wherever a licensed photo would go.
export function person(g, x, y, s, { skin = '#0d0f13', rim = '#ff5a4a', fill = '#6f8fe0', hood = false } = {}) {
  const X = (v) => x + v * s, Yy = (v) => y + v * s;
  const body = () => { g.beginPath(); g.moveTo(X(-.66), Yy(1)); g.bezierCurveTo(X(-.64), Yy(.5), X(-.42), Yy(.44), X(-.15), Yy(.34)); g.lineTo(X(-.13), Yy(.1)); g.lineTo(X(.13), Yy(.1)); g.lineTo(X(.15), Yy(.34)); g.bezierCurveTo(X(.42), Yy(.44), X(.64), Yy(.5), X(.66), Yy(1)); g.closePath(); };
  const head = () => { g.beginPath(); if (hood) { g.moveTo(X(-.34), Yy(.42)); g.bezierCurveTo(X(-.42), Yy(-.02), X(-.30), Yy(-.42), X(0), Yy(-.45)); g.bezierCurveTo(X(.30), Yy(-.42), X(.42), Yy(-.02), X(.34), Yy(.42)); } else { g.moveTo(X(-.215), Yy(-.12)); g.bezierCurveTo(X(-.26), Yy(-.46), X(.26), Yy(-.48), X(.215), Yy(-.12)); g.bezierCurveTo(X(.255), Yy(-.12), X(.245), Yy(.03), X(.20), Yy(.02)); g.bezierCurveTo(X(.17), Yy(.17), X(.08), Yy(.235), X(0), Yy(.235)); g.bezierCurveTo(X(-.08), Yy(.235), X(-.17), Yy(.17), X(-.20), Yy(.02)); g.bezierCurveTo(X(-.245), Yy(.03), X(-.255), Yy(-.12), X(-.215), Yy(-.12)); } g.closePath(); };
  for (const [f, w] of [[body, .66], [head, hood ? .38 : .24]]) {
    g.save(); f(); g.fillStyle = skin; g.fill(); g.clip();
    const q = g.createLinearGradient(X(-w), 0, X(w), 0); q.addColorStop(0, fill); q.addColorStop(.42, fill + '00'); q.addColorStop(.56, rim + '00'); q.addColorStop(1, rim);
    g.strokeStyle = q; for (const [lw, a] of [[.17, .16], [.07, .4], [.022, .95]]) { g.globalAlpha = a; g.lineWidth = s * lw; g.filter = `blur(${s * lw * .3}px)`; f(); g.stroke(); }
    g.restore();
  }
  if (hood) { const q = g.createRadialGradient(x, Yy(.02), 0, x, Yy(.02), s * .3); q.addColorStop(0, '#000'); q.addColorStop(.8, '#000'); q.addColorStop(1, '#0000'); g.fillStyle = q; g.beginPath(); g.ellipse(x, Yy(0), s * .22, s * .3, 0, 0, 7); g.fill(); }
}
export function halftone(src, step = 7, ink = '#17130f', bg = null) {
  const w = src.width, h = src.height, d = src.getContext('2d').getImageData(0, 0, w, h).data;
  return canvas(w, h, (g) => {
    if (bg) { g.fillStyle = bg; g.fillRect(0, 0, w, h); } g.fillStyle = ink;
    for (let y = -h; y < h * 2; y += step) for (let x = -w; x < w * 2; x += step) {
      const px = (x - y) * .7071 + w / 2, py = (x + y) * .7071; if (px < 0 || py < 0 || px >= w || py >= h) continue;
      const i = ((py | 0) * w + (px | 0)) * 4, l = (d[i] * .3 + d[i + 1] * .59 + d[i + 2] * .11) / 255, r = step * .74 * Math.sqrt(clamp(1 - l)); if (r > .4) { g.beginPath(); g.arc(px, py, r, 0, 7); g.fill(); }
    }
  });
}
export const photo = (w, h, draw, { border = .045, seed = 4 } = {}) => canvas(w, h, (g) => {
  paper(g, w, h, seed, '#efeadf'); const b = w * border; g.save(); g.beginPath(); g.rect(b, b, w - 2 * b, h - 2 * b); g.clip(); g.translate(b, b); draw(g, w - 2 * b, h - 2 * b); g.restore();
});
export const bw = (src, contrast = 1.25) => canvas(src.width, src.height, (g) => { g.filter = `grayscale(1) contrast(${contrast})`; g.drawImage(src, 0, 0); });

/* ---------- type ---------- */
// Crops to the words, returns a layer whose height in world units matches `h` per line.
export function text(str, { font = FONT.title(200), h = 1, color = '#fff', stretch = 'normal', track = -.01, align = 'center', glow = null, box = null, pad = .35, lh = 1.02, under = null, maxW = 0, ...opt } = {}) {
  if (!str) str = ' ';
  const lines = str.split('\n'), px = +font.match(/(\d+)px/)[1];
  const set = (g) => { g.font = font; g.fontStretch = stretch; g.letterSpacing = `${track * px}px`; g.textBaseline = 'alphabetic'; };
  const probe = canvas(8, 8).getContext('2d'); set(probe);
  const tw = Math.max(...lines.map((l) => probe.measureText(l).width)), P = px * pad;
  const W = Math.ceil(tw + P * 2), H = Math.ceil(px * (.78 + (lines.length - 1) * lh) + P * 2 + (under ? px * .22 : 0));
  const c = canvas(W, H, (g) => {
    set(g);
    if (box) { g.fillStyle = box; g.beginPath(); g.roundRect(P * .35, P * .35, W - P * .7, H - P * .7, px * .08); g.fill(); }
    g.fillStyle = color; g.textAlign = align;
    const x = align === 'center' ? W / 2 : align === 'right' ? W - P : P;
    if (glow) { g.shadowColor = glow; g.shadowBlur = px * .32; }
    lines.forEach((l, i) => g.fillText(l, x, P + px * (.75 + i * lh)));
    if (under) { g.shadowBlur = 0; g.fillStyle = under; g.fillRect(P, H - P - px * .07, tw, px * .06); }
  });
  if (maxW && W / px * h > maxW) h = maxW * px / W; // long words shrink to fit the set
  const m = layer(c, W / px * h, H / px * h, { emissive: 1, ...opt }); m.w = W / px * h; m.h = H / px * h; m.pad = P / px * h; return m;
}

// A line of words that lands one word at a time.
export function words(str, o = {}) {
  const g = new THREE.Group(), h = o.h || 1; let x = 0; g.words = [];
  for (const w of str.split(' ')) {
    const hot = w.startsWith('*'), m = text(w.replaceAll('*', ''), { ...o, color: hot ? o.hot || RED : o.color }); const vis = m.w - 2 * m.pad;
    m.position.x = x + vis / 2; x += vis + h * (o.space ?? .24); g.words.push(m); g.add(m);
  }
  x -= h * (o.space ?? .24); for (const m of g.words) { m.position.x -= x / 2; m.x0 = m.position.x; }
  g.w = x; if (o.maxW && x > o.maxW) g.scale.setScalar(o.maxW / x);
  g.play = (t, at, ease, stagger = .09, dur = .55, out = 1e9) => g.words.forEach((m, i) => {
    const u = ease(clamp((t - at - i * stagger) / dur)), v = clamp((t - out - i * .03) / .25);
    m.position.y = (u - 1) * h * .35; m.position.z = (1 - u) * h * .9; m.set(clamp(u * 1.4) * (1 - v));
  });
  return g;
}

// Neat strip in a corner of the frame, glued to the lens. Used for sources.
export function lensLabel(scene, str, { x = -.86, y = -.80, size = .030, icon = RED } = {}) {
  const px = 64, probe = canvas(8, 8).getContext('2d'); probe.font = FONT.title(px, 600); const tw = probe.measureText(str).width;
  const W = Math.ceil(tw + px * 2.9), H = px * 1.8;
  const c = canvas(W, H, (g) => {
    g.fillStyle = icon; g.fillRect(0, 0, H, H); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(H * .37, H * .28); g.lineTo(H * .72, H * .5); g.lineTo(H * .37, H * .72); g.fill();
    g.fillStyle = '#0a0a0c'; g.fillRect(H, 0, W - H, H); g.strokeStyle = 'rgba(255,255,255,.75)'; g.lineWidth = 3; g.strokeRect(H, 1.5, W - H - 1.5, H - 3);
    g.fillStyle = '#fff'; g.font = FONT.title(px, 600); g.textBaseline = 'middle'; g.fillText(str, H + px * .5, H * .53);
  });
  const m = layer(c, 1, 1, { emissive: .85 }); m.renderOrder = 1e6; m.material.depthTest = false; scene.add(m);
  m.stick = (k, o) => { // keep pinned to the frame and exactly on the focus plane so it never blurs
    const d = k.focus, vh = 2 * d * 10.125 / k.mm, vw = vh * 16 / 9, hh = vh * size * 1.8, ww = hh * W / H;
    const e = new THREE.Euler(k.rot[0] * Math.PI / 180, k.rot[1] * Math.PI / 180, k.rot[2] * Math.PI / 180, 'YXZ');
    m.position.set(x * vw / 2 + ww / 2, y * vh / 2, -d).applyEuler(e).add(new THREE.Vector3(...k.pos)); m.rotation.copy(e); m.scale.set(ww, hh, 1);
    m.clip(-1, -1, o, 2); m.visible = o > .001;
  };
  return m;
}

// Marker / string / route that draws itself. pts: [[x,y,z],...]
export function stroke(pts, width, { color = RED, opt = {}, dash = 0, round = 160, flat = false } = {}) {
  const curve = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)), false, 'centripetal');
  const L = curve.getLength(), n = round, pos = [], uv = [], idx = [], nor = [], up = flat ? new THREE.Vector3(0, 1, 0) : new THREE.Vector3(0, 0, 1);
  for (let i = 0; i <= n; i++) {
    const p = curve.getPointAt(i / n), d = curve.getTangentAt(i / n), s = new THREE.Vector3().crossVectors(up, d).normalize().multiplyScalar(width / 2);
    pos.push(p.x + s.x, p.y + s.y, p.z + s.z, p.x - s.x, p.y - s.y, p.z - s.z); uv.push(i / n, 0, i / n, 1); nor.push(...up, ...up);
    if (i < n) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx);
  const tw = 2048, tex = texture(canvas(tw, 16, (c) => { c.fillStyle = color; if (!dash) c.fillRect(0, 1, tw, 14); else { const k = Math.round(L / dash); for (let i = 0; i < k; i++) c.fillRect(i / k * tw, 1, tw / k * .62, 14); } }));
  const m = new THREE.Mesh(g, layerMaterial(tex, opt)); m.frustumCulled = false; m.curve = curve; m.length = L;
  m.draw = (u, o = 1) => { m.material.uniforms.uClip.value.set(-1, -1, u, 2); m.material.uniforms.uOpacity.value = o; m.visible = u > .001 && o > .002; };
  m.draw(0); return m;
}

export function glowSprite(size, color = '#ff8a50', power = 1) {
  return layer(texture(canvas(256, 256, (g) => { const q = g.createRadialGradient(128, 128, 0, 128, 128, 128); q.addColorStop(0, color); q.addColorStop(.25, color + '66'); q.addColorStop(1, color + '00'); g.fillStyle = q; g.fillRect(0, 0, 256, 256); })), size, size, { emissive: power, add: true });
}

// Dust between lens and subject. Cheap, and the single best depth cue there is.
export function dust(n, box, seed = 2, size = .03, color = '#ffe9cc', power = .8) {
  const g = new THREE.Group(), r = rng(seed), proto = glowSprite(1, color, power);
  for (let i = 0; i < n; i++) {
    const m = proto.clone(); m.userData = { p: box.map(([a, b]) => a + (b - a) * r()), v: [r() - .5, r() * .5 - .1, r() - .5], k: r() * 9 };
    m.scale.setScalar(size * (.4 + r() * 1.4)); g.add(m);
  }
  g.update = (t) => g.children.forEach((m) => { const { p, v, k } = m.userData; m.position.set(p[0] + v[0] * t * .16 + Math.sin(t * .6 + k) * .06, p[1] + v[1] * t * .16, p[2] + v[2] * t * .16); });
  return g;
}

// Flat-wall sets: paint strictly back to front by z, whatever the camera angle.
export function stackByDepth(scene) {
  scene.updateMatrixWorld(true);
  scene.traverse((o) => { if (o.isMesh && o.renderOrder < 1e6 && o.material.transparent) { const b = new THREE.Box3().setFromObject(o); o.renderOrder = Math.round((b.min.z + b.max.z) * 500); } });
  return scene;
}
