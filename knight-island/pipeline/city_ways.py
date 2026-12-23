# city_ways.py : is there a way on foot between the places of the story, how long is it, by which corners? (houses, cars, drops and water shut)
import sys, os, json, math, heapq, numpy as np, cv2
G = os.path.dirname( os.path.abspath( __file__ ) ) + '/../game/city/'; X0, Z0 = -1060, -3250
h = cv2.imread( G + 'town_h.png', -1 ); t = cv2.imread( G + 'town_top.png', -1 ); H = ( h[ ..., 2 ] * 256. + h[ ..., 1 ] ) / 65535 * 32 - 12; T = np.repeat( np.repeat( ( t[ ..., 2 ] * 256. + t[ ..., 1 ] ) / 65535 * 560 - 12, 2, 0 ), 2, 1 ); shut = cv2.dilate( ( ( T > H + 1.5 ) | ( H < -.3 ) ).astype( np.uint8 ), np.ones( ( 3, 3 ) ) ) > 0
gz, gx = np.gradient( H ); shut |= np.hypot( gx, gz ) > 1.1
j = json.load( open( G + 'things.json' ) )[ 'models' ]; r = np.fromfile( G + 'things.f32', np.float32 ).reshape( -1, 12 )
for q in r:
	m = j[ int( q[ 0 ] ) ]
	if not ( m[ 'solid' ] in ( 'car', 'mesh', 'box' ) or m[ 'set' ] == 'cars' ) or m[ 'loose' ]: continue
	x, y, z, a, s = q[ 1 ], q[ 2 ], q[ 3 ], q[ 4 ], q[ 7 ]
	if q[ 11 ] < 1.5 and y > 1.6: continue
	w, l = m[ 'mesh' ][ 0 ][ 4 ][ 0 ] / 2 * s + .2, m[ 'mesh' ][ 0 ][ 4 ][ 2 ] / 2 * s + .2; c, d = math.cos( a ), math.sin( a )
	for u in np.arange( -w, w + .01, .5 ):
		for v in np.arange( -l, l + .01, .5 ):
			i, k = int( x + c * u + d * v - X0 ), int( z - d * u + c * v - Z0 )
			if 0 <= i < 2048 and 0 <= k < 2304 and ( q[ 11 ] >= 1.5 ) <= 0: shut[ k, i ] = True
near = cv2.boxFilter( shut.astype( np.float32 ), -1, ( 5, 5 ) ); cost = 1 + near * 3
def free( p, R=14 ):
	i, k = int( p[ 0 ] - X0 ), int( p[ 1 ] - Z0 ); b = None
	for a in range( -R, R + 1 ):
		for c in range( -R, R + 1 ):
			if 0 <= k + c < 2304 and 0 <= i + a < 2048 and not shut[ k + c, i + a ] and near[ k + c, i + a ] < .25: d = a * a + c * c; b = ( d, i + a, k + c ) if b is None or d < b[ 0 ] else b
	return b and b[ 1: ]
def way( A, B ):
	s, e = free( A ), free( B )
	if not s or not e: return None
	D = { s: 0. }; P = {}; Q = [ ( 0., s ) ]
	while Q:
		f, p = heapq.heappop( Q )
		if p == e: break
		g = D[ p ]
		for a, b in ( ( 1, 0 ), ( -1, 0 ), ( 0, 1 ), ( 0, -1 ), ( 1, 1 ), ( 1, -1 ), ( -1, 1 ), ( -1, -1 ) ):
			n = ( p[ 0 ] + a, p[ 1 ] + b )
			if not ( 0 <= n[ 0 ] < 2048 and 0 <= n[ 1 ] < 2304 ) or shut[ n[ 1 ], n[ 0 ] ]: continue
			o = g + math.hypot( a, b ) * cost[ n[ 1 ], n[ 0 ] ]
			if o < D.get( n, 1e9 ): D[ n ] = o; P[ n ] = p; heapq.heappush( Q, ( o + math.hypot( n[ 0 ] - e[ 0 ], n[ 1 ] - e[ 1 ] ), n ) )
	else: return None
	L = [ e ]
	while L[ -1 ] != s: L.append( P[ L[ -1 ] ] )
	L = [ ( x + X0 + .5, z + Z0 + .5 ) for x, z in L[ ::-1 ] ]; return L
if __name__ == '__main__':
	W = json.load( open( sys.argv[ 1 ] ) ); o = {}; tot = 0
	for a, b in zip( W, W[ 1: ] ):
		L = way( a[ 1 ], b[ 1 ] )
		if not L: print( a[ 0 ], '->', b[ 0 ], 'NO WAY', free( a[ 1 ] ), free( b[ 1 ] ) ); continue
		m = sum( math.dist( p, q ) for p, q in zip( L, L[ 1: ] ) ); tot += m; o[ a[ 0 ] + '>' + b[ 0 ] ] = [ [ round( p[ 0 ], 1 ), round( p[ 1 ], 1 ) ] for p in L[ ::40 ] ]; print( a[ 0 ], '->', b[ 0 ], round( m ), 'm', [ ( int( p[ 0 ] ), int( p[ 1 ] ) ) for p in L[ ::max( 1, len( L ) // 6 ) ] ] )
	print( 'all', round( tot ) ); json.dump( o, open( sys.argv[ 1 ] + '.out', 'w' ) )
