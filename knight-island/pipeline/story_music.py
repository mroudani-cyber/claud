# story_music.py : the score of the campaign, played by a small orchestra of sums. theme, brief, dread, fight, hope; every piece loops without a seam
import os, numpy as np, wave, subprocess; from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; O = os.path.dirname( os.path.abspath( __file__ ) ) + '/../game/story/music/'; os.makedirs( O, exist_ok=True ); rng = np.random.default_rng( 12 )
hz = lambda m: 440 * 2 ** ( ( m - 69 ) / 12 ); flt = lambda y, f, k='low', o=2: sosfilt( butter( o, f, k, fs=SR, output='sos' ), y )
def env( n, a, r ): a, r = int( a * SR ), int( r * SR ); e = np.ones( n ); a = min( a, n // 2 ); r = min( r, n - a ); e[ :a ] = .5 - .5 * np.cos( np.linspace( 0, np.pi, a ) ); e[ n - r: ] *= .5 + .5 * np.cos( np.linspace( 0, np.pi, r ) ); return e
def strings( m, s, v=1., bright=1400., a=1.1, r=1.4 ):  # seven players who never quite agree
	n = int( ( s + r ) * SR ); t = np.arange( n ) / SR; y = np.zeros( ( n, 2 ) )
	for i in range( 7 ):
		f = hz( m ) * 2 ** ( rng.normal( 0, 5.5 ) / 1200 ); vib = 1 + .0032 * np.sin( 2 * np.pi * ( 4.6 + rng.random() * 1.2 ) * t + rng.random() * 6 ) * np.clip( t / 1.4, 0, 1 ); ph = np.cumsum( f * vib ) / SR + rng.random(); w = sum( np.sin( 2 * np.pi * ph * h ) / h ** 1.15 * ( 1 if h * f < 9000 else 0 ) for h in range( 1, 15 ) ); p = ( i / 6 - .5 ) * .8; y[ :, 0 ] += w * ( .5 - p * .5 ); y[ :, 1 ] += w * ( .5 + p * .5 )
	b = rng.normal( 0, 1, n ); b = flt( b, [ 1500, 5000 ], 'band', 1 ) * .10; y += b[ :, None ]; e = env( n, a, r ); y = np.stack( [ flt( y[ :, c ], bright ) for c in ( 0, 1 ) ], 1 ); return y * e[ :, None ] * v * .055
def piano( m, s, v=1. ):
	n = int( ( s + 3.2 ) * SR ); t = np.arange( n ) / SR; f = hz( m ); y = np.zeros( n )
	for h in range( 1, 13 ): fh = f * h * np.sqrt( 1 + .00042 * h * h ); y += ( np.sin( 2 * np.pi * fh * t + rng.random() * .3 ) + .5 * np.sin( 2 * np.pi * fh * 1.0007 * t ) ) * np.exp( -t * ( .55 + .42 * h + f / 900 ) ) / h ** ( 1.45 - .3 * v ) * ( fh < 9000 )
	k = flt( rng.normal( 0, 1, 2600 ) * np.exp( -np.arange( 2600 ) / 420. ), 900 ) * .35; y[ :2600 ] += k; y *= env( n, .002, .9 ) * v * .16; p = ( m - 60 ) / 60; return np.stack( ( y * ( 1 - p * .5 ), y * ( 1 + p * .5 ) ), 1 )
def low( m, s, v=1., move=.07 ):
	n = int( s * SR ); t = np.arange( n ) / SR; y = np.zeros( ( n, 2 ) )
	for i in range( 5 ): f = hz( m ) * 2 ** ( rng.normal( 0, 7 ) / 1200 ); w = sum( np.sin( 2 * np.pi * f * h * t + rng.random() * 6 ) / h for h in range( 1, 9 ) ); y[ :, i % 2 ] += w
	c = .5 + .5 * np.sin( 2 * np.pi * move * t + rng.random() * 6 ); a = np.stack( [ flt( y[ :, q ], 140 ) for q in ( 0, 1 ) ], 1 ); b = np.stack( [ flt( y[ :, q ], 620 ) for q in ( 0, 1 ) ], 1 ); return ( a * ( 1 - c )[ :, None ] + b * c[ :, None ] ) * env( n, 2.4, 2.4 )[ :, None ] * v * .06
def drum( f=54, s=.9, v=1., snap=.4 ):
	n = int( s * SR ); t = np.arange( n ) / SR; y = np.sin( 2 * np.pi * ( f * t + 22 * ( 1 - np.exp( -t * 26 ) ) / 26 * 4 ) ) * np.exp( -t * 5.2 ) + flt( rng.normal( 0, 1, n ), [ 180, 2600 ], 'band', 1 ) * np.exp( -t * 34 ) * snap; y = np.tanh( y * 1.7 ) * v * .5; return np.stack( ( y, y ), 1 )
def tick( v=1., f=3200 ): n = 3200; t = np.arange( n ) / SR; y = flt( rng.normal( 0, 1, n ), [ f * .7, f * 1.5 ], 'band' ) * np.exp( -t * 190 ) * v * .35; return np.stack( ( y * .6, y ), 1 )
def metal( v=1. ):
	n = int( 4.5 * SR ); t = np.arange( n ) / SR; y = sum( np.sin( 2 * np.pi * f * ( 1 + .004 * np.sin( 2 * np.pi * .4 * t + q ) ) * t + q ) * np.exp( -t * d ) for f, d, q in zip( rng.uniform( 130, 1500, 11 ), rng.uniform( .7, 2.4, 11 ), rng.uniform( 0, 6, 11 ) ) ); y *= env( n, .5, 2.5 ) * v * .02; return np.stack( ( y, np.roll( y, 380 ) ), 1 )
class Piece:
	def __init__( o, s ): o.n = int( s * SR ); o.y = np.zeros( ( o.n, 2 ) )
	def add( o, t, x ): i = ( int( t * SR ) + np.arange( len( x ) ) ) % o.n; np.add.at( o.y, i, x )
	def save( o, name, wetness=.32, s=2.6, peak=.80 ):
		n = int( s * SR ); L = []
		for c in ( 0, 1 ): ir = rng.normal( 0, 1, n ) * np.exp( -np.arange( n ) / SR * 6.9 / s ); ir = flt( ir, [ 160, 4200 ], 'band', 1 ); ir /= np.sqrt( ( ir ** 2 ).sum() ); d = np.concatenate( ( o.y[ -n:, c ], o.y[ :, c ] ) ); L.append( o.y[ :, c ] + fftconvolve( d, ir )[ n:n + o.n ] * wetness )
		y = np.stack( L, 1 ); y = np.tanh( y / np.percentile( np.abs( y ), 99.8 ) * .85 ) * peak; w = wave.open( f'/tmp/{ name }.wav', 'wb' ); w.setparams( ( 2, 2, SR, 0, 'NONE', '' ) ); w.writeframes( ( y * 32767 ).astype( '<i2' ).tobytes() ); w.close(); subprocess.run( [ 'ffmpeg', '-y', '-loglevel', 'error', '-i', f'/tmp/{ name }.wav', '-c:a', 'libvorbis', '-q:a', '4', O + name + '.ogg' ], check=True ); os.remove( f'/tmp/{ name }.wav' ); print( name, round( o.n / SR, 1 ), 's  loudness', round( 20 * np.log10( np.sqrt( ( y ** 2 ).mean() ) ), 1 ) )
D = 50  # D3
def song( name, chords, tune, bright, pv, sv, bar=6. ):
	p = Piece( bar * len( chords ) )
	for i, c in enumerate( chords ):
		t = i * bar; p.add( t, low( c[ 0 ] - 12, bar + 1.2, .8 ) )
		for q, m in enumerate( c ): p.add( t + rng.random() * .12, strings( m, bar - .4, sv * ( 1. if q else 1.2 ), bright ) )
		for q in range( 6 ): p.add( t + q * bar / 6 + rng.normal( 0, .012 ), piano( c[ ( q * 2 ) % len( c ) ] + ( 12 if q in ( 1, 2, 4 ) else 0 ), .8, pv * ( .55 if q else .75 ) ) )
	for b, m, s in tune: p.add( b * bar, piano( m, s, pv * 1.15 ) ); p.add( b * bar, strings( m + 12, s, sv * .55, bright * 1.3, .5, 1.1 ) )
	p.save( name )
song( 'theme', [ [ 50, 57, 62, 65 ], [ 46, 53, 62, 65 ], [ 53, 57, 60, 65 ], [ 48, 55, 60, 64 ], [ 50, 57, 62, 65 ], [ 46, 53, 58, 65 ], [ 55, 58, 62, 67 ], [ 45, 52, 61, 64 ] ], [ ( 0, 74, 2 ), ( .5, 76, 1.5 ), ( .83, 77, 1 ), ( 1, 77, 3 ), ( 1.66, 74, 1.5 ), ( 2, 72, 3 ), ( 2.66, 69, 1.5 ), ( 3, 67, 4 ), ( 4, 69, 2 ), ( 4.5, 74, 2 ), ( 5, 77, 3 ), ( 5.66, 76, 1.5 ), ( 6, 74, 3 ), ( 6.66, 70, 1.5 ), ( 7, 69, 3 ), ( 7.5, 73, 2.4 ) ], 1100, 1., .8 )
song( 'hope', [ [ 53, 60, 65, 69 ], [ 48, 55, 64, 67 ], [ 50, 57, 65, 69 ], [ 46, 53, 62, 65 ], [ 53, 57, 65, 72 ], [ 48, 55, 64, 72 ], [ 46, 58, 62, 65 ], [ 48, 55, 60, 64 ] ], [ ( 0, 77, 2 ), ( .5, 81, 2 ), ( 1, 79, 3 ), ( 1.66, 76, 1.5 ), ( 2, 77, 2 ), ( 2.5, 74, 2 ), ( 3, 72, 4 ), ( 4, 81, 2 ), ( 4.5, 84, 2 ), ( 5, 83, 1.5 ), ( 5.33, 79, 3 ), ( 6, 77, 2 ), ( 6.5, 74, 2 ), ( 7, 76, 2 ), ( 7.5, 79, 2.4 ) ], 1700, 1.05, .85 )
# a room with a map in it: pulse, clock, strings that climb and do not arrive
b = 60 / 92; p = Piece( b * 4 * 20 )
for i in range( 20 ):
	t = i * b * 4; r = [ 38, 38, 34, 36 ][ i // 5 ]
	for q in range( 16 ): n = int( .16 * SR ); x = np.sin( 2 * np.pi * hz( r ) * np.arange( n ) / SR ) + .6 * np.sign( np.sin( 2 * np.pi * hz( r + 12 ) * np.arange( n ) / SR ) ) * .3; x = flt( x, 260 + 420 * ( i / 20 ) ) * np.exp( -np.arange( n ) / SR * 13 ); p.add( t + q * b / 4, np.stack( ( x, x ), 1 ) * .20 * ( 1 if q % 4 == 0 else .6 ) )
	for q in range( 8 ): p.add( t + q * b / 2, tick( .5 if q % 2 else .8, 3200 if q % 4 else 2300 ) )
	if i % 2 == 0: p.add( t, drum( 43, 1.8, .8, .15 ) ); p.add( t, strings( [ 62, 63, 65, 63, 62, 65, 67, 68, 69, 70 ][ i // 2 ], b * 7, .8, 1300 ) ); p.add( t, strings( r + 12, b * 7.4, 1., 700 ) )
	if i % 5 == 4: p.add( t + b * 2, metal( 1.6 ) )
p.save( 'brief', .28, 2.2 )
p = Piece( 56. )  # streets where nobody should be
for i in range( 8 ): p.add( i * 7., low( [ 26, 26, 27, 26, 24, 26, 27, 25 ][ i ], 9.5, 1.3, .11 ) ); p.add( i * 7. + 1.5, strings( [ 74, 75, 73, 74, 81, 80, 75, 73 ][ i ], 5.2, .34, 2600, 2.2, 2.4 ) ); p.add( i * 7. + 3.5 + rng.random() * 2, metal( 1.5 ) )
for i in range( 5 ): p.add( 5 + i * 11.2, piano( [ 38, 50, 39, 45, 37 ][ i ], 3, .8 ) )
p.save( 'dread', .55, 3.6, .7 )
b = 60 / 108; p = Piece( b * 4 * 16 )  # when they come
for i in range( 16 ):
	t = i * b * 4; r = [ 38, 38, 41, 36, 38, 38, 34, 36 ][ i // 2 ]
	for q in range( 16 ):
		if q in ( 0, 3, 6, 8, 11, 14 ) or i % 4 == 3 and q > 11: p.add( t + q * b / 4 + rng.normal( 0, .004 ), drum( 50 if q in ( 0, 8 ) else 78, .7, 1. if q in ( 0, 8 ) else .55, .5 ) )
		x = strings( r + ( 0 if q % 4 else 12 ) + ( 1 if q in ( 6, 7 ) else 0 ), .10, 1.5 if q % 4 == 0 else .95, 1700, .012, .09 ); p.add( t + q * b / 4, x )
		if q % 2: p.add( t + q * b / 4, tick( .5, 5200 ) )
	if i % 2 == 0: [ p.add( t, strings( m, b * 7, .75, 1700, .3, .8 ) ) for m in ( r + 24, r + 31, r + 36 + ( i % 4 == 2 ) ) ]
	if i % 4 == 3: p.add( t + b * 2, metal( 1.5 ) )
p.save( 'fight', .22, 1.6, .82 )
