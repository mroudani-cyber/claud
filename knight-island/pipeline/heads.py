# heads.py <folder with the two .glb as they came out of Blender, and strands_<who>.npz from the grooms> [who] : both heads made anew.
#   skin mesh four times as fine, twenty moves of the face, hair from the real grooms as fine ribbons, beard and brows grown hair by hair; roots.npz tells face_tex.py where hair stands.
import sys; from headlib import *; from scipy.ndimage import gaussian_filter1d as g1
S = sys.argv[ 1 ]; H = os.path.dirname( os.path.abspath( __file__ ) ); WHO = sys.argv[ 2: ] or [ 'knight', 'wife' ]; nz = lambda a: a / ( np.linalg.norm( a, axis=-1, keepdims=True ) + 1e-9 )
sm = lambda a, b, x: ( lambda t: t * t * ( 3 - 2 * t ) )( np.clip( ( x - a ) / ( b - a ), 0, 1 ) )
def even( P, k, soft=0., crowd=1. ):  # the same curve in k even steps
	if soft: Q = g1( P, soft, axis=1, mode='nearest' ); Q += ( P[ :, :1 ] - Q[ :, :1 ] ); P = Q
	from scipy.interpolate import CubicSpline; n = P.shape[ 1 ]; m = max( n * 3, 48 ); R = CubicSpline( np.linspace( 0, 1, n ), P, axis=1 )( np.linspace( 0, 1, m ) ); L = np.concatenate( [ np.zeros( ( len( P ), 1 ) ), np.cumsum( np.linalg.norm( np.diff( R, axis=1 ), axis=2 ), 1 ) ], 1 ); L /= L[ :, -1: ] + 1e-12; t = np.linspace( 0, 1, k ) ** crowd; o = np.empty( ( len( P ), k, 3 ) )
	for i in range( len( P ) ): x = np.interp( t, L[ i ], np.arange( m ) ); a = np.minimum( x.astype( int ), m - 2 ); f = ( x - a )[ :, None ]; o[ i ] = R[ i, a ] * ( 1 - f ) + R[ i, a + 1 ] * f
	return o
def strips():  # the picture of hair is 4096 across: 4 dense strips, 8 half dense, 8 of three hairs, 8 single hairs. See hair_tex.py
	o = {}; x = 0
	for k, n, w in ( ( 'dense', 4, 400 ), ( 'mid', 8, 160 ), ( 'few', 8, 80 ), ( 'one', 8, 40 ) ): o[ k ] = [ ( ( x + i * w + 3 ) / 4096, ( x + ( i + 1 ) * w - 3 ) / 4096 ) for i in range( n ) ]; x += n * w
	return o
ST = strips()
class Hair:
	def __init__( s ): s.V, s.N, s.U, s.C, s.F, s.R, s.D, s.n = [], [], [], [], [], [], [], 0
	def add( s, P, w, out, kind, r, cols=2, roll=.3, taper=.35, arch=.25, v1=1. ):  # P: N x k x 3 ; w: N widths ; out: which way is out, N x k x 3
		n, k = P.shape[ :2 ]; T = nz( np.gradient( P, axis=1 ) ); o = nz( out - T * ( out * T ).sum( 2, keepdims=True ) ); a = r.normal( 0, roll, ( n, 1, 1 ) ); sd = np.cross( T, o ); sd, o = sd * np.cos( a ) + o * np.sin( a ), o * np.cos( a ) - sd * np.sin( a ); t = np.concatenate( [ np.zeros( ( n, 1 ) ), np.cumsum( np.linalg.norm( np.diff( P, axis=1 ), axis=2 ), 1 ) ], 1 ); t = ( t / ( t[ :, -1: ] + 1e-9 ) )[ ..., None ]; W = ( w[ :, None, None ] * .5 ) * ( 1 - ( 1 - taper ) * sm( .72, 1., t ) ) * ( .5 + .5 * sm( 0, .14, t ) )
		st = np.array( ST[ kind ] )[ r.integers( len( ST[ kind ] ), size=n ) ]; fl = r.random( n ) < .5; st[ fl ] = st[ fl ][ :, ::-1 ]; x = np.linspace( -1, 1, cols ); V = P[ :, :, None ] + sd[ :, :, None ] * ( W[ :, :, None ] * x[ None, None, :, None ] ) - o[ :, :, None ] * ( W[ :, :, None ] * ( x[ None, None, :, None ] ** 2 ) * arch ); N = nz( out[ :, :, None ] + sd[ :, :, None ] * x[ None, None, :, None ] * .35 )
		U = np.empty( ( n, k, cols, 2 ) ); U[ ..., 0 ] = st[ :, None, :1 ] + ( st[ :, None, 1: ] - st[ :, None, :1 ] ) * ( x * .5 + .5 )[ None, None ]; U[ ..., 1 ] = t[ ..., 0 ][ :, :, None ] * v1; C = np.empty( ( n, k, cols, 4 ) ); C[ ..., 0 ] = r.normal( .5, .16, n )[ :, None, None ]; C[ ..., 1 ] = t[ ..., 0 ][ :, :, None ]; C[ ..., 2 ] = 1; C[ ..., 3 ] = r.random( n )[ :, None, None ]
		H_ = np.zeros( ( n, k, cols, 2 ) ); H_[ ..., 0 ] = W * x[ None, None ] * np.where( fl, -1, 1 )[ :, None, None ]; s.D.append( H_.reshape( -1, 2 ) )  # how far from the middle of the hair, along the picture's u: the shader never lets it get thinner than a pixel
		i = np.arange( n * k * cols ).reshape( n, k, cols ) + s.n; a, b, c, d = i[ :, :-1, :-1 ], i[ :, :-1, 1: ], i[ :, 1:, 1: ], i[ :, 1:, :-1 ]; s.F.append( np.stack( [ np.stack( [ a, b, c ], -1 ), np.stack( [ a, c, d ], -1 ) ], -2 ).reshape( -1, 3 ) ); s.V.append( V.reshape( -1, 3 ) ); s.N.append( N.reshape( -1, 3 ) ); s.U.append( U.reshape( -1, 2 ) ); s.C.append( C.reshape( -1, 4 ) ); s.R.append( np.repeat( np.arange( n ), k * cols ) ); s.n += n * k * cols
	def all( s ): return [ np.concatenate( x ) for x in ( s.V, s.N, s.U, s.C, s.F, s.D ) ]
def shade( V, O, tree, per ):  # how much hair lies between a point and the air
	q = tree.query_ball_point( V + O * .0065, .0062, return_length=True, workers=-1 ).astype( float ); return .16 + .84 * np.exp( -q / per )
glob = {}
for who in WHO:
	g = Glb( f'{ S }/{ who }.glb' ); out = Out( g ); J = g.j; me = { m[ 'name' ]: m for m in J[ 'meshes' ] }; mat = { m[ 'name' ]: i for i, m in enumerate( J[ 'materials' ] ) }; acc = lambda m, a: g.acc( m[ 'primitives' ][ 0 ][ 'attributes' ][ a ] ); r = np.random.default_rng( 7 ); kn = who == 'knight'
	i = next( i for i, n in enumerate( J[ 'nodes' ] ) if n[ 'name' ] == 'head' ); hp = g.mats()[ i ][ :3, 3 ]; jn = [ J[ 'nodes' ][ k ][ 'name' ] for k in J[ 'skins' ][ 0 ][ 'joints' ] ]; hj = jn.index( 'head' )
	# ---- skin
	m = me[ 'head_' if kn else 'body_' ]; P = acc( m, 'POSITION' ); uv = acc( m, 'TEXCOORD_0' ); F = g.acc( m[ 'primitives' ][ 0 ][ 'indices' ] ).astype( int ).reshape( -1, 3 ); jo = acc( m, 'JOINTS_0' ).astype( int ); we = acc( m, 'WEIGHTS_0' ); full = np.zeros( ( len( P ), len( jn ) ) ); [ np.add.at( full, ( np.arange( len( P ) ), jo[ :, q ] ), we[ :, q ] ) for q in range( 4 ) ]
	if not kn:  # hands and what the gown shows stay a mesh of their own
		top = ( P[ F ][ :, :, 1 ].min( 1 ) > 1.335 ) & ( abs( P[ F ][ :, :, 0 ] ).max( 1 ) < .16 ); rest_ = F[ ~top ]; u, x = np.unique( rest_, return_inverse=True ); N0 = acc( m, 'NORMAL' ); body = out.mesh( 'body_', m[ 'primitives' ][ 0 ][ 'material' ], P[ u ], N0[ u ], uv[ u ], x.reshape( -1, 3 ), jo[ u ], we[ u ], acc( m, 'COLOR_0' )[ u ] ); u, x = np.unique( F[ top ], return_inverse=True ); P, uv, full, F = P[ u ], uv[ u ], full[ u ], x.reshape( -1, 3 )
	flip = lambda q: np.stack( [ q[ :, 0 ], 1 - q[ :, 1 ] ], 1 ); I, W, _ = on_base( flip( uv ) ); X = { k: ( d[ I ] * W[ ..., None ] ).sum( 1 ) for k, d in D.items() }
	for d in X.values(): d[ np.linalg.norm( d, axis=1 ) < 2e-5 ] = 0
	for k_, w_ in ( dict( inner=1.75, down=1.6, up_l=1.35, up_r=1.35, sad=1.25 ) if kn else dict( inner=1.35, down=1.15, sad=1.2 ) ).items(): X[ k_ ] = X[ k_ ] * w_; D[ k_ ] = D[ k_ ] * w_  # a heavy brow and a beard hide half of what the muscles do
	P = P + X[ 'press' ] * ( .16 if kn else .30 ); P0 = P; X0 = X;  # lips that meet all the way to the corners
	P, F, ( uv, full ), X = finer( P, F, [ uv, full ], X ); G = weld( P ); N = normals( P, F, G ); T_ = { k: ( d, normals( P + d, F, G ) - N ) for k, d in X.items() }
	o = np.argsort( -full, 1 )[ :, :4 ]; we = np.take_along_axis( full, o, 1 ); we /= we.sum( 1, keepdims=True ); hd = out.mesh( 'head_', m[ 'primitives' ][ 0 ][ 'material' ], P, N, uv, F, o, we, np.ones( ( len( P ), 4 ) ), T_ ); print( who, 'skin', len( P ), len( F ), 'moved by rounding', round( float( np.linalg.norm( P[ :len( P0 ) ] - P0, axis=1 ).max() * 1000 ), 3 ), 'mm' )
	# points all over the skin, to find the place under anything
	A = np.linalg.norm( np.cross( P[ F[ :, 1 ] ] - P[ F[ :, 0 ] ], P[ F[ :, 2 ] ] - P[ F[ :, 0 ] ] ), axis=1 ); f = r.choice( len( F ), 700000, p=A / A.sum() ); b = r.random( ( len( f ), 2 ) ); q = b.sum( 1 ) > 1; b[ q ] = 1 - b[ q ]; b = np.concatenate( [ 1 - b.sum( 1, keepdims=True ), b ], 1 ); on = lambda a: ( a[ F[ f ] ] * b[ ..., None ] ).sum( 1 ); sp, sn, su = on( P ), nz( on( N ) ), on( uv ); tr = cKDTree( sp )
	fx, fy = 1 - ( su[ :, 1 ] - .34 ) / .34, ( su[ :, 0 ] - .66 ) / .34; fx = 1 - ( su[ :, 1 ] - .34 ) / .34 - .479; face = ( fy > 0 ) & ( abs( fx ) < .52 )  # the picture of the face stood upright, middle at 0
	# ---- hair
	Z = np.load( f'{ S }/strands_{ who }.npz' ); n = Z[ 'Hair|n' ][ 0 ]; R = Z[ 'Hair|p' ].reshape( -1, n, 3 ); R = R[ ( Z[ 'Hair|n' ] == n ).nonzero()[ 0 ] ]; bh = Z[ 'hp' ]
	if kn: R = ( R - bh ) * .97 + np.array( ( 0, -hp[ 2 ], hp[ 1 ] ) )
	R = np.stack( [ R[ ..., 0 ], R[ ..., 2 ], -R[ ..., 1 ] ], -1 ); R = R[ r.permutation( len( R ) ) ]; cen = hp + ( 0, .085, .0 )
	if not kn:  # her forehead was high: the front of the hair starts lower, and each strand finds its old way within a third of its length
		o_ = R[ :, 0 ]; mid_ = sp[ ( abs( fx ) < .012 ) & ( abs( fy - .43 ) < .012 ) ].mean( 0 ); v_ = o_ - mid_; far_ = np.linalg.norm( v_, axis=1 ); an = np.degrees( np.arctan2( v_[ :, 1 ], v_[ :, 0 ] ) ); up_ = ( an > -5 ) & ( an < 185 ) & ( v_[ :, 2 ] > -.10 ); bin_ = np.arange( -5, 186, 5 ); lim = np.array( [ np.percentile( far_[ up_ & ( abs( an - a ) < 5 ) ], 1.5 ) if ( up_ & ( abs( an - a ) < 5 ) ).sum() > 30 else np.nan for a in bin_ ] ); ok_ = ~np.isnan( lim ); lim = g1( np.interp( bin_, bin_[ ok_ ], lim[ ok_ ] ), 1.2, mode='nearest' ); s_ = far_ - np.interp( an, bin_, lim )
		w_ = up_ * sm( .055, .0, s_ ) * sm( -5, 25, an ) * sm( 185, 155, an ); wob = .0016 * ( np.sin( an * .21 + 1 ) + np.sin( an * .47 + 2.2 ) * .8 ) + r.normal( 0, .0016, len( R ) ); d_, q_ = tr.query( o_ ); nn_ = sn[ q_ ]; go = nz( -v_ ); go = nz( go - nn_ * ( go * nn_ ).sum( 1, keepdims=True ) ); d2, q2 = tr.query( o_ + go * ( ( .017 + wob ) * w_ )[ :, None ] ); by = np.where( ( w_ > .01 )[ :, None ], sp[ q2 ] - sp[ q_ ], 0 ); t_ = np.linspace( 0, 1, R.shape[ 1 ] )[ None, :, None ]; R = R + by[ :, None ] * ( 1 - sm( 0, .40, t_ ) ); print( 'hairline', int( ( w_ > .5 ).sum() ), 'roots lower by mm', round( float( np.linalg.norm( by[ w_ > .5 ], axis=1 ).mean() * 1000 ), 1 ), 'was at mm from the middle', ( lim[ ::4 ] * 1000 ).round().tolist() )
	def outw( p ): d = p - cen; low = sm( .0, -.10, d[ ..., 1 ] ); d = d.copy(); d[ ..., 1 ] *= 1 - low; return nz( d )
	k = 17 if not kn else 12; Q = even( R[ :24000 ], k, 1.6 if not kn else 1.1, 1.45 if not kn else 1.15 ); dn, at = tr.query( Q[ :, 0 ] ); print( who, 'hair', len( R ), 'root to skin mm', np.percentile( dn * 1000, ( 50, 95 ) ).round( 1 ), 'long', np.percentile( np.linalg.norm( np.diff( Q, axis=1 ), axis=2 ).sum( 1 ), ( 5, 50, 95 ) ).round( 3 ) )
	# none of it runs through the skin
	d, i_ = tr.query( Q.reshape( -1, 3 ), workers=-1 ); inside = ( ( Q.reshape( -1, 3 ) - sp[ i_ ] ) * sn[ i_ ] ).sum( 1 ); lift = np.where( ( d < .03 ) & ( Q.reshape( -1, 3 )[ :, 1 ] > hp[ 1 ] - .06 ), np.maximum( 0, .0009 - inside ), 0 ); Q = ( Q.reshape( -1, 3 ) + sn[ i_ ] * lift[ :, None ] ).reshape( Q.shape ); Q[ :, 2: ] = g1( Q, .9, axis=1, mode='nearest' )[ :, 2: ]
	if not kn:  # nor does the straight piece between two points of it: the lowest middle lifts both its ends
		for _ in range( 4 ):
			for e_ in ( Q[ :, 1:-1 ], ( Q[ :, :-1 ] + Q[ :, 1: ] ) * .5 ):
				m_ = e_.shape[ 1 ]; d, i_ = tr.query( e_.reshape( -1, 3 ), workers=-1 ); h_ = ( ( e_.reshape( -1, 3 ) - sp[ i_ ] ) * sn[ i_ ] ).sum( 1 ); l_ = np.where( ( d < .03 ) & ( e_.reshape( -1, 3 )[ :, 1 ] > hp[ 1 ] + .02 ), np.maximum( 0, .0022 - h_ ), 0 ).reshape( -1, m_ ); v_ = sn[ i_ ].reshape( -1, m_, 3 ) * l_[ ..., None ]
				if m_ == k - 2: Q[ :, 1:-1 ] += v_
				else: a_ = np.zeros_like( Q ); a_[ :, 1:-1 ] = np.where( ( l_[ :, :-1 ] > l_[ :, 1: ] )[ ..., None ], v_[ :, :-1 ], v_[ :, 1: ] ); Q += a_
	tree = cKDTree( Q[ ::2 ].reshape( -1, 3 ) ); mid = ( tree.query_ball_point( Q[ :, k // 3 ] + outw( Q[ :, k // 3 ] ) * .0065, .0062, return_length=True, workers=-1 ) ); order = np.argsort( mid )  # outermost first
	near, far, fine = Hair(), Hair(), Hair(); inner = r.permutation( order[ len( order ) // 3: ] ); outer = r.permutation( order[ :len( order ) * 2 // 3 ] ); every = r.permutation( len( Q ) ); a_, b_, c_ = ( 1500, 4600, 3400 ) if not kn else ( 1700, 6200, 5200 ); u_ = 1. if not kn else .8
	near.add( Q[ inner[ :a_ ] ], r.uniform( .006, .009, a_ ) * u_, outw( Q[ inner[ :a_ ] ] ), 'dense', r, 3, .12 ); near.add( Q[ every[ :b_ ] ], r.uniform( .0019, .0034, b_ ) * u_, outw( Q[ every[ :b_ ] ] ), 'mid', r, 2, .30 ); fine.add( Q[ outer[ :c_ ] ], r.uniform( .0007, .0013, c_ ), outw( Q[ outer[ :c_ ] ] ), 'few', r, 2, .5 if not kn else .3 )
	fl = Q[ outer[ -260: ] ].copy(); t = np.linspace( 0, 1, k )[ None, :, None ]; fl += outw( fl ) * ( t ** 1.5 * r.uniform( .002, .008, ( 260, 1, 1 ) ) ) + sum( np.sin( t * q_ + r.uniform( 0, 6.3, ( 260, 1, 3 ) ) ) * r.normal( 0, .0030 / q_ ** .5, ( 260, 1, 3 ) ) for q_ in ( 2., 4.5 ) ) * t; fine.add( even( fl, k, 1. ), np.full( 260, .0005 ), outw( fl ), 'one', r, 2, 1. )  # some always stand off
	hl = np.where( dn < .02 )[ 0 ]; nb_ = cKDTree( Q[ :, 0 ] ).query_ball_point( Q[ :, 0 ], .006, return_length=True ); edge = np.where( nb_ < np.percentile( nb_, 50 ) * .62 )[ 0 ]; edge = r.choice( edge, 2200 if not kn else 1300 ); short = R[ edge ]; short = even( short, 24 )[ :, :12 ]; L_ = np.linalg.norm( np.diff( short, axis=1 ), axis=2 ).sum( 1 ); cut = np.clip( r.uniform( .008, .026, len( edge ) ) / np.maximum( L_, 1e-3 ), 0, 1 ); sh = np.stack( [ even( short[ i ][ None ], 40 )[ 0 ][ :max( 6, int( 40 * cut[ i ] ) ) ][ np.linspace( 0, max( 6, int( 40 * cut[ i ] ) ) - 1, 6 ).astype( int ) ] for i in range( len( edge ) ) ] ); sh = sh + ( sn[ at[ edge ] ] * .0008 )[ :, None ]; off_ = r.normal( 0, .0022, ( len( edge ), 1, 3 ) ); sh += off_ * np.linspace( 1, .2, 6 )[ None, :, None ]; d_, q_ = tr.query( sh.reshape( -1, 3 ) ); hi_ = ( ( sh.reshape( -1, 3 ) - sp[ q_ ] ) * sn[ q_ ] ).sum( 1 ); sh = ( sh.reshape( -1, 3 ) + sn[ q_ ] * ( np.clip( hi_, .0004, .0035 ) - hi_ )[ :, None ] ).reshape( sh.shape ); fine.add( sh, r.uniform( .0003, .0008, len( edge ) ), np.repeat( sn[ at[ edge ] ][ :, None ], 6, 1 ), 'few', r, 2, .3 ); fine.C[ -1 ][ :, 1 ] *= .22  # and at the edge it begins thin
	kf = 9 if not kn else 7; Qf = even( Q, kf ); far.add( Qf[ inner[ :700 ] ], r.uniform( .010, .015, 700 ) * u_, outw( Qf[ inner[ :700 ] ] ), 'dense', r, 3, .1 ); far.add( Qf[ outer[ :900 ] ], r.uniform( .005, .009, 900 ) * u_, outw( Qf[ outer[ :900 ] ] ), 'mid', r, 2, .25 )
	old = me[ 'hair_' ]; oP = acc( old, 'POSITION' ); oj = acc( old, 'JOINTS_0' ).astype( int ); ow = acc( old, 'WEIGHTS_0' ); oF = np.zeros( ( len( oP ), len( jn ) ), np.float32 ); [ np.add.at( oF, ( np.arange( len( oP ) ), oj[ :, q ] ), ow[ :, q ] ) for q in range( 4 ) ]; ot = cKDTree( oP ); new = []
	for nm, h in ( ( 'hair_', near ), ( 'hairfar_', far ), ( 'hairfine_', fine ) ):
		V, Nn, U, C, Fh, Dh = h.all(); ao = shade( V, outw( V ), tree, 34. if not kn else 40. ); C[ :, 2 ] = ao
		if kn: jj = np.zeros( ( len( V ), 4 ), int ); jj[ :, 0 ] = hj; ww = np.zeros( ( len( V ), 4 ) ); ww[ :, 0 ] = 1
		else: d, i_ = ot.query( V, k=28, workers=-1 ); q = 1 / ( d + 1.2e-2 ) ** 2; q /= q.sum( 1, keepdims=True ); fw = np.concatenate( [ np.einsum( 'nkj,nk->nj', oF[ i_[ z:z + 20000 ] ], q[ z:z + 20000 ].astype( np.float32 ) ) for z in range( 0, len( V ), 20000 ) ] ); jj = np.argsort( -fw, 1 )[ :, :4 ]; ww = np.take_along_axis( fw, jj, 1 ); ww /= ww.sum( 1, keepdims=True )
		new.append( out.mesh( nm, mat[ 'hair' ], V, Nn, U, Fh, jj, ww, C, None, Dh ) ); print( who, nm, len( V ), 'points', len( Fh ), 'triangles, shade', np.percentile( ao, ( 5, 50, 95 ) ).round( 2 ) )
	# ---- what grows on a moving face: roots by the picture of the face stood upright (x from the middle, y down, 1 = the whole picture)
	def grow( den, count, ln, dirv, up, wd, kind, seg, bend, seed ):
		rr = np.random.default_rng( seed ); w = np.where( face, den( fx, fy ), 0 ); i = rr.choice( len( sp ), count, replace=False, p=w / w.sum() ); x, y = fx[ i ], fy[ i ]; n_ = sn[ i ]; L = ln( x, y ) * rr.uniform( .72, 1.2, count ); d = dirv( x, y ) + rr.normal( 0, .16, ( count, 3 ) ); d = nz( d - n_ * ( d * n_ ).sum( 1, keepdims=True ) ); a = up( x, y ) * rr.uniform( .75, 1.25, count ); c = nz( d * np.cos( a )[ :, None ] + n_ * np.sin( a )[ :, None ] ); t = np.linspace( 0, 1, seg + 1 )[ None, :, None ]; cv = bend * rr.uniform( .5, 1.5, ( count, 1, 1 ) ); p = sp[ i ][ :, None ] - n_[ :, None ] * .0004 + L[ :, None, None ] * ( c[ :, None ] * t + ( d - n_ * .25 )[ :, None ] * cv * t * t )
		h = Hair(); h.add( p, wd * rr.uniform( .8, 1.25, count ), np.repeat( n_[ :, None ], seg + 1, 1 ), kind, rr, 2, .6, .5, 0. ); V, Nn, U, C, Fh, Dh = h.all(); ri = np.repeat( i, ( seg + 1 ) * 2 ); C[ :, 2 ] = .45 + .55 * C[ :, 1 ]; fr = F[ f[ ri ] ]; bb = b[ ri ]; fw = ( full[ fr ] * bb[ ..., None ] ).sum( 1 ); jj = np.argsort( -fw, 1 )[ :, :4 ]; ww = np.take_along_axis( fw, jj, 1 ); ww /= ww.sum( 1, keepdims=True ); tg = {}
		for k_, d_ in X.items():
			q = ( d_[ fr ] * bb[ ..., None ] ).sum( 1 )
			if np.linalg.norm( q, axis=1 ).max() > 4e-4: tg[ k_ ] = ( q, np.zeros_like( q ) )
		return V, Nn, U, C, Fh, jj, ww, tg, i, Dh
	gs = lambda x, y, cx, cy, sx, sy: np.exp( -( ( x - cx ) / sx ) ** 2 - ( ( y - cy ) / sy ) ** 2 ); ax = np.abs; roots = {}
	if kn:
		from heads_map import beard, beard_len, brow
		sgn = lambda x: np.tanh( x * 60 ); V3 = lambda x, y, z: np.stack( np.broadcast_arrays( x, y, z ), 1 ).astype( float )
		def bdir( x, y ): mo = beard( x, y, 'lip' ); ch = sm( .10, .02, ax( x ) ) * sm( .77, .81, y ); s_ = sgn( x ); return V3( s_ * ( .75 * mo - .10 * ( 1 - mo ) ), -1. + .2 * ch, .42 * ( 1 - mo ) + .3 * ch )
		B_ = grow( lambda x, y: beard( x, y ), 13000, lambda x, y: beard_len( x, y ), bdir, lambda x, y: .42 + .25 * sm( .14, .03, ax( x ) ), .00030, 'one', 2, .22, 11 ); roots[ 'beard' ] = B_[ 8 ]; new.append( out.mesh( 'beard_', mat[ 'hair' ], *B_[ :3 ], B_[ 4 ], B_[ 5 ], B_[ 6 ], B_[ 3 ], B_[ 7 ], B_[ 9 ] ) ); print( 'beard', len( B_[ 0 ] ), list( B_[ 7 ] ) )
	from heads_map import brow
	def wdir( x, y ): s_ = np.sign( x ); t = ( ax( x ) - .045 ) / .15; return np.stack( [ s_ * ( .25 + 1.0 * sm( -.05, .35, t ) ), .95 * sm( .45, -.05, t ) - .38 * sm( .55, 1., t ) + ( y < brow( ax( x ), None, who, 'mid' ) ) * -.25 + .1, 0 * x ], 1 )
	W_ = grow( lambda x, y: brow( ax( x ), y, who ), 1250 if kn else 1000, lambda x, y: ( .0078 if kn else .0064 ) * ( .7 + .3 * sm( .04, .09, ax( x ) ) ), wdir, lambda x, y: .10 + 0 * x, .00022 if kn else .00017, 'one', 3, .10, 13 ); roots[ 'brow' ] = W_[ 8 ]; new.append( out.mesh( 'brows_', mat[ 'hair' ], *W_[ :3 ], W_[ 4 ], W_[ 5 ], W_[ 6 ], W_[ 3 ], W_[ 7 ], W_[ 9 ] ) ); print( 'brows', len( W_[ 0 ] ), list( W_[ 7 ] ) )
	rt = np.empty( ( 24000, 4, 3 ) ); L_ = np.linalg.norm( np.diff( R[ :24000 ], axis=1 ), axis=2 ).sum( 1 ); fi = even( R[ :24000 ], 60 ); ln_ = r.uniform( .006, .014, 24000 ) / L_ * 59
	for i in range( 4 ): x = np.minimum( ln_ * i / 3, 58.9 ); a = x.astype( int ); rt[ :, i ] = fi[ np.arange( 24000 ), a ] + ( fi[ np.arange( 24000 ), a + 1 ] - fi[ np.arange( 24000 ), a ] ) * ( x - a )[ :, None ]
	d, q = tr.query( rt.reshape( -1, 3 ), workers=-1 ); np.savez( f'{ S }/roots_{ who }.npz', scalp=su[ q ].reshape( -1, 4, 2 ), **{ k_: su[ v ] for k_, v in roots.items() } )
	# ---- lashes and teeth: the new moves
	for nm in ( 'lashes_', 'teeth_' ):
		m = me[ nm ]; p = m[ 'primitives' ][ 0 ]; Pm = acc( m, 'POSITION' ); um = flip( acc( m, 'TEXCOORD_0' ) ); Fm = g.acc( p[ 'indices' ] ).astype( int ).reshape( -1, 3 )
		if nm == 'lashes_': I, W = fitted( 'eyelashes', 'eyelashes01', um ); Xm = { k_: ( d_[ I ] * W[ ..., None ] ).sum( 1 ) for k_, d_ in D.items() if k_ in ( 'blink_l', 'blink_r', 'widen', 'squint' ) }
		else:  # what the old 'open' did to the teeth is still right
			Xm = { 'open': g.acc( p[ 'targets' ][ m[ 'extras' ][ 'targetNames' ].index( 'open' ) ][ 'POSITION' ] ) }
		zf = Pm[ :, 2 ].max(); dim = np.ones( ( len( Pm ), 4 ) ); dim[ :, 0 ] = .10 + .90 * np.exp( -np.maximum( zf - Pm[ :, 2 ] - .002, 0 ) / .013 )  # little light gets to the back of a mouth
		Gm = weld( Pm ); Nm = normals( Pm, Fm, Gm ); J[ 'meshes' ][ J[ 'meshes' ].index( m ) ] = nw = out.mesh( nm, p[ 'material' ], Pm, Nm, acc( m, 'TEXCOORD_0' ), Fm, acc( m, 'JOINTS_0' ).astype( int ), acc( m, 'WEIGHTS_0' ), dim if nm == 'teeth_' else acc( m, 'COLOR_0' ), { k_: ( d_, normals( Pm + d_, Fm, Gm ) - Nm ) for k_, d_ in Xm.items() } ); me[ nm ] = nw
	# ---- put in place
	Ms = J[ 'meshes' ]; Ms[ Ms.index( me[ 'head_' if kn else 'body_' ] ) ] = hd; Ms[ Ms.index( old ) ] = new[ 0 ]; add = new[ 1: ] + ( [] if kn else [ body ] ); nodes = J[ 'nodes' ]; hn = next( n_ for n_ in nodes if n_[ 'name' ] == 'hair_' ); par = next( n_ for n_ in nodes if nodes.index( hn ) in n_.get( 'children', [] ) )
	for n_ in nodes:
		if n_[ 'name' ] == 'body_': n_[ 'name' ] = 'head_'
	if 'brow_' in me: q = Ms.index( me[ 'brow_' ] ); b_ = next( x for x in add if x[ 'name' ] == 'brows_' ); add.remove( b_ ); Ms[ q ] = b_; next( n_ for n_ in nodes if n_.get( 'mesh' ) == q )[ 'name' ] = 'brows_'
	for x in add: Ms.append( x ); q = { k_: v for k_, v in hn.items() if k_ != 'children' }; q.update( name=x[ 'name' ], mesh=len( Ms ) - 1 ); nodes.append( q ); par[ 'children' ].append( len( nodes ) - 1 )
	e = me[ 'eyes_' ]; ep, eu, ef = acc( e, 'POSITION' ), acc( e, 'TEXCOORD_0' ), g.acc( e[ 'primitives' ][ 0 ][ 'indices' ] ).astype( int ).reshape( -1, 3 )
	for s_, nm in ( ( 1, 'left' ), ( -1, 'right' ) ): q = ( ep[ :, 0 ] * s_ > 0 ) & ( ep[ :, 2 ] > ep[ :, 2 ].max() - .006 ); A_ = np.linalg.lstsq( np.c_[ ep[ q ][ :, :2 ], np.ones( q.sum() ) ], eu[ q ], rcond=None )[ 0 ]; print( who, 'eye', nm, 'middle uv', eu[ q ][ ep[ q ][ :, 2 ].argmax() ].round( 3 ), 'uv per metre', A_[ :2 ].round( 1 ).tolist() )
	out.save( f'{ H }/../game/chars/{ who }.glb' ); print( who, os.path.getsize( f'{ H }/../game/chars/{ who }.glb' ) // 1024, 'KB' )
