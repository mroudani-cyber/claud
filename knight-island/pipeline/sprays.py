# Dense twigs composed from single scanned leaves: game/tex/spray_a (oval leaves) and spray_b (feathered fronds), colour + normal/rough.
import numpy as np, os
from PIL import Image
from scipy import ndimage as nd
T = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game/tex/' ); SRC = T + '../../pipeline/scans/'; W, H = 1024, 1536; OUT = 1024; rng = np.random.default_rng( 7 )
def load( n ): return np.array( Image.open( SRC + n + '_c.png' ).convert( 'RGBA' ) ).astype( np.float32 ) / 255, np.array( Image.open( SRC + n + '_n.png' ).convert( 'RGBA' ) ).astype( np.float32 ) / 255
class Sheet:
	def __init__( s ): s.c = np.zeros( ( H, W, 4 ), np.float32 ); s.n = np.zeros( ( H, W, 4 ), np.float32 ); s.n[ ... ] = ( .5, .5, .6, 1. )
	def put( s, c, n, stem, axis, to, ang, scale, tint=1. ):  # stem point (px x,y in the cut), its axis angle; lands at 'to' pointing 'ang' (0 = up the page)
		r = ang - axis; ca, sa = np.cos( r ), np.sin( r ); R = int( np.hypot( *c.shape[ :2 ] ) * scale ) + 3; x0, x1, y0, y1 = int( max( to[ 0 ] - R, 0 ) ), int( min( to[ 0 ] + R, W ) ), int( max( to[ 1 ] - R, 0 ) ), int( min( to[ 1 ] + R, H ) )
		if x1 <= x0 or y1 <= y0: return
		Y, X = np.mgrid[ y0:y1, x0:x1 ]; dx, dy = ( X - to[ 0 ] ) / scale, ( Y - to[ 1 ] ) / scale; u = ca * dx + sa * dy + stem[ 0 ]; v = -sa * dx + ca * dy + stem[ 1 ]
		k = max( 1, int( round( 1 / scale / 1.2 ) ) ); f = lambda a: nd.map_coordinates( nd.uniform_filter( a, k ) if k > 1 else a, [ v, u ], order=1, mode='constant' )
		al = f( c[ ..., 3 ] ); m = np.clip( al * 1.25 - .1, 0, 1 )[ ..., None ]; col = np.stack( [ f( c[ ..., i ] * c[ ..., 3 ] ) for i in range( 3 ) ], -1 ) / np.maximum( al, .02 )[ ..., None ]; q = np.stack( [ f( n[ ..., i ] ) for i in range( 4 ) ], -1 ); nx, ny = q[ ..., 0 ] * 2 - 1, -( q[ ..., 1 ] * 2 - 1 ); q[ ..., 0 ] = ( ca * nx - sa * ny ) * .5 + .5; q[ ..., 1 ] = -( sa * nx + ca * ny ) * .5 + .5
		A = s.c[ y0:y1, x0:x1 ]; shade = 1 - .35 * nd.gaussian_filter( m[ ..., 0 ], 5 )[ ..., None ]  # what lies beneath is darker
		A[ ..., :3 ] = A[ ..., :3 ] * shade * ( 1 - m ) + np.clip( col * tint, 0, 1 ) * m; A[ ..., 3: ] = np.maximum( A[ ..., 3: ], m ); N = s.n[ y0:y1, x0:x1 ]; N[ ... ] = N * ( 1 - m ) + q * m
	def twig( s, p, q, w0, w1 ):
		Y, X = np.mgrid[ 0:H, 0:W ]; d = np.array( q, float ) - p; L = np.hypot( *d ); d /= L; t = np.clip( ( ( X - p[ 0 ] ) * d[ 0 ] + ( Y - p[ 1 ] ) * d[ 1 ] ) / L, 0, 1 ); e = ( X - p[ 0 ] - d[ 0 ] * t * L ) * -d[ 1 ] + ( Y - p[ 1 ] - d[ 1 ] * t * L ) * d[ 0 ]; r = np.hypot( X - p[ 0 ] - d[ 0 ] * t * L, Y - p[ 1 ] - d[ 1 ] * t * L ); w = w0 + ( w1 - w0 ) * t; m = np.clip( w - r + .5, 0, 1 )[ ..., None ]
		s.c[ ..., :3 ] = s.c[ ..., :3 ] * ( 1 - m ) + np.array( ( .30, .26, .13 ) ) * ( .7 + .5 * np.clip( 1 - r / np.maximum( w, 1 ), 0, 1 ) )[ ..., None ] * m; s.c[ ..., 3: ] = np.maximum( s.c[ ..., 3: ], m ); nx = np.clip( e / np.maximum( w, 1 ), -1, 1 ); q_ = np.stack( [ -nx * d[ 1 ] * .5 + .5, -nx * d[ 0 ] * .5 + .5, nx * 0 + .8, nx * 0 + 1 ], -1 ); s.n = s.n * ( 1 - m ) + q_ * m
	def save( s, name ):
		a = s.c[ ..., 3 ] > .3; idx = nd.distance_transform_edt( ~a, return_indices=True )[ 1 ]; s.c[ ..., :3 ] = s.c[ ..., :3 ][ idx[ 0 ], idx[ 1 ] ]; s.n = s.n[ idx[ 0 ], idx[ 1 ] ]
		for a_, e in ( ( s.c, '_c' ), ( s.n, '_n' ) ): Image.fromarray( ( np.clip( a_, 0, 1 ) * 255 ).astype( np.uint8 ), 'RGBA' ).resize( ( OUT, OUT ), Image.LANCZOS ).save( T + name + e + '.png' )
# ---- oval leaves: single leaves cut out where the scan is solid
c, n = load( 'tree_small_02_leaves' ); solid = c[ ..., 3 ] > .97; solid = nd.binary_dilation( nd.binary_erosion( solid, iterations=9 ), iterations=8 ) & solid; lab, k = nd.label( solid ); LEAVES = []
for i, b in enumerate( nd.find_objects( lab ) ):
	h, w = b[ 0 ].stop - b[ 0 ].start, b[ 1 ].stop - b[ 1 ].start; m = lab[ b ] == i + 1; fill = m.mean()
	if not ( 70 < w < 175 and 45 < h < 130 and .5 < fill < .9 and b[ 1 ].stop < 870 ): continue
	Q = np.argwhere( m ).astype( float ); C = Q.mean( 0 ); u, _, vt = np.linalg.svd( Q - C, full_matrices=False ); ax = vt[ 0 ][ ::-1 ]; x = ( Q[ :, ::-1 ] - C[ ::-1 ] ) @ ax; y = ( Q[ :, ::-1 ] - C[ ::-1 ] ) @ np.array( ( -ax[ 1 ], ax[ 0 ] ) ); L = np.ptp( x ); B = np.ptp( y )
	px_ = c[ b ][ m ][ :, :3 ]; if_ = ( px_[ :, 1 ] - px_[ :, 0 ] ).mean() > .035 and px_.std( 0 ).mean() > .03
	if not .4 < B / L < .8 or not if_: continue
	if np.ptp( y[ x > L * .33 ] ) > np.ptp( y[ x < -L * .33 ] ): ax = -ax  # the narrower end is the tip
	stem = C[ ::-1 ] - ax * L / 2; P = 12; b2 = tuple( slice( max( q.start - P, 0 ), q.stop + P ) for q in b ); cc = c[ b2 ].copy(); mm = nd.gaussian_filter( ( nd.binary_dilation( lab[ b2 ] == i + 1, iterations=2 ) ).astype( np.float32 ), 1. ); cc[ ..., 3 ] = mm; o = np.array( ( b[ 1 ].start - b2[ 1 ].start, b[ 0 ].start - b2[ 0 ].start ) ); LEAVES.append( ( cc, n[ b2 ], stem + o, np.arctan2( ax[ 0 ], -ax[ 1 ] ), L ) )
print( 'leaves', len( LEAVES ) ); s = Sheet(); px = 112.  # leaf length on the sheet: 1536 px stand for the card's length
def sprig( s, p, a, L, w, n_ ):
	d = np.array( ( np.sin( a ), -np.cos( a ) ) ); s.twig( p, p + d * L, w, 1.2 ); order = np.linspace( .16, 1., n_ )
	for i, t in enumerate( order ): f = LEAVES[ rng.integers( len( LEAVES ) ) ]; sd = 1 if i % 2 else -1; an = a + ( sd * rng.uniform( .65, 1.1 ) if t < .97 else rng.normal( 0, .12 ) ); s.put( f[ 0 ], f[ 1 ], f[ 2 ], f[ 3 ], p + d * L * t, an, px * rng.uniform( .78, 1.12 ) * ( 1 - .22 * t ) / f[ 4 ], rng.uniform( .82, 1.12 ) )
root = np.array( ( W / 2, H - 4. ) ); s.twig( root, root + ( 0, -H * .86 ), 7, 2 )
for i, t in enumerate( ( .07, .15, .23, .31, .39, .47, .56, .65, .74 ) ): sprig( s, root + ( 0, -H * .86 * t ), ( 1 if i % 2 else -1 ) * rng.uniform( .62, .92 ), H * .345 * ( 1 - .45 * t ), 4, 12 )
sprig( s, root + ( 0, -H * .5 ), .03, H * .37, 4, 13 ); s.save( 'spray_a' )
# ---- feathered fronds
c, n = load( 'jacaranda_tree_leaves' ); s = Sheet(); F = []
for u0, u1, v0, v1, st, tip in ( ( .16, .995, .02, .475, ( .16, .235 ), ( .99, .20 ) ), ( .245, 1., .585, .995, ( .995, .80 ), ( .26, .87 ) ) ):
	b = slice( int( v0 * 1024 ), int( v1 * 1024 ) ), slice( int( u0 * 1024 ), int( u1 * 1024 ) ); a = np.array( st ) * 1024 - ( b[ 1 ].start, b[ 0 ].start ); e = np.array( tip ) * 1024 - ( b[ 1 ].start, b[ 0 ].start ); d = e - a; cc = c[ b ].copy(); lb, _ = nd.label( nd.binary_dilation( cc[ ..., 3 ] > .3, iterations=2 ) ); big = np.bincount( lb.ravel() )[ 1: ].argmax() + 1; cc[ ..., 3 ] *= lb == big; F.append( ( cc, n[ b ], a, np.arctan2( d[ 0 ], -d[ 1 ] ), np.hypot( *d ) ) )
s.twig( root, root + ( 0, -H * .62 ), 8, 3 )
for i, t in enumerate( ( .06, .15, .25, .34, .44, .53, .62, .72, .82, .92 ) ): f = F[ i % 2 ]; s.put( f[ 0 ], f[ 1 ], f[ 2 ], f[ 3 ], root + ( 0, -H * .62 * t ), ( 1 if i % 2 else -1 ) * rng.uniform( .60, .95 ) * ( 1 - .35 * t ), H * .42 * rng.uniform( .85, 1.1 ) * ( 1 - .2 * t ) / f[ 4 ], rng.uniform( .82, 1.12 ) )
f = F[ 0 ]; s.put( f[ 0 ], f[ 1 ], f[ 2 ], f[ 3 ], root + ( 0, -H * .6 ), .04, H * .40 / f[ 4 ] ); s.save( 'spray_b' )
