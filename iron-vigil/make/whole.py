# whole.py : one fine lattice of light for a whole place, made of the lattices of its rooms: moving things pass doors without a jump. python3 whole.py vik1 -> game/world/vik1.air + .air.json
import numpy as np, json, sys, os
from scipy.ndimage import map_coordinates
W = os.path.dirname( os.path.abspath( __file__ ) ) + '/../game/world/'
def whole( name, step=.125 ):
	j = json.load( open( f'{ W }{ name }.json' ) ); f = open( f'{ W }{ name }.bin', 'rb' ); G = j[ 'probes' ]; lo = np.min( [ g[ 'lo' ] for g in G ], 0 ) - .20; hi = np.max( [ g[ 'hi' ] for g in G ], 0 ) + .20; n = np.ceil( ( hi - lo ) / step ).astype( int ) + 1; hi = lo + ( n - 1 ) * step
	ax = [ lo[ i ] + step * np.arange( n[ i ] ) for i in range( 3 ) ]; Z, Y, X = np.meshgrid( ax[ 2 ], ax[ 1 ], ax[ 0 ], indexing='ij' ); P = np.stack( [ X, Y, Z ], -1 ); D = np.stack( [ np.linalg.norm( np.maximum( np.maximum( np.array( g[ 'lo' ] ) - P, P - np.array( g[ 'hi' ] ) ), 0 ) * ( 1, .02, 1 ), axis=-1 ) for g in G ], -1 ); who = D.argmin( -1 ); near = D.min( -1 ); out = np.zeros( ( 3, *Z.shape, 4 ), np.float32 )
	for i, g in enumerate( G ):
		m = who == i; q = np.clip( ( P[ m ] - g[ 'lo' ] ) / ( np.array( g[ 'hi' ] ) - g[ 'lo' ] ), 0, 1 ) * ( np.array( g[ 'n' ] ) - 1 )
		for c in range( 3 ): f.seek( g[ 'c' ][ c ][ 0 ] ); a = np.frombuffer( f.read( g[ 'c' ][ c ][ 1 ] ), np.float16 ).astype( np.float32 ).reshape( g[ 'n' ][ 2 ], g[ 'n' ][ 1 ], g[ 'n' ][ 0 ], 4 ); out[ c ][ m ] = np.stack( [ map_coordinates( a[ ..., k ], [ q[ :, 2 ], q[ :, 1 ], q[ :, 0 ] ], order=1, mode='nearest' ) for k in range( 4 ) ], -1 )
	with open( f'{ W }{ name }.air', 'wb' ) as o:
		for c in range( 3 ): o.write( out[ c ].astype( np.float16 ).tobytes() )
		o.write( ( who + 1 ).astype( np.uint8 ).tobytes() )
	json.dump( dict( lo=lo.tolist(), hi=hi.tolist(), n=n.tolist(), rooms=[ g[ 'room' ] for g in G ] ), open( f'{ W }{ name }.air.json', 'w' ) ); print( name, n, 'cells', n.prod(), round( n.prod() * 25 / 1e6, 1 ), 'MB; brightest', out[ ..., :3 ].max( ( 1, 2, 3 ) ).round( 2 ) )
if __name__ == '__main__': [ whole( a ) for a in sys.argv[ 1: ] ]
