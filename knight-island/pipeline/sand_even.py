# sand_even.py <folder with the bare ground_*.webp> <game/land> : takes the big dents out of the sand scan (slice 3), which showed as a grid of the same dent
# on every beach. The grain stays. The big shapes of the sand are made in land.gdshader and never repeat.
import sys, os, numpy as np, cv2; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
Image.MAX_IMAGE_PIXELS = None; A, B = sys.argv[ 1:3 ]; K = 3; W = 2048
def soft( a, s ): p = int( s * 3 ); b = cv2.copyMakeBorder( a, p, p, p, p, cv2.BORDER_WRAP ); b = cv2.GaussianBlur( b, ( 0, 0 ), s, borderType=cv2.BORDER_REPLICATE ); return b[ p:-p, p:-p ]
def even( a, s, mid=None, spread=0 ):  # a - its large shapes, and the same roughness everywhere
	lo = soft( a, s ); d = a - lo; m = a.mean( ( 0, 1 ) ) if mid is None else mid
	if spread: v = np.sqrt( soft( d * d, s ) + 1e-6 ); g = np.clip( np.median( v ) / v, .45, 1.8 ); d = d * ( 1 + ( g - 1 ) * spread )
	return m + d
def one( f ):
	im = Image.open( f'{ A }/{ f }.webp' ).convert( 'RGBA' ); full = np.array( im ); a = full[ :, K * W:( K + 1 ) * W ].astype( np.float32 )
	if f == 'ground_color':
		before = a.copy(); a[ ..., :3 ] = even( a[ ..., :3 ], 46, spread=.8 ); a[ ..., 3 ] = even( a[ ..., 3 ], 40, 150., .85 )
	else:
		before = a.copy(); a[ ..., :2 ] = even( a[ ..., :2 ], 40, 127.5, .7 ); a[ ..., 2:4 ] = even( a[ ..., 2:4 ], 46 )
	def lumps( q ): q = cv2.resize( q, ( 32, 32 ), interpolation=cv2.INTER_AREA ); return q.std( ( 0, 1 ) ).round( 1 )
	print( f, 'large shapes before', lumps( before ), 'after', lumps( a ), 'grain', before.std( ( 0, 1 ) ).round( 1 ), a.std( ( 0, 1 ) ).round( 1 ) )
	full[ :, K * W:( K + 1 ) * W ] = np.clip( a + .5, 0, 255 ).astype( np.uint8 ); Image.fromarray( full, 'RGBA' ).save( f'{ B }/{ f }.webp', lossless=False, quality=93, method=2, exact=True )
with ThreadPoolExecutor( 2 ) as e: list( e.map( one, ( 'ground_color', 'ground_normal' ) ) )
