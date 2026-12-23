# story_voices.py <folder for raw takes> : records what is new or changed in story_lines.py, gives every voice its room (helmet, radio, loudspeaker, ash) and writes game/story/vo/*.ogg and lines.json
import sys, os, json, hashlib, subprocess, wave, concurrent.futures as cf, numpy as np; from scipy.signal import butter, sosfilt, resample, fftconvolve
P = os.path.dirname( os.path.abspath( __file__ ) ); sys.path.insert( 0, P ); from story_lines import L
R = sys.argv[ 1 ]; O = P + '/../game/story/'; SR = 44100; os.makedirs( R, exist_ok=True ); os.makedirs( O + 'vo', exist_ok=True ); rng = np.random.default_rng( 3 )
V = dict( k='bf322df2096a46f18c579d0baa36f41d', e='933563129e564b19a115bedd57b7406a', r='e3cd384158934cc9a01029cd7d278634', d='536d3a5e000945adb7038665781a4aca', v='79d0bd3e4e5444b18f7b6d89b5927bf1', a='536d3a5e000945adb7038665781a4aca' ); NAME = dict( k='Tomas', e='Elin', r='Dr. Marrow', d='Dane', v='Col. Voss', a='' )
def take( n ):
	w, how, t = L[ n ]; h = hashlib.md5( ( w + how + t + V[ w ] ).encode() ).hexdigest()[ :8 ]; f = f'{ R }/{ n }_{ h }.wav'
	if os.path.exists( f ) and os.path.getsize( f ) > 9000: return n, f, 0
	j = json.dumps( dict( text=f'[{ how }] { t }', reference_id=V[ w ], format='wav', sample_rate=SR, normalize=True, latency='normal' ) )
	for i in range( 4 ):
		subprocess.run( [ 'curl', '-s', '-m', '90', '-X', 'POST', 'https://api.fish.audio/v1/tts', '-H', 'content-type: application/json', '-H', 'model: s2.1-pro-free', '--data-binary', '@-', '-o', f ], input=j.encode() )
		if os.path.exists( f ) and os.path.getsize( f ) > 9000: return n, f, 1
		import time; time.sleep( 3 + 5 * i )
	return n, None, open( f, 'rb' ).read()[ :200 ] if os.path.exists( f ) else b'-'
bp = lambda y, a, b, o=2: sosfilt( butter( o, [ a, b ], 'band', fs=SR, output='sos' ), y )
def room( y, s, k ): n = int( SR * s ); ir = rng.normal( 0, 1, n ) * np.exp( -np.arange( n ) / SR * 6.9 / s ); ir = bp( ir, 200, 5200, 1 ); ir /= np.sqrt( ( ir ** 2 ).sum() ); return np.concatenate( ( y, np.zeros( n ) ) ) + fftconvolve( y, ir )[ :len( y ) + n ][ :len( y ) + n ].__add__( 0 ) * k if False else np.pad( y, ( 0, n ) ) + np.pad( fftconvolve( y, ir ), ( 0, 1 ) )[ :len( y ) + n ] * k
def dress( w, how, y ):
	y = y / ( np.sqrt( ( y[ np.abs( y ) > .02 ] ** 2 ).mean() ) + 1e-9 ) * .13
	if w == 'k': y = y + bp( y, 90, 260, 1 ) * .35 + bp( y, 380, 1300, 1 ) * .18; y = room( y, .16, .10 )
	elif w == 'e': y = y + bp( y, 3000, 9000, 1 ) * .12; y = room( y, .22, .07 )
	elif 'radio' in how or w == 'r' and 'log' in how:
		log = 'log' in how; y = bp( y, 330, 3300 if not log else 4600, 3 ); y = np.tanh( y * ( 7 if not log else 3.4 ) ) * .19; n = len( y ); p = int( SR * .16 ); y = np.pad( y, ( p, p ) ); hiss = bp( rng.normal( 0, 1, len( y ) ), 700, 3600, 1 ); slow = .6 + .4 * np.sin( np.arange( len( y ) ) / SR * 2.3 + rng.random() * 6 ); y += hiss * ( .012 if not log else .007 ) * slow
		if not log: ck = np.exp( -np.arange( 700 ) / 90. ) * rng.normal( 0, 1, 700 ) * .10; y[ :700 ] += ck; y[ -700: ] += ck[ ::-1 ] * .8
	elif w in 'vr': y = bp( y, 420, 2900, 2 ); y = np.tanh( y * 6 ) * .16; z = np.pad( y, ( 0, int( SR * .9 ) ) ); [ z.__setitem__( slice( d, d + len( y ) ), z[ d:d + len( y ) ] + y * v ) for d, v in ( ( 9100, .42 ), ( 17300, .24 ), ( 27100, .12 ) ) ]; y = room( z, 1.6, .30 )
	elif w == 'd': y = room( y, .3, .10 )
	elif w == 'a': a = resample( y, int( len( y ) / .84 ) ); t = np.arange( len( a ) ); a = a * ( .7 + .3 * np.sign( np.sin( t / SR * 2 * np.pi * 31 + 3 * np.sin( t / SR * 9 ) ) ) ); no = bp( rng.normal( 0, 1, len( a ) ), 1200, 5200 ) * sosfilt( butter( 1, 14, 'low', fs=SR, output='sos' ), np.abs( a ) ) * 1.6; y = room( a + no, .4, .12 )
	k = np.abs( y ).max(); y = y * min( 1., .92 / k ); return y
def do( n ):
	w, how, t = L[ n ]; n, f, new = take( n )
	if f is None: return n, None, new
	d = open( f, 'rb' ).read(); y = np.frombuffer( d[ 44:44 + ( len( d ) - 44 ) // 2 * 2 ], '<i2' ) / 32768; on = np.where( np.abs( y ) > .012 )[ 0 ]; y = y[ max( 0, on[ 0 ] - 900 ):on[ -1 ] + 2600 ]; y = dress( w, how, y ); q = f'{ R }/{ n }.out.wav'; x = wave.open( q, 'wb' ); x.setparams( ( 1, 2, SR, 0, 'NONE', '' ) ); x.writeframes( ( np.clip( y, -1, 1 ) * 32767 ).astype( '<i2' ).tobytes() ); x.close()
	import soundfile as sf; g = f'{ O }vo/{ n }.ogg'
	with sf.SoundFile( g, 'w', SR, 1, format='OGG', subtype='VORBIS' ) as s:
		for i in range( 0, len( y ), 16384 ): s.write( y[ i:i + 16384 ].astype( np.float32 ) )
	return n, len( y ) / SR, new
if __name__ == '__main__':
	J = {}; bad = []
	with cf.ThreadPoolExecutor( 5 ) as ex:
		for n, s, new in ex.map( do, L ):
			if s is None: bad.append( ( n, new ) ); continue
			J[ n ] = [ L[ n ][ 0 ], NAME[ L[ n ][ 0 ] ], L[ n ][ 2 ], round( s, 2 ) ]
	json.dump( J, open( O + 'lines.json', 'w' ), indent=0 ); print( len( J ), 'lines', round( sum( v[ 3 ] for v in J.values() ) / 60, 1 ), 'min', 'bad', bad )
