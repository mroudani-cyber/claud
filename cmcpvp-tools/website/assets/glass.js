/* Liquid glass words. Each word is a height field; between two words the shapes melt into each other
   while the letters turn to glass that bends the film frame behind them. At rest they are made of the kit's own item. */
window.Glass = class {
  constructor(cv, words, tall) {
    this.cv = cv; this.words = words; this.tall = tall; this.tex = {}; this.key = '';
    const g = this.g = cv.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false }); if (!g) { this.c2 = cv.getContext('2d'); return; }
    const sh = (t, s) => { const o = g.createShader(t); g.shaderSource(o, s); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS)) console.error(g.getShaderInfoLog(o)); return o; };
    const p = this.p = g.createProgram();
    g.attachShader(p, sh(g.VERTEX_SHADER, 'attribute vec2 a;varying vec2 u;void main(){u=a*.5+.5;u.y=1.-u.y;gl_Position=vec4(a,0,1);}'));
    g.attachShader(p, sh(g.FRAGMENT_SHADER, `precision highp float;varying vec2 u;uniform sampler2D A,B,F,MA,MB;uniform float t,y,bh,tall;uniform vec2 px;
      vec2 q(vec2 v){return vec2(v.x,(v.y-y)/bh+.5);}
      float in01(vec2 v){return step(0.,v.y)*step(v.y,1.);}
      float hg(vec2 v,float m,float k){v=q(v);if(in01(v)<.5)return 0.;vec3 a=texture2D(A,v).rgb,b=texture2D(B,v).rgb;
        float ha=mix(mix(a.r,a.g,k),a.b,m),hb=mix(mix(b.r,b.g,k),b.b,m);return mix(ha,hb,smoothstep(.12,.88,t));}
      void main(){
        float m=sin(3.14159*t);m=m*m*(3.-2.*m);
        // the surface runs a little, like a thick liquid
        vec2 w=vec2(sin(u.y*17.+t*7.)+sin(u.y*31.-t*5.),cos(u.x*13.+t*6.))*m*vec2(.006,.010);
        vec2 v=u+w;float th=mix(.5,.36,m),e=mix(.10,.045,m);
        float h=hg(v,m*.92,.0);float al=smoothstep(th-e,th+e,h);if(al<.004){gl_FragColor=vec4(0.);return;}
        float d=7.;vec2 n=vec2(hg(v+vec2(px.x*d,0.),m,1.)-hg(v-vec2(px.x*d,0.),m,1.),hg(v+vec2(0.,px.y*d),m,1.)-hg(v-vec2(0.,px.y*d),m,1.));
        float rim=clamp(length(n)*1.7,0.,1.);
        vec2 r=n*vec2(.13,.13*px.y/px.x);
        vec3 gl=vec3(texture2D(F,u+r*1.12).r,texture2D(F,u+r).g,texture2D(F,u+r*.88).b);
        float sp=pow(clamp(dot(normalize(vec3(-n*3.2,.55)),normalize(vec3(-.45,-.75,.6))),0.,1.),14.);
        gl=gl*1.12+.07+rim*rim*.22+sp*.85;
        vec2 c=q(u);vec3 fa=texture2D(MA,c).rgb,fb=texture2D(MB,c).rgb;vec3 fi=mix(fa,fb,step(.5,t));
        fi*=1.+n.y*.42;fi+=sp*.22;
        vec3 o=mix(fi,gl,smoothstep(.0,.55,m));gl_FragColor=vec4(o,1.)*al;}`));
    g.linkProgram(p); g.useProgram(p); const b = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, b); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); g.enableVertexAttribArray(0); g.bindAttribLocation(p, 0, 'a'); g.linkProgram(p); g.useProgram(p); g.vertexAttribPointer(0, 2, g.FLOAT, false, 0, 0);
    this.L = {}; for (const n of ['A', 'B', 'F', 'MA', 'MB', 't', 'y', 'bh', 'tall', 'px']) this.L[n] = g.getUniformLocation(p, n);
    ['A', 'B', 'F', 'MA', 'MB'].forEach((n, i) => g.uniform1i(this.L[n], i)); this.frame = this.mk();
  }
  mk(near) { const g = this.g, t = g.createTexture(); g.bindTexture(g.TEXTURE_2D, t); for (const [k, v] of [[g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE], [g.TEXTURE_MIN_FILTER, near ? g.NEAREST : g.LINEAR], [g.TEXTURE_MAG_FILTER, near ? g.NEAREST : g.LINEAR]]) g.texParameteri(g.TEXTURE_2D, k, v); return t; }
  put(t, c) { const g = this.g; g.bindTexture(g.TEXTURE_2D, t); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, c); return t; }
  size(w, h) { this.cv.width = w; this.cv.height = h; this.band = this.tall() ? .34 : .62; this.tex = {}; this.key = ''; }
  /* the word as three heights: sharp, softened, melted */
  word(i) {
    if (this.tex[i]) return this.tex[i]; const W = this.tall() ? 900 : 1400, H = Math.round(W * this.band * this.cv.height / this.cv.width), s = this.words[i][0];
    const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, W, H);
    if (s) {
      x.font = '900 200px Archivo'; if ('fontStretch' in x) x.fontStretch = this.tall() ? (s.length > 6 ? 'extra-condensed' : 'condensed') : 'expanded'; if ('letterSpacing' in x) { x.letterSpacing = '-6px'; x.wordSpacing = '26px'; }
      const m = x.measureText(s), cap = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent, k = Math.min(W * .93 / m.width, H * (this.tall() ? .60 : .62) / cap);
      x.translate(W / 2, H / 2); x.scale(k, k); x.fillStyle = '#fff'; x.fillText(s, -m.width / 2 + 3, m.actualBoundingBoxAscent - cap / 2); x.setTransform(1, 0, 0, 1, 0, 0);
    }
    const soft = r => { let a = c; for (let n = 0; n < 2; n++) { const o = document.createElement('canvas'), z = r / (1 + n); o.width = Math.max(2, W / z | 0); o.height = Math.max(2, H / z | 0); const y = o.getContext('2d'); y.imageSmoothingQuality = 'high'; let p = a, pw = p.width, ph = p.height; while (pw > o.width * 2) { const q = document.createElement('canvas'); pw >>= 1; ph >>= 1; q.width = pw; q.height = ph; q.getContext('2d').drawImage(p, 0, 0, pw, ph); p = q; } y.drawImage(p, 0, 0, o.width, o.height); const b = document.createElement('canvas'); b.width = W; b.height = H; const v = b.getContext('2d'); v.imageSmoothingQuality = 'high'; v.drawImage(o, 0, 0, W, H); a = b; } return a.getContext('2d').getImageData(0, 0, W, H).data; };
    const d = x.getImageData(0, 0, W, H), g1 = soft(W / 130), g2 = soft(W / 48); for (let j = 0; j < d.data.length; j += 4) { d.data[j + 1] = g1[j]; d.data[j + 2] = g2[j]; } x.putImageData(d, 0, 0);
    return this.tex[i] = { t: this.put(this.mk(), c), m: this.put(this.mk(true), this.stuff(i)) };
  }
  /* blocks of colour taken from the item itself: light on top, dark at the bottom, like its own texture */
  stuff(i) {
    const im = this.words[i][1], c = document.createElement('canvas'), W = c.width = this.tall() ? 64 : 112, H = c.height = Math.max(8, Math.round(W * this.band * this.cv.height / this.cv.width)), x = c.getContext('2d'); let pal = [[255, 255, 255]];
    if (Array.isArray(im)) pal = im;
    else if (im && im.naturalWidth) { const o = document.createElement('canvas'); o.width = o.height = 16; const y = o.getContext('2d'); y.imageSmoothingEnabled = false; y.drawImage(im, 0, 0, 16, 16); const d = y.getImageData(0, 0, 16, 16).data; pal = []; for (let j = 0; j < d.length; j += 4) if (d[j + 3] > 200) pal.push([d[j], d[j + 1], d[j + 2]]); const only = this.words[i][2]; if (only) { const f = pal.filter(only); if (f.length > 5) pal = f; } }
    const l = p => p[0] * .3 + p[1] * .59 + p[2] * .11; pal.sort((a, b) => l(b) - l(a)); pal = pal.slice(0, Math.max(1, Math.ceil(pal.length * .8))); let r = 7 + i * 131; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647, lift = this.words[i][3] || 1;
    for (let b = 0; b < H; b++) for (let a = 0; a < W; a++) { const k = Math.min(.999, Math.max(0, (b / H - .18) / .64 * .72 + (rnd() - .4) * .3)), p = pal[Math.floor(k * pal.length)]; x.fillStyle = `rgb(${p.map(v => Math.min(255, v * lift) | 0)})`; x.fillRect(a, b, 1, 1); }
    return c;
  }
  /* v: 2 = word 2 at rest, 2.5 = halfway to word 3;  y: height of the middle of the word, 0..1 */
  draw(v, y, film) {
    const n = this.words.length; v = Math.min(n - 1, Math.max(0, v)); const i = Math.min(n - 1, Math.floor(v)), t = v - i, key = v.toFixed(3) + y.toFixed(4) + film.drawn; if (key === this.key) return; this.key = key;
    if (this.c2) { const x = this.c2, s = this.words[Math.round(v)][0]; x.clearRect(0, 0, this.cv.width, this.cv.height); x.font = '900 100px Archivo'; x.textAlign = 'center'; x.fillStyle = '#fff'; const k = this.cv.width * .92 / (x.measureText(s).width || 1); x.save(); x.translate(this.cv.width / 2, y * this.cv.height); x.scale(k, k); x.fillText(s, 0, 35); x.restore(); return; }
    const g = this.g, A = this.word(i), B = this.word(Math.min(n - 1, i + 1)), W = this.cv.width, H = this.cv.height; g.viewport(0, 0, W, H);
    if (t > .001) { g.activeTexture(g.TEXTURE2); this.put(this.frame, film.cv); }
    [A.t, B.t, this.frame, A.m, B.m].forEach((x, k) => { g.activeTexture(g.TEXTURE0 + k); g.bindTexture(g.TEXTURE_2D, x); });
    g.uniform1f(this.L.t, t); g.uniform1f(this.L.y, y); g.uniform1f(this.L.bh, this.band); g.uniform2f(this.L.px, 1 / W, 1 / H); g.drawArrays(g.TRIANGLES, 0, 3);
  }
};
