# etch.py : what the etcher and the embosser put on the plates. Borders of foliage on a blackened, stippled ground between two raised lines, fire gilt ( Augsburg and Greenwich work, 1550 to 1590 ), roped edges,
# and a crane in its vigilance on the breast: it stands on one leg and holds a stone, that falls if it sleeps. Every line is drawn here.      python3 etch.py -> a look at the patterns
import numpy as np, cv2, os
from scipy.ndimage import map_coordinates, gaussian_filter as gf
f4 = np.float32; rad = np.radians
def sp( p, n=40 ):  # a smooth line through points
	from scipy.interpolate import CubicSpline; p = np.asarray( p, float ); s = np.concatenate( [ [ 0 ], np.cumsum( np.linalg.norm( np.diff( p, axis=0 ), axis=1 ) ** .7 ) ] ); return CubicSpline( s, p )( np.linspace( 0, s[ -1 ], n ) )
class Pen:  # a sheet in millimetres, y down. H: how high ( mm ), M: where ornament stands, G: where gold lies, K: cut lines
	def __init__( s, w, h, ppm=6. ): s.w, s.h, s.p = w, h, ppm; s.sh = ( int( round( h * ppm ) ), int( round( w * ppm ) ) ); s.H = np.zeros( s.sh, f4 ); s.M = np.zeros( s.sh, f4 ); s.K = np.zeros( s.sh, f4 ); s.G = np.zeros( s.sh, f4 )
	def fill( s, q, amp=.35, r=1.2, gap=.35, base=0., gold=1., flat=.0 ):  # a rounded body inside the outline q, standing off what lies below it
		p = np.asarray( q, float ) * s.p; pad = int( ( gap + 1 ) * s.p ) + 2; x0, y0 = np.maximum( np.floor( p.min( 0 ) ).astype( int ) - pad, 0 ); x1, y1 = np.minimum( np.ceil( p.max( 0 ) ).astype( int ) + pad, ( s.sh[ 1 ], s.sh[ 0 ] ) )
		if x1 - x0 < 2 or y1 - y0 < 2: return s
		m = np.zeros( ( y1 - y0, x1 - x0 ), np.uint8 ); cv2.fillPoly( m, [ np.round( ( p - ( x0, y0 ) ) * 16 ).astype( np.int32 ) ], 255, cv2.LINE_AA, 4 ); inn = cv2.distanceTransform( ( m > 127 ).astype( np.uint8 ), cv2.DIST_L2, 5 ) / s.p; out = cv2.distanceTransform( ( m <= 127 ).astype( np.uint8 ), cv2.DIST_L2, 5 ) / s.p; a = m.astype( f4 ) / 255; sl = ( slice( y0, y1 ), slice( x0, x1 ) )
		t = np.clip( inn / r, 0, 1 ); h = amp * ( flat + ( 1 - flat ) * np.sqrt( np.clip( 1 - ( 1 - t ) ** 2, 0, 1 ) ) ) + base; cut = np.clip( out / gap, 0, 1 ) if gap else 1.; s.H[ sl ] = np.where( a > 0, a * h + ( 1 - a ) * 0, s.H[ sl ] * cut ); s.M[ sl ] = np.maximum( s.M[ sl ] * cut, a ); s.G[ sl ] = np.where( a > .5, gold, s.G[ sl ] * cut ); s.K[ sl ] = np.where( a > .5, 0, s.K[ sl ] ); return s
	def line( s, q, w=.22, d=.12 ):  # an engraved line
		p = np.round( np.asarray( q, float ) * s.p * 16 ).astype( np.int32 ); m = np.zeros( s.sh, np.uint8 ); cv2.polylines( m, [ p ], False, 255, max( 1, int( round( w * s.p ) ) ), cv2.LINE_AA, 4 ); s.K = np.maximum( s.K, m.astype( f4 ) / 255 * d ); return s
	def lines( s, qs, w=.22, d=.12 ):
		m = np.zeros( s.sh, np.uint8 ); cv2.polylines( m, [ np.round( np.asarray( q, float ) * s.p * 16 ).astype( np.int32 ) for q in qs ], False, 255, max( 1, int( round( w * s.p ) ) ), cv2.LINE_AA, 4 ); s.K = np.maximum( s.K, m.astype( f4 ) / 255 * d ); return s
def body( c, w ):  # a line with a breadth -> outline
	c = np.asarray( c, float ); t = np.gradient( c, axis=0 ); t /= np.maximum( np.linalg.norm( t, axis=1, keepdims=True ), 1e-9 ); n = np.stack( [ -t[ :, 1 ], t[ :, 0 ] ], 1 ); w = np.broadcast_to( w, len( c ) )[ :, None ] / 2; return np.concatenate( [ c + n * w, ( c - n * w )[ ::-1 ] ] )
def path( p, th, L, k0, k1, n=28 ):  # from p, heading th, L long, its curve growing from k0 to k1 ( 1 / mm )
	s = np.linspace( 0, L, n ); a = th + k0 * s + ( k1 - k0 ) * s * s / 2 / L; d = L / ( n - 1 ); return np.asarray( p, float ) + np.concatenate( [ [ ( 0, 0 ) ], np.cumsum( np.stack( [ np.cos( a[ :-1 ] ), np.sin( a[ :-1 ] ) ], 1 ) * d, 0 ) ] ), a
def lens( n, a=.38 ): u = np.linspace( 0, 1, n ); return np.where( u < a, .30 + .70 * np.sin( u / a * np.pi / 2 ), np.cos( ( u - a ) / ( 1 - a ) * np.pi / 2 ) ** .75 )
def leaf( pen, p, th, L, w, curl, amp=.32, rib=True, gold=1. ):  # one lobe: narrow foot, belly, a tip that rolls over
	c, _ = path( p, th, L, curl * .4, curl * 2.2, 22 ); pen.fill( body( c, w * lens( 22 ) ), amp, w * .42, .28, gold=gold ); return pen.line( c[ 2:-4 ], .20, .14 ) if rib else pen
def acanthus( pen, p, th, L, turn, n=4, amp=.32 ):  # a leaf of several lobes that all lean one way
	for i in range( n )[ ::-1 ]: u = i / max( n - 1, 1 ); leaf( pen, p, th - turn * rad( 8 + 74 * u ), L * ( 1 - .42 * u ), L * .30, turn * ( 1.0 + .5 * u ) / L, amp )
	return pen
def rosette( pen, c, r, n=6, amp=.4 ):
	for i in range( n ): a = i * 2 * np.pi / n; leaf( pen, np.asarray( c ) + ( np.cos( a ) * r * .22, np.sin( a ) * r * .22 ), a, r * .80, r * .74, 0, amp )
	t = np.linspace( 0, 2 * np.pi, 25 )[ :-1 ]; pen.fill( np.asarray( c ) + np.stack( [ np.cos( t ), np.sin( t ) ], 1 ) * r * .30, amp * 1.3, r * .3 ); return pen
def scroll( pen, p, th, R, turn, amp=.34, rose=True ):  # a stem that winds in on itself, leaves on its outer side, a flower in the eye
	L = R * 5.2; c, a = path( p, th, L, turn * .55 / R, turn * 2.75 / R, 70 ); w = R * ( .17 - .07 * np.linspace( 0, 1, 70 ) )
	for u, l, k in ( ( .10, .62, 3 ), ( .30, .66, 3 ), ( .50, .52, 3 ), ( .68, .36, 2 ) ): i = int( u * 69 ); acanthus( pen, c[ i ], a[ i ] - turn * .25, R * l, turn, k, amp * .9 )
	for u, l in ( ( .22, .34 ), ( .42, .30 ) ): i = int( u * 69 ); leaf( pen, c[ i ], a[ i ] + turn * .7, R * l, R * .13, -turn * 1.2 / R, amp * .8 )
	pen.fill( body( c, w ), amp, R * .09 ); pen.line( c[ 4:-6 ], .18, .10 ); e = c[ -1 ]; return rosette( pen, e, R * .30, 6, amp * 1.1 ) if rose else pen
_t = {}
def vine( W_=12., L=34. ):  # a running border, repeats after L
	if ( W_, L ) in _t: return _t[ W_, L ]
	pen = Pen( L * 3, W_, 10. ); yy = lambda x: W_ / 2 + W_ * .33 * np.sin( x / L * 2 * np.pi ); s = np.linspace( -10, L * 3 + 10, 600 )
	for j in range( -1, 4 ):
		for q, e in ( ( .25, -1 ), ( .75, 1 ) ):  # the stem hangs low at .25: the space above it is filled, at .75 the one below
			x = ( j + q - .30 ) * L; sl = np.arctan2( yy( x + .1 ) - yy( x ), .1 ); acanthus( pen, ( x + L * .02, yy( x + L * .02 ) ), sl - e * rad( 40 ), W_ * .36, -e, 3, .28 ); scroll( pen, ( x + .05 * L, yy( x + .05 * L ) ), sl + e * rad( 62 ), W_ * .36, -e, .34 ); x2 = ( j + q + .06 ) * L; acanthus( pen, ( x2, yy( x2 ) ), rad( 12 * e ), W_ * .52, e, 4, .28 ); leaf( pen, ( x2 + L * .13, yy( x2 + L * .13 ) ), rad( 70 * e ), W_ * .30, W_ * .10, .1 * e, .26 ); x3 = ( j + q - .02 ) * L; [ leaf( pen, ( x3 + t * L, yy( x3 + t * L ) ), rad( -e * d ), W_ * .20, W_ * .09, .05 * e, .24, False ) for t, d in ( ( -.05, 120 ), ( .0, 90 ), ( .05, 60 ) ) ]
	pen.fill( body( np.stack( [ s, yy( s ) ], 1 ), W_ * .075 ), .34, W_ * .05 ); a = int( round( L * pen.p ) ); _t[ W_, L ] = tuple( x[ :, a:2 * a ] for x in ( pen.H, pen.M, pen.G, pen.K ) ); return _t[ W_, L ]
def candle( W_=30., L=74. ):  # an upright panel: vases, scrolls to both sides, repeats after L. along x
	if ( 'c', W_, L ) in _t: return _t[ 'c', W_, L ]
	pen = Pen( L * 3, W_, 8. ); m = W_ / 2
	for j in range( -1, 4 ):
		x = j * L
		for e in ( 1, -1 ):
			acanthus( pen, ( x + L * .02, m + e * W_ * .02 ), rad( 74 * e ), W_ * .34, -e, 4, .3 ); scroll( pen, ( x + L * .08, m + e * W_ * .02 ), rad( 66 * e ), W_ * .39, -e ); acanthus( pen, ( x + L * .30, m + e * W_ * .02 ), rad( 30 * e ), W_ * .50, e, 5 ); scroll( pen, ( x + L * .80, m + e * W_ * .02 ), rad( 116 * e ), W_ * .33, e ); acanthus( pen, ( x + L * .56, m + e * W_ * .10 ), rad( 66 * e ), W_ * .28, e, 4 ); acanthus( pen, ( x + L * .84, m + e * W_ * .02 ), rad( 40 * e ), W_ * .46, e, 4 )
			for t in ( .27, .47, .60, .72 ): c = np.array( ( x + L * t, m + e * W_ * .455 ) ); q = np.linspace( 0, 2 * np.pi, 14 ); pen.fill( c + np.stack( [ np.cos( q ), np.sin( q ) ], 1 ) * W_ * .026, .3, .8 )
		s = np.linspace( 0, 1, 80 ); vase = np.interp( gf( s, 2 ), ( 0, .08, .16, .24, .50, .66, .74, .84, .92, 1 ), ( .06, .24, .24, .08, .46, .34, .10, .30, .34, .08 ) ) * W_ * .5; pen.fill( body( np.array( ( ( x - .06 * L, m ), ( x + .52 * L, m ) ) ), W_ * .045 ), .34, W_ * .03 ); pen.fill( body( np.stack( [ x + L * ( .48 + .32 * s ), np.full( 80, m ) ], 1 ), vase ), .5, W_ * .12 ); pen.lines( [ [ ( x + L * ( .48 + .32 * t ), m - np.interp( t, s, vase ) * .46 ), ( x + L * ( .48 + .32 * t ), m + np.interp( t, s, vase ) * .46 ) ] for t in ( .10, .16, .44, .52, .84, .92 ) ], .22, .16 ); rosette( pen, ( x + L * .06, m ), W_ * .11, 8 )
	a = int( round( L * pen.p ) ); _t[ 'c', W_, L ] = tuple( q[ :, a:2 * a ] for q in ( pen.H, pen.M, pen.G, pen.K ) ); return _t[ 'c', W_, L ]
def feather( pen, p, th, L, w, curl, amp, gold ):
	c, a = path( p, th, L, curl * .3, curl * 1.6, 24 ); u = np.linspace( 0, 1, 24 ); ww = w * np.where( u < .75, .62 + .38 * np.sin( u / .75 * np.pi / 2 ), np.sqrt( np.clip( 1 - ( ( u - .75 ) / .25 ) ** 2, 0, 1 ) ) ); pen.fill( body( c, ww ), amp, w * .5, .55, gold=gold ); n = np.stack( [ -np.sin( a ), np.cos( a ) ], 1 ); d = np.stack( [ np.cos( a ), np.sin( a ) ], 1 ); b = [ c[ 1:-2 ] ]
	for i in range( 2, 22 ):
		for e in ( 1, -1 ): b.append( [ c[ i ] + n[ i ] * e * w * .06, c[ i ] + n[ i ] * e * ww[ i ] * .44 + d[ i ] * w * .34 ] )
	pen.lines( b, .26, .16 )
def crane( ppm=4. ):  # 230 x 240 mm
	P = Pen( 330, 280, ppm ); o = np.array( ( 165., 148. ) ); q = lambda *a: o + np.asarray( a, float ) * ( 1, -1 ); up = lambda d: -rad( d )
	for e in ( 1, -1 ):  # wings, raised: three rows
		arm = sp( [ o + np.array( ( e * x, -y ) ) for x, y in ( ( 5, 12 ), ( 26, 34 ), ( 50, 36 ), ( 70, 58 ), ( 84, 92 ) ) ], 60 ); an = lambda d: up( d ) if e > 0 else np.pi - up( d )
		for n, l0, l1, w, g, f0, f1, am in ( ( 17, 50, 66, 12.5, 0., .02, .97, 1.0 ), ( 15, 27, 34, 10., .0, .03, .93, 1.1 ), ( 14, 13, 17, 8., 1., .03, .95, 1.2 ) ):
			for i in range( n ): u = i / ( n - 1 ); s = f0 + ( f1 - f0 ) * u; d = np.interp( u, ( 0, .35, .62, .82, 1 ), ( -92, -82, -56, -18, 48 ) ); feather( P, arm[ int( s * 59 ) ], an( d ), l0 + ( l1 - l0 ) * u ** 1.4, w, e * -.004, am, g )
		P.fill( body( arm, np.linspace( 9, 3.4, 60 ) ), 2.0, 4., .6, gold=0. ); P.lines( [ arm + ( 0, t ) for t in ( -1.4, .2, 1.8 ) ], .3, .2 )
	for i, d in enumerate( ( -24, -40, -56, -72 ) ): feather( P, q( 14, -12 ), up( d ), 52 - 4 * i, 12, .006, 1.0, 0. )  # tail
	P.fill( body( sp( [ q( 11, -16 ), q( 22, -26 ), q( 24, -42 ) ], 16 ), np.linspace( 15, 5.5, 16 ) ), 2., 4., .6, gold=0. ); P.fill( body( sp( [ q( 24, -40 ), q( 8, -50 ), q( -10, -58 ) ], 16 ), 4. ), 1.3, 2., .6, gold=1. )  # the leg that holds the stone
	P.fill( body( sp( [ q( 1, -18 ), q( 1, -32 ), q( 0, -48 ) ], 16 ), np.linspace( 17, 6, 16 ) ), 2.2, 4., .6, gold=0. ); P.fill( body( sp( [ q( 0, -46 ), q( 1, -72 ), q( 0, -100 ) ], 16 ), np.array( ( 4.6, ) + ( 4., ) * 6 + ( 6., 6. ) + ( 4., ) * 7 ) ), 1.4, 2., .6, gold=1. )
	for d, l in ( ( 200, 26 ), ( 232, 22 ), ( 270, 20 ), ( 335, 18 ) ): P.fill( body( path( q( 0, -98 ), up( d ), l, 0, .02 * np.sign( np.cos( rad( d ) ) ), 14 )[ 0 ], np.linspace( 4.2, 1.0, 14 ) ), 1.2, 2., .5, gold=1. )
	r_ = np.random.default_rng( 4 ); t = np.linspace( 0, 2 * np.pi, 15 )[ :-1 ]; P.fill( sp( q( -17, -64 ) + np.stack( [ np.cos( t ) * 13, np.sin( t ) * 11 ], 1 ) * r_.uniform( .88, 1.08, ( 14, 1 ) ), 60 ), 2.6, 6., .7, gold=1. )
	for d, a0 in ( ( 0, 150 ), ( -4, 196 ), ( 5, 104 ) ): P.fill( body( path( q( -9, -57 ), up( a0 ), 17, .03, .10 * ( 1 if a0 > 150 else -1 ) * -1, 12 )[ 0 ], np.linspace( 3.6, 1.2, 12 ) ), 1.6, 1.8, .5, gold=1. )
	neck = sp( [ q( 2, -6 ), q( -16, 10 ), q( -24, 28 ), q( -20, 46 ), q( -7, 60 ), q( -5, 76 ), q( -14, 88 ) ], 60 ); P.fill( body( neck, np.interp( np.linspace( 0, 1, 60 ), ( 0, .16, .34, .7, 1 ), ( 30, 21, 12, 7.4, 8. ) ) ), 2.6, 4.5, .8, gold=0. ); tt = np.linspace( 0, 1, 60 ); P.lines( [ np.stack( [ neck[ i ] + ( -2.4, 1.2 ), neck[ i ] + ( 0, 2.8 ), neck[ i ] + ( 2.4, 1.2 ) ] ) for i in range( 4, 56, 4 ) ], .3, .22 )
	P.fill( sp( [ q( -17, 6 ), q( -18, -8 ), q( -8, -24 ), q( 8, -27 ), q( 22, -20 ), q( 30, -8 ), q( 20, 8 ), q( 4, 17 ), q( -9, 17 ), q( -17, 6 ) ], 80 ), 3.4, 13., .8, gold=0. )
	for j in range( 5 ):
		for i in range( 6 - j // 2 ): x, y = -12 + i * 7.4 + ( j % 2 ) * 3.4, 8 - j * 6.4; feather( P, q( x, y ), up( -62 + i * 5 ), 10.5, 7.4, 0., 0., 0. ) if 0 else P.lines( [ o + ( x, -y ) + np.stack( [ np.cos( rad( np.linspace( -10, 190, 12 ) ) ) * 3.8, np.sin( rad( np.linspace( -10, 190, 12 ) ) ) * 4.6 ], 1 ) ], .34, .28 )
	for i in range( 5 ): leaf( P, q( -21 + i * 4.2, 15 + i * 1.2 ), up( 262 + i * 11 ), 20, 7., .01, 2.6, True, 0. )  # ruff
	for d, l in ( ( 18, 17 ), ( 2, 20 ), ( -15, 17 ) ): leaf( P, q( -11, 91 ), up( d ), l, 3.6, .02, 1.6, False, 1. )
	t = np.linspace( 0, 2 * np.pi, 40 ); P.fill( q( -16, 90 ) + np.stack( [ np.cos( t ) * 8.2, np.sin( t ) * 6.4 ], 1 ), 2.8, 5., .7, gold=0. ); P.fill( body( sp( [ q( -21, 90 ), q( -34, 87 ), q( -49, 81 ) ], 16 ), np.linspace( 6, .7, 16 ) ), 1.9, 2.4, .5, gold=1. ); P.line( sp( [ q( -22, 89 ), q( -34, 86 ), q( -48, 81 ) ], 12 ), .3, .3 ); P.fill( q( -18, 91.5 ) + np.stack( [ np.cos( t ), np.sin( t ) ], 1 ) * 1.4, .5, 1.2, .5, gold=1. )
	return P
def smooth_step( x, a, b ): t = np.clip( ( x - a ) / ( b - a ), 0, 1 ); return t * t * ( 3 - 2 * t )
class Sheet:  # all plates laid flat beside each other, in metres
	def __init__( s ): s.ch = {}; s.size = None
	def add( s, name, X, Y, D ): s.ch.setdefault( name, dict( X=X, Y=Y, D=D ) )
	def pack( s, pad=.007 ):
		names = sorted( s.ch, key=lambda n: -np.ptp( s.ch[ n ][ 'Y' ] ) ); bx = { n: ( np.ptp( s.ch[ n ][ 'X' ] ) + 2 * pad, np.ptp( s.ch[ n ][ 'Y' ] ) + 2 * pad ) for n in names }; ar = sum( a * b for a, b in bx.values() ); w = max( np.sqrt( ar ) * 1.02, max( a for a, _ in bx.values() ) )
		while 1:  # skyline
			sky = [ ( 0., 0., w ) ]; at = {}; ok = True
			for n in names:
				a, b = bx[ n ]; best = None
				for i in range( len( sky ) ):
					x = sky[ i ][ 0 ]
					if x + a > w + 1e-9: continue
					y = max( q[ 1 ] for q in sky if q[ 0 ] < x + a - 1e-9 and q[ 2 ] > x + 1e-9 )
					if y + b <= w and ( best is None or y < best[ 1 ] - 1e-9 ): best = ( x, y )
				if best is None: ok = False; break
				x, y = best; at[ n ] = ( x, y ); ns = [ ( x, y + b, x + a ) ]
				for q in sky:
					if q[ 0 ] < x: ns.append( ( q[ 0 ], q[ 1 ], min( q[ 2 ], x ) ) )
					if q[ 2 ] > x + a: ns.append( ( max( q[ 0 ], x + a ), q[ 1 ], q[ 2 ] ) )
				sky = sorted( q for q in ns if q[ 2 ] - q[ 0 ] > 1e-6 )
			if ok: break
			w *= 1.02
		s.size = w
		for n in names: c = s.ch[ n ]; c[ 'at' ] = ( at[ n ][ 0 ] + pad - c[ 'X' ].min(), at[ n ][ 1 ] + pad - c[ 'Y' ].min() )
		print( f'{ len( names ) } plates on { w:.2f} m, { ar / w / w:.0%} used' ); return s
	def draw( s, spec, n=4096, log=None ):  # -> n x n x 4 : normal, gold, dark
		den = n / s.size; H = np.zeros( ( n, n ), f4 ); G = np.zeros( ( n, n ), f4 ); K = np.zeros( ( n, n ), f4 ); from scipy.interpolate import griddata
		for name, c in s.ch.items():
			X, Y, D = c[ 'X' ], c[ 'Y' ], c[ 'D' ]; pd = .0065; x0, x1, y0, y1 = X.min() - pd, X.max() + pd, Y.min() - pd, Y.max() + pd; i0, j0 = int( round( ( c[ 'at' ][ 0 ] + x0 ) * den ) ), int( round( ( c[ 'at' ][ 1 ] + y0 ) * den ) ); w, h = int( ( x1 - x0 ) * den ), int( ( y1 - y0 ) * den ); w, h = min( w, n - i0 ), min( h, n - j0 ); px = ( i0 + .5 + np.arange( w ) ) / den - c[ 'at' ][ 0 ]; py = ( j0 + .5 + np.arange( h ) ) / den - c[ 'at' ][ 1 ]
			# distances to the four edges, between the plate's own grid points ( coarse, then made fine )
			q = max( 1, int( .002 * den ) ); gx, gy = np.meshgrid( px[ ::q ], py[ ::q ] ); st = max( 1, X.shape[ 0 ] // 40 ), max( 1, X.shape[ 1 ] // 60 ); r0 = np.unique( np.r_[ 0:X.shape[ 0 ]:st[ 0 ], X.shape[ 0 ] - 1 ] ); r1 = np.unique( np.r_[ 0:X.shape[ 1 ]:st[ 1 ], X.shape[ 1 ] - 1 ] ); pt = np.stack( [ X[ np.ix_( r0, r1 ) ].ravel(), Y[ np.ix_( r0, r1 ) ].ravel() ], 1 ); V = np.stack( [ d[ np.ix_( r0, r1 ) ].ravel() for d in D ], 1 )
			a = griddata( pt, V, ( gx, gy ), 'linear' ); b = griddata( pt, V, ( gx, gy ), 'nearest' ); near = griddata( pt, pt, ( gx, gy ), 'nearest' ); off = np.linalg.norm( near - np.stack( [ gx, gy ], -1 ), axis=-1 ); a = np.where( np.isnan( a ), np.maximum( b - 0 * off[ ..., None ], 0 ), a ); d = cv2.remap( a.astype( f4 ), *[ m.astype( f4 ) for m in np.meshgrid( np.arange( w ) / q, np.arange( h ) / q ) ], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE ).reshape( h, w, 4 ) * 1000
			f = Face( px * 1000, py * 1000, d, den / 1000 ); spec( name, f ); sl = ( slice( j0, j0 + h ), slice( i0, i0 + w ) ); H[ sl ], G[ sl ], K[ sl ] = f.H, f.G, f.K
			if log: log( name, w, h )
		mm = 1000 / den; gx = np.zeros_like( H ); gy = np.zeros_like( H ); gx[ :, 1:-1 ] = ( H[ :, 2: ] - H[ :, :-2 ] ) / 2 / mm; gy[ 1:-1 ] = ( H[ 2: ] - H[ :-2 ] ) / 2 / mm; nn = 1 / np.sqrt( 1 + gx ** 2 + gy ** 2 ); return np.stack( [ -gx * nn * .5 + .5, gy * nn * .5 + .5, G, K ], -1 )
class Face:  # one plate while it is being worked on; all in mm
	def __init__( s, x, y, d, ppm ): s.x, s.y, s.d, s.ppm = x, y, d, ppm; s.H = np.zeros( d.shape[ :2 ], f4 ); s.G = np.zeros_like( s.H ); s.K = np.zeros_like( s.H ); s.X, s.Y = np.meshgrid( x, y ); s.busy = np.zeros_like( s.H ); s.r = np.random.default_rng( len( x ) * 7 + len( y ) )
	def rope( s, e, w=6.6, pitch=5.2, amp=.42 ):  # the turned edge, filed like a rope
		for i in e: a = s.Y if i < 2 else s.X; d = s.d[ ..., i ]; on = 1 - smooth_step( d, w - .7, w ); c = np.abs( np.sin( np.pi * ( a + d * .9 ) / pitch ) ); s.H += amp * on * ( c ** .55 - .5 ); s.K = np.maximum( s.K, on * ( 1 - c ) ** 5 * .9 ); s.line( d, w + .5, .9 )
	def line( s, d, at, w=.9, h=.30, gold=0. ):  # a raised thread
		b = np.clip( 1 - np.abs( d - at ) / w, 0, 1 ); s.H = np.maximum( s.H, h * np.sqrt( np.clip( 1 - ( 1 - b ) ** 2, 0, 1 ) ) ); s.G = np.maximum( s.G, gold * ( b > .15 ) )
		for e in ( -1, 1 ): s.K = np.maximum( s.K, .75 * np.exp( -( ( d - at - e * w * 1.15 ) / .28 ) ** 2 ) )
	def ground( s, on ):  # eaten away by the acid, blackened, full of small round dots left standing
		p = 1.15; gx, gy = s.X / p, s.Y / p * 1.1547; j = np.floor( gy ); gx = gx + ( j % 2 ) * .5; dot = np.hypot( ( gx % 1 ) - .5, ( ( gy % 1 ) - .5 ) / 1.1547 ); k = np.clip( 1 - dot / .30, 0, 1 ); fine = min( 1., s.ppm / 2.4 ); s.H = s.H * ( 1 - on ) + on * ( -.16 + .11 * np.sqrt( k ) * fine ); s.K = s.K * ( 1 - on ) + on * ( .92 - .45 * ( k > .2 ) * fine ); s.G = s.G * ( 1 - on )
	def lay( s, tile, u, v, W_, L, on, gold=1. ):  # a drawn strip along u, across v ( 0 .. W_ )
		H, M, G, K = tile; pp = H.shape[ 0 ] / W_; c = [ np.clip( v, 0, W_ ) * pp - .5, ( u % L ) * H.shape[ 1 ] / L - .5 ]; g = lambda a: cv2.remap( cv2.copyMakeBorder( blur( a, pp / s.ppm ), 0, 0, 4, 4, cv2.BORDER_WRAP ), ( c[ 1 ] + 4 ).astype( f4 ), c[ 0 ].astype( f4 ), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE ); h, m, gg, k = g( H ), np.clip( g( M ), 0, 1 ), g( G ), g( K ); m = m * on; s.H = s.H * ( 1 - m ) + m * ( h * 1.35 - k * 1.3 - .05 ); s.K = np.maximum( s.K * ( 1 - m ), m * np.clip( k * 5, 0, .8 ) ); s.G = np.maximum( s.G * ( 1 - m ), m * gg * gold )
	def band( s, e, d0, d1, gold=1., L=None ):  # a border along these edges
		D = np.minimum.reduce( [ s.d[ ..., i ] for i in e ] ); w = d1 - d0; on = smooth_step( D, d0 - .2, d0 + .2 ) * ( 1 - smooth_step( D, d1 - .2, d1 + .2 ) ); s.ground( on ); L = L or 34. * w / 12.; T_ = vine()
		for i in e: a = s.Y if i < 2 else s.X; mine = on * ( s.d[ ..., i ] <= D + 1e-3 ); s.lay( T_, a + 7, s.d[ ..., i ] - d0, w, L, mine, gold )
		s.line( D, d0, .8, .34, gold ); s.line( D, d1, .8, .34, gold ); s.busy = np.maximum( s.busy, ( D < d1 + 2 ).astype( f4 ) )
	def panel( s, c, w, along='y', gold=1., keep=None, L=None, taper=None ):  # an upright strip of candelabra round the line x = c
		u, v = ( s.Y, s.X ) if along == 'y' else ( s.X, s.Y ); k = 1. if taper is None else taper( u ); v = ( v - c ) / k; on = ( 1 - smooth_step( np.abs( v ), w / 2 - .25, w / 2 + .15 ) ) * ( 1. if keep is None else keep ); s.ground( on ); s.lay( candle(), u, v / w * 30 + 15, 30., L or 74. * w / 30., on, gold ) if L is None or 1 else 0
		for e in ( -1, 1 ): d = np.where( ( keep if keep is not None else np.ones_like( s.X ) ) > .5, v * e, 1e3 ); s.line( d, w / 2 + .6, .8, .34, gold )
		s.busy = np.maximum( s.busy, on )
	def stamp( s, pen, cx, cy, k=1., amp=1., gold=1., flip=1., rot=0., halo=0., at=None ):  # a drawing laid on the plate, its middle at cx, cy
		c, sn = np.cos( rad( rot ) ), np.sin( rad( rot ) ); x, y = ( ( s.X - cx ) / k, ( s.Y - cy ) / k ) if at is None else ( at[ 0 ] / k, at[ 1 ] / k ); x, y = ( c * x + sn * y ) * flip, -sn * x + c * y; u, v = ( ( x + pen.w / 2 ) * pen.p - .5 ).astype( f4 ), ( ( y + pen.h / 2 ) * pen.p - .5 ).astype( f4 ); g = lambda a: cv2.remap( blur( a, pen.p / k / s.ppm ), u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT )
		m = np.clip( g( pen.M ), 0, 1 ); h, k_, gg = g( pen.H ), g( pen.K ), g( pen.G )
		if halo: q = np.clip( g( gf( pen.M, halo * pen.p ) ) * 2.2, 0, 1 ) * ( 1 - m ); s.K = np.maximum( s.K, q * .5 ); s.H -= q * .12
		s.H = s.H * ( 1 - m ) + m * ( h * amp - k_ * 1.4 * amp ); s.K = np.maximum( s.K * ( 1 - m ), m * np.clip( k_ * 3.2, 0, .75 ) ); s.G = np.maximum( s.G * ( 1 - m ), m * gg * gold ); s.busy = np.maximum( s.busy, m )
	def marks( s, n=1. ):  # what use did to it: hammer facets, dents, cuts
		a = s.H.shape; z = gf( s.r.normal( size=( a[ 0 ] // 4 + 2, a[ 1 ] // 4 + 2 ) ), 9 * s.ppm / 4 ); z = cv2.resize( ( z / z.std() * .05 ).astype( f4 ), a[ ::-1 ], interpolation=cv2.INTER_CUBIC ); s.H += z * n; ar = a[ 0 ] * a[ 1 ] / s.ppm ** 2 / 1e4
		for _ in range( s.r.poisson( ar * .22 * n ) ): x, y, r = s.r.uniform( s.x[ 0 ], s.x[ -1 ] ), s.r.uniform( s.y[ 0 ], s.y[ -1 ] ), s.r.uniform( 4, 11 ); q = np.hypot( s.X - x, ( s.Y - y ) * s.r.uniform( .7, 1.3 ) ) / r; s.H -= .055 * r * np.exp( -q ** 2 * 2 ) - .012 * r * np.exp( -( ( q - 1.15 ) / .3 ) ** 2 )
		m = np.zeros( a, np.uint8 )
		for _ in range( s.r.poisson( ar * 1.5 * n ) ): x, y, t, l = s.r.uniform( 0, a[ 1 ] ), s.r.uniform( 0, a[ 0 ] ), s.r.normal( .6, .7 ), s.r.exponential( 9 ) * s.ppm + 4; cv2.line( m, ( int( x * 16 ), int( y * 16 ) ), ( int( ( x + np.cos( t ) * l ) * 16 ), int( ( y + np.sin( t ) * l ) * 16 ) ), int( s.r.uniform( 60, 255 ) ), 1, cv2.LINE_AA, 4 )
		s.H -= m / 255. * .07; s.G *= 1 - m / 255. * .8
def blur( a, k ): return gf( a, .42 * k ) if k > 1.3 else a
if __name__ == '__main__':
	W = os.environ[ 'W' ]
	def shade( pen, f=1. ): H = ( pen[ 0 ] - pen[ 3 ] * 1.4, )[ 0 ]; gy, gx = np.gradient( H * f ); n = np.stack( [ -gx, -gy, np.full( H.shape, 1 / 6. ) ], -1 ); n /= np.linalg.norm( n, axis=-1, keepdims=True ); l = np.clip( n @ np.array( ( -.55, -.62, .55 ) ), 0, 1 ); c = np.where( ( pen[ 2 ] > .5 )[ ..., None ], ( 70, 150, 200 ), ( 170, 170, 168 ) ) * ( .25 + l[ ..., None ] * 1.1 ); return np.where( pen[ 1 ][ ..., None ] > .4, c, ( 26, 24, 22 ) ).clip( 0, 255 ).astype( np.uint8 )
	v = shade( vine() ); v = np.concatenate( [ v, v ], 1 ); c = shade( candle() ); p = crane(); k = shade( ( p.H, p.M, p.G, p.K ), .5 ); a = np.full( ( 1000, 1900, 3 ), 60, np.uint8 ); a[ 20:20 + v.shape[ 0 ], 10:10 + v.shape[ 1 ] ] = v; a[ 170:170 + c.shape[ 0 ], 10:10 + c.shape[ 1 ] ] = c; k = cv2.resize( k, None, fx=.7, fy=.7, interpolation=cv2.INTER_AREA ); a[ :k.shape[ 0 ], 950:950 + k.shape[ 1 ] ] = k; cv2.imwrite( W + '/pic/etch.png', a )
