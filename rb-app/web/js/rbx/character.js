// Rebuilds a player's avatar from its own parts and rigs it with one bone per R15 joint.
import * as T from '../../vendor/three.module.min.js';
import { RoundedBoxGeometry } from '../../vendor/RoundedBoxGeometry.js';
import { parseModel, walk } from './rbxm.js';
import { parseMesh } from './mesh.js';
import { asset, idOf, image, thumbs, avatarOf, Locked } from './net.js';
import { paint, fromPreview, faceRect, colourOf, tint } from './clothes.js';
import { facsFace, drawnFace } from './face.js';

export const TREE = [ // child, parent, attachment shared by both
  ['UpperTorso', 'LowerTorso', 'Waist'], ['Head', 'UpperTorso', 'Neck'],
  ...['Left', 'Right'].flatMap(s => [[s + 'UpperArm', 'UpperTorso', s + 'Shoulder'], [s + 'LowerArm', s + 'UpperArm', s + 'Elbow'], [s + 'Hand', s + 'LowerArm', s + 'Wrist'], [s + 'UpperLeg', 'LowerTorso', s + 'Hip'], [s + 'LowerLeg', s + 'UpperLeg', s + 'Knee'], [s + 'Foot', s + 'LowerLeg', s + 'Ankle']])];
const BODY = { 27: 'Torso', 28: 'RightArm', 29: 'LeftArm', 30: 'LeftLeg', 31: 'RightLeg' }, ACC = new Set([8, 41, 42, 43, 44, 45, 46, 47, 57, 58, 64, 65, 66, 67, 68, 69, 70, 71, 72]);
const cf = c => { const r = c?.r || [1, 0, 0, 0, 1, 0, 0, 0, 1], p = c?.p || [0, 0, 0]; return new T.Matrix4().set(r[0], r[1], r[2], p[0], r[3], r[4], r[5], p[1], r[6], r[7], r[8], p[2], 0, 0, 0, 1); };
const at = (x, y, z) => cf({ p: [x, y, z] }), hex = s => '#' + String(s || 'A3A2A5').replace('#', '');

// the classic block body, used wherever the player has no body part equipped or it can't be read
function blocks() {
  const P = {}, add = (n, w, h, d, torso, v0, v1, a) => { P[n] = { size: [w, h, d], block: { torso, v0, v1 }, at: Object.fromEntries(Object.entries(a).map(([k, p]) => [k, at(...p)])) }; };
  add('UpperTorso', 2, 1.6, 1, 1, 0, .8, { WaistRigAttachment: [0, -.8, 0], NeckRigAttachment: [0, .8, 0], LeftShoulderRigAttachment: [-1, .56, 0], RightShoulderRigAttachment: [1, .56, 0], BodyFrontAttachment: [0, -.2, -.5], BodyBackAttachment: [0, -.2, .5], NeckAttachment: [0, .8, 0], LeftCollarAttachment: [-1, .8, 0], RightCollarAttachment: [1, .8, 0] });
  add('LowerTorso', 2, .4, 1, 1, .8, 1, { RootRigAttachment: [0, -.2, 0], WaistRigAttachment: [0, .2, 0], LeftHipRigAttachment: [-.5, -.2, 0], RightHipRigAttachment: [.5, -.2, 0], WaistFrontAttachment: [0, -.2, -.5], WaistBackAttachment: [0, -.2, .5], WaistCenterAttachment: [0, -.2, 0] });
  for (const [s, k] of [['Left', -1], ['Right', 1]]) {
    add(s + 'UpperArm', 1, 1.17, 1, 0, 0, .5, { [s + 'ShoulderRigAttachment']: [-.5 * k, .345, 0], [s + 'ElbowRigAttachment']: [0, -.4, 0], [s + 'ShoulderAttachment']: [0, .585, 0] });
    add(s + 'LowerArm', 1, 1.05, 1, 0, .42, .86, { [s + 'ElbowRigAttachment']: [0, .3, 0], [s + 'WristRigAttachment']: [0, -.5, 0] });
    add(s + 'Hand', 1, .3, 1, 0, .88, 1, { [s + 'WristRigAttachment']: [0, .125, 0], [s + 'GripAttachment']: [0, -.15, 0] });
    add(s + 'UpperLeg', 1, 1.22, 1, 0, 0, .5, { [s + 'HipRigAttachment']: [0, .42, 0], [s + 'KneeRigAttachment']: [0, -.4, 0] });
    add(s + 'LowerLeg', 1, 1.19, 1, 0, .42, .87, { [s + 'KneeRigAttachment']: [0, .38, 0], [s + 'AnkleRigAttachment']: [0, -.55, 0] });
    add(s + 'Foot', 1, .3, 1, 0, .88, 1, { [s + 'AnkleRigAttachment']: [0, .1, 0], [s + 'FootAttachment']: [0, -.15, 0] });
  }
  P.Head = { size: [1.2, 1.2, 1.2], at: Object.fromEntries(Object.entries({ NeckRigAttachment: [0, -.6, 0], HatAttachment: [0, .6, 0], HairAttachment: [0, .6, 0], FaceFrontAttachment: [0, 0, -.6], FaceCenterAttachment: [0, 0, 0] }).map(([k, p]) => [k, at(...p)])) }; return P;
}
function blockGeo([w, h, d], { torso, v0, v1 }) {
  const g = new RoundedBoxGeometry(w * .985, h * 1.012, d * .985, 2, .045), uv = g.attributes.uv, W = torso ? 388 : 264, H = torso ? 272 : 284, side = ['right', 'left', 'top', 'bottom', 'back', 'front'], n = uv.count / 6;
  for (let i = 0; i < uv.count; i++) { const f = side[i / n | 0], hid = f === 'top' && v0 > 0 || f === 'bottom' && v1 < 1, [x, y, rw, rh] = faceRect(torso, hid ? 'front' : f), inner = f === 'top' && v0 > 0 || f === 'bottom' && v1 < 1, cap = !inner && (f === 'top' || f === 'bottom'), u = Math.min(.985, Math.max(.015, uv.getX(i))), v = inner ? f === 'top' ? .03 : .97 : Math.min(.985, Math.max(.015, 1 - uv.getY(i))); uv.setXY(i, (x + u * rw) / W, (y + (cap ? v : v0 + v * (v1 - v0)) * rh) / H); }
  return g;
}
const tex = c => { const t = new T.CanvasTexture(c); t.flipY = false; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; t.wrapS = t.wrapT = T.RepeatWrapping; return t; };
const stuff = (map, o = {}) => new T.MeshStandardMaterial({ map, roughness: .78, side: T.DoubleSide, ...o });
async function over(src, color) { const im = await image(src), c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d'); if (color) { g.fillStyle = color; g.fillRect(0, 0, c.width, c.height); } g.drawImage(im, 0, 0); return c; }
const rgb = c => Array.isArray(c) ? `rgb(${c.map(v => Math.round(v * 255))})` : '#a3a2a5';
function geoOf(m, size) {
  const g = new T.BufferGeometry(), b = new T.Box3(), pos = m.pos.slice(); const bad = new Set(); for (let i = 0; i < pos.length; i++) if (!Number.isFinite(pos[i])) { bad.add(i / 3 | 0); pos[i] = 0; } b.setFromArray(pos); const s = b.getSize(new T.Vector3()), k = size ? [0, 1, 2].map(i => s.getComponent(i) > 1e-3 ? size[i] / s.getComponent(i) : 1) : [1, 1, 1];
  for (let i = 0; i < pos.length; i++) pos[i] *= k[i % 3]; g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('normal', new T.BufferAttribute(m.nor, 3)); g.setAttribute('uv', new T.BufferAttribute(m.uv, 2)); let idx = m.idx; if (bad.size) { idx = []; for (let i = 0; i < m.idx.length; i += 3) if (!bad.has(m.idx[i]) && !bad.has(m.idx[i + 1]) && !bad.has(m.idx[i + 2])) idx.push(m.idx[i], m.idx[i + 1], m.idx[i + 2]); } g.setIndex(new T.BufferAttribute(new Uint32Array(idx), 1)); g.userData.k = k; return g;
}
const meshId = p => idOf(p.MeshId || p.MeshContent), texId = p => idOf(p.TextureID || p.TextureId || p.TextureContent);

async function readPart(inst) { const p = inst.props, a = {}, sa = inst.children.find(c => c.class === 'SurfaceAppearance')?.props; inst.children.forEach(c => { if (c.class === 'Attachment') a[c.props.Name] = cf(c.props.CFrame); }); return { name: p.Name, size: p.size || p.Size || p.InitialSize, mesh: await parseMesh(await asset(meshId(p))), tex: idOf(sa?.ColorMap || sa?.ColorMapContent) || texId(p), at: a, color: p.Color3uint8 }; }
async function bodyPart(id, kind) {
  const roots = parseModel(await asset(id)); let f; walk(roots, i => { if (i.class === 'Folder' && i.props.Name === 'R15ArtistIntent') f = i; }); if (!f) walk(roots, i => { if (i.class === 'Folder' && /^R15/.test(i.props.Name)) f ??= i; }); if (!f) return [];
  return (await Promise.all(f.children.filter(c => c.class === 'MeshPart').map(readPart))).map(p => ({ ...p, kind }));
}
async function accessory(id) {
  const roots = parseModel(await asset(id, 'avatar_meshpart_accessory')); let h, sa; walk(roots, i => { if (i.props.Name === 'Handle') h ??= i; if (i.class === 'SurfaceAppearance') sa = i; }); if (!h) throw Error('no handle');
  const part = await readPart(h), col = idOf(sa?.props.ColorMap || sa?.props.ColorMapContent), clear = sa?.props.AlphaMode === 1; let map = null; if (col || part.tex) map = tex(await over(col || part.tex, clear ? null : rgb(part.color)));
  return { ...part, map, clear };
}

/** Roblox-made hair used when a player's own hair can't be read. */
export const HAIR = { short: ['Short', 4735347390], spiky: ['Spiky', 16630147], medium: ['Medium', 5891039736], long: ['Long', 2956239660] };

/** user = null gives a plain block character. onStep(done, total) reports loading. */
export async function buildCharacter(user, onStep = () => {}, plain = {}, hairPick = 'auto') {
  const info = user ? await avatarOf(user.id) : { assets: [], bodyColor3s: plain };
  const B = info.bodyColor3s || {}, skin = { head: hex(B.headColor3), torso: hex(B.torsoColor3), leftArm: hex(B.leftArmColor3), rightArm: hex(B.rightArmColor3), leftLeg: hex(B.leftLegColor3), rightLeg: hex(B.rightLegColor3) };
  const soft = [], lostHair = [], parts = blocks(), missing = [], close = [], A = info.assets.filter(a => !/Animation|Emote/.test(a.assetType.name)), cloth = A.filter(a => [2, 11, 12].includes(a.assetType.id)), acc = [], t = {}; let head = null, done = 0; const total = A.length + 1, step = () => onStep(++done, total); let previews;
  await Promise.all(A.map(async a => {
    const k = a.assetType.id; try {
      if (k === 11 || k === 12 || k === 2) { const n = k === 11 ? 'shirt' : k === 12 ? 'pants' : 'tee';
        try { let id; walk(parseModel(await asset(a.id)), i => { id ??= idOf(i.props.ShirtTemplate || i.props.PantsTemplate || i.props.Graphic); }); t[n] = await image(id); }
        catch (e) { if (n === 'tee') throw e; previews ??= thumbs(cloth.map(c => c.id)); t[n] = await fromPreview((await previews)[a.id], n); close.push(a.name); } }
      else if (BODY[k]) (await bodyPart(a.id, BODY[k])).forEach(p => parts[p.name] = p);
      else if (k === 79) { let m; walk(parseModel(await asset(a.id, 'avatar_meshpart_head')), i => { if (i.class === 'MeshPart') m ??= i; }); const p = await readPart(m); if (p.mesh.pos.length < 30) { head = { ...p, empty: true }; return; } if (!p.mesh.facs) throw Error('no face rig'); p.map = tex(p.tex ? await over(p.tex, skin.head) : flat(skin.head)); head = p; }
      else if (ACC.has(k)) acc.push({ ...await accessory(a.id), hair: k === 41, kind: k });
    } catch (e) { if (k === 41) lostHair.push(a); (e instanceof Locked ? missing : (console.info('avatar item', a.name, e.message), missing)).push(a.name); } finally { step(); }
  }));
  if (lostHair.length && hairPick !== 'none' && acc.filter(a => a.hair).length === 0) try {
    const a = lostHair[0], look = await colourOf((await thumbs([a.id]))[a.id]), pick = hairPick === 'auto' ? look.tall > 1.12 ? 'long' : look.tall > .8 ? 'medium' : 'short' : hairPick, h = await accessory(HAIR[pick][1]);
    if (h.map) h.map = tex(tint(h.map.image, look.rgb)); acc.push(h); missing.splice(missing.indexOf(a.name), 1); close.push(a.name);
  } catch (e) { console.info('hair stand-in', e.message); }
  const C = paint({ ...t, skin, mesh: k => !parts[k.replace(/(Arm|Leg)$/, 'Upper$1')].block }), M = { Torso: stuff(tex(C.torso)) }; for (const k of ['LeftArm', 'RightArm', 'LeftLeg', 'RightLeg']) M[k] = stuff(tex(C[k]));
  const matFor = n => /Torso/.test(n) ? M.Torso : M[(/Left/.test(n) ? 'Left' : 'Right') + (/Arm|Hand/.test(n) ? 'Arm' : 'Leg')];
  if (head) parts.Head = head;

  // assemble at rest, then hang every part on its joint
  const root = new T.Group(), joints = {}, rest = { LowerTorso: new T.Matrix4() }, jp = { LowerTorso: new T.Vector3().setFromMatrixPosition(parts.LowerTorso.at.RootRigAttachment || at(0, 0, 0)) };
  for (const [c, p, a] of TREE) { const n = a + 'RigAttachment', pa = parts[p].at[n] || at(0, 0, 0), ca = parts[c].at[n] || at(0, 0, 0), w = rest[p].clone().multiply(pa); rest[c] = w.clone().multiply(ca.clone().invert()); jp[c] = new T.Vector3().setFromMatrixPosition(w); }
  const mk = n => { const b = new T.Bone(); b.name = n; joints[n] = b; return b; }; root.add(mk('LowerTorso')); joints.LowerTorso.position.copy(jp.LowerTorso); for (const [c, p] of TREE) { joints[p].add(mk(c)); joints[c].position.copy(jp[c]).sub(jp[p]); } root.updateMatrixWorld(true);
  const inv = n => joints[n].matrixWorld.clone().invert(), skinned = (p, place, mat, extra) => {
    const g = geoOf(p.mesh, p.size), s = p.mesh.skin, bones = [], invs = []; s.bones.forEach(b => { const e = extra?.get(b.name); if (e) { bones.push(e.node); invs.push(e.inv); } else { const n = joints[b.name] ? b.name : 'LowerTorso'; bones.push(joints[n]); invs.push(inv(n)); } });
    g.setAttribute('skinIndex', new T.BufferAttribute(s.si, 4)); g.setAttribute('skinWeight', new T.BufferAttribute(s.sw, 4)); const m = new T.SkinnedMesh(g, mat); m.bind(new T.Skeleton(bones, invs), place); m.frustumCulled = false; m.castShadow = m.receiveShadow = true; root.add(m); return m; };
  const hang = (m, n, place) => { m.applyMatrix4(joints[n].matrixWorld.clone().invert().multiply(place)); m.castShadow = m.receiveShadow = true; joints[n].add(m); return m; };
  for (const n in rest) { if (n === 'Head') continue; const p = parts[n]; if (p.block) hang(new T.Mesh(blockGeo(p.size, p.block), matFor(n)), n, rest[n]); else if (p.mesh.skin) skinned(p, rest[n], p.tex ? stuff(tex(await over(p.tex, rgb(p.color)))) : matFor(n)); else hang(new T.Mesh(geoOf(p.mesh, p.size), matFor(n)), n, rest[n]); }
  let face;
  if (head?.empty) face = { kind: 'none', set() {} };
  else if (head) { const k = geoOf(head.mesh, head.size).userData.k, extra = new Map(), S = new T.Matrix4().makeScale(...k), W = {}; head.mesh.skin.bones.forEach(b => { if (joints[b.name] || /^Root$|HumanoidRoot|DynamicHead/.test(b.name) && !head.mesh.facs.bones.includes(b.name)) return; const w = rest.Head.clone().multiply(new T.Matrix4().makeTranslation(...b.p.map((v, i) => v * k[i]))).multiply(cf({ r: b.r })); W[b.name] = w; const par = head.mesh.skin.bones[b.parent]?.name, up = extra.get(par), node = new T.Bone(); node.matrixAutoUpdate = false; (up ? up.node : joints.Head).add(node); const rl = (up ? W[par] : joints.Head.matrixWorld).clone().invert().multiply(w); node.matrix.copy(rl); extra.set(b.name, { node, rest: rl, inv: w.clone().invert() }); }); void S;
    skinned(head, rest.Head, stuff(head.map), extra); face = facsFace(head.mesh.facs, extra); }
  else { const pts = []; for (let i = 0; i <= 8; i++) { const a = i / 8 * Math.PI / 2; pts.push(new T.Vector2(.4 + Math.sin(a) * .2, -.4 - Math.cos(a) * .2)); } for (let i = 0; i <= 8; i++) { const a = i / 8 * Math.PI / 2; pts.push(new T.Vector2(.4 + Math.cos(a) * .2, .4 + Math.sin(a) * .2)); } pts.unshift(new T.Vector2(0, -.6)); pts.push(new T.Vector2(0, .6));
    const h = new T.Group(); h.add(new T.Mesh(new T.LatheGeometry(pts, 48), new T.MeshStandardMaterial({ color: skin.head, roughness: .7 }))); face = drawnFace(); const arc = 1.72, f = new T.Mesh(new T.CylinderGeometry(.606, .606, 1.02, 32, 1, true, Math.PI - arc / 2, arc), new T.MeshBasicMaterial({ map: face.texture, transparent: true, depthWrite: false })); h.children[0].castShadow = true; h.add(f); hang(h, 'Head', rest.Head); h.castShadow = false; }
  for (const a of acc) { let n, place; for (const k in a.at) { for (const pn in rest) if (parts[pn].at[k]) { n = pn; place = rest[pn].clone().multiply(parts[pn].at[k]).multiply(a.at[k].clone().invert()); break; } if (n) break; } if (!n) { n = 'Head'; place = rest.Head; } const mat = stuff(a.map, { ...(a.map ? {} : { color: rgb(a.color) }), alphaTest: a.clear ? .4 : 0 }); if (a.mesh.skin) skinned(a, place, mat); else { const m = hang(new T.Mesh(geoOf(a.mesh, a.size), mat), n, place), max = { 41: .1, 43: .1, 44: .14, 45: .16, 46: .24, 47: .24 }[a.kind]; if (max) { const at = Object.keys(a.at).find(k => parts[n].at[k]), pv = new T.Group(); if (at) pv.position.setFromMatrixPosition(parts[n].at[at]).add(new T.Vector3().setFromMatrixPosition(rest[n])).sub(jp[n]); joints[n].add(pv); pv.attach(m); m.position.copy(m.position); soft.push({ node: pv, joint: n, max }); } } }
  const feet = ['LeftFoot', 'RightFoot'].map(n => ({ n, drop: jp[n].y - (rest[n].elements[13] - parts[n].size[1] / 2) })), ground = Math.min(...feet.map(f => jp[f.n].y - f.drop)), dir = (a, b) => parts[a].block ? new T.Vector3(0, -1, 0) : jp[b].clone().sub(jp[a]).normalize();
  const tip = (n, v) => new T.Vector3().setFromMatrixPosition(rest[n]).add(new T.Vector3(...v)).sub(jp[n]).normalize();
  const aim = {}; for (const s of ['Left', 'Right']) Object.assign(aim, { [s + 'UpperArm']: dir(s + 'UpperArm', s + 'LowerArm'), [s + 'LowerArm']: dir(s + 'LowerArm', s + 'Hand'), [s + 'Hand']: tip(s + 'Hand', [0, -.3, 0]), [s + 'UpperLeg']: dir(s + 'UpperLeg', s + 'LowerLeg'), [s + 'LowerLeg']: dir(s + 'LowerLeg', s + 'Foot'), [s + 'Foot']: new T.Vector3(0, 0, -1) });
  const height = jp.Head.y + 1.2 - ground; step();
  return { root, joints, soft, aim, face, feet, rest: jp, hip: jp.LowerTorso.y - ground, height, lostHair: lostHair.length > 0, name: user?.name, missing, close, dispose() { root.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.map?.dispose(); o.material.dispose(); } }); } };
}
function flat(c) { const k = document.createElement('canvas'); k.width = k.height = 4; const g = k.getContext('2d'); g.fillStyle = c; g.fillRect(0, 0, 4, 4); return k; }
