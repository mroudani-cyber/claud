# else_trap.py : GDScript gives an "else" to the LAST if of the line above, even one tucked behind a ";". This finds every such place.
import re, glob, sys, os
n = 0
for f in sorted( glob.glob( os.path.join( os.path.dirname( __file__ ), '../game/scripts/*.gd' ) ) ):
	L = open( f ).read().split( '\n' )
	for i in range( 1, len( L ) ):
		m = re.match( r'(\t*)(else|elif)\b', L[ i ] ); q = re.match( r'(\t*)(if|elif|else|for|while)\b', L[ i - 1 ] )
		if not m or not q or len( q[ 1 ] ) != len( m[ 1 ] ): continue
		code = re.sub( r'"[^"]*"', '""', L[ i - 1 ] ).split( '#' )[ 0 ]
		if re.search( r'[;:]\s*(if|for|while)\b[^;]*:\s*\S', code[ len( q[ 0 ] ): ] ): n += 1; print( f'{ os.path.basename( f ) }:{ i + 1 }: { L[ i - 1 ].strip()[ :90 ] } … { L[ i - 1 ].strip()[ -70: ] }' )
print( n, 'to look at' ); sys.exit( n > 0 )
