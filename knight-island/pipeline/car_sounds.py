# car_sounds.py : engine under load and coasting (one loop each at 2000 turns), starter, tyres, doors, crashes, horn. All computed.
import os, wave, numpy as np; from scipy.signal import butter, sosfilt
O = os.path.dirname( os.path.abspath( __file__ ) ) + '/../game/snd/'; SR = 44100; g = np.random.default_rng( 8 ); T = lambda s: np.arange( int( s * SR ) ) / SR
band = lambda x, a, b, o=2: sosfilt( butter( o, [ a, b ], 'band', fs=SR, output='sos' ), x ); low = lambda x, f, o=2: sosfilt( butter( o, f, 'low', fs=SR, output='sos' ), x )
def save( n, y, top=.8 ): y = np.tanh( y / np.abs( y ).max() * 1.4 ) / np.tanh( 1.4 ) * top; w = wave.open( O + n + '.wav', 'wb' ); w.setparams( ( 1, 2, SR, 0, 'NONE', '' ) ); w.writeframes( ( y * 32767 ).astype( '<i2' ).tobytes() ); w.close(); print( n, round( len( y ) / SR, 2 ) )
def loop( f, s ):  # filtered twice round, so the end meets the beginning
	n = int( s * SR ); y = f( n ); return np.tile( y, 3 ), n
def engine( load ):  # eight cylinders, two turns each cycle: every bang a little different, always in the same order
	turns = 2000 / 60; cyc = turns / 2; s = 40 / cyc; n = int( round( s * SR ) ); y = np.zeros( n ); per = n / 40; amp = 1 + g.normal( 0, .16, 8 ); off = g.normal( 0, .010, 8 )
	for c in range( 40 ):
		for k in range( 8 ):
			i = int( ( c + ( k + off[ k ] ) / 8 ) * per ); L = 2600; t = np.arange( L ) / SR; a = amp[ k ] * ( 1 + g.normal( 0, .07 ) ); p = np.sin( 2 * np.pi * ( 92 if load else 74 ) * t ) * np.exp( -t * 90 ) + ( .55 if load else .2 ) * np.sin( 2 * np.pi * 235 * t + .4 ) * np.exp( -t * 150 ) + g.standard_normal( L ) * np.exp( -t * ( 420 if load else 300 ) ) * ( .5 if load else .16 ); np.add.at( y, ( i + np.arange( L ) ) % n, p * a )
	h = np.arange( n ) / n; y += .10 * np.sin( 2 * np.pi * round( turns * s ) * h ) + ( .06 if load else .03 ) * np.sin( 2 * np.pi * round( turns * s ) * 7 * h ) ; z = np.tile( y, 3 ); z = low( z, 3800 if load else 1500 ); z = z - low( z, 34 ); return z[ n:2 * n ]
save( 'engine_loop', engine( True ), .7 ); save( 'coast_loop', engine( False ), .7 )
n = int( 1.6 * SR ); x = np.tile( g.standard_normal( n ), 3 ); t = np.arange( 3 * n ) / SR; f = 940 + 0 * t; y = band( x, 780, 1250, 3 ) + .5 * band( x, 1900, 2700, 3 ) + .3 * band( x, 300, 600 ); y *= 1 + .35 * np.sin( 2 * np.pi * np.round( 31 * 1.6 ) / 1.6 * t ); save( 'skid_loop', y[ n:2 * n ], .6 )
x = np.tile( g.standard_normal( n ), 3 ); y = band( x, 60, 700 ) + .35 * band( x, 1200, 5200 ); save( 'roll_loop', y[ n:2 * n ], .5 )
s = 1.5; t = T( s ); y = np.zeros( len( t ) )
for i in range( 9 ): u = T( .16 ); a = int( ( .04 + i * .118 ) * SR ); b = ( np.sin( 2 * np.pi * ( 95 + 30 * np.sin( np.pi * u / .16 ) ) * u ) + .5 * np.sign( np.sin( 2 * np.pi * 380 * u ) ) * .4 + band( g.standard_normal( len( u ) ), 700, 2600 ) * .5 ) * np.sin( np.pi * u / .16 ) ** .6; y[ a:a + len( b ) ] += b
u = T( .45 ); a = int( 1.05 * SR ); y[ a:a + len( u ) ] += ( np.sin( 2 * np.pi * ( 60 * u + 60 * u * u ) ) * 1.6 + low( g.standard_normal( len( u ) ), 900 ) ) * np.exp( -u * 5 ) * np.minimum( u / .02, 1 ); save( 'starter', y, .7 )
for i in range( 2 ): t = T( .5 ); y = np.sin( 2 * np.pi * ( 82 - i * 9 ) * t ) * np.exp( -t * 22 ) * 1.4 + band( g.standard_normal( len( t ) ), 250, 2400 ) * np.exp( -t * 38 ) + np.roll( band( g.standard_normal( len( t ) ), 1500, 5200 ) * np.exp( -t * 90 ), int( .035 * SR ) ) * .8; save( f'cardoor_{ i }', y, .7 )
for i in range( 4 ):
	t = T( 1.5 ); y = np.sin( 2 * np.pi * ( 52 + 5 * i ) * t ) * np.exp( -t * 13 ) * 2. + band( g.standard_normal( len( t ) ), 120, 1800 ) * np.exp( -t * 16 ) * 1.6
	for q in range( 12 ): f0 = g.uniform( 260, 3200 ); d = int( g.uniform( 0, .10 ) * SR ); y += np.roll( np.sin( 2 * np.pi * f0 * t ) * np.exp( -t * g.uniform( 9, 34 ) ), d ) * g.uniform( .1, .34 )
	for q in range( 26 ): d = int( g.uniform( .05, .9 ) * SR ); f0 = g.uniform( 2800, 9000 ); m = len( t ) - d; y[ d: ] += np.sin( 2 * np.pi * f0 * t[ :m ] ) * np.exp( -t[ :m ] * g.uniform( 40, 130 ) ) * g.uniform( .03, .16 )
	save( f'crash_{ i }', y * np.minimum( ( 1.5 - t ) / .2, 1 ), .85 )
t = T( .9 ); y = sum( np.sign( np.sin( 2 * np.pi * f * t ) ) + .6 * np.sin( 4 * np.pi * f * t ) for f in ( 415, 523 ) ); y = band( y, 350, 3600 ) * np.minimum( t / .015, 1 ) * np.minimum( ( .9 - t ) / .05, 1 ); save( 'horn', y, .55 )
