# sounds.py : the game's sounds, all cut from real recordings ( public domain, FSD50K / Freesound ) -> game/snd/<name>_<n>.wav, 48 kHz mono
import os, sys, wave, json, numpy as np
from notes import load, SR; from scipy.signal import butter, sosfiltfilt, resample_poly, fftconvolve
O = os.path.dirname( os.path.abspath( __file__ ) ) + '/../game/snd/'; os.makedirs( O, exist_ok=True ); memo = {}; db = lambda x: 10 ** ( x / 20 ); used = set()
def src( i ):
	i = str( i ); used.add( i )
	if i not in memo: x = load( i ); memo[ i ] = x.mean( 1 ) if x.ndim > 1 else x
	return memo[ i ]
def filt( x, hp=0, lp=0, n=2 ):
	if hp: x = sosfiltfilt( butter( n, hp, 'high', fs=SR, output='sos' ), x )
	if lp and lp < SR * .48: x = sosfiltfilt( butter( n, lp, 'low', fs=SR, output='sos' ), x )
	return x
def onsets( x, gap=.18, k=3.2 ):  # where something begins
	h = int( .004 * SR ); e = np.sqrt( np.convolve( filt( x, 90 ) ** 2, np.ones( h ) / h, 'same' ) )[ ::h ]; fl = np.percentile( e, 40 ) + 1e-5; out = []; last = -9.
	for i in range( 3, len( e ) - 3 ):
		if e[ i ] > max( k * e[ max( 0, i - 8 ):i - 1 ].mean(), 6 * fl, .06 * e.max() ) and i * h / SR - last > gap: out.append( max( 0, i * h - int( .008 * SR ) ) ); last = i * h / SR
	return out
def fade( x, i=.002, o=.06 ): n = len( x ); a, b = max( 1, int( i * SR ) ), max( 1, min( n, int( o * SR ) ) ); x = x.copy(); x[ :a ] *= np.linspace( 0, 1, a ); x[ -b: ] *= np.cos( np.linspace( 0, np.pi / 2, b ) ) ** 2; return x
def tail( x, d=.5 ):  # stop when it has died away
	h = int( .02 * SR ); e = np.sqrt( np.convolve( x ** 2, np.ones( h ) / h, 'same' ) ); q = np.nonzero( e > e.max() * .006 )[ 0 ]; return x[ :max( int( .08 * SR ), q[ -1 ] + int( .03 * SR ) ) ]
def room( x, sec, wet, lo=250, hi=5200, pre=.006, seed=1 ): n = int( sec * SR ); t = np.arange( n ) / SR; ir = filt( np.random.default_rng( seed ).normal( size=n ), lo, hi, 1 ) * np.exp( -6.9 * t / sec ) * np.clip( t / .004, 0, 1 ); ir /= np.sqrt( ( ir ** 2 ).sum() ); y = fftconvolve( x, ir ); p = int( pre * SR ); out = np.zeros( len( y ) + p ); out[ :len( x ) ] += x; out[ p: ] += y * wet; return out
def save( name, x, peak=-1., lead=True ): x = x / ( np.abs( x ).max() + 1e-9 ) * db( peak ); w = wave.open( O + name + '.wav', 'wb' ); w.setnchannels( 1 ); w.setsampwidth( 2 ); w.setframerate( SR ); w.writeframes( ( x * 32767 ).astype( np.int16 ).tobytes() ); w.close(); return round( len( x ) / SR, 2 )
def hits( name, ids, each, sec, peak=-3., hp=60, lp=0, gap=.18, at=None, sp=1., wet=0., rm=.4, skip=0 ):
	n = 0; got = []
	for i in ids:
		x = filt( src( i ), hp, lp ); on = onsets( x, gap ) if at is None else [ int( a * SR ) for a in at ]; q = [ ( np.abs( x[ o:o + int( .25 * SR ) ] ).max(), o ) for o in on ]; q = [ o for _, o in sorted( q, reverse=True )[ skip:skip + each ] ]
		for o in q:
			nx = min( [ a for a in on if a > o ] + [ len( x ) ] ); y = x[ o:min( o + int( sec * SR ), nx if nx - o > .12 * SR else len( x ) ) ]
			if sp != 1.: y = resample_poly( y, 100, int( round( 100 * sp ) ) )
			if wet: y = room( y, rm, wet )
			got.append( save( f'{ name }_{ n }', fade( tail( y ) ), peak ) ); n += 1
	print( name, n, got )
def peaks( i, n, gap=.3 ):
	x = np.abs( filt( src( i ), 90 ) ); out = []
	for _ in range( n ): p = int( np.argmax( x ) ); out.append( max( 0, p / SR - .012 ) ); x[ max( 0, p - int( gap * SR ) ):p + int( gap * SR ) ] = 0
	return out
def seat( name, parts, peak=-3., wet=0., rm=.3 ):  # several pieces on one line: [ source, from, to, when, dB, lp ]
	y = np.zeros( int( 3 * SR ) )
	for i, a, b, t, g, lp in parts: x = filt( src( i ), 50, lp )[ int( a * SR ):int( b * SR ) ]; q = np.nonzero( np.abs( x ) > .12 * np.abs( x ).max() )[ 0 ][ 0 ]; x = fade( x[ max( 0, q - int( .004 * SR ) ): ], .001, .03 ); x = x / np.abs( x ).max() * db( g ); s = int( t * SR ); y[ s:s + len( x ) ] += x
	y = tail( y ); y = room( y, rm, wet ) if wet else y; print( name, save( name, fade( y ), peak ) )
def cut_( name, L, peak=-3., hp=25, out=.8 ):  # [ source, from, to ]
	for n, ( i, a, b ) in enumerate( L ): x = filt( src( i ), hp )[ int( a * SR ):int( b * SR ) ]; print( name, n, save( f'{ name }_{ n }', fade( x, .004, out ), peak ) )
def extra():  # weather and things that break
	cut_( 'thunder', [ ( 399326, 4.9, 20. ), ( 399327, 1.6, 22. ), ( 341947, 4.4, 16.5 ), ( 427551, .65, 9. ), ( 434126, 2., 12.5 ) ], -2, 22, 2.5 )
	cut_( 'pane', [ ( 173600, 0, 2.2 ), ( 173608, 0, 2.6 ), ( 173611, 0, 3. ), ( 173559, 0, 3. ) ], -2, 80, .4 ); cut_( 'china', [ ( 430702, .22, 2. ), ( 127543, 0, .9 ), ( 389804, .22, 1. ) ], -3, 90, .2 ); cut_( 'frame', [ ( 156578, 0, 1.5 ) ], -3, 70, .2 )
def shots():
	ar, sc, nine, m9, gs = src( 432366 ), src( 231245 ), src( 427592 ), src( 138679 ), src( 148831 ); on = onsets( sc, .5, 4 ); print( 'scar', [ round( o / SR, 2 ) for o in on ], 'gun side', [ round( o / SR, 2 ) for o in onsets( gs, .3 ) ] )
	pk = lambda x, a, b: int( a * SR ) + int( np.argmax( np.abs( x[ int( a * SR ):int( b * SR ) ] ) ) )
	near = [ ( ar, pk( ar, 0, .3 ) ) ]; g = [ pk( gs, o / SR, o / SR + .05 ) for o in onsets( gs, .3 )[ :4 ] ]; s = [ pk( sc, a, a + .1 ) for a in [ o / SR for o in on[ :4 ] ] ]; P = int( .0025 * SR ); r = np.random.default_rng( 4 ); nrm = lambda x: x / np.abs( x ).max()
	for k in range( 4 ):
		y = np.zeros( int( 1.1 * SR ) ); add = lambda x, p, a, hp, lp, o: y.__iadd__( np.pad( fade( nrm( filt( x[ max( 0, p - P ):p + int( a * SR ) ], hp, lp ) ), .001, a * .7 ), ( 0, len( y ) ) )[ :len( y ) ] * db( o ) )
		add( gs, g[ k % len( g ) ], .20, 120, 0, 0. ); add( ar, near[ 0 ][ 1 ], .30, 35, 7000 + 900 * k, -3. ); add( sc, s[ k % len( s ) ], .9, 60, 5200, -9. ); y = np.tanh( y * 1.6 ); save( f'rifle_{ k }', fade( y, .0005, .5 ), -.5 )
		z = nrm( filt( sc[ max( 0, s[ k % len( s ) ] - P ):s[ k % len( s ) ] + int( 1.6 * SR ) ], 90, 4200 ) ); save( f'rifle_room_{ k }', fade( np.concatenate( [ np.zeros( int( .004 * SR ) ), z ] ), .02, .9 ), -4. )
	for k, ( x, p ) in enumerate( ( ( nine, pk( nine, .05, .3 ) ), ( m9, pk( m9, 0, .4 ) ) ) ): y = fade( nrm( x[ max( 0, p - P ):p + int( .55 * SR ) ] ), .0005, .4 ); z = filt( y, 45, 9000 - 1500 * k ); save( f'pistol_{ k }', z, -1. ); save( f'pistol_{ k + 2 }', filt( resample_poly( y, 100, 97 ), 45, 8000 ), -1. )
	x = nrm( filt( sc[ s[ 0 ] - P:s[ 0 ] + int( 2.0 * SR ) ], 70, 1500 ) ); save( 'far_shot_0', fade( room( x, 1.6, .5, 120, 1400, .03 ), .006, .8 ), -3. ); x = nrm( filt( ar[ near[ 0 ][ 1 ] - P: ], 60, 1100 ) ); save( 'far_shot_1', fade( room( x, 1.9, .6, 120, 1200, .04, 2 ), .006, .8 ), -3. )
if __name__ == '__main__':
	shots(); K = '/home/user/claud/knight-island/game/snd/'
	hits( 'step_wood', [ 388504, 388509 ], 4, .38, -6 ); hits( 'step_stone', [ 422756, 431902 ], 4, .38, -6 ); hits( 'step_wet', [ 404472 ], 7, .40, -6 ); hits( 'step_rug', [ 390583 ], 5, .35, -9 ); hits( 'step_metal', [ 421134 ], 1, .6, -6 ); hits( 'step_stair', [ 425672 ], 6, .36, -6 ); hits( 'boot', [ 405112 ], 3, .4, -6 )
	hits( 'handle', [ 232763 ], 2, .5, -8, gap=.1, at=peaks( 232763, 2 ) ); hits( 'shut', [ 402523, 413272 ], 1, .9, -4 ); hits( 'slam', [ 413274, 421487 ], 1, 1.2, -1 ); hits( 'bump', [ 406628 ], 2, .5, -5 ); hits( 'smash', [ 232761, 164663 ], 1, 1.1, -1 ); hits( 'crackwood', [ 164472, 351422 ], 2, .7, -2 ); hits( 'glass', [ 389793, 245410, 173601 ], 1, 1.4, -2 ); hits( 'glasstep', [ 208696 ], 4, .35, -8 ); hits( 'knock', [ 193854 ], 1, 1.6, -4, at=peaks( 193854, 1 ) ); hits( 'shell', [ 337233 ], 6, .55, -8, 300 ); hits( 'clank', [ 148838 ], 3, .5, -4, 700 ); hits( 'click', [ 94122 ], 1, .2, -8 )
	hits( 'armour', [ 431156 ], 5, .4, -8, 250, 5500 ); hits( 'cloth', [ 396429 ], 3, .6, -10, 120, 0, at=peaks( 396429, 3, .5 ) )
	seat( 'magout', [ [ 399011, .235, .34, 0, -8, 0 ], [ 149177, 1.02, 1.3, .035, -3, 0 ] ], -6 ); seat( 'magin', [ [ 145209, 6.76, 7.02, 0, -4, 6000 ], [ 149177, 1.02, 1.3, .07, -6, 5000 ] ], -6 ); seat( 'seat', [ [ 149177, 1.02, 1.2, 0, -2, 3500 ], [ 431156, peaks( 431156, 1 )[ 0 ], peaks( 431156, 1 )[ 0 ] + .2, .004, -8, 3000 ] ], -4 ); seat( 'release', [ [ 145209, 7.10, 7.6, 0, 0, 0 ], [ 399011, .235, .34, .002, -10, 0 ] ], -4 ); seat( 'catch', [ [ 399011, .235, .34, 0, 0, 5000 ] ], -12 ); seat( 'dry', [ [ 399011, .235, .34, 0, 0, 0 ] ], -8 ); seat( 'draw', [ [ 145209, .3, .7, 0, 0, 0 ] ], -8 ); seat( 'magdrop', [ [ 148838, peaks( 148838, 1 )[ 0 ] + .02, peaks( 148838, 1 )[ 0 ] + .30, 0, -4, 2500 ], [ 431156, peaks( 431156, 1 )[ 0 ], peaks( 431156, 1 )[ 0 ] + .3, .0, -4, 4000 ] ], -8 )
	for i, ( a, b ) in enumerate( ( ( 422756, 0 ), ( 431902, 1 ), ( 422756, 2 ) ) ): c, d = peaks( a, 3 )[ b ], peaks( 164472, 1 )[ 0 ]; seat( f'hit_{ i }', [ [ 164472, d, d + .10, 0, 0, 0 ], [ a, c, c + .22, .004, -5, 0 ], [ 208696, peaks( 208696, 3 )[ i ], peaks( 208696, 3 )[ i ] + .3, .05, -16, 6000 ] ], -3 )
	extra()
	json.dump( sorted( used ), open( O + 'from.json', 'w' ) )
