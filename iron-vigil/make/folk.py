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
		F = np.concatenate( F ); X = np.concatenate( [ q[ 'clips' ][ next( iter( q[ 'clips' ] ) ) ][ 'fr' ][ p[ 'name' ] ][ 0 ][ 0 ] for p in ps ] ); al = np.concatenate( [ p[ 'lag' ] if p.get( 'lag' ) is not None and p[ 'lag' ].max() > 0 else np.ones( len( p[ 'uv' ] ) ) for p in ps ] ); col = np.concatenate( [ np.sqrt( np.clip( C, 0, 1 ) ), al[ :, None ] ], 1 ).astype( f4 ); js[ 'parts' ].append( dict( mat=mat, dye=dy, n=k, P=put( X.astype( f4 ) ), U=put( uv.astype( f4 ) ), C=put( col ), F=put( F[ :, [ 0, 2, 1 ] ].astype( np.int32 ) ), I=put( np.stack( [ np.arange( v, v + k ), np.zeros( k ) ], 1 ).astype( f4 ) ) ) ); v += k
	tx = next( p[ 'tex' ] for p in q[ 'parts' ] if 'tex' in p ); js[ 'face' ] = dict( n=len( tx ), d=put( ( np.dstack( [ srgb( tx[ :, :, :3 ] ), tx[ :, :, 3 ] ] ) * 255 + .5 ).astype( np.uint8 ) ) ); js[ 'count' ] = v
	for c, k in q[ 'clips' ].items():
		X = np.concatenate( [ k[ 'fr' ][ o ][ 0 ] for o in order ], 1 ); Y = np.concatenate( [ k[ 'fr' ][ o ][ 1 ] for o in order ], 1 ); T = len( X ); h = -( -T * v // 4096 ); a = np.zeros( ( h * 4096, 4 ), np.float16 ); a[ :T * v, :3 ] = X.reshape( -1, 3 ); a[ :T * v, 3 ] = 1; b = np.zeros( ( h * 4096, 4 ), np.uint8 ); b[ :T * v, :3 ] = np.clip( Y.reshape( -1, 3 ) * 127.5 + 127.5 + .5, 0, 255 ); b[ :T * v, 3 ] = 255; js[ 'clips' ][ c ] = dict( T=T, h=h, fps=k[ 'fps' ], v=k[ 'v' ], loop=k[ 'loop' ], lo=X.min( ( 0, 1 ) ).tolist(), hi=X.max( ( 0, 1 ) ).tolist(), p=put( a ), n=put( b ) )
	open( f'{ G_ }/{ n }.bin', 'wb' ).write( B ); json.dump( js, open( f'{ G_ }/{ n }.json', 'w' ) ); print( n, v, 'points', len( B ) // 1000000, 'MB' )
if __name__ == '__main__':
	if sys.argv[ 1 ] == 'strands': im, al = strands(); a = np.dstack( [ im, im, im, al ] ); np.clip( a * 255, 0, 255 ).astype( np.uint8 ).tofile( G_ + '/strands.bin' )
	else: export( sys.argv[ 1 ], sys.argv[ 2 ].split( ',' ) if len( sys.argv ) > 2 else None )
