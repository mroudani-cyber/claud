# notes.py : measures every recorded orchestra note: pitch, where it starts, how loud -> notes.json
import os, json, glob, wave, numpy as np
W = os.environ[ 'W' ]; R = W + '/snd/raw/'; SR = 48000
G = dict( cello_sus='372815 372817 372819 372833 372820 372824 372821 372822', cello_trem='372853 372842 372854 372855 372844 372857 372845 372858 372849 372862 372850 372860 372852', cello_spic='372762 372776 372778 372791 372766 372767 372793 372771 372769 372782 372773 372799 372788 372808 372806', cello_pizz='372713 372726 372730 372734 372715', viola_trem='374484 374485 374476', viola_sus='374454 374443 374444 374457 374462', viola_spic='374404 374392 374410 374419', violin_trem='374600 374613 374614 374606 374609', violin_spic='374534 374537 374538 374541 374544 374575', timp='373910 373915 373919 373911 373916 373920 373912 373917 373914 373928 373918 373922', roll='373938 373944 373939 373945 373940 373937 373943 373941', organ_q='373706 373727 373710 373731 373714 373707 373728 373708 373729 373709', organ_f='373674 373675 373676 373677 373678', tuba='374265 374250 374252 374261 374256 374263 374269', trombone='374002 374003 374018 374029 374010 374022 374035 374037 374043', horn='373261 373244 373269', harp='373558 373564 373569 373554 373562 373555 373567', solo='373752 373760 373778 373792 373769' )
def load( i ):
	w = wave.open( R + i + '.wav' ); n, c, b, r = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate(); d = w.readframes( n ); a = np.frombuffer( d, np.int16 ).astype( float ) / 32768 if b == 2 else np.frombuffer( d, np.int32 ).astype( float ) / 2 ** 31 if b == 4 else ( np.frombuffer( d, np.uint8 ).reshape( -1, 3 ).astype( np.int32 ) @ np.array( ( 1 << 8, 1 << 16, 1 << 24 ), np.int64 ) ).astype( np.int32 ).astype( float ) / 2 ** 31; a = a.reshape( -1, c )
	if r != SR: from scipy.signal import resample_poly; from math import gcd; g = gcd( r, SR ); a = resample_poly( a, SR // g, r // g, axis=0 )
	return a if c > 1 else np.repeat( a, 2, 1 )
def f0( x, lo=28., hi=1100. ):  # YIN over several windows, the middle value
	n = 16384; o = []
	for s in range( 0, max( 1, len( x ) - n ), max( 1, ( len( x ) - n ) // 9 ) ):
		y = x[ s:s + n ]
		if len( y ) < n or np.abs( y ).max() < 1e-4: continue
		y = y - y.mean(); T = int( SR / lo ) + 2; F = np.fft.rfft( y, 2 * n ); ac = np.fft.irfft( F * np.conj( F ) )[ :T ]; e = np.cumsum( y * y ); tot = e[ -1 ]; d = np.array( [ tot - ( e[ t - 1 ] if t else 0 ) + e[ n - 1 - t ] for t in range( T ) ] ) - 2 * ac; c = np.ones( T ); c[ 1: ] = d[ 1: ] * np.arange( 1, T ) / np.maximum( np.cumsum( d[ 1: ] ), 1e-12 ); a = int( SR / hi ); ok = np.flatnonzero( c[ a: ] < .18 ); t = a + ( ok[ 0 ] if len( ok ) else int( np.argmin( c[ a: ] ) ) )
		while t + 1 < T - 1 and c[ t + 1 ] < c[ t ]: t += 1
		t = min( t, T - 2 ); p = ( c[ t - 1 ] - c[ t + 1 ] ) / ( 2 * ( c[ t - 1 ] - 2 * c[ t ] + c[ t + 1 ] ) + 1e-12 ); o.append( ( SR / ( t + p ), c[ t ] ) )
	if not o: return 0, 1
	o = np.array( o ); return float( np.median( o[ :, 0 ] ) ), float( np.median( o[ :, 1 ] ) )
NN = 'C C# D D# E F F# G G# A A# B'.split()
if __name__ == '__main__':
	J = {}
	for g, ids in G.items():
		for i in ids.split():
			if not os.path.exists( R + i + '.wav' ): print( g, i, 'missing' ); continue
			a = load( i ); m = a.mean( 1 ); env = np.sqrt( np.convolve( m * m, np.ones( 960 ) / 960, 'same' ) ); pk = env.max(); on = int( np.argmax( env > pk * .08 ) ); off = len( env ) - int( np.argmax( env[ ::-1 ] > pk * .05 ) ); f, q = f0( m[ on + 2400:off ] if off - on > 24000 else m[ on:off ] ); midi = 69 + 12 * np.log2( max( f, 1 ) / 440 ); k = int( round( midi ) ); t = json.load( open( glob.glob( f'{ W }/snd/meta/{ i }*' )[ 0 ] ) ) if glob.glob( f'{ W }/snd/meta/{ i }*' ) else {}; J[ i ] = dict( g=g, midi=round( midi, 3 ), q=round( q, 3 ), on=on, off=off, rms=float( np.sqrt( ( m[ on:off ] ** 2 ).mean() ) ), peak=float( np.abs( a ).max() ), title=t.get( 'title', '' ) if isinstance( t, dict ) else '' ); print( g, i, NN[ k % 12 ] + str( k // 12 - 1 ), '%+.0f ct' % ( ( midi - k ) * 100 ), 'clear' if q < .2 else 'UNSURE', round( ( off - on ) / SR, 2 ), 's', J[ i ][ 'title' ][ :60 ] )
	json.dump( J, open( W + '/snd/notes/notes.json', 'w' ), indent=0 )
