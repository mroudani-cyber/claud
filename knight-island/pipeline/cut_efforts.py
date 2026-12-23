# cut_efforts.py <folder with eff*.wav pain*.wav from the voice service> <game/snd> : one short sound per file, levelled, as heard through a helmet's breaths
import sys, glob, wave, numpy as np; from scipy.signal import butter, sosfilt
A, O = sys.argv[ 1:3 ]; SR = 44100
for kind, out in ( ( 'eff', 'effort' ), ( 'pain', 'pain' ) ):
	c = 0
	for f in sorted( glob.glob( f'{ A }/{ kind }[0-9].wav' ) ):
		d = open( f, 'rb' ).read(); y = np.frombuffer( d[ 44:44 + ( len( d ) - 44 ) // 2 * 2 ], '<i2' ) / 32768; n = 441; e = np.array( [ np.sqrt( ( y[ i:i + 2 * n ] ** 2 ).mean() ) for i in range( 0, len( y ) - 2 * n, n ) ] ); on = e > .012; i = 0
		while i < len( on ):
			if not on[ i ]: i += 1; continue
			j = i
			while j < len( on ) and on[ j:j + 6 ].any(): j += 1
			if .12 < ( j - i ) * n / SR < 1.1 and e[ i:j ].max() > .06:
				s = y[ max( 0, i - 1 ) * n:( j + 3 ) * n ].copy(); a = sosfilt( butter( 2, [ 380, 1500 ], 'band', fs=SR, output='sos' ), s ); s = sosfilt( butter( 1, 5200, 'low', fs=SR, output='sos' ), s ) + a * .5; r = np.zeros( len( s ) + 900 ); r[ :len( s ) ] = s
				for d_, v in ( ( 210, .22 ), ( 390, .14 ), ( 760, .07 ) ): r[ d_:d_ + len( s ) ] += s * v
				r *= .5 / np.abs( r ).max(); k = min( 1300, len( r ) // 3 ); r[ -k: ] *= np.linspace( 1, 0, k ); w = wave.open( f'{ O }/{ out }_{ c }.wav', 'wb' ); w.setparams( ( 1, 2, SR, 0, 'NONE', '' ) ); w.writeframes( ( r * 32767 ).astype( '<i2' ).tobytes() ); w.close(); print( out, c, round( len( r ) / SR, 2 ) ); c += 1
			i = j
