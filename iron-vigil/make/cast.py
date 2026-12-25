# cast.py <name> ... : a light double of a person or weapon for the lamps: only outline and joints matter for a shadow. Added to game/folk/<name> as the level `tiny`
import sys, json
from people import *
def cast( n, want ):
	d = os.path.dirname( os.path.abspath( __file__ ) ) + f'/../game/folk/{ n }'; q = json.load( open( d + '.json' ) ); B = bytearray( open( d + '.bin', 'rb' ).read() )
	if 'tiny_at' in q: B = B[ :q[ 'tiny_at' ] ]
	get = lambda r, t, k: np.frombuffer( bytes( B[ r[ 0 ]:r[ 0 ] + r[ 1 ] ] ), t ).reshape( -1, k ); L = q.get( 'far', q[ 'parts' ] ); T = sum( p[ 'F' ][ 1 ] // 12 for p in L ); o = [ [], [], [] ]; k = 0
	for p in L + [ x for c in q.get( 'cloths', [] ) for x in q[ 'cloth_' + c ] ]:
		if not int( p[ 'n' ] ) or p[ 'mat' ] in ( 'visorglass', 'visorline', 'lens', 'scope' ): continue
		P, I, F = get( p[ 'P' ], np.float32, 3 ), get( p[ 'I' ], np.float32, 2 ), get( p[ 'F' ], np.int32, 3 ); b = np.floor( I[ :, 0 ] ).astype( int )
		for g in np.unique( b ):   # bone by bone, or a decimator would sew arm and chest together
			f = F[ b[ F[ :, 0 ] ] == g ]
			if len( f ) < 4: continue
			u, f = np.unique( f, return_inverse=True ); f = f.reshape( -1, 3 ); X = P[ u ].astype( np.float64 ); sz = np.ptp( X, axis=0 ).max(); m = max( 8, int( len( f ) * want / T ) )
			if sz < .035: continue
			try: x, f = simple( X, f, m ) if len( f ) > m else ( X, f )
			except Exception: x = X
			if not len( f ): continue
			j = closest( X, x ); o[ 0 ].append( x ); o[ 1 ].append( I[ u ][ j ] ); o[ 2 ].append( f + k ); k += len( x )
	P, I, F = np.concatenate( o[ 0 ] ).astype( np.float32 ), np.concatenate( o[ 1 ] ).astype( np.float32 ), np.concatenate( o[ 2 ] ).astype( np.int32 )
	while len( B ) % 16: B.append( 0 )
	at = len( B )
	def put( a ):
		while len( B ) % 16: B.append( 0 )
		s = len( B ); y = np.ascontiguousarray( a ).tobytes(); B.extend( y ); return [ s, len( y ) ]
	p0 = L[ 0 ]; nn = len( P ); ct = p0[ 'C' ][ 1 ] // int( p0[ 'n' ] ); C = np.ones( ( nn, ct // 4 ), np.float32 ) if ct == 16 else np.full( ( nn, ct ), 255, np.uint8 ); x = dict( p0, mat='rubber', dye=0, n=nn, P=put( P ), U=put( np.zeros( ( nn, 2 ), np.float32 ) ), I=put( I ), C=put( C ), F=put( F ) )
	if 'N' in p0: x[ 'N' ] = put( smooth( P, F ).astype( np.float32 ) )
	q[ 'tiny' ] = [ x ]; q[ 'tiny_at' ] = at; open( d + '.bin', 'wb' ).write( B ); json.dump( q, open( d + '.json', 'w' ) ); print( n, T, '->', len( F ), 'triangles' )
if __name__ == '__main__':
	for a in sys.argv[ 1: ]: cast( a, 2500 if a in ( 'rifle', 'pistol' ) else 9000 )
