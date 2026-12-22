# Scans for the city's walls and streets (Poly Haven, CC0) into two picture atlases: colour + height, normal + roughness + shade.
#   python3 -I city_tex.py <folder with name_c/_n/_r/_a/_h.jpg> <size of one scan>
import sys, os, json, numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
S, N = sys.argv[ 1 ], int( sys.argv[ 2 ] ); O = os.path.dirname( os.path.abspath( __file__ ) ) + '/../game/city'
LAY = dict( red='red_brick_03', clean='brick_wall_006', brown='brick_wall_11', tan='yellow_brick', buff='brick_wall_003', dark='brick_wall_10', lime='sandstone_blocks_08', granite='granite_tile', panel='concrete_wall_004', stained='concrete_wall_006', tile='rectangular_facade_tiles', plaster='worn_plaster_wall', broken='broken_brick_wall', shutter='painted_metal_shutter', roof='tarred_gravel', rubble='rubble', debris='concrete_debris', bare='cracked_concrete', asphalt='asphalt_02', worn='worn_asphalt', pave='concrete_pavement', setts='cobblestone_embedded_asphalt', over='overgrown_concrete_pavers', leaf='leaf_scattered_gravel', ivy='ivy' )
def g( n, k, mode, d=None ):
	p = f'{ S }/{ n }_{ k }.jpg'
	if not os.path.exists( p ): return d
	return np.asarray( Image.open( p ).convert( mode ).resize( ( N, N ), Image.LANCZOS ) ).astype( np.float32 )
def one( n ):
	c = g( n, 'c', 'RGB' ); nn = g( n, 'n', 'RGB' ); arm = g( n, 'arm', 'RGB' ); r = g( n, 'r', 'L' ); a = g( n, 'a', 'L' ); h = g( n, 'h', 'L' ); z = np.full( ( N, N ), 255., np.float32 )
	if r is None: r = arm[ ..., 1 ] if arm is not None else z * .8
	if a is None: a = arm[ ..., 0 ] if arm is not None else z
	if h is None: h = z * .5; print( 'no height', n )
	lo, hi = np.percentile( h, ( .5, 99.5 ) ); h = np.clip( ( h - lo ) / max( hi - lo, 1 ), 0, 1 ) * 254 + 1
	return np.dstack( ( c, h ) ).astype( np.uint8 ), np.dstack( ( nn[ ..., 0 ], nn[ ..., 1 ], r, np.maximum( a, 1 ) ) ).astype( np.uint8 ), ( ( c / 255. ) ** 2.2 ).mean( ( 0, 1 ) )
A, B = Image.new( 'RGBA', ( N * 5, N * 5 ) ), Image.new( 'RGBA', ( N * 5, N * 5 ) )
with ThreadPoolExecutor( 4 ) as ex:
	for i, ( ( k, n ), ( c, d, m ) ) in enumerate( zip( LAY.items(), ex.map( one, LAY.values() ) ) ): p = ( i % 5 * N, i // 5 * N ); A.paste( Image.fromarray( c, 'RGBA' ), p ); B.paste( Image.fromarray( d, 'RGBA' ), p ); print( i, k, n, m.round( 3 ) )
def out( im, n, q ): im.save( f'{ O }/{ n }.webp', quality=q, method=2, exact=True )
with ThreadPoolExecutor( 2 ) as ex: list( ex.map( lambda a: out( *a ), ( ( A, 'city_color', 90 ), ( B, 'city_normal', 92 ) ) ) )
