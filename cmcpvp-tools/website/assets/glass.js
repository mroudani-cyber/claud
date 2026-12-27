/* Liquid glass words. Each word is a height field; between two words the shapes melt into each other
   while the letters turn to glass that bends the film frame behind them. At rest they are made of the kit's own item.
   With blocks on, a word breaks into its own blocks instead: they fly off and fall, and the next word lands block by block. */
window.Glass = class {
  constructor(cv, words, tall, blocks) {
    this.blocks = blocks;
    this.cv = cv; this.words = words; this.tall = tall; this.tex = {}; this.key = '';
    const g = this.g = cv.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false }); if (!g) { this.c2 = cv.getContext('2d'); return; }
    const sh = (t, s) => { const o = g.createShader(t); g.shaderSource(o, s); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS)) console.error(g.getShaderInfoLog(o)); return o; };
    const p = this.p = g.createProgram();
    g.attachShader(p, sh(g.VERTEX_SHADER, 'attribute vec2 a;varying vec2 u;void main(){u=a*.5+.5;u.y=1.-u.y;gl_Position=vec4(a,0,1);}'));
    g.attachShader(p, sh(g.FRAGMENT_SHADER, `precision highp float;varying vec2 u;uniform sampler2D A,B,F,MA,MB,DL;uniform float t,y,bh,tall,bl;uniform vec2 px;
      vec2 q(vec2 v){return vec2(v.x,(v.y-y)/bh+.5);}
      float in01(vec2 v){return step(0.,v.y)*step(v.y,1.);}
      float hg(vec2 v,float m,float k){v=q(v);if(in01(v)<.5)return 0.;vec3 a=texture2D(A,v).rgb,b=texture2D(B,v).rgb;
        float ha=mix(mix(a.r,a.g,k),a.b,m),hb=mix(mix(b.r,b.g,k),b.b,m);return mix(ha,hb,smoothstep(.12,.88,t));}
      // block words: is this cell still in the old word (x), is it already in the new one (y)
      vec2 st(vec2 v){float d=texture2D(DL,v).r*.6;return vec2(step(t/.66,d+.0001),step(d+.4,(t-.34)/.66+.0001));}
      float hb(vec2 v,vec2 k){v=q(v);if(in01(v)<.5)return 0.;return max(mix(texture2D(A,v).r,texture2D(A,v).g,.0)*k.x,texture2D(B,v).r*k.y);}
      float hs(vec2 v,vec2 k){v=q(v);if(in01(v)<.5)return 0.;return max(texture2D(A,v).g*k.x,texture2D(B,v).g*k.y);}
      void main(){
        if(bl>.5){vec2 c=q(u);if(in01(c)<.5){gl_FragColor=vec4(0.);return;}vec2 k=st(c);float al=smoothstep(.4,.6,hb(u,k));if(al<.004){gl_FragColor=vec4(0.);return;}
          float d=7.;vec2 n=vec2(hs(u+vec2(px.x*d,0.),k)-hs(u-vec2(px.x*d,0.),k),hs(u+vec2(0.,px.y*d),k)-hs(u-vec2(0.,px.y*d),k));
          float sp=pow(clamp(dot(normalize(vec3(-n*3.2,.55)),normalize(vec3(-.45,-.75,.6))),0.,1.),14.);
          vec3 f=k.y*texture2D(B,c).r>.4?texture2D(MB,c).rgb:texture2D(MA,c).rgb;gl_FragColor=vec4(f*(1.+n.y*.42)+sp*.22,1.)*al;return;}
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
    this.L = {}; for (const n of ['A', 'B', 'F', 'MA', 'MB', 'DL', 'bl', 't', 'y', 'bh', 'tall', 'px']) this.L[n] = g.getUniformLocation(p, n);
    ['A', 'B', 'F', 'MA', 'MB', 'DL'].forEach((n, i) => g.uniform1i(this.L[n], i)); this.frame = this.mk(); this.full = b;
    if (!blocks) return;
    // the flying blocks: one point each. e = 0 in the word, 1 gone
    const f = this.fp = g.createProgram();
    g.attachShader(f, sh(g.VERTEX_SHADER, `attribute vec4 a;attribute vec4 c;uniform float t,y,bh,cell,come,ar;varying vec3 k;varying float o;varying float s;
      void main(){float d=a.z*.6,e=come>.5?1.-((t-.34)/.66-d)/.4:(t/.66-d)/.4;if(e<=0.||e>=1.){gl_Position=vec4(3.);gl_PointSize=0.;return;}
        float r=fract(a.w*7.31),z=fract(a.w*3.77);vec2 p=vec2(a.x,y+(a.y-.5)*bh);
        p.x+=((r-.5)*.55+(a.x-.5)*.45)*e*(.5+z);
        p.y+=come>.5?-(.25*e+.75*e*e)*(.6+.6*z):(-(.12+.42*z)*e+(.75+.4*r)*e*e)*ar;
        gl_Position=vec4(p.x*2.-1.,1.-p.y*2.,0.,1.);gl_PointSize=cell*(1.+e*z*2.2)+.6;k=c.rgb*(1.-.25*e*r);o=1.-smoothstep(.72,1.,e);s=min(1.,e*5.);}`));
    g.attachShader(f, sh(g.FRAGMENT_SHADER, `precision mediump float;varying vec3 k;varying float o;varying float s;
      void main(){vec2 p=gl_PointCoord;float l=p.y<.2?1.28:p.x>.8?.7:p.y>.86?.6:1.;gl_FragColor=vec4(min(vec3(1.),k*mix(1.,l,s)),1.)*o;}`));
    g.bindAttribLocation(f, 0, 'a'); g.bindAttribLocation(f, 1, 'c'); g.linkProgram(f); this.K = {}; for (const n of ['t', 'y', 'bh', 'cell', 'come', 'ar']) this.K[n] = g.getUniformLocation(f, n);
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
    const st = this.stuff(i), out = this.tex[i] = { t: this.put(this.mk(), c), m: this.put(this.mk(true), st) };
    if (this.fp) {
      const g = this.g, w = st.width, h = st.height, q = st.getContext('2d').getImageData(0, 0, w, h).data, v = [], D = this.late(w, h);
      for (let b = 0; b < h; b++) for (let a = 0; a < w; a++) { if (d.data[(Math.floor((b + .5) / h * H) * W + Math.floor((a + .5) / w * W)) * 4] < 100) continue; const j = (b * w + a) * 4; v.push((a + .5) / w, (b + .5) / h, D[b * w + a] / 255, ((a * 73 + b * 151) % 997) / 997, q[j] / 255, q[j + 1] / 255, q[j + 2] / 255, 1); }
      out.n = v.length / 8; out.w = w; out.b = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, out.b); g.bufferData(g.ARRAY_BUFFER, new Float32Array(v), g.STATIC_DRAW);
    }
    return out;
  }
  /* when each block lets go: roughly from left to right, a bit at random */
  late(w, h) {
    if (this.dl && this.dl.w === w && this.dl.h === h) return this.dl.d; let r = 91; const d = new Uint8Array(w * h), px = new Uint8Array(w * h * 4), rnd = () => (r = (r * 16807) % 2147483647) / 2147483647;
    for (let b = 0; b < h; b++) for (let a = 0; a < w; a++) { const v = Math.min(255, (a / w * .5 + rnd() * .5) * 255) | 0; d[b * w + a] = v; px.set([v, v, v, 255], (b * w + a) * 4); }
    const g = this.g, t = this.mk(true); g.bindTexture(g.TEXTURE_2D, t); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, w, h, 0, g.RGBA, g.UNSIGNED_BYTE, px); this.dl = { w, h, d, t }; return d;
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
    const g = this.g, A = this.word(i), B = this.word(Math.min(n - 1, i + 1)), W = this.cv.width, H = this.cv.height; g.viewport(0, 0, W, H); g.disable(g.BLEND); g.useProgram(this.p); g.bindBuffer(g.ARRAY_BUFFER, this.full); g.vertexAttribPointer(0, 2, g.FLOAT, false, 0, 0);
    if (t > .001 && !this.fp) { g.activeTexture(g.TEXTURE2); this.put(this.frame, film.cv); }
    [A.t, B.t, this.frame, A.m, B.m, this.dl && this.dl.t].forEach((x, k) => { g.activeTexture(g.TEXTURE0 + k); g.bindTexture(g.TEXTURE_2D, x); });
    g.uniform1f(this.L.bl, this.fp ? 1 : 0); g.uniform1f(this.L.t, t); g.uniform1f(this.L.y, y); g.uniform1f(this.L.bh, this.band); g.uniform2f(this.L.px, 1 / W, 1 / H); g.drawArrays(g.TRIANGLES, 0, 3);
    if (!this.fp || t < .001) return;
    g.useProgram(this.fp); g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA); g.enableVertexAttribArray(1);
    [A, B].forEach((o, k) => { if (!o.n) return; g.bindBuffer(g.ARRAY_BUFFER, o.b); g.vertexAttribPointer(0, 4, g.FLOAT, false, 32, 0); g.vertexAttribPointer(1, 4, g.FLOAT, false, 32, 16);
      g.uniform1f(this.K.t, t); g.uniform1f(this.K.y, y); g.uniform1f(this.K.bh, this.band); g.uniform1f(this.K.cell, W / o.w); g.uniform1f(this.K.come, k); g.uniform1f(this.K.ar, this.tall() ? .7 : 1); g.drawArrays(g.POINTS, 0, o.n); });
    g.disableVertexAttribArray(1);
  }
};
