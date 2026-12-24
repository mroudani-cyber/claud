# house.py : Salt Street 14, from the street door to the roof. Storeys of 3.10 m; the street door is at y = -3.1, the Viks live at 0, Brandt at 3.1, the roof is at 6.2
from homes import *
SY = 3.10; X0, X1, Z0, Z1 = 7.80, 10.40, 4.90, 10.0; ZF, ZH = 6.45, 8.61; XA, XB = 9.00, 9.20   # stairwell; flights run between ZF and ZH; the well is between XA and XB
def ren( P, pre ):  # a second flat of the same plan needs names of its own
	for h in P.values():
		for a in ( 'room', 'room2' ):
			if h.o.get( a ) and h.o[ a ] != 'stair': h.o[ a ] = pre + h.o[ a ]
	return P
def flight( k, x0, x1, za, y, d ):  # nine risers of 17.2 cm, eight treads of 27 cm; d: +1 goes to +z
	r, t = SY / 18, ( ZH - ZF ) / 8; w = x1 - x0; xm = ( x0 + x1 ) / 2
	for i in range( 8 ):
		z = za + d * t * ( i + .5 ); yy = y + r * ( i + 1 ); k.box( 'terrazzo', ( xm, yy - .022, z - d * .012 ), ( w, .044, t + .024 ), .006, 3, 'b8b4a8', 'x', lm=True ); k.box( 'stucco', ( xm, yy - .044 - ( r - .044 ) / 2, z - d * ( t / 2 - .012 ) ), ( w, r - .044, .018 ), 0, 0, 'c4bfb0', lm=True ); k.solid( ( xm, yy - .10, z ), ( w, .20, t ) )
		k.box( 'rubber', ( xm, yy + .0006, z - d * ( t / 2 - .02 ) ), ( w - .1, .0024, .030 ), .001, 1, '26262a' )
	k.box( 'stucco', ( xm, y + r * 9 - r / 2, za + d * ( ZH - ZF ) ), ( w, r, .018 ), 0, 0, 'c4bfb0', lm=True )
	L = np.hypot( ZH - ZF, r * 8 ); a = np.degrees( np.arctan2( r * 8, ZH - ZF ) )
	with k.at( T( xm, y + r * 4.5 - .16, za + d * ( ZH - ZF ) / 2 ), R( 'x', -d * a ) ): k.box( 'plaster', ( 0, -.02, 0 ), ( w, .10, L + .06 ), 0, 0, 'cfcabc', lm=True )
def railing( k, x, za, y, d ):  # iron bars, an oak rail
	r, t = SY / 18, ( ZH - ZF ) / 8; P = [ ( x, y + r * .5 + .90 + r * i, za + d * t * i ) for i in np.linspace( 0, 8.4, 12 ) ]; k.tube( 'oak', P, .024, 14, None, 2 ); k.tube( 'iron', [ ( a, b - .045, c ) for a, b, c in P ], .009, 8, '1a1a1c', 2 )
	for i in range( 8 ):
		for u in ( .25, .75 ): yy = y + r * ( i + 1 ); k.cyl( 'iron', ( x, yy + ( .84 + r * ( u - .5 ) ) / 2, za + d * t * ( i + u ) ), .0075, .84 + r * ( u - .5 ), 'y', 8, '1a1a1c' )
	a = np.degrees( np.arctan2( r * 8, ZH - ZF ) )
	with k.at( T( x, y + r * 4.5 + .45, za + d * ( ZH - ZF ) / 2 ), R( 'x', -d * a ) ): k.solid( ( 0, 0, 0 ), ( .04, .95, np.hypot( ZH - ZF, r * 8 ) ) )
def flat_rail( k, a, b, y ):
	a, b = np.array( a, float ), np.array( b, float ); n = max( 2, int( np.linalg.norm( b - a ) / .12 ) ); k.tube( 'oak', [ ( a[ 0 ], y + .95, a[ 1 ] ), ( b[ 0 ], y + .95, b[ 1 ] ) ], .024, 14, None, 1 ); k.tube( 'iron', [ ( a[ 0 ], y + .905, a[ 1 ] ), ( b[ 0 ], y + .905, b[ 1 ] ) ], .009, 8, '1a1a1c', 1 )
	for t in np.linspace( 0, 1, n + 1 ): p = a + ( b - a ) * t; k.cyl( 'iron', ( p[ 0 ], y + .45, p[ 1 ] ), .0075, .90, 'y', 8, '1a1a1c' )
	m = ( a + b ) / 2; k.solid( ( m[ 0 ], y + .5, m[ 1 ] ), ( max( .05, abs( b - a )[ 0 ] ), 1., max( .05, abs( b - a )[ 1 ] ) ) )
def mailboxes( k, names ):
	for i, n in enumerate( names ):
		x, y = -.60 + .40 * ( i % 4 ), 1.42 - .32 * ( i // 4 ); k.box( 'metalpaint', ( x, y, .11 ), ( .385, .305, .21 ), .004, 2, '39443f', lm=True ); k.box( 'iron', ( x, y + .10, .2162 ), ( .25, .022, .002 ), .0005, 0, '060606' ); pic_at( k, 'name_%d' % i, .13, .029, x, y + .02, .2164 ); k.cyl( 'chrome', ( x + .15, y - .06, .218 ), .009, .008, 'z', 14 )
def turn( k, x0, x1, z0, ya, yb, ze, d ):  # the rail goes round, rising a little
	q = np.linspace( 0, np.pi, 13 ); c, w = ( x0 + x1 ) / 2, abs( x1 - x0 ) / 2; s = np.sign( x0 - x1 ); P = [ ( x0, ya, z0 ) ] + [ ( c + s * w * np.cos( a ), ya + ( yb - ya ) * ( .5 - .5 * np.cos( a ) ), ze + d * ( .06 + w * np.sin( a ) ) ) for a in q ] + [ ( x1, yb, ze ) ]
	k.tube( 'oak', P, .024, 14, None, 2 ); k.tube( 'iron', [ ( a, b - .045, e ) for a, b, e in P ], .009, 8, '1a1a1c', 2 )
	for i in ( 3, 7, 11 ): a, b, e = P[ i ]; k.cyl( 'iron', ( a, b - .5, e ), .0075, .90, 'y', 8, '1a1a1c' )
def flat_solid( k, a, b, y ): k.solid( ( ( a[ 0 ] + b[ 0 ] ) / 2, y + .5, a[ 1 ] ), ( abs( b[ 0 ] - a[ 0 ] ) + .04, 1., .05 ) )
def stairs( k ):
	k.room = 'stair'; y0 = -SY; h = 14.9; N = 'z'
	W_h = [ Hole( 'x', 7.55, X0, 5.14, 6.06, SY * i, 2.10 ) for i in range( 4 ) ] + [ Hole( 'x', 7.55, X0, 5.30, 6.10, SY * 4, 2.06 ) ]; E_h = [ Hole( 'x', X1, X1 + .25, 5.14, 6.06, SY * i, 2.10 ) for i in range( 4 ) ]
	S_h = [ Hole( 'z', 4.75, Z0, 8.35, 9.85, 0, 2.30 ) ]; N_h = [ Hole( 'z', Z1, 10.4, 8.55, 9.65, SY * i + SY / 2 + .85, 1.30, 'win' ) for i in range( 4 ) ]
	r = Room( 'stair', X0, Z0, X1, Z1, floor='terrazzo', ft='b4b0a4', wall='stucco', wt='cbc3ae', h=h, skirt=0, cornice=False )
	with k.at( T( 0, y0, 0 ) ): shell( k, r, W_h + E_h + S_h + N_h )
	for i, o in enumerate( N_h ): k.room = 'stair'; 
	with k.at( T( 0, y0, 0 ) ):
		for i, o in enumerate( N_h ): win( k, o, 'stair', '-', bars=( 1, 1 ), rad=False, seed=60 + i )
		for z0, z1, y, x0, x1 in [ ( Z0, ZF, SY * i, X0, X1 ) for i in range( 1, 5 ) ] + [ ( ZH, Z1, SY * i + SY / 2, X0, X1 ) for i in range( 4 ) ]:
			k.room = 'stair'; c = ( ( x0 + x1 ) / 2, y - .09, ( z0 + z1 ) / 2 ); k.box( 'terrazzo', ( c[ 0 ], y - .015, c[ 2 ] ), ( x1 - x0, .03, z1 - z0 ), .003, 1, 'b4b0a4', 'x', lm=True ); k.box( 'plaster', ( c[ 0 ], y - .115, c[ 2 ] ), ( x1 - x0, .17, z1 - z0 ), 0, 0, 'd2cdc0', lm=True ); k.solid( c, ( x1 - x0, .18, z1 - z0 ) )
		for i in range( 1, 5 ): k.solid( ( 7.68, SY * i - .05, 5.62 ), ( .34, .1, .96 ) ); k.solid( ( 7.68, SY * i - .05, 3.96 ), ( .34, .1, .84 ) ) if i < 3 else None   # the sill of each flat's door, and of the door to the roof
		r_, t_ = SY / 18, ( ZH - ZF ) / 8; xa, xb = XA - .03, XB + .03; Y0 = .95
		for i in range( 4 ):
			y = SY * i; flight( k, XB, X1, ZF, y, 1 ); flight( k, X0, XA, ZH, y + SY / 2, -1 ); railing( k, xb, ZF, y, 1 ); railing( k, xa, ZH, y + SY / 2, -1 )
			# one piece of oak from the street to the roof: round the end of the well at every half landing and landing
			turn( k, xb, xa, ZF + 8.4 * t_, y + r_ * 8.9 + .90, y + SY / 2 + r_ * .5 + .90, ZH, 1 ); flat_solid( k, ( xa, ZH + .10 ), ( xb, ZH + .10 ), y + SY / 2 )
			if i < 3: turn( k, xa, xb, ZH - 8.4 * t_, y + SY / 2 + r_ * 8.9 + .90, y + SY + r_ * .5 + .90, ZF, -1 ); flat_solid( k, ( xa, ZF - .10 ), ( xb, ZF - .10 ), y + SY )
		flat_rail( k, ( XA - .03, ZF - .06 ), ( X1, ZF - .06 ), SY * 4 ); k.tube( 'oak', [ ( xb, .45 + r_ * .5, ZF - .02 ), ( xb, 1.02, ZF - .02 ) ], .035, 14, None, 2 ); k.cyl( 'iron', ( xb, .30, ZF - .05 ), .022, .60, 'y', 14, '1a1a1c' )
		for i in range( 5 ):
			with k.at( T( 9.1, SY * i, 5.65 ) ): ceiling_light( k, 2.90 if i < 4 else 2.5, .15, 1250 if i != 1 else 980, 3000 if i != 2 else 2750, kind='baked', name='stair%d' % i )
			if i < 4:
				with k.at( T( 9.1, SY * i + SY / 2 + 2.35, Z1 - .001 ), R( 'y', 180 ) ): glow( k, 'opal', [ ( .0, -.10 ), ( .07, -.075 ), ( .09, 0 ), ( .07, .075 ), ( 0, .10 ) ], 2400, 2750, 24, ( 0, 0, .07 ) ); k.box( 'brass', ( 0, 0, .008 ), ( .10, .16, .016 ), .004, 2 ); k.light( ( 0, 0, .16 ), 520, 2750, .08, 'baked', None, 180, 'stair' )
			if i < 4:
				with k.at( T( X0, SY * i + 1.12, 6.32 ), R( 'y', 90 ) ): switch( k )
		for i, e_, num_, leaf_ in ( ( 0, 0, 'name_0', '3a3f34' ), ( 0, 1, 'name_2', '4a3a2c' ), ( 1, 1, 'name_3', '2f3a44' ), ( 2, 1, 'name_4', '4a3a2c' ), ( 3, 0, 'name_5', '3a3f34' ), ( 3, 1, 'name_7', '2f3a44' ) ):  # shut; somebody listens behind them
			y = SY * i; h_ = Hole( 'x', X1 if e_ else 7.55, X1 + .25 if e_ else X0, 5.14, 6.06, 0, 2.10, room='stair', into='-' if e_ else '+', hinge='l' if e_ else 'r', open=0, style='panel4', lock=True, room2='', leaf=leaf_, num=num_ )
			with k.at( T( 0, y, 0 ) ): doors( k, [ h_ ] ); k.room = 'stair'; xs_ = X1 + .20 if e_ else 7.60; k.solid( ( xs_, 1.05, 5.6 ), ( .10, 2.2, 1.1 ) )
		for i in range( 4 ):
			y = SY * i
			for x, z, t, a in ( ( X0 + .36, 5.6, '5a4a3a', 90 ), ( X1 - .36, 5.6, '3a4248' if i == 1 else '6a3f34', 90 ) ):
				with k.at( T( x, y, z ), R( 'y', a ) ): k.box( 'carpet', ( 0, .007, 0 ), ( .62, .014, .40 ), .003, 2, t, 'x', lm=True )
		with k.at( T( 8.9, SY, 4.905 ), T( 1.0, 0, .02 ) ): plant( k, 'arch', .55, 77, .11, pt='8a6a50' )
		with k.at( T( X1 - .30, SY * 2, 6.18 ), R( 'y', -30 ) ): shoe( k, .27, '26303a', 'c8c4b8', 'cordura' )
		with k.at( T( X0 + .3, SY * 1.5, 9.72 ) ): basket( k, .16, .22, '8a7a5a' )
def entry( k ):  # the way in from the street
	k.room = 'entry'; o = Hole( 'z', 0, .40, 8.62, 9.58, 0, 2.20, room='entry', into='+', hinge='l', open=0, style='panel4', lock=True, room2='', leaf='24382f', tint='24382f', num='sign_street' ); a = Hole( 'z', 4.75, Z0, 8.35, 9.85, 0, 2.30, 'arch', room='entry', tint='cbc3ae' ); f = Hole( 'z', 0, .40, 8.55, 9.65, 2.28, .42, 'win' )
	with k.at( T( 0, -SY, 0 ) ): k.solid( ( 9.1, -.05, 4.825 ), ( 1.5, .1, .4 ) )
	r = Room( 'entry', X0, .40, X1, 4.75, floor='tile_check', wall='stucco', wt='cbc3ae', dado=( 'tile_metro', 1.25, '5f7468' ), h=2.92, skirt=0, cornice=True )
	with k.at( T( 0, -SY, 0 ) ):
		shell( k, r, [ o, a ] ); doors( k, [ o ] ); k.room = 'entry'; reveal( k, 1.5, 2.3, .15, 0 ) if False else None
		with k.at( a.frame( '+' ) ): door_frame( k, a.w, a.h, a.t, 'c0b8a4', thr=None ) if False else None
		for x in ( 8.35, 9.85 ): k.box( 'stucco', ( x - ( .004 if x < 9 else -.004 ), 1.15, 4.825 ), ( .008, 2.3, .15 ), 0, 0, 'cbc3ae' )
		k.box( 'stucco', ( 9.1, 2.304, 4.825 ), ( 1.5, .008, .15 ), 0, 0, 'cbc3ae' ); k.box( 'terrazzo', ( 9.1, -.004, 4.825 ), ( 1.5, .010, .16 ), 0, 0, 'b4b0a4' )
		with k.at( T( X0, 0, 2.6 ), R( 'y', 90 ) ): mailboxes( k, range( 8 ) )
		with k.at( T( X1, 0, 1.7 ), R( 'y', -90 ) ): radiator( k, 1.1, .56, .14 )
		with k.at( T( X1 - .01, 1.55, 3.4 ), R( 'y', -90 ) ): k.box( 'cardboard', ( 0, 0, .008 ), ( .9, .62, .016 ), .003, 1, 'a5865c', lm=True ); [ pic_at( k, n, w, w * 1.38, x, y, .0175, R( 'z', a_ ) ) for n, w, x, y, a_ in ( ( 'kid_1', .15, -.28, .08, 3 ), ( 'note_0', .11, .02, .12, -4 ), ( 'mag_1', .16, .27, .02, 2 ) ) if True ]
		bicycle( k, X1 - .36, 4.15, 90, '7a2f28', 8, 3 ) if False else None
		with k.at( T( 9.1, .002, .95 ) ): k.box( 'carpet', ( 0, .009, 0 ), ( 1.3, .018, .8 ), .003, 2, '2c2c2e', 'x', lm=True )
		with k.at( T( 9.1, 0, 2.5 ) ): ceiling_light( k, 2.92, .16, 900, 3300, kind='baked', name='entry' )
		with k.at( T( X0, 1.12, 4.3 ), R( 'y', 90 ) ): switch( k )
def brandt( k ):  # Ilya Brandt, 47, moved in nine days ago and has not slept much. Everything he owns is about the Moon
	P = ren( plan(), 'b_' ); P[ 'entry' ].o.update( lock=False, open=0, num='name_6', leaf='5a2f28', style='panel4' ); [ P[ n ].o.update( open=a ) for n, a in ( ( 'living', 70 ), ( 'bed', 20 ), ( 'small', 0 ), ( 'bath', 0 ), ( 'kitchen', 88 ), ( 'extra', 78 ) ) ]; hs = list( P.values() )
	Q = rooms( living=dict( floor='floorboards', wall='plaster', wt=dict( { '*': 'a9b0ac' } ) ), bed=dict( floor='floorboards', wall='plaster', wt='b4aa9a' ), extra=dict( floor='floorboards', wt='c2bfb2' ), hall=dict( floor='floorboards', wt='bcb6a4', dado=( 'plaster', 1.05, '6f6a5c', 'dcd8cc' ) ), small=dict( floor='floorboards', wt='b0b0aa' ), bath=dict( floor='tile_check', wall='plaster', wt='ccd0cc', dado=( 'tile_metro', 1.8, None ), skirt=0, cornice=False ), kitchen=dict( floor='tile_cement', wt='cfcabb', dado=dict( N=( 'tile_white', 1.45, None ) ) ) )
	for n, q in Q.items(): q.name = 'b_' + n
	for q in Q.values(): shell( k, q, hs )
	doors( k, hs ); win( k, P[ 'w1' ], 'b_living', cur=( '3c4650', .30, .30 ), seed=11 ); win( k, P[ 'w2' ], 'b_living', cur=( '3c4650', .30, .30 ), seed=12, swing={ 1: 38 } ); win( k, P[ 'w3' ], 'b_bed', cur=( '6a5a4a', .7, .7 ), seed=13 ); win( k, P[ 'w4' ], 'b_extra', seed=14 ); win( k, P[ 'wk' ], 'b_kitchen', '-', bars=( 1, 1 ), rad=False, seed=15 ); win( k, P[ 'wb' ], 'b_bath', '-', bars=( 0, 1 ), rad=False ); win( k, P[ 'ws' ], 'b_small', '-', seed=16 )
	box = lambda x, z, a, w, h, d, y=0.: _carton( k, x, y, z, a, w, h, d )
	k.room = 'b_living'   # where he works: a long table under the window wall, sheets of orbits, two screens
	with k.at( T( .82, 0, 2.6 ), R( 'y', 90 ) ):
		table( k, 2.0, .82, .745, 'oak' ); y = .747
		for i, ( n, x, z, a, w ) in enumerate( ( ( 'orbit_0', -.5, .08, 4, .42 ), ( 'orbit_1', -.12, .16, -9, .42 ), ( 'orbit_2', .30, .20, 7, .42 ), ( 'note_1', .62, .10, -14, .21 ), ( 'orbit_0', -.78, .2, 21, .30 ) ) ):
			with k.at( T( x, y + .0008 * i, z ), R( 'y', a ) ): paper( k, name=_have( n, 'mag_0' ), w=w, h=w * .7, seed=i )
		for x, a in ( ( -.30, 8 ), ( .32, -10 ) ):
			with k.at( T( x, y, -.20 ), R( 'y', a ) ): tv( k, .56, name=_have( 'screen_orbit', 'tv_news' ), lm=26 )
		with k.at( T( .84, y, -.18 ) ): table_lamp( k, 380, 3000, '2a2c30', h=.42, kind='key' )
		with k.at( T( .10, y, -.05 ) ): cup_of( k, '3a4a55' )
		with k.at( T( .72, y, .22 ) ): cup_of( k, 'b8b2a4', ang=130 )
		with k.at( T( -.88, y, -.16 ) ): k.lathe( 'plaster', [ ( .10 * np.sin( a ), .15 - .10 * np.cos( a ) ) for a in np.linspace( .02, 3.12, 26 ) ], 40, tint='8f8d88' ); k.lathe( 'walnut', [ ( 0, 0 ), ( .07, 0 ), ( .07, .012 ), ( .02, .02 ), ( .012, .055 ), ( 0, .056 ) ], 28 )
	with k.at( T( 1.62, 0, 2.5 ), R( 'y', -70 ) ): chair( k, 'beech', style=1 )
	with k.at( T( 4.60, 0, 2.3 ), R( 'y', -90 ) ): bookshelf( k, 1.1, 2.0, .28, 6, 'oak', None, seed=52, fill=.6 )
	with k.at( T( 2.7, 0, 1.0 ), R( 'y', -14 ) ): armchair( k, '3a4238', 9, 'sofa' )
	with k.at( T( 2.6, 0, 2.7 ), R( 'y', -4 ) ): rug( k, 2.1, 1.5, '3f4a52' )
	box( 4.2, 4.3, 5, .5, .38, .38 ); box( 4.18, 4.32, -8, .42, .32, .34, .383 ); box( 3.1, 1.4, 24, .42, .30, .32 )
	for i, ( n, x, y, w ) in enumerate( ( ( 'orbit_1', -.55, 1.62, .60 ), ( 'wall_thread', .16, 1.60, .74 ), ( 'orbit_0', .82, 1.70, .46 ) ) ):
		with k.at( T( 1.3, 0, 4.78 ), R( 'y', 180 ) ): pic_at( k, _have( n, 'paint_hills' ), w, w * .7, x, y, .003, R( 'z', ( -2, 1.5, 3 )[ i ] ) )
	with k.at( T( 2.45, 0, 2.6 ) ): pendant( k, H, 'dome', 800, 2900, '2a2c30', drop=.55, kind='baked', name='b_living' )
	k.room = 'b_bed'
	with k.at( T( 5.55, 0, 2.2 ), R( 'y', 90 ), T( 0, 0, -.8 ) ): bed( k, 1.0, 2.0, 'oak', None, 'd0ccc2', '56616a', 23, 1 )
	with k.at( T( 7.55, 0, 1.4 ), R( 'y', -90 ) ): wardrobe( k, 1.4, 2.05, .58, W_, 'b8b2a2', 3 )
	with k.at( T( 6.6, 0, 3.6 ), R( 'y', 30 ) ): clothes( k, 24, '3a424a' )
	with k.at( T( 6.3, 0, 2.3 ) ): pendant( k, H, 'globe', 420, 2700, drop=.35, kind='baked', name='b_bed' )
	k.room = 'b_hall'
	with k.at( T( 5.2, 0, 5.05 ) ): pass
	box( .8, 5.5, 3, .5, .4, .4 ); box( .82, 5.98, -6, .46, .34, .36 ); box( .80, 5.52, 12, .40, .30, .30, .403 ); box( 4.6, 6.05, 2, .44, .32, .34 )
	with k.at( T( 3.7, 0, 5.60 ) ): ceiling_light( k, H, lm=700, kind='baked', name='b_hall' )
	k.room = 'b_kitchen'
	with k.at( T( 7.55, 0, 10.0 ), R( 'y', 180 ) ):
		tc = 'b9b4a4'
		with k.at( T( .32, 0, .02 ) ): fridge( k, notes=False )
		base_unit( k, .94, .56, 'drawers', tint=tc ); base_unit( k, 1.65, .86, tint=tc ); base_unit( k, 2.38, .60, tint=tc ); base_unit( k, 2.99, .60, 'oven', tint=tc ); worktop( k, .66, 3.30, .62, .876, 'beech', [ ( 1.65, .315, .52, .40 ) ] ); basin( k, 'steel', .50, .38, .17, .876, z=.315, x=1.65 ); mixer( k, 1.65, .876, .07 ); hob( k, 2.99, .876, .31 ); hood( k, 2.99, top=H ); wall_unit( k, .84, .32, tint=tc ); wall_unit( k, 2.50, .34, tint=tc )
		with k.at( T( .80, .876, .16 ) ): kettle( k )
		for i, x in enumerate( ( 2.1, 2.22, 2.36 ) ):
			with k.at( T( x, .876, .22 + .05 * ( i % 2 ) ) ): can( k )
	with k.at( T( 5.3, 0, 7.6 ) ): table( k, .9, .7, .745, 'beech' ); plate_( k, .1, .747, 0 )
	with k.at( T( 5.3, 0, 8.3 ), R( 'y', 180 ) ): chair( k, 'beech' )
	with k.at( T( 6.1, 0, 8.75 ) ): ceiling_light( k, H, .15, 1000, 3300, kind='baked', name='b_kitchen' )
	k.room = 'b_bath'
	with k.at( T( 2.43, 0, 8.9 ), R( 'y', 90 ) ): pass
	with k.at( T( 0, 0, 9.20 ), R( 'y', 180 ), T( -3.28, 0, 0 ) ): bathtub( k )
	with k.at( T( 2.43, 0, 7.55 ), R( 'y', 90 ) ): washbasin( k ); mirror_cabinet( k )
	with k.at( T( 4.13, 0, 7.75 ), R( 'y', -90 ) ): toilet( k )
	with k.at( T( 3.28, 0, 8.0 ) ): ceiling_light( k, H, .13, 700, 3300, name='b_bath' )
	k.room = 'b_small'; box( .8, 9.4, 3, .5, .4, .4 ); box( 1.4, 9.5, -5, .46, .34, .36 ); box( .84, 9.36, 9, .42, .30, .32, .403 ); box( .75, 7.2, 1, .5, .42, .4 ); box( 1.9, 7.9, 40, .40, .30, .30 )
	with k.at( T( 1.35, 0, 8.2 ) ): pendant( k, H, 'globe', 300, 2700, drop=.3, kind='baked', name='b_small' )
	k.room = 'b_extra'   # the telescope
	with k.at( T( 9.2, 0, 1.35 ) ):
		for a in ( 90, 210, 330 ): c, s = np.cos( np.radians( a ) ), np.sin( np.radians( a ) ); k.tube( 'oak', [ ( .05 * c, 1.05, .05 * s ), ( .42 * c, .01, .42 * s ) ], .014, 10, None, 1 )
		k.lathe( 'iron', [ ( 0, 1.03 ), ( .06, 1.03 ), ( .06, 1.09 ), ( .03, 1.12 ), ( .02, 1.20 ), ( 0, 1.20 ) ], 24, tint='1c1c1e' )
		with k.at( T( 0, 1.26, 0 ), R( 'x', 24 ) ): k.cyl( 'metalpaint', ( 0, 0, -.10 ), .062, .80, 'z', 40, 'd8d6cc', .002 ); k.cyl( 'iron', ( 0, 0, -.52 ), .068, .07, 'z', 40, '141416', .002 ); k.cyl( 'iron', ( 0, 0, .36 ), .026, .14, 'z', 24, '141416', .001 ); k.cyl( 'iron', ( .075, .05, .1 ), .013, .20, 'z', 16, '141416', .001 )
	with k.at( T( 10.60, 0, 3.0 ), R( 'y', -90 ) ): bookshelf( k, .9, 1.4, .28, 4, 'oak', None, seed=61, fill=.8 )
	with k.at( T( 8.35, 0, 3.4 ), R( 'y', 160 ) ): armchair( k, '4a3a30', 12, 'sofa' )
	with k.at( T( 9.2, 0, 2.4 ) ): pendant( k, H, 'drum', 420, 2700, drop=.45, kind='baked', name='b_extra' )
	return Q, P
def _carton( k, x, y, z, a, w, h, d ):
	with k.at( T( x, y, z ), R( 'y', a ) ), k.loose( 'carton', 1.2 + 60 * w * h * d, 'cloth' ): k.box( 'cardboard', ( 0, h / 2, 0 ), ( w, h, d ), .003, 2, None ); k.box( 'plastic', ( 0, h + .0006, 0 ), ( w * .98, .0012, .05 ), 0, 0, 'a8885a' )
def plate_( k, x, y, z ):
	with k.at( T( x, y, z ) ): plate( k )
def _have( n, other ):
	try: cell( n, np.random.default_rng( 0 ) ); return n
	except Exception: return other
ROOFS = [ ( 2.1, 6.0, 1.5, .55, 1.7 ), ( 5.2, 2.2, .9, .55, 1.5 ), ( 5.0, 8.6, 1.1, .5, 1.6 ), ( 13.4, 6.4, 1.5, .55, 1.7 ), ( 15.8, 2.6, .9, .55, 1.5 ) ]
def roof_( k ):  # what can be seen of it is built in front14.py
	k.room = 'roof'; y = SY * 3
	with k.at( T( 0, y, 0 ) ):
		for c, d in ( ( ( 3.72, -.05, 5.2 ), ( 7.66, .1, 10.4 ) ), ( ( 12.9, -.05, 2.4 ), ( 10.8, .1, 4.8 ) ), ( ( 14.5, -.05, 7.6 ), ( 7.6, .1, 5.6 ) ), ( ( 9.1, .45, .12 ), ( 18.4, .9, .24 ) ), ( ( 9.1, .45, 10.28 ), ( 18.4, .9, .24 ) ), ( ( .02, .45, 5.2 ), ( .24, .9, 10. ) ), ( ( 18.18, .45, 5.2 ), ( .24, .9, 10. ) ), ( ( 7.67, 1.375, 8.3 ), ( .24, 2.75, 4.2 ) ), ( ( 7.67, 1.375, 5.02 ), ( .24, 2.75, .52 ) ), ( ( 7.67, 2.4, 5.7 ), ( .24, .68, .84 ) ), ( ( 9.1, 1.375, 4.82 ), ( 3.1, 2.75, .12 ) ), ( ( 10.52, 1.375, 7.6 ), ( .12, 2.75, 5.6 ) ), ( ( 3., .38, 3.4 ), ( 1.1, .75, .8 ) ) ): k.solid( c, d )
		for x, z, w, d, h in ROOFS: k.solid( ( x, h / 2, z ), ( w, h, d ) )
		o = Hole( 'x', 7.55, X0, 5.30, 6.10, 0, 2.06, room='stair', into='-', hinge='r', open=0, style='panel4', lock=False, room2='roof', leaf='5a6064', handle='steel' ); doors( k, [ o ] )
def salt( k ):
	import homes; keep = homes.plan
	def open_( *a, **o ): P = keep( *a, **o ); P[ 'entry' ].o.update( lock=False, open=0, num='name_1', leaf='3a4a44' ); return P
	homes.plan = open_
	try: Q, P = homes.vik( k )
	finally: homes.plan = keep
	with k.at( T( 0, SY, 0 ) ): Q2, _ = brandt( k )
	stairs( k ); entry( k ); roof_( k ); pr = [ ( r.name, ( r.x0, 0, r.z0 ), ( r.x1, r.h, r.z1 ) ) for r in Q.values() ] + [ ( r.name, ( r.x0, SY, r.z0 ), ( r.x1, SY + r.h, r.z1 ) ) for r in Q2.values() ] + [ ( 'stair', ( X0, -SY, Z0 ), ( X1, 11.8, Z1 ) ), ( 'entry', ( X0, -SY, .40 ), ( X1, -.18, 4.75 ) ), ( 'roof', ( 0, SY * 3, 0 ), ( 18.3, SY * 3 + 3., 10.4 ) ) ]; return pr
