# After bake_land.py and bake_place.py: earth ramps from the banks up to the bridge deck. Run once after a bake.
import numpy as np, os, glob
from PIL import Image
L = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game/' ); N = 1017; S = 1270.; C = 1.25
h = np.fromfile( L + 'land/height.f32', np.float32 ).reshape( N, N ); old = h.copy(); g = np.arange( N ) * C - S / 2; X, Z = np.meshgrid( g, g )
sm = lambda a, b, x: ( lambda t: t * t * ( 3 - 2 * t ) )( np.clip( ( x - a ) / ( b - a ), 0, 1 ) )
A = np.array( [ 61.5, -45.6 ] ); B = np.array( [ 80., -31.8 ] ); d = ( B - A ) / np.linalg.norm( B - A ); mid = ( A + B ) / 2; half = np.linalg.norm( B - A ) / 2
s = ( X - mid[ 0 ] ) * d[ 0 ] + ( Z - mid[ 1 ] ) * d[ 1 ]; t = np.abs( -( X - mid[ 0 ] ) * d[ 1 ] + ( Z - mid[ 1 ] ) * d[ 0 ] ); out = np.abs( s ) - half
top = 21.25 - np.clip( -out, 0, 9 ) * .28 - np.clip( out - 1.5, 0, 99 ) * .05   # flush with the deck end, drops away under it, eases outward
k = ( 1 - sm( 2.4, 6.2, t ) ) * ( 1 - sm( 5., 10., out ) ) * sm( -4., -.6, out ); h += np.maximum( top - h, 0 ) * k; dh = h - old; print( 'raised', int( ( dh > .02 ).sum() ), 'cells, most', round( float( dh.max() ), 2 ) )
h.astype( np.float32 ).tofile( L + 'land/height.f32' )
if dh.max() > .02:
	im = np.array( Image.open( L + 'land/shape.png' ) ); gz, gx = np.gradient( h, C ); q = 1 / np.sqrt( gx * gx + gz * gz + 1 ); near = np.abs( dh ) > .005; near |= np.roll( near, 1, 0 ) | np.roll( near, -1, 0 ) | np.roll( near, 1, 1 ) | np.roll( near, -1, 1 ); r = im.shape[ 0 ]
	a = Image.fromarray( near.astype( np.uint8 ) * 255 ).resize( ( r, r ), Image.BILINEAR ); a = np.array( a ) / 255.
	for ch, v in ( ( 0, -gx * q ), ( 1, -gz * q ) ): f = np.array( Image.fromarray( ( v * .5 + .5 ).astype( np.float32 ) ).resize( ( r, r ), Image.BILINEAR ) ) * 255; im[ ..., ch ] = np.clip( im[ ..., ch ] * ( 1 - a ) + f * a, 0, 255 )
	Image.fromarray( im ).save( L + 'land/shape.png' )
	n = 0
	for f in glob.glob( L + 'place/*.f32' ):
		p = np.fromfile( f, np.float32 ).reshape( -1, 16 ); i = np.clip( np.round( ( p[ :, 3 ] + S / 2 ) / C ).astype( int ), 0, N - 1 ); j = np.clip( np.round( ( p[ :, 11 ] + S / 2 ) / C ).astype( int ), 0, N - 1 ); u = dh[ j, i ]
		if u.max() > .005: p[ :, 7 ] += u; n += int( ( u > .005 ).sum() ); p.tofile( f )
	print( 'moved', n, 'plants and stones' )
