# story_lips.py <work folder> : what each mouth does while it speaks. Words are placed in time by a speech recogniser, letters become mouth shapes, the loudness of the recording opens them.
#   writes game/story/lips.json : key -> [ mood, track ]; track = 30 times a second open, round, wide, press as 0..Z
import sys, os, json, subprocess, re, difflib, wave, numpy as np; from scipy.ndimage import gaussian_filter1d as G
W = sys.argv[ 1 ]; H = os.path.dirname( os.path.abspath( __file__ ) ); P = H + '/../game/story/'; J = json.load( open( P + 'lines.json' ) ); os.makedirs( W, exist_ok=True ); sys.path.insert( 0, H ); from story_lines import L; K = [ k for k in J if J[ k ][ 0 ] in 'ek' ]; n = 36; out = {}; A = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'; clean = lambda s: re.sub( r"[^a-z' ]", ' ', s.lower().replace( '-', ' ' ) ).split()
V = [ ( 'ough', .6, .7, 0, 0 ), ( 'igh', .75, 0, .4, 0 ), ( 'oo', .3, 1., 0, 0 ), ( 'ee', .28, 0, 1., 0 ), ( 'ea', .32, 0, .9, 0 ), ( 'ai', .6, 0, .7, 0 ), ( 'ay', .6, 0, .7, 0 ), ( 'ou', .75, .6, 0, 0 ), ( 'ow', .7, .7, 0, 0 ), ( 'oa', .6, .7, 0, 0 ), ( 'er', .35, .3, 0, 0 ), ( 'ar', .95, 0, 0, 0 ), ( 'or', .65, .6, 0, 0 ), ( 'sh', .18, .55, 0, 0 ), ( 'ch', .18, .5, 0, 0 ), ( 'th', .22, 0, .2, 0 ), ( 'wh', .15, .9, 0, 0 ), ( 'a', .85, 0, .25, 0 ), ( 'e', .5, 0, .5, 0 ), ( 'i', .42, 0, .65, 0 ), ( 'o', .7, .55, 0, 0 ), ( 'u', .5, .45, 0, 0 ), ( 'y', .3, 0, .6, 0 ), ( 'w', .12, 1., 0, 0 ), ( 'q', .2, .7, 0, 0 ), ( 'r', .25, .35, 0, 0 ), ( 'm', 0, 0, 0, 1. ), ( 'b', 0, 0, 0, 1. ), ( 'p', 0, 0, 0, 1. ), ( 'f', .10, 0, .1, .55 ), ( 'v', .10, 0, .1, .55 ), ( 'l', .35, 0, .2, 0 ), ( 'j', .2, .5, 0, 0 ) ]
def shapes( w ):
	o = []; i = 0; w = re.sub( r'(?<=[^aeiou])e$', '', w.replace( "'", '' ) ) if len( w ) > 3 else w.replace( "'", '' )
	while i < len( w ):
		q = next( ( v for v in V if w.startswith( v[ 0 ], i ) ), None )
		if q: o.append( ( q[ 1: ], 1.7 if q[ 0 ][ 0 ] in 'aeiou' else .9 ) ); i += len( q[ 0 ] )
		else: o.append( ( ( .18, 0, .15, 0 ), .7 ) ); i += 1
	return o
MOOD = [ ( 'smile', r'smil|warm|laugh|gentl|tender|amus|teas|hope|happy|relie|joy|fond' ), ( 'worry', r'afraid|fear|scared|worr|weak|hurt|sad|grief|tear|cry|broken|soft|quiet|whisper|tired|plead|shak|ache' ), ( 'frown', r'urgent|shout|hard|angr|cold|grim|firm|low|order|bitter|flat|tense|sharp' ) ]
for b in range( 0, len( K ), n ):
	part = K[ b:b + n ]; f = f'{ W }/lip{ b }.ogg'; ff = [ 'ffmpeg', '-y', '-loglevel', 'error' ]; at = []; t = 0.
	for k in part: ff += [ '-i', f'{ P }vo/{ k }.ogg' ]; at.append( t ); t += J[ k ][ 3 ] + 1.6
	fl = ''.join( f'[{ i }]aresample=16000,aformat=channel_layouts=mono,apad=whole_dur={ J[ k ][ 3 ] + 1.6 }[a{ i }];' for i, k in enumerate( part ) ) + ''.join( f'[a{ i }]' for i in range( len( part ) ) ) + f'concat=n={ len( part ) }:v=0:a=1[o]'; subprocess.run( ff + [ '-filter_complex', fl, '-map', '[o]', '-ar', '16000', '-ac', '1', f, '-map', '[o]', '-ar', '16000', '-ac', '1', f + '.wav' ] if 0 else ff + [ '-filter_complex', fl, '-map', '[o]', '-ar', '16000', '-ac', '1', f ], check=True )
	r = subprocess.run( [ 'curl', '-s', '-m', '120', 'https://api.groq.com/openai/v1/audio/transcriptions', '-H', 'Authorization: Bearer gsk_x', '-F', 'model=whisper-large-v3', '-F', 'response_format=verbose_json', '-F', 'timestamp_granularities[]=word', '-F', 'language=en', '-F', f'file=@{ f }' ], capture_output=True, text=True ); d = json.loads( r.stdout )
	if 'words' not in d: print( str( d )[ :300 ] ); sys.exit( 1 )
	for i, k in enumerate( part ):
		T = J[ k ][ 3 ]; N = int( T * 30 ) + 2; a = np.frombuffer( subprocess.run( [ 'ffmpeg', '-loglevel', 'error', '-i', f'{ P }vo/{ k }.ogg', '-ac', '1', '-ar', '15000', '-f', 's16le', '-' ], capture_output=True ).stdout, '<i2' ) / 32768.; a = np.pad( a, ( 0, max( 0, N * 500 - len( a ) ) ) )[ :N * 500 ]; en = np.sqrt( ( a.reshape( N, 500 ) ** 2 ).mean( 1 ) ); en = np.clip( en / ( np.percentile( en, 92 ) + 1e-6 ), 0, 1.25 )
		hw = [ ( w[ 'word' ], w[ 'start' ] - at[ i ], w[ 'end' ] - at[ i ] ) for w in d[ 'words' ] if at[ i ] - .4 <= ( w[ 'start' ] + w[ 'end' ] ) / 2 < at[ i ] + T + .6 ]; hs = [ ( c, w[ 1 ], w[ 2 ] ) for w in hw for c in clean( w[ 0 ] )[ :1 ] ]; s = clean( J[ k ][ 2 ] ); tm = [ None ] * len( s )
		for m in difflib.SequenceMatcher( None, s, [ h[ 0 ] for h in hs ], autojunk=False ).get_matching_blocks():
			for q in range( m.size ): tm[ m.a + q ] = hs[ m.b + q ][ 1: ]
		on = np.nonzero( en > .12 )[ 0 ]; t0, t1 = ( on[ 0 ] / 30, on[ -1 ] / 30 ) if len( on ) else ( 0, T ); q = 0
		while q < len( s ):  # words it did not write down share the gap
			if tm[ q ] is None:
				e = q
				while e < len( s ) and tm[ e ] is None: e += 1
				a0 = tm[ q - 1 ][ 1 ] if q else t0; a1 = tm[ e ][ 0 ] if e < len( s ) else t1; a1 = max( a1, a0 + .05 * ( e - q ) ); l = np.cumsum( [ 0 ] + [ len( x ) + 1 for x in s[ q:e ] ] ); l = l / l[ -1 ]
				for u in range( q, e ): tm[ u ] = ( a0 + ( a1 - a0 ) * l[ u - q ], a0 + ( a1 - a0 ) * l[ u - q + 1 ] )
				q = e
			else: q += 1
		Q = np.zeros( ( N, 4 ) )
		for w, ( x0, x1 ) in zip( s, tm ):
			sh = shapes( w ); l = np.cumsum( [ 0 ] + [ x[ 1 ] for x in sh ] ); x1 = min( x1, x0 + .16 + .11 * len( w ) ); l = x0 + ( x1 - x0 ) * l / l[ -1 ]
			for u, ( v, _ ) in enumerate( sh ): p0 = int( l[ u ] * 30 ); p1 = max( p0 + 1, int( round( l[ u + 1 ] * 30 ) ) ); Q[ max( p0, 0 ):p1 ] = v
		Q[ :, 0 ] *= np.clip( G( en, .8 ) * 1.1, 0, 1.15 ); Q[ :, 1:3 ] *= np.clip( G( en, 2 ) * 2, .0, 1 )[ :, None ]; Q[ :, 0 ] = G( Q[ :, 0 ], 1.05 ); Q[ :, 1 ] = G( Q[ :, 1 ], 1.5 ); Q[ :, 2 ] = G( Q[ :, 2 ], 1.5 ); Q[ :, 3 ] = G( Q[ :, 3 ], .8 ); I = np.clip( Q * 35 + .5, 0, 35 ).astype( int ); mood = next( ( m for m, x in MOOD if re.search( x, L[ k ][ 1 ].lower() ) ), '' ); out[ k ] = [ mood, ''.join( A[ v ] for v in I.ravel() ) ]
	print( part[ 0 ], '..', part[ -1 ], flush=True )
json.dump( out, open( P + 'lips.json', 'w' ), separators=( ',', ':' ) ); print( len( out ), 'lines', os.path.getsize( P + 'lips.json' ) // 1024, 'KB', { m: sum( o[ 0 ] == m for o in out.values() ) for m in ( 'smile', 'worry', 'frown', '' ) } )
