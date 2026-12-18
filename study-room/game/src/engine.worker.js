// Worker wrapper around the chess engine: { id, fen, level } → { id, move }.
import { bestMove } from './engine.js';

self.onmessage = ( e ) => {

	const { id, fen, level } = e.data;
	let move = null;
	try {

		move = bestMove( fen, level );

	} catch ( err ) {

		self.postMessage( { id, error: String( err?.message || err ) } );
		return;

	}

	self.postMessage( { id, move } );

};
