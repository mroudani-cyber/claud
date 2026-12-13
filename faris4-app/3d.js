/* Faris 4 — 3D arena. Procedural only: every mesh and texture is generated here.
   mount(el, {AL, letters, onPick}) returns a runner with the same interface as the
   2D one (place, run, clear, stop) plus hint, flash, setCam and destroy. */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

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
  body.add(mesh(new THREE.SphereGeometry(.4, 24, 16), M.coat, -.16, 1.34, -.62), mesh(new THREE.SphereGeometry(.4, 24, 16), M.coat, .16, 1.34, -.62));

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
  'Arrêt': { stride: 2.7, amp: .42, knee: 1.15, off: [0, .5, .5, 0], bob: .05 },
};
const SPEED = { Pas: 1.7, Trot: 3.4, Galop: 5.6, 'Arrêt': 3.4 };

/* ---------- scene ---------- */
export function mount(el, { AL = 40, letters = {}, onPick } = {}) {
  const W = () => el.clientWidth, H = () => el.clientHeight;
  const small = Math.min(innerWidth, innerHeight) < 700;
  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, small ? 1.75 : 2));
  renderer.setSize(W(), H());
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  el.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), .04).texture;
  const horizon = new THREE.Color(0xdfe9ef); scene.fog = new THREE.Fog(horizon, 70, 260);

  // sky dome
  const sky = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 16), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color(0x4f86c6) }, bot: { value: horizon }, sun: { value: new THREE.Vector3(-.45, .5, .35).normalize() } },
    vertexShader: 'varying vec3 vP;void main(){vP=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'uniform vec3 top,bot,sun;varying vec3 vP;void main(){float h=clamp(vP.y*1.6,0.,1.);vec3 c=mix(bot,top,pow(h,.7));float s=max(dot(vP,sun),0.);c+=vec3(1.,.9,.7)*(pow(s,64.)*.8+pow(s,6.)*.12);gl_FragColor=vec4(c,1.);}'
  })); scene.add(sky);

  // lights
  scene.add(new THREE.HemisphereLight(0xcfe3ff, 0x4f6a35, .7));
  const sun = new THREE.DirectionalLight(0xfff1dc, 2.6); sun.position.set(-26, 32, 20); sun.castShadow = true;
  const sc = sun.shadow.camera, half = AL / 2 + 10; sc.left = -half; sc.right = half; sc.top = half; sc.bottom = -half; sc.near = 1; sc.far = 120;
  sun.shadow.mapSize.set(small ? 1024 : 2048, small ? 1024 : 2048); sun.shadow.bias = -.0005; sun.shadow.normalBias = .02;
  scene.add(sun, sun.target);
  const rim = new THREE.DirectionalLight(0xbcd2ff, .6); rim.position.set(20, 12, -30); scene.add(rim);

  // ground: noise-displaced terrain, flattened around the arena
  const g = grassMaps();
  const tg = new THREE.PlaneGeometry(500, 500, 160, 160); tg.rotateX(-Math.PI / 2);
  const tp = tg.attributes.position;
  for (let i = 0; i < tp.count; i++) {
    const x = tp.getX(i), z = tp.getZ(i);
    const dx = Math.max(0, Math.abs(x) - 18), dz = Math.max(0, Math.abs(z) - (AL / 2 + 14)), d = Math.hypot(dx, dz);
    const k = THREE.MathUtils.smoothstep(d, 0, 40);
    tp.setY(i, (noise(x * .012 + 9, z * .012, 5) - .45) * 22 * k + noise(x * .08, z * .08, 2) * .5 * k - .02);
  }
  tg.computeVertexNormals();
  const terrain = new THREE.Mesh(tg, new THREE.MeshStandardMaterial({ map: g.map, roughness: .95, envMapIntensity: .25 }));
  terrain.receiveShadow = true; scene.add(terrain);

  // arena sand
  const s = sandMaps(AL);
  const sand = new THREE.Mesh(new THREE.PlaneGeometry(22, AL + 2), new THREE.MeshStandardMaterial({ map: s.map, bumpMap: s.bump, bumpScale: .9, roughness: 1, envMapIntensity: .2 }));
  sand.rotation.x = -Math.PI / 2; sand.position.y = .02; sand.receiveShadow = true; scene.add(sand);

  // fence: low white boards on posts, gap at A
  const white = new THREE.MeshStandardMaterial({ color: 0xf8f6f1, roughness: .45, envMapIntensity: .6 });
  const fence = new THREE.Group(); scene.add(fence);
  const rail = (x1, z1, x2, z2) => { const L = Math.hypot(x2 - x1, z2 - z1); const m = new THREE.Mesh(new THREE.BoxGeometry(L, .14, .05), white); m.position.set((x1 + x2) / 2, .33, (z1 + z2) / 2); m.rotation.y = -Math.atan2(z2 - z1, x2 - x1); m.castShadow = m.receiveShadow = true; fence.add(m); };
  const hz = AL / 2;
  rail(-10, -hz, 10, -hz); rail(-10, -hz, -10, hz); rail(10, -hz, 10, hz); rail(-10, hz, -1.2, hz); rail(1.2, hz, 10, hz);
  const postPts = []; for (let z = -hz; z <= hz + .01; z += 2) postPts.push([-10, z], [10, z]); for (let x = -8; x <= 8; x += 2) if (Math.abs(x) > 1) postPts.push([x, -hz], [x, hz]);
  const posts = new THREE.InstancedMesh(new THREE.CylinderGeometry(.04, .05, .45, 8), white, postPts.length);
  postPts.forEach(([x, z], k) => posts.setMatrixAt(k, new THREE.Matrix4().makeTranslation(x, .22, z))); posts.castShadow = true; scene.add(posts);

  // letter markers (outside the fence) and centre-line decals
  const markers = {}, pickables = [];
  const M3 = l => { const [x, y] = letters[l]; return new THREE.Vector3(x - 10, 0, hz - y); };
  for (const l of Object.keys(letters)) {
    const p = M3(l), centre = Math.abs(p.x) < .1 && Math.abs(p.z) < hz - .1;
    if (centre) {
      const d = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.1), new THREE.MeshStandardMaterial({ map: decalTex(l), transparent: true, depthWrite: false, roughness: 1 }));
      d.rotation.x = -Math.PI / 2; d.position.set(p.x, .035, p.z); d.userData.letter = l; scene.add(d); markers[l] = d; pickables.push(d); continue;
    }
    const out = p.clone(); if (Math.abs(p.x) > 9) out.x += Math.sign(p.x) * 1.2; else out.z += Math.sign(p.z) * 1.2;
    const grp = new THREE.Group(); grp.position.copy(out);
    const tex = letterTex(l), face = new THREE.MeshStandardMaterial({ map: tex, roughness: .5, emissive: 0x000000 });
    const board = new THREE.Mesh(new THREE.BoxGeometry(.7, .7, .08), [white, white, white, white, face, white]);
    board.position.y = .75; board.castShadow = true; board.userData.letter = l; grp.add(board);
    const post = new THREE.Mesh(new THREE.CylinderGeometry(.05, .05, .5, 8), white); post.position.y = .25; post.castShadow = true; grp.add(post);
    if (Math.abs(p.x) > 9) grp.lookAt(new THREE.Vector3(0, 0, out.z)); else grp.lookAt(new THREE.Vector3(0, 0, 0));
    scene.add(grp); markers[l] = face; pickables.push(board); board.userData.mat = face;
  }

  // judge's box behind C
  const box = new THREE.Group(); box.position.set(0, 0, -hz - 6); scene.add(box);
  const wood = new THREE.MeshStandardMaterial({ color: 0xf2efe7, roughness: .6 }), roof = new THREE.MeshStandardMaterial({ color: 0x1f5b44, roughness: .5 });
  const wall = new THREE.Mesh(new THREE.BoxGeometry(4, 2.4, 3), wood); wall.position.y = 1.2; wall.castShadow = wall.receiveShadow = true; box.add(wall);
  const win = new THREE.Mesh(new THREE.BoxGeometry(3, .8, .05), new THREE.MeshStandardMaterial({ color: 0x1b2836, roughness: .1, metalness: .2 })); win.position.set(0, 1.6, 1.52); box.add(win);
  const rf = new THREE.Mesh(new THREE.CylinderGeometry(.01, 3.3, 1.2, 4, 1), roof); rf.position.y = 3; rf.rotation.y = Math.PI / 4; rf.scale.set(1, 1, .8); rf.castShadow = true; box.add(rf);

  // trees: instanced trunks + noise-displaced foliage blobs
  const r = rng(11), trees = [];
  while (trees.length < 46) {
    const a = r() * Math.PI * 2, d = 34 + r() * 90, x = Math.cos(a) * d, z = Math.sin(a) * d * 1.2;
    if (Math.abs(x) < 26 && Math.abs(z) < hz + 18) continue; trees.push([x, z, .8 + r() * .7]);
  }
  const trunk = new THREE.InstancedMesh(new THREE.CylinderGeometry(.18, .32, 4, 8), new THREE.MeshStandardMaterial({ color: 0x5b4430, roughness: .9 }), trees.length);
  const fg = new THREE.IcosahedronGeometry(1.6, 2), fp = fg.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < fp.count; i++) { v.fromBufferAttribute(fp, i); const k = 1 + (noise(v.x * 1.3 + 4, v.y * 1.3 + v.z, 3) - .5) * .55; fp.setXYZ(i, v.x * k, v.y * k, v.z * k); }
  fg.computeVertexNormals();
  const leaves = new THREE.InstancedMesh(fg, new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .85, flatShading: false, envMapIntensity: .3 }), trees.length * 4);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), col = new THREE.Color(); let li = 0;
  trees.forEach(([x, z, sz], k) => {
    const y0 = terrainHeight(x, z);
    trunk.setMatrixAt(k, m4.compose(new THREE.Vector3(x, y0 + 2 * sz, z), q, new THREE.Vector3(sz, sz, sz)));
    for (let j = 0; j < 4; j++) {
      const ox = (r() - .5) * 2.2 * sz, oz = (r() - .5) * 2.2 * sz, oy = 4 * sz + r() * 1.6 * sz, sc = sz * (.9 + r() * .6);
      leaves.setMatrixAt(li, m4.compose(new THREE.Vector3(x + ox, y0 + oy, z + oz), new THREE.Quaternion().setFromEuler(new THREE.Euler(r() * 3, r() * 3, 0)), new THREE.Vector3(sc, sc * .85, sc)));
      leaves.setColorAt(li, col.setHSL(.24 + r() * .06, .45 + r() * .15, .22 + r() * .1)); li++;
    }
  });
  trunk.castShadow = leaves.castShadow = true; scene.add(trunk, leaves);
  function terrainHeight(x, z) { const dx = Math.max(0, Math.abs(x) - 18), dz = Math.max(0, Math.abs(z) - (AL / 2 + 14)), k = THREE.MathUtils.smoothstep(Math.hypot(dx, dz), 0, 40); return (noise(x * .012 + 9, z * .012, 5) - .45) * 22 * k + noise(x * .08, z * .08, 2) * .5 * k; }

  // horse
  const horse = makeHorse(); scene.add(horse.root);
  const W3 = p => new THREE.Vector3(p[0] - 10, 0, hz - p[1]);
  const yawOf = d => Math.atan2(d[0], -d[1]);

  // hoof track
  const MAXT = 6000, tbuf = new Float32Array(MAXT * 3); let tn = 0;
  const tgeo = new THREE.BufferGeometry(); tgeo.setAttribute('position', new THREE.BufferAttribute(tbuf, 3)); tgeo.setDrawRange(0, 0);
  const track = new THREE.Line(tgeo, new THREE.LineBasicMaterial({ color: 0x6b4a2b, transparent: true, opacity: .55 })); track.frustumCulled = false; scene.add(track);
  const pushTrack = p => { if (tn >= MAXT) return; tbuf.set([p.x, .045, p.z], tn * 3); tn++; tgeo.attributes.position.needsUpdate = true; tgeo.setDrawRange(0, tn); };

  // camera + controls
  const camera = new THREE.PerspectiveCamera(50, W() / H(), .1, 900);
  camera.position.set(14, 9, hz + 16);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true; controls.maxPolarAngle = Math.PI / 2.05; controls.minDistance = 4; controls.maxDistance = 120; controls.target.set(0, 0, 0); controls.enabled = false;
  let camMode = 'follow';
  const camTarget = new THREE.Vector3();

  // state
  const st = { pos: new THREE.Vector3(0, 0, hz + 3.8), yaw: 0, gait: 'Trot', moving: false, phase: 0, path: null, d: 0, L: 0, cum: null, done: null, hint: null, hintT: 0 };
  horse.root.position.copy(st.pos);

  function setPose(dt) {
    const G = GAIT[st.gait] || GAIT.Trot, a = st.moving ? 1 : 0;
    horse.legs.forEach((lg, k) => {
      const qn = (st.phase + G.off[k]) % 1, swing = -Math.cos(qn * Math.PI * 2) * G.amp * a;
      const lift = qn > .5 ? Math.sin((qn - .5) * Math.PI * 2) * G.knee * a : 0;
      lg.hip.rotation.x = swing * (lg.front ? 1 : .9);
      lg.knee.rotation.x = lg.front ? lift : -lift * .8;
    });
    horse.body.position.y = a ? Math.abs(Math.sin(st.phase * Math.PI * 2)) * G.bob : 0;
    horse.body.rotation.x = st.gait === 'Galop' && a ? Math.sin(st.phase * Math.PI * 2) * .045 : 0;
    horse.neck.rotation.x = .62 + (a ? Math.sin(st.phase * Math.PI * 4) * (st.gait === 'Pas' ? .05 : .025) : Math.sin(performance.now() / 900) * .01);
  }

  const R = {
    place(p, dir) { st.pos.copy(W3(p)); st.yaw = yawOf(dir); horse.root.position.copy(st.pos); horse.root.rotation.y = st.yaw; },
    clear() { tn = 0; tgeo.setDrawRange(0, 0); },
    stop() { st.moving = false; st.path = null; st.done = null; },
    run(path, gait, done) {
      const pts = path.pts.map(W3), cum = [0];
      for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + pts[i].distanceTo(pts[i - 1]));
      Object.assign(st, { path: pts, cum, L: cum[cum.length - 1], d: 0, gait, moving: true, done, seg: 1 });
      if (st.L < .01) { st.moving = false; done && done(); }
    },
    hint(l) { st.hint = markers[l] || null; st.hintT = 0; },
    clearHint() { const m = st.hint; if (m) (m.material || m).emissive.setHex(0); st.hint = null; },
    flash(l, ok) { const m = markers[l]; if (!m) return; const mat = m.material || m; if (!mat.emissive) return; mat.emissive.setHex(ok ? 0x2f4fd8 : 0xc2272d); mat.emissiveIntensity = .6; setTimeout(() => mat.emissive.setHex(0), 450); },
    setCam(mode) { camMode = mode; controls.enabled = mode === 'free'; if (mode === 'free') { controls.target.copy(horse.root.position); } },
    speed: 1.35,
    destroy() { cancelAnimationFrame(raf); ro.disconnect(); renderer.domElement.removeEventListener('pointerup', pick); controls.dispose(); renderer.dispose(); pmrem.dispose(); scene.traverse(o => { if (o.geometry) o.geometry.dispose(); const ms = o.material ? [].concat(o.material) : []; ms.forEach(m => { for (const k in m) if (m[k] && m[k].isTexture) m[k].dispose(); m.dispose(); }); }); renderer.domElement.remove(); }
  };

  // picking letters
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(); let downAt = null;
  renderer.domElement.addEventListener('pointerdown', e => downAt = [e.clientX, e.clientY]);
  function pick(e) {
    if (!downAt || Math.hypot(e.clientX - downAt[0], e.clientY - downAt[1]) > 8) return;
    const b = renderer.domElement.getBoundingClientRect(); ndc.set((e.clientX - b.left) / b.width * 2 - 1, -(e.clientY - b.top) / b.height * 2 + 1);
    ray.setFromCamera(ndc, camera); const hit = ray.intersectObjects(pickables, false)[0];
    if (hit && onPick) onPick(hit.object.userData.letter);
  }
  renderer.domElement.addEventListener('pointerup', pick);

  // resize
  const ro = new ResizeObserver(() => { camera.aspect = W() / H(); camera.updateProjectionMatrix(); renderer.setSize(W(), H()); }); ro.observe(el);

  // loop
  const clock = new THREE.Clock(); let raf = 0;
  const tmp = new THREE.Vector3(), fwd = new THREE.Vector3();
  function tick() {
    raf = requestAnimationFrame(tick);
    const dt = Math.min(clock.getDelta(), .05);
    if (st.moving && st.path) {
      const v = (SPEED[st.gait] || 3.4) * R.speed; st.d = Math.min(st.L, st.d + v * dt);
      while (st.seg < st.cum.length - 1 && st.cum[st.seg] < st.d) st.seg++;
      const a = st.path[st.seg - 1], b = st.path[st.seg], seg = (st.cum[st.seg] - st.cum[st.seg - 1]) || 1, f = (st.d - st.cum[st.seg - 1]) / seg;
      st.pos.lerpVectors(a, b, f);
      const want = Math.atan2(b.x - a.x, b.z - a.z); let dy = want - st.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); st.yaw += dy * Math.min(1, dt * 10);
      st.phase = (st.phase + v * dt / (GAIT[st.gait] || GAIT.Trot).stride) % 1;
      pushTrack(st.pos);
      if (st.d >= st.L) { st.moving = false; const cb = st.done; st.done = null; cb && cb(); }
    }
    horse.root.position.copy(st.pos); horse.root.rotation.y = st.yaw; setPose(dt);
    if (st.hint) { st.hintT += dt; const mat = st.hint.material || st.hint; if (mat.emissive) { mat.emissive.setHex(0xe3ac17); mat.emissiveIntensity = .4 + .4 * Math.sin(st.hintT * 8); } }

    fwd.set(Math.sin(st.yaw), 0, Math.cos(st.yaw));
    if (camMode === 'follow') {
      tmp.copy(st.pos).addScaledVector(fwd, -7.5).add(new THREE.Vector3(0, 4.2, 0)); tmp.x += 2.2;
      camera.position.lerp(tmp, 1 - Math.exp(-dt * 2.5)); camTarget.lerp(tmp.copy(st.pos).add(new THREE.Vector3(0, 1.2, 0)).addScaledVector(fwd, 2), 1 - Math.exp(-dt * 4)); camera.lookAt(camTarget);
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
