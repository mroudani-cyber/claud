# reef.py <folder with the bare height.f32, masks.png, shape.png> <game/land> : raises rock out of the sandy sea floor, 1.6 to 16 m down, where weed can hold on. Run once, from the bare files.
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, zoom
I, O = sys.argv[ 1: ]; N, C, S = 1017, 1.25, 1270.; h = np.fromfile( I + '/height.f32', '<f4' ).reshape( N, N ); w = np.fromfile( O + '/water.f32', '<f4' ).reshape( N, N ); m = np.asarray( Image.open( I + '/masks.png' ) ).astype( np.float32 ); s = np.asarray( Image.open( I + '/shape.png' ) ).astype( np.float32 )
g = np.arange( N ) * C - S / 2; X, Z = np.meshgrid( g, g ); sm = lambda a, b, x: ( lambda t: t * t * ( 3 - 2 * t ) )( np.clip( ( x - a ) / ( b - a ), 0, 1 ) )
def val( wave, seed ): r = np.random.default_rng( seed ); n = int( S / wave ) + 4; return zoom( r.random( ( n, n ) ), ( N + 40 ) / n, order = 3 )[ 20:20 + N, 20:20 + N ]
def fbm( wave, o, seed ): return sum( val( wave / 2 ** k, seed + k ) * .5 ** k for k in range( o ) ) / sum( .5 ** k for k in range( o ) )
def ridge( wave, o, seed ): return sum( ( 1 - np.abs( val( wave / 2 ** k, seed + k ) * 2 - 1 ) ) * .55 ** k for k in range( o ) ) / sum( .55 ** k for k in range( o ) )
sea = ( w < -100 ) & ( h < -1.2 ); n = fbm( 62, 3, 1 ); n = ( n - n[ sea ].mean() ) / n[ sea ].std(); e = fbm( 11, 2, 9 ) - .5
reef = sm( .25, .95, n + e * 1.6 ) * sm( -1.3, -2.6, h ) * sm( -19, -14, h ) * sea
for x0, x1, z0, z1 in ( ( -155, -115, 380, 450 ), ( 198, 238, -470, -375 ) ): d = np.hypot( np.maximum( np.maximum( x0 - X, X - x1 ), 0 ), np.maximum( np.maximum( z0 - Z, Z - z1 ), 0 ) ); reef *= sm( 2, 14, d )
up = reef * ( .25 + 1.9 * sm( .42, .92, ridge( 13, 3, 20 ) ) + .9 * sm( .5, .9, ridge( 5.5, 2, 40 ) ) ); new = np.minimum( h + up, np.maximum( h, -1.15 - .5 * val( 9, 77 ) ) ); new = np.where( sea, np.maximum( new, h ), h ).astype( '<f4' ); ch = np.abs( new - h ) > .01; near = gf( ch.astype( np.float32 ), 1 ) > .01
gz, gx = np.gradient( new, C ); q = np.stack( [ -gx, np.ones_like( gx ), -gz ], -1 ); q /= np.linalg.norm( q, axis = -1, keepdims = True ); s[ near, 0 ] = ( q[ near, 0 ] * .5 + .5 ) * 255; s[ near, 1 ] = ( q[ near, 2 ] * .5 + .5 ) * 255; ao = np.clip( 1 - np.maximum( gf( new, 3 ) - new, 0 ) * .7, .45, 1 ) * 255; s[ near, 2 ] = np.minimum( s[ near, 2 ], ao[ near ] )
rock = np.clip( reef * 1.2 * ( .75 + .5 * sm( .2, .7, new - h ) ), 0, 1 ) * 255; m[ sea, 1 ] = np.maximum( m[ sea, 1 ], rock[ sea ] ); m[ sea, 2 ] = np.minimum( m[ sea, 2 ], 255 - m[ sea, 1 ] )
new.tofile( O + '/height.f32' ); Image.fromarray( np.clip( m + .5, 0, 255 ).astype( np.uint8 ), 'RGBA' ).save( O + '/masks.png' ); Image.fromarray( np.clip( s + .5, 0, 255 ).astype( np.uint8 ), 'RGBA' ).save( O + '/shape.png' ); print( 'rock on', round( ( ( reef > .5 ) & sea ).sum() * C * C ), 'm2 of', round( ( sea & ( h > -16 ) ).sum() * C * C ), ' raised at most %.2f m' % ( new - h ).max(), ' highest rock %.2f' % new[ reef > .5 ].max(), ' reef steepest %.2f' % q[ reef > .3, 1 ].min() )
v = np.clip( ( new + 20 ) / 22, 0, 1 ) * 255; Image.fromarray( np.dstack( [ v, np.where( rock > 120, 60, v ), v ] ).astype( np.uint8 ) ).save( I + '/look.png' )
