// Classic worker on purpose: the model loader needs importScripts().
let core; const q = [];
onmessage = async ({ data: m }) => { try {
  if (m.init) { const { Core } = await import('./track-core.js'); const c = new Core(); await c.init(m.mask, m); core = c; return postMessage({ ready: true }); }
  if ('mask' in m) return await core.want(m.mask);
  const r = core.run(m.im, m.t, m.hint, m.fly); r.im = m.im; postMessage(r, [m.im, ...(r.mask ? [r.mask.d.buffer] : [])]);
} catch (e) { m.im?.close(); postMessage({ error: String(e?.message || e), init: !!m.init }); } };
