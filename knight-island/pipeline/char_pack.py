# Colour and surface maps made for the two characters from their source sheets. args: <armour dir> <mpfb data dir>
import numpy as np, cv2, sys, os
A, U = sys.argv[ 1:3 ]; O = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game/chars/' ); rd = lambda f: cv2.imread( f, cv2.IMREAD_UNCHANGED ).astype( np.float32 ) / 255; u8 = lambda a: ( np.clip( a, 0, 1 ) * 255 + .5 ).astype( np.uint8 ); w = lambda n, a: cv2.imwrite( O + n, u8( a ) ); G = lambda a, s: cv2.GaussianBlur( a, ( 0, 0 ), s )
pack = lambda n, nm, rough, cav: w( n, np.dstack( [ rough, nm[ ..., 1 ], nm[ ..., 2 ], cav ] ) )   # nm is a BGR image
# ---- armour: take the painted light out island by island, keep scratches and grooves
col = rd( A + '/1.png' )[ ..., :3 ].mean( 2 ); nz = np.load( A + '/uv.npz' ); T = nz[ 't' ]; I = nz[ 'i' ]; N = 4096; lab = np.zeros( ( N, N ), np.int32 )
P = np.round( np.dstack( [ T[ ..., 0 ] * N, ( 1 - T[ ..., 1 ] ) * N ] ) ).astype( np.int32 )
for k in range( len( P ) ): cv2.fillConvexPoly( lab, P[ k ], int( I[ k ] ) + 1 )
det = np.ones( ( N, N ), np.float32 )
for k in range( I.max() + 1 ):
	q = P[ I == k ].reshape( -1, 2 ); x0, y0 = np.maximum( q.min( 0 ) - 12, 0 ); x1, y1 = np.minimum( q.max( 0 ) + 12, N ); m0 = ( lab[ y0:y1, x0:x1 ] == k + 1 ).astype( np.float32 )
	if m0.sum() < 9: continue
	c = col[ y0:y1, x0:x1 ]; b = G( c * m0, 22 ) / np.maximum( G( m0, 22 ), 1e-3 ); m = cv2.dilate( m0, np.ones( ( 13, 13 ) ) ) > 0; free = ( lab[ y0:y1, x0:x1 ] == 0 ) & m; d = np.where( m0 > 0, ( c + .06 ) / ( b + .06 ), 1 ); f = G( d * m0, 3 ) / np.maximum( G( m0, 3 ), 1e-3 ); v = det[ y0:y1, x0:x1 ]; v[ m0 > 0 ] = d[ m0 > 0 ]; v[ free ] = f[ free ]
det = np.clip( det, .45, 1.5 ); ao = cv2.resize( rd( A + '/ao.png' )[ ..., 0 ], ( N, N ), interpolation=cv2.INTER_CUBIC ); lit = lab > 0; ao = np.where( cv2.dilate( lit.astype( np.uint8 ), np.ones( ( 9, 9 ) ) ) > 0, G( ao, 1.2 ), 1 ); nm = rd( A + '/normal.png' )[ ..., :3 ]; mr = rd( A + '/0.png' )
bad = nm[ ..., 0 ] < .55; nm = np.where( cv2.dilate( bad.astype( np.uint8 ), np.ones( ( 5, 5 ) ) )[ ..., None ] > 0, ( 1, .5, .5 ), nm )  # texels that looked at a back side
groove = np.clip( ( G( ao, 14 ) - ao ) * 2.4, 0, 1 ); edge = np.clip( ( ao - G( ao, 14 ) ) * 2.2, 0, 1 ); tone = np.clip( .60 * det ** .55 * ( 1 - .62 * groove ) + .16 * edge, .05, .95 )
C = np.dstack( [ tone * .955, tone * .98, tone ] ); C = C * ( 1 - groove[ ..., None ] * .35 ) + groove[ ..., None ] * .35 * np.array( ( .05, .075, .10 ) ); w( 'armour_c.png', C ); rough = np.clip( .27 + ( 1 - np.clip( det, .6, 1.25 ) ) * .32 + groove * .40 - edge * .08, .14, .9 ); pack( 'armour_n.png', nm, rough, np.clip( ao * 1.08, 0, 1 ) )
# ---- skin: only what is seen (head, neck, forearms, hands); everything the clothes cover is plain
for who, f in ( ( 'knight', '/skins/middleage_caucasian_male/middleage_lightskinned_male_diffuse.png' ), ( 'wife', '/skins/onlytheghosts_young_eurasian_female/young_eurasian_female_diffuse.png' ) ):
	c = rd( U + f )[ ..., :3 ]; n = 2048; plain = np.median( c[ 330:480, 560:900 ].reshape( -1, 3 ), 0 ); m = np.zeros( ( n, n ), np.float32 ); cv2.fillPoly( m, [ np.array( ( ( 0, 420 ), ( 0, 1500 ), ( 640, 1700 ), ( 1300, 1650 ), ( 1310, 760 ), ( 1260, 430 ), ( 1080, 300 ), ( 420, 300 ) ) ) ], 1. ); m[ 1660:, :700 ] = 1; keep = np.zeros_like( m ); keep[ 690:960, 0:340 ] = 1; keep[ 1290:1640, 480:900 ] = 1; m = G( m * ( 1 - keep ), 9 ); g = np.random.default_rng( 1 ).normal( 0, .012, ( n, n, 1 ) ).astype( np.float32 ); c = c * ( 1 - m[ ..., None ] ) + ( plain + G( g, 1 )[ ..., None ] ) * m[ ..., None ]
	if who == 'knight': c[ 1500:, 1960: ] = plain
	else: c[ 1650:, 1960: ] = plain
	hairy = np.zeros( ( n, n ), np.float32 ); Z = np.load( A + f'/{ who }_strokes.npz' ); rr = np.random.default_rng( 5 ); 
	for kind, op, th in ( ( 'scalp', .55, 1 ), ( 'beard', .62, 1 ), ( 'brow', .50, 1 ) ):
		if kind not in Z.files: continue
		hc = np.array( dict( knight=dict( scalp=( .075, .11, .20 ), beard=( .068, .10, .18 ), brow=( .085, .115, .19 ) ), wife=dict( scalp=( .115, .155, .26 ) ) )[ who ][ kind ] )
		U_ = Z[ kind ]; cov = np.zeros( ( n * 2, n * 2 ), np.float32 ); shade = np.zeros( ( n * 2, n * 2 ), np.float32 )
		for st in U_:
			if np.isnan( st ).any() or np.abs( np.diff( st, axis=0 ) ).max() > .012: continue
			if kind == 'beard' and ( st[ 0, 0 ] > .72 and st[ 0, 1 ] < .17 or st[ 0, 1 ] > .87 and rr.random() < .80 + ( .96 - st[ 0, 1 ] ) * 5 ): continue  # none inside the mouth, little on the throat
			v = float( rr.uniform( .55, 1.5 ) ); pt = np.round( np.stack( [ st[ :, 0 ], 1 - st[ :, 1 ] ], 1 ) * n * 2 * 16 ).astype( np.int32 ).reshape( -1, 1, 2 ); cv2.polylines( cov, [ pt ], False, 1., th, cv2.LINE_AA, 4 ); cv2.polylines( shade, [ pt ], False, v, th, cv2.LINE_AA, 4 )
		if kind == 'scalp': d = cv2.resize( G( cov, 14 ), ( n, n ), interpolation=cv2.INTER_AREA ); d = np.clip( d * ( 5 if who == 'knight' else 3.2 ), 0, 1 ); op2 = np.clip( op + d * .4, 0, .96 )
		cov = cv2.resize( cov, ( n, n ), interpolation=cv2.INTER_AREA ); shade = cv2.resize( shade, ( n, n ), interpolation=cv2.INTER_AREA ) / np.maximum( cov, .05 ); k = np.clip( cov * 1.3, 0, 1 ) * ( op2 if kind == 'scalp' else op ); base = d * .75 if kind == 'scalp' else np.clip( G( cov, 7 ) * ( .55 if kind == 'beard' else .30 ), 0, .4 ); c = c * ( 1 - base[ ..., None ] ) + hc * .85 * base[ ..., None ]; c = c * ( 1 - k[ ..., None ] ) + hc * np.clip( shade, .4, 1.6 )[ ..., None ] * k[ ..., None ]; hairy = np.maximum( hairy, np.maximum( base, k ) ); print( who, kind, round( float( k.mean() ), 4 ) )
	lum = c.mean( 2 ); hp = lum - G( lum, 5 ); gx = np.gradient( hp, axis=1 ) * 9; gy = np.gradient( hp, axis=0 ) * 9; nm = np.dstack( [ lum * 0 + 1, gy * .5 + .5, -gx * .5 + .5 ] )
	red = np.clip( ( c[ ..., 2 ] - c[ ..., 1 ] * 1.25 ) * 3, 0, 1 ); w( who + '_skin_c.png', c ); pack( who + '_skin_n.png', nm, np.clip( .47 - red * .10 - hp * 2., .25, .7 ) * ( 1 - hairy ) + .92 * hairy, np.clip( 1 + hp * 2.5, .6, 1 ) * ( 1 - hairy * .5 ) )
for who, f in ( ( 'knight', 'grey_eye' ), ( 'wife', 'brownlight_eye' ) ): w( who + '_eye_c.png', rd( U + f'/eyes/materials/{ f }.png' )[ ..., :3 ] )
w( 'brow_c.png', rd( U + '/eyebrows/eyebrow009/eyebrow009.png' ) ); w( 'lash_c.png', rd( U + '/eyelashes/eyelashes01/eyelashes01.png' ) ); w( 'teeth_c.png', cv2.resize( rd( U + '/teeth/teeth_base/teeth.png' )[ ..., :3 ], ( 512, 512 ), interpolation=cv2.INTER_AREA ) )
# ---- gown: madder red wool, linen insets, gold braid
D = U + '/clothes/punkduck_medieval_dress/'; c = rd( D + 'medievaldress.png' )[ ..., :3 ]; n = rd( D + 'medievaldress_norm.png' )[ ..., :3 ]; hs = cv2.cvtColor( c, cv2.COLOR_BGR2HSV ); red = np.clip( hs[ ..., 1 ] * 1.6 - .5, 0, 1 ) * ( ( hs[ ..., 0 ] < 25 ) | ( hs[ ..., 0 ] > 335 ) ); gold = ( ( hs[ ..., 0 ] > 35 ) & ( hs[ ..., 0 ] < 75 ) & ( hs[ ..., 1 ] > .25 ) & ( hs[ ..., 2 ] > .3 ) ).astype( np.float32 ); gold[ 160: ] = 0; white = ( hs[ ..., 1 ] < .2 ) * ( hs[ ..., 2 ] > .6 )
hgt = np.clip( 1 - np.hypot( n[ ..., 1 ] - .5, n[ ..., 2 ] - .5 ) * 1.6, .5, 1 ); lum = hs[ ..., 2 ] / max( hs[ ..., 2 ][ red > .5 ].mean(), .1 ); mad = np.array( ( .085, .085, .36 ) ); lin = np.array( ( .55, .63, .68 ) ); au = np.array( ( .16, .42, .66 ) ); dark = np.array( ( .05, .07, .10 ) )
C = mad * lum[ ..., None ]; C = np.where( white[ ..., None ] > 0, lin, C ); band = np.zeros( c.shape[ :2 ], bool ); band[ :140 ] = True; C = np.where( band[ ..., None ], dark, C ); C = C * ( 1 - gold[ ..., None ] ) + au * gold[ ..., None ]; black = ( hs[ ..., 2 ] < .12 ) & ~band; C = np.where( black[ ..., None ], mad, C ); w( 'gown_c.png', cv2.GaussianBlur( C, ( 3, 3 ), .5 ) * hgt[ ..., None ] ); pack( 'gown_n.png', n, np.clip( .86 - gold * .42, 0, 1 ), hgt )
B = U + '/clothes/punkduck_medieval_boots/'; c = rd( B + 'medievalboots.png' )[ ..., :3 ]; n = rd( B + 'medievalboots_norm.png' )[ ..., :3 ]; n = cv2.resize( n, c.shape[ 1::-1 ] ); w( 'boots_c.png', c * .8 ); l = c.mean( 2 ); pack( 'boots_n.png', n, np.clip( .62 - ( l - l.mean() ) * .5, .35, .85 ), np.clip( l / np.maximum( G( l, 12 ), .02 ), .5, 1 ) )
