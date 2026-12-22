# Every sound in the game, made here from noise, resonators and simple voices. No recordings.
import numpy as np, os, wave
from numpy.fft import rfft, irfft, rfftfreq
SR = 44100; OUT = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game/snd/' ); os.makedirs( OUT, exist_ok=True ); g = np.random.default_rng( 5 )
T = lambda s: np.arange( int( s * SR ) ) / SR
white = lambda s: g.standard_normal( int( s * SR ) )
def shape( x, f ): F = rfftfreq( len( x ), 1 / SR ); return irfft( rfft( x ) * f( np.maximum( F, 1 ) ), len( x ) )
def band( x, lo, hi, n=2 ): return shape( x, lambda F: 1 / np.sqrt( 1 + ( lo / F ) ** ( 2 * n ) ) / np.sqrt( 1 + ( F / hi ) ** ( 2 * n ) ) )
def tilt( x, db ): return shape( x, lambda F: ( np.maximum( F, 30 ) / 1000 ) ** ( db / 6.02 ) )
def env( t, a, d, p=1. ): return np.minimum( t / max( a, 1e-5 ), 1 ) * np.exp( -np.maximum( t - a, 0 ) / d ) ** p
def modes( s, L, hit=.0006 ):  # struck body: [ frequency, decay, loudness ]
	t = T( s ); y = sum( a * np.sin( 2 * np.pi * f * t + g.uniform( 0, 6.3 ) ) * np.exp( -t / d ) for f, d, a in L ); return y * np.minimum( t / hit, 1 )
def slow( s, rate, lo=0., hi=1. ):  # a wandering value
	n = int( s * SR ); k = max( 4, int( s * rate ) ); p = g.random( k ); p = np.append( p, p[ 0 ] ); x = np.linspace( 0, k, n, endpoint=False ); i = x.astype( int ); f = x - i; f = f * f * ( 3 - 2 * f ); return lo + ( hi - lo ) * ( p[ i ] * ( 1 - f ) + p[ i + 1 ] * f )
def room( x, s=.5, wet=.2, dull=3500 ): n = int( s * 1.2 * SR ); ir = band( g.standard_normal( n ), 120, dull ) * np.exp( -np.arange( n ) / SR / ( s / 5 ) ); ir /= np.sqrt( ( ir ** 2 ).sum() ); N = len( x ) + n; y = irfft( rfft( x, N ) * rfft( ir, N ), N ); y[ :len( x ) ] += x / max( wet, 1e-3 ); return y * wet
def put( y, x, at, k=1. ): i = int( at * SR ); m = min( len( x ), len( y ) - i ); y[ i:i + m ] += x[ :m ] * k if m > 0 else 0
def loop( x, f=1.2 ): n = int( f * SR ); w = np.sin( np.linspace( 0, np.pi / 2, n ) ); y = x[ :-n ].copy(); y[ :n ] = y[ :n ] * w + x[ -n: ] * w[ ::-1 ]; return y
def save( n, x, peak=.8 ):
	x = np.nan_to_num( x ); x = x - x.mean(); x = x / max( np.abs( x ).max(), 1e-9 ) * peak
	if not n.endswith( '_loop' ): k = min( len( x ) // 4, int( .012 * SR ) ); x[ -k: ] *= np.linspace( 1, 0, k )
	w = wave.open( OUT + n + '.wav', 'wb' ); w.setnchannels( 1 ); w.setsampwidth( 2 ); w.setframerate( SR ); w.writeframes( ( x * 32767 ).astype( '<i2' ).tobytes() ); w.close()
# ---- air and water
s = 14; w = tilt( white( s ), -7 ); y = np.zeros( len( w ) )
for lo, hi, r in ( ( 60, 260, .5 ), ( 200, 620, .8 ), ( 500, 1300, 1.1 ) ): y += band( w, lo, hi ) / band( w, lo, hi ).std() * slow( s, r, .15, 1 ) ** 1.6 * ( 1, .55, .22 )[ ( lo > 100 ) + ( lo > 300 ) ]
save( 'wind_loop', loop( y ) )
y = band( white( s ), 1800, 9000 ) * slow( s, 1.4, .1, 1 ) ** 2 + .5 * band( white( s ), 900, 3000 ) * slow( s, 1., .1, 1 ) ** 2; save( 'leaves_loop', loop( y * slow( s, 9, .7, 1 ) ) )
def drops( s, per, lo, hi, dlo, dhi ):
	y = np.zeros( int( s * SR ) )
	for _ in range( int( s * per ) ):
		f, d = np.exp( g.uniform( np.log( lo ), np.log( hi ) ) ), g.uniform( dlo, dhi ); t = T( min( d * 6, .12 ) ); put( y, np.sin( 2 * np.pi * f * t * ( 1 + 1.6 * t / d * .12 ) ) * np.exp( -t / d ) * np.minimum( t / .0008, 1 ), g.uniform( 0, s - .13 ), g.random() ** 3 )
	return y
y = band( white( s ), 350, 3200 ); y = y / y.std() * .35 + drops( s, 420, 350, 2200, .004, .022 ) * 1.6; save( 'stream_loop', loop( y ) )
y = tilt( white( s ), -3.5 ); y = band( y, 90, 7000 ); save( 'falls_loop', loop( y * slow( s, 3, .85, 1 ) + drops( s, 200, 250, 1200, .006, .02 ) * y.std() * 2 ) )
s = 24; y = np.zeros( int( s * SR ) )
for c in range( 5 ):  # swell comes, breaks, draws back over the sand
	t = T( 8.5 ); up = np.clip( t / 2.6, 0, 1 ) ** 2.2; e = up * np.exp( -np.maximum( t - 2.7, 0 ) / 1.3 ); hiss = np.clip( ( t - 2.4 ) / .5, 0, 1 ) * np.exp( -np.maximum( t - 2.9, 0 ) / 1.9 ); x = band( white( 8.5 ), 70, 420 ) * 5 * e + band( white( 8.5 ), 400, 2400 ) * 1.2 * e ** 1.5 + band( white( 8.5 ), 2200, 9500 ) * .55 * hiss; put( y, x, c * 4.55 + g.uniform( 0, .5 ), g.uniform( .7, 1 ) )
y += band( white( s ), 60, 900 ) * .5; save( 'sea_loop', loop( y, 2.5 ) )
s = 12; y = band( white( s ), 1200, 9500 ); y = y / y.std() * .5 + drops( s, 900, 1500, 7000, .001, .004 ) * 1.4; save( 'rain_loop', loop( y ) ); y = tilt( band( white( s ), 200, 9000 ), -2 ); save( 'downpour_loop', loop( y / y.std() * .5 + drops( s, 1400, 700, 5000, .001, .005 ) ) )
y = np.zeros( int( s * SR ) )
for _ in range( 340 ): d = g.uniform( .0008, .006 ); t = T( d * 8 ); put( y, band( g.standard_normal( len( t ) ), 700, 7000 ) * np.exp( -t / d ), g.uniform( 0, s - .1 ), g.random() ** 4 * 3 )
save( 'fire_loop', loop( y + band( white( s ), 60, 380 ) * slow( s, 7, .2, 1 ) * .5 ) )
y = np.zeros( int( s * SR ) )
for f, r, a in ( ( 4300, 2.1, 1 ), ( 4710, 1.7, .6 ), ( 3850, 2.6, .5 ) ):
	for k in range( int( s * r ) ):
		for j in range( 3 ): t = T( .03 ); put( y, np.sin( 2 * np.pi * f * t ) * np.sin( np.pi * t / .03 ) ** 2, k / r + j * .045, a )
save( 'crickets_loop', loop( y + band( white( s ), 3000, 6000 ) * .01 ), .4 )
for i in range( 3 ):
	s = 6.5; t = T( s ); y = band( white( s ), 25, 150 ) * 9 * ( env( t, .05, 1.5 ) + sum( env( np.maximum( t - q, 0 ), .06, .6 ) * ( t > q ) * g.uniform( .3, .8 ) for q in g.uniform( .3, 3, 5 ) ) ) + band( white( s ), 150, 900 ) * env( t, .02, .7 ) * 1.6
	if i == 0: y += band( white( s ), 900, 9000 ) * env( t, .001, .09 ) * 5
	save( 'thunder_%d' % i, y, .95 )
# ---- guns
for i in range( 3 ):
	s = 2.2; t = T( s ); y = band( white( s ), 700, 14000 ) * np.exp( -t / .008 ) * 2.4 + band( white( s ), 90, 1500 ) * np.exp( -t / .045 ) * 2.4 + np.sin( 2 * np.pi * ( 44 * t + 95 * .03 * ( 1 - np.exp( -t / .03 ) ) ) ) * np.exp( -t / .11 ) * 2.6; y = np.tanh( y * 1.5 ) + room( y, 1.9, .30, 1500 )[ :len( y ) ] * .5; put( y, band( y, 100, 900 ), .33, .10 ); save( 'shotgun_%d' % i, y, .97 )
for i in range( 2 ): s = 1.5; t = T( s ); y = band( white( s ), 1200, 15000 ) * np.exp( -t / .005 ) * 3 + band( white( s ), 180, 2200 ) * np.exp( -t / .03 ) * 1.9 + np.sin( 2 * np.pi * 74 * t ) * np.exp( -t / .06 ) * 1.7; y = np.tanh( y * 1.4 ) + room( y, 1.4, .26, 2000 )[ :len( y ) ] * .45; save( 'revolver_%d' % i, y, .93 )
def click( f, d=.012, n=.5 ): return modes( .12, [ ( f, d, 1 ), ( f * 1.61, d * .7, .6 ), ( f * 2.73, d * .5, .4 ), ( f * 4.1, d * .35, .3 ) ] ) + band( white( .12 ), 1500, 9000 ) * np.exp( -T( .12 ) / .003 ) * n
def seq( s, L ):
	y = np.zeros( int( s * SR ) )
	for at, x, k in L: put( y, x, at, k )
	return y
slide = lambda d: band( white( d ), 900, 6000 ) * np.sin( np.pi * T( d ) / d ) ** .7 * .16
save( 'pump', seq( .62, [ ( 0, slide( .16 ), 1 ), ( .13, click( 880 ), 1 ), ( .15, click( 1450 ), .7 ), ( .29, slide( .15 ), 1 ), ( .43, click( 720, .018 ), 1.2 ), ( .445, click( 1900 ), .7 ) ] ) ); save( 'shell_in', seq( .3, [ ( 0, slide( .10 ), .8 ), ( .09, click( 1250 ), .9 ), ( .13, click( 2100, .007 ), .6 ) ] ) ); save( 'dry', click( 1700, .009 ), .5 ); save( 'break', seq( .4, [ ( 0, click( 1300 ), .8 ), ( .12, click( 760, .02 ), 1 ), ( .2, slide( .1 ), .8 ) ] ) ); save( 'draw_gun', seq( .4, [ ( 0, slide( .22 ), 1 ), ( .22, click( 980 ), .5 ) ] ) )
for i in range( 3 ): f = g.uniform( 3300, 4600 ); save( 'case_%d' % i, seq( .7, [ ( q, modes( .3, [ ( f, .05, 1 ), ( f * 1.52, .03, .6 ), ( f * 2.31, .02, .4 ) ] ), k ) for q, k in ( ( 0, 1 ), ( .13, .55 ), ( .21, .32 ), ( .26, .2 ) ) ] ), .5 )
# ---- steel, wood, stone, flesh
def swish( s, f0, f1 ): t = T( s ); u = np.sin( np.pi * t / s ) ** 2.2; n = white( s ); return sum( band( n, f, f * 1.5 ) / band( n, f, f * 1.5 ).std() * np.exp( -( ( np.linspace( 0, 1, len( t ) ) - .5 ) * 2 * ( f - f0 ) / ( f1 - f0 ) ) ** 2 ) for f in np.linspace( f0, f1, 5 ) ) * u
for i in range( 3 ): save( 'swing_%d' % i, swish( .34 + i * .04, 420 + 60 * i, 1700 + 250 * i ), .6 )
for i in range( 4 ):
	f = g.uniform( 620, 980 ); R = [ 1, 1.51, 2.14, 2.83, 3.57, 4.42, 5.61, 7.05 ]; y = modes( 1.5, [ ( f * r * g.uniform( .98, 1.02 ), .42 / ( 1 + .35 * k ), 1 / ( 1 + .3 * k ) ) for k, r in enumerate( R ) ] ) + band( white( 1.5 ), 2000, 14000 ) * np.exp( -T( 1.5 ) / .006 ) * 2.2; save( 'clang_%d' % i, room( y, .5, .3 ), .8 )
for i in range( 4 ): save( 'armour_%d' % i, seq( .4, [ ( g.uniform( 0, .2 ), modes( .2, [ ( f, .018, 1 ), ( f * 1.43, .013, .7 ), ( f * 2.27, .009, .5 ) ] ), g.uniform( .3, 1 ) ) for f in g.uniform( 1100, 3400, 6 ) ] + [ ( 0, band( white( .3 ), 2500, 8000 ) * np.sin( np.pi * T( .3 ) / .3 ) ** 2 * .10, 1 ) ] ), .4 )
for i in range( 3 ): f = g.uniform( 150, 230 ); save( 'chop_%d' % i, modes( .5, [ ( f, .055, 1.2 ), ( f * 2.4, .035, .8 ), ( f * 4.3, .018, .6 ), ( f * 7.9, .008, .5 ) ] ) + band( white( .5 ), 600, 6000 ) * np.exp( -T( .5 ) / .011 ) * 1.4, .9 )
for i in range( 3 ): f = g.uniform( 1500, 2600 ); save( 'stone_%d' % i, modes( .4, [ ( f, .012, 1 ), ( f * 1.73, .008, .8 ), ( f * .41, .02, .7 ) ] ) + band( white( .4 ), 900, 11000 ) * np.exp( -T( .4 ) / .013 ) * 1.2 + band( white( .4 ), 2500, 9000 ) * np.exp( -T( .4 ) / .09 ) * .12, .8 )
for i in range( 3 ): save( 'dirt_%d' % i, band( white( .45 ), 60, 500 ) * np.exp( -T( .45 ) / .035 ) * 3 + band( white( .45 ), 900, 6000 ) * np.exp( -T( .45 ) / .07 ) * .4, .8 )
for i in range( 2 ): save( 'thump_%d' % i, band( white( .4 ), 50, 420 ) * np.exp( -T( .4 ) / .04 ) * 3 + band( white( .4 ), 800, 3500 ) * np.exp( -T( .4 ) / .012 ), .8 )
save( 'ricochet', ( lambda t: np.sin( 2 * np.pi * np.cumsum( 3600 * np.exp( -t / .5 ) + 900 ) / SR ) * np.exp( -t / .16 ) + band( white( .8 ), 1500, 12000 ) * np.exp( -t / .006 ) * 2 )( T( .8 ) ), .5 )
def crack( s, n, spread, f=1. ): return seq( s, [ ( g.random() ** 1.6 * spread, band( g.standard_normal( 3000 ), 300 * f, 5500 * f ) * np.exp( -np.arange( 3000 ) / SR / g.uniform( .003, .018 ) ), g.uniform( .2, 1 ) ) for _ in range( n ) ] )
for i in range( 2 ): save( 'crack_%d' % i, crack( 1.3, 26, 1. ), .9 )
def creak( s ): t = T( s ); f = 70 + 60 * t / s + 25 * slow( s, 5 ); ph = np.cumsum( f ) / SR; pulse = np.exp( -( ( ph % 1 ) * 9 ) ); return shape( pulse * slow( s, 9, .2, 1 ), lambda F: 1 / ( 1 + ( ( F - 620 ) / 160 ) ** 2 ) + .6 / ( 1 + ( ( F - 1450 ) / 260 ) ** 2 ) )
save( 'creak', creak( 2.6 ) * np.sin( np.pi * T( 2.6 ) / 2.6 ), .7 )
s = 4.; t = T( s ); y = band( white( s ), 900, 8000 ) * ( np.clip( t / 1.1, 0, 1 ) ** 3 * np.exp( -np.maximum( t - 1.15, 0 ) / .5 ) ) * .9; put( y, band( white( 2 ), 28, 180 ) * np.exp( -T( 2 ) / .28 ) * 12, 1.1 ); put( y, crack( 1.6, 60, 1.2 ), 1.0, 1. ); save( 'treefall', room( y, 1.2, .3 ), .97 )
# ---- splashes and steps
for i in range( 3 ): s = .7; t = T( s ); save( 'plop_%d' % i, seq( s, [ ( .0, band( white( .3 ), 700, 6000 ) * np.exp( -T( .3 ) / .03 ), .8 ), ( .035, ( lambda q: np.sin( 2 * np.pi * np.cumsum( ( 330 + 90 * i ) * ( 1 + 5 * q ) ) / SR ) * np.exp( -q / .05 ) )( T( .3 ) ), 1. ) ] ) + drops( s, 60, 600, 2600, .004, .015 ) * np.exp( -t / .2 ) * .6, .7 )
for i in range( 2 ): s = 1.9; t = T( s ); save( 'splash_%d' % i, band( white( s ), 180, 2600 ) * env( t, .02, .22 ) * 2.6 + band( white( s ), 1600, 9000 ) * env( t, .06, .42 ) + drops( s, 260, 500, 3000, .004, .02 ) * np.exp( -t / .6 ) * 1.3, .9 )
def step( lo, hi, d, heel, grit, m=1. ): t = T( .32 ); return band( white( .32 ), 50, 260 ) * np.exp( -t / .03 ) * 3 * heel + band( white( .32 ), lo, hi ) * ( env( t, .008, d ) + .5 * env( np.maximum( t - .085, 0 ), .012, d * .8 ) * ( t > .085 ) ) * m + crack( .32, grit, .16, 1.3 )[ :len( t ) ] * .5
for n, a in dict( grass=( 1500, 7000, .035, .7, 3 ), leaves=( 1800, 9500, .05, .6, 14 ), sand=( 700, 4200, .055, .8, 0 ), soil=( 500, 3400, .03, 1.1, 5 ), stone=( 1600, 9000, .010, 1.0, 2 ), wood=( 300, 2200, .014, 1.6, 1 ) ).items():
	for i in range( 4 ): y = step( *a ); y = y + modes( .32, [ ( g.uniform( 130, 190 ), .05, 1.4 ), ( 410, .03, .7 ) ] ) if n == 'wood' else y; save( 'step_%s_%d' % ( n, i ), y, .55 )
for i in range( 4 ): s = .5; t = T( s ); save( 'step_water_%d' % i, band( white( s ), 350, 4200 ) * env( t, .015, .07 ) + drops( s, 120, 500, 2400, .004, .016 ) * np.exp( -t / .14 ) * 1.4, .6 )
save( 'cloth', band( white( .3 ), 700, 4500 ) * np.sin( np.pi * T( .3 ) / .3 ) ** 2, .25 ); save( 'flaps', seq( 1.2, [ ( k * .13, band( white( .1 ), 150, 1800 ) * np.sin( np.pi * T( .1 ) / .1 ) ** 1.5, 1 - k * .07 ) for k in range( 8 ) ] ), .5 ); save( 'tick', modes( .05, [ ( 1900, .006, 1 ), ( 3100, .004, .4 ) ] ), .3 ); save( 'ignite', band( white( .9 ), 120, 2600 ) * env( T( .9 ), .10, .20 ), .6 ); save( 'sizzle', band( white( 1.6 ), 2500, 12000 ) * env( T( 1.6 ), .03, .45 ), .5 )
# ---- voices: a buzzing source through moving formants
def voice( s, f, F, breath=.05, bw=90, rough=0. ):
	n = int( s * SR ); u = np.linspace( 0, 1, n ); p = np.interp( u, *zip( *f ) ); p = p * ( 1 + .006 * slow( s, 30, -1, 1 ) + rough * slow( s, 90, -1, 1 ) ); ph = 2 * np.pi * np.cumsum( p ) / SR; y = np.zeros( n )
	for k in range( 1, 40 ):
		q = p * k
		if q.min() > SR / 2.2: break
		a = sum( A / ( 1 + ( ( q - np.interp( u, [ 0, .5, 1 ], c ) ) / ( bw * ( 1 + i * .8 ) ) ) ** 2 ) for i, ( c, A ) in enumerate( F ) ) + .03 / k; y += a * np.sin( k * ph + k * k * .3 ) * ( q < SR / 2.2 )
	nz = sum( A * band( white( s )[ :n ], min( c ) * .85, max( c ) * 1.15 ) for c, A in F ); return y + breath * nz * 3
hull = lambda s, a, r: ( lambda t: np.minimum( t / a, 1 ) * np.minimum( ( s - t ) / r, 1 ).clip( 0 ) )( T( s ) )
for i in range( 2 ): s = 4.6; b = 1 + .12 * i; save( 'howl_%d' % i, room( voice( s, [ ( 0, 300 * b ), ( .12, 520 * b ), ( .3, 610 * b ), ( .62, 590 * b ), ( .85, 480 * b ), ( 1, 330 * b ) ], [ ( ( 480, 640, 420 ), 1 ), ( ( 1050, 1250, 950 ), .3 ) ], .02, 170 ) * hull( s, .5, 1.1 ), 2.4, .35, 1600 ), .8 )
save( 'growl', voice( 1.5, [ ( 0, 62 ), ( .5, 74 ), ( 1, 58 ) ], [ ( ( 380, 460, 380 ), 1 ), ( ( 1100, 1250, 1100 ), .5 ) ], .25, 130, .09 ) * hull( 1.5, .2, .4 ) * slow( 1.5, 26, .3, 1 )[ :len( T( 1.5 ) ) ], .7 ); save( 'snap', seq( .5, [ ( 0, voice( .3, [ ( 0, 130 ), ( .3, 260 ), ( 1, 120 ) ], [ ( ( 600, 900, 500 ), 1 ), ( ( 1500, 1900, 1300 ), .6 ) ], .3, 160, .1 ) * hull( .3, .02, .12 ), 1 ), ( .2, click( 900, .006, 1 ), .4 ) ] ), .8 ); save( 'yelp', voice( .45, [ ( 0, 500 ), ( .2, 980 ), ( 1, 420 ) ], [ ( ( 900, 1300, 800 ), 1 ), ( ( 2300, 2600, 2000 ), .4 ) ], .06, 260 ) * hull( .45, .02, .25 ), .6 )
save( 'bark', voice( .42, [ ( 0, 260 ), ( .18, 420 ), ( 1, 190 ) ], [ ( ( 700, 1000, 600 ), 1 ), ( ( 1700, 2000, 1500 ), .6 ) ], .5, 220, .10 ) * hull( .42, .015, .22 ), .8 )
for i in range( 3 ): N = 3 + i; save( 'gull_%d' % i, seq( N * .42 + .5, [ ( k * .4, voice( .38, [ ( 0, 820 ), ( .25, 1320 - 40 * k ), ( .7, 1150 - 40 * k ), ( 1, 760 ) ], [ ( ( 1500, 2300, 1500 ), 1 ), ( ( 3400, 3900, 3200 ), .5 ) ], .06, 420, .02 ) * hull( .38, .03, .12 ), 1 - .1 * k ) for k in range( N ) ] ), .7 )
for i in range( 2 ): save( 'raven_%d' % i, seq( 1.6, [ ( k * .5, voice( .34, [ ( 0, 310 ), ( .3, 350 ), ( 1, 270 ) ], [ ( ( 1050, 1250, 1000 ), 1 ), ( ( 2100, 2300, 2000 ), .7 ) ], .35, 200, .13 ) * hull( .34, .02, .12 ), 1 ) for k in range( 2 + i ) ] ), .7 )
save( 'owl', voice( 1.7, [ ( 0, 1500 ), ( .3, 2300 ), ( .8, 2100 ), ( 1, 1300 ) ], [ ( ( 2100, 2600, 2000 ), 1 ), ( ( 4100, 4500, 3900 ), .6 ) ], .8, 900, .10 ) * hull( 1.7, .25, .4 ), .5 ); save( 'frog', seq( .9, [ ( k * .30, voice( .2, [ ( 0, 190 ), ( .6, 240 ), ( 1, 220 ) ], [ ( ( 600, 900, 1100 ), 1 ), ( ( 1900, 2200, 2300 ), .6 ) ], .1, 180, .05 ) * hull( .2, .02, .05 ) * ( .5 + .5 * np.sign( np.sin( 2 * np.pi * 42 * T( .2 ) ) ) ), 1 ) for k in range( 3 ) ] ), .45 ); save( 'duck', seq( 1.4, [ ( k * .24, voice( .17, [ ( 0, 210 ), ( .4, 250 ), ( 1, 190 ) ], [ ( ( 900, 1250, 1000 ), 1 ), ( ( 2300, 2500, 2200 ), .8 ) ], .1, 160, .04 ) * hull( .17, .02, .06 ), 1 - k * .13 ) for k in range( 5 ) ] ), .5 ); save( 'pheasant', seq( .9, [ ( 0, voice( .22, [ ( 0, 700 ), ( .4, 980 ), ( 1, 720 ) ], [ ( ( 1500, 1900, 1500 ), 1 ), ( ( 3000, 3300, 3000 ), .7 ) ], .3, 300, .1 ) * hull( .22, .01, .08 ), 1 ), ( .27, voice( .3, [ ( 0, 760 ), ( .3, 900 ), ( 1, 600 ) ], [ ( ( 1400, 1800, 1300 ), 1 ), ( ( 2900, 3200, 2800 ), .7 ) ], .3, 300, .1 ) * hull( .3, .01, .12 ), .9 ) ] ), .6 )
save( 'peck', seq( .9, [ ( k * .055 * ( 1 + k * .004 ), modes( .06, [ ( 1050, .008, 1 ), ( 1900, .005, .6 ) ] ), 1 - abs( k - 5 ) * .06 ) for k in range( 13 ) ] ), .6 )
def song( P, base ):  # whistles: [ start, length, from, to, wobble ]
	s = max( p[ 0 ] + p[ 1 ] for p in P ) + .1; y = np.zeros( int( s * SR ) )
	for a, d, f0, f1, wb in P: t = T( d ); f = base * ( f0 + ( f1 - f0 ) * t / d ) * ( 1 + wb * np.sin( 2 * np.pi * 28 * t ) ); ph = 2 * np.pi * np.cumsum( f ) / SR; put( y, ( np.sin( ph ) + .08 * np.sin( 2 * ph ) ) * np.sin( np.pi * t / d ) ** .8, a )
	return y
for i in range( 6 ):
	P, a = [], 0.
	for _ in range( g.integers( 4, 9 ) ): d = g.uniform( .05, .22 ); P.append( ( a, d, g.uniform( .7, 1.3 ), g.uniform( .7, 1.3 ), g.choice( [ 0, 0, .03, .08 ] ) ) ); a += d + g.uniform( .02, .13 )
	save( 'song_%d' % i, room( song( P, g.uniform( 2600, 4600 ) ), .8, .3, 5000 ), .4 )
for i in range( 2 ): save( 'breath_%d' % i, band( white( .6 ), 500, 2800 ) * np.sin( np.pi * T( .6 ) / .6 ) ** 2, .2 ); save( 'grunt_%d' % i, voice( .26, [ ( 0, 118 + 10 * i ), ( .3, 150 + 12 * i ), ( 1, 96 ) ], [ ( ( 520, 640, 480 ), 1 ), ( ( 1150, 1250, 1050 ), .4 ) ], .25, 110, .03 ) * hull( .26, .02, .13 ), .5 )
print( len( os.listdir( OUT ) ), 'sounds', sum( os.path.getsize( OUT + f ) for f in os.listdir( OUT ) ) // 1024, 'KB' )
