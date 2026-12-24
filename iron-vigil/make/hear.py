# hear.py : everything the opening film lets you hear, laid on its pictures: voices, real recordings, the score -> $W/snd/film.wav
import os, sys, glob, wave, numpy as np
from notes import load, SR; from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly, fftconvolve
W = os.environ[ 'W' ]; L = 134.; N = int( L * SR ); rng = np.random.default_rng( 3 ); B = { b: np.zeros( ( N + 12 * SR, 2 ) ) for b in ( 'street', 'voice', 'world', 'steel' ) }; memo = {}; db = lambda x: 10 ** ( x / 20 )
def filt( x, hp=0, lp=0, n=2 ):
	if hp: x = sosfiltfilt( butter( n, hp, 'high', fs=SR, output='sos' ), x, axis=0 )
	if lp: x = sosfiltfilt( butter( n, lp, 'low', fs=SR, output='sos' ), x, axis=0 )
	return x
def rec( i, a=0., b=None, rms=-24., hp=0, lp=0, speed=1. ):  # a piece of a recording, brought to a loudness ( of its loud parts )
	k = str( i ); memo.setdefault( k, None )
	if memo[ k ] is None: memo[ k ] = load( k )
	x = memo[ k ][ int( a * SR ):None if b is None else int( b * SR ) ].copy()
	if speed != 1.: x = resample_poly( x, 100, int( round( 100 * speed ) ), axis=0 )
	x = filt( x, hp, lp ); m = ( x ** 2 ).mean( 1 ); q = np.convolve( m, np.ones( 2400 ) / 2400, 'same' ); lv = np.sqrt( np.mean( np.sort( q )[ -max( 1, len( q ) // 3 ): ] ) + 1e-12 ); return x * db( rms ) / lv
def lay( bus, x, t, pan=0., i=.01, o=.05, g=0., shape=None ):  # shape: [ ( second after t, dB ), ... ]
	x = x.copy(); n = len( x ); e = np.arange( n ) / SR; w = np.clip( e / max( i, 1e-4 ), 0, 1 ) * np.clip( ( n / SR - e ) / max( o, 1e-4 ), 0, 1 )
	if shape: w = w * db( np.interp( e, [ p[ 0 ] for p in shape ], [ p[ 1 ] for p in shape ] ) )
	x *= w[ :, None ] * db( g ) * np.array( ( np.cos( ( pan + 1 ) * np.pi / 4 ), np.sin( ( pan + 1 ) * np.pi / 4 ) ) ) * 1.4142; s = int( t * SR ); d = B[ bus ]; c = max( 0, -s ); s = max( s, 0 ); x = x[ c:c + len( d ) - s ]; d[ s:s + len( x ) ] += x
def bed( bus, src, t0, t1, rms, a=0., x=1.2, **k ):  # a recording that goes on as long as it is needed; its ends crossed
	fl = { q: k.pop( q ) for q in ( 'hp', 'lp', 'speed' ) if q in k }; s = rec( src, a, None, rms, **fl ); m = int( x * SR ); s = s[ int( .1 * SR ):len( s ) - int( .3 * SR ) ]; n = int( ( t1 - t0 ) * SR ); out = s.copy(); w = np.sin( np.linspace( 0, np.pi / 2, m ) )[ :, None ]
	while len( out ) < n: out = np.concatenate( [ out[ :-m ], out[ -m: ] * w[ ::-1 ] + s[ :m ] * w, s[ m: ] ] )
	lay( bus, out[ :n ], t0, **k )
def room( x, sec, wet, lo=250, hi=3500, pre=.012, seed=1 ):
	n = int( sec * SR ); t = np.arange( n ) / SR; ir = filt( np.random.default_rng( seed ).normal( size=( n, 2 ) ), lo, hi, 1 ) * np.exp( -6.9 * t / sec )[ :, None ] * np.clip( t / .008, 0, 1 )[ :, None ]; ir /= np.sqrt( ( ir ** 2 ).sum( 0 ) ); p = int( pre * SR ); x = np.concatenate( [ x, np.zeros( ( n + p, 2 ) ) ] ); w = np.stack( [ fftconvolve( x[ :, c ], ir[ :, c ] )[ :len( x ) ] for c in ( 0, 1 ) ], 1 ); y = x.copy(); y[ p: ] += w[ :len( x ) - p ] * wet; return y
def vo( n, t, rms=-19., how=None, pan=0., a=0., b=None, g=0. ):
	f = sorted( glob.glob( f'{ W }/snd/vo/{ n }_*.wav' ) )[ -1 ]; w = wave.open( f ); x = np.frombuffer( w.readframes( w.getnframes() ), np.int16 ).astype( float ) / 32768; x = resample_poly( x, 160, 147 ) if w.getframerate() == 44100 else x; x = np.repeat( x[ int( a * SR ):None if b is None else int( b * SR ), None ], 2, 1 ); x = filt( x, 70 ); m = np.convolve( ( x[ :, 0 ] ) ** 2, np.ones( 4800 ) / 4800, 'same' ); lv = np.sqrt( np.mean( np.sort( m )[ -len( m ) // 2: ] ) ); x = x / lv * db( -19 )
	if how == 'close': x = squeeze( x, -24, 3 ); y = filt( x, 0, 180 ) * .35; x = room( x + y, .35, .05, 200, 2500 )
	if how == 'stage': x = room( squeeze( filt( x, 120, 7800 ), -24, 3 ), 2.1, .30, 250, 4200, .045 )
	if how == 'phone': x = squeeze( filt( room( x, .5, .16, 300, 4000 ), 210, 7600 ), -26, 4 )
	if how == 'radio': x = band( x, 380, 3100, 5. )
	if how == 'speaker': x = room( band( x, 330, 4200, 2.2 ), 1.6, .42, 350, 2600, .09 )
	if how == 'carradio': x = room( filt( band( x, 170, 5200, 2. ), 0, 5200 ), .22, .22, 200, 3000 )
	if how == 'helm': x = squeeze( x, -26, 4 ); h = filt( x, 330, 2300 ); x = room( filt( x, 90, 5200 ) * .62 + h * .75, .16, .30, 300, 2400, .003 )
	if how == 'shout': x = room( squeeze( x, -24, 3 ), 1.3, .34, 300, 3200, .05 )
	m = np.convolve( ( x ** 2 ).mean( 1 ), np.ones( 4800 ) / 4800, 'same' ); lv = np.sqrt( np.mean( np.sort( m )[ -len( m ) // 2: ] ) ); lay( 'voice', x / lv * db( rms ), t, pan, .004, .06, g ); return t
def squeeze( x, th, r, at=.004, re=.12 ):
	m = np.abs( x ).max( 1 ); k = int( .006 * SR ); e = np.sqrt( np.convolve( m * m, np.ones( k ) / k, 'same' ) ) + 1e-7; g = np.minimum( 0, ( th - 20 * np.log10( e ) ) * ( 1 - 1 / r ) ); q = int( re * SR / 3 ); g = np.convolve( np.pad( g, q, mode='edge' ), np.hanning( 2 * q + 1 ) / np.hanning( 2 * q + 1 ).sum(), 'valid' ); return x * db( g )[ :, None ]
def band( x, lo, hi, dr ): y = filt( x, lo, hi, 3 ); y = np.tanh( y * dr * 4 ) / dr; return filt( y, lo * .9, hi, 2 )
def squelch( t, d=.09, g=-30 ): lay( 'voice', rec( 398742, 6.0, 6.0 + d, g, 700, 3400 ), t, 0, .002, .01 )
def one( i, rank=0, ln=.5, rms=-20, hp=0, lp=0, speed=1. ):  # one clear event out of a recording: the rank-th loudest that stands alone
	k0 = ( 'ev', str( i ) )
	if k0 not in memo:
		x = load( str( i ) ); m = np.abs( filt( x.mean( 1, keepdims=True ), 60 ) )[ :, 0 ]; e = np.convolve( m, np.ones( 480 ) / 480, 'same' ); r = []; c = e.copy()
		for _ in range( 14 ): p = int( np.argmax( c ) ); r.append( p ); c[ max( 0, p - int( .28 * SR ) ):p + int( .28 * SR ) ] = 0
		memo[ k0 ] = r
	p = memo[ k0 ][ rank % len( memo[ k0 ] ) ]; return rec( i, max( 0, p / SR - .02 ), p / SR - .02 + ln, rms, hp, lp, speed )
# ---- 0 .. 13  the pen
bed( 'world', 274349, 0., 13., -47, hp=60, i=2., o=.02 ); vo( 'k1', 1.6, -19, 'close' ); vo( 'k2', 5.35, -19.5, 'close' ); vo( 'k3', 7.35, -19, 'close' )
lay( 'world', rec( 392153, 5.5, 10.6, -30, 300, 9000 ), 6.75, .12, .05, .3, shape=[ ( 0, 0 ), ( 3.2, 0 ), ( 4.6, -6 ) ] ); lay( 'world', rec( 390826, 14.2, 16.0, -33, 150 ), 5.9, .1, .1, .3 )
# ---- 13 .. 35  above it
lay( 'world', rec( 273750, 0, 11, -30, 0, 90, .5 ), 13., 0, 2.5, 3., -8 ); vo( 'v1', 15.0, -19.5, 'stage', -.06 ); vo( 'v2', 21.4, -19.5, 'stage', -.06 )
# ---- 35 .. 49  a telephone in a crowd
bed( 'street', 399070, 35., 49., -27, hp=140, lp=7000, i=.01, o=.02, shape=[ ( 0, 0 ), ( 7.0, 0 ), ( 8.4, -7 ), ( 12.2, -4 ), ( 14, 3 ) ] ); lay( 'street', rec( 403058, .3, 3.6, -26, 200, 7000 ), 38.1, .5, .05, .5 ); lay( 'street', rec( 426216, 2, 12, -38, 200, 5000 ), 35.0, -.5, .01, 2. ); lay( 'street', rec( 110378, 2, 12, -36, 80, 3000 ), 35.0, .6, .01, 3. )
vo( 'f1', 35.12, -20, 'phone', -.05, a=1.98 ); vo( 'f2', 36.75, -20, 'phone', .22 ); vo( 'f3', 39.4, -25, 'phone', -.55 )
for j in range( 34 ): t = 41.98 + ( .02 * j if j < 3 else abs( rng.normal( .35, .5 ) ) ); q = rng.uniform( 2, 20 ); lay( 'street', rec( 426615 if j % 2 else 217527, q, q + 1.05, -33 - 9 * rng.random() - ( 0 if j < 3 else 5 ), 90, 1400 ), t, rng.uniform( -.9, .9 ), .01, .06 ); lay( 'street', rec( 426615 if j % 2 else 217527, q, q + .8, -36 - 9 * rng.random(), 90, 1400 ), t + 1.5, rng.uniform( -.9, .9 ), .01, .06 )
vo( 'f4', 42.75, -20, 'phone', -.05 ); lay( 'street', rec( 324895, .7, 2.1, -30, 200 ), 43.6, .3, .02, .3 ); vo( 'f5', 44.55, -20, 'phone', -.3 ); vo( 'f6', 46.55, -18, 'phone', .22 )
for j in range( 4 ): lay( 'street', rec( 276291, 5.2, 11.5, -25 - 2 * j, 60, 2600 ), 46.35 + .42 * j, .5 - .2 * j, 1.0, 1.5 )   # they climb: an engine at full thrust, kilometres off
lay( 'street', rec( 262278, 0, 9, -33, 200, 2500 ), 45.3, .2, 2.4, .1 )
# ---- 49 .. 60  the lamp post
lay( 'street', room( rec( 262278, 3.0, 15.5, -24, 200, 3400 ), 2.4, .5, 300, 2200, .08 )[ :int( 11 * SR ) ], 49., -.15, .01, .05 ); bed( 'street', 361172, 49., 60., -33, a=7., hp=150, lp=4500, i=.01, o=.03 )
for i, a, b, t, g, p in ( ( 391358, 0, 1.1, 49.7, -27, -.5 ), ( 395736, .6, 2.7, 50.9, -31, .5 ), ( 222537, 0, 2.7, 52.6, -30, -.1 ), ( 391362, 1.2, 2.4, 54.3, -29, .7 ), ( 249791, .4, 1.6, 55.6, -32, -.7 ), ( 391358, 2.5, 3.6, 56.8, -29, .2 ), ( 407097, 1, 8, 51.5, -30, 0 ) ): lay( 'street', room( rec( i, a, b, g, 250, 4200 ), 1.6, .5, 300, 2600, .06 ), t, p, .02, .3 )
bed( 'street', 190465, 49.8, 60., -31, hp=120, lp=4000, i=1.5, o=.03 ); vo( 'd1', 50.7, -18.5, 'speaker', .35 )
# ---- 60 .. 70  the car
bed( 'world', 398739, 60., 70., -31, hp=40, lp=5000, i=.01, o=.02 ); bed( 'world', 262278, 60., 70., -40, hp=200, lp=900, i=.01, o=.02 ); vo( 'n1', 60.35, -20.5, 'carradio', .12, b=8.95 ); bed( 'world', 401013, 60., 70., -35, hp=300, lp=6000, i=.01, o=.02 )
for j in range( 3 ): lay( 'world', rec( 276291, 5.5, 12.5, -31, 50, 700 ), 60.9 + 1.1 * j, -.3 + .3 * j, .9, 1.6 )
for j in range( 11 ): lay( 'world', one( 340632, 0, .5, -33 + .7 * j, lp=700 ), 63.0 + .5 * j, 0, .002, .3 )   # block after block goes dark: big switches fall
# ---- 70 .. 91  the street
def feet( t0, t1, g, w=0. ): bed( 'street', 190465, t0, t1, g, a=1., hp=100, lp=8000, i=.02, o=.1, pan=w )
feet( 70., 74.02, -25 ); bed( 'street', 361172, 70., 74.02, -34, a=8., hp=200, i=.01, o=.01 ); bed( 'street', 262278, 70., 76.5, -33, hp=200, lp=1500, i=.01, o=1.2 ); vo( 'r1', 70.35, -18.5, 'phone' ); lay( 'street', rec( 434548, 1., 5., -29, 200, 8000 ), 70.1, 0, .05, .02 )
for i, a, b, t, g, p in ( ( 395736, .65, 2.6, 71.4, -27, -.6 ), ( 391362, 0, 1.0, 72.7, -26, .6 ), ( 391358, 1.4, 2.4, 73.2, -25, .3 ) ): lay( 'street', room( rec( i, a, b, g, 250, 7000 ), 1.1, .3, 300, 3000, .04 ), t, p, .02, .1 )
# the light makes no sound. Ears that have stopped hearing, own breath, then the fall
bed( 'street', 361172, 74.02, 79.5, -46, a=8., lp=420, i=.05, o=2. ); lay( 'voice', rec( 434549, .9, 3.6, -25, 160, 6500 ), 74.55, 0, .05, .2 ); lay( 'steel', rec( 391143, .40, 1.05, -17, 90 ), 77.06, 0, .002, .1 ); lay( 'steel', rec( 391143, .40, .9, -23, 120 ), 77.40, 0, .002, .1 ); lay( 'steel', rec( 391143, .40, .8, -28, 160 ), 77.60, 0, .002, .1 ); vo( 'r2', 77.75, -23, 'phone', -.1, a=.85, b=2.8 )
def boot( t, g, p, k ):  # a heavy heel on wet stone, plates that settle, a buckle
	lay( 'steel', one( 432686, k, .42, g, 35, 4200 ), t, p, .001, .12 ); lay( 'steel', one( 48980, k, .22, g - 9, 500, 9000, speed=1.25 ), t + .02, p, .001, .1 ); lay( 'steel', one( 369924, k, .30, g - 15, 1200, 0, speed=1.4 ), t + .05, p, .001, .15 ); lay( 'steel', rec( 336314, 2.7, 3.2, g - 8, 25, 110 ), t, p, .004, .3 )
land = np.array( ( .08, .52, .96, 1.44, 1.88, 2.48, 2.98, 3.36, 3.70 ) )
for j, t in enumerate( 76.05 + land ): boot( t, ( -34, -30, -26, -21, -17, -18, -19, -20, -19 )[ j ], ( .15, .3, .1, .35, .2, .1, .05, .1, 0 )[ j ], j )
for r in range( 1, 7 ):
	for s in ( -1, 1 ):
		for j, t in enumerate( 77.65 + .045 * r + rng.uniform( -.1, .06 ) + land ): boot( t, ( -40, -36, -32, -27, -25, -25, -26, -27, -26 )[ j ] - 1.2 * r, s * min( .95, .2 + .13 * r ), j + r )
def shield( t, g, p, big=1. ):  # thirteen strips run out and lock
	for j in range( 13 ): lay( 'steel', one( 369924, j % 3, .22, g - 7 + .4 * j, 350, 0, speed=1.05 + .05 * j ), t + .046 * j * ( 1 - .012 * j ), p, .001, .1 )
	lay( 'steel', one( 48980, 0, .5, g + 1, 60, speed=.8 ), t + .56, p, .001, .3 ); lay( 'steel', one( 340632, 0, 1.2, g - 4, 50, speed=.9 ), t + .57, p, .001, .8 )
shield( 79.45, -17, 0. )
for r in range( 1, 7 ):
	for s in ( -1, 1 ): shield( 81.05 + .045 * r + rng.uniform( -.09, .05 ), -27 - r, s * min( .95, .2 + .13 * r ) )
vo( 'k5', 79.72, -15.5, 'shout', .03 )
for n, t, p, g in ( ( 'w1', 81.18, -.5, -19.5 ), ( 'w2', 81.21, .5, -19.5 ), ( 'w3', 81.16, -.75, -20.5 ), ( 'w4', 81.19, .15, -18.5 ), ( 'w1', 81.23, .8, -23 ), ( 'w2', 81.25, -.3, -23 ) ): vo( n, t, g, 'shout', p )
# 82.6 : the wave. First the push, then the crack, then everything it carries
T = 82.6; lay( 'world', rec( 276291, 3.0, 9.6, -20, 30, 900 ), 79.6, 0, 2.6, .05, shape=[ ( 0, -16 ), ( 2.2, -6 ), ( 3.0, 2 ), ( 3.2, -10 ) ] )
lay( 'world', rec( 336314, 2.7, 14, -7, 20 ), T, 0, .002, 3. ); lay( 'world', rec( 336314, 2.7, 12, -9, 18, 160, .55 ), T, 0, .002, 4. ); lay( 'world', rec( 191992, 1.7, 14, -11, 25 ), T + .02, -.3, .002, 4. ); lay( 'world', rec( 195344, 7.0, 20, -12, 25, 0 ), T + .05, .35, .002, 5. ); lay( 'world', rec( 386842, 0, 2.6, -11, 60 ), T, 0, .0005, .8 ); lay( 'world', rec( 340632, .5, 1.7, -14, 40, speed=.6 ), T, 0, .001, 1. )
lay( 'world', rec( 276291, 6., 14., -13, 40, 6000 ), T + .05, 0, .05, 4.5, shape=[ ( 0, 0 ), ( 1.2, 0 ), ( 3.4, -11 ), ( 8, -24 ) ] ); lay( 'world', rec( 388205, 8, 24, -19, 25, 1500 ), T + 1.2, 0, 1., 6. )
for j in range( 26 ): t = T + .12 + abs( rng.normal( 0, 1.1 ) ); i, a, b = ( ( 389804, .45, 1. ), ( 321143, 0, 1.4 ), ( 389793, .7, 1.2 ), ( 245410, 0, 1.4 ) )[ j % 4 ]; lay( 'world', rec( i, a, b, -23 - 7 * rng.random() - 3 * ( t - T ), 300, speed=rng.uniform( .85, 1.2 ) ), t, rng.uniform( -1, 1 ), .001, .2 )
for j in range( 46 ): t = T + .08 + rng.exponential( .8 ); lay( 'steel', one( ( 369924, 48980 )[ j % 2 ], j, .16, -24 - 8 * rng.random() - 3.2 * ( t - T ), 900, speed=rng.uniform( 1.5, 2.4 ) ), t, rng.uniform( -.9, .9 ), .0005, .1 )   # what flies hits steel
vo( 'k4', 86.95, -18, 'helm', 0. ); lay( 'voice', rec( 434549, 2.2, 4.0, -33, 160, 6500 ), 85.2, 0, .1, .3 ); lay( 'steel', one( 48980, 3, .3, -27, 400 ), 86.0, .1, .001, .15 ); lay( 'steel', one( 369924, 1, .5, -31, 700 ), 86.35, .1, .001, .3 ); lay( 'street', rec( 391143, .40, .7, -31, 200 ), 87.2, 0, .01, .1 ); bed( 'world', 401013, 85., 91., -33, hp=200, i=3., o=.02 )
# ---- 91 .. 110  the helicopter
bed( 'world', 181071, 91., 110., -26, hp=35, lp=3200, i=.01, o=.02 ); bed( 'world', 322179, 91., 110., -30, a=2., hp=35, lp=2000, i=.01, o=.02 )
for n, t, d in ( ( 'h1', 91.9, 5.8 ), ( 'h2', 98.45, 2.1 ), ( 'h3', 101.0, 3.1 ), ( 'h4', 104.75, 1.6 ) ): squelch( t - .10 ); vo( n, t, -18.5, 'radio', .05 ); squelch( t + d + .02, .13 )
for j in range( 5 ): lay( 'steel', rec( 336314, 2.7, 6, -21 - 2 * j, 20, 260, .8 ), 106.60 + .13 * j, .2 * ( -1 ) ** j, .002, 1.8 )
for j in range( 22 ): shield( 105.0 + .055 * j, -44, ( -.7 + .064 * j ) )
# ---- 110 .. 122  the line
lay( 'world', rec( 388205, 10, 24, -36, 20, 120, .7 ), 110., 0, 2., .05 ); vo( 'v3', 115.4, -18.5, 'close' ); lay( 'world', rec( 336314, 2.7, 9, -20, 20, 130, .5 ), 115.05 - .0, 0, .005, 3. )
# ---- 122 .. 134  the name; then the rain of the first mission
lay( 'world', rec( 336314, 2.7, 12, -13, 20, 200, .6 ), 122., 0, .002, 5. ); bed( 'world', 398742, 127.2, 134., -31, hp=120, lp=7000, i=4.2, o=.4 ); lay( 'world', rec( 388205, 9, 17, -27, 25, 900 ), 128.6, .4, 1.4, 4. )
if __name__ == '__main__':
	sc = np.load( W + '/snd/score.npy' ).astype( float ); sc = np.concatenate( [ sc, np.zeros( ( N + 12 * SR - len( sc ), 2 ) ) ] ) if len( sc ) < N + 12 * SR else sc[ :N + 12 * SR ]; t = np.arange( len( sc ) ) / SR
	sc *= db( np.interp( t, ( 0, 13, 14.8, 15.4, 25.5, 27, 35, 43, 49, 60, 70, 74, 78, 82, 83, 86, 91, 91.5, 105, 106.4, 110, 114.8, 115.4, 119, 119.6, 122, 134 ), ( 6, 6, 4, 2, 3, 6, 6, 8, 6, 2, 5, 8, 4, 3, 2, 4, 5, 2, 3, 3, 8, 8, 6, 6, 8, 1, 3 ) ) )[ :, None ]
	v = B[ 'voice' ]; k = int( .12 * SR ); e = np.sqrt( np.convolve( ( v ** 2 ).mean( 1 ), np.ones( k ) / k, 'same' ) ); duck = np.clip( ( 20 * np.log10( e + 1e-7 ) + 40 ) / 16, 0, 1 ); duck = np.convolve( duck, np.hanning( 2 * k + 1 ) / np.hanning( 2 * k + 1 ).sum(), 'same' )[ :, None ]
	mix = v + B[ 'street' ] * db( -3.5 * duck ) + B[ 'world' ] * db( -3. * duck ) + B[ 'steel' ] * db( -2. * duck ) + sc * db( -4.5 * duck )
	mix = mix[ :N ]; q = np.abs( mix ).max( 1 ); w = int( .003 * SR ); from scipy.ndimage import maximum_filter1d, uniform_filter1d; pk = maximum_filter1d( q, 2 * w + 1 ); lim = np.minimum( 1, .89 / np.maximum( pk, 1e-9 ) ); r = int( .09 * SR ); lim = uniform_filter1d( -maximum_filter1d( -lim, 2 * r + 1 ) * 1., 2 * w + 1 ); lim = np.minimum( uniform_filter1d( lim, r ), np.minimum( 1, .97 / np.maximum( q * 1., 1e-9 ) ) ); print( 'peak', round( q.max(), 2 ), 'pressed at most', round( 20 * np.log10( lim.min() ), 1 ), 'dB' ); mix = np.clip( mix * lim[ :, None ], -.97, .97 )
	w = wave.open( W + '/snd/film.wav', 'wb' ); w.setnchannels( 2 ); w.setsampwidth( 2 ); w.setframerate( SR ); w.writeframes( ( mix * 32767 ).astype( '<i2' ).tobytes() ); w.close(); print( ' '.join( '%d:%.0f' % ( a, 20 * np.log10( np.sqrt( ( mix[ a * SR:( a + 3 ) * SR ] ** 2 ).mean() ) + 1e-9 ) ) for a in range( 0, 134, 3 ) ) )
