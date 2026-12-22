# Painted shield face with its wear, and the wood of the grips and boards. args: <poly haven dir>
import numpy as np, cv2, sys, os
S = sys.argv[ 1 ]; O = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game/chars/' ); r = np.random.default_rng( 12 ); u8 = lambda a: ( np.clip( a, 0, 1 ) * 255 + .5 ).astype( np.uint8 ); G = lambda a, s: cv2.GaussianBlur( a, ( 0, 0 ), s )
def noise( n, lo, hi, p ): f = np.fft.fftfreq( n ) * n; k = np.hypot( *np.meshgrid( f, f ) ); k[ 0, 0 ] = 1; a = np.fft.ifft2( k ** -p * ( k >= lo ) * ( k <= hi ) * ( r.standard_normal( ( n, n ) ) + 1j * r.standard_normal( ( n, n ) ) ) ).real; return ( a / a.std() ).astype( np.float32 )
n = 1024; yy, xx = np.mgrid[ 0:n, 0:n ].astype( np.float32 ) / n; x = ( xx - .5 ) * .60; y = yy * .74
red, cream, gold, wood = ( np.array( c, np.float32 ) for c in ( ( .33, .045, .04 ), ( .66, .58, .43 ), ( .55, .38, .12 ), ( .30, .20, .11 ) ) )
sm = lambda d: np.clip( .5 - d / .0016, 0, 1 )[ ..., None ]
che = np.abs( ( y - .30 ) - np.abs( x ) * .78 ) ; C = np.ones( ( n, n, 3 ), np.float32 ) * red; C = C * ( 1 - sm( che - .060 ) ) + gold * sm( che - .060 ); C = C * ( 1 - sm( che - .049 ) ) + cream * sm( che - .049 )
for cx, cy in ( ( -.165, .13 ), ( .165, .13 ), ( 0, .565 ) ):  # three small crosses with flared arms
	a, b = np.abs( x - cx ), np.abs( y - cy ); d = np.minimum( np.maximum( a - .010 - b * .32, b - .045 ), np.maximum( b - .010 - a * .32, a - .045 ) ); C = C * ( 1 - sm( d ) ) + gold * sm( d )
h = np.zeros( ( n, n ), np.float32 ); sc = np.zeros( ( n, n ), np.float32 ); deep = np.zeros( ( n, n ), np.float32 )
for k in range( 260 ):
	px, py = r.random( 2 ) * n; a = r.normal( .9, .8 ) * r.choice( [ -1, 1 ] ); L = r.exponential( 55 ) + 8; cv2.line( sc, ( int( px ), int( py ) ), ( int( px + np.cos( a ) * L ), int( py + np.sin( a ) * L ) ), float( r.uniform( .3, 1 ) ), 1, cv2.LINE_AA )
for k in range( 15 ): px, py = r.random( 2 ) * n; a = r.normal( .9, .6 ) * r.choice( [ -1, 1 ] ); L = r.uniform( 60, 230 ); cv2.line( deep, ( int( px ), int( py ) ), ( int( px + np.cos( a ) * L ), int( py + np.sin( a ) * L ) ), 1., int( r.integers( 2, 6 ) ), cv2.LINE_AA )
edge = np.clip( ( np.abs( x ) - .23 ) * 14, 0, 1 ) + np.clip( ( .05 - y ) * 16, 0, 1 ) + np.clip( ( y - .60 ) * 9, 0, 1 ); f = noise( n, 3, 200, .9 ); chip = np.clip( ( f + edge * 1.25 - 2.35 ) * 6, 0, 1 ); chip = np.maximum( chip, np.clip( G( deep, .8 ) * 1.4 - .3, 0, 1 ) ); weave = np.sin( xx * n * 1.1 ) * np.sin( yy * n * 1.1 ); C = C * ( .92 + .08 * f[ ..., None ] * .6 ) * ( 1 - sc[ ..., None ] * .35 ); C += sc[ ..., None ] * .05
grain = noise( n, 2, 90, .9 ); W = wood * ( 1 + .22 * np.sin( xx * 90 + grain * .8 ) )[ ..., None ]; C = C * ( 1 - chip[ ..., None ] ) + W * chip[ ..., None ]; dirt = np.clip( noise( n, 2, 40, 1.2 ) * .16 + edge * .22, 0, .6 ); C = C * ( 1 - dirt[ ..., None ] ) + np.array( ( .07, .05, .035 ) ) * dirt[ ..., None ]
H = -chip * 2.2 - sc * .8 - G( deep, 1 ) * 2.5 + weave * .10 + f * .12; gx = np.gradient( H, axis=1 ); gy = np.gradient( H, axis=0 ); l = np.sqrt( gx * gx + gy * gy + 1 )
srgb = lambda c: np.where( c < .0031, c * 12.92, 1.055 * np.maximum( c, 1e-6 ) ** ( 1 / 2.4 ) - .055 )
cv2.imwrite( O + 'shield_c.png', u8( srgb( C ) )[ :, :, ::-1 ] ); cv2.imwrite( O + 'shield_n.png', np.dstack( [ u8( .50 + .2 * dirt + .28 * chip + .1 * sc ), u8( gy / l * .5 + .5 ), u8( -gx / l * .5 + .5 ), u8( 1 - .5 * chip - .3 * dirt ) ] ) )
