# folk.py <name> [clips] : a person with all movements, for the engine -> game/folk/<name>.json .bin
from people import *
G_ = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '..', 'game', 'folk' ); os.makedirs( G_, exist_ok=True )
MAT = dict( skin='face', eyes='eye', hair='hair' ); DYE = dict( top=1, legs=2, scarf=3, hat=4, pack=5, strap=5, fly=1, pocket=1, flap=1, pouch=1 )
def srgb( c ): c = np.clip( c, 0, 1 ); return np.where( c <= .0031308, c * 12.92, 1.055 * c ** ( 1 / 2.4 ) - .055 )
def export( n, clips_=None ):
	q = person( CAST[ n ], only=clips_ ); B = bytearray(); js = dict( name=n, parts=[], clips={} )
	def put( a ):
		while len( B ) % 16: B.append( 0 )
		o = len( B ); b = a.tobytes(); B.extend( b ); return [ o, len( b ) ]
	v = 0; groups = {}  # parts with the same stuff and dye become one surface
	for p in q[ 'parts' ]: dy = next( ( d for k, d in DYE.items() if p[ 'name' ].startswith( k ) ), 0 ); groups.setdefault( ( p[ 'mat' ], dy ), [] ).append( p )
	order = []
	for ( mat, dy ), ps in groups.items():
		uv = np.concatenate( [ p[ 'uv' ] for p in ps ] ); C = np.concatenate( [ np.broadcast_to( p[ 'C' ], ( len( p[ 'uv' ] ), 3 ) ) for p in ps ] ); F = []; k = 0
		for p in ps: F.append( p[ 'F' ] + k ); k += len( p[ 'uv' ] ); order.append( p[ 'name' ] )
		F = np.concatenate( F ); X = np.concatenate( [ q[ 'clips' ][ next( iter( q[ 'clips' ] ) ) ][ 'fr' ][ p[ 'name' ] ][ 0 ][ 0 ] for p in ps ] ); al = np.concatenate( [ p[ 'cov' ] if 'cov' in p else p[ 'lag' ] if p.get( 'lag' ) is not None and p[ 'lag' ].max() > 0 else np.ones( len( p[ 'uv' ] ) ) for p in ps ] ); col = np.concatenate( [ np.sqrt( np.clip( C, 0, 1 ) ), al[ :, None ] ], 1 ).astype( f4 ); js[ 'parts' ].append( dict( mat=mat, dye=dy, n=k, P=put( X.astype( f4 ) ), U=put( uv.astype( f4 ) ), C=put( col ), F=put( F[ :, [ 0, 2, 1 ] ].astype( np.int32 ) ), I=put( np.stack( [ np.arange( v, v + k ), np.zeros( k ) ], 1 ).astype( f4 ) ) ) ); v += k
	tx = next( p[ 'tex' ] for p in q[ 'parts' ] if 'tex' in p ); js[ 'face' ] = dict( n=len( tx ), d=put( ( np.dstack( [ srgb( tx[ :, :, :3 ] ), tx[ :, :, 3 ] ] ) * 255 + .5 ).astype( np.uint8 ) ) ); js[ 'count' ] = v
	for c, k in q[ 'clips' ].items():
		X = np.concatenate( [ k[ 'fr' ][ o ][ 0 ] for o in order ], 1 ); Y = np.concatenate( [ k[ 'fr' ][ o ][ 1 ] for o in order ], 1 ); T = len( X ); h = -( -T * v // 4096 ); a = np.zeros( ( h * 4096, 4 ), np.float16 ); a[ :T * v, :3 ] = X.reshape( -1, 3 ); a[ :T * v, 3 ] = 1; b = np.zeros( ( h * 4096, 4 ), np.uint8 ); b[ :T * v, :3 ] = np.clip( Y.reshape( -1, 3 ) * 127.5 + 127.5 + .5, 0, 255 ); b[ :T * v, 3 ] = 255; js[ 'clips' ][ c ] = dict( T=T, h=h, fps=k[ 'fps' ], v=k[ 'v' ], loop=k[ 'loop' ], lo=X.min( ( 0, 1 ) ).tolist(), hi=X.max( ( 0, 1 ) ).tolist(), p=put( a ), n=put( b ) )
	open( f'{ G_ }/{ n }.bin', 'wb' ).write( B ); json.dump( js, open( f'{ G_ }/{ n }.json', 'w' ) ); print( n, v, 'points', len( B ) // 1000000, 'MB' )
def far( n, keep=.10 ):  # the same person for a distance: fewer triangles between chosen points, the movements stay the same sheets
	import fast_simplification as fs; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; J = f'{ G_ }/{ n }.json'; js = json.load( open( J ) ); js.pop( 'far', None ); size = js.get( 'near', os.path.getsize( f'{ G_ }/{ n }.bin' ) ); js[ 'near' ] = size; f = open( f'{ G_ }/{ n }.bin', 'r+b' ); f.truncate( size ); f.seek( size ); out = []; tot = [ 0, 0 ]
	def get( r, t, c ): f.seek( r[ 0 ] ); return np.frombuffer( f.read( r[ 1 ] ), t ).reshape( -1, c )
	def put( a ): f.seek( 0, 2 ); f.write( b'\0' * ( -f.tell() % 16 ) ); o = f.tell(); b = np.ascontiguousarray( a ).tobytes(); f.write( b ); return [ o, len( b ) ]
	for p in js[ 'parts' ]:
		P, U, C, F, I = get( p[ 'P' ], f4, 3 ), get( p[ 'U' ], f4, 2 ), get( p[ 'C' ], f4, 4 ), get( p[ 'F' ], np.int32, 3 ), get( p[ 'I' ], f4, 2 ); tot[ 0 ] += len( F )
		if p[ 'mat' ] in ( 'eye', 'phonescreen' ) or len( F ) < 90 or np.ptp( P, 0 ).max() < .02: G = F
		elif p[ 'mat' ] == 'hair': big = np.ptp( U, 0 ).max() > 3; k, l = connected_components( coo_matrix( ( np.ones( len( F ) * 3 ), ( F.ravel(), np.roll( F, 1, 1 ).ravel() ) ), shape=( len( P ), ) * 2 ), False ); on = np.random.default_rng( 1 ).random( k ) < .34; on |= np.bincount( l, minlength=k ) > 60; G = F[ on[ l[ F[ :, 0 ] ] ] ]
		else:
			key, inv = np.unique( np.round( P * 5e3 ).astype( np.int64 ), axis=0, return_inverse=True ); W = np.zeros( ( len( key ), 3 ) ); W[ inv.ravel() ] = P; q = inv.ravel()[ F ]; q = q[ ( q[ :, 0 ] != q[ :, 1 ] ) & ( q[ :, 1 ] != q[ :, 2 ] ) & ( q[ :, 0 ] != q[ :, 2 ] ) ]; r = min( .985, 1 - max( keep, 60 / max( len( q ), 1 ) ) ) if len( q ) > 80 else 0; V, H = fs.simplify( W.astype( f4 ), q.astype( np.int32 ), r ) if r > 0 else ( W, q ); C3 = P[ F ].mean( 1 ); t = cKDTree( P ); _, m = t.query( V ); G = m[ H ]; G = G[ ( G[ :, 0 ] != G[ :, 1 ] ) & ( G[ :, 1 ] != G[ :, 2 ] ) & ( G[ :, 0 ] != G[ :, 2 ] ) ]
			if len( G ) < 8: G = F
			# at a seam take the copy whose sheet place fits its neighbours
			d, near = t.query( P[ G.ravel() ], k=min( 4, len( P ) ) ); near = near.reshape( len( G ), 3, -1 ); d = d.reshape( near.shape ); mid = np.median( U[ G ], 1 )[ :, None, None ]; e = np.abs( U[ near ] - mid ).sum( -1 ) + ( d > 2e-4 ) * 1e3; G = np.take_along_axis( near, e.argmin( -1 )[ ..., None ], -1 )[ ..., 0 ]
		u, i = np.unique( G, return_inverse=True ); G = i.reshape( -1, 3 ).astype( np.int32 ); tot[ 1 ] += len( G ); out.append( dict( mat=p[ 'mat' ], dye=p[ 'dye' ], n=len( u ), P=put( P[ u ] ), U=put( U[ u ] ), C=put( C[ u ] ), F=put( G ), I=put( I[ u ] ) ) )
	js[ 'far' ] = out; f.close(); json.dump( js, open( J, 'w' ) ); print( n, 'far', tot )
if __name__ == '__main__':
	if sys.argv[ 1 ] == 'far': [ far( n ) for n in sys.argv[ 2: ] ]; sys.exit()
	if sys.argv[ 1 ] == 'strands': im, al = sheet(); a = np.dstack( [ im, im, im, al ] ); np.clip( a * 255, 0, 255 ).astype( np.uint8 ).tofile( G_ + '/strands.bin' )
	else: export( sys.argv[ 1 ], sys.argv[ 2 ].split( ',' ) if len( sys.argv ) > 2 else None )
