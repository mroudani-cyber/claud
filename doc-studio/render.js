// node render.js <film> [--stills [t,t,...]] [--preview] [--workers n] [--from s --to s]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { spawnSync } from 'node:child_process'; import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const root = import.meta.dirname, [film = 'reel', ...a] = process.argv.slice(2);
const has = (k) => a.includes('--' + k), val = (k, d) => (has(k) && a[a.indexOf('--' + k) + 1] && !a[a.indexOf('--' + k) + 1].startsWith('--') ? a[a.indexOf('--' + k) + 1] : d);
const { FPS, DURATION, cues } = await import(`./films/${film}/timeline.js`);
const small = has('stills') || has('preview'), [w, h] = has('full') || !small ? [1920, 1080] : has('preview') ? [1280, 720] : [960, 540], quality = +val('quality', has('preview') ? .4 : 1);
const out = path.join(root, 'out', film); fs.mkdirSync(out, { recursive: true });

const mime = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.woff2': 'font/woff2' };
const server = http.createServer((q, s) => { const p = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(root) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { s.writeHead(404); return s.end(); } s.writeHead(200, { 'content-type': mime[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(s); }).listen(0, '127.0.0.1');
await new Promise((r) => server.on('listening', r));
const url = `http://127.0.0.1:${server.address().port}/stage.html?film=${film}&w=${w}&h=${h}${has('nowall') ? '&nowall' : ''}`;
// Claude Code cloud sandboxes carry a fast multi-core software renderer behind this variable;
// elsewhere it is ignored and Chromium uses whatever GPU it finds.
// One browser per worker: pages in one browser share a single GPU process and stall each other.
const workers = has('stills') ? 1 : +val('workers', 4), browsers = [];
async function stage() {
  const env = { ...process.env, CHROMIUM_WEBGL_RENDERER: 'lavapipe', CHROMIUM_LAVAPIPE_THREADS: workers > 2 ? '1' : 'auto' };
  const browser = await chromium.launch({ env }); browsers.push(browser);
  const p = await browser.newPage(); let err; p.on('console', (m) => m.type() === 'error' && console.error('page:', m.text())); p.on('pageerror', (e) => { err = e; console.error('page:', e.stack); });
  await p.goto(url); for (;;) { if (err) throw err; if (await p.evaluate(() => !!window.ready)) return p; await new Promise((r) => setTimeout(r, 250)); }
}
const save = async (p, t, f) => fs.writeFileSync(f, Buffer.from((await p.evaluate(([t, q]) => window.shoot(t, q), [t, quality])).split(',')[1], 'base64'));

if (has('stills')) {
  const p = await stage(), ts = val('stills') ? val('stills').split(',').map(Number) : Array.from({ length: Math.floor(DURATION) }, (_, i) => i + .5);
  for (const t of ts) { const s = Date.now(); await save(p, t, path.join(out, `still_${t.toFixed(2).padStart(6, '0')}.jpg`)); console.log(t, Date.now() - s, 'ms'); }
} else {
  const { mix } = await import('./engine/sound.js');
  fs.writeFileSync(path.join(out, 'sound.wav'), mix(cues, DURATION));
  const dir = path.join(out, small ? 'frames-preview' : 'frames'); fs.mkdirSync(dir, { recursive: true });
  const N = Math.round(DURATION * FPS), all = Array.from({ length: N }, (_, i) => i), name = (i) => path.join(dir, `f_${String(i).padStart(5, '0')}.jpg`);
  const from = +val('from', 0) * FPS, to = +val('to', DURATION) * FPS;
  const todo = all.filter((i) => (has('force') && i >= from && i < to) || !fs.existsSync(name(i))); let done = 0; const t0 = Date.now();
  await Promise.all(Array.from({ length: Math.min(workers, todo.length) }, async () => { const p = await stage(); while (todo.length) { const i = todo.shift(); await save(p, i / FPS, name(i)); if (++done % 50 === 0) console.log(`${done} frames, ${((Date.now() - t0) / done).toFixed(0)} ms each, ${todo.length} left`); } }));
  const mp4 = path.join(out, `${film}${small ? '-preview' : ''}.mp4`);
  const r = spawnSync('ffmpeg', ['-y', '-v', 'error', '-framerate', FPS, '-i', path.join(dir, 'f_%05d.jpg'), '-i', path.join(out, 'sound.wav'), '-c:v', 'libx264', '-preset', 'slow', '-crf', small ? '23' : '18', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', mp4], { stdio: 'inherit' });
  if (r.status) process.exit(1); console.log(mp4);
}
await Promise.all(browsers.map((b) => b.close())); server.close();
