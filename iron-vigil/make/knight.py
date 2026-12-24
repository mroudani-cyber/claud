# knight.py : field armour of 2030. Every plate is laid out the way armourers of 1520 to 1590 did it ( compare Art Institute of Chicago 116363, 106201, 106377, 116364 ):
# strips that slide over each other round one axis, turned edges, rivets, straps. Under it: a black woven suit, mail in the gaps.   python3 knight.py [clip]
from people import *
f4 = np.float32
def sp1( x, y ): from scipy.interpolate import PchipInterpolator as PC; g = PC( np.asarray( x, float ), np.asarray( y, float ), extrapolate=False ); a, b = x[ 0 ], x[ -1 ]; return lambda q: g( np.clip( q, a, b ) )
def bump( d, a, b ): return np.exp( -( ( d - a ) / b ) ** 2 )
sg = lambda x, p: np.sign( x ) * np.abs( x ) ** p
EDGE = np.array( ( 0, .0007, .0016, .0028, .0042, .0056, .0068, .0084, .0115 ) )
class Suit:
	def __init__( s, m ): s.m = m; s.parts = []; s.extra = {}; s.pend = []; s.lod = 0; s.rng = np.random.default_rng( 5 )
	def bone( s, n, at, a, b=None, f=1., fn=None ): s.extra[ n ] = ( np.asarray( at, float ), a, b, f, fn ); return n  # a bone between two others
	def out( s, name, mat, P, F, uv, C, bone, N=None, mir=False, W=None ):
		s.pend.append( dict( name=name, mat=mat, P=np.asarray( P, float ), F=np.asarray( F ), uv=np.asarray( uv, float ), C=np.broadcast_to( np.asarray( C, float ), ( len( P ), 3 ) ).copy(), bone=bone, N=N, mir=mir, W=W ) )
	# ---- one plate. f( u, v ) -> place of its outer face, u and v from 0 to 1; e: what is done to the edges u0 u1 v0 v1 ( roll, cut, fine, none )
	def plate( s, name, f, bone, nu=26, nv=18, e=( 'cut', 'cut', 'cut', 'cut' ), th=.0018, mat='plate', col=1., mir=True, closed=False, groove=(), flip=False, mid=None, dent=1., us=None, es=1. ):
		EDGE = np.array( ( 0, .0007, .0016, .0028, .0042, .0056, .0068, .0084, .0115 ) if es == 1. else ( 0, .0006, .0014, .0030 ) ) * ( 1. if es == 1. else 1. )
		if s.lod: nu, nv, dent = max( 5, nu // 4 ), max( 3, nv // 4 ), 0; EDGE = np.array( ( 0, .0045 ) ); e = tuple( 'none' if x == 'none' else 'cut' for x in e ); groove = ()
		q = np.linspace( 0, 1, 33 ); L = lambda P: np.linalg.norm( np.diff( P, axis=0 ), axis=1 ).sum(); Lu = np.array( [ L( f( q, np.full( 33, v ) ) ) for v in q ] ); Lv = np.array( [ L( f( np.full( 33, u ), q ) ) for u in q ] )
		def rows( n, k0, k1, keep=() ):
			a = [ ( 0, d ) for d in ( EDGE if k0 != 'none' else [ 0. ] ) ]; b = [ ( 1, d ) for d in ( EDGE if k1 != 'none' else [ 0. ] ) ][ ::-1 ]; c = [ ( .5, t ) for t in np.linspace( 0, 1, n )[ 1:-1 ] ]; return a + c + b
		def at( r, Ln ): lo, hi = EDGE[ -1 ] / Ln, 1 - EDGE[ -1 ] / Ln; return np.stack( [ np.minimum( d / Ln, .45 ) if k == 0 else np.maximum( 1 - d / Ln, .55 ) if k == 1 else lo + ( hi - lo ) * d for k, d in r ] )
		ru, rv_ = rows( nu, e[ 0 ], e[ 1 ] ), rows( nv, e[ 2 ], e[ 3 ] ); Un, Vn = len( ru ), len( rv_ ); V0 = at( rv_, np.full( 1, Lv.mean() ) )[ :, 0 ]; U = at( ru, np.interp( V0, q, Lu ) ).T; V = at( rv_, np.interp( U.mean( 0 ), q, Lv ) )  # Vn x Un
		if us is not None: U = us( U )
		P = f( U.ravel(), V.ravel() ).reshape( Vn, Un, 3 ); du = np.gradient( P, axis=1 ); dv = np.gradient( P, axis=0 )
		if closed: du[ :, 0 ] = du[ :, -1 ] = P[ :, 1 ] - P[ :, -2 ]
		n = norm( np.cross( du, dv ) ); n = -n if flip else n; seg = np.linalg.norm( np.diff( P, axis=1 ), axis=2 ); su = np.concatenate( [ np.zeros( ( Vn, 1 ) ), np.cumsum( seg, 1 ) ], 1 ); sgv = np.linalg.norm( np.diff( P, axis=0 ), axis=2 ); sv = np.concatenate( [ np.zeros( ( 1, Un ) ), np.cumsum( sgv, 0 ) ], 0 ); ds = [ su, su[ :, -1: ] - su, sv, sv[ -1: ] - sv ]; h = np.zeros( ( Vn, Un ) ); wear = np.zeros( ( Vn, Un ) )
		thin = [ np.clip( ( su[ :, -1: ] - .022 ) / .03, 0, 1 ) ] * 2 + [ np.clip( ( sv[ -1: ] - .022 ) / .03, 0, 1 ) ] * 2; h_ = h
		for d, k, z_ in zip( ds, e, thin ):
			if k == 'none': continue
			h = np.zeros_like( h_ )
			if k == 'roll': r = .0034; h += np.where( d < 2 * r, np.sqrt( np.clip( 1 - ( d / r - 1 ) ** 2, 0, 1 ) ), 0 ) * .0032 - .0007 * bump( d, .0084, .0012 ); wear += 1.0 * bump( d, r, .0022 )
			elif k == 'fine': h += -.0007 * bump( d, .0050, .0010 ) * ( es == 1. ); wear += .9 * np.exp( -d / .0014 )
			else: wear += .8 * np.exp( -d / .0013 )
			h -= np.where( d < .0009, ( .0009 - d ) * .8, 0 ); h_ = h_ + h * z_
		h = h_
		for d0, g0, w0 in groove: h -= g0 * bump( ds[ d0[ 0 ] ], d0[ 1 ], w0 ); wear += .25 * bump( ds[ d0[ 0 ] ], d0[ 1 ] + 2 * w0, w0 )
		if dent: from scipy.ndimage import gaussian_filter as gf; z = gf( s.rng.normal( size=h.shape ), ( 1.6, 1.6 ) ); h += z / ( z.std() + 1e-9 ) * .00012 * dent
		Q = P + n * h[ ..., None ]; du = np.gradient( Q, axis=1 ); dv = np.gradient( Q, axis=0 )
		if closed: du[ :, 0 ] = du[ :, -1 ] = Q[ :, 1 ] - Q[ :, -2 ]
		if mid is not None:  # a crease keeps two faces: the column is doubled
			pass
		N = norm( np.cross( du, dv ) ); N = -N if flip else N; g = np.arange( Vn * Un ).reshape( Vn, Un ); A, B, C_, D = ( x.ravel() for x in ( g[ :-1, :-1 ], g[ :-1, 1: ], g[ 1:, :-1 ], g[ 1:, 1: ] ) ); F = np.concatenate( [ np.stack( [ A, B, D ], 1 ), np.stack( [ A, D, C_ ], 1 ) ] ); F = F[ :, ::-1 ] if flip else F
		uv = np.stack( [ su, sv ], -1 ); wear *= .55 + .9 * np.clip( gf( s.rng.normal( size=h.shape ), 2.5 ) * 3.5 + .4, 0, 1 ) if dent else 1.; Pp, Np, Up, Fp, Wp = [ Q.reshape( -1, 3 ) ], [ N.reshape( -1, 3 ) ], [ uv.reshape( -1, 2 ) ], [ F ], [ wear.ravel() ]; k = Vn * Un
		loops = ( [] if closed else [ ( g[ :, 0 ], -du[ :, 0 ], 0 ), ( g[ :, -1 ], du[ :, -1 ], 1 ) ] ) + [ ( g[ 0 ], -dv[ 0 ], 2 ), ( g[ -1 ], dv[ -1 ], 3 ) ]  # rim and the first centimetre of the inner face
		for ix, o, w in loops:
			if e[ w ] == 'none': continue
			o = norm( o ); p0, nn = Q.reshape( -1, 3 )[ ix ], n.reshape( -1, 3 )[ ix ]; p1 = p0 - nn * th * .5 + o * th * .18; p2 = p0 - nn * th; p3 = p2 - o * .014 * es - nn * .0002; R_ = [ ( p0, norm( o + nn ) ), ( p1, o ), ( p2, norm( o - nn ) ), ( p2, -nn ), ( p3, -nn ) ]; c = len( ix )
			for a, b in ( ( 0, 1 ), ( 1, 2 ), ( 3, 4 ) ): i = np.arange( c - 1 ); q0, q1 = k + a * c + i, k + b * c + i; f_ = np.concatenate( [ np.stack( [ q0, q0 + 1, q1 + 1 ], 1 ), np.stack( [ q0, q1 + 1, q1 ], 1 ) ] ); Fp.append( f_ )
			for j, ( p, nr ) in enumerate( R_ ): Pp.append( p ); Np.append( nr ); Up.append( uv.reshape( -1, 2 )[ ix ] + j * .0012 ); Wp.append( np.full( c, .75 if j < 2 else .1 ) )
			k += 5 * c
		Pp, Np = np.concatenate( Pp ), np.concatenate( Np ); Fp = np.concatenate( Fp ); fn_ = np.cross( Pp[ Fp[ :, 1 ] ] - Pp[ Fp[ :, 0 ] ], Pp[ Fp[ :, 2 ] ] - Pp[ Fp[ :, 0 ] ] ); bad = ( fn_ * Np[ Fp ].mean( 1 ) ).sum( 1 ) < 0; Fp[ bad ] = Fp[ bad ][ :, ::-1 ]; w = np.concatenate( Wp ); c0 = np.asarray( STEEL ) * col; C = c0 * ( 1 - np.clip( w, 0, 1 )[ :, None ] ) + np.asarray( BARE ) * np.clip( w, 0, 1 )[ :, None ]
		s.out( name, mat, Pp, Fp, np.concatenate( Up ) + s.rng.uniform( 0, 3, 2 ), C, bone, Np, mir ); return lambda u, v: f( np.atleast_1d( np.asarray( u, float ) ), np.atleast_1d( np.asarray( v, float ) ) )
	def rivets( s, f, uvs, bone, r=.0032, h=.55, mir=True, mat='plate', col=None, sgn=1. ):  # round heads along a line of the plate
		if s.lod: return
		uvs = np.atleast_2d( np.asarray( uvs, float ) ); e = 1e-3; P = f( uvs[ :, 0 ], uvs[ :, 1 ] ); U_ = np.clip( uvs[ :, 0 ], e, 1 - e ); V_ = np.clip( uvs[ :, 1 ], e, 1 - e ); a, b = norm( f( U_ + e, V_ ) - f( U_ - e, V_ ) ), norm( f( U_, V_ + e ) - f( U_, V_ - e ) ); n = norm( np.cross( a, b ) ) * sgn; b = np.cross( n, a ); t = np.linspace( 0, 2 * np.pi, 11 )[ :-1 ]; pr = np.array( ( ( 1.04, 0 ), ( .98, .30 ), ( .70, .75 ), ( .34, .97 ) ) ) * ( r, r * h ); pp, nn, ff = [], [], []
		ring = np.stack( [ np.cos( t ), np.sin( t ) ], 1 )
		for x, y in pr: pp.append( np.stack( [ ring[ :, 0 ] * x, ring[ :, 1 ] * x, np.full( 10, y ) ], 1 ) ); q = norm( np.array( ( x / r, y / ( r * h ) + .05 ) ) ); nn.append( np.stack( [ ring[ :, 0 ] * q[ 0 ], ring[ :, 1 ] * q[ 0 ], np.full( 10, q[ 1 ] ) ], 1 ) )
		pp.append( np.array( ( ( 0, 0, r * h ), ) ) ); nn.append( np.array( ( ( 0, 0, 1. ), ) ) ); pp, nn = np.concatenate( pp ), np.concatenate( nn ); i = np.arange( 10 ); j = ( i + 1 ) % 10; ff = np.concatenate( [ np.concatenate( [ np.stack( [ i + z * 10, j + z * 10, j + z * 10 + 10 ], 1 ), np.stack( [ i + z * 10, j + z * 10 + 10, i + z * 10 + 10 ], 1 ) ] ) for z in range( 3 ) ] + [ np.stack( [ i + 30, j + 30, np.full( 10, 40 ) ], 1 ) ] )
		B = np.stack( [ a, b, n ], 1 ); X = P[ :, None ] + np.einsum( 'ki,nij->nkj', pp, B ); Y = np.einsum( 'ki,nij->nkj', nn, B ); K = len( P ); s.out( 'rivet', mat, X.reshape( -1, 3 ), ( ff[ None ] + np.arange( K )[ :, None, None ] * 41 ).reshape( -1, 3 ), np.tile( pp[ :, :2 ], ( K, 1 ) ) + s.rng.uniform( 0, 2, 2 ), np.asarray( BARE if col is None else col ) * .9, bone, Y.reshape( -1, 3 ), mir )
	def strap( s, pts, nrm, w, bone, th=.0028, mir=True, mat='leather', col=( .030, .022, .018 ), buckle=None, name='belt' ):  # leather on a path, lying on the side nrm
		if s.lod: return
		P = spline( np.asarray( pts, float ), 12 ); L_ = np.concatenate( [ [ 0 ], np.cumsum( np.linalg.norm( np.diff( P, axis=0 ), axis=1 ) ) ] ); P = np.stack( [ np.interp( np.linspace( 0, L_[ -1 ], 40 ), L_, P[ :, i ] ) for i in range( 3 ) ], 1 ); q = np.linspace( 0, 1, len( nrm ) ); N = norm( np.stack( [ np.interp( np.linspace( 0, 1, 40 ), q, np.asarray( nrm, float )[ :, i ] ) for i in range( 3 ) ], 1 ) ); t = norm( np.gradient( P, axis=0 ) ); b = norm( np.cross( N, t ) ); N = np.cross( t, b ); pr = np.array( ( ( -.5, 0 ), ( -.5, .7 ), ( -.43, 1. ), ( -.38, .86 ), ( .38, .86 ), ( .43, 1. ), ( .5, .7 ), ( .5, 0 ) ) ); X = ( P[ :, None ] + b[ :, None ] * ( pr[ :, 0 ] * w )[ None, :, None ] + N[ :, None ] * ( pr[ :, 1 ] * th )[ None, :, None ] ); g = np.arange( 40 * 8 ).reshape( 40, 8 ); A, B, C_, D = ( x.ravel() for x in ( g[ :-1, :-1 ], g[ :-1, 1: ], g[ 1:, :-1 ], g[ 1:, 1: ] ) ); F = np.concatenate( [ np.stack( [ A, B, D ], 1 ), np.stack( [ A, D, C_ ], 1 ) ] ); X = X.reshape( -1, 3 ); fn_ = np.cross( X[ F[ :, 1 ] ] - X[ F[ :, 0 ] ], X[ F[ :, 2 ] ] - X[ F[ :, 0 ] ] ); F = F[ :, ::-1 ] if ( fn_ * np.repeat( N, 8, 0 )[ F[ :, 0 ] ] ).sum() < 0 else F; L = np.concatenate( [ [ 0 ], np.cumsum( np.linalg.norm( np.diff( P, axis=0 ), axis=1 ) ) ] ); s.out( name, mat, X, F, np.stack( [ np.tile( pr[ :, 0 ] * w, 40 ), np.repeat( L, 8 ) ], 1 ), col, bone, smooth( X, F ), mir )
		if buckle is not None:
			i = int( buckle * 39 ); c, bb, tt, nn = P[ i ] + N[ i ] * ( th + .0012 ), b[ i ], t[ i ], N[ i ]; a = w * .5 + .004; hh = .010; q = np.array( [ ( a, hh ), ( -a, hh ), ( -a, -hh ), ( a, -hh ), ( a, hh ) ] ); path = c + q[ :, :1 ] * bb + q[ :, 1: ] * tt; path = np.concatenate( [ np.linspace( path[ j ], path[ j + 1 ], 7 )[ :-1 ] for j in range( 4 ) ] + [ path[ :1 ] ] ); X, uu, F_ = rope( path, .0021, 8 ); s.out( 'buckle', 'plate', X, F_, uu, BARE, bone, smooth( X, F_ ), mir ); X, uu, F_ = rope( np.linspace( c - tt * hh + nn * .001, c + tt * hh + nn * .0022, 6 ), .0014, 6 ); s.out( 'buckle', 'plate', X, F_, uu, BARE, bone, smooth( X, F_ ), mir )
	# ---- how a plate lies: round a limb ( strip of a tube ) or round a joint ( slice of an orange )
	def tube( s, J0, J1, fw, R, e=1 ):  # R( t, a ) -> radius; a in radians, 0 ahead, + away from the middle of the body
		J0, J1 = np.asarray( J0, float ), np.asarray( J1, float ); d = J1 - J0; L = np.linalg.norm( d ); d = d / L; z = norm( np.asarray( fw, float ) - d * ( np.asarray( fw, float ) @ d ) ); x = np.cross( d, z ); x = x if x[ 0 ] * e > 0 else -x
		return lambda t, a: J0 + d * ( t * L )[ :, None ] + ( z * np.cos( a )[ :, None ] + x * np.sin( a )[ :, None ] ) * R( t, a )[ :, None ]
	def slice( s, c, pole, ax, W0, R, p=( .92, .86 ), dome=None ):  # ( phi, psi ): phi turns round the pole axis from ax, psi leans to the poles
		pole, ax = norm( np.asarray( pole, float ) ), norm( np.asarray( ax, float ) ); up = np.cross( pole, ax ); up = up if up[ 1 ] > 0 else -up; return lambda ph, ps: np.asarray( c ) + pole * ( W0 * sg( np.sin( ps ), p[ 0 ] ) )[ :, None ] + ( ax * np.cos( ph )[ :, None ] + up * np.sin( ph )[ :, None ] ) * ( R( ph, ps ) * np.abs( np.cos( ps ) ) ** p[ 1 ] )[ :, None ]
	def done( s ):  # both sides
		for p in s.pend:
			s.parts.append( dict( p, bone=p[ 'bone' ].replace( '#', 'l' ) ) )
			if p[ 'mir' ]: s.parts.append( dict( p, name=p[ 'name' ] + 'R', P=p[ 'P' ] * ( -1, 1, 1 ), N=p[ 'N' ] * ( -1, 1, 1 ), F=p[ 'F' ][ :, ::-1 ], bone=p[ 'bone' ].replace( '#', 'r' ), W=p[ 'W' ] if isinstance( p[ 'W' ], tuple ) else None ) )
		s.pend = []; return s.parts
STEEL = ( .235, .240, .252 ); BARE = ( .56, .56, .55 )
rad = np.radians
def armour( m, low=False ):
	J, k = m.J, m.S; s = Suit( m ); s.lod = int( low ); cat = np.concatenate; hx = J[ 'lthigh' ][ 0 ]; hp, kn, an = J[ 'lthigh' ], J[ 'lshank' ], J[ 'lfoot' ]; sh, el, wr = J[ 'larm' ], J[ 'lfore' ], J[ 'lhand' ]; fz = np.array( ( 0, 0, 1. ) )
	el_ = lambda c, sn, a, b: np.sqrt( ( a * c ) ** 2 + ( b * sn ) ** 2 )
	def rtube( T_, F_, S_, B_, ridge=0., rw=.16 ):  # front, side, back radii along the limb
		f, sd, b = sp1( T_, np.array( F_ ) * k ), sp1( T_, np.array( S_ ) * k ), sp1( T_, np.array( B_ ) * k )
		return lambda t, a: el_( np.cos( a ), np.sin( a ), np.where( np.cos( a ) > 0, f( t ), b( t ) ), sd( t ) ) + ridge * k * np.exp( -np.abs( a ) / rw )
	pl = s.plate; lerp = lambda a, b, u: a + ( b - a ) * u
	# --- greave: two shells closed with hinges and straps, the shin bone's ridge in front
	Rg = rtube( ( 0, .10, .22, .34, .5, .68, .82, .90, .97 ), ( .066, .064, .062, .060, .057, .052, .049, .050, .058 ), ( .064, .066, .070, .070, .062, .052, .047, .048, .055 ), ( .064, .074, .084, .085, .072, .058, .051, .053, .062 ), .0050, .10 ); G = s.tube( kn, an, fz, Rg )
	gf_ = lambda u, v: G( lerp( .13 - .035 * np.cos( lerp( -98, 98, u ) * np.pi / 180 ), .955 - .075 * np.cos( lerp( -98, 98, u ) * np.pi / 180 ) ** 2, v ), rad( lerp( -98, 98, u ) ) ); g1 = pl( 'greave', gf_, 'lshank'.replace( 'l', '#', 1 ), 44, 40, ( 'fine', 'fine', 'roll', 'roll' ), groove=( ( ( 2, .021 ), .0006, .0010 ), ( ( 3, .021 ), .0006, .0010 ) ), flip=True )
	gb_ = lambda u, v: G( lerp( .15, .955, v ), rad( lerp( 94, 266, u ) ) ) * 1.; pl( 'greaveb', gb_, '#shank', 34, 34, ( 'fine', 'fine', 'roll', 'roll' ), flip=True, col=.94 )
	for u in ( .035, .965 ): s.rivets( g1, [ ( u, v ) for v in ( .10, .30, .50, .70, .90 ) ], '#shank', sgn=-1 )
	for t in ( .30, .66 ): a = rad( np.linspace( -118, -60, 9 ) ); P = G( np.full( 9, t ), a ); c = G( np.full( 9, t ), a ) - ( kn + ( an - kn ) * t ); s.strap( P + norm( c ) * .0012, norm( c ), .020, '#shank', buckle=.55 )
	# --- foot: strips over the instep, heel cup
	zf = lambda z: J[ 'lfoot' ][ 0 ] + .10 * ( z + .01 ) * .9; WF, HF = sp1( ( -.075, -.04, .0, .05, .10, .15, .19, .226 ), ( .034, .043, .046, .050, .055, .054, .048, .030 ) ), sp1( ( -.075, -.04, .0, .04, .08, .12, .16, .200, .222, .232 ), ( .11, .118, .120, .104, .082, .070, .066, .058, .043, .020 ) ); dz = an[ 2 ] + .012
	def arch( z, a, o=0. ): w = WF( z ) * k + o; h = HF( z ) * k + o - .020; return np.stack( [ zf( z ) + w * sg( np.sin( a ), .80 ), .020 + h * sg( np.cos( a ), .72 ) + .0025 * np.exp( -np.abs( a ) / .12 ), z * k + dz ], 1 )
	for i in range( 7 ):
		z0 = .010 + .0245 * i; last = i == 6; f = ( lambda z0, i: lambda u, v: arch( lerp( z0 - .006, z0 + ( .0300 if not i == 6 else .076 ), v ) + .010 * np.cos( rad( lerp( -86, 86, u ) ) ) ** 2 * ( i < 6 ), rad( lerp( -86, 86, u ) ), .0085 - .0012 * ( v if i < 6 else 0 ) - .0004 * i ) )( z0, i ); q = pl( f'sab{ i }', f, s.bone( f'#s{ i }', J[ 'ltoe' ], 'foot', 'toe', np.clip( ( i - 2.2 ) / 2.2, 0, 1 ) ), 26, 5 if not last else 12, ( 'fine', 'fine', 'fine', 'fine' if not last else 'roll' ), flip=True ); s.rivets( q, [ ( .07, .5 ), ( .93, .5 ) ], f'#s{ i }', r=.0026, sgn=-1 )
	heel = lambda u, v: np.stack( [ zf( np.full( len( u ), -.03 ) ) + ( .050 - .006 * v ) * k * sg( np.sin( rad( lerp( 78, 282, u ) ) ), .9 ), .022 + v * ( .098 + .012 * np.cos( rad( lerp( 78, 282, u ) ) ) ) * k, dz + ( -.012 + ( .072 - .018 * np.sin( v * 2.6 ) ) * np.cos( rad( lerp( 78, 282, u ) ) ) ) * k ], 1 ); pl( 'heel', heel, '#foot', 30, 12, ( 'fine', 'fine', 'fine', 'roll' ), flip=False )
	# --- knee: a dome with a fan at the side, a strip above and below
	s.bone( '#knee', kn, 'thigh', 'shank', .5 ); s.bone( '#kn0', kn, 'thigh', 'shank', .24 ); s.bone( '#kn1', kn, 'thigh', 'shank', .76 ); X = np.array( ( 1., 0, 0 ) )
	kc = kn + np.array( ( 0, -.004, -.004 ) ) * k; Rk = lambda ph, ps: ( .083 + .010 * np.exp( -( ph / .42 ) ** 2 ) + .0045 * np.exp( -np.abs( ps ) / .10 ) ) * k; O = s.slice( kc, X, fz, .074 * k, Rk, ( .92, .62 ) )
	kd = lambda u, v: O( rad( lerp( -46, 46, v ) * ( 1 - .30 * np.abs( lerp( -1, 1, u ) ) ** 3 ) ), rad( lerp( -80, 84, u ) ) ); q = pl( 'knee', kd, '#knee', 40, 24, ( 'fine', 'fine', 'roll', 'roll' ), groove=( ( ( 2, .018 ), .0006, .001 ), ( ( 3, .018 ), .0006, .001 ) ), flip=False ); s.rivets( q, [ ( .06, .30 ), ( .06, .70 ), ( .30, .06 ), ( .70, .06 ), ( .30, .94 ), ( .70, .94 ) ], '#knee' )
	for i, ( a0, a1, b, o ) in enumerate( ( ( 24, 72, '#kn0', -.0030 ), ( -72, -24, '#kn1', -.0030 ), ( 50, 92, '#kn0', -.0062 ), ( -86, -50, '#kn1', -.0062 ) ) ): O2 = s.slice( kc, X, fz, ( .072 + o ) * k, lambda ph, ps, o=o: ( .083 + o + .0040 * np.exp( -np.abs( ps ) / .10 ) ) * k, ( .92, .62 ) ); q = pl( f'kl{ i }', lambda u, v, a0=a0, a1=a1, O2=O2: O2( rad( lerp( a0, a1, v ) ), rad( lerp( -74, 78, u ) ) ), b, 34, 9, ( 'fine', 'fine', 'fine', 'fine' ) ); s.rivets( q, [ ( .05, .5 ), ( .95, .5 ) ], b, r=.0028 )
	def fan( c, n, up, r, tilt, w=.62 ):  # a side wing: heart shaped, creased, its edge turned
		n, up = norm( np.asarray( n, float ) ), norm( np.asarray( up, float ) ); sd = np.cross( up, n ); return lambda u, v: ( lambda a, q: np.asarray( c ) + ( sd * ( np.sin( a ) * q * r * ( 1 + .16 * np.cos( a * 2 ) ) )[ :, None ] + up * ( np.cos( a ) * q * r * w * 1.45 )[ :, None ] + n * ( .012 - tilt * ( q * np.sin( a ) ) ** 2 * .030 + .0045 * np.exp( -np.abs( np.cos( a ) ) * q / .10 ) - .006 * q ** 3 )[ :, None ] ) )( rad( lerp( 0, 360, u ) ), .06 + .94 * v )
	q = pl( 'kfan', fan( kc + np.array( ( .074, .002, -.012 ) ) * k, ( 1, 0, .10 ), ( 0, 1, 0 ), .058 * k, 1. ), '#knee', 44, 10, ( 'none', 'none', 'none', 'roll' ), closed=True, flip=True ); s.rivets( q, [ ( .02, .10 ) ], '#knee', r=.0075, h=.45, sgn=-1 )
	# --- thigh
	Rt = rtube( ( .15, .30, .45, .62, .78, .92 ), ( .108, .106, .101, .094, .086, .083 ), ( .104, .102, .098, .090, .081, .076 ), ( .108, .105, .099, .090, .080, .076 ), .0040, .10 ); H = s.tube( hp, kn, fz, Rt ); top = lambda a: .335 - .115 * np.sin( rad( np.clip( a, -60, 120 ) ) )
	th_ = lambda u, v: H( lerp( top( lerp( -80, 128, u ) ), np.full( len( u ), .885 ), v ), rad( lerp( -80, 128, u ) ) ); q = pl( 'cuisse', th_, '#thigh', 44, 34, ( 'fine', 'fine', 'roll', 'fine' ), groove=( ( ( 2, .022 ), .0007, .0011 ), ( ( 2, .030 ), .0005, .0008 ) ), flip=True ); s.rivets( q, [ ( .03, v ) for v in ( .15, .5, .85 ) ] + [ ( .97, v ) for v in ( .15, .4, .65, .9 ) ], '#thigh', sgn=-1 )
	for t in ( .47, .73 ): a = rad( np.linspace( 120, 288, 15 ) ); P = H( np.full( 15, t ), a ); c = P - ( hp + ( kn - hp ) * t ); s.strap( P - norm( c ) * .006, norm( c ), .026, '#thigh', buckle=.22 )
	# --- breast and back: globose, ridged, narrow waist, turned edges at neck and arms
	yw = hp[ 1 ] + .165 * k; yn = J[ 'neck' ][ 1 ] - .040 * k; zc = -.012 * k; ys = np.array( ( -.05, 0, .08, .16, .24, .31, .37, .42 ) ) * k + yw
	Wb, Db, Bb = sp1( ys, np.array( ( .176, .164, .172, .188, .199, .196, .176, .140 ) ) * k ), sp1( ys, np.array( ( .148, .136, .154, .170, .172, .156, .124, .086 ) ) * k ), sp1( ys, np.array( ( .140, .126, .136, .152, .160, .156, .136, .100 ) ) * k )
	def torso( y, a, o=0., ridge=.0085 ): c, sn = np.cos( a ), np.sin( a ); return np.stack( [ ( Wb( y ) + o ) * sg( sn, .92 ), y, zc + np.where( c > 0, ( Db( y ) + o ) * sg( c, .86 ), ( Bb( y ) + o ) * sg( c, .80 ) ) + np.where( c > 0, ridge * np.exp( -np.abs( a ) / .075 ), .0 ) * k ], 1 )
	ta = sp1( ( 0, 14, 26, 36, 46, 58, 72, 92 ), np.array( ( .300, .306, .326, .342, .330, .285, .236, .208 ) ) * k + yw ); lo = lambda a: yw - .012 * k - .034 * k * np.exp( -( a / 34. ) ** 2 )
	bf = lambda u, v: torso( lerp( lo( np.abs( lerp( -93, 93, u ) ) ), ta( np.abs( lerp( -93, 93, u ) ) ), v ), rad( lerp( -93, 93, u ) ), .004 + .010 * k * np.exp( -v / .035 ) ); q = pl( 'breast', bf, 'chest', 80, 50, ( 'fine', 'fine', 'roll', 'roll' ), groove=( ( ( 3, .024 ), .0009, .0012 ), ( ( 3, .031 ), .0006, .0009 ), ( ( 2, .022 ), .0007, .0010 ) ), mir=False ); s.rivets( q, [ ( u, v ) for u in ( .025, .975 ) for v in ( .15, .4, .65, .9 ) ], 'chest', mir=False )
	tb = sp1( ( 88, 105, 122, 136, 148, 160, 180 ), np.array( ( .208, .240, .310, .352, .358, .354, .352 ) ) * k + yw ); bk = lambda u, v: ( lambda a: torso( lerp( np.full( len( u ), yw - .018 * k ), tb( 180 - np.abs( 180 - a ) ), v ), rad( a ), .0 + .010 * k * np.exp( -v / .035 ) - .006 * k * np.exp( -( ( a - 180 ) / 9 ) ** 2 ) ) )( lerp( 88, 272, u ) ); pl( 'back', bk, 'chest', 70, 44, ( 'fine', 'fine', 'roll', 'roll' ), groove=( ( ( 3, .024 ), .0009, .0012 ), ), mir=False, col=.95 )
	for y in ( .045, .165 ): a = rad( np.linspace( 72, 106, 7 ) ); P = torso( np.full( 7, yw + y * k ), a, .0062 ); c = ( P - np.array( ( 0, 0, zc ) ) ) * ( 1, 0, 1 ); s.strap( P, norm( c ), .026, 'chest', buckle=.45 )
	for x in ( .108, ): a = np.linspace( 0, 1, 9 ); P = np.stack( [ np.full( 9, x * k ) + .010 * k * np.sin( a * np.pi ), yn + ( .012 + .062 * np.sin( a * np.pi ) ) * k, lerp( .100, -.128, a ) * k ], 1 ); s.strap( P, np.stack( [ np.zeros( 9 ), np.sin( a * np.pi ) + .35, np.cos( a * np.pi ) ], 1 ), .036, 'chest', th=.004, buckle=.22 )
	# --- skirt of hoops, plates over the thighs
	for i in range( 4 ):
		y1 = yw - ( .010 + .034 * i ) * k; y0 = y1 - .046 * k; s.bone( f'fauld{ i }', ( 0, yw - .04 * k * i, zc ), 'chest', 'pelvis', ( i + 1 ) / 4. ); f = ( lambda y0, y1, i: lambda u, v: ( lambda a, y: np.stack( [ ( .158 + ( yw - y ) / k * .200 + .0045 + .0010 * i ) * k * sg( np.sin( a ), .94 ), y - .010 * k * np.cos( a ) ** 2 * ( np.cos( a ) > 0 ), zc + ( ( .130 + ( yw - y ) / k * .21 + .0045 ) * sg( np.cos( a ), .90 ) + .006 * np.exp( -np.abs( np.where( np.cos( a ) > 0, np.sin( a ), 9 ) ) / .08 ) ) * k ], 1 ) )( rad( lerp( -180, 180, u ) ), lerp( y0, y1, v ) ) )( y0, y1, i ); q = pl( f'hoop{ i }', f, f'fauld{ i }', 92, 6, ( 'none', 'none', 'fine' if i < 3 else 'roll', 'fine' ), closed=True, mir=False ); s.rivets( q, [ ( u, .55 ) for u in ( .10, .25, .37, .63, .75, .90 ) ], f'fauld{ i }', mir=False )
	for i in range( 2 ):  # two more behind, over the seat
		y1 = yw - ( .010 + .034 * ( 4 + i ) + .012 * i ) * k; y0 = y1 - .056 * k; f = ( lambda y0, y1, i: lambda u, v: ( lambda a, y: np.stack( [ ( .158 + ( yw - y ) / k * .200 + .0085 + .0010 * i ) * k * sg( np.sin( a ), .94 ), y - .026 * k * np.sin( np.clip( ( u - .5 ) * 2, -1, 1 ) * np.pi / 2 ) ** 2 * -1 * ( i + 1 ) * .6, zc + ( .130 + ( yw - y ) / k * .21 + .0085 ) * sg( np.cos( a ), .90 ) * k ], 1 ) )( rad( lerp( 102, 258, u ) ), lerp( y0, y1, v ) ) )( y0, y1, i ); q = pl( f'culet{ i }', f, 'pelvis', 54, 7, ( 'fine', 'fine', 'roll' if i else 'fine', 'fine' ), mir=False ); s.rivets( q, [ ( u, .55 ) for u in ( .06, .3, .7, .94 ) ], 'pelvis', mir=False )
	s.bone( '#tas', hp + np.array( ( .02, .09, .0 ) ), 'pelvis', 'thigh', .92, 'lift' ); y1 = yw - .118 * k
	for i in range( 4 ):
		f = ( lambda i: lambda u, v: ( lambda a, y: np.stack( [ ( .184 + .0040 - .0011 * i + .020 * ( y1 - y ) / ( .2 * k ) ) * k * sg( np.sin( rad( a ) ), .94 ) + .004, y, zc + ( .160 + .010 - .0011 * i + .034 * ( y1 - y ) / ( .2 * k ) ) * k * sg( np.cos( rad( a ) ), .90 ) + .004 * np.exp( -np.abs( a - 38 ) / 4. ) ], 1 ) )( 38 + lerp( -29, 40, u ) * ( 1 - ( .10 * v ** 2 if i < 3 else .10 + .42 * v ** 3 ) ), y1 - ( .046 * i - .010 + ( .058 if i < 3 else .090 ) * v ) * k ) )( i ); q = pl( f'tasset{ i }', f, '#tas', 26, 7 if i < 3 else 14, ( 'fine', 'fine', 'fine', 'fine' if i < 3 else 'roll' ), flip=True ); s.rivets( q, [ ( .10, .45 ), ( .90, .45 ), ( .5, .25 ) ], '#tas', sgn=-1 )
	for dx in ( .070, .150 ): P = np.array( [ ( dx, .150, 0 ), ( dx, .115, .012 ), ( dx + .004, .070, .016 ) ] ) * k; P[ :, 1 ] += yw - .215 * k; P[ :, 2 ] = zc + np.sqrt( np.clip( 1 - ( P[ :, 0 ] / ( .205 * k ) ) ** 2, .05, 1 ) ) * ( .176 + np.array( ( 0, .006, .012 ) ) ) * k; s.strap( P, [ ( dx * 4, 0, 1 ) ] * 3, .022, '#tas', buckle=.45 )
	# --- collar
	nk = J[ 'neck' ]; hd = J[ 'head' ]; yg = np.array( ( -.062, -.030, .0, .030, .062, .100 ) ) * k + nk[ 1 ]; Wg, Fg, Bg = sp1( yg, np.array( ( .142, .124, .098, .086, .083, .088 ) ) * k ), sp1( yg, np.array( ( .098, .098, .092, .090, .092, .100 ) ) * k ), sp1( yg, np.array( ( .106, .100, .088, .078, .072, .070 ) ) * k )
	for i, ( y0, y1_, b ) in enumerate( ( ( -.062, .008, 0. ), ( -.004, .036, .22 ), ( .024, .062, .45 ), ( .050, .094, .70 ) ) ):
		s.bone( f'neck{ i }', nk + ( 0, .02 * i, 0 ), 'chest', 'head', b ); f = ( lambda y0, y1_, i: lambda u, v: ( lambda a, y: np.stack( [ ( Wg( y ) + .0018 * ( 3 - i ) ) * np.sin( a ), y - .020 * k * np.cos( a ) * ( 1 - v if i == 0 else 1 ) * ( 1 if i else 1 ), nk[ 2 ] + .012 * k + np.where( np.cos( a ) > 0, Fg( y ) + .0018 * ( 3 - i ), Bg( y ) + .0018 * ( 3 - i ) ) * np.cos( a ) + .004 * k * np.exp( -np.abs( np.where( np.cos( a ) > 0, np.sin( a ), 9 ) ) / .09 ) ], 1 ) )( rad( lerp( -180, 180, u ) ), nk[ 1 ] + lerp( y0, y1_, v ) * k ) )( y0, y1_, i ); q = pl( f'gorget{ i }', f, f'neck{ i }', 76, 8 if i else 13, ( 'none', 'none', 'roll' if i == 0 else 'fine', 'roll' if i == 3 else 'fine' ), closed=True, mir=False ); s.rivets( q, [ ( u, .45 ) for u in ( .20, .34, .66, .80 ) ], f'neck{ i }', mir=False )
	# --- shoulder: slices of one orange round the front-to-back axis, so they slide when the arm moves
	Sx = np.array( ( 1., 0, 0 ) ); sc = sh + np.array( ( -.006, -.010, -.002 ) ) * k; Z = np.array( ( 0, 0, 1. ) )
	for i in range( 7 ):
		o = .0135 - .0021 * i; pa, pb = ( 64, 132 ) if i == 0 else ( 76 - 19 * i, 76 - 19 * i + 30 ); b = np.clip( .16 + .14 * i, 0, 1 ); s.bone( f'#p{ i }', sh, 'chest', 'arm', b ); Rs = lambda ph, ps, o=o: ( sp1( ( -.9, 0, .7, 1.2, 1.6, 2.4 ), ( .083, .087, .088, .085, .082, .076 ) )( ph ) + o + .0022 * np.exp( -np.abs( ps ) / .09 ) ) * k; O = s.slice( sc, Z, Sx, ( .112 + o ) * k, Rs, ( .95, .62 ) ); w = 80 if i == 0 else 71 - 1.5 * i; q = pl( f'pauldron{ i }', ( lambda O, pa, pb, w, i: lambda u, v: O( rad( lerp( pa, pb, v ) + ( 0 if i else -10 * np.abs( lerp( -1, 1, u ) ) ** 2 ) ), rad( lerp( -w, w, u ) ) ) )( O, pa, pb, w, i ), f'#p{ i }', 46, 8 if i else 22, ( 'fine', 'fine', 'roll' if i == 6 else 'fine', 'roll' if i == 0 else 'fine' ), groove=( ( ( 3, .022 ), .0008, .0011 ), ) if i == 0 else (), flip=False ); s.rivets( q, [ ( .05, .5 ), ( .95, .5 ), ( .5, .82 ) ] if i else [ ( .08, .3 ), ( .92, .3 ), ( .30, .88 ), ( .5, .88 ), ( .70, .88 ) ], f'#p{ i }' )
	bs = sh + np.array( ( .016, -.062, .098 ) ) * k; bn = norm( np.array( ( .30, .10, 1. ) ) ); s.bone( '#bes', sh, 'chest', 'arm', .18 ); bu = np.cross( np.cross( bn, ( 0, 1., 0 ) ), bn ); bx = np.cross( bu, bn ); q = pl( 'besagew', lambda u, v: ( lambda a, q: bs + ( bx * ( np.sin( a ) * q )[ :, None ] + bu * ( np.cos( a ) * q )[ :, None ] ) * .047 * k + bn * ( .012 * ( 1 - q ** 2 ) + .006 * np.exp( -( q / .16 ) ** 2 ) + .0016 * np.cos( a * 12 ) * bump( q, .55, .22 ) )[ :, None ] )( rad( lerp( 0, 360, u ) ), .04 + .96 * v ), '#bes', 73, 14, ( 'none', 'none', 'none', 'roll' ), closed=True, flip=True ); s.rivets( q, [ ( .02, .02 ) ], '#bes', r=.006, h=.5, sgn=-1 ); s.strap( np.array( [ bs + bu * .046 * k + bn * .004, bs + bu * .070 * k, bs + bu * .096 * k - bn * .016 ] ), [ bn ] * 3, .016, '#bes' )
	# --- upper arm, elbow, forearm: closed tubes
	Ru = rtube( ( .2, .45, .7, .95 ), ( .062, .062, .058, .054 ), ( .062, .062, .058, .054 ), ( .062, .062, .058, .054 ), .002 ); A = s.tube( sh, el, fz, Ru ); q = pl( 'rere', lambda u, v: A( lerp( .33, .845, v ), rad( lerp( -180, 180, u ) ) ), '#arm', 48, 16, ( 'none', 'none', 'fine', 'fine' ), closed=True, flip=True ); s.rivets( q, [ ( .25, .12 ), ( .75, .12 ), ( .25, .9 ), ( .75, .9 ) ], '#arm', sgn=-1 )
	s.bone( '#elb', el, 'arm', 'fore', .5 ); s.bone( '#el0', el, 'arm', 'fore', .24 ); s.bone( '#el1', el, 'arm', 'fore', .76 ); d = norm( wr - el ); lat = np.cross( d, fz ); lat = lat if lat[ 0 ] > 0 else -lat; Re = lambda ph, ps: ( .064 + .013 * np.exp( -( ph / .40 ) ** 2 ) * np.cos( ps ) ** 2 + .0035 * np.exp( -np.abs( ps ) / .10 ) ) * k; O = s.slice( el, lat, -fz, .060 * k, Re, ( .92, .66 ) )
	q = pl( 'couter', lambda u, v: O( rad( lerp( -50, 50, v ) * ( 1 - .25 * np.abs( lerp( -1, 1, u ) ) ** 3 ) ), rad( lerp( -82, 82, u ) ) ), '#elb', 38, 24, ( 'fine', 'fine', 'roll', 'roll' ), groove=( ( ( 2, .016 ), .0006, .001 ), ( ( 3, .016 ), .0006, .001 ) ) ); s.rivets( q, [ ( .07, .3 ), ( .07, .7 ), ( .93, .3 ), ( .93, .7 ) ], '#elb' )
	up = 1.
	for i, ( a0, a1, b, o ) in enumerate( ( ( 28, 76, '#el0' if up > 0 else '#el1', -.0028 ), ( -76, -28, '#el1' if up > 0 else '#el0', -.0028 ) ) ): O2 = s.slice( el, lat, -fz, ( .058 + o ) * k, lambda ph, ps, o=o: ( .063 + o + .003 * np.exp( -np.abs( ps ) / .10 ) ) * k, ( .92, .66 ) ); q = pl( f'cl{ i }', lambda u, v, a0=a0, a1=a1, O2=O2: O2( rad( lerp( a0, a1, v ) ), rad( lerp( -80, 80, u ) ) ), b, 32, 9, ( 'fine', ) * 4 ); s.rivets( q, [ ( .05, .5 ), ( .95, .5 ) ], b, r=.0028 )
	q = pl( 'cfan', fan( el + lat * .056 * k + fz * .010 * k, lat, -d, .050 * k, 1., .60 ), '#elb', 44, 10, ( 'none', 'none', 'none', 'roll' ), closed=True, flip=True ); s.rivets( q, [ ( .02, .10 ) ], '#elb', r=.0065, h=.45, sgn=-1 )
	Rv = rtube( ( .1, .28, .5, .75, .95 ), ( .055, .056, .051, .043, .039 ), ( .055, .056, .051, .043, .039 ), ( .055, .057, .052, .043, .039 ), .002 ); V_ = s.tube( el, wr, fz, Rv ); q = pl( 'vambrace', lambda u, v: V_( lerp( .135, .92, v ), rad( lerp( -180, 180, u ) ) ), '#fore', 48, 26, ( 'none', 'none', 'roll', 'fine' ), closed=True, flip=True, groove=( ( ( 2, .020 ), .0006, .001 ), ) )
	return s
def gauntlet( s, m, pose='run', fine=False ):  # glove, cuff like a bell, strips over the back of the hand, scales on the fingers
	J, k = m.J, m.S; P, N, F, c = hand( pose, 'm', 1.6, .06 ); q, f = simple( P, F, 500 if s.lod else 5200 ); j = closest( P, q ); q, n = P[ j ], N[ j ]; a = rad( APOSE ); d0 = np.array( ( np.sin( a ), -np.cos( a ), 0 ) ); p0 = np.array( ( -np.cos( a ), -np.sin( a ), 0 ) ); B3 = np.stack( [ p0, d0, ( 0, 0, 1. ) ], 0 ); to = lambda Q: ( Q * k / 1000 ) @ B3 + J[ 'lhand' ]; lerp = lambda a, b, u: a + ( b - a ) * u; pl = s.plate; X = to( q ); nn = n @ B3; t = X[ f ]; ff = f[ :, ::-1 ] if ( np.cross( t[ :, 1 ] - t[ :, 0 ], t[ :, 2 ] - t[ :, 0 ] ) * nn[ f[ :, 0 ] ] ).sum() < 0 else f; s.out( 'glove', 'leather', X, ff, q[ :, 1:3 ] / 1000, ( .022, .020, .019 ), '#hand', nn, True, W=( 'fingers', c, q ) if fine else None )
	s.bone( '#wrist', J[ 'lhand' ], 'fore', 'hand', .5 ); d = norm( J[ 'lhand' ] - J[ 'lfore' ] ); L = np.linalg.norm( J[ 'lhand' ] - J[ 'lfore' ] ); Rc = sp1( ( .52, .60, .72, .84, .95, 1.06 ), np.array( ( .0625, .059, .054, .049, .046, .047 ) ) * k ); T_ = s.tube( J[ 'lfore' ], J[ 'lhand' ], ( 0, 0, 1. ), lambda t, a: Rc( t ) * ( 1 - .10 * np.cos( a + .0 ) ** 2 * 0 ) + .0022 * k * ( np.exp( -np.abs( a - 1.57 ) / .10 ) ) ); q_ = pl( 'cuff', lambda u, v: T_( lerp( .535 + .035 * np.cos( rad( lerp( -180, 180, u ) - 90 ) ) * -1, 1.045, v ), rad( lerp( -180, 180, u ) ) ), '#wrist', 60, 22, ( 'none', 'none', 'roll', 'fine' ), closed=True, flip=True, groove=( ( ( 2, .020 ), .0008, .0011 ), ( ( 2, .027 ), .0005, .0008 ) ) ); s.rivets( q_, [ ( x, .90 ) for x in ( .60, .70, .80, .90 ) ], '#wrist', sgn=-1, r=.0026 )
	back_ = lambda y, z, o: to( np.stack( [ -( 21.5 + o - 9.5 * ( z / 42 ) ** 2 - 4 * np.clip( ( y - 40 ) / 50, 0, 1 ) + 1.2 * np.exp( -np.abs( z ) / 4 ) ), y, z ], 1 ) )
	for i in range( 5 ): y0 = -10 + 18.5 * i; q_ = pl( f'back{ i }', ( lambda y0, i: lambda u, v: back_( y0 + 25. * v + ( 5 * np.cos( ( u - .5 ) * 3 ) if i < 5 else 0 ), lerp( -39 + i * .8, 39 - i * .4, u ), 5.2 - .75 * i - 1.6 * ( 1 - v ) + 1.2 * np.exp( -np.abs( v - .9 ) / .1 ) ) )( y0, i ), '#hand', 24, 8, ( 'fine', ) * 4, flip=True, es=.4 ); s.rivets( q_, [ ( .07, .5 ), ( .93, .5 ) ], '#hand', r=.0022, sgn=-1 )
	co = [ np.array( x[ 4:12 ], float ) for x in c.q if x[ 0 ] == 1 ]; fg = co[ 6:18 ]; th = co[ 18:21 ]
	for i in range( 5 ):
		seg = fg[ i * 3:i * 3 + 3 ] if i < 4 else th; d0_ = [ norm( x[ 3:6 ] - x[ :3 ] ) for x in seg ]; sd = np.cross( d0_[ 0 ], d0_[ 2 ] ); sd = norm( sd ) if np.linalg.norm( sd ) > .05 else np.array( ( 0, 0, 1. ) )
		for j, x in enumerate( seg ):
			a_, b_, r0, r1 = x[ :3 ], x[ 3:6 ], x[ 6 ], x[ 7 ]; dd = d0_[ j ]; up = norm( np.cross( dd, sd ) ); ref = np.array( ( -1., 0, 0 ) ) if i < 4 else norm( np.array( ( -.5, 0, .85 ) ) )
			if j == 0: sgn_ = np.sign( up @ ( ref - 0 * dd ) ) or 1.
			up = up * sgn_; si = np.cross( up, dd ); ln = np.linalg.norm( b_ - a_ ); fn_ = lambda u, v, a_=a_, dd=dd, up=up, si=si, ln=ln, r0=r0, r1=r1, j=j: ( lambda an, t: to( a_ + dd * ( t * ln )[ :, None ] + ( up * np.cos( an )[ :, None ] + si * np.sin( an )[ :, None ] ) * ( ( r0 + ( r1 - r0 ) * t ) * 1.06 + 1.5 - .30 * j + .9 * np.exp( -( t / .22 ) ** 2 ) + .7 * np.exp( -np.abs( an ) / .14 ) )[ :, None ] ) )( rad( lerp( -88, 88, u ) ), lerp( -.10, .93 if j < 2 else .80, v ) ); e_ = 1e-3; h_ = np.full( 1, .5 ); n_ = np.cross( fn_( h_ + e_, h_ ) - fn_( h_, h_ ), fn_( h_, h_ + e_ ) - fn_( h_, h_ ) )[ 0 ]; pl( f'scale{ i }{ j }', fn_, f'#f{ i }{ j }' if fine else '#hand', 13, 7, ( 'fine', 'fine', 'fine', 'fine' ), th=.0010, flip=bool( n_ @ ( up @ B3 ) < 0 ), dent=.3, es=.3 )
def boots( s, m ):
	k = m.S
	for nm, P, uv, F in shoe( 'boot', 'm', k ):
		if nm == 'lace': continue
		s.out( 'boot' + nm, 'rubber' if nm == 'sole' else 'leather', P * ( .95, .95, .955 ) + ( m.J[ 'lfoot' ][ 0 ], 0, m.J[ 'lfoot' ][ 2 ] ), F, uv, ( .02, .02, .02 ) if nm == 'sole' else ( .028, .024, .022 ), '#foot', smooth( P, F ), True, W='toe' )
def helmet( s, m ):  # every plate turns round the two pivots over the ears, as on a close helmet
	J, k = m.J, m.S; pl = s.plate; lerp = lambda a, b, u: a + ( b - a ) * u; c = np.array( ( 0, .872 * m.H + SOLE + .022 * k, .004 * k ) ); X, Z = np.array( ( 1., 0, 0 ) ), np.array( ( 0, 0, 1. ) ); b = 'head'
	R0 = sp1( rad( ( -115, -95, -70, -50, -30, -12, 0, 12, 28, 50, 72, 95, 125, 155, 180, 205, 228, 245 ) ), np.array( ( .108, .118, .138, .152, .159, .162, .160, .153, .147, .146, .148, .150, .147, .138, .131, .128, .131, .140 ) ) * k )
	def shell( o=0., comb=0., prow=0. ): return s.slice( c, X, Z, ( .1015 + o * .8 ) * k, lambda ph, ps: R0( ph ) + o * k + ( comb * np.exp( -np.abs( ps ) / .035 ) * np.exp( -( ( ph - 1.95 ) / 1.25 ) ** 4 ) + prow * np.exp( -np.abs( ps ) / .16 ) ) * k, ( .90, .72 ) )
	P2 = lambda f, a, b_, w0, w1: ( lambda u, v: f( rad( lerp( a( lerp( w0, w1, u ) ), b_( lerp( w0, w1, u ) ), v ) ), rad( lerp( w0, w1, u ) ) ) ); K = lambda x: ( lambda p: np.full( len( p ), float( x ) ) )
	# skull with a low comb; the brow edge; the back of the neck
	sk = P2( shell( 0., .0115 ), K( 18 ), K( 222 ), -82, 82 ); q = pl( 'skull', sk, b, 74, 84, ( 'fine', 'fine', 'fine', 'fine' ), mir=False, groove=( ( ( 2, .020 ), .0006, .001 ), ) ); s.rivets( q, [ ( u, .965 ) for u in ( .18, .34, .5, .66, .82 ) ], b, mir=False )
	# visor: brow part and face part, the slit between them closes towards the ears
	slit = lambda p: np.exp( -( np.abs( p ) / 57. ) ** 14 ); eye = 3.6
	v1 = P2( shell( .0040, 0., .010 ), lambda p: eye + 2.45 * slit( p ) - .3 * ( 1 - slit( p ) ), lambda p: 27. - 5 * ( np.abs( p ) / 85 ) ** 2, -80, 80 ); q = pl( 'brow', v1, b, 74, 14, ( 'fine', 'fine', 'roll', 'fine' ), mir=False )
	v2 = P2( shell( .0040, 0., .010 ), lambda p: -47. + 9 * ( np.abs( p ) / 85 ) ** 2, lambda p: eye - 2.45 * slit( p ) + .3 * ( 1 - slit( p ) ), -80, 80 ); q = pl( 'visor', v2, b, 74, 34, ( 'fine', 'fine', 'roll', 'roll' ), mir=False, groove=( ( ( 3, .017 ), .0007, .001 ), ) )
	bore = [ ( .5 + e * ( .115 + .040 * i ), .30 + .13 * r + .010 * i ) for e in ( 1, -1 ) for r in range( 3 ) for i in range( 5 - r % 2 ) ]; vent( s, q, bore, b, .0032 )
	bv = P2( shell( .0 ), K( -108 ), K( -30 ), -82, 82 ); q = pl( 'bevor', bv, b, 70, 36, ( 'fine', 'fine', 'roll', 'fine' ), mir=False ); s.rivets( q, [ ( u, .06 ) for u in ( .14, .26, .38, .62, .74, .86 ) ], b, mir=False )
	for i in range( 2 ): s.bone( f'nape{ i }', ( 0, J[ 'head' ][ 1 ], J[ 'head' ][ 2 ] ), 'head', 'chest', .20 + .22 * i ); f = P2( shell( -.0055 - .0030 * i ), K( 216 + 13 * i ), K( 236 + 15 * i ), -76, 76 ); q = pl( f'nape{ i }', f, f'nape{ i }', 56, 8, ( 'fine', 'fine', 'fine', 'roll' if i else 'fine' ), mir=False )
	# pivots, the dark glass and its light, a slim camera over the right brow
	for e in ( 1, -1 ):
		for r, x, h, n in ( ( .0270, .1000, .0060, 44 ), ( .0140, .1060, .0042, 30 ) ): lathe( s, c + X * e * x * k, X * e, r, h, b, n )
	gl = shell( -.0105, 0., .010 ); g_ = P2( gl, K( eye - 7 ), K( eye + 7 ), -66, 66 ); q = pl( 'glass', g_, b, 60, 6, ( 'none', ) * 4, mir=False, mat='visorglass', dent=0. ); li = P2( shell( -.0098, 0., .010 ), K( eye - .28 ), K( eye + .28 ), -46, 46 ); pl( 'line', li, b, 60, 3, ( 'none', ) * 4, mir=False, mat='visorline', dent=0. )
	return c
def vent( s, f, uvs, bone, r ):  # holes for breath: a dark cup with a bright edge
	if s.lod: return
	uvs = np.array( uvs ); e = 1e-3; P = f( uvs[ :, 0 ], uvs[ :, 1 ] ); a, b = norm( f( uvs[ :, 0 ] + e, uvs[ :, 1 ] ) - P ), norm( f( uvs[ :, 0 ], uvs[ :, 1 ] + e ) - P ); n = norm( np.cross( a, b ) ); b = np.cross( n, a ); t = np.linspace( 0, 2 * np.pi, 13 )[ :-1 ]; ring = np.cos( t )[ None, :, None ] * a[ :, None ] + np.sin( t )[ None, :, None ] * b[ :, None ]; i = np.arange( 12 ); j = ( i + 1 ) % 12
	for x, y, x2, y2, col in ( ( 1.22, .0002, .98, .0006, BARE ), ( .98, .0006, .90, -.0010, BARE ), ( .92, .00045, 0., .00045, ( .004, .004, .004 ) ) ): X = np.concatenate( [ P[ :, None ] + ring * r * x + n[ :, None ] * y, P[ :, None ] + ring * r * x2 + n[ :, None ] * y2 ], 1 ); F = np.concatenate( [ np.stack( [ i, j, j + 12 ], 1 ), np.stack( [ i, j + 12, i + 12 ], 1 ) ] ); K = len( P ); s.out( 'vent', 'plate' if x > 1 else 'plastic', X.reshape( -1, 3 ), ( F[ None ] + np.arange( K )[ :, None, None ] * 24 ).reshape( -1, 3 ), np.tile( np.concatenate( [ np.stack( [ np.cos( t ), np.sin( t ) ], 1 ) * r ] * 2 ), ( K, 1 ) ), col, bone, np.repeat( n, 24, 0 ), False )
def lathe( s, c, ax, r, h, bone, n=36, mat='plate', col=None, mir=False ):  # a turned disc with a rounded edge
	n = 9 if s.lod else n; ax = norm( ax ); a = norm( np.cross( ax, ( 0, .3, 1. ) ) ); b = np.cross( ax, a ); pr = np.array( ( ( r, -.004 ), ( r, h * .55 ), ( r * .96, h * .85 ), ( r * .88, h ), ( r * .70, h ), ( r * .66, h * .86 ), ( r * .60, h * .86 ), ( r * .56, h ), ( .0001, h * 1.08 ) ) ); t = np.linspace( 0, 2 * np.pi, n + 1 ); X = ( c + ( ( np.cos( t )[ :, None ] * a + np.sin( t )[ :, None ] * b )[ None ] * pr[ :, :1, None ] ) + ax * pr[ :, 1:, None ] ).reshape( -1, 3 ); g = np.arange( len( pr ) * ( n + 1 ) ).reshape( len( pr ), n + 1 ); A, B, C_, D = ( x.ravel() for x in ( g[ :-1, :-1 ], g[ :-1, 1: ], g[ 1:, :-1 ], g[ 1:, 1: ] ) ); F = np.concatenate( [ np.stack( [ A, B, D ], 1 ), np.stack( [ A, D, C_ ], 1 ) ] ); N = smooth( X, F ); F, N = ( F, N ) if ( N[ g[ 3 ] ] @ ax ).mean() > 0 else ( F[ :, ::-1 ], -N ); s.out( 'disc', mat, X, F, np.stack( [ np.tile( t * r, len( pr ) ), np.repeat( np.arange( len( pr ) ) * .003, n + 1 ) ], 1 ), np.asarray( BARE if col is None else col ) * .8, bone, N, mir )
def under( m, tri_=9000 ):  # the suit below, one soft skin over the volumes, carried by the bones near it
	c = Clay(); c.k = .025; sl = dict( belly=.86, waist=.88, chest=.95, pelvis=.96, lshank=.93, rshank=.93, lthigh=.97, rthigh=.97 ); [ c.cone( a, b, r0 * sl.get( n, 1. ) + .003, r1 * sl.get( n, 1. ) + .003 ) for n, a, b, r0, r1 in m.cones if n not in ( 'head', 'lhand', 'rhand', 'lfoot', 'rfoot', 'ltoe', 'rtoe' ) ]; w = .75 * m.H; P, N, F = c.mesh( ( -w, .05, -.35 ), ( w, m.H, .35 ), .011 ); q, f = simple( P, F, tri_ ); j = closest( P, q ); q, n = P[ j ], N[ j ]; W = np.zeros( ( len( q ), len( m.names ) ) )
	for nm, a, b, r0, r1 in m.cones: ba = b - a; t = np.clip( ( q - a ) @ ba / max( ba @ ba, 1e-9 ), 0, 1 ); d = np.maximum( np.linalg.norm( q - a - t[ :, None ] * ba, axis=1 ) - ( r0 + ( r1 - r0 ) * t ), .003 ); W[ :, m.names.index( nm ) ] = np.maximum( W[ :, m.names.index( nm ) ], d ** -2.5 )
	W /= W.sum( 1, keepdims=True ); e = np.unique( np.sort( np.concatenate( [ f[ :, :2 ], f[ :, 1: ], f[ :, [ 2, 0 ] ] ] ), 1 ), axis=0 ); dg = np.bincount( e.ravel(), minlength=len( q ) )[ :, None ]
	for _ in range( 10 ): Q = np.zeros_like( W ); np.add.at( Q, e[ :, 0 ], W[ e[ :, 1 ] ] ); np.add.at( Q, e[ :, 1 ], W[ e[ :, 0 ] ] ); W = W * .4 + .6 * Q / np.maximum( dg, 1 )
	an = np.arctan2( q[ :, 0 ], q[ :, 2 ] ); return q, n, f, np.stack( [ an * .16 + q[ :, 0 ] * .3, q[ :, 1 ] ], 1 ), W / W.sum( 1, keepdims=True )
def matrices( s, M, G ):  # adds the plates' own bones to the body's: a turn between two bones, round the joint
	J = s.m.J; o = dict( M ); T = len( M[ 'head' ] )
	for n, x_ in s.extra.items():
		if x_ is None: continue
		at, a, b, f, fn = x_
		for q in ( 'l', 'r' ) if n[ 0 ] == '#' else ( '', ):
			nm = n.replace( '#', q ); p = at * ( ( -1 if q == 'r' else 1 ), 1, 1 ); ab = [ x if x in M else q + x for x in ( a, b ) ]; Ra, Rb = M[ ab[ 0 ] ][ :, :3, :3 ], M[ ab[ 1 ] ][ :, :3, :3 ]; d = Ro.from_matrix( np.swapaxes( Ra, 1, 2 ) @ Rb ).as_rotvec()
			if fn == 'lift': x = d[ :, 0 ]; d = np.stack( [ np.where( x < 0, x * f, x * .12 ), d[ :, 1 ] * 0, d[ :, 2 ] * .3 ], 1 )  # hangs on the hip, is lifted by the thigh
			else: d = d * f
			R_ = Ra @ Ro.from_rotvec( d ).as_matrix(); c = np.einsum( 'tij,j->ti', Ra, p ) + M[ ab[ 0 ] ][ :, :3, 3 ]; c2 = np.einsum( 'tij,j->ti', Rb, p ) + M[ ab[ 1 ] ][ :, :3, 3 ]; c = c if fn == 'lift' else c * ( 1 - f ) + c2 * f; m = np.zeros( ( T, 4, 4 ) ); m[ :, 3, 3 ] = 1; m[ :, :3, :3 ] = R_; m[ :, :3, 3 ] = c - np.einsum( 'tij,j->ti', R_, p ); o[ nm ] = m
	return o
def stage( parts, M=None, f=0 ):  # for a look
	o = []
	for p in parts:
		P, N = p[ 'P' ], p[ 'N' ] if p[ 'N' ] is not None else smooth( p[ 'P' ], p[ 'F' ] )
		if M is not None: A = M[ p[ 'bone' ] ][ f ]; P = P @ A[ :3, :3 ].T + A[ :3, 3 ]; N = N @ A[ :3, :3 ].T
		o.append( tri( P, p[ 'F' ], np.clip( p[ 'C' ] * 1.1, 0, 1 ), { 'plate': .30, 'visorglass': .05 }.get( p[ 'mat' ], 1. ), N ) )
	return o
# ---- the shield: thirteen strips like those of a shoulder, packed on the forearm; they run out up and down, then the side leaves come out
ROW = .104; UPN, DNN = 5, 7; SWN = 3 * ( UPN + DNN + 1 )
def shield( s, m ):
	J, k = m.J, m.S; a = rad( APOSE ); d0 = np.array( ( np.sin( a ), -np.cos( a ), 0 ) ); n0 = np.array( ( np.cos( a ), np.sin( a ), 0 ) ); up0 = np.array( ( 0, 0, 1. ) ); el, wr = J[ 'lfore' ], J[ 'lhand' ]; c = el + ( wr - el ) * .52 + n0 * .118 * k; s.sh = dict( c=c, d=d0, n=n0, up=up0 ); lerp = lambda a, b, u: a + ( b - a ) * u; RC = .62
	def face( x, y, o=0. ): q = x / RC; return c[ None ] + d0 * ( np.sin( q ) * RC )[ :, None ] + up0 * y[ :, None ] + n0 * ( ( np.cos( q ) - 1 ) * RC + o )[ :, None ]
	for r in range( -DNN, UPN + 1 ):
		for q, ( x0, x1 ) in enumerate( ( ( -.178, .178 ), ( .160, .318 ), ( -.318, -.160 ) ) ):
			nm = f'sw{ ( r + DNN ) * 3 + q }'; s.extra[ nm ] = None; lay = -.0034 * abs( r ) - ( .0016 if q else 0 ); top = r == UPN; bot = r == -DNN; y0, y1 = -.058, .058
			def f( u, v, x0=x0, x1=x1, lay=lay, q=q, top=top, bot=bot ):
				x = lerp( x0, x1, u ); e = np.abs( x ) / .318; hi = y1 - ( .066 * e ** 3.2 if top else 0 ); lo = y0 + ( .060 * e ** 2.6 if bot else 0 ); y = lerp( lo, hi, v ); return face( x, y, lay + ( .0065 * np.exp( -np.abs( x ) / .010 ) if q == 0 else 0 ) - .0026 * ( v if not bot else v ) )
			ed = ( 'fine', 'fine', 'fine', 'roll' if top else 'fine' ) if q == 0 else ( ( 'fine', 'roll' ) if q == 1 else ( 'roll', 'fine' ) ) + ( 'roll' if bot else 'fine', 'roll' if top else 'fine' ); g = s.plate( f'sh{ nm }', f, nm, 34 if q == 0 else 16, 9, ed, th=.0022, mir=False, dent=1.6 ); s.rivets( g, [ ( .06, .5 ), ( .94, .5 ) ] if q == 0 else [ ( .88 if q == 1 else .12, .5 ) ], nm, r=.0042, mir=False )
			if r == 3 and q == 0: s.plate( 'shsight', lambda u, v: face( lerp( -.085, .085, u ), lerp( -.0070, .0070, v ), .0032 ), nm, 20, 3, ( 'none', ) * 4, mir=False, mat='visorglass', dent=0. ); s.plate( 'shl', lambda u, v: face( lerp( -.080, .080, u ), lerp( -.0009, .0009, v ), .0040 ), nm, 20, 2, ( 'none', ) * 4, mir=False, mat='visorline', dent=0. )
	# the pack that holds it: a rail along the forearm with two clamps round it
	fb = '#fore'; K = Clay(); K.k = .004; P0 = c - n0 * .024
	for y in ( -.030, .030 ): K.cone( P0 - d0 * .105 + up0 * y, P0 + d0 * .105 + up0 * y, .0075, .0075 )
	for x in ( -.085, 0, .085 ): K.cone( P0 + d0 * x - up0 * .036, P0 + d0 * x + up0 * .036, .0085, .0085 )
	for x in ( -.060, .060 ):
		t = np.linspace( 0, 2 * np.pi, 19 ); ax = el + ( wr - el ) * .52 + d0 * x; rr = ( .058 - ( x + .06 ) * .09 ) * k; ring = ax + ( n0 * np.cos( t )[ :, None ] + up0 * np.sin( t )[ :, None ] ) * rr
		for i in range( 18 ): K.cone( ring[ i ], ring[ i + 1 ], .0055, .0055 )
		K.cone( ax + n0 * rr, ax + n0 * ( rr + .046 ), .012, .010 )
	lo, hi = c - .20, c + .20; P, N, F = K.mesh( lo, hi, .0040 ); q, f = simple( P, F, 500 if s.lod else 5200 ); j = closest( P, q ); s.out( 'clamp', 'plate', P[ j ], f, np.stack( [ P[ j ][ :, 0 ] + P[ j ][ :, 2 ], P[ j ][ :, 1 ] ], 1 ), np.array( ( .16, .165, .175 ) ), 'lfore', N[ j ], False )
def shield_bones( s, M, open_ ):  # open_: 0 packed .. 1 a wall. Strips come out one after the other, each knocks into its place
	A = M[ 'lfore' ]; T = len( A ); q = s.sh; o = np.broadcast_to( np.asarray( open_, float ), ( T, ) ); st = lambda a, b, x: ( lambda u: 1 - ( 1 - u ) ** 2.2 )( np.clip( ( x - a ) / ( b - a ), 0, 1 ) )
	nn = np.einsum( 'tij,j->ti', A[ :, :3, :3 ], q[ 'n' ] ); u0 = np.einsum( 'tij,j->ti', A[ :, :3, :3 ], q[ 'up' ] ); v = np.array( ( 0, 1., 0 ) ) - nn * nn[ :, 1: 2 ]; v = norm( v ); an = np.arctan2( ( np.cross( u0, v ) * nn ).sum( 1 ), ( u0 * v ).sum( 1 ) ) * np.clip( o * 2.2, 0, 1 ) * ( o > 0 ); Q = np.broadcast_to( np.eye( 4 ), ( T, 4, 4 ) ).copy(); Q[ :, :3, :3 ] = Ro.from_rotvec( nn * an[ :, None ] ).as_matrix(); c = np.einsum( 'tij,j->ti', A[ :, :3, :3 ], q[ 'c' ] ) + A[ :, :3, 3 ]; Q[ :, :3, 3 ] = c - np.einsum( 'tij,tj->ti', Q[ :, :3, :3 ], c ); A = Q @ A  # it hangs in a bearing and rights itself
	for r in range( -DNN, UPN + 1 ):
		n = abs( r ); out = sum( st( .055 * ( i - 1 ), .055 * ( i - 1 ) + .26, o ) for i in range( 1, n + 1 ) ) * ROW * np.sign( r ) if n else np.zeros( T ); side = st( .55 + .022 * ( r + DNN ), .80 + .015 * ( r + DNN ), o )
		for w in range( 3 ): L = np.broadcast_to( np.eye( 4 ), ( T, 4, 4 ) ).copy(); L[ :, :3, 3 ] = q[ 'up' ] * out[ :, None ] - q[ 'd' ] * ( ( 1 - side ) * ( 0, .148, -.148 )[ w ] )[ :, None ] - q[ 'n' ] * ( ( 1 - side ) * ( 0, .0040, .0040 )[ w ] )[ :, None ]; M[ f'sw{ ( r + DNN ) * 3 + w }' ] = A @ L
	return M
# ---- how he moves
def face_fore( m, G, root, nrm ):  # turns the left forearm round itself until the shield looks along nrm
	G[ 'lfore' ] = G[ 'lfore' ].copy(); a = rad( APOSE ); d0 = np.array( ( np.sin( a ), -np.cos( a ), 0 ) ); n0 = np.array( ( np.cos( a ), np.sin( a ), 0 ) ); w = np.einsum( 'tij,j->ti', G[ 'lfore' ], d0 ); G[ 'lfore' ] = frame( w, np.broadcast_to( nrm, w.shape ) ) @ frame( d0, n0 ).T
def moves( m, only=None ):  # name -> ( M, speed, loop, shield open )
	o = {}; k = m.S; wa = WALKERS[ 3 ]
	def free( g ): return { n: v for n, v in g.items() }
	def add( n, M, G, v, loop, sh, eff=None ): o[ n ] = ( M, v, loop, sh )
	want = lambda n: only is None or n in only
	if want( 'walk' ): M, G, _, v = run( m, wa, seed=4, panic=0., strides=1 ); add( 'walk', M, G, v, True, 0. )
	def body( T, fps, root, lean, turn, look, nod, sway, F, ex=None ):  # feet F: ( frames x 3 ankles, out turn ) for l and r ; everything above hangs on root
		G = {}; G[ 'pelvis' ] = rv( lean * .35, turn * .6, sway ); G[ 'belly' ], G[ 'waist' ], G[ 'chest' ] = ( rv( lean * f, turn * ( .6 + .4 * f ), sway * ( 1 - 1.4 * f ) ) for f in ( .55, .8, 1. ) ); G[ 'head' ] = rv( nod, look, sway * -.2 ); G[ 'neck' ] = rv( lean * .5 + nod * .4, ( turn + look ) * .5, 0 )
		for a, e in ( ( 'l', 1 ), ( 'r', -1 ) ):
			q, yaw, pitch, kn_ = F[ a ]; G[ a + 'foot' ] = rv( pitch, yaw ); M = m.place( dict( G, **{ a + 'thigh': np.eye( 3 ), a + 'shank': np.eye( 3 ) } ), root ); hp = m.pos[ a + 'thigh' ]; pole = np.stack( [ np.sin( rad( yaw + kn_ ) ), 0 * yaw, np.cos( rad( yaw + kn_ ) ) ], 1 ); kn, an = m.limb( hp, q, a + 'foot', a + 'thigh', a + 'shank', G, pole, T )
			for n0, c0, p, z in ( ( 'thigh', 'shank', hp, kn ), ( 'shank', 'foot', kn, an ) ): r0 = m.J[ a + c0 ] - m.J[ a + n0 ]; G[ a + n0 ] = frame( z - p, pole ) @ frame( r0, np.array( ( 0, 0, 1. ) ) ).T
			G[ a + 'toe' ] = G[ a + 'foot' ] @ rv( -np.clip( pitch, 0, 50 ) )
		return G
	def arms( G, root, T, L, Rr ):  # targets against the chest standing upright but turned with the body
		for a, e, q in ( ( 'l', 1, L ), ( 'r', -1, Rr ) ):
			M = m.place( G, root ); C = m.J[ 'chest' ]; tg = np.einsum( 'tij,tj->ti', M[ 'chest' ][ :, :3, :3 ], q[ 0 ] * k + C ) + M[ 'chest' ][ :, :3, 3 ]; r_ = lambda v: norm( np.einsum( 'tij,tj->ti', M[ 'chest' ][ :, :3, :3 ], v ) ); reach( m, G, root, a, e, tg, r_( q[ 1 ] ), r_( q[ 2 ] ), r_( q[ 3 ] ) )
		return G
	fps = 30; K = lambda t, *ks: smoothkeys( t, [ ( a, b ) for a, b in ks ] ); V = lambda t, *ks: smoothkeys( t, [ ( a, np.array( b, float ) ) for a, b in ks ] )
	hang = lambda e: ( ( e * .235, -.405, .045 ), ( e * .35, -.35, -1. ), ( e * .10, -1., .16 ), ( -e * .85, .05, -.40 ) )
	if want( 'idle' ):  # he stands. weight on both feet, breath under the plates, the head goes round slowly
		sec = 8.; T = int( sec * fps ); t = np.arange( T ) / fps; w = 2 * np.pi / sec; br = np.sin( w * 2 * t ); px = .012 * np.sin( w * t + .6 ); root = np.stack( [ px, m.J[ 'pelvis' ][ 1 ] - .016 + 0 * t, .004 * np.sin( w * t ) ], 1 ); F = {}
		for a, e, z, y in ( ( 'l', 1, .06, 14. ), ( 'r', -1, -.07, 24. ) ): F[ a ] = ( np.broadcast_to( ( e * .135 * k, m.J[ a + 'foot' ][ 1 ], z ), ( T, 3 ) ), np.full( T, e * y ), 0 * t, 0. )
		G = body( T, fps, root, 1. + .7 * br, 2. * np.sin( w * t ), 9. * np.sin( w * t + 1. ) + 3. * np.sin( 2 * w * t ), 1. + 1.2 * np.sin( w * t + 2. ), -px * 60, F ); L, Rr = ( [ np.broadcast_to( x, ( T, 3 ) ).copy() for x in hang( e ) ] for e in ( 1, -1 ) ); L[ 0 ][ :, 1 ] += .004 * br; Rr[ 0 ][ :, 1 ] += .004 * br; G = arms( G, root, T, L, Rr ); add( 'idle', m.place( G, root ), G, 0., True, 0. )
	if want( 'guard' ):  # two strides in from the side of the one who lies there; the arm comes across; the shield runs out; down on the knee behind it; the light hits
		D = 1.9; sec = 11.4 + D; T = int( sec * fps ); t = np.arange( T ) / fps - D; z0 = -1.86; aw = m.J[ 'lfoot' ][ 1 ]; F = {}; dr = lambda x, q: x - .66 * ( 1 - q )  # he comes from the right of the one on the ground and crosses to the middle
		def foot( e, steps, x ):  # steps: ( lifts, lands, to z, yaw, x )
			q = np.zeros( ( T, 3 ) ); q[ :, 1 ] = aw; z, yaw, pit = np.full( T, steps[ 0 ][ 2 ] ), np.full( T, float( steps[ 0 ][ 3 ] ) ), np.zeros( T ); xs = np.full( T, steps[ 0 ][ 4 ] )
			for a_, b_, z1, y1, x1 in steps[ 1: ]:
				u = np.clip( ( t - a_ ) / ( b_ - a_ ), 0, 1 ); s_ = u ** 3 * ( 10 - 15 * u + 6 * u * u ); zz, yy, xx = z.copy(), yaw.copy(), xs.copy(); z = np.where( t >= a_, zz + ( z1 - zz ) * s_, zz ); yaw = np.where( t >= a_, yy + ( y1 - yy ) * s_, yy ); xs = np.where( t >= a_, xx + ( x1 - xx ) * s_, xx ); on = ( u > 0 ) & ( u < 1 ); q[ :, 1 ] += np.where( on, .13 * np.sin( np.pi * u ** .8 ) ** 1.2, 0 ); pit += np.where( on, 42 * np.sin( np.pi * np.clip( u / .62, 0, 1 ) ) * ( u < .62 ) - 20 * np.sin( np.pi * np.clip( ( u - .55 ) / .45, 0, 1 ) ) * ( u > .55 ), 0 )
			q[ :, 0 ], q[ :, 2 ] = xs, z; return q, yaw, pit
		ql, yl, pl_ = foot( 1, [ ( 0, 0, z0 - 2.30, 4, dr( .11, 0 ) ), ( -1.34, -.94, z0 - 1.0, 8, dr( .11, .10 ) ), ( -.42, -.02, z0 + .30, 10, dr( .11, .45 ) ), ( .62, 1.08, z0 + 1.45, 6, dr( .12, .92 ) ), ( 1.48, 1.80, -.205, 34, .19 ) ], .12 ); qr, yr, pr_ = foot( -1, [ ( 0, 0, z0 - 2.95, -4, dr( -.11, 0 ) ), ( -1.78, -1.38, z0 - 1.65, -2, dr( -.11, .02 ) ), ( -.90, -.46, z0 - .35, 0, dr( -.11, .26 ) ), ( .06, .58, z0 + .98, -6, dr( -.12, .72 ) ), ( 1.12, 1.46, z0 + 1.24, -24, -.16 ) ], -.12 )
		land = np.array( ( -1.82, -1.38, -.94, -.46, -.02, .58, 1.08, 1.46, 1.80 ) ); phs = np.interp( t, land, np.arange( 9. ) ); kn = K( t, ( 1.50, 0. ), ( 2.05, 1. ) ); up_ = kn * 34; qr = qr.copy(); qr[ :, 1 ] += .085 * kn; F[ 'l' ] = ( ql, yl, pl_, 18. * kn ); F[ 'r' ] = ( qr, yr, pr_ + up_, 14. ); hit = np.where( t > 2.62, np.exp( -np.maximum( t - 2.62, 0 ) * 3.2 ) * np.sin( np.clip( ( t - 2.62 ) * 9, 0, np.pi * 3 ) ), 0. ); push = K( t, ( 2.62, 0. ), ( 2.80, 1. ), ( 5.2, .6 ), ( 6.2, .2 ) ); shk = np.where( t > 2.62, np.exp( -np.maximum( t - 2.62, 0 ) * .75 ), 0. ) * ( .6 * np.sin( t * 41 ) + .4 * np.sin( t * 67 + 1 ) )
		sm_ = lambda x, n=9: np.convolve( np.pad( x, n, mode='edge' ), np.hanning( 2 * n + 1 ) / np.hanning( 2 * n + 1 ).sum(), 'valid' ); mid = sm_( ( ql[ :, 2 ] + qr[ :, 2 ] ) / 2 ); mx = sm_( ( ql[ :, 0 ] + qr[ :, 0 ] ) / 2 ); hh = m.J[ 'pelvis' ][ 1 ]; br = np.sin( t * 2 * np.pi * .42 ) * np.clip( ( t - 3.2 ) / 1.2, 0, 1 )
		root = np.stack( [ mx - .012 * np.cos( np.pi * phs ) * ( 1 - kn ) + .02 * kn, hh - .035 - .022 * np.cos( 2 * np.pi * ( phs - .12 ) ) * ( 1 - kn ) - .385 * kn * k + .012 * hit + .003 * br, mid - .02 * kn - .045 * push + .02 * hit + .002 * shk ], 1 )
		lean = K( t, ( -1.9, 7. ), ( 0, 9. ), ( 1.3, 13. ), ( 2.05, 27. ), ( 2.62, 29. ), ( 2.8, 25. ), ( 5.4, 27. ), ( 6.4, 21. ) ) + 1.1 * br + .5 * shk; turn = K( t, ( 0, 0. ), ( 1.45, -6. ), ( 2.05, -20. ), ( 5.6, -20. ), ( 6.9, -84. ), ( 9.2, -88. ) ); look = K( t, ( -1.9, 4. ), ( -.9, -16. ), ( .3, -18. ), ( 1.0, 0. ), ( 5.35, 0. ), ( 6.35, -118. ), ( 6.95, -146. ), ( 9.2, -152. ), ( 10.2, -155. ) ); nod = K( t, ( -1.9, 4. ), ( -.9, 26. ), ( .3, 24. ), ( 1.0, 4. ), ( 2.62, 14. ), ( 2.8, 30. ), ( 3.9, 16. ), ( 5.5, 12. ), ( 6.15, 22. ), ( 7.2, 26. ) )
		G = body( T, fps, root, lean, turn, look, nod, 0 * t, F ); sw = np.cos( np.pi * phs ) * ( 1 - np.clip( ( t - .9 ) / .4, 0, 1 ) ); h, hr = hang( 1 ), hang( -1 ); gp, gf, gl, gq = ( -.045, .060, .435 ), ( .70, -.42, .58 ), ( -.97, .06, -.10 ), ( -.10, .05, -1. )
		L = [ V( t, ( 1.02, a ), ( 1.62, b ) ) for a, b in zip( h, ( gp, gf, gl, gq ) ) ]; L[ 0 ][ :, 2 ] += .11 * sw - .045 * push + .02 * hit + .003 * shk; Mc = m.place( G, root )[ 'chest' ]; Rc, pc, i0 = Mc[ :, :3, :3 ], Mc[ :, :3, 3 ], int( ( 5.6 + D ) * fps ); Cc = m.J[ 'chest' ]  # from here on the shield stays where it stands, while he turns round behind it
		at = Rc[ i0 ] @ ( L[ 0 ][ i0 ] * k + Cc ) + pc[ i0 ]; wl = lambda x: np.concatenate( [ x[ :i0 ], np.einsum( 'tji,j->ti', Rc[ i0: ], Rc[ i0 ] @ x[ i0 ] ) ] ); L = [ np.concatenate( [ L[ 0 ][ :i0 ], ( np.einsum( 'tji,tj->ti', Rc[ i0: ], at - pc[ i0: ] ) - Cc ) / k ] ) ] + [ wl( x ) for x in L[ 1: ] ]
		bp, bf, bl, bq = ( -.285, -.085, .235 ), ( -1., -.42, -.10 ), ( .38, .62, .68 ), ( .62, .10, -.78 ); op, of_, ol, oq = ( -.470, -.130, -.060 ), ( -.30, -.85, -.55 ), ( -.72, -.16, -.66 ), ( .10, .98, -.10 )
		Rr = [ V( t, ( 1.75, a ), ( 2.35, b ), ( 5.75, b ), ( 6.75, c_ ) ) for a, b, c_ in zip( hr, ( bp, bf, bl, bq ), ( op, of_, ol, oq ) ) ]; Rr[ 0 ][ :, 2 ] -= .11 * sw; G = arms( G, root, T, L, Rr ); on = K( t, ( 1.15, 0. ), ( 1.62, 1. ) )[ :, None ]; old = G[ 'lfore' ].copy(); face_fore( m, G, root, norm( np.array( ( .02, .05, 1. ) ) ) ); d = Ro.from_matrix( np.swapaxes( old, 1, 2 ) @ G[ 'lfore' ] ).as_rotvec(); G[ 'lfore' ] = old @ Ro.from_rotvec( d * on ).as_matrix(); add( 'guard', m.place( G, root ), G, 0., False, np.clip( ( t - 1.50 ) / .60, 0, 1 ) )
	if want( 'hold' ):  # a soldier of the wall
		T = 60; t = np.arange( T ) / 15; F = { 'l': ( np.broadcast_to( ( .15, m.J[ 'lfoot' ][ 1 ], .06 ), ( T, 3 ) ), np.full( T, 22. ), 0 * t, 12. ), 'r': ( np.broadcast_to( ( -.16, m.J[ 'rfoot' ][ 1 ], -.50 ), ( T, 3 ) ), np.full( T, -24. ), 0 * t, 8. ) }; w = 2 * np.pi / 4.; root = np.stack( [ .006 * np.sin( w * t ), m.J[ 'pelvis' ][ 1 ] - .10 + .003 * np.sin( w * t * 2 ), -.17 + .006 * np.sin( w * t + 1 ) ], 1 ); G = body( T, 15, root, 11 + .8 * np.sin( w * t * 2 ), np.full( T, -18. ), 3 * np.sin( w * t ), 5 + 0 * t, 0 * t, F )
		L = [ np.broadcast_to( np.array( x, float ), ( T, 3 ) ) for x in ( ( -.045, -.040, .425 ), ( .70, -.42, .58 ), ( -.97, .06, -.10 ), ( -.10, .05, -1. ) ) ]; Rr = [ np.broadcast_to( np.array( x, float ), ( T, 3 ) ) for x in ( ( -.285, -.085, .235 ), ( -1., -.42, -.10 ), ( .38, .62, .68 ), ( .62, .10, -.78 ) ) ]; G = arms( G, root, T, L, Rr ); face_fore( m, G, root, norm( np.array( ( .02, .05, 1. ) ) ) ); o[ 'hold' ] = ( m.place( G, root ), 0., True, 1., 15 )
	return o
def build( low=False, fine=False ):
	m = Man( 1.84, 'm', 1.04, 77 ); s = armour( m, low ); helmet( s, m ); gauntlet( s, m, 'half' if fine else 'run', fine ); boots( s, m ); shield( s, m ); s.done(); return m, s, under( m, 1400 if low else 9000 )
def export( name='knight', only=None ):  # -> game/folk/knight.json .bin : points at rest, and per movement a sheet with the bones' turns ( three points a bone, one row a frame )
	G_ = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '..', 'game', 'folk' ); B = bytearray(); js = dict( name=name, rig=True, parts=[], far=[], clips={} ); bones = {}; idx = lambda n: bones.setdefault( n, len( bones ) )
	def put( a ):
		while len( B ) % 16: B.append( 0 )
		o = len( B ); b = np.ascontiguousarray( a ).tobytes(); B.extend( b ); return [ o, len( b ) ]
	for low, key in ( ( False, 'parts' ), ( True, 'far' ) ):
		m, s, ( q, n, f, uv, w ) = build( low ); [ idx( b ) for b in m.names ]; gr = {}
		for p in s.parts:
			b = np.full( len( p[ 'P' ] ), idx( p[ 'bone' ] ), float ); b2 = b * 0
			if p.get( 'W' ) == 'toe' or p[ 'name' ][ :4 ] == 'boot': sd = p[ 'bone' ][ 0 ]; z = m.J[ sd + 'toe' ][ 2 ]; k = np.clip( ( p[ 'P' ][ :, 2 ] - z + .035 ) / .055, 0, 1 ); b2 = idx( sd + 'toe' ) + k * .998
			gr.setdefault( p[ 'mat' ], [] ).append( ( p[ 'P' ], p[ 'N' ] if p[ 'N' ] is not None else smooth( p[ 'P' ], p[ 'F' ] ), p[ 'uv' ], p[ 'C' ], p[ 'F' ], b, b2 ) )
		o = np.argsort( -w, 1 )[ :, :2 ]; w1 = np.take_along_axis( w, o, 1 ); w1 = w1 / w1.sum( 1, keepdims=True ); mp = np.array( [ idx( b ) for b in m.names ] ); gr.setdefault( 'webbing', [] ).append( ( q, n, uv, np.broadcast_to( ( .030, .030, .033 ), q.shape ), f, mp[ o[ :, 0 ] ].astype( float ), mp[ o[ :, 1 ] ] + np.clip( w1[ :, 1 ], 0, .5 ) * .998 ) ); tri_ = 0
		allp = [ p for ps in gr.values() for p in ps ]; fold = lambda p: list( bones )[ int( p[ 5 ][ 0 ] ) ][ :2 ] == 'sw'; tr = np.concatenate( [ p[ 0 ][ p[ 4 ] ] for p in allp if not fold( p ) ] ); from folk import opened
		for ps in gr.values(): ps[ : ] = [ p + ( np.ones( len( p[ 0 ] ) ) if fold( p ) else np.clip( opened( tr, p[ 0 ], p[ 1 ], 96, .22 ) * 1.06, 0, 1 ), ) for p in ps ]
		for mat, ps in gr.items():
			k = 0; F = []
			for p in ps: F.append( p[ 4 ] + k ); k += len( p[ 0 ] )
			F = np.concatenate( F ); tri_ += len( F ); C = np.concatenate( [ np.broadcast_to( p[ 3 ], p[ 0 ].shape ) for p in ps ] ); c = lambda i, d: np.concatenate( [ np.asarray( p[ i ], float ).reshape( len( p[ 0 ] ), -1 ) for p in ps ] ).astype( f4 ); js[ key ].append( dict( mat=mat, dye=7 if mat in ( 'plate', 'visorglass', 'visorline' ) else 0, n=k, P=put( c( 0, 3 ) ), N=put( c( 1, 3 ) ), U=put( c( 2, 2 ) ), C=put( np.concatenate( [ np.sqrt( np.clip( C, 0, 1 ) ), np.concatenate( [ p[ 7 ] for p in ps ] )[ :, None ] ], 1 ).astype( f4 ) if mat != 'visorline' else np.broadcast_to( np.array( ( .62, .86, 1., .285 ), f4 ), ( k, 4 ) ) ), F=put( F[ :, [ 0, 2, 1 ] ].astype( np.int32 ) ), I=put( np.concatenate( [ np.stack( [ p[ 5 ], p[ 6 ] ], 1 ) for p in ps ] ).astype( f4 ) ) ) )
		print( key, tri_, 'triangles', len( bones ), 'bones' )
		if not low: S = s
	for n, q in moves( m, only ).items():
		M, v, loop, sh = q[ :4 ]; fps = q[ 4 ] if len( q ) > 4 else 30; M = shield_bones( S, matrices( S, M, None ), sh ); T = len( M[ 'head' ] ); a = np.zeros( ( T, len( bones ), 3, 4 ), f4 )
		for b, i in bones.items(): a[ :, i ] = M[ b ][ :, :3 ]
		pos = np.stack( [ M[ b ][ :, :3, 3 ] + np.einsum( 'tij,j->ti', M[ b ][ :, :3, :3 ], m.J[ b ] ) for b in m.names ], 1 ); js[ 'clips' ][ n ] = dict( T=T, h=T, w=len( bones ) * 3, fps=fps, v=v, loop=loop, lo=( pos.min( ( 0, 1 ) ) - .75 ).tolist(), hi=( pos.max( ( 0, 1 ) ) + .75 ).tolist(), p=put( a.reshape( T, -1, 4 ) ) ); print( ' ', n, T, 'frames', round( v, 2 ), 'm/s' )
	js[ 'bones' ] = list( bones ); js[ 'count' ] = 1; open( f'{ G_ }/{ name }.bin', 'wb' ).write( B ); json.dump( js, open( f'{ G_ }/{ name }.json', 'w' ) ); print( name, len( B ) // 1000000, 'MB' ); from folk import far; far( name, .13, 'tiny' )
if __name__ == '__main__':
	if sys.argv[ 1: ] == [ 'export' ]: export(); sys.exit()
	from see import tri, look, turn; W = os.environ[ 'W' ]; a = sys.argv[ 1: ] or [ 'body' ]; t0 = time.time(); m, s, ( q, n, f, uv, w ) = build(); parts = s.parts; print( len( parts ), 'parts', sum( len( p[ 'F' ] ) for p in parts ), 'triangles', round( time.time() - t0, 1 ), 's' ); rest = [ p for p in parts if p[ 'bone' ][ :2 ] != 'sw' ]; base = tri( q, f, ( .05, .05, .055 ), 1., n )
	if 'body' in a: turn( stage( rest ) + [ base ], dist=5.4, angles=( 15, 60, 180 ), w=760, h=1000, spp=40, out=W + '/pic/kn_body.png' )
	if 'hand' in a: turn( stage( rest ) + [ base ], at=tuple( m.J[ 'lhand' ] + np.array( ( .04, -.05, 0 ) ) ), dist=1.5, angles=( 30, 100, 200 ), w=760, h=700, spp=60, fov=20, floor=False, out=W + '/pic/kn_hand.png' )
	if 'head' in a: turn( stage( rest ) + [ base ], at=( 0, 1.74, 0 ), dist=1.9, angles=( 12, 55, 150 ), w=760, h=800, spp=60, fov=22, floor=False, out=W + '/pic/kn_head.png' )
	for c in a:
		if ':' not in c: continue
		c, ts = c.split( ':' ); M, v, loop, sh = moves( m, ( c, ) )[ c ][ :4 ]; T = len( M[ 'head' ] ); M = shield_bones( s, matrices( s, M, None ), sh ); im = []
		for x in ts.split( ',' ):
			i = min( T - 1, int( float( x ) * 30 ) ); P = moved( { b: M[ b ][ i:i + 1 ] for b in m.names }, q, w, m.names )[ 0 ]; b = tri( P, f, ( .05, .05, .055 ), 1., smooth( P, f ) ); th = stage( parts, M, i ) + [ b ]; z = M[ 'pelvis' ][ i ][ :3, 3 ][ 2 ] * .8; im.append( np.vstack( [ look( th, ( 4.6 * np.sin( rad( y ) ), 1.3, 4.6 * np.cos( rad( y ) ) + z ), ( 0, .92, z ), 26, 420, 520, 20, sun=( np.sin( rad( y - 40 ) ), .9, np.cos( rad( y - 40 ) ) ) ) for y in ( 25, 100, 205 ) ] ) )
		cv2.imwrite( W + f'/pic/kn_{ c }.png', np.hstack( im ) )
