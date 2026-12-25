// Sound design, synthesised offline to a 48k stereo WAV. No samples, no licences.
import { rng } from './rig.js';
const SR = 48000, TAU = Math.PI * 2, hz = (n) => 440 * 2 ** ((n - 69) / 12);

// zero-delay state-variable filter: returns [low, band, high]
function svf() { let a = 0, b = 0; return (x, f, q = .8) => { const g = Math.tan(Math.PI * Math.min(f, 20000) / SR), k = 1 / q, a1 = 1 / (1 + g * (g + k)), v3 = x - b, v1 = a1 * a + g * a1 * v3, v2 = b + g * v1; a = 2 * v1 - a; b = 2 * v2 - b; return [v2, v1, x - k * v1 - v2]; }; }
const env = (t, a, d) => (t < a ? t / a : Math.exp(-(t - a) / d));
const swell = (u) => Math.sin(Math.PI * Math.min(1, Math.max(0, u)));

// each voice: (opts, rand) => { len, wet, fn(t) => [l, r] | mono }
export const voices = {
  whoosh({ len = 1 }, r) { const f = svf(), g = svf(); return { len, wet: .25, fn(t) { const u = t / len, e = swell(u ** .8) ** 2.4, c = 180 + 2600 * e, n = r() * 2 - 1, p = u * 1.5; const x = (f(n, c, 1.1)[1] + g(r() * 2 - 1, 110 + 160 * e, .8)[0] * 1.5) * e * .9; return [x * Math.cos(Math.min(1.57, p)), x * Math.sin(Math.min(1.57, p))]; } }; },
  hit(_, r) { const f = svf(); let ph = 0; return { len: 2.6, wet: .35, fn(t) { ph += (30 + 85 * Math.exp(-t * 9)) / SR; return Math.tanh(Math.sin(ph * TAU) * 1.9 * env(t, .003, .62)) * .95 + f(r() * 2 - 1, 900 * Math.exp(-t * 14) + 90)[0] * env(t, .001, .09) * 1.3; } }; },
  thud(_, r) { const f = svf(); let ph = 0; return { len: .5, wet: .2, fn(t) { ph += (48 + 90 * Math.exp(-t * 30)) / SR; return Math.sin(ph * TAU) * env(t, .002, .09) * .7 + f(r() * 2 - 1, 1500)[0] * env(t, .001, .02) * .6; } }; },
  tick(_, r) { const f = svf(); return { len: .08, wet: .12, fn: (t) => f(r() * 2 - 1, 3200, 2)[1] * env(t, .0005, .008) * .9 }; },
  shutter(_, r) { const f = svf(); return { len: .3, wet: .2, fn: (t) => f(r() * 2 - 1, 2600, 1)[1] * (env(t, .001, .014) + (t > .085 ? env(t - .085, .001, .022) : 0)) * 1.3 }; },
  paper(_, r) { const f = svf(); let a = 0; return { len: .55, wet: .12, fn(t) { if (r() < .004) a = r(); a *= .9991; return f(r() * 2 - 1, 3600, .7)[1] * a * swell(t / .55) * .75; } }; },
  marker({ len = .6 }, r) { const f = svf(); return { len, wet: .08, fn: (t) => f(r() * 2 - 1, 1900 + 700 * Math.sin(t * 23), 2.4)[1] * swell(t / len) ** .5 * (.6 + .4 * Math.sin(t * 61)) * .34 }; },
  typing({ n = 10 }, r) { const at = Array.from({ length: n }, (_, i) => i * .085 + r() * .03), f = svf(); return { len: n * .085 + .3, wet: .22, fn(t) { let e = 0; for (const a of at) if (t > a) e += Math.exp(-(t - a) / .011); return f(r() * 2 - 1, 1700, 1.4)[1] * e * .8; } }; },
  glitch(_, r) { let h = 0, f = 200, g = 0; return { len: .34, wet: .1, fn() { if (h-- <= 0) { h = 500 + r() * 2200; f = 90 + r() * 2400; g = r() < .3 ? 0 : 1; } this.p = (this.p || 0) + f / SR; return (Math.sign(Math.sin(this.p * TAU)) * .3 + (r() - .5) * .4) * g * .55; } }; },
  riser({ len = 2 }, r) { const f = svf(); let a = 0, b = 0; return { len, wet: .3, fn(t) { const u = t / len, q = 90 * 2 ** (u * 2); a += q / SR; b += q * 1.012 / SR; return f(((a % 1) + (b % 1) - 1) * .5 + (r() - .5) * .8, 250 + 5200 * u * u, 1.2)[0] * u ** 2.2 * .62; } }; },
  drone({ len = 8, note = 36 }) { const f = [svf(), svf()], p = [0, 0, 0, 0], d = [1, 1.004, 1.498, .5]; return { len, wet: .4, fn(t) { const e = Math.min(1, t / 2, (len - t) / 1.6); let l = 0, r2 = 0; for (let i = 0; i < 4; i++) { p[i] += hz(note) * d[i] / SR; const s = (p[i] % 1) * 2 - 1; l += s * (i % 2 ? .5 : 1); r2 += s * (i % 2 ? 1 : .5); } const c = 170 + 120 * Math.sin(t * .55); return [f[0](l, c, 1)[0] * e * .28, f[1](r2, c * 1.1, 1)[0] * e * .28]; } }; },
  pad({ len = 8, chord = [48, 55, 60] }) { const n = chord.flatMap((c) => [[hz(c) * .997, .3], [hz(c) * 1.003, .7]]), p = n.map((_, i) => i * .37), f = [svf(), svf()]; return { len, wet: .7, fn(t) { const e = Math.min(1, t / 1.6, (len - t) / 1.4); let l = 0, r2 = 0; n.forEach(([q, pan], i) => { p[i] += q / SR; const s = (p[i] % 1) * 2 - 1; l += s * (1 - pan); r2 += s * pan; }); const c = 420 + 900 * e * (t / len); return [f[0](l, c, .7)[0] * e * .13, f[1](r2, c, .7)[0] * e * .13]; } }; },
  wind({ len = 6 }, r) { const f = [svf(), svf()]; return { len, wet: .2, fn(t) { const e = swell(t / len) ** .5, c = 380 + 190 * Math.sin(t * .8); return [f[0](r() - .5, c, 1.6)[1] * e * .3, f[1](r() - .5, c * 1.25, 1.6)[1] * e * .3]; } }; },
  rumble({ len = 6 }, r) { const f = svf(); return { len, wet: .3, fn: (t) => f(r() - .5, 75 + 25 * Math.sin(t * 1.7), 1)[0] * swell(t / len) ** .6 * 1.7 }; },
  march({ len = 6 }, r) { const f = svf(), b = .3125; return { len, wet: .3, fn(t) { const i = Math.floor(t / b), u = t - i * b, a = [1, 0, .45, .45, .9, 0, .5, 0][i % 8]; return f(r() * 2 - 1, 1500, .8)[1] * a * env(u, .001, .05) * .5 * Math.min(1, .35 + t / len) + Math.sin(u * TAU * 62) * a * env(u, .002, .07) * .42; } }; },
  pulse({ len = 2 }) { return { len, wet: .3, fn(t) { const u = t % .55; return (Math.sin(TAU * 52 * u) * env(u, .004, .07) + (u > .17 ? Math.sin(TAU * 46 * (u - .17)) * env(u - .17, .004, .08) * .7 : 0)) * .95; } }; },
  counter({ len = 2 }, r) { const f = svf(); let last = 0; let a = 0; return { len, wet: .12, fn(t) { const u = t / len, k = Math.floor((u - Math.sin(TAU * u) / TAU * .8) * 58); if (k !== last) { last = k; a = 1; } a *= .9965; return f(r() * 2 - 1, 2400 + 900 * u, 4)[1] * a * .55; } }; },
  climb({ len = 5 }) { let p = 0, q = 0; return { len, wet: .45, fn(t) { const u = t / len, f = 110 * 2 ** (u ** 2 * 2); p += f / SR; q += f * 1.5 / SR; return (Math.sin(p * TAU) + Math.sin(q * TAU) * .5) * .13 * Math.min(1, t * 2, (len - t) * 6) * (.55 + .45 * Math.sin(TAU * t * (3 + 9 * u))); } }; },
  ink({ len = 1.8 }, r) { const f = svf(); return { len, wet: .5, fn: (t) => f(r() * 2 - 1, 240 + 700 * Math.sin(t * 11) ** 2 + 500 * t, 3)[1] * swell(t / len) * .5 }; },
};

// Mix balance: measured levels brought to where each family should sit. Effects lead, beds stay under a voice.
const TRIM = { hit: .62, drone: .42, pulse: .6, thud: .8, whoosh: 2.1, tick: 1.6, shutter: 1.5, paper: 2.2, marker: 2, typing: 1.7, riser: 1.6, wind: 6, rumble: 2.4, pad: 1.5, climb: 1.6, ink: 1.5, glitch: 1.2, counter: 1.1, march: 1.1 };

// Schroeder reverb, enough to put everything in one room
function reverb(x, seed) {
  const y = new Float32Array(x.length);
  for (const [d, g] of [[1687, .80], [1601, .81], [2053, .78], [2251, .77]]) { const n = d + seed, b = new Float32Array(n); let i = 0, lp = 0; for (let k = 0; k < x.length; k++) { const o = b[i]; lp = o * .62 + lp * .38; b[i] = x[k] + lp * g; i = (i + 1) % n; y[k] += o * .25; } }
  for (const d of [347, 113]) { const n = d + seed, b = new Float32Array(n); let i = 0; for (let k = 0; k < y.length; k++) { const o = b[i], v = y[k] + o * .7; b[i] = v; y[k] = o - .7 * v; i = (i + 1) % n; } }
  return y;
}

export function mixTracks(cues, duration, { target = .89 } = {}) {
  const N = Math.ceil(duration * SR), L = new Float32Array(N), R = new Float32Array(N), wl = new Float32Array(N), wr = new Float32Array(N), duck = new Float32Array(N).fill(1);
  const bed = new Set(['drone', 'pad', 'wind', 'rumble']);
  for (const [t, name] of cues) if (name === 'hit') for (let i = 0, a = Math.floor(t * SR); i < SR * .7 && a + i < N; i++) duck[a + i] = Math.min(duck[a + i], .35 + .65 * (i / (SR * .7)));
  cues.forEach(([at, name, o = {}], c) => {
    const v = voices[name](o, rng(c * 97 + 5)), g = (o.gain ?? .7) * (TRIM[name] ?? 1), a = Math.floor(at * SR), n = Math.min(N - a, Math.floor(v.len * SR));
    for (let i = 0; i < n; i++) { const t = i / SR, s = v.fn(t), k = g * (bed.has(name) ? duck[a + i] : 1) * Math.min(1, (n - i) / 400), l = (s.length ? s[0] : s) * k, r = (s.length ? s[1] : s) * k; L[a + i] += l; R[a + i] += r; wl[a + i] += l * v.wet; wr[a + i] += r * v.wet; }
  });
  const rl = reverb(wl, 0), rr = reverb(wr, 23); let pk = 0;
  for (let i = 0; i < N; i++) { const f = Math.min(1, (N - i) / SR); L[i] = Math.tanh((L[i] + rl[i] * .7) * 1.15) * f; R[i] = Math.tanh((R[i] + rr[i] * .7) * 1.15) * f; pk = Math.max(pk, Math.abs(L[i]), Math.abs(R[i])); }
  const k = target / (pk || 1); for (let i = 0; i < N; i++) { L[i] *= k; R[i] *= k; }
  return [L, R];
}

// Lay a voice-over (or music) on the effects; the effects dip while it speaks.
export function addVoice([L, R], [vl, vr], { fx = 1, voice = 1, dip = .38 } = {}) {
  const A = new Float32Array(L.length), B = new Float32Array(L.length); let e = 0;
  for (let i = 0; i < L.length; i++) {
    const a = (vl?.[i] || 0) * voice, b = (vr?.[i] || 0) * voice, v = Math.max(Math.abs(a), Math.abs(b)) > .012 ? 1 : 0;
    e += (v - e) * (v ? 1 / 1500 : 1 / 16000); const g = fx * (1 - (1 - dip) * e), soft = (x) => (Math.abs(x) < .8 ? x : Math.sign(x) * (.8 + .19 * Math.tanh((Math.abs(x) - .8) / .19)));
    A[i] = soft(L[i] * g + a); B[i] = soft(R[i] * g + b);
  }
  return [A, B];
}

export function wav([L, R]) {
  const N = L.length, d = new DataView(new ArrayBuffer(44 + N * 4)), s = (o, t) => [...t].forEach((c, i) => d.setUint8(o + i, c.charCodeAt(0)));
  s(0, 'RIFF'); d.setUint32(4, 36 + N * 4, true); s(8, 'WAVEfmt '); d.setUint32(16, 16, true); d.setUint16(20, 1, true); d.setUint16(22, 2, true); d.setUint32(24, SR, true); d.setUint32(28, SR * 4, true); d.setUint16(32, 4, true); d.setUint16(34, 16, true); s(36, 'data'); d.setUint32(40, N * 4, true);
  for (let i = 0; i < N; i++) { d.setInt16(44 + i * 4, L[i] * 32767, true); d.setInt16(46 + i * 4, R[i] * 32767, true); }
  return new Uint8Array(d.buffer);
}
export const mix = (...a) => wav(mixTracks(...a));
