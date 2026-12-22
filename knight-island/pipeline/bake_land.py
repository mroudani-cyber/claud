# Turns the island (island/build/terrain.npz) and the Poly Haven scans into what the game loads:
# height, water, mask and normal maps as raw data, and packed ground texture arrays.
import numpy as np, os, json
from PIL import Image
from scipy import ndimage as ni
H = os.path.abspath( os.path.join( os.path.dirname( __file__ ), '../..' ) ); I = H + '/island'; O = H + '/knight-island/game/land'; os.makedirs( O, exist_ok=True )
Z = np.load( I + '/build/terrain.npz' ); h = Z[ 'h' ].astype( np.float32 ); W = Z[ 'W' ]; N = h.shape[ 0 ]; SIZE = float( Z[ 'size' ] ); C = SIZE / ( N - 1 )
rs = np.random.default_rng( 2 ); q_ = ni.gaussian_filter( Z[ 'm_rock' ], .8 )
for k_, a_ in ( ( 2.6, .8 ), ( 6, 1.7 ), ( 15, 2.8 ) ):  # broken rock faces
	g_ = ni.zoom( rs.standard_normal( ( int( N / k_ ) + 3, ) * 2 ), k_, order=3 )[ :N, :N ]; h = ( h + q_ * a_ * ( .7 - np.abs( g_ ) ) ).astype( np.float32 )
fl = lambda a: np.flipud( a ).astype( np.float32 )  # rows run north to south, as the game's z does
# fresh water: the surface, pinned under the bank wherever it is not wet so it never floats
wet = np.isfinite( W ); i = ni.distance_transform_edt( ~ wet, return_distances=False, return_indices=True ); near = np.where( wet, W, 0 )[ i[ 0 ], i[ 1 ] ]; dist = ni.distance_transform_edt( ~ wet )
Wx = np.where( wet, W, np.minimum( near, h - .12 ) ); Wx[ dist > 2.9 ] = -999
soft = ni.gaussian_filter( np.where( wet, W, near ), 1.2 ); gy, gx = np.gradient( soft, C ); steep = np.hypot( gx, gy )
Wx = np.where( wet & ( steep < .5 ), soft, Wx )
flow = np.stack( [ -gx, -gy ], -1 ); R = Z[ 'river' ]; T = np.gradient( R[ :, :2 ], axis=0 ); T /= np.linalg.norm( T, axis=1, keepdims=True ); fi = Z[ 'flow_i' ]; lx, ly, lr, lz = Z[ 'lake' ]; ax = np.linspace( -SIZE / 2, SIZE / 2, N ); X, Y = np.meshgrid( ax, ax )
lake = np.clip( 1.25 - np.hypot( X - lx, Y - ly ) / lr, 0, .25 ) * 4; sp = ( .55 + 2.6 * np.clip( steep, 0, 1.6 ) ) * ( 1 - .93 * np.clip( lake, 0, 1 ) ); F = T[ fi ] * sp[ ..., None ]
F = np.stack( [ ni.gaussian_filter( F[ ..., k ], 1.5 ) for k in ( 0, 1 ) ], -1 )
fl( h ).tofile( O + '/height.f32' ); fl( Wx ).tofile( O + '/water.f32' )
half = lambda a: a.astype( np.float16 )
half( np.dstack( [ fl( F[ ..., 0 ] ), -fl( F[ ..., 1 ] ), fl( np.clip( steep, 0, 3 ) ), fl( lake ) ] ) ).tofile( O + '/flow.f16' )
# normals and sky occlusion of the big shapes
gy, gx = np.gradient( h, C ); n = np.dstack( [ -gx, -gy, np.ones_like( h ) ] ); n /= np.linalg.norm( n, axis=2, keepdims=True ); ao = np.ones_like( h ); acc = 0
for a in np.arange( 12 ) / 12 * 2 * np.pi:  # horizon in twelve directions
	hz = np.zeros_like( h )
	for r in ( 2, 4, 8, 14, 24, 40 ): s = ni.shift( h, ( -np.sin( a ) * r, -np.cos( a ) * r ), order=1, mode='nearest' ); hz = np.maximum( hz, ( s - h ) / ( r * C ) )
	acc = acc + 1 / ( 1 + hz * hz )
ao = acc / 12
u8 = lambda a: ( np.clip( a, 0, 1 ) * 255 + .5 ).astype( np.uint8 )
Image.fromarray( np.dstack( [ u8( fl( n[ ..., 0 ] ) * .5 + .5 ), u8( -fl( n[ ..., 1 ] ) * .5 + .5 ), u8( fl( ao ) ), u8( fl( np.clip( 1 - Z[ 'dw' ] / 6, 0, 1 ) ) ) ] ), 'RGBA' ).save( O + '/shape.png' )
Image.fromarray( np.dstack( [ u8( fl( Z[ 'm_' + k ] ) ) for k in ( 'forest', 'rock', 'sand', 'path' ) ] ), 'RGBA' ).save( O + '/masks.png' )
np.save( O + '/../../pipeline/build_wet.npy', wet ); json.dump( { 'n': N, 'size': SIZE, 'cell': C, 'lake': [ float( v ) for v in Z[ 'lake' ] ], 'river': [ [ round( float( v ), 2 ) for v in r ] for r in R[ ::8 ] ], 'path': [ [ round( float( v ), 2 ) for v in r ] for r in Z[ 'path' ][ ::6 ] ] }, open( O + '/land.json', 'w' ) )
# ------------------------------------------------ ground scans, packed: colour+height, normal+rough+occlusion
L = [ 'leafy_grass', 'aerial_grass_rock', 'forrest_ground_01', 'coast_sand_01', 'damp_sand', 'cliff_side', 'mossy_rock', 'brown_mud_rocks_01' ]; S = 1024; A = Image.new( 'RGBA', ( S * 4, S * 2 ) ); Bm = Image.new( 'RGBA', ( S * 4, S * 2 ) )
def op( n, k, m ): return Image.open( f'{ I }/raw/tex/{ n }_{ k }.jpg' ).convert( m ).resize( ( S, S ), Image.LANCZOS )
for k, n_ in enumerate( L ):
	d = np.asarray( op( n_, 'diff', 'RGB' ) ); e = np.asarray( op( n_, 'disp', 'L' ) ).astype( float ); e = ( e - np.percentile( e, 1 ) ) / max( np.percentile( e, 99 ) - np.percentile( e, 1 ), 1 ); q = np.asarray( op( n_, 'nor', 'RGB' ) ); r = np.asarray( op( n_, 'rough', 'L' ) )
	cav = np.clip( .5 + ( e - ni.gaussian_filter( e, 12, mode='wrap' ) ) * 1.6, 0, 1 ); at = ( k % 4 * S, k // 4 * S )
	A.paste( Image.fromarray( np.dstack( [ d, u8( e ) ] ), 'RGBA' ), at ); Bm.paste( Image.fromarray( np.dstack( [ q[ ..., 0 ], q[ ..., 1 ], r, u8( cav ) ] ), 'RGBA' ), at )
A.save( O + '/ground_color.png' ); Bm.save( O + '/ground_normal.png' )
# ------------------------------------------------ building scans, seamless, one array too
L = [ 'mossy_sandstone', 'old_stone_wall', 'worn_mossy_plasterwall', 'dark_wooden_planks', 'clay_roof_tiles_02', 'pine_bark', 'mossy_cobblestone', 'mossy_rock' ]
for k, n_ in enumerate( L ):
	d = np.asarray( op( n_, 'diff', 'RGB' ) ); e = np.asarray( op( n_, 'disp', 'L' ) ).astype( float ); e = ( e - e.min() ) / max( np.ptp( e ), 1 ); q = np.asarray( op( n_, 'nor', 'RGB' ) ); r = np.asarray( op( n_, 'rough', 'L' ) ); at = ( k % 4 * S, k // 4 * S ); cav = np.clip( .5 + ( e - ni.gaussian_filter( e, 12, mode='wrap' ) ) * 1.6, 0, 1 )
	A.paste( Image.fromarray( np.dstack( [ d, u8( e ) ] ), 'RGBA' ), at ); Bm.paste( Image.fromarray( np.dstack( [ q[ ..., 0 ], q[ ..., 1 ], r, u8( cav ) ] ), 'RGBA' ), at )
A.save( O + '/build_color.png' ); Bm.save( O + '/build_normal.png' )
print( 'land', N, C, h.min(), h.max(), 'wet', wet.sum() )
