# hearth.py : lays out the light map, traces the light, cleans it, writes it for the engine.
#   python3 hearth.py <place> [rays] [texels per metre]      ->  game/world/<place>.json + .bin
import sys, time, ctypes, json, os, glob
from kit import *
import cv2
HERE = os.path.dirname( os.path.abspath( __file__ ) ); OUT = os.path.join( HERE, '..', 'game', 'world' ); os.makedirs( OUT, exist_ok=True )
L_ = ctypes.CDLL( HERE + '/forge.so' ); P_ = lambda a: a.ctypes.data_as( ctypes.c_void_p ); I = ctypes.c_int; I64 = ctypes.c_int64
MATS = json.load( open( HERE + '/../game/mats.json' ) )
PASS = { n for n, q in MATS.items() if 'pass_' in q }
def pack( charts, den, W=2048, pad=2 ):  # shelves of falling height. A chart covers n + 1 texel middles, so its rim lies on a middle
	s = np.array( [ ( max( 2, int( np.ceil( w * d * den ) ) + 1 ), max( 2, int( np.ceil( h * d * den ) ) + 1 ) ) for w, h, d in charts ], int ).reshape( -1, 2 ); turn = s[ :, 1 ] > s[ :, 0 ]; t = np.where( turn[ :, None ], s[ :, ::-1 ], s ); W = max( W, int( t[ :, 0 ].max( initial=0 ) ) + 2 * pad ); pos = np.zeros( ( len( s ), 2 ), int ); shelves = []; y = 0
	for i in np.argsort( -t[ :, 1 ], kind='stable' ):
		w, h = t[ i ] + 2 * pad
		for sh in shelves:
			if sh[ 1 ] + w <= W and h <= sh[ 2 ]: pos[ i ] = sh[ 1 ] + pad, sh[ 0 ] + pad; sh[ 1 ] += w; break
		else: shelves.append( [ y, w, h ] ); pos[ i ] = pad, y + pad; y += h
	return s, turn, pos, W, ( y + 3 ) // 4 * 4
def place( charts, s, turn, pos, L ):  # chart measures ( metres ) -> texels
	c = L[ :, 0 ].astype( int ); ch = np.array( charts, float ).reshape( -1, 3 ); u = np.clip( L[ :, 1 ] / np.maximum( ch[ c, 0 ], 1e-6 ), 0, 1 ) * ( s[ c, 0 ] - 1 ) + .5; v = np.clip( L[ :, 2 ] / np.maximum( ch[ c, 1 ], 1e-6 ), 0, 1 ) * ( s[ c, 1 ] - 1 ) + .5; t = turn[ c ]; return np.stack( [ np.where( t, v, u ) + pos[ c, 0 ], np.where( t, u, v ) + pos[ c, 1 ] ], 1 )
class Oidn:
	def __init__( s ):
		p = sorted( glob.glob( os.path.join( os.path.dirname( os.environ[ 'B' ] ), 'lib', 'libOpenImageDenoise.so.2*' ) ) )[ -1 ]; s.l = l = ctypes.CDLL( p ); v = ctypes.c_void_p; c = ctypes.c_char_p; z = ctypes.c_size_t
		l.oidnNewDevice.restype = v; l.oidnNewDevice.argtypes = [ I ]; l.oidnCommitDevice.argtypes = [ v ]; l.oidnNewFilter.restype = v; l.oidnNewFilter.argtypes = [ v, c ]; l.oidnSetSharedFilterImage.argtypes = [ v, c, v, I, z, z, z, z, z ]; l.oidnSetFilterBool.argtypes = [ v, c, ctypes.c_bool ]; l.oidnCommitFilter.argtypes = [ v ]; l.oidnExecuteFilter.argtypes = [ v ]; l.oidnGetDeviceError.argtypes = [ v, ctypes.POINTER( c ) ]; l.oidnGetDeviceError.restype = I; l.oidnReleaseFilter.argtypes = [ v ]; s.d = l.oidnNewDevice( 1 ); l.oidnCommitDevice( s.d )
	def __call__( s, im, alb, nor, hdr=True ):  # alb, nor: noise-free guides, so nothing runs over a chart's rim
		im, alb, nor = ( np.ascontiguousarray( x, f4 ) for x in ( im, alb, nor ) ); o = np.empty_like( im ); f = s.l.oidnNewFilter( s.d, b'RT' ); h, w = im.shape[ :2 ]
		for n, x in ( ( b'color', im ), ( b'albedo', alb ), ( b'normal', nor ), ( b'output', o ) ): s.l.oidnSetSharedFilterImage( f, n, P_( x ), 3, w, h, 0, 0, 0 )
		s.l.oidnSetFilterBool( f, b'hdr', hdr ); s.l.oidnSetFilterBool( f, b'cleanAux', True ); s.l.oidnCommitFilter( f ); s.l.oidnExecuteFilter( f ); e = ctypes.c_char_p(); assert s.l.oidnGetDeviceError( s.d, ctypes.byref( e ) ) == 0, e.value; s.l.oidnReleaseFilter( f ); return o
def spread( A, ok, n=6 ):  # fills the empty texels from their neighbours
	A = A.copy(); ok = ok.copy(); k = np.ones( ( 3, 3 ), f4 )
	for _ in range( n ):
		w = cv2.filter2D( ok.astype( f4 ), -1, k, borderType=cv2.BORDER_CONSTANT ); new = ( ~ok ) & ( w > 0 )
		if not new.any(): break
		for c in range( 0, A.shape[ 2 ], 4 ): q = A[ ..., c:c + 4 ]; s = cv2.filter2D( np.where( ok[ ..., None ], q, 0 ).astype( f4 ), -1, k, borderType=cv2.BORDER_CONSTANT ); s = s.reshape( q.shape ); q[ new ] = s[ new ] / w[ new ][ :, None ]
		ok |= new
	return A, ok
def bake( k, name, rays=128, den=50., outside=(), sky=( ( .0010, .0011, .0014 ), ( .0030, .0027, .0024 ) ), bounces=4, gap=.125, probes=(), spl=24, log=print, extra=None, weld=0, dim=2e-4 ):
	t0 = time.time(); say = lambda *a: log( f'{ time.time() - t0:6.1f} s ', *a ); rn = { r: i for i, r in enumerate( sorted( { q[ 'room' ] for q in k.out } | { l[ 'room' ] for l in k.lights } ) ) }; den_ = json.load( open( HERE + '/prints.json' ) ); pr = lin( cv2.resize( cv2.imread( HERE + '/../game/tex/print_a.png' ), ( 1024, 1024 ), interpolation=cv2.INTER_AREA )[ ..., 2::-1 ] / 255. )
	s, turn, pos, W, HH = pack( k.charts, den ); say( f'light map { W } x { HH }, { ( s[ :, 0 ] * s[ :, 1 ] ).sum() / ( W * HH ):.0%} used' )
	P, F_, alb, tv, tuv, tr, fl, trn, Nl = [], [], [], [], [], [], [], [], []; vp, vn, vr = [], [], []; nv = 0
	for q in k.out:
		m = MATS[ q[ 'mat' ] ]; F = q[ 'F' ]; n = len( F ); p = q[ 'P' ]; P.append( p[ F ].reshape( -1, 9 ) ); Nl.append( q[ 'N' ][ F ].reshape( -1, 9 ) )
		if m[ 'kind' ] in ( 'print', 'screen' ) and q[ 'mat' ] != 'screenoff': u = q[ 'U' ][ F ].mean( 1 ); a = pr[ np.clip( ( u[ :, 1 ] * 1024 ).astype( int ), 0, 1023 ), np.clip( ( u[ :, 0 ] * 1024 ).astype( int ), 0, 1023 ) ]
		elif m[ 'kind' ] == 'glow': a = np.tile( m[ 'alb' ], ( n, 1 ) )
		else: a = np.asarray( m[ 'alb' ] ) * q[ 'C' ][ F ][ :, :, :3 ].mean( 1 )
		if m[ 'metal' ]: a = a * .85
		alb.append( np.clip( a, .01, .88 ) ); tr.append( np.full( n, rn[ q[ 'room' ] ] ) ); pas = 'pass_' in m; soft_ = q.get( 'thing' ) is not None and k.things[ q[ 'thing' ] ][ 'way' ] == 'cloth'  # a curtain moves: it must not leave its shadow on the wall
		fl.append( np.full( n, 2 if pas or soft_ else ( 5 if m.get( 'thru' ) else 0 ) ) ); trn.append( np.full( n, .92 if soft_ else m.get( 'pass_', m.get( 'thru', 0 ) ) ) )
		if q[ 'L' ] is None: tv.append( F + nv ); tuv.append( np.zeros( ( n, 6 ) ) ); vp.append( p if q[ 'R' ] is None else q[ 'R' ] ); vn.append( q[ 'N' ] ); vr.append( np.full( len( p ), rn[ q[ 'room' ] ] ) ); q[ 'r0' ] = nv; nv += len( p )
		else: t = place( k.charts, s, turn, pos, q[ 'L' ] ); q[ 'lt' ] = t.astype( f4 ); tv.append( np.full( ( n, 3 ), -1 ) ); tuv.append( t[ F ].reshape( -1, 6 ) )
	P, Nl, alb, tuv = ( np.concatenate( x ).astype( f4 ) for x in ( P, Nl, alb, tuv ) ); tv, tr, fl = ( np.concatenate( x ).astype( np.int32 ) for x in ( tv, tr, fl ) ); trn = np.concatenate( trn ).astype( f4 ); nt = len( P )
	# texels
	big = np.flatnonzero( tv[ :, 0 ] < 0 ); tri = np.full( ( HH, W ), -1, np.int32 ); tp, tn = np.zeros( ( HH, W, 3 ), f4 ), np.zeros( ( HH, W, 3 ), f4 ); a, b, c = ( np.ascontiguousarray( x[ big ] ) for x in ( tuv, P, Nl ) ); L_.raster( I64( len( big ) ), P_( a ), P_( b ), P_( c ), I( W ), I( HH ), P_( tri ), P_( tp ), P_( tn ) ); ok = tri >= 0; nx = int( ok.sum() ); atlas = np.full( ( HH, W ), -1, np.int32 ); atlas[ ok ] = nv + np.arange( nx )
	rp = np.concatenate( vp + [ tp[ ok ] ] ).astype( f4 ); rnn = np.concatenate( vn + [ tn[ ok ] ] ).astype( f4 ); rroom = np.concatenate( vr + [ tr[ big ][ tri[ ok ] ] ] ).astype( np.int32 ); kind = np.concatenate( [ np.ones( nv ), np.zeros( nx ) ] ).astype( np.int32 )
	# probes: a lattice in every room, for whatever moves
	grids = []
	for r, lo, hi in probes: lo, hi = np.array( lo, float ), np.array( hi, float ); n = np.maximum( 2, np.round( ( hi - lo ) / gap ).astype( int ) + 1 ); ax = [ np.linspace( lo[ i ] + .03, hi[ i ] - .03, n[ i ] ) for i in range( 3 ) ]; g = np.stack( np.meshgrid( ax[ 2 ], ax[ 1 ], ax[ 0 ], indexing='ij' ), -1 )[ ..., ::-1 ]; grids.append( dict( room=r, lo=( lo + .03 ).tolist(), hi=( hi - .03 ).tolist(), n=n.tolist(), at=len( rp ) ) ); m = n.prod(); rp = np.concatenate( [ rp, g.reshape( -1, 3 ).astype( f4 ) ] ); rnn = np.concatenate( [ rnn, np.tile( np.array( ( 0, 1, 0 ), f4 ), ( m, 1 ) ) ] ); rroom = np.concatenate( [ rroom, np.full( m, rn.get( r, rn.get( 'out', 0 ) ), np.int32 ) ] ); kind = np.concatenate( [ kind, np.full( m, 2, np.int32 ) ] )
	nr = len( rp ); Li, Lf = [], []
	for l in k.lights + list( outside ):
		out = l.get( 'out', False )
		if l[ 'lumen' ] < .05: continue
		sh = l[ 'shape' ]; cone = l[ 'dir' ] is not None and l[ 'cone' ] < 179; area = sh != 'ball'; ca = np.cos( np.radians( l[ 'cone' ] ) ) if cone else -1.; I0 = l[ 'lumen' ] / 100 / ( np.pi if area else 2 * np.pi * ( 1 - ca ) if cone else 4 * np.pi ); col = np.array( l[ 'color' ] ) * I0; d = l[ 'dir' ] or ( 0, -1, 0 ); co = ca; ci = np.cos( np.radians( l[ 'cone' ] * .78 ) ) if cone else -2.
		Lf.append( [ *l[ 'pos' ], *col, *d, l[ 'size' ] if not area else 0., ci if not area else 0., co, *( sh if area else ( 0, 0 ) ), *l.get( 'ux', ( 1, 0, 0 ) ), *l.get( 'uy', ( 0, 0, 1 ) ) ] ); Li.append( [ rn.get( l[ 'room' ], -1 ), 0 if out else 1, 1 if l[ 'kind' ] in ( 'key', 'area' ) else 0 ] )
	Lf = np.array( Lf, f4 ).reshape( -1, 20 ); Li = np.array( Li, np.int32 ).reshape( -1, 3 ); sk = np.array( sky, f4 ).ravel(); E, Rr, ao, shut = np.zeros( ( nr, 9 ), f4 ), np.zeros( ( nr, 9 ), f4 ), np.zeros( nr, f4 ), np.zeros( nr, f4 ); tv = np.ascontiguousarray( tv ); say( f'{ nt } triangles, { nv } corners, { nx } texels, { nr - nv - nx } probes, { len( Lf ) } lights' )
	raw = os.environ[ 'W' ] + f'/{ name }_raw.npz'
	if '--again' in sys.argv and os.path.exists( raw ): z = np.load( raw ); E, Rr, ao, shut = z[ 'E' ], z[ 'R' ], z[ 'ao' ], z[ 'D' ]; assert len( E ) == nr, 'the place has changed: trace again'
	else:
		u = np.arange( nv ); keep = u
		if weld: _, keep, u = np.unique( np.concatenate( [ np.round( rp[ :nv ] / weld ), np.round( rnn[ :nv ] * 5 ) + 900 ], 1 ).astype( np.int64 ) @ np.array( [ 1, 1000003, 1000006000009, 7919, 104729 * 7, 15485863 ] ), return_index=True, return_inverse=True ); u = u.ravel(); say( f'{ len( keep ) } of { nv } corners differ' )
		cu = nv - len( keep ); pick = lambda a: np.ascontiguousarray( np.concatenate( [ a[ :nv ][ keep ], a[ nv: ] ] ) ); rp_, rnn_, rroom_, kind_ = pick( rp ), pick( rnn ), pick( rroom ), pick( kind ); tv_ = np.ascontiguousarray( np.where( tv >= 0, u[ np.maximum( tv, 0 ) ], -1 ).astype( np.int32 ) ); atlas_ = np.ascontiguousarray( np.where( atlas >= 0, atlas - cu, -1 ).astype( np.int32 ) ); m = nr - cu; E_, R__, ao_, sh_ = np.zeros( ( m, 9 ), f4 ), np.zeros( ( m, 9 ), f4 ), np.zeros( m, f4 ), np.zeros( m, f4 )
		L_.dim( ctypes.c_float( dim ) ); L_.bake( I64( nt ), P_( P ), P_( alb ), P_( tv_ ), P_( tuv ), P_( tr ), P_( fl ), P_( trn ), I( W ), I( HH ), P_( atlas_ ), I64( m ), P_( rp_ ), P_( rnn_ ), P_( rroom_ ), P_( kind_ ), I( len( Lf ) ), P_( Lf ), P_( Li ), P_( sk ), I( spl ), I( max( min( 16, rays ), rays // 4 ) ), I( rays ), I( bounces ), P_( E_ ), P_( R__ ), P_( ao_ ), P_( sh_ ) )
		back = lambda a: np.concatenate( [ a[ :len( keep ) ][ u ], a[ len( keep ): ] ] ); E, Rr, ao, shut = back( E_ ), back( R__ ), back( ao_ ), back( sh_ ); np.savez( raw, E=E, R=Rr, ao=ao, D=shut )
	say( 'light traced' ); assert np.isfinite( E ).all() and np.isfinite( Rr ).all()
	# clean the map
	im = np.zeros( ( HH, W, 9 ), f4 ); dr = np.zeros( ( HH, W, 9 ), f4 ); q = slice( nv, nv + nx ); good = ok.copy(); good[ ok ] = ao[ q ] >= 0; im[ ok ] = E[ q ]; dr[ ok ] = Rr[ q ]; im, g2 = spread( im, good, 8 ); dr, _ = spread( dr, good, 8 ); od = Oidn(); ga = np.full( ( HH, W, 3 ), .5, f4 )
	for i, ( x, y ) in enumerate( pos ): w, h = ( s[ i ][ ::-1 ] if turn[ i ] else s[ i ] ); ga[ y - 1:y + h + 1, x - 1:x + w + 1 ] = np.random.default_rng( i ).uniform( .25, .85, 3 )
	gn, _ = spread( np.concatenate( [ tn, tn[ ..., :1 ] ], 2 ), ok, 2 ); gn = gn[ ..., :3 ]; mx = [ max( 1e-6, float( np.percentile( im[ ok ][ :, i * 3:i * 3 + 3 ], 99 ) ) ) for i in range( 3 ) ]; cl = [ od( im[ ..., i * 3:i * 3 + 3 ] / mx[ i ], ga, gn ) * mx[ i ] for i in range( 3 ) ]; w = [ np.clip( od( dr[ ..., i * 3:i * 3 + 3 ] * .5 + .5, ga, gn, False ) * 2 - 1, -1, 1 ) for i in range( 3 ) ]; im = np.concatenate( cl, 2 ); dr = np.concatenate( w, 2 ); im, _ = spread( im, ok & g2, 3 ); dr, _ = spread( dr, ok & g2, 3 ); im = np.maximum( im, 0 )
	from scipy.ndimage import gaussian_filter1d
	for i, ( x, y ) in enumerate( pos ):   # a strip of a few texels gives the cleaner nothing to go by: its light is evened out along its length
		w, h = ( s[ i ][ ::-1 ] if turn[ i ] else s[ i ] ); th = min( w, h )
		if th > 9 or max( w, h ) < 12: continue
		c = ( slice( y, y + h ), slice( x, x + w ) ); ax = 0 if h > w else 1; g = ( ok & g2 )[ c ].astype( f4 )[ ..., None ]; r = 5. if th < 6 else 3.; m_ = np.maximum( gaussian_filter1d( g, r, axis=ax, mode='nearest' ), 1e-3 )
		for A in ( im, dr ): A[ c ] = np.where( g > 0, gaussian_filter1d( A[ c ] * g, r, axis=ax, mode='nearest' ) / m_, A[ c ] )
	sh = np.zeros( ( HH, W, 4 ), f4 ); sh[ ok ] = shut[ q ][ :, None ]; sh, _ = spread( sh, good, 8 ); sh = cv2.GaussianBlur( sh[ ..., 0 ], ( 0, 0 ), .8 ); say( 'cleaned' )
	# corners: a corner inside something borrows from its neighbours, then noise is smoothed over the skin
	from scipy.sparse import coo_matrix
	F = np.concatenate( [ q[ 'F' ] + q[ 'r0' ] for q in k.out if q[ 'L' ] is None ] ); i = F[ :, [ 0, 1, 2 ] ].ravel(); j = F[ :, [ 1, 2, 0 ] ].ravel(); key = np.round( np.concatenate( [ rp[ :nv ] * 5e3, rnn[ :nv ] * 20 ], 1 ) ).astype( np.int64 ); _, u = np.unique( key @ np.array( [ 1, 100003, 10000600009, 7919, 611953, 15485863 ] ), return_inverse=True ); u = u.ravel(); m = u.max() + 1; cnt = np.bincount( u, minlength=m ); mean = lambda A: np.stack( [ np.bincount( u, A[ :, c ], m ) for c in range( A.shape[ 1 ] ) ], 1 ) / cnt[ :, None ]; X = np.concatenate( [ E[ :nv ], Rr[ :nv ], shut[ :nv, None ] ], 1 ).astype( float ); valid = ( np.bincount( u, ( ao[ :nv ] >= 0 ).astype( float ), m ) > 0 ).astype( float ); X = mean( X * ( ao[ :nv, None ] >= 0 ) ) / np.maximum( np.bincount( u, ( ao[ :nv ] >= 0 ).astype( float ), m ) / cnt, 1e-9 )[ :, None ]; n_ = mean( rnn[ :nv ].astype( float ) ); n_ /= np.maximum( np.linalg.norm( n_, axis=1, keepdims=True ), 1e-9 ); a_, b_ = u[ i ], u[ j ]; ww = np.clip( ( n_[ a_ ] * n_[ b_ ] ).sum( 1 ), 0, 1 ) ** 8 + 1e-4; A = coo_matrix( ( np.concatenate( [ ww, ww ] ), ( np.concatenate( [ a_, b_ ] ), np.concatenate( [ b_, a_ ] ) ) ), shape=( m, m ) ).tocsr(); X[ valid == 0 ] = 0
	for it in range( 24 ):
		bad = valid == 0
		if not bad.any(): break
		wv = A @ valid; Y = A @ ( X * valid[ :, None ] ); t = bad & ( wv > 0 )
		if not t.any(): break
		X[ t ] = Y[ t ] / wv[ t ][ :, None ]; valid[ t ] = 1
	for it in range( 2 ): X = ( X * 1. + ( A @ X ) * ( 1. / np.maximum( A.sum( 1 ), 1e-9 ) ).A if False else ( X + np.asarray( ( A @ X ) / np.maximum( np.asarray( A.sum( 1 ) ), 1e-9 ) ) ) / 2 )
	X = X[ u ].astype( f4 ); say( f'corners smoothed, { ( ao[ :nv ] < 0 ).mean():.1%} were buried' )
	for g in grids:
		n = g[ 'n' ]; m = int( np.prod( n ) ); sl = slice( g[ 'at' ], g[ 'at' ] + m ); A = np.concatenate( [ E[ sl ], Rr[ sl ] ], 1 ).reshape( n[ 2 ], n[ 1 ], n[ 0 ], 18 ).astype( float ); o = ( ao[ sl ] >= 0 ).reshape( n[ 2 ], n[ 1 ], n[ 0 ] )
		for it in range( 40 ):
			if o.all(): break
			S_ = np.zeros_like( A ); C_ = np.zeros( o.shape )
			for ax in range( 3 ):
				for d in ( 1, -1 ): oo = np.roll( o, d, ax ).copy(); ix = [ slice( None ) ] * 3; ix[ ax ] = 0 if d == 1 else -1; oo[ tuple( ix ) ] = False; S_ += np.roll( A, d, ax ) * oo[ ..., None ]; C_ += oo
			t = ~o & ( C_ > 0 )
			if not t.any(): break
			A[ t ] = S_[ t ] / C_[ t ][ :, None ]; o = o | t
		g[ 'data' ] = A.astype( f4 )
	say( 'done' ); return dict( skye=float( np.mean( sky[ 0 ] ) * np.pi ), W=W, H=HH, im=im, dr=dr, sh=sh, X=X, grids=grids, rooms=rn, ok=ok )
Y_ = np.array( ( .2126, .7152, .0722 ) )
def one_dir( X ):  # three layers -> one common direction, weighed by their brightness
	l = np.stack( [ X[ ..., i * 3:i * 3 + 3 ] @ Y_ for i in range( 3 ) ], -1 ); d = sum( X[ ..., 9 + i * 3:12 + i * 3 ] * l[ ..., i:i + 1 ] for i in range( 3 ) ); return d / np.maximum( l.sum( -1, keepdims=True ), 1e-9 )
def merge( L ):  # pieces of one thing that follow each other in a skin
	o = []
	for q in L:
		if o and o[ -1 ][ 0 ] == q[ 0 ] and o[ -1 ][ 1 ] + o[ -1 ][ 2 ] == q[ 1 ]: o[ -1 ][ 2 ] += q[ 2 ]; o[ -1 ][ 4 ] += q[ 4 ]
		else: o.append( list( q ) )
	return o
def write( k, B, name ):  # joins the parts by room and stuff
	groups = {}; whole = lambda i: i is not None and k.things[ i ][ 'way' ] in ( 'cloth', 'hang' ); own_ = lambda q: q.get( 'thing' ) if whole( q.get( 'thing' ) ) else -1; parts = {}
	for q in k.out: groups.setdefault( ( q[ 'room' ], q[ 'mat' ], q[ 'L' ] is not None, -1 if q[ 'dyn' ] is None else q[ 'dyn' ], -1 if q[ 'lamp' ] is None else q[ 'lamp' ], q.get( 'chunk', 0 ), q.get( 'fine', 0 ), own_( q ) ), [] ).append( q )
	blob, off, surf = [], 0, []
	def put( a ): nonlocal off; a = np.ascontiguousarray( a ); blob.append( a.tobytes() ); o = off; off += a.nbytes; pad = -off % 16; blob.append( b'\0' * pad ); off += pad; return [ o, a.nbytes ]
	for ( room, mat, lm, dyn, lp, ch, fi, own ), qs in groups.items():
		n = 0; F = []; f0 = 0; qs.sort( key=lambda q: -1 if q.get( 'thing' ) is None else q.get( 'thing' ) )
		for q in qs:
			if q.get( 'thing' ) is not None: parts.setdefault( q.get( 'thing' ), [] ).append( [ len( surf ), n, len( q[ 'P' ] ), f0, len( q[ 'F' ] ) ] )
			f0 += len( q[ 'F' ] ); F.append( q[ 'F' ][ :, ::-1 ] + n ); n += len( q[ 'P' ] )
		c = lambda key: np.concatenate( [ q[ key ] for q in qs ] ); P = c( 'P' ); N, Tn = c( 'N' ), c( 'T' )
		if dyn >= 0: m = k.marks[ dyn ]; X = np.array( m[ 'x' ] ); Z = np.array( m[ 'z' ] ); Yv = np.cross( Z, X ) if abs( np.dot( np.cross( Z, X ), ( 0, 1, 0 ) ) ) > .5 else np.array( ( 0, 1., 0 ) ); Yv = np.array( ( 0, 1., 0 ) ); A = np.stack( [ np.cross( Yv, Z ), Yv, Z ] ); P = ( ( P - m[ 'pos' ] ) @ A.T ).astype( f4 ); N = ( N @ A.T ).astype( f4 ); Tn = np.concatenate( [ Tn[ :, :3 ] @ A.T, Tn[ :, 3: ] ], 1 ).astype( f4 )
		u = c( 'U' ); u = u - ( 0 if MATS[ mat ][ 'kind' ] in ( 'print', 'screen', 'pane' ) else np.floor( u.min( 0 ) ) ) ; d = dict( room=room, mat=mat, dyn=dyn, lamp=lp, fine=fi, own=own, n=int( n ), tris=int( sum( len( f ) for f in F ) ), P=put( P ), N=put( N ), T=put( Tn ), U=put( u.astype( f4 ) ), C=put( np.concatenate( [ np.sqrt( np.clip( c( 'C' )[ :, :3 ], 0, 1 ) ), np.clip( c( 'C' )[ :, 3: ], 0, 1 ) ], 1 ).astype( f4 ) ), F=put( np.concatenate( F ).astype( np.int32 ) ), lo=P.min( 0 ).tolist(), hi=P.max( 0 ).tolist() )
		if own >= 0 and all( 'G' in q for q in qs ): d[ 'G' ] = put( c( 'G' ).astype( f4 ) )
		if lm: d[ 'L' ] = put( ( np.concatenate( [ q[ 'lt' ] for q in qs ] ) / ( B[ 'W' ], B[ 'H' ] ) ).astype( f4 ) )
		else:
			X = np.concatenate( [ B[ 'X' ][ q[ 'r0' ]:q[ 'r0' ] + len( q[ 'P' ] ) ] for q in qs ] ); r = one_dir( X )
			d[ 'c3' ] = put( np.clip( np.stack( [ X[ :, 18 ] ] + [ 0 * X[ :, 18 ] ] * 3, 1 ) * 255 + .5, 0, 255 ).astype( np.uint8 ) )
			for i in range( 3 ): d[ f'c{ i }' ] = put( np.concatenate( [ X[ :, i * 3:i * 3 + 3 ], r[ :, i:i + 1 ] ], 1 ).astype( np.float16 ) )
		surf.append( d )
	A = lambda x: np.concatenate( [ x, np.ones( x.shape[ :-1 ] + ( 1, ), f4 ) ], -1 ); lmap = dict( w=B[ 'W' ], h=B[ 'H' ], c=[ put( A( np.minimum( B[ 'im' ][ ..., i * 3:i * 3 + 3 ], 6e4 ) ).astype( np.float16 ) ) for i in range( 3 ) ], d=[ put( np.clip( np.concatenate( [ B[ 'dr' ][ ..., i * 3:i * 3 + 3 ] * .5 + .5, B[ 'sh' ][ ..., None ] ], -1 ) * 255 + .5, 0, 255 ).astype( np.uint8 ) ) for i in range( 3 ) ] ); gr = []
	for g in B[ 'grids' ]: X = g[ 'data' ]; r = one_dir( X ); gr.append( { a: g[ a ] for a in ( 'room', 'lo', 'hi', 'n' ) } | { 'c': [ put( np.concatenate( [ X[ ..., i * 3:i * 3 + 3 ], r[ ..., i:i + 1 ] ], -1 ).astype( np.float16 ) ) for i in range( 3 ) ] } )
	things = []
	for i, t in enumerate( k.things ):
		mine = [ q for q in k.out if q.get( 'thing' ) == i ]
		if not mine: things.append( None ); continue
		P = np.concatenate( [ q[ 'P' ] for q in mine ] ).astype( float ); lo, hi = P.min( 0 ), P.max( 0 ); mid = ( lo + hi ) / 2; H = []
		if t[ 'way' ] != 'cloth':
			hard = [ q for q in mine if q[ 'mat' ] not in ( 'leaf', 'lace', 'liquid' ) ] or mine
			sets = [ np.concatenate( [ q[ 'P' ] for q in hard ] ) ] if t[ 'hull' ] == 'one' else [ q[ 'P' ] for q in hard ] if t[ 'hull' ] == 'parts' else [ np.concatenate( [ q[ 'P' ] for q in hard if q[ 'mat' ] in ( 'clay', 'glaze', 'soil' ) ] ) ]
			if len( sets ) > 14: sets = sorted( sets, key=lambda p: -np.linalg.norm( np.ptp( p, 0 ) ) )[ :14 ]
			for p in sets:
				p = np.asarray( p, float ) - mid; d = max( .0015, np.ptp( p, 0 ).max() * .035 ); p = np.unique( np.round( p / d ) * d, axis=0 ) if len( p ) > 60 else p
				try:
					from scipy.spatial import ConvexHull; p = p[ ConvexHull( p + np.random.default_rng( 1 ).normal( 0, 1e-5, p.shape ) ).vertices ]
				except Exception: pass
				H.append( put( p.astype( f4 ) ) )
		lamp = next( ( q[ 'lamp' ] for q in mine if q[ 'lamp' ] is not None ), -1 ); things.append( { a: b for a, b in t.items() if a not in ( 'M', 'lamp', 'hull' ) } | dict( lo=lo.tolist(), hi=hi.tolist(), hulls=H, parts=merge( parts.get( i, [] ) ), lamp=lamp, top=[ float( v ) for v in P[ P[ :, 1 ].argmax() ] ], pose=np.round( t[ 'M' ][ :3 ].T.ravel(), 5 ).tolist() ) )
	print( sum( t is not None for t in things ), 'loose things' )
	js = dict( things=things, name=name, skye=B.get( 'skye', .0044 ), surf=surf, lm=lmap, probes=gr, lights=k.lights, marks=k.marks, col=[ dict( room=r, m=np.round( m[ :3 ].T.ravel(), 5 ).tolist(), d=np.asarray( d ).tolist(), dyn=-1 if y is None else y ) for r, m, d, y in k.col ] )
	open( f'{ OUT }/{ name }.bin', 'wb' ).write( b''.join( blob ) ); json.dump( js, open( f'{ OUT }/{ name }.json', 'w' ), default=float ); print( f'{ name }: { len( surf ) } surfaces, { sum( d[ "tris" ] for d in surf ) } triangles, { off / 1e6:.0f} MB' )
