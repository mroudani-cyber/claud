# cliffs.py <game/land> [apply] : a wall one cell wide is cut into saw teeth by the grid. Rock faces are laid back over several cells (about 65 degrees at the steepest), with a broken, not a smooth, crest. Run once, after heights.py.
import sys, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as G, maximum_filter as MX, zoom
D = sys.argv[ 1 ]; h0 = np.fromfile( D + '/height.f32', '<f4' ); N = int( len( h0 ) ** .5 ); h0 = h0.reshape( N, N ).astype( np.float64 ); w = np.fromfile( D + '/water.f32', '<f4' ).reshape( N, N ); C = 1270. / ( N - 1 ); h = h0.copy()
def tan( h ): return np.maximum( np.maximum( np.abs( np.diff( h, axis=0, append=h[ -1: ] ) ), np.abs( np.diff( h, axis=0, prepend=h[ :1 ] ) ) ), np.maximum( np.abs( np.diff( h, axis=1, append=h[ :, -1: ] ) ), np.abs( np.diff( h, axis=1, prepend=h[ :, :1 ] ) ) ) ) / C
wet = w > h0 - .3; keep = 1 - G( MX( ( ( w > -90 ) & wet & ( h0 > .4 ) ).astype( float ), 9 ), 2. )  # river, lake and falls keep their banks
x = np.arange( N ) * C - 635; X, Z = np.meshgrid( x, x ); keep *= 1 - np.exp( -( ( X - 74 ) ** 2 + ( Z + 112 ) ** 2 ) / 45. ** 2 )
for a, b, r in ( ( -78, 60, 26 ), ( 117, -46, 24 ), ( 30, 150, 16 ), ( 217, -388, 12 ), ( -135, 393, 12 ) ): keep *= 1 - np.clip( 1.6 - np.hypot( X - a, Z - b ) / r, 0, 1 )  # what is built stays where it was built
t0 = tan( h ); print( 'steeper than 65 degrees:', int( ( t0 > 2.15 ).sum() ), 'cells, steepest', round( float( t0.max() ), 1 ) )
for i in range( 14 ):
	t = tan( h ); k = np.clip( G( MX( np.clip( ( t - 1.35 ) / .9, 0, 1 ), 3 ), 1. ), 0, 1 ) * keep; h += k * ( G( h, .9 ) - h )
g = np.random.default_rng( 3 ); r = sum( zoom( g.standard_normal( ( N // s + 3, N // s + 3 ) ), s, order=3 )[ :N, :N ] * a for s, a in ( ( 9, .42 ), ( 4, .20 ) ) ); st = np.clip( ( tan( h ) - .9 ) / .8, 0, 1 ); h += r * st * keep * np.clip( ( h - 1.2 ) / 2.5, 0, 1 )
t1 = tan( h ); print( 'after:', int( ( t1 > 2.15 ).sum() ), 'steepest', round( float( t1.max() ), 1 ), 'moved most', round( float( np.abs( h - h0 ).max() ), 1 ), 'cells moved over 30 cm', int( ( np.abs( h - h0 ) > .3 ).sum() ) )
if 'apply' in sys.argv:
	h.astype( '<f4' ).tofile( D + '/height.f32' ); im = np.array( Image.open( D + '/shape.png' ).convert( 'RGBA' ) ); gz, gx = np.gradient( h, C ); l = np.sqrt( 1 + gx * gx + gz * gz ); m = np.abs( h - h0 ) > .02; H = im.shape[ 0 ]
	for c, v in ( ( 0, -gx / l ), ( 1, -gz / l ) ): v = np.clip( v * .5 + .5, 0, 1 ) * 255; v = zoom( v, H / N, order=1 ) if H != N else v; q = zoom( m.astype( float ), H / N, order=1 ) > .5 if H != N else m; im[ ..., c ][ q ] = v[ q ]
	Image.fromarray( im, 'RGBA' ).save( D + '/shape.png' )
	import glob; from scipy.ndimage import map_coordinates as mc; d = h - h0
	for f in sorted( glob.glob( D + '/../place/*.f32' ) ):  # trees and stones go up or down with the ground
		a = np.fromfile( f, '<f4' ).reshape( -1, 16 ); q = mc( d, [ ( a[ :, 11 ] + 635 ) / C, ( a[ :, 3 ] + 635 ) / C ], order=1, mode='nearest' ); a[ :, 7 ] += q.astype( 'f4' ); a.tofile( f ); print( f.split( '/' )[ -1 ], len( a ), 'moved', int( ( np.abs( q ) > .05 ).sum() ) )
