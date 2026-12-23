# Skin burnt to ash, seen from near, repeating: slopes in R and G, how deep a crack is in B, colour of the flake in A. Out: game/infected/crack.png
import numpy as np, cv2, os
from scipy.spatial import cKDTree
N = 1024; r = np.random.default_rng( 5 ); y, x = np.mgrid[ :N, :N ].astype( np.float32 ) / N
def noise( f, seed ):  # repeating
	q = np.random.default_rng( seed ).random( ( f, f ) ).astype( np.float32 ); q = np.pad( q, 2, mode='wrap' ); m = cv2.resize( q, None, fx=N / f, fy=N / f, interpolation=cv2.INTER_CUBIC ); o = int( 2 * N / f ); return m[ o:o + N, o:o + N ] - .5
wx = sum( noise( f, f ) * a for f, a in ( ( 8, .05 ), ( 24, .022 ), ( 80, .008 ) ) ); wy = sum( noise( f, f + 1 ) * a for f, a in ( ( 8, .05 ), ( 24, .022 ), ( 80, .008 ) ) ); Q = np.stack( [ ( x + wx ).ravel() % 1, ( y + wy ).ravel() % 1 ], 1 )
def cells( n, seed ): p = np.random.default_rng( seed ).random( ( n, 2 ) ); d, i = cKDTree( p, boxsize=1 ).query( Q, 2 ); return ( ( d[ :, 1 ] - d[ :, 0 ] ) * np.sqrt( n ) ).reshape( N, N ), ( i[ :, 0 ] * .6180339 % 1 ).reshape( N, N )
a, ia = cells( 110, 1 ); b, ib = cells( 900, 2 ); some = np.clip( ( noise( 12, 9 ) + noise( 5, 10 ) * .8 ) * 4 + .45, 0, 1 ); ca = np.exp( -( a / .085 ) ** 1.3 ); cb = np.exp( -( b / .13 ) ** 1.4 ) * some; deep = np.maximum( ca, cb * .75 )
h = .55 * np.clip( a / .55, 0, 1 ) ** .5 + .25 * np.clip( b / .6, 0, 1 ) ** .6 * some + .16 * noise( 64, 3 ) + .12 * noise( 200, 4 ) + .10 * ib * some; h = h.astype( np.float32 ); P = np.pad( h, 4, mode='wrap' ); gx = cv2.Sobel( P, cv2.CV_32F, 1, 0, ksize=3 )[ 4:-4, 4:-4 ] * 1.1; gy = cv2.Sobel( P, cv2.CV_32F, 0, 1, ksize=3 )[ 4:-4, 4:-4 ] * 1.1; l = np.sqrt( gx * gx + gy * gy + 1 )
im = np.dstack( [ -gx / l * .5 + .5, gy / l * .5 + .5, deep, .5 * ia + .3 * ib + .2 * ( noise( 128, 7 ) + .5 ) ] ); im = ( np.clip( im, 0, 1 ) * 255 + .5 ).astype( np.uint8 ); cv2.imwrite( os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game/infected/crack.png' ), im[ ..., [ 2, 1, 0, 3 ] ] ); print( im.reshape( -1, 4 ).mean( 0 ) )
