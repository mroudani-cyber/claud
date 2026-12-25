# matter.py [names...] : every surface of the game, made from how the real thing is made. Writes game/tex/<name>_a.png (colour, height) and _b.png (normal x, normal y, roughness, openness) and matter.json.
import json; from fab import *
R = {}
def recipe( f ): R[ f.__name__ ] = f; return f

# ---------------------------------------------------------------- wood: a trunk is grown, boards are sawn from it
WOOD = dict( oak=( 'b48e63', '8f6b45', 2.6, 1.0, .55 ), walnut=( '7a5a44', '4d3527', 3.2, .7, .3 ), pine=( 'd3ab78', 'ab7743', 3.8, .0, .35 ), beech=( 'c79f78', 'ae845d', 2.2, .25, .2 ), dark=( '5c4030', '3a261b', 2.6, .8, .3 ), grey=( 'a2978a', '776c61', 2.4, .8, .5 ) )
def lumber( kind, seed, px, L=2.4, w=.17, K=12, knots=.25 ):  # K faces of boards, one under the other: colour, pores, relief (m). Grain runs along x
	c0, c1, rw, por, fl = WOOD[ kind ]; c0, c1 = hexc( c0 ), hexc( c1 ); nx, ny = int( L / px ), int( w / px ); r = rng( seed ); C, D, H = [], [], []
	def nz( s, lx, ly, k=1.5 ): h_, w_ = max( 4, int( w / ly * 2 ) + 3 ), max( 4, int( L / lx * 2 ) + 3 ); g = rng( s ).normal( size=( h_, w_ ) ).astype( f4 ); return cv2.resize( g, ( nx, ny ), interpolation=cv2.INTER_CUBIC )
	for q in range( K ):
		s = seed * 100 + q * 7; U, V = np.meshgrid( np.arange( nx ) * px, np.arange( ny ) * px - w / 2 ); radial = r.random() < .35; d0 = r.uniform( .004, .05 ) if not radial else r.uniform( .0, .004 ); vc = r.uniform( -.5, .5 ) * w if not radial else r.choice( [ -1, 1 ] ) * r.uniform( .10, .22 )
		wob = nz( s, .55, .06 ) * .0045 + nz( s + 1, .16, .03 ) * .0011 + nz( s + 2, .05, .012 ) * .0003; dep = d0 + ( U - L / 2 ) * r.normal( 0, .022 ) + nz( s + 3, .9, .5 ) * .006; y = V - vc + wob; kn = np.zeros_like( U ); kd = np.zeros_like( U )
		if r.random() < knots:
			for _ in range( r.integers( 1, 3 ) ): uk, vk, rk = r.uniform( .1, L - .1 ), r.uniform( -.4, .4 ) * w, r.uniform( .004, .011 ); e = np.sqrt( ( ( U - uk ) / 1.5 ) ** 2 + ( V - vk ) ** 2 ); g = np.exp( -( e / ( rk * 2.6 ) ) ** 2 ); y = y + np.sign( V - vk + 1e-6 ) * g * rk * 1.7; kn = np.maximum( kn, sm( rk * 1.15, rk * .75, e ) ); kd = np.maximum( kd, sm( rk * 2.2, rk, e ) ); dep = dep + g * rk * .5; kr = .5 + .5 * np.sin( e / rk * 13 + nz( s + 9, .02, .01 ) )
		rho = np.sqrt( dep ** 2 + y ** 2 ) * 1000; bend = np.interp( rho, np.arange( 0, 600, 3. ), np.cumsum( rng( s + 4 ).lognormal( 0, .33, 200 ) ) * 3. ); fr = ( bend / rw ) % 1; yr = np.floor( bend / rw ).astype( int ); late = sm( .30, .86, fr ) * ( 1 - sm( .955, 1., fr ) ); tone = rng( s + 5 ).normal( 0, 1, 900 )[ np.clip( yr, 0, 899 ) ]
		wn = rng( s + 6 ).random( ( ny, nx ), dtype=f4 ); early = sm( .42, .02, fr ) + sm( .97, 1., fr ); p = cv2.GaussianBlur( ( wn > .9925 ).astype( f4 ), ( 0, 0 ), .0021 / px, sigmaY=.00011 / px ); p = np.clip( p / ( p.max() * .5 + 1e-9 ), 0, 1 ) * ( .22 + .78 * np.clip( early, 0, 1 ) ); wn = rng( s + 7 ).random( ( ny, nx ), dtype=f4 ); fib = cv2.GaussianBlur( wn - .5, ( 0, 0 ), .009 / px, sigmaY=.00016 / px ); fib /= fib.std(); fi2 = cv2.GaussianBlur( rng( s + 8 ).random( ( ny, nx ), dtype=f4 ) - .5, ( 0, 0 ), .030 / px, sigmaY=.0007 / px ); fi2 /= fi2.std()
		m_ = np.clip( .18 + .60 * late + .07 * tone + .055 * fib + .07 * fi2, 0, 1.25 ); c = c0 * ( 1 - m_[ ..., None ] ) + c1 * m_[ ..., None ]
		if fl > .3 and radial: ry = nz( s + 11, .010, .0011 ) + .6 * nz( s + 12, .022, .0024 ); rf = sm( 1.25, 1.9, ry ); c = c * ( 1 - rf[ ..., None ] * .42 ) + c0 * 1.13 * rf[ ..., None ] * .42; p = p * ( 1 - rf * .8 )
		c = c * ( 1 + .05 * nz( s + 13, .4, .05 )[ ..., None ] ) * ( 1 - .62 * por * p[ ..., None ] ); c = c * ( 1 - .55 * kn[ ..., None ] * ( .75 + .25 * ( kr if kn.any() else 0 ) )[ ..., None ] if kn.any() else 1. ) * ( 1 - .22 * kd[ ..., None ] ); b = r.normal( 0, 1 ); c = c * np.array( ( 1 + .055 * b, 1 + .062 * b, 1 + .075 * b ), f4 )
		C.append( np.clip( c, .01, 1 ).astype( f4 ) ); D.append( ( p * por ).astype( f4 ) ); H.append( ( -p * por * .00010 + late * .000022 + fib * .000004 ).astype( f4 ) )
	return np.concatenate( C ), np.concatenate( D ), np.concatenate( H ), ny, nx
def saw( LB, K, id_, u, v, px, seed, L, w ):  # which face each board shows, and where it was cut from
	C, D, H, ny, nx = LB; r = rng( seed ); m = int( id_.max() ) + 1; f = r.integers( 0, K, m ); lmax = float( u.max() ); u0 = r.uniform( 0, max( L - lmax - .01, .001 ), m ); fl = r.random( m ) < .5; v0 = r.uniform( -.5, .5, m ) * max( w - float( v.max() - v.min() ) - .004, 0 ); vc = ( v.max() + v.min() ) / 2
	x = np.where( fl[ id_ ], u0[ id_ ] + u, u0[ id_ ] + lmax - u ) / px; y = f[ id_ ] * ny + np.clip( ny / 2 + ( v - vc + v0[ id_ ] ) / px, 1, ny - 2 ); g = lambda a: cv2.remap( a, x.astype( f4 ), y.astype( f4 ), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE ); return g( C ), g( D ), g( H )
def boards( n, m, seed, id_, u, v, bl, bw, kind, gap=.0006, bev=.0011, cup=.00010, K=14, tone=.07, knots=.2, polish=.34, wear=1. ):
	px = m / n; LB = lumber( kind, seed, px, L=bl * 2.2 + .2, w=bw * 1.5 + .01, K=K, knots=knots ); C, P, H = saw( LB, K, id_, u, v, px, seed + 1, bl * 2.2 + .2, bw * 1.5 + .01 ); r = rng( seed + 2 ); mx = int( id_.max() ) + 1; e = np.minimum( np.minimum( u, bl - u ), np.minimum( v, bw - v ) ); g = sm( gap * 1.4, gap * .3, e ); b = np.clip( 1 - e / bev, 0, 1 ) ** 2
	t = r.normal( 0, tone, mx )[ id_ ][ ..., None ]; C = C * ( 1 + t ) * ( 1 - .10 * b[ ..., None ] ); lv = r.normal( 0, .00007, mx )[ id_ ]; tx, ty = r.normal( 0, .00035, mx )[ id_ ], r.normal( 0, .0011, mx )[ id_ ]; h = H * .6 + lv + tx * ( u - bl / 2 ) + ty * ( v - bw / 2 ) + cup * ( ( v / bw * 2 - 1 ) ** 2 ) - b * .00022 - g * .0011; dirt = noise( n, seed + 5, 1, 60, .9 )
	sc = scratches( n, int( 420 * wear ), seed + 6, ( 20, 420 ), .1, 1 ); sc2 = scratches( n, int( 60 * wear ), seed + 7, ( 60, 500 ), .06, 2 ); w = sm( -.4, 1.6, noise( n, seed + 8, 1, 14, 1.3 ) ); ro = polish + .055 * w * wear + .035 * noise( n, seed + 9, 8, 300, .8 ) + .10 * P + .16 * sc * wear + .10 * sc2 * wear + .02 * r.normal( 0, 1, mx )[ id_ ]; C = C * ( 1 - .045 * sm( 0, 2, dirt )[ ..., None ] ) * ( 1 + .10 * ( sc + sc2 )[ ..., None ] * wear ); h = h - ( sc * .000014 + sc2 * .00003 ) * wear
	ro = mix( ro, .86, g ); C = C * ( 1 - .82 * g[ ..., None ] ); return C, h, np.clip( ro, .12, .95 ), g
def herring( n, m, W, k ):  # herringbone: whose board, place along and across it in metres
	X, Y = grid( n, m ); x, y = X / W, Y / W; ix, iy = np.floor( x ).astype( int ), np.floor( y ).astype( int ); q = int( round( m / W ) ); d = ( ix - iy ) % ( 2 * k ); hor = d < k; u = np.where( hor, d + ( x - ix ), ( 2 * k - 1 - d ) + ( y - iy ) ) * W; v = np.where( hor, y - iy, x - ix ) * W; a = np.where( hor, ix - d, ix ) % q; b = np.where( hor, iy, iy - ( 2 * k - 1 - d ) ) % q; i = ( a * q + b ) * 2 + hor; _, i = np.unique( i, return_inverse=True ); return i.reshape( n, n ), u.astype( f4 ), v.astype( f4 )
def planks( n, m, W, seed, lens=( .9, 2.2 ) ):
	X, Y = grid( n, m ); rows = int( round( m / W ) ); r = rng( seed ); j = np.minimum( ( Y / W ).astype( int ), rows - 1 ); U = np.empty_like( X ); I = np.empty( X.shape, int ); L = np.empty_like( X ); k = 0
	for a in range( rows ):
		c = [ r.uniform( 0, m ) ]
		while True:
			l = r.uniform( *lens )
			if c[ -1 ] + l > c[ 0 ] + m - lens[ 0 ] * .6: break
			c.append( c[ -1 ] + l )
		c = np.array( c ); q = j == a; x = X[ q ]; z = ( x - c[ 0 ] ) % m; e = np.append( c - c[ 0 ], m ); i = np.searchsorted( e, z, side='right' ) - 1; U[ q ] = z - e[ i ]; L[ q ] = e[ i + 1 ] - e[ i ]; I[ q ] = k + i; k += len( c )
	return I, U, Y - j * W, L
@recipe
def parquet(): n, W, k = 4096, .072, 6; m = W * 2 * k * 3; i, u, v = herring( n, m, W, k ); C, h, ro, g = boards( n, m, 11, i, u, v, W * k, W, 'oak', polish=.30, tone=.085, K=16 ); return save( 'parquet', C, h, ro, m )
@recipe
def floorboards(): n, m = 4096, 2.8; i, u, v, L = planks( n, m, .14, 5 ); C, h, ro, g = boards( n, m, 23, i, np.minimum( u, L - u ) + ( u > L / 2 ) * 0, v, 1.3, .14, 'pine', gap=.0012, bev=.002, cup=.0003, polish=.42, wear=2., knots=.6 ); e = np.minimum( u, L - u ); q = sm( .0012, .0003, e ); return save( 'floorboards', C * ( 1 - .8 * q[ ..., None ] ) * np.array( ( .80, .66, .50 ), f4 ), h - q * .001, ro, m )
def panel( name, kind, seed, polish, m=1.2, n=2048, tone=1. ): px = m / n; LB = lumber( kind, seed, px, L=m, w=m / 6, K=6, knots=.08 ); C, P, H, ny, nx = LB; C, P, H = ( cv2.resize( a[ :, :nx ], ( n, n ), interpolation=cv2.INTER_AREA ) for a in ( C, P, H ) ); X, Y = grid( n, m ); e = sm( .06, 0, np.minimum( X, m - X ) )[ ..., None ]; C = C * ( 1 - e * .5 ) + np.roll( C, n // 2, 1 ) * e * .5; ro = polish + .05 * noise( n, seed, 2, 60, 1. ) * .5 + .12 * P + .05 * scratches( n, 60, seed + 3, ( 30, 260 ), .1 ); return save( name, C * tone, H * .7, np.clip( ro, .1, .9 ), m )
@recipe
def oak(): return panel( 'oak', 'oak', 31, .38 )
@recipe
def walnut(): return panel( 'walnut', 'walnut', 37, .33 )
@recipe
def darkwood(): return panel( 'darkwood', 'dark', 41, .28 )
@recipe
def beech(): return panel( 'beech', 'beech', 43, .42 )
@recipe
def woodpaint():  # brushed gloss paint over boards; the tint comes from the object
	n, m = 2048, 1.2; br = noise( n, 3, 60, 700, .35, .035, 1. ) * .6 + noise( n, 4, 12, 160, .7, .05, 1. ) * .5; lump = noise( n, 5, 2, 30, 1.4 ); run = blur( ( white( n, 6 ) > .999994 ).astype( f4 ), 3, 16 ); run /= run.max() + 1e-9; dust = blur( ( white( n, 7 ) > .99990 ).astype( f4 ), .8 ); dust /= dust.max(); h = br * .000013 + lump * .00005 + dust * .00006 + run * .0002; ch = noise( n, 8, 4, 400, 1.1 ); C = np.full( ( n, n, 3 ), .80, f4 ) * ( 1 - .025 * sm( .5, 2.5, noise( n, 9, 2, 50, 1. ) )[ ..., None ] )
	return save( 'woodpaint', C, h, np.clip( .34 + .010 * br + .008 * noise( n, 10, 3, 80, 1. ) + .10 * scratches( n, 90, 11, ( 20, 200 ), .1 ), .15, .8 ), m )

# ---------------------------------------------------------------- walls
@recipe
def plaster():  # rolled emulsion paint on trowelled plaster
	n, m = 2048, 2.; px = m / n; nap = noise( n, 1, 220, 620, .2 ); nap = np.tanh( nap * .9 ); nap2 = noise( n, 2, 90, 260, .4 ); trow = noise( n, 3, 3, 22, 1.5 ) ; st = noise( n, 4, 6, 60, 1.2, .35, 1., .4 ); patch = sm( .9, 1.35, noise( n, 5, 2, 9, 1.4 ) + .12 * noise( n, 6, 20, 90, 1. ) ); h = ( nap * .000055 + nap2 * .00003 ) * ( 1 - .75 * patch ) + trow * .00022 + st * .00005; r = rng( 7 ); cr = np.zeros( ( n, n ), f4 )
	for _ in range( 1 ): p = walk( n, r.integers( 1e6 ), 120, 7, .11, drift=.02 ); cr = np.maximum( cr, lines( n, [ p ], 1 ) )
	ding = np.zeros( ( n, n ), f4 )
	for _ in range( 26 ): x, y = r.random( 2 ) * n; cv2.ellipse( ding, ( int( x ), int( y ) ), ( int( r.uniform( 1, 5 ) ), int( r.uniform( 1, 4 ) ) ), r.uniform( 0, 180 ), 0, 360, r.uniform( .3, 1 ), -1 )
	ding = blur( ding, 1.1 ); h = h - blur( cr, .7 ) * .00007 - ding * .00035; dirt = sm( .2, 2.4, noise( n, 8, 1, 40, 1.1 ) ); C = np.full( ( n, n, 3 ), .80, f4 ) * ( 1 - .05 * dirt - .03 * sm( 0, 2, noise( n, 9, 30, 500, .7 ) ) - .15 * blur( cr, .6 ) - .12 * ding )[ ..., None ]; C = C * np.array( ( 1., .995, .98 ), f4 ); ro = .66 + .045 * noise( n, 10, 2, 40, 1. ) - .07 * patch + .03 * nap; return save( 'plaster', C, h, np.clip( ro, .35, .92 ), m )
@recipe
def ceiling():
	n, m = 2048, 2.4; h = noise( n, 21, 2, 18, 1.5 ) * .0003 + noise( n, 22, 160, 700, .3 ) * .00004 + noise( n, 23, 20, 90, 1. ) * .00006; r = rng( 24 ); cr = np.zeros( ( n, n ), f4 )
	for _ in range( 0 ): cr = np.maximum( cr, lines( n, [ walk( n, r.integers( 1e6 ), 190, 7, .34, drift=.04 ) ], 1 ) )
	stain = sm( .35, 1.7, noise( n, 25, 1, 12, 1.7 ) ); C = np.full( ( n, n, 3 ), .78, f4 ) * ( 1 - .5 * blur( cr, .6 )[ ..., None ] ); C = C * ( 1 - stain[ ..., None ] * np.array( ( .03, .05, .09 ), f4 ) ); return save( 'ceiling', C, h - blur( cr, .7 ) * .00025, np.clip( .82 + .03 * noise( n, 26, 3, 60, 1. ), .6, .97 ), m )
def leafshape( a, L, W, bend=0., k=18, tip=1.4 ):  # outline of a leaf from its foot at 0,0 along +x
	t = np.linspace( 0, 1, k ); w = W * np.sin( np.pi * t ** .8 ) ** tip * .5; x = t * L; y = bend * L * t * t; P = np.concatenate( [ np.stack( [ x, y + w ], 1 ), np.stack( [ x, y - w ], 1 )[ ::-1 ] ] ); c, s = np.cos( a ), np.sin( a ); return P @ np.array( ( ( c, s ), ( -s, c ) ) ), np.stack( [ x, y ], 1 ) @ np.array( ( ( c, s ), ( -s, c ) ) )
def fill( c, P, v ):
	n = c.shape[ 0 ]
	for ox in ( -n, 0, n ):
		for oy in ( -n, 0, n ):
			q = P + ( ox, oy ); a, b = np.maximum( np.floor( q.min( 0 ) ).astype( int ) - 2, 0 ), np.minimum( np.ceil( q.max( 0 ) ).astype( int ) + 3, n )
			if ( b > a ).all(): t = np.zeros( ( b[ 1 ] - a[ 1 ], b[ 0 ] - a[ 0 ] ), np.uint8 ); cv2.fillPoly( t, [ np.round( ( q - a ) * 16 ).astype( np.int32 ) ], 255, cv2.LINE_AA, 4 ); w = c[ a[ 1 ]:b[ 1 ], a[ 0 ]:b[ 0 ] ]; np.maximum( w, t.astype( f4 ) / 255 * v, out=w )
def paper( name, seed, ground, inks, draw, m=.53 * 2, n=2048, emb=.00006, ro0=.62, sheen=.12 ):  # wallpaper is .53 m wide: two strips, a seam between them
	M = np.zeros( ( n, n, len( inks ) ), f4 ); draw( M, n, rng( seed ) ); g = hexc( ground ); C = np.broadcast_to( g, ( n, n, 3 ) ).copy(); r = rng( seed + 1 ); fib = noise( n, seed + 2, 200, 1000, .25 ); lay = noise( n, seed + 3, 40, 900, .3, 1., .06 ); H = noise( n, seed + 4, 2, 14, 1.4 ) * .00012 + fib * .000008 + lay * .000006; ro = np.full( ( n, n ), ro0, f4 )
	for i, ink in enumerate( inks ): a = M[ ..., i ] * np.clip( .93 + .05 * noise( n, seed + 10 + i, 60, 900, .4 ), 0, 1 ); C = C * ( 1 - a[ ..., None ] ) + hexc( ink ) * a[ ..., None ]; H += blur( a, 1.2 ) * emb; ro = ro - a * sheen
	X, Y = grid( n, m ); s = np.minimum( abs( X - m / 2 ), np.minimum( X, m - X ) ); sl = sm( .0007, .0001, s ); fade = sm( -.2, 2.4, noise( n, seed + 5, 1, 9, 1.4 ) ); C = C * ( 1 - .10 * fade[ ..., None ] * np.array( ( .5, .8, 1.3 ), f4 ) ) * ( 1 - .45 * sl[ ..., None ] ); return save( name, C, H - sl * .00012, np.clip( ro + .03 * noise( n, seed + 6, 3, 50, 1. ), .3, .95 ), m )
@recipe
def paper_vine():
	def draw( M, n, r ):
		for ox in ( 0, .5 ):
			for oy in ( 0, .5 ):
				for sd in ( -1, 1 ):
					t = np.linspace( 0, 1, 140 ); x = ( ox + .25 + sd * .085 * np.sin( t * 2 * np.pi ) ) * n; y = ( oy + t * .5 ) * n; M[ ..., 0 ] = np.maximum( M[ ..., 0 ], lines( n, [ np.stack( [ x, y ], 1 ) ], 5 ) )
					for i in range( 6, 134, 8 ):
						a = np.arctan2( y[ i + 1 ] - y[ i ], x[ i + 1 ] - x[ i ] )
						for q in ( -1, 1 ): P, c = leafshape( a + q * ( .85 + .1 * np.sin( i ) ), n * ( .040 + .010 * np.sin( i * .7 ) ), n * .018, q * .12 ); b = np.array( ( x[ i ], y[ i ] ) ); L = M[ ..., i // 8 % 2 ].copy(); fill( L, P + b, 1. ); M[ ..., i // 8 % 2 ] = L; V = M[ ..., 2 ].copy(); M[ ..., 2 ] = np.maximum( V, lines( n, [ c + b ], 1 ) * .8 )
				cx, cy = ( ox + .25 ) * n, ( oy + .25 ) * n
				for i in range( 8 ): P, c = leafshape( i * np.pi / 4 + .2, n * .032, n * .020, 0, tip=.8 ); L = M[ ..., 3 ].copy(); fill( L, P + ( cx, cy ), 1. ); M[ ..., 3 ] = L
				L = M[ ..., 2 ].copy(); cv2.circle( L, ( int( cx ), int( cy ) ), int( n * .008 ), 1., -1, cv2.LINE_AA ); M[ ..., 2 ] = L
	return paper( 'paper_vine', 51, 'cfc6ae', [ '5f7360', '8a9a7a', 'd9d2bd', '9c5a4a' ], draw )
@recipe
def paper_stripe():
	def draw( M, n, r ):
		x = ( np.arange( n ) + .5 ) / n * 20; f = x % 1; w = noise( n, 3, 1, 5, 1. ) * 0
		M[ ..., 0 ] = ( sm( .10, .115, f ) * sm( .53, .515, f ) )[ None ]; M[ ..., 1 ] = ( sm( .60, .61, f ) * sm( .635, .625, f ) + sm( .0, .01, f ) * sm( .035, .025, f ) )[ None ]
	return paper( 'paper_stripe', 61, 'b9b39c', [ '8d9486', 'd8cfae' ], draw, ro0=.58 )
@recipe
def paper_damask():
	def draw( M, n, r ):
		D = n / 4
		for i in range( 4 ):
			for j in range( 8 ):
				cx, cy = ( i + .5 + ( j % 2 ) * .5 ) * D, ( j + .5 ) * D / 1.; cy = ( j + .5 ) * n / 8; L = np.zeros( ( n, n ), f4 )
				for s in ( -1, 1 ):
					for a, l, w, b, q in ( ( 1.57, .40, .10, 0, 0 ), ( .95, .36, .13, .35, 0 ), ( .35, .30, .12, .55, .02 ), ( -.25, .26, .11, .6, .05 ), ( -.9, .22, .09, .5, .08 ), ( 1.25, .26, .07, .8, -.10 ) ): P, c = leafshape( a, l * D, w * D, b, tip=1. ); P = P * ( s, -1 ) + ( cx, cy + q * D ); fill( L, P, 1. )
				P, c = leafshape( -1.57, .26 * D, .16 * D, 0, tip=.7 ); fill( L, P * ( 1, -1 ) + ( cx, cy + .05 * D ), 1. ); M[ ..., 0 ] = np.maximum( M[ ..., 0 ], L )
	return paper( 'paper_damask', 71, '6d2f33', [ '7f4043' ], draw, emb=.00010, ro0=.60, sheen=.22 )

# ---------------------------------------------------------------- baked and cast
def tiles( name, n, m, k, seed, joint, cols, pick=None, wavy=1., ro0=.09, grout='8e8a82', gro=.0016, crack=0, edge=.0022 ):
	X, Y = grid( n, m ); s = m / k; ix, iy = ( X / s ).astype( int ), ( Y / s ).astype( int ); u, v = X - ix * s, Y - iy * s; r = rng( seed ); e = np.minimum( np.minimum( u, s - u ), np.minimum( v, s - v ) ); j = sm( joint * .62, joint * .42, e ); id_ = ix * k + iy; t = r.normal( 0, 1, ( k * k, 6 ) )[ id_ ]; b = np.clip( 1 - ( e - joint / 2 ) / edge, 0, 1 )
	gl = noise( n, seed + 1, 3 * k, 14 * k, 1. ) * .000035 * wavy + noise( n, seed + 2, 40, 300, .8 ) * .000004 * wavy; h = gl + t[ ..., 0 ] * .00018 + t[ ..., 1 ] * .0022 * ( u - s / 2 ) + t[ ..., 2 ] * .0022 * ( v - s / 2 ) - b * b * .0009; pal = np.array( [ hexc( c ) for c in cols ], f4 ); C = pal[ np.zeros_like( ix ) ] if pick is None else sum( pal[ pick( ix, iy, np.clip( u / s + a / n * k, 0, 1 ), np.clip( v / s + b / n * k, 0, 1 ), r ) ] for a in ( -.37, 0, .37 ) for b in ( -.37, 0, .37 ) ) / 9; C = C * ( 1 + .025 * t[ ..., 3 ] )[ ..., None ] * ( 1 + .012 * noise( n, seed + 3, 20, 400, .9 ) )[ ..., None ]
	gn = noise( n, seed + 4, 120, 900, .2 ); dirt = sm( -.6, 1.5, noise( n, seed + 5, 1, 12, 1.2 ) ); G_ = hexc( grout ) * ( 1 + .07 * gn - .45 * dirt )[ ..., None ]; C = C * ( 1 - j[ ..., None ] ) + G_ * j[ ..., None ]; film = sm( -.3, 2., noise( n, seed + 6, 2, 30, 1.2 ) ); ro = ro0 + .11 * film + .02 * abs( noise( n, seed + 7, 60, 700, .6 ) ) + .10 * scratches( n, 160, seed + 8, ( 20, 240 ), .1 ); ro = mix( ro, .84, j ); h = h * ( 1 - j ) + j * ( -gro + gn * .00012 ); return save( name, C, h, np.clip( ro, .04, .95 ), m )
@recipe
def tile_white(): return tiles( 'tile_white', 2048, 1.2, 8, 81, .0024, [ 'e4e3dc' ] )
@recipe
def tile_metro():
	n, m = 2048, 1.2; X, Y = grid( n, m ); w, hh = .2, .1; iy = ( Y / hh ).astype( int ); x = X + ( iy % 2 ) * .1; ix = ( x / w ).astype( int ) % 6; u, v = x % w, Y % hh; r = rng( 84 ); e = np.minimum( np.minimum( u, w - u ), np.minimum( v, hh - v ) ); j = sm( .0016, .001, e ); t = r.normal( 0, 1, ( 100, 4 ) )[ ix * 12 + iy ]; b = np.clip( ( e - .0011 ) / .011, 0, 1 ); h = b * .0032 + noise( n, 85, 20, 110, 1. ) * .00003 + t[ ..., 0 ] * .0002; C = hexc( '5d7f78' ) * ( 1 + .09 * t[ ..., 1 ] + .10 * ( b - .6 ) + .03 * noise( n, 86, 20, 300, 1. ) )[ ..., None ]; C = C * ( 1 - j[ ..., None ] ) + hexc( 'c5c1b6' ) * j[ ..., None ] * ( 1 - .35 * sm( -.5, 1.5, noise( n, 87, 1, 12, 1.2 ) ) )[ ..., None ]; ro = .08 + .08 * sm( -.3, 2, noise( n, 88, 2, 30, 1.2 ) ); return save( 'tile_metro', C, h - j * .0022, mix( ro, .85, j ), m )
@recipe
def tile_check(): return tiles( 'tile_check', 2048, 1.6, 8, 91, .0022, [ '2b2c2d', 'cfcabd' ], lambda ix, iy, u, v, r: ( ix + iy ) % 2, wavy=.5, ro0=.24, grout='6f6a62', edge=.0014 )
@recipe
def tile_cement():  # encaustic cement tiles, 20 cm, four turned around a star
	def pick( ix, iy, u, v, r ): x = np.where( ix % 2 == 0, u, 1 - u ); y = np.where( iy % 2 == 0, v, 1 - v ); d = np.hypot( x - 1, y - 1 ); a = np.arctan2( y - 1, x - 1 ); st = d < .42 + .16 * np.cos( a * 8 ); ring = abs( d - .80 ) < .045; cor = np.hypot( x, y ) < .30; q = np.hypot( x, y ) < .17; return np.where( q, 2, np.where( cor, 1, np.where( ring, 1, np.where( st, np.where( d < .20, 2, 3 ), 0 ) ) ) )
	return tiles( 'tile_cement', 2048, 1.6, 8, 95, .0012, [ 'c3b8a1', '39464d', '8c4f3e', '6f8183' ], pick, wavy=.4, ro0=.40, grout='8b8378', edge=.001 )
@recipe
def terrazzo():
	n, m = 2048, 1.2; r = rng( 101 ); C = np.zeros( ( n, n, 3 ), f4 ) + hexc( 'a39d92' ); done = np.zeros( ( n, n ), f4 ); h = np.zeros( ( n, n ), f4 ); pal = np.array( [ hexc( c ) for c in ( 'd9d3c5', 'efe9dd', '7c7a77', '3e3d3c', '9a6b55', 'b9a98c', '5f6d68' ) ] ); pr = np.array( ( .30, .22, .16, .10, .07, .10, .05 ) )
	for cnt, k, ks in ( ( 1500, .74, 1 ), ( 7000, .66, 2 ), ( 30000, .60, 3 ) ):
		d, i, p = cells( n, cnt, 102 + ks, 2, .35 ); wx = noise( n, 110 + ks, 20 * ks, 120 * ks, 1. ) * .10 / np.sqrt( cnt ); q = len( p ); e = ( d[ ..., 1 ] - d[ ..., 0 ] ) * np.sqrt( cnt ) + wx * np.sqrt( cnt ); on = r.random( q )[ i[ ..., 0 ] ] < k; a = sm( .16, .20, e ) * on * ( 1 - done ); ci = r.choice( len( pal ), q, p=pr / pr.sum() ); vein = 1 + .10 * noise( n, 120 + ks, 10, 300, 1.2 ); c = pal[ ci ][ i[ ..., 0 ] ] * ( r.normal( 1, .10, q )[ i[ ..., 0 ] ] * vein )[ ..., None ]; C = C * ( 1 - a[ ..., None ] ) + c * a[ ..., None ]; done = np.maximum( done, a )
	C = C * ( 1 + .05 * noise( n, 130, 100, 900, .3 ) * ( 1 - done ) )[ ..., None ] * ( 1 - .13 * sm( -.2, 2, noise( n, 131, 1, 20, 1.2 ) ) )[ ..., None ]; h = -( 1 - done ) * .00003 + noise( n, 132, 2, 12, 1.4 ) * .00006; ro = .22 + .10 * ( 1 - done ) + .07 * sm( -.5, 2, noise( n, 133, 1, 30, 1.1 ) ) + .12 * scratches( n, 500, 134, ( 20, 260 ), .1 ); cr = lines( n, [ walk( n, 135, 170, 7, .28, drift=.05 ) ], 1 ); return save( 'terrazzo', np.clip( C, .02, .85 ) * ( 1 - .6 * cr[ ..., None ] ), h - cr * .0002, np.clip( ro, .1, .9 ), m )
@recipe
def linoleum():
	n, m = 2048, 1.6; a = noise( n, 141, 6, 200, .9, .25, 1. ); b = noise( n, 142, 6, 200, .9, 1., .25 ); X, Y = grid( n, m ); sq = ( ( X / .4 ).astype( int ) + ( Y / .4 ).astype( int ) ) % 2; f = np.where( sq == 0, a, b ); C = mix( hexc( '6d7560' ), hexc( '8b8e74' ), sm( -1.4, 1.4, f )[ ..., None ] ); C = C * ( 1 - .16 * sm( .9, 2.2, noise( n, 143, 30, 400, .8 ) ) )[ ..., None ]; e = np.minimum( X % .4, .4 - X % .4 ); e = np.minimum( e, np.minimum( Y % .4, .4 - Y % .4 ) ); s = sm( .0007, .0002, e ); sc = scratches( n, 340, 144, ( 20, 300 ), .1 ); dirt = sm( -.2, 2., noise( n, 145, 1, 16, 1.2 ) ); return save( 'linoleum', C * ( 1 - .5 * s - .12 * dirt )[ ..., None ] * ( 1 + .1 * sc )[ ..., None ], noise( n, 146, 3, 20, 1.3 ) * .0001 + noise( n, 147, 200, 900, .2 ) * .000008 - s * .0002, np.clip( .36 + .08 * dirt + .14 * sc + .02 * noise( n, 148, 60, 600, .5 ), .15, .9 ), m )
@recipe
def concrete():
	n, m = 2048, 2.4; r = rng( 151 ); big = noise( n, 152, 1, 14, 1.4 ); mid = noise( n, 153, 10, 160, 1. ); sand = noise( n, 154, 300, 1000, 0. ); h = big * .0006 + mid * .00016 + sand * .00005; pit = np.zeros( ( n, n ), f4 )
	for _ in range( 900 ):
		x, y = r.random( 2 ) * n; s = np.exp( r.normal( .75, .6 ) ); s = min( s, 9 ); cv2.ellipse( pit, ( int( x * 16 ), int( y * 16 ) ), ( int( s * 16 ), int( s * r.uniform( .6, 1 ) * 16 ) ), r.uniform( 0, 180 ), 0, 360, 1., -1, cv2.LINE_AA, 4 )
	pit = blur( pit, .8 ); cr = np.zeros( ( n, n ), f4 )
	for q in range( 2 ): cr = np.maximum( cr, lines( n, [ walk( n, 160 + q, 260, 6, .42, drift=.03 ) ], 1 ) )
	h = h - pit * .0016 - blur( cr, .8 ) * .0008; st = sm( -.3, 1.9, noise( n, 156, 1, 8, 1.5, 1., .3 ) ); C = hexc( 'a09c95' ) * ( 1 + .07 * big + .05 * mid + .05 * sand - .16 * st - .45 * pit - .5 * cr )[ ..., None ]; return save( 'concrete', np.clip( C, .03, .7 ), h, np.clip( .80 + .05 * mid - .08 * st, .5, .97 ), m )
@recipe
def stucco():
	n, m = 2048, 2.4; g = .55 * np.tanh( noise( n, 171, 90, 520, .7 ) ) + .75 * np.maximum( noise( n, 176, 420, 1000, 0. ), -.4 ); d, i, p = cells( n, 60000, 177, 1, .3 ); g = g + 1.6 * sm( .5, .2, d[ ..., 0 ] * 245 ) * ( rng( 178 ).random( len( p ) )[ i[ ..., 0 ] ] < .22 ); t = noise( n, 172, 4, 60, 1.2, .5, 1., .5 ); b = noise( n, 173, 1, 8, 1.5 ); h = g * .00038 + t * .00028 + b * .0009; r = rng( 174 ); cr = np.zeros( ( n, n ), f4 )
	for q in range( 2 ): cr = np.maximum( cr, lines( n, [ walk( n, r.integers( 1e6 ), 150, 6, .13, drift=.02 ) ], 1 ) )
	run = noise( n, 175, 3, 120, .7, 1., .07 ); C = np.full( ( n, n, 3 ), .62, f4 ) * ( 1 - .06 * sm( 0, 2, -g ) - .12 * sm( 0, 2.2, run ) - .08 * sm( 0, 2, b ) - .18 * cr )[ ..., None ] * np.array( ( 1, .985, .95 ), f4 ); return save( 'stucco', C, h - blur( cr, .7 ) * .0002, np.clip( .86 + .03 * g, .6, .98 ), m )
