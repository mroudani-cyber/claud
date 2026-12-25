# cuts.py <pck> <n> <first extra> : where to cut so that every part is equally big once packed
import sys, zlib, os; from multiprocessing import Pool
f, n, ex = sys.argv[ 1 ], int( sys.argv[ 2 ] ), int( sys.argv[ 3 ] ); Z = os.path.getsize( f ); C = 16 << 20
def one( i ):
	with open( f, 'rb' ) as h: h.seek( i * C ); d = h.read( C )
	q = d[ :: 1 ][ :C // 4 ]; return len( zlib.compress( q, 6 ) ) * len( d ) / max( 1, len( q ) )
if __name__ == '__main__':
	s = Pool( 4 ).map( one, range( -( -Z // C ) ) ); T = ( sum( s ) + ex ) / n; o = []; a = ex
	for i, x in enumerate( s ):
		if a + x > T * ( len( o ) + 1 ) and len( o ) < n - 1: o.append( int( ( i + ( T * ( len( o ) + 1 ) - a ) / x ) * C ) )
		a += x
	print( *o )
