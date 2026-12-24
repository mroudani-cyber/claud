# scarf.py : one strip of wool, 3.1 m long, laid in pleats, wound twice round the neck over the finished armour and let fall. What it does there is its shape. -> make/scarf.npz
from cling import *
from scipy.interpolate import CubicSpline
def path( m ):
	k = m.S; nk = m.J[ 'neck' ]; pts = []
	c = nk + np.array( ( 0, .030, .004 ) ) * k; add = lambda *a: pts.append( np.array( a, float ) )
	for y in ( -.60, -.50, -.40, -.30, -.20, -.10 ): add( .062 * k, c[ 1 ] + y * k, c[ 2 ] - .212 * k )
	add( .058 * k, c[ 1 ] - .012, c[ 2 ] - .176 * k )
	for i, t in enumerate( np.arange( 200, 200 - 1 + 722, 22.5 ) ):
		a = np.radians( -t ); f = i / 32.; r = .138 + .036 * f; add( c[ 0 ] + r * k * np.sin( a ), c[ 1 ] + ( .030 - .018 * f - .020 * np.cos( a ) - .004 * np.sin( 2 * a ) ) * k, c[ 2 ] + ( r * .98 ) * k * np.cos( a ) )
	for y in ( -.055, -.13, -.21, -.29, -.37, -.44 ): add( -.045 * k, c[ 1 ] + y * k, c[ 2 ] - ( .222 if y < -.06 else .205 ) * k )
	return np.array( pts ), c
def make( m, B, nb, idx_, W=.50, d=.0135, show=False ):
	P, c = path( m ); L = np.concatenate( [ [ 0 ], np.cumsum( np.linalg.norm( np.diff( P, axis=0 ), axis=1 ) ) ] ); n = int( L[ -1 ] / d ); co = int( W / d ); s = np.linspace( 0, L[ -1 ], n ); C = CubicSpline( L, P )( s ); t = norm( np.gradient( C, axis=0 ) ); o = C - c; o[ :, 1 ] = 0; o = norm( o ); wn = np.exp( -( ( C[ :, 1 ] - c[ 1 ] ) / .055 ) ** 4 ); out = norm( o * wn[ :, None ] + np.array( ( 0, 0, -1. ) ) * ( 1 - wn )[ :, None ] ); out = norm( gaussian_filter( out, ( 3, 0 ) ) ); out = norm( out - t * ( out * t ).sum( 1, keepdims=True ) ); b = np.cross( out, t )
	r = np.random.default_rng( 4 ); q = np.linspace( 0, 1, co ); K = 4; z = q * K; tri = np.abs( ( z % 2 ) - 1 ); lay = z / K  # pleats: zigzag across, each leaf upon the other
	H = W / K; spread = np.clip( ( .13 - np.minimum( s, L[ -1 ] - s ) ) / .13, 0, 1 ) * 0 + ( 1 - wn ) * .55; X = np.zeros( ( n, co, 3 ) ); jit = gaussian_filter( r.normal( size=( n, co ) ), ( 5, 2 ) ); jit *= .004 / jit.std()
	for i in range( n ):
		h = ( tri - .5 ) * H * ( 1 - .35 * spread[ i ] ) + ( q - .5 ) * .15 * spread[ i ]; o_ = ( lay - .5 ) * .040 * ( 1 - .4 * spread[ i ] ) + jit[ i ] * .6; X[ i ] = C[ i ] + b[ i ] * h[ :, None ] + out[ i ] * o_[ :, None ]
	id_ = np.arange( n * co ).reshape( n, co ); X_ = X.reshape( -1, 3 ); links = []; dl, dw = s[ 1 ] - s[ 0 ], W / ( co - 1 )
	for a, b_, l, al in ( ( id_[ :-1 ], id_[ 1: ], dl, 1e-8 ), ( id_[ :, :-1 ], id_[ :, 1: ], dw, 1e-8 ), ( id_[ :-1, :-1 ], id_[ 1:, 1: ], np.hypot( dl, dw ), 2e-6 ), ( id_[ :-1, 1: ], id_[ 1:, :-1 ], np.hypot( dl, dw ), 2e-6 ), ( id_[ :-2 ], id_[ 2: ], 2 * dl, 6e-5 ), ( id_[ :, :-2 ], id_[ :, 2: ], 2 * dw, 6e-5 ) ): links += [ ( i, j, l, al ) for i, j in zip( a.ravel(), b_.ravel() ) ]
	D = Blob(); D.names, D.bodies = B.names, B.bodies; col = [ x for x in B.names if x in ( 'trunk', 'skull', 'hips', 'lupper', 'rupper', 'sword' ) or x[ :2 ] in ( 'lp', 'rq', 'ne', 'na' ) and x != 'lpalm' ]; mass = .30 / len( X_ ); col_ = np.exp( -( ( C[ :, 1 ] - c[ 1 ] ) / .10 ) ** 6 ); mid = np.abs( q - .5 ) < .12; en = np.minimum( s, L[ -1 ] - s ); tuck = np.abs( C[ :, 1 ] - ( c[ 1 ] - .035 ) ) < .022; tuck &= C[ :, 2 ] < c[ 2 ] - .12; tuck &= ( s < .75 ) | ( s > L[ -1 ] - .6 ); pal = np.zeros( ( n, co ) ); pal[ :, mid ] = np.where( col_ > .5, 6e-3, 0. )[ :, None ]; pal[ tuck ] = 4e-6; D.add_cloth( X_, np.full( len( X_ ), 1 / mass / 100 ), np.full( len( X_ ), .0040 ), idx_( 'chest' ), pal.ravel(), grid_nu( id_ ), links, col, ( [], [], [] ), [], 1.2, co ); D.cloth, B2 = D.cloth, D
	S = Sim( D.bytes( nb ), nb ); x = X_
	for f in range( 230 ): S.step( dt=1 / 60., sub=14 if f > 15 else 24 )
	x = S.nodes( 0, len( X_ ) ); return x.reshape( n, co, 3 ), s, dl, dw
