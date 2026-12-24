# fit.py : what a builder, a plumber and an electrician leave behind.
from things import *
def rr( w, d, r, y, x=0, z=0, n=5 ): return [ ( x + a, y, z - b ) for a, b in roundrect( w, d, r, n ) ]
def ell( w, d, y, z=0, n=36, egg=0. ): t = np.linspace( 0, 2 * np.pi, n, endpoint=False ); return [ ( w / 2 * np.cos( a ) * ( 1 - egg * ( -np.sin( a ) ) * .5 ), y, z - d / 2 * np.sin( a ) ) for a in t ]
def basin( k, mat, w, d, h, y, r=.05, rim=.012, tint=None, x=0, z=0, drain=True ):  # a sunk tub with its rim lying on a top at height y
	c = rr( .05, .05, .024, y - h + .001, x, z ); k.loft( mat, [ rr( w + rim * 2, d + rim * 2, r + rim, y, x, z ), rr( w + rim * 2 - .001, d + rim * 2 - .001, r + rim, y + .002, x, z ), rr( w + .006, d + .006, r, y + .003, x, z ), rr( w - .002, d - .002, r, y, x, z ), rr( w - .012, d - .012, r, y - h * .5, x, z ), rr( w - .026, d - .026, r, y - h + .02, x, z ), rr( w - .075, d - .075, r, y - h + .003, x, z ), c, [ ( x, y - h, z ) ] * len( c ) ], tint )
	if drain: k.lathe( 'chrome', [ ( .036, 0 ), ( .034, .002 ), ( .022, .001 ), ( .010, .002 ), ( 0, .003 ) ], 24, ( x, y - h + .0015, z ) )
def mixer( k, x, y, z, h=.26, reach=.19, ang=0 ):  # kitchen tap
	with k.at( T( x, y, z ), R( 'y', ang ) ): k.lathe( 'chrome', [ ( 0, 0 ), ( .027, 0 ), ( .027, .004 ), ( .021, .010 ), ( .020, .070 ), ( .016, .078 ), ( 0, .078 ) ], 24 ); a = np.linspace( 0, np.pi, 9 ); k.tube( 'chrome', [ ( 0, .07, 0 ), ( 0, h * .6, 0 ) ] + [ ( 0, h - reach / 2 + reach / 2 * np.sin( q ), reach / 2 - reach / 2 * np.cos( q ) ) for q in a ] + [ ( 0, h - reach / 2 - .03, reach ) ], .0105, 14, None, 3 ); k.tube( 'chrome', [ ( .018, .050, 0 ), ( .040, .056, 0 ), ( .085, .082, .004 ) ], np.linspace( .008, .0045, 9 ), 10, None, 4 )
def worktop( k, x0, x1, d, y, mat='oak', cuts=(), t=.036, tint=None ):  # cuts: ( x, z, w, d ) holes
	xs = [ x0 ]
	for x, z, w, dd in sorted( cuts ): k.box( mat, ( ( xs[ -1 ] + x - w / 2 ) / 2, y - t / 2, d / 2 ), ( x - w / 2 - xs[ -1 ], t, d ), .004, 2, tint, 'x', lm=True, skip='+x' if len( xs ) == 1 else '' ); [ k.box( mat, ( x, y - t / 2, c ), ( w, t, e ), .004, 2, tint, 'x', lm=True ) for c, e in ( ( ( z - dd / 2 ) / 2, z - dd / 2 ), ( ( z + dd / 2 + d ) / 2, d - z - dd / 2 ) ) ]; xs.append( x + w / 2 )
	k.box( mat, ( ( xs[ -1 ] + x1 ) / 2, y - t / 2, d / 2 ), ( x1 - xs[ -1 ], t, d ), .004, 2, tint, 'x', lm=True ); k.solid( ( ( x0 + x1 ) / 2, y / 2, d / 2 ), ( x1 - x0, y, d ) )
def base_unit( k, x, w, kind='door', mat=W_, tint='7f8c84', d=.56, h=.72, y=.12, knob='bar', shaker=True ):
	k.box( 'woodpaint', ( x, y + h / 2, d / 2 ), ( w - .001, h, d ), .001, 0, tint, 'y', lm=False, skip='-z' ); k.box( 'plastic', ( x, y / 2, d - .05 ), ( w, y, .014 ), 0, 0, '2a2a2a', skip='-z' ); f = d + .010
	if kind == 'door':
		n = 1 if w < .55 else 2
		for i in range( n ):
			with k.at( T( x - w / 2 + w / n * ( i + .5 ), y, f ) ): panel_door( k, mat, w / n - .004, h - .004, tint, .020, .060, knob, side=( 1 if i == 0 else -1 ), shaker=shaker, y=.002 )
	if kind == 'drawers':
		ys = [ 0, .29, .58, h ] if h > .7 else np.linspace( 0, h, 4 )
		for a, b in zip( ys[ :-1 ], ys[ 1: ] ):
			with k.at( T( x, y, f ) ): panel_door( k, mat, w - .004, b - a - .004, tint, .020, .045, None, shaker=shaker and b - a > .2, y=a + .002 ); bar( k, 0, b - .05, .010, .16, False )
	if kind == 'oven':
		k.box( 'plastic', ( x, y + .38, f ), ( w - .004, .56, .022 ), .003, 2, '0e0e10' ); k.box( 'gloss', ( x, y + .36, f + .0115 ), ( w - .06, .42, .003 ), .001, 1, '08080a' ); k.tube( 'steel', [ ( x - .23, y + .60, f + .01 ), ( x - .23, y + .60, f + .045 ), ( x + .23, y + .60, f + .045 ), ( x + .23, y + .60, f + .01 ) ], .008, 12, None, 1 ); k.box( 'steel', ( x, y + .66 + .028, f ), ( w - .004, .064, .022 ), .002, 1 ); pic_at( k, 'panel_oven', .22, .06, x, y + .688, f + .0116, mat='screen' ); k.box( mat, ( x, y + .045, f ), ( w - .004, .085, .020 ), .002, 1, tint, 'x' )
		for s in ( -.22, -.16, .16, .22 ): k.cyl( 'plastic', ( x + s, y + .688, f + .022 ), .019, .024, 'z', 24, '1a1a1c' )
def wall_unit( k, x, w, y=1.45, h=.72, d=.33, mat=W_, tint='7f8c84', shaker=True, n=None, glass=False ):
	k.box( 'woodpaint', ( x, y + h / 2, d / 2 ), ( w - .001, h, d ), .001, 0, tint, 'y', lm=True, skip='-z' ); n = n or ( 1 if w < .5 else 2 )
	for i in range( n ):
		with k.at( T( x - w / 2 + w / n * ( i + .5 ), y, d + .010 ) ): panel_door( k, mat, w / n - .004, h - .004, tint, .020, .058, None, shaker=shaker, y=.002 ); bar( k, ( 1 if i == 0 else -1 ) * ( w / n / 2 - .030 ), .12, .010 )
	k.solid( ( x, y + h / 2, d / 2 ), ( w, h, d ) )
def hob( k, x, y, z, w=.58, d=.51 ): k.box( 'gloss', ( x, y + .003, z ), ( w, .006, d ), .002, 2, '08080a', lm=False ); [ k.lathe( 'plastic', [ ( r + .0015, 0 ), ( r - .0015, .0002 ) ], 48, ( x + a, y + .0062, z + b ), '6a6a6c' ) for a, b, r in ( ( -.15, .11, .09 ), ( .15, .11, .072 ), ( -.15, -.12, .072 ), ( .15, -.12, .10 ) ) ]
def hood( k, x, y=1.55, w=.60, top=2.7 ): k.loft( 'steel', [ rr( w, .48, .004, y, x, .25, 2 ), rr( w, .48, .004, y + .05, x, .25, 2 ), rr( .30, .28, .004, y + .26, x, .15, 2 ), rr( .30, .28, .004, top, x, .15, 2 ) ] ); k.box( 'steel', ( x, y + .001, .25 ), ( w - .02, .002, .46 ), 0, 0, '6a6a6a' ); spots( k, x, y ); k.box( 'steel', ( x, y + .026, .492 ), ( .2, .018, .004 ), .001, 1, '3a3a3a' )
def spots( k, x, y ):
	with lamp( k, 'hood' ): [ ( glow( k, 'bulb', [ ( 0, y - .003 ), ( .026, y - .003 ), ( .030, y ) ], 9000, 3000, 20, ( x + s, 0, .30 ) ), k.light( ( x + s, y - .006, .30 ), 90, 3000, .024, 'baked', ( 0, -1, 0 ), 62 ) ) for s in ( -.16, .16 ) ]
def fridge( k, w=.60, h=1.86, d=.62, tint='d9d8d2', notes=True ):
	k.box( 'enamel', ( 0, .03 + ( h - .03 ) / 2, d / 2 - .03 ), ( w, h - .03, d - .06 ), .006, 2, tint, col=True, lm=True )
	for y0, y1 in ( ( .035, .70 ), ( .708, h ) ): k.box( 'enamel', ( 0, ( y0 + y1 ) / 2, d - .025 ), ( w, y1 - y0, .055 ), .010, 3, tint, lm=True )
	for y in ( .52, .90 ): k.tube( 'steel', [ ( w / 2 - .05, y - .13, d ), ( w / 2 - .05, y - .12, d + .035 ), ( w / 2 - .05, y + .12, d + .035 ), ( w / 2 - .05, y + .13, d ) ], .008, 12, None, 3 )
	if notes:
		for n, w_, h_, x, y, a in ( ( 'kid_0', .24, .18, -.10, 1.44, -3 ), ( 'kid_2', .20, .15, -.13, 1.22, 4 ), ( 'note_0', .075, .075, .08, 1.28, -6 ), ( 'calendar', .15, .19, .10, 1.56, 1 ), ( 'photo_0', .10, .073, .11, 1.12, 5 ), ( 'kid_3', .16, .12, -.16, 1.04, -2 ) ):
			pic_at( k, n, w_, h_, x, y, d + .0032, R( 'z', a ) ); k.cyl( 'plastic', ( x + .004, y + h_ / 2 - .012, d + .007 ), .011, .007, 'z', 18, [ 'b8322a', '2a5a9a', 'd8a028', '2f7a44' ][ int( abs( x * 1000 ) ) % 4 ] )
def kettle( k ): k.lathe( 'plastic', [ ( 0, 0 ), ( .078, 0 ), ( .080, .003 ), ( .080, .020 ), ( .074, .024 ), ( 0, .024 ) ], 32, tint='17171a' ); k.lathe( 'steel', [ ( .074, .024 ), ( .077, .028 ), ( .074, .10 ), ( .062, .19 ), ( .058, .205 ), ( .050, .212 ), ( .012, .216 ), ( .010, .225 ), ( .013, .232 ), ( 0, .236 ) ], 40 ); k.tube( 'plastic', [ ( .058, .20, 0 ), ( .11, .205, 0 ), ( .125, .16, 0 ), ( .118, .09, 0 ), ( .080, .055, 0 ) ], .011, 10, '17171a', 6, flat=1.3 ); k.tube( 'steel', [ ( -.058, .15, 0 ), ( -.078, .175, 0 ), ( -.092, .195, 0 ) ], np.linspace( .020, .011, 9 ), 12, None, 4 )
def toaster( k, tint='b23a30' ): k.box( 'enamel', ( 0, .105, 0 ), ( .30, .17, .17 ), .035, 4, tint, lm=False ); [ k.box( 'iron', ( 0, .1902, z ), ( .20, .002, .026 ), .0005, 0, '0a0a0a' ) for z in ( -.03, .03 ) ]; k.box( 'plastic', ( 0, .012, 0 ), ( .29, .024, .16 ), .004, 1, '141416' ); k.box( 'plastic', ( .155, .12, 0 ), ( .022, .018, .04 ), .004, 2, '141416' ); k.cyl( 'chrome', ( .152, .06, .03 ), .014, .012, 'x', 18 )
def knives( k ):
	with k.at( R( 'x', -14 ) ): k.box( 'walnut', ( 0, .11, 0 ), ( .10, .21, .13 ), .006, 2, None, 'y' ); [ ( k.box( 'plastic', ( x, .255 + z * .4, z ), ( .016, .09, .024 ), .005, 2, '121214' ), k.cyl( 'steel', ( x, .255 + z * .4 + .02, z ), .003, .0168, 'x', 8 ) ) for x in ( -.028, 0, .028 ) for z in ( -.035, .015 ) ]
def board( k, w=.38, d=.24 ): k.box( 'beech', ( 0, .010, 0 ), ( w, .020, d ), .006, 3, None, 'x' )
def rack( k ):  # dishes drying
	for z in ( -.13, .13 ): k.tube( 'chrome', [ ( -.21, .012, z ), ( .21, .012, z ), ( .21, .11, z ), ( -.21, .11, z ), ( -.21, .012, z ) ], .003, 8, None, 1 )
	[ k.tube( 'chrome', [ ( x, .11, -.13 ), ( x, .02, -.10 ), ( x, .02, .10 ), ( x, .11, .13 ) ], .0022, 6, None, 3 ) for x in np.linspace( -.20, .20, 13 ) ]
	for i in range( 6 ):
		with k.at( T( -.16 + i * .034, .145, -.01 ), R( 'z', -82 ), T( 0, 0, 0 ) ): plate( k, .11 if i > 1 else .13 )
	with k.at( T( .12, .115, .05 ), R( 'z', 178 ) ): mug( k, '4a6a7a' )
	with k.at( T( .14, .115, -.06 ), R( 'z', 182 ) ): mug( k, 'c8b088' )
def towel( k, x, y, z, w=.32, L=.62, tint='b8b4a8', stripes=True, r=.008, seed=0, off=.06, mat='linen' ):  # over a rail along x at height y
	n, m = 34, 60; u, v = np.meshgrid( np.linspace( -w / 2, w / 2, n ), np.linspace( -L / 2, L / 2, m ) ); rg = np.random.default_rng( seed ); P = np.stack( [ u * ( 1 - .03 * np.cos( v * 9 ) ), np.full_like( u, r + .006 ) + .004 * np.sin( u * 40 + seed ), v + off ], -1 ); Q = fall( P, None, [ pcap( ( -1, 0, 0 ), ( 1, 0, 0 ), r ), pbox( ( 0, -.5, -.545 ), ( 2, 2, .5 ), .002 ) ], steps=260, bend=.10, thick=.0045, fric=.9, damp=2.5 )
	assert np.asarray( Q ).reshape( -1, 3 )[ :, 1 ].min() > -L, 'the towel slid off its rail'
	with k.at( T( x, y, z ) ): k.cloth( mat, Q, .003, tint )
def radiator( k, w=1.2, h=.55, y=.14 ):  # steel panel radiator with pressed channels
	n = int( w / .0333 ); u = np.linspace( 0, 1, n * 8 + 1 ); d = .006 * np.clip( np.sin( u * n * 2 * np.pi ) * 1.8, -1, 1 ); xs = -w / 2 + u * w
	for z0, s in ( ( .085, 1 ), ( .035, -1 ) ): P = np.stack( [ np.stack( [ xs, np.full_like( xs, yy ), z0 + s * ( .006 + d * f ) ], -1 ) for yy, f in ( ( y, 0 ), ( y + .03, 0 ), ( y + .05, 1 ), ( y + h * .5, 1 ), ( y + h - .05, 1 ), ( y + h - .03, 0 ), ( y + h, 0 ) ) ] ); k.grid( 'enamel', P, tint='dfddd4', lm=False )
	[ k.box( 'enamel', ( s * ( w / 2 + .002 ), y + h / 2, .06 ), ( .004, h, .075 ), .001, 1, 'dfddd4' ) for s in ( 1, -1 ) ]; [ k.box( 'enamel', ( 0, y + h - .003, z ), ( w, .003, .006 ), 0, 0, 'dfddd4' ) for z in np.linspace( .028, .092, 6 ) ]; [ k.box( 'enamel', ( x, y + h - .004, .06 ), ( .004, .005, .07 ), 0, 0, 'dfddd4' ) for x in np.linspace( -w / 2, w / 2, max( 3, int( w / .05 ) ) ) ]
	for s in ( 1, -1 ): k.tube( 'enamel', [ ( s * ( w / 2 + .03 ), 0, .06 ), ( s * ( w / 2 + .03 ), y + ( .03 if s < 0 else h - .06 ), .06 ), ( s * ( w / 2 ), y + ( .035 if s < 0 else h - .055 ), .06 ) ], .0085, 10, 'dfddd4', 3 ); k.lathe( 'enamel', [ ( .022, 0 ), ( .020, .004 ), ( .009, .008 ), ( 0, .008 ) ], 16, ( s * ( w / 2 + .03 ), 0, .06 ), 'dfddd4' )
	k.cyl( 'plastic', ( w / 2 + .03, y + h - .010, .06 ), .022, .075, 'y', 20, 'eceae4' ); k.cyl( 'chrome', ( w / 2 + .03, y + h - .055, .06 ), .012, .03, 'y', 6 ); k.solid( ( 0, y + h / 2, .06 ), ( w + .08, h, .09 ) )
def switch( k, n=1, tint='e2dfd6' ): k.box( 'plastic', ( 0, 0, .005 ), ( .082, .082 * n - .002 * ( n - 1 ), .010 ), .003, 2, tint ); [ k.box( 'plastic', ( 0, ( i - ( n - 1 ) / 2 ) * .072, .0115 ), ( .060, .060, .006 ), .002, 2, tint ) for i in range( n ) ]
def socket( k, tint='e2dfd6' ): k.box( 'plastic', ( 0, 0, .005 ), ( .082, .082, .010 ), .003, 2, tint ); k.lathe( 'plastic', [ ( .027, .0102 ), ( .022, .0104 ), ( .021, .002 ), ( 0, .002 ) ], 24, ( 0, 0, 0 ), 'b8b4aa', ax='z' ); [ k.cyl( 'iron', ( s * .0095, 0, .0025 ), .0026, .002, 'z', 8, '0a0a0a' ) for s in ( 1, -1 ) ]
# ---- bath
def bathtub( k, w=1.62, d=.74, h=.56, wall=True ):
	r = .06; k.loft( 'enamel', [ rr( w, d, .012, 0, 0, d / 2 ), rr( w, d, .012, h - .03, 0, d / 2 ), rr( w, d, .02, h - .006, 0, d / 2 ), rr( w - .008, d - .008, .03, h, 0, d / 2 ), rr( w - .10, d - .11, .13, h, 0, d / 2 ), rr( w - .115, d - .125, .13, h - .008, 0, d / 2 ), rr( w - .20, d - .18, .14, h - .20, -.01, d / 2 ), rr( w - .34, d - .24, .14, .17, -.02, d / 2 ), rr( w - .46, d - .34, .12, .135, -.02, d / 2 ), rr( .2, .1, .04, .128, -.3, d / 2 ), [ ( -.3, .127, d / 2 ) ] * 20 ], 'e6e5e0', lm=False ); k.lathe( 'chrome', [ ( .034, 0 ), ( .030, .003 ), ( .012, .002 ), ( 0, .003 ) ], 20, ( -w / 2 + .32, .134, d / 2 ) ); k.solid( ( 0, h / 2, d / 2 ), ( w, h, d ) )
	with k.at( T( -w / 2 + .02, .82, d / 2 ), R( 'y', 90 ) ): k.cyl( 'chrome', ( 0, 0, .035 ), .024, .26, 'x', 20 ); [ k.cyl( 'chrome', ( s * .145, 0, .035 ), .027, .04, 'x', 20 ) for s in ( 1, -1 ) ]; k.tube( 'chrome', [ ( 0, -.01, .04 ), ( 0, -.03, .10 ), ( 0, -.05, .16 ) ], .013, 12, None, 4 ); [ k.cyl( 'chrome', ( s * .075, 0, .01 ), .03, .012, 'z', 20 ) for s in ( 1, -1 ) ]; k.tube( 'chrome', [ ( .16, .20, .015 ), ( .16, 1.15, .015 ) ], .010, 12, None, 1 ); k.tube( 'chrome', [ ( 0, -.02, .05 ), ( .02, -.16, .09 ), ( .12, -.10, .09 ), ( .17, .30, .06 ), ( .165, .85, .05 ), ( .16, 1.02, .055 ) ], .0065, 10, None, 10 ); k.lathe( 'chrome', [ ( 0, 0 ), ( .046, .002 ), ( .048, .008 ), ( .030, .020 ), ( .012, .03 ), ( .011, .14 ), ( 0, .14 ) ], 28, ( .16, 1.0, .09 ) )
def shower_curtain( k, w=1.62, z=.70, y=2.05, tint='dfe2dc', seed=3 ): k.tube( 'chrome', [ ( -w / 2, y, z ), ( w / 2, y, z ) ], .011, 12, None, 1 ); [ k.lathe( 'chrome', [ ( .026, 0 ), ( .024, .006 ), ( .012, .008 ) ], 18, ( s * w / 2, y, z ), ax='x' ) if s < 0 else None for s in ( 1, -1 ) ]
def toilet( k ):
	n = 40; k.loft( 'enamel', [ ell( .22, .30, 0, .30, n, .1 ), ell( .23, .32, .02, .30, n, .1 ), ell( .22, .34, .12, .32, n, .1 ), ell( .26, .42, .24, .37, n, .15 ), ell( .35, .52, .35, .40, n, .18 ), ell( .365, .54, .385, .41, n, .18 ), ell( .365, .54, .395, .41, n, .18 ), ell( .355, .53, .400, .41, n, .18 ) ], 'e6e5e0' ); seat = [ ell( .37, .46, .402, .45, n, .18 ), ell( .374, .464, .408, .45, n, .18 ), ell( .37, .46, .418, .45, n, .18 ), ell( .35, .44, .421, .45, n, .18 ) ]; k.loft( 'plastic', seat + [ [ ( 0, .422, .45 ) ] * n ], 'e9e8e3' ); k.loft( 'plastic', [ ell( .368, .458, .424, .449, n, .18 ), ell( .372, .462, .430, .449, n, .18 ), ell( .366, .456, .441, .449, n, .18 ), ell( .33, .42, .446, .449, n, .18 ), [ ( 0, .449, .449 ) ] * n ], 'e9e8e3' ); k.box( 'enamel', ( 0, .58, .10 ), ( .38, .36, .18 ), .022, 4, 'e6e5e0', lm=False ); k.box( 'enamel', ( 0, .776, .10 ), ( .392, .035, .192 ), .012, 3, 'e6e5e0' ); k.lathe( 'chrome', [ ( .020, 0 ), ( .020, .005 ), ( .016, .008 ), ( 0, .008 ) ], 24, ( 0, .794, .10 ) ); k.box( 'enamel', ( 0, .38, .15 ), ( .30, .10, .16 ), .03, 3, 'e6e5e0' ); k.solid( ( 0, .3, .35 ), ( .38, .6, .66 ) )
def washbasin( k, w=.58, d=.45, y=.84, cab=True, tint='5f6f72' ):
	k.loft( 'enamel', [ rr( w - .10, d - .08, .06, y - .13, 0, d / 2 - .01 ), rr( w - .02, d - .01, .05, y - .05, 0, d / 2 ), rr( w, d, .045, y - .01, 0, d / 2 ), rr( w - .003, d - .003, .045, y - .002, 0, d / 2 ), rr( w - .012, d - .012, .043, y, 0, d / 2 ), rr( w - .09, d - .16, .10, y - .001, 0, d / 2 + .035 ), rr( w - .11, d - .18, .10, y - .012, 0, d / 2 + .035 ), rr( w - .20, d - .24, .09, y - .09, 0, d / 2 + .03 ), rr( w - .34, d - .32, .05, y - .115, 0, d / 2 + .02 ), [ ( 0, y - .118, d / 2 + .02 ) ] * 20 ], 'e6e5e0' ); k.lathe( 'chrome', [ ( .030, 0 ), ( .026, .003 ), ( .010, .002 ), ( 0, .004 ) ], 20, ( 0, y - .1165, d / 2 + .02 ) )
	with k.at( T( 0, y, .055 ) ): k.lathe( 'chrome', [ ( 0, 0 ), ( .026, 0 ), ( .026, .004 ), ( .021, .010 ), ( .020, .085 ), ( .017, .095 ), ( 0, .097 ) ], 24 ); k.tube( 'chrome', [ ( 0, .055, .01 ), ( 0, .075, .06 ), ( 0, .070, .115 ), ( 0, .058, .122 ) ], .011, 12, None, 5 ); k.tube( 'chrome', [ ( 0, .098, 0 ), ( 0, .108, .02 ), ( 0, .120, .075 ) ], np.linspace( .009, .005, 9 ), 10, None, 4 )
	if cab: k.box( W_, ( 0, .42, d / 2 - .03 ), ( w - .06, .56, d - .08 ), .002, 1, tint, 'y' ); [ panel( k, s, w, d, tint ) for s in ( -1, 1 ) ]
	else: k.tube( 'chrome', [ ( 0, y - .12, d / 2 ), ( 0, y - .28, d / 2 ), ( 0, y - .34, d / 2 - .05 ), ( 0, y - .28, .08 ), ( 0, y - .27, 0 ) ], .016, 12, None, 5 )
	k.solid( ( 0, .45, d / 2 ), ( w, .8, d ) )
def panel( k, s, w, d, tint ):
	with k.at( T( s * ( w - .06 ) / 4, .145, d - .062 ) ): panel_door( k, W_, ( w - .06 ) / 2 - .004, .55, tint, .018, .05, 'chrome', side=-s )
def mirror_cabinet( k, w=.58, h=.66, y=1.28 ): k.box( W_, ( 0, y + h / 2, .065 ), ( w, h, .13 ), .002, 1, 'e0ded6', 'y', lm=False ); [ k.box( 'mirror', ( s * w / 4, y + h / 2, .134 ), ( w / 2 - .003, h - .002, .005 ), .002, 1 ) for s in ( 1, -1 ) ]; k.box( 'plastic', ( 0, y + h + .025, .09 ), ( w * .8, .035, .06 ), .006, 2, 'e0ded6' ); mirror_light( k, w, y + h )
def mirror_light( k, w, y ):
	with lamp( k, 'mirror' ): n = 9; q = np.linspace( np.pi * 1.02, np.pi * 1.98, n ); r = .016; t = black( 3200 ); k.grid( 'opal', np.stack( [ np.stack( [ np.linspace( -w * .38, w * .38, 6 ), np.full( 6, y + .010 + r * np.sin( a ) ), np.full( 6, .10 - r * np.cos( a ) ) ], -1 ) for a in q ] ), tint=tuple( t / t.max() ), edge=np.full( n * 6, G_( 5200 ) ), flip=True ); k.light( ( 0, y - .012, .112 ), 420, 3200, .02, 'baked', ( 0, -.75, .66 ), 90, shape=[ w * .37, .014 ] )
def washer( k, tint='e2e2df' ): k.box( 'enamel', ( 0, .425, .29 ), ( .60, .85, .57 ), .010, 3, tint, col=True, lm=True ); pic_at( k, 'panel_washer', .57, .10, 0, .785, .5762 ); k.cyl( 'plastic', ( -.02, .785, .583 ), .026, .018, 'z', 28, 'c8c8c6' ); k.lathe( 'plastic', [ ( .215, 0 ), ( .213, .018 ), ( .195, .030 ), ( .165, .032 ), ( .155, .026 ) ], 48, ( 0, .44, .574 ), 'c9cacb', ax='z' ); k.lathe( 'gloss', [ ( .156, .026 ), ( .13, .008 ), ( .10, -.004 ), ( 0, -.012 ) ], 40, ( 0, .44, .574 ), '101214', ax='z' ); k.box( 'plastic', ( .19, .44, .604 ), ( .03, .10, .014 ), .005, 2, 'c9cacb' )
def rail( k, w=.5, y=1.2, z=.06 ): k.tube( 'chrome', [ ( -w / 2, y, 0 ), ( -w / 2, y, z ), ( w / 2, y, z ), ( w / 2, y, 0 ) ], .008, 12, None, 1 )
def roll( k ): k.cyl( 'chrome', ( -.075, 0, .03 ), .012, .06, 'z', 14 ); k.tube( 'chrome', [ ( -.075, 0, .055 ), ( .07, 0, .055 ) ], .005, 8, None, 1 ); k.cyl( 'paperplain', ( 0, -.030, .058 ), .052, .10, 'x', 32, 'e8e6e0' ); u, v = np.meshgrid( np.linspace( -.05, .05, 4 ), np.linspace( 0, 1, 8 ) ); k.cloth( 'paperplain', np.stack( [ u, -.03 - v * .12, .110 + .006 * np.sin( v * 3 ) ], -1 )[ ::-1 ], .0008, 'e8e6e0' )
def soap( k, name='soap_0', tint='e8ece8', h=.17, w=.065 ): k.box( 'plastic', ( 0, h * .4, 0 ), ( w, h * .8, w * .62 ), .014, 4, tint ); pic_at( k, name, w * .74, h * .55, 0, h * .42, w * .31 + .0006 ); k.cyl( 'plastic', ( 0, h * .83, 0 ), .012, .02, seg=16, tint='f0f0ee' ); k.cyl( 'plastic', ( 0, h * .92, 0 ), .005, .03, seg=10, tint='f0f0ee' ); k.tube( 'plastic', [ ( 0, h, -.004 ), ( 0, h * 1.01, .02 ), ( 0, h * .985, .040 ) ], .006, 8, 'f0f0ee', 3 )
# ---- holes in walls. The hole runs along x, is w wide, the wall fills z from -t to 0, the room is at +z
def window( k, w, h, t, y, bars=( 1, 2 ), tint='dcd9cf', sill='marble', blind=None, rad=True, cur=None, ch=2.62, seed=0, lace=False, handle=True, swing={} ):  # y: height of the sill
	zf = -t * .55; fr = .062; k.sweep( W_, [ ( 0, -.045 ), ( fr, -.045 ), ( fr, -.045 ), ( fr, .018 ), ( fr - .012, .024 ), ( fr - .012, .024 ), ( fr - .012, .034 ), ( 0, .034 ) ], [ ( -w / 2, y, zf ), ( w / 2, y, zf ), ( w / 2, y + h, zf ), ( -w / 2, y + h, zf ) ], closed=True, tint=tint, up=( 0, 0, 1 ), ends=False ); n = bars[ 0 ] + 1; iw = w - 2 * fr; sw = iw / n; sf = .052
	for i in range( bars[ 0 ] ): x = -iw / 2 + sw * ( i + 1 ); k.box( W_, ( x, y + h / 2, zf + .006 ), ( .044, h - 2 * fr, .070 ), .004, 2, tint, 'y' )
	for i in range( n ):
		x = -iw / 2 + sw * ( i + .5 ); w2 = sw - ( .022 if n > 1 else 0 ) - .008; h2 = h - 2 * fr - .008; y2 = y + fr + .004; x += ( .011 if i == 0 and n > 1 else -.011 if i == n - 1 and n > 1 else 0 ); zs = zf + .012; M0 = k.M; k.M = k.M @ T( x + ( -w2 / 2 if i < n / 2 else w2 / 2 ), 0, zs ) @ R( 'y', swing.get( i, 0 ) * ( 1 if i < n / 2 else -1 ) ) @ T( -x - ( -w2 / 2 if i < n / 2 else w2 / 2 ), 0, -zs ) if swing.get( i ) else k.M; k.sweep( W_, [ ( 0, -.024 ), ( sf, -.024 ), ( sf, -.024 ), ( sf, .010 ), ( sf - .010, .020 ), ( sf - .010, .020 ), ( sf - .014, .026 ), ( .004, .026 ), ( 0, .022 ), ( 0, .022 ), ( 0, -.024 ) ], [ ( x - w2 / 2, y2, zs ), ( x + w2 / 2, y2, zs ), ( x + w2 / 2, y2 + h2, zs ), ( x - w2 / 2, y2 + h2, zs ) ], closed=True, tint=tint, up=( 0, 0, 1 ), ends=False ); gw, gh = w2 - 2 * sf, h2 - 2 * sf
		for j in range( bars[ 1 ] ): k.box( W_, ( x, y2 + sf + gh * ( j + 1 ) / ( bars[ 1 ] + 1 ) if bars[ 1 ] > 1 else y2 + sf + gh * .68, zs ), ( gw + .004, .024, .036 ), .004, 2, tint, 'x' )
		k.poly( 'window', [ ( -gw / 2, -gh / 2 ), ( gw / 2, -gh / 2 ), ( gw / 2, gh / 2 ), ( -gw / 2, gh / 2 ) ], ( x, y2 + h2 / 2, zs - .002 ), ( 1, 0, 0 ), ( 0, 1, 0 ), ( 0, 0, 1 ), uvr=False ); k.mark( 'pane', ( x, y2 + h2 / 2, zs - .002 ), w=float( gw ), h=float( gh ), glass='window', thick=.004, door=None )
		if handle: s = 1 if i < n / 2 else -1; hx = x + s * ( w2 / 2 - sf / 2 ) if n > 1 else x + w2 / 2 - sf / 2; k.box( 'brass', ( hx, y + h * .46, zs + .029 ), ( .018, .07, .006 ), .003, 2 ); k.tube( 'brass', [ ( hx, y + h * .46, zs + .03 ), ( hx, y + h * .46, zs + .05 ), ( hx, y + h * .46 - .03, zs + .054 ), ( hx, y + h * .46 - .10, zs + .050 ) ], .0062, 10, None, 4 )
		k.M = M0
	d = t + zf - .034 if False else ( -zf - .034 ); k.box( sill, ( 0, y - .012, ( zf + .034 + .035 ) / 2 + 0 ), ( w + .10, .024, -zf - .034 + .035 ), .005, 2, 'cfcac0' if sill == W_ else None, 'x', lm=True, skip='-z' )
	if rad:
		with k.at( T( 0, 0, 0 ) ): radiator( k, min( w * .92, 1.5 ), min( .56, y - .24 ), .12 )
	if cur:
		zc_ = .155 if rad and w * .92 > w - .30 else .095   # clear of the radiator below
		yr = ch - .16; W = w / 2 + .30; k.tube( 'brass' if seed % 2 else 'iron', [ ( -W, yr, zc_ ), ( W, yr, zc_ ) ], .011, 14, None if seed % 2 else '1c1c1e', 1 ); [ k.lathe( 'brass' if seed % 2 else 'iron', [ ( 0, 0 ), ( .013, .002 ), ( .021, .02 ), ( .015, .038 ), ( 0, .045 ) ], 20, ( s * W, yr, zc_ ), None if seed % 2 else '1c1c1e', 'x' ) if s > 0 else None for s in ( 1, -1 ) ]; [ k.tube( 'iron', [ ( s * ( W - .10 ), yr, 0 ), ( s * ( W - .10 ), yr, zc_ ) ], .006, 8, '1c1c1e', 1 ) for s in ( 1, -1 ) ]
		for s, o in ( ( -1, cur[ 1 ] ), ( 1, cur[ 2 ] if len( cur ) > 2 else cur[ 1 ] ) ): a, b = ( -W + .03, -W + .03 + ( W - .03 ) * o ) if s < 0 else ( W - .03 - ( W - .03 ) * o, W - .03 ); curtain( k, 'curtain', W * 1.9, yr - .05, a, b, cur[ 0 ], seed * 2 + ( s > 0 ), 110, 52, yr - .022, z=zc_, amp=.034 )
	if lace: k.tube( 'chrome', [ ( -w / 2 + .01, y + h * .62, zf + .09 ), ( w / 2 - .01, y + h * .62, zf + .09 ) ], .004, 8, None, 1 ); curtain( k, 'lace', w * 1.7, h * .60 - .02, -w / 2 + .02, w / 2 - .02, 'e6e2d6', seed + 50, 120, 34, y + h * .62, z=zf + .09, amp=.012, folds=int( w / .055 ) )
def reveal( k, w, h, t, y, mat='plaster', tint='d8d4c8', bottom=False, z1=0., den=1. ):  # inner sides of a hole
	for s in ( 1, -1 ): k.poly( mat, [ ( -t, 0 ), ( z1, 0 ), ( z1, h ), ( -t, h ) ], ( s * w / 2, y, 0 ), ( 0, 0, 1 ), ( 0, 1, 0 ), ( -s, 0, 0 ), tint, lm=True, den=den )
	k.poly( mat, [ ( -w / 2, -t ), ( w / 2, -t ), ( w / 2, z1 ), ( -w / 2, z1 ) ], ( 0, y + h, 0 ), ( 1, 0, 0 ), ( 0, 0, 1 ), ( 0, -1, 0 ), tint, lm=True, den=den )
	if bottom: k.poly( mat, [ ( -w / 2, -t ), ( w / 2, -t ), ( w / 2, z1 ), ( -w / 2, z1 ) ], ( 0, y, 0 ), ( 1, 0, 0 ), ( 0, 0, 1 ), ( 0, 1, 0 ), tint, lm=True, den=den )
ARCH = [ ( 0, 0 ), ( .012, 0 ), ( .018, .006 ), ( .018, .018 ), ( .013, .024 ), ( .013, .058 ), ( .018, .064 ), ( .018, .076 ), ( .012, .082 ), ( 0, .082 ) ]
def door_frame( k, w, h, t, tint='d6d2c6', mat=W_, sides=( 1, 1 ), thr='oak' ):  # lining and architraves; clear opening w x h
	for s in ( 1, -1 ): k.box( mat, ( s * ( w / 2 + .012 ), h / 2, -t / 2 ), ( .024, h, t + .004 ), .002, 1, tint, 'y', lm=True )
	k.box( mat, ( 0, h + .012, -t / 2 ), ( w + .048, .024, t + .004 ), .002, 1, tint, 'x', lm=False ); [ k.box( mat, ( s * ( w / 2 - .006 ), h / 2, -t + .055 ), ( .012, h, .035 ), .002, 1, tint, 'y' ) for s in ( 1, -1 ) ]; k.box( mat, ( 0, h - .006, -t + .055 ), ( w, .012, .035 ), .002, 1, tint, 'x' )
	for sd, z, f in ( ( 0, 0, 1 ), ( 1, -t, -1 ) ):
		if not sides[ sd ]: continue
		q = [ ( w / 2 + .012, 0, z ), ( w / 2 + .012, h + .012, z ), ( -w / 2 - .012, h + .012, z ), ( -w / 2 - .012, 0, z ) ]; pr = [ ( b, a ) for a, b in ARCH ][ ::-1 ]; k.sweep( mat, pr if f > 0 else pr, q[ ::-1 ] if f > 0 else q, tint=tint, up=( 0, 0, f ) )
	if thr: k.box( thr, ( 0, .006, -t / 2 ), ( w, .012, t + .01 ), .005, 2, None, 'x' )
def door_leaf( k, w, h, style='panel4', tint='d6d2c6', mat=W_, t=.040, handle='brass', num=None, spy=False ):  # hinge at 0, runs to +x, faces both ways, z middle 0
	st, mid = .105, .20
	if style == 'flush': k.box( mat, ( w / 2, h / 2, 0 ), ( w, h, t ), .003, 2, tint, 'y', lm=False )
	else:
		[ k.box( mat, ( x, h / 2, 0 ), ( st, h, t ), .003, 2, tint, 'y', lm=False, sub=.3 ) for x in ( st / 2, w - st / 2 ) ]; rows = { 'panel4': [ ( .0, .20 ), ( .84, .84 + mid ), ( h - st, h ) ], 'panel2': [ ( 0, .20 ), ( .95, 1.10 ), ( h - st, h ) ], 'glass': [ ( 0, .20 ), ( .84, .98 ), ( h - st, h ) ] }[ style ]; iw = w - 2 * st; [ k.box( mat, ( w / 2, ( a + b ) / 2, 0 ), ( iw + .001, b - a, t ), .003, 2, tint, 'x', lm=False ) for a, b in rows ]; cols = [ ( st, st + iw / 2 - st / 2 ), ( st + iw / 2 + st / 2, w - st ) ] if style == 'panel4' else [ ( st, w - st ) ]
		for ( _, a ), ( b, _ ) in zip( rows[ :-1 ], rows[ 1: ] ):
			if style == 'panel4': k.box( mat, ( w / 2, ( a + b ) / 2, 0 ), ( st, b - a + .001, t ), .003, 2, tint, 'y', lm=False )
			for x0, x1 in cols:
				cxy = ( ( x0 + x1 ) / 2, ( a + b ) / 2 ); pw, ph = x1 - x0, b - a
				if style == 'glass' and a > .9: k.mark( 'pane', ( *cxy, 0 ), w=float( pw + .004 ), h=float( ph + .004 ), glass='frost', thick=.005, door=k.dyn )
				else: k.box( mat, ( *cxy, 0 ), ( pw + .002, ph + .002, t - .026 ), 0, 0, tint, 'y', lm=False ); k.box( mat, ( *cxy, 0 ), ( pw - .07, ph - .07, t - .012 ), .009, 2, tint, 'y', lm=False )
				for f in ( 1, -1 ): q = [ ( x0, a, f * ( t / 2 - .006 ) ), ( x1, a, f * ( t / 2 - .006 ) ), ( x1, b, f * ( t / 2 - .006 ) ), ( x0, b, f * ( t / 2 - .006 ) ) ]; k.sweep( mat, [ ( .016, -.008 ), ( .012, -.001 ), ( .006, .004 ), ( 0, .005 ) ], q if f > 0 else q[ ::-1 ], closed=True, tint=tint, up=( 0, 0, f ), ends=False )
	for f in ( 1, -1 ):
		x = w - .055; k.box( handle, ( x, 1.02, f * ( t / 2 + .003 ) ), ( .038, .20, .006 ), .003, 2, lm=False ); k.tube( handle, [ ( x, 1.06, f * t / 2 ), ( x, 1.06, f * ( t / 2 + .042 ) ), ( x - .018, 1.06, f * ( t / 2 + .052 ) ), ( x - .115, 1.058, f * ( t / 2 + .050 ) ) ], .0088, 12, None, 4 ); k.cyl( handle, ( x, .965, f * ( t / 2 + .007 ) ), .009, .006, 'z', 16 )
	[ k.cyl( handle, ( -.004, y, t / 2 + .001 ), .0075, .09, seg=12 ) for y in ( .24, h - .24 ) ]
	if spy: k.lathe( handle, [ ( .011, 0 ), ( .010, .004 ), ( .006, .005 ) ], 18, ( w / 2, 1.52, t / 2 ), ax='z' )
	if num: pic_at( k, num, .085, .019, w / 2, 1.44, t / 2 + .003 ); k.box( handle, ( w / 2, 1.44, t / 2 + .001 ), ( .095, .028, .003 ), .001, 1, lm=False )
heavy( globals(), dict( kettle=( 1.3, 'plastic' ), toaster=( 1.7, 'metal' ), knives=( 1.9, 'wood' ), board=( .85, 'wood' ), soap=( .31, 'plastic' ), towel=( .35, 'cloth', 'one', 'hang' ) ) )
