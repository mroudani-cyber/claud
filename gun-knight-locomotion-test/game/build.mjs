// Bundles the client into public/app.js.
import { build, context } from 'esbuild';

const watch = process.argv.includes( '--watch' );
const options = {
	entryPoints: { app: 'src/main.js' },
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
