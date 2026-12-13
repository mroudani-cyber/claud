/* Faris 4 — 3D arena.
   Real CC0 scans from Poly Haven (sky HDRI, sand and grass PBR textures, see assets/CREDITS.txt),
   procedural horse and rider, cannon-es physics, joystick riding with a path guide and precision score.
   mount(el, {AL, letters}) returns a runner: place, run, clear, stop (autoplay, same as 2D),
   ride / unride / skip (joystick mode), setCam, setGuide, destroy. */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import * as CANNON from 'cannon-es';

const ASSET = n => new URL('./assets/' + n, import.meta.url).href;

/* ---------- noise ---------- */
function rng(seed) { return () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296); }
function valueNoise(seed = 1) {
  const r = rng(seed), N = 256, perm = new Uint8Array(512), val = new Float32Array(N);
  for (let i = 0; i < N; i++) { perm[i] = i; val[i] = r(); }
  for (let i = N - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [perm[i], perm[j]] = [perm[j], perm[i]]; }
  for (let i = 0; i < N; i++) perm[i + N] = perm[i];
  const s = t => t * t * (3 - 2 * t);
  const n2 = (x, y) => {
    const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi, X = xi & 255, Y = yi & 255;
    const a = val[perm[X + perm[Y]]], b = val[perm[X + 1 + perm[Y]]], c = val[perm[X + perm[Y + 1]]], d = val[perm[X + 1 + perm[Y + 1]]];
    const u = s(xf), v = s(yf); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
  };
  return (x, y, oct = 4) => { let f = 0, amp = .5, fr = 1; for (let o = 0; o < oct; o++) { f += amp * n2(x * fr, y * fr); amp *= .5; fr *= 2.03; } return f; };
}
const noise = valueNoise(7);

/* ---------- canvas textures ---------- */
function canvasTex(size, paint, { srgb = true, repeat = [1, 1] } = {}) {
  const c = document.createElement('canvas'); c.width = c.height = size;
  const g = c.getContext('2d'); paint(g, size);
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeat[0], repeat[1]); t.anisotropy = 8;
  return t;
}
function pixels(size, fn) {
  return (g) => {
    const img = g.createImageData(size, size), d = img.data;
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
      const [r, gg, b] = fn(x, y), k = (y * size + x) * 4; d[k] = r; d[k + 1] = gg; d[k + 2] = b; d[k + 3] = 255;
    }
    g.putImageData(img, 0, 0);
  };
}
const tileN = (x, y, s, f, o) => { /* seamless fbm by blending 4 offsets */
  const u = x / s, v = y / s, a = noise(u * f, v * f, o), b = noise((u - 1) * f, v * f, o), c = noise(u * f, (v - 1) * f, o), d = noise((u - 1) * f, (v - 1) * f, o);
  return a * (1 - u) * (1 - v) + b * u * (1 - v) + c * (1 - u) * v + d * u * v;
};
function sandMaps(AL) {
  const S = 512;
  const grain = (x, y) => { const n = tileN(x, y, S, 24, 4), fine = tileN(x, y, S, 140, 2), rake = Math.sin(y / S * Math.PI * 2 * 64 + n * 3) * .5 + .5; return [n, fine, rake]; };
  const cache = new Float32Array(S * S * 3);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const [a, b, c] = grain(x, y), k = (y * S + x) * 3; cache[k] = a; cache[k + 1] = b; cache[k + 2] = c; }
  const at = (x, y) => { const k = (y * S + x) * 3; return [cache[k], cache[k + 1], cache[k + 2]]; };
  const rep = [3, 3 * AL / 20];
  const map = canvasTex(S, pixels(S, (x, y) => { const [n, f, r] = at(x, y), l = .78 + n * .22 + f * .12 - r * .05; return [222 * l, 191 * l, 142 * l]; }), { repeat: rep });
  const bump = canvasTex(S, pixels(S, (x, y) => { const [n, f, r] = at(x, y), v = 255 * (f * .6 + r * .3 + n * .1); return [v, v, v]; }), { srgb: false, repeat: rep });
  return { map, bump };
}
function grassMaps() {
  const S = 512;
  const map = canvasTex(S, g => {
    pixels(S, (x, y) => { const n = tileN(x, y, S, 10, 5), f = tileN(x, y, S, 90, 2), l = .62 + n * .5 + f * .2; return [70 * l, 118 * l, 48 * l]; })(g);
    const r = rng(3); g.globalAlpha = .35;
    for (let i = 0; i < 9000; i++) { const x = r() * S, y = r() * S, h = 3 + r() * 7; g.strokeStyle = r() > .5 ? '#86b056' : '#3e6a2a'; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - .5) * 2, y - h); g.stroke(); }
  }, { repeat: [60, 60] });
  return { map };
}
function coatMaps() {
  const S = 256;
  const map = canvasTex(S, pixels(S, (x, y) => { const n = tileN(x, y, S, 6, 4), h = tileN(x, y, S, 70, 2), l = .82 + n * .3 + h * .08; return [112 * l, 62 * l, 32 * l]; }));
  const rough = canvasTex(S, pixels(S, (x, y) => { const v = 90 + tileN(x, y, S, 50, 3) * 120; return [v, v, v]; }), { srgb: false });
  return { map, rough };
}
function letterTex(l) {
  return canvasTex(128, g => {
    g.fillStyle = '#fbf8f1'; g.fillRect(0, 0, 128, 128);
    g.strokeStyle = '#1b2a6b'; g.lineWidth = 8; g.strokeRect(4, 4, 120, 120);
    g.fillStyle = '#14110f'; g.font = '700 86px Outfit, Inter, Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(l, 64, 70);
  });
}
function decalTex(l) {
  return canvasTex(128, g => {
    g.clearRect(0, 0, 128, 128); g.fillStyle = 'rgba(255,255,255,.55)'; g.beginPath(); g.arc(64, 64, 58, 0, 7); g.fill();
    g.fillStyle = 'rgba(40,24,12,.85)'; g.font = '700 70px Outfit, Inter, Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(l, 64, 68);
  });
}

/* ---------- horse + rider (procedural, +Z forward) ---------- */
function makeHorse() {
  const coat = coatMaps();
  const M = {
    coat: new THREE.MeshStandardMaterial({ map: coat.map, roughnessMap: coat.rough, roughness: .55, metalness: 0, envMapIntensity: .5 }),
    dark: new THREE.MeshStandardMaterial({ color: 0x1d120b, roughness: .6, envMapIntensity: .4 }),
    hoof: new THREE.MeshStandardMaterial({ color: 0x2a2420, roughness: .4 }),
    sock: new THREE.MeshStandardMaterial({ color: 0xf2ece2, roughness: .8 }),
    pad: new THREE.MeshStandardMaterial({ color: 0xf7f5f0, roughness: .85 }),
    leather: new THREE.MeshStandardMaterial({ color: 0x24150d, roughness: .35, envMapIntensity: .8 }),
    jacket: new THREE.MeshStandardMaterial({ color: 0x1b2440, roughness: .7 }),
    breeches: new THREE.MeshStandardMaterial({ color: 0xf3f1ea, roughness: .8 }),
    boot: new THREE.MeshStandardMaterial({ color: 0x0d0c0c, roughness: .25, envMapIntensity: 1 }),
    skin: new THREE.MeshStandardMaterial({ color: 0xd9a77f, roughness: .7 }),
    helmet: new THREE.MeshStandardMaterial({ color: 0x111318, roughness: .3, envMapIntensity: 1 }),
  };
  const mesh = (geo, mat, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; return m; };
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);

  // torso: lathe profile along Z (barrel, chest, quarters)
  const prof = [[0, -1.05], [.2, -1.02], [.36, -.9], [.44, -.6], [.43, -.2], [.41, .2], [.42, .55], [.36, .85], [.22, 1.02], [0, 1.08]].map(([r, z]) => new THREE.Vector2(r, z));
  const torsoGeo = new THREE.LatheGeometry(prof, 28); torsoGeo.rotateX(Math.PI / 2);
  const torso = mesh(torsoGeo, M.coat, 0, 1.28, 0); torso.scale.set(.82, 1, 1); body.add(torso);
  for (const x of [-.12, .12]) { const q = mesh(new THREE.SphereGeometry(.34, 24, 16), M.coat, x, 1.36, -.6); q.scale.set(1, 1.05, 1.25); body.add(q); }
  const croup = mesh(new THREE.SphereGeometry(.3, 20, 14), M.coat, 0, 1.5, -.55); croup.scale.set(1.05, .7, 1.5); body.add(croup);

  // neck + head
  const neck = new THREE.Group(); neck.position.set(0, 1.42, .82); neck.rotation.x = .78; body.add(neck);
  const neckGeo = new THREE.CylinderGeometry(.12, .29, 1.0, 20, 1); neckGeo.translate(0, .5, 0);
  const nm = mesh(neckGeo, M.coat); nm.scale.set(.7, 1, 1.25); neck.add(nm);
  const mane = mesh(new THREE.BoxGeometry(.035, .74, .06), M.dark, 0, .44, -.2); mane.rotation.x = -.14; neck.add(mane);
  const head = new THREE.Group(); head.position.set(0, .96, .02); head.rotation.x = 1.85; neck.add(head);
  const headProf = [[0, 0], [.11, .03], [.13, .13], [.11, .3], [.085, .46], [.08, .56], [0, .6]].map(([r, y]) => new THREE.Vector2(r, y));
  const hg = new THREE.LatheGeometry(headProf, 18); const hm = mesh(hg, M.coat); hm.scale.set(.75, 1, 1.15); head.add(hm);
  const ear = new THREE.ConeGeometry(.04, .14, 8);
  const e1 = mesh(ear, M.coat, -.07, -.02, -.08), e2 = mesh(ear, M.coat, .07, -.02, -.08); e1.rotation.x = e2.rotation.x = Math.PI - .5; head.add(e1, e2);
  const eye = new THREE.SphereGeometry(.028, 10, 8);
  head.add(mesh(eye, M.dark, -.095, .15, .03), mesh(eye, M.dark, .095, .15, .03));
  head.add(mesh(new THREE.SphereGeometry(.075, 14, 10), M.dark, 0, .56, .02)); // muzzle

  // legs: hip pivot -> knee pivot -> cannon + hoof
  const legs = [];
  const mkLeg = (x, z, front, white) => {
    const hip = new THREE.Group(); hip.position.set(x, 1.08, z); body.add(hip);
    const up = new THREE.CylinderGeometry(front ? .1 : .13, .07, .52, 12); up.translate(0, -.26, 0); hip.add(mesh(up, M.coat));
    const knee = new THREE.Group(); knee.position.y = -.52; hip.add(knee);
    const low = new THREE.CylinderGeometry(.055, .05, .44, 10); low.translate(0, -.22, 0); knee.add(mesh(low, white ? M.sock : M.dark));
    knee.add(mesh(new THREE.SphereGeometry(.065, 10, 8), M.dark, 0, 0, 0));
    const hoof = new THREE.CylinderGeometry(.06, .08, .1, 12); hoof.translate(0, -.49, 0); knee.add(mesh(hoof, M.hoof));
    legs.push({ hip, knee, front });
  };
  mkLeg(-.21, .62, true, false); mkLeg(.21, .62, true, false); mkLeg(-.2, -.7, false, true); mkLeg(.2, -.7, false, false);

  // tail
  const tailCurve = new THREE.CatmullRomCurve3([new THREE.Vector3(0, 1.48, -1.02), new THREE.Vector3(0, 1.3, -1.2), new THREE.Vector3(0, .95, -1.22), new THREE.Vector3(0, .62, -1.14)]);
  const tail = mesh(new THREE.TubeGeometry(tailCurve, 20, .07, 8), M.dark); body.add(tail);

  // tack
  body.add(mesh(new THREE.BoxGeometry(.9, .04, .72), M.pad, 0, 1.66, .08));
  const saddle = mesh(new THREE.CylinderGeometry(.3, .3, .62, 16, 1, false, 0, Math.PI), M.leather, 0, 1.62, .08); saddle.rotation.z = Math.PI / 2; saddle.rotation.y = Math.PI / 2; saddle.scale.set(1, 1, .45); body.add(saddle);

  // rider
  const rider = new THREE.Group(); rider.position.set(0, 1.76, .08); body.add(rider);
  const cap = (r, l, mat, x, y, z, rx = 0, rz = 0) => { const m = mesh(new THREE.CapsuleGeometry(r, l, 6, 12), mat, x, y, z); m.rotation.set(rx, 0, rz); rider.add(m); return m; };
  cap(.16, .34, M.jacket, 0, .36, 0);
  rider.add(mesh(new THREE.SphereGeometry(.105, 16, 12), M.skin, 0, .72, .02));
  const helm = mesh(new THREE.SphereGeometry(.12, 16, 10, 0, Math.PI * 2, 0, Math.PI / 1.9), M.helmet, 0, .74, 0); rider.add(helm);
  const peak = mesh(new THREE.BoxGeometry(.18, .015, .08), M.helmet, 0, .74, .12); rider.add(peak);
  for (const s of [-1, 1]) {
    cap(.075, .34, M.breeches, s * .2, .02, .14, 1.25, 0);           // thigh
    cap(.06, .34, M.boot, s * .29, -.3, .2, .12, s * .06);            // boot
    cap(.05, .26, M.jacket, s * .19, .4, .06, -.35, s * .08);         // upper arm
    cap(.04, .22, M.jacket, s * .15, .22, .24, -1.25, 0);             // forearm
  }
  return { root, body, neck, head, legs, tail };
}

/* gait: per-leg phase offsets (LF, RF, LH, RH) */
const GAIT = {
  Pas: { stride: 1.7, amp: .32, knee: .9, off: [.25, .75, 0, .5], bob: .012 },
  Trot: { stride: 2.7, amp: .42, knee: 1.15, off: [0, .5, .5, 0], bob: .05 },
  Galop: { stride: 3.3, amp: .55, knee: 1.25, off: [.3, .58, 0, .3], bob: .07 },
};
const SPEED = { Pas: 1.7, Trot: 3.4, Galop: 5.6, 'Arrêt': 3.4 };
const animGait = g => GAIT[g] ? g : 'Trot';
const RANK = { Pas: 0, Trot: 1, Galop: 2 };
/* joystick height -> speed (m/s). Three bands so each gait is easy to hold. */
const BANDS = [[.08, 0], [.4, 2.1], [.74, 3.9], [1, 6.2]];
function joySpeed(y) {
  if (y < BANDS[0][0]) return 0;
  if (y < BANDS[1][0]) return .6 + (y - .08) / .32 * 1.5;       // walk .6 – 2.1
  if (y < BANDS[2][0]) return 2.8 + (y - .4) / .34 * 1.1;       // trot 2.8 – 3.9
  return 5 + (y - .74) / .26 * 1.2;                             // canter 5 – 6.2
}
const gaitOf = v => Math.abs(v) < .15 ? 'Arrêt' : v < 0 ? 'Recul' : v < 2.45 ? 'Pas' : v < 4.45 ? 'Trot' : 'Galop';

/* keep the ideal line 0.9 m inside the fence, where a horse really rides the track */
function inset(pts, AL) {
  return pts.map(p => {
    const q = [Math.min(19.1, Math.max(.9, p[0])), p[1] < -.5 ? p[1] : Math.min(AL - .9, Math.max(.9, p[1]))];
    if (p.w) q.w = p.w; if (p.r) q.r = p.r; if (p.l) q.l = p.l; return q;
  });
}
/* closest point on polyline pts (arena coords) between segment indices [i0, i1) */
function closest(pts, p, i0, i1) {
  let best = { d: 1e9, i: i0, t: 0 };
  for (let i = Math.max(0, i0); i < Math.min(i1, pts.length - 1); i++) {
    const a = pts[i], b = pts[i + 1], ux = b[0] - a[0], uy = b[1] - a[1], L2 = ux * ux + uy * uy;
    const t = L2 < 1e-6 ? 0 : Math.max(0, Math.min(1, ((p[0] - a[0]) * ux + (p[1] - a[1]) * uy) / L2));
    const d = Math.hypot(a[0] + ux * t - p[0], a[1] + uy * t - p[1]);
    if (d < best.d - 1e-6) best = { d, i, t };
  }
  return best;
}
/* point `ahead` metres further along pts from (i, t) */
function along(pts, i, t, ahead) {
  let a = pts[i], b = pts[Math.min(i + 1, pts.length - 1)], L = Math.hypot(b[0] - a[0], b[1] - a[1]), rest = ahead + t * L;
  while (i < pts.length - 1) {
    a = pts[i]; b = pts[i + 1]; L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (b.w || b.r) return a.slice();
    if (rest <= L) { const f = L ? rest / L : 0; return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; }
    rest -= L; i++;
  }
  return pts[pts.length - 1].slice();
}

const CSS = `.f4hud{position:absolute;inset:0;pointer-events:none;z-index:2;font-family:Inter,system-ui,sans-serif}
.f4hud.hide{display:none}
.f4joy{position:absolute;right:12px;bottom:12px;width:132px;height:132px;border-radius:50%;pointer-events:auto;touch-action:none;background:radial-gradient(circle,rgba(20,12,6,.28),rgba(20,12,6,.55));border:2px solid rgba(255,250,240,.55);box-shadow:0 6px 18px rgba(0,0,0,.25)}
.f4joy svg{position:absolute;inset:0;width:100%;height:100%}
.f4knob{position:absolute;left:50%;top:50%;width:54px;height:54px;margin:-27px 0 0 -27px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fffdf7,#e8dcc6);box-shadow:0 4px 12px rgba(0,0,0,.4);transition:transform .12s}
.f4joy.on .f4knob{transition:none}
.f4map{position:absolute;left:12px;bottom:12px;border-radius:10px;box-shadow:0 4px 14px rgba(0,0,0,.3)}
.f4guide{position:absolute;bottom:14px;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:8px;padding:5px 12px 5px 5px;border-radius:999px;background:rgba(20,12,6,.66);color:#fff;font-size:13px;font-weight:600;line-height:1.2;white-space:nowrap;backdrop-filter:blur(4px)}
.f4guide .ar{width:34px;height:34px;border-radius:50%;background:#e3ac17;display:grid;place-items:center;flex:none}
.f4guide .ar svg{transition:transform .1s linear}
.f4guide small{display:block;font-weight:500;opacity:.8;font-size:11px}
.f4pop{position:absolute;left:50%;top:38%;transform:translate(-50%,-50%) scale(.8);opacity:0;padding:10px 18px;border-radius:18px;background:rgba(255,250,240,.94);color:#2b1a10;font:700 22px Outfit,Inter,sans-serif;transition:opacity .25s,transform .25s;text-align:center}
.f4pop small{display:block;font:500 12px Inter,sans-serif;opacity:.7}
.f4pop.on{opacity:1;transform:translate(-50%,-50%) scale(1)}
@media(max-width:520px){.f4guide{left:auto;right:152px;transform:none;padding-right:8px}.f4guide .tx{max-width:92px;overflow:hidden;text-overflow:ellipsis}}`;

/* ---------- scene ---------- */
export function mount(el, { AL = 40, letters = {} } = {}) {
  const W = () => el.clientWidth, H = () => el.clientHeight;
  const small = Math.min(innerWidth, innerHeight) < 700;
  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, small ? 1.75 : 2));
  renderer.setSize(W(), H());
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  el.appendChild(renderer.domElement);
  const aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), .04).texture; // until the HDRI arrives
  const horizon = new THREE.Color(0xcfdbe4); scene.fog = new THREE.Fog(horizon, 90, 320);

  // fallback sky dome (replaced by the HDRI once loaded)
  const sky = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 16), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color(0x4f86c6) }, bot: { value: horizon } },
    vertexShader: 'varying vec3 vP;void main(){vP=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'uniform vec3 top,bot;varying vec3 vP;void main(){float h=clamp(vP.y*1.6,0.,1.);gl_FragColor=vec4(mix(bot,top,pow(h,.7)),1.);}'
  })); scene.add(sky);
  let hdr = null; const tl = new THREE.TextureLoader();
  new RGBELoader().load(ASSET('sky_2k.hdr'), t => {
    if (dead) { t.dispose(); return; }
    t.mapping = THREE.EquirectangularReflectionMapping; hdr = t;
    scene.background = t; scene.environment = t; scene.environmentIntensity = .85; sky.visible = false;
  }, undefined, () => tl.load(ASSET('sky_2k.jpg'), t => {   // web fallback: tone-mapped JPG of the same sky
    if (dead) { t.dispose(); return; }
    t.mapping = THREE.EquirectangularReflectionMapping; t.colorSpace = THREE.SRGBColorSpace; hdr = t;
    scene.background = t; scene.environment = t; scene.environmentIntensity = 1.1; sky.visible = false;
  }, undefined, () => {}));

  // lights: sun matched to a late-morning sky
  scene.add(new THREE.HemisphereLight(0xdbe8ff, 0x5c6b3a, .35));
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.4); sun.position.set(-26, 34, 18); sun.castShadow = true;
  const sc = sun.shadow.camera, half = AL / 2 + 10; sc.left = -half; sc.right = half; sc.top = half; sc.bottom = -half; sc.near = 1; sc.far = 120;
  sun.shadow.mapSize.set(small ? 1024 : 2048, small ? 1024 : 2048); sun.shadow.bias = -.0005; sun.shadow.normalBias = .02;
  scene.add(sun, sun.target);

  // texture loader: real scans, falling back to the procedural maps if a file is missing
  const scan = (mat, slot, file, rep, srgb, after) => tl.load(ASSET(file), t => {
    if (dead) { t.dispose(); return; }
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); t.anisotropy = aniso;
    if (srgb) t.colorSpace = THREE.SRGBColorSpace;
    const old = mat[slot]; mat[slot] = t; if (old && old !== t) old.dispose(); after && after(mat); mat.needsUpdate = true;
  }, undefined, () => {});

  // ground: noise-displaced terrain, flattened around the arena
  const g = grassMaps();
  const tg = new THREE.PlaneGeometry(500, 500, 160, 160); tg.rotateX(-Math.PI / 2);
  const tp = tg.attributes.position;
  function terrainHeight(x, z) { const dx = Math.max(0, Math.abs(x) - 18), dz = Math.max(0, Math.abs(z) - (AL / 2 + 14)), k = THREE.MathUtils.smoothstep(Math.hypot(dx, dz), 0, 40); return (noise(x * .012 + 9, z * .012, 5) - .45) * 22 * k + noise(x * .08, z * .08, 2) * .5 * k; }
  for (let i = 0; i < tp.count; i++) tp.setY(i, terrainHeight(tp.getX(i), tp.getZ(i)) - .02);
  tg.computeVertexNormals();
  const grassMat = new THREE.MeshStandardMaterial({ map: g.map, roughness: 1, envMapIntensity: .35 });
  const terrain = new THREE.Mesh(tg, grassMat); terrain.receiveShadow = true; scene.add(terrain);
  const GR = [500 / 3.2, 500 / 3.2];
  scan(grassMat, 'map', 'grass_diff.jpg', GR, true, m => m.color.setHex(0x9cc46a));
  scan(grassMat, 'normalMap', 'grass_nor.jpg', GR, false, m => m.normalScale.set(.8, .8));
  scan(grassMat, 'roughnessMap', 'grass_rough.jpg', GR, false);

  // arena sand
  const hz = AL / 2;
  const s = sandMaps(AL);
  const sandMat = new THREE.MeshStandardMaterial({ map: s.map, bumpMap: s.bump, bumpScale: .9, roughness: 1, envMapIntensity: .3 });
  const sand = new THREE.Mesh(new THREE.PlaneGeometry(22, AL + 2), sandMat);
  sand.rotation.x = -Math.PI / 2; sand.position.y = .02; sand.receiveShadow = true; scene.add(sand);
  const SR = [22 / 2.4, (AL + 2) / 2.4];
  scan(sandMat, 'map', 'sand_diff.jpg', SR, true, m => { m.bumpMap = null; m.color.setHex(0xf1dcc0); });
  scan(sandMat, 'normalMap', 'sand_nor.jpg', SR, false, m => m.normalScale.set(1.1, 1.1));
  scan(sandMat, 'roughnessMap', 'sand_rough.jpg', SR, false);

  // physics world: ground, fence walls, outer boundary
  const world = new CANNON.World({ gravity: new CANNON.Vec3(0, -9.82, 0) });
  world.defaultContactMaterial.friction = 0; world.defaultContactMaterial.restitution = 0;
  const groundBody = new CANNON.Body({ mass: 0, shape: new CANNON.Plane() });
  groundBody.quaternion.setFromEuler(-Math.PI / 2, 0, 0); world.addBody(groundBody);
  const wall = (x1, z1, x2, z2, h = .7) => {
    const L = Math.hypot(x2 - x1, z2 - z1), b = new CANNON.Body({ mass: 0, shape: new CANNON.Box(new CANNON.Vec3(L / 2, h, .08)) });
    b.position.set((x1 + x2) / 2, h, (z1 + z2) / 2); b.quaternion.setFromEuler(0, -Math.atan2(z2 - z1, x2 - x1), 0); world.addBody(b);
  };

  // fence: white boards on posts, 3.6 m entry at A
  const white = new THREE.MeshStandardMaterial({ color: 0xf8f6f1, roughness: .45, envMapIntensity: .6 });
  const GAP = 1.8;
  const rail = (x1, z1, x2, z2) => {
    const L = Math.hypot(x2 - x1, z2 - z1);
    for (const y of [.22, .46]) { const m = new THREE.Mesh(new THREE.BoxGeometry(L, .12, .05), white); m.position.set((x1 + x2) / 2, y, (z1 + z2) / 2); m.rotation.y = -Math.atan2(z2 - z1, x2 - x1); m.castShadow = m.receiveShadow = true; scene.add(m); }
    wall(x1, z1, x2, z2);
  };
  rail(-10, -hz, 10, -hz); rail(-10, -hz, -10, hz); rail(10, -hz, 10, hz); rail(-10, hz, -GAP, hz); rail(GAP, hz, 10, hz);
  wall(-17, -hz - 12, 17, -hz - 12, 2); wall(-17, hz + 12, 17, hz + 12, 2); wall(-17, -hz - 12, -17, hz + 12, 2); wall(17, -hz - 12, 17, hz + 12, 2);
  const postPts = []; for (let z = -hz; z <= hz + .01; z += 2) postPts.push([-10, z], [10, z]); for (let x = -8; x <= 8; x += 2) if (Math.abs(x) >= GAP) postPts.push([x, -hz], [x, hz]);
  postPts.push([-GAP, hz], [GAP, hz]);
  const posts = new THREE.InstancedMesh(new THREE.CylinderGeometry(.045, .055, .6, 8), white, postPts.length);
  postPts.forEach(([x, z], k) => posts.setMatrixAt(k, new THREE.Matrix4().makeTranslation(x, .3, z))); posts.castShadow = true; scene.add(posts);

  // letter markers (outside the fence) and centre-line decals
  const markers = {};
  const M3 = l => { const [x, y] = letters[l]; return new THREE.Vector3(x - 10, 0, hz - y); };
  for (const l of Object.keys(letters)) {
    const p = M3(l), centre = Math.abs(p.x) < .1 && Math.abs(p.z) < hz - .1;
    if (centre) {
      const d = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.1), new THREE.MeshStandardMaterial({ map: decalTex(l), transparent: true, depthWrite: false, roughness: 1 }));
      d.rotation.x = -Math.PI / 2; d.position.set(p.x, .035, p.z); scene.add(d); markers[l] = d; continue;
    }
    const out = p.clone(); if (Math.abs(p.x) > 9) out.x += Math.sign(p.x) * 1.2; else out.z += Math.sign(p.z) * 1.2;
    const grp = new THREE.Group(); grp.position.copy(out);
    const face = new THREE.MeshStandardMaterial({ map: letterTex(l), roughness: .5 });
    const board = new THREE.Mesh(new THREE.BoxGeometry(.7, .7, .08), [white, white, white, white, face, white]);
    board.position.y = .75; board.castShadow = true; grp.add(board);
    const post = new THREE.Mesh(new THREE.CylinderGeometry(.05, .05, .5, 8), white); post.position.y = .25; post.castShadow = true; grp.add(post);
    if (Math.abs(p.x) > 9) grp.lookAt(new THREE.Vector3(0, 0, out.z)); else grp.lookAt(new THREE.Vector3(0, 0, 0));
    scene.add(grp); markers[l] = face;
  }

  // judge's box behind C
  const box = new THREE.Group(); box.position.set(0, 0, -hz - 6); scene.add(box);
  const wood = new THREE.MeshStandardMaterial({ color: 0xf2efe7, roughness: .6 }), roof = new THREE.MeshStandardMaterial({ color: 0x1f5b44, roughness: .5 });
  const wl = new THREE.Mesh(new THREE.BoxGeometry(4, 2.4, 3), wood); wl.position.y = 1.2; wl.castShadow = wl.receiveShadow = true; box.add(wl);
  const win = new THREE.Mesh(new THREE.BoxGeometry(3, .8, .05), new THREE.MeshStandardMaterial({ color: 0x1b2836, roughness: .05, metalness: .3 })); win.position.set(0, 1.6, 1.52); box.add(win);
  const rf = new THREE.Mesh(new THREE.CylinderGeometry(.01, 3.3, 1.2, 4, 1), roof); rf.position.y = 3; rf.rotation.y = Math.PI / 4; rf.scale.set(1, 1, .8); rf.castShadow = true; box.add(rf);

  // trees
  const r = rng(11), trees = [];
  while (trees.length < 46) {
    const a = r() * Math.PI * 2, d = 34 + r() * 90, x = Math.cos(a) * d, z = Math.sin(a) * d * 1.2;
    if (Math.abs(x) < 26 && Math.abs(z) < hz + 18) continue; trees.push([x, z, .8 + r() * .7]);
  }
  const trunk = new THREE.InstancedMesh(new THREE.CylinderGeometry(.18, .32, 4, 8), new THREE.MeshStandardMaterial({ color: 0x5b4430, roughness: .9 }), trees.length);
  const fg = new THREE.IcosahedronGeometry(1.6, 2), fp = fg.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < fp.count; i++) { v.fromBufferAttribute(fp, i); const k = 1 + (noise(v.x * 1.3 + 4, v.y * 1.3 + v.z, 3) - .5) * .55; fp.setXYZ(i, v.x * k, v.y * k, v.z * k); }
  fg.computeVertexNormals();
  const leaves = new THREE.InstancedMesh(fg, new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .85, envMapIntensity: .3 }), trees.length * 4);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), col = new THREE.Color(); let li = 0;
  trees.forEach(([x, z, sz], k) => {
    const y0 = terrainHeight(x, z);
    trunk.setMatrixAt(k, m4.compose(new THREE.Vector3(x, y0 + 2 * sz, z), q, new THREE.Vector3(sz, sz, sz)));
    for (let j = 0; j < 4; j++) {
      const ox = (r() - .5) * 2.2 * sz, oz = (r() - .5) * 2.2 * sz, oy = 4 * sz + r() * 1.6 * sz, scl = sz * (.9 + r() * .6);
      leaves.setMatrixAt(li, m4.compose(new THREE.Vector3(x + ox, y0 + oy, z + oz), new THREE.Quaternion().setFromEuler(new THREE.Euler(r() * 3, r() * 3, 0)), new THREE.Vector3(scl, scl * .85, scl)));
      leaves.setColorAt(li, col.setHSL(.24 + r() * .06, .45 + r() * .15, .22 + r() * .1)); li++;
    }
  });
  trunk.castShadow = leaves.castShadow = true; scene.add(trunk, leaves);

  // horse + its physics body (two spheres: chest and quarters)
  const horse = makeHorse(); scene.add(horse.root);
  const hb = new CANNON.Body({ mass: 500, fixedRotation: true, linearDamping: 0 });
  hb.addShape(new CANNON.Sphere(.55), new CANNON.Vec3(0, 0, .55)); hb.addShape(new CANNON.Sphere(.55), new CANNON.Vec3(0, 0, -.55));
  hb.position.set(0, .56, hz + 3.8); world.addBody(hb);
  const W3 = p => new THREE.Vector3(p[0] - 10, 0, hz - p[1]);
  const A2 = v => [v.x + 10, hz - v.z];
  const yawOf = d => Math.atan2(d[0], -d[1]);

  // hoof prints left in the sand + a faint line for the top view
  const MAXP = 5000, prints = new THREE.InstancedMesh(new THREE.CircleGeometry(.075, 10).rotateX(-Math.PI / 2).scale(1, 1, 1.35),
    new THREE.MeshStandardMaterial({ color: 0x7d5c3a, roughness: 1, transparent: true, opacity: .6, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }), MAXP);
  prints.count = 0; prints.frustumCulled = false; prints.receiveShadow = true; scene.add(prints);
  const MAXT = 6000, tbuf = new Float32Array(MAXT * 3); let tn = 0;
  const tgeo = new THREE.BufferGeometry(); tgeo.setAttribute('position', new THREE.BufferAttribute(tbuf, 3)); tgeo.setDrawRange(0, 0);
  const track = new THREE.Line(tgeo, new THREE.LineBasicMaterial({ color: 0x6b4a2b, transparent: true, opacity: .35 })); track.frustumCulled = false; scene.add(track);
  const trail = []; let lastPrint = null, side = 1;
  const pm = new THREE.Matrix4(), pq = new THREE.Quaternion(), pv = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1), up = new THREE.Vector3(0, 1, 0);
  function pushTrack(p, yaw) {
    if (tn < MAXT) { tbuf.set([p.x, .045, p.z], tn * 3); tn++; tgeo.attributes.position.needsUpdate = true; tgeo.setDrawRange(0, tn); }
    const a = A2(p), lt = trail[trail.length - 1]; if (!lt || Math.hypot(a[0] - lt[0], a[1] - lt[1]) > .35) { trail.push(a); if (trail.length > 4000) trail.shift(); }
    if (!lastPrint || lastPrint.distanceTo(p) > .42) {
      lastPrint = p.clone(); side = -side; if (prints.count >= MAXP) return;
      pv.set(Math.cos(yaw) * .14 * side, .04, -Math.sin(yaw) * .14 * side).add(p);
      prints.setMatrixAt(prints.count++, pm.compose(pv, pq.setFromAxisAngle(up, yaw), one)); prints.instanceMatrix.needsUpdate = true;
    }
  }

  // guide: gold chevrons on the sand along the next metres of the ideal path, ring where to halt
  const chev = new THREE.Shape(); chev.moveTo(-.32, -.12); chev.lineTo(0, .16); chev.lineTo(.32, -.12); chev.lineTo(.32, -.3); chev.lineTo(0, -.02); chev.lineTo(-.32, -.3); chev.closePath();
  const NCH = 14, chevrons = new THREE.InstancedMesh(new THREE.ShapeGeometry(chev).rotateX(-Math.PI / 2).rotateY(Math.PI),
    new THREE.MeshBasicMaterial({ color: 0xffc23d, transparent: true, opacity: .9, depthWrite: false, fog: false }), NCH);
  chevrons.frustumCulled = false; chevrons.visible = false; scene.add(chevrons);
  const ring = new THREE.Mesh(new THREE.RingGeometry(.9, 1.15, 40).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xffc23d, transparent: true, opacity: .85, depthWrite: false }));
  ring.position.y = .05; ring.visible = false; scene.add(ring);

  // HUD: mini-map, guide pill, joystick, score pop
  if (!document.getElementById('f4css')) { const st = document.createElement('style'); st.id = 'f4css'; st.textContent = CSS; document.head.appendChild(st); }
  const hud = document.createElement('div'); hud.className = 'f4hud hide';
  const MH = small ? 132 : 170, MW = Math.round(MH * 24 / (AL + 4));
  hud.innerHTML = `<canvas class="f4map" width="${MW * 2}" height="${MH * 2}" style="width:${MW}px;height:${MH}px"></canvas>
    <div class="f4guide"><span class="ar"><svg width="22" height="22" viewBox="0 0 24 24"><path d="M12 3l7 9h-4.5v9h-5v-9H5z" fill="#2b1a10"/></svg></span><span class="tx"><b></b><small></small></span></div>
    <div class="f4joy" role="slider" aria-label="Joystick : haut pour avancer, côtés pour tourner, bas pour freiner ou reculer"><svg viewBox="0 0 132 132">
      <line x1="22" y1="${66 - .4 * 54}" x2="110" y2="${66 - .4 * 54}" stroke="rgba(255,250,240,.35)" stroke-dasharray="3 4"/>
      <line x1="30" y1="${66 - .74 * 54}" x2="102" y2="${66 - .74 * 54}" stroke="rgba(255,250,240,.35)" stroke-dasharray="3 4"/>
      <text x="66" y="${66 - .2 * 54 + 4}" text-anchor="middle" font-size="9" fill="rgba(255,250,240,.75)" font-family="Inter">PAS</text>
      <text x="66" y="${66 - .57 * 54 + 4}" text-anchor="middle" font-size="9" fill="rgba(255,250,240,.75)" font-family="Inter">TROT</text>
      <text x="66" y="${66 - .87 * 54 + 4}" text-anchor="middle" font-size="9" fill="rgba(255,250,240,.75)" font-family="Inter">GALOP</text>
      <text x="66" y="118" text-anchor="middle" font-size="9" fill="rgba(255,250,240,.75)" font-family="Inter">ARRÊT · RECULER</text></svg><div class="f4knob"></div></div>
    <div class="f4pop"></div>`;
  el.appendChild(hud);
  const mapC = hud.querySelector('.f4map'), mctx = mapC.getContext('2d'), joy = hud.querySelector('.f4joy'), knob = hud.querySelector('.f4knob');
  const gArrow = hud.querySelector('.f4guide svg'), gB = hud.querySelector('.f4guide b'), gS = hud.querySelector('.f4guide small'), pop = hud.querySelector('.f4pop');

  // input: joystick (pointer) + keyboard (arrows / WASD)
  const input = { x: 0, y: 0, jx: 0, jy: 0, keys: new Set() };
  let jid = null;
  const jmove = e => {
    const b = joy.getBoundingClientRect(), R0 = b.width / 2 - 14; let dx = (e.clientX - b.left - b.width / 2) / R0, dy = -(e.clientY - b.top - b.height / 2) / R0;
    const m = Math.hypot(dx, dy); if (m > 1) { dx /= m; dy /= m; }
    input.jx = dx; input.jy = dy; knob.style.transform = `translate(${dx * R0}px,${-dy * R0}px)`;
  };
  joy.addEventListener('pointerdown', e => { jid = e.pointerId; joy.setPointerCapture(jid); joy.classList.add('on'); jmove(e); e.preventDefault(); });
  joy.addEventListener('pointermove', e => { if (e.pointerId === jid) jmove(e); });
  const jend = e => { if (e.pointerId !== jid) return; jid = null; joy.classList.remove('on'); input.jx = input.jy = 0; knob.style.transform = ''; };
  joy.addEventListener('pointerup', jend); joy.addEventListener('pointercancel', jend);
  const KEYS = { ArrowUp: 'u', KeyW: 'u', ArrowDown: 'd', KeyS: 'd', ArrowLeft: 'l', KeyA: 'l', ArrowRight: 'r', KeyD: 'r', Digit1: '1', Digit2: '2', Digit3: '3' };
  let kSpeed = 0; // keyboard: 1/2/3 pick walk/trot/canter, up holds it
  const kd = e => { const k = KEYS[e.code]; if (!k || !ride) return; if ('123'.includes(k)) kSpeed = +k; else input.keys.add(k); e.preventDefault(); };
  const ku = e => { const k = KEYS[e.code]; if (k) input.keys.delete(k); };
  addEventListener('keydown', kd); addEventListener('keyup', ku);
  function readInput() {
    const K = input.keys; if (!K.size) { input.x = input.jx; input.y = input.jy; return; }
    input.x = (K.has('r') ? 1 : 0) - (K.has('l') ? 1 : 0);
    input.y = K.has('u') ? [.3, .3, .6, .9][kSpeed] : K.has('d') ? -1 : 0;
  }

  // camera + controls
  const camera = new THREE.PerspectiveCamera(50, W() / H(), .1, 900);
  camera.position.set(14, 9, hz + 16);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true; controls.maxPolarAngle = Math.PI / 2.05; controls.minDistance = 4; controls.maxDistance = 120; controls.enabled = false;
  let camMode = 'follow';
  const camTarget = new THREE.Vector3(0, 1, hz);

  // state
  const st = { pos: new THREE.Vector3(0, 0, hz + 3.8), yaw: 0, gait: 'Trot', moving: false, back: false, phase: 0, speed: 0, yawRate: 0, segs: null, t: 0, T: 0, k: 0, done: null };
  let ride = null, guideOn = true, dead = false;

  function setPose() {
    const G = GAIT[animGait(st.gait)], a = st.moving ? 1 : 0;
    horse.legs.forEach((lg, k) => {
      const qn = ((st.phase + G.off[k]) % 1 + 1) % 1, swing = -Math.cos(qn * Math.PI * 2) * G.amp * a;
      const lift = qn > .5 ? Math.sin((qn - .5) * Math.PI * 2) * G.knee * a : 0;
      lg.hip.rotation.x = swing * (lg.front ? 1 : .9);
      lg.knee.rotation.x = lg.front ? lift : -lift * .8;
    });
    horse.body.position.y = a ? Math.abs(Math.sin(st.phase * Math.PI * 2)) * G.bob : 0;
    horse.body.rotation.x = st.gait === 'Galop' && a ? Math.sin(st.phase * Math.PI * 2) * .045 : 0;
    horse.neck.rotation.x = .62 + (a ? Math.sin(st.phase * Math.PI * 4) * (st.gait === 'Pas' ? .05 : .025) : Math.sin(performance.now() / 900) * .01) + (st.back ? .12 : 0);
  }
  const syncBody = () => { hb.position.set(st.pos.x, .56, st.pos.z); hb.velocity.set(0, 0, 0); hb.quaternion.setFromEuler(0, st.yaw, 0); };

  /* ---------- autoplay (Regarder): timeline with halts and rein-back ---------- */
  function timeline(pts, v) {
    const segs = []; let T = 0;
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      const kind = b.w ? 'wait' : b.r ? 'rev' : 'fwd', dur = kind === 'wait' ? b.w * .7 : kind === 'rev' ? len / .8 : len / v;
      if (dur > 0) { segs.push({ a: W3(a), b: W3(b), dur, kind, t0: T }); T += dur; }
    }
    return { segs, T };
  }

  /* ---------- joystick riding ---------- */
  function startMove(i) {
    const m = ride.moves[i], pts = m.pts;
    Object.assign(ride, { i, pts, k: 0, prog: 0, state: 'go', still: 0, backD: 0, devS: 0, devN: 0, gS: 0, gN: 0, haltErr: 0, sampleT: 0, lost: 0 });
    ride.need = m.gait === 'Arrêt' ? 'Trot' : m.gait;
    ride.special = nextSpecial(0); ride.cb.onMove && ride.cb.onMove(i);
    if (pts.length < 2) finishMove();
  }
  function nextSpecial(from) { const p = ride.pts; for (let j = Math.max(1, from); j < p.length; j++) if (p[j].w || p[j].r) return j; return p.length; }
  function finishMove(skipped) {
    const avg = ride.devN ? ride.devS / ride.devN : 0, gaitF = ride.gN ? ride.gS / ride.gN : 1;
    let sc = skipped ? 0 : Math.round(Math.max(0, Math.min(100, 100 - Math.max(0, avg - .35) * 20 - ride.haltErr * 15)) * .7 + gaitF * 30);
    ride.scores.push(sc);
    const i = ride.i, m = ride.moves[i];
    pop.innerHTML = `${skipped ? 'Passé' : sc + '%'}<small>${skipped ? 'Mouvement ' + (i + 1) : `écart moyen ${avg.toFixed(1)} m · allure ${Math.round(gaitF * 100)}%`}</small>`;
    pop.classList.add('on'); clearTimeout(ride.popT); ride.popT = setTimeout(() => pop.classList.remove('on'), 1400);
    ride.cb.onScore && ride.cb.onScore(i, sc, { avg, gait: gaitF });
    if (skipped) { const e = ride.pts[ride.pts.length - 1]; st.pos.copy(W3(e)); st.yaw = yawOf(m.dir); st.speed = 0; syncBody(); }
    if (i + 1 >= ride.moves.length) {
      const cb = ride.cb, scores = ride.scores; ride.state = 'end';
      setTimeout(() => { if (!dead) cb.onDone && cb.onDone({ pct: Math.round(scores.reduce((a, b) => a + b, 0) / scores.length), scores }); }, 1200);
    } else startMove(i + 1);
  }
  function rideStep(dt) {
    readInput();
    // speed: joystick height picks a gait band; pulling back brakes, then reins back once stopped
    const y = input.y; let target;
    if (y >= 0) target = joySpeed(y); else target = st.speed > .2 ? 0 : -.9 * Math.min(1, -y * 1.4);
    const acc = target > st.speed ? (st.speed < 0 ? 4 : 2.6) : 5.5;
    st.speed += Math.sign(target - st.speed) * Math.min(Math.abs(target - st.speed), acc * dt);
    // steering: turn rate eases in; slower at canter so circles stay round
    const maxRate = Math.abs(st.speed) < .15 ? .7 : st.speed < 0 ? .4 : st.speed > 4.5 ? 1.05 : 1.35;
    st.yawRate += (-input.x * maxRate - st.yawRate) * Math.min(1, dt * 6);
    st.yaw += st.yawRate * dt;
    const fx = Math.sin(st.yaw), fz = Math.cos(st.yaw);
    hb.quaternion.setFromEuler(0, st.yaw, 0);
    hb.velocity.x = fx * st.speed; hb.velocity.z = fz * st.speed;
    world.step(1 / 60, dt, 10);
    const vf = hb.velocity.x * fx + hb.velocity.z * fz;          // a fence stops the horse
    if (Math.abs(vf) + .4 < Math.abs(st.speed)) st.speed = vf;
    st.pos.set(hb.position.x, 0, hb.position.z);
    st.gait = gaitOf(st.speed); st.moving = Math.abs(st.speed) > .15; st.back = st.speed < -.05;
    st.phase += st.speed * dt / GAIT[animGait(st.gait === 'Recul' ? 'Pas' : st.gait)].stride;
    if (st.moving) pushTrack(st.pos, st.yaw);
    if (ride.state === 'end') return;

    // progress along the ideal path
    const P2 = A2(st.pos), pts = ride.pts, sp = ride.special;
    if (ride.state === 'go') {
      const c = closest(pts, P2, ride.k - 1, Math.min(sp < pts.length ? sp - 1 : pts.length, ride.k + 30));
      if (c.d < 3.2) { if (c.i + c.t > ride.prog) { ride.prog = c.i + c.t; ride.k = c.i; } ride.lost = 0; } else ride.lost += dt;
      ride.sampleT += dt;
      if (ride.sampleT > .1 && st.moving) {
        ride.sampleT = 0; ride.devS += Math.min(c.d, 8); ride.devN++;
        if (ride.prog > Math.min(6, (pts.length - 1) * .25)) { const gr = RANK[st.gait], nr = RANK[ride.need]; ride.gN++; ride.gS += gr === undefined ? 0 : gr === nr ? 1 : Math.abs(gr - nr) === 1 ? .45 : 0; }
      }
      const tgt = pts[Math.min(sp, pts.length) - 1];
      if (sp < pts.length) {           // a halt / rein-back point comes next
        const hp = pts[sp - 1];
        if (Math.hypot(P2[0] - hp[0], P2[1] - hp[1]) < 1.6 && ride.prog >= sp - 2.2) { ride.state = pts[sp].w ? 'halt' : 'rec'; ride.still = 0; ride.backD = 0; ride.hp = hp; }
      } else if (ride.prog >= pts.length - 1.05 || (ride.prog >= pts.length - 3 && Math.hypot(P2[0] - tgt[0], P2[1] - tgt[1]) < 1.8)) { finishMove(); return; }
    } else if (ride.state === 'halt') {
      if (!st.moving) ride.still += dt; else ride.still = Math.max(0, ride.still - dt * 2);
      if (ride.still >= 2) {
        ride.haltErr += Math.max(0, Math.hypot(P2[0] - ride.hp[0], P2[1] - ride.hp[1]) - .5);
        const nx = sp + 1;
        if (nx >= pts.length) { finishMove(); return; }
        if (pts[nx].r) { ride.state = 'rec'; ride.backD = 0; ride.k = nx; ride.special = nx; }
        else { ride.state = 'go'; ride.k = sp; ride.prog = sp; ride.special = nextSpecial(sp + 1); }
      }
    } else if (ride.state === 'rec') {
      if (st.speed < 0) ride.backD += -st.speed * dt;
      if (ride.backD >= 1.2 && !st.back) {
        const nx = ride.special + 1; if (nx >= pts.length) { finishMove(); return; }
        ride.state = 'go'; ride.k = nx - 1; ride.prog = nx - 1; ride.special = nextSpecial(nx);
      }
    }
  }
  function updateGuide(dt) {
    if (!ride || ride.state === 'end') { chevrons.visible = ring.visible = false; return; }
    const pts = ride.pts, P2 = A2(st.pos);
    let txt = '', sub = '', ang = 0;
    if (ride.state === 'go') {
      const i = Math.min(ride.k, pts.length - 2), t = ride.prog - i;
      const look = along(pts, i, Math.max(0, Math.min(1, t)), 3.5), dx = look[0] - P2[0], dy = look[1] - P2[1];
      const wantYaw = Math.atan2(dx, -dy); ang = Math.atan2(Math.sin(wantYaw - st.yaw), Math.cos(wantYaw - st.yaw));
      let nl = null, rest = 0; for (let j = ride.k + 1; j < Math.min(ride.special, pts.length); j++) { rest += Math.hypot(pts[j][0] - pts[j - 1][0], pts[j][1] - pts[j - 1][1]); if (pts[j].l) { nl = pts[j].l; break; } }
      rest = Math.max(0, rest - t * Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]));
      if (ride.lost > .6) { txt = 'Reviens sur le tracé'; sub = 'Suis la flèche dorée'; }
      else { txt = nl ? `Vers ${nl} · ${Math.round(rest)} m` : 'Suis le tracé'; sub = st.gait === ride.need ? `${st.gait} ✓` : `Demande : ${ride.need}`; }
      // chevrons from the current point
      chevrons.visible = guideOn; ring.visible = false;
      if (guideOn) {
        const ph = (performance.now() / 1000 * 1.2) % 1.3;
        for (let n = 0; n < NCH; n++) {
          const a = along(pts, i, Math.max(0, Math.min(1, t)), 1.6 + n * 1.3 + ph), b = along(pts, i, Math.max(0, Math.min(1, t)), 1.7 + n * 1.3 + ph);
          const yw = Math.atan2(b[0] - a[0], -(b[1] - a[1])), same = Math.hypot(b[0] - a[0], b[1] - a[1]) < .01;
          pm.compose(pv.set(a[0] - 10, .06, hz - a[1]), pq.setFromAxisAngle(up, yw), same ? pv.clone().set(0, 0, 0) : one); chevrons.setMatrixAt(n, pm);
        }
        chevrons.instanceMatrix.needsUpdate = true;
        if (ride.special < pts.length) { const hp = pts[ride.special - 1]; ring.position.set(hp[0] - 10, .05, hz - hp[1]); ring.visible = true; }
      }
    } else if (ride.state === 'halt') {
      chevrons.visible = false; ring.visible = guideOn; ring.position.set(ride.hp[0] - 10, .05, hz - ride.hp[1]);
      txt = st.moving ? 'Arrête-toi : lâche le joystick' : `Immobilité ${Math.min(2, ride.still).toFixed(1)} / 2 s`; sub = 'Arrêt en ' + (ride.hp.l || 'X');
    } else {
      chevrons.visible = false; ring.visible = false; ang = Math.PI;
      txt = `Reculer ${Math.min(1.2, ride.backD).toFixed(1)} / 1,2 m`; sub = ride.backD >= 1.2 ? 'Lâche, puis repars au pas' : 'Tire le joystick vers le bas';
    }
    ring.material.opacity = .55 + .35 * Math.sin(performance.now() / 180);
    gArrow.style.transform = `rotate(${(-ang * 180 / Math.PI).toFixed(0)}deg)`;
    if (gB.textContent !== txt) gB.textContent = txt; if (gS.textContent !== sub) gS.textContent = sub;
  }
  let mapT = 0;
  function drawMap() {
    const c = mctx, S = 2, w = MW * S, h = MH * S, pad = 2 * S, sx = (w - pad * 2) / 24, sy = (h - pad * 2) / (AL + 4);
    const X = x => pad + (x + 2) * sx, Y = y => h - pad - (y + 2) * sy;
    c.clearRect(0, 0, w, h); c.fillStyle = 'rgba(20,12,6,.62)'; c.beginPath(); c.roundRect(0, 0, w, h, 10 * S); c.fill();
    c.fillStyle = '#d9bf92'; c.fillRect(X(0), Y(AL), 20 * sx, AL * sy); c.strokeStyle = '#fffaf0'; c.lineWidth = 1.2 * S; c.strokeRect(X(0), Y(AL), 20 * sx, AL * sy);
    c.fillStyle = '#fffaf0'; c.font = `700 ${7 * S}px Inter`; c.textAlign = 'center'; c.textBaseline = 'middle';
    for (const [l, [x, y]] of Object.entries(letters)) { if (x > 0 && x < 20 && y > 0 && y < AL) continue; c.fillText(l, x <= 0 ? X(-1.1) : x >= 20 ? X(21.1) : X(x), y <= 0 ? Y(-1.2) : y >= AL ? Y(AL + 1.2) : Y(y)); }
    if (ride && ride.pts && guideOn) {
      c.strokeStyle = '#e3a00f'; c.lineWidth = 2 * S; c.setLineDash([4 * S, 3 * S]); c.beginPath();
      ride.pts.forEach((p, j) => j ? c.lineTo(X(p[0]), Y(p[1])) : c.moveTo(X(p[0]), Y(p[1]))); c.stroke(); c.setLineDash([]);
      if (ride.special < ride.pts.length) { const hp = ride.pts[ride.special - 1]; c.fillStyle = '#e3a00f'; c.beginPath(); c.arc(X(hp[0]), Y(hp[1]), 3 * S, 0, 7); c.fill(); }
    }
    if (trail.length > 1) { c.strokeStyle = '#5a3a1e'; c.lineWidth = 1.4 * S; c.beginPath(); trail.forEach((p, j) => j ? c.lineTo(X(p[0]), Y(p[1])) : c.moveTo(X(p[0]), Y(p[1]))); c.stroke(); }
    const p = A2(st.pos); c.save(); c.translate(X(p[0]), Y(p[1])); c.rotate(st.yaw + Math.PI);
    c.fillStyle = '#2f4fd8'; c.strokeStyle = '#fff'; c.lineWidth = S; c.beginPath(); c.moveTo(0, -5 * S); c.lineTo(4 * S, 4 * S); c.lineTo(-4 * S, 4 * S); c.closePath(); c.fill(); c.stroke(); c.restore();
  }

  const R = {
    place(p, dir) { st.pos.copy(W3(p)); st.yaw = yawOf(dir); st.speed = 0; horse.root.position.copy(st.pos); horse.root.rotation.y = st.yaw; syncBody(); },
    clear() { tn = 0; tgeo.setDrawRange(0, 0); prints.count = 0; trail.length = 0; lastPrint = null; },
    stop() { st.moving = false; st.segs = null; st.done = null; st.back = false; },
    run(path, gait, done) {
      const v = (SPEED[gait] || 3.4), { segs, T } = timeline(inset(path.pts, AL), v);
      Object.assign(st, { segs, T, t: 0, k: 0, gait: animGait(gait), moving: true, done, dir: path.dir });
      if (!segs.length) { st.moving = false; st.segs = null; done && done(); }
    },
    /* moves: [{pts, gait, dir}] in arena metres. cb: onMove(i), onScore(i, pct, info), onDone({pct, scores}) */
    ride(moves, start, dir, cb = {}) {
      R.stop(); R.clear(); R.place(inset([start], AL)[0], dir);
      ride = { moves: moves.map(m => ({ ...m, pts: inset(m.pts, AL) })), cb, scores: [] }; hud.classList.remove('hide'); startMove(0);
    },
    unride() { ride = null; hud.classList.add('hide'); chevrons.visible = ring.visible = false; st.speed = 0; input.jx = input.jy = 0; knob.style.transform = ''; },
    skip() { if (ride && ride.state !== 'end') finishMove(true); },
    setGuide(on) { guideOn = on; },
    setCam(mode) { camMode = mode; controls.enabled = mode === 'free'; if (mode === 'free') controls.target.copy(horse.root.position); },
    speed: 1.35,
    hint() {}, clearHint() {}, flash() {},
    timeScale: 1,
    /* for automated tests: drive the joystick and read the ride state */
    setInput(x, y) { input.jx = x; input.jy = y; },
    debug() { return ride && { P2: A2(st.pos), yaw: st.yaw, speed: st.speed, gait: st.gait, state: ride.state, i: ride.i, k: ride.k, prog: ride.prog, special: ride.special, pts: ride.pts, need: ride.need, backD: ride.backD, still: ride.still, scores: ride.scores }; },
    destroy() {
      dead = true; cancelAnimationFrame(raf); ro.disconnect(); removeEventListener('keydown', kd); removeEventListener('keyup', ku);
      controls.dispose(); hud.remove(); if (hdr) hdr.dispose();
      scene.traverse(o => { if (o.geometry) o.geometry.dispose(); const ms = o.material ? [].concat(o.material) : []; ms.forEach(m => { for (const k in m) if (m[k] && m[k].isTexture) m[k].dispose(); m.dispose(); }); });
      pmrem.dispose(); renderer.dispose(); renderer.domElement.remove();
    }
  };

  // resize
  const ro = new ResizeObserver(() => { camera.aspect = W() / H(); camera.updateProjectionMatrix(); renderer.setSize(W(), H()); }); ro.observe(el);

  // loop
  const clock = new THREE.Clock(); let raf = 0;
  const tmp = new THREE.Vector3(), fwd = new THREE.Vector3(), off = new THREE.Vector3();
  function tick() {
    raf = requestAnimationFrame(tick);
    const dt = Math.min(clock.getDelta(), .05);
    if (st.segs) {                                   // autoplay
      st.t = Math.min(st.T, st.t + dt * R.speed);
      while (st.k < st.segs.length - 1 && st.segs[st.k].t0 + st.segs[st.k].dur < st.t) st.k++;
      const s = st.segs[st.k], f = Math.min(1, (st.t - s.t0) / s.dur);
      st.moving = s.kind !== 'wait'; st.back = s.kind === 'rev';
      if (s.kind === 'wait') st.pos.copy(s.b); else st.pos.lerpVectors(s.a, s.b, f);
      if (s.kind === 'fwd') { const want = Math.atan2(s.b.x - s.a.x, s.b.z - s.a.z); let dy = want - st.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); st.yaw += dy * Math.min(1, dt * 10); }
      const v = s.kind === 'rev' ? -.8 : SPEED[st.gait] || 3.4;
      if (st.moving) { st.phase += v * R.speed * dt / GAIT[animGait(st.back ? 'Pas' : st.gait)].stride; pushTrack(st.pos, st.yaw); }
      syncBody();
      if (st.t >= st.T) { st.moving = false; st.back = false; st.segs = null; const cb = st.done; st.done = null; cb && cb(); }
    } else if (ride) rideStep(dt * R.timeScale);
    horse.root.position.copy(st.pos); horse.root.rotation.y = st.yaw; setPose();
    if (ride) { updateGuide(dt); if ((mapT += dt) > .08) { mapT = 0; drawMap(); } }

    fwd.set(Math.sin(st.yaw), 0, Math.cos(st.yaw));
    if (camMode === 'follow') {
      off.set(0, 4.2, 0); tmp.copy(st.pos).addScaledVector(fwd, ride ? -6.5 : -7.5).add(off); if (!ride) tmp.x += 2.2;
      camera.position.lerp(tmp, 1 - Math.exp(-dt * 2.5)); camTarget.lerp(tmp.copy(st.pos).setY(1.2).addScaledVector(fwd, 3), 1 - Math.exp(-dt * 4)); camera.lookAt(camTarget);
    } else if (camMode === 'judge') {
      camera.position.lerp(tmp.set(0, 3.4, -hz - 4.3), 1 - Math.exp(-dt * 3)); camTarget.lerp(tmp.copy(st.pos).setY(1.1), 1 - Math.exp(-dt * 3)); camera.lookAt(camTarget);
    } else if (camMode === 'top') {
      camera.position.lerp(tmp.set(0, AL * 1.05 + 8, 6), 1 - Math.exp(-dt * 3)); camTarget.lerp(tmp.set(0, 0, 1), 1 - Math.exp(-dt * 3)); camera.lookAt(camTarget);
    } else controls.update();
    renderer.render(scene, camera);
  }
  tick();
  return R;
}
