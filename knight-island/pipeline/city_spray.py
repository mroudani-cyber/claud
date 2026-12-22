# What people sprayed on the walls: tags, and what they wanted others to know at the end. 8 x 8 fields of 512 x 256, colour and cover.
#   python3 city_spray.py <out.png>
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = np.random.default_rng( 21 ); S = 2; W, H = 512 * S, 256 * S; A = Image.new( 'RGBA', ( 512 * 8, 256 * 8 ), ( 0, 0, 0, 0 ) )
# a hand's strokes for each letter, in a box 0..1 wide, 0..1 high (y down)
G = { 'A': [ [ (0,1),(.45,0),(.9,1) ], [ (.18,.62),(.75,.6) ] ], 'B': [ [ (.05,1),(.08,0),(.6,.05),(.7,.25),(.1,.48),(.75,.6),(.75,.9),(.05,1) ] ], 'C': [ [ (.8,.15),(.45,0),(.08,.35),(.1,.8),(.5,1),(.85,.85) ] ], 'D': [ [ (.08,1),(.1,0),(.6,.1),(.85,.5),(.6,.92),(.05,1) ] ], 'E': [ [ (.8,.02),(.1,.04),(.08,.98),(.8,.95) ], [ (.1,.5),(.65,.47) ] ], 'F': [ [ (.8,.02),(.1,.04),(.08,1) ], [ (.1,.5),(.65,.47) ] ], 'G': [ [ (.8,.15),(.45,0),(.08,.35),(.1,.8),(.5,1),(.82,.8),(.8,.55),(.5,.55) ] ], 'H': [ [ (.08,0),(.06,1) ], [ (.78,0),(.8,1) ], [ (.06,.52),(.8,.48) ] ], 'I': [ [ (.4,0),(.38,1) ] ], 'J': [ [ (.7,0),(.68,.8),(.4,1),(.08,.8) ] ], 'K': [ [ (.08,0),(.06,1) ], [ (.75,.02),(.1,.52),(.8,1) ] ], 'L': [ [ (.1,0),(.08,.98),(.78,.95) ] ], 'M': [ [ (.02,1),(.12,0),(.45,.6),(.8,0),(.92,1) ] ], 'N': [ [ (.06,1),(.08,0),(.76,1),(.8,0) ] ], 'O': [ [ (.45,0),(.08,.3),(.1,.8),(.48,1),(.82,.75),(.82,.25),(.45,0) ] ], 'P': [ [ (.08,1),(.1,.02),(.65,.05),(.78,.3),(.6,.52),(.1,.55) ] ], 'Q': [ [ (.45,0),(.08,.3),(.1,.8),(.48,1),(.82,.75),(.82,.25),(.45,0) ], [ (.5,.7),(.95,1.08) ] ], 'R': [ [ (.08,1),(.1,.02),(.65,.05),(.78,.28),(.6,.5),(.1,.53),(.85,1) ] ], 'S': [ [ (.78,.12),(.4,0),(.1,.22),(.4,.48),(.8,.7),(.5,1),(.06,.88) ] ], 'T': [ [ (.02,.03),(.88,0) ], [ (.45,.02),(.42,1) ] ], 'U': [ [ (.08,0),(.08,.75),(.42,1),(.8,.75),(.82,0) ] ], 'V': [ [ (.02,0),(.42,1),(.85,0) ] ], 'W': [ [ (0,0),(.2,1),(.46,.35),(.7,1),(.95,0) ] ], 'X': [ [ (.05,0),(.8,1) ], [ (.82,0),(.02,1) ] ], 'Y': [ [ (.03,0),(.42,.5),(.8,0) ], [ (.42,.5),(.38,1) ] ], 'Z': [ [ (.05,.03),(.8,0),(.05,.98),(.85,.95) ] ],
	'0': [ [ (.45,0),(.1,.3),(.12,.8),(.48,1),(.78,.75),(.78,.25),(.45,0) ] ], '1': [ [ (.15,.2),(.45,0),(.43,1) ] ], '2': [ [ (.1,.2),(.45,0),(.78,.25),(.08,.98),(.85,.95) ] ], '3': [ [ (.1,.08),(.6,.02),(.7,.25),(.35,.46),(.78,.68),(.5,1),(.06,.9) ] ], '4': [ [ (.6,1),(.62,0),(.06,.65),(.88,.62) ] ], '5': [ [ (.75,.02),(.15,.04),(.12,.45),(.6,.42),(.78,.7),(.5,1),(.06,.92) ] ], '6': [ [ (.7,.05),(.15,.45),(.12,.85),(.5,1),(.78,.75),(.5,.5),(.14,.65) ] ], '7': [ [ (.05,.03),(.82,.0),(.35,1) ] ], '8': [ [ (.45,.48),(.12,.25),(.45,0),(.75,.25),(.45,.48),(.08,.78),(.45,1),(.82,.76),(.45,.48) ] ], '9': [ [ (.75,.4),(.4,.5),(.12,.25),(.45,0),(.78,.25),(.7,1) ] ], '-': [ [ (.1,.5),(.75,.48) ] ], '>': [ [ (0,.5),(1.3,.48) ], [ (.85,.1),(1.35,.48),(.85,.9) ] ], '!': [ [ (.35,0),(.33,.68) ], [ (.33,.95),(.34,1) ] ], '?': [ [ (.08,.2),(.4,0),(.75,.22),(.4,.5),(.38,.7) ], [ (.38,.95),(.39,1) ] ], '.': [ [ (.2,.96),(.22,1) ] ], ' ': [] }
def smooth( P, k=9 ):  # one swing of the arm through all the points
	P = np.array( P, float ); Q = np.vstack( ( P[ :1 ], P, P[ -1: ] ) ); o = []
	for i in range( 1, len( Q ) - 2 ): a, b, c, d = Q[ i - 1:i + 3 ]; t = np.linspace( 0, 1, k )[ :, None ]; o.append( .5 * ( 2 * b + ( c - a ) * t + ( 2 * a - 5 * b + 4 * c - d ) * t ** 2 + ( 3 * b - a - 3 * c + d ) * t ** 3 ) )
	return np.vstack( o )
def spray( M, P, r, fat=0 ):
	D = ImageDraw.Draw( M ); P = np.asarray( P ); n = max( 2, int( np.abs( np.diff( P, axis=0 ) ).sum() / 3 ) ); t = np.linspace( 0, len( P ) - 1, n ); X, Y = np.interp( t, np.arange( len( P ) ), P[ :, 0 ] ), np.interp( t, np.arange( len( P ) ), P[ :, 1 ] )
	for i, ( x, y ) in enumerate( zip( X, Y ) ): q = r * ( 1 + .12 * math.sin( i * .05 ) ); D.ellipse( ( x - q, y - q, x + q, y + q ), fill=255 )
	if not fat:
		for _ in range( R.integers( 0, 3 ) ): i = R.integers( n ); x, y = X[ i ], Y[ i ]; l = R.uniform( 20, 130 ) * S; D.line( ( x, y, x + R.normal( 0, 2 ), y + l ), fill=230, width=int( r * R.uniform( .3, .5 ) + 1 ) ); D.ellipse( ( x - r * .4, y + l - r * .4, x + r * .4, y + l + r * .5 ), fill=235 )  # it runs
def word( s, box, r, M, slant=.12, jit=.03, fat=0 ):
	x0, y0, w, h = box; adv = [ .55 if c in 'I1!. ' else 1.35 if c in '>MW' else 1.05 for c in s ]; k = w / sum( adv ); x = x0
	for c, a in zip( s, adv ):
		dy, sc = R.normal( 0, .04 ) * h, 1 + R.normal( 0, .06 )
		for st in G[ c ]: P = [ ( x + ( px * .88 + ( 1 - py ) * slant * h / max( k, 1 ) ) * k + R.normal( 0, jit ) * k, y0 + dy + py * h * sc + R.normal( 0, jit ) * h ) for px, py in st ]; spray( M, smooth( P ), r, fat )
		x += a * k
def finish( M, col, soft=1.6 ):
	a = np.asarray( M.filter( ImageFilter.GaussianBlur( soft * S ) ) ).astype( float ) / 255; hz = np.asarray( M.filter( ImageFilter.GaussianBlur( 11 * S ) ) ).astype( float ) / 255; dots = ( R.random( a.shape ) < hz * .10 ).astype( float ); a = np.clip( np.maximum( a * 1.35, hz * .16 ) + dots * .5, 0, 1 ) * ( .86 + .14 * R.random( a.shape ) ); o = np.zeros( ( H, W, 4 ), float ); o[ ..., :3 ] = col; o[ ..., 3 ] = a * 255; return Image.fromarray( o.astype( np.uint8 ), 'RGBA' )
INK = [ ( 18, 18, 20 ), ( 18, 18, 20 ), ( 190, 24, 18 ), ( 225, 225, 220 ), ( 20, 60, 150 ), ( 190, 120, 20 ), ( 24, 110, 50 ), ( 110, 30, 120 ) ]
SAY = [ 'NO FOOD|INSIDE', 'DEAD|INSIDE', 'THEY HEAR|YOU', 'SAFE ZONE|>', 'TRUST|NO ONE', 'WE WAITED|41 DAYS', 'DONT OPEN', 'NO GAS', 'MARIA|CALL DAD', 'GOD LEFT|IN MARCH', 'BITTEN?|STAY OUT', 'WATER 2 FL', 'LOOTERS|SHOT', 'QUIET!', 'HELP US', 'GONE TO|PIER 11', 'DAY 200|STILL HERE', 'IT IS IN|THE SUBWAY', 'STEEL|WORKS', 'RUN' ]
TAG = [ 'KRAZE', 'OZONE', 'RUST7', 'NOVA', 'VEX', 'SMOKE', 'DUKE', 'ECHO9', 'FADE', 'MIRK', 'ZERO', 'LYNX', 'ROACH', 'CINDER', 'HEX', 'SABLE', 'TORCH', 'WREN', 'JINX', 'ATLAS', 'BLOK', 'DUSK', 'KNOX', 'PYRE' ]
def cell( i ):
	im = Image.new( 'RGBA', ( W, H ), ( 0, 0, 0, 0 ) ); m = 26 * S
	if i < len( SAY ):
		M = Image.new( 'L', ( W, H ), 0 ); L_ = SAY[ i ].split( '|' ); h = ( H - 2 * m ) / len( L_ ) * ( .72 if len( L_ ) > 1 else .55 )
		for j, s in enumerate( L_ ): w = min( W - 2 * m, len( s ) * h * .78 ); word( s, ( m + R.uniform( 0, W - 2 * m - w ), m + j * ( H - 2 * m ) / len( L_ ), w, h ), R.uniform( 4.5, 6.5 ) * S, M, .05 )
		return finish( M, INK[ i % 4 ] )
	if i < 32:  # searchers' crosses: when, who, what waits inside, how many
		M = Image.new( 'L', ( W, H ), 0 ); c = ( W / 2, H / 2 ); q = H * .36; spray( M, smooth( [ ( c[ 0 ] - q, c[ 1 ] - q ), ( c[ 0 ] + q * .1, c[ 1 ] ), ( c[ 0 ] + q, c[ 1 ] + q ) ] ), 6 * S ); spray( M, smooth( [ ( c[ 0 ] + q, c[ 1 ] - q ), ( c[ 0 ], c[ 1 ] ), ( c[ 0 ] - q, c[ 1 ] + q ) ] ), 6 * S ); h = q * .42
		word( f'{ R.integers( 1, 12 ) }-{ R.integers( 1, 29 ) }', ( c[ 0 ] - q * .55, c[ 1 ] - q * 1.15, q * 1.1, h ), 3.6 * S, M ); word( [ 'NG7', 'FD1', 'TF1', 'A CO' ][ i % 4 ], ( c[ 0 ] - q * 1.9, c[ 1 ] - h / 2, q * 1.3, h ), 3.6 * S, M ); word( [ 'NE', 'INF', '3 INF', 'GAS' ][ ( i // 4 + i ) % 4 ], ( c[ 0 ] + q * .55, c[ 1 ] - h / 2, q * 1.2, h ), 3.6 * S, M ); word( [ '0', '4D', '1L-2D', '11D' ][ R.integers( 4 ) ], ( c[ 0 ] - q * .5, c[ 1 ] + q * .72, q, h ), 3.6 * S, M ); return finish( M, [ ( 215, 80, 15 ), ( 200, 30, 20 ), ( 225, 225, 220 ) ][ i % 3 ] )
	t = TAG[ i % len( TAG ) ]
	if i % 2:  # quick tag, one colour, underlined
		M = Image.new( 'L', ( W, H ), 0 ); word( t, ( m, H * .22, W - 2 * m, H * .42 ), R.uniform( 5, 9 ) * S, M, .22, .06 ); y = H * .78; spray( M, smooth( [ ( m, y ), ( W * .4, y - 14 * S ), ( W * .7, y + 5 * S ), ( W - m, y - 20 * S ) ] ), 5 * S ); return finish( M, INK[ R.integers( len( INK ) ) ] )
	st = R.bit_generator.state; F, O = Image.new( 'L', ( W, H ), 0 ), Image.new( 'L', ( W, H ), 0 ); box = ( m * 2, H * .24, W - 4 * m, H * .48 ); word( t, box, 30 * S, O, .1, .02, 1 ); R.bit_generator.state = st; word( t, box, 21 * S, F, .1, .02, 1 ); a, b = INK[ 2 + R.integers( 6 ) ], ( 235, 232, 220 )  # a throw-up: fat letters with a line round them
	im.alpha_composite( finish( O, INK[ 0 ] if i % 4 else b, 1.2 ) ); g = finish( F, a, 1.2 ); px = np.asarray( g ).copy(); yy = np.linspace( 0, 1, H )[ :, None, None ]; px[ ..., :3 ] = np.clip( px[ ..., :3 ] * ( .75 + .7 * ( 1 - yy ) ) + 25 * ( 1 - yy ), 0, 255 ); im.alpha_composite( Image.fromarray( px, 'RGBA' ) ); return im
for i in range( 64 ): A.paste( cell( i ).resize( ( 512, 256 ), Image.LANCZOS ), ( i % 8 * 512, i // 8 * 256 ) )
q = np.asarray( A ).copy(); q[ ..., :3 ][ q[ ..., 3 ] == 0 ] = 60; Image.fromarray( q, 'RGBA' ).save( sys.argv[ 1 ] )
