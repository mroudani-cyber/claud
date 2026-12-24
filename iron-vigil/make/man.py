# man.py : a human being. Skeleton with real proportions ( Drillis and Contini's ratios, ANSUR II means ), volumes, and how it moves. x: its left, y up, z ahead. Turns are kept as whole-body turns against the standing pose.
from clay import *
from scipy.spatial.transform import Rotation as Ro
_h = os.path.dirname( os.path.abspath( __file__ ) ); GAIT = np.load( _h + '/gait.npz' ); RUNNERS = sorted( set( k.split( '/' )[ 0 ] for k in GAIT.files if k[ 0 ] != 'w' ) ); WALKERS = sorted( set( k.split( '/' )[ 0 ] for k in GAIT.files if k[ 0 ] == 'w' ) )
SOLE = .024; APOSE = 42.
rv = lambda x, y=0, z=0: Ro.from_euler( 'YXZ', np.stack( np.broadcast_arrays( y, x, z ), -1 ), degrees=True ).as_matrix()  # lean x, turn y, tilt z in degrees
def frame( d, p ): d = norm( d ); x = norm( np.cross( d, p ) ); return np.stack( [ x, d, np.cross( x, d ) ], -1 )  # y along d
class Man:
	def __init__( s, H=1.78, sex='m', bulk=1., seed=0, belly=0. ):
		s.H, s.sex, s.bulk, s.seed = H, sex, bulk, seed; f = sex == 'f'; h = H; an = .046 * h + SOLE; kn = an + .246 * h; hp = kn + .245 * h; hx = .052 * h if f else .049 * h; sx = ( .094 if f else .102 ) * h; sy = .797 * h + SOLE; a = np.radians( APOSE ); ua, fa = ( .163 if f else .166 ) * h, ( .142 if f else .147 ) * h; J = {}; par = {}
		def j( n, p, q ): J[ n ] = np.array( q, float ); par[ n ] = p
		j( 'pelvis', None, ( 0, hp + .012 * h, -.006 * h ) ); j( 'belly', 'pelvis', ( 0, hp + .052 * h, -.012 * h ) ); j( 'waist', 'belly', ( 0, hp + .115 * h, -.012 * h ) ); j( 'chest', 'waist', ( 0, hp + .180 * h, -.020 * h ) ); j( 'neck', 'chest', ( 0, .832 * h + SOLE, -.026 * h ) ); j( 'head', 'neck', ( 0, .894 * h + SOLE, -.006 * h ) )
		for q, e in ( ( 'l', 1 ), ( 'r', -1 ) ):
			d = np.array( ( e * np.sin( a ), -np.cos( a ), 0 ) ); S0 = np.array( ( e * sx, sy, -.018 * h ) ); j( q + 'clav', 'chest', ( e * .014 * h, sy + .004 * h, .016 * h ) ); j( q + 'arm', q + 'clav', S0 ); j( q + 'fore', q + 'arm', S0 + d * ua ); j( q + 'hand', q + 'fore', S0 + d * ( ua + fa ) ); j( q + 'thigh', 'pelvis', ( e * hx, hp, 0 ) ); j( q + 'shank', q + 'thigh', ( e * hx * .98, kn, .002 * h ) ); j( q + 'foot', q + 'shank', ( e * hx * .98, an, -.012 * h ) ); j( q + 'toe', q + 'foot', ( e * hx * 1.06, .014 * h + SOLE, .082 * h ) )
		s.J, s.par, s.names = J, par, list( J ); s.ua, s.fa, s.th, s.sh = ua, fa, .245 * h, .246 * h; s.S = h / 1.78; s.belly = belly; s.cones = s.volumes()
	def volumes( s ):  # round cones: bone, a, b, radii. what cloth lies on
		J, k, f, o = s.J, s.S, s.sex == 'f', []; b = s.bulk ** .5; hp = J[ 'lthigh' ][ 1 ]; be = s.belly
		def c( n, p, q, r0, r1 ): o.append( ( n, np.array( p, float ), np.array( q, float ), r0 * k * b, r1 * k * b ) )
		for q, e in ( ( 'l', 1 ), ( 'r', -1 ) ):
			X = lambda x, y, z: ( e * x * k * b, hp + y * k, z * k ); sh, el, wr = J[ q + 'arm' ], J[ q + 'fore' ], J[ q + 'hand' ]; hi, kn, an, to = ( J[ q + n ] for n in ( 'thigh', 'shank', 'foot', 'toe' ) )
			if f: c( 'pelvis', X( .078, .010, -.010 ), X( .050, .09, -.004 ), .110, .098 ); c( 'pelvis', X( .070, -.035, -.052 ), X( .062, .03, -.045 ), .088, .080 ); c( 'belly', X( .045, .09, .0 ), X( .040, .18, .002 ), .098, .088 ); c( 'waist', X( .040, .18, .002 ), X( .046, .27, .002 ), .088, .094 ); c( 'chest', X( .046, .27, .002 ), X( .052, .37, -.012 ), .094, .094 ); c( 'chest', X( .072, .30, .068 ), X( .070, .31, .060 ), .056, .056 ); c( 'chest', X( .055, .37, -.02 ), X( .075, .43, -.03 ), .090, .060 )
			else: c( 'pelvis', X( .066, .012, -.008 ), X( .056, .10, -.002 ), .112, .108 ); c( 'pelvis', X( .064, -.03, -.050 ), X( .060, .03, -.042 ), .086, .078 ); c( 'belly', X( .052, .10, be * .05 ), X( .050, .20, .004 + be * .06 ), .106 + be * .03, .106 + be * .03 ); c( 'waist', X( .050, .20, .004 ), X( .056, .29, .002 ), .106, .112 ); c( 'chest', X( .056, .29, .002 ), X( .064, .39, -.008 ), .113, .110 ); c( 'chest', X( .062, .39, -.014 ), X( .088, .455, -.030 ), .104, .066 )
			c( 'chest', J[ 'neck' ] + ( 0, .012 * k, .0 ), sh + ( -e * .024 * k, .020 * k, -.004 * k ), .056, .036 ); c( q + 'arm', sh, sh + ( el - sh ) * .30, .054 if not f else .045, .052 if not f else .044 ); c( q + 'arm', sh + ( el - sh ) * .30, el, .052 if not f else .044, .041 if not f else .035 ); m = el + ( wr - el ) * .28; c( q + 'fore', el, m, .042 if not f else .036, .044 if not f else .038 ); c( q + 'fore', m, wr, .044 if not f else .038, .028 if not f else .024 ); d = norm( wr - el ); c( q + 'hand', wr, wr + d * .085 * k, .029, .034 ); c( q + 'hand', wr + d * .085 * k, wr + d * .15 * k, .034, .024 )
			t = hi + ( kn - hi ) * .28; c( q + 'thigh', hi + ( e * .024 * k, .0, -.004 ), t + ( e * .012 * k, 0, 0 ), .083 if not f else .088, .080 if not f else .083 ); c( q + 'thigh', t + ( e * .012 * k, 0, 0 ), kn + ( 0, .03 * k, 0 ), .080 if not f else .083, .060 ); c( q + 'thigh', kn + ( 0, .03 * k, 0 ), kn, .060, .056 ); g = kn + ( an - kn ) * .30 + ( 0, 0, -.014 * k ); c( q + 'shank', kn, g, .056, .058 if not f else .056 ); c( q + 'shank', g, an + ( 0, .06 * k, 0 ), .058 if not f else .056, .037 ); c( q + 'shank', an + ( 0, .06 * k, 0 ), an, .037, .038 )
			c( q + 'foot', ( an[ 0 ], .050 * k + SOLE, an[ 2 ] - .030 * k ), ( to[ 0 ], .040 * k + SOLE, to[ 2 ] - .03 * k ), .044, .040 ); c( q + 'toe', ( to[ 0 ], .032 * k + SOLE, to[ 2 ] ), ( to[ 0 ], .026 * k + SOLE, to[ 2 ] + .052 * k ), .036, .026 )
		c( 'neck', J[ 'neck' ] + ( 0, -.01, .004 ), J[ 'head' ] + ( 0, .02, .004 ), .061 if not f else .051, .057 if not f else .048 ); y = J[ 'head' ]; c( 'head', y + ( 0, .085 * k, -.012 * k ), y + ( 0, .088 * k, .030 * k ), .088, .080 ); c( 'head', y + ( 0, .0, .045 * k ), y + ( 0, .06, .05 * k ), .048, .062 ); return o
	def place( s, G, root ):  # turns ( frames x 3 x 3 per bone ) and the path of the pelvis -> where each bone is: frames x 4 x 4 that carry standing points along
		T = len( root ); M = {}; pos = {}
		for n in s.names:
			p = s.par[ n ]; r = G.get( n ); r = G[ p ] if r is None else r; r = np.broadcast_to( r, ( T, 3, 3 ) ); G[ n ] = r; pos[ n ] = root if p is None else pos[ p ] + np.einsum( 'tij,j->ti', G[ p ], s.J[ n ] - s.J[ p ] ); m = np.zeros( ( T, 4, 4 ) ); m[ :, 3, 3 ] = 1; m[ :, :3, :3 ] = r; m[ :, :3, 3 ] = pos[ n ] - np.einsum( 'tij,j->ti', r, s.J[ n ] ); M[ n ] = m
		s.pos = pos; return M
	def limb( s, a, b, c, n0, n1, G, pole, T ):  # two bones from a to b, elbow or knee toward the pole
		l0, l1 = ( np.linalg.norm( s.J[ x ] - s.J[ y ] ) for x, y in ( ( n1, n0 ), ( c, n1 ) ) ); d = b - a; L = np.clip( np.linalg.norm( d, axis=-1, keepdims=True ), 1e-4, ( l0 + l1 ) * .9995 ); d = norm( d ); ca = np.clip( ( l0 ** 2 + L ** 2 - l1 ** 2 ) / ( 2 * l0 * L ), -1, 1 ); pp = norm( pole - d * ( pole * d ).sum( -1, keepdims=True ) ); m = a + d * l0 * ca + pp * l0 * np.sqrt( 1 - ca ** 2 ); return m, a + d * L
def loop_noise( T, k, seed ):  # a slow wander that closes
	r = np.random.default_rng( seed ); t = np.arange( T ) / T * 2 * np.pi; return sum( r.normal() / i * np.sin( i * t + r.uniform( 0, 6.28 ) ) for i in range( 1, k + 1 ) ) / 1.2
def run( m, who='004_35', fps=30, strides=2, seed=0, panic=.5, act=None, fast=1. ):  # one loop of running. returns bone paths, seconds, metres a second
	g = { k: GAIT[ who + '/' + k ].astype( float ) for k in ( 'pel', 'pos', 'rth', 'rsh', 'rft', 'lth', 'lsh', 'lft', 'T', 'leg', 'v' ) }; leg = m.th + m.sh; q = leg / float( g[ 'leg' ] ); per = float( g[ 'T' ] ) * q ** .5 / fast; v = float( g[ 'v' ] ) * q ** .5 * fast; T = int( round( per * strides * fps ) ); per = T / fps / strides; r = np.random.default_rng( seed ); ph = np.arange( T ) / T * strides % 1
	def cur( x ): y = np.concatenate( [ x, x[ :1 ] ] ); return np.stack( [ np.interp( ph, np.linspace( 0, 1, 65 ), y[ :, c ] ) for c in range( x.shape[ 1 ] ) ], 1 )
	wv = lambda k, a: 1 + a * loop_noise( T, 3, seed * 31 + k ); rot = lambda k: Ro.from_rotvec( cur( g[ k ] ) ).as_matrix(); G = {}; yaw0 = np.degrees( g[ 'pel' ][ :, 1 ].mean() ); fixy = rv( 0, -yaw0 ); G[ 'pelvis' ] = fixy @ rot( 'pel' )
	for a in 'lr':
		for x, y in ( ( 'th', 'thigh' ), ( 'sh', 'shank' ), ( 'ft', 'foot' ) ): G[ a + y ] = fixy @ rot( a + x )
	c, sn, c2 = np.cos( 2 * np.pi * ph ), np.sin( 2 * np.pi * ph ), np.cos( 4 * np.pi * ph - .9 ); wk = who[ 0 ] == 'w'; lean = 7 + 7 * panic + r.normal( 0, 2 ) if not wk else 2 + r.normal( 0, 1.5 ); A = ( 13 + 5 * panic + r.normal( 0, 2 ) ) if not wk else 4.5 + r.normal( 0, 1 ); tw = -A * np.cos( 2 * np.pi * ph - .25 ) * wv( 1, .10 ); side = 2.2 * sn + 1.2 * loop_noise( T, 2, seed + 5 ); act = act or {}; ly = act.get( 'look', 0. ); lp = act.get( 'stoop', 0. )
	def spine( f ): return rv( lean * ( .4 + .6 * f ) + lp * f + 2.2 * c2 * f, ly * .34 * f + tw * ( f * 1.35 - .35 ), side * f )
	G[ 'belly' ], G[ 'waist' ], G[ 'chest' ] = spine( .35 ), spine( .7 ), spine( 1. ); hy = np.clip( ly, -118, 118 ) + 3 * loop_noise( T, 3, seed + 9 ) + tw * .12; hp = -3 + r.normal( 0, 3 ) + lp * .5 + 1.6 * c2 + act.get( 'chin', 0. ); G[ 'head' ] = rv( hp, hy, -ly * .06 + side * .3 ); G[ 'neck' ] = rv( ( lean + lp ) * .6 + hp * .3, hy * .5 + tw * .3, side * .5 )
	root = cur( g[ 'pos' ] ) * leg; root = root @ fixy.T; root[ :, 1 ] += m.J[ 'pelvis' ][ 1 ]; M = m.place( G, root ); feet( m, G, root, M, v, fps, T )
	for a, e, ps in ( ( 'l', 1, 0. ), ( 'r', -1, np.pi ) ):  # arms: forward with the other leg
		k = 7 + ( e > 0 ); am = ( 27 + 7 * panic + r.normal( 0, 5 ) ); sw = np.cos( 2 * np.pi * ph - .15 + ps + r.normal( 0, .12 ) ); up = np.sin( 2 * np.pi * ph - .15 + ps ); fx = -14 + r.normal( 0, 4 ) + am * sw * wv( k, .12 ); el = 92 + r.normal( 0, 9 ) + 11 * sw + 12 * up + 5 * loop_noise( T, 3, seed + k ); ab = 13 + r.normal( 0, 4 ) + 5 * panic + 4 * ( 1 - sw ) * .5; inn = 24 + 16 * sw + r.normal( 0, 6 ); shr = 5 * panic + 3 * sw
		if wk: fx = 1 + r.normal( 0, 2 ) + ( 15 + 5 * float( g[ 'v' ] ) ) * .8 * sw * wv( k, .1 ); el = 20 + r.normal( 0, 4 ) + 9 * sw; ab = 9 + r.normal( 0, 2 ); inn = 12 + 6 * sw; shr = 0 * sw
		arm( m, G, a, e, fx, ab, el, inn, shr, sw )
	m.root = root; ov = act.get( 'arms' ); M = m.place( G, root )
	if ov: ov( m, G, M, ph, T ); M = m.place( G, root )
	m.root = root; return M, G, T / fps, v
def arm( m, G, a, e, fx, ab, el, inn, shr=0., sw=0., tw=0. ):  # shoulder forward, out, elbow bend, forearm inward ( degrees ), all against the chest
	C = G[ 'chest' ]; z = lambda x: np.broadcast_to( np.asarray( x, float ), ( len( C ), ) ); fx, ab, el, inn, shr, sw = map( z, ( fx, ab, el, inn, shr, sw ) ); G[ a + 'clav' ] = C @ rv( 0 * fx, -e * 6 * sw, e * shr ); f, o = np.radians( fx ), np.radians( ab ); d = np.stack( [ e * np.sin( o ), -np.cos( o ) * np.cos( f ), np.cos( o ) * np.sin( f ) ], -1 )  # way of the upper arm
	s0 = np.array( ( e * np.sin( np.radians( APOSE ) ), -np.cos( np.radians( APOSE ) ), 0. ) ); fr = norm( np.stack( [ 0 * f, np.sin( f ), np.cos( f ) ], -1 ) - d * ( np.stack( [ 0 * f, np.sin( f ), np.cos( f ) ], -1 ) * d ).sum( -1, keepdims=True ) ); sd = np.cross( d, fr ); i = np.radians( inn ) * e; pl = fr * np.cos( i )[ :, None ] + sd * np.sin( i )[ :, None ]  # way the forearm bends to
	k = np.radians( el ); w = d * np.cos( k )[ :, None ] + pl * np.sin( k )[ :, None ]; F0 = frame( s0, np.array( ( 0, 0, 1. ) ) ); pu = pl * np.cos( k )[ :, None ] - d * np.sin( k )[ :, None ]; G[ a + 'arm' ] = C @ frame( d, pl ) @ F0.T; G[ a + 'fore' ] = C @ frame( w, pu ) @ F0.T; G[ a + 'hand' ] = G[ a + 'fore' ] @ hand_turn( e, 18 + np.asarray( tw ), 6 )
def hand_turn( e, roll, bend=0. ): d = np.array( ( e * np.sin( np.radians( APOSE ) ), -np.cos( np.radians( APOSE ) ), 0. ) ); roll = np.asarray( roll, float ); A = Ro.from_rotvec( d * np.radians( e * roll )[ ..., None ] ).as_matrix(); return A @ Ro.from_rotvec( np.array( ( 0, 0, 1. ) ) * np.radians( e * bend ) ).as_matrix()
def reach( m, G, root, a, e, H, pole, fing=None, palm=None ):  # a hand to a place ( frames x 3 ), elbow toward the pole; fingers and palm may be told where to point
	M = m.place( G, root ); S = m.pos[ a + 'arm' ]; T = len( S ); H = np.broadcast_to( np.asarray( H, float ), ( T, 3 ) ); pole = np.broadcast_to( norm( np.asarray( pole, float ) ), ( T, 3 ) ); el, wr = m.limb( S, H, a + 'hand', a + 'arm', a + 'fore', G, pole, T ); s0 = np.array( ( e * np.sin( np.radians( APOSE ) ), -np.cos( np.radians( APOSE ) ), 0. ) ); F0 = frame( s0, np.array( ( 0, 0, 1. ) ) ); d, w = norm( el - S ), norm( wr - el ); bd = w - d * ( w * d ).sum( -1, keepdims=True ); G[ a + 'arm' ] = frame( d, bd ) @ F0.T; pu = -d + w * ( w * d ).sum( -1, keepdims=True ); G[ a + 'fore' ] = frame( w, pu ) @ F0.T
	if fing is None: G[ a + 'hand' ] = G[ a + 'fore' ] @ hand_turn( e, 18, 4 ); return
	p0 = np.array( ( -e * np.cos( np.radians( APOSE ) ), -np.sin( np.radians( APOSE ) ), 0. ) ); f, q = ( np.broadcast_to( np.asarray( x, float ), ( T, 3 ) ) for x in ( fing, palm ) ); h = frame( f, q ) @ frame( s0, p0 ).T; G[ a + 'hand' ] = h  # forearm rolls half of the way with the hand
	rel = Ro.from_matrix( np.swapaxes( G[ a + 'fore' ], 1, 2 ) @ h ).as_rotvec(); tw = ( rel @ s0 )[ :, None ] * s0; G[ a + 'fore' ] = G[ a + 'fore' ] @ Ro.from_rotvec( tw * .55 ).as_matrix()
def feet( m, G, root, M, v, fps, T ):  # plants the feet: while the sole is down it goes back with the ground, and never through it
	for a in 'lr':
		to = np.einsum( 'tij,j->ti', G[ a + 'foot' ], m.J[ a + 'toe' ] - m.J[ a + 'foot' ] ); an = m.pos[ a + 'foot' ].copy(); sole = [ np.array( ( m.J[ a + 'toe' ][ 0 ], .0, m.J[ a + 'toe' ][ 2 ] ) ), np.array( ( m.J[ a + 'foot' ][ 0 ], .0, m.J[ a + 'foot' ][ 2 ] - .05 * m.S ) ), np.array( ( m.J[ a + 'toe' ][ 0 ], .008, m.J[ a + 'toe' ][ 2 ] + .06 * m.S ) ) ]; w = np.stack( [ an + np.einsum( 'tij,j->ti', G[ a + 'foot' ], p - m.J[ a + 'foot' ] ) for p in sole ], 1 )
		ball = an + to; low = w[ :, :2, 1 ].min( 1 ); vz = ( np.roll( ball[ :, 2 ], -1 ) - np.roll( ball[ :, 2 ], 1 ) ) * fps / 2; down = ( low < low.min() + ( .035 if v > 2.2 else .022 ) ) & ( vz < -v * .55 ); i = np.arange( T ); d = np.zeros( ( T, 3 ) ); wgt = np.zeros( T ); runs = []; k = 0
		st = np.flatnonzero( down & ~np.roll( down, 1 ) )
		for s0 in st:
			n = 1
			while down[ ( s0 + n ) % T ] and n < T: n += 1
			id = ( s0 + np.arange( n ) ) % T; mid = ball[ id ].mean( 0 ); q = np.zeros( ( n, 3 ) ); q[ :, 0 ] = mid[ 0 ]; q[ :, 2 ] = mid[ 2 ] - v * ( np.arange( n ) - ( n - 1 ) / 2 ) / fps; d[ id, 0 ] = q[ :, 0 ] - ball[ id, 0 ]; d[ id, 2 ] = q[ :, 2 ] - ball[ id, 2 ]; d[ id, 1 ] = -low[ id ]; wgt[ id ] = 1
		nd = np.zeros_like( d )  # between steps the correction fades over
		for f in range( T ):
			if wgt[ f ]: nd[ f ] = d[ f ]; continue
			b0 = next( ( x for x in range( 1, T + 1 ) if wgt[ ( f - x ) % T ] ), 1 ); b1 = next( ( x for x in range( 1, T + 1 ) if wgt[ ( f + x ) % T ] ), 1 ); u = b0 / ( b0 + b1 ); u = u * u * ( 3 - 2 * u ); nd[ f ] = d[ ( f - b0 ) % T ] * ( 1 - u ) + d[ ( f + b1 ) % T ] * u
		tg = an + nd; tg[ :, 1 ] += np.maximum( 0, -( w[ :, :, 1 ] + nd[ :, None, 1 ] ).min( 1 ) - .004 ); hp = m.pos[ a + 'thigh' ]; kn, an2 = m.limb( hp, tg, a + 'foot', a + 'thigh', a + 'shank', G, np.einsum( 'tij,j->ti', G[ a + 'thigh' ] * .5 + G[ a + 'shank' ] * .5, np.array( ( 0, 0, 1. ) ) ), T )
		for n0, p, q in ( ( 'thigh', hp, kn ), ( 'shank', kn, an2 ) ): cl = { 'thigh': 'shank', 'shank': 'foot' }[ n0 ]; r0 = m.J[ a + cl ] - m.J[ a + n0 ]; F = np.einsum( 'tij,j->ti', G[ a + n0 ], np.array( ( 0, 0, 1. ) ) ); G[ a + n0 ] = frame( q - p, F ) @ frame( r0, np.array( ( 0, 0, 1. ) ) ).T
		up = np.degrees( np.arcsin( np.clip( G[ a + 'foot' ][ :, 1, 2 ], -1, 1 ) ) ); bend = np.where( wgt > 0, np.clip( -up, 0, 48 ), 0 ); bend = np.convolve( np.concatenate( [ bend[ -1: ], bend, bend[ :1 ] ] ), ( .25, .5, .25 ), 'valid' ); G[ a + 'toe' ] = G[ a + 'foot' ] @ rv( -bend )
def figure( m, M, f, col=( .55, .5, .47 ), h=.011 ):  # clay picture of the volumes at frame f
	c = Clay(); c.k = .025
	for n, a, b, r0, r1 in m.cones: A = M[ n ][ f ]; c.cone( A[ :3, :3 ] @ a + A[ :3, 3 ], A[ :3, :3 ] @ b + A[ :3, 3 ], r0, r1 )
	p = np.array( [ x[ 4:10 ] for x in c.q ] ).reshape( -1, 3 ); P, N, F = c.mesh( p.min( 0 ) - .14, p.max( 0 ) + .14, h ); return tri( P, F, col, N=N )
if __name__ == '__main__':
	import sys; W = os.environ[ 'W' ]; m = Man(); M, G, T, v = run( m, sys.argv[ 1 ] if len( sys.argv ) > 1 else '004_35', seed=3 ); n = len( M[ 'head' ] ); print( 'loop', T, 's', v, 'm/s, frames', n ); im = []
	for a in ( 90, 20 ): im.append( np.hstack( [ look( [ figure( m, M, f ) ], ( 5.2 * np.sin( np.radians( a ) ), 1.2, 5.2 * np.cos( np.radians( a ) ) ), ( 0, .9, 0 ), 24, 300, 420, 10, sun=( np.sin( np.radians( a - 40 ) ), .9, np.cos( np.radians( a - 40 ) ) ) ) for f in range( 0, n // 2, max( 1, n // 14 ) ) ] ) )
	cv2.imwrite( W + '/pic/run.png', np.vstack( im ) )
