# Bark at its own scale on scanned stems: restem.py <glb> <material> <new material> [metres of bark in one picture]. Only the texture coordinates change.
# Every stem is measured (axis, thickness), then wrapped half a turn forth and half a turn back: no seam, no stretching.
import sys, json, struct, numpy as np
f, old, new = sys.argv[ 1:4 ]; size = float( sys.argv[ 4 ] ) if len( sys.argv ) > 4 else .42
b = bytearray( open( f, 'rb' ).read() ); n = struct.unpack( '<I', b[ 12:16 ] )[ 0 ]; j = json.loads( b[ 20:20 + n ] ); B = b[ 28 + n: ]; T = { 5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4' }
def at( i ): a = j[ 'accessors' ][ i ]; v = j[ 'bufferViews' ][ a[ 'bufferView' ] ]; c = { 'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4 }[ a[ 'type' ] ]; assert 'byteStride' not in v or v[ 'byteStride' ] == c * np.dtype( T[ a[ 'componentType' ] ] ).itemsize; return np.frombuffer( B, T[ a[ 'componentType' ] ], c * a[ 'count' ], v.get( 'byteOffset', 0 ) + a.get( 'byteOffset', 0 ) ).reshape( -1, c )
for m in j[ 'meshes' ]:
	for p in m[ 'primitives' ]:
		if not j[ 'materials' ][ p[ 'material' ] ][ 'name' ].startswith( old ): continue
		P = at( p[ 'attributes' ][ 'POSITION' ] ).astype( float ); U = at( p[ 'attributes' ][ 'TEXCOORD_0' ] ); I = at( p[ 'indices' ] ).astype( int ).reshape( -1, 3 ); _, w = np.unique( np.round( P, 5 ), axis=0, return_inverse=True ); w = w.ravel(); l = np.arange( w.max() + 1 ); E = np.vstack( ( w[ I[ :, :2 ] ], w[ I[ :, 1: ] ] ) )
		while True:
			k = l.copy(); q = np.minimum( l[ E[ :, 0 ] ], l[ E[ :, 1 ] ] ); np.minimum.at( k, E[ :, 0 ], q ); np.minimum.at( k, E[ :, 1 ], q ); k = k[ k ]
			if ( k == l ).all(): break
			l = k
		part = l[ w ]; stems = np.unique( part )
		for s in stems:
			i = np.where( part == s )[ 0 ]; Q = P[ i ]; c = Q.mean( 0 ); a = np.linalg.svd( Q - c, full_matrices=False )[ 2 ]; x = ( Q - c ) @ a[ 0 ]; L = np.ptp( x ); nb = max( 2, int( L / .05 ) ); g = np.linspace( x.min(), x.max(), nb ); C = []
			for t in g: h = np.exp( -( ( x - t ) / max( L / nb * 1.3, .008 ) ) ** 2 ) + 1e-9; C.append( ( Q * h[ :, None ] ).sum( 0 ) / h.sum() )
			C = np.array( C ); o = np.stack( [ np.interp( x, g, C[ :, k ] ) for k in range( 3 ) ], 1 ); d = Q - o; y = d @ a[ 1 ]; z = d @ a[ 2 ]; r = np.hypot( y, z ); R = max( float( np.median( r ) ), .0015 ); pic = min( size, max( R * 2 * np.pi * 2.4, .10 ) ); U[ i, 0 ] = np.abs( np.arctan2( z, y ) ) * R / pic; U[ i, 1 ] = x / pic + ( s % 17 ) * .37
		print( m[ 'name' ], len( stems ), 'stems', len( I ), 'triangles' )
for m in j[ 'materials' ]:
	if m[ 'name' ].startswith( old ): m[ 'name' ] = new
for a in { p[ 'attributes' ][ 'TEXCOORD_0' ] for m in j[ 'meshes' ] for p in m[ 'primitives' ] }: j[ 'accessors' ][ a ].pop( 'min', None ); j[ 'accessors' ][ a ].pop( 'max', None )
J = json.dumps( j ).encode(); J += b' ' * ( -len( J ) % 4 ); open( f, 'wb' ).write( struct.pack( '<4sII', b'glTF', 2, 28 + len( J ) + len( B ) ) + struct.pack( '<I4s', len( J ), b'JSON' ) + J + struct.pack( '<I4s', len( B ), b'BIN\0' ) + bytes( B ) )
