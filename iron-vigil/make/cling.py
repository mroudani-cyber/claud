# cling.py : what the contact solver ( native/cling.c ) must know of a dressed man: every plate as a field of distances, places on it that may touch, what hangs on what, and the cloth -> game/folk/<name>.cling
import ctypes, json, os, struct, sys, numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
HERE = os.path.dirname( os.path.abspath( __file__ ) ); f4 = np.float32; norm = lambda a: a / ( np.linalg.norm( a, axis=-1, keepdims=True ) + 1e-12 )
def lib():
	so = os.path.join( os.environ[ 'W' ], 'cling_test.so' ); src = HERE + '/../native/cling.c'
	if not os.path.exists( so ) or os.path.getmtime( so ) < os.path.getmtime( src ): assert os.system( f'gcc -O3 -march=x86-64-v3 -ffast-math -shared -fPIC { src } -o { so } -lm' ) == 0
	L = ctypes.CDLL( so ); vp, F, I = ctypes.c_void_p, ctypes.c_float, ctypes.c_int
	for n, r, a in ( ( 'new', vp, ( vp, I ) ), ( 'free', None, ( vp, ) ), ( 'step', None, ( vp, vp, vp, F, I, vp, vp, I ) ), ( 'bones', None, ( vp, vp ) ), ( 'verts', I, ( vp, I ) ), ( 'mesh', None, ( vp, I, vp, vp ) ), ( 'nodes', None, ( vp, I, vp ) ), ( 'reset', None, ( vp, ) ), ( 'pairs', I, ( vp, ) ), ( 'deep', None, ( vp, vp ) ) ): g = getattr( L, 'cling_' + n ); g.restype = r; g.argtypes = a
	return L
q_ = lambda a: a.ctypes.data_as( ctypes.c_void_p )
def dense( P, F, N, d ):  # places all over a mesh, not more than d apart
	t = P[ F ]; n = norm( N[ F ].sum( 1 ) ); a = np.linalg.norm( np.cross( t[ :, 1 ] - t[ :, 0 ], t[ :, 2 ] - t[ :, 0 ] ), axis=1 ) / 2; e = np.max( [ np.linalg.norm( t[ :, i ] - t[ :, i - 1 ], axis=1 ) for i in range( 3 ) ], 0 ); k = np.maximum( 1, np.ceil( e / d ).astype( int ) ); k = np.minimum( k, 24 ); X, Y = [], []
	for m in np.unique( k ):
		i, j = np.meshgrid( np.arange( m ), np.arange( m ), indexing='ij' ); ok = i + j < m; u = ( i[ ok ] + 1 / 3. ) / m; v = ( j[ ok ] + 1 / 3. ) / m; q = t[ k == m ]; X.append( ( q[ :, None, 0 ] + ( q[ :, 1 ] - q[ :, 0 ] )[ :, None ] * u[ None, :, None ] + ( q[ :, 2 ] - q[ :, 0 ] )[ :, None ] * v[ None, :, None ] ).reshape( -1, 3 ) ); Y.append( np.repeat( n[ k == m ], len( u ), 0 ) )
	return np.concatenate( X + [ P ] ), np.concatenate( Y + [ N ] )
def thin( P, d, cap ):  # a few of them, evenly spread
	if len( P ) > 9000: P = P[ np.random.default_rng( 1 ).choice( len( P ), 9000, False ) ]
	while True:
		g = np.floor( P / d ).astype( np.int64 ); _, i = np.unique( ( g[ :, 0 ] * 73856093 ) ^ ( g[ :, 1 ] * 19349663 ) ^ ( g[ :, 2 ] * 83492791 ), return_index=True )
		if len( i ) <= cap: return P[ np.sort( i ) ]
		d *= 1.1
def box( P, m, h ): lo = P.min( 0 ) - m; n = np.ceil( ( P.max( 0 ) + m - lo ) / h ).astype( int ) + 1; g = np.stack( np.meshgrid( *[ np.arange( k ) for k in n ], indexing='ij' ), -1 ).reshape( -1, 3 ) * h + lo; return lo, n, g
def shell( P, N, h=.0055, m=.026, back=.024 ):  # one sheet: above it the distance counts up, below it down; beside its rim it is not there
	T = cKDTree( P ); e, j = T.query( P, 36, workers=4 ); r = e[ :, -1: ]; N = norm( N[ j ].mean( 1 ) ); o = P[ j ].mean( 1 ) - P; o = o - N * ( o * N ).sum( 1, keepdims=True ); edge = np.linalg.norm( o, axis=1 ) > .24 * r[ :, 0 ]   # near a rim the middle of its neighbours lies to one side
	lo, n, g = box( P, m, h ); d, i = T.query( g, workers=4, distance_upper_bound=.05 ); far = i == len( P ); i = np.where( far, 0, i ); d = np.where( far, .08, d ); e = g - P[ i ]; s = ( e * N[ i ] ).sum( 1 ); c = np.abs( s ) / ( d + 1e-9 ); f = np.where( s > 0, d, -d ); k = np.where( edge[ i ], np.clip( ( c - .93 ) / .05, 0, 1 ), np.clip( ( c - .72 ) / .16, 0, 1 ) ) * np.clip( ( np.where( s > 0, .024, back ) - d ) / .004, 0, 1 ); k = np.where( d < .004, np.maximum( k, .9 ), k ); k = np.where( far, 0, k ); return lo, h, n, f, k * 255, 0
def solid( P, c, ax, h=.0075, m=.030, sph=False ):  # full: what lies nearer the axis than the outermost point there
	lo, n, g = box( P, m, h ); ax = norm( np.asarray( ax, float ) ); a = norm( np.cross( ax, ( .3, .1, 1. ) ) ); b = np.cross( ax, a ); d, i = cKDTree( P ).query( g, workers=4, distance_upper_bound=.08 ); d = np.minimum( d, .08 )
	def co( X ):
		e = X - c; y = e @ ax; x, z = e @ a, e @ b
		if sph: r = np.linalg.norm( e, axis=1 ); return np.arccos( np.clip( y / ( r + 1e-9 ), -1, 1 ) ) * .12, np.arctan2( z, x ), r
		return y, np.arctan2( z, x ), np.hypot( x, z )
	y, t, r = co( P ); hy = .010; ny = int( np.ptp( y ) / hy ) + 1; nt = 36; Y = ( ( y - y.min() ) / hy ).astype( int ); T = ( ( t + np.pi ) / ( 2 * np.pi ) * nt ).astype( int ) % nt; R = np.zeros( ( ny + 1, nt ) ); np.maximum.at( R, ( Y, T ), r )
	for _ in range( 40 ):
		if ( R > 0 ).all(): break
		Q = np.max( [ np.roll( R, 1, 1 ), np.roll( R, -1, 1 ) ], 0 ); R = np.where( R > 0, R, Q )
	y2, t2, r2 = co( g ); Y2 = np.floor( ( y2 - y.min() ) / hy ).astype( int ); T2 = ( ( t2 + np.pi ) / ( 2 * np.pi ) * nt ).astype( int ) % nt; inn = ( Y2 >= 0 ) & ( Y2 <= ny ) & ( r2 < R[ np.clip( Y2, 0, ny ), T2 ] ); f = np.where( inn, -d, d ); f = gaussian_filter( f.reshape( n ), .6 ).ravel(); return lo, h, n, f, np.full( len( f ), 255. ), 1
class Blob:
	def __init__( s ): s.b = bytearray(); s.names = []; s.bodies = []; s.pairs = []; s.cloth = []
	def body( s, name, bone, P, fld, free=0, m=.35, grav=0., at=(), pts=None, cap=90 ):
		c = ( P.min( 0 ) + P.max( 0 ) ) / 2; com = P.mean( 0 ); s.names.append( name ); s.bodies.append( dict( bone=bone, free=free, m=m, r2=max( .0012, ( ( P - com ) ** 2 ).sum( 1 ).mean() * .7 ), grav=grav, com=com, c=c, rad=float( np.linalg.norm( P - c, axis=1 ).max() ) + .001, at=list( at ), pts=thin( P, .012, cap ) if pts is None else pts, fld=fld ) ); return len( s.names ) - 1
	def pack( s, o ):
		lo, h, n, f, k, so = o[ 'fld' ]; b = bytearray( struct.pack( '<3i3f3f3ff', o[ 'bone' ], o[ 'free' ], so, o[ 'm' ], o[ 'r2' ], o[ 'grav' ], *o[ 'com' ], *o[ 'c' ], o[ 'rad' ] ) ) + struct.pack( '<i', len( o[ 'at' ] ) )
		for q in o[ 'at' ]: p, bn, al = q[ :3 ]; b += struct.pack( '<3fiff', *p, 1000 + s.names.index( bn ) if isinstance( bn, str ) else bn, al, q[ 3 ] if len( q ) > 3 else 0. )
		b += struct.pack( '<i', len( o[ 'pts' ] ) ) + o[ 'pts' ].astype( f4 ).tobytes() + struct.pack( '<3i3ff', *n, *lo, h ); d = np.clip( np.round( f * 400000 ), -32767, 32767 ).astype( np.int16 ).tobytes(); k = np.clip( k, 0, 255 ).astype( np.uint8 ).tobytes(); return bytes( b + d + b'\0' * ( -len( d ) % 4 ) + k + b'\0' * ( -len( k ) % 4 ) )
	def pair( s, a, b, g=.0022, f=3 ):
		if a in s.names and b in s.names: s.pairs.append( ( s.names.index( a ), s.names.index( b ), f, g ) )
	def add_cloth( s, X, w, r, pin, pal, nu, links, col, bind, tri, drag=1.6, self_=1 ):  # bind: ( ids nv x 4, weights nv x 4, offsets nv x 4 x 3 )
		b = bytearray( struct.pack( '<6if', len( X ), len( links ), len( col ), len( bind[ 0 ] ), len( tri ), self_, drag ) ); a = np.zeros( len( X ), [ ( 'p', f4, 3 ), ( 'w', f4 ), ( 'r', f4 ), ( 'b', np.int32 ), ( 'a', f4 ), ( 'n', np.int32, 4 ) ] ); a[ 'p' ], a[ 'w' ], a[ 'r' ], a[ 'b' ], a[ 'a' ], a[ 'n' ] = X, w, r, pin, pal, nu; b += a.tobytes(); a = np.zeros( len( links ), [ ( 'i', np.int32, 2 ), ( 'l', f4, 2 ) ] )
		if len( links ): L = np.array( links, float ); a[ 'i' ] = L[ :, :2 ]; a[ 'l' ] = L[ :, 2: ]
		b += a.tobytes() + np.array( [ s.names.index( c ) for c in col ], np.int32 ).tobytes(); a = np.zeros( len( bind[ 0 ] ), [ ( 'i', np.int32, 4 ), ( 'w', f4, 4 ), ( 'o', f4, 12 ) ] )
		if len( a ): a[ 'i' ], a[ 'w' ], a[ 'o' ] = bind[ 0 ], bind[ 1 ], np.asarray( bind[ 2 ] ).reshape( -1, 12 )
		b += a.tobytes() + np.asarray( tri, np.int32 ).tobytes(); s.cloth.append( bytes( b ) )
	def bytes( s, nb ): return struct.pack( '<5i', 0x434c4e47, nb, len( s.bodies ), len( s.pairs ), len( s.cloth ) ) + b''.join( s.pack( o ) for o in s.bodies ) + b''.join( struct.pack( '<3if', *p ) for p in s.pairs ) + b''.join( s.cloth )
class Sim:
	def __init__( s, blob, nb ): s.L = lib(); s.raw = np.frombuffer( blob, np.int32 ).copy(); s.h = s.L.cling_new( q_( s.raw ), len( s.raw ) ); s.nb = nb; assert s.h
	def step( s, M=None, W=None, dt=1 / 60., sub=6, wind=( 0, 0, 0 ), boxes=() ): M = np.tile( np.eye( 4 )[ :3 ], ( s.nb, 1, 1 ) ) if M is None else M; s.M = np.ascontiguousarray( M, f4 ).reshape( s.nb, 12 ).copy(); W = np.ascontiguousarray( np.eye( 4 )[ :3 ] if W is None else W, f4 ).copy(); w = np.array( wind, f4 ); b = np.ascontiguousarray( np.array( boxes, f4 ).reshape( -1, 15 ) ); s.L.cling_step( s.h, q_( s.M ), q_( W ), dt, sub, q_( w ), q_( b ), len( b ) )
	def bones( s ): o = s.M.copy(); s.L.cling_bones( s.h, q_( o ) ); return o.reshape( -1, 3, 4 )
	def nodes( s, c, n ): o = np.zeros( ( n, 3 ), f4 ); s.L.cling_nodes( s.h, c, q_( o ) ); return o
	def mesh( s, c ): n = s.L.cling_verts( s.h, c ); p, q = np.zeros( ( n, 3 ), f4 ), np.zeros( ( n, 3 ), f4 ); s.L.cling_mesh( s.h, c, q_( p ), q_( q ) ); return p, q
	def deep( s ): o = np.zeros( s.L.cling_pairs( s.h ), f4 ); s.L.cling_deep( s.h, q_( o ) ); return o
def grid_links( id_, X, st=2e-7, sh=2e-5, be=2e-3 ):  # id_: rows x cols
	o = []; n, m = id_.shape; add = lambda a, b, al: o.extend( ( i, j, np.linalg.norm( X[ i ] - X[ j ] ), al ) for i, j in zip( a.ravel(), b.ravel() ) ); add( id_[ :-1 ], id_[ 1: ], st ); add( id_[ :, :-1 ], id_[ :, 1: ], st ); add( id_[ :-1, :-1 ], id_[ 1:, 1: ], sh ); add( id_[ :-1, 1: ], id_[ 1:, :-1 ], sh ); add( id_[ :-2 ], id_[ 2: ], be ); add( id_[ :, :-2 ], id_[ :, 2: ], be ); return o
def grid_nu( id_ ): n, m = id_.shape; r = np.arange( n ); c = np.arange( m ); return np.stack( [ id_[ :, np.maximum( c - 1, 0 ) ], id_[ :, np.minimum( c + 1, m - 1 ) ], id_[ np.maximum( r - 1, 0 ) ], id_[ np.minimum( r + 1, n - 1 ) ] ], -1 ).reshape( -1, 4 )
def frames( X, nu ): a = norm( X[ nu[ :, 1 ] ] - X[ nu[ :, 0 ] ] ); b = X[ nu[ :, 3 ] ] - X[ nu[ :, 2 ] ]; n = norm( np.cross( a, b ) ); return np.stack( [ a, np.cross( n, a ), n ], 2 )
def bind( id_, X, nu, P, u, v ):  # u: across 0..1, v: along 0..1 of every fine point
	n, m = id_.shape; R = frames( X, nu ); a = np.clip( u, 0, 1 ) * ( m - 1 ); b = np.clip( v, 0, 1 ) * ( n - 1 ); i = np.minimum( a.astype( int ), m - 2 ); j = np.minimum( b.astype( int ), n - 2 ); a -= i; b -= j; I = np.stack( [ id_[ j, i ], id_[ j, i + 1 ], id_[ j + 1, i ], id_[ j + 1, i + 1 ] ], 1 ); W = np.stack( [ ( 1 - a ) * ( 1 - b ), a * ( 1 - b ), ( 1 - a ) * b, a * b ], 1 ); O = np.einsum( 'nkji,nkj->nki', R[ I ], P[ :, None ] - X[ I ] ); return I, W, O
# ------------------------------------------------------------------------------------------------ the knight
SHELL = [ 'lp0', 'lp1', 'lp2', 'lp3', 'lp4', 'lp5', 'rq0', 'rq1', 'rq2', 'rq3', 'lbes', 'rbes', 'lelb', 'relb', 'lel0', 'rel0', 'lel1', 'rel1', 'lem0', 'rem0', 'lem1', 'rem1', 'neck0', 'neck1', 'neck2', 'neck3', 'nape0', 'nape1', 'fauld0', 'fauld1', 'fauld2', 'fauld3', 'lts0', 'lts1', 'lts2', 'lts3', 'rts0', 'rts1', 'rts2', 'rts3', 'lkn0', 'rkn0', 'lknee', 'rknee' ]
LOOSE = { 'lp0': .55, 'lp1': .3, 'lp2': .3, 'lp3': .3, 'lp4': .3, 'lp5': .3, 'rq0': .3, 'rq1': .25, 'rq2': .25, 'rq3': .25, 'lbes': .15, 'rbes': .15, 'lelb': .4, 'relb': .4, **{ a + f'ts{ i }': .3 for a in 'lr' for i in range( 4 ) } }
def rig( B, X, J, idx ):  # the leathers. A harness hangs together like this: the shoulder on a strap from the collar, every lame on the one above it by three leathers with some play, the last one strapped round the arm; the elbow laced to the sleeve above and below
	at = { b: [] for b in X }; end = lambda P, d, u=0., wd=(): P[ np.argsort( -( P @ np.asarray( d, float ) ) ) ][ int( u * ( len( P ) - 1 ) ) ]
	def rim( P, d, q ):  # places along the edge that looks towards d, at parts q of its length
		h = P @ d; E = P[ h > np.quantile( h, .93 ) ]; w, V = np.linalg.eigh( np.cov( ( E - E.mean( 0 ) ).T ) ); t = ( E - E.mean( 0 ) ) @ V[ :, 2 ]; t = t if V[ 2, 2 ] > 0 else -t; return [ E[ np.abs( t - np.quantile( t, x ) ).argmin() ] for x in q ]
	for a, big, n in ( ( 'l', 'lp', 6 ), ( 'r', 'rq', 4 ) ):
		sh, el, wr = ( np.asarray( J[ a + x ], float ) for x in ( 'arm', 'fore', 'hand' ) ); d = norm( el - sh ); sg = np.sign( sh[ 0 ] ); up = norm( np.array( ( -sg * .8, .6, 0 ) ) ); arm, fore, ch = idx( a + 'arm' ), idx( a + 'fore' ), idx( 'chest' ); L = [ big + str( i ) for i in range( n ) if big + str( i ) in X ]
		for i, b in enumerate( L ):
			P = X[ b ]
			if i: at[ b ] += [ ( p, L[ i - 1 ], 4e-4, .016 ) for p in rim( P, -d, ( .06, .5, .94 ) ) ]
			at[ b ] += [ ( p, idx( b ), 4e-4 if i == 0 else 8e-4, .003 ) for e in ( d, -d ) for p in rim( P, e, ( .08, .92 ) ) ]
		b = a + 'bes'
		if b in X: P = X[ b ]; at[ b ] += [ ( p, L[ 0 ], 3e-4, .016 ) for p in rim( P, np.array( ( 0, 1., 0 ) ), ( .1, .9 ) ) ] + [ ( P.mean( 0 ), idx( b ), 6e-2, .022 ) ]
		b = a + 'elb'
		if b in X: P = X[ b ]; d2 = norm( wr - el ); at[ b ] += [ ( p, fore, 2e-4, .006 ) for p in rim( P, d2, ( .05, .5, .95 ) ) ][ :0 ] + [ ( p, idx( b ), 4e-4, .002 ) for e in ( d2, -d2 ) for p in rim( P, e, ( .08, .92 ) ) ]
		T = [ a + f'ts{ i }' for i in range( 4 ) if a + f'ts{ i }' in X ]; up, dn = np.array( ( 0, 1., 0 ) ), np.array( ( 0, -1., 0 ) )
		for i, b in enumerate( T ):
			P = X[ b ]; o = 'fauld3' if i == 0 else T[ i - 1 ]; at[ b ] += [ ( p, idx( o ) if i == 0 else o, 8e-5, .002 if i == 0 else .005 ) for p in rim( P, up, ( .08, .92 ) ) ] + [ ( P[ P[ :, 1 ].argmin() ], idx( b ), 2e-2, .015 ) ]
	for b, v in at.items(): o = B.bodies[ B.names.index( b ) ]; o[ 'at' ] = v; o[ 'grav' ] = .9
def dressed( m, s, under, idx, nb, say=print ):  # parts of the finished suit -> Blob with every hard thing
	B = Blob(); by = {}
	for p in s.parts: by.setdefault( p[ 'bone' ], [] ).append( p )
	uq, un, uf, uw = under; main = uw.argmax( 1 ); nm = list( m.names ); J = m.J
	def shellpts( ps ):
		X, Y = [], []
		for p in ps:
			if p.get( 'face' ) is None: continue
			k = p[ 'face' ]; F = p[ 'F' ][ ( p[ 'F' ] < k ).all( 1 ) ]; a, b = dense( p[ 'P' ][ :k ], F, p[ 'N' ][ :k ], .003 ); X.append( a ); Y.append( b )
		return np.concatenate( X ), np.concatenate( Y )
	def kg( ps ): return sum( ( np.linalg.norm( np.cross( p[ 'P' ][ F[ :, 1 ] ] - p[ 'P' ][ F[ :, 0 ] ], p[ 'P' ][ F[ :, 2 ] ] - p[ 'P' ][ F[ :, 0 ] ] ), axis=1 ).sum() / 2 ) for p in ps if p.get( 'face' ) for F in [ p[ 'F' ][ ( p[ 'F' ] < p[ 'face' ] ).all( 1 ) ] ] ) * .0018 * 7850 + .05   # steel of 1.8 mm, and its leathers
	for b in SHELL:
		if b not in by: continue
		P, N = shellpts( by[ b ] ); f = shell( P, N, m=.05, back=.048 ) if b[ 1:3 ] == 'ts' else shell( P, N ); at = ()
		if b in LOOSE:  # leathers: at the four corners of the plate
			c = P.mean( 0 ); e = P - c; w, V = np.linalg.eigh( e.T @ e ); q = e @ V[ :, 1: ]; ex = [ P[ np.argmax( q @ np.array( d ) ) ] for d in ( ( 1, 1 ), ( 1, -1 ), ( -1, 1 ), ( -1, -1 ) ) ]
			if b[ 1: ] == 'tas': top = P[ :, 1 ].max(); T_ = P[ P[ :, 1 ] > top - .015 ]; ex = [ T_[ T_[ :, 0 ].argmin() ], T_[ T_[ :, 0 ].argmax() ] ] * 2
			at = [ ( p, idx( b ), 2.5e-4 if b[ 1: ] != 'tas' else 5e-5 ) for p in ex ]
			if b[ 1: ] == 'tas': at.append( ( P[ P[ :, 1 ].argmin() ], idx( b ), 4e-3 ) )
		B.body( b, idx( b ), P, f, int( b in LOOSE ), kg( by[ b ] ), .25 if b in LOOSE else 0., at, cap=110 )
	U = lambda *n: uq[ np.isin( main, [ nm.index( x ) for x in n ] ) ]
	def hard( name, bones, bone, c, ax, un_=(), h=.0075, sph=False, cap=140, skip=(), keep=None ):
		X = [ dense( p[ 'P' ], p[ 'F' ], p[ 'N' ], .004 )[ 0 ] for b in bones for p in by.get( b, [] ) if not p[ 'name' ].startswith( ( 'scarf', 'sc0', 'sc1', 'coat', 'plume', 'haute', 'nvg', 'be', 'spur', 'rowel', 'neck', 'pouch', 'flap', 'mag' ) + skip ) and p[ 'P' ].size ] + ( [ U( *un_ ) ] if un_ else [] ); X = np.concatenate( X ); X = X[ keep( X ) ] if keep else X; B.body( name, idx( bone ), X, solid( X, np.asarray( c, float ), ax, h, sph=sph ), cap=cap )
	hard( 'trunk', ( 'chest', ), 'chest', ( 0, J[ 'chest' ][ 1 ], -.012 ), ( 0, 1, 0 ), ( 'chest', 'waist' ) ); hard( 'hips', ( 'pelvis', 'fauld1', 'fauld2' ), 'pelvis', ( 0, J[ 'pelvis' ][ 1 ], -.012 ), ( 0, 1, 0 ), ( 'pelvis', ), skip=( 'belt', 'bbuckle', 'bpin' ) )
	hard( 'skull', ( 'head', ), 'head', J[ 'head' ] + ( 0, .10, .0 ), ( 0, 1, 0 ), sph=True )
	for a in 'lr':
		j = lambda n: J[ a + n ]
		def span( p, q, lo, hi ): d = norm( q - p ); L = np.linalg.norm( q - p ); return lambda X: ( ( X - p ) @ d > lo ) & ( ( X - p ) @ d < L + hi )
		hard( a + 'upper', ( a + 'arm', ), a + 'arm', j( 'arm' ), j( 'fore' ) - j( 'arm' ), ( a + 'arm', ), keep=span( j( 'arm' ), j( 'fore' ), .0, -.030 ) ); hard( a + 'lower', ( a + 'fore', ), a + 'fore', j( 'fore' ), j( 'hand' ) - j( 'fore' ), ( a + 'fore', ), keep=span( j( 'fore' ), j( 'hand' ), .030, .0 ) ); hard( a + 'palm', ( a + 'hand', a + 'wrist' ), a + 'hand', j( 'hand' ), j( 'hand' ) - j( 'fore' ), h=.006 ); hard( a + 'leg', ( a + 'thigh', ), a + 'thigh', j( 'thigh' ), j( 'shank' ) - j( 'thigh' ), ( a + 'thigh', ) ); hard( a + 'shin', ( a + 'shank', ), a + 'shank', j( 'shank' ), j( 'foot' ) - j( 'shank' ), ( a + 'shank', ) )
	def hang( name, bone, at, m_, grav, ax, sk=() ): X = np.concatenate( [ dense( p[ 'P' ], p[ 'F' ], p[ 'N' ], .004 )[ 0 ] for p in by[ bone ] if p[ 'name' ] not in sk ] ); c = X.mean( 0 ); B.body( name, idx( bone ), X, solid( X, c, ax, .005, .02 ), 1, m_, grav, at, cap=110 )
	s.kg = { b: round( float( kg( by[ b ] ) ), 2 ) for b in LOOSE if b in by }; say( 'kilograms', s.kg )
	for i in range( 4 ):
		if f'po{ i }' in by: X = np.concatenate( [ p[ 'P' ] for p in by[ f'po{ i }' ] ] ); c = X.mean( 0 ); t = X[ X[ :, 1 ] > X[ :, 1 ].max() - .02 ]; e = norm( np.cross( ( 0, 1., 0 ), c * ( 1, 0, 1 ) ) ); q = t @ e; hang( f'po{ i }', f'po{ i }', [ ( t[ q.argmin() ], idx( 'fauld2' ), 1e-4, .010 ), ( t[ q.argmax() ], idx( 'fauld2' ), 1e-4, .010 ), ( X[ X[ :, 1 ].argmin() ], idx( 'fauld2' ), 4e-2, .012 ) ], .62, .9, ( 0, 1, 0 ) )
	ch = [ c for c in s.chains if c[ 'name' ] == 'bld' ][ 0 ][ 'p' ]; p0, p1 = np.array( ch[ 0 ] ), np.array( ch[ 1 ] ); d = norm( p1 - p0 ); hang( 'sword', 'bld0', [ ( p0 + d * .035, idx( 'pelvis' ), 4e-5 ), ( p0 + d * .25, idx( 'pelvis' ), 1.5e-3 ), ( p0 - d * .15, idx( 'pelvis' ), 2e-2 ) ], 1.5, 1., d )
	rig( B, { b: shellpts( by[ b ] )[ 0 ] for b in LOOSE if b in by }, J, idx )
	import gun; from clasp import Field
	for j, w in enumerate( ( 'rifle', 'pistol' ) ):
		g = getattr( gun, w )(); O = [ q for q in g.k.out if q[ 'dyn' ] not in ( 'shell', 'round', 'lens' ) and q[ 'mat' ] not in ( 'lens', 'scope' ) ]; tr = np.concatenate( [ q[ 'P' ][ q[ 'F' ] ] for q in O ] ).astype( float ); X = np.concatenate( [ dense( q[ 'P' ].astype( float ), q[ 'F' ], q[ 'N' ].astype( float ), .003 )[ 0 ] for q in O ] ); f = Field( tr, X, X.min( 0 ) - .024, X.max( 0 ) + .024, .004, True ); B.body( w, nb + j, X, ( f.lo, f.h, f.n, f.d.ravel(), np.full( f.d.size, 255. ), 1 ), cap=160 )
	return B, by, shellpts
def pairs( B ):
	L = [ f'lp{ i }' for i in range( 6 ) ]; R = [ f'rq{ i }' for i in range( 4 ) ]; P = B.pair
	for l, a in ( ( L, 'l' ), ( R, 'r' ) ):
		for i in range( len( l ) ):
			for j in ( i + 1, i + 2 ):
				if j < len( l ): P( l[ i ], l[ j ], .0014 )
			P( l[ i ], a + 'upper' ); P( l[ i ], 'trunk' ); P( l[ i ], a + 'bes', .002, 1 )
			for o in ( 'lpalm', 'rpalm', 'llower', 'rlower', 'skull', 'rifle', 'pistol' ):
				if o != a + 'lower': P( l[ i ], o, .002, 1 )
			P( a + 'elb', l[ i ], .002, 0 )
		P( a + 'bes', 'trunk', .002 ); P( a + 'bes', a + 'upper', .002 ); P( a + 'elb', a + 'upper' ); P( a + 'elb', a + 'lower' ); P( a + 'elb', a + 'el0', .0012 ); P( a + 'elb', a + 'el1', .0012 ); P( a + 'elb', 'trunk', .003, 1 ); P( a + 'elb', 'hips', .003, 1 )
		T = [ a + f'ts{ i }' for i in range( 4 ) ]
		for i, t in enumerate( T ):
			if i < 2: P( t, 'fauld3' ); P( t, 'fauld2' )
			P( t, 'hips', .002, 1 ); P( t, a + 'leg', .003, 1 ); P( t, a + 'knee', .003, 1 )
			if i: P( T[ i - 1 ], t, .0012 )
			for q in range( 4 ): P( f'po{ q }', t, .001, 3 )
			P( 'sword', t, .002, 1 )
		P( 'sword', a + 'leg', .004, 1 ); P( 'sword', a + 'shin', .004, 1 ); P( 'sword', a + 'palm', .003, 1 ); P( 'sword', a + 'lower', .003, 1 )
	for i in range( 4 ): P( f'po{ i }', 'hips', .001, 1 ); P( f'po{ i }', 'trunk', .002, 1 ); P( 'sword', f'po{ i }', .003, 1 ); P( f'po{ i }', 'lleg', .002, 1 ); P( f'po{ i }', 'rleg', .002, 1 ); [ P( f'po{ i }', f'po{ j }', .001, 1 ) for j in range( i ) ]
	P( 'sword', 'hips', .003, 1 ); P( 'sword', 'trunk', .003, 1 )

def cage( X, cols, rows ):  # a plain ribbon through a crumpled strip ; X rows x cols x 3
	n, m = X.shape[ :2 ]; C = gaussian_filter( X.mean( 1 ), ( 2.5, 0 ) ); t = norm( np.gradient( C, axis=0 ) ); b = np.zeros( ( n, 3 ) ); h = np.zeros( n ); last = None
	for i in range( n ):
		e = X[ max( 0, i - 2 ):i + 3 ].reshape( -1, 3 ); e = e - e.mean( 0 ); e = e - np.outer( e @ t[ i ], t[ i ] ); w, V = np.linalg.eigh( e.T @ e / len( e ) ); a = V[ :, 2 ]; a = -a if last is not None and a @ last < 0 else a
		if last is not None and w[ 1 ] > .55 * w[ 2 ]: a = last - t[ i ] * ( last @ t[ i ] ); a = a / np.linalg.norm( a )
		b[ i ] = last = a; h[ i ] = np.sqrt( w[ 2 ] ) * 1.55
	b = norm( gaussian_filter( b, ( 4, 0 ) ) ); b = norm( b - t * ( b * t ).sum( 1, keepdims=True ) ); h = gaussian_filter( h, 4 ); r = np.linspace( 0, n - 1, rows ); g = lambda A: np.stack( [ np.interp( r, np.arange( n ), A[ :, i ] ) for i in range( A.shape[ 1 ] ) ], 1 ); Cc, bb = g( C ), norm( g( b ) ); hh = np.interp( r, np.arange( n ), h ); q = np.linspace( -1, 1, cols ); N = Cc[ :, None ] + bb[ :, None ] * ( hh[ :, None ] * q[ None ] )[ ..., None ]
	u = ( ( X - C[ :, None ] ) * b[ :, None ] ).sum( 2 ) / h[ :, None ] / 2 + .5; v = np.repeat( ( np.arange( n ) / ( n - 1. ) )[ :, None ], m, 1 ); return N, u, v, ( C, b, norm( np.cross( t, b ) ), h )
def sheath( X, fr, M=30, thin=.0035 ):  # the crumpled strip seen as one cloth: the outermost folds of both its sides, closed at the edges. Nothing inside can come through
	C, b, nn, h = fr; n = len( X ); e = X - C[ :, None ]; a, w = ( e * b[ :, None ] ).sum( 2 ), ( e * nn[ :, None ] ).sum( 2 ); lo, hi = gaussian_filter( a.min( 1 ), 1.5 ), gaussian_filter( a.max( 1 ), 1.5 ); up, dn = np.full( ( n, M ), np.nan ), np.full( ( n, M ), np.nan ); q = np.linspace( 0, X.shape[ 1 ] - 1, 600 ); g = np.arange( M )
	for i in range( n ):
		A, V = np.interp( q, np.arange( X.shape[ 1 ] ), a[ i ] ), np.interp( q, np.arange( X.shape[ 1 ] ), w[ i ] ); k = np.clip( np.round( ( A - lo[ i ] ) / ( hi[ i ] - lo[ i ] ) * ( M - 1 ) ).astype( int ), 0, M - 1 ); x, y = np.full( M, -9. ), np.full( M, 9. ); np.maximum.at( x, k, V ); np.minimum.at( y, k, V ); ok = x > -8; up[ i ], dn[ i ] = np.interp( g, g[ ok ], x[ ok ] ), np.interp( g, g[ ok ], y[ ok ] )
	up, dn = gaussian_filter( up, ( 1.1, .8 ) ), gaussian_filter( dn, ( 1.1, .8 ) ); mid, th = ( up + dn ) / 2, np.clip( ( up - dn ) / 2, thin / 2, .022 ); s = np.linspace( -1, 1, M ); ed = np.sqrt( np.clip( 1 - np.abs( s ) ** 9, 0, 1 ) ); th = th * ed; a_ = lo[ :, None ] + ( hi - lo )[ :, None ] * ( s * .5 + .5 ); P = lambda w: C[ :, None ] + b[ :, None ] * a_[ ..., None ] + nn[ :, None ] * w[ ..., None ]
	R = np.concatenate( [ P( mid + th ), P( mid - th )[ :, -2:0:-1 ] ], 1 ); u = np.concatenate( [ a_, a_[ :, -2:0:-1 ] ], 1 ) / h[ :, None ] / 2 + .5; m = R.shape[ 1 ]; i = np.arange( n * m ).reshape( n, m ); j = np.roll( i, -1, 1 ); A, B, D, E = i[ :-1 ].ravel(), j[ :-1 ].ravel(), i[ 1: ].ravel(), j[ 1: ].ravel(); return R, u, np.concatenate( [ np.stack( [ A, B, E ], 1 ), np.stack( [ A, E, D ], 1 ) ] ), P( mid )
def gridF( n, m ): g = np.arange( n * m ).reshape( n, m ); a, b, d, e = ( x.ravel() for x in ( g[ :-1, :-1 ], g[ :-1, 1: ], g[ 1:, :-1 ], g[ 1:, 1: ] ) ); return np.concatenate( [ np.stack( [ a, b, e ], 1 ), np.stack( [ a, e, d ], 1 ) ] )
def cloths( m, s, B, idx ):  # -> meshes for the engine, and what the solver moves of them
	from knight import RED, rope; k = m.S; nk = m.J[ 'neck' ]; out = []; z = np.load( HERE + '/scarf.npz' ); X = z[ 'X' ].astype( float ); n, c = X.shape[ :2 ]; dl, dw = float( z[ 'dl' ] ), float( z[ 'dw' ] )
	N, u, v, fr = cage( X, 5, 72 ); X0 = X; X, u, FS, mid_ = sheath( X, fr ); c = X.shape[ 1 ]; v = np.repeat( v[ :, :1 ], c, 1 ); id_ = np.arange( N.shape[ 0 ] * 5 ).reshape( -1, 5 ); Y = N.reshape( -1, 3 ); nu = grid_nu( id_ ); y = Y[ :, 1 ].reshape( -1, 5 ).mean( 1 ); collar = y > nk[ 1 ] - .045 * k; L = grid_links( id_, Y, 1e-6, 8e-4, 3e-2 ); done = { ( a, b ) for a, b, *_ in L }; T_ = cKDTree( Y ); row = np.arange( len( Y ) ) // 5
	for a, b in T_.query_pairs( .055 ):
		if abs( row[ a ] - row[ b ] ) > 3 and collar[ row[ a ] ] and collar[ row[ b ] ]: L.append( ( a, b, np.linalg.norm( Y[ a ] - Y[ b ] ), 1.5e-2 ) )
	ends = [ np.where( collar )[ 0 ].min(), np.where( collar )[ 0 ].max() ]; pal = np.where( collar, .12, 0. ); pal[ [ ends[ 0 ], ends[ 0 ] + 1, ends[ 1 ], ends[ 1 ] - 1 ] ] = 2e-4
	for e, g in ( ( ends[ 0 ], range( 0, ends[ 0 ] ) ), ( ends[ 1 ], range( ends[ 1 ] + 1, len( N ) ) ) ):  # the hanging ends cannot get longer than they are
		for i in g:
			if i % 2 == 0:
				for j in ( 0, 2, 4 ): r_ = np.linalg.norm( np.diff( N[ min( i, e ):max( i, e ) + 1, j ], axis=0 ), axis=1 ).sum(); L.append( ( id_[ i, j ], id_[ e, j ], r_ * 1.01, -1. ) )
	P = X.reshape( -1, 3 ); F = FS; per = np.concatenate( [ np.zeros( ( n, 1 ) ), np.cumsum( np.linalg.norm( np.diff( X, axis=1 ), axis=2 ), 1 ) ], 1 ); per = np.minimum( per, per[ :, -1: ] + .02 - per ); uv = np.stack( [ per, np.repeat( ( np.arange( n ) * dl )[ :, None ], c, 1 ) ], -1 ).reshape( -1, 2 ); r = np.random.default_rng( 9 ); tone = np.asarray( RED ) * ( 1 + .12 * gaussian_filter( r.normal( size=( n, c ) ), 3 ).ravel() / .1 * .3 )[ :, None ]; Pp, Uu, Ff, Vv, Cc, Uv = [ P ], [ u.ravel() ], [ F ], [ v.ravel() ], [ tone ], [ uv ]; q = len( P )
	for i, dr in ( ( 0, -1 ), ( n - 1, 1 ) ):  # its fringe
		for x in np.linspace( 0, mid_.shape[ 1 ] - 1.001, 74 ):
			j = int( x ); f = x - j; p0 = mid_[ i, j ] * ( 1 - f ) + mid_[ i, j + 1 ] * f; d = norm( mid_[ i ] - mid_[ i - 3 * dr ] )[ j ]; pt = p0 + np.linspace( 0, 1, 5 )[ :, None ] * ( d * r.uniform( .026, .038 ) + r.normal( size=3 ) * .004 ); a, uu, g = rope( pt, np.linspace( .0014, .0009, 5 ), 4 ); Pp.append( a ); Ff.append( g + q ); q += len( a ); Uu.append( np.full( len( a ), u[ i, j ] ) ); Vv.append( np.full( len( a ), v[ i, j ] ) ); Cc.append( np.repeat( np.asarray( RED )[ None ] * r.uniform( .7, 1.1 ), len( a ), 0 ) ); Uv.append( uu )
	P, F, u_, v_, C_, U_ = np.concatenate( Pp ), np.concatenate( Ff ), np.concatenate( Uu ), np.concatenate( Vv ), np.concatenate( Cc ), np.concatenate( Uv ); bd = bind( id_, Y, nu, P, u_, v_ ); m_ = .30 / len( Y ); col = [ x for x in ( 'trunk', 'skull', 'hips', 'lupper', 'rupper', 'llower', 'rlower', 'lpalm', 'rpalm', 'rifle', 'pistol', 'sword', 'neck0', 'neck1', 'neck2', 'nape0', 'nape1', 'lp0', 'lp1', 'lp2', 'lp3', 'lp4', 'rq0', 'rq1', 'rq2', 'lelb', 'relb' ) if x in B.names ]
	B.add_cloth( Y, np.full( len( Y ), 1 / m_ ), np.full( len( Y ), .014 ), idx( 'chest' ), np.repeat( pal, 5 ), nu, L, col, bd, F, 2.0, 1 ); out.append( dict( name='scarf', mat='linen', P=P, F=F, U=U_, C=C_, nodes=len( Y ) ) )
	# the skirt of the coat, four panels
	Y, Nn, Ll, nus, w, pal, Pp, Ff, Uu, Cc, bi = [], 0, [], [], [], [], [], [], [], [], []; nv = 0; R_, C_n = 9, 6
	for X, uv, tone in s.panels:
		X, uv, tone = X[ ::2, ::2 ], uv[ ::2, ::2 ], tone[ ::2, ::2 ]; n, c = X.shape[ :2 ]; Xs = np.stack( [ gaussian_filter( X[ ..., i ], ( 1.5, 5 ), mode='nearest' ) for i in range( 3 ) ], -1 ); ri = np.linspace( 0, n - 1, R_ ).round().astype( int ); ci = np.linspace( 0, c - 1, C_n ).round().astype( int ); q = Xs[ ri ][ :, ci ].reshape( -1, 3 ); id_ = np.arange( R_ * C_n ).reshape( R_, C_n ); nu = grid_nu( id_ ); l = grid_links( id_, q, 1e-6, 5e-4, 2e-2 ); Ll += [ ( a + Nn, b + Nn, g, e ) for a, b, g, e in l ]; w_ = np.full( ( R_, C_n ), R_ * C_n * 4 / 1.3 ); w_[ 0 ] = 0; w.append( w_.ravel() ); p_ = np.zeros( ( R_, C_n ) ); p_[ 1 ] = 5e-3; pal.append( p_.ravel() ); u, v = np.meshgrid( np.linspace( 0, 1, c ), np.linspace( 0, 1, n ) ); ib, wb, ob = bind( id_, q, nu, X.reshape( -1, 3 ), u.ravel(), v.ravel() ); bi.append( ( ib + Nn, wb, ob ) ); nus.append( nu + Nn ); Y.append( q ); Nn += len( q ); Pp.append( X.reshape( -1, 3 ) ); Ff.append( gridF( n, c ) + nv ); nv += n * c; Uu.append( uv.reshape( -1, 2 ) ); Cc.append( tone.reshape( -1, 3 ) )
	Y = np.concatenate( Y ); P, F = np.concatenate( Pp ), np.concatenate( Ff ); col = [ x for x in ( 'hips', 'lleg', 'rleg', 'lshin', 'rshin', 'lknee', 'rknee', 'sword', 'lpalm', 'rpalm', 'lts0', 'lts1', 'lts2', 'lts3', 'rts0', 'rts1', 'rts2', 'rts3' ) if x in B.names ]
	B.add_cloth( Y, np.concatenate( w ), np.full( len( Y ), .013 ), idx( 'pelvis' ), np.concatenate( pal ), np.concatenate( nus ), Ll, col, tuple( np.concatenate( [ b[ i ] for b in bi ] ) for i in range( 3 ) ), F, 2.2, 1 ); out.append( dict( name='coat', mat='cordura', P=P, F=F, U=np.concatenate( Uu ), C=np.concatenate( Cc ), nodes=len( Y ) ) ); return out
