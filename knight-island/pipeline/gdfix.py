# Opens one-line blocks that are followed by deeper lines, and one-line if/else pairs, so GDScript accepts them.
import re, sys
def scan( s, i=0 ):  # yields index, char at depth 0 outside strings
	d = 0; q = None; k = i
	while k < len( s ):
		c = s[ k ]
		if q:
			if c == '\\': k += 1
			elif c == q: q = None
		elif c in '"\'': q = c
		elif c == '#': return
		elif c in '([{': d += 1
		elif c in ')]}': d -= 1
		elif d == 0: yield k, c
		k += 1
def colon( t ):  # where the block of this statement begins
	q = re.match( r'("[^"]*"(\s*,\s*"[^"]*")*|_)\s*:(?!=)', t )
	if q: return q.end() - 1
	m = re.match( r'(if|elif|while|else|for|func|static func|match)\b', t )
	if not m: return -1
	start = 0
	if m[ 1 ] == 'for': start = t.index( ' in ' )
	for k, c in scan( t, 0 ):
		if k >= start and c == ':' and t[ k + 1:k + 2 ] != '=': return k
	return -1
def parts( t ):  # statements split by ; at depth 0, but a block keyword takes the rest of the line
	out = []; a = 0
	while True:
		t = t.strip()
		if not t: return out
		if colon( t ) >= 0: out.append( t ); return out
		cut = next( ( k for k, c in scan( t ) if c == ';' ), -1 )
		if cut < 0: out.append( t ); return out
		out.append( t[ :cut ].strip() ); t = t[ cut + 1: ]
def fix( src ):
	L = [ re.sub( r'^(\t*) (?=\S)', r'\1', l ) if re.match( r'^\t* \S', l ) and False else l for l in src.split( '\n' ) ]; out = []
	ind = lambda l: len( l ) - len( l.lstrip( '\t' ) )
	i = 0
	while i < len( L ):
		l = L[ i ]; t = l.strip(); n = ind( l )
		if t and not t.startswith( '#' ):
			st = parts( t ); last = st[ -1 ]; c = colon( last ); body = last[ c + 1: ].strip() if c >= 0 else ''
			# if a: b else: c on one line
			if c >= 0 and body and last.startswith( ( 'if', 'elif' ) ):
				m = next( ( k for k, ch in scan( last ) if k > c and re.match( r'\s(else:|elif )', last[ k:k + 6 ] ) and ' if ' not in last[ c:k ] ), -1 )
				if m > 0: L[ i ] = '\t' * n + '; '.join( st[ :-1 ] + [ last[ :m ].strip() ] ); L.insert( i + 1, '\t' * n + last[ m: ].strip() ); continue
			j = i + 1
			while j < len( L ) and not L[ j ].strip(): j += 1
			deep = c >= 0 and body and last.startswith( ( 'if', 'elif' ) ) and j < len( L ) and ind( L[ j ] ) == n and re.match( r'(else:|elif )', L[ j ].strip() ) and any( re.match( r'(if|elif|for|while)\b', b ) for b in parts( body ) )  # else would join the inner if
			if deep: L[ i:i + 1 ] = [ '\t' * n + '; '.join( st[ :-1 ] + [ last[ :c + 1 ] ] ) ] + [ '\t' * ( n + 1 ) + b for b in parts( body ) ]; out.append( L[ i ] ); i += 1; continue
			if j < len( L ) and ind( L[ j ] ) > n and body and not body.startswith( '#' ) and not re.sub( r'\s+#.*$', '', l ).rstrip().endswith( ( ':', '(', '[', '{', ',' ) ):
				head = '; '.join( st[ :-1 ] + [ last[ :c + 1 ] ] ); L[ i:i + 1 ] = [ '\t' * n + head ] + [ '\t' * ( n + 1 ) + b for b in parts( body ) ]; out.append( L[ i ] ); i += 1; continue
		out.append( l ); i += 1
	return '\n'.join( out )
for f in sys.argv[ 1: ]:
	s = open( f ).read(); r = fix( s )
	for _ in range( 4 ): r = fix( r )
	if r != s: open( f, 'w' ).write( r ); print( 'opened', f.split( '/' )[ -1 ] )
