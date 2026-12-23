# recorded.py <cc0.json> <folder for the originals> <game/snd> [name ...] : the game's sounds, all cut from real recordings that their makers gave to the public domain (CC0).
# Source: Freesound clips as collected in FSD50K (zenodo.org/records/4060432). cc0.json holds what that collection says about each clip; every clip's licence is checked again here.
import sys, os, json, wave, subprocess, urllib.request, concurrent.futures as cf
import numpy as np
from scipy.signal import butter, sosfiltfilt, stft, istft
from scipy.ndimage import uniform_filter
META, RAW, OUT = sys.argv[1:4]; ONLY = sys.argv[4:]; SR = 44100; C = json.load( open( META ) ); os.makedirs( RAW, exist_ok = True )
# hits: single events, the clearest n of them, each `s` long.  one: from its first sound on.  loop: s seconds of the steadiest part, its end faded into its beginning.  hp / lp: cut below / above
T = {
 # ---- on foot
 'step_stone': ( 'hits', [ 422756, 422762, 422856, 431902 ], 5, .40, dict( top=.42, hp=50, calm=1, clear=8 ) ), 'step_soil': ( 'hits', [ 422854, 353799 ], 6, .40, dict( top=.42, hp=60, calm=1 ) ), 'step_wood': ( 'hits', [ 405112 ], 5, .42, dict( top=.42 ) ), 'step_grass': ( 'hits', [ 155920, 362249, 319206 ], 5, .40, dict( top=.36, hp=110, calm=1 ) ),
 'step_leaves': ( 'hits', [ 421791, 179339, 106115 ], 5, .44, dict( top=.36, hp=90, calm=1 ) ), 'step_sand': ( 'hits', [ 74924, 191872 ], 5, .44, dict( top=.36, hp=130, calm=1 ) ), 'step_water': ( 'hits', [ 249911, 321594, 316579, 316584 ], 5, .6, dict( top=.42, hp=90, calm=1 ) ),
 'touchdown': ( 'hits', [ 422751, 346692 ], 1, .5, dict( top=.5 ) ), 'thump': ( 'hits', [ 346692, 346694 ], 2, .7, dict( top=.6 ) ), 'cloth': ( 'one', [ 396429 ], 1, .6, dict( top=.3 ) ), 'armour': ( 'hits', [ 431156 ], 4, .4, dict( top=.2, lp=5000, hp=250, calm=1 ) ),
 # ---- blades, wood, stone, steel
 'swing': ( 'one', [ 395264, 395265, 395266, 394877 ], 1, .6, dict( top=.45 ) ), 'chop': ( 'hits', [ 386223, 386224, 386222 ], 2, .5, dict( top=.7 ) ), 'clang': ( 'hits', [ 326800, 326848, 326838, 326850 ], 1, 1.1, dict( top=.5 ) ),
 'stone': ( 'hits', [ 389692 ], 3, .4, dict( top=.5 ) ), 'dirt': ( 'hits', [ 422854, 422745 ], 3, .4, dict( top=.6, lp=5000 ) ),
 # ---- trees
 'crack': ( 'hits', [ 109359, 183453, 354104 ], 1, 1.2, dict( top=.8, clear=8 ) ), 'twig': ( 'hits', [ 319231, 319230, 322415, 354102 ], 1, .4, dict( top=.5 ) ), 'creak': ( 'one', [ 95264, 406093 ], 1, 3., dict( top=.45, hp=170, calm=1 ) ), 'treefall': ( 'one', [ 354099, 354097 ], 1, 3.6, dict( top=.8 ) ),
 # ---- guns
 'shotgun': ( 'at', [ ( 159706, .19, 2.7 ), ( 156904, 0, 1.45 ) ], 1, 0, dict( top=.95, hp=25 ) ), 'revolver': ( 'hits', [ 368805, 427592 ], 1, 1.8, dict( top=.92, clear=6 ) ), 'pump': ( 'at', [ ( 145209, 6.76, 7.6 ), ( 145209, 10.55, 11.4 ) ], 1, 0, dict( top=.55 ) ), 'shell_in': ( 'at', [ ( 145209, 1.08, 1.55 ), ( 145209, 1.62, 2.1 ), ( 145209, 2.17, 2.62 ), ( 145209, 2.72, 3.15 ), ( 145209, 3.25, 3.7 ) ], 1, 0, dict( top=.5 ) ),
 'draw_gun': ( 'at', [ ( 145209, .3, .7 ) ], 1, 0, dict( top=.4 ) ), 'dry': ( 'at', [ ( 399011, .235, .34 ) ], 1, 0, dict( top=.4 ) ), 'break': ( 'at', [ ( 149177, 1.02, 1.3 ) ], 1, 0, dict( top=.45 ) ), 'case': ( 'hits', [ 391951, 418860 ], 3, .5, dict( top=.35 ) ),
 # ---- water and fire
 'splash': ( 'one', [ 398038, 398039, 404829 ], 1, 2., dict( top=.7 ) ), 'plop': ( 'one', [ 164595, 391948, 398032 ], 1, 1., dict( top=.5 ) ), 'ignite': ( 'one', [ 386385, 386379 ], 1, 1.4, dict( top=.5 ) ), 'sizzle': ( 'one', [ 405754, 405755 ], 1, 2.5, dict( top=.4 ) ),
 'fire_loop': ( 'loop', [ 418274 ], 1, 12, dict( top=.5 ) ), 'stream_loop': ( 'loop', [ 403048 ], 1, 14, dict( top=.4 ) ), 'falls_loop': ( 'loop', [ 348818 ], 1, 14, dict( top=.45 ) ),
 # ---- weather
 'wind_loop': ( 'loop', [ 336652 ], 1, 14, dict( top=.35, lp=1300 ) ), 'leaves_loop': ( 'loop', [ 390849 ], 1, 14, dict( top=.35, hp=250 ) ), 'rain_loop': ( 'loop', [ 387225 ], 1, 14, dict( top=.4 ) ), 'downpour_loop': ( 'loop', [ 427549 ], 1, 14, dict( top=.45 ) ),
 'thunder': ( 'one', [ 399326, 399327, 253953, 243778 ], 1, 9., dict( top=.9, lp=1400 ) ), 'crickets_loop': ( 'loop', [ 210585 ], 1, 14, dict( top=.2, hp=1500 ) ),
 # ---- animals
 'song': ( 'one', [ 434024, 122618, 207475, 164483, 351649 ], 1, 5., dict( top=.3, hp=1200, calm=1 ) ), 'gull': ( 'one', [ 174892, 174884, 174885 ], 1, 3., dict( top=.35, hp=700, calm=1 ) ), 'raven': ( 'one', [ 67356, 389609 ], 1, 2.4, dict( top=.4, hp=300, calm=1 ) ), 'owl': ( 'one', [ 398734 ], 1, 4., dict( top=.35, hp=150 ) ),
 'duck': ( 'one', [ 416893, 233103 ], 1, 2., dict( top=.35, hp=250 ) ), 'frog': ( 'one', [ 251938 ], 1, 1.5, dict( top=.3, hp=250 ) ), 'peck': ( 'one', [ 389304 ], 1, 1.6, dict( top=.4, hp=250 ) ), 'flaps': ( 'one', [ 409643 ], 1, 1.6, dict( top=.4, hp=100 ) ),
 'bark': ( 'one', [ 170015, 420449 ], 1, .8, dict( top=.6 ) ), 'growl': ( 'one', [ 393573 ], 1, 2., dict( top=.5, slow=.5 ) ),
 'howl': ( 'at', [ ( 155322, .12, 1.5 ) ], 1, 0, dict( top=.5, slow=.62, calm=1 ) ), 'yelp': ( 'at', [ ( 118969, 1.58, 2.3 ), ( 118969, .1, 1.2 ) ], 1, 0, dict( top=.45, hp=200 ) ), 'pheasant': ( 'at', [ ( 233093, .2, 1.35 ) ], 1, 0, dict( top=.35, hp=250, calm=1 ) ),
 # ---- people: a real man's grunts and breath; the infected are real people groaning, some slowed
 'pain': ( 'hits', [ 427972, 399626 ], 6, .6, dict( top=.6 ) ), 'breath': ( 'one', [ 386573, 176913 ], 1, .42, dict( top=.35, hp=150 ) ),
 'ash_call': ( 'one', [ 196718, 196723, 196721, 196720, 193759 ], 1, 3., dict( top=.6, slow=.9 ) ), 'ash_breath': ( 'one', [ 426229, 396048 ], 1, 2.4, dict( top=.45 ) ), 'ash_scream': ( 'one', [ 104030, 110140, 110141 ], 1, 2.4, dict( top=.75, slow=.86 ) ), 'ash_roar': ( 'one', [ 389615, 389617, 196718 ], 1, 2.6, dict( top=.85, slow=.7 ) ),
 'ash_die': ( 'one', [ 396799, 196720 ], 1, 2.4, dict( top=.65, slow=.84 ) ), 'ash_hit': ( 'at', [ ( 427972, .53, .9 ), ( 427972, 1.94, 2.3 ), ( 427972, 4.36, 4.68 ), ( 427972, 8.12, 8.46 ) ], 1, 0, dict( top=.6, slow=.78 ) ), 'ash_slam': ( 'at', [ ( 332668, .02, .45 ), ( 346694, 0, .8 ) ], 1, 0, dict( top=.85, slow=.8 ) ),
 # ---- cars
 'engine_loop': ( 'loop', [ 385932 ], 1, 3.5, dict( top=.5 ) ), 'coast_loop': ( 'loop', [ 385930 ], 1, 3.5, dict( top=.45 ) ), 'starter': ( 'one', [ 405322, 410139 ], 1, 2.2, dict( top=.5 ) ), 'cardoor': ( 'one', [ 424031, 173009 ], 1, .9, dict( top=.6 ) ), 'horn': ( 'one', [ 331540 ], 1, 1.2, dict( top=.6 ) ),
 'skid_loop': ( 'at', [ ( 426021, .15, 1.34 ) ], 1, 0, dict( top=.45, ring=1 ) ), 'roll_loop': ( 'loop', [ 262603 ], 1, 5, dict( top=.35, lp=1800 ) ), 'tick': ( 'hits', [ 390833 ], 1, .12, dict( top=.3 ) ), 'crash': ( 'hits', [ 346299, 346300 ], 1, 1.6, dict( top=.85, clear=6 ) ),
}
def fetch( i ):
	v = C[ str( i ) ]; assert 'publicdomain/zero' in v[ 'license' ], i; f = f'{ RAW }/{ i }.wav'
	if not os.path.exists( f ) or os.path.getsize( f ) < 1000:
		for k in range( 5 ):  # the store stalls now and then
			try:
				with urllib.request.urlopen( f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{ v[ 'split' ] }/{ i }.wav", timeout=9 ) as r: b = r.read()
				open( f, 'wb' ).write( b ); return i
			except Exception as e: last = e
		raise last
	return i
def read( i ): return np.frombuffer( subprocess.run( [ 'ffmpeg', '-v', 'error', '-i', f'{ RAW }/{ i }.wav', '-ac', '1', '-ar', str( SR ), '-f', 'f32le', '-' ], capture_output=True, check=True ).stdout, 'f4' ).astype( float )
def calm( y, keep=.12 ):  # takes the steady background of a recording down (its own quietest moments say what that is), leaves what stands out of it alone
	n = 1024; f, t, Z = stft( y, SR, nperseg=n, noverlap=n * 3 // 4 ); m = np.abs( Z ); bg = np.percentile( m, 22, axis=1, keepdims=True ) * 2.2; g = np.clip( 1 - ( bg / ( m + 1e-9 ) ) ** 2, keep, 1 ); g = uniform_filter( g, ( 5, 3 ) ); return istft( Z * g, SR, nperseg=n, noverlap=n * 3 // 4 )[ 1 ][ :len( y ) ]
def cut( y, o ):
	if 'slow' in o: y = np.interp( np.arange( 0, len( y ), o[ 'slow' ] ), np.arange( len( y ) ), y )  # a small animal made a large one
	hp = o.get( 'hp', 35 ); y = sosfiltfilt( butter( 3, hp, 'high', fs=SR, output='sos' ), y )
	y = sosfiltfilt( butter( 3, o[ 'lp' ], 'low', fs=SR, output='sos' ), y ) if 'lp' in o else y; return calm( y ) if o.get( 'calm' ) else y
def level( y, w=.01 ): n = int( w * SR ); m = len( y ) // n; return np.sqrt( ( y[ :m * n ].reshape( m, n ) ** 2 ).mean( 1 ) + 1e-14 ), n
def shape( y, a=.003, b=.12 ): y = y.copy(); a = max( 1, int( a * SR ) ); b = min( len( y ) // 2, int( b * SR ) ); y[ :a ] *= np.linspace( 0, 1, a ); y[ -b: ] *= .5 + .5 * np.cos( np.linspace( 0, np.pi, b ) ); return y
def hits( y, n, s, clear=10 ):  # where the level jumps well above what was before it; the clearest ones, none within another
	e, k = level( y ); d = 20 * np.log10( e ); jump = np.array( [ d[ i:i + 4 ].max() - np.median( d[ max( 0, i - 12 ):i ] ) if i > 0 else d[ :4 ].max() - d.min() for i in range( len( d ) ) ] ); loud = d - d.max(); score = jump + .8 * loud; got = []
	for i in np.argsort( -score ):
		if jump[ i ] < clear or loud[ i:i + 6 ].max() < -26: continue
		if all( abs( i - j ) * k > .8 * s * SR for j in got ) and i * k + .5 * s * SR < len( y ): got.append( i )
		if len( got ) == n: break
	out = []
	for i in sorted( got ):
		a = max( 0, i * k - int( .006 * SR ) ); end = a + int( s * SR ); later = [ j * k for j in range( i + int( .1 * SR / k ), len( d ) ) if jump[ j ] > 11 and d[ j:j + 4 ].max() > d[ i:i + 4 ].max() - 13 ]; end = min( [ end, len( y ) ] + [ j - int( .02 * SR ) for j in later ] )
		if end - a < min( .16, s * .5 ) * SR: continue
		out.append( shape( y[ a:end ] ) )
	return out
def one( y, s ):
	e, k = level( y ); d = 20 * np.log10( e ); q = int( min( s, len( y ) / SR ) * SR / k ); best = max( range( max( 1, len( d ) - q + 1 ) ), key=lambda i: ( e[ i:i + q ] ** 2 ).sum() )  # the fullest stretch
	on = best; top = d[ best:best + q ].max()
	while on < best + q - 5 and d[ on ] < top - 34: on += 1
	a = max( 0, on * k - int( .01 * SR ) ); return shape( y[ a:a + int( s * SR ) ], .006, min( .4, s * .3 ) )
def loop( y, s ):
	x = min( int( min( 1.6, s * .2 ) * SR ), len( y ) // 4 ); s = min( int( s * SR ), len( y ) - x - 1 ); e, k = level( y, .05 ); q = ( s + x ) // k; best = min( range( max( 1, len( e ) - q ) ), key=lambda i: np.std( 20 * np.log10( e[ i:i + q ] ) ) ); z = y[ best * k:best * k + s + x ].copy(); r = np.linspace( 0, np.pi / 2, x ); z[ :x ] = z[ :x ] * np.sin( r ) + z[ s:s + x ] * np.cos( r ); return z[ :s ]
def save( n, y, top ):
	y = y * top / np.abs( y ).max(); w = wave.open( f'{ OUT }/{ n }.wav', 'wb' ); w.setparams( ( 1, 2, SR, 0, 'NONE', '' ) ); w.writeframes( ( y * 32767 ).astype( '<i2' ).tobytes() ); w.close()
def num( i ): return i if isinstance( i, int ) else i[ 0 ]
use = { n: q for n, q in T.items() if not ONLY or n in ONLY }
with cf.ThreadPoolExecutor( 8 ) as ex:
	todo = { ex.submit( fetch, i ): i for i in sorted( { num( i ) for q in use.values() for i in q[ 1 ] } ) }; bad = set()
	for f in cf.as_completed( todo ):
		try: f.result()
		except Exception as e: bad.add( todo[ f ] ); print( 'could not get', todo[ f ], e )
for n, ( how, ids, count, s, o ) in use.items():
	L = []; src = []
	for i in ids:
		if num( i ) in bad: continue
		if how == 'at':
			y = read( i[ 0 ] )[ int( i[ 1 ] * SR ):int( i[ 2 ] * SR ) ]; y = cut( np.pad( y, SR // 4 ), o ); y = y[ int( SR / 4 / o.get( 'slow', 1 ) ): ][ :int( ( i[ 2 ] - i[ 1 ] ) / o.get( 'slow', 1 ) * SR ) ]; L.append( loop( y, 60 ) if 'ring' in o else shape( y, .004, min( .35, len( y ) / SR * .3 ) ) ); src.append( str( i[ 0 ] ) ); continue
		y = cut( read( i ), o ); got = hits( y, count, s, o.get( 'clear', 10 ) ) if how == 'hits' else [ one( y, s ) ] if how == 'one' else [ loop( y, s ) ]; L += got; src.append( f'{ i }:{ len( got ) }' )
	for f in os.listdir( OUT ):  # the old ones of this name go
		if f.replace( '.import', '' )[ :-4 ] == n or f.replace( '.import', '' )[ :-4 ].rsplit( '_', 1 )[ 0 ] == n and f.replace( '.import', '' )[ :-4 ].rsplit( '_', 1 )[ 1 ].isdigit(): os.remove( f'{ OUT }/{ f }' ) if not f.endswith( '_loop.wav.import' ) else None
	single = how == 'loop' or len( L ) == 1
	for j, y in enumerate( L ): save( n if single else f'{ n }_{ j }', y, o[ 'top' ] )
	print( f'{ n:14s} { len( L ):2d}  from', ' '.join( src ), ' seconds', ' '.join( f'{ len( y ) / SR:.2f}' for y in L[ :8 ] ) )
json.dump( { str( i ): [ C[ str( i ) ][ 'title' ], C[ str( i ) ].get( 'uploader', '' ) ] for q in T.values() for i in map( num, q[ 1 ] ) if i not in bad }, open( f'{ RAW }/used.json', 'w' ), ensure_ascii=False )
