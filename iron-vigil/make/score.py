# score.py : the music of the opening film. Every sound is a bow, a breath or a mallet of a real orchestra ( Versilian chamber orchestra, CC0 ), one recorded note at a time; the tune and its setting are our own -> $W/snd/score.wav
import os, json, numpy as np
from notes import load, SR; from scipy.signal import fftconvolve, butter, sosfilt
W = os.environ[ 'W' ]; J = json.load( open( W + '/snd/notes/notes.json' ) ); L = 134.; N = int( ( L + 4 ) * SR ); rng = np.random.default_rng( 9 ); bus = { b: np.zeros( ( N, 2 ) ) for b in ( 'str', 'low', 'brass', 'perc', 'near' ) }; memo = {}
BUS = dict( cello='str', viola='str', violin='str', timp='perc', roll='perc', organ='low', tuba='brass', trombone='brass', horn='brass', harp='near', solo='near', gong='perc', cym='perc' ); PAN = dict( cello=.28, viola=.12, violin=-.30, timp=.05, roll=.05, organ=0, tuba=.22, trombone=.30, horn=-.24, harp=-.42, solo=-.12, gong=.3, cym=-.25 )
TIMP = { '373910': 0, '373911': 0, '373912': 0, '373914': 0 }  # drums: pitch is taken from the ear's fundamental, not needed closely
def m( s ):  # 'D2' -> 38
	i = 1 + ( s[ 1 ] in '#b' ); return dict( C=0, D=2, E=4, F=5, G=7, A=9, B=11 )[ s[ 0 ] ] + { '#': 1, 'b': -1 }.get( s[ 1 ], 0 ) + 12 * ( int( s[ i: ] ) + 1 )
def raw( i ):
	if i not in memo: q = J[ i ]; a = load( i )[ max( 0, q[ 'on' ] - 240 ):q[ 'off' ] ]; memo[ i ] = a / max( 1e-6, np.sqrt( ( a[ : SR * 4 ] ** 2 ).mean() ) ) * .1
	return memo[ i ]
def pick( g, k, n=0 ): c = sorted( ( abs( J[ i ][ 'midi' ] - k ), i ) for i in J if J[ i ][ 'g' ] == g and J[ i ][ 'q' ] < .2 ); d = c[ 0 ][ 0 ]; c = [ i for e, i in c if e < d + .6 ]; return c[ n % len( c ) ]
def turned( a, r ):  # played faster or slower ( cubic )
	n = int( ( len( a ) - 4 ) / r ); x = np.arange( n ) * r + 1; i = x.astype( int ); f = ( x - i )[ :, None ]; p0, p1, p2, p3 = a[ i - 1 ], a[ i ], a[ i + 1 ], a[ i + 2 ]; return p1 + .5 * f * ( p2 - p0 + f * ( 2 * p0 - 5 * p1 + 4 * p2 - p3 + f * ( 3 * ( p1 - p2 ) + p3 - p0 ) ) )
def held( a, n ):  # a bow that goes on: the steady middle is laid over itself, softly crossed
	if len( a ) >= n: return a[ :n ]
	x = int( min( 1.1 * SR, len( a ) * .22 ) ); s, e = int( len( a ) * .22 ), int( len( a ) * .80 ); out = a[ :e ].copy(); w = np.sin( np.linspace( 0, np.pi / 2, x ) )[ :, None ]
	while len( out ) < n: b = a[ s:e ]; out[ -x: ] = out[ -x: ] * w[ ::-1 ] + b[ :x ] * w; out = np.concatenate( [ out, b[ x: ] ] ); s = int( len( a ) * rng.uniform( .20, .30 ) )
	return out[ :n ]
def play( g, note, t, dur, v, a=.02, r=.35, shape=None, n=0, pan=None, cents=0. ):  # v: loudness 0 .. 1 ; shape: loudness along the note, a list
	k = m( note ) if isinstance( note, str ) else note; i = { 45: '373944', 42: '373937' }[ k ] if g == 'roll' else pick( g, k, n ); s = turned( raw( i ), 1. if g == 'roll' else 2 ** ( ( k + cents / 100 - J[ i ][ 'midi' ] ) / 12 ) ); short = g.endswith( ( 'spic', 'pizz' ) ) or g in ( 'timp', 'harp' ); ln = min( len( s ), int( ( dur + r ) * SR ) ) if short or g == 'roll' else int( ( dur + r ) * SR ); s = held( s, ln ) if not short else s[ :ln ].copy(); s = s.copy(); e = np.ones( len( s ) ); x = np.arange( len( s ) ) / SR
	if a > 0: e *= np.clip( x / a, 0, 1 ) ** 1.5
	e *= np.clip( ( len( s ) / SR - x ) / max( r, .01 ), 0, 1 ) ** 1.5
	if shape is not None: e *= np.interp( x, np.linspace( 0, dur, len( shape ) ), shape )
	fam = g.split( '_' )[ 0 ]; p = ( PAN[ fam ] if pan is None else pan ); mono = s * [ np.cos( ( p + 1 ) * np.pi / 4 ) * 1.4142, np.sin( ( p + 1 ) * np.pi / 4 ) * 1.4142 ]; o = int( t * SR ); q = bus[ BUS[ fam ] ]; z = ( mono * e[ :, None ] * v ) [ :max( 0, len( q ) - o ) ]; q[ o:o + len( z ) ] += z
def chord( g, ns, t, dur, v, **k ):
	for j, n in enumerate( ns ): play( g, n, t + rng.uniform( 0, .03 ), dur, v, n=j, cents=rng.uniform( -4, 4 ), **k ); play( g, n, t + rng.uniform( 0, .05 ), dur, v * .7, n=j + 1, cents=rng.uniform( -9, 9 ), **k )
def ost( g, pat, t0, t1, step, v0, v1, acc=( 1, .55, .7, .55 ) ):  # short bows in a row
	i = 0; t = t0
	while t < t1 - .02:
		n = pat[ i % len( pat ) ]; v = v0 + ( v1 - v0 ) * ( ( t - t0 ) / ( t1 - t0 ) ) ** 1.6
		if n: play( g, n, max( 0, t + rng.normal( 0, .004 ) ), step * 1.6, v * acc[ i % len( acc ) ] * rng.uniform( .92, 1.08 ), a=.001, r=.10, n=int( rng.integers( 3 ) ), cents=rng.uniform( -6, 6 ) )
		t += step; i += 1
def wood( t, i, v, a=0., r=1.5, rev=False, ln=9. ):  # gongs, cymbals, drums as they are
	s = load( i ); e = np.abs( s ).max( 1 ); on = int( np.argmax( e > e.max() * .06 ) ); s = s[ max( 0, on - 200 ): ][ :int( ln * SR ) ]; s = s / np.abs( s ).max(); x = np.arange( len( s ) ) / SR; s = s * np.clip( ( len( s ) / SR - x ) / r, 0, 1 )[ :, None ]
	if rev: s = s[ ::-1 ]; t -= len( s ) / SR
	o = int( t * SR ); q = bus[ 'perc' ]; z = s[ max( 0, -o ):max( 0, len( q ) - o ) ] * v; o = max( 0, o ); q[ o:o + len( z ) ] += z
GONG, CYM = '375530 375532 375533 375546 375548 375550 375551'.split(), '375518 375519 375528 375493'.split()
# --- the pen, 0 .. 13 : one low string, almost nothing; each word of the treaty weighs a little more
play( 'cello_sus', 'D2', 2.0, 11.0, .20, a=3.0, r=.05, shape=( .2, .5, .7, 1, 1.25 ) ); play( 'cello_sus', 'A2', 6.0, 7.0, .11, a=3.0, r=.05, shape=( .2, .8, 1.3 ) ); play( 'violin_trem', 'A5', 7.6, 5.4, .035, a=3.5, r=.03, shape=( .3, 1, 2 ) ); play( 'harp', 'D2', 3.9, 5, .10, a=0 ); play( 'harp', 'A2', 8.2, 5, .08, a=0 )
# --- above the earth, 13 .. 35 : the tune, once, alone. D  F  E  A | Bb  D  C  F
wood( 13.0, '373914', .30, ln=2.5 ); play( 'harp', 'D2', 13.0, 7, .24, a=0 )
for t, ns in ( ( 13.0, ( 'D2', 'A2', 'F3' ) ), ( 18.5, ( 'Bb1', 'F2', 'D3' ) ), ( 24.0, ( 'G2', 'D3', 'Bb3' ) ), ( 29.5, ( 'A1', 'E2', 'C#3' ) ) ): chord( 'cello_sus', ns[ :2 ], t, 5.6, .11, a=.9, r=.9 ); chord( 'viola_sus', ns[ 2: ], t, 5.6, .08, a=1.2, r=.9 )
for t, n, d in ( ( 23.4, 'D4', 1.7 ), ( 25.0, 'F4', .9 ), ( 25.9, 'E4', .9 ), ( 26.7, 'A3', 2.3 ), ( 29.0, 'Bb3', 1.7 ), ( 30.6, 'D4', .9 ), ( 31.5, 'C#4', 3.4 ) ): play( 'solo', n, t, d, .17, a=.12, r=.45 )
ost( 'cello_pizz', ( 'D2', 0, 'D2', 'A2' ), 14.2, 34.6, .69, .10, .26 ); play( 'violin_trem', 'E5', 27.5, 7.3, .06, a=3., r=.04, shape=( .3, .8, 2.2 ) ); play( 'roll', 45, 31.0, 3.9, .16, a=2.6, r=.05, shape=( .1, .5, 1.4 ) )
# --- the square, 35 .. 49 : no music while people laugh. From the alarm on two notes that rub
play( 'cello_trem', 'E2', 43.2, 6.0, .20, a=2.2, r=.08, shape=( .2, .7, 1.3 ) ); play( 'cello_trem', 'F2', 44.4, 4.8, .17, a=2.2, r=.08, shape=( .2, .8, 1.4 ) ); play( 'violin_trem', 'B5', 45.4, 3.7, .05, a=2., r=.05, shape=( .3, 2 ) )
# --- the watching camera, 49 .. 60 : organ from the floor
play( 'organ_f', 'D1', 49.0, 11.0, .15, a=1.4, r=.3 ); play( 'organ_q', 'G#2', 53.0, 7.0, .06, a=3., r=.3 ); play( 'roll', 42, 55.6, 4.6, .16, a=3.2, r=.15, shape=( .2, 1.5 ) )
# --- the car on the bridge, 60 .. 70, into the street, 70 .. 74 : bows start to run
OST = ( 'D2', 'D2', 'F2', 'D2', 'E2', 'D2', 'A1', 'D2' ); ost( 'cello_spic', OST, 60.0, 73.95, .2083, .13, .42 ); ost( 'viola_spic', ( 'D3', 0, 'F3', 0, 'E3', 0, 'A3', 0 ), 64.0, 73.95, .2083, .08, .30 ); ost( 'violin_spic', ( 'D4', 'A4', 'F4', 'A4', 'E4', 'A4', 'D4', 'A4' ), 68.3, 73.95, .2083, .06, .28 ); chord( 'trombone', ( 'D2', ), 66.6, 7.35, .11, a=3.4, r=.02, shape=( .2, .7, 1.6 ) ); chord( 'violin_trem', ( 'D5', 'E5' ), 70.0, 3.97, .07, a=2., r=.01, shape=( .4, 2. ) )
# --- 74 : light. Nothing at all until somebody comes. 78.2 .. 82.6 : he does, and his step is the drum
for i, t in enumerate( ( 76.75, 77.19, 77.63, 78.11, 78.55, 79.15, 79.65, 80.03, 80.37 ) ): wood( t + .55, ( '373910', '373914' )[ i % 2 ], .20 + .035 * i, ln=1.6 )
ost( 'cello_spic', OST, 78.2, 82.45, .2083, .22, .62 ); ost( 'viola_spic', ( 'D3', 'A3', 'F3', 'A3', 'E3', 'A3', 'D3', 'A3' ), 79.45, 82.45, .2083, .20, .52 ); ost( 'violin_spic', ( 'D4', 'A4', 'F4', 'A4', 'E4', 'A4', 'D4', 'A4' ), 80.3, 82.45, .2083, .18, .5 )
for t, n, d in ( ( 78.6, 'D3', 1.0 ), ( 79.6, 'F3', .5 ), ( 80.1, 'E3', .5 ), ( 80.6, 'A3', 1.85 ) ): play( 'horn', n, t, d, .22, a=.05, r=.10 ); play( 'trombone', m( n ) - 12, t, d, .20, a=.05, r=.10 )
play( 'roll', 45, 80.2, 2.3, .34, a=1.6, r=.05, shape=( .2, 1.6 ) ); wood( 82.55, CYM[ 0 ], .30, rev=True, ln=2.4 )
def hit( t, v, ns=( 'D2', 'A2', 'D3', 'F3' ), d=3.4 ):
	play( 'organ_f', 'D1', t, d, .30 * v, a=.01, r=2.2, shape=( 1, .8, .3 ) ); chord( 'trombone', ns[ :3 ], t, d * .7, .17 * v, a=.015, r=1.4, shape=( 1.3, .7, .3 ) ); play( 'tuba', 'D2', t, d * .7, .22 * v, a=.01, r=1.2, shape=( 1.3, .6, .3 ) ); chord( 'cello_trem', ns[ :2 ], t, d, .14 * v, a=.01, r=1.8, shape=( 1.4, .8, .3 ) ); chord( 'violin_trem', ( ns[ 3 ], 'A4' ), t, d, .08 * v, a=.01, r=1.8, shape=( 1.4, .8, .2 ) ); wood( t, GONG[ 0 ], .55 * v, ln=9, r=5 ); wood( t, CYM[ 1 ], .34 * v, ln=5, r=3 ); wood( t, '373914', .75 * v, ln=2.5 ); wood( t + .012, '373910', .6 * v, ln=2.5 )
hit( 82.6, 1.0 )
# 87 .. 91 : a hand. The same four notes, for the first time in major
for t, n, d in ( ( 86.9, 'D4', 1.3 ), ( 88.1, 'F#4', .7 ), ( 88.8, 'E4', .7 ), ( 89.5, 'A4', 1.5 ) ): play( 'solo', n, t, d, .15, a=.10, r=.35 )
chord( 'cello_sus', ( 'D2', 'A2' ), 86.7, 4.3, .12, a=1.4, r=.04 ); chord( 'viola_sus', ( 'F#3', 'D4' ), 87.4, 3.6, .08, a=1.4, r=.04 )
# --- seen by their heat, 91 .. 110 : the march, low; then shield after shield
for i in range( 26 ): wood( 91.4 + i * .5768, ( '373914', '373910' )[ i % 2 ], .13 + .010 * i, ln=1.4 )
ost( 'cello_spic', ( 'D2', 0, 'D2', 'A1', 'D2', 0, 'E2', 'F2' ), 91.4, 106.4, .2884, .13, .46 ); chord( 'cello_sus', ( 'D2', ), 92.5, 7., .10, a=2., r=1. )
for t, n, d in ( ( 95.4, 'D2', 2.2 ), ( 97.7, 'F2', 1.1 ), ( 98.9, 'E2', 1.1 ), ( 100.0, 'A1', 2.8 ), ( 102.9, 'Bb1', 1.7 ), ( 104.6, 'D2', .8 ), ( 105.5, 'C2', 1.0 ) ): play( 'tuba', n, t, d, .20, a=.08, r=.25 ); play( 'trombone', m( n ) + 12, t, d, .10 + .05 * ( t > 102 ), a=.08, r=.25 ); play( 'horn', m( n ) + 12, t + .02, d, .05 + .10 * ( t > 102 ), a=.1, r=.25 )
play( 'roll', 45, 103.4, 3.2, .26, a=2.4, r=.1, shape=( .2, 1.5 ) ); hit( 106.6, .62, ( 'D2', 'A2', 'D3', 'F#3' ), 2.6 )
# --- the line, 110 .. 122 : he speaks; very high, very low, nothing between
play( 'organ_q', 'D2', 110.0, 11.9, .10, a=2.5, r=.03 ); play( 'violin_trem', 'A5', 110.5, 11.4, .05, a=4., r=.02, shape=( .4, .8, 1.2, 2.6 ) ); play( 'violin_trem', 'Bb5', 114.5, 7.4, .045, a=3., r=.02, shape=( .4, 1, 2.8 ) ); play( 'cello_trem', 'D2', 116.6, 5.3, .16, a=3., r=.02, shape=( .2, .7, 2. ) ); wood( 121.95, CYM[ 2 ], .34, rev=True, ln=3.2 ); play( 'roll', 45, 118.6, 3.3, .26, a=2.6, r=.02, shape=( .1, 1.7 ) )
# --- the name, 122
hit( 122.0, 1.15, d=4.2 )
for t, n, d in ( ( 123.6, 'D3', 1.25 ), ( 124.85, 'F3', .62 ), ( 125.5, 'E3', .62 ), ( 126.1, 'A3', 3.2 ) ): play( 'horn', n, t, d, .26, a=.05, r=.4 ); play( 'trombone', m( n ) - 12, t, d, .20, a=.05, r=.4 ); play( 'viola_sus', n, t, d, .10, a=.1, r=.5 )
play( 'harp', 'D2', 130.4, 6, .22, a=0 ); play( 'cello_sus', 'D2', 126.4, 6.0, .10, a=1.5, r=2.2 )
def hall( x, sec, wet, pre=.018, lo=170, hi=5200 ):  # a large hall: thickening echoes of the early walls, then a tail that loses its treble first
	n = int( sec * SR ); t = np.arange( n ) / SR; r = np.random.default_rng( 4 ); ir = np.zeros( ( n, 2 ) )
	for f0_, f1, k in ( ( lo, 700, 1. ), ( 700, 2200, .8 ), ( 2200, hi, .52 ) ): b = sosfilt( butter( 2, ( f0_, f1 ), 'band', fs=SR, output='sos' ), r.normal( size=( n, 2 ) ), axis=0 ); ir += b * np.exp( -6.9 * t / ( sec * k ) )[ :, None ] * np.clip( t / .03, 0, 1 )[ :, None ]
	for j in range( 14 ): o = int( ( .011 + .006 * j + .003 * r.random() ) * SR ); ir[ o, j % 2 ] += .9 * .84 ** j * ( np.abs( ir ).max() * 3 )
	ir /= np.sqrt( ( ir ** 2 ).sum( 0 ) ).mean(); p = int( pre * SR ); w = np.stack( [ fftconvolve( x[ :, c ], ir[ :, c ] )[ :len( x ) ] for c in ( 0, 1 ) ], 1 ); y = np.zeros_like( x ); y[ p: ] = w[ :len( x ) - p ]; return x + y * wet
if __name__ == '__main__':
	mix = hall( bus[ 'str' ], 2.6, .34 ) * 1.0 + hall( bus[ 'low' ], 3.4, .30 ) * 1.0 + hall( bus[ 'brass' ], 2.8, .38 ) * 1.05 + hall( bus[ 'perc' ], 3.0, .26 ) * .9 + hall( bus[ 'near' ], 3.0, .46 ) * 1.1
	# hard ends stay hard: the pictures cut, the hall goes with them where the film falls silent
	g = np.ones( N ); t = np.arange( N ) / SR
	for a, b, lv in ( ( 35.0, 43.0, .0 ), ( 74.0, 76.6, .0 ) ): g = np.where( ( t >= a ) & ( t < b ), np.clip( 1 - ( t - a ) / .10, lv, 1 ), g )
	mix *= g[ :, None ]; pk = np.abs( mix ).max(); print( 'peak', pk ); mix = np.tanh( mix / pk * 1.25 ) / np.tanh( 1.25 ) * .89; np.save( W + '/snd/score.npy', mix.astype( np.float32 ) )
	import wave; w = wave.open( W + '/snd/score.wav', 'wb' ); w.setnchannels( 2 ); w.setsampwidth( 2 ); w.setframerate( SR ); w.writeframes( ( np.clip( mix, -1, 1 ) * 32767 ).astype( '<i2' ).tobytes() ); w.close()
	for a in range( 0, 134, 6 ): s = mix[ a * SR:( a + 6 ) * SR ]; print( a, '%.1f dB' % ( 20 * np.log10( np.sqrt( ( s ** 2 ).mean() ) + 1e-9 ) ), end='  ' )
	print()
