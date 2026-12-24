# backs.py <place> : finds every part that shows a room its back
from places import *
def backs( k, probes, step=.35, rays=600 ):
	P = np.concatenate( [ q[ 'P' ][ q[ 'F' ] ].reshape( -1, 9 ) for q in k.out ] ).astype( f4 ); own = np.concatenate( [ np.full( len( q[ 'F' ] ), i ) for i, q in enumerate( k.out ) ] ); pts = []
	for r, lo, hi in probes: g = [ np.arange( lo[ i ] + .12, hi[ i ] - .1, step ) for i in range( 3 ) ]; pts.append( np.stack( np.meshgrid( *g ), -1 ).reshape( -1, 3 ) )
	pp = np.ascontiguousarray( np.concatenate( pts ), f4 ); fl = np.zeros( len( P ), np.int32 ); b, f = np.zeros( len( P ), np.int32 ), np.zeros( len( P ), np.int32 ); L_.backs( I64( len( P ) ), P_( P ), P_( fl ), I64( len( pp ) ), P_( pp ), I( rays ), P_( b ), P_( f ) ); n = len( k.out ); B, F = np.bincount( own, b, n ), np.bincount( own, f, n ); o = []
	for i in np.argsort( -B ):
		if B[ i ] < 6: break
		if B[ i ] > .06 * F[ i ]: q = k.out[ i ]; c = q[ 'P' ].mean( 0 ); o.append( ( q[ 'room' ], q[ 'mat' ], c, q[ 'P' ].max( 0 ) - q[ 'P' ].min( 0 ), int( B[ i ] ), int( F[ i ] ) ) )
	return o
if __name__ == '__main__':
	k, o = globals()[ sys.argv[ 1 ] ]( 0, 0 ); r = backs( k, o[ 'probes' ] ); print( len( r ), 'parts show their back' )
	for a in r[ :60 ]: print( f'{ a[ 0 ]:8s} { a[ 1 ]:12s} at { a[ 2 ].round( 2 ).tolist() } size { a[ 3 ].round( 3 ).tolist() } back { a[ 4 ] } front { a[ 5 ] }' )
