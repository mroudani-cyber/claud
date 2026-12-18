// Bundles the client and copies runtime files (Draco decoder, OIDN weights).
import { build, context } from 'esbuild';
import { cpSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const watch = process.argv.includes( '--watch' );
// fileURLToPath, not URL.pathname: on Windows that gives '/D:/…'
const nm = fileURLToPath( new URL( './node_modules/', import.meta.url ) );
const pub = fileURLToPath( new URL( './public/', import.meta.url ) );

mkdirSync( `${ pub }draco`, { recursive: true } );
for ( const f of [ 'draco_decoder.js', 'draco_decoder.wasm', 'draco_wasm_wrapper.js' ] ) cpSync( `${ nm }three/examples/jsm/libs/draco/${ f }`, `${ pub }draco/${ f }` );
mkdirSync( `${ pub }oidn`, { recursive: true } );
cpSync( `${ nm }oidn-weights/rt_hdr_alb_nrm.tza`, `${ pub }oidn/rt_hdr_alb_nrm.tza` );

const options = {
	// the game, and the chess engine that runs in its own worker thread
	entryPoints: { app: 'src/main.js', engine: 'src/engine.worker.js' },
	bundle: true,
	format: 'esm',
	target: 'es2022',
	outdir: 'public',
	sourcemap: true,
	minify: ! watch,
	logLevel: 'info',
};

if ( watch ) await ( await context( options ) ).watch();
else await build( options );
