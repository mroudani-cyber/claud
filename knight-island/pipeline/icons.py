# White side silhouettes of the real weapon models, for the HUD.
import json, struct, sys, numpy as np
from PIL import Image, ImageDraw
G = sys.argv[ 1 ]
def tris( f ):
	b = open( f, 'rb' ).read(); n = struct.unpack( '<I', b[ 12:16 ] )[ 0 ]; j = json.loads( b[ 20:20 + n ] ); B = b[ 28 + n: ]; out = []
	def acc( i ):
		a = j[ 'accessors' ][ i ]; v = j[ 'bufferViews' ][ a[ 'bufferView' ] ]; T = { 5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1' }[ a[ 'componentType' ] ]; c = { 'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4 }[ a[ 'type' ] ]; o = v.get( 'byteOffset', 0 ) + a.get( 'byteOffset', 0 ); st = v.get( 'byteStride', 0 ); w = np.dtype( T ).itemsize * c
		if st and st != w: return np.stack( [ np.frombuffer( B, T, c, o + k * st ) for k in range( a[ 'count' ] ) ] )
		return np.frombuffer( B, T, a[ 'count' ] * c, o ).reshape( -1, c )
	def mat( q ):
		if 'matrix' in q: return np.array( q[ 'matrix' ] ).reshape( 4, 4 ).T
		M = np.eye( 4 ); x, y, z, w = q.get( 'rotation', [ 0, 0, 0, 1 ] ); R = np.array( [ [ 1 - 2 * ( y * y + z * z ), 2 * ( x * y - z * w ), 2 * ( x * z + y * w ) ], [ 2 * ( x * y + z * w ), 1 - 2 * ( x * x + z * z ), 2 * ( y * z - x * w ) ], [ 2 * ( x * z - y * w ), 2 * ( y * z + x * w ), 1 - 2 * ( x * x + y * y ) ] ] ); M[ :3, :3 ] = R * np.array( q.get( 'scale', [ 1, 1, 1 ] ) ); M[ :3, 3 ] = q.get( 'translation', [ 0, 0, 0 ] ); return M
	def walk( i, P ):
		q = j[ 'nodes' ][ i ]; M = P @ mat( q )
		if 'mesh' in q:
			for p in j[ 'meshes' ][ q[ 'mesh' ] ][ 'primitives' ]:
				v = acc( p[ 'attributes' ][ 'POSITION' ] ); v = v @ M[ :3, :3 ].T + M[ :3, 3 ]; out.append( v[ acc( p[ 'indices' ] ).ravel().astype( int ) ].reshape( -1, 3, 3 ) )
		for c in q.get( 'children', [] ): walk( c, M )
	for r in j[ 'scenes' ][ 0 ][ 'nodes' ]: walk( r, np.eye( 4 ) )
	return np.concatenate( out )
for n, ( u, v, rot ) in dict( sword=( 2, 0, 38 ), shotgun=( 2, 1, 12 ), revolver=( 2, 1, 0 ), axe=( 1, 2, 0 ), torch=( 0, 1, -25 ), dagger=( 2, 0, 40 ), shield=( 0, 1, 0 ) ).items():
	t = tris( f'{G}/chars/arm_{n}.glb' ); p = t[ :, :, [ u, v ] ] * 1.; a = np.radians( rot + ( 90 if n == 'axe' else 0 ) ); p = p @ np.array( [ [ np.cos( a ), np.sin( a ) ], [ -np.sin( a ), np.cos( a ) ] ] ); lo = p.min( ( 0, 1 ) ); hi = p.max( ( 0, 1 ) ); S = 1024; k = S * .92 / ( hi - lo ).max(); q = ( p - ( lo + hi ) / 2 ) * k + S / 2; q[ :, :, 1 ] = S - q[ :, :, 1 ]
	im = Image.new( 'L', ( S, S ), 0 ); d = ImageDraw.Draw( im )
	for x in q: d.polygon( [ tuple( w ) for w in x ], fill=255 )
	im = im.resize( ( 192, 192 ), Image.LANCZOS ); o = Image.new( 'RGBA', ( 192, 192 ), ( 255, 255, 255, 0 ) ); o.putalpha( im ); o.save( f'{G}/ui/{n}.png' )

# the helmet from the front, with its slits and ridges, from the light on each face
b = open( f'{G}/chars/knight.glb', 'rb' ).read(); n = struct.unpack( '<I', b[ 12:16 ] )[ 0 ]; j = json.loads( b[ 20:20 + n ] ); B = b[ 28 + n: ]; m = [ m for m in j[ 'meshes' ] if m[ 'name' ] == 'helm_' ][ 0 ][ 'primitives' ][ 0 ]
def acc( i ):
	a = j[ 'accessors' ][ i ]; v = j[ 'bufferViews' ][ a[ 'bufferView' ] ]; T = { 5126: 'f4', 5123: 'u2', 5125: 'u4' }[ a[ 'componentType' ] ]; c = { 'SCALAR': 1, 'VEC3': 3 }[ a[ 'type' ] ]; return np.frombuffer( B, T, a[ 'count' ] * c, v.get( 'byteOffset', 0 ) + a.get( 'byteOffset', 0 ) ).reshape( -1, c )
t = acc( m[ 'attributes' ][ 'POSITION' ] )[ acc( m[ 'indices' ] ).ravel().astype( int ) ].reshape( -1, 3, 3 ).astype( float ); a = np.radians( 38 ); R = np.array( [ [ np.cos( a ), 0, -np.sin( a ) ], [ 0, 1, 0 ], [ np.sin( a ), 0, np.cos( a ) ] ] ); t = ( t - [ 0, 1.73, .07 ] ) @ R.T
N = np.cross( t[ :, 1 ] - t[ :, 0 ], t[ :, 2 ] - t[ :, 0 ] ); N /= np.linalg.norm( N, axis=1, keepdims=True ) + 1e-9; o = np.argsort( t[ :, :, 2 ].mean( 1 ) ); S = 1536; im = Image.new( 'L', ( S, S ), 0 ); d = ImageDraw.Draw( im )
for k in o:
	if N[ k, 2 ] < .02: continue
	d.polygon( [ ( S / 2 + x * S / .48, S / 2 - y * S / .48 ) for x, y, _ in t[ k ] ], fill=int( 255 * np.clip( .22 + .85 * max( N[ k ] @ np.array( [ .30, .45, .84 ] ), 0 ) ** 1.6, 0, 1 ) ) )
im = im.resize( ( 192, 192 ), Image.LANCZOS ); o = Image.new( 'RGBA', ( 192, 192 ), ( 255, 255, 255, 0 ) ); o.putalpha( im ); o.save( f'{G}/ui/helm.png' )
