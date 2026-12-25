# soft.py : cloth and stuffed things
from kit import *
import ctypes, hashlib
_l = ctypes.CDLL( os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), 'forge.so' ) ); _C = os.path.join( os.environ.get( 'W', '/tmp' ), 'cloth' ); os.makedirs( _C, exist_ok=True )
_f = lambda a: np.ascontiguousarray( a, f4 ); _p = lambda a: a.ctypes.data_as( ctypes.c_void_p )
def pbox( c, h, r=.01, ux=( 1, 0, 0 ), uy=( 0, 1, 0 ) ): return [ 0, *c, *h, r, *ux, *uy, 0, 0 ]
def pcap( a, b, r ): return [ 1, *a, *b, r ] + [ 0 ] * 8
def pfloor( y=0 ): return [ 2, 0, y, 0 ] + [ 0 ] * 12
def fall( P, held=None, prims=(), rest=None, dt=1 / 150, steps=220, iters=14, bend=.12, damp=1.2, thick=.004, fric=.35, wind=( 0, 0, 0 ), targ=None, tsteps=0, sew=None ):  # P: a x b x 3, returns where it comes to rest
	a, b = P.shape[ :2 ]; X = _f( P ).copy(); w = np.ones( ( a, b ), f4 )
	if held is not None: w[ held ] = 0
	ru, rv = ( np.linalg.norm( np.diff( P, axis=1 ), axis=-1 ).mean( 0 ), np.linalg.norm( np.diff( P, axis=0 ), axis=-1 ).mean( 1 ) ) if rest is None else ( np.full( b - 1, rest[ 0 ] ), np.full( a - 1, rest[ 1 ] ) ); pr = _f( prims ).reshape( -1, 16 ); wd = _f( wind ); tg = None if targ is None else _f( targ ); sw = np.zeros( ( 0, 2 ), np.int32 ) if sew is None else np.ascontiguousarray( sew[ 0 ], np.int32 ); sl = _f( [] if sew is None else np.broadcast_to( sew[ 1 ], ( len( sw ), ) ) ); ru, rv = _f( ru ), _f( rv )
	h = hashlib.md5( b''.join( q.tobytes() for q in ( X, w, ru, rv, pr, wd, sw, sl ) ) + ( b'' if tg is None else tg.tobytes() ) + repr( ( dt, steps, iters, bend, damp, thick, fric, tsteps ) ).encode() ).hexdigest()[ :16 ]; f = f'{ _C }/{ h }.npy'
	if os.path.exists( f ): return np.load( f ).astype( float )
	c = ctypes.c_float; _l.sim( a, b, _p( X ), _p( w ), _p( ru ), _p( rv ), c( dt ), steps, iters, c( bend ), c( damp ), c( thick ), c( fric ), len( pr ), _p( pr ), _p( wd ), None if tg is None else _p( tg ), tsteps, len( sw ), _p( sw ), _p( sl ) ); assert np.isfinite( X ).all(), 'cloth blew up'; np.save( f, X ); return X.astype( float )
def wob( P, k, seed, n=7 ):  # soft noise in space, about -1..1
	r = np.random.default_rng( seed ); o = 0
	for i in range( n ): d = r.normal( size=3 ); d = d / np.linalg.norm( d ) * k * r.uniform( .5, 1.7 ); o = o + np.sin( P @ d + r.uniform( 0, 6.28 ) )
	return o / np.sqrt( n / 2 ) / 1.6
def puff( k, mat, c, d, r=.03, p=( .01, .02, .01 ), sub=12, wr=.003, seed=0, tint=None, pipe=None, wk=16., f=None ):  # a stuffed block. p: how far each side swells
	d = np.asarray( d, float ); h = d / 2; r = min( r, h.min() * .95 ); hi = h - r; Ps, Bs, Fs, Es, Us, n = [], [], [], [], [], 0
	for ax in range( 3 ):
		for sg in ( 1, -1 ):
			a, b = ( ax + 1 ) % 3, ( ax + 2 ) % 3
			if sg < 0: a, b = b, a
			na, nb = ( max( 2, int( round( sub * ( d[ q ] / d.max() ) ** .8 ) ) ) for q in ( a, b ) ); ta, la, tb, lb, F = _face3( na, nb ); N = np.zeros( ( len( ta ), 3 ) ); N[ :, ax ] = sg; N[ :, a ] = la; N[ :, b ] = lb; N = norm( N ); P = np.zeros_like( N ); P[ :, ax ] = sg * hi[ ax ]; P[ :, a ] = ta * hi[ a ]; P[ :, b ] = tb * hi[ b ]; P += N * r; u, v = P[ :, a ] / h[ a ], P[ :, b ] / h[ b ]; bulge = np.clip( ( 1 - u ** 4 ) * ( 1 - v ** 4 ), 0, 1 ) ** .6; Us.append( np.stack( [ P[ :, a ], -P[ :, b ] ], 1 ) if a != 1 else np.stack( [ P[ :, b ], -P[ :, a ] ], 1 ) ); Q = P + 0.; Q[ :, ax ] += sg * p[ ax ] * bulge; w = wob( P * ( 1, 1, 1 ) + seed, wk, seed ) + .5 * wob( P + seed, wk * 2.3, seed + 5 ); Q += norm( P ) * ( w * wr * ( .35 + .65 * bulge ) )[ :, None ]; Ps.append( Q ); Bs.append( P ); Fs.append( F + n ); n += len( P )
	P, P0 = np.concatenate( Ps ), np.concatenate( Bs ); _, q, m = np.unique( np.round( P0 * 2e4 ).astype( int ), axis=0, return_inverse=True, return_counts=True ); q = q.ravel(); W_ = np.zeros( ( len( m ), 3 ) ); np.add.at( W_, q, P ); P = ( W_ / m[ :, None ] )[ q ]  # sides that share an edge stay together: no gap in the skin
	P = P if f is None else f( P ); k.skin( mat, P + c, np.concatenate( Fs ), np.concatenate( Us ), tint )
	if pipe:  # welt cord round the top and bottom edges
		for sg in ( 1, -1 ): e = np.array( roundrect( d[ 0 ] - r * .5, d[ 2 ] - r * .5, r * .9, 4 ) ); q = np.stack( [ e[ :, 0 ], np.full( len( e ), sg * ( h[ 1 ] - r * .22 ) ), -e[ :, 1 ] ], 1 ); q = np.concatenate( [ q, q[ :1 ] ] ); q = np.concatenate( [ x + ( y - x ) * t for x, y in zip( q[ :-1 ], q[ 1: ] ) for t in [ np.linspace( 0, 1, max( 2, int( np.linalg.norm( y - x ) / .07 ) ) )[ :-1, None ] ] ] + [ q[ -1: ] ] ); k.tube( mat, ( q if f is None else f( q ) ) + c, .0042, 6, pipe if isinstance( pipe, str ) else tint, 1, caps=False )
def _face3( na, nb ):
	import kit
	if ( 3, na, nb ) not in kit._box: kit._box[ ( 3, na, nb ) ] = kit._face( 3, na, nb )
	return kit._box[ ( 3, na, nb ) ]
def pillow( k, mat, w, h, t, seed=0, tint=None, n=30, wr=1. ):  # lies flat, middle at 0
	u = np.linspace( -1, 1, n ); u = np.sign( u ) * abs( u ) ** .82; U, V = np.meshgrid( u, u, indexing='ij' ); r = np.random.default_rng( seed ); x = w / 2 * U * ( 1 - .075 * np.cos( V * np.pi / 2 ) ); z = h / 2 * V * ( 1 - .075 * np.cos( U * np.pi / 2 ) ); b = np.clip( ( 1 - U ** 4 ) * ( 1 - V ** 4 ), 0, 1 ) ** .62; cr = 0
	for i, ( a, c ) in enumerate( ( ( 1, 1 ), ( 1, -1 ), ( -1, 1 ), ( -1, -1 ) ) ): q = np.hypot( U - a, V - c ); an = np.arctan2( V - c, U - a ); cr = cr + np.sin( an * r.uniform( 13, 18 ) + r.uniform( 0, 6 ) ) * np.exp( -( ( q - .32 ) / .22 ) ** 2 )
	e1 = np.maximum( abs( U ), abs( V ) ); pu = ( np.sin( V * 21 + r.uniform( 0, 6 ) ) * abs( U ) ** 6 + np.sin( U * 23 + r.uniform( 0, 6 ) ) * abs( V ) ** 6 ) * ( 1 - e1 ** 12 ); Q = np.stack( [ x, 0 * x, z ], -1 ); lo = wob( Q + seed, 11, seed ); dent = np.exp( -( ( U - r.uniform( -.3, .3 ) ) ** 2 + ( V - r.uniform( -.2, .2 ) ) ** 2 ) / .25 ) * r.uniform( 0, .25 )
	for sg in ( 1, -1 ): y = sg * ( t / 2 * b * ( 1 - ( dent if sg > 0 else 0 ) ) + ( cr * .0045 + pu * .004 + lo * .006 * b ) * wr * np.sqrt( b + .02 ) ); k.grid( mat, np.stack( [ x, y, z ], -1 ), tint=tint, flip=sg < 0 )
	e = np.concatenate( [ np.stack( [ x, 0 * x, z ], -1 )[ 0, : ], np.stack( [ x, 0 * x, z ], -1 )[ 1:, -1 ], np.stack( [ x, 0 * x, z ], -1 )[ -1, -2::-1 ], np.stack( [ x, 0 * x, z ], -1 )[ -2::-1, 0 ] ] ); k.tube( mat, e[ ::2 ], .003, 5, tint, 1, caps=False )
def curtain( k, mat, w, h, x0, x1, tint=None, seed=0, n=130, m=64, y=0., amp=.035, folds=None, z=.09, calm=False ):  # hangs from a rail at height y ( local ), drawn between x0 and x1; w: width of the cloth
	u = np.linspace( 0, 1, n ); fo = folds or max( 4, int( w / .19 ) ); r = np.random.default_rng( seed ); jt = np.interp( u, np.linspace( 0, 1, fo + 1 ), np.linspace( 0, 1, fo + 1 ) + np.concatenate( [ [ 0 ], r.normal( 0, .22 / fo, fo - 1 ), [ 0 ] ] ) ); x = x0 + ( x1 - x0 ) * jt; a = np.sin( u * fo * 2 * np.pi ) * amp; top = np.stack( [ x, np.full( n, y ), z + a ], -1 ); v = np.linspace( 0, 1, m )[ :, None, None ]; P = top[ None ] + v * np.array( ( 0, -h, 0 ) ) + v * ( r.normal( 0, .010, ( 1, n, 1 ) ) * ( 0, 0, 1 ) ); held = np.zeros( ( m, n ), bool ); held[ 0 ] = True
	if calm:   # a stiff sheet drawn half open: the folds of the hooks run down it, soften and wander a little
		sg = np.linspace( 0, 1, m )[ :, None ]; ph = r.uniform( 0, 6.28, 3 ); jt2 = jt[ None ] + .012 * np.sin( sg * 2.2 + u[ None ] * 9 + ph[ 0 ] ) * np.sin( np.pi * u )[ None ]; am = amp * ( 1 + .22 * np.sin( u[ None ] * 11 + ph[ 1 ] ) - .18 * sg ); Q = np.stack( [ x0 + ( x1 - x0 ) * jt2, np.broadcast_to( y - h * sg, jt2.shape ), z + am * np.sin( u[ None ] * fo * 2 * np.pi + .35 * sg * np.sin( u[ None ] * 5 + ph[ 2 ] ) ) ], -1 )
	else: Q = fall( P, held, [ pbox( ( ( x0 + x1 ) / 2, y - h / 2, -.5 ), ( 3, 3, .505 ), .002 ), pfloor( y - h - .02 ) ], rest=( w / ( n - 1 ), h / ( m - 1 ) ), steps=260, iters=16, bend=.30, thick=.006, fric=.2, damp=2. )
	U = np.stack( np.meshgrid( u * w, np.linspace( 0, h, m ) ), -1 ); i, j = np.round( np.linspace( 0, m - 1, 24 ) ).astype( int ), np.round( np.linspace( 0, n - 1, min( n, 100 ) ) ).astype( int ); Q, U = Q[ i ][ :, j ], U[ i ][ :, j ]
	with k.loose( 'curtain', w * h * ( .32 if mat == 'curtain' else .09 ), 'curtain' if mat == 'curtain' else 'lace', way='cloth', size=[ float( w ), float( h ) ], x0=float( x0 ), x1=float( x1 ), y=float( y ), z=float( z ), grid=[ [ round( float( c ), 4 ) for c in p ] for p in ( Q[ ::1 ][ np.round( np.linspace( 0, len( Q ) - 1, 11 ) ).astype( int ) ][ :, np.round( np.linspace( 0, Q.shape[ 1 ] - 1, 13 ) ).astype( int ) ].reshape( -1, 3 ) @ k.M[ :3, :3 ].T + k.M[ :3, 3 ] ) ] ): k.cloth( mat, Q, .0025, tint, U )
	return Q
