// Collects the web studio into out/web, ready to host as plain files.
import fs from 'node:fs'; import path from 'node:path'; import { feature } from 'topojson-client';
const root = path.resolve(import.meta.dirname, '..'), out = path.join(root, 'out/web'), cp = (a, b) => { fs.mkdirSync(path.dirname(path.join(out, b)), { recursive: true }); fs.copyFileSync(path.join(root, a), path.join(out, b)); };
cp('web/index.html', 'index.html'); for (const f of ['engine', 'rig', 'props', 'sound']) cp(`engine/${f}.js`, `engine/${f}.js`); for (const f of ['film', 'timeline']) cp(`films/reel/${f}.js`, `films/reel/${f}.js`);
const pf = 'node_modules/@fontsource/playfair-display/files/playfair-display-latin-';
cp('node_modules/@fontsource-variable/archivo/files/archivo-latin-standard-normal.woff2', 'fonts/archivo.woff2'); cp(pf + '900-normal.woff2', 'fonts/playfair-900.woff2'); cp(pf + '400-normal.woff2', 'fonts/playfair-400.woff2'); cp(pf + '400-italic.woff2', 'fonts/playfair-400i.woff2'); cp('node_modules/@fontsource/caveat/files/caveat-latin-700-normal.woff2', 'fonts/caveat.woff2');
const topo = JSON.parse(fs.readFileSync(path.join(root, 'node_modules/world-atlas/land-10m.json'))), polys = [];
for (const f of feature(topo, topo.objects.land).features) for (const poly of f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates) { // full detail near the Channel, sparse elsewhere
  const rings = poly.filter((r) => r.some(([x, y]) => x > -8 && x < 6 && y > 46 && y < 54)).map((r) => r.filter(([x, y], i) => i % 60 === 0 || (x > -7 && x < 5 && y > 47.5 && y < 52.8)).map(([x, y]) => [+x.toFixed(4), +y.toFixed(4)])); if (rings.length) polys.push(rings); }
fs.writeFileSync(path.join(out, 'land.json'), JSON.stringify({ type: 'FeatureCollection', features: [{ type: 'Feature', properties: {}, geometry: { type: 'MultiPolygon', coordinates: polys } }] }));
console.log(out);
