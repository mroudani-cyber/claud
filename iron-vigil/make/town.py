# town.py : what one bumps into in the open town, taken from its own skins: ground to walk on, boxes round all that stands between knee and head, and the true surfaces for bullets. python3 town.py -> game/world/varen.solid.z + .solid.json
import numpy as np, json, re, os, sys, time
from scipy.ndimage import label, binary_dilation
from phone import squeeze, HERE
SOFTER = dict( gloss='metal', shop='glass' ); t0 = time.time(); STEP = .1; LO = np.array( ( -60., -60. ) ); HI = np.array( ( 240., 62. ) ); n = np.ceil( ( HI - LO ) / STEP ).astype( int )
soft = dict( re.findall( r'(\w+) = "(\w+)"', open( HERE + 'src/solid.gd' ).read().split( 'const SOFT' )[ 1 ].split( 'const HARD' )[ 0 ] ) ); soft.update( SOFTER ); j = json.load( open( HERE + 'world/varen.json' ) ); b = np.memmap( HERE + 'world/varen.bin', np.uint8, 'r' ); get = lambda r, t: np.frombuffer( b[ r[ 0 ]:r[ 0 ] + r[ 1 ] ].tobytes(), t )
own = {}   # corners that belong to loose things
for q in j[ 'things' ]:
	for p in ( q or {} ).get( 'parts', () ): own.setdefault( p[ 0 ], [] ).append( p[ 1:3 ] )
SKIP = { 'leaf', 'pane', 'glow', 'soil_' }; ground, solid, high = [], {}, np.zeros( n, np.float32 ) - 9
def ways( x, z ): return ( x > -58.5 ) & ( x < 1 ) & ( abs( z ) < 28 ) | ( x > -1 ) & ( x < 119 ) & ( abs( z ) < 9.6 ) | ( x > 117 ) & ( x < 133 ) & ( abs( z ) < 46 ) | ( x > 131 ) & ( x < 236 ) & ( abs( z ) < 8.6 ) | ( x > 231 ) & ( x < 238 ) & ( abs( z ) < 30 ) | ( x > -39 ) & ( x < -25 ) & ( z > 26 ) & ( z < 58 )
def mark( P ):  # points between knee and head
	i = ( ( P[ :, [ 0, 2 ] ] - LO ) / STEP ).astype( int ); ok = ( i >= 0 ).all( 1 ) & ( i < n ).all( 1 ) & ( P[ :, 1 ] > .30 ) & ( P[ :, 1 ] < 1.95 ); np.maximum.at( high, tuple( i[ ok ].T ), P[ ok, 1 ].astype( np.float32 ) )
for si, s in enumerate( j[ 'surf' ] ):
	if s[ 'room' ] not in ( 'out', 'r14' ) or s[ 'mat' ] in SKIP: continue
	P = get( s[ 'P' ], np.float32 ).reshape( -1, 3 ); F = get( s[ 'F' ], np.int32 ).reshape( -1, 3 )
	if si in own:
		g = np.zeros( len( P ), bool )
		for a, c in own[ si ]: g[ a:a + c ] = True
		F = F[ ~g[ F ].any( 1 ) ]
	T = P[ F ]; c = T.mean( 1 ); m = ways( c[ :, 0 ], c[ :, 2 ] ) & ( T[ :, :, 1 ].min( 1 ) < 14.5 ); T = T[ m ]
	if not len( T ): continue
	N = np.cross( T[ :, 1 ] - T[ :, 0 ], T[ :, 2 ] - T[ :, 0 ] ); A = np.linalg.norm( N, axis=1 ); up = abs( N[ :, 1 ] ) / np.maximum( A, 1e-9 )
	if s[ 'mat' ] in ( 'asphalt', 'setts', 'slabs', 'granite', 'concrete', 'iron', 'rail' ): g = ( up > .6 ) & ( T[ :, :, 1 ].max( 1 ) < .42 ) & ( T[ :, :, 1 ].min( 1 ) > -.5 ) & ( A > ( 2e-3 if s[ 'mat' ] in ( 'iron', 'rail' ) else 0 ) ); ground.append( T[ g ] )
	k = soft.get( s[ 'mat' ], 'wood' )
	if k != 'none' and s[ 'fine' ] != 1 or k == 'none' and False: solid.setdefault( k if k != 'glass' else 'glass|' + s[ 'mat' ], [] ).append( T[ A > 1.2e-4 ] )
	E = np.linalg.norm( T - np.roll( T, 1, 1 ), axis=2 ).max( 1 ); near = ( T[ :, :, 1 ].max( 1 ) > .30 ) & ( T[ :, :, 1 ].min( 1 ) < 1.95 ); T, E = T[ near ], E[ near ]
	if len( T ): 
		sm = E < .09; mark( T[ sm ].mean( 1 ) ); mark( T[ sm ].reshape( -1, 3 ) )
		for q, e in zip( T[ ~sm ], E[ ~sm ] ):
			u = min( int( e / .06 ) + 2, 400 ); a = np.linspace( 0, 1, u ); x, y = np.meshgrid( a, a ); w = x + y <= 1.0001; mark( q[ 0 ] + x[ w ][ :, None ] * ( q[ 1 ] - q[ 0 ] ) + y[ w ][ :, None ] * ( q[ 2 ] - q[ 0 ] ) )
print( 'read', round( time.time() - t0, 1 ), 's', { k: sum( map( len, v ) ) for k, v in solid.items() } )
full = high > .3; X, Z = np.meshgrid( LO[ 0 ] + STEP * ( np.arange( n[ 0 ] ) + .5 ), LO[ 1 ] + STEP * ( np.arange( n[ 1 ] ) + .5 ), indexing='ij' ); full |= ~ways( X, Z ); full[ ( X > -38 ) & ( X < -26 ) & ( Z > 57 ) ] = True; from scipy.ndimage import distance_transform_edt as edt; lb, _ = label( edt( ~full ) * STEP > .24 ); at = lambda x, z: lb[ int( ( x - LO[ 0 ] ) / STEP ), int( ( z - LO[ 1 ] ) / STEP ) ]; free = edt( lb != at( 62, 0 ) ) * STEP < .24; print( 'one can walk from the street to: square', at( -30, 8 ) == at( 62, 0 ), ' quay', at( 125, 30 ) == at( 62, 0 ), ' bridge', at( 200, 0 ) == at( 62, 0 ), ' other bank', at( 234, 20 ) == at( 62, 0 ), '; free', free.sum() * STEP ** 2, 'm2' )
wall = ~free & binary_dilation( free, iterations=5 ); top = np.where( high > .3, high, 1.95 ); top = np.where( top > 1.6, 4., np.ceil( top / .1 ) * .1 ); boxes = []; left = wall.copy()
for i in range( n[ 0 ] ):   # as few boxes as will do
	for k in np.flatnonzero( left[ i ] ):
		if not left[ i, k ]: continue
		h = top[ i, k ]; b1 = k
		while b1 + 1 < n[ 1 ] and left[ i, b1 + 1 ] and top[ i, b1 + 1 ] == h: b1 += 1
		a1 = i
		while a1 + 1 < n[ 0 ] and ( left[ a1 + 1, k:b1 + 1 ] & ( top[ a1 + 1, k:b1 + 1 ] == h ) ).all(): a1 += 1
		left[ i:a1 + 1, k:b1 + 1 ] = False; x0, x1 = LO[ 0 ] + i * STEP, LO[ 0 ] + ( a1 + 1 ) * STEP; z0, z1 = LO[ 1 ] + k * STEP, LO[ 1 ] + ( b1 + 1 ) * STEP; boxes.append( [ round( float( v ), 3 ) for v in ( ( x0 + x1 ) / 2, ( h - .6 ) / 2, ( z0 + z1 ) / 2, x1 - x0, h + .6, z1 - z0 ) ] )
G = np.concatenate( ground ); print( len( boxes ), 'boxes,', len( G ), 'triangles of ground' ); B = bytearray(); H = dict( boxes=boxes, ground=[ 0, 0 ], kinds={} )
def put( T ): o = len( B ); u = ( np.round( T.reshape( -1, 3 ) * 1024 ) / 1024 ).astype( np.float32 ).tobytes(); B.extend( u ); return [ o, len( u ) ]
H[ 'ground' ] = put( G ); H[ 'kinds' ] = { k: put( np.concatenate( v ) ) for k, v in solid.items() }; json.dump( H, open( HERE + 'world/varen.solid.json', 'w' ), separators=( ',', ':' ) ); squeeze( bytes( B ), HERE + 'world/varen.solid.z' ); print( round( time.time() - t0, 1 ), 's' )
from PIL import Image; Image.fromarray( np.where( free, 230, np.where( full, 40, 120 ) ).astype( np.uint8 ).T[ ::-1 ] ).save( sys.argv[ 1 ] if len( sys.argv ) > 1 else '/tmp/town.png' )
