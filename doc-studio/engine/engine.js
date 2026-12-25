// Documentary renderer. Every output frame is the average of N sub-renders, each
// taken from a different point on the lens AND a different instant while the
// shutter is open. That one trick gives real bokeh, motion blur and anti-aliasing.
import * as THREE from 'three';

const D2R = Math.PI / 180;
export const lensUniforms = { uFocus: { value: 10 }, uLens: { value: 0 }, uProj: { value: 1000 }, uRootN: { value: 4 } };

const VS = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }`;
const NOISE = `
float h21(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(h21(i),h21(i+vec2(1,0)),f.x), mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x), f.y); }
float fbm(vec2 p){ float a=.5, s=0.; for(int i=0;i<6;i++){ s+=a*vn(p); p=mat2(1.6,1.2,-1.2,1.6)*p; a*=.5; } return s; }`;

const COMPOSITE = `varying vec2 vUv; uniform sampler2D A, B; uniform float p, w; uniform int kind; uniform vec2 c; ${NOISE}
vec3 a(vec2 u){ return texture2D(A, u).rgb; } vec3 b(vec2 u){ return texture2D(B, u).rgb; }
void main(){ vec2 u=vUv; vec3 o; float asp=16./9.;
  if(kind==0) o=a(u);
  else if(kind==1){ // whip pan
    float s=p*1.0; vec2 q=u+vec2(s,0.); o = q.x<1. ? a(q) : b(q-vec2(1.,0.)); }
  else if(kind==2){ // ink: liquid luma matte growing from c
    vec2 q=(u-c)*vec2(asp,1.);
    float n=fbm(q*2.6+fbm(q*3.+4.)*1.6);
    float f=p*2.75 - length(q)*.95 - (n-.5)*1.7*smoothstep(0.,.25,p) - .12;
    float m=smoothstep(0.,.035,f);
    float edge=smoothstep(-.20,.0,f)*(1.-m);
    float wet=1.-smoothstep(.0,.22,f);
    o=mix(a(u)*(1.-.88*edge), b(u)*(1.-.55*wet), m); }
  else if(kind==3){ // wipe: something dark passes right in front of the lens
    float x=mix(1.55,-.55,p)+(u.y-.5)*.12; float half_=.42;
    float d=abs(u.x-x)-half_; float slab=1.-smoothstep(-.10,.06,d);
    vec3 s=vec3(.010,.009,.009)+vec3(.10,.045,.03)*smoothstep(.12,-.02,abs(d+.05))*.35;
    o=mix(u.x<x?a(u):b(u), s, slab); }
  else { // push: fly through c into the next shot
    float z=mix(1.,.10,p*p); vec2 q=c+(u-c)*z;
    float zb=mix(1.22,1.,1.-pow(1.-p,3.)); vec2 r=.5+(u-.5)*(1./zb);
    float m=smoothstep(.40,.78,p); o=mix(a(q)*(1.-smoothstep(.3,.75,p)*.7), b(r), m); }
  gl_FragColor=vec4(o*w, w); }`;

const BLUR = `varying vec2 vUv; uniform sampler2D T; uniform vec2 d; uniform float cut;
void main(){ vec3 s=vec3(0.); float n=0.; for(int i=-8;i<=8;i++){ float g=exp(-float(i*i)/24.);
  vec3 c=texture2D(T, vUv+d*float(i)).rgb; if(cut>0.){ float l=max(c.r,max(c.g,c.b)); c=mix(c*.0, c, smoothstep(cut*.5,cut*1.6,l)); c=min(c,vec3(6.)); }
  s+=c*g; n+=g; } gl_FragColor=vec4(s/n,1.); }`;

const FINISH = `varying vec2 vUv; uniform sampler2D T, G1, G2, M; uniform float seed, fringe, vig, grain, mist, glow, flick, fade, sat; uniform vec3 shadowTint, lightTint; ${NOISE}
vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){ vec2 c=vUv-.5; float r=dot(c*vec2(1.,.75),c*vec2(1.,.75));
  vec2 o=c*r*fringe;
  vec3 col=vec3(texture2D(T,vUv+o).r, texture2D(T,vUv).g, texture2D(T,vUv-o).b);
  col=mix(col, texture2D(M,vUv).rgb, mist);                 // black pro-mist softness
  col+=texture2D(G1,vUv).rgb*glow + texture2D(G2,vUv).rgb*glow*vec3(1.25,.72,.5); // halation runs warm
  col*=mix(1., smoothstep(.42,.02,r), vig)*flick;
  col=aces(col*.92);
  float l=dot(col,vec3(.2126,.7152,.0722)); col=mix(vec3(l),col,sat);
  col+=shadowTint*(1.-smoothstep(0.,.45,l)) + lightTint*smoothstep(.35,1.,l);
  col=pow(max(col,0.),vec3(1./2.2));
  vec2 px=vUv*vec2(1920.,1080.)/1.5; float g=(vn(px+seed*91.7)+h21(floor(px*1.5)+seed*13.1))*.5-.5;
  col+=g*grain*(1.-.55*l);
  gl_FragColor=vec4(col*fade,1.); }`;

export const LOOKS = {
  // tints are added after tone mapping: tiny numbers
  crime:   { fringe: .016, vig: .85, grain: .085, mist: .16, glow: .30, sat: .92, shadowTint: [.002, .003, .007], lightTint: [.02, .004, -.012] },
  archive: { fringe: .013, vig: .75, grain: .110, mist: .14, glow: .22, sat: .80, shadowTint: [.008, .005, .001], lightTint: [.02, .008, -.02] },
  game:    { fringe: .011, vig: .55, grain: .050, mist: .13, glow: .28, sat: 1.12, shadowTint: [.002, .003, .008], lightTint: [.015, .004, -.01] },
  clean:   { fringe: .012, vig: .70, grain: .060, mist: .14, glow: .38, sat: 1.0, shadowTint: [.001, .003, .006], lightTint: [0, 0, 0] },
};

export class Studio {
  constructor(w, h, fps = 30) {
    Object.assign(this, { w, h, fps });
    this.r = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
    this.r.setSize(w, h, false);
    this.r.outputColorSpace = THREE.LinearSRGBColorSpace;
    this.r.autoClear = false;
    this.r.shadowMap.enabled = true;
    this.r.shadowMap.type = THREE.PCFSoftShadowMap;
    this.r.shadowMap.autoUpdate = false;
    this.targets();
    this.cam = new THREE.PerspectiveCamera(30, w / h, 0.05, 600);
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2));
    this.quad.frustumCulled = false;
    this.qs = new THREE.Scene(); this.qs.add(this.quad);
    this.qc = new THREE.Camera();
    const mat = (fs, u, extra) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, depthTest: false, depthWrite: false, uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])), ...extra });
    this.mComp = mat(COMPOSITE, { A: null, B: null, p: 0, w: 1, kind: 0, c: new THREE.Vector2(.5, .5) }, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true });
    this.mBlur = mat(BLUR, { T: null, d: new THREE.Vector2(), cut: 0 });
    this.mFin = mat(FINISH, { T: null, G1: null, G2: null, M: null, seed: 0, fringe: 0, vig: 0, grain: 0, mist: 0, glow: 0, flick: 1, fade: 1, sat: 1, shadowTint: new THREE.Vector3(), lightTint: new THREE.Vector3() });
  }

  targets() {
    const { w, h } = this;
    const rt = (ww, hh, depth) => new THREE.WebGLRenderTarget(Math.round(ww), Math.round(hh), { type: THREE.HalfFloatType, depthBuffer: depth, magFilter: THREE.LinearFilter, minFilter: THREE.LinearFilter });
    this.rt = rt;
    this.A = rt(w, h, true); this.B = rt(w, h, true); this.acc = rt(w, h, false);
    this.g = [rt(w / 4, h / 4), rt(w / 4, h / 4), rt(w / 16, h / 16), rt(w / 16, h / 16), rt(w / 4, h / 4), rt(w / 4, h / 4)];
  }

  resize(w, h) {
    [this.A, this.B, this.acc, ...this.g].forEach((t) => t.dispose());
    Object.assign(this, { w, h }); this.r.setSize(w, h, false); this.targets();
  }

  draw(mat, target, clear = true) {
    this.quad.material = mat;
    this.r.setRenderTarget(target);
    if (clear) { this.r.setClearColor(0, 0); this.r.clear(); }
    this.r.render(this.qs, this.qc);
  }

  shoot(shot, t, target, lens, jit, N, sub) {
    const { cam } = this;
    const k = shot.camera(t);
    shot.update?.(t, sub, k);
    cam.position.set(...k.pos);
    cam.rotation.set(k.rot[0] * D2R, k.rot[1] * D2R, k.rot[2] * D2R, 'YXZ');
    cam.fov = 2 * Math.atan(10.125 / k.mm) / D2R;
    cam.updateProjectionMatrix();
    const P = cam.projectionMatrix.elements;
    const dx = lens[0] * k.blur, dy = lens[1] * k.blur;
    lensUniforms.uFocus.value = k.focus;
    lensUniforms.uLens.value = k.blur;
    lensUniforms.uProj.value = P[5] * this.h / 2;
    lensUniforms.uRootN.value = Math.sqrt(N);
    cam.translateX(dx); cam.translateY(dy);
    P[8] += -P[0] * dx / k.focus + jit[0] * 2 / this.w;
    P[9] += -P[5] * dy / k.focus + jit[1] * 2 / this.h;
    cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    cam.updateMatrixWorld();
    this.r.setRenderTarget(target);
    this.r.setClearColor(shot.bg ?? 0x000000, 1);
    this.r.clear();
    this.r.render(shot.scene, cam);
  }

  // How far the picture travels while the shutter is open decides the sample count.
  samples(shot, t, tr) {
    if (tr && tr.kind !== 'ink') return 32;
    const a = shot.camera(t), b = shot.camera(t + .5 / this.fps);
    const d = Math.hypot(...a.pos.map((v, i) => v - b.pos[i])) / Math.max(1, a.focus) + Math.hypot(...a.rot.map((v, i) => v - b.rot[i])) * .03;
    return Math.round(Math.min(32, (shot.samples || 14) + d * 320));
  }

  accumulate(film, t, quality = 1, shutter = 0.5) {
    const shot = film.at(t), tr = film.transitionAt(t);
    const N = Math.max(1, Math.round(this.samples(shot.shot, t, tr) * quality));
    this.r.setRenderTarget(this.acc); this.r.setClearColor(0, 0); this.r.clear();
    const spin = (Math.round(t * this.fps) * 0.7548776662) % 1 * 6.283;
    for (let i = 0; i < N; i++) {
      const rad = Math.sqrt((i + .5) / N), th = i * 2.399963 + spin;
      const lens = [rad * Math.cos(th), rad * Math.sin(th)];
      const jit = [((i * .7548776662 + .5) % 1) - .5, ((i * .5698402910 + .5) % 1) - .5];
      const st = t + (((i * 0.6180339887 + .5) % 1) - .5) * shutter / this.fps;
      const u = this.mComp.uniforms;
      let kind = 0;
      const now = tr || null;
      if (now) {
        this.shoot(now.from, st, this.A, lens, jit, N, i);
        this.shoot(now.to, st, this.B, lens, jit, N, i);
        kind = { whip: 1, ink: 2, wipe: 3, push: 4 }[now.kind];
        u.p.value = now.progress(st);
        u.c.value.set(...(now.center || [.5, .5]));
      } else this.shoot(shot.shot, st, this.A, lens, jit, N, i);
      u.A.value = this.A.texture; u.B.value = this.B.texture; u.kind.value = kind; u.w.value = 1 / N;
      this.draw(this.mComp, this.acc, false);
    }
    return shot;
  }

  frame(film, t, quality = 1) {
    const { shot } = this.accumulate(film, t, quality);
    const blur = (src, a, b, s, cut = 0) => {
      const u = this.mBlur.uniforms;
      u.T.value = src.texture; u.cut.value = cut; u.d.value.set(s / a.width, 0); this.draw(this.mBlur, a);
      u.T.value = a.texture; u.cut.value = 0; u.d.value.set(0, s / a.height); this.draw(this.mBlur, b);
    };
    const [a, b, c, d, e, f] = this.g;
    blur(this.acc, e, f, 0.6);          // mist
    blur(this.acc, a, b, 1, .75);       // tight glow
    blur(b, c, d, 1);                   // wide halation
    const tr = film.transitionAt(t), mix = tr ? tr.progress(t) : 0;
    const L0 = LOOKS[(tr ? tr.from : shot).look || 'clean'], L1 = LOOKS[(tr ? tr.to : shot).look || 'clean'], L = {};
    for (const k in L0) L[k] = Array.isArray(L0[k]) ? L0[k].map((v, i) => v + (L1[k][i] - v) * mix) : L0[k] + (L1[k] - L0[k]) * mix;
    const u = this.mFin.uniforms, n = Math.round(t * this.fps);
    for (const k of ['fringe', 'vig', 'grain', 'mist', 'glow', 'sat']) u[k].value = L[k];
    u.shadowTint.value.set(...L.shadowTint); u.lightTint.value.set(...L.lightTint);
    u.seed.value = (n * .6180339) % 7; u.flick.value = 1 + Math.sin(n * 2.1) * Math.sin(n * .73) * .012;
    u.fade.value = film.fade(t);
    u.T.value = this.acc.texture; u.G1.value = b.texture; u.G2.value = d.texture; u.M.value = f.texture;
    this.draw(this.mFin, null);
  }

  // Freeze a finished shot as a texture (for monitors, picture walls, "zoom out" reveals).
  still(film, t, scale = 1) {
    this.accumulate({ at: film.at, transitionAt: () => null }, t, 1);
    const out = this.rt(this.w * scale, this.h * scale, false);
    out.texture.generateMipmaps = true; out.texture.minFilter = THREE.LinearMipmapLinearFilter;
    const u = this.mComp.uniforms; u.A.value = this.acc.texture; u.kind.value = 0; u.w.value = 1;
    this.draw(this.mComp, out);
    return out.texture;
  }
}

// shots: [{ shot, start }], transitions: [{ at (cut point), dur, kind, center, ease }]
export function makeFilm({ shots, duration, fadeIn = .6, fadeOut = .8 }) {
  const list = shots.map((s, i) => ({ ...s, end: shots[i + 1]?.start ?? duration }));
  return {
    duration, list,
    at: (t) => list.find((s) => t < s.end) || list[list.length - 1],
    transitionAt(t) {
      for (let i = 1; i < list.length; i++) {
        const tr = list[i].transition;
        if (!tr) continue;
        const a = list[i].start - tr.dur * (tr.lead ?? .5), b = a + tr.dur;
        if (t >= a && t < b) return { ...tr, from: list[i - 1].shot, to: list[i].shot, progress: (x) => (tr.ease || ((u) => u))(Math.min(1, Math.max(0, (x - a) / tr.dur))) };
      }
      return null;
    },
    fade: (t) => Math.min(1, t / fadeIn, Math.max(0, (duration - t) / fadeOut)),
  };
}

export function disposeFilm(film) {
  for (const { shot } of film.list) shot.scene.traverse((o) => { o.geometry?.dispose(); o.shadow?.map?.dispose(); const m = o.material; if (!m) return; m.map?.dispose?.(); m.uniforms?.map?.value?.dispose?.(); m.dispose(); });
}
