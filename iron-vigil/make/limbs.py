# limbs.py : hands and shoes. Hand sizes from ANSUR II means ( length 193 / 180 mm, breadth 88 / 78 mm ); finger bones after Buryanov and Kotiuk 2010
from head import *
POSE = dict( run=( ( 38, 62, 34 ), ( 46, 68, 36 ), ( 52, 72, 38 ), ( 54, 70, 38 ), ( 26, 18, 22 ) ), open=( ( 6, 14, 8 ), ( 8, 16, 9 ), ( 12, 20, 10 ), ( 14, 22, 12 ), ( 30, 6, 6 ) ), cover=( ( 14, 26, 14 ), ( 16, 28, 14 ), ( 18, 30, 15 ), ( 16, 30, 16 ), ( 24, 10, 10 ) ), fist=( ( 76, 98, 52 ), ( 80, 100, 54 ), ( 82, 100, 55 ), ( 80, 98, 55 ), ( 18, 34, 40 ) ), half=( ( 14, 22, 12 ), ( 15, 24, 13 ), ( 17, 26, 14 ), ( 19, 28, 15 ), ( 24, 10, 10 ) ), phone=( ( 26, 40, 24 ), ( 34, 46, 26 ), ( 40, 48, 28 ), ( 46, 50, 28 ), ( 4, 2, 4 ) ) )
def hand( pose='run', sex='m', h=1.6, glove=0. ):  # left hand, mm: x where the palm looks, y toward the fingers, z toward the thumb. wrist at zero
	k = 1. if sex == 'm' else .92; b = ( 1. if sex == 'm' else .87 ) * ( 1 + glove ); c = Clay(); c.k = 7; g = POSE[ pose ]
	c.cone( ( 0, -46, 0 ), ( 0, -8, 1 ), 25 * b, 23.5 * b, k=0 ); c.q[ -1 ][ 4:10 ] = ( 0, -46, 6, 0, -8, 5 ); c.q[ -1 ][ 10:12 ] = 18 * b, 16 * b; c.cone( ( 0, -46, -8 ), ( 0, -8, -7 ), 18 * b, 16 * b, k=8 )  # wrist, wider than deep
	mc = [ ( 0, 88, 28 ), ( -1.5, 91, 9 ), ( -.5, 86, -10 ), ( 2, 78, -27 ) ]; ln = [ ( 44, 26, 20 ), ( 49, 30, 21 ), ( 45, 28, 21 ), ( 36, 21, 19 ) ]; rd = [ ( 9.8, 8.8, 7.9, 6.9 ), ( 10, 9, 8, 7 ), ( 9.6, 8.6, 7.6, 6.7 ), ( 8.6, 7.6, 6.9, 6 ) ]; fan = ( 5, 1, -4, -9 )
	for i in range( 4 ): m = np.array( mc[ i ], float ); c.cone( ( 1.5, 8, m[ 2 ] * .42 ), m * k + ( 2, 0, 0 ), 13 * b, 10.6 * b, k=9 )
	c.ball( ( 9 * b, 34 * k, 20 * b ), ( 13 * b, 27 * k, 14 * b ), k=8 ).ball( ( 9 * b, 40 * k, -19 * b ), ( 11 * b, 32 * k, 11 * b ), k=8 ).ball( ( 14 * b, 62 * k, 2 ), ( 5, 22, 18 ), k=8, op=1 )  # ball of the thumb, outer edge, hollow
	def finger( p, ln, rd, an, f, ax=None ):
		p = np.array( p, float ); a = 0.; f = np.radians( f )
		for j in range( 3 ): a += np.radians( an[ j ] ); d = np.array( ( np.sin( a ), np.cos( a ) * np.cos( f ), np.cos( a ) * np.sin( f ) ) ) if ax is None else ax( a ); q = p + d * ln[ j ] * k; c.cone( p, q - d * ( rd[ j + 1 ] * .6 * b if j == 2 else 0 ), rd[ j ] * b, rd[ j + 1 ] * b, k=1.6 if j else 5 ); p = q
	for i in range( 4 ): finger( np.array( mc[ i ] ) * ( 1, k, b ), ln[ i ], rd[ i ], g[ i ], fan[ i ] )
	o = np.radians( g[ 4 ][ 0 ] ); t0 = np.array( ( 7 * b, 20 * k, 19 * b ) ); d0 = norm( np.array( ( .30 + .5 * np.sin( o ), .86, .62 * np.cos( o ) ) ) ); t1 = t0 + d0 * 44 * k; bn = norm( np.array( ( .55, .45, -.62 ) ) ); c.cone( t0, t1, 14 * b, 11 * b, k=9 ); a1 = np.radians( g[ 4 ][ 1 ] ); d1 = norm( d0 * np.cos( a1 ) + bn * np.sin( a1 ) ); t2 = t1 + d1 * 33 * k; a2 = np.radians( g[ 4 ][ 2 ] ); d2 = norm( d1 * np.cos( a2 ) + bn * np.sin( a2 ) ); c.cone( t1, t2, 10.6 * b, 9.4 * b, k=2.5 ).cone( t2, t2 + d2 * 21 * k, 9.6 * b, 7.4 * b, k=1.6 )
	P, N, F = c.mesh( ( -60, -58, -70 ), ( 110, 215, 110 ), h ); return P, N, F, c
def shoe( kind='run', sex='m', S=1. ):  # left shoe as rings from heel to toe; metres, ankle joint over x = 0, z = 0, ground y = 0. -> parts ( name, P, uv, F )
	L = ( .295 if sex == 'm' else .262 ) * S; Wd = ( .052 if sex == 'm' else .045 ) * S; boot = kind in ( 'boot', 'high' ); th = dict( run=.026, boot=.030, high=.024, flat=.014 )[ kind ]; back = -.072 * S
	u = np.concatenate( [ np.linspace( 0, .12, 6 )[ :-1 ], np.linspace( .12, .86, 20 )[ :-1 ], 1 - .14 * ( 1 - np.linspace( 0, 1, 9 ) ) ** 1. ] ); I = lambda x, y: np.interp( u, x, y ); sm = lambda a: np.convolve( np.concatenate( [ a[ :1 ], a, a[ -1: ] ] ), ( .25, .5, .25 ), 'valid' )
	cap = np.sqrt( np.clip( 1 - ( ( .13 - np.minimum( u, .13 ) ) / .13 ) ** 2, 0, 1 ) ) * np.clip( 1 - ( ( np.maximum( u, .76 ) - .76 ) / .24 ) ** 2.5, 0, 1 ) ** .55; out = sm( I( ( 0, .15, .42, .68, .82, 1 ), ( .66, .68, .72, 1.0, .98, .93 ) ) ) * Wd * cap; inn = sm( I( ( 0, .15, .42, .68, .82, 1 ), ( .64, .64, .52, .86, .90, .84 ) ) ) * Wd * cap; z = back + u * L; lift = I( ( 0, .1, .6, .8, 1 ), ( .004, 0, 0, .004, .020 ) ) * S; tt = I( ( 0, .5, .75, 1 ), ( th + .008, th + .003, th, th * .85 ) ) * S; parts = []
	n = 15; an = np.linspace( 0, 2 * np.pi, 2 * n, endpoint=False )  # sole: a rounded slab
	P, uv = [], []
	for i in range( len( u ) ):
		c, s = np.cos( an ), np.sin( an ); q = np.sign( c ) * abs( c ) ** .35; w = np.where( c > 0, out[ i ], inn[ i ] ) + .004 * S; fl = .25 + .75 * min( 1, 3 * cap[ i ] ); y = lift[ i ] + tt[ i ] * ( .5 + .5 * fl * np.sign( s ) * abs( s ) ** .35 ); P.append( np.stack( [ q * w, y, np.full( len( an ), z[ i ] ) ], 1 ) ); uv.append( np.stack( [ np.full( len( an ), u[ i ] * L ), an / 6.283 * .16 ], 1 ) )
	P[ 0 ][ :, 2 ] += .0; parts.append( ( 'sole', *rings( P, uv ) ) )
	hh = I( ( 0, .10, .22, .30, .36, .50, .68, .80, .92, 1 ), ( .150, .155, .155, .150, .120, .092, .070, .060, .054, .044 ) if boot else ( .078, .080, .076, .078, .088, .078, .062, .054, .050, .040 ) ) * S; hh = sm( hh ); m = 2 * n; a2 = np.linspace( -.30, np.pi + .30, m ); P, uv = [], []; op = I( ( 0, .02, .32, .40, .5 ), ( 1, 1, 1, .0, 0 ) )
	for i in range( len( u ) ):
		c, s = np.cos( a2 ), np.sin( a2 ); w = np.where( c > 0, out[ i ], inn[ i ] ) * .97; ex = .62 if u[ i ] > .35 else .8; x = np.sign( c ) * abs( c ) ** ex * w; y = lift[ i ] + tt[ i ] * .8 + np.sign( s ) * abs( s ) ** ( .9 if u[ i ] > .35 else .55 ) * ( hh[ i ] - tt[ i ] * .8 ); lean = np.clip( y / hh[ i ], 0, 1 ) ** 2 * op[ i ]; x = x * ( 1 - .22 * lean ); zz = z[ i ] + ( .018 * S * lean if u[ i ] < .1 else 0 ); P.append( np.stack( [ x, y, np.broadcast_to( zz, x.shape ) ], 1 ) ); uv.append( np.stack( [ np.full( m, u[ i ] * L ), a2 * .055 ], 1 ) )
	parts.append( ( 'upper', *rings( P, uv, False ) ) ); lc = []
	for t in np.linspace( .37, .60, 6 if not boot else 7 ):  # laces
		h0 = np.interp( t, u, hh ) + .0015; w = np.interp( t, u, out ) * .46; lc.append( [ ( -w, h0 - .012 * S, back + t * L ), ( -w * .5, h0 - .001, back + t * L + .002 ), ( 0, h0 + .0025, back + t * L + .003 ), ( w * .5, h0 - .001, back + ( t + .01 ) * L ), ( w, h0 - .012 * S, back + ( t + .012 ) * L ) ] )
	Q, U, G, k = [], [], [], 0
	for l in lc: q, uu, g = rope( np.array( l ), .0032 * S, 5 ); Q.append( q ); U.append( uu ); G.append( g + k ); k += len( q )
	parts.append( ( 'lace', np.concatenate( Q ), np.concatenate( U ), np.concatenate( G ) ) ); return parts
def rings( P, uv, closed=True ):  # joins rings of points into a skin
	n = len( P[ 0 ] ); P, uv = np.concatenate( P ), np.concatenate( uv ); r = len( P ) // n; i = np.arange( r - 1 )[ :, None ] * n; j = np.arange( n if closed else n - 1 )[ None ]; a, b = i + j, i + ( j + 1 ) % n; F = np.concatenate( [ np.stack( [ a, a + n, b ], -1 ).reshape( -1, 3 ), np.stack( [ b, a + n, b + n ], -1 ).reshape( -1, 3 ) ] ); c = P.mean( 0 ); t = P[ F ]; g = np.cross( t[ :, 1 ] - t[ :, 0 ], t[ :, 2 ] - t[ :, 0 ] ); F = F[ :, ::-1 ] if ( g * ( t.mean( 1 ) - c ) ).sum() < 0 else F; return P, uv, F
def rope( p, r, n=6 ): t = norm( np.gradient( p, axis=0 ) ); a = norm( np.cross( t, ( 0.02, 1., .03 ) ) ); b = np.cross( t, a ); an = np.linspace( 0, 2 * np.pi, n, endpoint=False ); s = np.concatenate( [ [ 0 ], np.cumsum( np.linalg.norm( np.diff( p, axis=0 ), axis=1 ) ) ] ); r = np.broadcast_to( r, ( len( p ), ) ); return rings( [ p[ i ] + r[ i ] * ( np.cos( an )[ :, None ] * a[ i ] + np.sin( an )[ :, None ] * b[ i ] ) for i in range( len( p ) ) ], [ np.stack( [ np.full( n, s[ i ] ), an * r[ i ] ], 1 ) for i in range( len( p ) ) ] )
if __name__ == '__main__':
	W = os.environ[ 'W' ]; th = []; sk = ( .50, .34, .26 )
	for i, p in enumerate( POSE ): P, N, F, c = hand( p ); Q, G = simple( P, F, 2400 ); print( p, len( F ), '->', len( Q ) ); q = np.stack( [ Q[ :, 2 ], Q[ :, 1 ], Q[ :, 0 ] * -1 ], 1 ) / 1000 + ( i * .2 - .4, 0, 0 ); th.append( tri( q, G, sk, .5 ) ); q = np.stack( [ -Q[ :, 2 ], Q[ :, 1 ], Q[ :, 0 ] ], 1 ) / 1000 + ( i * .2 - .4, -.27, 0 ); th.append( tri( q, G, sk, .5 ) )
	a = look( th, ( 0, -.02, 2.2 ), ( 0, -.02, 0 ), 15.5, 1200, 640, 40, sun=( -.8, .9, .8 ), floor=False ); th = []
	for i, ( k, sx ) in enumerate( ( ( 'run', 'm' ), ( 'boot', 'm' ), ( 'high', 'f' ), ( 'flat', 'f' ) ) ):
		for n, P, uv, F in shoe( k, sx ): c, s = np.cos( .9 ), np.sin( .9 ); X = P @ np.array( [ ( c, 0, -s ), ( 0, 1, 0 ), ( s, 0, c ) ] ); th.append( tri( X + ( i * .32 - .5, 0, 0 ), F, dict( sole=( .55, .54, .5 ), upper=( .07, .08, .10 ), lace=( .6, .6, .6 ) )[ n ], .6 ) )
	b = look( th, ( 0, .55, 2.2 ), ( 0, .05, 0 ), 17, 1200, 420, 40, sun=( -.8, .9, .8 ) ); cv2.imwrite( W + '/pic/limbs.png', np.vstack( [ a, b ] ) )
