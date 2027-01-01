// Dev server: static files plus the same /rbx relay the Android app provides. usage: node tools/serve.mjs [port]
import http from 'http'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import { execFile } from 'child_process';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../web'), port = +process.argv[2] || 4800, type = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.wasm': 'application/wasm', '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };
const ALLOWED = /^(users|avatar|thumbnails|assetdelivery)\.roblox\.com$|^[\w-]+\.rbxcdn\.com$/;
http.createServer((q, r) => {
  const u = new URL(q.url, 'http://x'); const end = (c, b, t = 'text/plain') => { r.writeHead(c, { 'content-type': t, 'cache-control': 'no-cache' }); r.end(b); };
  if (u.pathname === '/rbx') {
    let t; try { t = new URL(u.searchParams.get('u')); } catch { return end(400, 'bad url'); } if (t.protocol !== 'https:' || !ALLOWED.test(t.hostname)) return end(403, 'host not allowed');
    const a = ['-sSL', '--compressed', '-m', '25', '--proto', '=https', '-w', '\n%{http_code}'], f = u.searchParams.get('f'); if (/^avatar_\w+$/.test(f || '')) a.push('-H', 'Roblox-AssetFormat: ' + f); const n = t.searchParams.get('rb_name'); if (n) { t.search = ''; a.push('-H', 'content-type: application/json', '--data-raw', JSON.stringify({ usernames: [n], excludeBannedUsers: true })); }
    return execFile('curl', [...a, t.href], { encoding: 'buffer', maxBuffer: 5e7 }, (e, o) => { if (e) return end(502, 'relay failed'); const i = o.lastIndexOf(10); end(+o.subarray(i + 1) || 502, o.subarray(0, i), 'application/octet-stream'); });
  }
  const f = path.join(root, u.pathname === '/' ? 'index.html' : decodeURIComponent(u.pathname)); if (!f.startsWith(root + path.sep)) return end(403, ''); fs.readFile(f, (e, b) => e ? end(404, 'not found') : end(200, b, type[path.extname(f)] || 'application/octet-stream'));
}).listen(port, '127.0.0.1', () => console.log('http://localhost:' + port));
