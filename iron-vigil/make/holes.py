# holes.py : what a bullet leaves in plaster, wood, metal, tile, stone, cloth, glass. Heights first, colour and relief from them -> game/fx/tex/hole_<stuff>_<n>_{c,n,o}.png ( colour + cover, normal, open/rough/metal )
import numpy as np, cv2, os
from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt
O = os.path.dirname( os.path.abspath( __file__ ) ) + '/../game/fx/tex/'; os.makedirs( O, exist_ok=True ); N = 256
SIZE = dict( plaster=.13, wood=.10, metal=.06, tile=.16, stone=.14, cloth=.05, glass=.34 )
y, x = np.mgrid[ 0:N, 0:N ]; ss = lambda a, b, v: ( lambda u: u * u * ( 3 - 2 * u ) )( np.clip( ( v - a ) / ( b - a ), 0, 1 ) )
def noise( r, s ): q = gf( r.normal( size=( N, N ) ), s, mode='wrap' ); return q / ( q.std() + 1e-9 )
def ring( r, a, n, amp ): k = np.arange( 1, n + 1 ); c, d = r.normal( size=n ), r.normal( size=n ); return amp * sum( ( c[ i ] * np.cos( ( i + 1 ) * a ) + d[ i ] * np.sin( ( i + 1 ) * a ) ) / ( i + 1 ) ** .85 for i in range( n ) )
def cracks( r, n, l0, l1, wob, a0=None ):  # thin lines running out of the middle, forking
	im = np.zeros( ( N * 2, N * 2 ), np.float32 )
	def go( p, a, l, w, d ):
		s = 6.
		while l > 0:
			a += r.normal() * wob; q = p + s * np.array( ( np.cos( a ), np.sin( a ) ) ); cv2.line( im, tuple( int( v * 8 ) for v in p ), tuple( int( v * 8 ) for v in q ), float( min( 1, w ) ), max( 1, int( round( w * 1.6 ) ) ), cv2.LINE_AA, 3 ); p = q; l -= s; w *= .985
			if d < 2 and r.random() < .030: go( p, a + r.choice( ( -1, 1 ) ) * r.uniform( .3, .8 ), l * r.uniform( .3, .7 ), w * .7, d + 1 )
	for i in range( n ): go( np.array( ( N, N ), float ), 2 * np.pi * ( i + r.uniform( -.3, .3 ) ) / n if a0 is None else a0[ i ], r.uniform( l0, l1 ) * 2, 1.1, 0 )
	return cv2.resize( im, ( N, N ), interpolation=cv2.INTER_AREA )
def make( k, v ):
	r = np.random.default_rng( hash( k ) % 1000 * 0 + sum( map( ord, k ) ) * 10 + v ); px = SIZE[ k ] / N; X, Y = ( x - N / 2 + .5 ) * px, ( y - N / 2 + .5 ) * px; d = np.hypot( X, Y ); a = np.arctan2( Y, X ); fine, mid = noise( r, .8 ), noise( r, 3. ); C = np.zeros( ( N, N, 3 ) ); A = np.zeros( ( N, N ) ); h = np.zeros( ( N, N ) ); ro = np.full( ( N, N ), .9 ); me = np.zeros( ( N, N ) ); op = np.ones( ( N, N ) )
	if k in ( 'plaster', 'stone', 'tile' ):
		R0 = dict( plaster=.017, stone=.015, tile=.020 )[ k ] * r.uniform( .85, 1.25 ); rim = R0 * ( 1 + ring( r, a, 14, .17 ) ) + mid * .0009; hole = .0042 * ( 1 + ring( r, a, 6, .06 ) ); u = d / rim; in_ = ss( 1.03, .97, u ); dep = dict( plaster=.007, stone=.005, tile=.006 )[ k ]; h = -dep * np.clip( 1 - u, 0, 1 ) ** .8 * in_ - .0008 * in_ + in_ * ( mid * .0005 + fine * .00018 ); fac = np.floor( ( a + ring( r, a, 5, .2 ) ) / ( 2 * np.pi ) * 9 ); h += in_ * .0007 * np.sin( fac * 7.7 ) * ( u > .3 )
		c0 = dict( plaster=( .62, .60, .56 ), stone=( .42, .40, .38 ), tile=( .55, .36, .27 ) )[ k ]; C[ : ] = np.array( c0 ) * ( 1 + .07 * mid[ ..., None ] + .05 * fine[ ..., None ] ); A = in_.copy()
		if k == 'plaster': deep = ss( .55, .30, u ); C = C * ( 1 - deep[ ..., None ] ) + np.array( ( .38, .22, .15 ) ) * ( 1 + .1 * mid[ ..., None ] ) * deep[ ..., None ]
		if k != 'stone': b = ss( hole * 1.25, hole * .8, d ); h -= b * .012; C *= ( 1 - .96 * b )[ ..., None ]; op *= 1 - .9 * b
		cr = cracks( r, { 'plaster': 5, 'stone': 3, 'tile': 7 }[ k ], 20, { 'plaster': 62, 'stone': 45, 'tile': 124 }[ k ], .12 ); out = cr * ( 1 - in_ ); A = np.maximum( A, np.clip( out * .8, 0, 1 ) ); C = np.where( ( out > .05 )[ ..., None ], np.array( ( .07, .065, .06 ) ), C ); h -= out * .0005; dust = np.exp( -np.clip( u - 1, 0, 9 ) * 2.6 ) * ( 1 - in_ ) * ( .5 + .3 * mid ).clip( 0, 1 ) * .45; q = ( dust > A ); A = np.maximum( A, dust ); C = np.where( q[ ..., None ], np.array( c0 ) * 1.02, C )
	elif k == 'wood':
		gr = noise( r, 1. ); g2 = gf( r.normal( size=( N, N ) ), ( 14, .7 ) ); g2 /= g2.std(); ang = np.abs( X ); rim = .0048 * ( 1 + ring( r, a, 8, .10 ) ); el = np.hypot( X / .0052, Y / ( .012 + .016 * np.clip( .5 + .5 * g2, 0, 1.4 ) ) ); torn = ss( 1.08, .9, el ); b = ss( rim * 1.15, rim * .85, d ); h = -torn * .0016 * ( .6 + .4 * g2 ) - b * .012 + .0009 * ss( 1.5, 1.05, el ) * ( 1 - torn ); C[ : ] = np.array( ( .52, .36, .20 ) ) * ( 1 + .22 * g2[ ..., None ] + .05 * fine[ ..., None ] ); C *= ( 1 - .97 * b )[ ..., None ]; A = np.maximum( torn, ss( 1.5, 1.1, el ) * .25 ); op *= 1 - .9 * b; ro[ : ] = .85
	elif k == 'metal':
		rim = .0040 * ( 1 + ring( r, a, 7, .035 ) ); u = d / rim; b = ss( 1.05, .95, u ); lip = np.exp( -( ( u - 1.35 ) / .28 ) ** 2 ); dent = np.exp( -( u / 3.2 ) ** 2 ); h = lip * .0016 - b * .010 - dent * .0022; chip = ss( 2.9, 2.5, u + ring( r, a, 12, .25 ) + mid * .12 ); C[ : ] = np.array( ( .50, .50, .50 ) ) * ( 1 + .10 * fine[ ..., None ] ); C *= ( 1 - .97 * b )[ ..., None ]; A = np.maximum( chip, dent * .02 ); me = chip * ( 1 - b ); ro[ : ] = .34 + .1 * mid.clip( -1, 1 ); op *= 1 - .9 * b; soot = np.exp( -( u / 4.5 ) ** 2 ) * .35 * ( 1 - chip ); C = np.where( ( soot > A )[ ..., None ], .03, C ); A = np.maximum( A, soot )
	elif k == 'cloth':
		rim = .0034 * ( 1 + ring( r, a, 26, .12 ) ); u = d / rim; b = ss( 1.15, .85, u ); fr = ss( 2.0, 1.1, u + mid * .22 ) * ( .5 + .5 * np.sin( a * 41 + 5 * ring( r, a, 9, .5 ) ) ); C[ : ] = .015; C += ( .16 * fr * ( 1 - b ) )[ ..., None ]; A = np.maximum( b, fr * .55 ); h = -b * .003 + fr * .0005; op *= 1 - .8 * b
	else:
		rim = .0052 * ( 1 + ring( r, a, 9, .09 ) ); u = d / rim; b = ss( 1.05, .9, u ); n = 15; an = np.sort( 2 * np.pi * ( np.arange( n ) + r.uniform( -.32, .32, n ) ) / n ); cr = cracks( r, n, 60, 125, .03, an ); con = np.zeros( ( N, N ) )
		for q in ( .016, .031, .055, .09 ): rr = q * ( 1 + .10 * np.sin( np.floor( a / ( 2 * np.pi ) * n ) * 3.3 + q * 90 ) + .05 * np.cos( ( ( a / ( 2 * np.pi ) * n ) % 1 - .5 ) * np.pi ) ); w = r.random( 40 )[ ( np.floor( ( a + np.pi ) / ( 2 * np.pi ) * n ) + int( q * 1000 ) ).astype( int ) % 40 ] > ( .18 + q * 6 ); con = np.maximum( con, np.exp( -( ( d - rr ) / ( .0007 ) ) ** 2 ) * w )
		cr = np.maximum( cr, con * .9 ); fz = ss( 3.4, 1.0, u + mid * .25 ); A = np.clip( np.maximum( cr * .85, fz * .85 ), 0, 1 ); C[ : ] = .72 + .1 * fine[ ..., None ]; h = cr * .0006 + fz * .0006 * fine; A = np.maximum( A * ( 1 - b ), b ); C = np.where( ( b > .5 )[ ..., None ], .004, C ); ro[ : ] = .4
	e = np.minimum( np.minimum( x, N - 1 - x ), np.minimum( y, N - 1 - y ) ) / 12.; A = A * np.clip( e, 0, 1 ); gy, gx = np.gradient( gf( h, .6 ) / px ); n = np.dstack( [ -gx, gy, np.ones_like( h ) ] ); n /= np.linalg.norm( n, axis=2, keepdims=True ); occ = np.clip( 1 - ( gf( h, 6 ) - h ) / .004, .15, 1 ) * op; s = lambda c: np.where( c <= .0031308, c * 12.92, 1.055 * np.clip( c, 1e-6, 1 ) ** ( 1 / 2.4 ) - .055 ); w = lambda im, t: cv2.imwrite( f'{ O }hole_{ k }_{ v }_{ t }.png', np.clip( im * 255 + .5, 0, 255 ).astype( np.uint8 ) ); w( np.dstack( [ s( np.clip( C, 0, 1 ) )[ :, :, ::-1 ], A ] ), 'c' ); w( ( n * .5 + .5 )[ :, :, ::-1 ], 'n' ); w( np.dstack( [ me, np.clip( ro, .05, 1 ), occ ] ), 'o' ); return C, A, n
if __name__ == '__main__':
	rows = []
	for v in range( 3 ):
		row = []
		for k in SIZE: C, A, n = make( k, v ); L = np.clip( ( n * np.array( ( -.5, .6, .62 ) ) ).sum( 2 ), 0, 1 ) * 1.25 + .15; bg = np.array( dict( wood=( .30, .17, .09 ), metal=( .10, .16, .12 ), cloth=( .10, .12, .16 ), glass=( .06, .07, .08 ) ).get( k, ( .55, .50, .42 ) ) ); row.append( ( ( bg * ( 1 - A[ ..., None ] ) + C * A[ ..., None ] ) * L[ ..., None ] ).clip( 0, 1 ) ** ( 1 / 2.2 ) )
		rows.append( np.hstack( row ) )
	cv2.imwrite( os.environ[ 'W' ] + '/pic/holes.png', ( np.vstack( rows )[ :, :, ::-1 ] * 255 ).astype( np.uint8 ) )
