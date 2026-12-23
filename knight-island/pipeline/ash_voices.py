# ash_voices.py <folder with z*.wav from the voice service> <game/snd> : human sounds, burnt: slowed, doubled an octave down, torn, with crackle in the throat
import sys, wave, numpy as np; from scipy.signal import butter, sosfilt, resample
A, O = sys.argv[ 1:3 ]; SR = 44100; rng = np.random.default_rng( 4 )
def cut( f, least=.18, most=3. ):
	d = open( f, 'rb' ).read(); y = np.frombuffer( d[ 44:44 + ( len( d ) - 44 ) // 2 * 2 ], '<i2' ) / 32768; n = 441; e = np.array( [ np.sqrt( ( y[ i:i + 2 * n ] ** 2 ).mean() ) for i in range( 0, len( y ) - 2 * n, n ) ] ); on = e > .010; i = 0; R = []
	while i < len( on ):
		if not on[ i ]: i += 1; continue
		j = i
		while j < len( on ) and on[ j:j + 9 ].any(): j += 1
		if least < ( j - i ) * n / SR: R.append( y[ max( 0, i - 1 ) * n:min( j + 4, i + int( most * SR / n ) ) * n ].copy() )
		i = j
	return R
speed = lambda y, k: resample( y, int( len( y ) / k ) )
def stretch( y, k ):  # longer or shorter, the same pitch
	n = 2048; h = n // 4; w = np.hanning( n ); out = np.zeros( int( len( y ) * k ) + 2 * n ); nor = np.zeros_like( out ); p = 0; prev = 0
	while p < len( y ) * k - n:
		q = int( p / k ); best = q
		if p: r0 = out[ p:p + h ]; c = range( max( 0, q - 300 ), min( len( y ) - n, q + 300 ), 12 ); best = max( c, key=lambda s: float( ( y[ s:s + h ] * r0 ).sum() ), default=q )
		g = y[ best:best + n ]
		if len( g ) < n: break
		out[ p:p + n ] += g * w; nor[ p:p + n ] += w; p += h
	return out[ :p + h ] / np.maximum( nor[ :p + h ], .3 )
def burn( y, low, grit, crack, air ):
	y = y / ( np.abs( y ).max() + 1e-9 ); a = speed( y, low ); b = stretch( speed( y, low * .5 ), .5 ); m = min( len( a ), len( b ) ); s = a[ :m ] * .75 + b[ :m ] * .65; env = np.abs( s ); env = sosfilt( butter( 1, 18, 'low', fs=SR, output='sos' ), env ); t = np.arange( m ) / SR
	fl = .5 + .5 * np.sign( np.sin( 2 * np.pi * np.cumsum( 34 + 10 * np.sin( 2 * np.pi * 1.7 * t ) + rng.normal( 0, 5, m ) ) / SR ) ); fl = sosfilt( butter( 1, 400, 'low', fs=SR, output='sos' ), fl ); s = s * ( 1 - grit * .55 * fl ); s = np.tanh( s * ( 1.5 + 3 * grit ) )
	no = rng.normal( 0, 1, m ); no = sosfilt( butter( 2, [ 900, 5200 ], 'band', fs=SR, output='sos' ), no ); s += no * env * air * 2.2; ck = ( rng.random( m ) < 60 / SR ) * rng.normal( 0, 1, m ); ck = sosfilt( butter( 2, [ 1400, 6500 ], 'band', fs=SR, output='sos' ), ck ); s += ck * env * crack * 9
	s = sosfilt( butter( 1, [ 90, 7000 ], 'band', fs=SR, output='sos' ), s ); r = np.zeros( m + 5000 ); r[ :m ] = s
	for d, v in ( ( 310, .3 ), ( 890, .2 ), ( 1730, .13 ), ( 3100, .08 ) ): r[ d:d + m ] += s * v
	k = min( 6000, len( r ) // 3 ); r[ -k: ] *= np.linspace( 1, 0, k ); r[ :300 ] *= np.linspace( 0, 1, 300 ); return r / np.abs( r ).max() * .62
J = dict( ash_breath=( ( 'z0', 'z1', 'z9' ), .80, .5, .8, .5, 8 ), ash_call=( ( 'z2', 'z8', 'z3' ), .86, .7, .7, .25, 8 ), ash_scream=( ( 'z4', 'z5' ), .92, .8, .5, .35, 3 ), ash_roar=( ( 'z3', 'z2' ), .52, .8, .6, .2, 3 ), ash_hit=( ( 'z6', ), .84, .6, .6, .2, 5 ), ash_die=( ( 'z7', 'z9' ), .78, .6, 1., .5, 4 ) )
for n, ( src, low, gr, cr, air, most ) in J.items():
	L = [ c for f in src for c in cut( f'{ A }/{ f }.wav', .14 if n == 'ash_hit' else .35 ) ]; L = sorted( L, key=lambda c: -np.abs( c ).max() * min( len( c ), SR ) )[ :most ]
	for i, c in enumerate( L ): r = burn( c, low, gr, cr, air ); w = wave.open( f'{ O }/{ n }_{ i }.wav', 'wb' ); w.setparams( ( 1, 2, SR, 0, 'NONE', '' ) ); w.writeframes( ( r * 32767 ).astype( '<i2' ).tobytes() ); w.close()
	print( n, [ round( len( c ) / SR / low, 2 ) for c in L ] )
# a heavy blow on the street
for i in range( 2 ):
	m = int( SR * 1.1 ); t = np.arange( m ) / SR; s = np.sin( 2 * np.pi * ( 52 * t + 9 * ( 1 - np.exp( -t * 18 ) ) ) ) * np.exp( -t * 7 ); no = sosfilt( butter( 2, [ 70, 900 - 200 * i ], 'band', fs=SR, output='sos' ), rng.normal( 0, 1, m ) ) * np.exp( -t * 11 ); de = sosfilt( butter( 2, [ 700, 5000 ], 'band', fs=SR, output='sos' ), rng.normal( 0, 1, m ) * ( rng.random( m ) < .02 ) ) * np.exp( -np.abs( t - .12 ) * 7 ); s = np.tanh( ( s * 1.2 + no * 1.6 + de * 1.5 ) * 1.6 ); s /= np.abs( s ).max(); w = wave.open( f'{ O }/ash_slam_{ i }.wav', 'wb' ); w.setparams( ( 1, 2, SR, 0, 'NONE', '' ) ); w.writeframes( ( s * .8 * 32767 ).astype( '<i2' ).tobytes() ); w.close()
