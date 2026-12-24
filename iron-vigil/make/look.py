# look.py out.png name... : lights a piece of each surface from low on the side, the way a lamp in a corridor would, to judge it by eye. First column 60 cm, second 12 cm.
import cv2, numpy as np, json, sys, os
T = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '..', 'game', 'tex' ); J = json.load( open( T + '/matter.json' ) ); f4 = np.float32
def lin( c ): return np.where( c <= .04045, c / 12.92, ( ( c + .055 ) / 1.055 ) ** 2.4 )
def srgb( c ): c = np.clip( c, 0, 1 ); return np.where( c <= .0031308, c * 12.92, 1.055 * c ** ( 1 / 2.4 ) - .055 )
def ball( name, size, res=512, tint=( 1, 1, 1 ), metal=None ):
	d = J[ name ]; A = cv2.imread( f'{ T }/{ name }_a.png', -1 ); B = cv2.imread( f'{ T }/{ name }_b.png', -1 ); n = A.shape[ 0 ]; k = int( size / d[ 'm' ] * n ); ii = ( np.arange( k ) + int( n * .11 ) ) % n; g = lambda a: cv2.resize( a[ np.ix_( ii, ii ) ], ( res, res ), interpolation=cv2.INTER_AREA if k > res else cv2.INTER_CUBIC ).astype( f4 ) / 255; a, b = g( A ), g( B ); c = lin( a[ ..., 2::-1 ] ) * np.array( tint ); h = a[ ..., 3 ] * d[ 'depth' ]
	nx, ny = b[ ..., 2 ] * 2 - 1, b[ ..., 1 ] * 2 - 1; nz = np.sqrt( np.clip( 1 - nx ** 2 - ny ** 2, .02, 1 ) ); N = np.stack( [ nx, ny, nz ], -1 ); ro, ao = np.clip( b[ ..., 0 ], .05, 1 ), b[ ..., 3 ]; u = np.linspace( -.5, .5, res ); X, Y = np.meshgrid( u, -u ); P = np.stack( [ X, Y, 0 * X ], -1 ); m = metal if metal is not None else 0.
	out = np.zeros( ( res, res, 3 ) )
	V = np.array( ( 0, 0, 1.6 ) ) - P; V /= np.linalg.norm( V, axis=-1, keepdims=True )
	for L, e, amb in ( ( np.array( ( -1.05, .75, .42 ) ), np.array( ( 1., .86, .66 ) ) * 3.6, 0 ), ( np.array( ( .9, -.2, 1.5 ) ), np.array( ( .55, .7, 1. ) ) * .9, 0 ) ):
		D = L - P; r = np.linalg.norm( D, axis=-1, keepdims=True ); D = D / r; H = D + V; H /= np.linalg.norm( H, axis=-1, keepdims=True ); nl = np.clip( ( N * D ).sum( -1 ), 0, 1 ); nh = np.clip( ( N * H ).sum( -1 ), 0, 1 ); nv = np.clip( ( N * V ).sum( -1 ), .02, 1 ); al = ro ** 2; d_ = al ** 2 / ( np.pi * ( nh ** 2 * ( al ** 2 - 1 ) + 1 ) ** 2 ); vis = .5 / ( nl * np.sqrt( nv ** 2 * ( 1 - al ** 2 ) + al ** 2 ) + nv * np.sqrt( nl ** 2 * ( 1 - al ** 2 ) + al ** 2 ) + 1e-5 ); vh = np.clip( ( V * H ).sum( -1 ), 0, 1 ); f0 = ( .04 * ( 1 - m ) + c * m ); F = f0 + ( 1 - f0 ) * ( ( 1 - vh ) ** 5 )[ ..., None ]
		# shadow of the relief itself
		sh = np.ones( ( res, res ) ); px = size / res; dx, dy, dz = L / np.linalg.norm( L )
		for s in range( 1, 26 ): t = s * 1.3; M = np.float32( [ [ 1, 0, dx * t ], [ 0, 1, -dy * t ] ] ); hh = cv2.warpAffine( h.astype( f4 ), M, ( res, res ), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE ); sh = np.minimum( sh, 1 - np.clip( ( hh - h - t * px * dz / np.hypot( dx, dy ) ) / ( px * .8 ), 0, 1 ) )
		out += ( c * ( 1 - m ) / np.pi + F * ( d_ * vis )[ ..., None ] ) * ( nl * sh / r[ ..., 0 ] ** 2 )[ ..., None ] * e
	out += c * ao[ ..., None ] * np.array( ( .10, .11, .13 ) ); return srgb( 1 - np.exp( -out * 1.5 ) )
TINT = dict( woodpaint=( .55, .62, .60 ), plaster=( .75, .72, .62 ), leather=( .32, .16, .09 ), knit=( .42, .10, .10 ), cordura=( .20, .22, .17 ), ripstop=( .24, .25, .18 ), carpet=( .30, .12, .10 ), webbing=( .22, .22, .17 ), plastic=( .06, .06, .065 ), metalpaint=( .25, .36, .33 ), curtain=( .35, .42, .40 ) ); MET = dict( metal=1., brushed=1. )
o, S = sys.argv[ 1 ], sys.argv[ 2: ]; R = []
for s in S: a = np.concatenate( [ ball( s, J[ s ][ 'm' ] * ( .5 if J[ s ][ 'm' ] < .5 else .42 ), tint=TINT.get( s, ( 1, 1, 1 ) ), metal=MET.get( s ) ), ball( s, min( .12, J[ s ][ 'm' ] * .2 ), tint=TINT.get( s, ( 1, 1, 1 ) ), metal=MET.get( s ) ) ], 1 ); a = ( a[ ..., ::-1 ] * 255 ).astype( np.uint8 ).copy(); cv2.putText( a, s, ( 10, 28 ), 0, .8, ( 255, 255, 255 ), 2, cv2.LINE_AA ); R.append( a )
while len( R ) % 2: R.append( np.zeros_like( R[ 0 ] ) )
cv2.imwrite( o, np.concatenate( [ np.concatenate( R[ i:i + 2 ], 1 ) for i in range( 0, len( R ), 2 ) ] ) )
