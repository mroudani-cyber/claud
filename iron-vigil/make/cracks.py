# cracks.py <place>: finds torn skins: rims that run next to another rim of the same surface with a slit of .1 to 8 mm between
import json, sys, os, numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
G = os.path.dirname( os.path.abspath( __file__ ) ) + '/../game/world/' + sys.argv[ 1 ]; j = json.load( open( G + '.json' ) ); b = open( G + '.bin', 'rb' ).read(); tot = 0
get = lambda r, t: np.frombuffer( b, t, r[ 1 ] // 4, r[ 0 ] ).reshape( -1, 3 )
for s in j[ 'surf' ]:
	P, F = get( s[ 'P' ], np.float32 ).astype( float ), get( s[ 'F' ], np.int32 ); _, i0, q = np.unique( np.round( P * 2e4 ).astype( np.int64 ), axis=0, return_index=True, return_inverse=True ); q = q.ravel()[ F ]; X = P[ i0 ]; q = q[ ( q[ :, 0 ] != q[ :, 1 ] ) & ( q[ :, 1 ] != q[ :, 2 ] ) & ( q[ :, 0 ] != q[ :, 2 ] ) ]
	e, c = np.unique( np.sort( np.concatenate( [ q[ :, [ 0, 1 ] ], q[ :, [ 1, 2 ] ], q[ :, [ 2, 0 ] ] ] ), 1 ), axis=0, return_counts=True ); e = e[ c == 1 ]
	if len( e ) < 6: continue
	A, B = X[ e[ :, 0 ] ], X[ e[ :, 1 ] ]; M, D, l = ( A + B ) / 2, B - A, np.linalg.norm( B - A, axis=1 ); D = D / l[ :, None ]; ok = np.zeros( len( e ), bool )
	pr = cKDTree( M ).query_pairs( .02, output_type='ndarray' )
	if not len( pr ): continue
	x, y = pr.T; d = M[ y ] - M[ x ]; al = ( d * D[ x ] ).sum( 1 ); gap = np.linalg.norm( d - al[ :, None ] * D[ x ], axis=1 ); h = ( abs( ( D[ x ] * D[ y ] ).sum( 1 ) ) > .9 ) & ( gap > 1e-4 ) & ( gap < .008 ) & ( gap < .5 * np.minimum( l[ x ], l[ y ] ) ) & ( abs( al ) < .6 * np.minimum( l[ x ], l[ y ] ) ) & ( abs( l[ x ] - l[ y ] ) < .25 * l[ x ] )
	ok[ x[ h ] ] = True; ok[ y[ h ] ] = True; n = int( ok.sum() ); L = l[ ok ].sum() / 2
	if n < 12: continue
	tot += L; t = cKDTree( M[ ok ] ).query_pairs( .15, output_type='ndarray' ); k, lab = connected_components( coo_matrix( ( np.ones( len( t ) ), t.T ), ( n, n ) ), False ) if len( t ) else ( n, np.arange( n ) ); m = np.array( [ M[ ok ][ lab == a ].mean( 0 ) for a in range( k ) ] ); w = np.bincount( lab ); o = np.argsort( -w )[ :3 ]
	print( '%-8s %-10s %4d edges %6.2f m of slit, widest places %s' % ( s[ 'room' ], s[ 'mat' ], n, L, '  '.join( '(%.2f %.2f %.2f)x%d' % ( *m[ a ], w[ a ] ) for a in o ) ) )
print( 'all: %.1f m' % tot )
