# town.py : what one bumps into in the open town, taken from its own skins: ground to walk on, boxes round all that stands between knee and head, and the true surfaces for bullets. python3 town.py -> game/world/varen.solid.z + .solid.json
import numpy as np, json, re, os, sys, time
from scipy.ndimage import label, binary_dilation
from phone import squeeze, HERE
SOFTER = dict( gloss='metal', shop='glass' ); t0 = time.time(); bakefix = True; STEP = .1; LO = np.array( ( -60., -60. ) ); HI = np.array( ( 240., 92. ) ); n = np.ceil( ( HI - LO ) / STEP ).astype( int )
soft = dict( re.findall( r'(\w+) = "(\w+)"', open( HERE + 'src/solid.gd' ).read().split( 'const SOFT' )[ 1 ].split( 'const HARD' )[ 0 ] ) ); soft.update( SOFTER ); j = json.load( open( HERE + 'world/varen.json' ) ); b = np.memmap( HERE + 'world/varen.bin', np.uint8, 'r' ); get = lambda r, t: np.frombuffer( b[ r[ 0 ]:r[ 0 ] + r[ 1 ] ].tobytes(), t )
own = {}   # corners that belong to loose things
for q in j[ 'things' ]:
	for p in ( q or {} ).get( 'parts', () ): own.setdefault( p[ 0 ], [] ).append( p[ 1:3 ] )
SKIP = { 'leaf', 'pane', 'glow', 'soil_' }; ground, solid, high = [], {}, np.zeros( n, np.float32 ) - 9
def rails( name='varen' ):  # the steel in the road was lit from below the stones where a point of it lies under them: it takes the light of the nearest point that sees the day
	import json, os; from scipy.spatial import cKDTree
	G = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game/world/' ); js = json.load( open( G + name + '.json' ) ); b = np.memmap( G + name + '.bin', mode='r+' ); n = 0
	for s in js[ 'surf' ]:
		if s[ 'mat' ] not in ( 'rail', 'iron' ) or 'c0' not in s: continue
		P = np.frombuffer( b[ s[ 'P' ][ 0 ]:sum( s[ 'P' ] ) ].tobytes(), '<f4' ).reshape( -1, 3 ); low = np.abs( P[ :, 1 ] ) < .035; c = np.frombuffer( b[ s[ 'c0' ][ 0 ]:sum( s[ 'c0' ] ) ].tobytes(), '<f2' ).reshape( -1, 4 ).astype( float ); lum = c[ :, :3 ].mean( 1 )
		if low.sum() < 8: continue
		t = cKDTree( P[ low ] ); hi = np.array( [ np.percentile( lum[ low ][ i ], 75 ) for i in t.query( P[ low ], min( 48, int( low.sum() ) ) )[ 1 ] ] ); bad = np.flatnonzero( low )[ lum[ low ] < hi * .55 ]; ok = np.flatnonzero( low )[ lum[ low ] >= hi * .55 ]
		if not len( bad ) or not len( ok ): continue
		fr = ok[ cKDTree( P[ ok ] ).query( P[ bad ] )[ 1 ] ]; n += len( bad )
		for k in ( 'c0', 'c1', 'c2', 'c3' ):
			if k not in s: continue
			z = s[ k ][ 1 ] // len( P ); v = np.array( b[ s[ k ][ 0 ]:sum( s[ k ] ) ] ).reshape( -1, z ); v[ bad ] = v[ fr ]; b[ s[ k ][ 0 ]:sum( s[ k ] ) ] = v.ravel()
	b.flush(); print( 'rails: light mended at', n, 'points' )

def ways( x, z ): return ( x > -58.5 ) & ( x < 1 ) & ( abs( z ) < 28 ) | ( x > -1 ) & ( x < 119 ) & ( abs( z ) < 9.6 ) | ( x > 117 ) & ( x < 133 ) & ( abs( z ) < 46 ) | ( x > 131 ) & ( x < 236 ) & ( abs( z ) < 8.6 ) | ( x > 231 ) & ( x < 238 ) & ( abs( z ) < 30 ) | ( x > -39 ) & ( x < -25 ) & ( z > 26 ) & ( z < 69 ) | ( x > -41.5 ) & ( x < -22.5 ) & ( z > 67 ) & ( z < 90 )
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
full = high > .3; X, Z = np.meshgrid( LO[ 0 ] + STEP * ( np.arange( n[ 0 ] ) + .5 ), LO[ 1 ] + STEP * ( np.arange( n[ 1 ] ) + .5 ), indexing='ij' ); full |= ~ways( X, Z ); from scipy.ndimage import distance_transform_edt as edt; lb, _ = label( edt( ~full ) * STEP > .24 ); at = lambda x, z: lb[ int( ( x - LO[ 0 ] ) / STEP ), int( ( z - LO[ 1 ] ) / STEP ) ]; free = edt( lb != at( 62, 0 ) ) * STEP < .24; print( 'one can walk from the street to: square', at( -30, 8 ) == at( 62, 0 ), ' quay', at( 125, 30 ) == at( 62, 0 ), ' bridge', at( 200, 0 ) == at( 62, 0 ), ' other bank', at( 234, 20 ) == at( 62, 0 ), '; free', free.sum() * STEP ** 2, 'm2' )
wall = ~free & binary_dilation( free, iterations=5 ); top = np.where( high > .3, high, 1.95 ); top = np.where( top > 1.6, 4., np.ceil( top / .1 ) * .1 ); boxes = []; left = wall.copy()
for i in range( n[ 0 ] ):   # as few boxes as will do
	for k in np.flatnonzero( left[ i ] ):
		if not left[ i, k ]: continue
		h = top[ i, k ]; b1 = k
		while b1 + 1 < n[ 1 ] and left[ i, b1 + 1 ] and top[ i, b1 + 1 ] == h: b1 += 1
		a1 = i
		while a1 + 1 < n[ 0 ] and ( left[ a1 + 1, k:b1 + 1 ] & ( top[ a1 + 1, k:b1 + 1 ] == h ) ).all(): a1 += 1
		left[ i:a1 + 1, k:b1 + 1 ] = False; x0, x1 = LO[ 0 ] + i * STEP, LO[ 0 ] + ( a1 + 1 ) * STEP; z0, z1 = LO[ 1 ] + k * STEP, LO[ 1 ] + ( b1 + 1 ) * STEP; boxes.append( [ round( float( v ), 3 ) for v in ( ( x0 + x1 ) / 2, ( h - .6 ) / 2, ( z0 + z1 ) / 2, x1 - x0, h + .6, z1 - z0 ) ] )
def seams():  # the rails lie a finger above the stones: where a dot of the light map falls right under one it is black. There the light of its neighbours counts
	from scipy.ndimage import grey_closing; lm = j[ 'lm' ]; w, h = int( lm[ 'w' ] ), int( lm[ 'h' ] ); f = np.memmap( HERE + 'world/varen.bin', np.uint8, 'r+' ); m = np.zeros( ( h, w ), bool )
	for s in j[ 'surf' ]:
		if s[ 'mat' ] in ( 'setts', 'asphalt', 'slabs' ) and 'L' in s:
			L = get( s[ 'L' ], np.float32 ).reshape( -1, 2 ); F = get( s[ 'F' ], np.int32 ).reshape( -1, 3 )
			for T in L[ F ] * ( w, h ): a, c = np.floor( T.min( 0 ) ).astype( int ) - 1, np.ceil( T.max( 0 ) ).astype( int ) + 1; m[ max( 0, a[ 1 ] ):c[ 1 ], max( 0, a[ 0 ] ):c[ 0 ] ] = True
	A = [ np.ndarray( ( h, w, 4 ), np.float16, f, r[ 0 ] ) for r in lm[ 'c' ] ]; g = np.nan_to_num( A[ 0 ][ :, :, :3 ].astype( np.float32 ) ).mean( 2 ); bad = m & ( grey_closing( g, ( 5, 1 ) ) > g * 1.35 + 1e-5 ) | m & ( grey_closing( g, ( 1, 5 ) ) > g * 1.35 + 1e-5 )
	from scipy.ndimage import distance_transform_edt; i = distance_transform_edt( bad, return_distances=False, return_indices=True ); print( 'light map: dots under the rails', int( bad.sum() ), 'of', int( m.sum() ) )
	for a in A: a[ bad ] = a[ tuple( i[ :, bad ] ) ]
	f.flush()
if bakefix: seams(); rails()
G = np.concatenate( ground ); print( len( boxes ), 'boxes,', len( G ), 'triangles of ground' ); B = bytearray(); H = dict( boxes=boxes, ground=[ 0, 0 ], kinds={} )
def put( T ): o = len( B ); u = ( np.round( T.reshape( -1, 3 ) * 1024 ) / 1024 ).astype( np.float32 ).tobytes(); B.extend( u ); return [ o, len( u ) ]
H[ 'ground' ] = put( G ); H[ 'kinds' ] = { k: put( np.concatenate( v ) ) for k, v in solid.items() }; json.dump( H, open( HERE + 'world/varen.solid.json', 'w' ), separators=( ',', ':' ) ); squeeze( bytes( B ), HERE + 'world/varen.solid.z' ); print( round( time.time() - t0, 1 ), 's' )
def flow( free, goal, name ):  # which way to run from every place, keeping off the walls; half a metre a cell: angle 1 .. 255 ( 0: no way ), then how much room there is, in decimetres
	from scipy.ndimage import distance_transform_edt, minimum_filter; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
	k = 5; m = np.array( free.shape ) // k * k; room = distance_transform_edt( free ) * STEP; r = room[ :m[ 0 ], :m[ 1 ] ].reshape( m[ 0 ] // k, k, m[ 1 ] // k, k ).max( ( 1, 3 ) ); ok = r > .12; N = r.shape; idx = np.arange( r.size ).reshape( N ); I, J, V = [], [], []; cost = 1. + 2.2 * np.clip( 1.1 - r, 0, 1 )
	for a, b in ( ( 1, 0 ), ( 0, 1 ), ( 1, 1 ), ( 1, -1 ) ):
		A = ( slice( 0, N[ 0 ] - a ), slice( max( 0, -b ), N[ 1 ] - max( 0, b ) ) ); B = ( slice( a, N[ 0 ] ), slice( max( 0, b ), N[ 1 ] - max( 0, -b ) ) ); q = ok[ A ] & ok[ B ]
		if a and b: q &= ok[ a:, A[ 1 ] ] & ok[ :N[ 0 ] - a, B[ 1 ] ]
		I.append( idx[ A ][ q ] ); J.append( idx[ B ][ q ] ); V.append( ( ( cost[ A ] + cost[ B ] ) * .5 * np.hypot( a, b ) )[ q ] )
	x = LO[ 0 ] + ( np.arange( N[ 0 ] ) + .5 ) * k * STEP; z = LO[ 1 ] + ( np.arange( N[ 1 ] ) + .5 ) * k * STEP; X, Z = np.meshgrid( x, z, indexing='ij' ); g = idx[ ok & goal( X, Z ) ]; G_ = coo_matrix( ( np.concatenate( V ), ( np.concatenate( I ), np.concatenate( J ) ) ), ( r.size, r.size ) ); d = dijkstra( G_, directed=False, indices=g, min_only=True ).reshape( N )
	big = np.where( np.isfinite( d ), d, 1e4 ); gx, gz = np.zeros( N ), np.zeros( N )
	for a in range( -3, 4 ):
		for b in range( -3, 4 ):
			if not a and not b: continue
			q = np.roll( big, ( -a, -b ), ( 0, 1 ) ); w = np.clip( big - q, 0, 6 ) * ( q < 9e3 ) / np.hypot( a, b ) ** 2; gx += w * a; gz += w * b
	an = np.where( np.isfinite( d ) & ( np.hypot( gx, gz ) > 1e-6 ), 1 + np.round( ( np.arctan2( gx, gz ) + np.pi ) / ( 2 * np.pi ) * 253 ), 0 ).astype( np.uint8 ); open( HERE + 'world/' + name, 'wb' ).write( an.tobytes() + np.clip( r * 10, 0, 255 ).astype( np.uint8 ).tobytes() ); print( name, N, 'ways from', int( np.isfinite( d ).sum() ), 'cells, longest', round( float( d[ np.isfinite( d ) ].max() ) * .5 ), 'm' ); return dict( n=[ int( v ) for v in N ], lo=[ float( v ) for v in LO ], cell=k * STEP )
json.dump( flow( free, lambda x, z: ( x > 234 ) & ( abs( z ) < 26 ), 'varen.flow' ), open( HERE + 'world/varen.flow.json', 'w' ) )
from PIL import Image; Image.fromarray( np.where( free, 230, np.where( full, 40, 120 ) ).astype( np.uint8 ).T[ ::-1 ] ).save( sys.argv[ 1 ] if len( sys.argv ) > 1 else '/tmp/town.png' )
