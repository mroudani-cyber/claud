# floats.py <place> : is anything hanging in the air or sunk into something? Looks straight down from the lowest points of every loose thing
import json, sys, numpy as np
W = '../game/world/'; n = sys.argv[ 1 ]; j = json.load( open( W + n + '.json' ) ); b = open( W + n + '.bin', 'rb' ).read(); T = j[ 'things' ]
g = lambda r, t, k: np.frombuffer( b, t, r[ 1 ] // np.dtype( t ).itemsize, r[ 0 ] ).reshape( -1, k )
tri, own = [], []
for si, s in enumerate( j[ 'surf' ] ):
	if s[ 'dyn' ] >= 0 or s[ 'mat' ] in ( 'leaf', 'lace' ): continue
	P, F = g( s[ 'P' ], 'f4', 3 ), g( s[ 'F' ], 'i4', 3 ); o = np.full( len( F ), -1 if s[ 'own' ] < 0 else s[ 'own' ] )
	for i, t in enumerate( T ):
		if t:
			for q in t[ 'parts' ]:
				if q[ 0 ] == si: o[ q[ 3 ]:q[ 3 ] + q[ 4 ] ] = i
	tri.append( P[ F ] ); own.append( o )
tri, own = np.concatenate( tri ).astype( float ), np.concatenate( own ); lo, hi = tri.min( 1 ), tri.max( 1 ); bad = 0
for i, t in enumerate( T ):
	if not t or t[ 'way' ] != 'free': continue
	V = np.concatenate( [ tri[ own == i ].reshape( -1, 3 ) ] )
	if not len( V ): continue
	V = V[ V[ :, 1 ] < V[ :, 1 ].min() + .004 ]; c = np.concatenate( [ V[ np.random.default_rng( 0 ).permutation( len( V ) )[ :24 ] ], [ V.mean( 0 ) ] ] ); near = np.flatnonzero( ( own != i ) & ( lo[ :, 0 ] < c[ :, 0 ].max() ) & ( hi[ :, 0 ] > c[ :, 0 ].min() ) & ( lo[ :, 2 ] < c[ :, 2 ].max() ) & ( hi[ :, 2 ] > c[ :, 2 ].min() ) & ( lo[ :, 1 ] < c[ 0, 1 ] + .04 ) ); A = tri[ near ]; gap = []
	for p in c:
		a, u, v = A[ :, 0 ], A[ :, 1 ] - A[ :, 0 ], A[ :, 2 ] - A[ :, 0 ]; d = u[ :, 0 ] * v[ :, 2 ] - u[ :, 2 ] * v[ :, 0 ]; ok = abs( d ) > 1e-12; q = p - a; s_ = np.where( ok, ( q[ :, 0 ] * v[ :, 2 ] - q[ :, 2 ] * v[ :, 0 ] ) / np.where( ok, d, 1 ), -1 ); r = np.where( ok, ( u[ :, 0 ] * q[ :, 2 ] - u[ :, 2 ] * q[ :, 0 ] ) / np.where( ok, d, 1 ), -1 ); m = ( s_ >= 0 ) & ( r >= 0 ) & ( s_ + r <= 1 ); y = ( a[ :, 1 ] + s_ * u[ :, 1 ] + r * v[ :, 1 ] )[ m ]; y = y[ y < p[ 1 ] + .035 ]
		if len( y ): gap.append( p[ 1 ] - y.max() )
	if not gap: print( 'over nothing', t[ 'name' ], t[ 'room' ], np.round( t[ 'lo' ], 2 ) ); bad += 1; continue
	e = min( gap, key=abs ) if min( gap ) > -.002 else min( gap )
	if e > .004 or e < -.006: print( f"{ 'floats' if e > 0 else 'sunk' } { e * 1000:.0f} mm  { t[ 'name' ] } { t[ 'room' ] } { np.round( t[ 'lo' ], 2 ) }" ); bad += 1
print( bad, 'faults' )
