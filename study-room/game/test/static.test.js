import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createStaticServer } from '../server/static.js';

test( 'serves files and refuses paths outside the folder', async () => {

	const dir = fs.mkdtempSync( path.join( os.tmpdir(), 'study-' ) );
	fs.writeFileSync( path.join( dir, 'index.html' ), '<!DOCTYPE html>hi' );
	fs.writeFileSync( path.join( os.tmpdir(), 'secret.txt' ), 'no' );
	const s = await createStaticServer( { port: 0, publicDir: dir } );
	try {

		const home = await fetch( `http://127.0.0.1:${ s.port }/` );
		assert.equal( home.status, 200 );
		assert.match( home.headers.get( 'content-type' ), /text\/html/ );
		assert.equal( await home.text(), '<!DOCTYPE html>hi' );
		assert.equal( ( await fetch( `http://127.0.0.1:${ s.port }/missing.js` ) ).status, 404 );
		const out = await fetch( `http://127.0.0.1:${ s.port }/..%2fsecret.txt` );
		assert.ok( out.status === 403 || out.status === 404 );
		assert.equal( ( await fetch( `http://127.0.0.1:${ s.port }/`, { method: 'POST' } ) ).status, 405 );

	} finally {

		await s.close();
		fs.rmSync( dir, { recursive: true } );

	}

} );
