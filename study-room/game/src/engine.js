// The computer opponent: alpha-beta search over chess.js moves with
// piece-square evaluation, quiescence on captures and iterative deepening
// against a time budget. Runs in a worker (engine.worker.js) so the game
// never stalls while it thinks; also importable from Node for tests.
import { Chess } from 'chess.js';

const VALUE = { p: 100, n: 320, b: 330, r: 500, q: 900, k: 0 };

// piece-square tables, from White's point of view, a8 first (rank 8 → 1)
const PST = {
	p: [
		0, 0, 0, 0, 0, 0, 0, 0,
		50, 50, 50, 50, 50, 50, 50, 50,
		10, 10, 20, 30, 30, 20, 10, 10,
		5, 5, 10, 25, 25, 10, 5, 5,
		0, 0, 0, 20, 20, 0, 0, 0,
		5, - 5, - 10, 0, 0, - 10, - 5, 5,
		5, 10, 10, - 20, - 20, 10, 10, 5,
		0, 0, 0, 0, 0, 0, 0, 0 ],
	n: [
		- 50, - 40, - 30, - 30, - 30, - 30, - 40, - 50,
		- 40, - 20, 0, 0, 0, 0, - 20, - 40,
		- 30, 0, 10, 15, 15, 10, 0, - 30,
		- 30, 5, 15, 20, 20, 15, 5, - 30,
		- 30, 0, 15, 20, 20, 15, 0, - 30,
		- 30, 5, 10, 15, 15, 10, 5, - 30,
		- 40, - 20, 0, 5, 5, 0, - 20, - 40,
		- 50, - 40, - 30, - 30, - 30, - 30, - 40, - 50 ],
	b: [
		- 20, - 10, - 10, - 10, - 10, - 10, - 10, - 20,
		- 10, 0, 0, 0, 0, 0, 0, - 10,
		- 10, 0, 5, 10, 10, 5, 0, - 10,
		- 10, 5, 5, 10, 10, 5, 5, - 10,
		- 10, 0, 10, 10, 10, 10, 0, - 10,
		- 10, 10, 10, 10, 10, 10, 10, - 10,
		- 10, 5, 0, 0, 0, 0, 5, - 10,
		- 20, - 10, - 10, - 10, - 10, - 10, - 10, - 20 ],
	r: [
		0, 0, 0, 0, 0, 0, 0, 0,
		5, 10, 10, 10, 10, 10, 10, 5,
		- 5, 0, 0, 0, 0, 0, 0, - 5,
		- 5, 0, 0, 0, 0, 0, 0, - 5,
		- 5, 0, 0, 0, 0, 0, 0, - 5,
		- 5, 0, 0, 0, 0, 0, 0, - 5,
		- 5, 0, 0, 0, 0, 0, 0, - 5,
		0, 0, 0, 5, 5, 0, 0, 0 ],
	q: [
		- 20, - 10, - 10, - 5, - 5, - 10, - 10, - 20,
		- 10, 0, 0, 0, 0, 0, 0, - 10,
		- 10, 0, 5, 5, 5, 5, 0, - 10,
		- 5, 0, 5, 5, 5, 5, 0, - 5,
		0, 0, 5, 5, 5, 5, 0, - 5,
		- 10, 5, 5, 5, 5, 5, 0, - 10,
		- 10, 0, 5, 0, 0, 0, 0, - 10,
		- 20, - 10, - 10, - 5, - 5, - 10, - 10, - 20 ],
	k: [
		- 30, - 40, - 40, - 50, - 50, - 40, - 40, - 30,
		- 30, - 40, - 40, - 50, - 50, - 40, - 40, - 30,
		- 30, - 40, - 40, - 50, - 50, - 40, - 40, - 30,
		- 30, - 40, - 40, - 50, - 50, - 40, - 40, - 30,
		- 20, - 30, - 30, - 40, - 40, - 30, - 30, - 20,
		- 10, - 20, - 20, - 20, - 20, - 20, - 20, - 10,
		20, 20, 0, 0, 0, 0, 20, 20,
		20, 30, 10, 0, 0, 10, 30, 20 ],
	// the king walks to the centre once the queens are gone
	kEnd: [
		- 50, - 40, - 30, - 20, - 20, - 30, - 40, - 50,
		- 30, - 20, - 10, 0, 0, - 10, - 20, - 30,
		- 30, - 10, 20, 30, 30, 20, - 10, - 30,
		- 30, - 10, 30, 40, 40, 30, - 10, - 30,
		- 30, - 10, 30, 40, 40, 30, - 10, - 30,
		- 30, - 10, 20, 30, 30, 20, - 10, - 30,
		- 30, - 30, 0, 0, 0, 0, - 30, - 30,
		- 50, - 30, - 30, - 30, - 30, - 30, - 30, - 50 ],
};

// chess.js keeps a 0x88 board: square = row * 16 + file, row 0 = rank 8
const name88 = ( i ) => 'abcdefgh'[ i & 15 ] + ( 8 - ( i >> 4 ) );
const pst = ( i, color ) => ( color === 'w' ? ( i >> 4 ) : 7 - ( i >> 4 ) ) * 8 + ( i & 15 );

export const LEVELS = {
	easy: { depth: 1, time: 300, noise: 90 },
	medium: { depth: 2, time: 700, noise: 25 },
	hard: { depth: 5, time: 2000, noise: 0 },
};

const MATE = 100000;

/** Static evaluation from White's point of view, in centipawns. */
export function evaluate( chess ) {

	const b = chess._board;
	let heavy = 0, queens = 0;
	for ( let i = 0; i < 128; i ++ ) {

		if ( i & 0x88 ) {

			i += 7;
			continue;

		}

		const p = b[ i ];
		if ( ! p ) continue;
		if ( p.type === 'q' ) queens ++;
		else if ( p.type !== 'p' && p.type !== 'k' ) heavy ++;

	}

	const endgame = queens === 0 || ( queens <= 2 && heavy <= 2 );
	let score = 0;
	for ( let i = 0; i < 128; i ++ ) {

		if ( i & 0x88 ) {

			i += 7;
			continue;

		}

		const p = b[ i ];
		if ( ! p ) continue;
		const table = p.type === 'k' && endgame ? PST.kEnd : PST[ p.type ];
		const v = VALUE[ p.type ] + table[ pst( i, p.color ) ];
		score += p.color === 'w' ? v : - v;

	}

	return score;

}

// the search drives chess.js's internal move generator: its public moves()
// writes algebraic notation for every move, a hundred times slower
class Search {

	constructor( chess, deadline ) {

		if ( typeof chess._moves !== 'function' ) throw new Error( 'engine: unsupported chess.js version' );
		this.chess = chess;
		this.deadline = deadline;
		this.nodes = 0;
		this.stopped = false;

	}

	timeUp() {

		if ( ( ++ this.nodes & 255 ) === 0 && Date.now() > this.deadline ) this.stopped = true;
		return this.stopped;

	}

	moves() {

		return this.chess._moves( { legal: true } );

	}

	inCheck() {

		return this.chess._isKingAttacked( this.chess._turn );

	}

	order( moves ) {

		// captures first, most valuable victim by least valuable attacker; then promotions
		const key = ( m ) => ( m.captured ? 10 * VALUE[ m.captured ] - VALUE[ m.piece ] + 1000 : 0 ) + ( m.promotion ? 800 : 0 );
		for ( const m of moves ) m.key = key( m );
		return moves.sort( ( a, b ) => b.key - a.key );

	}

	quiesce( alpha, beta, sign, qdepth ) {

		const stand = sign * evaluate( this.chess );
		if ( stand >= beta ) return beta;
		if ( stand > alpha ) alpha = stand;
		if ( qdepth <= 0 || this.timeUp() ) return alpha;
		const c = this.chess;
		for ( const m of this.order( this.moves().filter( ( m ) => m.captured || m.promotion ) ) ) {

			c._makeMove( m );
			const s = - this.quiesce( - beta, - alpha, - sign, qdepth - 1 );
			c._undoMove();
			if ( s >= beta ) return beta;
			if ( s > alpha ) alpha = s;

		}

		return alpha;

	}

	negamax( depth, alpha, beta, sign, ply ) {

		const c = this.chess;
		const moves = this.moves();
		if ( ! moves.length ) return this.inCheck() ? - MATE + ply : 0;
		if ( c._halfMoves >= 100 || c.isInsufficientMaterial() || c.isThreefoldRepetition() ) return 0;
		if ( depth <= 0 ) return this.quiesce( alpha, beta, sign, 4 );
		if ( this.timeUp() ) return 0;
		let best = - Infinity;
		for ( const m of this.order( moves ) ) {

			c._makeMove( m );
			const s = - this.negamax( depth - 1, - beta, - alpha, - sign, ply + 1 );
			c._undoMove();
			if ( this.stopped ) return 0;
			if ( s > best ) best = s;
			if ( s > alpha ) alpha = s;
			if ( alpha >= beta ) break;

		}

		return best;

	}

}

/**
 * Pick a move for the side to play.
 * @returns {{ from, to, promotion?, score, depth, nodes } | null}
 */
export function bestMove( fen, level = 'medium', rnd = Math.random ) {

	const cfg = LEVELS[ level ] || LEVELS.medium;
	const chess = new Chess( fen );
	const search = new Search( chess, Date.now() + cfg.time );
	const root = search.order( search.moves() );
	if ( ! root.length ) return null;
	const sign = chess.turn() === 'w' ? 1 : - 1;
	let scored = root.map( ( m ) => ( { m, s: 0 } ) );
	let reached = 0;
	for ( let depth = 1; depth <= cfg.depth; depth ++ ) {

		const next = [];
		let alpha = - Infinity;
		// the previous best is searched first, so a cut-off iteration still helps
		for ( const { m } of scored ) {

			chess._makeMove( m );
			// the window stays open by the noise margin, so near-best scores are exact
			const s = - search.negamax( depth - 1, - Infinity, - ( alpha - cfg.noise - 1 ), - sign, 1 );
			chess._undoMove();
			if ( search.stopped ) break;
			next.push( { m, s } );
			if ( s > alpha ) alpha = s;

		}

		if ( search.stopped ) {

			// keep the last full depth, but take a better move this one already proved
			const top = next.sort( ( a, b ) => b.s - a.s )[ 0 ];
			if ( top && top.s > scored[ 0 ].s && reached > 0 ) scored = [ top, ...scored.filter( ( x ) => x.m !== top.m ) ];
			break;

		}

		scored = next.sort( ( a, b ) => b.s - a.s );
		reached = depth;

	}

	// lower levels choose among near-best moves, so they play like people
	let pick = scored[ 0 ];
	if ( cfg.noise > 0 && Math.abs( pick.s ) < MATE / 2 ) {

		const near = scored.filter( ( x ) => x.s >= pick.s - cfg.noise );
		pick = near[ Math.floor( rnd() * near.length ) ];

	}

	const m = pick.m;
	return { from: name88( m.from ), to: name88( m.to ), promotion: m.promotion, score: pick.s, depth: reached, nodes: search.nodes };

}
