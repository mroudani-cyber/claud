// Gun-Knight test: local file server.
//
// The desktop app serves the game to its own window from 127.0.0.1 (a
// localhost origin is a secure context, which WebGPU needs, and fetch()
// cannot read file:// URLs). Run it on its own to play in a browser:
//
//   node server/static.js [--port 7791]
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname( fileURLToPath( import.meta.url ) );
const PUBLIC = path.join( HERE, '..', 'public' );
const MIME = {
	'.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css',
	'.json': 'application/json', '.glb': 'model/gltf-binary', '.hdr': 'application/octet-stream',
	'.wasm': 'application/wasm', '.png': 'image/png', '.jpg': 'image/jpeg', '.tza': 'application/octet-stream',
	'.map': 'application/json', '.woff2': 'font/woff2', '.svg': 'image/svg+xml',
};

export function createStaticServer( { port = 7791, host = '127.0.0.1', publicDir = PUBLIC } = {} ) {

	const root = path.resolve( publicDir );
	const server = http.createServer( ( req, res ) => {

		if ( req.method !== 'GET' && req.method !== 'HEAD' ) {

			res.writeHead( 405 ).end();
			return;

		}

		let rel;
		try {

			rel = decodeURIComponent( new URL( req.url, 'http://x' ).pathname );

		} catch {

			res.writeHead( 400 ).end();
			return;

		}

		if ( rel === '/' ) rel = '/index.html';
		const file = path.normalize( path.join( root, rel ) );
		if ( file !== root && ! file.startsWith( root + path.sep ) ) {

			res.writeHead( 403 ).end();
			return;

		}

		fs.stat( file, ( err, st ) => {

			if ( err || ! st.isFile() ) {

				res.writeHead( 404 ).end( 'not found' );
				return;

			}

			res.writeHead( 200, {
				'Content-Type': MIME[ path.extname( file ) ] || 'application/octet-stream',
				'Content-Length': st.size,
				'Cache-Control': 'no-cache',
			} );
			if ( req.method === 'HEAD' ) res.end();
			else fs.createReadStream( file ).pipe( res );

		} );

	} );

	return new Promise( ( resolve, reject ) => {

		server.once( 'error', reject );
		server.listen( port, host, () => resolve( {
			port: server.address().port,
			close: () => new Promise( ( r ) => server.close( () => r() ) ),
		} ) );

	} );

}

if ( process.argv[ 1 ] && path.resolve( process.argv[ 1 ] ) === fileURLToPath( import.meta.url ) ) {

	const arg = ( name, def ) => {

		const i = process.argv.indexOf( `--${ name }` );
		return i >= 0 ? process.argv[ i + 1 ] : def;

	};

	const s = await createStaticServer( { port: Number( arg( 'port', 7791 ) ), host: arg( 'host', '127.0.0.1' ) } );
	console.log( `Gun-knight test: open http://127.0.0.1:${ s.port }/ in a WebGPU browser` );

}
