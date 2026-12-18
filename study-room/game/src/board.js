// The physical chess board: the scanned Poly Haven pieces, moved for real.
//
// The square grid is derived from the model itself: the four rooks stand on
// a1, h1, a8, h8, so their centres span the board. Every piece is then
// snapped to its standard starting square by type, which also corrects any
// set that was photographed with king and queen swapped.
import * as THREE from 'three/webgpu';
import { Chess } from 'chess.js';

const FILES = 'abcdefgh';
const START = {
	w: { r: [ 'a1', 'h1' ], n: [ 'b1', 'g1' ], b: [ 'c1', 'f1' ], q: [ 'd1' ], k: [ 'e1' ], p: [ 'a2', 'b2', 'c2', 'd2', 'e2', 'f2', 'g2', 'h2' ] },
	b: { r: [ 'a8', 'h8' ], n: [ 'b8', 'g8' ], b: [ 'c8', 'f8' ], q: [ 'd8' ], k: [ 'e8' ], p: [ 'a7', 'b7', 'c7', 'd7', 'e7', 'f7', 'g7', 'h7' ] },
};
const TYPE = { rook: 'r', knight: 'n', bishop: 'b', queen: 'q', king: 'k', pawn: 'p' };

export class ChessBoard {

	constructor( root ) {

		this.root = root;
		this.chess = new Chess();
		this.pieces = []; // { obj, color, type, square }
		this.bySquare = new Map();
		this.anims = [];
		this.graveyard = { w: 0, b: 0 };
		this.onTransforms = () => {}; // set by the renderer: path tracer needs updateTransforms()

		root.traverse( ( o ) => {

			const m = /^piece_(\w+)_(white|black)/.exec( o.name );
			if ( m && ! this.pieces.some( ( p ) => p.obj === o || isAncestor( p.obj, o ) ) ) {

				this.pieces.push( { obj: o, type: TYPE[ m[ 1 ] ], color: m[ 2 ] === 'white' ? 'w' : 'b', square: null } );

			}

		} );
		if ( this.pieces.length !== 32 ) throw new Error( `chess set: found ${ this.pieces.length } pieces, expected 32` );

		root.updateWorldMatrix( true, true );
		const centre = ( o ) => new THREE.Box3().setFromObject( o ).getCenter( new THREE.Vector3() );
		const rooks = ( c ) => this.pieces.filter( ( p ) => p.type === 'r' && p.color === c ).map( ( p ) => centre( p.obj ) );
		const [ w1, w2 ] = rooks( 'w' );
		const [ b1, b2 ] = rooks( 'b' );
		// forward = from white's back rank to black's; white's left (the a-file) = up x forward
		const wMid = w1.clone().add( w2 ).multiplyScalar( 0.5 );
		const bMid = b1.clone().add( b2 ).multiplyScalar( 0.5 );
		const fwd = bMid.clone().sub( wMid ).setY( 0 ).normalize();
		const left = new THREE.Vector3( 0, 1, 0 ).cross( fwd );
		const [ a1, h1 ] = w1.dot( left ) > w2.dot( left ) ? [ w1, w2 ] : [ w2, w1 ];
		const [ a8, h8 ] = b1.dot( left ) > b2.dot( left ) ? [ b1, b2 ] : [ b2, b1 ];
		this.corners = { a1, h1, a8, h8 };
		this.forward = fwd;
		this.squareSize = a1.distanceTo( h1 ) / 7;
		this.centre = a1.clone().add( h1 ).add( a8 ).add( h8 ).multiplyScalar( 0.25 );
		// each piece rests at its own base height on the board surface
		for ( const p of this.pieces ) {

			p.obj.updateWorldMatrix( true, false );
			p.baseLift = new THREE.Box3().setFromObject( p.obj ).min.y;
			p.offset = p.obj.getWorldPosition( new THREE.Vector3() ).sub( centre( p.obj ) ).setY( 0 );

		}

		this.surfaceY = Math.min( ...this.pieces.map( ( p ) => p.baseLift ) );
		this.reset( false );

	}

	// world position of a square's centre on the board surface
	squarePos( sq ) {

		const f = FILES.indexOf( sq[ 0 ] ) / 7;
		const r = ( Number( sq[ 1 ] ) - 1 ) / 7;
		const { a1, h1, a8, h8 } = this.corners;
		const bottom = a1.clone().lerp( h1, f );
		const top = a8.clone().lerp( h8, f );
		const p = bottom.lerp( top, r );
		p.y = this.surfaceY;
		return p;

	}

	squareAt( worldPoint ) {

		let best = null;
		let bestD = Infinity;
		for ( let f = 0; f < 8; f ++ ) for ( let r = 1; r <= 8; r ++ ) {

			const sq = FILES[ f ] + r;
			const d = this.squarePos( sq ).setY( 0 ).distanceTo( worldPoint.clone().setY( 0 ) );
			if ( d < bestD ) {

				bestD = d;
				best = sq;

			}

		}

		return bestD < this.squareSize * 0.75 ? best : null;

	}

	placeAt( p, sq, lift = 0 ) {

		const target = this.squarePos( sq ).add( p.offset );
		target.y += lift + ( p.obj.getWorldPosition( new THREE.Vector3() ).y - p.baseLift );
		this.setWorld( p.obj, target );

	}

	setWorld( obj, worldPos ) {

		const parent = obj.parent;
		parent.updateWorldMatrix( true, false );
		obj.position.copy( parent.worldToLocal( worldPos.clone() ) );
		obj.updateMatrixWorld( true );

	}

	reset( animate = true ) {

		this.chess.reset();
		this.bySquare.clear();
		this.graveyard = { w: 0, b: 0 };
		const used = new Set();
		for ( const c of [ 'w', 'b' ] ) for ( const [ t, squares ] of Object.entries( START[ c ] ) ) {

			const meshes = this.pieces.filter( ( p ) => p.color === c && p.type === t && ! used.has( p ) );
			squares.forEach( ( sq, i ) => {

				const p = meshes[ i ];
				used.add( p );
				p.square = sq;
				p.obj.visible = true;
				this.bySquare.set( sq, p );
				if ( animate ) this.animateTo( p, sq );
				else this.placeAt( p, sq );

			} );

		}

		// promoted queens (clones) are retired on reset
		this.pieces.filter( ( p ) => ! used.has( p ) ).forEach( ( p ) => this.toGraveyard( p, false ) );
		this.onTransforms();

	}

	/** Load a full game (late join): reset, then replay the move list without animation. */
	loadHistory( history ) {

		this.reset( false );
		for ( const m of history ) this.applyMove( m, false );
		this.onTransforms();

	}

	legalTargets( sq ) {

		return this.chess.moves( { square: sq, verbose: true } );

	}

	pieceOn( sq ) {

		return this.bySquare.get( sq ) || null;

	}

	/** Apply a move the server accepted: { from, to, flags, promotion, color } */
	applyMove( m, animate = true ) {

		this.chess.move( { from: m.from, to: m.to, promotion: m.promotion || undefined } );
		const p = this.bySquare.get( m.from );
		if ( ! p ) return;
		let victimSq = m.to;
		if ( m.flags.includes( 'e' ) ) victimSq = m.to[ 0 ] + m.from[ 1 ]; // en passant
		const victim = this.bySquare.get( victimSq );
		if ( victim && victim !== p ) {

			this.bySquare.delete( victimSq );
			this.toGraveyard( victim, animate );

		}

		this.bySquare.delete( m.from );
		this.bySquare.set( m.to, p );
		p.square = m.to;
		if ( animate ) this.animateTo( p, m.to, p.type === 'n' ? 0.06 : 0.025 );
		else this.placeAt( p, m.to );

		// castling: the rook comes across
		if ( m.flags.includes( 'k' ) || m.flags.includes( 'q' ) ) {

			const rank = m.from[ 1 ];
			const [ rf, rt ] = m.flags.includes( 'k' ) ? [ 'h' + rank, 'f' + rank ] : [ 'a' + rank, 'd' + rank ];
			const rook = this.bySquare.get( rf );
			if ( rook ) {

				this.bySquare.delete( rf );
				this.bySquare.set( rt, rook );
				rook.square = rt;
				if ( animate ) this.animateTo( rook, rt, 0.03, 0.15 );
				else this.placeAt( rook, rt );

			}

		}

		if ( m.promotion ) this.promote( p, m.promotion );
		if ( ! animate ) this.onTransforms();

	}

	promote( pawn, type ) {

		// swap the pawn for a copy of the matching scanned piece
		const src = this.pieces.find( ( q ) => q.color === pawn.color && q.type === type ) || this.pieces.find( ( q ) => q.color === pawn.color && q.type === 'q' );
		const clone = src.obj.clone();
		src.obj.parent.add( clone );
		const np = { obj: clone, color: pawn.color, type, square: pawn.square, baseLift: src.baseLift, offset: src.offset.clone() };
		this.pieces.push( np );
		this.bySquare.set( pawn.square, np );
		this.toGraveyard( pawn, false );
		this.placeAt( np, np.square );
		this.onStructureChange?.();

	}

	toGraveyard( p, animate ) {

		// captured pieces stand in a neat row beside the board, on the owner's right
		const n = this.graveyard[ p.color ] ++;
		const side = p.color === 'w' ? 1 : - 1;
		const right = new THREE.Vector3( 0, 1, 0 ).cross( this.forward ).multiplyScalar( - 1 );
		const pos = this.centre.clone()
			.addScaledVector( right, side * ( this.squareSize * 4 + 0.05 + Math.floor( n / 8 ) * 0.045 ) )
			.addScaledVector( this.forward, side * ( ( n % 8 ) - 3.5 ) * this.squareSize * 0.9 );
		pos.y = this.surfaceY - 0.012; // the board's thickness: down on the table top
		p.square = null;
		const target = pos.add( p.offset );
		target.y += p.obj.getWorldPosition( new THREE.Vector3() ).y - p.baseLift;
		if ( animate ) this.anims.push( { p, from: p.obj.getWorldPosition( new THREE.Vector3() ), to: target, t: 0, dur: 0.5, arc: 0.08 } );
		else this.setWorld( p.obj, target );

	}

	animateTo( p, sq, arc = 0.025, delay = 0 ) {

		const to = this.squarePos( sq ).add( p.offset );
		to.y += p.obj.getWorldPosition( new THREE.Vector3() ).y - p.baseLift;
		this.anims.push( { p, from: p.obj.getWorldPosition( new THREE.Vector3() ), to, t: - delay, dur: 0.4, arc } );

	}

	lift( p, on ) {

		if ( ! p || ! p.square ) return;
		this.placeAt( p, p.square, on ? 0.015 : 0 );
		this.onTransforms();

	}

	update( dt ) {

		if ( ! this.anims.length ) return false;
		for ( const a of this.anims ) {

			a.t += dt;
			const k = Math.min( 1, Math.max( 0, a.t / a.dur ) );
			const e = k * k * ( 3 - 2 * k );
			const pos = a.from.clone().lerp( a.to, e );
			pos.y += Math.sin( Math.PI * e ) * a.arc;
			this.setWorld( a.p.obj, pos );

		}

		this.anims = this.anims.filter( ( a ) => a.t < a.dur );
		this.onTransforms();
		return true;

	}

	status() {

		const c = this.chess;
		if ( c.isCheckmate() ) return `Checkmate. ${ c.turn() === 'w' ? 'Black' : 'White' } wins.`;
		if ( c.isStalemate() ) return 'Stalemate.';
		if ( c.isDraw() ) return 'Draw.';
		if ( c.inCheck() ) return `${ c.turn() === 'w' ? 'White' : 'Black' } is in check.`;
		return `${ c.turn() === 'w' ? 'White' : 'Black' } to move.`;

	}

}

function isAncestor( a, b ) {

	for ( let o = b.parent; o; o = o.parent ) if ( o === a ) return true;
	return false;

}
