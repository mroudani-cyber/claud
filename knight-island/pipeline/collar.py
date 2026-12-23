# collar.py <knight.glb in> <knight.glb out> : the leather collar the mail is sewn to. The skin of his neck ended in cut triangles over the mail; a padded, stitched band now lies on that edge, the skin ends under it and the mail is tucked into it.
import sys, os, json, struct; from headlib import *; from scipy.ndimage import gaussian_filter1d as g1
g = Glb( sys.argv[ 1 ] ); out = Out( g ); J = g.j; me = { m[ 'name' ]: m for m in J[ 'meshes' ] }; acc = lambda m, a: g.acc( m[ 'primitives' ][ 0 ][ 'attributes' ][ a ] ); assert 'collar_' not in me
n = 128; k = 20; th = np.arange( n ) / n * 2 * np.pi; ax = np.array( ( 0., 0., .02 ) ); D_ = np.stack( [ np.sin( th ), 0 * th, np.cos( th ) ], 1 ); ys = np.arange( 1.560, 1.665, .005 )
def table( nm, keep ):  # how far out it lies, by height and direction
	m = me[ nm ]; P = acc( m, 'POSITION' ); T = P[ g.acc( m[ 'primitives' ][ 0 ][ 'indices' ] ).astype( int ).reshape( -1, 3 ) ]; T = T[ ( T[ :, :, 1 ].max( 1 ) > 1.54 ) & ( T[ :, :, 1 ].min( 1 ) < 1.68 ) ]; a = T[ :, 0 ]; e1 = T[ :, 1 ] - a; e2 = T[ :, 2 ] - a; R = np.full( ( len( ys ), n ), np.nan )
	for yi, y in enumerate( ys ):
		s = ax + ( 0, y, 0 ) - a
		for i, d in enumerate( D_ ):
			h = np.cross( d, e2 ); q = ( e1 * h ).sum( 1 ); q = np.where( abs( q ) < 1e-14, 1e-14, q ); u = ( s * h ).sum( 1 ) / q; c = np.cross( s, e1 ); v = ( c * d ).sum( 1 ) / q; w = ( e2 * c ).sum( 1 ) / q; w = w[ ( u >= 0 ) & ( v >= 0 ) & ( u + v <= 1 ) & ( w > .03 ) & ( w < .125 ) ]
			if len( w ): R[ yi, i ] = keep( w )
	return R
skin = table( 'head_', min ); G = lambda a, s: g1( a, s, mode='wrap' ); line = lambda a: 1.587 + .026 * ( 1 - np.cos( a ) ) / 2; mid = line( th )  # lower at the throat than at the nape
def at( R, y ):  # radius at a height of its own for every direction; under the end of the skin it goes on as it ended
	o = np.empty( n )
	for i in range( n ): ok = ~np.isnan( R[ :, i ] ); o[ i ] = np.interp( y[ i ], ys[ ok ], R[ ok, i ] ) if ok.any() else np.nan
	b = np.isnan( o ); o[ b ] = np.interp( np.where( b )[ 0 ], np.where( ~b )[ 0 ], o[ ~b ] ); return o
hi, lo = mid + .015, mid - .013; tt = np.linspace( 0, 1, 9 ); sk = np.stack( [ G( at( skin, lo + ( hi - lo ) * t ), 4 ) for t in tt ] )
P = np.empty( ( n, k, 3 ) ); H_ = np.empty( ( n, k ) ); f = np.arange( k ) / k * 2 * np.pi; hx = np.sign( np.sin( f ) ) * abs( np.sin( f ) ) ** .75 * .5 + .5; side = np.sign( np.cos( f ) ) * abs( np.cos( f ) ) ** .55  # a flat oval stood on its edge
seam = np.exp( -( ( ( np.arange( n ) % 8 ) - 4 ) / .9 ) ** 2 )
for j in range( k ):
	t = hx[ j ]; s = np.array( [ np.interp( t, tt, sk[ :, i ] ) for i in range( n ) ] ); inn = s + .0010; ou = inn + .0085 - .0025 * t; r = ( inn + ou ) / 2 + ( ou - inn ) / 2 * side[ j ] - .0011 * seam * ( side[ j ] > 0 ) * np.sin( np.pi * t ) ** .5
	P[ :, j ] = ax + D_ * r[ :, None ] + np.stack( [ 0 * th, lo + ( hi - lo ) * t, 0 * th ], 1 ); H_[ :, j ] = t
# the ring and the profile each close on a doubled line for the picture's sake
i_ = np.arange( n + 1 ) % n; j_ = np.arange( k + 1 ) % k; V = P[ i_ ][ :, j_ ]; du = np.roll( P, -1, 0 ) - np.roll( P, 1, 0 ); dv = np.roll( P, -1, 1 ) - np.roll( P, 1, 1 ); N = np.cross( dv, du ); N /= np.linalg.norm( N, axis=2, keepdims=True ); c_ = P.mean( 1, keepdims=True ); N *= np.sign( ( N * ( P - c_ ) ).sum() ); N = N[ i_ ][ :, j_ ]
U = np.stack( [ np.repeat( np.arange( n + 1 )[ :, None ] / n * .58, k + 1, 1 ), np.repeat( np.arange( k + 1 )[ None ] / k * .075, n + 1, 0 ) ], 2 ) * 1.6; q = np.arange( ( n + 1 ) * ( k + 1 ) ).reshape( n + 1, k + 1 ); a, b, c, d = q[ :-1, :-1 ], q[ 1:, :-1 ], q[ 1:, 1: ], q[ :-1, 1: ]; F = np.concatenate( [ np.stack( x, -1 ).reshape( -1, 3 ) for x in ( ( a, b, c ), ( a, c, d ) ) ] ); V, N, U = V.reshape( -1, 3 ), N.reshape( -1, 3 ), U.reshape( -1, 2 )
if ( np.cross( V[ F[ :, 1 ] ] - V[ F[ :, 0 ] ], V[ F[ :, 2 ] ] - V[ F[ :, 0 ] ] ) * N[ F[ :, 0 ] ] ).sum() < 0: F = F[ :, ::-1 ]
jn = len( J[ 'skins' ][ 0 ][ 'joints' ] )
def weights( nm, V ):
	m = me[ nm ]; Q = acc( m, 'POSITION' ); full = dense( m, len( Q ) ); near = np.hypot( Q[ :, 0 ], Q[ :, 2 ] - .02 ) < .125; near &= ( Q[ :, 1 ] > 1.53 ) & ( Q[ :, 1 ] < 1.70 ); Q, full = Q[ near ], full[ near ]; e, z = cKDTree( Q ).query( V, k=40 ); w = 1 / ( e + .006 ) ** 2; return ( full[ z ] * ( w / w.sum( 1, keepdims=True ) )[ ..., None ] ).sum( 1 )
def dense( m, c ): jo = acc( m, 'JOINTS_0' ).astype( int ); we = acc( m, 'WEIGHTS_0' ); full = np.zeros( ( c, jn ) ); [ np.add.at( full, ( np.arange( c ), jo[ :, z ] ), we[ :, z ] ) for z in range( 4 ) ]; return full
def four( W ): o = np.argsort( -W, 1 )[ :, :4 ]; w = np.take_along_axis( W, o, 1 ); return o, w / w.sum( 1, keepdims=True )
W = weights( 'head_', V ); o, w = four( W ); names = [ J[ 'nodes' ][ z ][ 'name' ] for z in J[ 'skins' ][ 0 ][ 'joints' ] ]; s = W.mean( 0 ); print( 'goes with', { names[ z ]: round( float( s[ z ] ), 2 ) for z in np.argsort( -s )[ :5 ] } )
# the mail goes in under the collar: what stood above it comes down into it
m = me[ 'mail_' ]; Q = acc( m, 'POSITION' ).copy(); dx = Q - ax; an = np.arctan2( dx[ :, 0 ], dx[ :, 2 ] ) % ( 2 * np.pi ); rr = np.hypot( dx[ :, 0 ], dx[ :, 2 ] ); yc = line( an ); ro = np.interp( an, np.r_[ th, 2 * np.pi ], np.r_[ sk[ 4 ], sk[ 4 ][ 0 ] ] ) + .004; sm = lambda a, b, x: ( lambda t: t * t * ( 3 - 2 * t ) )( np.clip( ( x - a ) / ( b - a ), 0, 1 ) )
t = sm( yc - .040, yc - .004, Q[ :, 1 ] ) * sm( .135, .118, rr ); r2 = rr + ( ro - rr ) * t; y2 = np.where( t > 0, Q[ :, 1 ] + ( np.minimum( Q[ :, 1 ], yc ) - Q[ :, 1 ] ) * t, Q[ :, 1 ] ); T = Q.copy(); T[ :, 0 ] = np.sin( an ) * r2; T[ :, 2 ] = np.cos( an ) * r2 + ax[ 2 ]; T[ :, 1 ] = y2; full = dense( m, len( Q ) ); full = full * ( 1 - t[ :, None ] ) + weights( 'head_', T ) * t[ :, None ]; mo, mw = four( full ); print( 'mail tucked in', int( ( t > .02 ).sum() ), 'points, most mm', round( float( np.linalg.norm( T - Q, axis=1 ).max() * 1000 ), 1 ) )
new = out.mesh( 'mail_', m[ 'primitives' ][ 0 ][ 'material' ], T, acc( m, 'NORMAL' ), acc( m, 'TEXCOORD_0' ), g.acc( m[ 'primitives' ][ 0 ][ 'indices' ] ).astype( int ).reshape( -1, 3 ), mo, mw, acc( m, 'COLOR_0' ) ); J[ 'meshes' ][ J[ 'meshes' ].index( m ) ] = new
# skin below the middle of the band is not there any more
m = me[ 'head_' ]; Q = acc( m, 'POSITION' ); dx = Q - ax; gone = Q[ :, 1 ] < line( np.arctan2( dx[ :, 0 ], dx[ :, 2 ] ) ) - .003; hf = g.acc( m[ 'primitives' ][ 0 ][ 'indices' ] ).astype( int ).reshape( -1, 3 ); cut = gone[ hf ].all( 1 ); hf[ cut ] = 0; print( 'skin under it gone', int( cut.sum() ), 'triangles' )
lc = acc( me[ 'leather_' ], 'COLOR_0' ); C = np.tile( np.median( lc, 0 ), ( len( V ), 1 ) ); J[ 'meshes' ].append( out.mesh( 'collar_', me[ 'leather_' ][ 'primitives' ][ 0 ][ 'material' ], V, N, U, F, o, w, C ) ); mn = next( x for x in J[ 'nodes' ] if x[ 'name' ] == 'mail_' ); mi = J[ 'nodes' ].index( mn )
x = { a_: b_ for a_, b_ in mn.items() if a_ != 'children' }; x.update( name='collar_', mesh=len( J[ 'meshes' ] ) - 1 ); J[ 'nodes' ].append( x ); par = [ p for p in J[ 'nodes' ] if mi in p.get( 'children', [] ) ]
( par[ 0 ][ 'children' ] if par else J[ 'scenes' ][ 0 ][ 'nodes' ] ).append( len( J[ 'nodes' ] ) - 1 ); out.save( sys.argv[ 2 ] ); print( len( V ), 'points', os.path.getsize( sys.argv[ 2 ] ) // 1024, 'KB' )
f = bytearray( open( sys.argv[ 2 ], 'rb' ).read() ); ln = struct.unpack_from( '<I', f, 12 )[ 0 ]; j = json.loads( f[ 20: 20 + ln ] ); a = j[ 'accessors' ][ next( m for m in j[ 'meshes' ] if m[ 'name' ] == 'head_' )[ 'primitives' ][ 0 ][ 'indices' ] ]; v = j[ 'bufferViews' ][ a[ 'bufferView' ] ]; b = hf.ravel().astype( { 5125: '<u4', 5123: '<u2' }[ a[ 'componentType' ] ] ).tobytes(); q = 28 + ln + v.get( 'byteOffset', 0 ) + a.get( 'byteOffset', 0 ); f[ q: q + len( b ) ] = b; open( sys.argv[ 2 ], 'wb' ).write( f )
