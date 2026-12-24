# grip.py : hands closed round weapons. Every finger bends joint by joint until it touches the real surface ( as a hand does ) -> game/folk/<weapon>.json 'grips'     python3 grip.py rifle|pistol [look]
from live import *
from limbs import POSE
from scipy.spatial import cKDTree
DEG = np.pi / 180
class Hand:
	def __init__( s, e ):  # e: +1 left, -1 right
		s.e = e; s.m = Man( 1.84, 'm', 1.04, 77 ); s.k = s.m.S / 1000; _, _, _, c = hand( 'half', 'm', 4., .06 ); s.jo, sg_ = joints( s.m, c ); co = [ np.array( x[ 4:12 ], float ) for x in c.q if x[ 0 ] == 1 ]; s.palm = co[ 2:6 ]; s.seg = sg_; s.rest = np.array( POSE[ 'half' ], float )[ :, :3 ].ravel(); s.lim = np.array( ( 88, 100, 70 ) * 4 + ( 40, 55, 70 ), float )
		s.J = s.m.J[ 'lhand' ]; a = rad( APOSE ); s.B3 = np.stack( [ np.array( ( -np.cos( a ), -np.sin( a ), 0 ) ), np.array( ( np.sin( a ), -np.cos( a ), 0 ) ), ( 0, 0, 1. ) ], 0 )
	def base( s, f, p ): f = norm( np.asarray( f, float ) ); p = norm( np.asarray( p, float ) - f * ( np.asarray( p, float ) @ f ) ); return np.stack( [ p, f, np.cross( p, f ) * s.e ], 0 )  # rows: palm, fingers, thumb
	def chain( s, flex, spread ):  # per joint a 4 x 4 in the hand's own measure ( millimetres, left hand )
		o = []
		for i in range( 5 ):
			A = np.eye( 4 )
			for j in range( 3 ):
				x = s.seg[ i * 3 + j ]; ax = s.B3 @ np.array( s.jo[ i ][ j ][ 'ax' ] ); d = flex[ i * 3 + j ] - s.rest[ i * 3 + j ]; R_ = Ro.from_rotvec( ax * d * DEG ).as_matrix()
				if j == 0 and spread[ i ]: R_ = Ro.from_rotvec( np.array( ( 1., 0, 0 ) ) * spread[ i ] * DEG ).as_matrix() @ R_
				m = np.eye( 4 ); m[ :3, :3 ] = R_; m[ :3, 3 ] = x[ :3 ] - R_ @ x[ :3 ]; A = A @ m; o.append( A.copy() )
		return o
	def caps( s, W, B, ch, n=7 ):  # points and radii along every bone, in the weapon's space ; finger ones by bone
		t = np.linspace( 0, 1, n )[ :, None ]; P, r = [], []
		for i, x in enumerate( s.seg ): q = x[ :3 ] * ( 1 - t ) + x[ 3:6 ] * t; q = q @ ch[ i ][ :3, :3 ].T + ch[ i ][ :3, 3 ]; P.append( W + ( q * s.k ) @ B ); r.append( ( ( x[ 6 ] * ( 1 - t ) + x[ 7 ] * t )[ :, 0 ] + .9 ) * s.k )
		return P, r
	def flat( s, W, B ): t = np.linspace( .1, 1, 9 )[ :, None ]; return np.concatenate( [ W + ( ( x[ :3 ] * ( 1 - t ) + x[ 3:6 ] * t ) * s.k ) @ B for x in s.palm ] ), np.concatenate( [ ( ( x[ 6 ] * ( 1 - t ) + x[ 7 ] * t )[ :, 0 ] + .9 ) * s.k for x in s.palm ] )
class Skin:
	def __init__( s, tris, n=260000 ):
		a, b, c = tris[ :, 0 ], tris[ :, 1 ], tris[ :, 2 ]; N = np.cross( b - a, c - a ); A = np.linalg.norm( N, axis=1 ); r = np.random.default_rng( 1 ); i = r.choice( len( A ), n, p=A / A.sum() ); u, v = r.random( n ), r.random( n ); q = u + v > 1; u[ q ], v[ q ] = 1 - u[ q ], 1 - v[ q ]; s.P = a[ i ] + ( b - a )[ i ] * u[ :, None ] + ( c - a )[ i ] * v[ :, None ]; s.N = N[ i ] / A[ i, None ]; s.t = cKDTree( s.P )
	def gap( s, P, r ):  # how far a ball is from touching ( metres, below zero: inside )
		d, j = s.t.query( P, k=5 ); in_ = ( ( P[ :, None ] - s.P[ j ] ) * s.N[ j ] ).sum( -1 ).mean( 1 ) < 0; return np.where( in_ & ( d[ :, 0 ] < .02 ), -d[ :, 0 ], d[ :, 0 ] ) - r
def close( h, sk, W, B, fingers=range( 5 ), start=None, spread=( 0, 0, 0, 0, 0 ), press=.0008, lim=None, rate=( 1., 1.15, .75 ) ):  # bends until it touches
	fx = np.array( start if start is not None else [ 4, 6, 3 ] * 4 + [ 6, 4, 2 ], float ); L = h.lim if lim is None else lim
	for i in fingers:
		stop = 0
		for it in range( 140 ):
			for j in range( stop, 3 ): fx[ i * 3 + j ] = min( fx[ i * 3 + j ] + rate[ j ], L[ i * 3 + j ] )
			P, r = h.caps( W, B, h.chain( fx, spread ) )
			for j in range( 2, stop - 1, -1 ):
				g = sk.gap( P[ i * 3 + j ], r[ i * 3 + j ] )[ 1: ].min()
				if g < -press: stop = j + 1; break
			if stop == 3: break
	return fx
def settle( h, sk, W, B, way, far=.05, press=.0010 ):  # the palm comes along `way` until it lies on
	way = norm( np.asarray( way, float ) ); W = np.asarray( W, float ) - way * far; 
	for _ in range( int( far * 3 / .0005 ) ):
		P, r = h.flat( W, B )
		if sk.gap( P, r ).min() < -press: break
		W = W + way * .0005
	return W
def on_trigger( h, sk, W, B, fx, at, spread ):  # the first finger's last joint on the trigger blade
	best = None; s0 = list( spread )
	for a in range( 0, 60, 4 ):
		for b in range( 0, 80, 5 ):
			for c_ in ( .45, .75 ):
				for sp in ( -6, 0, 6, 11, 16 ):
					q = fx.copy(); q[ :3 ] = a, b, b * c_; s1 = s0.copy(); s1[ 0 ] = sp; P, r = h.caps( W, B, h.chain( q, s1 ) ); d = np.linalg.norm( P[ 2 ][ 3:6 ] - at, axis=1 ).min(); g = min( sk.gap( P[ j ], r[ j ] ).min() for j in ( 0, 1 ) ); e = abs( d - r[ 2 ][ 4 ] ) + max( 0, -g - .001 ) * 3
					if best is None or e < best[ 0 ]: best = ( e, q[ :3 ].copy(), sp )
	return best
def hang( h, B, q, at ): return np.asarray( at, float ) - ( np.asarray( q, float ) * h.k ) @ B  # the wrist, when the spot q of the hand lies at a place
def rifle_grips( sk, tr ):
	R_, L_ = Hand( -1 ), Hand( 1 ); o = {}; a = rad( 20 )
	def put( n, h, W, B, fx, sp=( 0, ) * 5 ): o[ n ] = dict( W=fl( W ), f=fl( B[ 1 ] ), p=fl( B[ 0 ] ), flex=fl( fx ), spread=fl( sp ) )
	f = norm( np.array( ( -.34, -.40, .85 ) ) ); B = R_.base( f, ( .92, 0, .37 ) ); W = hang( R_, B, ( 9, 64, 34 ), ( -.004, -.0385, -.0665 ) ); W = settle( R_, sk, W, B, ( .75, 0, .66 ), .012 ); fx = close( R_, sk, W, B, start=[ 4, 6, 3 ] * 4 + [ 34, 8, 4 ], rate=( 1., 1., .8 ) ); t = on_trigger( R_, sk, W, B, fx, np.array( ( 0, -.036, .012 ) ), ( 0, ) * 5 ); print( 'trigger', t ); q = fx.copy(); q[ :3 ] = 10, 9, 5; put( 'hold', R_, W, B, q, ( 14, 0, 0, 0, 0 ) ); q = fx.copy(); q[ :3 ] = t[ 1 ]; put( 'fire', R_, W, B, q, ( t[ 2 ], 0, 0, 0, 0 ) )
	f = norm( np.array( ( -.50, .30, .81 ) ) ); B = L_.base( f, ( -.38, .92, .0 ) ); W = np.array( ( .002, -.02, .258 ) ) - B[ 1 ] * .070 * L_.m.S - B[ 0 ] * .05; W = settle( L_, sk, W, B, B[ 0 ] ); fx = close( L_, sk, W, B ); put( 'fore', L_, W, B, fx )
	f = norm( np.array( ( -.12, .30, .94 ) ) ); B = L_.base( f, ( -.96, .0, -.10 ) ); W = np.array( ( .010, -.135, .072 ) ) - B[ 1 ] * .075 * L_.m.S - B[ 0 ] * .05; W = settle( L_, sk, W, B, B[ 0 ] ); fx = close( L_, sk, W, B ); put( 'mag', L_, W, B, fx )
	return o
def pistol_grips( sk, tr ):
	R_, L_ = Hand( -1 ), Hand( 1 ); o = {}; a = rad( 16 )
	def put( n, h, W, B, fx, sp=( 0, ) * 5 ): o[ n ] = dict( W=fl( W ), f=fl( B[ 1 ] ), p=fl( B[ 0 ] ), flex=fl( fx ), spread=fl( sp ) )
	t = rad( 9.51 ); f = norm( np.array( ( -np.sin( t ), -0.1666, np.cos( t ) ) ) ); B = R_.base( f, ( np.cos( t ), 0, np.sin( t ) ) ); W = np.array( (-0.0275, -0.0607, -0.1205) ); fx = np.array( [4.0, 6.0, 3.0, 34.0, 84.0, 25.0, 49.0, 66.0, 25.0, 34.0, 66.0, 5.0, 50.0, 2.0, 25.0], float )   # searched for: the knuckles beside the handle, the middle joints across its front, the tips on its left side, the thumb behind it and forward along the left
	t = on_trigger( R_, sk, W, B, fx, np.array( ( 0, -.036, .014 ) ), ( 0, 0, 0, 0, 20 ) ); print( 'trigger', t ); q = fx.copy(); q[ :3 ] = 9, 8, 5; put( 'hold', R_, W, B, q, ( 14, 0, 0, 0, 20 ) ); q = fx.copy(); q[ :3 ] = t[ 1 ]; put( 'fire', R_, W, B, q, ( t[ 2 ], 0, 0, 0, 20 ) ); rP, rr = R_.caps( W, B, R_.chain( fx, ( 0, ) * 5 ) )
	# the other hand round the first
	pts = []; 
	for i in range( 3, 12 ):
		for x, r in zip( rP[ i ], rr[ i ] ): v = np.random.default_rng( i ).normal( size=( 160, 3 ) ); v /= np.linalg.norm( v, axis=1, keepdims=True ); pts.append( ( x + v * r, v ) )
	P2, r2 = R_.flat( W, B )
	for x, r in zip( P2, r2 ): v = np.random.default_rng( 5 ).normal( size=( 160, 3 ) ); v /= np.linalg.norm( v, axis=1, keepdims=True ); pts.append( ( x + v * r, v ) )
	s2 = Skin.__new__( Skin ); s2.P = np.concatenate( [ sk.P ] + [ x[ 0 ] for x in pts ] ); s2.N = np.concatenate( [ sk.N ] + [ x[ 1 ] for x in pts ] ); s2.t = cKDTree( s2.P ); f = norm( np.array( ( -.20, -.52, .83 ) ) ); B = L_.base( f, ( -.97, .0, -.22 ) ); W = hang( L_, B, ( 12, 70, 8 ), ( .030, -.082, -.030 ) ); W = settle( L_, s2, W, B, B[ 0 ], .03 ); fx = close( L_, s2, W, B ); put( 'fore', L_, W, B, fx )
	f = norm( np.array( ( -.10, .30, .94 ) ) ); B = L_.base( f, ( -.96, .10, -.10 ) ); W = np.array( ( .010, -.150, -.070 ) ) - B[ 1 ] * .075 * L_.m.S - B[ 0 ] * .05; W = settle( L_, sk, W, B, B[ 0 ] ); fx = close( L_, sk, W, B ); put( 'mag', L_, W, B, fx )
	return o
def posed( js, B_, side, g, h, key='parts', armour=True ):  # the exported hand in a grip -> parts for a look. Also proves the exported bones
	e = h.e; bn = js[ 'bones' ]; Hb = h.base( g[ 'f' ], g[ 'p' ] ); R0 = h.B3 * ( 1, 1, 1 ) if e > 0 else h.B3 * ( -1, 1, 1 ); R_ = Hb.T @ R0; J = np.array( js[ 'J' ][ side + 'hand' ] ); Mh = np.eye( 4 ); Mh[ :3, :3 ] = R_; Mh[ :3, 3 ] = np.array( g[ 'W' ] ) - R_ @ J; M = { bn.index( side + 'hand' ): Mh, bn.index( side + 'wrist' ): Mh }; mi = np.diag( ( e, 1., 1., 1. ) ); rest = h.rest
	for i in range( 5 ):
		A = Mh.copy()
		for j in range( 3 ):
			q = js[ 'fingers' ][ i ][ j ]; p = np.array( q[ 'p' ] ) * ( e, 1, 1 ); ax = np.array( q[ 'ax' ] ) * ( ( 1, 1, 1 ) if e > 0 else ( 1, -1, -1 ) ); r = Ro.from_rotvec( ax * ( g[ 'flex' ][ i * 3 + j ] - rest[ i * 3 + j ] ) * DEG ).as_matrix()
			if j == 0 and g[ 'spread' ][ i ]: x = h.B3[ 0 ] * ( ( 1, 1, 1 ) if e > 0 else ( 1, -1, -1 ) ); r = Ro.from_rotvec( x * g[ 'spread' ][ i ] * DEG ).as_matrix() @ r
			m = np.eye( 4 ); m[ :3, :3 ] = r; m[ :3, 3 ] = p - r @ p; A = A @ m; M[ bn.index( f'{ side }f{ i }{ j }' ) ] = A
	o = []; X = np.zeros( ( len( bn ), 4, 4 ) ); on = np.zeros( len( bn ), bool )
	for b, a in M.items(): X[ b ] = a; on[ b ] = True
	for p in js[ key ]:
		get = lambda k, t, c: np.frombuffer( B_, t, p[ k ][ 1 ] // np.dtype( t ).itemsize, p[ k ][ 0 ] ).reshape( -1, c ); P, N, I, F, C = get( 'P', f4, 3 ), get( 'N', f4, 3 ), get( 'I', f4, 2 ), get( 'F', np.int32, 3 ), get( 'C', f4, 4 ); a = ( I[ :, 0 ] + .5 ).astype( int ); b = np.floor( I[ :, 1 ] ).astype( int ); w = ( I[ :, 1 ] - b )[ :, None, None ]; ok = on[ a ] & ( on[ b ] | ( w[ :, 0, 0 ] < .004 ) ); F = F[ ok[ F ].all( 1 ) ]
		if not len( F ): continue
		T_ = X[ a ] * ( 1 - w ) + X[ b ] * w; Q = np.einsum( 'nij,nj->ni', T_[ :, :3, :3 ], P ) + T_[ :, :3, 3 ]; Y = np.einsum( 'nij,nj->ni', T_[ :, :3, :3 ], N ); o.append( ( Q, F[ :, [ 0, 2, 1 ] ], C[ :, :3 ] ** 2, Y, p[ 'mat' ] ) )
	return o
def show( name, g, grips, views, out, sets ):
	from see import tri, look; import cv2; js = json.load( open( f'{ G_ }/vigil.json' ) ); B_ = open( f'{ G_ }/vigil.bin', 'rb' ).read(); base = []; ims = []
	for q in g.k.out:
		if q[ 'dyn' ] in ( 'shell', 'round' ): continue
		C = q[ 'C' ][ :, :3 ] * { 'brass': ( .75, .55, .24 ), 'steel': ( .9, .9, .9 ), 'rubber': ( .05, .05, .05 ), 'lens': ( .1, .2, .3 ) }.get( q[ 'mat' ], ( 1, 1, 1 ) ); base.append( tri( q[ 'P' ] * 10, q[ 'F' ], np.clip( C * 2.2 + .02, 0, 1 ), .35, q[ 'N' ] ) )
	for s_ in sets:
		th = list( base )
		for n in s_:
			side = 'r' if n in ( 'hold', 'fire' ) else 'l'
			for Q, F, C, Y, mt in posed( js, B_, side, grips[ n ], Hand( 1 if side == 'l' else -1 ) ): th.append( tri( Q * 10, F, np.clip( C * 1.6 + .02, 0, 1 ), .4 if mt == 'plate' else .9, Y ) )
		ims.append( np.hstack( [ look( th, np.array( e ) * 10, np.array( a ) * 10, f, 620, 460, 20, sun=( -.5, .9, -.3 ), floor=False ) for e, a, f in views ] ) )
	cv2.imwrite( out, np.vstack( ims ) )
if __name__ == '__main__':
	import gun
	for n in [ x for x in sys.argv[ 1: ] if x != 'look' ]:
		g = getattr( gun, n )(); tr = np.concatenate( [ q[ 'P' ][ q[ 'F' ] ] for q in g.k.out if q[ 'dyn' ] not in ( 'shell', 'round', 'lens' ) and q[ 'mat' ] not in ( 'lens', 'scope' ) ] ).astype( float ); sk = Skin( tr ); o = dict( rifle=rifle_grips, pistol=pistol_grips )[ n ]( sk, tr ); J = f'{ G_ }/{ n }.json'; js = json.load( open( J ) ); o.update( json.load( open( 'holds.json' ) ).get( n, {} ) ); js[ 'grips' ] = o; json.dump( js, open( J, 'w' ) )
		for k, v in o.items(): print( n, k, [ round( x ) for x in v[ 'flex' ] ] )
		if 'look' in sys.argv: V = [ ( ( -.45, .10, -.20 ), ( 0, -.05, .06 ), 34 ), ( ( .45, .10, -.05 ), ( 0, -.05, .08 ), 38 ), ( ( .05, .16, -.45 ), ( 0, -.05, .06 ), 34 ) ]; show( n, g, o, V, os.environ[ 'W' ] + f'/pic/grip_{ n }.png', [ ( 'fire', 'fore' ), ( 'hold', 'mag' ) ] )
