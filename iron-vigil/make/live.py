# live.py : bodies and weapons the engine moves itself, joint by joint ( no recorded movement ) -> game/folk/<name>.json .bin     python3 live.py vigil|rifle|pistol|trooper
from knight import *
import time
from limbs import POSE
G_ = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '..', 'game', 'folk' )
fl = lambda x: np.asarray( x, float ).round( 6 ).tolist()
def joints( m, c ):  # the fifteen finger joints of the left hand: where they turn, round what, and the way each bone runs at rest. x of the hand's measure looks out of the palm
	a = rad( APOSE ); B3 = np.stack( [ np.array( ( -np.cos( a ), -np.sin( a ), 0 ) ), np.array( ( np.sin( a ), -np.cos( a ), 0 ) ), ( 0, 0, 1. ) ], 0 ); to = lambda Q: ( Q * m.S / 1000 ) @ B3 + m.J[ 'lhand' ]; co = [ np.array( x[ 4:12 ], float ) for x in c.q if x[ 0 ] == 1 ]; sg_ = co[ 6:21 ]; o = []
	for i in range( 5 ):
		seg = sg_[ i * 3:i * 3 + 3 ]; d0 = norm( seg[ 0 ][ 3:6 ] - seg[ 0 ][ :3 ] ); ax = norm( np.cross( d0, ( 1., 0, 0 ) ) ) if i < 4 else norm( np.cross( d0, norm( np.array( ( .55, .45, -.62 ) ) ) ) ); o.append( [ dict( p=fl( to( x[ :3 ] ) ), ax=fl( ax @ B3 ), d=fl( norm( x[ 3:6 ] - x[ :3 ] ) @ B3 ), l=float( np.linalg.norm( x[ 3:6 ] - x[ :3 ] ) * m.S / 1000 ), r=float( x[ 6 ] * m.S / 1000 ) ) for x in seg ] )
	return o, sg_
def finger_skin( c, q, sg_ ):  # which joints carry the glove: ( bone, second bone, share )
	pal = [ np.array( x[ 4:12 ], float ) for x in c.q if x[ 0 ] == 1 ][ :6 ]; n = len( q ); A = np.full( n, -1 ); B = np.full( n, -1 ); w = np.zeros( n ); best = np.full( n, 1e9 )
	def dist( x ): a, b, r0, r1 = x[ :3 ], x[ 3:6 ], x[ 6 ], x[ 7 ]; ba = b - a; l = np.linalg.norm( ba ); t = ( q - a ) @ ba / l; u = np.clip( t / l, 0, 1 ); return np.linalg.norm( q - a - u[ :, None ] * ba, axis=1 ) - ( r0 + ( r1 - r0 ) * u ), t, l
	for x in pal: best = np.minimum( best, dist( x )[ 0 ] + 1.0 )
	for i in range( 5 ):
		for j in range( 3 ):
			d, t, l = dist( sg_[ i * 3 + j ] ); on = d < best; best = np.where( on, d, best ); k = i * 3 + j; R0 = 13. if j == 0 else 7.; prev = np.where( t < R0, .5 * ( 1 - np.clip( t / R0, -1, 1 ) ), 0 ) if True else 0; nxt = np.where( l - t < 7., .5 * ( 1 - np.clip( ( l - t ) / 7., 0, 1 ) ), 0 ) if j < 2 else np.zeros( n )
			A = np.where( on, k, A ); use = prev >= nxt; B = np.where( on, np.where( use, k - 1 if j else -1, k + 1 ), B ); w = np.where( on, np.where( use, np.clip( prev, 0, .999 ), nxt ), w )
	return A, B, w
def write( name, groups, js, B=None ):  # groups: per level { mat: [ ( P, N, uv, C, F, bone, bone2 + share, open ) ] }
	B = bytearray() if B is None else B
	def put( a ):
		while len( B ) % 16: B.append( 0 )
		o = len( B ); b = np.ascontiguousarray( a ).tobytes(); B.extend( b ); return [ o, len( b ) ]
	for key, gr in groups.items():
		js[ key ] = []; tri_ = 0
		for ( mat, dye ), ps in gr.items():
			k = 0; F = []
			for p in ps: F.append( p[ 4 ] + k ); k += len( p[ 0 ] )
			F = np.concatenate( F ); tri_ += len( F ); C = np.concatenate( [ np.broadcast_to( p[ 3 ], p[ 0 ].shape ) for p in ps ] ); c = lambda i, d: np.concatenate( [ np.asarray( p[ i ], float ).reshape( len( p[ 0 ] ), -1 ) for p in ps ] ).astype( f4 )
			js[ key ].append( dict( mat=mat, dye=dye, n=k, P=put( c( 0, 3 ) ), N=put( c( 1, 3 ) ), U=put( c( 2, 2 ) ), C=put( np.concatenate( [ np.sqrt( np.clip( C, 0, 1 ) ), np.concatenate( [ np.broadcast_to( p[ 7 ], ( len( p[ 0 ] ), ) ) for p in ps ] )[ :, None ] ], 1 ).astype( f4 ) if mat != 'visorline' else np.broadcast_to( np.array( ( .62, .86, 1., .285 ), f4 ), ( k, 4 ) ) ), F=put( F[ :, [ 0, 2, 1 ] ].astype( np.int32 ) ), I=put( np.concatenate( [ np.stack( [ p[ 5 ], p[ 6 ] ], 1 ) for p in ps ] ).astype( f4 ) ) ) )
		print( name, key, tri_, 'triangles' )
	js[ 'count' ] = 1; js[ 'clips' ] = { 'live': dict( T=1, h=1, w=1, fps=30., v=0., loop=True, lo=[ -1.6, -1.2, -1.6 ], hi=[ 1.6, 2.6, 1.6 ], p=[ 0, 0 ] ) }; js[ 'name' ] = name; js[ 'rig' ] = True; js[ 'live' ] = True; open( f'{ G_ }/{ name }.bin', 'wb' ).write( B ); json.dump( js, open( f'{ G_ }/{ name }.json', 'w' ) ); print( name, len( B ) / 1e6, 'MB', len( js[ 'bones' ] ), 'bones' )
def body_of( m, s, idx, js ):  # what the engine needs to know to move it
	js.update( J={ n: fl( p ) for n, p in m.J.items() }, par=m.par, names=m.names, H=m.H, S=m.S ); ex = []
	for n, x_ in ( s.extra.items() if s is not None else () ):
		if x_ is None: continue
		at, a, b, f, fn = x_
		for q in ( 'l', 'r' ) if n[ 0 ] == '#' else ( '', ): nm = n.replace( '#', q ); ex.append( [ nm, fl( np.asarray( at ) * ( ( -1 if q == 'r' else 1 ), 1, 1 ) ), a if a in m.J else q + a, b if b in m.J else q + b, float( f ), fn or '' ] )
	js[ 'extra' ] = ex
def wear( m, s, un, idx, nb, js, gs, tr ):  # what the contact solver moves: cloth of one piece, and a file that tells it all it must know
	import cling, scarf; from folk import opened; t0 = time.time(); B, by, _ = cling.dressed( m, s, un, idx, nb ); print( 'fields', round( time.time() - t0, 1 ) ); X, _, dl, dw = scarf.make( m, B, nb + 2, idx ); np.savez( cling.HERE + '/scarf.npz', X=X.astype( f4 ), dl=dl, dw=dw ); C = cling.cloths( m, s, B, idx ); cling.pairs( B ); raw = B.bytes( nb + 2 ); open( f'{ G_ }/vigil.cling', 'wb' ).write( raw ); js[ 'cling' ] = dict( guns=[ 'rifle', 'pistol' ], bodies=B.names, loose=[ 'bld0' if n == 'sword' else n for n, o in zip( B.names, B.bodies ) if o[ 'free' ] ], pairs=[ [ B.names[ a ], B.names[ b ] ] for a, b, *_ in B.pairs ], bones=nb ); js[ 'cloths' ] = [ c[ 'name' ] for c in C ]; S = cling.Sim( raw, nb + 2 ); print( 'fallen', round( time.time() - t0, 1 ), len( raw ) / 1e6, 'MB', len( B.names ), 'bodies', len( B.pairs ), 'pairs', [ ( c[ 'name' ], len( c[ 'P' ] ), c[ 'nodes' ] ) for c in C ] )
	S.step( dt=0 ); M = [ S.mesh( i ) for i in range( len( C ) ) ]; tr = np.concatenate( [ tr ] + [ p[ c[ 'F' ] ].astype( float ) for ( p, _ ), c in zip( M, C ) ] ); k = idx( 'loose' )
	for ( P, N ), c in zip( M, C ): P, N = P.astype( float ), N.astype( float ); o = np.maximum( opened( tr, P + N * .003, N, 64, .20 ), opened( tr, P - N * .003, -N, 64, .20 ) ); gs[ 'cloth_' + c[ 'name' ] ] = { ( c[ 'mat' ], 0 ): [ [ P, N, c[ 'U' ], c[ 'C' ], c[ 'F' ], np.full( len( P ), float( k ) ), np.full( len( P ), float( k ) ), np.clip( o * 1.1, 0, 1 ), False ] ] }
	print( 'worn', round( time.time() - t0, 1 ) )
def vigil():
	bones = {}; idx = lambda n: bones.setdefault( n, len( bones ) ); gs = {}; js = {}; from folk import opened
	for low, key in ( ( False, 'parts' ), ( True, 'far' ) ):
		m, s, ( q, n, f, uv, w, hq ) = build( low, True ); n = smooth( q, f ); [ idx( b ) for b in m.names ]; P_, N_, F_, c = hand( 'half', 'm', 1.6, .06 ); jo, sg_ = joints( m, c ); [ idx( f'{ a }f{ i }{ j }' ) for a in 'lr' for i in range( 5 ) for j in range( 3 ) ]; gr = {}
		for p in s.parts:
			if not low and p[ 'name' ].startswith( ( 'scarf', 'sc0_', 'sc1_', 'coat' ) ): continue   # near by they are real cloth, see below
			b = np.full( len( p[ 'P' ] ), idx( p[ 'bone' ] ), float ); b2 = b * 0
			if isinstance( p.get( 'W' ), tuple ) and p[ 'W' ][ 0 ] == 'pair': b = np.array( [ idx( x ) for x in p[ 'W' ][ 1 ] ], float ); b2 = np.array( [ idx( x ) for x in p[ 'W' ][ 2 ] ] ) + np.clip( p[ 'W' ][ 3 ], 0, .999 )
			elif isinstance( p.get( 'W' ), tuple ): A, B, k = finger_skin( p[ 'W' ][ 1 ], p[ 'W' ][ 2 ], sg_ ); sd = p[ 'bone' ][ 0 ]; h = idx( sd + 'hand' ); o = idx( sd + 'f00' ); b = np.where( A < 0, h, o + A ).astype( float ); b2 = np.where( B < 0, h, o + B ) + np.clip( k, 0, .999 ) * ( A >= 0 ); y_ = np.asarray( p[ 'W' ][ 2 ] )[ :, 1 ]; ws = ( A < 0 ) & ( y_ < 10 ); b2 = np.where( ws, idx( sd + 'fore' ) + np.clip( ( 10 - y_ ) / 26, 0, .999 ), b2 )  # behind the wrist the glove goes with the forearm, into the cuff

			elif isinstance( p.get( 'W' ), str ) and p[ 'W' ] == 'toe' or p[ 'name' ][ :4 ] == 'boot': sd = p[ 'bone' ][ 0 ]; z = m.J[ sd + 'toe' ][ 2 ]; k = np.clip( ( p[ 'P' ][ :, 2 ] - z + .035 ) / .055, 0, 1 ); b2 = idx( sd + 'toe' ) + k * .998
			gr.setdefault( ( p[ 'mat' ], 7 if p[ 'mat' ] in ( 'plate', 'etched', 'visorglass', 'visorline' ) else 0 ), [] ).append( [ p[ 'P' ], p[ 'N' ] if p[ 'N' ] is not None else smooth( p[ 'P' ], p[ 'F' ] ), p[ 'uv' ], p[ 'C' ], p[ 'F' ], b, b2, 1., p[ 'bone' ][ :2 ] == 'sw' ] )
		o = np.argsort( -w, 1 )[ :, :2 ]; w1 = np.take_along_axis( w, o, 1 ); w1 = w1 / w1.sum( 1, keepdims=True ); mp = np.array( [ idx( b ) for b in m.names ] ); gr.setdefault( ( 'cordura', 0 ), [] ).append( [ q, n, uv, np.asarray( COAT ) * ( .45 + .75 * hq )[ :, None ], f, mp[ o[ :, 0 ] ].astype( float ), mp[ o[ :, 1 ] ] + np.clip( w1[ :, 1 ], 0, .5 ) * .998, 1., False ] )
		al = [ p for ps in gr.values() for p in ps ]; tr = np.concatenate( [ p[ 0 ][ p[ 4 ] ] for p in al if not p[ 8 ] ] )
		for p in al: p[ 7 ] = 1. if p[ 8 ] else np.clip( opened( tr, p[ 0 ], p[ 1 ], 96, .22 ) * 1.06, 0, 1 )
		gs[ key ] = gr
		if not low: S, M0, U0, tr0 = s, m, ( q, n, f, w ), tr
	idx( 'loose' ); names = len( bones ); wear( M0, S, U0, idx, names, js, gs, tr0 ); body_of( M0, S, idx, js ); js[ 'fingers' ] = jo; js[ 'chains' ] = S.chains; js[ 'etch' ] = dict( tex='knight_b', size=float( S.sheet.size ) ); js[ 'restflex' ] = np.array( POSE[ 'half' ], float )[ :, :3 ].ravel().tolist(); js[ 'bones' ] = list( bones ); write( 'vigil', gs, js )
def upright( q, o ): nn, u0 = q[ 'n' ], q[ 'up' ]; v = np.array( ( 0, 1., 0 ) ) - nn * nn[ 1 ]; v = norm( v ); an = np.arctan2( np.cross( u0, v ) @ nn, u0 @ v ) * min( 1, o * 2.2 ) * ( o > 0 ); Q = np.eye( 4 ); Q[ :3, :3 ] = Ro.from_rotvec( nn * an ).as_matrix(); Q[ :3, 3 ] = q[ 'c' ] - Q[ :3, :3 ] @ q[ 'c' ]; return Q
def weapon( name ):
	import gun; from folk import opened; from mats import M as MM; g = getattr( gun, name )(); bones = { 'gun': 0 }; idx = lambda n: bones.setdefault( n, len( bones ) ); gr = {}; js = {}; tr = np.concatenate( [ q[ 'P' ][ q[ 'F' ] ] for q in g.k.out if q[ 'dyn' ] not in ( 'shell', 'round', 'lens' ) and q[ 'mat' ] not in ( 'lens', 'scope' ) ] )
	for q in g.k.out:
		F = q[ 'F' ]; P, N = q[ 'P' ].astype( float ), q[ 'N' ].astype( float ); mat = q[ 'mat' ]; e = np.clip( q[ 'C' ][ :, 3 ], 0, 1 ); o = 1. if q[ 'dyn' ] in ( 'shell', 'round', 'lens' ) or mat in ( 'lens', 'scope' ) else np.clip( opened( tr, P, N, 64, .05 ) * 1.05, 0, 1 )
		gr.setdefault( ( mat, 7 ), [] ).append( [ P, N, q[ 'U' ], q[ 'C' ][ :, :3 ], F, idx( q[ 'dyn' ] ) + e * .45, np.zeros( len( P ) ), o ] )
	js[ 'bones' ] = list( bones ); js[ 'at' ] = { a: fl( b ) for a, b in g.at.items() }; js[ 'pts' ] = { a: fl( b ) for a, b in g.pts.items() }; js[ 'gun' ] = True; write( name, dict( parts=gr ), js )
def gaits():  # five measured ways of going, slow walk to sprint: pelvis, where each ankle is under its hip ( in leg lengths ), how the foot lies, when it is down -> game/folk/gait.json
	o = []
	for who in ( 'w21_04', 'w21_06', '004_35', '004_45' ):
		g = { k: GAIT[ who + '/' + k ].astype( float ) for k in ( 'pel', 'pos', 'rth', 'rsh', 'rft', 'lth', 'lsh', 'lft', 'T', 'leg', 'v' ) }; m = Man( 1.78 ); leg = m.th + m.sh; yaw0 = np.degrees( g[ 'pel' ][ :, 1 ].mean() ); fx = rv( 0, -yaw0 ); rot = lambda k: fx @ Ro.from_rotvec( g[ k ] ).as_matrix(); q = dict( who=who, stride=float( g[ 'v' ] * g[ 'T' ] / g[ 'leg' ] ), v=float( g[ 'v' ] ), pel=fl( np.degrees( Ro.from_matrix( rot( 'pel' ) ).as_euler( 'YXZ' ) )[ :, [ 1, 0, 2 ] ] ), pos=fl( ( g[ 'pos' ] - g[ 'pos' ].mean( 0 ) ) @ fx.T ) )
		for a in 'lr':
			th, sh, ft = rot( a + 'th' ), rot( a + 'sh' ), rot( a + 'ft' ); hp = np.einsum( 'tij,j->ti', rot( 'pel' ), m.J[ a + 'thigh' ] - m.J[ 'pelvis' ] ) + g[ 'pos' ] @ fx.T * leg; an = hp + np.einsum( 'tij,j->ti', th, m.J[ a + 'shank' ] - m.J[ a + 'thigh' ] ) + np.einsum( 'tij,j->ti', sh, m.J[ a + 'foot' ] - m.J[ a + 'shank' ] ); w = np.stack( [ an + np.einsum( 'tij,j->ti', ft, np.array( p ) - m.J[ a + 'foot' ] ) for p in ( ( m.J[ a + 'toe' ][ 0 ], 0, m.J[ a + 'toe' ][ 2 ] ), ( m.J[ a + 'foot' ][ 0 ], 0, m.J[ a + 'foot' ][ 2 ] - .05 ) ) ], 1 ); low = w[ :, :, 1 ].min( 1 ); fl0 = np.percentile( low, 6 ); ball = w[ :, 0, 2 ]; vz = ( np.roll( ball, -1 ) - np.roll( ball, 1 ) ) / 2 * 64 / ( q[ 'stride' ] * leg ); down = ( ( low < fl0 + ( .035 if q[ 'v' ] > 2.2 else .052 ) ) & ( vz < ( -.55 if q[ 'v' ] > 2.2 else -.40 ) ) ).astype( float ); an[ :, 1 ] -= an[ down > .5, 1 ].min() if down.any() else an[ :, 1 ].min(); an[ :, 1 ] = np.maximum( an[ :, 1 ], 0 ); e = Ro.from_matrix( ft ).as_euler( 'YXZ', degrees=True ); q[ a ] = dict( an=fl( ( an - [ an[ :, 0 ].mean(), 0, an[ :, 2 ].mean() * 0 ] ) / leg ), ft=fl( e[ :, [ 1, 0, 2 ] ] ), down=fl( down ) )
		print( who, 'stride', round( q[ 'stride' ], 2 ), 'legs; down', [ round( float( np.mean( q[ a ][ 'down' ] ) ), 2 ) for a in 'lr' ], 'ankle height', round( float( np.min( np.array( q[ 'l' ][ 'an' ] )[ :, 1 ] ) ), 3 ), 'reach', np.ptp( np.array( q[ 'l' ][ 'an' ] ), 0 ).round( 2 ) ); o.append( q )
	json.dump( o, open( f'{ G_ }/gait.json', 'w' ) )
if __name__ == '__main__':
	for n in sys.argv[ 1: ]: { 'vigil': vigil, 'gaits': gaits }.get( n, lambda: weapon( n ) )()
