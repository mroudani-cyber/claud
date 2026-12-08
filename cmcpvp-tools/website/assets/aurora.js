// Site background: a soft glow rising from a wavy horizon at the bottom of the screen, over a fine
// halftone dot field. One WebGL shader, drawn behind everything.
// Interactive: the horizon lifts toward the pointer, the dots swell under it, and a click or tap
// sends a ripple through the dots. Brand colours (red, pink, warm orange, a white rim).
(() => {
const box = document.querySelector('.bgfx'); if (!box) return;
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const cv = document.createElement('canvas'); cv.className = 'aurora'; box.prepend(cv);
const gl = cv.getContext('webgl', { antialias: false, alpha: false, premultipliedAlpha: false, powerPreference: 'low-power' });
if (!gl) { box.classList.add('noaurora'); return; }

const VS = 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';
const FS = `precision mediump float;
uniform vec2 R;uniform float T;uniform vec2 M;uniform float MA;uniform vec3 RP;uniform float D;
void main(){
  vec2 p=gl_FragCoord.xy, uv=p/R; float asp=R.x/R.y, x=uv.x;
  // the horizon: slow layered waves, lifted where the pointer is
  float md=(x-M.x/R.x)*asp;
  float h=.13+.03*sin(x*3.1+T*.33)+.018*sin(x*7.7-T*.47)+.01*sin(x*13.-T*.8);
  h+=.07*MA*exp(-md*md*7.);
  float d=uv.y-h;
  // colour drifts along the horizon: red, pink, warm orange
  vec3 red=vec3(.89,.09,.17), pink=vec3(.86,.16,.46), amber=vec3(1.,.42,.16), white=vec3(1.);
  float s=.5+.5*sin(x*2.4+T*.18), s2=.5+.5*sin(x*4.1-T*.23+1.7);
  vec3 col=mix(mix(red,pink,s*.8),amber,s2*.45);
  // glow above the horizon, a thin bright rim on it, a dark rounded mound below it
  float up=max(d,0.);
  float glow=exp(-up*8.)*.5+exp(-up*3.6)*.07;
  float rim=exp(-abs(d)*R.y*.045);
  vec3 c=col*glow+mix(col,white,.55)*rim*.6;
  if(d<0.) c=col*.05*exp(d*18.)+mix(col,white,.55)*rim*.6;
  // halftone dots: bigger where the glow is, under the pointer, and on a click ripple
  float cell=9.*D; vec2 q=mod(p,cell)-cell*.5;
  vec2 cp=p-mod(p,cell)+cell*.5;
  float pd=length(cp-M);
  float bump=MA*exp(-pd*pd/(170.*170.*D*D));
  float age=T-RP.z, rd=length(cp-RP.xy), ring=exp(-pow(rd-age*520.*D,2.)/(1800.*D*D))*exp(-age*1.6);
  float field=exp(-up*4.2)*.5*(d>0.?1.:0.)+.04;
  float wob=.5+.5*sin(cp.x*.013+cp.y*.017+T*.6);
  float r=cell*.5*clamp(field*(.7+.3*wob)+bump*.55+ring*.7,0.,.92);
  float dot=smoothstep(r,r-1.2*D,length(q));
  c+=mix(col,white,.25)*dot*(.13+bump*.3+ring*.45);
  gl_FragColor=vec4(c*.85,1.);
}`;
const sh = (t, src) => { const s = gl.createShader(t); gl.shaderSource(s, src); gl.compileShader(s); return s; };
const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) { box.classList.add('noaurora'); cv.remove(); return; }
gl.useProgram(pr);
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
const a = gl.getAttribLocation(pr, 'a'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
const U = n => gl.getUniformLocation(pr, n), uR = U('R'), uT = U('T'), uM = U('M'), uMA = U('MA'), uRP = U('RP'), uD = U('D');

let dpr = 1, W = 0, H = 0;
// On phones the address bar shows and hides while you swipe, which changes the window height.
// Resizing the glow every time makes it jump, so phones keep the tallest height and only redo it
// when the width changes (turning the phone).
const touch = matchMedia('(pointer: coarse)').matches;
let lastW = 0, cssH = 0;
const size = () => {
  const sameW = innerWidth === lastW;
  if (touch && sameW && innerHeight <= cssH) return;
  cssH = touch && sameW ? Math.max(innerHeight, cssH) : innerHeight; lastW = innerWidth;
  dpr = Math.min(touch ? 1 : 1.5, devicePixelRatio || 1); W = Math.round(innerWidth * dpr); H = Math.round(cssH * dpr);
  cv.width = W; cv.height = H; cv.style.height = cssH + 'px'; cv.style.bottom = 'auto'; gl.viewport(0, 0, W, H);
};
size(); addEventListener('resize', size);

// pointer, smoothed; its pull fades out a couple of seconds after it stops
const m = { x: innerWidth / 2, y: innerHeight * .8, tx: innerWidth / 2, ty: innerHeight * .8, a: 0, ta: 0, last: -9 };
const rp = { x: -9999, y: -9999, t: -99 };
const t0 = performance.now(), now = () => (performance.now() - t0) / 1000;
// a finger swiping to scroll is not pointing at anything: only a mouse or pen moves the glow
addEventListener('pointermove', e => { if (e.pointerType === 'touch') return; m.tx = e.clientX; m.ty = e.clientY; m.last = now(); }, { passive: true });
addEventListener('pointerdown', e => { if (e.pointerType === 'touch') return; m.tx = m.x = e.clientX; m.ty = m.y = e.clientY; m.last = now(); rp.x = e.clientX; rp.y = e.clientY; rp.t = now(); }, { passive: true });

const draw = t => {
  m.x += (m.tx - m.x) * .08; m.y += (m.ty - m.y) * .08;
  m.ta = t - m.last < 1.8 ? 1 : 0; m.a += (m.ta - m.a) * .04;
  gl.uniform2f(uR, W, H); gl.uniform1f(uT, t); gl.uniform1f(uD, dpr);
  gl.uniform2f(uM, m.x * dpr, (innerHeight - m.y) * dpr); gl.uniform1f(uMA, m.a);
  gl.uniform3f(uRP, rp.x * dpr, (innerHeight - rp.y) * dpr, rp.t);
  gl.drawArrays(gl.TRIANGLES, 0, 3);
};
if (still) { draw(4); addEventListener('resize', () => draw(4)); return; }
let on = true;
document.addEventListener('visibilitychange', () => { on = !document.hidden; if (on) requestAnimationFrame(loop); });
const loop = () => { if (!on) return; draw(now()); requestAnimationFrame(loop); };
requestAnimationFrame(loop);
})();
