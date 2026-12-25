# folk.py <name> [clips] : a person with all movements, for the engine -> game/folk/<name>.json .bin
from people import *
G_ = os.environ.get( 'FOLK' ) or os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '..', 'game', 'folk' ); os.makedirs( G_, exist_ok=True )
MAT = dict( skin='face', eyes='eye', hair='hair' ); DYE = dict( top=1, legs=2, scarf=3, hat=4, pack=5, strap=5, fly=1, pocket=1, flap=1, pouch=1, seam=1 )
def srgb( c ): c = np.clip( c, 0, 1 ); return np.where( c <= .0031308, c * 12.92, 1.055 * c ** ( 1 / 2.4 ) - .055 )
def export( n, clips_=None ):
	bust = n.endswith( '_head' ); q = person( dict( CAST[ n[ :-5 ] ], bust=1 ) if bust else CAST[ n ], only=clips_ ); B = bytearray(); js = dict( name=n, parts=[], clips={} )
	def put( a ):
		while len( B ) % 16: B.append( 0 )
		o = len( B ); b = a.tobytes(); B.extend( b ); return [ o, len( b ) ]
	v = 0; groups = {}  # parts with the same stuff and dye become one surface
	for p in q[ 'parts' ]: dy = next( ( d for k, d in DYE.items() if p[ 'name' ].startswith( k ) ), 0 ); groups.setdefault( ( p[ 'mat' ], dy, p.get( 'rig', 0 ) ), [] ).append( p )
	order = []
	for ( mat, dy, rig ), ps in sorted( groups.items(), key=lambda g: g[ 0 ][ 2 ] ):
		if rig:  # carried by the head: at rest, with its shares of head and neck and how far it swings
			F = []; k = 0
			for p in ps: F.append( p[ 'F' ] + k ); k += len( p[ 'P' ] )
			W = np.concatenate( [ p[ 'W' ] / p[ 'W' ].sum( 1, keepdims=True ) for p in ps ] ); bn = q[ 'bones' ]; h, nk = W[ :, bn.index( 'head' ) ], W[ :, bn.index( 'neck' ) ]; I = np.stack( [ np.round( h * 1000 ) + np.clip( nk, 0, .999 ), np.concatenate( [ p[ 'lag' ] for p in ps ] ) ], 1 ).astype( f4 ); C = np.concatenate( [ np.sqrt( np.clip( np.concatenate( [ p[ 'C' ] for p in ps ] ), 0, 1 ) ), np.concatenate( [ p[ 'cov' ] if 'cov' in p else np.ones( len( p[ 'P' ] ) ) for p in ps ] )[ :, None ] ], 1 ).astype( f4 ); js[ 'parts' ].append( dict( mat=mat, dye=dy, n=k, rig=1, P=put( np.concatenate( [ p[ 'P' ] for p in ps ] ).astype( f4 ) ), N=put( np.concatenate( [ p[ 'N' ] for p in ps ] ).astype( f4 ) ), U=put( np.concatenate( [ p[ 'uv' ] for p in ps ] ).astype( f4 ) ), C=put( C ), F=put( np.concatenate( F )[ :, [ 0, 2, 1 ] ].astype( np.int32 ) ), I=put( I ) ) ); continue
		uv = np.concatenate( [ p[ 'uv' ] for p in ps ] ); C = np.concatenate( [ np.broadcast_to( p[ 'C' ], ( len( p[ 'uv' ] ), 3 ) ) for p in ps ] ); F = []; k = 0
		for p in ps: F.append( p[ 'F' ] + k ); k += len( p[ 'uv' ] ); order.append( p[ 'name' ] )
		F = np.concatenate( F ); X = np.concatenate( [ q[ 'clips' ][ next( iter( q[ 'clips' ] ) ) ][ 'fr' ][ p[ 'name' ] ][ 0 ][ 0 ] for p in ps ] ); al = np.concatenate( [ p[ 'cov' ] if 'cov' in p else p[ 'lag' ] if p.get( 'lag' ) is not None and p[ 'lag' ].max() > 0 else np.ones( len( p[ 'uv' ] ) ) for p in ps ] ); col = np.concatenate( [ np.sqrt( np.clip( C, 0, 1 ) ), al[ :, None ] ], 1 ).astype( f4 ); js[ 'parts' ].append( dict( mat=mat, dye=dy, n=k, P=put( X.astype( f4 ) ), U=put( uv.astype( f4 ) ), C=put( col ), F=put( F[ :, [ 0, 2, 1 ] ].astype( np.int32 ) ), I=put( np.stack( [ np.arange( v, v + k ), np.zeros( k ) ], 1 ).astype( f4 ) ) ) ); v += k
	tx = next( p[ 'tex' ] for p in q[ 'parts' ] if 'tex' in p ); js[ 'face' ] = dict( n=len( tx ), d=put( ( np.dstack( [ srgb( tx[ :, :, :3 ] ), tx[ :, :, 3 ] ] ) * 255 + .5 ).astype( np.uint8 ) ) ); js[ 'face' ][ 'r' ] = put( ( next( p[ 'rel' ] for p in q[ 'parts' ] if 'tex' in p ) * 255 + .5 ).astype( np.uint8 ) ); js[ 'anchor' ] = v; v += 13; js[ 'count' ] = v; js[ 'org' ] = [ 0., float( q[ 'eye' ][ 1 ] ), 0. ]; js[ 'rest' ] = [ [ float( x ) for x in r ] for r in q[ 'rest' ] ]; org = np.array( js[ 'org' ] )
	for c, k in q[ 'clips' ].items():
		X = np.concatenate( [ k[ 'fr' ][ o ][ 0 ] for o in order ] + [ k[ 'an' ] ], 1 ); Y = np.concatenate( [ k[ 'fr' ][ o ][ 1 ] for o in order ] + [ 0 * k[ 'an' ] ], 1 ); T = len( X ); h = -( -T * v // 4096 ); a = np.zeros( ( h * 4096, 4 ), np.float16 ); a[ :T * v, :3 ] = ( X - org ).reshape( -1, 3 ); a[ :T * v, 3 ] = 1; b = np.zeros( ( h * 4096, 4 ), np.uint8 ); b[ :T * v, :3 ] = np.clip( Y.reshape( -1, 3 ) * 127.5 + 127.5 + .5, 0, 255 ); b[ :T * v, 3 ] = 255; js[ 'clips' ][ c ] = dict( T=T, h=h, fps=k[ 'fps' ], v=k[ 'v' ], loop=k[ 'loop' ], lo=X.min( ( 0, 1 ) ).tolist(), hi=X.max( ( 0, 1 ) ).tolist(), p=put( a ), n=put( b ) )
	open( f'{ G_ }/{ n }.bin', 'wb' ).write( B ); json.dump( js, open( f'{ G_ }/{ n }.json', 'w' ) ); print( n, v, 'points', len( B ) // 1000000, 'MB' )
def opened( tris, P, N, rays=64, reach=.30 ):  # how open every point lies, 0 .. 1
	import ctypes; L = ctypes.CDLL( os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), 'forge.so' ) ); q = lambda a: a.ctypes.data_as( ctypes.c_void_p ); t, p, n = ( np.ascontiguousarray( x, f4 ) for x in ( tris, P, N ) ); o = np.zeros( len( p ), f4 ); L.open_( ctypes.c_int64( len( t ) ), q( t ), ctypes.c_int64( len( p ) ), q( p ), q( n ), ctypes.c_int( rays ), ctypes.c_float( reach ), q( o ) ); return o
def shade( n ):  # writes it into the alpha of the colours ( hair keeps its own ). The body stands as in the first picture of its first movement
	from kit import smooth; J = f'{ G_ }/{ n }.json'; js = json.load( open( J ) ); f = open( f'{ G_ }/{ n }.bin', 'r+b' )
	def get( r, t, c ): f.seek( r[ 0 ] ); return np.frombuffer( f.read( r[ 1 ] ), t ).reshape( -1, c )
	g = [ ( p, get( p[ 'P' ], f4, 3 ), get( p[ 'F' ], np.int32, 3 )[ :, [ 0, 2, 1 ] ] ) for p in js[ 'parts' ] ]; hair = [ ( p, P, F ) for p, P, F in g if p[ 'mat' ] == 'hair' ]; body_ = [ x for x in g if x[ 0 ][ 'mat' ] != 'hair' ]; tr = np.concatenate( [ P[ F ] for p, P, F in body_ if p[ 'mat' ] not in ( 'skinplain', 'phonescreen', 'plastic' ) ] ); mean = []
	for p, P, F in body_:
		if p[ 'mat' ] == 'phonescreen': continue
		o = np.clip( opened( tr, P, smooth( P, F ) ) * 1.06, 0, 1 )
		if p[ 'mat' ] not in ( 'face', 'eye', 'plastic' ):  # cloth: soft, and never quite black
			from scipy.spatial import cKDTree; j = cKDTree( P ).query( P, k=min( 9, len( P ) ) )[ 1 ]
			for _ in range( 4 ): o = o[ j ].mean( 1 )
			o = .34 + .66 * o
		o = np.clip( o, 0, 1 ); C = get( p[ 'C' ], f4, 4 ).copy(); C[ :, 3 ] = o; f.seek( p[ 'C' ][ 0 ] ); f.write( C.tobytes() ); mean.append( ( p[ 'mat' ], round( float( o.mean() ), 2 ) ) )
	f.close(); print( n, 'shade', mean )
def thin( P, U, F, keep, tiny, fs, cKDTree ):
	key, inv = np.unique( np.round( P * 5e3 ).astype( np.int64 ), axis=0, return_inverse=True ); W = np.zeros( ( len( key ), 3 ) ); W[ inv.ravel() ] = P; q = inv.ravel()[ F ]; q = q[ ( q[ :, 0 ] != q[ :, 1 ] ) & ( q[ :, 1 ] != q[ :, 2 ] ) & ( q[ :, 0 ] != q[ :, 2 ] ) ]; r = min( .985, 1 - max( keep, ( 24 if tiny else 60 ) / max( len( q ), 1 ) ) ) if len( q ) > 80 else 0; V, H = fs.simplify( W.astype( f4 ), q.astype( np.int32 ), r ) if r > 0 else ( W, q ); C3 = P[ F ].mean( 1 ); on = np.unique( F ); t = cKDTree( P[ on ] ); _, m = t.query( V ); G = on[ m[ H ] ]; G = G[ ( G[ :, 0 ] != G[ :, 1 ] ) & ( G[ :, 1 ] != G[ :, 2 ] ) & ( G[ :, 0 ] != G[ :, 2 ] ) ]
	if len( G ) < 8: G = F
	# at a seam take the copy whose sheet place fits its neighbours
	d, near = t.query( P[ G.ravel() ], k=min( 4, len( on ) ) ); near = on[ near ]; near = near.reshape( len( G ), 3, -1 ); d = d.reshape( near.shape ); mid = np.median( U[ G ], 1 )[ :, None, None ]; e = np.abs( U[ near ] - mid ).sum( -1 ) + ( d > 2e-4 ) * 1e3; G = np.take_along_axis( near, e.argmin( -1 )[ ..., None ], -1 )[ ..., 0 ]
	return G
def few( P, U, F, l, tiny, fs, cKDTree ):  # hair for a great distance: two of the shells, thinned, and some loose strands
	cn = np.bincount( l[ F[ :, 0 ] ], minlength=l.max() + 1 ); caps = np.flatnonzero( cn > 400 )[ :2 ]; small = np.flatnonzero( ( cn > 0 ) & ( cn <= 60 ) ); small = np.random.default_rng( 1 ).permutation( small ); small = small[ np.cumsum( cn[ small ] ) < 900 ]; G = np.concatenate( [ thin( P, U, F[ l[ F[ :, 0 ] ] == c ], .15, tiny, fs, cKDTree ) for c in caps ] + [ F[ np.isin( l[ F[ :, 0 ] ], small ) ] ] ); return G
def far( n, keep=.10, what='far' ):  # the same person for a distance: fewer triangles between chosen points, the movements stay the same sheets
	import fast_simplification as fs; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; J = f'{ G_ }/{ n }.json'; js = json.load( open( J ) ); js.pop( what, None ); size = js.get( 'near', os.path.getsize( f'{ G_ }/{ n }.bin' ) ) if what == 'far' else js.get( 'base', os.path.getsize( f'{ G_ }/{ n }.bin' ) ); js[ 'near' if what == 'far' else 'base' ] = size; tiny = what == 'tiny'; f = open( f'{ G_ }/{ n }.bin', 'r+b' ); f.truncate( size ); f.seek( size ); out = []; tot = [ 0, 0 ]
	def get( r, t, c ): f.seek( r[ 0 ] ); return np.frombuffer( f.read( r[ 1 ] ), t ).reshape( -1, c )
	def put( a ): f.seek( 0, 2 ); f.write( b'\0' * ( -f.tell() % 16 ) ); o = f.tell(); b = np.ascontiguousarray( a ).tobytes(); f.write( b ); return [ o, len( b ) ]
	if what == 'far': js.pop( 'tiny', None ); js.pop( 'base', None )
	for p in js[ 'far' if tiny and js.get( 'rig' ) else 'parts' ]:
		if tiny and p[ 'mat' ] in ( 'eye', 'phonescreen', 'visorglass' ): continue
		P, U, C, F, I = get( p[ 'P' ], f4, 3 ), get( p[ 'U' ], f4, 2 ), get( p[ 'C' ], f4, 4 ), get( p[ 'F' ], np.int32, 3 ), get( p[ 'I' ], f4, 2 ); tot[ 0 ] += len( F )
		if p[ 'mat' ] in ( 'eye', 'phonescreen' ) or len( F ) < 90 or np.ptp( P, 0 ).max() < .02: G = F
		elif p[ 'mat' ] == 'hair': big = np.ptp( U, 0 ).max() > 3; k, l = connected_components( coo_matrix( ( np.ones( len( F ) * 3 ), ( F.ravel(), np.roll( F, 1, 1 ).ravel() ) ), shape=( len( P ), ) * 2 ), False ); on = np.random.default_rng( 1 ).random( k ) < ( .10 if tiny else .34 ); on |= np.bincount( l, minlength=k ) > 60; G = few( P, U, F, l, tiny, fs, cKDTree ) if tiny else F[ on[ l[ F[ :, 0 ] ] ] ]
		else:  # what bones carry is thinned plate by plate, so that nothing grows together
			sets = [ F ] if 'N' not in p else [ F[ I[ F[ :, 0 ], 0 ] == b ] for b in np.unique( I[ :, 0 ] ) ]; G = np.concatenate( [ thin( P, U, x, keep, tiny, fs, cKDTree ) for x in sets if len( x ) ] )
		u, i = np.unique( G, return_inverse=True ); G = i.reshape( -1, 3 ).astype( np.int32 ); tot[ 1 ] += len( G ); out.append( dict( **( dict( rig=1 ) if 'rig' in p else {} ), mat=p[ 'mat' ], dye=p[ 'dye' ], n=len( u ), P=put( P[ u ] ), U=put( U[ u ] ), C=put( C[ u ] ), F=put( G ), I=put( I[ u ] ), **( dict( N=put( get( p[ 'N' ], f4, 3 )[ u ] ) ) if 'N' in p else {} ) ) )
	js[ what ] = out; f.close(); json.dump( js, open( J, 'w' ) ); print( n, what, tot )
if __name__ == '__main__':
	if sys.argv[ 1 ] in ( 'far', 'tiny', 'shade' ):
		for n in sys.argv[ 2: ]:
			if sys.argv[ 1 ] == 'shade': shade( n )
			if sys.argv[ 1 ] != 'tiny': far( n )
			far( n, .13 if n == 'knight' else .022, 'tiny' )
		sys.exit()
	if sys.argv[ 1 ] == 'strands': im, al = sheet(); a = np.dstack( [ im, im, im, al ] ); np.clip( a * 255, 0, 255 ).astype( np.uint8 ).tofile( G_ + '/strands.bin' )
	elif sys.argv[ 1 ] == 'pores': np.round( pores() * 255 ).astype( np.uint8 ).tofile( G_ + '/pores.bin' )
	else: export( sys.argv[ 1 ], sys.argv[ 2 ].split( ',' ) if len( sys.argv ) > 2 else None ); shade( sys.argv[ 1 ] ); far( sys.argv[ 1 ] ); far( sys.argv[ 1 ], .022, 'tiny' )
