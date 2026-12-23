# headlib.py : what the two heads are made with. Faces from MakeHuman's moves (CC0), a finer skin mesh, and reading and writing of the .glb.
import os, json, struct, gzip, numpy as np; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix
from glb import Glb, CT, NC
M = '/root/.config/blender/5.2/extensions/user_default/mpfb/data/'; U_ = '/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/'; T = M + 'targets/expression/units/caucasian/'
B2 = lambda a, w=1.: [ ( a.replace( '*', 'left' ), w, 0 ), ( a.replace( '*', 'right' ), w, 0 ) ]
# name -> [ ( move, how much, 0 both sides / 1 his left half / -1 his right half ) ]
SH = dict( open=[ ( 'mouth-open', 1., 0 ) ], round=[ ( 'mouth-pursing', .8, 0 ), ( 'mouth-protusion', .6, 0 ) ], wide=[ ( 'mouth-corner-puller', .55, 0 ), ( 'mouth-retraction', .35, 0 ) ], press=[ ( 'mouth-compression', .9, 0 ) ],
	smile_l=[ ( 'mouth-corner-puller', 1., 1 ), ( 'mouth-elevation', .15, 1 ) ], smile_r=[ ( 'mouth-corner-puller', 1., -1 ), ( 'mouth-elevation', .15, -1 ) ], blink_l=[ ( 'eye-left-closure', 1., 0 ) ], blink_r=[ ( 'eye-right-closure', 1., 0 ) ], inner=B2( 'eyebrows-*-inner-up' ), down=B2( 'eyebrows-*-down' ), up_l=[ ( 'eyebrows-left-up', 1., 0 ) ], up_r=[ ( 'eyebrows-right-up', 1., 0 ) ],
	widen=B2( 'eye-*-opened-up' ), squint=B2( 'eye-*-slit' ), sad=[ ( 'mouth-depression', 1., 0 ) ], upper=[ ( 'mouth-upward-retraction', .8, 0 ) ] + B2( 'nose-*-elevation', .6 ), grim=[ ( 'mouth-depression-retraction', 1., 0 ) ], part=[ ( 'mouth-parling', 1., 0 ) ], flare=B2( 'nose-*-dilatation' ), neck=[ ( 'neck-platysma', 1., 0 ) ] )
def obj( f ):
	V, VT, F = [], [], []; grp = ''
	for l in open( f, errors='ignore' ):
		q = l.split()
		if not q: continue
		if q[ 0 ] == 'v': V.append( [ float( c ) for c in q[ 1:4 ] ] )
		elif q[ 0 ] == 'vt': VT.append( [ float( c ) for c in q[ 1:3 ] ] )
		elif q[ 0 ] == 'g': grp = q[ 1 ]
		elif q[ 0 ] == 'f': F.append( ( grp, [ tuple( int( c or 0 ) - 1 for c in ( p.split( '/' ) + [ '0' ] )[ :2 ] ) for p in q[ 1: ] ] ) )
	return np.array( V ), np.array( VT ), F
BV, BT, BF = obj( M + '3dobjs/base.obj' ); nb = max( len( BV ), 19158 ); bx = np.zeros( nb ); bx[ :len( BV ) ] = BV[ :, 0 ] * .1
def target( n, side ):
	D = np.zeros( ( nb, 3 ) )
	for l in gzip.open( T + n + '.target.gz', 'rt' ):
		q = l.split()
		if len( q ) == 4 and q[ 0 ].isdigit(): D[ int( q[ 0 ] ) ] = [ float( c ) for c in q[ 1: ] ]
	if side: s = np.clip( bx * side / .016 + .5, 0, 1 ); D *= ( s * s * ( 3 - 2 * s ) )[ :, None ]
	return D * .1
D = { k: sum( target( n, s ) * w for n, w, s in v ) for k, v in SH.items() }
tri = [ ( f[ 0 ], f[ i ], f[ i + 1 ] ) for g, f in BF if g == 'body' for i in range( 1, len( f ) - 1 ) ]; tv = np.array( [ [ c[ 0 ] for c in t ] for t in tri ] ); tt = BT[ np.array( [ [ c[ 1 ] for c in t ] for t in tri ] ) ]
def bary( uv, tt, k=24 ):  # place in a texture -> which triangle, and the shares of its corners
	kd = cKDTree( tt.mean( 1 ) ); _, C = kd.query( uv, k=k, workers=-1 ); best = np.full( len( uv ), -1e9 ); I = np.zeros( len( uv ), int ); W = np.zeros( ( len( uv ), 3 ) )
	for j in range( k ):
		t = tt[ C[ :, j ] ]; a, b, c = t[ :, 0 ], t[ :, 1 ], t[ :, 2 ]; d = ( b[ :, 0 ] - a[ :, 0 ] ) * ( c[ :, 1 ] - a[ :, 1 ] ) - ( c[ :, 0 ] - a[ :, 0 ] ) * ( b[ :, 1 ] - a[ :, 1 ] ); d = np.where( abs( d ) < 1e-14, 1e-14, d ); p = uv
		v = ( ( p[ :, 0 ] - a[ :, 0 ] ) * ( c[ :, 1 ] - a[ :, 1 ] ) - ( c[ :, 0 ] - a[ :, 0 ] ) * ( p[ :, 1 ] - a[ :, 1 ] ) ) / d; w = ( ( b[ :, 0 ] - a[ :, 0 ] ) * ( p[ :, 1 ] - a[ :, 1 ] ) - ( p[ :, 0 ] - a[ :, 0 ] ) * ( b[ :, 1 ] - a[ :, 1 ] ) ) / d; u = 1 - v - w; m = np.minimum( u, np.minimum( v, w ) ); q = m > best; best[ q ] = m[ q ]; I[ q ] = C[ q, j ]; W[ q ] = np.stack( [ u, v, w ], 1 )[ q ]
	W = np.clip( W, 0, 1 ); return I, W / W.sum( 1, keepdims=True ), best
def on_base( uv ): I, W, b = bary( uv, tt ); return tv[ I ], W, b
def fitted( kind, name, uv ):  # lashes and brows ride on the corners they were fitted to
	d = U_ + f'{ kind }/{ name }/'; V, VT, F = obj( d + next( f for f in os.listdir( d ) if f.endswith( '.obj' ) ) ); R = []; on = False
	for l in open( d + f'{ name }.mhclo', errors='ignore' ):
		q = l.split()
		if on and len( q ) >= 9: R.append( [ float( c ) for c in q[ :6 ] ] )
		elif on and len( q ) == 1: R.append( [ float( q[ 0 ] ) ] * 3 + [ 1, 0, 0 ] )
		elif on and q: break
		if q and q[ 0 ] == 'verts': on = True
	R = np.array( R ); c = np.array( [ x for _, f in F for x in f ] ); _, j = cKDTree( VT[ c[ :, 1 ] ] ).query( uv ); r = R[ c[ j, 0 ] ]; return r[ :, :3 ].astype( int ), r[ :, 3: ]
def weld( P ): return np.unique( P.round( 6 ), axis=0, return_inverse=True )[ 1 ].ravel()
def normals( P, F, G ):  # points in one place count as one, so no seam shows
	n = np.cross( P[ F[ :, 1 ] ] - P[ F[ :, 0 ] ], P[ F[ :, 2 ] ] - P[ F[ :, 0 ] ] ); N = np.zeros( ( G.max() + 1, 3 ) ); [ np.add.at( N, G[ F[ :, i ] ], n ) for i in range( 3 ) ]; N = N[ G ]; return N / ( np.linalg.norm( N, axis=1, keepdims=True ) + 1e-12 )
def finer( P, F, attrs, disp ):  # four triangles out of each, rounded (Loop), and still through the old points. attrs: arrays a point carries along straight, disp: moves, rounded like the points
	G = weld( P ); n = G.max() + 1; Q = np.zeros( ( n, 3 ) ); Q[ G ] = P; f = G[ F ]; E = np.concatenate( [ f[ :, [ 0, 1 ] ], f[ :, [ 1, 2 ] ], f[ :, [ 2, 0 ] ] ] ); op = np.concatenate( [ f[ :, 2 ], f[ :, 0 ], f[ :, 1 ] ] ); es = np.sort( E, 1 ); ue, inv, cnt = np.unique( es, axis=0, return_inverse=True, return_counts=True ); inv = inv.ravel(); m = len( ue )
	opp = np.zeros( ( m, 2 ), int ); first = np.full( m, -1 ); 
	for i in range( len( E ) ):
		k = inv[ i ]
		if first[ k ] < 0: first[ k ] = i; opp[ k, 0 ] = op[ i ]
		else: opp[ k, 1 ] = op[ i ]
	bd = cnt != 2; r, c, v = [], [], []; ii = np.arange( m ) + n
	for q, w in ( ( ue[ :, 0 ], np.where( bd, .5, .375 ) ), ( ue[ :, 1 ], np.where( bd, .5, .375 ) ), ( opp[ :, 0 ], np.where( bd, 0, .125 ) ), ( opp[ :, 1 ], np.where( bd, 0, .125 ) ) ): r.append( ii ); c.append( q ); v.append( w )
	edge = np.zeros( n, bool ); edge[ ue[ bd ].ravel() ] = True; val = np.bincount( ue.ravel(), minlength=n ); be = np.where( val == 3, 3 / 16, 3 / ( 8 * np.maximum( val, 1 ) ) ); be[ edge ] = 0
	r += [ np.arange( n ), ue[ :, 0 ], ue[ :, 1 ] ]; c += [ np.arange( n ), ue[ :, 1 ], ue[ :, 0 ] ]; v += [ 1 - be * val, be[ ue[ :, 0 ] ], be[ ue[ :, 1 ] ] ]; A = coo_matrix( ( np.concatenate( v ), ( np.concatenate( r ), np.concatenate( c ) ) ), ( n + m, n ) ).tocsr()
	def smooth( X ):
		Y = X.copy()
		for _ in range( 6 ): Y += ( X - ( A @ Y )[ :n ] ) * .9
		return A @ Y
	se = np.sort( np.concatenate( [ F[ :, [ 0, 1 ] ], F[ :, [ 1, 2 ] ], F[ :, [ 2, 0 ] ] ] ), 1 ); us, si = np.unique( se, axis=0, return_inverse=True ); si = si.ravel() + len( P ); k = len( F ); a, b, c_ = si[ :k ], si[ k:2 * k ], si[ 2 * k: ]; F2 = np.concatenate( [ np.stack( t, 1 ) for t in ( ( F[ :, 0 ], a, c_ ), ( a, F[ :, 1 ], b ), ( c_, b, F[ :, 2 ] ), ( a, b, c_ ) ) ] )
	ek = { tuple( e ): i for i, e in enumerate( ue ) }; wi = np.concatenate( [ G, np.array( [ n + ek[ tuple( e ) ] for e in np.sort( G[ us ], 1 ) ] ) ] ); up = lambda X: np.concatenate( [ X, ( X[ us[ :, 0 ] ] + X[ us[ :, 1 ] ] ) * .5 ] )
	def d2( X ): Z = np.zeros( ( n, 3 ) ); Z[ G ] = X; return smooth( Z )[ wi ]
	return smooth( Q )[ wi ], F2, [ up( x ) for x in attrs ], { q: d2( x ) for q, x in disp.items() }
class Out:  # a .glb written afresh: only what is still used
	def __init__( s, g ): s.g = g; s.j = g.j; s.b = bytearray(); s.V = []; s.A = []; s.map = {}
	def raw( s, b, **a ):
		while len( s.b ) % 4: s.b.append( 0 )
		s.V.append( dict( buffer=0, byteOffset=len( s.b ), byteLength=len( b ) ) ); s.b.extend( b ); s.A.append( dict( a, bufferView=len( s.V ) - 1 ) ); return len( s.A ) - 1
	def put( s, a, kind='f4', norm=False ):
		a = np.asarray( a ); ty = { 1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4' }[ 1 if a.ndim == 1 else a.shape[ 1 ] ]; x = a.astype( '<' + kind ); q = dict( componentType={ v: k for k, v in CT.items() }[ kind ], count=len( a ), type=ty )
		if kind == 'f4' and ty == 'VEC3': q.update( min=x.min( 0 ).tolist(), max=x.max( 0 ).tolist() )
		if norm: q[ 'normalized' ] = True
		return s.raw( x.tobytes(), **q )
	def old( s, i ):
		if i in s.map: return s.map[ i ]
		a = dict( s.g.j[ 'accessors' ][ i ] ); v = s.g.j[ 'bufferViews' ][ a.pop( 'bufferView' ) ]; w = np.dtype( CT[ a[ 'componentType' ] ] ).itemsize * NC[ a[ 'type' ] ]; assert v.get( 'byteStride', w ) == w; o = v.get( 'byteOffset', 0 ) + a.pop( 'byteOffset', 0 ); s.map[ i ] = s.raw( s.g.b[ o:o + w * a[ 'count' ] ], **a ); return s.map[ i ]
	def mesh( s, name, mat, P, N, uv, F, J, W, C=None, targets=None, uv2=None ):
		at = dict( POSITION=s.put( P ), NORMAL=s.put( N ), TEXCOORD_0=s.put( uv ), JOINTS_0=s.put( J, 'u1' ), WEIGHTS_0=s.put( W ) )
		if uv2 is not None: at[ 'TEXCOORD_1' ] = s.put( uv2 )
		if C is not None: at[ 'COLOR_0' ] = s.put( np.clip( C, 0, 1 ) * 65535, 'u2', True )
		p = dict( attributes=at, indices=s.put( F.ravel(), 'u4' ), material=mat ); m = dict( name=name, primitives=[ p ] )
		if targets: p[ 'targets' ] = [ dict( POSITION=s.put( d ), NORMAL=s.put( n ) ) for d, n in targets.values() ]; m[ 'weights' ] = [ 0. ] * len( targets ); m[ 'extras' ] = dict( targetNames=list( targets ) )
		m[ 'new' ] = 1; return m
	def save( s, f ):
		j = s.j
		for m in j[ 'meshes' ]:
			if m.pop( 'new', 0 ): continue
			for p in m[ 'primitives' ]:
				p[ 'attributes' ] = { k: s.old( v ) for k, v in p[ 'attributes' ].items() }; p[ 'indices' ] = s.old( p[ 'indices' ] )
				if 'targets' in p: p[ 'targets' ] = [ { k: s.old( v ) for k, v in t.items() } for t in p[ 'targets' ] ]
		for k in j[ 'skins' ]: k[ 'inverseBindMatrices' ] = s.old( k[ 'inverseBindMatrices' ] )
		for a in j.get( 'animations', [] ):
			for q in a[ 'samplers' ]: q[ 'input' ] = s.old( q[ 'input' ] ); q[ 'output' ] = s.old( q[ 'output' ] )
		while len( s.b ) % 4: s.b.append( 0 )
		j[ 'accessors' ] = s.A; j[ 'bufferViews' ] = s.V; j[ 'buffers' ] = [ dict( byteLength=len( s.b ) ) ]; t = json.dumps( j, separators=( ',', ':' ) ).encode(); t += b' ' * ( -len( t ) % 4 ); open( f, 'wb' ).write( struct.pack( '<4sII', b'glTF', 2, 28 + len( t ) + len( s.b ) ) + struct.pack( '<I4s', len( t ), b'JSON' ) + t + struct.pack( '<I4s', len( s.b ), b'BIN\0' ) + bytes( s.b ) )
