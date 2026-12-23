# gear_sounds.py <game/snd> : steel, leather and cloth on a moving man. Every plate is a small damped shell: a knock with noise in it, over a few low, short tones; many small knocks make a rustle.
import sys, numpy as np, wave; from scipy.signal import butter, sosfilt, fftconvolve
O = sys.argv[ 1 ]; SR = 44100; g = np.random.default_rng( 5 ); T = lambda s: np.arange( int( s * SR ) ) / SR
def band( x, a, b ): return sosfilt( butter( 2, [ a, min( b, 20000 ) ], 'band', fs=SR, output='sos' ), x )
def plate( size, hard ):  # size 1 = a breastplate, .3 = a finger's lame
	t = T( .16 + .22 * size ); f0 = 420 / size ** .55 * g.uniform( .85, 1.15 ); y = np.zeros( len( t ) )
	for i, r in enumerate( ( 1, 1.58, 2.24, 2.92, 3.76, 5.1, 6.6 ) ): y += np.sin( 6.2832 * f0 * r * g.uniform( .97, 1.03 ) * t + g.uniform( 0, 6 ) ) * np.exp( -t / ( .030 * size ** .6 / ( 1 + i * .45 ) * g.uniform( .7, 1.3 ) ) ) * ( .9 / ( 1 + i * .55 ) ) * ( .35 + .65 * hard if i > 2 else 1 )
	k = band( g.standard_normal( len( t ) ), 900, 7000 + 6000 * hard ) * np.exp( -t / ( .004 + .006 * size ) ); s = band( g.standard_normal( len( t ) ), 2200, 9000 ) * np.exp( -t / .035 ) * .16; a = np.minimum( t / .0012, 1 ); return ( y * .42 + k * 1.1 + s ) * a * hard
def cloth( s, lo=250, hi=3200, bumps=5 ):
	t = T( s ); e = sum( np.exp( -( ( t - g.uniform( .1, .8 ) * s ) / ( s * g.uniform( .05, .13 ) ) ) ** 2 ) * g.uniform( .4, 1 ) for _ in range( bumps ) ); return band( g.standard_normal( len( t ) ), lo, hi ) * e
def lay( s, L ):
	y = np.zeros( int( s * SR ) )
	for at, x, v in L: i = int( at * SR ); n = min( len( x ), len( y ) - i ); y[ i:i + n ] += x[ :n ] * v if n > 0 else 0
	return y
room = np.exp( -T( .11 ) / .020 ) * g.standard_normal( len( T( .11 ) ) ) * .05; room[ 0 ] = 1
def save( n, y, top ):
	y = fftconvolve( y, room )[ :len( y ) ]; y = sosfilt( butter( 1, 9500, 'low', fs=SR, output='sos' ), sosfilt( butter( 2, 90, 'high', fs=SR, output='sos' ), y ) ); y = np.tanh( y / np.abs( y ).max() * 1.5 ) / np.tanh( 1.5 ) * top; e = int( .03 * SR ); y[ -e: ] *= np.linspace( 1, 0, e )
	w = wave.open( f'{ O }/{ n }.wav', 'wb' ); w.setparams( ( 1, 2, SR, 0, 'NONE', '' ) ); w.writeframes( ( y * 32767 ).astype( '<i2' ).tobytes() ); w.close(); F = np.abs( np.fft.rfft( y ) ) ** 2; print( n, round( len( y ) / SR, 2 ), 's, middle of the sound', int( ( F * np.fft.rfftfreq( len( y ), 1 / SR ) ).sum() / F.sum() ), 'Hz' )
def rustle( s, n, big, lo=.05, hi=.75 ): return [ ( g.uniform( lo, hi ) * s, plate( g.uniform( .25, big ), g.uniform( .15, .8 ) ), g.uniform( .3, 1 ) ) for _ in range( n ) ]
for i in range( 6 ): s = .5; save( f'armour_{ i }', lay( s, [ ( 0, cloth( s ), .55 ) ] + rustle( s, 9, .8 ) ), .34 )
for i in range( 4 ): s = .42; save( f'leap_{ i }', lay( s, [ ( 0, cloth( .36, 180, 2200, 3 ), 1.1 ) ] + rustle( s, 5, .55, .03, .5 ) ), .30 )  # knees and arms swing up
for i in range( 4 ):  # all of it comes down on him at once, then settles
	s = .75; t = T( .22 ); thud = np.sin( 6.2832 * ( 58 * t + 34 * .03 * ( 1 - np.exp( -t / .03 ) ) ) ) * np.exp( -t / .055 ) * np.minimum( t / .002, 1 ); save( f'touchdown_{ i }', lay( s, [ ( 0, thud, 1.6 ), ( 0, band( g.standard_normal( len( t ) ), 90, 900 ) * np.exp( -t / .035 ), 1.4 ), ( .004, plate( 1.1, .8 ), .8 ), ( .012, plate( .8, .7 ), .7 ), ( .03, cloth( .4 ), .5 ) ] + rustle( s, 8, .6, .04, .45 ) ), .5 )
