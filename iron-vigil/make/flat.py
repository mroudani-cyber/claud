# flat.py : rooms, and the homes in them. x along the street, z from the street ( 0 ) to the yard, y up.
from fit import *
H = 2.72
class Room:
	def __init__( s, name, x0, z0, x1, z1, floor='parquet', wall='plaster', wt='cfc9b8', ct='e4e0d6', ft=None, h=H, skirt=.11, cornice=True, dado=None, st='d8d4c8' ): s.name, s.x0, s.z0, s.x1, s.z1, s.floor, s.wall, s.wt, s.ct, s.ft, s.h, s.skirt, s.cornice, s.dado, s.st = name, x0, z0, x1, z1, floor, wall, wt, ct, ft, h, skirt, cornice, dado, st  # wall, wt may name each side: dict( S=.., N=.., W=.., E=.. )
	def frame( s, w ): return { 'S': T( s.x0, 0, s.z0 ), 'N': T( s.x1, 0, s.z1 ) @ R( 'y', 180 ), 'W': T( s.x0, 0, s.z1 ) @ R( 'y', 90 ), 'E': T( s.x1, 0, s.z0 ) @ R( 'y', -90 ) }[ w ]
	def len( s, w ): return s.x1 - s.x0 if w in 'SN' else s.z1 - s.z0
	def side( s, v, w ): return v.get( w, v.get( '*' ) ) if isinstance( v, dict ) else v
class Hole:  # ax: which way one walks through; p0..p1 through the wall, q0..q1 along it
	def __init__( s, ax, p0, p1, q0, q1, y0, h, kind='door', **o ): s.ax, s.p0, s.p1, s.q0, s.q1, s.y0, s.h, s.kind, s.o = ax, p0, p1, q0, q1, y0, h, kind, o; s.w = q1 - q0; s.t = p1 - p0
	def on( s, r, w ):  # left edge in that wall's own measure, or None
		if ( s.ax == 'z' ) != ( w in 'SN' ): return None
		p, e = { 'S': ( s.p1, r.z0 ), 'N': ( s.p0, r.z1 ), 'W': ( s.p1, r.x0 ), 'E': ( s.p0, r.x1 ) }[ w ]
		if abs( p - e ) > .012: return None
		a = { 'S': s.q0 - r.x0, 'N': r.x1 - s.q1, 'W': r.z1 - s.q1, 'E': s.q0 - r.z0 }[ w ]; return a if -.02 < a < r.len( w ) - s.w + .02 else None
	def frame( s, into='+' ):  # middle of the hole's foot on the face of the room it opens into
		m = ( s.q0 + s.q1 ) / 2; return { ( 'z', '+' ): T( m, 0, s.p1 ), ( 'z', '-' ): T( m, 0, s.p0 ) @ R( 'y', 180 ), ( 'x', '+' ): T( s.p1, 0, m ) @ R( 'y', 90 ), ( 'x', '-' ): T( s.p0, 0, m ) @ R( 'y', -90 ) }[ ( s.ax, into ) ]
def wall( k, mat, tint, L, h, holes, y0=0., y1=None, z=0., cid=None, uv0=( 0, 0 ) ):  # a wall with holes ( a, w, y, h ), seen from +z, one place on the light map
	y1 = h if y1 is None else y1; xs = sorted( { 0, L, *[ round( min( max( v, 0 ), L ), 5 ) for a, w, y, e in holes for v in ( a, a + w ) ] } ); ys = sorted( { y0, y1, *[ round( v, 5 ) for a, w, y, e in holes for v in ( y, y + e ) if y0 < v < y1 ] } ); P, F = [], []; ix = { x: i for i, x in enumerate( xs ) }; n = len( xs ); P = [ ( x, y, z ) for y in ys for x in xs ]
	for j in range( len( ys ) - 1 ):
		for i in range( n - 1 ):
			cx, cy = ( xs[ i ] + xs[ i + 1 ] ) / 2, ( ys[ j ] + ys[ j + 1 ] ) / 2
			if any( a < cx < a + w and y < cy < y + e for a, w, y, e in holes ): continue
			a, b, c, d = j * n + i, j * n + i + 1, ( j + 1 ) * n + i + 1, ( j + 1 ) * n + i; F += [ ( a, b, c ), ( a, c, d ) ]
	if not F: return cid
	P = np.array( P, float ); cid = k.chart( L, h ) if cid is None else cid; k.add( mat, P, np.tile( ( 0, 0, 1. ), ( len( P ), 1 ) ), np.stack( [ P[ :, 0 ] + uv0[ 0 ], uv0[ 1 ] - P[ :, 1 ] ], 1 ), ( 1, 0, 0 ), ( 0, 1, 0 ), np.array( F ), tint, None, np.column_stack( [ np.full( len( P ), cid ), P[ :, 0 ], P[ :, 1 ] ] ), uvr=False ); return cid
SK = lambda h: [ ( 0, h ), ( .006, h ), ( .011, h - .006 ), ( .013, h - .018 ), ( .018, h - .024 ), ( .018, h - .024 ), ( .018, .010 ), ( .021, .004 ), ( .021, 0 ) ]
COVE = [ ( .062, 0 ), ( .058, -.006 ), ( .058, -.006 ), ( .050, -.010 ), ( .032, -.018 ), ( .018, -.032 ), ( .010, -.050 ), ( .010, -.050 ), ( .004, -.056 ), ( 0, -.056 ) ]
def shell( k, r, holes ):  # floor, ceiling, walls, skirting, cornice
	k.room = r.name; w, d = r.x1 - r.x0, r.z1 - r.z0; q = [ ( 0, 0 ), ( w, 0 ), ( w, d ), ( 0, d ) ]; U = np.array( [ ( r.x0 + a, r.z0 + b ) for a, b in q ] )
	k.poly( r.floor, q, ( r.x0, 0, r.z0 ), ( 1, 0, 0 ), ( 0, 0, 1 ), ( 0, 1, 0 ), r.ft, True, U, False ); k.poly( 'ceiling', q, ( r.x0, r.h, r.z0 ), ( 1, 0, 0 ), ( 0, 0, 1 ), ( 0, -1, 0 ), r.ct, True, U, False ); k.solid( ( ( r.x0 + r.x1 ) / 2, -.05, ( r.z0 + r.z1 ) / 2 ), ( w + .1, .1, d + .1 ) ); k.solid( ( ( r.x0 + r.x1 ) / 2, r.h + .05, ( r.z0 + r.z1 ) / 2 ), ( w + .1, .1, d + .1 ) )
	for s in 'SNWE':
		L = r.len( s ); hs = [ ( a, o.w, o.y0, o.h ) for o in holes for a in [ o.on( r, s ) ] if a is not None ]; ho = [ o.kind for o in holes if o.on( r, s ) is not None ]; mat, tint, dd = r.side( r.wall, s ), r.side( r.wt, s ), r.side( r.dado, s )
		with k.at( r.frame( s ) ):
			c = wall( k, mat, tint, L, r.h, hs, dd[ 1 ] if dd else 0. )
			if dd: wall( k, dd[ 0 ], dd[ 2 ], L, r.h, hs, 0., dd[ 1 ], .007 if len( dd ) < 4 else 0., c ); edge( k, dd, L, hs )
			xs = sorted( ( a, a + w ) for a, w, y, e in hs if y < .1 ); e = 0.
			for a, b in xs + [ ( L, L ) ]:
				a2 = a - ( .095 if a < L else 0 )
				if a2 - e > .02 and r.skirt: z = .007 if dd and len( dd ) < 4 else 0; k.sweep( W_, SK( r.skirt )[ ::-1 ], [ ( a2, 0, z ), ( e, 0, z ) ], tint=r.st )
				if a2 - e > .02: k.solid( ( ( a + e ) / 2, r.h / 2, -.03 ), ( a - e + .0, r.h, .06 ) )
				if a < L:   # above the door, and between the doors of a stairwell that stand one over the other
					y0 = 0.
					for y1, y2 in sorted( ( y, y + e_ ) for ( a_, w, y, e_ ), o in zip( hs, ho ) if o != 'win' and a_ < b - .02 and a_ + w > a + .02 ) + [ ( r.h, r.h ) ]:
						if y1 - y0 > .02: k.solid( ( ( a + b ) / 2, ( y0 + y1 ) / 2, -.03 ), ( b - a, y1 - y0, .06 ) )
						y0 = max( y0, y2 )
				e = b + .095
			for ( a, w, y, e ), o in zip( hs, ho ):
				if y > .1 and o == 'win': k.solid( ( a + w / 2, y + e / 2, -.12 ), ( w, e, .02 ) )
	if r.cornice: y = r.h; k.sweep( 'plaster', COVE[ ::-1 ], [ ( r.x0, y, r.z0 ), ( r.x0, y, r.z1 ), ( r.x1, y, r.z1 ), ( r.x1, y, r.z0 ) ], closed=True, tint=r.ct )
def edge( k, dd, L, hs ):
	xs = sorted( ( a, a + w ) for a, w, y, e in hs if y < dd[ 1 ] < y + e ); e = 0.
	for a, b in xs + [ ( L, L ) ]:
		if a - e > .03: k.box( dd[ 0 ] if len( dd ) < 4 else W_, ( ( a + e ) / 2, dd[ 1 ] + .004, .008 ), ( a - e, .012 if len( dd ) < 4 else .030, .016 ), .004, 2, dd[ 2 ] if len( dd ) < 4 else dd[ 3 ], 'x', lm=False )
		e = b
def doors( k, holes ):  # frames, and where the leaves go. o: into '+'/'-', hinge 'l'/'r' seen from the room it opens into, open ( degrees ), style
	for h in holes:
		if h.kind == 'arch':
			with k.at( h.frame( '+' ) ): k.room = h.o[ 'room' ]; door_frame( k, h.w, h.h, h.t, h.o.get( 'tint', 'd6d2c6' ) )
		if h.kind == 'door':
			o = h.o; k.room = o[ 'room' ]; into = o.get( 'into', '+' ); tint = o.get( 'tint', 'd6d2c6' )
			with k.at( h.frame( into ) ):
				door_frame( k, h.w, h.h, h.t, tint, sides=o.get( 'sides', ( 1, 1 ) ), thr=o.get( 'thr', 'oak' ) ); s = 1 if o.get( 'hinge', 'l' ) == 'l' else -1; lw = h.w - .006
				with k.at( T( -s * lw / 2, .012, -.022 ), *( [] if s > 0 else [ S( -1, 1, 1 ) ] ) ): k.mark( 'door', w=lw, h=h.h - .018, open=o.get( 'open', 0 ), style=o.get( 'style', 'panel4' ), lock=o.get( 'lock', False ), mirror=s < 0, room2=o.get( 'room2', '' ) ); k.dyn = len( k.marks ) - 1; ang = o.get( 'open', 0 ); k.at_open = ang; k.st.append( k.M ); k.M = k.M @ R( 'y', -ang ); door_leaf( k, lw, h.h - .018, o.get( 'style', 'panel4' ), o.get( 'leaf', tint ), o.get( 'mat', W_ ), handle=o.get( 'handle', 'brass' ), num=o.get( 'num' ), spy=bool( o.get( 'num' ) ) ); k.M = k.st.pop(); k.dyn = None
def win( k, h, room, into='+', **o ):
	k.room = room
	with k.at( h.frame( into ) ): reveal( k, h.w, h.h, h.t, h.y0 ); window( k, h.w, h.h, h.t, h.y0, **o )
def cables( k, pts, **o ): k.tube( 'plastic', pts, .003, 6, o.get( 'tint', '1c1a18' ), 6 )
def clothes( k, seed=0, tint='4a5a6a', mat='cotton', w=.5, h=.6 ):  # something dropped on the floor
	r = np.random.default_rng( seed ); n = 44; u, v = np.meshgrid( np.linspace( -w / 2, w / 2, n ), np.linspace( -h / 2, h / 2, n ) ); P = np.stack( [ u * .55 + .05 * np.sin( v * 14 + seed ), .06 + .10 * abs( np.sin( u * 13 + seed ) ) + .06 * np.sin( v * 17 + 2 * seed ), v * .6 + .04 * np.sin( u * 19 ) ], -1 ); k.cloth( mat, fall( P, None, [ pfloor( 0 ) ], rest=( w / ( n - 1 ), h / ( n - 1 ) ), steps=200, bend=.12, thick=.006, fric=.8, damp=2. ), .003, tint )
def coat( k, tint='2c3440', L=.98, seed=0, mat='sofa', w=.86, sleeves=True ):  # on a hook at 0, 0, 0; wall at z = -.03
	n, m = 72, 60; a = np.linspace( -np.pi * .93, np.pi * .93, n ); v = np.linspace( 0, 1, m )[ :, None ]; rx = np.interp( v, [ 0, .10, .22, 1 ], [ .05, .13, .19, .24 ] ); rz = np.interp( v, [ 0, .10, .22, 1 ], [ .035, .055, .07, .10 ] ); y = -.02 - v * L * np.ones( n ) - .0 ; P = np.stack( [ rx * np.sin( a ), y + .0 * a, .075 + rz * np.cos( a + np.pi ) * -1 ], -1 ); held = np.zeros( ( m, n ), bool ); held[ 0, n // 2 - 7:n // 2 + 8 ] = True; Q = fall( P, held, [ pbox( ( 0, -.6, -.545 ), ( 3, 3, .515 ), .002 ), pcap( ( -.13, -.12, .06 ), ( .13, -.12, .06 ), .035 ) ], rest=( w / ( n - 1 ) * 1.1, L / ( m - 1 ) ), steps=260, bend=.35, thick=.009, fric=.5, damp=2.2 ); k.cloth( mat, Q, .006, tint )
	if sleeves:
		for s in ( 1, -1 ): c = 20; b = np.linspace( 0, 2 * np.pi, c ); vv = np.linspace( 0, 1, 40 )[ :, None ]; q = np.interp( vv, [ 0, .3, 1 ], [ .085, .070, .055 ] ); P = np.stack( [ s * ( .165 + .05 * vv ) + q * np.cos( b ), -.13 - vv * .60 * np.ones( c ), .085 + q * .62 * np.sin( b ) ], -1 ); held = np.zeros( ( 40, c ), bool ); held[ 0 ] = True; sew = ( np.stack( [ np.arange( 40 ) * c, np.arange( 40 ) * c + c - 1 ], 1 ), .001 ); Q = fall( P, held, [ pbox( ( 0, -.6, -.545 ), ( 3, 3, .515 ), .002 ) ], steps=160, bend=.4, thick=.008, fric=.5, damp=2.5, sew=sew ); k.cloth( mat, Q, .005, tint )
def duvet( k, w=1.55, L=2.05, bw=1.6, bl=2.0, top=.56, tint='c9c4b6', seed=0, x=0., z0=.62, back=.0, mat='cotton', puffy=.045, folds=1. ):  # over a bed whose head is at z = 0; z0: where its upper hem lies
	n, m = 88, 110; r = np.random.default_rng( seed ); u, v = np.meshgrid( np.linspace( -.5, .5, n ), np.linspace( 0, 1, m ) ); ov = 1.42 * w; X = u * ov; Z = z0 + v * L; no = wob( np.stack( [ X, 0 * X, Z ], -1 ) * 1., 7, seed ) * .06 * folds + wob( np.stack( [ X, 0 * X, Z ], -1 ), 17, seed + 1 ) * .025 * folds; P = np.stack( [ x + X * .93, top + .12 + no, Z * .985 + .02 ], -1 )
	if back: f = sm_( .30, .02, v ) * sm_( -.1, .3, u * 1. ) * back; P[ ..., 2 ] += f * .55; P[ ..., 1 ] += f * .22
	Q = fall( P, None, [ pbox( ( 0, top / 2 - .0, bl / 2 ), ( bw / 2, top / 2, bl / 2 ), .06 ), pfloor( .01 ) ], rest=( ov / ( n - 1 ) * 1.02, L / ( m - 1 ) * 1.05 ), steps=230, iters=14, bend=.55, thick=.012, fric=.8, damp=2.6 ); Q = hem( Q ); th = puffy * ( .35 + .65 * np.clip( np.minimum( np.minimum( u + .5, .5 - u ) * 14, np.minimum( v, 1 - v ) * 18 ), 0, 1 ) ) * ( .75 + .25 * np.cos( u * 9 * np.pi ) ** 2 ); U = np.stack( [ X, Z ], -1 ); k.cloth( mat, Q, th[ ..., None ], tint, U ); return Q
def hem( Q ):  # a sewn edge is stiffer than the cloth: it runs smoothly
	from scipy.ndimage import gaussian_filter1d as g
	m, n = Q.shape[ :2 ]; i, j = np.arange( m )[ :, None ], np.arange( n )[ None ]; a = np.clip( 1 - np.minimum( i, m - 1 - i ) / 9, 0, 1 )[ ..., None ]; b = np.clip( 1 - np.minimum( j, n - 1 - j ) / 9, 0, 1 )[ ..., None ]
	A = g( Q, 3., axis=1, mode='nearest' ); A[ :, [ 0, -1 ] ] = Q[ :, [ 0, -1 ] ]; Q = Q * ( 1 - a ) + A * a; B = g( Q, 3., axis=0, mode='nearest' ); B[ [ 0, -1 ] ] = Q[ [ 0, -1 ] ]; return Q * ( 1 - b ) + B * b
def sm_( a, b, x ): t = np.clip( ( x - a ) / ( b - a ), 0, 1 ); return t * t * ( 3 - 2 * t )
def bed( k, w=1.6, L=2.0, mat='oak', tint=None, sheet='d8d6d0', cover='8c9a94', seed=0, pil=2, back=.8, head=.98 ):
	k.box( mat, ( 0, head / 2 + .02, .02 ), ( w + .10, head - .1, .036 ), .008, 3, tint, 'x', lm=True ); [ k.box( mat, ( s * ( w / 2 + .03 ), .24, L / 2 + .04 ), ( .028, .16, L + .06 ), .005, 2, tint, 'z', lm=True ) for s in ( 1, -1 ) ]; k.box( mat, ( 0, .24, L + .07 ), ( w + .088, .16, .028 ), .005, 2, tint, 'x', lm=True ); [ k.box( mat, ( sx * ( w / 2 - .02 ), .09, z ), ( .06, .18, .06 ), .004, 1, tint, 'y' ) for sx in ( 1, -1 ) for z in ( .06, L + .02 ) ]; puff( k, 'cotton', ( 0, .40, L / 2 + .045 ), ( w - .01, .24, L - .01 ), .05, ( .006, .012, .006 ), 20, .0015, seed, sheet, pipe=True ); k.solid( ( 0, .27, L / 2 + .04 ), ( w + .08, .54, L + .06 ) ); k.solid( ( 0, head / 2, .02 ), ( w + .1, head, .05 ) ); r = np.random.default_rng( seed )
	for i in range( pil ):
		x = ( i - ( pil - 1 ) / 2 ) * w / max( pil, 1 ) * .98
		with k.at( T( x + r.uniform( -.03, .03 ), .60, .30 ), R( 'x', -9 + r.uniform( -4, 4 ) ), R( 'y', r.uniform( -9, 9 ) ) ): pillow( k, 'cotton', .70, .52, .17, seed + i, sheet, wr=1.4 )
	with k.at( T( 0, 0, .045 ) ): duvet( k, w, L * .86, w, L - .01, .525, cover, seed + 3, z0=.40, back=back )
def rug( k, w, d, tint='7a4038', t2='d0c4a8', pat=0, th=.010 ): k.box( 'carpet', ( 0, th / 2, 0 ), ( w, th, d ), .004, 2, tint, 'x', lm=True ); [ k.box( 'carpet', ( 0, th + .0002, s * ( d / 2 - .09 ) ), ( w - .16, .0012, .022 ), 0, 0, t2, 'x', lm=False ) for s in ( 1, -1 ) ]; [ k.box( 'carpet', ( s * ( w / 2 - .09 ), th + .0002, 0 ), ( .022, .0012, d - .16 ), 0, 0, t2, 'z', lm=False ) for s in ( 1, -1 ) ]; r = np.random.default_rng( 1 ); [ k.tube( 'linen', [ ( s * w / 2, .004, z ), ( s * ( w / 2 + .03 ), .003, z + r.uniform( -.006, .006 ) ), ( s * ( w / 2 + .055 ), .002, z + r.uniform( -.014, .014 ) ) ], .0022, 4, t2, 2 ) for s in ( 1, -1 ) for z in np.arange( -d / 2 + .01, d / 2, .018 ) ]
def blocks( k, seed=0, n=16 ):
	r = np.random.default_rng( seed ); c = [ 'b8322a', '2a5a9a', 'd8a028', '2f7a44', 'c8a878', 'c86a28' ]
	for i in range( n ):
		q = r.normal( 0, .22, 2 ); s = r.choice( [ .032, .04, .045 ] ); l = r.choice( [ 1, 1, 2 ] )
		with k.at( T( q[ 0 ], s / 2, q[ 1 ] ), R( 'y', r.uniform( 0, 360 ) ) ), k.loose( 'block', s ** 3 * l * 620, 'wood' ): k.box( 'beech', ( 0, 0, 0 ), ( s * l, s, s ), .003, 2, c[ r.integers( 6 ) ] if r.random() < .75 else None )
def bear( k, h=.34, tint='8a5c34' ):  # sits leaning back
	f = lambda c, d, r, s: puff( k, 'fur', c, d, r, ( .012, .012, .012 ), 9, .0025, s, tint ); f( ( 0, h * .30, 0 ), ( h * .46, h * .52, h * .40 ), h * .19, 1 ); f( ( 0, h * .72, .01 ), ( h * .42, h * .38, h * .38 ), h * .18, 2 ); f( ( 0, h * .66, h * .20 ), ( h * .17, h * .14, h * .12 ), h * .055, 3 ); [ ( f( ( s * h * .17, h * .92, 0 ), ( h * .13, h * .13, h * .06 ), h * .028, 4 ), f( ( s * h * .27, h * .40, h * .06 ), ( h * .14, h * .32, h * .15 ), h * .065, 5 ), f( ( s * h * .16, h * .10, h * .30 ), ( h * .17, h * .17, h * .40 ), h * .08, 6 ), k.lathe( 'gloss', [ ( .0065, 0 ), ( .005, .004 ), ( 0, .0055 ) ], 12, ( s * h * .085, h * .755, h * .205 ), '0a0806', ax='z' ) ) for s in ( 1, -1 ) ]; k.lathe( 'gloss', [ ( .011, 0 ), ( .008, .006 ), ( 0, .008 ) ], 12, ( 0, h * .70, h * .275 ), '0a0806', ax='z' )
heavy( globals(), dict( bear=( .38, 'plush' ), coat=( 1.3, 'cloth', 'one', 'hang' ) ) )
