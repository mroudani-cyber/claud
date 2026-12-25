# head.py : heads. Proportions are the mean of twelve neutral faces in public domain NASA portraits, measured point by point ( face_mean.npz: 468 points, their mean and the ways they vary ), so nobody in particular. Millimetres, middle of the eyes at zero.
from clay import *
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
_fm = np.load( os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), 'face_mean.npz' ) )
def face( seed=0, much=1., sex='m' ):  # 468 points of somebody who does not exist
	S, V, sd = _fm[ 'S' ].copy(), _fm[ 'V' ], _fm[ 'sd' ]; r = np.random.default_rng( seed ); S = S + sum( np.clip( r.normal(), -1.7, 1.7 ) * much * k * v for k, v in zip( sd, V ) ) if much else S; near = _fm[ 'near' ]; S = ( S + S[ near ] * ( -1, 1, 1 ) ) / 2
	if sex != 'f': y, x = S[ :, 1 ].copy(), S[ :, 0 ].copy(); low = np.clip( ( -y - 18 ) / 80, 0, 1.15 ); S[ :, 0 ] = x * ( 1 - ( .085 + .03 * np.random.default_rng( seed + 77 ).uniform( -1, 1 ) ) * low ** 1.3 * np.clip( ( abs( x ) - 22 ) / 34, 0, 1 ) )
	if sex == 'f':  # published differences between women and men: narrower jaw, shorter and rounder below the nose, smoother brow, smaller nose, fuller lips
		y, x, z = S[ :, 1 ].copy(), S[ :, 0 ].copy(), S[ :, 2 ].copy(); low = np.clip( -y / 110, 0, 1.1 ); S[ :, 0 ] = x * ( .945 - .125 * low ** 1.6 * np.clip( abs( x ) / 30, 0, 1 ) ); S[ :, 1 ] = y * np.where( y < 0, .935, .97 ); nose = np.exp( -( x / 17 ) ** 2 - ( ( y + 28 ) / 22 ) ** 2 ); S[ :, 2 ] = z - 3.2 * nose - 1.6 * np.exp( -( ( y - 20 ) / 9 ) ** 2 ); lip = np.exp( -( x / 24 ) ** 4 - ( ( y + 69 ) / 12 ) ** 2 ); S[ :, 2 ] += 1.8 * lip; S[ :, 1 ] += ( S[ :, 1 ] + 65 ) * .30 * lip; wing = np.exp( -( ( abs( x ) - 14 ) / 9 ) ** 2 - ( ( y + 36 ) / 15 ) ** 2 ); S[ :, 0 ] -= x * .17 * wing; S[ :, 2 ] -= 1.2 * wing; chin = np.exp( -( ( y + 108 ) / 16 ) ** 2 ); S[ :, 0 ] -= x * .13 * chin; S[ :, 1 ] += 2.2 * chin; ey = np.exp( -( ( abs( x ) - 31 ) / 17 ) ** 2 - ( y / 8 ) ** 2 ); S[ :, 1 ] += S[ :, 1 ] * .16 * ey; br = np.exp( -( ( y - 19 ) / 8 ) ** 2 ) * ( abs( x ) > 8 ); S[ :, 1 ] += 2.0 * br
	return S
ZC = -58.; OVAL = [ 10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152 ]
def masses( S, sex, fat=0. ):  # skull, jaw and neck, a little under the skin in front
	c = Clay(); L = lambda i, dx=0, dy=0, dz=0: S[ i ] + ( dx, dy, dz ); f = sex == 'f'; w = abs( S[ 454, 0 ] ) / 72.4; c.k = 12; M = 1
	c.ball( ( 0, 20, -84 ), ( 74.5 * w, 88, 94 ), k=0 ).ball( ( 0, 36, -44 ), ( 62 * w, 56, 56 ), k=26 ).ball( ( 0, 6, -108 ), ( 68 * w, 66, 70 ), k=24 ).ball( ( 0, -26, -36 ), ( 56 * w, 62, 40 ), k=24 )
	ja, jb, ch = L( 397 ), L( 378 ), L( 152 ); a = np.array( ( ja[ 0 ] - 11, ja[ 1 ] + 9, ja[ 2 ] - 10 ) ); c.cone( ( 58 * w, -30, -70 ), a, 10, 10.5 + fat * 3, k=16, mir=M ).bend( a, ( jb[ 0 ] + 6, jb[ 1 ] + 12, jb[ 2 ] - 13 ), ( 10, ch[ 1 ] + 13, ch[ 2 ] - 12 ), 12 + fat * 3, 11 + fat * 2, 11, k=16, mir=M ).ball( ( 0, ch[ 1 ] + 26, -30 ), ( 38 * w, 17 + 6 * fat, 36 ), k=18 )
	nr = 55 if not f else 43; c.cone( ( 0, -200, -92 ), ( 0, -80, -84 ), nr * w, nr * .90 * w, k=16 ).cone( ( 0, -205, -108 ), ( 0, -50, -112 ), nr * .82, nr * .82, k=24 ).cone( ( 56 * w, -50, -92 ), ( 13, -186, -44 ), 10 if not f else 8, 7, k=16, mir=M ).cone( ( 10, -205, -106 ), ( 105 if not f else 90, -248, -112 ), 42 if not f else 36, 24, k=30, mir=M ).cone( ( 0, -215, -80 ), ( 0, -260, -84 ), 52, 60, k=26 ); return c
def skin( S, c, sm=4., ny=310, nt=256 ):  # the measured points as one smooth surface, running out into skull, jaw and neck
	y = -187 + np.arange( ny ) * 1.; t = np.linspace( 0, np.pi, nt ); T_, Y = np.meshgrid( t, y ); D = np.stack( [ np.sin( T_ ), 0 * T_, np.cos( T_ ) ], -1 ).reshape( -1, 3 ); O = np.stack( [ 0 * T_, Y, 0 * T_ + ZC ], -1 ).reshape( -1, 3 ); r = np.full( len( D ), 130. )
	for _ in range( 60 ): r = np.maximum( r - np.clip( c.sdf( O + D * r[ :, None ] ), -4, 40 ) * .9, 2. )
	r0 = r.reshape( ny, nt ); pt = lambda P: np.stack( [ np.arctan2( abs( P[ :, 0 ] ), P[ :, 2 ] - ZC ) * 62, P[ :, 1 ] ], 1 ); q = pt( S ); rs = np.hypot( S[ :, 0 ], S[ :, 2 ] - ZC ); ok = S[ :, 0 ] >= -.01; q, rs = q[ ok ], rs[ ok ]; q2 = np.concatenate( [ q, q * ( -1, 1 ) ] ); _, u = np.unique( q2.round( 1 ), axis=0, return_index=True ); rs = np.concatenate( [ rs, rs ] )[ u ]; q2 = q2[ u ]
	g = np.stack( [ T_ * 62, Y ], -1 ); near = ( g[ :, :, 0 ] < 125 ) & ( Y > -135 ) & ( Y < 75 ); f = RBFInterpolator( q2, rs, kernel='thin_plate_spline', smoothing=sm ); rf = r0.copy(); rf[ near ] = f( g[ near ] )
	ov = pt( S[ OVAL ] ); ov = np.concatenate( [ ov, ov[ ::-1 ] * ( -1, 1 ) ] ).astype( np.float32 ).reshape( -1, 1, 2 ); d = np.full( g.shape[ :2 ], -99. ); d[ near ] = [ cv2.pointPolygonTest( ov, ( float( a ), float( b ) ), True ) for a, b in g[ near ] ]; e = np.clip( ( d + 20 ) / 22, 0, 1 ); e = e * e * ( 3 - 2 * e ); rr = r0 + ( rf - r0 ) * e - 9 * np.clip( ( Y - 42 ) / 30, 0, 1 ) ** 2 - 9 * np.clip( ( -140 - Y ) / 25, 0, 1 ); return cv2.GaussianBlur( rr.astype( f4 ), ( 0, 0 ), .8 ), y
_hd = np.load( os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), 'heads.npz' ) )
BASES = dict( m=( 'medium', 'long', 'large', 'wide', 'medium' ), f=( 'small', 'small', 'wide', 'small', 'medium' ) )
def person_head( seed, much=1., sex='m', base=None ):  # a head to start from, bent towards somebody who does not exist -> its points, triangles, and the 468 points on it
	S0_ = face( 0, 0., 'm' ); n = base or BASES[ sex ][ ( seed * 7 + seed // 5 ) % 5 ]; P, F, L = _hd[ n + '_P' ].astype( float ), _hd[ n + '_F' ], _hd[ n + '_L' ].astype( float ); d = face( seed, much, sex ) - face( 0, 0., 'm' ); d[ :, 2 ] *= .75; k_ = np.exp( -( ( S0_[ :, None ] - S0_[ None ] ) ** 2 ).sum( 2 ) / ( 2 * 6.5 ** 2 ) ); d = k_ @ d / k_.sum( 1 )[ :, None ];   # broad features, no kinks
	far = P[ np.unique( ( P / 34 ).round(), axis=0, return_index=True )[ 1 ] ]; far = far[ ( far[ :, 2 ] < -70 ) | ( far[ :, 1 ] > 62 ) | ( far[ :, 1 ] < -128 ) ]
	a = 1. if sex == 'm' else .955; X = np.concatenate( [ L, far ] ); D_ = np.concatenate( [ d, far * ( a - 1 ) ] ); _, u = np.unique( X.round( 1 ), axis=0, return_index=True ); f = RBFInterpolator( X[ u ], D_[ u ], kernel='linear', smoothing=2., neighbors=60 ); return P + f( P ), F, L + f( L )
def distances( P, F, h=1.1, lo=( 0., -152., -196. ), hi=( 92., 124., 52. ) ):  # to that skin, on a lattice, the left side being the mirror of the right
	t = np.stack( [ P[ F[ :, i ] ] for i in range( 3 ) ], 1 ); fn = np.cross( t[ :, 1 ] - t[ :, 0 ], t[ :, 2 ] - t[ :, 0 ] ); N = np.stack( [ np.bincount( F.ravel(), np.repeat( fn[ :, i ], 3 ), len( P ) ) for i in range( 3 ) ], 1 ); N /= np.linalg.norm( N, axis=1 )[ :, None ] + 1e-9; T = cKDTree( P ); n = [ int( np.ceil( ( b - a ) / h ) ) + 1 for a, b in zip( lo, hi ) ]
	def dist( Q ): d, j = T.query( Q, k=4, workers=4 ); w = 1 / ( d + .05 ) ** 2; w /= w.sum( 1 )[ :, None ]; s = ( ( Q[ :, None ] - P[ j ] ) * N[ j ] ).sum( 2 ); s = ( s * w ).sum( 1 ); return np.where( d[ :, 0 ] < 3.2, s, np.where( ( ( Q - P[ j[ :, 0 ] ] ) * N[ j[ :, 0 ] ] ).sum( 1 ) > 0, d[ :, 0 ], -d[ :, 0 ] ) )
	g = [ a + np.arange( m ) * h for a, m in zip( lo, n ) ]; c = 4; gc = [ q[ 0 ] + np.arange( ( len( q ) + c - 2 ) // c + 1 ) * h * c for q in g ]; Zc, Yc, Xc = np.meshgrid( gc[ 2 ], gc[ 1 ], gc[ 0 ], indexing='ij' ); Q = np.stack( [ Xc, Yc, Zc ], -1 ).reshape( -1, 3 ); C = ( dist( Q ) + dist( Q * ( -1, 1, 1 ) ) ) / 2
	from scipy.ndimage import label; k = Clay(); k.ball( ( 0, 18, -82 ), ( 60, 76, 76 ), k=0 ).cone( ( 0, -40, -84 ), ( 0, -200, -100 ), 38, 36, k=6 ).ball( ( 0, -42, -34 ), ( 34, 40, 26 ), k=6 ); C = np.minimum( C, k.sdf( Q ) ).reshape( Zc.shape ); lb = label( C > 0 )[ 0 ]; hole = ( C > 0 ) & ( lb != lb[ -1, -1, -1 ] ); C[ hole ] *= -1; C = C.ravel()   # what no way leads to from outside is inside
	from scipy.ndimage import map_coordinates; Z_, Y_, X_ = np.meshgrid( *[ np.arange( m ) / c for m in n[ ::-1 ] ], indexing='ij' ); G = map_coordinates( C.reshape( Zc.shape ), [ Z_, Y_, X_ ], order=1 ); m = abs( G ) < 6; q = np.stack( [ X_[ m ], Y_[ m ], Z_[ m ] ], 1 ) * h * c + lo; v = ( dist( q ) + dist( q * ( -1, 1, 1 ) ) ) / 2; ks = k.sdf( q ); G[ m ] = np.where( ks < -2, np.minimum( v, ks ), v ); lb = label( G > 0 )[ 0 ]; hole = ( G > 0 ) & ( lb != lb[ -1, -1, -1 ] ); G[ hole ] = -np.maximum( G[ hole ], .5 ); return G.astype( f4 ), lo, h
def reach_( c, O, D, far=175. ):  # from outside towards O: where the skin is met
	t = np.full( len( D ), far )
	for _ in range( 30 ): t -= np.clip( c.sdf( O + D * t[ :, None ] ), 0, 40 ) * .97
	return t
def sculpt( S, sex='m', age=.3, fat=0., h=1.5, seed=0, open_=0., base=False, head=None ):  # -> points, normals, triangles. head: what person_head() gives
	L = lambda i, dx=0, dy=0, dz=0: S[ i ] + ( dx, dy, dz ); f = sex == 'f'; w = abs( S[ 454, 0 ] ) / 72.4; M = 1; q = S.copy(); q[ :, 2 ] -= 5; ec = np.array( ( ( S[ 263, 0 ] + S[ 362, 0 ] ) / 2, ( S[ 263, 1 ] + S[ 362, 1 ] ) / 2 + 1.2, max( S[ 386, 2 ], S[ 374, 2 ] ) - 12.8 ) )
	if head is not None:
		G, lo, gh = distances( head[ 0 ], head[ 1 ] ); nr = 56 if not f else 43; c = Clay(); c.k = 12; P0 = head[ 0 ]; back = P0[ abs( P0[ :, 1 ] + 55 ) < 6, 2 ].min(); chin = S[ 152 ]
		c.cone( ( 0, -205, -100 ), ( 0, -70, back + nr + 26 ), nr * 1.04, nr * .94, k=0 ).cone( ( 0, -205, -116 ), ( 0, -50, back + nr * .86 + 10 ), nr * .90, nr * .82, k=26 ).cone( ( ( 44 if not f else 35 ) * w, -84, back + 74 ), ( 15, -176, -52 ), 8 if not f else 6, 3.5, k=26, mir=M ).cone( ( 10, -205, -106 ), ( 105 if not f else 90, -248, -112 ), 42 if not f else 33, 26, k=30, mir=M ).cone( ( 14, -186, -112 ), ( 62, -222, -112 ), 34 if not f else 27, 26, k=34, mir=M ).ball( ( 0, -226, -84 ), ( 78 if not f else 66, 40, 46 ), k=36 )
		y_ = lo[ 1 ] + np.arange( G.shape[ 1 ] ) * gh; z_ = lo[ 2 ] + np.arange( G.shape[ 0 ] ) * gh; x_ = lo[ 0 ] + np.arange( G.shape[ 2 ] ) * gh; Z_, Y_, X_ = np.meshgrid( z_, y_, x_, indexing='ij' ); low = Y_ < -40; nk = np.zeros_like( G ); nk[ low ] = c.sdf( np.stack( [ X_[ low ], Y_[ low ], Z_[ low ] ], 1 ) )
		yc = np.interp( Z_, ( -140, -72, chin[ 2 ] - 58, chin[ 2 ] - 22 ), ( -50 if not f else -34, -94 if not f else -84, chin[ 1 ] - 8, chin[ 1 ] - 24 ) ); bd = np.interp( Z_, ( -150, -96 ), ( 48, 26 ) ); t_ = np.clip( ( yc + 10 + ( bd - 26 ) * .35 - Y_ ) / bd, 0, 1 ); t_ = t_ * t_ * ( 3 - 2 * t_ ); G = ( G * ( 1 - t_ ) + nk * t_ ).astype( f4 ); from scipy.ndimage import gaussian_filter as gf_; G = gf_( G, .55 ); c.grid( G, lo, gh, 0, k=0 )   # their neck becomes ours, a little at a time
		ear = head[ 0 ][ ( head[ 0 ][ :, 0 ] > 66 ) & ( abs( head[ 0 ][ :, 1 ] + 22 ) < 40 ) & ( head[ 0 ][ :, 2 ] < -62 ) & ( head[ 0 ][ :, 2 ] > -125 ) ]; E0 = np.array( ( 70.5 * w, ( ear[ :, 1 ].min() + ear[ :, 1 ].max() ) / 2, ( ear[ :, 2 ].min() + ear[ :, 2 ].max() ) / 2 ) ); c.ear = E0
		c.bare = Clay(); c.bare.q = list( c.q ); c.bare.ball( ( 0, 18, -76 ), ( 77.5 * w, 200, 220 ), k=6, op=2 )
	else: c0 = masses( q, sex, fat ); T, y = skin( S, c0 ); c = masses( q, sex, fat ); c.skin( T[ :262 ], ZC, y[ 0 ], 1., k=7 ); c.bare = Clay(); c.bare.q = list( c.q ); c.ear = np.array( ( 70.5 * w, -15, -88. ) )
	c.eye = ec
	if head is not None: S[ [ 386, 159 ], 1 ] = ec[ 1 ] + ( 6.0 if not f else 6.4 ); S[ [ 374, 145 ], 1 ] = ec[ 1 ] - ( 4.7 if not f else 4.8 )   # how far the lids stand open; at rest the upper one hangs a little lower
	if base: P, N, F = c.mesh( ( -150, -262, -200 ), ( 150, 122, 62 ), h ); return P, N, F, c
	# lids
	o, i = L( 263 ), L( 362 ); u, d = S[ 386, 1 ], S[ 374, 1 ] - .8; cx = ( o[ 0 ] + i[ 0 ] ) / 2; ym = ( o[ 1 ] + i[ 1 ] ) / 2; tilt = np.degrees( np.arctan2( o[ 1 ] - i[ 1 ], o[ 0 ] - i[ 0 ] ) ) + 2.; wd = ( o[ 0 ] - i[ 0 ] ) / 2 + .8
	c.ball( ec, 13.7, k=5, mir=M )
	c.bend( ( i[ 0 ] + 2, ym + 2, ec[ 2 ] + 10.5 ), ( cx, u + 5.6, ec[ 2 ] + 14.6 ), ( o[ 0 ] + 1, ym + 2.6, ec[ 2 ] + 7 ), .7, 1., .7, k=2.6, op=1, mir=M )  # crease over the upper lid
	c.ball( ( cx, ( u + d ) / 2 + .2, ec[ 2 ] + 11 ), ( wd, ( u - d ) / 2 + .5, 15 ), rot=[ ( 'z', tilt ) ], k=.8, op=1, mir=M ).ball( ec, 12.15, k=0, op=1, mir=M ).ball( ( i[ 0 ] - ( 1.2 if head is None else .1 ), i[ 1 ] - .4, ec[ 2 ] + 10 ), ( 2.2 if head is None else 1.7, 1.2 if head is None else .8, 2.6 if head is None else 2. ), k=.6, op=1, mir=M ).ball( ( i[ 0 ] + 1.6, i[ 1 ] - .5, ec[ 2 ] + 6.6 ), ( 3.0, 2.7, 3.2 ) if head is None else ( 4.6, 2.9, 3.6 ), k=.5 if head is None else 1.6, mir=M )  # and the little red corner beside the eye
	c.push( ( cx + 1, d - 9, ec[ 2 ] + 13 ), ( 13, 4, 8 ), -.5 - 1.1 * age, mir=M )
	if head is not None:
		c.push( ( 21, S[ 285, 1 ] + 1, S[ 285, 2 ] - 1 ), ( 17, 8, 12 ), -1.5 if f else .3, mir=M )   # brow
		c.bend( ( i[ 0 ] + 3, d - 5.5, ec[ 2 ] + 14 ), ( cx, d - 9.5, ec[ 2 ] + 16.2 ), ( o[ 0 ] - 2, d - 5, ec[ 2 ] + 11.5 ), .3, .3 + .8 * age, .3, k=4.5, op=1, mir=M )   # under the lower lid
	# nose
	al, tp, sb = L( 358 ), L( 1 ), L( 2 ); hd = head is not None
	if not hd: c.ball( ( al[ 0 ] - 5.4, al[ 1 ] + 1.4, al[ 2 ] + 3.6 ), ( 5.0, 6.4, 8.4 ), rot=[ ( 'y', -26 ) ], k=3.2, mir=M ).bend( ( al[ 0 ] - 5.5, al[ 1 ] + 9.5, al[ 2 ] + 6 ), ( al[ 0 ] + 2.4, al[ 1 ] + 6.5, al[ 2 ] + 1.4 ), ( al[ 0 ] + .6, al[ 1 ] - 4.5, al[ 2 ] + 1 ), .4, .8, .5, k=3, op=1, mir=M )
	if hd:   # wings, nostrils
		nw = P0[ ( abs( P0[ :, 1 ] - ( tp[ 1 ] - 5 ) ) < 3 ) & ( P0[ :, 2 ] > sb[ 2 ] - 6 ) & ( abs( P0[ :, 0 ] ) < 30 ), 0 ].max() if False else 18.5 * ( 1. if not f else .92 ); yb = sb[ 1 ] + 2.5; c.ball( ( 7.3, yb + .5, sb[ 2 ] + 6.6 ), ( 3.1, 6.0, 6.2 ), rot=[ ( 'y', -24 ), ( 'x', 22 ) ], k=2.4, op=1, mir=M )
	else: c.cone( tp + ( 0, -4.4, -7 ), sb + ( 0, 1, -4.4 ), 4.2, 4.4, k=3 ).ball( ( 7.1, ( tp[ 1 ] + sb[ 1 ] ) / 2 - 3.2, sb[ 2 ] + 5.2 ), ( 2.7, 4.6, 5.4 ), rot=[ ( 'y', -20 ), ( 'x', 16 ) ], k=2, op=1, mir=M )
	# lips
	mo = L( 291 ); up, ui, li, lo = L( 0 ), L( 13 ), L( 14 ), L( 17 ); ml = ( ui[ 1 ] + li[ 1 ] ) / 2; hu, hl = abs( up[ 1 ] - ml ), abs( lo[ 1 ] - ml ); g = open_ * 9
	lp = .35 if hd else 1.; c.push( ( 0, ml + hu * .45, up[ 2 ] ), ( 9, hu * .72, 9 ), .7 * lp ).push( ( 11, ml + hu * .42, up[ 2 ] - 3 ), ( 10, hu * .6, 9 ), .7 * lp, mir=M ).push( ( 9, ml - hl * .48, lo[ 2 ] ), ( 13, hl * .62, 9 ), 1. * lp, mir=M )
	c.bend( ( 0, ml - .4 - g * .5, ui[ 2 ] + 6.4 ), ( mo[ 0 ] * .55, ml + .9 - g * .4, ui[ 2 ] + 4.2 ), mo + ( .6, 0, 1.4 ), .45 + g * .5, .5 + g * .42, .7, k=2.6, op=1, mir=M )
	if open_: c.ball( ( 0, ml - g * .12, ui[ 2 ] - 13 ), ( mo[ 0 ] * .93, g * .5, 25 ), k=.6, op=1 ).ball( ( 0, ml - 2, ui[ 2 ] - 24 ), ( mo[ 0 ] * .86, 15, 19 ), k=1.5, op=1 )  # the inside of the mouth
	if not hd: c.cone( sb + ( 0, -3, 3.4 ), up + ( 0, 2, 2.4 ), 1.5, 1.9, k=3.2, op=1 )
	else: c.bend( sb + ( 0, -4, 3.9 ), ( sb + up ) / 2 + ( 0, 1, 4.1 ), up + ( 0, 2.5, 3.2 ), 1., 1.5, 1.6, k=4., op=1 )
	c.push( ( mo[ 0 ] + 3.4, mo[ 1 ] - .5, mo[ 2 ] ), ( 5, 7, 8 ), -.4, mir=M ).push( ( 0, lo[ 1 ] - 6.5, lo[ 2 ] - 1 ), ( 17, 5, 10 ), -1.3 )
	if hd:
		if age > .15: c.bend( ( al[ 0 ] + 3.5, al[ 1 ] + 1, al[ 2 ] + 2.2 ), ( al[ 0 ] + 9.5, al[ 1 ] - 13, al[ 2 ] + 3.2 ), L( 291, 9, 1, 3 ), .4, .4 + .9 * age, .4, k=6, op=1, mir=M )
	elif age > .1: c.bend( ( al[ 0 ] + 2, al[ 1 ] + 5, al[ 2 ] ), ( al[ 0 ] + 9, al[ 1 ] - 12, al[ 2 ] + 1.5 ), L( 291, 10, -1, 2 ), .5, .7 + 1.1 * age, .5, k=7, op=1, mir=M )
	if not f: c.ball( ( 0, -143, -39 ) if head is None else ( 0, S[ 152, 1 ] - 36, S[ 152, 2 ] - 57 ), ( 6.5, 9, 8 ), k=9 )
	# ears
	if head is None:
		E = np.array( ( 70.5 * w, -15, -88 ) ); er = [ ( 'z', -13 ), ( 'y', 22 ), ( 'x', -10 ) ]; T = np.linalg.multi_dot( [ R( ax, d_ )[ :3, :3 ] for ax, d_ in er ] ); q = 1.0 if not f else .94; X = lambda x, y, z: E + T @ np.array( ( x, y * q, z * q ) )
		c.ball( X( 4, 4, -3 ), ( 4.0, 27, 16 ), rot=er, k=5, mir=M ).ball( X( 5.5, -23, 6 ), ( 3.4, 9, 7.5 ), rot=er, k=4, mir=M ).ball( X( 11.5, 4, 1 ), ( 6.6, 23, 12.6 ), rot=er, k=2.5, op=1, mir=M )
		c.bend( X( 4, 6, 11 ), X( 9, 28, 9 ), X( 9, 31, -5 ), 2.4, 2.9, 3, k=1.6, mir=M ).bend( X( 9, 31, -5 ), X( 10, 27, -20 ), X( 9.5, 4, -19 ), 3, 3, 2.6, k=1.6, mir=M ).bend( X( 9.5, 4, -19 ), X( 9, -14, -14 ), X( 7, -24, 0 ), 2.6, 2.4, 3.6, k=2, mir=M )
		c.bend( X( 8, 18, -4 ), X( 9, 6, -12 ), X( 9, -13, -4 ), 2., 2.7, 2.8, k=2.6, mir=M ).ball( X( 5, -1, 1 ), ( 5, 12, 8 ), rot=er, k=2.5, op=1, mir=M ).ball( X( 3.5, -4, 11 ), ( 3.2, 5.2, 3.2 ), rot=er, k=2.6, mir=M )
	P, N, F = c.mesh( ( -150, -262, -200 ), ( 150, 122, 62 ), h ); return P, N, F, c
def simple( P, F, n, keep=None ):  # fewer triangles, same shape
	import fast_simplification as fs; p, f = P.astype( f4 ), F.astype( np.int32 )
	for a in ( 5, 7, 8, 9, 10 ):
		if len( f ) <= n * 1.08: break
		p, f = fs.simplify( p, f, target_count=int( n ), agg=a )
	return p.astype( float ), f.astype( np.int32 )
if __name__ == '__main__':
	import sys, time; W = os.environ[ 'W' ]; rows = []; near_ = len( sys.argv ) > 1 and sys.argv[ 1 ] == 'near'
	for sx, sd in [ ( a[ 0 ], int( a[ 1: ] ) ) for a in sys.argv[ 1: ] if a != 'near' ] or ( ( 'm', 3 ), ( 'f', 4 ) ):
		t = time.time(); H = person_head( sd, .9, sx ); S = H[ 2 ]; P, N, F, c = sculpt( S, sx, head=H, h=.9 if near_ else 1.5 ); print( len( P ), 'sculpt', round( time.time() - t, 2 ) ); th = [ tri( P / 1000, F, ( .50, .34, .26 ), .5 ) ]
		ey = np.array( [ ( np.sin( a ) * np.cos( b ), np.sin( b ), np.cos( a ) * np.cos( b ) ) for b in np.linspace( -1.57, 1.57, 65 ) for a in np.linspace( 0, 2 * np.pi, 128, endpoint=False ) ] ); ef = np.array( [ q for j in range( 64 ) for i in range( 128 ) for q in ( ( j * 128 + i, j * 128 + ( i + 1 ) % 128, j * 128 + 128 + i ), ( j * 128 + ( i + 1 ) % 128, j * 128 + 128 + ( i + 1 ) % 128, j * 128 + 128 + i ) ) ] )
		for s in ( 1, -1 ): r = np.arccos( np.clip( ey[ :, 2 ], -1, 1 ) ); col = np.where( ( r < .16 )[ :, None ], ( .01, .01, .01 ), np.where( ( r < .49 )[ :, None ], ( .10, .06, .03 ), ( .42, .37, .34 ) ) ); th.append( tri( ( ey * 12 + c.eye * ( s, 1, 1 ) ) / 1000, ef, col, .15 ) )
		rows.append( turn( th, ( 0, -.012, .0 ), 1.1, ( 0, 35 ), up=.0, w=700, h=560, fov=6.2, spp=40, floor=False ) if near_ else turn( th, ( 0, -.03, -.06 ), 1.1, ( 0, 35, 90 ), up=.0, w=430, h=530, fov=17, spp=30, floor=False ) )
	cv2.imwrite( W + '/pic/' + os.environ.get( 'OUT', 'head' ) + '.png', np.vstack( rows ) )
