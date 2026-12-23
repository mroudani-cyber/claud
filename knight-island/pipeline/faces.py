# faces.py : gives both faces their shapes: mouth for speech, lids, brows. Moves are MakeHuman's (CC0), found again on the finished heads through their texture coordinates and written into the .glb as shape targets.
import sys, os, json, struct, gzip, numpy as np; from scipy.spatial import cKDTree
H = os.path.dirname( os.path.abspath( __file__ ) ); sys.path.insert( 0, H ); from glb import Glb
M = '/root/.config/blender/5.2/extensions/user_default/mpfb/data/'; U_ = '/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/'; T = M + 'targets/expression/units/caucasian/'
SH = dict( open=( ( 'mouth-open', 1. ), ), round=( ( 'mouth-pursing', .8 ), ( 'mouth-protusion', .6 ) ), wide=( ( 'mouth-corner-puller', .55 ), ( 'mouth-retraction', .35 ) ), press=( ( 'mouth-compression', .9 ), ), smile=( ( 'mouth-corner-puller', 1. ), ( 'mouth-elevation', .15 ) ), blink=( ( 'eye-left-closure', 1. ), ( 'eye-right-closure', 1. ) ), worry=( ( 'eyebrows-left-inner-up', 1. ), ( 'eyebrows-right-inner-up', 1. ), ( 'mouth-depression', .45 ) ), frown=( ( 'eyebrows-left-down', 1. ), ( 'eyebrows-right-down', 1. ) ), lift=( ( 'eyebrows-left-up', 1. ), ( 'eyebrows-right-up', 1. ) ) )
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
BV, BT, BF = obj( M + '3dobjs/base.obj' ); nb = max( len( BV ), 19158 )
def target( n ):
	D = np.zeros( ( nb, 3 ) )
	for l in gzip.open( T + n + '.target.gz', 'rt' ):
		q = l.split()
		if len( q ) == 4 and q[ 0 ].isdigit(): D[ int( q[ 0 ] ) ] = [ float( c ) for c in q[ 1: ] ]
	return D * .1
D = { k: sum( target( n ) * w for n, w in v ) for k, v in SH.items() }
tri = []; 
for g, f in BF:
	if g == 'body': tri += [ ( f[ 0 ], f[ i ], f[ i + 1 ] ) for i in range( 1, len( f ) - 1 ) ]
tv = np.array( [ [ c[ 0 ] for c in t ] for t in tri ] ); tt = BT[ np.array( [ [ c[ 1 ] for c in t ] for t in tri ] ) ]
def on_base( uv ):  # texture place -> three corners of the base body and their shares
	kd = cKDTree( tt.mean( 1 ) ); _, C = kd.query( uv, k=24 ); best = np.full( len( uv ), -1e9 ); I = np.zeros( ( len( uv ), 3 ), int ); W = np.zeros( ( len( uv ), 3 ) )
	for j in range( 24 ):
		t = tt[ C[ :, j ] ]; a, b, c = t[ :, 0 ], t[ :, 1 ], t[ :, 2 ]; d = ( b[ :, 0 ] - a[ :, 0 ] ) * ( c[ :, 1 ] - a[ :, 1 ] ) - ( c[ :, 0 ] - a[ :, 0 ] ) * ( b[ :, 1 ] - a[ :, 1 ] ); d = np.where( abs( d ) < 1e-14, 1e-14, d ); p = uv
		v = ( ( p[ :, 0 ] - a[ :, 0 ] ) * ( c[ :, 1 ] - a[ :, 1 ] ) - ( c[ :, 0 ] - a[ :, 0 ] ) * ( p[ :, 1 ] - a[ :, 1 ] ) ) / d; w = ( ( b[ :, 0 ] - a[ :, 0 ] ) * ( p[ :, 1 ] - a[ :, 1 ] ) - ( p[ :, 0 ] - a[ :, 0 ] ) * ( b[ :, 1 ] - a[ :, 1 ] ) ) / d; u = 1 - v - w; m = np.minimum( np.minimum( u, v ), w ); k = m > best; best[ k ] = m[ k ]; I[ k ] = tv[ C[ k, j ] ]; W[ k ] = np.stack( [ u, v, w ], 1 )[ k ]
	W = np.clip( W, 0, 1 ); return I, W / W.sum( 1, keepdims=True ), best
def fitted( kind, name, uv ):  # lashes and brows: they ride on the corners they were fitted to
	V, VT, F = obj( U_ + f'{ kind }/{ name }/{ name }.obj' ) if os.path.exists( U_ + f'{ kind }/{ name }/{ name }.obj' ) else obj( U_ + f'{ kind }/{ name }/' + next( f for f in os.listdir( U_ + f'{ kind }/{ name }' ) if f.endswith( '.obj' ) ) ); R = []; on = False
	for l in open( U_ + f'{ kind }/{ name }/{ name }.mhclo', errors='ignore' ):
		q = l.split()
		if on and len( q ) >= 9: R.append( [ float( c ) for c in q[ :6 ] ] )
		elif on and len( q ) == 1: R.append( [ float( q[ 0 ] ) ] * 3 + [ 1, 0, 0 ] )
		elif on and q: break
		if q and q[ 0 ] == 'verts': on = True
	R = np.array( R ); c = np.array( [ x for _, f in F for x in f ] ); _, j = cKDTree( VT[ c[ :, 1 ] ] ).query( uv ); r = R[ c[ j, 0 ] ]; return r[ :, :3 ].astype( int ), r[ :, 3: ]
def normals( P, F, G ):  # G: points in one place count as one, so no seam shows
	n = np.cross( P[ F[ :, 1 ] ] - P[ F[ :, 0 ] ], P[ F[ :, 2 ] ] - P[ F[ :, 0 ] ] ); N = np.zeros( ( G.max() + 1, 3 ) ); [ np.add.at( N, G[ F[ :, i ] ], n ) for i in range( 3 ) ]; N = N[ G ]; return N / ( np.linalg.norm( N, axis=1, keepdims=True ) + 1e-12 )
for who in ( 'knight', 'wife' ):
	f = H + f'/../game/chars/{ who }.glb'; g = Glb( f ); j = g.j; bin_ = bytearray( g.b ); sk = None
	def put( a ):
		while len( bin_ ) % 4: bin_.append( 0 )
		a = a.astype( '<f4' ); j[ 'bufferViews' ].append( dict( buffer=0, byteOffset=len( bin_ ), byteLength=a.nbytes ) ); bin_.extend( a.tobytes() ); j[ 'accessors' ].append( dict( bufferView=len( j[ 'bufferViews' ] ) - 1, componentType=5126, count=len( a ), type='VEC3', min=a.min( 0 ).tolist(), max=a.max( 0 ).tolist() ) ); return len( j[ 'accessors' ] ) - 1
	order = sorted( j[ 'meshes' ], key=lambda m: m[ 'name' ] not in ( 'head_', 'body_' ) )
	for m in order:
		n = m[ 'name' ]
		if n not in ( 'head_', 'body_', 'teeth_', 'lashes_', 'brow_', 'hair_' ): continue
		if who == 'wife' and n == 'hair_': continue
		p = m[ 'primitives' ][ 0 ]; assert 'targets' not in p, 'has its shapes already'; P = g.acc( p[ 'attributes' ][ 'POSITION' ] ); uv = g.acc( p[ 'attributes' ][ 'TEXCOORD_0' ] ); uv = np.stack( [ uv[ :, 0 ], 1 - uv[ :, 1 ] ], 1 ); F = g.acc( p[ 'indices' ] ).astype( int ).reshape( -1, 3 )
		if n in ( 'head_', 'body_' ):
			I, W, b = on_base( uv ); X = { k: ( d[ I ] * W[ ..., None ] ).sum( 1 ) for k, d in D.items() }; e = P - ( BV[ I ] * W[ ..., None ] ).sum( 1 ) * .1; hd = P[ :, 1 ] > ( 1.6 if who == 'knight' else 1.38 ); print( who, 'skin', len( P ), 'off the sheet', int( ( b < -.02 ).sum() ), 'spread of offset on the head', e[ hd ].std( 0 ).round( 4 ) ); sk = P, X; g0 = P[ hd & ( P[ :, 2 ] > np.percentile( P[ hd ][ :, 2 ], 90 ) ) ]
		elif n in ( 'lashes_', 'brow_' ):
			I, W = fitted( 'eyelashes', 'eyelashes01', uv ) if n == 'lashes_' else fitted( 'eyebrows', 'eyebrow009', uv ); X = { k: ( d[ I ] * W[ ..., None ] ).sum( 1 ) for k, d in D.items() }
		elif n == 'teeth_':  # the lower row swings with the jaw
			mid = ( P[ :, 1 ].max() + P[ :, 1 ].min() ) / 2; from_ = np.unique( P.round( 5 ), axis=0, return_inverse=True )[ 1 ].ravel(); e_ = np.concatenate( [ from_[ F[ :, [ 0, 1 ] ] ], from_[ F[ :, [ 1, 2 ] ] ] ] ); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; nc, C_ = connected_components( coo_matrix( ( np.ones( len( e_ ) ), ( e_[ :, 0 ], e_[ :, 1 ] ) ), ( from_.max() + 1, ) * 2 ) ); C_ = C_[ from_ ]; cen = np.array( [ P[ C_ == c ].mean( 0 ) for c in range( nc ) ] ); gum = np.bincount( C_ ).argmax(); tt_ = [ c for c in range( nc ) if c != gum ]; lowt = { c: any( np.hypot( *( cen[ c ] - cen[ o ] )[ [ 0, 2 ] ] ) < .0085 and cen[ o ][ 1 ] - cen[ c ][ 1 ] > .004 for o in tt_ ) for c in tt_ }; print( 'lower teeth', sum( lowt.values() ), 'of', len( tt_ ) ); ti = np.isin( C_, tt_ ); _, ni = cKDTree( P[ ti ] ).query( P, k=6 ); lv = np.array( [ lowt.get( c, 0 ) for c in C_ ], float )[ ti ]; low = np.where( ti, [ lowt.get( c, 0 ) for c in C_ ], lv[ ni ].mean( 1 ) )[ :, None ]; zh = P[ :, 2 ].min() - .04; zf = P[ :, 2 ].max(); X = {}; q = abs( sk[ 0 ][ :, 0 ] ) < .012; q &= ( sk[ 0 ][ :, 1 ] < P[ :, 1 ].min() ) & ( sk[ 0 ][ :, 1 ] > P[ :, 1 ].min() - .035 ) & ( sk[ 0 ][ :, 2 ] > zf - .02 )
			for k in D: c = sk[ 1 ][ k ][ q ].mean( 0 ) if k in ( 'open', ) else np.zeros( 3 ); X[ k ] = low * c[ None ] * ( ( P[ :, 2:3 ] - zh ) / ( zf - zh ) ) * .96
			print( who, 'jaw drop', ( sk[ 1 ][ 'open' ][ q ].mean( 0 ) * 1000 ).round( 1 ), 'mm from', int( q.sum() ) )
		else:  # beard and hairline: with the skin they grow on
			d, i = cKDTree( sk[ 0 ] ).query( P, k=4 ); w = 1 / ( d + 1e-4 ); w /= w.sum( 1, keepdims=True ); fall = np.clip( ( .055 - d[ :, 0 ] ) / .03, 0, 1 )[ :, None ]; X = { k: ( v[ i ] * w[ ..., None ] ).sum( 1 ) * fall for k, v in sk[ 1 ].items() }
		G = np.unique( P.round( 6 ), axis=0, return_inverse=True )[ 1 ].ravel(); N0 = normals( P, F, G ); p[ 'targets' ] = []
		for k in SH: d = X[ k ]; d[ np.linalg.norm( d, axis=1 ) < 2e-5 ] = 0; dn = normals( P + d, F, G ) - N0; dn[ np.linalg.norm( d, axis=1 ) == 0 ] *= .0 if n != 'body_' and n != 'head_' else 1.; p[ 'targets' ].append( dict( POSITION=put( d ), NORMAL=put( dn ) ) )
		m[ 'weights' ] = [ 0. ] * len( SH ); m[ 'extras' ] = dict( targetNames=list( SH ) ); print( who, n, { k: round( float( np.linalg.norm( X[ k ], axis=1 ).max() * 1000 ), 1 ) for k in SH } )
	while len( bin_ ) % 4: bin_.append( 0 )
	j[ 'buffers' ][ 0 ][ 'byteLength' ] = len( bin_ ); t = json.dumps( j, separators=( ',', ':' ) ).encode(); t += b' ' * ( -len( t ) % 4 ); open( f, 'wb' ).write( struct.pack( '<4sII', b'glTF', 2, 28 + len( t ) + len( bin_ ) ) + struct.pack( '<I4s', len( t ), b'JSON' ) + t + struct.pack( '<I4s', len( bin_ ), b'BIN\0' ) + bytes( bin_ ) )
