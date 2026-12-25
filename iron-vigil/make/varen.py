# varen.py : Korntorv, Saltgade, the quay and the bridge of Varenholm. x runs from the square ( below 0 ) down the street to the river, z north
from ground import *; from street import _in; from wheels import car, tram
from clay import Clay
def put( k, x, z, a, w, spec ): house( k, x, z, a, w, spec )
def alongs( k, x, z, a, L ):  # houses side by side; a turns the row
	d = np.array( ( np.cos( np.radians( a ) ), -np.sin( np.radians( a ) ) ) ); p = np.array( ( x, z ), float )
	for w, s in L: k.chunk += 1; k.job( house, p[ 0 ], p[ 1 ], a, w, s ); p = p + d * w
	return p
def yard( k, x0, z0, x1, z1, h=7.5 ):  # the depot behind the gate: walls all round, a sheet roof along one side
	for a, b in ( ( ( x0, z1 ), ( x1, z1 ) ), ( ( x1, z1 ), ( x1, z0 ) ), ( ( x0, z0 ), ( x0, z1 ) ) ): quad( k, 'brick', ( b[ 0 ], 0, b[ 1 ] ), ( a[ 0 ], 0, a[ 1 ] ), ( a[ 0 ], h, a[ 1 ] ), ( b[ 0 ], h, b[ 1 ] ), 'b0a090' ); d = np.array( b ) - a; k.box( 'granite', ( ( a[ 0 ] + b[ 0 ] ) / 2, h + .06, ( a[ 1 ] + b[ 1 ] ) / 2 ), ( abs( d[ 0 ] ) + .4, .14, abs( d[ 1 ] ) + .4 ), .01, 1, 'a8a294', 'x' if abs( d[ 0 ] ) > 1 else 'z' )
	for z in ( z0 + 5., z1 - 5. ):
		with k.at( T( x1, 0, z ), R( 'y', -90 ) ): wall_lamp( k, 0, 3.6 )
def H_( style, num, seed, shops=(), **o ): return dict( style=style, num=num, seed=seed, shops=list( shops ), **o )
def bulbs( k, a, b, sag=.7, gap=.55, lm=26, every=5 ):  # warm bulbs on a wire
	a, b = np.array( a, float ), np.array( b, float ); L = np.linalg.norm( b - a ); n = max( 3, int( L / gap ) ); f = lambda t: a + ( b - a ) * t - ( 0, 4 * sag * t * ( 1 - t ), 0 ); wire( k, a, b, sag, .006, 14, '101010' )
	for i in range( 1, n ):
		p = f( i / n ); k.cyl( 'plastic', p - ( 0, .035, 0 ), .014, .05, 'y', 5, '101010' ); glow( k, 'opal', [ ( 0, -.115 ), ( .022, -.105 ), ( .030, -.082 ), ( .016, -.055 ) ], 2600, 2350, 6, p ); 
		if i % every == every // 2: k.light( p - ( 0, .12, 0 ), lm * every, 2350, .05, 'baked', None, 180, 'out' )
def stall( k, x, z, a, r, kind=0 ):  # a market stall: posts, striped roof, crates, a bulb
	c1, c2 = ( ( '8a2a22', 'd8d0bc' ), ( '24503c', 'd8d0bc' ), ( '2a4a6a', 'd8d0bc' ), ( 'c08a28', 'd8d0bc' ) )[ kind % 4 ]; w, d = 3.0, 1.9
	with k.at( T( x, 0, z ), R( 'y', a ) ):
		for sx in ( -1, 1 ): k.cyl( 'beech', ( sx * w / 2, 1.05, d / 2 ), .028, 2.1, 'y', 8, 'c8b090' ); k.cyl( 'beech', ( sx * w / 2, 1.25, -d / 2 ), .028, 2.5, 'y', 8, 'c8b090' )
		n = 20
		for i in range( n ):
			u = np.linspace( -w / 2 - .15 + ( w + .3 ) * i / n, -w / 2 - .15 + ( w + .3 ) * ( i + 1 ) / n, 2 ); v = np.linspace( 0, 1, 6 ); P = np.array( [ [ ( q, 2.52 - .46 * t - .05 * np.sin( np.pi * t ), -d / 2 - .1 + ( d + .75 ) * t ) for q in u ] for t in v ] ); P = np.concatenate( [ P, P[ -1: ] - ( 0, .20, -.01 ) ] ); t_ = c1 if i % 2 else c2; k.grid( 'ripstop', P, tint=t_ ); k.grid( 'ripstop', P - ( 0, .004, 0 ), tint=t_, flip=True )
		k.box( 'beech', ( 0, .78, .10 ), ( w - .1, .03, 1.3 ), .004, 1, 'b89a70', 'x', lm=True ); k.box( 'linen', ( 0, .40, .74 ), ( w - .1, .76, .01 ), .002, 1, c1, lm=False ); glow( k, 'opal', [ ( 0, -.12 ), ( .035, -.10 ), ( .045, -.06 ), ( .02, -.01 ) ], 6500, 2500, 10, ( 0, 2.12, .2 ) ); k.light( ( 0, 2.0, .2 ), 1100, 2500, .05, 'baked', None, 180, 'out' ); wire( k, ( 0, 2.36, .2 ), ( 0, 2.12, .2 ), 0, .004, 2 )
		with k.small():
			for i in range( 6 ):
				cx = -w / 2 + .30 + i * .48
				with k.at( T( cx, .80, .42 ), R( 'x', 14 ) ):
					[ k.box( 'beech', ( 0, .05, s * .20 ), ( .44, .10, .012 ), 0, 0, 'c8a878', 'x', lm=False ) for s in ( -1, 1 ) ]; [ k.box( 'beech', ( s * .215, .05, 0 ), ( .012, .10, .40 ), 0, 0, 'c8a878', lm=False ) for s in ( -1, 1 ) ]; what = r.integers( 5 ); col = ( 'a82a1c', 'c8882a', '6a8a2a', 'c85a1a', 'd8c890' )[ what ]
					if what == 4: [ k.lathe( 'bread', [ ( .05 * np.sin( q ), .05 - .05 * np.cos( q ) ) for q in np.linspace( 0, np.pi, 6 ) ], 8, ( -.15 + .1 * ( j % 4 ), .05, -.12 + .12 * ( j // 4 ) ), 'd8a870' ) for j in range( 12 ) ]
					else: [ k.lathe( 'fruit', [ ( .036 * np.sin( q ), .036 - .036 * np.cos( q ) ) for q in np.linspace( 0, np.pi, 6 ) ], 8, ( -.17 + .068 * ( j % 6 ) + r.uniform( -.006, .006 ), .045 + r.uniform( 0, .02 ), -.15 + .07 * ( j // 6 ) ), col ) for j in range( 30 ) ]
				pic_at( k, 'note_0', .10, .08, cx, .95, .66 )
			for q in range( 3 ): s = r.uniform( .8, 1.2 ); t = np.linspace( 0, np.pi, 8 ); k.lathe( 'fruit', [ ( .16 * s * np.sin( u ) * ( 1 + .1 * np.sin( u ) ), .12 * s - .12 * s * np.cos( u ) ) for u in t ], 12, ( -1.0 + q * .42, 0, 1.0 + r.uniform( -.1, .1 ) ), 'c8641a' )
def guardian( k, x, z ):  # the old shield-bearer, in bronze gone green, on a stepped foot
	with k.at( T( x, 0, z ) ):
		for i, ( s, h ) in enumerate( ( ( 4.6, .16 ), ( 3.8, .32 ), ( 3.0, .48 ) ) ): k.box( 'granite', ( 0, h - .08, 0 ), ( s, .16, s ), .012, 2, 'a8a49a', lm=True )
		k.box( 'granite', ( 0, 1.25, 0 ), ( 1.7, 1.55, 1.7 ), .02, 2, '98948a', lm=True ); [ k.sweep( 'granite', [ ( a * s, b * s ) for a, b in HOODP ], [ ( q[ 0 ], y, q[ 1 ] ) for q in ( ( -.85, -.85 ), ( -.85, .85 ), ( .85, .85 ), ( .85, -.85 ) ) ], True, 'a8a49a' ) for y, s in ( ( 2.0, 1. ), ( .62, .7 ) ) ]
		for a in ( 0, 90, 180, 270 ):
			with k.at( R( 'y', a ), T( 0, 0, .851 ) ): k.box( 'copper', ( 0, 1.35, .004 ), ( 1.1, .62, .012 ), .004, 1, 'b8b0a0', lm=False ); _in( k, T( 0, 1.42, .012 ), letters, 'NAAR MUREN FALDER', .075, 'brass', 'c8a868', 'serif', .006, .12 ); _in( k, T( 0, 1.24, .012 ), letters, 'ER JEG MUREN', .075, 'brass', 'c8a868', 'serif', .006, .12 )
		c = Clay(); c.k = .05; Y = 2.18; j = lambda *p: ( p[ 0 ], p[ 1 ] + Y, p[ 2 ] )
		c.cone( j( 0, .05, -.05 ), j( 0, 1.55, -.06 ), .52, .30 ).cone( j( 0, 1.4, -.04 ), j( 0, 1.98, -.02 ), .34, .30, k=.08 ).cone( j( -.36, 1.98, -.02 ), j( .36, 1.98, -.02 ), .17, .17, k=.08 ).cone( j( 0, 2.05, 0 ), j( 0, 2.25, .02 ), .12, .11 ).cone( j( 0, 2.36, .03 ), j( 0, 2.52, .03 ), .165, .155, k=.02 ).ball( j( 0, 2.56, .03 ), ( .16, .13, .17 ), k=.02 )
		for s in ( -1, 1 ): c.cone( j( s * .42, 1.93, 0 ), j( s * .46, 1.45, .18 ), .12, .095, k=.04 ).cone( j( s * .46, 1.45, .18 ), j( s * .12, 1.52, .47 ), .09, .075, k=.03 ).ball( j( s * .10, 1.53, .50 ), .085, k=.03 ).ball( j( s * .40, 2.03, -.01 ), ( .20, .13, .19 ), k=.03 )
		for i in range( 15 ): a = np.radians( 70 + i * 220 / 14 ); q = ( np.cos( a ), np.sin( a ) ); c.bend( j( q[ 0 ] * .30, 1.85, -.05 - abs( q[ 1 ] ) * .20 * ( 1 if q[ 1 ] > 0 else 1 ) ), j( q[ 0 ] * .46, .95, -.10 - .36 * max( 0, q[ 1 ] ) + .2 * max( 0, -q[ 1 ] ) ), j( q[ 0 ] * .66, .04, -.12 - .50 * max( 0, q[ 1 ] ) + .25 * max( 0, -q[ 1 ] ) ), .04, .055, .075, k=.05 )  # cloak folds
		c.box( j( 0, .92, .58 ), ( .50, .90, .035 ), .03, k=.012 ).cone( j( 0, .06, .60 ), j( 0, 1.80, .60 ), .035, .035, k=.02 ).ball( j( 0, 1.05, .62 ), ( .14, .14, .06 ), k=.015 ); c.box( j( 0, 2.42, .185 ), ( .13, .012, .03 ), .004, op=1, k=.004 ); [ c.box( j( .04 * i, 2.30, .19 ), ( .008, .04, .03 ), .003, op=1, k=.003 ) for i in range( -2, 3 ) ]; c.box( j( 0, 2.36, .20 ), ( .012, .16, .012 ), .004, k=.006 )
		P, N, F = c.mesh( ( -1, Y - .02, -1 ), ( 1, Y + 2.9, 1 ), .034 ); k.add( 'copper', P, N, P[ :, [ 0, 1 ] ], ( 1, 0, 0 ), ( 0, 1, 0 ), F, None, None )
def exchange( k, x, z, ang, w=22. ):  # the old corn exchange: arcade, tall round-arched windows, a clock tower with a copper spire
	r = np.random.default_rng( 77 ); st_ = 'c8bca0'; W = ( 'stucco', 'b8a888' ); who = Lives( r, .5 ); h0, h1, h2 = 5.2, 5.6, 3.6; H = h0 + h1 + h2; tw = 6.4; n = 3
	with k.at( T( x, 0, z ), R( 'y', ang ) ):
		s = ( w - tw ) / 2; ax = [ s * ( i + .5 ) / n for i in range( n ) ] + [ w - s + s * ( i + .5 ) / n for i in range( n ) ]; holes = [ ( a - .85, 1.7, 0, 3.7 ) for a in ax ] + [ ( w / 2 - 1.3, 2.6, .6, 3.7 ) ] + [ ( a - .75, 1.5, h0 + .9, 3.5 ) for a in ax ] + [ ( w / 2 - 1.1, 2.2, h0 + .9, 3.5 ) ] + [ ( a - .6, 1.2, h0 + h1 + .8, 1.9 ) for a in ax ] + [ ( w / 2 - .7, 1.4, h0 + h1 + .8, 2.1 ) ]; wall( k, *W, w, H, holes )
		for a, b, y, h in holes[ :len( ax ) ]: window_( k, a, y + .02, b, h, ( .8, .4, .3, .1 ), 'X', .55, '3a3a36', W, True, 'granite', st_ ); arch( k, a + b / 2, y + h, b, st_ )
		a, b, y, h = holes[ len( ax ) ]; portal( k, a + b / 2, b, y + h, 1, *W, leaf_='3a2618', st_=st_, steps=3, bells=2 )
		for a, b, y, h in holes[ len( ax ) + 1:2 * len( ax ) + 2 ]: window_( k, a, y, b, h, who.pane(), 'X', .35, '3a3a36', W, False, 'granite', st_ ); surround( k, a, y, b, h, 'granite', st_, 1.3 ); arch( k, a + b / 2, y + h, b, st_, False )
		for a, b, y, h in holes[ 2 * len( ax ) + 2: ]: window_( k, a, y, b, h, who.pane(), 'T', .3, '3a3a36', W, False, 'granite', st_ ); surround( k, a, y, b, h, 'granite', st_ )
		for y in np.arange( .5, h0 - .4, .5 ): 
			e = 0.
			for a, b in sorted( ( p, p + q ) for p, q, y0, hh in holes if y0 < y + .2 < y0 + hh + .5 ) + [ ( w, w ) ]:
				if a - e > .1: k.box( 'granite', ( ( a + e ) / 2, y + .24, .02 ), ( a - e, .46, .08 ), .018, 2, st_, 'x', lm=False, skip='-z' )
				e = b
		cornice( k, 0, w, h0 - .1, 'granite', st_, 2. ); cornice( k, 0, w, h0 + h1 - .1, 'granite', st_, 1.4 ); dentils( k, .1, w - .1, H - .42, 'granite', st_, .16, .2, .16, .2 ); cornice( k, 0, w, H - .2, 'granite', st_, 3.4 ); quoins( k, 0, h0, H - .5, 1, 'granite', st_, .45 ); quoins( k, w, h0, H - .5, -1, 'granite', st_, .45 )
		for a in ( s, w - s ): [ k.box( 'granite', ( a, h0 + ( H - h0 ) * .5, .10 ), ( .7, H - h0, .25 ), .02, 2, st_, 'y', lm=False, skip='-z' ), k.box( 'granite', ( a, h0 + .3, .16 ), ( .9, .6, .3 ), .02, 2, st_, lm=False, skip='-z' ) ]
		with k.at( T( w / 2, h0 - .02, .30 ) ): letters( k, 'KORNBØRSEN', .42, 'brass', 'c8a868', 'serif', .06, .22 )
		side_walls( k, w, 16., H, 'stucco', 'a89a80' ); roof( k, w, 16., H + .3, 'mansard', 'slate', None, ax, who, '3a3a36' )
		# the tower
		zc = -3.0; y0 = H; hh = 9.; b = tw / 2
		for a in ( 0, 90, 180, 270 ):
			with k.at( T( w / 2, 0, zc ), R( 'y', a ), T( -b, 0, b ) ):
				wall( k, *W, tw, y0 + hh, [ ( tw / 2 - .8, 1.6, y0 + 4.6, 3. ) ] if 1 else [], y0 - 1., y0 + hh ); quad( k, 'pane', ( tw / 2 - .8, y0 + 4.6, -.4 ), ( tw / 2 + .8, y0 + 4.6, -.4 ), ( tw / 2 + .8, y0 + 7.6, -.4 ), ( tw / 2 - .8, y0 + 7.6, -.4 ) ); k.out[ -1 ][ 'C' ][ : ] = ( .02, .4, .4, .9 ); [ k.box( 'woodpaint', ( tw / 2, y0 + 4.7 + i * .24, -.2 ), ( 1.6, .02, .3 ), 0, 0, '3a3a36', lm=False ) for i in range( 12 ) ]; quoins( k, 0, y0, y0 + hh - .4, 1, 'granite', st_, .45 ); quoins( k, tw, y0, y0 + hh - .4, -1, 'granite', st_, .45 ); cornice( k, 0, tw, y0 + 4.0, 'granite', st_, 1.4 ); cornice( k, 0, tw, y0 + hh - .3, 'granite', st_, 2.8 ); surround( k, tw / 2 - .8, y0 + 4.6, 1.6, 3., 'granite', st_, 1.2 )
				t = np.linspace( 0, 2 * np.pi, 37 ); c = np.array( ( tw / 2, y0 + 2.1 ) ); k.poly( 'opal', [ ( c[ 0 ] + 1.35 * np.cos( q ), c[ 1 ] + 1.35 * np.sin( q ) ) for q in t[ :-1 ] ], ( 0, 0, .10 ), ( 1, 0, 0 ), ( 0, 1, 0 ), ( 0, 0, 1 ), 'f0e4c8' ); k.out[ -1 ][ 'C' ][ :, 3 ] = ( np.log2( 1.6 ) + 4 ) / 16; k.tube( 'granite', [ ( c[ 0 ] + 1.42 * np.cos( q ), c[ 1 ] + 1.42 * np.sin( q ), .08 ) for q in t ], .12, 8, st_, 1, False )
				for i in range( 12 ):
					with k.at( T( *c, .112 ), R( 'z', i * 30 ) ): k.box( 'metalpaint', ( 0, 1.12, 0 ), ( .09 if i % 3 == 0 else .05, .30 if i % 3 == 0 else .20, .02 ), 0, 0, '101010', lm=False )
				for ang_, l, w_ in ( ( -( 6 + 47 / 60 ) * 30, .72, .10 ), ( -47 * 6, 1.08, .07 ) ):
					with k.at( T( *c, .135 ), R( 'z', ang_ ) ): k.box( 'metalpaint', ( 0, l / 2 - .1, 0 ), ( w_, l + .2, .02 ), 0, 0, '101010', lm=False )
		q = lambda s_, y: [ ( w / 2 + a * s_, y, zc + c_ * s_ ) for a, c_ in ( ( -1, 1 ), ( 1, 1 ), ( 1, -1 ), ( -1, -1 ) ) ]; Y = y0 + hh + .1; prof = [ ( b + .35, Y ), ( b - .1, Y + .9 ), ( b * .62, Y + 2.0 ), ( b * .52, Y + 2.6 ) ]
		for ( sa, ya ), ( sb, yb ) in zip( prof[ :-1 ], prof[ 1: ] ): A, B = q( sa, ya ), q( sb, yb ); [ quad( k, 'copper', A[ i ], A[ ( i + 1 ) % 4 ], B[ ( i + 1 ) % 4 ], B[ i ] ) for i in range( 4 ) ]
		yl = prof[ -1 ][ 1 ]; [ k.cyl( 'copper', ( w / 2 + 1.4 * np.cos( a ), yl + 1.2, zc + 1.4 * np.sin( a ) ), .13, 2.4, 'y', 8 ) for a in np.arange( 8 ) * np.pi / 4 ]; k.lathe( 'copper', [ ( 1.65, yl + 2.35 ), ( 1.75, yl + 2.6 ), ( 1.5, yl + 2.7 ), ( 1.2, yl + 3.5 ), ( .55, yl + 4.6 ), ( .30, yl + 6.2 ), ( .12, yl + 9.5 ), ( .22, yl + 9.7 ), ( .25, yl + 9.95 ), ( .10, yl + 10.2 ), ( .03, yl + 10.4 ), ( .02, yl + 11.6 ), ( 0, yl + 11.6 ) ], 16, ( w / 2, 0, zc ) ); k.box( 'copper', ( w / 2 + .35, yl + 11.2, zc ), ( .9, .28, .02 ), .004, 1, lm=False )
		k.light( ( w / 2, y0 + 2.1, zc + b + .6 ), 700, 3200, 1.2, 'baked', ( 0, -.2, 1 ), 85, 'out' ); [ k.light( ( w / 2 + q_, h0 + .6, 1.4 ), 1700, 2800, .1, 'baked', ( 0, 1, -.32 ), 34, 'out' ) for q_ in ( -7.2, -2.2, 2.2, 7.2 ) ]
def arch( k, x, y, w, tint, deep=True ):  # wedge stones over an opening
	n = 9; a = np.linspace( np.pi, 0, n + 1 ); ro, ri = w * .5 + .34, w * .5 + .02; f = .42
	with k.small( 2 ):
		for i in range( n ): q = [ ( x + r_ * np.cos( t ), y + .05 + f * r_ * np.sin( t ) ) for r_, t in ( ( ri, a[ i ] ), ( ri, a[ i + 1 ] ), ( ro, a[ i + 1 ] ), ( ro, a[ i ] ) ) ]; _in( k, T( 0, 0, .02 ), Kit.prism, 'granite', q, .16 if i != n // 2 else .26, .012, 1, tint )
def curve_track( k, pts, y ):  # two tracks along a line on the square
	p = np.asarray( pts, float ); l = np.concatenate( [ [ 0 ], np.cumsum( np.linalg.norm( np.diff( p, axis=0 ), axis=1 ) ) ] ); t = np.linspace( 0, l[ -1 ], int( l[ -1 ] / .6 ) ); p = np.stack( [ np.interp( t, l, p[ :, i ] ) for i in ( 0, 1 ) ], 1 ); d = norm( np.gradient( p, axis=0 ) ); s = np.stack( [ -d[ :, 1 ], d[ :, 0 ] ], 1 )
	for c in ( -1.45, 1.45 ):
		for g in ( -.7175, .7175 ): pr = [ ( -.040, .002 ), ( -.034, .009 ), ( .034, .009 ), ( .040, .002 ) ]; k.grid( 'rail', np.array( [ [ ( u[ 0 ] + v[ 0 ] * ( c + g + a ), y( u[ 0 ], u[ 1 ] ) + b, u[ 1 ] + v[ 1 ] * ( c + g + a ) ) for u, v in zip( p, s ) ] for a, b in pr ] ), flip=True ); k.grid( 'iron', np.array( [ [ ( u[ 0 ] + v[ 0 ] * ( c + g + a ), y( u[ 0 ], u[ 1 ] ) + .004, u[ 1 ] + v[ 1 ] * ( c + g + a ) ) for u, v in zip( p, s ) ] for a in ( ( .040, .085 ) if g < 0 else ( -.085, -.040 ) ) ] ), tint='0a0a0a', flip=True )
def quay( k, x, z0, z1 ):  # the water's edge: big stones, rings, an iron rail
	n = int( ( z1 - z0 ) / 1.6 ); L = ( z1 - z0 ) / n; r = np.random.default_rng( 5 )
	for i in range( n ): z = z0 + ( i + .5 ) * L; k.box( 'granite', ( x - .35, -.12, z ), ( .7, .36, L - .012 ), .02, 1, r.choice( ( 'a8a49a', '98948a', 'b0aca2' ) ), 'z', lm=False ); [ k.box( 'granite', ( x - .12 + r.uniform( -.02, .02 ), -.6 - j * .62, z + ( j % 2 ) * .5 ), ( .5, .60, L - .02 ), .03, 1, r.choice( ( '6a675f', '5a5852', '747068' ) ), 'z', lm=False ) for j in range( 4 ) ]
	railing( k, [ ( x - .25, z0 + .2 ), ( x - .25, z1 - .2 ) ], 1.05, 'rail', '1e2422', .5, 0, .06 )
def bridge_( k, x0, x1, half=8. ):  # five flat stone arches with an iron rail and lamps
	L = x1 - x0; road( k, x0, x1, 5.0, 3.0, seed=9, den=.7 ); n = 5; s = L / n
	for sg in ( -1, 1 ):
		k.box( 'granite', ( ( x0 + x1 ) / 2, -.18, sg * half ), ( L, .50, .5 ), .02, 1, 'a8a49a', 'x', lm=True ); [ k.box( 'granite', ( x0 + i * 5., .42, sg * half ), ( .55, .9, .55 ), .02, 1, 'a8a49a', lm=False ) for i in range( 1, int( L / 5 ) ) ]; railing( k, [ ( x0, sg * half ), ( x1, sg * half ) ], .95, 'rail', '1e2422', .22, 0, .08 )
		for i in range( n ):
			a, b = x0 + i * s, x0 + ( i + 1 ) * s; t = np.linspace( 0, 1, 15 ); top = -.3; q = [ ( a, top ), ( b, top ), ( b, -4.2 ), ( b - 1.4, -4.2 ) ] + [ ( b - 1.4 - ( s - 2.8 ) * v, -4.2 + 3.2 * np.sin( np.pi * v ) ** .62 ) for v in t[ 1:-1 ] ] + [ ( a + 1.4, -4.2 ), ( a, -4.2 ) ]; k.poly( 'granite', q[ ::-1 ], ( 0, 0, sg * ( half - .1 ) ), ( 1, 0, 0 ), ( 0, 1, 0 ), ( 0, 0, sg ), '8a867c', True, den=.5 ); 
			if sg > 0: k.grid( 'granite', np.array( [ [ ( b - 1.4 - ( s - 2.8 ) * v, -4.2 + 3.2 * np.sin( np.pi * v ) ** .62, zz ) for v in t ] for zz in ( -half, half ) ] ), tint='6a675f' )
		[ _in( k, T( x, .12, sg * ( half - .5 ) ), post_lamp, 0, 0, 3400, 2900, 4.2 ) for x in np.arange( x0 + 10, x1 - 4, 20. ) ]
def summit( k, x, z ):  # across the river: the glass hall where they meet
	with k.at( T( x, 0, z ), R( 'y', -90 ) ):
		w, d, h = 46., 24., 13.; k.box( 'concrete', ( w / 2, .4, -d / 2 ), ( w + 8, .8, d + 8 ), .02, 1, 'c8c4bc', lm=True )
		for i in range( 24 ): xx = i * w / 23; k.box( 'metalpaint', ( xx, .8 + h / 2, 0 ), ( .16, h, .5 ), 0, 0, 'd8d8d4', lm=False )
		for i in range( 23 ):
			for j in range( 3 ): xx = i * w / 23; y = .8 + j * h / 3; quad( k, 'pane', ( xx, y, -.2 ), ( xx + 2, y, -.2 ), ( xx + 2, y + 4.3, -.2 ), ( xx, y + 4.3, -.2 ) ); k.out[ -1 ][ 'C' ][ : ] = ( .95, .8, ( i * 7 + j * 3 ) % 11 / 11., .1 ); k.out[ -1 ][ 'U' ][ : ] = np.array( ( ( 0, 0 ), ( 1, 0 ), ( 1, 1 ), ( 0, 1 ) ) ) + np.array( ( 40, 86 ) ) * 2
		k.box( 'metalpaint', ( w / 2, .8 + h + .4, -d / 2 + 2 ), ( w + 5, .7, d + 7 ), .05, 2, 'd8d8d4', lm=True ); side_walls( k, w, d, h, 'concrete', 'a8a49c' ); [ k.light( ( w * ( i + .5 ) / 6, 7, 2.5 ), 9000, 4000, .5, 'baked', ( 0, -.6, 1 ), 85, 'out' ) for i in range( 6 ) ]
def varen( rays, den ):
	k = Kit( 11 ); k.room = 'out'; r = np.random.default_rng( 8 ); X1 = 118.
	# south side of the street, from the square to the river
	corner = lambda n, s, sh, col, **o: H_( 'stucco', n, s, sh, floors=5, colour=col, **o )
	alongs( k, 0, -7.7, 0, [ ( 11., corner( 1, 101, [ 'cafe' ], 'd8c8a2', bay=3, no='l' ) ), ( 9.2, H_( 'brick', 3, 102, [ 'bakery' ], floors=4, ped=1 ) ), ( 8.4, H_( 'modern', 5, 103, [ 'phones' ], floors=5 ) ), ( 12., H_( 'stucco', 7, 104, [ 'books', 'optic' ], floors=5, colour='b9785a', balc=1, ped=0, roof='gable' ) ), ( 10., H_( 'plain', 9, 105, [ 'pharmacy' ], floors=5 ) ), ( 9., H_( 'brick', 11, 106, [ 'wine' ], floors=5, colour='d8b8a8', balc=1 ) ), ( 10.2, H_( 'stucco', 13, 107, [ 'antik' ], floors=4, colour='9aa694', roof='gable' ) ), ( 8.6, H_( 'brick', 15, 108, [ 'barber' ], floors=4, n=3 ) ), ( 11.6, H_( 'stucco', 17, 109, [ 'grocer' ], floors=5, colour='cfc4b0', bay=2 ) ), ( 9., H_( 'modern', 19, 110, [ 'bank' ], floors=5, colour='e8d8d0' ) ), ( 8., H_( 'brick', 21, 111, [ 'flowers' ], floors=4, colour='e8d0c0' ) ), ( 11., corner( 23, 112, [ 'pub' ], 'c8a878', no='r' ) ) ] )
	# north side, back again; number 14 is ours
	alongs( k, X1, 7.7, 180, [ ( 11., corner( 24, 121, [ 'hotel' ], 'd8d2c0', bay=3, no='l' ) ), ( 9., H_( 'brick', 22, 122, [ 'toys' ], floors=5, balc=1 ) ), ( 10., H_( 'plain', 20, 123, [ 'grocer' ], floors=5, colour='b8a890' ) ), ( 8.8, H_( 'stucco', 18, 124, [ 'optic' ], floors=4, colour='8a9a90', roof='gable' ) ), ( 9., H_( 'brick', 16, 125, [ 'books' ], floors=4, colour='d0a898' ) ) ] ); alongs( k, X1 - 66.2, 7.7, 180, [ ( 8., H_( 'modern', 12, 127, [ 'phones' ], floors=5 ) ), ( 9.8, H_( 'brick', 10, 128, [ 'wine' ], floors=5, ped=1 ) ), ( 11., H_( 'stucco', 8, 129, [ 'barber', 'pharmacy' ], floors=5, colour='c07a50', bay=2 ) ), ( 12., H_( 'plain', 6, 130, [ 'bank' ], floors=5, colour='d0ccc0' ) ), ( 11., corner( 2, 131, [ 'bakery' ], 'a8b0a0', no='r' ) ) ] )
	from front14 import front14, back14, roof14, yard14
	for f in ( front14, back14, roof14, yard14 ): k.chunk += 1; k.job( f )
	alongs( k, 96., 38.4, 180, [ ( 10., H_( 'brick', 31, 201, [], floors=5 ) ), ( 11., H_( 'plain', 33, 202, [], floors=5, colour='b8a890' ) ), ( 12., H_( 'stucco', 35, 203, [], floors=5, colour='c8b89a' ) ), ( 10., H_( 'brick', 37, 204, [], floors=4 ) ), ( 11., H_( 'plain', 39, 205, [], floors=5 ) ) ] )
	# the square: east flanks, south, north with the gap for the tram, west with the exchange
	alongs( k, 0, -27., -90, [ ( 8.3, H_( 'brick', 31, 141, [ 'flowers' ], floors=4 ) ), ( 11., corner( 33, 101, [ 'cafe' ], 'd8c8a2', balc=1, no='r' ) ) ] ); alongs( k, 0, 7.7, -90, [ ( 11., corner( 35, 131, [ 'pub' ], 'a8b0a0', balc=1, no='l' ) ), ( 8.3, H_( 'plain', 37, 142, [ 'bikes' ], floors=5, colour='c8b898' ) ) ] )
	alongs( k, -58, -27., 0, [ ( 12.5, H_( 'stucco', 39, 143, [ 'hotel' ], floors=5, colour='d8cdb0', bay=3 ) ), ( 10.5, H_( 'brick', 41, 144, [ 'antik' ], floors=5, ped=1, balc=1 ) ), ( 11., H_( 'stucco', 43, 145, [ 'cafe' ], floors=4, colour='c89870' ) ), ( 11., H_( 'plain', 45, 146, [ 'toys' ], floors=5 ) ), ( 13., H_( 'stucco', 47, 147, [ 'books', 'optic' ], floors=5, colour='b8c0b0', balc=1 ) ) ] )
	alongs( k, 0, 27., 180, [ ( 13., H_( 'brick', 48, 151, [ 'grocer' ], floors=5, balc=1 ) ), ( 13., H_( 'stucco', 50, 152, [ 'pub' ], floors=5, colour='d0c4a8', bay=3, no='r' ) ) ] ); alongs( k, -38, 27., 180, [ ( 10., H_( 'modern', 52, 153, [ 'bank' ], floors=5, no='l' ) ), ( 10., H_( 'brick', 54, 154, [ 'flowers' ], floors=4, ped=1 ) ) ] )
	k.chunk += 1; k.job( exchange, -58, 11., 90 ); alongs( k, -58, 27., 90, [ ( 16., H_( 'stucco', 56, 155, [ 'wine', 'antik' ], floors=4, colour='c8b894', n=5 ) ) ] ); alongs( k, -58, -11., 90, [ ( 16., H_( 'brick', 58, 156, [ 'pharmacy', 'phones' ], floors=4, n=5 ) ) ] )
	# the side street: both rows look at each other, the first house on each side is the flank of the corner house on the square. A gate house ends it, with a yard behind
	alongs( k, -26, 27., -90, [ ( 12., H_( 'stucco', 3, 152, [], floors=5, colour='d0c4a8', no='l' ) ), ( 9., H_( 'brick', 5, 162, [], floors=4 ) ), ( 9., H_( 'plain', 7, 163, [], floors=5 ) ) ] ); alongs( k, -38, 57., 90, [ ( 9., H_( 'brick', 8, 164, [], floors=5 ) ), ( 9., H_( 'stucco', 6, 165, [], floors=4, colour='c8a080' ) ), ( 12., H_( 'modern', 4, 153, [], floors=5, no='r' ) ) ] ); alongs( k, -23, 57., 180, [ ( 18., H_( 'brick', 9, 167, [], floors=5, colour='d8c0a8', gate=( 7.4, 5.0 ), n=6 ) ) ] ); k.chunk += 1; k.job( square, -41, 57, -23, 89, seed=7 ); k.job( yard, -41, 68, -23, 89 )
	# the quay and the other bank
	alongs( k, X1, -18.7 + 11., 90, [ ( 11., corner( 23, 112, [ 'cafe' ], 'c8a878', no='l' ) ), ( 10., H_( 'brick', 101, 171, [], floors=4 ) ), ( 12., H_( 'stucco', 103, 172, [], floors=5, colour='c8b088' ) ), ( 9., H_( 'brick', 105, 173, [], floors=5 ) ) ] ); alongs( k, X1, 49.7, 90, [ ( 9., H_( 'plain', 107, 174, [], floors=5 ) ), ( 12., H_( 'stucco', 109, 175, [], floors=4, colour='a8a890' ) ), ( 10., H_( 'brick', 111, 176, [], floors=5, balc=1 ) ), ( 11., corner( 24, 121, [ 'pub' ], 'd8d2c0', no='r' ) ) ] )
	xf = 236.; alongs( k, xf, -80., -90, [ ( w, H_( s, 200 + i, 180 + i, [], floors=f, colour=c ) ) for i, ( w, s, f, c ) in enumerate( ( ( 12., 'stucco', 5, 'c8b898' ), ( 10., 'brick', 5, 'e0c8b8' ), ( 14., 'plain', 6, 'c0b8a8' ), ( 11., 'stucco', 5, 'b8a088' ), ( 12., 'brick', 4, 'd8b8a8' ), ( 11., 'stucco', 5, 'd0c8b0' ) ) ) ] ); k.chunk += 1; k.job( summit, xf + 6, 18. ); alongs( k, xf, 70., -90, [ ( 12., H_( 'stucco', 220, 190, [], floors=5, colour='c0b090' ) ), ( 11., H_( 'brick', 221, 191, [], floors=5 ) ) ] )
	# ground
	k.chunk += 1; f = sqh( -58, -27, 0, 27 ); k.job( square, -58, -27, 0, 27, seed=2 ); k.chunk += 1; k.job( road, 0, X1, seed=3 ); k.chunk += 1; k.job( square, -38, 27, -26, 57, seed=4 ); k.job( square, X1, -60, 132, 60, seed=5 ); k.job( square, 232, -90, 262, 90, seed=6 ); k.job( quay, 132, -60, -8.3 ); k.job( quay, 132, 8.3, 60 ); k.chunk += 1; k.job( bridge_, 132, 232 )
	t = np.linspace( 0, np.pi / 2, 19 ); R_ = 18.; curve_track( k, [ ( 0, 0 ), ( -7, 0 ) ] + [ ( -14 - R_ * np.sin( a ), R_ - R_ * np.cos( a ) ) for a in t ] + [ ( -32, 30 ), ( -32, 88 ) ], f )
	# street furniture
	k.chunk += 1; [ k.job( hung_lamp, x, 0, 6.8, span=( -7.7, 7.7 ) ) for x in np.arange( 9., X1, 19.5 ) ]; [ k.job( wire, ( x, 5.6, z ), ( min( x + 39, 232 ), 5.6, z ), .12, .007, 10 ) for x in np.arange( 0, 232, 39. ) for z in ( -1.45, 1.45 ) ]
	k.chunk += 1; trees = [ ( x, z, i ) for i, ( x, z ) in enumerate( [ ( -8, -20 ), ( -17, -20 ), ( -26, -20 ), ( -35, -20 ), ( -44, -20 ), ( -51, -13 ), ( -51, 13 ), ( -8, 20 ), ( -17, 20 ), ( -45, 20 ) ] ) ]; [ k.job( tree, x, z, 9.5 + ( i * 7 % 5 ) * .4, 300 + i ) for x, z, i in trees ]
	for i, x in enumerate( ( 24., 41., 72., 88., 104. ) ): k.chunk += 1; k.job( tree, x, 5.6 if i % 2 else -5.6, 8.2 + i * .2, 320 + i )
	k.chunk += 1; k.job( guardian, -34, -3 ); lamps_ = [ ( -12, -13 ), ( -26, -13 ), ( -42, -13 ), ( -47, 0 ), ( -44, 12 ), ( -20, 22 ), ( -6, 13 ), ( -5, -9 ) ]; [ k.job( post_lamp, x, z, 6400, 2900, 4.6, 2 ) for x, z in lamps_ ]; [ k.job( post_lamp, x, z, 3600 ) for x, z in ( ( 128, -14 ), ( 128, -34 ), ( 128, 14 ), ( 128, 34 ), ( -28, 38 ), ( -36, 50 ), ( 238, -30 ), ( 238, -60 ), ( 238, 12 ), ( 238, 60 ) ) ]
	k.chunk += 1; [ k.job( stall, x, z, a, np.random.default_rng( 60 + i ), i ) for i, ( x, z, a ) in enumerate( ( ( -14, -16.6, 0 ), ( -19, -16.6, 0 ), ( -24.5, -16.6, 0 ), ( -30, -16.6, 0 ), ( -21, -9.4, 180 ), ( -26, -9.4, 180 ), ( -15.6, -9.4, 180 ) ) ) ]; [ k.job( bulbs, a, b, .8 ) for a, b in ( ( ( -12, 4.4, -13 ), ( -26, 4.4, -13 ) ), ( ( -26, 4.4, -13 ), ( -42, 4.4, -13 ) ), ( ( -5, 4.4, -9 ), ( -12, 4.4, -13 ) ), ( ( -42, 4.4, -13 ), ( -47, 4.4, 0 ) ), ( ( -47, 4.4, 0 ), ( -44, 4.4, 12 ) ) ) ]
	k.chunk += 1; k.job( bike_rack, -8, 22.5, 6, 0, 3 ); k.job( bike_rack, 15, -5.7, 5, 0, 4 ); k.job( bike_rack, 63, 5.7, 6, 0, 5 ); [ k.job( bench, x, z, a ) for x, z, a in ( ( -30, -7.4, 0 ), ( -38.4, -3, 90 ), ( -34, 1.6, 180 ), ( -50, -7, 90 ), ( -50, 7, 90 ), ( -12, 18, 0 ), ( 34, 5.4, 180 ), ( 80, -5.4, 0 ) ) ]; [ k.job( bin_, x, z ) for x, z in ( ( -27.8, -7.4 ), ( -50, 4.6 ), ( 36.2, 5.4 ), ( 6, -5.3 ), ( 95, 5.4 ) ) ]; [ k.job( bollard, x, z ) for x, z in [ ( 1.2, s * z ) for s in ( -1, 1 ) for z in ( 5.1, 6.4 ) ] + [ ( 116.8, s * z ) for s in ( -1, 1 ) for z in ( 5.1, 6.4 ) ] ]
	k.job( adcolumn, -8.5, -22.6 ); k.job( shelter, -11., 6.6, 180 ); [ k.job( cabinet, x, z, a ) for x, z, a in ( ( 29.4, -7.25, 0 ), ( 92, 7.2, 180 ), ( -.5, 26, -90 ) ) ]; [ k.job( sign, x, z, a, s ) for x, z, a, s in ( ( 1.6, -4.95, -90, 'street' ), ( 117., 4.95, 90, 'street' ), ( 50, 5.0, 180, 'park' ), ( 60, -5.0, 0, 'no' ) ) ]; [ k.job( cafe_table, x, z, np.random.default_rng( int( abs( x ) * 10 ) ), 2 ) for x, z in ( ( 3., -6.6 ), ( 4.6, -6.5 ), ( 6.4, -6.6 ), ( -3., -12. ), ( -3.2, -14.2 ), ( -3., -16.4 ), ( -5.2, -13. ), ( 52.9, 6.5 ), ( 54.8, 6.6 ), ( 56.7, 6.5 ) ) ]
	litter( k, [ ( x + r.normal( 0, 2 ), z + r.normal( 0, 2 ) ) for x, z, i in trees for _ in range( 4 ) ], r, 520, 0, f ); litter( k, [ ( x, s * 4.4 ) for x in np.arange( 6, 114, 2.5 ) for s in ( -1, 1 ) ], r, 300, -.10 )
	# things on wheels
	for i, ( n, c, x, z, a ) in enumerate( ( ( 'hatch', '7a1410', 20, -3.5, 0 ), ( 'suv', 'a8acac', 34.5, -3.45, 0 ), ( 'sedan', '20282e', 48, 3.5, 180 ), ( 'van', 'd8d8d4', 56, 3.4, 180 ), ( 'hatch', '2a4a62', 66, -3.5, 0 ), ( 'sedan', 'c8c4b8', 77, -3.5, 0 ), ( 'suv', '1a2420', 84, 3.45, 180 ), ( 'hatch', 'd8a428', 97, 3.5, 180 ), ( 'sedan', '5a5e62', 109, -3.5, 0 ), ( 'van', '3a5a7a', -44, 23.6, 0 ), ( 'hatch', '8a9498', 121.5, -24, 90 ), ( 'suv', '6a2018', 121.5, -36, 90 ), ( 'sedan', 'b0b4b4', 121.5, 24, 90 ) ) ):
		k.chunk += 1
		with k.at( T( x, -.10 if 0 < x < 118 else 0, z ), R( 'y', a ) ): k.job( car, n, c, 40 + i, 0 )
	k.run(); return k, dict( probes=[ ( 'out', ( -58, -.1, -27 ), ( 0, 5.9, 27 ) ), ( 'street', ( 0, -.2, -7.7 ), ( X1, 5.9, 7.7 ) ), ( 'bridge', ( 132, -.2, -8 ), ( 232, 5.9, 8 ) ) ], gap=1., weld=.03, dim=1.2e-3, spl=8, sky=( ( 1.90, 1.82, 1.66 ), ( 1.62, 1.50, 1.30 ) ) )
