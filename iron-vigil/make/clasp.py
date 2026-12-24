# clasp.py : lays the real glove ( skin and plates, as the game bends them ) on the real gun: nothing goes inside, the pads touch     used by grip.py
import numpy as np, json
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt, map_coordinates
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
DEG = np.pi / 180
class Field:  # signed distance to a gun ( metres, below zero = inside ) in a box
	def __init__( s, tr, pts, lo, hi, h=.0008, solid=False ):
		s.lo = np.asarray( lo, float ); s.h = h; n = np.ceil( ( np.asarray( hi ) - s.lo ) / h ).astype( int ) + 1; s.n = n; vote = np.zeros( n, np.int8 ); t = ( tr - s.lo ) / h; m = ( ( t.max( 1 ) > -1 ) & ( t.min( 1 ) < n + 1 ) )
		for ax in range( 3 ):
			b, c = ( ax + 1 ) % 3, ( ax + 2 ) % 3; T = t[ m[ :, b ] & m[ :, c ] ]; N = np.cross( T[ :, 1 ] - T[ :, 0 ], T[ :, 2 ] - T[ :, 0 ] )[ :, ax ]; k = np.abs( N ) > 1e-9; T = T[ k ]; N = N[ k ]; g = np.zeros( ( n[ ax ] + 1, n[ b ], n[ c ] ), np.int16 ); e = np.array( ( .137, .271 ) )
			q = T[ :, :, [ b, c ] ] - e; l0 = np.maximum( np.ceil( q.min( 1 ) ), 0 ).astype( int ); l1 = np.minimum( np.floor( q.max( 1 ) ), ( n[ b ] - 1, n[ c ] - 1 ) ).astype( int ); go = np.where( ( l1 >= l0 ).all( 1 ) )[ 0 ]
			for i in go:
				u, v = np.meshgrid( np.arange( l0[ i, 0 ], l1[ i, 0 ] + 1 ), np.arange( l0[ i, 1 ], l1[ i, 1 ] + 1 ), indexing='ij' ); u = u.ravel(); v = v.ravel(); A, B, C = q[ i ]; D = ( B[ 0 ] - A[ 0 ] ) * ( C[ 1 ] - A[ 1 ] ) - ( B[ 1 ] - A[ 1 ] ) * ( C[ 0 ] - A[ 0 ] )
				w1 = ( ( u - A[ 0 ] ) * ( C[ 1 ] - A[ 1 ] ) - ( v - A[ 1 ] ) * ( C[ 0 ] - A[ 0 ] ) ) / D; w2 = ( ( B[ 0 ] - A[ 0 ] ) * ( v - A[ 1 ] ) - ( B[ 1 ] - A[ 1 ] ) * ( u - A[ 0 ] ) ) / D; o = ( w1 >= 0 ) & ( w2 >= 0 ) & ( w1 + w2 < 1 )
				if not o.any(): continue
				x = T[ i, 0, ax ] + w1[ o ] * ( T[ i, 1, ax ] - T[ i, 0, ax ] ) + w2[ o ] * ( T[ i, 2, ax ] - T[ i, 0, ax ] ); np.add.at( g, ( np.clip( np.ceil( x ), 0, n[ ax ] ).astype( int ), u[ o ], v[ o ] ), 1 if N[ i ] > 0 else -1 )
			ins = ( np.cumsum( g[ ::-1 ], 0 )[ ::-1 ][ 1: ] > 0 ).astype( np.int8 ); vote += np.moveaxis( ins, ( 0, 1, 2 ), ( ax, b, c ) )
		s.ins = vote >= 2
		if solid:  # a slotted tube counts as full: no finger hides in it
			from scipy.ndimage import binary_closing, binary_fill_holes
			c = np.pad( s.ins, 9 ); c = binary_closing( c, iterations=9 ); c = np.stack( [ binary_fill_holes( c[ :, :, k ] ) for k in range( c.shape[ 2 ] ) ], 2 )[ 9:-9, 9:-9, 9:-9 ]; from scipy.ndimage import binary_erosion; ix = np.argwhere( c & ~binary_erosion( c ) ); pts = s.lo + ix * h; s.ins = c | s.ins
		d = distance_transform_edt( ~s.ins ) - distance_transform_edt( s.ins ); d = ( d - np.sign( d ) * .5 ) * h; near = np.abs( d ) < .004; ix = np.argwhere( near ); dd, _ = cKDTree( pts ).query( s.lo + ix * h, workers=3 ); sg = np.where( s.ins[ near ], -1., 1. ); d[ near ] = sg * dd; s.d = d.astype( np.float32 )
	def at( s, P ): q = ( P - s.lo ) / s.h; o = ( np.maximum( 0, -q ) + np.maximum( 0, q - ( s.n - 1 ) ) ).max( 1 ) * s.h; return map_coordinates( s.d, np.clip( q, 0, s.n - 1 ).T, order=1 ) + o
class Glove:  # the exported hand: its own vertices and bones
	def __init__( s, js, raw, h, side, every=1 ):
		bn = js[ 'bones' ]; s.h = h; e = h.e; ids = [ bn.index( side + 'hand' ), bn.index( side + 'wrist' ) ] + [ bn.index( f'{ side }f{ i }{ j }' ) for i in range( 5 ) for j in range( 3 ) ]; loc = np.full( len( bn ), -1 ); loc[ ids[ 0 ] ] = 0; loc[ ids[ 1 ] ] = 0; loc[ ids[ 2: ] ] = np.arange( 1, 16 ); PP, NN, A, Bn, Wt = [], [], [], [], []
		for p in js[ 'parts' ]:
			get = lambda k, t, c: np.frombuffer( raw, t, p[ k ][ 1 ] // np.dtype( t ).itemsize, p[ k ][ 0 ] ).reshape( -1, c ); P, N, I = get( 'P', np.float32, 3 ), get( 'N', np.float32, 3 ), get( 'I', np.float32, 2 ); a = ( I[ :, 0 ] + .5 ).astype( int ); b = np.floor( I[ :, 1 ] ).astype( int ); w = I[ :, 1 ] - b; ok = ( loc[ a ] >= 0 ) & ( ( loc[ b ] >= 0 ) | ( w < .004 ) ) & ~( ( a == ids[ 1 ] ) | ( ( b == ids[ 1 ] ) & ( w > .3 ) ) )
			if ok.any(): PP.append( P[ ok ] ); NN.append( N[ ok ] ); A.append( loc[ a[ ok ] ] ); Bn.append( np.maximum( loc[ b[ ok ] ], 0 ) ); Wt.append( w[ ok ] )
		s.P, s.N, s.a, s.b, s.w = ( np.concatenate( x ).astype( t ) for x, t in ( ( PP, float ), ( NN, float ), ( A, int ), ( Bn, int ), ( Wt, float ) ) )
		_, u = np.unique( np.round( s.P / .0016 ).astype( int ) @ ( 1, 5000, 25000000 ), return_index=True ); s.P, s.N, s.a, s.b, s.w = ( x[ u ] for x in ( s.P, s.N, s.a, s.b, s.w ) ); s.J = np.array( js[ 'J' ][ side + 'hand' ] ); s.R0 = h.B3 * ( ( 1, 1, 1 ) if e > 0 else ( -1, 1, 1 ) ); s.p = [ [ np.array( js[ 'fingers' ][ i ][ j ][ 'p' ] ) * ( e, 1, 1 ) for j in range( 3 ) ] for i in range( 5 ) ]; k = ( 1, 1, 1 ) if e > 0 else ( 1, -1, -1 ); s.ax = [ [ np.array( js[ 'fingers' ][ i ][ j ][ 'ax' ] ) * k for j in range( 3 ) ] for i in range( 5 ) ]; s.sx = h.B3[ 0 ] * k
		s.bone = np.where( s.w > .5, s.b, s.a ); s.pad = ( s.N @ ( s.R0.T @ ( 1., 0, 0 ) ) if False else ( s.N @ s.R0[ 0 ] ) )  # > 0: looks to the palm side
	def pose( s, W, B, flex, spread ):
		M = np.zeros( ( 16, 3, 4 ) ); R_ = B.T @ s.R0; M0 = np.eye( 4 ); M0[ :3, :3 ] = R_; M0[ :3, 3 ] = W - R_ @ s.J; M[ 0 ] = M0[ :3 ]
		for i in range( 5 ):
			A = M0
			for j in range( 3 ):
				r = Ro.from_rotvec( s.ax[ i ][ j ] * ( flex[ i * 3 + j ] - s.h.rest[ i * 3 + j ] ) * DEG ).as_matrix()
				if j == 0: r = Ro.from_rotvec( s.sx * spread[ i ] * DEG ).as_matrix() @ r
				m = np.eye( 4 ); m[ :3, :3 ] = r; m[ :3, 3 ] = s.p[ i ][ j ] - r @ s.p[ i ][ j ]; A = A @ m; M[ 1 + i * 3 + j ] = A[ :3 ]
		T = M[ s.a ] * ( 1 - s.w )[ :, None, None ] + M[ s.b ] * s.w[ :, None, None ]; return np.einsum( 'nij,nj->ni', T[ :, :, :3 ], s.P ) + T[ :, :, 3 ]
PAIRS = ( ( 0, 1 ), ( 1, 2 ), ( 2, 3 ), ( 4, 0 ), ( 4, 1 ), ( 4, 2 ) )
LO = np.array( ( -4, 2, 0 ) * 4 + ( -30, -12, -8 ), float ); HI = np.array( ( 84, 102, 60 ) * 4 + ( 62, 58, 72 ), float )
def fit( gl, F, W, B, flex, spread, free=range( 5 ), hand=True, touch=(), aim=(), stay=( .010, 8., 25. ), tol=.0006, steps=60, hard=1., way=None ):
	# touch: ( bone 0..15, metres of give ) pads that should lie on ; aim: ( bone, point, weight ) pads that should be near a point
	W = np.asarray( W, float ); f0 = np.array( flex, float ); s0 = np.array( spread, float ); free = list( free ); R0 = B.copy(); pads = { b: np.where( ( gl.bone == b ) & ( gl.pad > .35 ) )[ 0 ] for b in { t[ 0 ] for t in touch } | { a[ 0 ] for a in aim } }
	def un( x ):
		k = 0; W_, B_ = W, R0
		if hand: W_ = W + x[ :3 ] * stay[ 0 ]; B_ = R0 @ Ro.from_rotvec( x[ 3:6 ] * stay[ 1 ] * DEG ).as_matrix().T; k = 6
		f, s = f0.copy(), s0.copy()
		for i in free: f[ i * 3:i * 3 + 3 ] = np.clip( f0[ i * 3:i * 3 + 3 ] + x[ k:k + 3 ] * stay[ 2 ], LO[ i * 3:i * 3 + 3 ], HI[ i * 3:i * 3 + 3 ] ); s[ i ] = np.clip( s0[ i ] + x[ k + 3 ] * 8, -14, 24 if i == 4 else 14 ); k += 4
		return W_, B_, f, s
	sel = np.ones( len( gl.P ), bool ) if hand else np.isin( gl.bone, [ 1 + i * 3 + j for i in free for j in range( 3 ) ] )
	def res( x ):
		q_ = un( x ); P = gl.pose( *q_ ); d = F.at( P ); r = [ np.maximum( 0, tol - d[ sel ] ) * 1e3 * .45 * hard ]
		C, cr = gl.h.caps( q_[ 0 ], q_[ 1 ], gl.h.chain( q_[ 2 ], q_[ 3 ] ), 6 ); C = np.array( C ); cr = np.array( cr ); r.append( np.maximum( 0, cr * .92 - F.at( C.reshape( -1, 3 ) ).reshape( cr.shape ) ).ravel() * 1e3 * .8 * hard )  # the bones may not cross thin parts either
		for i, k in PAIRS: d_ = np.linalg.norm( C[ i * 3:i * 3 + 3 ].reshape( -1, 1, 3 ) - C[ k * 3:k * 3 + 3 ].reshape( 1, -1, 3 ), axis=2 ) - ( cr[ i * 3:i * 3 + 3 ].reshape( -1, 1 ) + cr[ k * 3:k * 3 + 3 ].reshape( 1, -1 ) ) * .93; r.append( np.maximum( 0, -np.array( [ d_[ a * 6:a * 6 + 6, b * 6:b * 6 + 6 ].min() for a in range( 3 ) for b in range( 3 ) ] ) ) * 1e3 * .5 * hard )  # nor each other
		for b, give in touch: q = np.sort( d[ pads[ b ] ] )[ :max( 6, len( pads[ b ] ) // 8 ) ].mean(); r.append( [ max( 0, q - give ) * 1e3 * 1.2 ] )
		for b, p, w in aim: r.append( ( P[ pads[ b ] ].mean( 0 ) - p ) * 1e3 * w )
		if way is not None: r.append( ( q_[ 1 ][ 1 ] - way[ 0 ] ) * way[ 1 ] )  # where the hand should point: the wrist stays nearly straight
		r.append( np.maximum( 0, q_[ 2 ][ 1:12:3 ] + q_[ 2 ][ 2:12:3 ] - 128 ) * .15 ); r.append( x * .55 ); return np.concatenate( r )
	n = ( 6 if hand else 0 ) + 4 * len( free ); o = least_squares( res, np.zeros( n ), method='trf', diff_step=.01, max_nfev=steps, loss='linear' ); q = un( o.x ); return q, o.cost
def depth( gl, F, W, B, flex, spread ):  # deepest millimetres per finger ( 0 = the palm )
	d = F.at( gl.pose( np.asarray( W, float ), B, np.array( flex, float ), np.array( spread, float ) ) ); f = np.where( gl.bone == 0, 0, ( gl.bone + 2 ) // 3 ); return [ round( float( max( 0, -d[ f == i ].min() ) ) * 1e3, 1 ) for i in range( 6 ) ]
