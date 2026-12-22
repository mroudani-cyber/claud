# foam.py <game/fx/foam.png> : what white water looks like from above. R torn lace, G small bubbles, B soft cloud, A long streaks. Tiles.
import sys, numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
N = 1024; rng = np.random.default_rng( 5 ); y, x = np.mgrid[ 0:N, 0:N ] / N
def fbm( f, o, seed ):
    r = np.random.default_rng( seed ); F = np.fft.fft2( r.normal( size = ( N, N ) ) ); k = np.hypot( *np.meshgrid( np.fft.fftfreq( N ) * N, np.fft.fftfreq( N ) * N ) ); k[ 0, 0 ] = 1
    a = np.real( np.fft.ifft2( F * np.where( ( k > f ) & ( k < f * 2 ** o ), k ** -1.55, 0 ) ) ); return ( a - a.min() ) / np.ptp( a )
def cells( n, warp, seed, jitter = 1. ):
    r = np.random.default_rng( seed ); g = np.stack( np.meshgrid( np.arange( n ), np.arange( n ) ), -1 ).reshape( -1, 2 ); p = ( g + .5 + ( r.random( g.shape ) - .5 ) * jitter ) / n; q = np.concatenate( [ p + ( a, b ) for a in ( -1, 0, 1 ) for b in ( -1, 0, 1 ) ] ); q = q[ ( q > -.25 ).all( 1 ) & ( q < 1.25 ).all( 1 ) ]
    u = x + ( fbm( 3, 4, seed + 1 ) - .5 ) * warp, y + ( fbm( 3, 4, seed + 2 ) - .5 ) * warp; d, _ = cKDTree( q ).query( np.stack( u, -1 ).reshape( -1, 2 ) % 1., k = 2, workers = -1 ); return d[ :, 0 ].reshape( N, N ) * n, d[ :, 1 ].reshape( N, N ) * n
def edge( n, warp, seed, w ): a, b = cells( n, warp, seed ); return np.clip( 1 - ( b - a ) / w, 0, 1 )
lace = np.maximum.reduce( [ edge( 9, .10, 1, .75 ) ** 1.4, edge( 19, .07, 4, .8 ) ** 1.3 * .86, edge( 41, .035, 7, .85 ) * .66 ] ); lace = lace * ( .55 + .75 * fbm( 2, 5, 11 ) )
a, b = cells( 90, .01, 20 ); c, d = cells( 170, .006, 23 ); bub = np.maximum( np.clip( 1 - np.abs( a - .34 ) / .16, 0, 1 ) * .9, np.clip( 1 - np.abs( c - .32 ) / .2, 0, 1 ) * .7 ); bub = np.maximum( bub, np.clip( 1 - ( b - a ) / .5, 0, 1 ) * .8 )
soft = fbm( 2, 6, 31 ); st = gaussian_filter( rng.normal( size = ( N, N ) ), ( 1.4, 46 ), mode = 'wrap' ); st = st + .6 * gaussian_filter( rng.normal( size = ( N, N ) ), ( 4, 90 ), mode = 'wrap' ) * 2; st = ( st - st.min() ) / np.ptp( st )
eq = lambda v: np.interp( v, np.quantile( v, np.linspace( 0, 1, 257 ) ), np.linspace( 0, 1, 257 ) )  # so that a threshold of .7 leaves exactly 30 % white
Image.fromarray( ( np.stack( [ eq( lace ), eq( bub ), eq( soft ), eq( st ) ], -1 ) * 255 ).astype( np.uint8 ), 'RGBA' ).save( sys.argv[ 1 ] )
