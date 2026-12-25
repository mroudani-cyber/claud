# fleet.py : what drives in Mission 2 and after: the Percheron ( his motorcycle ), the hauler that brings it, Halberd's gun truck, the Directorate's tank. Each is made of parts that turn on their own ( wheels, forks, doors, turret )
# front to +x, right to +z, wheels on y = 0; written out turned to +z like everybody else in the engine.   python3 fleet.py [names] -> game/world/fleet.json .bin
from wheels import *; from wheels import _in
from clay import Clay; from kit import spline
import time, sys
OL, BK, ST, DK = '3c4034', '17181a', '8c8f92', '2a2c2e'
class Rig:
	def __init__( s, seed ): s.parts = {}; s.seed = seed; s.meta = {}
	def part( s, name, pivot=( 0, 0, 0 ), axis=( 0, 0, 1 ), up='', **o ): k = fat( Kit( s.seed + len( s.parts ) ) ); k.room = 'out'; s.parts[ name ] = dict( k=k, pivot=pivot, axis=axis, up=up, **o ); return k
def fat( s ):  # a pipe may change its thickness along the way: the numbers are spread over the finer line
	old = s.tube
	def tube( mat, pts, r, seg=10, tint=None, smooth=6, caps=True, flat=1. ):
		if not np.isscalar( r ) and smooth > 1 and len( pts ) > 2: p = spline( np.asarray( pts, float ), smooth ); r = np.interp( np.linspace( 0, 1, len( p ) ), np.linspace( 0, 1, len( r ) ), r ); pts, smooth = p, 1
		return old( mat, pts, r, seg, tint, smooth, caps, flat )
	s.tube = tube; return s
def bolts( k, pts, n, r=.006, h=.005, mat='steel', tint='9a9c9e' ):  # heads one can count; n the way they look
	ax = 'xyz'[ int( np.argmax( np.abs( n ) ) ) ]; [ k.cyl( mat, p, r, h, ax, 6, tint, .001 ) for p in pts ]
def chamfer( w, h, c ): a, b = w / 2, h / 2; return [ ( -a + c, -b ), ( a - c, -b ), ( a, -b + c ), ( a, b - c ), ( a - c, b ), ( -a + c, b ), ( -a, b - c ), ( -a, -b + c ) ]
def slab( k, mat, tint, q, d, *m, r=.004 ):  # an armour plate with its outline q, laid where m says
	with k.at( *m ): k.prism( mat, q, d, r, 2, tint )
def hose( k, a, b, sag, r=.007, mat='rubber', tint='101010', n=5 ): a, b = np.array( a, float ), np.array( b, float ); t = np.linspace( 0, 1, n )[ :, None ]; p = a + ( b - a ) * t; p[ :, 1 ] -= ( sag * 4 * t * ( 1 - t ) )[ :, 0 ]; k.tube( mat, p, r, 8, tint, 5 )
def ring_( k, mat, tint, r0, r1, z0, z1, seg=36, c=( 0, 0, 0 ) ): k.lathe( mat, [ ( r0, z0 ), ( r1, z0 ), ( r1, z0 ), ( r1, z1 ), ( r1, z1 ), ( r0, z1 ), ( r0, z1 ), ( r0, z0 ) ], seg, c, tint, 'z' )
def tyre( k, R_, w, rim, n, blocks=3, depth=.009, tint='141414' ):  # a round tyre with its tread standing out in blocks; axle along z
	t = np.linspace( -np.pi / 2, np.pi / 2, 13 ); h = R_ - rim; pr = [ ( rim - .012, -w * .36 ), ( rim, -w * .42 ) ] + [ ( rim + h * ( .30 + .70 * np.cos( a ) ** .75 ) if abs( a ) < 1.5 else rim + h * .30, w / 2 * np.sin( a ) ) for a in t ] + [ ( rim, w * .42 ), ( rim - .012, w * .36 ) ]; k.lathe( 'rubber', pr, 56, tint=tint, ax='z' )
	for i in range( n ):
		for j in range( blocks ):
			u = ( j - ( blocks - 1 ) / 2 ) / max( blocks, 1 ) * 1.9; a = u * .98; rr = rim + h * ( .30 + .70 * np.cos( a ) ** .75 ); z = w / 2 * np.sin( a )
			with k.at( R( 'z', 360 * ( i + .5 * ( j % 2 ) ) / n ), T( 0, rr, z ), R( 'x', np.degrees( a ) * .9 ), R( 'y', 14 * ( 1 if j % 2 else -1 ) ) ): k.box( 'rubber', ( 0, .0005, 0 ), ( 2 * np.pi * R_ / n * .74, depth * 2, w / blocks * .80 ), .003, 1, '1a1a1a', lm=False )
def disc_( k, z, r=.16, tint='9a9c9e' ):  # a brake disc with its holes and its carrier
	ring_( k, 'steel', tint, r * .66, r, z - .0025, z + .0025, 40 )
	for i in range( 24 ): a = i * np.pi / 12; [ k.cyl( 'iron', ( rr * r * np.cos( a + o ), rr * r * np.sin( a + o ), z ), .0045, .0056, 'z', 7, '0a0a0a', .0002 ) for rr, o in ( ( .74, 0 ), ( .83, .09 ), ( .92, .18 ) ) ]
	for i in range( 8 ):
		with k.at( R( 'z', i * 45 ) ): k.box( 'metalgrey', ( 0, r * .50, z ), ( .018, r * .42, .006 ), .002, 1, '2a2c2e', lm=False ); k.cyl( 'brass', ( 0, r * .69, z ), .007, .009, 'z', 10 )
# ---- the Percheron
def percheron():
	g = Rig( 100 ); RR, RF = .348, .336; XR, XF = -.86, .89; rake = 27.
	k = g.part( 'rear', ( XR, RR, 0 ), wheel=RR )
	tyre( k, RR, .235, .222, 40, 5 )
	for sg in ( -1, 1 ): ring_( k, 'metalgrey', '1c1d1f', .196, .222, sg * .088 - .008, sg * .088 + .008, 48 )
	ring_( k, 'metalgrey', '1c1d1f', .200, .212, -.085, .085, 48 ); k.cyl( 'metalgrey', ( 0, 0, 0 ), .058, .15, 'z', 28, '232527', .006 ); k.cyl( 'steel', ( 0, 0, 0 ), .022, .23, 'z', 16 )
	for i in range( 7 ):
		for sg in ( -1, 1 ):
			with k.at( R( 'z', 360 / 7 * i + 9 * sg ) ): k.loft( 'metalgrey', [ [ ( x * w + sg * .012 * s, .05 + s * .152, sg * ( .050 + .030 * s ) + z * .010 ) for x, z in ( ( -1, -1 ), ( 1, -1 ), ( 1, 1 ), ( -1, 1 ) ) ] for s, w in ( ( 0, .017 ), ( .3, .012 ), ( .8, .010 ), ( 1, .016 ) ) ], '1c1d1f' )
	disc_( k, -.095, .13 ); ring_( k, 'iron', '3a3a3c', .085, .118, .094, .104, 44 )
	for i in range( 44 ):
		with k.at( R( 'z', 360 / 44 * i ) ): k.box( 'iron', ( 0, .121, .099 ), ( .008, .010, .009 ), .002, 1, '3a3a3c', lm=False )
	k = g.part( 'front', ( XF, RF, 0 ), wheel=RF )
	tyre( k, RF, .150, .222, 42, 3 )
	for sg in ( -1, 1 ): ring_( k, 'metalgrey', '1c1d1f', .198, .222, sg * .058 - .007, sg * .058 + .007, 48 ); disc_( k, sg * .068, .165 )
	ring_( k, 'metalgrey', '1c1d1f', .200, .211, -.055, .055, 48 ); k.cyl( 'metalgrey', ( 0, 0, 0 ), .045, .11, 'z', 24, '232527', .005 )
	for i in range( 7 ):
		with k.at( R( 'z', 360 / 7 * i ) ): k.loft( 'metalgrey', [ [ ( x * w, .038 + s * .165, z * d ) for x, z in ( ( -1, -1 ), ( 1, -1 ), ( 1, 1 ), ( -1, 1 ) ) ] for s, w, d in ( ( 0, .020, .036 ), ( .3, .012, .020 ), ( .8, .010, .016 ), ( 1, .018, .040 ) ) ], '1c1d1f' )
	# what turns with the bars: legs of the fork, bars, dash, lamp and its steel mask
	H = np.array( ( .46, .90, 0 ) ); d = np.array( ( np.sin( np.radians( rake ) ), -np.cos( np.radians( rake ) ), 0 ) ); off = np.array( ( np.cos( np.radians( rake ) ), np.sin( np.radians( rake ) ), 0 ) ) * .045
	k = g.part( 'fork', tuple( H ), tuple( -d ), up='steer' ); q = lambda s, z, o=1.: tuple( H + d * s + off * o + ( 0, 0, z ) ); low = np.array( ( XF, RF, 0 ) )
	for sg in ( -1, 1 ):
		z = sg * .112; k.tube( 'chrome', [ q( -.13, z ), q( .40, z ) ], .0215, 20, 'b09860', 1 ); k.tube( 'gloss', [ q( -.10, z ), q( .10, z ) ], .029, 20, '101112', 1 ); k.tube( 'metalpaint', [ q( .30, z ), tuple( low + ( -.01, .07, z ) ) ], [ .031, .033 ], 20, '232527', 1 ); k.box( 'metalgrey', ( XF - .004, RF + .02, z ), ( .062, .16, .046 ), .014, 2, '232527', lm=False ); k.cyl( 'steel', ( XF, RF, z + sg * .026 ), .017, .012, 'z', 6 )
		with k.at( T( XF - .125, RF + .085, sg * .083 ), R( 'z', 40 ) ): k.box( 'metalgrey', ( 0, 0, 0 ), ( .055, .125, .048 ), .010, 2, '8a2018', lm=False ); [ k.cyl( 'chrome', ( .01 * e, y, sg * .025 ), .011, .006, 'z', 12 ) for e, y in ( ( 0, -.032 ), ( 0, .032 ) ) ]
		hose( k, ( XF - .13, RF + .15, sg * .09 ), q( -.05, sg * .06, 1.6 ), -.03, .0045 )
	for s, th in ( ( -.085, .030 ), ( .085, .036 ) ):   # the two bridges
		with k.at( T( *q( s, 0, .6 ) ), R( 'z', rake ) ): k.box( 'metalgrey', ( 0, 0, 0 ), ( .078, th, .29 ), .012, 2, '232527', lm=False ); bolts( k, [ ( .040, 0, z ) for z in ( -.135, -.095, .095, .135 ) ], ( 1, 0, 0 ), .005 )
	bar = [ ( .30, 1.045, -.41 ), ( .335, 1.07, -.33 ), ( .425, 1.085, -.16 ), ( .435, 1.080, 0 ), ( .425, 1.085, .16 ), ( .335, 1.07, .33 ), ( .30, 1.045, .41 ) ]; k.tube( 'metalpaint', bar, .0142, 14, '141516', 6 ); [ k.box( 'metalgrey', ( .432, 1.055, z ), ( .046, .07, .034 ), .008, 2, '232527', lm=False ) for z in ( -.05, .05 ) ]
	for sg in ( -1, 1 ):
		a, b = np.array( ( .30, 1.045, sg * .41 ) ), np.array( ( .336, 1.0705, sg * .325 ) ); u = norm( a - b ); L = np.linalg.norm( a - b ) + .025; k.tube( 'rubber', [ b, b + u * L ], .0185, 16, '161616', 1 ); [ k.tube( 'rubber', [ b + u * s, b + u * ( s + .0035 ) ], .0200, 16, '161616', 1 ) for s in np.arange( .012, L - .01, .0085 ) ]; k.tube( 'steel', [ b + u * L, b + u * ( L + .035 ) ], [ .0175, .015 ], 16, 'a8aaac', 1 )
		c = b - u * .035; k.box( 'plastic', c + ( 0, 0, 0 ), ( .045, .042, .055 ), .010, 2, '131314', lm=False ); [ k.cyl( 'plastic', c + ( -.022, .008 - i * .015, -sg * .008 ), .0055, .008, 'x', 10, t ) for i, t in enumerate( ( 'a82018', '2a2a2c' ) ) ]; k.box( 'metalgrey', c + ( .035, .022, sg * .01 ), ( .05, .036, .05 ), .010, 2, '1a1b1c', lm=False )
		k.tube( 'metalgrey', [ c + ( .040, .0, sg * .01 ), c + ( .078, -.004, sg * .05 ), a + ( .068, .012, 0 ), a + ( .062, .012, sg * .03 ) ], [ .009, .0075, .0065, .0075 ], 10, '26282a', 1 )
		k.loft( 'plastic', [ [ ( .30 + .10 * np.cos( t ) * s + .055, 1.05 + .075 * np.sin( t ) * s + .01, sg * ( .37 + zz ) ) for t in np.linspace( 0, 2 * np.pi, 14, endpoint=False ) ] for s, zz in ( ( .1, .0 ), ( .55, .012 ), ( .9, .05 ), ( .8, .075 ) ) ] if 0 else [ [ ( .395 - .05 * ( v / 1. ) ** 2 + e, 1.055 + .085 * np.sin( t ), sg * ( .30 + .17 * v ) + .01 * np.cos( t ) ) for t in np.linspace( 0, 2 * np.pi, 14, endpoint=False ) ] for v, e in ( ( 0, 0 ), ( .3, .012 ), ( .7, .006 ), ( 1, -.03 ) ) ], '1a1b1c' )   # guard for the hand
		m = np.array( ( .39, 1.27, sg * .36 ) ); k.tube( 'metalpaint', [ c + ( .03, .03, 0 ), c + ( .035, .12, sg * .05 ), m + ( .012, -.03, -sg * .02 ) ], .0068, 8, '141516', 6 )
		with k.at( T( *m ), R( 'y', 90 + sg * 12 ), R( 'x', 6 ) ): k.loft( 'plastic', [ [ ( x * s, y * s, z ) for x, y in roundrect( .165, .088, .030, 4 ) ] for s, z in ( ( .4, .034 ), ( .9, .022 ), ( 1., 0 ), ( .97, -.006 ) ) ], '141516' ); k.poly( 'mirror' if 0 else 'chrome', [ ( x * .93, y * .92 ) for x, y in roundrect( .165, .088, .030, 4 ) ], ( 0, 0, -.0062 ), ( 1, 0, 0 ), ( 0, 1, 0 ), ( 0, 0, -1 ), 'd8dce0' )
	with k.at( T( .475, 1.135, 0 ), R( 'z', 0 ), R( 'y', -90 ), R( 'x', -34 ) ):   # dash, seen from the saddle
		k.loft( 'plastic', [ [ ( x * s, y * s, z ) for x, y in roundrect( .205, .118, .018, 3 ) ] for s, z in ( ( .8, -.030 ), ( 1, -.018 ), ( 1, .002 ), ( .97, .005 ) ) ], '121314' ); k.poly( 'shop', roundrect( .188, .102, .008, 3 ), ( 0, 0, .0052 ), ( 1, 0, 0 ), ( 0, 1, 0 ), ( 0, 0, 1 ), '101418' ); g.meta[ 'dash' ] = True
	# the mask: a narrow lamp in folded steel, like the face piece of a war horse
	M = [ ( .00, .20 ), ( .09, .13 ), ( .115, .02 ), ( .085, -.11 ), ( .045, -.20 ), ( -.045, -.20 ), ( -.085, -.11 ), ( -.115, .02 ), ( -.09, .13 ) ]
	with k.at( T( .655, .945, 0 ), R( 'z', -15 ), R( 'y', 90 ) ):
		k.loft( 'metalpaint', [ [ ( x * s, y * s + dy, z ) for x, y in M ] for s, z, dy in ( ( 1.02, -.085, .01 ), ( 1.0, -.03, 0 ), ( .86, .020, 0 ), ( .45, .055, .005 ), ( .06, .066, .01 ) ) ], OL ); k.tube( 'steel', [ ( 0, .20, -.02 ), ( 0, .12, .035 ), ( 0, .0, .069 ), ( 0, -.12, .036 ), ( 0, -.195, -.01 ) ], .0055, 8, 'a8aaac', 5 )
		for sg in ( -1, 1 ):
			with k.at( T( sg * .052, .045, .038 ), R( 'y', sg * 34 ), R( 'z', sg * 12 ) ): k.box( 'plastic', ( 0, 0, 0 ), ( .076, .026, .030 ), .006, 2, '08080a', lm=False ); k.box( 'opal', ( 0, 0, .0142 ), ( .062, .012, .004 ), .002, 1, 'f4f6ff', lm=False ); k.out[ -1 ][ 'C' ][ :, 3 ] = 10.6 / 16
			bolts( k, [ ( sg * .093, .10, -.005 ), ( sg * .100, -.02, .000 ), ( sg * .070, -.12, .000 ) ], ( 0, 0, 1 ), .0065, .012 )
		k.box( 'plastic', ( 0, -.07, .054 ), ( .07, .012, .02 ), .003, 1, '08080a', lm=False ); k.box( 'plastic', ( 0, -.10, .044 ), ( .058, .012, .02 ), .003, 1, '08080a', lm=False )
	scr = [ [ ( .60 - .30 * v * v - .05 * v, 1.12 + .30 * v, w_ * ( .125 + .03 * np.sin( np.pi * v ) ) * ( 1 - .25 * v ** 4 ) ) for w_ in np.linspace( -1, 1, 9 ) ] for v in np.linspace( 0, 1, 9 ) ]; scr = np.array( scr ); scr[ ..., 0 ] -= .10 * ( np.linspace( -1, 1, 9 ) ** 2 )[ None ]; k.grid( 'glass', scr, tint='8a9090' ); k.grid( 'glass', scr, tint='8a9090', flip=True ); k.tube( 'rubber', np.concatenate( [ scr[ :, 0 ], scr[ -1, 1:-1 ], scr[ ::-1, -1 ] ] ), .004, 6, '101010', 1 )
	mg = lambda r, w, a0, a1, n=17: np.array( [ [ ( XF + r( u ) * np.cos( a ), RF + r( u ) * np.sin( a ), w * u ) for a in np.linspace( a0, a1, n ) ] for u in np.linspace( -1, 1, 11 ) ] ); k.grid( 'metalpaint', mg( lambda u: RF + .040 - .034 * abs( u ) ** 2.6, .098, .35, 2.75 ), tint=OL ); k.grid( 'plastic', mg( lambda u: RF + .036 - .034 * abs( u ) ** 2.6, .096, .35, 2.75 ), tint='101010', flip=True ); [ k.tube( 'steel', [ ( XF + ( RF + .006 ) * np.cos( a ), RF + ( RF + .006 ) * np.sin( a ), sg * .098 ) for a in np.linspace( .35, 2.75, 17 ) ], .004, 6, '8a8c8e', 1 ) for sg in ( -1, 1 ) ]
	[ k.box( 'metalgrey', ( XF + .02, RF + .21, sg * .105 ), ( .05, .17, .008 ), .003, 1, '232527', lm=False ) for sg in ( -1, 1 ) ]
	# swinging arm behind
	k = g.part( 'swing', ( -.26, .40, 0 ), up='swing' )
	for sg in ( -1, 1 ): k.loft( 'metalgrey', [ [ ( x, y + h * b, sg * z + w * a ) for a, b in roundrect( 1, 1, .22, 2 ) ][ ::1 ] for x, y, z, h, w in ( ( -.22, .40, .115, .11, .06 ), ( -.45, .405, .150, .115, .045 ), ( -.70, .37, .158, .09, .040 ), ( -.93, .345, .158, .075, .036 ) ) ], '232527' ); k.cyl( 'steel', ( XR, RR, sg * .185 ), .026, .018, 'z', 6 ); k.box( 'steel', ( XR - .05, RR, sg * .18 ), ( .05, .03, .012 ), .004, 1, lm=False )
	k.box( 'metalgrey', ( -.36, .40, 0 ), ( .10, .09, .24 ), .02, 2, '232527', lm=False ); k.box( 'metalgrey', ( XR + .10, RR + .115, -.105 ), ( .10, .05, .05 ), .010, 2, '8a2018', lm=False )
	for s in np.arange( 0, 1, 1 / 60. ):   # the toothed belt, upper and lower run
		for y0, y1 in ( ( .462, .467 ), ( .338, .229 ) ): x = -.20 + ( XR + .20 ) * s; k.box( 'rubber', ( x, y0 + ( y1 - y0 ) * s, .099 ), ( .0116, .011, .024 ), .002, 0, '141414', lm=False )
	k.box( 'metalpaint', ( -.52, .50, .108 ), ( .50, .012, .05 ), .005, 2, OL, lm=False )
	mg = np.array( [ [ ( XR + ( RR + .055 - .05 * abs( u ) ** 2.8 ) * np.cos( a ), RR + ( RR + .055 - .05 * abs( u ) ** 2.8 ) * np.sin( a ), .150 * u ) for a in np.linspace( .75, 2.5, 15 ) ] for u in np.linspace( -1, 1, 11 ) ] ); k.grid( 'metalpaint', mg, tint=OL ); k.grid( 'plastic', mg * ( 1, 1, .985 ) - ( 0, .004, 0 ), tint='101010', flip=True )
	# everything that is carried
	k = g.part( 'body' )
	for sg in ( -1, 1 ):   # frame of tubes
		for p, r_ in ( ( [ ( .43, .93, .05 ), ( .22, .80, .13 ), ( -.10, .70, .155 ), ( -.30, .44, .14 ) ], .019 ), ( [ ( .46, .80, .05 ), ( .36, .55, .15 ), ( .20, .26, .15 ), ( -.24, .25, .14 ), ( -.30, .42, .14 ) ], .017 ), ( [ ( -.12, .70, .15 ), ( -.45, .74, .115 ), ( -.86, .82, .095 ) ], .014 ), ( [ ( -.30, .50, .14 ), ( -.55, .66, .12 ), ( -.80, .79, .095 ) ], .012 ), ( [ ( .22, .80, .13 ), ( .36, .55, .15 ) ], .013 ), ( [ ( .22, .80, .13 ), ( .02, .50, .16 ), ( -.10, .70, .155 ) ], .013 ) ): k.tube( 'metalpaint', [ ( a, b, sg * c ) for a, b, c in p ], r_, 12, '1a1b1c', 5 )
	k.cyl( 'metalpaint', ( .447, .92, 0 ), .036, .20, 'y', 20, '1a1b1c' ) if 0 else k.tube( 'metalpaint', [ tuple( H + d * s ) for s in ( -.075, .075 ) ], .036, 20, '1a1b1c', 1 )
	k.box( 'metalgrey', ( -.02, .52, 0 ), ( .44, .34, .24 ), .018, 2, '26282a', lm=False )   # the battery, ribs all round it
	for y in np.arange( .375, .68, .021 ): k.box( 'metalgrey', ( -.02, y, 0 ), ( .462, .007, .272 ), .002, 1, '303234', lm=False )
	k.box( 'metalgrey', ( -.02, .315, 0 ), ( .40, .11, .22 ), .03, 2, '232527', lm=False )
	for sg in ( -1, 1 ):   # motor covers
		k.lathe( 'metalgrey', [ ( .112, 0 ), ( .118, .012 ), ( .118, .030 ), ( .108, .040 ), ( .108, .040 ), ( .080, .043 ), ( .078, .049 ), ( .040, .052 ), ( .038, .046 ), ( 0, .046 ) ], 44, ( -.23, .40, sg * .12 ), '3a3c3e', 'z' ) if sg > 0 else None
		with k.at( T( -.23, .40, sg * .12 ), *( [ R( 'y', 180 ) ] if sg < 0 else [] ) ):
			if sg < 0: k.lathe( 'metalgrey', [ ( .112, 0 ), ( .118, .012 ), ( .118, .030 ), ( .108, .040 ), ( .108, .040 ), ( .080, .043 ), ( .078, .049 ), ( .040, .052 ), ( .038, .046 ), ( 0, .046 ) ], 44, ( 0, 0, 0 ), '3a3c3e', 'z' )
			bolts( k, [ ( .099 * np.cos( a ), .099 * np.sin( a ), .043 ) for a in np.arange( 10 ) * np.pi / 5 ], ( 0, 0, 1 ), .0055 )
			with k.at( T( 0, 0, .0475 ) ): _in( k, T( 0, -.007, 0 ), letters, 'VIGIL', .014, 'steel', 'c8cacc', 'sans', .002, .18 )
	for a, b, s, r_, t in ( ( ( .12, .67, .12 ), ( -.20, .50, .15 ), .05, .009, 'c05a10' ), ( ( .13, .66, .10 ), ( -.17, .50, .135 ), .07, .009, 'c05a10' ), ( ( .20, .60, -.11 ), ( .28, .40, -.12 ), .02, .012, '101010' ), ( ( .18, .42, -.13 ), ( -.16, .33, -.14 ), .04, .011, '101010' ) ): hose( k, a, b, s, r_, 'rubber', t )
	k.box( 'metalgrey', ( .315, .52, 0 ), ( .045, .30, .30 ), .008, 2, '17181a', lm=False ); [ k.box( 'metalgrey', ( .340, y, 0 ), ( .012, .003, .27 ), 0, 0, '2c2e30', lm=False ) for y in np.arange( .39, .655, .0085 ) ]; [ k.tube( 'metalpaint', [ ( .372, .36, z ), ( .372, .68, z ) ], .004, 6, '1a1b1c', 1 ) for z in np.linspace( -.13, .13, 7 ) ]   # cooler and its grille
	# the shell over the battery: three folded plates a side, each with its bolts
	sec = lambda x: ( np.interp( x, ( -.20, -.05, .12, .30, .40 ), ( .135, .175, .200, .165, .085 ) ), np.interp( x, ( -.20, -.05, .12, .30, .40 ), ( .795, .895, .945, .955, .945 ) ), np.interp( x, ( -.20, .12, .40 ), ( .70, .68, .80 ) ) )
	def ring( x ): w, tp, bt = sec( x ); h = tp - bt; return [ ( x, bt, w * .62 ), ( x, bt + h * .10, w * .84 ), ( x, bt + h * .42, w ), ( x, bt + h * .70, w * .90 ), ( x, bt + h * .92, w * .52 ), ( x, tp, w * .22 ), ( x, tp + .003, 0 ), ( x, tp, -w * .22 ), ( x, bt + h * .92, -w * .52 ), ( x, bt + h * .70, -w * .90 ), ( x, bt + h * .42, -w ), ( x, bt + h * .10, -w * .84 ), ( x, bt, -w * .62 ) ]
	xs = np.linspace( -.20, .40, 25 ); P = np.array( [ ring( x ) for x in xs ] )
	for j in range( 12 ):
		if j in ( 5, 6 ): continue
		a = P[ :, j:j + 2 ]; k.grid( 'metalpaint', a, tint=OL, flip=True )
	k.grid( 'metalpaint', P[ :, 5:8 ], tint='23251f', flip=True ); k.poly( 'metalpaint', [ ( z, y ) for x, y, z in P[ -1 ] ], ( .40, 0, 0 ), ( 0, 0, 1 ), ( 0, 1, 0 ), ( 1, 0, 0 ), OL ); k.poly( 'metalpaint', [ ( z, y ) for x, y, z in P[ 0 ] ], ( -.20, 0, 0 ), ( 0, 0, 1 ), ( 0, 1, 0 ), ( -1, 0, 0 ), OL )
	for x in ( -.02, .16, .30 ): r_ = np.array( ring( x ) ); k.tube( 'plastic', r_ * ( 1, 1.0012, 1.004 ), .0028, 5, '0a0a0a', 1, False )
	for j in ( 2, 3, 4, 8, 9, 10 ): k.tube( 'steel', P[ 1:-1, j ] * ( 1, 1.0006, 1.003 ), .0026, 6, '7c7e80', 1 )
	for x in ( -.17, -.04, .0, .14, .18, .28, .32, .385 ):
		for j, f in ( ( 1, .75 ), ( 2, .5 ) ): r_ = np.array( ring( x ) ); p = r_[ j ] * ( 1 - f ) + r_[ j + 1 ] * f; [ bolts( k, [ ( p[ 0 ], p[ 1 ], sg * ( p[ 2 ] + .001 ) ) ], ( 0, 0, 1 ), .0055, .007 ) for sg in ( -1, 1 ) ]
	k.cyl( 'metalgrey', ( .10, .955, 0 ), .036, .022, 'y', 30, '1c1d1f', .004 ); k.box( 'steel', ( .10, .968, 0 ), ( .05, .008, .012 ), .003, 1, lm=False ); [ _in( k, T( .10, .775, sg * ( .1965 ) ) @ R( 'y', 0 if sg > 0 else 180 ) @ R( 'x', -5 ), letters, '44', .052, 'metalpaint', 'b8b4a4', 'heavy', .002, .12 ) for sg in ( -1, 1 ) ]
	[ k.box( 'rubber', ( -.10, .78, sg * .166 ), ( .15, .11, .016 ), .008, 2, '141414', lm=False ) for sg in ( -1, 1 ) ]
	# saddle, tail, what hangs there
	sad = lambda x: ( np.interp( x, ( -.78, -.62, -.50, -.38, -.18, -.08 ), ( .10, .125, .13, .150, .115, .085 ) ), np.interp( x, ( -.78, -.62, -.50, -.42, -.25, -.08 ), ( .885, .885, .865, .795, .785, .835 ) ), np.interp( x, ( -.78, -.08 ), ( .815, .72 ) ) ); S_ = []
	for x in np.linspace( -.78, -.08, 24 ): w, tp, bt = sad( x ); t = np.linspace( 0, 2 * np.pi, 22, endpoint=False ); c, s_ = np.cos( t ), np.sin( t ); S_.append( np.stack( [ np.full( 22, x ), ( tp + bt ) / 2 + ( tp - bt ) / 2 * np.sign( s_ ) * abs( s_ ) ** .55, w * np.sign( c ) * abs( c ) ** .5 ], 1 ) )
	S_ = np.array( S_ ); e = lambda q, s: ( q - q.mean( 0 ) ) * s + q.mean( 0 ); k.loft( 'leather', np.concatenate( [ [ e( S_[ 0 ], .05 ) + ( -.012, 0, 0 ), e( S_[ 0 ], .85 ) + ( -.010, 0, 0 ) ], S_, [ e( S_[ -1 ], .85 ) + ( .010, 0, 0 ), e( S_[ -1 ], .05 ) + ( .012, 0, 0 ) ] ] )[ ::-1 ], '1b1a19' )
	for i in range( 2, 22, 2 ): q_ = S_[ i ][ 1:11 ]; k.tube( 'leather', e( q_, 1. ) + ( 0, .0006, 0 ), .0022, 5, '0c0c0c', 1 )
	k.box( 'metalgrey', ( -.84, .83, 0 ), ( .24, .022, .20 ), .006, 2, '232527', lm=False ); k.box( 'plastic', ( -.955, .80, 0 ), ( .030, .040, .16 ), .008, 2, '101010', lm=False ); k.box( 'opal', ( -.972, .803, 0 ), ( .006, .014, .13 ), .002, 1, 'ff1808', lm=False ); k.out[ -1 ][ 'C' ][ :, 3 ] = 7.6 / 16
	with k.at( T( -.93, .70, 0 ), R( 'z', -18 ) ): k.box( 'plastic', ( 0, 0, 0 ), ( .008, .22, .19 ), .003, 1, '141414', lm=False ); k.box( 'enamel', ( -.007, -.03, 0 ), ( .004, .10, .17 ), .002, 1, 'c8c8c0', lm=False ); _in( k, T( -.0095, -.050, 0 ) @ R( 'y', -90 ), letters, 'VGL 01', .034, 'plastic', '101014', 'inter', .001, .10 )
	k.tube( 'metalpaint', [ ( -.66, .905, -.10 ), ( -.80, .925, -.11 ), ( -.95, .925, -.09 ), ( -.975, .925, 0 ), ( -.95, .925, .09 ), ( -.80, .925, .11 ), ( -.66, .905, .10 ) ], .0085, 10, '1a1b1c', 5 ); k.lathe( 'cordura', [ ( 0, -.20 ), ( .070, -.198 ), ( .078, -.18 ), ( .080, 0 ), ( .078, .18 ), ( .070, .198 ), ( 0, .20 ) ], 26, ( -.84, .955, 0 ), '4a4c3c', 'z' ); [ ring_( k, 'webbing', '2a2c24', .078, .083, z - .013, z + .013, 26, ( -.84, .955, 0 ) ) for z in ( -.11, .11 ) ]; [ k.box( 'plastic', ( -.765, .985, z ), ( .02, .03, .032 ), .005, 1, '141414', lm=False ) for z in ( -.11, .11 ) ]
	# hard case on the left, gun boot on the right, the whip with its lamp
	with k.at( T( -.66, .60, -.255 ) ):
		k.box( 'metalpaint', ( 0, 0, 0 ), ( .40, .29, .17 ), .022, 3, OL, lm=False ); [ k.box( 'metalpaint', ( x, 0, -.088 ), ( .020, .25, .010 ), .004, 1, OL, lm=False ) for x in ( -.13, -.045, .045, .13 ) ]; k.box( 'rubber', ( 0, .085, 0 ), ( .404, .006, .174 ), .002, 1, '0c0c0c', lm=False ); [ k.box( 'steel', ( x, .085, -.092 ), ( .032, .055, .010 ), .003, 1, lm=False ) for x in ( -.09, .09 ) ]; bolts( k, [ ( x, y, -.0865 ) for x in ( -.18, .18 ) for y in ( -.12, .05 ) ], ( 0, 0, 1 ), .006 ); [ k.tube( 'metalpaint', [ ( x, .12, .06 ), ( x, .16, .12 ), ( x + .02, .20, .15 ) ], .009, 8, '1a1b1c', 4 ) for x in ( -.12, .12 ) ]
	with k.at( T( -.62, .66, .215 ), R( 'z', 14 ) ): k.box( 'cordura', ( 0, 0, 0 ), ( .62, .16, .075 ), .022, 3, '35372c', lm=False ); [ k.box( 'webbing', ( x, 0, 0 ), ( .035, .168, .083 ), .006, 1, '23251d', lm=False ) for x in ( -.2, .05, .24 ) ]; [ k.box( 'plastic', ( x, .05, .042 ), ( .042, .03, .012 ), .004, 1, '141414', lm=False ) for x in ( -.2, .05, .24 ) ]; k.box( 'cordura', ( .325, .01, 0 ), ( .06, .19, .09 ), .02, 2, '2c2e25', lm=False )
	k.cyl( 'plastic', ( -.90, .87, -.08 ), .012, .07, 'y', 10, '101010' ); k.tube( 'plastic', [ ( -.90, .90, -.08 ), ( -.92, 1.30, -.082 ), ( -.97, 1.78, -.085 ) ], [ .0036, .0026, .0014 ], 6, '101010', 5 )
	for sg in ( -1, 1 ):   # pegs, crash bars, brake and gear foot levers, side stand
		k.tube( 'metalpaint', [ ( .26, .66, sg * .15 ), ( .29, .60, sg * .26 ), ( .26, .42, sg * .30 ), ( .17, .27, sg * .25 ), ( .13, .25, sg * .14 ) ], .0145, 12, '1a1b1c', 6 ); k.box( 'rubber', ( .272, .50, sg * .30 ), ( .045, .11, .045 ), .016, 2, '141414', lm=False )
		k.box( 'steel', ( -.17, .285, sg * .225 ), ( .045, .018, .105 ), .004, 1, '7c7e80', lm=False ); [ k.box( 'steel', ( x, .297, sg * z ), ( .006, .012, .010 ), .001, 0, '7c7e80', lm=False ) for x in ( -.188, -.17, -.152 ) for z in ( .185, .205, .225, .245, .265 ) ]; k.box( 'metalgrey', ( -.18, .30, sg * .165 ), ( .07, .09, .02 ), .008, 2, '232527', lm=False )
		k.tube( 'metalgrey', [ ( -.10, .31, sg * .185 ), ( -.02, .30, sg * .205 ), ( .015, .30, sg * .235 ) ], .0065, 8, '2a2c2e', 4 ); k.box( 'steel', ( -.40, .47, sg * .18 ), ( .04, .016, .08 ), .004, 1, '7c7e80', lm=False )
	k.tube( 'chrome', [ ( .02, .27, -.02 ), ( -.12, .21, .10 ), ( -.30, .23, .155 ), ( -.48, .27, .18 ) ], .021, 16, '9a8468', 6 ); k.tube( 'steel', [ ( -.44, .262, .178 ), ( -.72, .32, .20 ) ], [ .040, .046 ], 24, '5a5450', 1 ); k.tube( 'iron', [ ( -.715, .318, .1995 ), ( -.735, .3225, .2008 ) ], .030, 18, '0a0a0a', 1 )
	k.box( 'metalpaint', ( -.02, .235, 0 ), ( .42, .012, .27 ), .005, 2, '6a6c6e', lm=False ); bolts( k, [ ( x, .228, z ) for x in ( -.2, .0, .16 ) for z in ( -.11, .11 ) ], ( 0, 1, 0 ) )
	k = g.part( 'stand', ( -.20, .27, -.13 ), ( 1, 0, 0 ), up='stand' ); k.tube( 'metalpaint', [ ( -.20, .27, -.13 ), ( -.225, .14, -.215 ), ( -.24, .012, -.285 ) ], .0125, 10, '1a1b1c', 4 ); k.box( 'steel', ( -.243, .007, -.292 ), ( .075, .012, .055 ), .004, 1, lm=False )
	g.meta.update( base=XF - XR, rf=RF, rr=RR, kg=340, seat=( -.33, .79, 0 ), grips=( ( .318, 1.058, -.367 ), ( .318, 1.058, .367 ) ), pegs=( ( -.17, .295, -.225 ), ( -.17, .295, .225 ) ) ); return g
# ---- the hauler: two axles behind, a box with doors, a ramp and light inside
def big_wheel( k, R_, w, sg, tint='c8c8c4', n=30 ):
	tyre( k, R_, w, R_ * .56, n, 4, .010 ); r = R_ * .56
	with k.at( *( [ R( 'y', 180 ) ] if sg < 0 else [] ) ): k.lathe( 'metalpaint', [ ( r + .010, w * .38 ), ( r + .004, w * .44 ), ( r - .012, w * .42 ), ( r * .92, w * .22 ), ( r * .74, w * .12 ), ( r * .72, w * .22 ), ( r * .52, w * .26 ), ( r * .42, w * .26 ), ( r * .40, w * .34 ), ( r * .30, w * .40 ), ( 0, w * .41 ) ], 40, tint=tint, ax='z' ); [ k.cyl( 'steel', ( r * .60 * np.cos( a ), r * .60 * np.sin( a ), w * .30 ), .017, .035, 'z', 6 ) for a in np.arange( 10 ) * np.pi / 5 ]; [ k.cyl( 'iron', ( r * .82 * np.cos( a ), r * .82 * np.sin( a ), w * .175 ), .030, .012, 'z', 14, '0a0a0a' ) for a in ( np.arange( 10 ) + .5 ) * np.pi / 5 ]
def hauler():
	g = Rig( 200 ); RW = .52; XF, X1, X2 = 3.05, -1.75, -3.10; W = 1.25; C = '46503c'
	for n, x, z, sg in ( ( 'w0', XF, -1.03, -1 ), ( 'w1', XF, 1.03, 1 ), ( 'w2', X1, -.98, -1 ), ( 'w3', X1, .98, 1 ), ( 'w4', X2, -.98, -1 ), ( 'w5', X2, .98, 1 ) ): k = g.part( n, ( x, RW, z ), wheel=RW, **( dict( up='steer' ) if x == XF else {} ) ); big_wheel( k, RW, .32 if x == XF else .52, sg, '3a4034' )
	k = g.part( 'body' ); fl = 1.18; x0, x1 = -4.55, 2.05; top = 3.62
	for z in ( -.42, .42 ): k.box( 'metalpaint', ( -.55, .86, z ), ( 7.7, .26, .09 ), .01, 1, '17181a', lm=False )
	for x in np.arange( -4.2, 3.2, .8 ): k.box( 'metalpaint', ( x, .86, 0 ), ( .08, .18, .84 ), .01, 1, '17181a', lm=False )
	for x in ( XF, X1, X2 ): k.cyl( 'iron', ( x, RW, 0 ), .085, 1.8, 'z', 14, '2a2a2c' ); k.lathe( 'iron', [ ( 0, -.16 ), ( .13, -.15 ), ( .22, -.06 ), ( .24, 0 ), ( .22, .06 ), ( .13, .15 ), ( 0, .16 ) ], 24, ( x, RW, 0 ), '2a2a2c', 'x' ) if x != XF else None
	for x in ( XF, X1, X2 ): [ [ k.box( 'iron', ( x, .74 + .022 * i, z ), ( 1.2 - .2 * i, .018, .08 ), .003, 1, '2a2624', lm=False ) for i in range( 4 ) ] for z in ( -.56, .56 ) ]
	k.box( 'floorboards', ( ( x0 + x1 ) / 2, fl - .02, 0 ), ( x1 - x0, .04, 2.36 ), .003, 1, '8a7458', 'x', lm=False ); k.box( 'metalpaint', ( ( x0 + x1 ) / 2, fl - .10, 0 ), ( x1 - x0, .12, 2.46 ), .01, 1, '17181a', lm=False )
	for sg in ( -1, 1 ):   # walls of ribbed sheet, inside lined with ply and rails to strap things to
		z = sg * W; xs = []; x = x0
		while x < x1 - .001: xs += [ ( x, 0 ), ( x + .13, 0 ), ( x + .15, .022 ), ( x + .21, .022 ) ]; x += .23
		xs = [ ( min( a, x1 ), b ) for a, b in xs ] + [ ( x1, 0 ) ]; P = np.array( [ [ ( a, y, z + sg * b ) for a, b in xs ] for y in ( fl - .05, 2.2, top ) ] ); k.grid( 'metalpaint', P, tint=C, flip=sg > 0 ) ; k.box( 'floorboards', ( ( x0 + x1 ) / 2, ( fl + top ) / 2, z - sg * .035 ), ( x1 - x0, top - fl, .012 ), .001, 1, 'a08c6c', 'x', lm=False )
		[ k.box( 'steel', ( ( x0 + x1 ) / 2, y, z - sg * .048 ), ( x1 - x0 - .1, .09, .016 ), .003, 1, '8a8c8e', lm=False ) for y in ( 1.75, 2.45 ) ]; [ k.box( 'iron', ( x, y, z - sg * .057 ), ( .035, .022, .003 ), 0, 0, '060606', lm=False ) for y in ( 1.75, 2.45 ) for x in np.arange( x0 + .2, x1 - .1, .16 ) ]
		k.box( 'metalpaint', ( ( x0 + x1 ) / 2, top + .02, z ), ( x1 - x0 + .06, .10, .08 ), .02, 2, C, lm=False ); k.box( 'metalpaint', ( ( x0 + x1 ) / 2, fl - .06, z ), ( x1 - x0 + .06, .10, .07 ), .02, 2, '23251f', lm=False )
		with k.at( T( -1.2, 2.45, z + sg * .026 ), *( [ R( 'y', 180 ) ] if sg < 0 else [] ) ): _in( k, T( 0, 0, 0 ), letters, 'COMPACT  4TH SUPPLY', .20, 'metalpaint', 'b8b4a0', 'heavy', .003, .14 ); _in( k, T( 0, -.28, 0 ), letters, 'VARENHOLM DEPOT 7', .10, 'metalpaint', 'b8b4a0', 'inter', .003, .14 )
		k.box( 'metalpaint', ( .55, .62, sg * 1.02 ), ( 1.1, .52, .42 ), .05, 3, '23251f', lm=False ); [ k.box( 'webbing', ( x, .62, sg * 1.02 ), ( .05, .54, .44 ), .052, 3, '3a3c3e', lm=False ) for x in ( .25, .85 ) ]; k.cyl( 'steel', ( .1, .80, sg * 1.18 ), .05, .10, 'z', 18 ) ; [ k.tube( 'metalpaint', [ ( a, .55, sg * 1.16 ), ( b, .55, sg * 1.16 ) ], .02, 8, '8a8c8e', 1 ) for a, b in ( ( 1.2, 2.2 ), ( -1.1, -.1 ) ) ]
		for c in ( XF, X1, X2 ): a = np.linspace( .12, np.pi - .12, 11 ); r_ = RW + .11; k.grid( 'plastic', np.array( [ [ ( c + r_ * np.cos( t ), RW + r_ * np.sin( t ), sg * zz ) for t in a ] for zz in ( .66, 1.24 ) ] ), tint='121212', flip=sg > 0 ); k.grid( 'plastic', np.array( [ [ ( c + ( r_ + .012 ) * np.cos( t ), RW + ( r_ + .012 ) * np.sin( t ), sg * zz ) for t in a ] for zz in ( .66, 1.24 ) ] ), tint='161616', flip=sg < 0 )
		k.box( 'rubber', ( -4.05, .42, sg * .98 ), ( .012, .55, .50 ), .003, 1, '141414', lm=False ); k.box( 'plastic', ( x0 + .02, .98, sg * 1.02 ), ( .07, .13, .40 ), .01, 1, '141414', lm=False ); [ ( k.box( 'opal', ( x0 - .018, .98, sg * ( .88 + i * .13 ) ), ( .012, .09, .11 ), .008, 1, c_, lm=False ), k.out[ -1 ][ 'C' ].__setitem__( ( slice( None ), 3 ), e_ / 16 ) ) for i, ( c_, e_ ) in enumerate( ( ( 'ff1808', 7.4 ), ( 'ff8010', 0 ), ( 'f0ece0', 0 ) ) ) ]
	k.box( 'metalpaint', ( ( x0 + x1 ) / 2, top + .055, 0 ), ( x1 - x0, .03, 2.46 ), .01, 1, C, lm=False ); [ k.box( 'metalpaint', ( x, top - .02, 0 ), ( .05, .06, 2.40 ), .006, 1, '8a8c84', lm=False ) for x in np.arange( x0 + .3, x1, .8 ) ]; k.box( 'metalpaint', ( x1, ( fl + top ) / 2, 0 ), ( .05, top - fl, 2.46 ), .01, 1, C, lm=False )
	for x in ( -3.6, -1.4, .8 ): k.box( 'opal', ( x, top - .065, 0 ), ( .90, .03, .10 ), .01, 1, 'f4f0e4', lm=False ); k.out[ -1 ][ 'C' ][ :, 3 ] = 11.2 / 16
	[ k.box( 'metalpaint', ( x0 + .02, ( fl + top ) / 2, z ), ( .09, top - fl + .1, .08 ), .012, 2, '23251f', lm=False ) for z in ( -1.22, 1.22 ) ]; k.box( 'metalpaint', ( x0 + .02, top + .0, 0 ), ( .09, .10, 2.44 ), .012, 2, '23251f', lm=False ); k.box( 'metalpaint', ( x0 - .02, .66, 0 ), ( .12, .16, 2.30 ), .02, 2, '17181a', lm=False )
	# what rides along: crates, a wheel chock rail, straps, tool board
	r = np.random.default_rng( 3 )
	for i, ( x, z, w, h, d_, t ) in enumerate( ( ( 1.55, -.72, .8, .62, .8, OL ), ( 1.55, -.72, .7, .42, .7, '5a4c34' ), ( 1.60, .25, .7, .72, .9, OL ), ( 1.62, .98, .6, .46, .36, '3a3c3e' ), ( .85, -.96, .5, .40, .36, '5a4c34' ) ) ):
		y = fl + ( .62 if i == 1 else 0 ); k.box( 'metalpaint' if t != '5a4c34' else 'beech', ( x, y + h / 2, z ), ( w, h, d_ ), .015, 2, t, lm=False ); [ k.box( 'metalpaint', ( x + s * w * .36, y + h / 2, z ), ( .05, h + .008, d_ + .008 ), .006, 1, '23251f', lm=False ) for s in ( -1, 1 ) ]; k.box( 'steel', ( x - w / 2 - .006, y + h * .62, z ), ( .012, .06, .09 ), .003, 1, lm=False )
	[ k.box( 'steel', ( -2.0, fl + .03, z ), ( 2.6, .05, .04 ), .006, 1, '8a8c8e', lm=False ) for z in ( -.16, .16 ) ]; k.box( 'metalpaint', ( -1.02, fl + .16, 0 ), ( .05, .28, .30 ), .008, 1, 'c89a18', lm=False )
	[ k.tube( 'webbing', [ ( -1.5 + a, 1.75, sg * 1.19 ), ( -1.6 + a, 1.45, sg * 1.165 ), ( -1.55 + a, 1.24, sg * 1.13 ) ], .012, 6, 'c06a14', 4, True, .25 ) for sg in ( -1, 1 ) for a in ( 0, -.9 ) ]
	# the cab: sits over the engine, tall flat face, steps, mirrors
	cx, cw = 3.30, 1.23; prof = [ ( 4.02, .62 ), ( 4.12, .86 ), ( 4.12, 1.62 ), ( 4.02, 1.70 ), ( 3.86, 2.62 ), ( 3.74, 2.86 ), ( 3.50, 3.00 ), ( 2.34, 3.02 ), ( 2.24, 2.92 ), ( 2.20, 1.30 ), ( 2.20, .95 ), ( 2.36, .95 ) ]
	def shell( z0, tint, cut=() ): pass
	for sg in ( -1, 1 ):
		out = [ ( 4.10, .90 ), ( 4.10, 1.62 ), ( 4.00, 1.70 ), ( 3.85, 2.62 ), ( 3.72, 2.86 ), ( 3.50, 2.99 ), ( 2.34, 3.01 ), ( 2.24, 2.92 ), ( 2.20, .95 ), ( 2.42, .95 ), ( 2.46, 1.14 ), ( 2.58, 1.19 ), ( 3.52, 1.19 ), ( 3.66, 1.10 ), ( 3.70, .90 ) ]; win = [ ( 3.86, 1.72 ), ( 3.70, 2.62 ), ( 2.62, 2.66 ), ( 2.62, 1.66 ) ]
		from street import bridge as cutout; z = sg * cw; q = cutout( np.array( out if area( np.array( out ) ) > 0 else out[ ::-1 ] ), [ np.array( win if area( np.array( win ) ) < 0 else win[ ::-1 ] ) ] ); k.poly( 'metalpaint', q, ( 0, 0, z ), ( 1, 0, 0 ), ( 0, 1, 0 ), ( 0, 0, sg ), C ); k.poly( 'metalpaint', q, ( 0, 0, z - sg * .03 ), ( 1, 0, 0 ), ( 0, 1, 0 ), ( 0, 0, -sg ), '2a2c28' ); quad( k, 'shop', *( ( ( x, y, z - sg * .012 ) for x, y in ( win if sg < 0 else win[ ::-1 ] ) ) ), '3a4242' ); w2 = win + win[ :1 ]; k.tube( 'rubber', [ ( x, y, z + sg * .002 ) for x, y in w2 ], .011, 6, '0c0c0c', 1 )
		k.tube( 'plastic', [ ( 3.90, 1.72, z + sg * .002 ), ( 3.88, 1.25, z + sg * .002 ), ( 3.60, 1.20, z + sg * .002 ) ], .005, 4, '050505', 1 ); k.tube( 'plastic', [ ( 2.52, 1.24, z + sg * .002 ), ( 2.52, 2.78, z + sg * .002 ), ( 3.72, 2.74, z + sg * .002 ), ( 3.90, 1.72, z + sg * .002 ) ], .005, 4, '050505', 1 ); k.box( 'plastic', ( 2.68, 1.56, z + sg * .012 ), ( .17, .036, .024 ), .008, 2, '101010', lm=False )
		k.tube( 'metalpaint', [ ( 2.36, 1.3, z + sg * .045 ), ( 2.36, 2.5, z + sg * .045 ) ], .014, 8, '17181a', 1 ); [ k.box( 'metalgrey', ( 3.98, y, sg * 1.10 ), ( .26, .035, .26 ), .008, 1, '4a4c4e', lm=False ) for y in ( .46, .78 ) ]
		k.tube( 'metalpaint', [ ( 3.92, 2.72, z - sg * .02 ), ( 4.05, 2.74, z + sg * .22 ), ( 4.05, 1.92, z + sg * .22 ), ( 3.98, 1.90, z ) ], .013, 8, '141516', 1 ); k.box( 'plastic', ( 4.05, 2.42, z + sg * .23 ), ( .09, .44, .22 ), .03, 3, '141516', lm=False ); k.box( 'chrome', ( 4.003, 2.42, z + sg * .23 ), ( .004, .39, .18 ), .002, 1, 'd0d4d8', lm=False ); k.box( 'plastic', ( 4.05, 2.06, z + sg * .23 ), ( .08, .19, .20 ), .03, 3, '141516', lm=False ); k.box( 'chrome', ( 4.008, 2.06, z + sg * .23 ), ( .004, .15, .16 ), .002, 1, 'd0d4d8', lm=False )
		k.box( 'plastic', ( 4.13, .80, sg * .92 ), ( .10, .20, .40 ), .03, 2, '101112', lm=False )
		for i, z_ in enumerate( ( .82, .98 ) ): k.cyl( 'chrome', ( 4.184, .81, sg * z_ ), .062, .02, 'x', 24 ); k.cyl( 'opal', ( 4.19, .81, sg * z_ ), .052, .014, 'x', 22, 'fff4e0' ); k.out[ -1 ][ 'C' ][ :, 3 ] = 11.6 / 16 if i == 0 else .0
		k.box( 'opal', ( 4.17, .81, sg * 1.09 ), ( .03, .10, .06 ), .01, 1, 'ff8010', lm=False ); k.out[ -1 ][ 'C' ][ :, 3 ] = 0
	f = [ ( 4.10, .90 ), ( 4.10, 1.62 ), ( 4.00, 1.70 ) ]; g_ = lambda a, b, t, m_='metalpaint', w=cw: quad( k, m_, ( a[ 0 ], a[ 1 ], w ), ( a[ 0 ], a[ 1 ], -w ), ( b[ 0 ], b[ 1 ], -w ), ( b[ 0 ], b[ 1 ], w ), t ); g_( f[ 0 ], f[ 1 ], C ); g_( f[ 1 ], f[ 2 ], C ); g_( ( 3.985, 1.79 ), ( 3.862, 2.55 ), '3a4242', 'shop', 1.12 ); g_( f[ 2 ], ( 3.985, 1.79 ), '121314' ); g_( ( 3.862, 2.55 ), ( 3.85, 2.62 ), '121314' ); g_( ( 3.85, 2.62 ), ( 3.72, 2.86 ), C ); g_( ( 3.72, 2.86 ), ( 3.50, 2.99 ), C ); g_( ( 3.50, 2.99 ), ( 2.34, 3.01 ), C ); g_( ( 2.34, 3.01 ), ( 2.24, 2.92 ), C ); g_( ( 2.24, 2.92 ), ( 2.20, .95 ), C )
	[ quad( k, 'metalpaint', ( 3.985, 1.79, sg * 1.12 if sg < 0 else 1.23 ), ( 3.985, 1.79, -1.23 if sg < 0 else 1.12 ), ( 3.862, 2.55, -1.23 if sg < 0 else 1.12 ), ( 3.862, 2.55, sg * 1.12 if sg < 0 else 1.23 ), C ) for sg in ( -1, 1 ) ]; [ k.box( 'plastic', ( 4.115, y, 0 ), ( .05, .055, 1.7 ), .012, 2, '121314', lm=False ) for y in np.arange( 1.02, 1.50, .085 ) ]; k.box( 'metalpaint', ( 4.16, .62, 0 ), ( .20, .30, 2.46 ), .03, 2, '17181a', lm=False ); [ k.tube( 'steel', [ ( 4.26, .60, z - .05 ), ( 4.33, .60, z - .05 ), ( 4.33, .60, z + .05 ), ( 4.26, .60, z + .05 ) ], .014, 8, '7c7e80', 1 ) for z in ( -.45, .45 ) ]
	[ k.tube( 'rubber', [ ( 4.015, 1.74, z ), ( 3.975, 2.02, z + .38 ) ], .008, 5, '0a0a0a', 1 ) for z in ( -.85, -.05, .50 ) ]; k.box( 'opal', ( 3.80, 2.80, 0 ), ( .03, .05, .9 ), .01, 1, 'ff9018', lm=False ); k.out[ -1 ][ 'C' ][ :, 3 ] = 7.4 / 16; _in( k, T( 4.135, 1.535, 0 ) @ R( 'y', 90 ), letters, '4 S 07', .10, 'metalpaint', 'b8b4a0', 'heavy', .003, .14 )
	k.box( 'plastic', ( 3.72, 1.62, 0 ), ( .42, .22, 2.3 ), .05, 2, '17181a', lm=False ); [ ( k.box( 'leather', ( 2.95, 1.62, z ), ( .5, .16, .52 ), .05, 2, '232425', lm=False ), k.box( 'leather', ( 2.68, 2.05, z ), ( .16, .85, .50 ), .06, 2, '232425', lm=False ) ) for z in ( -.62, .62 ) ]; k.box( 'carpet', ( 3.1, 1.22, 0 ), ( 1.6, .04, 2.3 ), 0, 0, '141414', lm=False )
	with k.at( T( 3.45, 1.80, -.62 ), R( 'z', 62 ), R( 'y', 90 ) ): t = np.linspace( 0, 2 * np.pi, 25 ); k.tube( 'leather', [ ( .23 * np.cos( a ), .23 * np.sin( a ), 0 ) for a in t ], .016, 8, '101012', 1, False ); k.box( 'plastic', ( 0, 0, 0 ), ( .44, .07, .02 ), .01, 1, '101012', lm=False )
	[ k.tube( 'chrome', [ ( 2.12, .9, z ), ( 2.12, 3.1, z ), ( 2.05, 3.25, z ) ], .055, 16, '8a8078', 4 ) for z in ( 1.05, ) ]; hose( k, ( 2.18, 1.6, -.3 ), ( 2.05, 1.7, -.2 ), .25, .014, 'rubber', 'a81810' ); hose( k, ( 2.18, 1.6, -.1 ), ( 2.05, 1.7, 0 ), .25, .014, 'rubber', '1840a8' )
	for n, sg in ( ( 'doorL', -1 ), ( 'doorR', 1 ) ):
		k = g.part( n, ( x0, 0, sg * 1.21 ), ( 0, 1, 0 ), up=n ); k.box( 'metalpaint', ( x0 - .02, ( fl + top ) / 2 + .01, sg * .605 ), ( .045, top - fl - .06, 1.19 ), .008, 2, C, lm=False ); [ k.box( 'metalpaint', ( x0 - .045, y, sg * .605 ), ( .012, .05, 1.08 ), .005, 1, C, lm=False ) for y in np.linspace( fl + .3, top - .3, 6 ) ]; k.tube( 'steel', [ ( x0 - .065, fl - .02, sg * .13 ), ( x0 - .065, top - .06, sg * .13 ) ], .015, 10, 'a8aaac', 1 ); k.box( 'steel', ( x0 - .07, fl + .75, sg * .24 ), ( .03, .035, .26 ), .008, 2, 'a8aaac', lm=False ); [ k.box( 'steel', ( x0 - .05, y, sg * 1.17 ), ( .05, .10, .09 ), .008, 1, '7c7e80', lm=False ) for y in np.linspace( fl + .25, top - .3, 4 ) ]; k.box( 'rubber', ( x0 - .018, ( fl + top ) / 2, sg * .008 ), ( .05, top - fl - .06, .016 ), .004, 1, '0c0c0c', lm=False )
	k = g.part( 'ramp', ( x0 - .06, fl - .06, 0 ), up='ramp' ); L_ = 2.75
	for z in ( -.46, .46 ): k.box( 'metalgrey', ( x0 - .06 - L_ / 2, fl - .06, z ), ( L_, .09, .05 ), .006, 1, 'a8aaac', lm=False )
	[ k.box( 'metalgrey', ( x0 - .10 - i * .115, fl - .03, 0 ), ( .055, .028, .90 ), .005, 1, 'a8aaac', lm=False ) for i in range( 23 ) ]; g.meta.update( ramp=[ x0 - .06, fl, L_ ], doors=x0, kg=9500 ); return g
CARS[ 'pick' ] = dict( L=5.35, W=2.00, wb=3.25, fo=.95, r=.41, top=[ ( 0, .55 ), ( .04, .95 ), ( .14, 1.12 ), ( .5, 1.18 ), ( 1.25, 1.24 ), ( 1.82, 1.70 ), ( 2.15, 1.84 ), ( 2.7, 1.86 ), ( 3.18, 1.82 ), ( 3.42, 1.60 ), ( 3.50, 1.20 ), ( 3.60, 1.165 ), ( 5.2, 1.16 ), ( 5.32, 1.12 ), ( 5.35, .62 ) ], belt=[ ( 0, .82 ), ( .5, 1.08 ), ( 1.2, 1.13 ), ( 3.2, 1.16 ), ( 5.35, 1.15 ) ], cowl=1.28, head=2.10, tail0=3.24, tail1=3.48, bp=2.44, side=( 1.55, 3.36 ) )
def guntruck():
	g = Rig( 300 ); q = CARS[ 'pick' ]; k = g.part( 'body' ); C = '1b1d1f'; k0 = Kit( 5 ); k0.room = 'out'; n0 = {}
	import wheels as wh; real = wh.wheel; wh.wheel = lambda k, x, y, z, R_, sg, style=0: n0.__setitem__( ( round( x, 3 ), sg ), z )
	car( k, 'pick', C, 7, 1, True, 'HB 04 117' ); wh.wheel = real
	for i, ( ( x, sg ), z ) in enumerate( sorted( n0.items() ) ):
		w = g.part( f'w{ i }', ( x, q[ 'r' ], z + sg * .03 ), wheel=q[ 'r' ], **( dict( up='steer' ) if x > 0 else {} ) ); tyre( w, q[ 'r' ], .28, .235, 26, 4, .013 )
		with w.at( *( [ R( 'y', 180 ) ] if sg < 0 else [] ) ): w.lathe( 'metalpaint', [ ( .24, .11 ), ( .235, .125 ), ( .215, .12 ), ( .205, .04 ), ( .12, .06 ), ( .09, .075 ), ( .085, .10 ), ( 0, .105 ) ], 30, tint='2a2c2e', ax='z' ); [ w.cyl( 'steel', ( .10 * np.cos( a ), .10 * np.sin( a ), .078 ), .011, .02, 'z', 6 ) for a in np.arange( 6 ) * np.pi / 3 ]; [ w.cyl( 'iron', ( .165 * np.cos( a ), .165 * np.sin( a ), .055 ), .022, .016, 'z', 12, '060606' ) for a in ( np.arange( 6 ) + .5 ) * np.pi / 3 ]
	L = q[ 'L' ]; P = '26292b'   # added armour, bolted on
	for sg in ( -1, 1 ):
		z = sg * 1.035; slab( k, 'metalpaint', P, [ ( -.98, .56 ), ( 1.02, .56 ), ( 1.02, 1.14 ), ( .60, 1.17 ), ( -.98, 1.17 ) ], .012, T( .10, 0, z ) ); bolts( k, [ ( x, y, z + sg * .008 ) for x in np.linspace( -.82, 1.06, 6 ) for y in ( .62, 1.10 ) ], ( 0, 0, 1 ), .011, .012 )
		slab( k, 'metalpaint', P, [ ( -.86, 1.22 ), ( .70, 1.22 ), ( .28, 1.74 ), ( -.70, 1.74 ), ( -.86, 1.6 ) ], .010, T( .08, 0, sg * .985 ), R( 'x', -sg * 7 ) ) if 0 else [ k.box( 'metalpaint', ( x, 1.46, sg * ( .955 ) ), ( .05, .56, .012 ), .003, 1, P, lm=False ) for x in ( -.55, -.05, .45 ) ]
		slab( k, 'metalpaint', P, [ ( -2.52, .72 ), ( -2.10, .72 ), ( -2.02, .94 ), ( -1.20, .94 ), ( -1.10, .72 ), ( -.92, .72 ), ( -.92, 1.62 ), ( -2.52, 1.62 ) ], .012, T( 0, 0, sg * 1.03 ) ); bolts( k, [ ( x, y, sg * 1.04 ) for x in np.linspace( -2.45, -1.0, 6 ) for y in ( 1.00, 1.55 ) ], ( 0, 0, 1 ), .011, .012 )
		k.tube( 'metalpaint', [ ( 1.0, .42, sg * 1.06 ), ( -.9, .42, sg * 1.06 ) ], .035, 12, '141516', 1 ); [ k.tube( 'metalpaint', [ ( x, .42, sg * 1.06 ), ( x, .5, sg * .85 ) ], .02, 8, '141516', 1 ) for x in ( .8, 0, -.7 ) ]
		k.tube( 'metalpaint', [ ( -.92, 1.16, sg * .85 ), ( -1.00, 1.92, sg * .80 ), ( -1.00, 1.95, 0 ) ], .03, 12, '141516', 1 ); k.box( 'metalpaint', ( -1.55, 1.24, sg * .72 ), ( .60, .20, .16 ), .01, 1, OL, lm=False ); [ k.box( 'metalpaint', ( -2.25 , 1.30, sg * .72 ), ( .16, .36, .24 ), .03, 2, '3a3c30', lm=False ) ]
	slab( k, 'metalpaint', P, [ ( -1.03, .94 ), ( 1.03, .94 ), ( 1.03, 1.55 ), ( -1.03, 1.55 ) ], .012, T( -2.53, 0, 0 ), R( 'y', 90 ) ); k.tube( 'metalpaint', [ ( 2.62, .52, -.95 ), ( 2.86, .56, -.72 ), ( 2.90, .56, .72 ), ( 2.62, .52, .95 ) ], .05, 14, '141516', 5 ); [ k.tube( 'metalpaint', [ ( 2.86, .56, z ), ( 2.84, 1.05, z ), ( 2.52, 1.22, z ) ], .032, 12, '141516', 4 ) for z in ( -.45, .45 ) ]; k.tube( 'metalpaint', [ ( 2.84, 1.02, -.45 ), ( 2.84, 1.02, .45 ) ], .032, 12, '141516', 1 ); k.box( 'metalgrey', ( 2.80, .62, 0 ), ( .22, .16, .50 ), .02, 2, '2a2c2e', lm=False ); k.cyl( 'steel', ( 2.80, .62, 0 ), .06, .30, 'z', 18, '6a6c6e' ); k.tube( 'steel', [ ( 2.92, .60, -.03 ), ( 2.99, .56, 0 ), ( 2.95, .50, .03 ) ], .012, 8, 'a8aaac', 4 )
	for z in ( -.62, -.36, .36, .62 ): k.cyl( 'plastic', ( .42, 1.915, z ), .075, .07, 'x', 24, '101112' ); k.cyl( 'opal', ( .458, 1.915, z ), .066, .008, 'x', 22, 'fff4e0' ); k.out[ -1 ][ 'C' ][ :, 3 ] = 0
	_in( k, T( .10, .80, 1.043 ), letters, 'HALBERD', .17, 'metalpaint', '9a9c9c', 'heavy', .002, .16 ); _in( k, T( .10, .80, -1.043 ) @ R( 'y', 180 ), letters, 'HALBERD', .17, 'metalpaint', '9a9c9c', 'heavy', .002, .16 )
	px = -1.62; k.cyl( 'metalpaint', ( px, 1.44, 0 ), .075, .56, 'y', 22, '1e2022', .01 ); k.cyl( 'metalpaint', ( px, 1.19, 0 ), .24, .04, 'y', 26, '1e2022', .006 ); bolts( k, [ ( px + .20 * np.cos( a ), 1.215, .20 * np.sin( a ) ) for a in np.arange( 8 ) * np.pi / 4 ], ( 0, 1, 0 ), .012, .012 )
	k = g.part( 'ring', ( px, 1.72, 0 ), ( 0, 1, 0 ), up='yaw' ); k.box( 'metalpaint', ( px, 1.76, 0 ), ( .16, .10, .13 ), .012, 2, '1e2022', lm=False ); [ k.box( 'metalpaint', ( px + .02, 1.88, z ), ( .12, .20, .018 ), .006, 1, '1e2022', lm=False ) for z in ( -.062, .062 ) ]
	for sg in ( -1, 1 ): slab( k, 'metalpaint', P, [ ( .10, -.34 ), ( .50, -.24 ), ( .50, .30 ), ( .34, .46 ), ( .10, .46 ), ( .10, .08 ) , ( .07, .04 ), ( .07, -.10 ), ( .10, -.14 ) ] if sg > 0 else [ ( -x, y ) for x, y in ( ( .10, -.34 ), ( .50, -.24 ), ( .50, .30 ), ( .34, .46 ), ( .10, .46 ), ( .10, .08 ), ( .07, .04 ), ( .07, -.10 ), ( .10, -.14 ) ) ][ ::-1 ], .014, T( px + .40, 1.95, 0 ), R( 'y', 90 - sg * 0 ), R( 'x', 8 ) ); k.tube( 'metalpaint', [ ( px + .05, 1.80, sg * .07 ), ( px + .38, 1.80, sg * .22 ) ], .016, 8, '141516', 1 )
	k.box( 'shop', ( px + .385, 2.27, 0 ), ( .03, .20, .20 ), .004, 1, '3a4644', lm=False ); k.box( 'metalpaint', ( px + .06, 1.84, -.24 ), ( .30, .22, .17 ), .01, 2, OL, lm=False )   # the ammunition box
	k = g.part( 'gun', ( px, 1.92, 0 ), up='pitch' ); k.box( 'metalgrey', ( px - .06, 1.92, 0 ), ( .62, .14, .09 ), .010, 2, '26282a', lm=False ); k.box( 'metalgrey', ( px - .03, 2.0, 0 ), ( .50, .035, .10 ), .010, 2, '26282a', lm=False ); k.tube( 'steel', [ ( px + .24, 1.92, 0 ), ( px + 1.22, 1.92, 0 ) ], [ .024, .019 ], 18, '3a3c3e', 1 ); k.tube( 'metalgrey', [ ( px + .24, 1.92, 0 ), ( px + .62, 1.92, 0 ) ], .040, 18, '26282a', 1 )
	for i in range( 6 ):
		for a in range( 6 ): b = a * np.pi / 3; k.cyl( 'iron', ( px + .29 + i * .055, 1.92 + .0395 * np.cos( b ), .0395 * np.sin( b ) ), .011, .012, 'y' if a % 3 == 0 else 'z', 8, '060606' )
	k.lathe( 'steel', [ ( .019, 0 ), ( .031, .01 ), ( .031, .03 ), ( .024, .035 ), ( .024, .05 ), ( .031, .055 ), ( .031, .08 ), ( .024, .085 ), ( .024, .10 ), ( .031, .105 ), ( .031, .13 ), ( .012, .13 ), ( .012, .02 ) ], 20, ( px + 1.21, 1.92, 0 ), '3a3c3e', 'x' ); [ k.tube( 'metalgrey', [ ( px - .37, 1.95, sg * .02 ), ( px - .46, 1.96, sg * .06 ), ( px - .47, 1.88, sg * .065 ) ], .013, 10, '1a1a1a', 4 ) for sg in ( -1, 1 ) ]; k.box( 'metalgrey', ( px - .38, 1.92, 0 ), ( .03, .12, .10 ), .006, 1, '26282a', lm=False )
	t = np.linspace( 0, 1, 12 ); [ k.cyl( 'brass', ( px + .02, 1.93 - .035 * np.sin( np.pi * u ) , -.05 - .14 * u ), .0098, .115, 'x', 10, 'b08838' ) for u in t ]; g.meta.update( muzzle=( px + 1.34, 1.92, 0 ), kg=3400, base=q[ 'wb' ], stand=( px - .62, 1.17, 0 ) ); return g
# ---- the tank
def tank():
	g = Rig( 400 ); C = '4a4c38'; k = g.part( 'body' ); hx = 3.45; W = 1.72; T0 = '3c3e2e'
	sec = [ ( -hx, 1.18, .95 ), ( -hx, .60, .95 ), ( -2.9, .42, .95 ), ( 2.35, .42, .95 ), ( 3.35, .92, .95 ), ( 3.42, 1.02, .95 ), ( 1.55, 1.50, .95 ), ( -hx, 1.50, .95 ) ]; q = [ ( x, y ) for x, y, _ in sec ][ 1: ]
	with k.at( T( 0, 0, 0 ) ): k.prism( 'metalpaint', q, 2.05, .02, 2, C )
	k.box( 'metalpaint', ( -.45, 1.38, 0 ), ( 6.0, .26, 3.36 ), .03, 2, C, lm=False ); wedge = [ ( 2.45, 1.50 ), ( 2.55, 1.25 ), ( 3.30, 1.02 ), ( 3.42, 1.03 ), ( 2.60, 1.42 ) ]
	with k.at( T( 0, 0, 0 ) ): k.prism( 'metalpaint', wedge, 3.36, .01, 2, C )
	for i in range( 3 ):   # bricks that burst outward, on the sloped nose
		for j in range( 9 ):
			with k.at( T( 1.75 + i * .52, 1.505 - i * .134, -1.24 + j * .31 ), R( 'z', -14.4 ) ): k.box( 'metalpaint', ( .22, .055, 0 ), ( .47, .085, .285 ), .012, 2, C if ( i * 7 + j * 3 ) % 5 else T0, lm=False ); bolts( k, [ ( .22 + a, .10, b ) for a in ( -.19, .19 ) for b in ( -.10, .10 ) ], ( 0, 1, 0 ), .011, .010 )
	for sg in ( -1, 1 ):   # skirts, boxes, lamps
		for i in range( 6 ): x = 2.55 - i * 1.0; slab( k, 'metalpaint', C if i % 3 else T0, chamfer( .97, .62, .04 ), .035, T( x - .3, 1.12, sg * 1.74 ), R( 'x', -sg * 2 ) ); bolts( k, [ ( x - .3 + a, 1.12 + b, sg * 1.765 ) for a in ( -.40, .40 ) for b in ( -.24, .24 ) ], ( 0, 0, 1 ), .014, .014 ); slab( k, 'rubber', '141414', [ ( -.48, -.14 ), ( .48, -.14 ), ( .48, .14 ), ( -.48, .14 ) ], .016, T( x - .3, .72, sg * 1.735 ) )
		for i in range( 4 ): x = 1.2 - i * 1.05; k.box( 'metalpaint', ( x, 1.63, sg * 1.42 ), ( .98, .24, .52 ), .02, 2, C, lm=False ); [ k.box( 'steel', ( x + a, 1.63, sg * 1.685 ), ( .05, .08, .012 ), .003, 1, '6a6c60', lm=False ) for a in ( -.3, .3 ) ]
		k.box( 'metalpaint', ( 2.75, 1.42, sg * 1.35 ), ( .20, .18, .34 ), .03, 2, T0, lm=False ); k.cyl( 'opal', ( 2.855, 1.42, sg * 1.35 ), .06, .012, 'x', 20, 'f4f0e0' ); k.out[ -1 ][ 'C' ][ :, 3 ] = 0; k.tube( 'metalpaint', [ ( 2.70, 1.36, sg * 1.55 ), ( 2.98, 1.36, sg * 1.52 ), ( 2.98, 1.56, sg * 1.35 ), ( 2.98, 1.36, sg * 1.18 ), ( 2.70, 1.36, sg * 1.15 ) ], .011, 8, T0, 4 )
		k.tube( 'steel', [ ( 2.2, 1.53, sg * 1.10 ), ( .5, 1.55, sg * 1.13 ), ( -1.5, 1.54, sg * 1.12 ), ( -3.1, 1.53, sg * 1.05 ) ], .018, 10, '4a4844', 5 ); [ k.tube( 'steel', [ ( 3.36, .80, sg * z ), ( 3.50, .80, sg * z ), ( 3.50, .80, sg * ( z + .12 ) ), ( 3.36, .80, sg * ( z + .12 ) ) ], .024, 10, '4a4c40', 1 ) for z in ( .62, ) ]
		for i in range( 6 ): x = 2.02 - i * .86; k.cyl( 'iron', ( x, .46, sg * 1.10 ), .07, .3, 'z', 12, '1a1a1a' )
		k.cyl( 'metalpaint', ( -3.05, 1.56, sg * .0 ), .01, .01, 'y', 6, C )
	for i in range( 14 ): k.box( 'metalpaint', ( -2.0 - i * .095, 1.525, 0 ), ( .055, .05, 1.8 ), .008, 1, T0, lm=False )
	[ k.cyl( 'metalpaint', ( -3.62, 1.12, z ), .20, .9, 'z', 26, '4a4438', .02 ) for z in ( -.62, .62 ) ]; [ [ ring_( k, 'steel', '3a3a34', .200, .212, zz - .02, zz + .02, 26, ( -3.62, 1.12, 0 ) ) for zz in ( z - .28, z + .28 ) ] for z in ( -.62, .62 ) ]; k.lathe( 'metalpaint', [ ( .33, 0 ), ( .33, .05 ), ( .30, .07 ), ( 0, .08 ) ], 30, ( 1.72, 1.50, 0 ), C ); k.box( 'metalpaint', ( 2.0, 1.55, 0 ), ( .10, .08, .5 ), .02, 1, T0, lm=False ); k.box( 'shop', ( 2.05, 1.555, 0 ), ( .012, .05, .40 ), .003, 1, '1a2624', lm=False )
	X = [ 2.02 - i * .86 for i in range( 6 ) ]
	for sg, s in ( ( -1, 'L' ), ( 1, 'R' ) ):
		for i, x in enumerate( X ):
			w = g.part( f'{ s }{ i }', ( x, .46, sg * 1.38 ), wheel=.335, side=sg ); [ ( ring_( w, 'rubber', '1a1a1a', .29, .335, z - .075, z + .075, 36 ), w.lathe( 'metalpaint', [ ( .29, -.07 ), ( .27, -.03 ), ( .16, .02 ), ( .10, .05 ), ( .09, .09 ), ( 0, .095 ) ] if z * sg > 0 else [ ( .29, -.07 ), ( .25, 0 ), ( .1, 0 ), ( 0, 0 ) ], 30, ( 0, 0, z ), C, 'z' ) ) for z in ( -.12, .12 ) ]
			with w.at( T( 0, 0, sg * .12 ), *( [ R( 'y', 180 ) ] if sg < 0 else [] ) ): w.lathe( 'metalpaint', [ ( .285, .03 ), ( .26, .035 ), ( .15, .055 ), ( .10, .10 ), ( .09, .13 ), ( 0, .135 ) ], 30, tint=C, ax='z' ); bolts( w, [ ( .13 * np.cos( a ), .13 * np.sin( a ), .075 ) for a in np.arange( 8 ) * np.pi / 4 ], ( 0, 0, 1 ), .012, .016 )
		for n, x, y, r_, teeth in ( ( 'S', -3.0, .72, .31, 13 ), ( 'I', 2.86, .74, .29, 0 ) ):
			w = g.part( f'{ s }{ n }', ( x, y, sg * 1.38 ), wheel=r_, side=sg )
			for z in ( -.17, .17 ):
				ring_( w, 'metalpaint', T0, .08, r_ - .03, z - .02, z + .02, 26 )
				for a in range( teeth ):
					with w.at( R( 'z', 360 / teeth * a ), T( 0, 0, z ) ): w.prism( 'steel', [ ( -.045, r_ - .05 ), ( .045, r_ - .05 ), ( .018, r_ + .035 ), ( -.018, r_ + .035 ) ], .04, .004, 1, '6a6862' )
			w.cyl( 'metalpaint', ( 0, 0, 0 ), .11, .42, 'z', 20, C )
	w = g.part( 'link', ( 0, 0, 0 ), many=True ); w.box( 'iron', ( 0, .018, 0 ), ( .128, .036, .52 ), .006, 1, '3a3834', lm=False ); [ w.box( 'rubber', ( 0, -.012, z ), ( .100, .030, .20 ), .006, 1, '1c1c1c', lm=False ) for z in ( -.125, .125 ) ]; w.cyl( 'steel', ( .072, .018, 0 ), .014, .56, 'z', 8, '6a6862' ); w.prism( 'iron', [ ( -.03, .03 ), ( .03, .03 ), ( .016, .10 ), ( -.016, .10 ) ], .05, .004, 1, '4a4844' )
	# the turret, low and folded, its gun, sights, smoke pots, whips
	k = g.part( 'turret', ( .15, 1.52, 0 ), ( 0, 1, 0 ), up='yaw' ); tq = [ ( 1.62, .34 ), ( 1.75, 0 ), ( 1.62, -.34 ), ( .70, -1.36 ), ( -.60, -1.48 ), ( -1.75, -1.22 ), ( -1.85, 0 ), ( -1.75, 1.22 ), ( -.60, 1.48 ), ( .70, 1.36 ) ]; k.loft( 'metalpaint', [ [ ( .15 + x * s + dx, y, z * s ) for x, z in tq[ ::-1 ] ] for s, y, dx in ( ( .80, 1.52, 0 ), ( .98, 1.60, 0 ), ( 1.0, 1.72, 0 ), ( .985, 1.78, 0 ), ( .80, 2.20, -.10 ), ( .76, 2.23, -.10 ), ( .02, 2.25, -.10 ) ) ], C )
	for sg in ( -1, 1 ):
		for i in range( 4 ):
			for j in range( 2 ):
				a = np.array( ( 1.62 + .15, .36 * sg ) ); b = np.array( ( .70 + .15, 1.36 * sg ) ); u = ( i + .5 ) / 4; p = a + ( b - a ) * u; an = np.degrees( np.arctan2( ( b - a )[ 1 ], ( b - a )[ 0 ] ) )
				with k.at( T( p[ 0 ] * ( 1 - .09 * j ) - .05 * j, 1.80 + j * .19, p[ 1 ] * ( 1 - .09 * j ) ), R( 'y', -an ), R( 'x', sg * -64 ) ): k.box( 'metalpaint', ( 0, .02 * 1, 0 ), ( .31, .11, .20 ), .012, 2, C if ( i + j ) % 3 else T0, lm=False )
		for i in range( 6 ):
			with k.at( T( .30 - i * .13, 1.93, sg * 1.36 ), R( 'x', sg * 40 ), R( 'z', -24 ) ): k.cyl( 'metalpaint', ( 0, .12, 0 ), .045, .24, 'y', 16, T0 ); k.cyl( 'rubber', ( 0, .245, 0 ), .040, .012, 'y', 14, '0c0c0c' )
		k.tube( 'plastic', [ ( -1.35, 2.2, sg * .85 ), ( -1.45, 3.3, sg * .87 ), ( -1.75, 4.5, sg * .9 ) ], [ .012, .007, .004 ], 6, '1a1a1a', 5 ); k.box( 'metalpaint', ( -1.95, 1.90, sg * .55 ), ( .42, .40, .95 ), .03, 2, C, lm=False )
	k.lathe( 'metalpaint', [ ( .36, 0 ), ( .36, .10 ), ( .33, .12 ), ( .33, .12 ), ( 0, .15 ) ], 30, ( -.35, 2.20, -.50 ), C ); k.lathe( 'metalpaint', [ ( .36, 0 ), ( .36, .16 ), ( .33, .18 ), ( .33, .18 ), ( 0, .21 ) ], 30, ( -.35, 2.20, .50 ), C )
	for a in np.arange( 8 ) * np.pi / 4: k.box( 'metalpaint', ( -.35 + .37 * np.cos( a ), 2.30, .50 + .37 * np.sin( a ) ), ( .10, .10, .10 ), .015, 1, T0, lm=False )
	k.box( 'metalpaint', ( .55, 2.34, .55 ), ( .34, .30, .30 ), .03, 2, C, lm=False ); k.box( 'shop', ( .723, 2.36, .55 ), ( .012, .16, .20 ), .004, 1, '40281a', lm=False ); k.box( 'metalpaint', ( -.32, 2.52, .52 ), ( .28, .26, .24 ), .03, 2, C, lm=False ); k.box( 'shop', ( -.178, 2.54, .52 ), ( .012, .14, .16 ), .004, 1, '40281a', lm=False ); k.tube( 'metalgrey', [ ( -.10, 2.62, .30 ), ( .85, 2.64, .30 ) ], [ .032, .018 ], 12, '232527', 1 ); k.box( 'metalgrey', ( -.30, 2.62, .30 ), ( .46, .14, .09 ), .01, 2, '232527', lm=False ); k.box( 'metalpaint', ( -.28, 2.52, .14 ), ( .28, .20, .16 ), .01, 1, OL, lm=False )
	_in( k, T( -.75, 1.90, 1.40 ) @ R( 'x', -22 ), letters, '217', .26, 'metalpaint', 'c8c4b0', 'heavy', .003, .14 ); _in( k, T( -.75, 1.90, -1.40 ) @ R( 'y', 180 ) @ R( 'x', -22 ), letters, '217', .26, 'metalpaint', 'c8c4b0', 'heavy', .003, .14 )
	k = g.part( 'gun', ( 1.45, 1.90, 0 ), up='pitch' ); k.box( 'metalpaint', ( 1.72, 1.90, 0 ), ( .55, .42, .62 ), .08, 3, C, lm=False ); k.tube( 'metalpaint', [ ( 1.9, 1.90, 0 ), ( 2.3, 1.90, 0 ) ], [ .15, .12 ], 26, T0, 1 ); k.tube( 'metalpaint', [ ( 2.25, 1.90, 0 ), ( 6.55, 1.90, 0 ) ], [ .098, .078 ], 26, C, 1 ); k.tube( 'metalpaint', [ ( 4.0, 1.90, 0 ), ( 4.75, 1.90, 0 ) ], .135, 26, C, 1 ); [ k.tube( 'steel', [ ( x, 1.90, 0 ), ( x + .03, 1.90, 0 ) ], .106 if x < 4 else .096, 26, '4a4c40', 1 ) for x in ( 2.8, 3.4, 5.2, 5.8 ) ]; k.tube( 'metalpaint', [ ( 6.45, 1.90, 0 ), ( 6.60, 1.90, 0 ) ], .096, 26, T0, 1 ); k.lathe( 'iron', [ ( .0625, 0 ), ( .060, -.001 ), ( .058, -.6 ), ( 0, -.6 ) ], 22, ( 6.605, 1.90, 0 ), '060606', 'x' ); k.cyl( 'iron', ( 2.02, 1.92, .20 ), .02, .05, 'x', 10, '060606' )
	g.meta.update( muzzle=( 6.62, 1.90, 0 ), kg=48000, track=dict( z=1.38, w=[ [ x, .46, .335 ] for x in X ] + [ [ 2.86, .74, .29 ], [ -3.0, .72, .31 ] ], pitch=.150 ) ); return g
MODELS = dict( percheron=percheron, hauler=hauler, guntruck=guntruck, tank=tank )
Q = R( 'y', -90 )[ :3, :3 ]; turn = lambda v: ( np.asarray( v, float ) @ Q.T ).round( 5 ).tolist()
def make( n ):
	from folk import opened; t0 = time.time(); g = MODELS[ n ](); al = []
	for nm, p in g.parts.items():
		pv = np.array( p[ 'pivot' ] )
		for q in p[ 'k' ].out: q[ 'local' ] = 'wheel' in p or 'many' in p; al.append( ( q[ 'P' ] + ( pv if q[ 'local' ] else 0 ) )[ q[ 'F' ] ] ) if not p.get( 'many' ) else None
	tr = np.concatenate( al ); o = {}; tri = 0
	for nm, p in g.parts.items():
		pv = np.array( p[ 'pivot' ], float ); gr = {}
		for q in p[ 'k' ].out:
			W_ = q[ 'P' ] + ( pv if q[ 'local' ] else 0 ); L_ = W_ - pv; C = np.clip( q[ 'C' ].astype( float ), 0, 1 ); kind = q[ 'mat' ]
			if kind not in ( 'opal', ): C[ :, 3 ] = np.clip( opened( tr, W_ + q[ 'N' ] * .004, q[ 'N' ], 40, .45 if n != 'percheron' else .30 ) * 1.08, .04, 1 ) if not p.get( 'many' ) else .55
			C[ :, :3 ] = np.sqrt( C[ :, :3 ] ); gr.setdefault( kind, [] ).append( ( L_ @ Q.T, q[ 'N' ] @ Q.T, np.concatenate( [ q[ 'T' ][ :, :3 ] @ Q.T, q[ 'T' ][ :, 3: ] ], 1 ), q[ 'U' ], C, q[ 'F' ][ :, [ 0, 2, 1 ] ] ) )
		s = []
		for m, ps in gr.items(): k = np.cumsum( [ 0 ] + [ len( x[ 0 ] ) for x in ps ] ); s.append( ( m, *[ np.concatenate( [ x[ i ] for x in ps ] ).astype( f4 ) for i in range( 5 ) ], np.concatenate( [ x[ 5 ] + b for x, b in zip( ps, k ) ] ).astype( np.int32 ) ) ); tri += len( s[ -1 ][ 6 ] )
		lo, hi = np.concatenate( [ x[ 1 ] for x in s ] ).min( 0 ), np.concatenate( [ x[ 1 ] for x in s ] ).max( 0 ); o[ nm ] = dict( pivot=turn( pv ), axis=turn( p[ 'axis' ] ), up=p[ 'up' ], wheel=p.get( 'wheel', 0 ), side=p.get( 'side', 0 ), lo=lo.tolist(), hi=hi.tolist(), s=s )
	print( n, tri, 'triangles', len( o ), 'parts', round( time.time() - t0, 1 ), 's', flush=True ); return o, g.meta
def write_( res ):
	B = bytearray(); H = {}
	def put( a ):
		while len( B ) % 16: B.append( 0 )
		o = len( B ); b = np.ascontiguousarray( a ).tobytes(); B.extend( b ); return [ o, len( b ) ]
	conv = lambda v: turn( v ) if isinstance( v, tuple ) and len( v ) == 3 and not isinstance( v[ 0 ], tuple ) else [ conv( x ) for x in v ] if isinstance( v, tuple ) else v
	for n, ( o, meta ) in res.items():
		H[ n ] = dict( meta={ a: conv( b ) for a, b in meta.items() }, parts={ nm: { **{ a: b for a, b in p.items() if a != 's' }, 's': [ dict( mat=m, P=put( P ), N=put( N ), T=put( t ), U=put( U ), C=put( C ), F=put( F ) ) for m, P, N, t, U, C, F in p[ 's' ] ] } for nm, p in o.items() } )
	d = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game/world/' ); open( d + 'fleet.bin', 'wb' ).write( B ); json.dump( H, open( d + 'fleet.json', 'w' ), separators=( ',', ':' ) ); print( 'fleet.bin', round( len( B ) / 1e6, 1 ), 'MB' )
if __name__ == '__main__':
	import multiprocessing as mp, pickle; ns = sys.argv[ 1: ] or list( MODELS ); keep = '/tmp/claude-0/s/690573811639/scratchpad/iv/fleet.pkl'; old = pickle.load( open( keep, 'rb' ) ) if os.path.exists( keep ) else {}
	with mp.get_context( 'fork' ).Pool( 3 ) as p: old.update( dict( zip( ns, p.map( make, ns, chunksize=1 ) ) ) )
	pickle.dump( old, open( keep, 'wb' ) ); write_( old )
