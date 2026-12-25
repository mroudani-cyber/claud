# kit.py : the workshop for things. Metres, y up. Every part has rounded edges, texture coordinates in metres, and for big parts a place on the light map.
import numpy as np, json, os
f4 = np.float32
def lin( c ): c = np.asarray( c, float ); return np.where( c <= .04045, c / 12.92, ( ( c + .055 ) / 1.055 ) ** 2.4 )
def hexc( h ): return lin( [ int( h[ i:i + 2 ], 16 ) / 255 for i in ( 0, 2, 4 ) ] )
def T( x=0, y=0, z=0 ): m = np.eye( 4 ); m[ :3, 3 ] = x, y, z; return m
def R( ax, deg ): a = np.radians( deg ); c, s = np.cos( a ), np.sin( a ); m = np.eye( 4 ); i, j = { 'x': ( 1, 2 ), 'y': ( 2, 0 ), 'z': ( 0, 1 ) }[ ax ]; m[ i, i ] = m[ j, j ] = c; m[ i, j ] = -s; m[ j, i ] = s; return m
def S( x, y=None, z=None ): return np.diag( [ x, x if y is None else y, x if z is None else z, 1. ] )
def norm( v ): return v / np.maximum( np.linalg.norm( v, axis=-1, keepdims=True ), 1e-12 )
_box = {}
def _face( seg, na, nb ):  # grid lines of one side: place of the inner corner (-1..1) and lean of the normal
	def ln( n ): a = np.tan( np.linspace( np.pi / 4, 0, seg + 1 ) ) * ( seg > 0 ); return np.concatenate( [ np.full( seg + 1, -1. ), np.linspace( -1, 1, n + 1 )[ 1:-1 ], np.full( seg + 1, 1. ) ] ), np.concatenate( [ -a, np.zeros( n - 1 ), a[ ::-1 ] ] )
	( ta, la ), ( tb, lb ) = ln( na ), ln( nb ); A, B = np.meshgrid( np.arange( len( ta ) ), np.arange( len( tb ) ), indexing='ij' ); q = np.arange( A.size ).reshape( A.shape ); a, b, c, d = q[ :-1, :-1 ], q[ 1:, :-1 ], q[ 1:, 1: ], q[ :-1, 1: ]; F = np.concatenate( [ np.stack( [ a, b, c ], -1 ).reshape( -1, 3 ), np.stack( [ a, c, d ], -1 ).reshape( -1, 3 ) ] ); return ta[ A ].ravel(), la[ A ].ravel(), tb[ B ].ravel(), lb[ B ].ravel(), F
_boss = None
def _work( i ): fn, a, o, M, room, chunk, fine, den = _boss.jobs[ i ]; k = Kit( 1000 + i ); k.M, k.room, k.chunk, k.fine, k.den = M, room, chunk, fine, den; fn( k, *a, **o ); return k.out, k.charts, k.lights, k.col, k.marks, k.things
class Kit:
	def __init__( s, seed=1 ): s.M = np.eye( 4 ); s.st = []; s.room = 'x'; s.out = []; s.charts = [ ]; s.r = np.random.default_rng( seed ); s.lights = []; s.col = []; s.tint = ( 1, 1, 1 ); s.den = 1.; s.marks = []; s.dyn = None; s.lampid = None; s.chunk = 0; s.fine = 0; s.jobs = []; s.thing = None; s.things = []
	def at( s, *m ):  # with k.at( T(..), R(..) ): things are placed there
		k = s
		class C:
			def __enter__( c ): k.st.append( k.M ); [ setattr( k, 'M', k.M @ q ) for q in m ]; return k
			def __exit__( c, *a ): k.M = k.st.pop()
		return C()
	def loose( s, name, kg, stuff, hull='one', way='free', **o ):  # what is made inside is one thing of its own: it has weight and can be moved, tipped over, broken. way: free | hang ( swings round its top ) | cloth ( held at a rail )
		k = s
		class C:
			def __enter__( c ): c.mine = k.thing is None; c.mine and ( setattr( k, 'thing', len( k.things ) ), k.things.append( dict( name=name, kg=float( kg ), stuff=stuff, hull=hull, way=way, room=k.room, M=k.M.copy(), lamp=None, **o ) ) ); return k
			def __exit__( c, *a ): c.mine and setattr( k, 'thing', None )
		return C()
	def job( s, fn, *a, **o ): s.jobs.append( ( fn, a, o, s.M.copy(), s.room, s.chunk, s.fine, s.den ) )  # done later, by all hands: run()
	def run( s, hands=4 ):
		global _boss; import multiprocessing as mp; _boss = s; J, n = s.jobs, len( s.jobs )
		with mp.get_context( 'fork' ).Pool( hands ) as p: res = p.map( _work, range( n ), chunksize=1 )
		for out, charts, lights, col, marks, things in res:
			b, m = len( s.charts ), len( s.marks ); t0 = len( s.things ); s.things += things
			for q in out:
				if q[ 'thing' ] is not None: q[ 'thing' ] += t0
			s.charts += charts; s.lights += lights; s.col += [ ( r, M, d, None if y is None else y + m ) for r, M, d, y in col ]; s.marks += marks
			for q in out:
				if q[ 'L' ] is not None: q[ 'L' ][ :, 0 ] += b
				if q[ 'dyn' ] is not None: q[ 'dyn' ] += m
			s.out += out
		s.jobs = []; _boss = None; return s
	def small( s, far=1 ):  # what is made inside is only seen from near by: 1 to 28 m, 2 to 70 m
		k = s
		class C:
			def __enter__( c ): c.o = k.fine; k.fine = far if not c.o else min( far, c.o ); return k
			def __exit__( c, *a ): k.fine = c.o
		return C()
	def chart( s, w, h, den=1. ): s.charts.append( ( w, h, den * s.den ) ); return len( s.charts ) - 1
	def add( s, mat, P, N, U, Tn, B, F, tint=None, edge=None, L=None, uvr=True, R=None ):  # R: where light is taken, if not at the corners themselves. Tn: way of +u, B: way of -v (both in the local frame)
		M = s.M; A = M[ :3, :3 ]; n = len( P ); det = np.linalg.det( A ); P = P @ A.T + M[ :3, 3 ]; R = None if R is None else ( R @ A.T + M[ :3, 3 ] ).astype( f4 ); IT = np.linalg.inv( A ).T; N = norm( N @ IT.T ); Tn = norm( np.broadcast_to( Tn, ( n, 3 ) ) @ A.T ); B = np.broadcast_to( B, ( n, 3 ) ) @ A.T; w = np.where( ( np.cross( N, Tn ) * B ).sum( 1 ) < 0, -1., 1. ); F = F[ :, ::-1 ] if det < 0 else F
		if uvr: U = U + s.r.random( 2 ) * 3
		t = np.asarray( s.tint if tint is None else hexc( tint ) if isinstance( tint, str ) else tint, float ); C = np.ones( ( n, 4 ) ); C[ :, :3 ] = t; C[ :, 3 ] = 0 if edge is None else edge
		s.out.append( dict( R=R, room=s.room, mat=mat, P=P.astype( f4 ), N=N.astype( f4 ), T=np.concatenate( [ Tn, w[ :, None ] ], 1 ).astype( f4 ), U=U.astype( f4 ), C=C.astype( f4 ), F=F.astype( np.int32 ), L=None if L is None else L.astype( f4 ), dyn=s.dyn, lamp=s.lampid, chunk=s.chunk, fine=s.fine, thing=s.thing ) )
	def box( s, mat, c, d, r=.002, seg=1, tint=None, grain=None, lm=None, sub=.45, skip='', uvr=True, col=False ):  # c centre, d size; skip: sides nobody sees, e.g. '-y'
		c, d = np.asarray( c, float ), np.asarray( d, float ); h = d / 2; r = min( r, h.min() * .98 ) * ( seg > 0 ); hi = h - r; o = np.sort( d ); lm = ( o[ 1 ] > .22 and o[ 2 ] > .3 ) if lm is None else lm; g = int( np.argmax( d ) ) if grain is None else 'xyz'.index( grain ); Ps, Ns, Us, Ts, Bs, Fs, Es, Ls, k = [], [], [], [], [], [], [], [], 0; Rs = []
		off = s.r.random( 3 ) * 3 if uvr else np.zeros( 3 )
		for ax in range( 3 ):
			for sg in ( 1, -1 ):
				if ( '+' if sg > 0 else '-' ) + 'xyz'[ ax ] in skip: continue
				a, b = ( ax + 1 ) % 3, ( ax + 2 ) % 3
				if sg < 0: a, b = b, a
				na, nb = ( 1, 1 ) if lm else ( min( 24, max( 1, int( np.ceil( d[ a ] / sub ) ) ) ), min( 24, max( 1, int( np.ceil( d[ b ] / sub ) ) ) ) ); key = ( seg, na, nb )
				if key not in _box: _box[ key ] = _face( seg, na, nb )
				ta, la, tb, lb, F = _box[ key ]; n = len( ta ); N = np.zeros( ( n, 3 ) ); N[ :, ax ] = sg; N[ :, a ] = la; N[ :, b ] = lb; N = norm( N ); P = np.zeros( ( n, 3 ) ); P[ :, ax ] = sg * hi[ ax ]; P[ :, a ] = ta * hi[ a ]; P[ :, b ] = tb * hi[ b ]; P = P + N * r; q = np.stack( [ ta * hi[ a ] + la * r, tb * hi[ b ] + lb * r ], 1 ); rp = P.copy(); rp[ :, a ] = np.clip( P[ :, a ], -h[ a ] + min( .012, h[ a ] * .4 ), h[ a ] - min( .012, h[ a ] * .4 ) ); rp[ :, b ] = np.clip( P[ :, b ], -h[ b ] + min( .012, h[ b ] * .4 ), h[ b ] - min( .012, h[ b ] * .4 ) ); rp[ :, ax ] = sg * h[ ax ]; Rs.append( rp + c )
				u, v = ( b, a ) if ( b == g or ( ax == g and d[ b ] > d[ a ] ) ) else ( a, b )
				if ax != 1 and g != 1 and u == 1: u, v = v, u
				U = np.stack( [ P[ :, u ] + off[ u ], -P[ :, v ] + off[ v ] + ax * .37 ], 1 ); e = np.zeros( 3 ); e[ u ] = 1; f = np.zeros( 3 ); f[ v ] = 1; Ps.append( P + c ); Ns.append( N ); Us.append( U ); Ts.append( np.tile( e, ( n, 1 ) ) ); Bs.append( np.tile( f, ( n, 1 ) ) ); Fs.append( F + k ); Es.append( np.clip( abs( la ) + abs( lb ), 0, 1 ) ); k += n
				if lm: ch = s.chart( d[ a ], d[ b ] ); Ls.append( np.column_stack( [ np.full( n, ch ), q[ :, 0 ] + h[ a ], q[ :, 1 ] + h[ b ] ] ) )
		s.add( mat, np.concatenate( Ps ), np.concatenate( Ns ), np.concatenate( Us ), np.concatenate( Ts ), np.concatenate( Bs ), np.concatenate( Fs ), tint, np.concatenate( Es ), np.concatenate( Ls ) if lm else None, uvr=False, R=None if lm else np.concatenate( Rs ) )
		if col: s.solid( c, d )
	def solid( s, c, d ):
		if s.thing is not None: return   # it has a body of its own
		s.col.append( ( s.room, ( s.M @ T( *c ) ).copy(), np.asarray( d, float ), s.dyn ) )
	def grid( s, mat, P, U=None, tint=None, lm=False, close=False, flip=False, edge=None, uvr=True, crease=None, den=1. ):  # P: a x b x 3 points of a skin; u runs along b
		a, b = P.shape[ :2 ]; Q = np.concatenate( [ P, P[ :, :1 ] ], 1 ) if close else P; b2 = Q.shape[ 1 ]; du = np.empty_like( Q ); du[ :, 1:-1 ] = Q[ :, 2: ] - Q[ :, :-2 ]; du[ :, 0 ] = Q[ :, 1 ] - ( Q[ :, -2 ] if close else Q[ :, 0 ] ); du[ :, -1 ] = ( Q[ :, 1 ] - Q[ :, -2 ] ) if close else Q[ :, -1 ] - Q[ :, -2 ]; dv = np.empty_like( Q ); dv[ 1:-1 ] = Q[ 2: ] - Q[ :-2 ]; dv[ 0 ] = Q[ 1 ] - Q[ 0 ]; dv[ -1 ] = Q[ -1 ] - Q[ -2 ]
		N = np.cross( du, dv ); l = np.linalg.norm( N, axis=-1 )
		for i in ( 0, a - 1 ):  # a pole: take the neighbours' mean
			if l[ i ].max() < 1e-9 * 10: N[ i ] = N[ 1 if i == 0 else a - 2 ].mean( 0 ); du[ i ] = du[ 1 if i == 0 else a - 2 ]
		N = norm( N ) * ( -1 if flip else 1 ); lu = np.concatenate( [ np.zeros( ( a, 1 ) ), np.cumsum( np.linalg.norm( np.diff( Q, axis=1 ), axis=-1 ), 1 ) ], 1 ); lv = np.concatenate( [ np.zeros( ( 1, b2 ) ), np.cumsum( np.linalg.norm( np.diff( Q, axis=0 ), axis=-1 ), 0 ) ], 0 ); lu = np.broadcast_to( lu[ lu[ :, -1 ].argmax() ], lu.shape ); lv = np.broadcast_to( lv.mean( 1, keepdims=True ), lv.shape )
		uv = np.stack( [ lu, lv ], -1 ) if U is None else U; q = np.arange( a * b2 ).reshape( a, b2 ); i, j, k, l_ = q[ :-1, :-1 ], q[ :-1, 1: ], q[ 1:, 1: ], q[ 1:, :-1 ]; F = np.concatenate( [ np.stack( [ i, k, j ], -1 ).reshape( -1, 3 ), np.stack( [ i, l_, k ], -1 ).reshape( -1, 3 ) ] ); F = F if flip else F[ :, ::-1 ]; L = None
		if lm: W, H = float( lu.max() ), float( lv.max() ); ch = s.chart( W, H, den ); L = np.column_stack( [ np.full( a * b2, ch ), lu.ravel(), lv.ravel() ] )
		s.add( mat, Q.reshape( -1, 3 ), N.reshape( -1, 3 ), uv.reshape( -1, 2 ), norm( du ).reshape( -1, 3 ), -dv.reshape( -1, 3 ), F, tint, edge, L, uvr=uvr )
	def lathe( s, mat, prof, seg=24, c=( 0, 0, 0 ), tint=None, ax='y', lm=False, uvr=True ):  # prof: ( radius, height ) from the bottom outside up and in; a point given twice makes a sharp edge
		runs, cur = [], [ prof[ 0 ] ]
		for p, q in zip( prof[ :-1 ], prof[ 1: ] ):
			if p == q: runs.append( cur ); cur = [ q ]
			else: cur.append( q )
		runs.append( cur ); t = np.linspace( 0, 2 * np.pi, seg, endpoint=False ); s.st.append( s.M ); s.M = s.M @ T( *c ) @ { 'y': np.eye( 4 ), 'x': R( 'z', -90 ), 'z': R( 'x', 90 ) }[ ax ]
		for q in runs:
			if len( q ) > 1: q = np.array( q, float ); s.grid( mat, np.stack( [ np.outer( q[ :, 0 ], np.cos( t ) ), np.repeat( q[ :, 1: ], seg, 1 ), -np.outer( q[ :, 0 ], np.sin( t ) ) ], -1 ), tint=tint, close=True, lm=lm, uvr=uvr )
		s.M = s.st.pop()
	def cyl( s, mat, c, r, h, ax='y', seg=20, tint=None, b=.002, r2=None ):  # a rod with softened ends, c its middle
		b = min( b, r * .45, h * .45 ); r2 = r if r2 is None else r2; s.lathe( mat, [ ( 0, -h / 2 ), ( r - b, -h / 2 ), ( r - b, -h / 2 ), ( r - b * .3, -h / 2 + b * .3 ), ( r, -h / 2 + b ), ( r2, h / 2 - b ), ( r2 - b * .3, h / 2 - b * .3 ), ( r2 - b, h / 2 ), ( r2 - b, h / 2 ), ( 0, h / 2 ) ], seg, c, tint, ax )
	def tube( s, mat, pts, r, seg=10, tint=None, smooth=6, caps=True, flat=1. ):  # a pipe, cable or rail through the points
		p = np.asarray( pts, float ); p = spline( p, smooth ) if smooth > 1 and len( p ) > 2 else p; t = norm( np.gradient( p, axis=0 ) ); up = np.array( ( 0, 1., 0 ) ) if abs( t[ 0 ][ 1 ] ) < .9 else np.array( ( 1., 0, 0 ) ); x = norm( np.cross( up, t[ 0 ] ) ); X = []
		for i in range( len( p ) ): x = norm( x - t[ i ] * ( x @ t[ i ] ) ); X.append( x )
		X = np.array( X ); Y = np.cross( t, X ); a = np.linspace( 0, 2 * np.pi, seg, endpoint=False ); rr = np.broadcast_to( np.asarray( r, float ), ( len( p ), ) )[ :, None, None ]; Q = p[ :, None ] + rr * ( np.cos( a )[ None, :, None ] * X[ :, None ] + flat * np.sin( a )[ None, :, None ] * Y[ :, None ] )
		if caps: Q = np.concatenate( [ np.repeat( p[ :1, None ], seg, 1 ), p[ 0 ] + ( Q[ :1 ] - p[ 0 ] ) * .8 - t[ 0 ] * rr[ 0 ] * .0, Q, p[ -1 ] + ( Q[ -1: ] - p[ -1 ] ) * .8, np.repeat( p[ -1:, None ], seg, 1 ) ] )
		s.grid( mat, Q, tint=tint, close=True )
	def sweep( s, mat, prof, path, closed=False, tint=None, up=( 0, 1, 0 ), lm=False, ends=True ):  # a moulding: prof ( out, up ) carried along a path in one plane, mitred at its corners
		p = np.asarray( path, float ); n = len( p ); up = np.asarray( up, float ); d = norm( np.roll( p, -1, 0 ) - p ); prv = np.roll( d, 1, 0 )
		if not closed: prv[ 0 ] = d[ 0 ]; d[ -1 ] = prv[ -1 ]
		side = lambda q: norm( np.cross( up, q ) ); a, b = side( prv ), side( d ); m = norm( a + b ); m = m / np.maximum( ( m * b ).sum( 1, keepdims=True ), .3 ); prof = [ tuple( q ) for q in prof ]; runs, cur = [], [ prof[ 0 ] ]
		for x, y in zip( prof[ :-1 ], prof[ 1: ] ):
			if x == y: runs.append( cur ); cur = [ y ]
			else: cur.append( y )
		runs.append( cur ); idx = list( range( n ) ) + ( [ 0 ] if closed else [] )
		for i, j in zip( idx[ :-1 ], idx[ 1: ] ):
			for q in runs:
				if len( q ) < 2: continue
				q = np.array( q ); Q = np.stack( [ p[ e ] + q[ :, :1 ] * m[ e ] + q[ :, 1: ] * up for e in ( i, j ) ], 1 ); l = float( np.linalg.norm( p[ j ] - p[ i ] ) ); U = np.stack( [ ( Q - p[ i ] ) @ d[ i ], np.broadcast_to( np.concatenate( [ [ 0 ], np.cumsum( np.linalg.norm( np.diff( q, axis=0 ), axis=1 ) ) ] )[ :, None ], Q.shape[ :2 ] ) ], -1 )
				if not lm and l > .6: k = int( l / .4 ) + 1; t = np.linspace( 0, 1, k + 1 )[ None, :, None ]; Q = Q[ :, :1 ] * ( 1 - t ) + Q[ :, 1: ] * t; U = U[ :, :1 ] * ( 1 - t ) + U[ :, 1: ] * t
				s.grid( mat, Q, U, tint=tint, lm=lm, flip=True )
		if ends and not closed:
			for e, f in ( ( 0, 1 ), ( n - 1, -1 ) ): q = np.array( [ x for i, x in enumerate( prof ) if i == 0 or x != prof[ i - 1 ] ] ); s.poly( mat, q, p[ e ], m[ e ], up, -f * d[ e ], tint )
	def poly( s, mat, q, o, x, y, nrm, tint=None, lm=False, U=None, uvr=True, den=1. ):  # a flat piece: outline q (2D) in the plane o + x, y, seen from nrm
		q = np.asarray( q, float ); x, y, nrm = ( np.asarray( v, float ) for v in ( x, y, nrm ) ); F = earcut( q )
		if len( F ) == 0: return
		if np.cross( x, y ) @ nrm < 0: F = F[ :, ::-1 ]
		P = np.asarray( o, float ) + q[ :, :1 ] * x + q[ :, 1: ] * y; L = None
		if lm: lo = q.min( 0 ); w, h = q.max( 0 ) - lo; ch = s.chart( w, h, den ); L = np.column_stack( [ np.full( len( q ), ch ), q - lo ] )
		s.add( mat, P, np.tile( nrm, ( len( q ), 1 ) ), np.stack( [ q[ :, 0 ], -q[ :, 1 ] ], 1 ) if U is None else U, x, y, F, tint, None, L, uvr=uvr, R=None if lm else P + ( P.mean( 0 ) - P ) * np.minimum( .3, .012 / np.maximum( np.linalg.norm( P - P.mean( 0 ), axis=1, keepdims=True ), 1e-6 ) ) )
	def prism( s, mat, q, d, r=.003, seg=2, tint=None, lm=False, grain=None ):  # outline q in x,y pushed to a thickness d along z (middle at 0), edges rounded
		q = np.asarray( q, float ); q = q if area( q ) > 0 else q[ ::-1 ]; e = norm( np.roll( q, -1, 0 ) - q ); nn = np.stack( [ e[ :, 1 ], -e[ :, 0 ] ], 1 ); a = np.roll( nn, 1, 0 ); m = norm( a + nn ); k = 1 / np.maximum( ( m * nn ).sum( 1, keepdims=True ), .5 ); A = np.linspace( 0, np.pi / 2, seg + 1 ); inn = lambda t: q - m * k * r * ( 1 - np.cos( t ) ); hard = ( a * nn ).sum( 1 ) < .8; n = len( q ); rows = [ ( inn( t ), sg * ( d / 2 - r + r * np.sin( t ) ), np.sin( t ) * sg, np.cos( t ) ) for sg, ts in ( ( -1, A[ ::-1 ] ), ( 1, A ) ) for t in ts ]
		Ps, Ns, Us, Es, Fs, c = [], [], [], [], [], 0; ln = np.concatenate( [ [ 0 ], np.cumsum( np.linalg.norm( np.roll( q, -1, 0 ) - q, axis=1 ) ) ] )
		for i in range( n ):
			j = ( i + 1 ) % n; n0 = nn[ i ] if hard[ i ] else m[ i ]; n1 = nn[ i ] if hard[ j ] else m[ j ]; v = 0
			for z in rows: Ps += [ ( *z[ 0 ][ i ], z[ 1 ] ), ( *z[ 0 ][ j ], z[ 1 ] ) ]; Ns += [ ( *( n0 * z[ 3 ] ), z[ 2 ] ), ( *( n1 * z[ 3 ] ), z[ 2 ] ) ]; Us += [ ( ln[ i ], -z[ 1 ] ), ( ln[ i + 1 ], -z[ 1 ] ) ]; Es += [ abs( z[ 2 ] ) ] * 2
			for w in range( len( rows ) - 1 ): b = c + w * 2; Fs += [ ( b, b + 1, b + 3 ), ( b, b + 3, b + 2 ) ]
			c += len( rows ) * 2
		P = np.array( Ps ); N = norm( np.array( Ns ) ); tn = np.repeat( np.repeat( np.concatenate( [ e, np.zeros( ( n, 1 ) ) ], 1 ), len( rows ), 0 ), 2, 0 ); s.add( mat, P, N, np.array( Us ), tn, ( 0, 0, 1 ), np.array( Fs ), tint, np.array( Es ) ); w = inn( np.pi / 2 ); g = grain == 'y'; U = np.stack( [ w[ :, 1 ], w[ :, 0 ] ], 1 ) if g else None
		for sg in ( 1, -1 ): s.poly( mat, w, ( 0, 0, sg * d / 2 ), ( 1, 0, 0 ), ( 0, 1, 0 ), ( 0, 0, sg ), tint, lm, U )
	def loft( s, mat, loops, tint=None, uvr=True, lm=False, U=None ): s.grid( mat, np.asarray( loops, float ), U, tint=tint, close=True, uvr=uvr, lm=lm )  # rings from the bottom outside up, over and in
	def skin( s, mat, P, F, U=None, tint=None, edge=None, uvr=True ):  # any smooth surface: works out its own normals; U in metres
		N = smooth( P, F ); U = P[ :, [ 0, 2 ] ] if U is None else U; e1, e2 = P[ F[ :, 1 ] ] - P[ F[ :, 0 ] ], P[ F[ :, 2 ] ] - P[ F[ :, 0 ] ]; u1, u2 = U[ F[ :, 1 ] ] - U[ F[ :, 0 ] ], U[ F[ :, 2 ] ] - U[ F[ :, 0 ] ]; d = u1[ :, 0 ] * u2[ :, 1 ] - u2[ :, 0 ] * u1[ :, 1 ]; d = np.where( abs( d ) < 1e-14, 1e-14, d )[ :, None ]; tu, tv = ( e1 * u2[ :, 1: ] - e2 * u1[ :, 1: ] ) / d, ( e2 * u1[ :, :1 ] - e1 * u2[ :, :1 ] ) / d; A, B = np.zeros_like( P ), np.zeros_like( P )
		for i in range( 3 ): np.add.at( A, F[ :, i ], norm( tu ) ); np.add.at( B, F[ :, i ], norm( tv ) )
		A = norm( A - N * ( A * N ).sum( 1, keepdims=True ) ); s.add( mat, P, N, U, A, -B, F, tint, edge, uvr=uvr )
	def cloth( s, mat, P, th=.004, tint=None, U=None ):  # two skins and a hem
		a, b = P.shape[ :2 ]; du, dv = np.gradient( P, axis=1 ), np.gradient( P, axis=0 ); N = norm( np.cross( du, dv ) ); th = np.broadcast_to( np.asarray( th, float ), ( a, b, 1 ) ); s.grid( mat, P + N * th / 2, U, tint=tint ); s.grid( mat, P - N * th / 2, U, tint=tint, flip=True )
		rim = np.concatenate( [ P[ 0, : ], P[ 1:, -1 ], P[ -1, -2::-1 ], P[ -2:0:-1, 0 ] ] ); rn = np.concatenate( [ N[ 0, : ], N[ 1:, -1 ], N[ -1, -2::-1 ], N[ -2:0:-1, 0 ] ] ); t = np.concatenate( [ th[ 0, : ], th[ 1:, -1 ], th[ -1, -2::-1 ], th[ -2:0:-1, 0 ] ] ); s.grid( mat, np.stack( [ rim + rn * t / 2, rim - rn * t / 2 ] ), tint=tint, close=True, flip=True )
		if s.thing is not None and s.things[ s.thing ][ 'way' ] == 'cloth':  # where on the sheet each corner lies: the wind needs to know
			g = np.stack( np.meshgrid( np.linspace( 0, 1, b ), np.linspace( 0, 1, a ) ), -1 ); ri = np.concatenate( [ g[ 0, : ], g[ 1:, -1 ], g[ -1, -2::-1 ], g[ -2:0:-1, 0 ] ] ); ri = np.concatenate( [ ri, ri[ :1 ] ] )
			for q, G in zip( s.out[ -3: ], ( g.reshape( -1, 2 ), g.reshape( -1, 2 ), np.concatenate( [ ri, ri ] ) ) ): assert len( G ) == len( q[ 'P' ] ); q[ 'G' ] = G.astype( f4 )
	def pic( s, name, w, h, tint=None, mat='print', at=None ):  # a printed thing, seen from +z
		x0, y0, x1, y1 = cell( name, s.r ) if at is None else at; m = np.linalg.det( s.M[ :3, :3 ] ) < 0; x0, x1 = ( x1, x0 ) if m else ( x0, x1 ); q = np.array( [ ( -w / 2, -h / 2 ), ( w / 2, -h / 2 ), ( w / 2, h / 2 ), ( -w / 2, h / 2 ) ] ); s.poly( mat, q, ( 0, 0, 0 ), ( 1, 0, 0 ), ( 0, 1, 0 ), ( 0, 0, 1 ), tint, U=np.array( [ ( x0, y1 ), ( x1, y1 ), ( x1, y0 ), ( x0, y0 ) ] ), uvr=False )
	def disc( s, name, d, seg=48 ):  # a round printed face, seen from +z
		x0, y0, x1, y1 = cell( name, s.r ); m = np.linalg.det( s.M[ :3, :3 ] ) < 0; x0, x1 = ( x1, x0 ) if m else ( x0, x1 ); t = np.arange( seg ) * 2 * np.pi / seg; c = np.stack( [ np.cos( t ), np.sin( t ) ], 1 ); s.poly( 'print', c * d / 2, ( 0, 0, 0 ), ( 1, 0, 0 ), ( 0, 1, 0 ), ( 0, 0, 1 ), None, U=np.stack( [ x0 + ( x1 - x0 ) * ( .5 + c[ :, 0 ] / 2 ), y1 + ( y0 - y1 ) * ( .5 + c[ :, 1 ] / 2 ) ], 1 ), uvr=False )
	def light( s, pos, lumen, kelvin=2700, size=.05, kind='baked', dirv=None, cone=180, room=None, shape='ball', name='' ): p = ( s.M @ np.array( ( *pos, 1. ) ) )[ :3 ]; d = None if dirv is None else norm( s.M[ :3, :3 ] @ np.asarray( dirv, float ) ).tolist(); ux = norm( s.M[ :3, 0 ] ); uy = norm( np.cross( d, ux ) ) if d is not None else s.M[ :3, 1 ]; s.lights.append( dict( ux=ux.tolist(), uy=np.asarray( uy ).tolist(),  pos=p.tolist(), lumen=float( lumen ), color=black( kelvin ).tolist() if np.isscalar( kelvin ) else list( kelvin ), size=size, kind=kind, dir=d, cone=cone, room=s.room if room is None else room, shape=shape, name=name, lamp=s.lampid ) )
	def mark( s, kind, pos=( 0, 0, 0 ), **k ): m = s.M @ T( *pos ); s.marks.append( dict( kind=kind, room=s.room, pos=m[ :3, 3 ].round( 4 ).tolist(), x=m[ :3, 0 ].round( 4 ).tolist(), z=m[ :3, 2 ].round( 4 ).tolist(), **k ) )
def smooth( P, F ):  # normals of a skin, joined where points meet
	n = np.cross( P[ F[ :, 1 ] ] - P[ F[ :, 0 ] ], P[ F[ :, 2 ] ] - P[ F[ :, 0 ] ] ); _, i = np.unique( np.round( P * 2e4 ).astype( np.int64 ), axis=0, return_inverse=True ); i = i.ravel(); N = np.zeros( ( i.max() + 1, 3 ) )
	for j in range( 3 ): np.add.at( N, i[ F[ :, j ] ], n )
	return norm( N )[ i ]
_cells = None
def cell( name, r ):  # where a print lies on the big sheet; a name ending in * picks one of its kind
	global _cells
	if _cells is None: _cells = json.load( open( os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), 'prints.json' ) ) )
	if name.endswith( '*' ): q = sorted( c for c in _cells if c.startswith( name[ :-1 ] ) ); name = q[ r.integers( len( q ) ) ]
	return _cells[ name ]
def area( q ): x, y = q[ :, 0 ], q[ :, 1 ]; return .5 * float( ( x * np.roll( y, -1 ) - np.roll( x, -1 ) * y ).sum() )
_ears = {}
def earcut( q ):  # the same outline ( a letter, a stone ) is cut only once
	q = np.asarray( q, float ); h = np.round( ( q - q[ 0 ] ) * 1e6 ).astype( np.int64 ).tobytes(); F = _ears.get( h )
	if F is None: F = _ears[ h ] = _earcut( q )
	return F.copy()
def _earcut( q ):  # triangles of a simple outline
	n = len( q ); idx = list( range( n ) ); q = np.asarray( q, float ); F = []
	if area( q ) < 0: idx = idx[ ::-1 ]
	cr = lambda a, b, c: ( b[ 0 ] - a[ 0 ] ) * ( c[ 1 ] - a[ 1 ] ) - ( b[ 1 ] - a[ 1 ] ) * ( c[ 0 ] - a[ 0 ] ); g = 0
	while len( idx ) > 3 and g < 4 * n:
		best, bs = -1, -1
		for i in range( len( idx ) ):
			a, b, c = q[ idx[ i - 1 ] ], q[ idx[ i ] ], q[ idx[ ( i + 1 ) % len( idx ) ] ]; k = cr( a, b, c )
			if k <= 1e-14: continue
			o = np.array( [ q[ j ] for j in idx if j not in ( idx[ i - 1 ], idx[ i ], idx[ ( i + 1 ) % len( idx ) ] ) ] ); s1 = ( b[ 0 ] - a[ 0 ] ) * ( o[ :, 1 ] - a[ 1 ] ) - ( b[ 1 ] - a[ 1 ] ) * ( o[ :, 0 ] - a[ 0 ] ); s2 = ( c[ 0 ] - b[ 0 ] ) * ( o[ :, 1 ] - b[ 1 ] ) - ( c[ 1 ] - b[ 1 ] ) * ( o[ :, 0 ] - b[ 0 ] ); s3 = ( a[ 0 ] - c[ 0 ] ) * ( o[ :, 1 ] - c[ 1 ] ) - ( a[ 1 ] - c[ 1 ] ) * ( o[ :, 0 ] - c[ 0 ] )
			same = np.minimum( np.minimum( abs( o - a ).max( 1 ), abs( o - b ).max( 1 ) ), abs( o - c ).max( 1 ) ) < 1e-9  # a cut to a hole passes the same place twice
			if ( ( s1 >= -1e-12 ) & ( s2 >= -1e-12 ) & ( s3 >= -1e-12 ) & ~same ).any(): continue
			sc = k / max( ( ( a - c ) ** 2 ).sum(), 1e-12 )
			if sc > bs: best, bs = i, sc
			if len( idx ) > 60 and sc > .2: break
		if best < 0: idx = [ j for i, j in enumerate( idx ) if cr( q[ idx[ i - 1 ] ], q[ j ], q[ idx[ ( i + 1 ) % len( idx ) ] ] ) > 1e-14 ] if g < n else idx; g += n; continue
		F.append( ( idx[ best - 1 ], idx[ best ], idx[ ( best + 1 ) % len( idx ) ] ) ); idx.pop( best ); g += 1
	if len( idx ) == 3: F.append( tuple( idx ) )
	return np.array( F, int ).reshape( -1, 3 )
def spline( p, k ):  # smooth line through the points
	n = len( p ); q = np.concatenate( [ [ 2 * p[ 0 ] - p[ 1 ] ], p, [ 2 * p[ -1 ] - p[ -2 ] ] ] ); o = []; t = np.linspace( 0, 1, k, endpoint=False )[ :, None ]
	for i in range( n - 1 ): a, b, c, d = q[ i:i + 4 ]; o.append( .5 * ( 2 * b + ( c - a ) * t + ( 2 * a - 5 * b + 4 * c - d ) * t * t + ( 3 * b - a - 3 * c + d ) * t ** 3 ) )
	return np.concatenate( o + [ p[ -1: ] ] )
def _black( K ):  # colour of a glowing body (Tanner Helland's fit, then linear, brightness 1)
	t = K / 100; r = 255 if t <= 66 else 329.7 * ( t - 60 ) ** -.1332; g = 99.47 * np.log( t ) - 161.12 if t <= 66 else 288.12 * ( t - 60 ) ** -.0755; b = 255 if t >= 66 else 0 if t <= 19 else 138.52 * np.log( t - 10 ) - 305.04; c = np.maximum( lin( np.clip( ( r, g, b ), 0, 255 ) / 255 ), .004 ); return c / ( c @ ( .2126, .7152, .0722 ) )
WHITE = 3700  # kelvin the camera calls white in this place
def black( K ): c = _black( K ) / _black( WHITE ); return c / ( c @ ( .2126, .7152, .0722 ) )
def arc( cx, cy, r, a0, a1, n ): t = np.radians( np.linspace( a0, a1, n ) ); return [ ( cx + r * np.cos( q ), cy + r * np.sin( q ) ) for q in t ]
def roundrect( w, h, r, n=4 ): a, b = w / 2 - r, h / 2 - r; return arc( a, b, r, 0, 90, n ) + arc( -a, b, r, 90, 180, n ) + arc( -a, -b, r, 180, 270, n ) + arc( a, -b, r, 270, 360, n )

def weighs( kg, stuff, hull='one', way='free', **o ):  # a maker whose work is one loose thing
	import functools
	def deco( fn ):
		@functools.wraps( fn )
		def g( k, *a, **q ):
			if k.thing is not None: return fn( k, *a, **q )
			with k.loose( fn.__name__, kg( *a, **q ) if callable( kg ) else kg, stuff, hull, way, **o ): return fn( k, *a, **q )
		return g
	return deco
def heavy( space, table ):
	for n, v in table.items(): space[ n ] = weighs( *v[ :4 ], **( v[ 4 ] if len( v ) > 4 else {} ) )( space[ n ] )
