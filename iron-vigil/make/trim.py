# trim.py : before a build goes out: light kept to half a per cent, so that it packs small. Run after whole.py and lod.gd ; running it twice changes nothing.   python3 trim.py salt14 varen
import sys, json, os, numpy as np
D = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '..', 'game', 'world', '' )
def less( a, bits ):  # half floats with fewer digits, rounded
	k = 10 - bits; e = a & 0x7C00; r = ( ( a.astype( np.uint32 ) + ( 1 << ( k - 1 ) ) ) >> k << k ).astype( np.uint16 ); r = np.where( ( r & 0x7C00 ) == 0x7C00, a, r ); return np.where( e < ( 4 << 10 ), 0, r ).astype( np.uint16 )   # below 1e-4: dark
for n in sys.argv[ 1: ]:
	j = json.load( open( D + n + '.json' ) ); b = np.memmap( D + n + '.bin', dtype=np.uint8, mode='r+' )
	J = [ ( c, 7 ) for c in j[ 'lm' ][ 'c' ] ] + [ ( s[ 'c%d' % i ], 6 ) for s in j[ 'surf' ] if 'c0' in s for i in range( 3 ) ] + [ ( c, 6 ) for g in j[ 'probes' ] for c in g[ 'c' ] ]
	worst = 0.
	for ( o, l ), bits in J:
		o, l = int( o ), int( l ); a = np.frombuffer( b[ o:o + l ].tobytes(), np.uint16 ); r = less( a, bits ); f, g = a.view( np.float16 ).astype( float ), r.view( np.float16 ).astype( float ); q = abs( f ) > .002; worst = max( worst, float( ( abs( f - g )[ q ] / abs( f[ q ] ) ).max( initial=0. ) ) ); b[ o:o + l ] = np.frombuffer( r.tobytes(), np.uint8 )
	b.flush(); print( n, len( J ), 'pieces, worst change %.2f %%' % ( worst * 100 ) )
	if n == 'salt14':
		h = json.load( open( D + n + '.air.json' ) ); m = int( np.prod( h[ 'n' ] ) ) * 24; a = np.memmap( D + n + '.air', dtype=np.uint8, mode='r+' ); a[ :m ] = np.frombuffer( less( np.frombuffer( a[ :m ].tobytes(), np.uint16 ), 6 ).tobytes(), np.uint8 ); a.flush()
