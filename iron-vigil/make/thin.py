# thin.py <in dir> <name> [small] : a person for the crowds: only what is asked for, a smaller face -> game/folk/x_<name>.json .bin
import sys, json, os, numpy as np
d, n = sys.argv[ 1 ], sys.argv[ 2 ]; small = 'small' in sys.argv; j = json.load( open( f'{ d }/{ n }.json' ) ); f = open( f'{ d }/{ n }.bin', 'rb' ); B = bytearray(); G = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '..', 'game', 'folk' )
def get( r ): f.seek( r[ 0 ] ); return f.read( r[ 1 ] )
def put( b ):
	while len( B ) % 16: B.append( 0 )
	o = len( B ); B.extend( b ); return [ o, len( b ) ]
for w in ( 'parts', 'far', 'tiny' ):
	for p in j.get( w, [] ):
		for k in 'PNUCFI':
			if k in p: p[ k ] = put( get( p[ k ] ) )
z = j[ 'face' ][ 'n' ]
for k in 'dr':
	a = np.frombuffer( get( j[ 'face' ][ k ] ), np.uint8 ).reshape( z, z, 4 ).astype( np.float32 )
	if small: a = a.reshape( z // 2, 2, z // 2, 2, 4 ).mean( ( 1, 3 ) )
	j[ 'face' ][ k ] = put( np.round( a ).astype( np.uint8 ).tobytes() )
if small: j[ 'face' ][ 'n' ] = z // 2
if 'run' not in j[ 'clips' ] and 'run2' in j[ 'clips' ]: j[ 'clips' ][ 'run' ] = j[ 'clips' ].pop( 'run2' )
for c in j[ 'clips' ].values(): c[ 'p' ] = put( get( c[ 'p' ] ) ); c[ 'n' ] = put( get( c[ 'n' ] ) )
j[ 'name' ] = 'x_' + n; j.pop( 'near', 0 ); j.pop( 'base', 0 ); open( f'{ G }/x_{ n }.bin', 'wb' ).write( B ); json.dump( j, open( f'{ G }/x_{ n }.json', 'w' ) ); print( n, len( B ) // 1000000, 'MB', list( j[ 'clips' ] ) )
