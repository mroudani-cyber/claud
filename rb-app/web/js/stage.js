// The one live 3D view. It holds your character and moves between the studio, profile and onboarding.
import * as T from '../vendor/three.module.min.js';
import { buildCharacter } from './rbx/character.js';
import { Tracker, loadModels, FOV } from './track.js';
import { Erase } from './ar.js';
import { S, save, has, media } from './store.js';

export const BACKS = {
  real: { name: 'Your room', c: ['#8fb7a2', '#e9d9c0'] },
  studio: { name: 'Studio', c: ['#f4f5f8', '#d3d8e3'] }, night: { name: 'Night', c: ['#1b2034', '#0a0c14'] }, sky: { name: 'Sky', c: ['#4aa3ff', '#cfe9ff'] }, sunset: { name: 'Sunset', c: ['#ff8a5c', '#ffd9a0'] },
  mint: { name: 'Mint', c: ['#22b58c', '#c8f5dc'] }, pink: { name: 'Pink', c: ['#ff6f9c', '#ffd6e2'] }, grape: { name: 'Grape', c: ['#5a3fd6', '#c3b4ff'] }, green: { name: 'Green screen', c: ['#00b140', '#00b140'], flat: true },
};
let R, scene, cam, sun, hemi, floor, raf, last = 0, ch = null, building, box, opt = {}, bgTex = {}, size = '';
const look = { y: 2.6, d: 13, h: 2.8 }, subs = new Set();
export const tracker = new Tracker();
export const camera = () => cam;
export const onCharacter = f => (subs.add(f), () => subs.delete(f));
export const character = () => ch; export const canvas = () => R?.domElement;

function boot() {
  if (R) return true; if (R === null) return false;
  try { R = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: false, powerPreference: 'high-performance' }); } catch { R = null; return false; }
  R.toneMapping = T.NeutralToneMapping; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap; scene = new T.Scene(); cam = new T.PerspectiveCamera(30, 1, .1, 100);
  hemi = new T.HemisphereLight('#ffffff', '#b4bccd', 2.5); sun = new T.DirectionalLight('#fff6ea', 2.3); sun.position.set(-4, 9, 8); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); sun.shadow.radius = 6; sun.shadow.normalBias = .05; Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 8, bottom: -4, near: 1, far: 30 });
  floor = new T.Mesh(new T.PlaneGeometry(40, 40), new T.ShadowMaterial({ opacity: .16 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(hemi, sun, floor); R.domElement.className = 'live'; return true;
}
const colors = () => { const h = s => s.slice(1); return { headColor3: h(S.colors.skin), leftArmColor3: h(S.colors.skin), rightArmColor3: h(S.colors.skin), torsoColor3: h(S.colors.shirt), leftLegColor3: h(S.colors.pants), rightLegColor3: h(S.colors.pants) }; };
/** (re)build the character for the linked account. Resolves to what couldn't be read. */
export function loadCharacter(onStep) {
  if (!boot()) return Promise.reject(Error('3D graphics are not available on this device'));
  const job = building = buildCharacter(S.roblox, onStep, colors(), S.hair).then(c => { if (job !== building) { c.dispose(); return c; } if (ch) { scene.remove(ch.root); ch.dispose(); } ch = c; ch.root.rotation.y = Math.PI; scene.add(ch.root); portrait(); subs.forEach(f => f(c)); return c; }); return job;
}
function portrait() {
  const keep = { w: R.domElement.width, h: R.domElement.height, pr: R.getPixelRatio() }, t = new Tracker(); for (let i = 0; i < 20; i++) t.apply(ch, .1); ch.face.set({ mouthSmileLeft: .6, mouthSmileRight: .6 }); ch.root.rotation.y = Math.PI - .3;
  R.setPixelRatio(1); R.setSize(256, 256, false); const c = new T.PerspectiveCamera(24, 1, .1, 50); c.position.set(0, ch.height - .45, 7.4); c.lookAt(0, ch.height - .62, 0); scene.background = back('sky'); R.autoClear = true; light(1, null); ch.root.scale.setScalar(1); ch.root.position.set(0, 0, 0); R.render(scene, c); S.me.photo = R.domElement.toDataURL('image/jpeg', .88); save('me'); ch.root.rotation.y = Math.PI; scene.background = opt.bg === 'real' ? null : back(opt.bg); R.setPixelRatio(keep.pr); R.setSize(keep.w / keep.pr, keep.h / keep.pr, false); size = '';
}
export async function loadMine(id) { const b = await media.get(id); if (!b) throw Error('gone'); const im = await createImageBitmap(b, { imageOrientation: 'flipY' }), t = new T.Texture(im); t.flipY = false; t.colorSpace = T.SRGBColorSpace; t.needsUpdate = true; bgTex.mine?.dispose(); bgTex.mine = t; if (opt.bg === 'mine' && scene) scene.background = t; }
function back(k) { if (!k) return null; if (!bgTex[k]) { const c = document.createElement('canvas'); c.width = 8; c.height = 512; const g = c.getContext('2d'), l = g.createLinearGradient(0, 0, 0, 512), b = BACKS[k] || BACKS.studio; l.addColorStop(0, b.c[0]); l.addColorStop(1, b.c[1]); g.fillStyle = l; g.fillRect(0, 0, 8, 512); bgTex[k] = new T.CanvasTexture(c); bgTex[k].colorSpace = T.SRGBColorSpace; } return bgTex[k]; }

/** o: { video, bg, frame: 'auto'|'face'|'body', drag, onSeen } */
export function mount(el, o = {}) {
  if (!boot()) return; box = el; opt = o; size = ''; el.append(R.domElement); el.classList.toggle('wait', !ch); scene.background = o.bg === 'real' ? null : back(o.bg); floor.visible = !BACKS[o.bg]?.flat; floor.material.opacity = BACKS[o.bg] ? .18 : .22; if (!o.video) { tracker.reset(); tracker.ar = false; }
  if (!ch && !building) loadCharacter().catch(() => {}); cancelAnimationFrame(raf); last = 0; raf = requestAnimationFrame(frame);
  el.onpointerdown = o.drag ? e => { let x = e.clientX; el.setPointerCapture(e.pointerId); el.onpointermove = m => { spin += (m.clientX - x) * .012; x = m.clientX; }; el.onpointerup = el.onpointercancel = () => { el.onpointermove = null; }; } : null;
}
export function setBack(k) { opt.bg = k; scene.background = k === 'real' ? null : back(k); eng?.mask(k === 'real'); tracker.q = {}; tracker.head = null; if (k !== 'real') erase?.free(); floor.visible = !BACKS[k]?.flat; }
export const setFrame = k => { opt.frame = k; };
export function unmount(el) { if (el && el !== box) return; cancelAnimationFrame(raf); raf = 0; box = null; R?.domElement.remove(); }
let spin = 0, eng = null, busy = false, erase = null, seenAt = -1, prevT = 0;
export async function startTracking() { const e = await loadModels(opt.bg === 'real'); tracker.reset(); erase?.wipe(); eng = e; e.mask(opt.bg === 'real'); } export const stopTracking = () => { eng = null; erase?.free(); };
/** while recording, the picture is held at a fixed size so the video has a steady resolution */
export let fixed = null; export const fix = v => { fixed = v; size = ''; };

let grab, pen;
/** grab the newest camera frame and hand it to the models; the picture comes back together with its result, so they always match */
async function track(now) {
  const v = opt.video, my = eng; if (busy || !my || !v?.videoWidth || v.currentTime === seenAt && !(v.paused && now - prevT > 120)) return; busy = true; seenAt = v.currentTime;
  try { const k = Math.min(1, 960 / Math.max(v.videoWidth, v.videoHeight)), w = Math.round(v.videoWidth * k), h = Math.round(v.videoHeight * k); if (!grab || grab.width !== w || grab.height !== h) { grab = new OffscreenCanvas(w, h); pen = grab.getContext('2d', { alpha: false }); } pen.drawImage(v, 0, 0, w, h); const im = grab.transferToImageBitmap(); const r = await my.run(im, now, tracker.hint, tracker.flying); if (r && eng === my && opt.video === v) feed(r, now); else r?.im?.close(); } catch (e) { console.warn('frame', e.message); } busy = false;
}
/** resolves once the first camera picture has been through the models */
export const firstFrame = () => new Promise(r => { first = r; }); let first = null;
export const health = { fps: 0, stat: null };
export function feed(r, now) {
  if (prevT) health.fps += (1000 / Math.max(1, now - prevT) - health.fps) * .1; health.stat = r.stat;
  if (first && (tracker.seen.body || tracker.seen.face || ++tries > 4)) { first(); first = null; tries = 0; }
  const dt = Math.min(.25, Math.max(.008, (now - prevT) / 1000)); prevT = now; tracker.mirror = S.cam.mirror; tracker.ar = opt.bg === 'real'; tracker.take(r, dt); if (tracker.ar) { erase ??= new Erase(R); erase.take(r.im, r.mask, r.shift, r.around); if (r.tone) { const l = Math.max(...r.tone, .05); tone.lerp(new T.Color(...r.tone.map(x => .55 + .45 * x / l)), .08); power += (Math.min(1.15, .45 + l * 1.05) - power) * .08; } } else r.im?.close();
  const B = BACKS[opt.bg]; opt.onLight?.(tracker.ar ? r.around || r.tone : B ? [1, 3, 5].map(i => (parseInt(B.c[0].slice(i, i + 2), 16) + parseInt(B.c[1].slice(i, i + 2), 16)) / 510) : null);
  const s = tracker.seen, near = s.face && tracker.at[2] > .62, dark = !s.face && !s.body && Math.max(...(r.tone || [1])) < .16, key = [s.body, s.face, s.legs, near, dark].join(); s.near = near; s.dark = dark; if (key !== opt.key) { opt.key = key; opt.onSeen?.(s); }
}
let tries = 0; const tone = new T.Color(1, 1, 1); let power = 1;

function frame(now) {
  raf = requestAnimationFrame(frame); if (!box?.isConnected) return unmount(); const dt = last ? Math.min((now - last) / 1000, .1) : .016; last = now; track(now); draw(now, dt);
}
let pace = .016, sharp = 1; // a phone that can't keep up gets a softer picture, not a slower one
export function draw(now, dt) {
  const w = box.clientWidth, h = box.clientHeight; if (!w || !h || !ch) return; box.classList.remove('wait');
  if (!fixed && opt.video && dt < .1) { pace += (dt - pace) * .03; if (pace > .026 && sharp > .55) { sharp -= .15; pace = .018; } } const dpr = Math.min(devicePixelRatio || 1, 2) * (opt.video ? sharp : 1), fw = fixed?.w || Math.round(w * dpr), fh = fixed?.h || Math.round(h * dpr), k = fw + 'x' + fh; if (k !== size) { size = k; R.setPixelRatio(1); R.setSize(fw, fh, false); cam.aspect = fw / fh; cam.updateProjectionMatrix(); }
  const live = tracker.blind < (opt.bg === 'real' ? 2.5 : .7), t = now / 1000, real = opt.bg === 'real' && opt.video; if (!live) { const b = Math.max(0, 1 - Math.abs((t % 3.7) - .12) / .11); Object.assign(tracker.expr, { eyeBlinkLeft: b, eyeBlinkRight: b, mouthSmileLeft: .42, mouthSmileRight: .42, jawOpen: 0, browInnerUp: .1 }); }
  ch.root.rotation.y = Math.PI; if (!real && ch.root.scale.x !== 1) { ch.root.scale.setScalar(1); ch.root.position.set(0, 0, 0); } tracker.apply(ch, dt);
  if (real) return room(dt, live); light(1, null);
  if (!live && S.set.motion) { const s = Math.sin(t * 1.9), J = ch.joints; J.Head.rotateY(Math.sin(t * .6) * .16); J.Head.rotateX(s * .02); J.UpperTorso.rotateX(s * .012); J.LeftUpperArm.rotateZ(-.03 - s * .02); J.RightUpperArm.rotateZ(.03 + s * .02); }
  if (!opt.drag) spin += (0 - spin) * .1; ch.root.rotation.y = Math.PI + spin;
  let f = opt.frame || 'body'; if (f === 'auto') f = !live || tracker.seen.legs || tracker.air > .1 ? 'body' : tracker.seen.hips && tracker.p?.[23].vis > .8 ? 'half' : 'face';
  const tall = cam.aspect < 1, H = ch.height, goal = f === 'face' ? { y: H - .8, d: tall ? 9 : 6.6, h: H - .6 } : f === 'half' ? { y: H - 1.7, d: tall ? 11 : 8.4, h: H - 1.2 } : { y: H * .5, d: (tall ? Math.max(14, 7.4 / cam.aspect) : 13) * (opt.zoom || 1), h: H * .58 }; if (box !== opt.b0) { opt.b0 = box; Object.assign(look, goal); } if (f === 'body' && live) { let wide = 0; for (const n of ['LeftHand', 'RightHand', 'LeftFoot', 'RightFoot']) wide = Math.max(wide, Math.abs(ch.joints[n].matrixWorld.elements[12])); goal.d = Math.max(goal.d, (wide + .7) / (Math.tan(Math.PI / 12) * cam.aspect)); const up = Math.min(3, tracker.air / .3); goal.y += up * .45; goal.h += up * .45; goal.d += up * 1.6; }
  const q = 1 - Math.exp(-dt * 4); for (const i in goal) look[i] += (goal[i] - look[i]) * q;
  const lift = opt.lift || 0; cam.fov = 30; cam.updateProjectionMatrix(); cam.position.set(0, look.h + lift, look.d); cam.lookAt(0, look.y + lift, 0); floor.position.set(0, 0, 0); scene.background ??= back(opt.bg); R.autoClear = true; R.render(scene, cam);
}
function light(s, at) {
  const c = sun.shadow.camera, r = 6 * s; if (c.right !== r) { Object.assign(c, { left: -r, right: r, top: 8 * s, bottom: -4 * s, near: .1, far: 30 * s }); c.updateProjectionMatrix(); sun.shadow.normalBias = .05 * s; } const o = at || { x: 0, y: 0, z: 0 }; sun.position.set(o.x - 4 * s, o.y + 9 * s, o.z + 8 * s); sun.target.position.set(o.x, o.y, o.z); if (!sun.target.parent) scene.add(sun.target); if (!at) { hemi.intensity = 2.5; sun.intensity = 2.3; hemi.color.set('#fff'); sun.color.set('#fff6ea'); } else { hemi.intensity = 2.3 * power; sun.intensity = 1.9 * power; hemi.color.copy(tone); sun.color.copy(tone); }
}
/** your own surroundings, without you in them */
function room(dt, live) {
  R.autoClear = false; R.clear(); if (!erase?.ready) return; const W = R.domElement.width, H = R.domElement.height; erase.draw(W, H, S.cam.mirror); R.clearDepth(); tracker.view = Math.min(erase.w / erase.h * erase.cut.x, erase.cut.y);
  const on = live && tracker.stand(ch, dt); ch.root.visible = on; if (on) { const s = ch.root.scale.x; light(s, ch.root.position); cam.position.set(0, 0, 0); cam.rotation.set(0, 0, 0); cam.fov = 2 * Math.atan(Math.tan(FOV * Math.PI / 360) * erase.cut.y) * 180 / Math.PI; cam.updateProjectionMatrix(); const fl = tracker.seen.legs && tracker.floor !== null; floor.visible = fl; if (fl) floor.position.set(ch.root.position.x, tracker.floor, ch.root.position.z); scene.background = null; R.render(scene, cam); ch.root.visible = true; }
}
document.addEventListener('visibilitychange', () => { last = 0; });
export const recSize = () => has('plus') ? { w: 1080, h: 1920 } : { w: 720, h: 1280 };
