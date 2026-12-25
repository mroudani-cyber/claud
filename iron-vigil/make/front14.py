# front14.py : Salt Street 14 from outside: front, yard side and roof, with holes exactly where house.py has its windows. House measure -> city: x + 51.9, y + 3.25, z + 7.7
from ground import *; from street import *; from flat import Hole
from homes import plan
from house import ROOFS, SY, X0, X1
DX, DY, DZ = 51.9, 3.25, 7.7; W14 = 18.4; TOP = DY + SY * 3   # the roof's floor
COL, STN, FR = 'cdbf9e', 'e2dccb', 'dcd9cf'
def mirror( x ): return 18.3 - x   # the flat across the landing is the same one turned over
def fronts():  # -> front windows ( x, y0, w, h, real ), yard windows
	P = plan(); F, B = [], []
	for f in range( 1, 4 ):
		y = DY + SY * ( f - 1 ); real = f < 3
		for n in ( 'w1', 'w2', 'w3', 'w4' ):
			h = P[ n ]; m = ( h.q0 + h.q1 ) / 2; F.append( ( m, y + h.y0, h.w, h.h, real, f ) )
			if n != 'w4': F.append( ( mirror( m ), y + h.y0, h.w, h.h, False, f ) )
		for n in ( 'wk', 'wb', 'ws' ): h = P[ n ]; m = ( h.q0 + h.q1 ) / 2; B += [ ( m, y + h.y0, h.w, h.h, real, f ), ( mirror( m ), y + h.y0, h.w, h.h, False, f ) ]
	for i in range( 4 ): B.append( ( 9.10, DY - SY + SY * i + SY / 2 + .85, 1.10, 1.30, True, 9 ) )
	return F, B
def filled( k, who, x, y, w, h, W, st, sill='zinc' ):  # for the film, which has no rooms behind it; the game takes these away
	r = k.room; k.room = 'f14'; window_( k, x - w / 2, y, w, h, who.pane(), st, .16, FR, W, False, None, None ); k.room = r
def front14( k ):  # stands on the pavement of the city, looks to -z
	r = np.random.default_rng( 14 ); k.r = r; k.no = ''; who = Lives( r, .35 ); k.room = 'out'; F, _ = fronts(); H_ = TOP + .90; W = ( 'stucco', COL ); BASE = 'b0a48c'
	with k.at( T( DX - .1 + W14, 0, DZ ), R( 'y', 180 ) ):
		u = lambda x: W14 - .1 - x   # along the front, seen from the street
		ds, dw, dh = u( 9.10 ), .96 + .5, 2.70; shp = ( u( 5.7 ), 5.1, 2.62 ); gw = [ ( u( x ) - .58, 1.16, .95, 1.62 ) for x in ( 11.6, 13.5, 15.4, 17.2 ) ]
		holes = [ ( ds - dw / 2, dw, 0, dh ), ( shp[ 0 ], shp[ 1 ], 0, shp[ 2 ] ) ] + gw; c = wall( k, 'stucco', BASE, W14, H_, holes, 0., DY - .12 )
		wall( k, 'stucco', COL, W14, H_, [ ( u( x ) - w / 2, w, y, h ) for x, y, w, h, q, f in F ], DY - .12, H_, 0., c )
		for yy in np.arange( .62, DY - .4, .42 ):  # grooves round the ground floor
			e = 0.
			for a, b in sorted( ( p, p + q ) for p, q, y0, hh in holes if y0 < yy + .2 < y0 + hh + .3 ) + [ ( W14, W14 ) ]:
				if a - e > .05: k.box( 'stucco', ( ( a + e ) / 2, yy + .20, .012 ), ( a - e, .385, .05 ), .014, 2, BASE, 'x', lm=False, skip='-z' )
				e = b
		k.box( 'granite', ( W14 / 2, .22, .02 ), ( W14, .44, .10 ), .012, 1, '7c7a75', 'x', lm=False, skip='-z' ) if False else None
		e = 0.
		for a, b in sorted( ( p, p + q ) for p, q, y0, hh in holes[ :2 ] ) + [ ( W14, W14 ) ]:
			if a - e > .05: k.box( 'granite', ( ( a + e ) / 2, .28, .03 ), ( a - e, .56, .10 ), .012, 1, '7c7a75', 'x', lm=False, skip='-z' )
			e = b
		for a, w, y, h in gw: window_( k, a, y, w, h, who.pane(), 'T', .16, FR, ( 'stucco', BASE ), False, 'granite', STN ); surround( k, a, y, w, h, 'stucco', STN )
		shop( k, shp[ 0 ], shp[ 1 ], shp[ 2 ], 'cafe', on=False )
		# the street door: its stone frame, a lamp over it, the bells, the number. The leaves belong to the house
		quad( k, 'stucco', ( ds - dw / 2, 0, 0 ), ( ds - dw / 2, 0, -.34 ), ( ds - dw / 2, dh, -.34 ), ( ds - dw / 2, dh, 0 ), BASE ); quad( k, 'stucco', ( ds + dw / 2, 0, -.34 ), ( ds + dw / 2, 0, 0 ), ( ds + dw / 2, dh, 0 ), ( ds + dw / 2, dh, -.34 ), BASE ); quad( k, 'stucco', ( ds - dw / 2, dh, -.34 ), ( ds + dw / 2, dh, -.34 ), ( ds + dw / 2, dh, 0 ), ( ds - dw / 2, dh, 0 ), BASE )
		portal( k, ds, dw, dh, 14, 'stucco', BASE, '24382f', STN, True, True, 1, 8 )
		for x, y, w, h, real, f in F:
			a = u( x )
			if real: filled( k, who, a, y, w, h, W, 'T' ); k.box( 'zinc', ( a, y - .02, .02 ), ( w + .12, .05, .12 ), .004, 1, None, 'x', lm=False )
			else: window_( k, a - w / 2, y, w, h, who.pane(), 'T', .16, FR, W, False, 'zinc', None )
			surround( k, a - w / 2, y, w, h, 'stucco', STN )
			if f == 1: cornice( k, a - w / 2 - .22, a + w / 2 + .22, y + h + .28, 'stucco', STN, .9 ); [ console( k, a + q * ( w / 2 + .06 ), y + h + .28, 'stucco', STN, .10, .26 ) for q in ( -1, 1 ) ]
			elif f == 2: cornice( k, a - w / 2 - .18, a + w / 2 + .18, y + h + .15, 'stucco', STN, .7 )
			else: keystone( k, a, y + h - .01, 'stucco', STN, .24, .13, .09 )
		cornice( k, 0, W14, DY - .22, 'stucco', STN, 1.5 ); cornice( k, 0, W14, DY + SY - .12, 'stucco', STN, .8 ); [ console( k, x, TOP + .06, 'stucco', STN, .13, .40, .34 ) for x in np.linspace( .2, W14 - .2, 25 ) ]; cornice( k, 0, W14, TOP + .04, 'stucco', STN, 2.6 ); k.box( 'zinc', ( W14 / 2, H_ + .015, -.12 ), ( W14, .03, .34 ), .004, 2, None, 'x', lm=False ); gutter( k, 0, W14, TOP + .03, .36, .16 )
def back14( k ):  # the yard side: plain, patched, with pipes
	r = np.random.default_rng( 15 ); k.r = r; k.no = ''; who = Lives( r, .5 ); k.room = 'out'; _, B = fronts(); H_ = TOP + .90; c_ = 'b4aa94'; W = ( 'stucco', c_ )
	with k.at( T( DX - .1, 0, DZ + 10.4 ) ):
		wall( k, 'stucco', c_, W14, H_, [ ( x + .1 - w / 2, w, y, h ) for x, y, w, h, q, f in B ] + [ ( 8.7, 1.0, 0, 2.2 ) ], 0., H_ ); k.box( 'woodpaint', ( 9.2, 1.1, -.10 ), ( .98, 2.18, .05 ), .004, 1, '3a4438', 'y', lm=False )
		for x, y, w, h, real, f in B:
			if real: filled( k, who, x + .1, y, w, h, W, 'T' if w < .9 else 'X' ); k.box( 'zinc', ( x + .1, y - .02, .02 ), ( w + .12, .05, .12 ), .004, 1, None, 'x', lm=False )
			else: window_( k, x + .1 - w / 2, y, w, h, who.pane(), 'T' if w < .9 else 'X', .16, FR, W, False, 'zinc', None )
		gutter( k, 0, W14, TOP + .03, .20, .2 ); [ k.cyl( 'iron', ( x, TOP / 2, .09 ), .055, TOP, 'y', 14, '3a3a38' ) for x in ( 4.2, 14.2 ) ]; k.box( 'zinc', ( W14 / 2, H_ + .015, -.12 ), ( W14, .03, .34 ), .004, 2, None, 'x', lm=False ); wall_lamp( k, 9.2, 2.6, 380 )
def roof14( k ):  # bitumen felt in lanes, gravel in the corners, chimneys, pipes, a hatch, aerials
	r = np.random.default_rng( 16 ); k.r = r; k.room = 'r14'; x0, x1 = -.1, 18.3
	with k.at( T( DX, TOP, DZ ) ):
		for a, b, c, d in ( ( x0, 0, 7.55, 10.4 ), ( 7.55, 0, 10.65, 4.76 ), ( 10.65, 0, x1, 10.4 ) ): k.poly( 'bitumen', [ ( 0, 0 ), ( c - a, 0 ), ( c - a, d - b ), ( 0, d - b ) ], ( a, 0, b ), ( 1, 0, 0 ), ( 0, 0, 1 ), ( 0, 1, 0 ), None, True, None, False )
		for z in np.arange( 1.0, 10.2, 1.0 ):
			for a, b in ( ( x0 + .24, 7.55 if z > 4.7 else x1 - .24 ), ) + ( ( ( 10.65, x1 - .24 ), ) if z > 4.7 else () ): k.box( 'bitumen', ( ( a + b ) / 2, .004, z ), ( b - a, .008, .07 ), .002, 1, 'a4a4a6', 'x', lm=False )
		for c, d in ( ( ( 9.1, .45, .12 ), ( 18.4, .90, .24 ) ), ( ( 9.1, .45, 10.28 ), ( 18.4, .90, .24 ) ), ( ( .02, .45, 5.2 ), ( .24, .90, 9.9 ) ), ( ( 18.18, .45, 5.2 ), ( .24, .90, 9.9 ) ) ): k.box( 'stucco', c, d, .004, 1, 'a8a290', lm=True ); k.box( 'zinc', ( c[ 0 ], .915, c[ 2 ] ), ( d[ 0 ] + .06, .03, d[ 2 ] + .06 ), .004, 2, None, lm=False )
		# the head of the stairs: a small house with a steel door
		with k.at( T( 7.55, 0, 4.76 ), R( 'y', -90 ) ): wall( k, 'stucco', 'a09a88', 5.44, 2.75, [ ( 5.30 - 4.76, .80, 0, 2.06 ) ] )
		with k.at( T( 7.55, 0, 10.2 ) ): wall( k, 'stucco', 'a09a88', 3.10, 2.75, [] )
		with k.at( T( 10.65, 0, 4.76 ), R( 'y', 180 ) ): wall( k, 'stucco', 'a09a88', 3.10, 2.75, [] )
		with k.at( T( 10.65, 0, 4.76 ), R( 'y', 90 ), T( -5.44, 0, 0 ) ): wall( k, 'stucco', 'a09a88', 5.44, 2.75, [] )
		k.box( 'bitumen', ( 9.10, 2.80, 7.5 ), ( 3.34, .10, 5.7 ), .006, 1, None, lm=True ); k.box( 'zinc', ( 7.42, 2.78, 7.5 ), ( .03, .16, 5.74 ), .003, 1, None, lm=False )
		with k.at( T( 7.55, 0, 5.70 ), R( 'y', -90 ) ): wall_lamp( k, 0, 2.36, 520 )
		for x, z, w, d, h in ROOFS:
			k.box( 'brick', ( x, h / 2, z ), ( w, h, d ), .004, 1, None, 'x', lm=True ); k.box( 'concrete', ( x, h + .04, z ), ( w + .10, .08, d + .10 ), .006, 2, None, lm=True ); [ k.lathe( 'clay', [ ( .10, h + .08 ), ( .085, h + .34 ), ( .095, h + .38 ), ( .07, h + .38 ), ( .07, h + .1 ) ], 24, ( x + q, 0, z ) ) for q in np.arange( -w / 2 + .25, w / 2 - .1, .32 ) ]; k.box( 'zinc', ( x, .10, z ), ( w + .03, .20, d + .03 ), .003, 1, None, lm=False )
		k.box( 'metalpaint', ( 3., .38, 3.4 ), ( 1.1, .70, .8 ), .01, 2, '8a8e8c', lm=True ); k.lathe( 'iron', [ ( .30, .735 ), ( .30, .75 ), ( 0, .75 ) ], 36, ( 3., 0, 3.4 ), '1a1a1c' ); [ k.box( 'iron', ( 3. + q, .36, 3.805 ), ( .02, .5, .012 ), 0, 0, '2a2a2c' ) for q in np.linspace( -.45, .45, 12 ) ]
		k.tube( 'zinc', [ ( 3.55, .3, 3.4 ), ( 5.0, .3, 3.4 ), ( 5.2, .3, 3.2 ), ( 5.2, .3, 2.5 ) ], .11, 18, None, 2 ); [ antenna( k, x, 0, z, 2.4 ) for x, z in ( ( 1.2, 8.8 ), ( 16.4, 8.2 ) ) ]; dish( k, 5.9, 1.25, 2.2, 30 ) if False else None
		for x, z in ( ( 4.2, .9 ), ( 14.2, 9.4 ), ( 1.0, 4.4 ) ): k.lathe( 'zinc', [ ( .05, 0 ), ( .05, .45 ), ( .09, .47 ), ( .09, .55 ), ( 0, .58 ) ], 20, ( x, 0, z ) )
		for i in range( 160 ): x, z = r.uniform( .3, 7.3 ), .32 + abs( r.normal( 0, .25 ) ); k.box( 'granite', ( x, .012, z ), ( .03, .02, .025 ), .006, 1, 'a8a49c', lm=False ) if i % 1 == 0 else None
		[ k.tube( 'plastic', [ ( 7.5, .02, 6.9 ), ( 5.5, .012, 7.2 ), ( 3.2, .012, 8.1 ), ( 1.3, .02, 8.8 ) ], .008, 6, '141416', 2 ) ]
def yard14( k ):  # what the kitchens look out on
	r = np.random.default_rng( 17 ); k.r = r; k.room = 'out'; k.poly( 'setts', [ ( 0, 0 ), ( 46, 0 ), ( 46, 20 ), ( 0, 20 ) ], ( 38, 0, 19.7 - 1.6 ), ( 1, 0, 0 ), ( 0, 0, 1 ), ( 0, 1, 0 ), '8a8680', True, None, False )
	for x in ( 51.6, 70.4 ): k.box( 'brick', ( x, 1.1, 24.5 ), ( .24, 2.2, 12.6 ), .004, 1, None, lm=True ); k.box( 'concrete', ( x, 2.23, 24.5 ), ( .32, .07, 12.7 ), .006, 1, None, lm=False )
	tree( k, 57.4, 26.6, 9.2, 341, grate=False ); bicycle( k, 60.2, 18.8, 4, '7a2f28', 7, 3 ); bicycle( k, 62.6, 18.9, -3, '2a3a4a', 8, 5 ); [ bin_( k, x, 19.0 ) for x in ( 54.2, 55.1 ) ]; bench( k, 65.2, 24.0, 200 ); [ post_lamp( k, 64.4, 28.2, 2600, 2900, 3.6 ) ]
