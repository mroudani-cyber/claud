// Pitch shift without changing speed: two read heads chase the write head and cross-fade.
registerProcessor('pitch', class extends AudioWorkletProcessor {
  static get parameterDescriptors() { return [{ name: 'rate', defaultValue: 1, minValue: .4, maxValue: 2.5 }]; }
  constructor() { super(); this.b = new Float32Array(8192); this.w = 0; this.p = 0; }
  process(i, o, a) { const x = i[0][0], y = o[0][0], r = a.rate[0], N = 8192, L = 1800; if (!x) return true; for (let n = 0; n < x.length; n++) { this.b[this.w] = x[n]; this.p = (this.p + (1 - r) + L) % L; let s = 0; for (const q of [0, .5]) { const d = (this.p + q * L) % L, t = (this.w - d - 2 + N * 2) % N, k = t | 0, f = t - k, g = Math.sin(Math.PI * d / L); s += (this.b[k] * (1 - f) + this.b[(k + 1) % N] * f) * g * g; } y[n] = s; this.w = (this.w + 1) % N; } for (let c = 1; c < o[0].length; c++) o[0][c].set(y); return true; }
});
