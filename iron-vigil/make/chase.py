# chase.py : which plate carries what. Measured flat, in mm; edges 0 left, 1 right, 2 begin, 3 end of the plate.      python3 chase.py [size] -> game/tex/knight_b.png + size in game/folk/vigil.json comes from live.py
import sys, etch
from etch import *
_p = {}
def spray( W_=150., H_=66., ppm=5. ):  # two scrolls that part from one leaf
	if 'spray' in _p: return _p[ 'spray' ]
	P = Pen( W_, H_, ppm ); m = W_ / 2
	for e in ( 1, -1 ):
		ang = lambda d: rad( -d ) if e > 0 else np.pi + rad( d )
		scroll( P, ( m + e * 5, H_ * .72 ), ang( 34 ), 17., -e, .6 ) if 0 else scroll( P, ( m + e * 4, H_ * .80 ), ang( 40 ), 19., e, .6 ); scroll( P, ( m + e * 30, H_ * .62 ), ang( -26 ), 13., -e, .5 ); acanthus( P, ( m + e * 3, H_ * .80 ), ang( 78 ), 30., e, 5, .6 ); acanthus( P, ( m + e * 40, H_ * .50 ), ang( 24 ), 26., e, 4, .5 ); acanthus( P, ( m + e * 6, H_ * .84 ), ang( -4 ), 24., -e, 4, .5 )
	leaf( P, ( m, H_ * .84 ), rad( -90 ), 42., 13., 0, .8 ); rosette( P, ( m, H_ * .84 ), 7.5, 8, .9 ); _p[ 'spray' ] = P; return P
def rose( ppm=6. ):  # 100 across: for discs, radius 1 = 50
	if 'rose' in _p: return _p[ 'rose' ]
	P = Pen( 100, 100, ppm ); c = np.array( ( 50., 50. ) )
	for i in range( 12 ): a = i * np.pi / 6; d = np.array( ( np.cos( a ), np.sin( a ) ) ); leaf( P, c + d * 13, a, 27, 13., 0, .9 )
	for i in range( 6 ): a = ( i + .5 ) * np.pi / 3; d = np.array( ( np.cos( a ), np.sin( a ) ) ); leaf( P, c + d * 6, a, 20, 12., 0, 1.1 )
	t = np.linspace( 0, 2 * np.pi, 40 ); P.fill( c + np.stack( [ np.cos( t ), np.sin( t ) ], 1 ) * 7, 1.6, 7. ); _p[ 'rose' ] = P; return P
_c = {}
def the_crane():
	if not _c: _c[ 0 ] = etch.crane( 5. )
	return _c[ 0 ]
UP = dict( rot=180, flip=-1. )   # for plates that are measured from below
def spec( n, f ):
	W_, H_ = f.d[ ..., 0 ].max(), f.d[ ..., 2 ].max(); b = f.band; k = n.rstrip( '0123456789' )
	if n == 'breast':
		f.rope( ( 2, 3 ) ); b( ( 3, ), 10, 25 ); b( ( 2, ), 10, 22 ); b( ( 0, 1 ), 8, 20 )
		for e in ( -1, 1 ):  # bands that open like a fan from the waist
			c = lambda y: e * ( 104 + .30 * y ); on = smooth_step( f.d[ ..., 2 ], 23, 23.5 ) * ( 1 - smooth_step( f.d[ ..., 3 ], 26, 26.5 )[ ... ] * 0 ) * smooth_step( f.d[ ..., 3 ], 26, 26.5 ); fan_( f, c, 26, on )
		P = the_crane(); f.stamp( P, 0, 176, 1.02, 1.3, **UP, halo=2.2 )
	elif n == 'back':
		f.rope( ( 2, 3 ) ); b( ( 3, ), 10, 24 ); b( ( 2, ), 10, 22 ); b( ( 0, 1 ), 8, 18 ); on = smooth_step( f.d[ ..., 2 ], 23, 23.5 ) * smooth_step( f.d[ ..., 3 ], 25, 25.5 )
		for c0, s in ( ( 0, 0 ), ( 78, .34 ), ( -78, -.34 ) ): fan_( f, lambda y: c0 + s * y, 26, on )
	elif n == 'pauldron0': f.rope( ( 2, 3 ) ); b( ( 2, 3 ), 9, 23 ); b( ( 0, 1 ), 6, 17 ); f.stamp( spray(), 0, H_ * .5 + 2, .95, 1., **UP, halo=1.4 )
	elif n == 'spaul0': f.rope( ( 2, ) ); b( ( 2, ), 9, 21 ); b( ( 0, 1, 3 ), 6, 15 ); f.stamp( spray(), 0, H_ * .60, .70, 1., **UP, halo=1.2 )
	elif k in ( 'pauldron', 'spaul' ): f.rope( ( 2, ) ); b( ( 2, ), 9, 23 )
	elif k == 'tasset':
		if n[ -1 ] == '3': f.rope( ( 3, ) ); b( ( 3, ), 9, 23 ); b( ( 0, 1 ), 6, 16 ); f.stamp( spray(), 0, 52, .80, .9, flip=1., halo=1.2 )
		else: b( ( 3, ), 5, 18 ); b( ( 0, 1 ), 5, 14 )
	elif k in ( 'hoop', 'culet' ):
		roll = n in ( 'hoop3', 'culet1' )
		if roll: f.rope( ( 2, ) )
		b( ( 3, ), 5, 19 ) if not roll else b( ( 2, 3 ), 9, 22 )
	elif n == 'gorget0': f.rope( ( 2, ) ); b( ( 2, ), 9, 24 ); b( ( 3, ), 5, 15 )
	elif n == 'gorget3': f.rope( ( 3, ) ); b( ( 3, ), 9, 22 )
	elif k == 'gorget': b( ( 2, ), 4, 14 )
	elif n in ( 'besagew', 'kfan', 'cfan' ):
		L = np.maximum( f.d[ ..., 0 ] + f.d[ ..., 1 ], 1. ); a = f.X / L * 2 * np.pi; R_ = H_ + ( 2.5 if n == 'besagew' else 5. ); r = ( R_ - f.d[ ..., 3 ] ); f.rope( ( 3, ), pitch=5.6 )
		if n == 'besagew': f.stamp( rose(), 0, 0, ( R_ - 9.5 ) / 42., 1.2, at=( r * np.sin( a ), -r * np.cos( a ) ), halo=.8 )
		else: w = np.clip( ( r - 14 ) / 10, 0, 1 ) * ( 1 - smooth_step( f.d[ ..., 3 ], 9, 8 ) ) ; q = np.abs( np.sin( a * 7 ) ); f.H += ( q ** .6 - .6 ) * 1.5 * w; f.K = np.maximum( f.K, w * ( 1 - q ) ** 7 ); f.line( f.d[ ..., 3 ], 9.4, 1., .4, 1. ); f.stamp( rose(), 0, 0, .27, 1., at=( r * np.sin( a ), -r * np.cos( a ) ) )
	elif n == 'knee': f.rope( ( 2, 3 ) ); b( ( 2, 3 ), 9, 21 ); b( ( 0, 1 ), 6, 14 ); f.stamp( spray(), 0, H_ / 2 + 2, .92, 1.1, **UP, halo=1.4 )
	elif n == 'couter': f.rope( ( 2, 3 ) ); b( ( 2, 3 ), 9, 20 ); b( ( 0, 1 ), 6, 13 ); f.stamp( spray(), 0, H_ / 2 + 2, .78, 1., **UP, halo=1.2 )
	elif k in ( 'kl', 'cl' ): b( ( 2, 3 ), 4, 14 )
	elif n == 'cuisse': f.rope( ( 2, ) ); b( ( 2, ), 9, 25 ); b( ( 0, 1 ), 6, 17 ); b( ( 3, ), 6, 18 ); on = smooth_step( f.d[ ..., 2 ], 26, 26.5 ) * smooth_step( f.d[ ..., 3 ], 19, 19.5 ); f.panel( -.115 * W_, 32, keep=on )
	elif n == 'greave': f.rope( ( 2, 3 ) ); b( ( 2, 3 ), 9, 22 ); b( ( 0, 1 ), 6, 16 ); on = smooth_step( np.minimum( f.d[ ..., 2 ], f.d[ ..., 3 ] ), 23, 23.5 ); f.panel( 0, 28, keep=on, taper=lambda y: np.interp( y, ( 0, H_ ), ( 1.08, .78 ) ) )
	elif n == 'greaveb': f.rope( ( 2, 3 ) ); b( ( 2, 3 ), 9, 20 )
	elif k == 'sab' or n == 'heel': b( ( 3, ), 4, 13 ); f.line( f.d[ ..., 2 ], 4, .8, .3, 1. )
	elif n == 'rere': f.rope( ( 2, 3 ) ); b( ( 2, 3 ), 9, 21 ); b( ( 0, 1 ), 6, 15 ); f.panel( 0, 26, keep=smooth_step( np.minimum( f.d[ ..., 2 ], f.d[ ..., 3 ] ), 22, 22.5 ) )
	elif n == 'vambrace': f.rope( ( 2, ) ); b( ( 2, ), 9, 23 ); b( ( 3, ), 6, 18 ); on = smooth_step( f.d[ ..., 2 ], 24, 24.5 ) * smooth_step( f.d[ ..., 3 ], 19, 19.5 ); [ f.panel( W_ * x, 26, keep=on, taper=lambda y: np.interp( y, ( 0, H_ ), ( 1.1, .74 ) ) ) for x in ( 0., .25, -.25 ) ]
	elif n == 'cuff': f.rope( ( 2, ) ); b( ( 2, ), 9, 25 ); b( ( 3, ), 5, 17 ); [ f.stamp( spray(), W_ * x, 78, .72, .9, flip=1., rot=180, halo=1.2 ) for x in ( 0., .25, -.25 ) ]
	elif k == 'back': b( ( 2, 3 ), 3, 10 )
	elif n == 'skull':
		b( ( 2, 3 ), 6, 20 ); b( ( 0, 1 ), 6, 17 ); on = smooth_step( np.minimum.reduce( [ f.d[ ..., i ] for i in range( 4 ) ] ), 21, 21.5 ); [ f.panel( e * 34, 24, keep=on, taper=lambda y: np.interp( y, ( 0, H_ * .5, H_ ), ( .72, 1.1, .72 ) ) ) for e in ( 1, -1 ) ]
		w = 1 - smooth_step( np.abs( f.X ), 6., 7. ); c = np.abs( np.sin( np.pi * ( f.Y + np.abs( f.X ) * 1. ) / 7. ) ); f.H += .6 * w * ( c ** .55 - .5 ); f.K = np.maximum( f.K, w * ( 1 - c ) ** 5 ); [ f.stamp( spray(), e * 108, H_ * .47, .62, .9, rot=90 * e, halo=1.2 ) for e in ( 1, -1 ) ]
	elif n == 'brow': f.rope( ( 2, ), 5.5 ); b( ( 3, ), 5, 19 ); f.line( f.d[ ..., 2 ], 9, .8, .3, 1. )
	elif n == 'visor': f.rope( ( 2, 3 ), 5.5 ); b( ( 2, ), 8, 21 ); b( ( 3, ), 8, 19 ); b( ( 0, 1 ), 6, 14 )
	elif n == 'bevor': f.rope( ( 2, ) ); b( ( 2, ), 9, 24 ); b( ( 0, 1 ), 6, 15 ); on = smooth_step( f.d[ ..., 2 ], 25, 25.5 ); f.panel( 0, 26, keep=on )
	elif k == 'nape': b( ( 2, 3 ), 4, 14 )
	elif k == 'shsw': b( ( 0, 1, 2, 3 ) if W_ > 300 else ( 2, 3 ), 6, 22 )
	elif k == 'haute': f.rope( ( 0, 1, 3 ) ); b( ( 3, ), 9, 23 ); f.stamp( spray(), 0, H_ * .40, .8, .9, **UP, halo=1.2 )
	f.marks( .55 if k in ( 'back', 'pauldron', 'gorget' ) and n != 'back' else 1. )
def fan_( f, c, w, keep ):  # a panel whose middle line leans
	X = f.X; f.X = X - c( f.Y ); f.panel( 0, w, keep=keep ); f.X = X
def make( sheet, n=6144, out=None ):
	from concurrent.futures import ThreadPoolExecutor as TP
	a = sheet.draw( spec, n ); out = out or os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game/tex/knight_b.png' ); b = np.clip( a * 255 + .5, 0, 255 ).astype( np.uint8 ); cv2.imwrite( out, b[ ..., [ 2, 1, 0, 3 ] ], [ cv2.IMWRITE_PNG_COMPRESSION, 3 ] ); return a
if __name__ == '__main__':
	n = int( sys.argv[ 1 ] ) if len( sys.argv ) > 1 else 6144; sys.argv = sys.argv[ :1 ]; import knight, time; t = time.time(); m, s, _ = knight.build( False, True ); a = make( s.sheet, n ); print( f'{ time.time() - t:.0f} s', a.shape )
	v = np.stack( [ a[ ..., 0 ] * 2 - 1, -( a[ ..., 1 ] * 2 - 1 ), np.zeros( a.shape[ :2 ] ) ], -1 ); v[ ..., 2 ] = np.sqrt( np.clip( 1 - ( v ** 2 ).sum( -1 ), 0, 1 ) ); l = np.clip( v @ np.array( ( -.5, -.6, .62 ) ), 0, 1 ) ** 1.6; c = np.where( a[ ..., 2: 3 ] > .5, ( 80, 165, 215 ), ( 205, 205, 203 ) ) * ( .15 + 1.1 * l[ ..., None ] ) * ( 1 - .88 * a[ ..., 3: ] ); cv2.imwrite( os.environ[ 'W' ] + '/pic/sheet.png', c.clip( 0, 255 ).astype( np.uint8 ) )
	at = lambda q, z=1.: ( lambda c: cv2.imwrite( os.environ[ 'W' ] + f'/pic/pl_{ q }.png', c ) )( ( lambda g, d: cv2.imread( os.environ[ 'W' ] + '/pic/sheet.png' )[ int( ( g[ 'at' ][ 1 ] + g[ 'Y' ].min() ) * d ):int( ( g[ 'at' ][ 1 ] + g[ 'Y' ].max() ) * d ), int( ( g[ 'at' ][ 0 ] + g[ 'X' ].min() ) * d ):int( ( g[ 'at' ][ 0 ] + g[ 'X' ].max() ) * d ) ] )( s.sheet.ch[ q ], n / s.sheet.size ) ); [ at( q ) for q in ( 'breast', 'vambrace', 'pauldron0', 'knee', 'besagew', 'skull' ) ]
