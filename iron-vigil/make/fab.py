# fab.py : the workshop for surfaces. A sheet is n x n pixels and m metres wide and joins itself on all sides.
# Heights are metres, colours are linear reflectance, roughness is what the eye calls it (0 mirror, 1 chalk).
import numpy as np, cv2, os, sys
from scipy import fft as sf
from scipy.spatial import cKDTree
f4 = np.float32; cv2.setNumThreads( 4 )
def rng( s ): return np.random.default_rng( s )
def sm( a, b, x ): t = np.clip( ( x - a ) / ( b - a ), 0, 1 ); return t * t * ( 3 - 2 * t )
def mix( a, b, t ): return a + ( b - a ) * t
def lin( c ): c = np.asarray( c, f4 ); return np.where( c <= .04045, c / 12.92, ( ( c + .055 ) / 1.055 ) ** 2.4 ).astype( f4 )
def srgb( c ): c = np.clip( c, 0, 1 ); return np.where( c <= .0031308, c * 12.92, 1.055 * np.power( c, 1 / 2.4, dtype=f4 ) - .055 )
def hexc( h ): return lin( [ int( h[ i:i + 2 ], 16 ) / 255 for i in ( 0, 2, 4 ) ] )
_fr = {}
def freq( n ):
	if n not in _fr: _fr[ n ] = ( np.fft.fftfreq( n, 1 / n ).astype( f4 )[ :, None ], np.fft.rfftfreq( n, 1 / n ).astype( f4 )[ None ] )
	return _fr[ n ]
def noise( n, seed, lo=1, hi=None, beta=1., ax=1., ay=1., rot=0. ):  # many waves at once, every one a whole number of times across the sheet. lo..hi: waves per sheet; beta: how fast the small ones fade; ax, ay stretch it
	fy, fx = freq( n ); r = rng( seed )
	if rot: c, s = np.cos( rot ), np.sin( rot ); gx, gy = fx * c + fy * s, fy * c - fx * s
	else: gx, gy = fx, fy
	k = np.sqrt( ( gx * ax ) ** 2 + ( gy * ay ) ** 2 ); hi = hi or n / 2; a = np.where( k > 0, np.maximum( k, 1e-6 ) ** -( beta + 0. ), 0 ) * sm( lo * .7, lo, k ) * ( 1 - sm( hi, hi * 1.4, k ) )
	z = sf.irfft2( ( a * np.exp( 2j * np.pi * r.random( a.shape, dtype=f4 ) ) ).astype( np.complex64 ), s=( n, n ), workers=4 ).astype( f4 ); z -= z.mean(); return z / ( z.std() + 1e-12 )
def white( n, seed ): return rng( seed ).random( ( n, n ), dtype=f4 )
def pad( a, p ): return cv2.copyMakeBorder( a, p, p, p, p, cv2.BORDER_WRAP )
def blur( a, s, sy=None ):
	sy = s if sy is None else sy
	if max( s, sy ) < .25: return a
	n = a.shape[ 0 ]
	if max( s, sy ) > 40:
		fy, fx = freq( n ); w = np.exp( -2 * np.pi ** 2 * ( ( fx / n * s ) ** 2 + ( fy / n * sy ) ** 2 ) ); g = lambda q: sf.irfft2( sf.rfft2( q, workers=4 ) * w, s=( n, n ), workers=4 ).astype( f4 ); return g( a ) if a.ndim == 2 else np.dstack( [ g( a[ ..., i ] ) for i in range( a.shape[ 2 ] ) ] )
	p = int( max( s, sy ) * 3.5 ) + 2; return cv2.GaussianBlur( pad( a, p ), ( 0, 0 ), max( s, .01 ), sigmaY=max( sy, .01 ) )[ p:-p, p:-p ]
def warp( a, dx, dy ):  # looks up a at a place moved by dx, dy pixels
	n = a.shape[ 0 ]; y, x = np.mgrid[ 0:n, 0:n ].astype( f4 ); return cv2.remap( pad( a, 4 ), np.mod( x + dx, n ) + 4, np.mod( y + dy, n ) + 4, cv2.INTER_LINEAR )
def cells( n, count, seed, k=2, even=.7, pts=None, sx=1., sy=1. ):  # nearest seeds: distances in sheet widths, whose
	r = rng( seed )
	if pts is None:
		m = int( np.ceil( np.sqrt( count ) ) ); g = ( np.stack( np.meshgrid( np.arange( m ), np.arange( m ) ), -1 ).reshape( -1, 2 ) + .5 + ( r.random( ( m * m, 2 ) ) - .5 ) * 2 * ( 1 - even * .5 ) * .9 ) / m; pts = np.mod( g, 1 )
	y, x = np.mgrid[ 0:n, 0:n ]; q = np.stack( [ ( x.ravel() + .5 ) / n, ( y.ravel() + .5 ) / n ], 1 ); d, i = cKDTree( np.mod( pts, 1 ) * ( sx, sy ), boxsize=( sx, sy ) ).query( q * ( sx, sy ), k=k, workers=4 ); return d.reshape( n, n, k ).astype( f4 ), i.reshape( n, n, k ), pts
def grid( n, m ): y, x = np.mgrid[ 0:n, 0:n ].astype( f4 ); return ( x + .5 ) * m / n, ( y + .5 ) * m / n  # metres
def lines( n, P, w, val=None, aa=True ):  # strokes over the joins of the sheet; P: list of k x 2 in pixels
	c = np.zeros( ( n, n ), np.uint8 ); q = 16  # bytes: only there does the pen draw smooth edges
	for j, p in enumerate( P ):
		v = 1. if val is None else float( val[ j ] ); t = max( 1, int( round( w[ j ] if np.ndim( w ) else w ) ) ); lo, hi = p.min( 0 ) - t, p.max( 0 ) + t
		for ox in ( [ 0 ] + ( [ n ] if lo[ 0 ] < 0 else [] ) + ( [ -n ] if hi[ 0 ] > n else [] ) ):
			for oy in ( [ 0 ] + ( [ n ] if lo[ 1 ] < 0 else [] ) + ( [ -n ] if hi[ 1 ] > n else [] ) ): cv2.polylines( c, [ np.round( ( p + ( ox, oy ) ) * q ).astype( np.int32 ).reshape( -1, 1, 2 ) ], False, int( round( v * 255 ) ), t, cv2.LINE_AA if aa else cv2.LINE_8, 4 )
	return c.astype( f4 ) / 255
def scratches( n, count, seed, ln=( 30, 300 ), bend=.15, w=1, ang=None, spread=np.pi ):
	r = rng( seed ); P = []
	for i in range( count ):
		a = ( r.uniform( 0, np.pi ) if ang is None else ang + r.normal( 0, spread ) ); L = np.exp( r.uniform( np.log( ln[ 0 ] ), np.log( ln[ 1 ] ) ) ); k = max( 3, int( L / 12 ) ); t = np.linspace( -.5, .5, k ); b = r.normal( 0, bend ) * L; d = np.array( ( np.cos( a ), np.sin( a ) ) ); nn = np.array( ( -d[ 1 ], d[ 0 ] ) ); P.append( r.random( 2 ) * n + np.outer( t * L, d ) + np.outer( ( t * t - .08 ) * b, nn ) )
	return lines( n, P, w, r.uniform( .25, 1, count ) )
def walk( n, seed, steps, step, turn, start=None, ang=None, drift=.0 ):  # a crack finds its way
	r = rng( seed ); p = r.random( 2 ) * n if start is None else np.array( start, float ); a = r.uniform( 0, 6.28 ) if ang is None else ang; a0 = a; o = [ p.copy() ]
	for i in range( steps ): a += r.normal( 0, turn ) + ( a0 - a ) * drift; p = p + step * np.array( ( np.cos( a ), np.sin( a ) ) ); o.append( p.copy() )
	return np.array( o )
def slope( h, px ): return ( np.roll( h, -1, 1 ) - np.roll( h, 1, 1 ) ) / ( 2 * px ), ( np.roll( h, -1, 0 ) - np.roll( h, 1, 0 ) ) / ( 2 * px )
def cavity( h, px, r=( 2, 6, 18, 50 ) ):  # how closed in a point is: 1 open, 0 shut
	o = 0.
	for s in r: o = o + np.clip( ( blur( h, s ) - h ) / ( s * px ) * 1.6, 0, 1.2 ) / len( r ) * 1.35
	return np.exp( -1.9 * o ).astype( f4 )
OUT = os.environ.get( 'TEX', os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '..', 'game', 'tex' ) )
def save( name, col, h, ro, m, ao=None, depth=None, metal=None, flat=1. ):
	n = h.shape[ 0 ]; px = m / n; h = h.astype( f4 ); gx, gy = slope( h * flat, px ); l = np.sqrt( gx * gx + gy * gy + 1 ); nx, ny = -gx / l, gy / l  # y up as the engine wants it
	ao = cavity( h, px ) if ao is None else ao; col = np.broadcast_to( col, ( n, n, 3 ) ); lo, hi = np.percentile( h, ( .05, 99.95 ) ); D = max( hi - lo, 1e-5 ) if depth is None else depth; hh = np.clip( ( h - hi ) / D + 1, 0, 1 )
	# where the slope changes within a pixel a mirror gets rough: keeps far surfaces from sparkling
	u8 = lambda a: ( np.clip( a, 0, 1 ) * 255 + rng( 1 ).random( a.shape, dtype=f4 ) * .999 ).astype( np.uint8 )
	A = np.dstack( [ u8( srgb( col[ ..., ::-1 ] ) ), u8( hh ) ] ); B = np.dstack( [ u8( ro ), u8( ny * .5 + .5 ), u8( nx * .5 + .5 ), u8( ao ) ] ); os.makedirs( OUT, exist_ok=True ); cv2.imwrite( f'{ OUT }/{ name }_a.png', A, [ 16, 3 ] ); cv2.imwrite( f'{ OUT }/{ name }_b.png', B, [ 16, 3 ] )
	L = srgb( col.reshape( -1, 3 ).mean( 0 ) ); print( f'{ name:16s} { n } px { m } m, colour { ( L * 255 ).round().astype( int ).tolist() } lum { float( col.mean() ):.2f}, rough { np.percentile( ro, ( 2, 50, 98 ) ).round( 2 ).tolist() }, relief { ( D * 1000 ):.2f} mm, slope { float( np.sqrt( gx * gx + gy * gy ).mean() ):.3f}', flush=True ); return dict( name=name, m=m, depth=float( D ), metal=metal )
