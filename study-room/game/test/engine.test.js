import { test } from 'node:test';
import assert from 'node:assert/strict';
import { Chess } from 'chess.js';
import { bestMove, evaluate } from '../src/engine.js';

test( 'opening position evaluates level', () => {

	assert.equal( evaluate( new Chess() ), 0 );

} );

test( 'finds mate in one at every level', () => {

	// Scholar's mate: Qxf7#
	const fen = 'r1bqkbnr/pppp1ppp/2n5/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4';
	for ( const level of [ 'easy', 'medium', 'hard' ] ) {

		const m = bestMove( fen, level );
		assert.deepEqual( [ m.from, m.to ], [ 'h5', 'f7' ], level );

	}

} );

test( 'takes a hanging queen and avoids losing its own', () => {

	// black queen on d4 en prise to the e3 pawn
	const take = bestMove( 'rnb1kbnr/pppp1ppp/8/4p3/3q4/4P3/PPPP1PPP/RNBQKBNR w KQkq - 0 3', 'medium' );
	assert.deepEqual( [ take.from, take.to ], [ 'e3', 'd4' ] );
	// white queen on h5 attacked by the g6 pawn: it must not stay there
	const keep = bestMove( 'rnbqkbnr/pppppp1p/6p1/7Q/4P3/8/PPPP1PPP/RNB1KBNR w KQkq - 0 3', 'hard' );
	assert.equal( keep.from, 'h5' );

} );

test( 'every move it returns is legal, and it answers promotion', () => {

	const chess = new Chess();
	for ( let i = 0; i < 24 && ! chess.isGameOver(); i ++ ) {

		const m = bestMove( chess.fen(), i % 2 ? 'easy' : 'medium' );
		assert.ok( chess.move( m ), `${ m.from }${ m.to }` );

	}

	const promo = bestMove( '8/P6k/8/8/8/8/8/K7 w - - 0 1', 'hard' );
	assert.deepEqual( [ promo.from, promo.to, promo.promotion ], [ 'a7', 'a8', 'q' ] );

} );

test( 'returns null when there is no move', () => {

	assert.equal( bestMove( '7k/5QQ1/8/8/8/8/8/K7 b - - 0 1', 'hard' ), null );

} );
