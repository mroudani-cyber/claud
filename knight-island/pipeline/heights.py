# Depth for every surface. heights.py [test]: 1) ground and building scans packed again at 2048 with their measured height in the
# colour's alpha; 2) every other scan gets a height worked out from its normals, so the shaders can carve it.
import os, sys, glob, numpy as np
from PIL import Image
from scipy import ndimage as ni
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname( os.path.abspath( __file__ ) ); G = H + '/../game/'; R = H + '/../../island/raw/tex/'; Image.MAX_IMAGE_PIXELS = None
u8 = lambda a: ( np.clip( a, 0, 1 ) * 255 + .5 ).astype( np.uint8 )
def level( e, lo=1, hi=99 ): a, b = np.percentile( e, ( lo, hi ) ); return np.clip( ( e - a ) / max( b - a, 1e-6 ), 0, 1 )
def climb( n, keep ):  # walks the slopes of a normal map back up to a height (Frankot, Chellappa); keep = largest feature that counts, in texture widths
	x = n[ ..., 0 ] / 127.5 - 1; y = n[ ..., 1 ] / 127.5 - 1; z = np.sqrt( np.clip( 1 - x * x - y * y, .06, 1 ) ); p = -x / z; q = y / z; h, w = x.shape
	u = np.fft.fftfreq( w )[ None ] * 2 * np.pi; v = np.fft.fftfreq( h )[ :, None ] * 2 * np.pi; d = u * u + v * v; d[ 0, 0 ] = 1
	F = ( -1j * u * np.fft.fft2( p - p.mean() ) - 1j * v * np.fft.fft2( q - q.mean() ) ) / d; F[ 0, 0 ] = 0; c = 2 * np.pi / ( keep * w ); return np.real( np.fft.ifft2( F * ( d / ( d + c * c ) ) ) )
def pack( out, names, S=2048 ):
	A = np.zeros( ( S, S * len( names ), 4 ), np.uint8 ); B = A.copy(); op = lambda n, k, m: np.asarray( Image.open( f'{ R }{ n }_{ k }.jpg' ).convert( m ).resize( ( S, S ), Image.LANCZOS ) )
	for k, n in enumerate( names ):
		e = level( op( n, 'disp', 'L' ).astype( np.float32 ) ); fine = climb( op( n, 'nor', 'RGB' ).astype( np.float32 ), 1 / 24 ); e = level( e + fine / max( fine.std(), 1e-6 ) * .035, .3, 99.7 )  # the scan's own height, 8 bits deep, with the fine grain its normals still know
		q = op( n, 'nor', 'RGB' ); cav = np.clip( .5 + ( e - ni.gaussian_filter( e, 24, mode='wrap' ) ) * 1.6, 0, 1 ); s = slice( k * S, k * S + S ); A[ :, s ] = np.dstack( [ op( n, 'diff', 'RGB' ), u8( e ) ] ); B[ :, s ] = np.dstack( [ q[ ..., 0 ], q[ ..., 1 ], op( n, 'rough', 'L' ), u8( cav ) ] )
	for a, f in ( ( A, 'color' ), ( B, 'normal' ) ): Image.fromarray( a, 'RGBA' ).save( f'{ G }land/{ out }_{ f }.webp', quality=93, alpha_quality=96, method=4, exact=True )
	return out
def one( c ):
	n = c[ :-6 ] + '_n.png'; im = Image.open( c )
	if not os.path.exists( n ): return None
	if im.mode == 'RGBA' and '--again' not in sys.argv: return None  # leaves keep their cut-out
	d = np.asarray( im.convert( 'RGB' ) ); m = np.asarray( Image.open( n ).resize( im.size, Image.LANCZOS ) ).astype( np.float32 ); e = climb( m, 1 / 10 ); e = level( e, 2, 98 ); Image.fromarray( np.dstack( [ d, u8( e ) ] ), 'RGBA' ).save( c ); return os.path.basename( c )
if __name__ == '__main__':
	if 'test' in sys.argv:
		for n in ( 'pine_bark', 'old_stone_wall', 'brown_mud_rocks_01', 'clay_roof_tiles_02' ):
			f = lambda k, m: np.asarray( Image.open( f'{ R }{ n }_{ k }.jpg' ).convert( m ).resize( ( 512, 512 ), Image.LANCZOS ) ).astype( np.float32 ); a = f( 'disp', 'L' ); b = climb( f( 'nor', 'RGB' ), 1 / 10 ); a = a - ni.gaussian_filter( a, 51 / 2, mode='wrap' ); print( n, 'agreement', round( float( np.corrcoef( a.ravel(), b.ravel() )[ 0, 1 ] ), 3 ) )
		sys.exit()
	with ProcessPoolExecutor( 3 ) as ex:
		a = [ ex.submit( pack, 'ground', [ 'leafy_grass', 'aerial_grass_rock', 'forrest_ground_01', 'coast_sand_01', 'cliff_side', 'mossy_rock', 'brown_mud_rocks_01' ] ), ex.submit( pack, 'build', [ 'mossy_sandstone', 'old_stone_wall', 'worn_mossy_plasterwall', 'dark_wooden_planks', 'clay_roof_tiles_02', 'pine_bark' ] ) ]
		L = [ c for d in ( 'tex', 'chars' ) for c in sorted( glob.glob( f'{ G }{ d }/*_c.png' ) ) if not any( k in c for k in ( 'imp_c', '_eye_', 'teeth', 'skin', 'hair', 'brow', 'lash', '_glass', 'bark_pine', 'bark_broad', 'bark_small' ) ) ]
		print( 'heights:', len( [ r for r in ex.map( one, L ) if r ] ) ); print( [ r.result() for r in a ] )
