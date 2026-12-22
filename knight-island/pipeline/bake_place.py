# Where everything grows and lies. game/place/<set>.f32 (x,y,z,yaw,scale,tilt x,tilt z,variant) sorted by 40 m cell + place.json.
import numpy as np, json, os
from PIL import Image
from scipy import ndimage as ni
G = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game/' ); O = G + 'place/'; os.makedirs( O, exist_ok=True )
N, C, S = 1017, 1.25, 1270.; H = np.fromfile( G + 'land/height.f32', np.float32 ).reshape( N, N ); W = np.fromfile( G + 'land/water.f32', np.float32 ).reshape( N, N ); M = np.asarray( Image.open( G + 'land/masks.png' ) ).astype( np.float32 ) / 255
gy, gx = np.gradient( H, C ); SL = np.degrees( np.arctan( np.hypot( gx, gy ) ) ); wetm = ( W > H + .02 ) | ( H < -.1 ); DW = ni.distance_transform_edt( ~ ( W > H + .02 ) ) * C; DS = ni.distance_transform_edt( H > .1 ) * C
rng = np.random.default_rng( 11 ); wrote = {}
def samp( a, p, o=1 ): return ni.map_coordinates( a, [ ( p[ :, 1 ] + S / 2 ) / C, ( p[ :, 0 ] + S / 2 ) / C ], order=o, mode='nearest' )
class P:
	def __init__( s, p ): s.p = p; s.h = samp( H, p ); s.f, s.r, s.s, s.t = ( samp( M[ ..., k ], p ) for k in range( 4 ) ); s.dw = samp( DW, p ); s.ds = samp( DS, p ); s.sl = samp( SL, p ); s.wl = samp( W, p, 0 ); s.x, s.z = p.T
T, K, A = np.array( ( -78, 60. ) ), np.array( ( 118, -48. ) ), np.array( ( 30, 150. ) ); d = lambda q, c: np.hypot( q.x - c[ 0 ], q.z - c[ 1 ] )
clear = lambda q, a=21, b=13, c=9: ( d( q, T ) > a ) & ( d( q, K ) > b ) & ( d( q, A ) > c ) & ~ ( ( np.abs( q.x + 135 ) < 3 ) & ( q.z > 388 ) & ( q.z < 426 ) )
def scat( sp, f, box=S / 2 - 20 ):
	n = int( 2 * box / sp ); g = np.stack( np.meshgrid( np.arange( n ), np.arange( n ) ), -1 ).reshape( -1, 2 ); p = ( g + .5 + rng.uniform( -.48, .48, g.shape ) ) * sp - box; q = P( p ); k = rng.random( len( p ) ) < f( q ); return P( p[ k ] )
def put( name, q, s0, s1, nv, sink=.05, tilt=.05, pw=1., floor=False, keep=None ):
	n = len( q.x ); s = s0 + ( s1 - s0 ) * rng.random( n ) ** pw; y = q.h - sink * s; a = np.c_[ q.x, y, q.z, rng.random( n ) * 6.2832, s, rng.normal( 0, tilt, ( n, 2 ) ), rng.integers( 0, nv, n ) ].astype( np.float32 )
	if name in wrote: a = np.concatenate( [ wrote[ name ], a ] )
	wrote[ name ] = a
noise = lambda q, f, s: np.sin( q.x * f + s ) * np.sin( q.z * f * .87 + s * 1.7 ) + .5 * np.sin( ( q.x + q.z ) * f * .37 + s )
land = lambda q: ( q.wl < q.h ) & ( q.h > .3 )
# ---- trees
t = scat( 5.4, lambda q: ( q.f * .88 + ( q.r < .3 ) * ( q.h > 5 ) * ( q.h < 120 ) * ( q.dw > 4 ) * ( q.t < .05 ) * .022 ) * clear( q, 21, 15, 11 ) * land( q ) * ( q.dw > 2 ) * ( q.t < .2 ) * ( q.s < .3 ) )
con = t.f * rng.random( len( t.x ) ) > .20; sub = lambda q, k: P( q.p[ k ] )
put( 'fir', sub( t, con ), .72, 1.38, 3, .3, .025 ); q = sub( t, ~ con ); b = rng.random( len( q.x ) ) < .42; put( 'broad', sub( q, b ), .62, 1.08, 2, .2, .02 ); put( 'small', sub( q, ~ b ), 1.1, 2.1, 2, .05, .03 )
fixed = P( np.array( [ K + ( 10, -9 ), K + ( -8, -12 ) ] ) ); put( 'broad', fixed, .74, .8, 2, .1, .01 ); put( 'broad', P( np.array( [ T + ( -14, -14 ), T + ( -17, 6 ) ] ) ), .85, .9, 2, .1, .01 )
tr = np.concatenate( [ wrote[ k ][ :, [ 0, 2 ] ] for k in ( 'fir', 'broad', 'small' ) ] ); from scipy.spatial import cKDTree; TK = cKDTree( tr )
free = lambda q, r: TK.query( q.p )[ 0 ] > r
q = scat( 4.6, lambda q: ( q.f * .13 + .010 ) * ( q.h > 4 ) * clear( q ) * ( q.t < .05 ) * ( q.dw > 2 ) * ( q.r < .6 ) * land( q ) ); put( 'sap', sub( q, free( q, 1.6 ) ), .35, 1.0, 3, .05, .04 )
ok = lambda q: ( q.h > np.where( q.s > .3, 9, .7 ) ) * ( q.r < .5 ) * ( q.t < .3 ) * land( q ) * ( q.dw > .5 ) * clear( q, 13.5, 7, 4 ) * ( q.sl < 38 )
opn = lambda q: ok( q ) * ( 1 - .85 * q.f )
# ---- rocks
put( 'mossrock', scat( 3.2, lambda q: ( ( q.dw < 3.5 ) * ( q.h > .5 ) * ( q.sl < 38 ) * .15 + ( q.sl < 30 ) * q.r * .05 + q.f * .006 ) * clear( q, 16, 9, 6 ) ), .25, 1.35, 6, .3, .22, 1.6 )
put( 'boulder', scat( 9, lambda q: ( ( q.sl < 30 ) * q.r * .4 + ( np.abs( q.h ) < 1.2 ) * .035 + .008 ) * clear( q, 20, 14, 10 ) * ( q.t < .1 ) * ( ( q.x + 135 ) ** 2 + ( q.z - 405 ) ** 2 > 900 ) ), .5, 2.6, 1, .35, .22, 1.6 )
put( 'coastrock', scat( 8, lambda q: ( ( np.abs( q.h + .1 ) < 1.3 ) * ( .02 + q.r * .5 + ( noise( q, .03, 2 ) > .9 ) * .25 ) ) * ( ( np.abs( q.x + 135 ) > 14 ) ) ), .6, 1.5, 3, .3, .2, 1.4 )
put( 'stone', scat( 1.7, lambda q: ( ( ( q.dw < 2.5 ) & ( q.h > .5 ) ) * .34 + q.t * .05 + .008 + q.f * .02 + ( ( q.ds < 9 ) & ( q.h > -.4 ) & ( q.h < 1.6 ) ) * .035 + q.r * .03 ) * clear( q, 12, 7, 5 ) * ( q.h > -1 ) * ( q.sl < 45 ) ), .05, .42, 5, .2, .3, 2.2 )
put( 'log', scat( 14, lambda q: ok( q ) * q.f * .10 ), .7, 1.3, 1, .1, .06 ); put( 'stump', scat( 12, lambda q: ok( q ) * ( q.f * .10 + .004 ) ), .6, 1.1, 1, .06, .06 ); put( 'stump2', scat( 13, lambda q: ok( q ) * ( q.f * .09 + .003 ) ), .6, 1.2, 1, .06, .06 )
put( 'driftwood', scat( 9, lambda q: ( q.h > .4 ) * ( q.h < 2.0 ) * ( q.s > .5 ) * .07 * ( np.abs( q.x + 135 ) > 6 ) ), .6, 1.6, 1, .04, .08 ); put( 'shell', scat( 2.4, lambda q: ( q.h > .1 ) * ( q.h < 1.5 ) * ( q.s > .5 ) * .06 ), .7, 1.7, 1, .02, .5 )
put( 'branch', scat( 2.6, lambda q: ok( q ) * q.f * .10 ), .7, 1.4, 1, .0, .1 ); put( 'bark', scat( 2.2, lambda q: ok( q ) * q.f * .07 ), .7, 1.4, 1, .0, .1 )
# ---- plants
put( 'fern', scat( 1.15, lambda q: ok( q ) * ( q.f * .30 + ( q.dw < 5 ) * .05 + .008 ) ), .75, 1.9, 4, .03, .1 ); put( 'shrub', scat( 2.6, lambda q: ok( q ) * ( q.f * .20 + .035 ) ), .6, 1.5, 4, .05, .06 )
for k, ( n, v, s ) in enumerate( ( ( 'dandelion', 4, 1.5 ), ( 'celandine', 4, 1.4 ), ( 'gazania', 4, 1.4 ), ( 'periwinkle', 3, 1.3 ), ( 'ursinia', 4, 1.4 ) ) ): put( n, scat( .95, lambda q: opn( q ) * np.clip( noise( q, .055 + .01 * k, 3.1 * k + 1 ) - .55, 0, 1 ) * .42 ), s * .8, s * 1.5, v, .01, .1 )
put( 'tuft', scat( 1.0, lambda q: ok( q ) * ( .055 + ( q.dw < 4 ) * .20 + ( ( q.t > .04 ) & ( q.t < .3 ) ) * .15 ) ), 1.2, 2.4, 6, .02, .12 ); put( 'tuft2', scat( 1.25, lambda q: ok( q ) * ( .04 + ( q.dw < 5 ) * .14 + q.f * .10 ) ), .8, 1.7, 5, .02, .12 )
put( 'nettle', scat( 2.4, lambda q: ok( q ) * ( ( ( q.f > .1 ) & ( q.f < .7 ) ) * .10 ) ), .8, 1.3, 3, .02, .08 ); put( 'weed', scat( 2.2, lambda q: opn( q ) * .05 ), .8, 1.5, 3, .02, .08 ); put( 'searsia', scat( 3.4, lambda q: opn( q ) * ( np.clip( noise( q, .04, 5 ) - .3, 0, 1 ) * .10 ) ), .7, 1.3, 3, .04, .06 ); put( 'rooibos', scat( 3., lambda q: ( ( q.s > .15 ) & ( q.h > 2 ) & ( q.h < 14 ) ) * ( q.r < .3 ) * ( q.t < .1 ) * land( q ) * .10 ), .7, 1.4, 3, .04, .08 )
J = {}; CS = 40.; NC = int( np.ceil( S / CS ) )
import glob, struct
def variants( n ):
	d = open( G + f'models/{ n }.glb', 'rb' ).read(); k = struct.unpack( '<I', d[ 12:16 ] )[ 0 ]; return len( json.loads( d[ 20:20 + k ] )[ 'meshes' ] )
for n, a in wrote.items():
	if n not in ( 'fir', 'broad', 'small', 'sap' ): a[ :, 7 ] %= variants( n )
	c = ( np.floor( ( a[ :, 2 ] + S / 2 ) / CS ) * NC + np.floor( ( a[ :, 0 ] + S / 2 ) / CS ) ).astype( int ); o = np.lexsort( ( a[ :, 7 ], c ) ); a = a[ o ]; c = c[ o ]; a.tofile( O + n + '.f32' ); u, i, m = np.unique( c, return_index=True, return_counts=True ); J[ n ] = { 'n': len( a ), 'cells': [ [ int( x ), int( y ), int( z ) ] for x, y, z in zip( u, i, m ) ] }; print( n, len( a ) )
json.dump( { 'cell': CS, 'nc': NC, 'sets': J }, open( O + 'place.json', 'w' ) )
# ---- the same as ready-made MultiMesh buffers: 3x4 transform + (seed, hidden, burnt, wet)
sh = np.asarray( Image.open( G + 'land/shape.png' ) ).astype( np.float32 ) / 127.5 - 1; nx = sh[ ..., 0 ]; nz = sh[ ..., 1 ]
FL = { 'fern': .7, 'shrub': .2, 'dandelion': .9, 'celandine': .9, 'gazania': .8, 'periwinkle': .9, 'ursinia': .8, 'tuft': .5, 'tuft2': .7, 'nettle': .3, 'weed': .6, 'mossrock': .6, 'stone': .8, 'log': 1., 'stump': .9, 'stump2': .9, 'driftwood': 1., 'shell': 1., 'branch': 1., 'bark': 1., 'searsia': .3, 'rooibos': .4, 'coastrock': .5, 'boulder': .4 }
for n in list( wrote ):
	a = np.fromfile( O + n + '.f32', np.float32 ).reshape( -1, 8 ); k = len( a ); p = a[ :, [ 0, 2 ] ]; f = FL.get( n, 0. ); ux = samp( nx, p ) * f + a[ :, 5 ]; uz = samp( nz, p ) * f + a[ :, 6 ]; U = np.stack( [ ux, np.ones( k ), uz ], 1 ); U /= np.linalg.norm( U, axis=1, keepdims=True )
	c, s = np.cos( a[ :, 3 ] ), np.sin( a[ :, 3 ] ); X = np.stack( [ c, np.zeros( k ), -s ], 1 ); X -= U * ( X * U ).sum( 1, keepdims=True ); X /= np.linalg.norm( X, axis=1, keepdims=True ); Z = np.cross( X, U ); sc = a[ :, 4:5 ]
	B = np.zeros( ( k, 16 ), np.float32 ); B[ :, [ 0, 4, 8 ] ] = X * sc; B[ :, [ 1, 5, 9 ] ] = U * sc; B[ :, [ 2, 6, 10 ] ] = Z * sc; B[ :, [ 3, 7, 11 ] ] = a[ :, :3 ]; B[ :, 12 ] = rng.random( k ); B.tofile( O + n + '.f32' )
	cell = ( np.floor( ( a[ :, 2 ] + S / 2 ) / CS ) * NC + np.floor( ( a[ :, 0 ] + S / 2 ) / CS ) ).astype( int ) * 16 + a[ :, 7 ].astype( int ); u, i, m = np.unique( cell, return_index=True, return_counts=True ); J[ n ] = { 'n': k, 'parts': [ [ int( x // 16 ), int( x % 16 ), int( y ), int( z ) ] for x, y, z in zip( u, i, m ) ] }
json.dump( { 'cell': CS, 'nc': NC, 'sets': J }, open( O + 'place.json', 'w' ), separators=( ',', ':' ) ); print( 'buffers', sum( v[ 'n' ] for v in J.values() ) )
