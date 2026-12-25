# sounds2.py : Mission 2: machines, guns, fire, people; real recordings again. python3 sounds2.py
import numpy as np, json, os
import sounds as S; from sounds import src, filt, fade, room, save, db, SR, O, tail
from scipy.signal import resample_poly
def cut( i, a, b, hp=40, lp=0 ): return filt( src( i ), hp, lp )[ int( a * SR ):int( b * SR ) ].copy()
def pitch( x, k ): return resample_poly( x, 1000, int( round( 1000 * k ) ) )
def loop( x, over=.5 ):  # its end runs into its beginning; the loudness is made even first
	h = int( .25 * SR ); e = np.sqrt( np.convolve( x ** 2, np.ones( h ) / h, 'same' ) + 1e-9 ); x = x * ( np.median( e ) / e ) ** .8; n = int( over * SR ); t = np.linspace( 0, np.pi / 2, n ); y = x[ :-n ].copy(); y[ :n ] = y[ :n ] * np.sin( t ) + x[ -n: ] * np.cos( t ); return y
def mix( *a ):  # [ sound, when, dB ]
	n = max( len( x ) + int( t * SR ) for x, t, g in a ); y = np.zeros( n )
	for x, t, g in a: s = int( t * SR ); y[ s:s + len( x ) ] += x / ( np.abs( x ).max() + 1e-9 ) * db( g )
	return y
def put( n, x, peak=-3. ): print( n, save( n, x, peak ) )
if __name__ == '__main__':
	put( 'bike_low_0', loop( pitch( cut( 432304, .3, 10.2, 30, 900 ), .8 ), .8 ), -4 )
	put( 'bike_hum_0', loop( pitch( cut( 364866, 1.2, 5.2, 300, 6000 ), 1.35 ), .6 ), -4 )
	put( 'truck_idle_0', loop( pitch( cut( 425268, .2, 8.2, 30, 2600 ), .72 ), .8 ), -5 )
	put( 'truck_go_0', loop( cut( 406194, 4.0, 8.6, 35, 5000 ), .8 ), -4 ); put( 'gun_idle_0', loop( cut( 432304, .3, 10.2, 40, 2500 ), .8 ), -6 ); put( 'gun_go_0', loop( pitch( cut( 406194, 4.2, 8.4, 45, 7000 ), 1.28 ), .7 ), -4 )
	put( 'tank_idle_0', loop( pitch( cut( 425268, .2, 8.2, 25, 2200 ), .62 ), .8 ), -4 ); sq = loop( cut( 417657, 3.2, 8.4, 250, 7000 ), .6 ); eng = loop( pitch( cut( 425268, .2, 8.2, 25, 4000 ), .92 ), .8 ); n = min( len( sq ), len( eng ) ); put( 'tank_go_0', loop( eng[ :n ] / np.abs( eng ).max() + .42 * sq[ :n ] / np.abs( sq ).max(), .5 ), -4 )
	put( 'tyre_0', loop( cut( 417657, 14.5, 19.5, 120, 3800 ), .6 ), -6 ); put( 'brakes_0', fade( cut( 393663, .25, 2.6, 120 ), .004, .5 ), -5 )
	g = cut( 336888, 0, 9.4, 50 ); put( 'gate_0', fade( g[ :int( 4.2 * SR ) ], .01, .4 ), -4 ); put( 'ramp_0', fade( cut( 209772, .05, 1.9, 40 ), .002, .4 ), -3 ); put( 'gate_1', fade( g[ int( 4.6 * SR ):int( 8.2 * SR ) ], .01, .5 ), -4 )
	c = [ filt( src( i ), 35 ) for i in ( 67520, 67522, 67517 ) ]
	for k, ( a, sec ) in enumerate( ( ( c[ 0 ], 2.6 ), ( c[ 1 ], 3.0 ) ) ): put( f'cannon_{ k }', fade( room( mix( [ a, 0, 0 ], [ pitch( filt( a, 30, 240 ), .55 ), .004, 1 ] ), sec, .34, 60, 2600, .03, 3 + k ), .0005, .8 ), -1 )
	th = [ x for x in sorted( os.listdir( O ) ) if x.startswith( 'thunder' ) and x.endswith( '.wav' ) ]
	for k, ( i, p ) in enumerate( ( ( 198335, .62 ), ( 198347, .55 ), ( 67517, .60 ) ) ): x = tail( filt( src( i ), 28 ) ); x = pitch( x, p ); q = int( np.argmax( np.abs( x ) ) ); x = x[ max( 0, q - int( .004 * SR ) ):q + int( 2.6 * SR ) ]; put( f'blast_{ k }', fade( room( mix( [ x, 0, 0 ], [ pitch( filt( x, 25, 160 ), .7 ), .006, 2 ], [ filt( cut( 209772, .1, 1.6, 200 ), 200 ), .10, -14 ] ), 2.8, .38, 50, 2200, .02, 9 + k ), .0005, 1.0 ), -1 )
	for k, i in enumerate( ( 67575, 67573 ) ): x = filt( src( i ), 45 ); o = S.onsets( x, .06, 1.8 ); print( 'heavy', len( o ), [ round( v / SR, 3 ) for v in o ] ); a = o[ 0 ] if o else 0; b = o[ 1 ] if len( o ) > 1 else a + int( .1 * SR ); y = x[ a:max( b, a + int( .07 * SR ) ) ]; put( f'heavy_{ k }', fade( room( mix( [ y, 0, 0 ], [ pitch( y, .7 ), 0, -3 ] ), 1.0, .30, 90, 4200, .02, 20 + k ), .0004, .3 ), -1 )
	put( 'fire_0', loop( filt( src( 400409 ), 60 )[ :int( 12 * SR ) ], 1. ), -4 ); put( 'mob_0', loop( mix( [ cut( 360702, .2, 9.4, 120, 5200 ), 0, -2 ], [ cut( 316640, .2, 9.4, 160, 5200 ), 0, -7 ] ), 1. ), -4 ) ; r = filt( src( 361172 ), 90 ); print( 'steps', len( r ) / SR ); put( 'feet_0', loop( r[ int( 8. * SR ):int( 18. * SR ) ], 1. ), -5 )
	for k, i in enumerate( ( 220817, 220814 ) ): put( f'scream_{ k }', fade( filt( src( i ), 180, 6500 ), .02, .3 ), -4 )
	print( sorted( S.used ) ); p = O + 'from.json'; u = set( json.load( open( p ) ) ) | S.used; json.dump( sorted( u ), open( p, 'w' ) )
