# mail_edge.py <knight.glb> : the open edges of the mail at his neck were left as saw teeth when the mesh was cut; every edge there becomes one smooth line. Positions only, in place.
import json, struct, sys, collections, numpy as np
D = bytearray( open( sys.argv[ 1 ], 'rb' ).read() ); n = struct.unpack_from( '<I', D, 12 )[ 0 ]; j = json.loads( D[ 20: 20 + n ] ); base = 20 + n + 8
def acc( i ):
	a = j[ 'accessors' ][ i ]; v = j[ 'bufferViews' ][ a[ 'bufferView' ] ]; T = { 5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1' }[ a[ 'componentType' ] ]; k = { 'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4 }[ a[ 'type' ] ]
	return np.frombuffer( D, T, a[ 'count' ] * k, base + v.get( 'byteOffset', 0 ) + a.get( 'byteOffset', 0 ) ).reshape( -1, k )
p = [ m for m in j[ 'meshes' ] if m[ 'name' ] == 'mail_' ][ 0 ][ 'primitives' ][ 0 ]; P = acc( p[ 'attributes' ][ 'POSITION' ] ); I = acc( p[ 'indices' ] ).reshape( -1, 3 )
k = np.unique( np.rint( P * 20000 ).astype( int ), axis=0, return_inverse=True )[ 1 ].ravel(); c = collections.Counter( tuple( sorted( ( t[ e ], t[ ( e + 1 ) % 3 ] ) ) ) for t in k[ I ] for e in range( 3 ) ); at = {}; [ at.setdefault( q, P[ i ].astype( float ) ) for i, q in enumerate( k ) ]
adj = collections.defaultdict( list ); [ ( adj[ a ].append( b ), adj[ b ].append( a ) ) for ( a, b ), m in c.items() if m == 1 and a != b ]; seen = set(); move = {}
for s in adj:
	if s in seen: continue
	r = [ s ]; seen.add( s )
	while True:
		q = [ x for x in adj[ r[ -1 ] ] if x not in seen ]
		if not q: break
		r.append( q[ 0 ] ); seen.add( q[ 0 ] )
	Q = np.array( [ at[ x ] for x in r ] )
	if Q[ :, 1 ].min() < 1.54 or len( r ) < 20: continue
	L = np.linalg.norm( np.roll( Q, -1, 0 ) - Q, axis=1 ); turn = np.abs( np.diff( np.sign( np.diff( Q[ :, 1 ] ) ) ) ).sum() / 2; Z = Q.copy()
	for _ in range( 60 ): Z = Z * .5 + ( np.roll( Z, 1, 0 ) + np.roll( Z, -1, 0 ) ) * .25
	Z *= 1; mid = Q.mean( 0 ); sc = np.linalg.norm( ( Q - mid )[ :, [ 0, 2 ] ], axis=1 ).mean() / np.linalg.norm( ( Z - mid )[ :, [ 0, 2 ] ], axis=1 ).mean(); Z[ :, [ 0, 2 ] ] = mid[ [ 0, 2 ] ] + ( Z - mid )[ :, [ 0, 2 ] ] * sc
	print( len( r ), 'teeth', int( turn ), 'length', round( L.sum(), 3 ), 'y', Q[ :, 1 ].min().round( 3 ), Q[ :, 1 ].max().round( 3 ), 'moves', np.linalg.norm( Z - Q, axis=1 ).max().round( 4 ) )
	for x, z in zip( r, Z ): move[ x ] = z
a = j[ 'accessors' ][ p[ 'attributes' ][ 'POSITION' ] ]; v = j[ 'bufferViews' ][ a[ 'bufferView' ] ]; o = base + v.get( 'byteOffset', 0 ) + a.get( 'byteOffset', 0 )
if len( sys.argv ) > 2:
	for i, q in enumerate( k ):
		if q in move: struct.pack_into( '<3f', D, o + i * 12, *move[ q ] )
	open( sys.argv[ 1 ], 'wb' ).write( D )
