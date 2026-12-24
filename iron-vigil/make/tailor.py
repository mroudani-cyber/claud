# tailor.py : clothes. Flat pieces like a tailor's paper pattern, sewn on the body, then moved with it. Lengths in metres.
from man import *
from see import _s, _q
from scipy.spatial import Delaunay
GROUP = dict( torso=0, larm=1, rarm=2, lleg=3, rleg=4, head=5 )
def group( n ): return GROUP[ 'torso' if n in ( 'pelvis', 'belly', 'waist', 'chest' ) else 'head' if n in ( 'neck', 'head' ) else 'larm' if n in ( 'larm', 'lfore', 'lhand', 'lclav' ) else 'rarm' if n in ( 'rarm', 'rfore', 'rhand', 'rclav' ) else n[ 0 ] + 'leg' ]
def curve( pts, n=24 ): return spline( np.asarray( pts, float ), n )  # a drawn line through the points
def leng( c ): return float( np.linalg.norm( np.diff( c, axis=0 ), axis=1 ).sum() )
def even( c, n ): c = np.asarray( c, float ); s = np.concatenate( [ [ 0 ], np.cumsum( np.linalg.norm( np.diff( c, axis=0 ), axis=1 ) ) ] ); t = np.linspace( 0, s[ -1 ], n + 1 ); return np.stack( [ np.interp( t, s, c[ :, 0 ] ), np.interp( t, s, c[ :, 1 ] ) ], 1 )
class Cut:  # one garment being cut and sewn
	def __init__( s, h=.014 ): s.h = h; s.uv = []; s.X = []; s.F = []; s.E = {}; s.n = 0; s.sew = []; s.pan = []; s.mask = []; s.off = []; s.names = []; s.sc = []
	def piece( s, name, edges, to3, mask, off=.012, cnt=None, ax=( ( 0, 0, 0 ), ( 0, 1, 0 ) ), rib=None ):  # edges: list of ( name, line ) round the piece, one after the other; to3: flat -> where it starts in space
		h, B, cnt = s.h, [], cnt or {}; E = {}
		for e, c in edges: n = cnt.get( e ) or max( 1, int( round( leng( c ) / h ) ) ); q = even( c, n ); E[ e ] = ( len( B ), n ); B += list( q[ :-1 ] )
		B = np.array( B ); m = len( B ); lo, hi = B.min( 0 ), B.max( 0 ); ys = np.arange( lo[ 1 ] + h * .4, hi[ 1 ], h * .866 ); I = np.concatenate( [ np.stack( [ np.arange( lo[ 0 ] + ( i % 2 ) * h / 2, hi[ 0 ], h ), np.full( len( np.arange( lo[ 0 ] + ( i % 2 ) * h / 2, hi[ 0 ], h ) ), y ) ], 1 ) for i, y in enumerate( ys ) ] ); f4c = B.astype( np.float32 ).reshape( -1, 1, 2 )
		d = np.array( [ cv2.pointPolygonTest( f4c, ( float( x ), float( y ) ), True ) for x, y in I ] ); I = I[ d > h * .55 ]; P = np.concatenate( [ B, I ] ); F = Delaunay( P ).simplices; c = P[ F ].mean( 1 ); ok = np.array( [ cv2.pointPolygonTest( f4c, ( float( x ), float( y ) ), True ) > -1e-6 for x, y in c ] ); a = P[ F ]; ar = ( a[ :, 1, 0 ] - a[ :, 0, 0 ] ) * ( a[ :, 2, 1 ] - a[ :, 0, 1 ] ) - ( a[ :, 1, 1 ] - a[ :, 0, 1 ] ) * ( a[ :, 2, 0 ] - a[ :, 0, 0 ] ); ok &= abs( ar ) > h * h * .02; F = F[ ok ]; ar = ar[ ok ]; F[ ar < 0 ] = F[ ar < 0 ][ :, ::-1 ]
		k = s.n; X = to3( P ); n0 = np.cross( X[ F[ :, 1 ] ] - X[ F[ :, 0 ] ], X[ F[ :, 2 ] ] - X[ F[ :, 0 ] ] ); c3 = X[ F ].mean( 1 ) - ax[ 0 ]; ad = norm( np.asarray( ax[ 1 ], float ) ); c3 = c3 - ( c3 @ ad )[ :, None ] * ad; F = F[ :, ::-1 ] if ( n0 * c3 ).sum() < 0 else F; s.sc.append( np.ones( len( P ) ) if rib is None else np.where( P[ :, 1 ] > rib[ 0 ], rib[ 1 ], 1. ) ); s.uv.append( P ); s.X.append( X ); s.F.append( F + k ); s.pan.append( np.full( len( P ), len( s.names ) ) ); s.names.append( name ); s.mask.append( np.full( len( P ), sum( 1 << GROUP[ g ] for g in mask ) ) ); s.off.append( np.full( len( P ), off ) ); s.n += len( P )
		for e, ( i, n ) in E.items(): s.E[ name + '.' + e ] = k + ( i + np.arange( n + 1 ) ) % m
	def seam( s, a, b, flip=True ):  # joins two edges point by point; flip: they run against each other
		A = np.concatenate( [ s.E[ x ] for x in ( a if isinstance( a, ( list, tuple ) ) else [ a ] ) ] ); B = np.concatenate( [ s.E[ x ][ ::-1 ] if flip else s.E[ x ] for x in ( b if isinstance( b, ( list, tuple ) ) else [ b ] ) ] ); n = max( len( A ), len( B ) ); A, B = A[ np.round( np.linspace( 0, len( A ) - 1, n ) ).astype( int ) ], B[ np.round( np.linspace( 0, len( B ) - 1, n ) ).astype( int ) ]; s.sew += [ ( i, j ) for i, j in zip( A, B ) if i != j ]
	def done( s ): s.uv, s.X, s.F, s.pan, s.mask, s.off, s.sc = ( np.concatenate( q ) for q in ( s.uv, s.X, s.F, s.pan, s.mask, s.off, s.sc ) ); return s
def springs( uv, F, id_, ks, kb, sc=None ):  # edges and bends with lengths from the flat pattern
	e = np.concatenate( [ F[ :, [ 0, 1 ] ], F[ :, [ 1, 2 ] ], F[ :, [ 2, 0 ] ] ] ); o = np.concatenate( [ F[ :, 2 ], F[ :, 0 ], F[ :, 1 ] ] ); L = np.linalg.norm( uv[ e[ :, 0 ] ] - uv[ e[ :, 1 ] ], axis=1 ); L0 = L if sc is None else np.hypot( ( uv[ e[ :, 0 ], 0 ] - uv[ e[ :, 1 ], 0 ] ) * ( sc[ e[ :, 0 ] ] + sc[ e[ :, 1 ] ] ) / 2, uv[ e[ :, 0 ], 1 ] - uv[ e[ :, 1 ], 1 ] ); g = id_[ e ]; key = np.sort( g, 1 ); u, i, inv = np.unique( key, axis=0, return_index=True, return_inverse=True ); inv = inv.ravel(); ln = np.bincount( inv, L0 ) / np.bincount( inv ); E, R, C = [ u ], [ ln ], [ np.full( len( u ), 1 / ks ) ]
	so = np.argsort( inv, kind='stable' ); a, b = so[ :-1 ], so[ 1: ]; q = inv[ a ] == inv[ b ]; a, b = a[ q ], b[ q ]; hh = lambda k: abs( ( uv[ e[ k, 1 ] ] - uv[ e[ k, 0 ] ] )[ :, 0 ] * ( uv[ o[ k ] ] - uv[ e[ k, 0 ] ] )[ :, 1 ] - ( uv[ e[ k, 1 ] ] - uv[ e[ k, 0 ] ] )[ :, 1 ] * ( uv[ o[ k ] ] - uv[ e[ k, 0 ] ] )[ :, 0 ] ) / np.maximum( L[ k ], 1e-9 ); al = lambda k: ( ( uv[ e[ k, 1 ] ] - uv[ e[ k, 0 ] ] ) * ( uv[ o[ k ] ] - uv[ e[ k, 0 ] ] ) ).sum( 1 ) / np.maximum( L[ k ], 1e-9 )
	sa, sb = al( a ), al( b ); same = g[ a, 0 ] == g[ b, 0 ]; sb = np.where( same, sb, L[ b ] - sb ); rest = np.hypot( hh( a ) + hh( b ), sa - sb ); E.append( np.stack( [ id_[ o[ a ] ], id_[ o[ b ] ] ], 1 ) ); R.append( rest ); C.append( np.full( len( rest ), 1 / kb ) ); E, R, C = np.concatenate( E ), np.concatenate( R ), np.concatenate( C ); q = E[ :, 0 ] != E[ :, 1 ]; return E[ q ], R[ q ], C[ q ]
def cones( m, M ): return np.stack( [ np.concatenate( [ np.einsum( 'tij,j->ti', M[ n ][ :, :3, :3 ], a ) + M[ n ][ :, :3, 3 ], np.einsum( 'tij,j->ti', M[ n ][ :, :3, :3 ], b ) + M[ n ][ :, :3, 3 ], np.full( ( len( M[ n ] ), 1 ), r0 ), np.full( ( len( M[ n ] ), 1 ), r1 ) ], 1 ) for n, a, b, r0, r1 in m.cones ], 1 )
class Worn:  # a sewn garment on somebody
	def __init__( s, m, c, dens=.30, ks=900., kb=.25, drag=1., damp=1.5, fric=.45, selfr=.009, pins=None, skip=() ):
		s.m, s.c = m, c; s.drag, s.damp, s.fric, s.selfr = drag, damp, fric, selfr; s.gr = np.array( [ group( n[ 0 ] ) for n in m.cones ], np.int32 ); s.ks, s.kb, s.dens = ks, kb, dens; X = c.X.copy(); V_ = np.zeros_like( X ); id_ = np.arange( c.n ); rest = { n: np.tile( np.eye( 4 ), ( 60, 1, 1 ) ) for n in m.names }; s.pins = np.zeros( 0, int ); s.pbone = []
		s.id = id_; s._mass()
		if pins is not None: s.pins, s.pbone, s.plocal = pins( s, X )
		X = s.go( X, V_, rest, 12, grav=0., damp=420., selfr=0., out=False )[ 0 ]; X = s.go( X, V_, rest, 60, sew=np.array( c.sew ), sw=( 1., 0. ), grav=0., damp=120., selfr=0., out=False )[ 0 ]
		par = np.arange( c.n )  # weld the seams
		def find( i ):
			while par[ i ] != i: par[ i ] = par[ par[ i ] ]; i = par[ i ]
			return i
		for i, j in c.sew: a, b = find( i ), find( j ); par[ max( a, b ) ] = min( a, b )
		root = np.array( [ find( i ) for i in range( c.n ) ] ); u, id_ = np.unique( root, return_inverse=True ); s.id = id_; cnt = np.bincount( id_ ); X = np.stack( [ np.bincount( id_, X[ :, i ] ) / cnt for i in range( 3 ) ], 1 ); s._mass()
		if pins is not None: s.pins, s.pbone, s.plocal = pins( s, X )
		X = s.go( X, np.zeros_like( X ), rest, 20, grav=4., damp=150., out=False )[ 0 ]; s.X, s.V = s.go( X, np.zeros_like( X ), rest, 60, grav=9.8, damp=5., out=False ); s.rest = s.X.copy(); s.weights()
	def weights( s, smooth_=14 ):  # how much each bone carries each point
		m = s.m; bones = m.names; X = s.rest; W = np.zeros( ( len( X ), len( bones ) ) )
		for ( n, a, b, r0, r1 ), g in zip( m.cones, s.gr ): ba = b - a; t = np.clip( ( X - a ) @ ba / max( ba @ ba, 1e-9 ), 0, 1 ); d = np.maximum( np.linalg.norm( X - a - t[ :, None ] * ba, axis=1 ) - ( r0 + ( r1 - r0 ) * t ), .004 ); W[ :, bones.index( n ) ] = np.maximum( W[ :, bones.index( n ) ], np.where( s.vm >> g & 1, d ** -3., 0 ) )
		W /= W.sum( 1, keepdims=True ); e = s.E[ s.C < .01 ]; dg = np.bincount( e.ravel(), minlength=len( X ) )[ :, None ]
		for _ in range( smooth_ ): Q = np.zeros_like( W ); np.add.at( Q, e[ :, 0 ], W[ e[ :, 1 ] ] ); np.add.at( Q, e[ :, 1 ], W[ e[ :, 0 ] ] ); W = W * .4 + .6 * Q / np.maximum( dg, 1 )
		s.W = W / W.sum( 1, keepdims=True ); s.stray = np.full( len( X ), .05 )
	def carried( s, M ): return sum( ( s.W[ :, i ][ None, :, None ] * ( np.einsum( 'tij,nj->tni', M[ n ][ :, :3, :3 ], s.rest ) + M[ n ][ :, None, :3, 3 ] ) ) for i, n in enumerate( s.m.names ) if s.W[ :, i ].max() > .002 )
	def _mass( s ):
		c, id_ = s.c, s.id; F = id_[ c.F ]; a = c.uv[ c.F ]; ar = abs( ( a[ :, 1, 0 ] - a[ :, 0, 0 ] ) * ( a[ :, 2, 1 ] - a[ :, 0, 1 ] ) - ( a[ :, 1, 1 ] - a[ :, 0, 1 ] ) * ( a[ :, 2, 0 ] - a[ :, 0, 0 ] ) ) / 2; n = id_.max() + 1; ms = sum( np.bincount( F[ :, i ], ar / 3 * s.dens, n ) for i in range( 3 ) ); s.w = 1 / np.maximum( ms, 1e-6 ); s.E, s.R, s.C = springs( c.uv, c.F, id_, s.ks, s.kb, c.sc ); s.Fw = F; s.vm = np.zeros( n, int ); np.bitwise_or.at( s.vm, id_, c.mask ); s.of = np.zeros( n ); np.maximum.at( s.of, id_, c.off )
	def go( s, X, V_, M, T, sew=None, sw=( 1, 0 ), grav=9.8, wind=( 0, 0, 0 ), damp=None, selfr=None, out=True, fps=30., sub=16, leash=False ):
		n = len( X ); cn = np.ascontiguousarray( cones( s.m, M ), f4 ); x, v = np.ascontiguousarray( X, f4 ).copy(), np.ascontiguousarray( V_, f4 ).copy(); sew = np.zeros( ( 0, 2 ), np.int32 ) if sew is None else np.ascontiguousarray( sew, np.int32 ); pp = np.zeros( ( T, 0, 3 ), f4 ) if not len( s.pins ) else np.ascontiguousarray( np.stack( [ np.einsum( 'tij,j->ti', M[ b ][ :, :3, :3 ], p ) + M[ b ][ :, :3, 3 ] for b, p in zip( s.pbone, s.plocal ) ], 1 ), f4 )
		q = lambda a, t: _q( np.ascontiguousarray( a, t ) ); keep = [ np.ascontiguousarray( a, t ) for a, t in ( ( s.w, f4 ), ( s.E, np.int32 ), ( s.R, f4 ), ( s.C, f4 ), ( s.pins, np.int32 ), ( s.Fw, np.int32 ), ( s.gr, np.int32 ), ( s.vm, np.int32 ), ( s.of, f4 ), ( wind, f4 ), ( getattr( s, 'rest', X ), f4 ) ) ]; c = ctypes.c_float; o = np.zeros( ( T, n, 3 ), f4 ) if out else None; sk = np.ascontiguousarray( s.carried( M ), f4 ) if leash else None; md = np.ascontiguousarray( s.stray, f4 ) if leash else None
		bad = _s.drape( n, _q( x ), _q( v ), _q( keep[ 0 ] ), len( s.E ), _q( keep[ 1 ] ), _q( keep[ 2 ] ), _q( keep[ 3 ] ), len( sew ), _q( sew ), c( sw[ 0 ] ), c( sw[ 1 ] ), len( s.pins ), _q( keep[ 4 ] ), _q( pp ), len( s.Fw ), _q( keep[ 5 ] ), T, cn.shape[ 1 ], _q( cn ), _q( keep[ 6 ] ), _q( keep[ 7 ] ), _q( keep[ 8 ] ), sub, c( fps ), c( grav ), _q( keep[ 9 ] ), c( s.drag ), c( s.damp if damp is None else damp ), c( s.fric ), c( s.selfr if selfr is None else selfr ), _q( keep[ 10 ] ), None if sk is None else _q( sk ), None if md is None else _q( md ), None if o is None else _q( o ) ); assert bad == 0, 'cloth blew up'
		return ( x.astype( float ), v.astype( float ) ) + ( ( o, ) if out else () )
# ---- the pieces
def upper( m, girth=1.16, length=.74, sleeve=.645, slw=.42, cuff=.27, hem=None, off=.012, h=.014, open_=0., hood=False, collar=.0, neck=.0, sh=None, rib=0., ribc=0. ):  # jacket, coat, hoodie. open_: how much of the front is left open from below
	k = m.S; c = Cut( h ); J = m.J; g = girth / 4; hem = g if hem is None else hem / 4; nw = ( .078 + neck ) * k; sh = ( ( .216 if m.sex == 'm' else .192 ) if sh is None else sh ) * k; sd = .054 * k; ad = .262 * k; top = J[ 'neck' ][ 1 ] + .155 * k; zc = -.014 * k; a = .175 * ( g / .29 ); b = .30 * ( g / .29 ) * .5
	for _ in range( 30 ): cir = np.pi / 2 * np.sqrt( ( a * a + b * b ) / 2 ); a *= g / cir; b *= g / cir
	th = np.linspace( 0, np.pi / 2, 200 ); s = np.concatenate( [ [ 0 ], np.cumsum( np.hypot( np.diff( a * np.sin( th ) ), np.diff( b * np.cos( th ) ) ) ) ] )
	def wrap( sg ):  # sg 1: front, -1: back. pattern x: to the wearer's left, y: down from the neck point
		def f( P ): t = np.interp( abs( P[ :, 0 ] ), s, th ); return np.stack( [ np.sign( P[ :, 0 ] ) * a * np.sin( t ), top - P[ :, 1 ], zc + sg * ( b * np.cos( t ) + .03 ) ], 1 )
		return f
	arm = lambda y0: curve( [ ( sh, sd ), ( sh - .022 * k, sd + .09 * k ), ( sh - .018 * k, ad - .075 * k ), ( g - .035 * k, ad - .012 * k ), ( g, ad ) ] ); AH = arm( 0 ); na = int( round( leng( AH ) / h ) ); L = length * k; ns = int( round( ( L - ad ) / h ) ); nsh = max( 4, int( round( np.hypot( sh - nw, sd ) / h ) ) ); mir = lambda q: q[ ::-1 ] * ( -1, 1 ); fd = .070 * k; bd = .022 * k; tm = [ 'torso', 'head', 'lleg', 'rleg' ]
	bn = curve( [ ( -nw, 0 ), ( -nw * .55, bd * .85 ), ( 0, bd ), ( nw * .55, bd * .85 ), ( nw, 0 ) ] ); nbn = 2 * max( 4, int( round( leng( bn ) / h / 2 ) ) ); side = np.array( [ ( g, ad ), ( hem, L ) ] )
	c.piece( 'back', [ ( 'neck', bn ), ( 'shl', np.array( [ ( nw, 0 ), ( sh, sd ) ] ) ), ( 'arl', AH ), ( 'sdl', side ), ( 'hem', np.array( [ ( hem, L ), ( -hem, L ) ] ) ), ( 'sdr', mir( side ) ), ( 'arr', mir( AH ) ), ( 'shr', np.array( [ ( -sh, sd ), ( -nw, 0 ) ] ) ) ], wrap( -1 ), tm, off, rib=( length * k - .055, 1 - rib ) if rib else None, cnt=dict( neck=nbn, shl=nsh, shr=nsh, arl=na, arr=na, sdl=ns, sdr=ns ) )
	fn = curve( [ ( 0, fd ), ( nw * .55, fd * .82 ), ( nw * .95, fd * .40 ), ( nw, 0 ) ] ); nfn = max( 5, int( round( leng( fn ) / h ) ) ); cl = L - fd; no = int( round( cl * open_ / h ) ); nc = max( 1, int( round( cl * ( 1 - open_ ) / h ) ) ); ym = fd + cl * ( 1 - open_ ); lap = .012
	for q, e in ( ( 'l', 1 ), ( 'r', -1 ) ):
		ed = [ ( 'neck', fn ), ( 'sh', np.array( [ ( nw, 0 ), ( sh, sd ) ] ) ), ( 'ar', AH ), ( 'sd', side ), ( 'hem', np.array( [ ( hem, L ), ( 0, L ) ] ) ) ] + ( [ ( 'free', np.array( [ ( 0, L ), ( 0, ym ) ] ) ) ] if no else [] ) + [ ( 'mid', np.array( [ ( 0, ym if no else L ), ( 0, fd ) ] ) ) ]
		if e < 0: ed = [ ( n, mir( x ) ) for n, x in ed[ ::-1 ] ]
		c.piece( 'f' + q, ed, wrap( 1 ), tm, off, dict( neck=nfn, sh=nsh, ar=na, sd=ns, mid=nc ) | ( dict( free=no ) if no else {} ), rib=( length * k - .055, 1 - rib ) if rib else None )
	c.seam( 'back.shl', 'fl.sh', False ); c.seam( 'back.shr', 'fr.sh', False ); c.seam( 'back.sdl', 'fl.sd', False ); c.seam( 'back.sdr', 'fr.sd', False ); c.seam( 'fl.mid', 'fr.mid' )
	W_ = slw * k / 2; SL = sleeve * k; cw = cuff * k / 2; lo, hi = .02, .30  # sleeve head: as high as needed to fit the armhole
	cap = lambda ch: curve( [ ( -W_, ch ), ( -W_ * .72, ch * .80 ), ( -W_ * .34, ch * .20 ), ( 0, 0 ), ( W_ * .34, ch * .20 ), ( W_ * .72, ch * .80 ), ( W_, ch ) ], 16 )
	for _ in range( 30 ): mi = ( lo + hi ) / 2; lo, hi = ( mi, hi ) if leng( cap( mi ) ) < 2 * leng( AH ) * 1.02 else ( lo, mi )
	ch = ( lo + hi ) / 2; CP = cap( ch ); i0 = len( CP ) // 2; nl = int( round( ( SL - ch ) / h ) )
	for q, e in ( ( 'l', 1 ), ( 'r', -1 ) ):
		S0 = J[ q + 'arm' ]; d = norm( J[ q + 'hand' ] - S0 ); up = norm( np.array( ( e * d[ 1 ] * -1, e * d[ 0 ], 0. ) ) ); up = up if up[ 1 ] > 0 else -up; fw = np.array( ( 0, 0, 1. ) )
		def to3( P, S0=S0, d=d, up=up, fw=fw ): w = np.interp( P[ :, 1 ], ( ch, SL ), ( W_, cw ) ); an = P[ :, 0 ] / w * np.pi; r = w / np.pi; return S0 + d * ( P[ :, 1: ] - ch * .62 ) + ( r * np.cos( an ) )[ :, None ] * up + ( r * np.sin( an ) )[ :, None ] * fw
		# pattern x > 0 is the front half
		c.piece( 's' + q, [ ( 'cb', CP[ :i0 + 1 ] ), ( 'cf', CP[ i0: ] ), ( 'uf', np.array( [ ( W_, ch ), ( cw, SL ) ] ) ), ( 'cuff', np.array( [ ( cw, SL ), ( -cw, SL ) ] ) ), ( 'ub', np.array( [ ( -cw, SL ), ( -W_, ch ) ] ) ) ], to3, [ q + 'arm', 'torso' ], off, dict( cb=na, cf=na, uf=nl, ub=nl ), ( S0, d ), ( SL - .055, 1 - ribc ) if ribc else None )
		c.seam( 's' + q + '.uf', 's' + q + '.ub' ); c.seam( 's' + q + '.cf', 'f' + q + '.ar', e < 0 ) ; c.seam( 's' + q + '.cb', 'back.ar' + q, e > 0 )
	nk = J[ 'neck' ]; hd = J[ 'head' ]
	if hood:
		hh, dp, nl2 = .355 * k, .265 * k, leng( fn ) + leng( bn ) / 2; prof = [ ( 'nk', curve( [ ( 0, hh ), ( -nl2 * .5, hh + .018 * k ), ( -nl2, hh - .01 * k ) ] ) ), ( 'bk', curve( [ ( -nl2, hh - .01 * k ), ( -nl2 - .035 * k, hh * .62 ), ( -nl2 * .98, hh * .22 ), ( -nl2 * .66, .01 * k ), ( -.02 * k, 0 ) ] ) ), ( 'face', curve( [ ( -.02 * k, 0 ), ( .012 * k, hh * .5 ), ( 0, hh ) ] ) ) ]; nh = nfn + nbn // 2; nb = int( round( leng( prof[ 1 ][ 1 ] ) / h ) ); ho = .85
		for q, e in ( ( 'l', 1 ), ( 'r', -1 ) ):
			def to3h( P, e=e ): t = np.clip( abs( P[ :, 0 ] ) * np.where( P[ :, 0 ] * e > 0, -1, 1 ) / ( nl2 * 1.05 ), -.1, 1.2 ); return np.stack( [ e * ( .125 * k * np.sin( np.clip( t, 0, 1 ) * np.pi * .5 + .5 ) * ( 1 - .25 * np.clip( t, 0, 1 ) ) ), top + hh - P[ :, 1 ] - .055 * k + .0 * t, .115 * k - .27 * k * np.clip( t, -.1, 1.15 ) ], 1 )
			c.piece( 'h' + q, prof if e > 0 else [ ( n, mir( x ) ) for n, x in prof[ ::-1 ] ], to3h, [ 'head', 'torso' ], .016, dict( nk=nh, bk=nb ) )
		c.seam( 'hl.bk', 'hr.bk' ); bn_ = c.E[ 'back.neck' ]; c.E[ 'back.nl' ] = bn_[ nbn // 2: ]; c.E[ 'back.nr' ] = bn_[ :nbn // 2 + 1 ][ ::-1 ]
		for q, e in ( ( 'l', 1 ), ( 'r', -1 ) ): A = c.E[ 'h' + q + '.nk' ]; A = A if e > 0 else A[ ::-1 ]; B = c.E[ 'f' + q + '.neck' ]; B = B if e > 0 else B[ ::-1 ]; D = c.E[ 'back.n' + q ][ ::-1 ]; c.sew += [ ( i, j ) for i, j in zip( A, np.concatenate( [ B[ :-1 ], D ] ) ) if i != j ]
	if collar > 0:
		nl2 = leng( fn ); tl = 2 * nl2 + leng( bn ); nt = 2 * nfn + nbn; q0 = tl / 2; r = tl / 2 / np.pi
		def to3c( P ): an = P[ :, 0 ] / tl * 2 * np.pi; rr = r * ( 1 + .0 * P[ :, 1 ] ); return np.stack( [ rr * np.sin( an ) * .98, top + .012 * k + ( collar - P[ :, 1 ] ) - .05 * k * ( .5 - .5 * np.cos( an + np.pi ) ) * -1 - .045 * k, zc + .012 * k - rr * np.cos( an ) * 1.0 ], 1 )
		c.piece( 'collar', [ ( 'nk', np.array( [ ( q0, collar ), ( -q0, collar ) ] ) ), ( 'er', np.array( [ ( -q0, collar ), ( -q0 * .97, 0 ) ] ) ), ( 'top', np.array( [ ( -q0 * .97, 0 ), ( q0 * .97, 0 ) ] ) ), ( 'el', np.array( [ ( q0 * .97, 0 ), ( q0, collar ) ] ) ) ], to3c, [ 'head', 'torso' ], .010, dict( nk=nt, er=max( 2, int( collar / h ) ), el=max( 2, int( collar / h ) ) ) ); A = c.E[ 'collar.nk' ]; B = np.concatenate( [ c.E[ 'fl.neck' ][ :-1 ], c.E[ 'back.neck' ][ ::-1 ][ :-1 ], c.E[ 'fr.neck' ][ ::-1 ][ ::-1 ] ] ); c.sew += [ ( i, j ) for i, j in zip( A, B ) if i != j ]
		if open_ < .95: c.seam( 'collar.er', 'collar.el' )
	return c.done()
def trousers( m, waist=.86, hip=1.06, knee=.44, hemw=.38, off=.006, h=.014, rise=.265, inseam=None ):  # four pieces
	k = m.S; c = Cut( h ); J = m.J; hp = J[ 'lthigh' ][ 1 ]; top = hp + .125 * k; R_ = rise * k; ins = ( ( hp - .135 * k ) - .045 ) if inseam is None else inseam * k; L = top - ( hp - .135 * k ) + ins; R_ = top - ( hp - .135 * k ); w, hh = waist * k / 4, hip * k / 4; kn = R_ + ins * .48
	nw_ = int( round( w / h ) ); ns = int( round( L / h ) ); ni = int( round( ins / h ) ); nc = int( round( ( R_ + .05 ) / h ) )
	for q, e in ( ( 'l', 1 ), ( 'r', -1 ) ):
		cx = J[ q + 'thigh' ][ 0 ]
		for fb, sg, ex in ( ( 'f', 1, .045 * k ), ( 'b', -1, .085 * k ) ):  # x: from the middle line outward
			sd = curve( [ ( w, 0 ), ( hh * .99, R_ * .55 ), ( hh, R_ * .85 ), ( ( knee * k / 2 + hh ) / 2 - .0, kn ), ( ( hemw * k / 2 + hh ) / 2, L ) ] ); xk = ( hh - knee * k / 2 ) / 2; xh = ( hh - hemw * k / 2 ) / 2; inn = curve( [ ( xh, L ), ( xk, kn ), ( -ex * .45, R_ + .10 * k ), ( -ex, R_ ) ] ); cr = curve( [ ( -ex, R_ ), ( -ex * .35, R_ - .03 * k ), ( 0, R_ - .09 * k ), ( 0, R_ * .4 ), ( 0, 0 ) ] )
			def to3( P, sg=sg, e=e, cx=cx ):
				t = np.clip( P[ :, 1 ] / R_, 0, 1 ); lw = np.interp( P[ :, 1 ], ( 0, R_, kn, L ), ( hh, hh + ex, knee * k / 2, hemw * k / 2 ) ); x0 = np.interp( P[ :, 1 ], ( 0, R_, kn, L ), ( 0, -ex, xk, xh ) ); u = np.clip( ( P[ :, 0 ] - x0 ) / lw, -.05, 1.05 ); r = lw * 2 / 2 / np.pi * 1.02; an = np.pi * u  # round the leg
				legx, legz = cx * 1.0 + e * .012 - e * r * np.cos( an ), sg * ( r * np.sin( an ) + .012 ); tx = np.clip( P[ :, 0 ] / hh, 0, 1 ) * np.pi / 2; bx, bz = e * .185 * k * m.bulk ** .5 * np.sin( tx ), sg * ( .145 * k * m.bulk ** .5 * np.cos( tx ) + .015 ); s_ = t ** 3; return np.stack( [ bx * ( 1 - s_ ) + legx * s_, top - P[ :, 1 ], bz * ( 1 - s_ ) + legz * s_ - .008 ], 1 )
			ed = [ ( 'wst', np.array( [ ( 0, 0 ), ( w, 0 ) ] ) ), ( 'sd', sd ), ( 'hem', np.array( [ ( ( hemw * k / 2 + hh ) / 2, L ), ( xh, L ) ] ) ), ( 'in', inn ), ( 'cr', cr ) ]
			ed = [ ( n, x[ ::-1 ] * ( 1, 1 ) ) for n, x in ed[ ::-1 ] ] if ( e * sg ) < 0 else ed
			c.piece( fb + q, ed, to3, [ 'torso', q + 'leg' ], off, dict( wst=nw_, sd=ns, cr=nc ) | { 'in': ni }, ( ( cx * .4, 0, 0 ), ( 0, 1, 0 ) ) )
		c.seam( 'f' + q + '.sd', 'b' + q + '.sd', False if False else True ); c.seam( 'f' + q + '.in', 'b' + q + '.in' )
	c.seam( 'fl.cr', 'fr.cr' ); c.seam( 'bl.cr', 'br.cr' ); return c.done()
def waistband( m ):  # holds the trousers up
	def f( s, X ):
		c = s.c; v = np.unique( np.concatenate( [ s.id[ c.E[ q + '.wst' ] ] for q in ( 'fl', 'fr', 'bl', 'br' ) ] ) ); y = X[ v, 1 ].mean(); P = X[ v ].copy(); P[ :, 1 ] = m.J[ 'lthigh' ][ 1 ] + .118 * m.S; q = [ x for x in m.cones if x[ 0 ] in ( 'pelvis', 'belly' ) ]; cl = Clay(); cl.k = .02; [ cl.cone( a, b, r0, r1 ) for _, a, b, r0, r1 in q ]
		for _ in range( 30 ): d = cl.sdf( P )[ :, None ]; n = norm( P * ( 1, 0, 1 ) + ( 0, 0, .01 ) ); P = P + n * ( .007 - d ) * .8
		return v, [ 'belly' ] * len( v ), P
	return f
def eased( s, X, n=2, a=.45, b=-.36 ):  # takes the jitter out of a cloth and leaves its folds ( Taubin )
	from scipy.sparse import coo_matrix, diags; e = np.concatenate( [ s.E[ s.C < .01 ], s.E[ s.C < .01 ][ :, ::-1 ] ] ); m = coo_matrix( ( np.ones( len( e ) ), ( e[ :, 0 ], e[ :, 1 ] ) ), shape=( len( s.rest ), ) * 2 ).tocsr(); m = diags( 1 / np.maximum( np.asarray( m.sum( 1 ) ).ravel(), 1 ) ) @ m; Y = X.transpose( 1, 0, 2 ).reshape( len( s.rest ), -1 )
	for _ in range( n ): Y = Y + a * ( m @ Y - Y ); Y = Y + b * ( m @ Y - Y )
	return Y.reshape( len( s.rest ), len( X ), 3 ).transpose( 1, 0, 2 )
def ease_in( m, G, root, n=26 ):  # from standing with the arms out into the first frame of a movement
	T = len( root ); I = np.eye( 3 ); g = {}; u = np.linspace( 0, 1, n + 1 )[ 1:-1 ]; u = u * u * ( 3 - 2 * u )
	for k in m.names: q = Ro.from_matrix( G[ k ][ 0 ] ).as_rotvec(); g[ k ] = Ro.from_rotvec( u[ :, None ] * q ).as_matrix()
	return m.place( g, m.J[ 'pelvis' ] * ( 1 - u[ :, None ] ) + root[ 0 ] * u[ :, None ] )
def move( s, G, root, v=3.5, warm=1.35, fps=30., gust=0. ):  # carries a worn garment through one closed loop of movement: frames x points
	m = s.m; T = len( root ); a = ease_in( m, G, root ); L = m.place( dict( G ), root ); k = int( T * warm ); id_ = ( np.arange( k ) - k ) % T; cat = lambda *q: { n: np.concatenate( [ x[ n ] for x in q ] ) for n in m.names }; pre = cat( a, { n: x[ id_ ] for n, x in L.items() } ); w = ( gust, 0., -v ); X, V_ = s.go( s.X, s.V, pre, len( pre[ 'head' ] ), wind=w, out=False, fps=fps, leash=True, sub=20 ); X0 = X.copy(); r = s.go( X, V_, cat( { n: x[ -1: ] for n, x in L.items() }, L ), T + 1, wind=w, fps=fps, leash=True, sub=20 )[ 2 ][ 1: ].astype( float )
	d = X0 - r[ -1 ]; return r + d * ( np.arange( 1, T + 1 ) / T )[ :, None, None ] ** 1.5  # the end meets the beginning
