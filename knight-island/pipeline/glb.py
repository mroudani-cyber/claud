# Reads a .glb: accessors as arrays, node places, all points where they stand.
import json, struct, numpy as np
CT = { 5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4' }; NC = { 'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16 }
class Glb:
	def __init__( s, p ): f = open( p, 'rb' ).read(); n = struct.unpack( '<I', f[ 12:16 ] )[ 0 ]; s.j = json.loads( f[ 20:20 + n ] ); s.b = f[ 28 + n: ]
	def acc( s, i ):
		a = s.j[ 'accessors' ][ i ]; v = s.j[ 'bufferViews' ][ a[ 'bufferView' ] ]; t = np.dtype( CT[ a[ 'componentType' ] ] ); c = NC[ a[ 'type' ] ]; st = v.get( 'byteStride', t.itemsize * c )
		r = np.lib.stride_tricks.as_strided( np.frombuffer( s.b, t, offset=v.get( 'byteOffset', 0 ) + a.get( 'byteOffset', 0 ), count=( st * ( a[ 'count' ] - 1 ) ) // t.itemsize + c ), ( a[ 'count' ], c ), ( st, t.itemsize ) ).astype( np.float64 ); return r / np.iinfo( t ).max if a.get( 'normalized' ) else r
	def mats( s ):
		N = s.j[ 'nodes' ]; M = {}; par = { c: i for i, n in enumerate( N ) for c in n.get( 'children', [] ) }
		def loc( n ):
			if 'matrix' in n: return np.array( n[ 'matrix' ] ).reshape( 4, 4 ).T
			x, y, z, w = n.get( 'rotation', [ 0, 0, 0, 1 ] ); m = np.eye( 4 ); m[ :3, :3 ] = np.array( [ [ 1 - 2 * ( y * y + z * z ), 2 * ( x * y - z * w ), 2 * ( x * z + y * w ) ], [ 2 * ( x * y + z * w ), 1 - 2 * ( x * x + z * z ), 2 * ( y * z - x * w ) ], [ 2 * ( x * z - y * w ), 2 * ( y * z + x * w ), 1 - 2 * ( x * x + y * y ) ] ] ) * np.array( n.get( 'scale', [ 1, 1, 1 ] ) ); m[ :3, 3 ] = n.get( 'translation', [ 0, 0, 0 ] ); return m
		def g( i ):
			if i not in M: M[ i ] = ( g( par[ i ] ) if i in par else np.eye( 4 ) ) @ loc( N[ i ] )
			return M[ i ]
		return [ g( i ) for i in range( len( N ) ) ]
	def world( s ):
		M = s.mats(); return np.vstack( [ s.acc( q[ 'attributes' ][ 'POSITION' ] ) @ M[ i ][ :3, :3 ].T + M[ i ][ :3, 3 ] for i, n in enumerate( s.j[ 'nodes' ] ) if 'mesh' in n for q in s.j[ 'meshes' ][ n[ 'mesh' ] ][ 'primitives' ] ] )
