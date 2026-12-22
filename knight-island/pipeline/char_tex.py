# Surfaces the characters wear: <n>_c.png (colour), <n>_n.png (normal.xy, rough, cavity). Steel, mail, hair and skin grain are computed.
import numpy as np, cv2, sys, os
S = sys.argv[ 1 ]; O = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game/chars/' ); r = np.random.default_rng( 8 ); u8 = lambda a: ( np.clip( a, 0, 1 ) * 255 + .5 ).astype( np.uint8 )
def out( n, c, nm=None, rough=None, cav=None, a=None ):
	if c is not None: c = u8( c )[ :, :, ::-1 ]; cv2.imwrite( O + n + '_c.png', c if a is None else np.dstack( [ c, u8( a ) ] ) )
	if nm is not None: cv2.imwrite( O + n + '_n.png', np.dstack( [ u8( rough ), u8( nm[ ..., 1 ] * .5 + .5 ), u8( nm[ ..., 0 ] * .5 + .5 ), u8( cav ) ] ) )
def from_h( h, k ): gx = ( np.roll( h, -1, 1 ) - np.roll( h, 1, 1 ) ) * k; gy = ( np.roll( h, -1, 0 ) - np.roll( h, 1, 0 ) ) * k; l = np.sqrt( gx * gx + gy * gy + 1 ); return np.dstack( [ -gx / l, gy / l ] )
rd = lambda n, m: cv2.imread( f'{ S }/{ n }_{ m }.jpg' )[ :, :, ::-1 ].astype( np.float32 ) / 255
for n, src in ( ( 'leather', 'fabric_leather_02' ), ( 'linen', 'rough_linen' ), ( 'wool', 'wool_boucle' ), ( 'walnut', 'american_walnut_veneer' ), ( 'cloth', 'caban' ) ):
	c = rd( src, 'diff' ); m = rd( src, 'nor_gl' ) * 2 - 1; g = c.mean( 2 ); out( n, np.clip( c / c.mean( ( 0, 1 ) ) * .5, 0, 1 ) if n in ( 'linen', 'wool', 'cloth' ) else c, m[ ..., :2 ], rd( src, 'rough' )[ ..., 0 ], np.clip( g / cv2.GaussianBlur( g, ( 0, 0 ), 14 ) * .8, 0, 1 ) ); print( n, c.mean( ( 0, 1 ) ).round( 3 ) )
def noise( n, lo, hi, p ): f = np.fft.fftfreq( n ) * n; k = np.hypot( *np.meshgrid( f, f ) ); k[ 0, 0 ] = 1; a = np.fft.ifft2( k ** -p * ( k >= lo ) * ( k <= hi ) * ( r.standard_normal( ( n, n ) ) + 1j * r.standard_normal( ( n, n ) ) ) ).real; return a / a.std()
n = 1024; h = np.zeros( ( n, n ), np.float32 ); sc = np.zeros( ( n, n ), np.float32 )
for k in range( 520 ):  # fine scratches, a few deep
	x, y = r.random( 2 ) * n; a = r.normal( .5, .7 ); L = r.exponential( 70 ) + 10; d = r.choice( [ .25, .5, 1 ], p=[ .7, .25, .05 ] )
	for ox in ( -n, 0, n ):
		for oy in ( -n, 0, n ): cv2.line( sc, ( int( x + ox ), int( y + oy ) ), ( int( x + ox + np.cos( a ) * L ), int( y + oy + np.sin( a ) * L ) ), float( d ), 1, cv2.LINE_AA )
ham = noise( n, 5, 26, .6 ); dirt = noise( n, 4, 120, 1.0 ); pit = np.clip( noise( n, 60, 300, .4 ) - 2.1, 0, 1 )
nm = from_h( ham * .55 - sc * .5 - pit * .9, .55 ); rough = np.clip( .30 + .045 * dirt + .22 * sc + .35 * pit, .12, .85 ); out( 'steel', np.dstack( [ np.clip( .80 + .03 * dirt - .25 * pit, 0, 1 ) ] * 3 ) * ( 1, .99, .97 ), nm, rough, np.clip( 1 - .28 * np.clip( dirt, 0, 3 ) * .5 - pit * .5, 0, 1 ) )
# mail: alternate rows of linked rings
N = 1024; q = 8; yy, xx = np.mgrid[ 0:N, 0:N ] / N * q; H = np.full( ( N, N ), -1., np.float32 ); T = np.zeros( ( N, N ) )
for row in range( -1, q * 2 + 2 ):
	for col in range( -1, q + 2 ):
		cx = col + ( .5 if row % 2 else 0 ); cy = row * .5; dx, dy = xx - cx, yy - cy; R = np.hypot( dx, dy * 1.02 ); d = np.abs( R - .40 ); tilt = ( dx if row % 2 else -dx ) * .55; z = np.sqrt( np.clip( .125 ** 2 - d ** 2, 0, None ) ) * 2.2 + tilt * .45; z = np.where( d < .125, z, -1 ); H = np.maximum( H, z )
cav = np.clip( ( H + .55 ) / .75, 0, 1 ); H2 = np.maximum( H, -.42 ); nm = from_h( H2, 21. ); out( 'mail', np.dstack( [ .12 + .62 * cav ** 1.3 ] * 3 ), nm, np.clip( .34 + .4 * ( 1 - cav ), 0, 1 ), cav )
# hair: eight strips of strands, roots at the top
W, Ht = 1024, 1024; col = np.zeros( ( Ht, W ), np.float32 ); al = np.zeros( ( Ht, W ), np.float32 ); dx = np.zeros( ( Ht, W ), np.float32 ); w = W // 8; t = np.arange( Ht ) / Ht
for s in range( 8 ):
	m = ( 130, 105, 85, 52, 36, 26, 11, 8 )[ s ]
	for k in range( m ):
		tuft = s > 5; x0 = w * ( .5 + ( r.random() - .5 ) * .86 ); x1 = w * .5 + ( x0 - w * .5 ) * r.uniform( .35, 1.05 ) + r.normal( 0, 5 ); L = r.uniform( .55, 1. ) if not tuft else r.uniform( .5, 1 ); t0 = 0. if tuft else r.random() ** 2 * .10; wav = r.normal( 0, 3.5 ) * np.sin( t * r.uniform( 2, 7 ) + r.random() * 6 ); x = x0 + ( x1 - x0 ) * t ** 1.3 + wav; v = r.uniform( .45, 1. ); th = r.uniform( 1.0, 2.0 ) if not tuft else r.uniform( 3.5, 5.5 )
		for y in range( int( t0 * Ht ), int( L * Ht ) ):
			tt = th * min( 1, ( ( L - t[ y ] ) / L ) ** .6 * 1.6 ); i0 = int( x[ y ] - tt - 1 )
			for i in range( i0, i0 + int( 2 * tt ) + 4 ):
				if 1 < i < w - 2: a = np.clip( tt - abs( i - x[ y ] ), 0, 1 ) * min( 1, ( L - t[ y ] ) * 9 ); j = s * w + i
				else: continue
				if a > .05 and a * ( .4 + v ) > al[ y, j ] * .6: col[ y, j ] = v; al[ y, j ] = max( al[ y, j ], a ); dx[ y, j ] = ( i - x[ y ] ) / tt
B = cv2.GaussianBlur( col, ( 0, 0 ), 6 ) / np.maximum( cv2.GaussianBlur( ( al > 0 ).astype( np.float32 ), ( 0, 0 ), 6 ), 1e-3 ); col = np.where( al > .02, col, B ); out( 'hair', np.dstack( [ col ] * 3 ), np.dstack( [ np.clip( dx, -1, 1 ) * .8, dx * 0 ] ), .42 + .2 * ( 1 - col ), np.clip( .4 + col * .6, 0, 1 ), al )
# skin grain
p = noise( 512, 40, 170, .1 ); p2 = noise( 512, 14, 60, .4 ); h = -np.clip( p, .4, 3 ) * .5 + p2 * .14; out( 'skin', None, from_h( h, .45 ), np.clip( .5 + p2 * .05, 0, 1 ), np.clip( 1 - np.clip( p, .6, 3 ) * .15, 0, 1 ) )
