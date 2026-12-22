# Tileable barks for every trunk: barks.py <dir with bark_brown_02 / bark_willow_02 scans>. Colour, and normal xy + rough + (1 - metal).
import sys, os, numpy as np
from PIL import Image
from heights import climb, level, u8
H = os.path.dirname( os.path.abspath( __file__ ) ); T = H + '/../game/tex/'; D = sys.argv[ 1 ]; P = H + '/../../island/raw/tex/'
for out, d, n, r, sz in ( ( 'bark_pine', P + 'pine_bark_diff.jpg', P + 'pine_bark_nor.jpg', P + 'pine_bark_rough.jpg', 2048 ), ( 'bark_broad', D + '/bark_brown_02_diff_2k.jpg', D + '/bark_brown_02_nor_gl_2k.jpg', D + '/bark_brown_02_rough_2k.jpg', 2048 ), ( 'bark_small', D + '/bark_willow_02_diff_2k.jpg', D + '/bark_willow_02_nor_gl_2k.jpg', D + '/bark_willow_02_rough_2k.jpg', 1024 ) ):
	f = lambda p, m: np.array( Image.open( p ).convert( m ).resize( ( sz, sz ), Image.LANCZOS ) ); c = f( d, 'RGB' ); q = f( n, 'RGB' ); g = f( r, 'L' ); a = np.full_like( g, 255 ); k = c.astype( np.float32 ); m = k.mean( 2, keepdims=True ); av = k.mean( ( 0, 1 ) ); av /= av.mean(); sat = np.ptp( k, axis=2 )[ ..., None ] / np.maximum( k.max( 2 )[ ..., None ], 1 ); w = np.clip( ( sat - .34 ) / .2, 0, 1 ) * .8; c = np.clip( k * ( 1 - w ) + m * av * w * .92, 0, 255 ).astype( np.uint8 );  # fresh orange scales calmed to the bark's own tone
	print( out, Image.open( d ).size, c.mean( ( 0, 1 ) ) )
	e = climb( q.astype( np.float32 ), 1 / 8 ); dp = d.replace( '_diff', '_disp' ); e = level( f( dp, 'L' ).astype( np.float32 ) + e / e.std() * 6 ) if os.path.exists( dp ) else level( e, 2, 98 )  # how far each scale stands out
	Image.fromarray( np.dstack( [ c, u8( e ) ] ), 'RGBA' ).save( T + out + '_c.png' ); Image.fromarray( np.dstack( [ q[ ..., 0 ], q[ ..., 1 ], g, a ] ), 'RGBA' ).save( T + out + '_n.png' )
