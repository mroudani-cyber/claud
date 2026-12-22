# Scans for the city's walls and streets (Poly Haven, CC0), whole 4096 x 4096 pictures, squeezed small for the download. The game packs them for the graphics card itself (native/bc7.h).
#   python3 -I city_tex.py <folder with name_c/_n/_r/_a/_h.jpg> <4096|2048> <out folder> [only these layers ...]
# <out>/NN_c.scan colour, NN_x / NN_y the two slopes, NN_m height, roughness and shade above each other at half the size. Also writes the shader's table of sizes and tones.
import sys, os, json, io, numpy as np
from PIL import Image, ImageFilter
from concurrent.futures import ThreadPoolExecutor
Image.MAX_IMAGE_PIXELS = None; S, N, OUT = sys.argv[ 1 ], int( sys.argv[ 2 ] ), sys.argv[ 3 ]; ONLY = sys.argv[ 4: ]; HERE = os.path.dirname( os.path.abspath( __file__ ) ); os.makedirs( OUT, exist_ok=True )
# layer: scan, metres one picture covers, mean light it gives back (real materials: brick .15-.25, limestone .35, old asphalt .12, moss .05), how much of its own hue stays, a second scan whose grain goes on top
LAY = [ ( 'red', 'brick_wall_001', 2., .13, 1., None ), ( 'clean', 'brick_wall_006', 3., .17, .9, None ), ( 'brown', 'brick_wall_11', 4., .13, 1., None ), ( 'tan', 'yellow_brick', 2., .24, .8, None ), ( 'buff', 'brick_wall_003', 4., .20, .9, None ), ( 'dark', 'brick_wall_10', 1.9, .07, 1., None ),
	( 'lime', 'sandstone_blocks_08', 3., .34, .75, ( 'concrete_wall_003', .8 ) ), ( 'granite', 'granite_tile', 2.3, .19, 1., None ), ( 'panel', 'concrete_wall_004', 2., .28, .8, ( 'concrete_wall_007', .8 ) ), ( 'stained', 'concrete_wall_006', 2., .22, .8, None ), ( 'tile', 'rectangular_facade_tiles', 2., .16, 1., None ), ( 'plaster', 'concrete_wall_003', 2.5, .36, .9, None ), ( 'broken', 'broken_brick_wall', 1.8, .15, .9, None ),
	( 'shutter', 'painted_metal_shutter', 2., .24, .8, None ), ( 'roof', 'tarred_gravel', 2.2, .10, 1., None ), ( 'rubble', 'rubble', 2., .16, .8, None ), ( 'debris', 'concrete_debris', 2., .20, .8, None ), ( 'bare', 'cracked_concrete', 2., .24, .7, None ), ( 'asphalt', 'asphalt_02', 3., .080, .7, None ), ( 'worn', 'asphalt_04', 4., .125, .6, None ),
	( 'moss', 'concrete_moss', 3., .046, .8, None ), ( 'setts', 'mossy_cobblestone', 2., .125, .9, None ), ( 'mud', 'mud_forest', 2.3, .045, .55, None ), ( 'leaf', 'dry_decay_leaves', 2., .058, .50, None ), ( 'ivy', 'ivy', 2., None, 1., None ), ( 'turf', 'forest_leaves_02', 3., .055, .7, None ) ]
TINT = dict( moss=( .72, 1.06, 1.35 ), turf=( .78, 1.08, 1.1 ), leaf=( .98, 1., 1.04 ) )
def g( n, k, mode, n_, d=None ):
	for D in ( S, S.replace( 'tex4', 'tex' ) ):
		p = f'{ D }/{ n }_{ k }.jpg'
		if os.path.exists( p ): im = Image.open( p ).convert( mode ); return np.asarray( im if im.size == ( n_, n_ ) else im.resize( ( n_, n_ ), Image.LANCZOS ) ).astype( np.float32 )
	return d
wide = lambda a, r: np.asarray( Image.fromarray( a ).resize( ( 64, 64 ), Image.BOX ).resize( a.shape[ ::-1 ], Image.BICUBIC ) )
def one( i ):
	k, n, size, tone, hue, over = LAY[ i ]; H = N // 2; c = ( g( n, 'c', 'RGB', N ) / 255 ) ** 2.2; nn = g( n, 'n', 'RGB', N ) / 127.5 - 1; arm = g( n, 'arm', 'RGB', H ); r = g( n, 'r', 'L', H ); a = g( n, 'a', 'L', H ); h = g( n, 'h', 'L', H )
	if r is None: r = arm[ ..., 1 ]
	if a is None: a = arm[ ..., 0 ] if arm is not None else np.full( ( H, H ), 255., np.float32 )
	lo, hi = np.percentile( h, ( .5, 99.5 ) ); h = np.clip( ( h - lo ) / max( hi - lo, 1 ), 0, 1 ) * 254 + 1
	if over:
		o, w = over; q = ( g( o, 'c', 'RGB', N ) / 255 ) ** 2.2; q /= np.stack( [ wide( q[ ..., j ], 0 ) for j in range( 3 ) ], 2 ) + .02; c *= np.clip( q, .1, 3 ) ** w; m = g( o, 'n', 'RGB', N ) / 127.5 - 1; nn[ ..., :2 ] += m[ ..., :2 ] * w; r = np.clip( r + ( g( o, 'r', 'L', H ) - 200 ) * .3 * w, 0, 255 )
	if tone:
		m = c.mean( ( 0, 1 ) ); l = m @ np.array( ( .2126, .7152, .0722 ) ); grey = ( c @ np.array( ( .2126, .7152, .0722 ), np.float32 ) )[ ..., None ]; c = ( grey + ( c - grey ) * hue ) * tone / l * np.array( TINT.get( k, ( 1, 1, 1 ) ), np.float32 )
		f = c.mean( 2 ); flat = np.stack( [ wide( c[ ..., j ], 0 ) for j in range( 3 ) ], 2 ); c = c * ( ( c.mean( ( 0, 1 ) ) / np.maximum( flat, 1e-4 ) ) ** ( .85 if k in ( 'lime', 'plaster', 'panel', 'stained', 'bare' ) else .55 ) )  # large blotches would show the picture's repeat; what is left of them comes from the shader, never twice the same
	q = lambda x: Image.fromarray( np.clip( x + .5, 0, 255 ).astype( np.uint8 ) ); big = 0
	for t, im, ql in ( ( 'c', q( np.clip( c, 0, 1 ) ** ( 1 / 2.2 ) * 255 ), 74 ), ( 'x', q( np.clip( nn[ ..., 0 ], -1, 1 ) * 127.5 + 127.5 ), 60 ), ( 'y', q( np.clip( nn[ ..., 1 ], -1, 1 ) * 127.5 + 127.5 ), 60 ), ( 'm', q( np.concatenate( ( h, r, a ), 0 ) ), 80 ) ): im.save( f'{ OUT }/{ i:02d}_{ t }.scan', 'webp', quality=ql, method=4 ); big += os.path.getsize( f'{ OUT }/{ i:02d}_{ t }.scan' )
	return i, k, n, round( big / 1e6, 1 ), np.round( np.clip( c, 0, 1 ).mean( ( 0, 1 ) ), 3 )
todo = [ i for i, l in enumerate( LAY ) if not ONLY or l[ 0 ] in ONLY ]
with ThreadPoolExecutor( 3 ) as ex:
	for x in ex.map( one, todo ): print( *x, flush=True )
open( HERE + '/../game/shaders/city_layers.gdshaderinc', 'w' ).write( '// Written by pipeline/city_tex.py: metres that one picture of each scan covers.\nconst float SZ[ %d ] = float[]( %s );\n' % ( len( LAY ), ', '.join( f'{ l[ 2 ]:.2f}' for l in LAY ) ) )
json.dump( dict( n=N, layers=[ l[ 0 ] for l in LAY ], scans=[ l[ 1 ] for l in LAY ] ), open( f'{ OUT }/scan.json', 'w' ) )
