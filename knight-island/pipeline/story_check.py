# story_check.py <work folder> : a speech recogniser writes down every recorded line; prints the lines whose words differ from the script
import sys, os, json, subprocess, re, difflib, numpy as np
W = sys.argv[ 1 ]; P = os.path.dirname( os.path.abspath( __file__ ) ) + '/../game/story/'; J = json.load( open( P + 'lines.json' ) ); os.makedirs( W, exist_ok=True ); K = list( J ); only = sys.argv[ 2: ] or K; bad = 0; n = 40; words = lambda s: re.sub( r"[^a-z' ]", ' ', s.lower().replace( '’', "'" ) ).split()
for b in range( 0, len( only ), n ):
	part = only[ b:b + n ]; f = f'{ W }/part{ b }.ogg'; ff = [ 'ffmpeg', '-y', '-loglevel', 'error' ]; at = []; t = 0.
	for k in part: ff += [ '-i', f'{ P }vo/{ k }.ogg' ]; at.append( t ); t += J[ k ][ 3 ] + 1.6
	fl = ''.join( f'[{ i }]apad=pad_dur=1.6[a{ i }];' for i in range( len( part ) ) ) + ''.join( f'[a{ i }]' for i in range( len( part ) ) ) + f'concat=n={ len( part ) }:v=0:a=1[o]'; subprocess.run( ff + [ '-filter_complex', fl, '-map', '[o]', '-ar', '16000', '-ac', '1', f ], check=True )
	r = subprocess.run( [ 'curl', '-s', '-m', '120', 'https://api.groq.com/openai/v1/audio/transcriptions', '-H', 'Authorization: Bearer gsk_x', '-F', 'model=whisper-large-v3', '-F', 'response_format=verbose_json', '-F', 'timestamp_granularities[]=word', '-F', 'language=en', '-F', f'file=@{ f }' ], capture_output=True ); d = json.loads( r.stdout )
	if 'words' not in d: print( str( d )[ :300 ] ); sys.exit( 1 )
	for i, k in enumerate( part ):
		e = at[ i + 1 ] if i + 1 < len( part ) else 1e9; h = words( ' '.join( w[ 'word' ] for w in d[ 'words' ] if at[ i ] - .5 <= ( w[ 'start' ] + w[ 'end' ] ) / 2 < e - .5 ) ); s = words( J[ k ][ 2 ] ); q = difflib.SequenceMatcher( None, s, h ).ratio()
		if q < .82: bad += 1; print( f'{ k } { q:.2f}\n   script { " ".join( s ) }\n   heard  { " ".join( h ) }' )
print( 'lines to look at', bad )
