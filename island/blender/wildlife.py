# The animals. Bodies are limbs of round cones fused and smoothed, coloured by region, with
# strand fur. Each faces +x, feet at z=0, metres. The limb chains double as the skeleton.
from kit import *
def limb( bm, ch, seg=16 ):
	for ( a, b ) in zip( ch[ :-1 ], ch[ 1: ] ):
		A, B = Vector( a[ :3 ] ), Vector( b[ :3 ] ); d = B - A; L = max( d.length, 1e-4 ); q = d.to_track_quat( 'Z', 'Y' ).to_matrix(); rows = []
		for i in range( 13 ):
			t = i / 12; 
			if t < .25: u = t / .25; z = -a[ 3 ] * math.cos( u * math.pi / 2 ); r = a[ 3 ] * math.sin( u * math.pi / 2 )
			elif t > .75: u = ( t - .75 ) / .25; z = L + b[ 3 ] * math.sin( u * math.pi / 2 ); r = b[ 3 ] * math.cos( u * math.pi / 2 )
			else: u = ( t - .25 ) / .5; z = L * u; r = a[ 3 ] + ( b[ 3 ] - a[ 3 ] ) * u
			rows.append( [ bm.verts.new( A + q @ Vector( ( max( r, 1e-4 ) * math.cos( k / seg * 6.2832 ), max( r, 1e-4 ) * math.sin( k / seg * 6.2832 ), z ) ) ) for k in range( seg ) ] )
		for i in range( 12 ): [ bm.faces.new( ( rows[ i ][ k ], rows[ i ][ ( k + 1 ) % seg ], rows[ i + 1 ][ ( k + 1 ) % seg ], rows[ i + 1 ][ k ] ) ) for k in range( seg ) ]
		bm.faces.new( rows[ 0 ][ ::-1 ] ); bm.faces.new( rows[ -1 ] )
def flesh( name, chains, voxel, smooth=6, flat=None ):
	bm = bmesh.new(); [ limb( bm, c ) for c in chains ]
	for c, r, rot in flat or []:  # ears and fins: squashed balls
		M = Matrix.Translation( c ) @ Matrix.Rotation( rot[ 2 ], 4, 'Z' ) @ Matrix.Rotation( rot[ 1 ], 4, 'Y' ) @ Matrix.Rotation( rot[ 0 ], 4, 'X' ) @ Matrix.Diagonal( ( *r, 1 ) ); bmesh.ops.create_uvsphere( bm, u_segments=16, v_segments=10, radius=1, matrix=M )
	me = bpy.data.meshes.new( name ); bm.to_mesh( me ); bm.free(); o = link( name, me ); m = o.modifiers.new( 'r', 'REMESH' ); m.mode = 'VOXEL'; m.voxel_size = voxel; m = o.modifiers.new( 's', 'SMOOTH' ); m.iterations = smooth; m.factor = .5
	e = bpy.data.meshes.new_from_object( o.evaluated_get( bpy.context.evaluated_depsgraph_get() ) ); bpy.data.objects.remove( o ); e.polygons.foreach_set( 'use_smooth', [ True ] * len( e.polygons ) ); return e
def paint( me, fn ):
	V = np.empty( len( me.vertices ) * 3, np.float32 ); me.vertices.foreach_get( 'co', V ); V = V.reshape( -1, 3 ).astype( float ); C = np.clip( fn( V ), 0, 1 ); C = C * ( 1 + .16 * fbm( V, 9. / max( V[ :, 0 ].max() - V[ :, 0 ].min(), .05 ), 3 ) )[ :, None ]; me.attributes.new( 'coat', 'FLOAT_COLOR', 'POINT' ).data.foreach_set( 'color', np.c_[ np.clip( C, 0, 1 ), np.ones( len( C ) ) ].astype( np.float32 ).ravel() ); return V, C
def coat_mat( name, rough=.6, spec=.3, hair=False ):
	m, nt, o = mat( name ); c = nd( nt, 'Attribute', attribute_name='coat' ).outputs[ 'Color' ]
	if hair: h_ = nd( nt, 'BsdfHairPrincipled' ); h_.parametrization = 'COLOR'; nt.links.new( c, h_.inputs[ 'Color' ] ); h_.inputs[ 'Roughness' ].default_value = .45; nt.links.new( h_.outputs[ 0 ], o.inputs[ 0 ] )
	else: finish( nt, o, c, rough, noi( nt, 90 ), .002, spec )
	return m
def fur( me, V, C, n, L, flow=( -1, 0, -.35 ), rad=.0006, lift=.35, bare=None ):
	F = np.array( [ list( p.vertices )[ :4 ] if len( p.vertices ) > 3 else [ *p.vertices, p.vertices[ 0 ] ] for p in me.polygons ] ); a, b, c, d = V[ F[ :, 0 ] ], V[ F[ :, 1 ] ], V[ F[ :, 2 ] ], V[ F[ :, 3 ] ]; nn = np.cross( c - a, d - b ); ar = np.linalg.norm( nn, axis=1 ); nn /= ar[ :, None ] + 1e-12; k = rng.choice( len( F ), n, p=ar / ar.sum() ); u = rng.random( ( n, 2, 1 ) )
	R = ( a[ k ] * ( 1 - u[ :, 0 ] ) + b[ k ] * u[ :, 0 ] ) * ( 1 - u[ :, 1 ] ) + ( d[ k ] * ( 1 - u[ :, 0 ] ) + c[ k ] * u[ :, 0 ] ) * u[ :, 1 ]; Nn = nn[ k ]; len_ = L( R ) if callable( L ) else np.full( n, L ); keep = len_ > 1e-4; R, Nn, len_, k = R[ keep ], Nn[ keep ], len_[ keep ] * rng.uniform( .7, 1.15, keep.sum() ), k[ keep ]; n = len( R )
	f = np.array( flow, float ) + rng.normal( 0, .13, ( n, 3 ) ); f -= Nn * ( f * Nn ).sum( 1 )[ :, None ]; f /= np.linalg.norm( f, axis=1 )[ :, None ] + 1e-9; t = np.linspace( 0, 1, 4 )[ None, :, None ]; X = R[ :, None ] + ( f[ :, None ] * t + Nn[ :, None ] * lift * np.sin( t * 2. ) ) * len_[ :, None, None ]
	hc = bpy.data.hair_curves.new( 'fur' ); hc.add_curves( [ 4 ] * n ); hc.attributes[ 'position' ].data.foreach_set( 'vector', X.astype( np.float32 ).ravel() ); at = hc.attributes.get( 'radius' ) or hc.attributes.new( 'radius', 'FLOAT', 'POINT' ); at.data.foreach_set( 'value', np.tile( rad * np.array( ( 1, .85, .55, .1 ) ), n ).astype( np.float32 ) )
	cc = C[ F[ k, 0 ] ] * rng.uniform( .75, 1.2, ( n, 1 ) ); hc.attributes.new( 'coat', 'FLOAT_COLOR', 'CURVE' ).data.foreach_set( 'color', np.c_[ np.clip( cc, .003, 1 ), np.ones( n ) ].astype( np.float32 ).ravel() ); return hc
_m = {}
def M_( k, f ): _m.setdefault( k, None ) or _m.__setitem__( k, f() ); return _m[ k ]
def glossy_black(): m, nt, o = mat( 'eye' ); finish( nt, o, ( .012, .008, .005, 1 ), .04, None, spec=.7 ); return m
def horn(): m, nt, o = mat( 'horn' ); finish( nt, o, mixc( nt, noi( nt, 40 ), ( .10, .06, .035, 1 ), ( .30, .21, .13, 1 ) ), .55, noi( nt, 90 ), .004 ); return m
def ball( c, r, m ): bm = bmesh.new(); bmesh.ops.create_uvsphere( bm, u_segments=20, v_segments=12, radius=r, matrix=Matrix.Translation( c ) ); me = bpy.data.meshes.new( 'eye' ); bm.to_mesh( me ); bm.free(); me.polygons.foreach_set( 'use_smooth', [ True ] * len( me.polygons ) ); me.materials.append( m ); return me
def stand( parts, at, yaw, scale=1., pitch=0., z=None ):
	x, y = at; M = Matrix.Translation( ( x, y, float( ground( x, y ) ) - .015 if z is None else z ) ) @ Matrix.Rotation( yaw, 4, 'Z' ) @ Matrix.Rotation( pitch, 4, 'Y' ) @ Matrix.Scale( scale, 4 )
	for p in parts: o = bpy.data.objects.new( 'animal', p ); scene.collection.objects.link( o ); o.matrix_world = M
S2 = lambda ch: [ ch, [ ( x, -y, z, r ) for x, y, z, r in ch ] ]
def deer( graze=False, stag=True ):
	nk = [ ( .50, 0, 1.06, .17 ), ( .74, 0, .82, .105 ), ( .92, 0, .52, .085 ) ] if graze else [ ( .48, 0, 1.08, .17 ), ( .66, 0, 1.32, .108 ), ( .74, 0, 1.50, .085 ) ]; h0 = Vector( nk[ -1 ][ :3 ] ); ax_ = Vector( ( .62, 0, -.78 ) ) if graze else Vector( ( .93, 0, -.30 ) ); ax_.normalize(); up_ = Vector( ( ax_.z * -1, 0, ax_.x ) )
	hp = lambda a, b=0, y=0: tuple( h0 + ax_ * a + up_ * b + Vector( ( 0, y, 0 ) ) )
	ch = [ [ ( -.60, 0, .99, .185 ), ( -.35, 0, .97, .205 ), ( 0, 0, .93, .225 ), ( .30, 0, .96, .235 ), ( .46, 0, 1.03, .19 ) ], nk, [ ( *hp( 0 ), .088 ), ( *hp( .10, .0 ), .082 ), ( *hp( .24, -.02 ), .050 ), ( *hp( .34, -.025 ), .040 ) ], [ ( -.76, 0, 1.03, .045 ), ( -.86, 0, .92, .038 ) ] ]
	ch += S2( [ ( .36, .10, .86, .115 ), ( .40, .115, .62, .058 ), ( .385, .115, .47, .043 ), ( .39, .115, .27, .025 ), ( .395, .115, .11, .028 ), ( .43, .115, .035, .030 ), ( .455, .115, .022, .026 ) ] ); ch += S2( [ ( -.50, .10, .90, .165 ), ( -.44, .12, .66, .098 ), ( -.60, .12, .47, .046 ), ( -.575, .12, .27, .029 ), ( -.545, .12, .10, .030 ), ( -.51, .12, .035, .031 ), ( -.485, .12, .022, .027 ) ] )
	ears = [ ( hp( .0, .075, s * .10 ), ( .045, .10, .018 ), ( s * -.5, .2, s * .35 ) ) for s in ( 1, -1 ) ]; me = flesh( 'deer', ch, .011, 7, ears )
	def col( V ):
		z, x = V[ :, 2 ], V[ :, 0 ]; C = np.tile( ( .30, .155, .07 ), ( len( V ), 1 ) ); bl = ss_( .80, .70, z ) * ss_( .52, .60, z ) * ( np.abs( x ) < .5 ) * ( np.abs( V[ :, 1 ] ) < .13 ); C = C * ( 1 - bl[ :, None ] ) + np.array( ( .46, .34, .23 ) ) * bl[ :, None ]; r = ss_( -.70, -.80, x ) * ( z > .75 ); C = C * ( 1 - r[ :, None ] ) + np.array( ( .75, .66, .52 ) ) * r[ :, None ]
		lg = ss_( .55, .30, z ) * ( np.abs( V[ :, 1 ] ) > .06 ) * ( x < .55 ); C = C * ( 1 - .45 * lg[ :, None ] ); hf = ( z < .055 ) & ( x < .6 ); C[ hf ] = ( .03, .022, .018 ); no = np.linalg.norm( V - np.array( hp( .37, -.02 ) ), axis=1 ) < .034; C[ no ] = ( .012, .01, .01 ); mz = np.linalg.norm( V - np.array( hp( .32, -.05 ) ), axis=1 ) < .05; C[ mz & ~ no ] = ( .55, .45, .36 ); return C
	V, C = paint( me, col ); me.materials.append( M_( 'coat', lambda: coat_mat( 'coat' ) ) ); L = lambda R: np.where( R[ :, 2 ] < .06, 0, np.where( R[ :, 2 ] < .5, .010, .020 ) ) * np.where( np.linalg.norm( R - np.array( hp( .22 ) ), axis=1 ) < .2, .45, 1 ) + ( np.abs( R[ :, 0 ] - .55 ) < .16 ) * ( R[ :, 2 ] > .7 ) * .014
	f = fur( me, V, C, 150000, L ); f.materials.append( M_( 'fur', lambda: coat_mat( 'fur', hair=True ) ) ); parts = [ me, f ] + [ ball( hp( .115, .040, s * .066 ), .019, M_( 'eye', glossy_black ) ) for s in ( 1, -1 ) ]
	if stag:
		an = []
		for s in ( 1, -1 ):
			b = lambda a, u, y: hp( a, u, s * y ); an += [ [ ( *b( .02, .07, .045 ), .020 ), ( *b( -.05, .20, .10 ), .017 ), ( *b( -.10, .38, .20 ), .015 ), ( *b( -.04, .55, .27 ), .012 ), ( *b( .05, .68, .26 ), .005 ) ], [ ( *b( -.01, .12, .065 ), .013 ), ( *b( .10, .20, .09 ), .009 ), ( *b( .17, .30, .10 ), .004 ) ], [ ( *b( -.09, .33, .175 ), .012 ), ( *b( .02, .40, .22 ), .008 ), ( *b( .08, .50, .23 ), .003 ) ], [ ( *b( -.06, .52, .26 ), .010 ), ( *b( -.14, .64, .29 ), .004 ) ] ]
		a = flesh( 'antler', an, .006, 2 ); a.materials.append( M_( 'horn', horn ) ); parts.append( a )
	return parts
ss_ = lambda a, b, x: ( lambda t: t * t * ( 3 - 2 * t ) )( np.clip( ( x - a ) / ( b - a ), 0, 1 ) )
def rabbit( up=False ):
	ch = [ [ ( -.12, 0, .095, .075 ), ( -.02, 0, .10, .072 ), ( .07, 0, .105, .055 ) ], [ ( .09, 0, .13, .045 ), ( .135, 0, .165, .040 ), ( .18, 0, .155, .026 ) ], [ ( -.195, 0, .09, .026 ), ( -.215, 0, .10, .024 ) ] ] + S2( [ ( -.10, .05, .07, .055 ), ( -.05, .06, .03, .024 ), ( .0, .06, .013, .013 ) ] ) + S2( [ ( .07, .03, .07, .025 ), ( .085, .032, .02, .011 ), ( .115, .032, .010, .010 ) ] ) + S2( [ ( .11, .018, .20, .014 ), ( .08, .028, .25, .016 ), ( .055, .032, .30, .008 ) ] )
	me = flesh( 'rabbit', ch, .0042, 6 ); V, C = paint( me, lambda V: np.where( ( ( V[ :, 0 ] < -.20 ) | ( V[ :, 2 ] < .035 ) )[ :, None ], ( .62, .55, .46 ), ( .24, .165, .10 ) ) ); me.materials.append( M_( 'coat', lambda: coat_mat( 'coat' ) ) ); f = fur( me, V, C, 60000, .010, rad=.0003, lift=.5 ); f.materials.append( M_( 'fur', lambda: coat_mat( 'fur', hair=True ) ) ); return [ me, f ] + [ ball( ( .150, s * .034, .178 ), .0085, M_( 'eye', glossy_black ) ) for s in ( 1, -1 ) ]
def fox():
	ch = [ [ ( -.26, 0, .36, .085 ), ( -.05, 0, .355, .088 ), ( .15, 0, .37, .095 ) ], [ ( .20, 0, .41, .072 ), ( .29, 0, .49, .058 ) ], [ ( .31, 0, .51, .062 ), ( .37, 0, .50, .040 ), ( .45, 0, .48, .017 ) ], [ ( -.32, 0, .36, .035 ), ( -.45, 0, .27, .060 ), ( -.62, 0, .20, .062 ), ( -.76, 0, .20, .022 ) ] ] + S2( [ ( .15, .05, .32, .055 ), ( .155, .055, .18, .024 ), ( .15, .055, .05, .018 ), ( .18, .055, .017, .018 ) ] ) + S2( [ ( -.24, .05, .33, .070 ), ( -.20, .058, .21, .034 ), ( -.275, .058, .13, .019 ), ( -.25, .058, .04, .018 ), ( -.22, .058, .017, .018 ) ] ) + S2( [ ( .29, .038, .55, .022 ), ( .285, .052, .60, .013 ), ( .283, .058, .625, .003 ) ] )
	me = flesh( 'fox', ch, .0058, 6 )
	def col( V ): x, y, z = V.T; C = np.tile( ( .46, .155, .035 ), ( len( V ), 1 ) ); C[ ( z < .30 ) & ( np.abs( y ) > .03 ) & ( x > -.34 ) & ( z < .22 ) ] = ( .025, .017, .014 ); C[ ( x > .17 ) & ( z < .42 ) & ( z > .26 ) ] = ( .72, .66, .58 ); C[ ( x > .33 ) & ( z < .492 ) ] = ( .74, .69, .62 ); C[ x > .444 ] = ( .012, .01, .01 ); C[ x < -.70 ] = ( .78, .74, .68 ); C[ ( z > .585 ) ] = ( .03, .02, .016 ); return C
	V, C = paint( me, col ); me.materials.append( M_( 'coat', lambda: coat_mat( 'coat' ) ) ); f = fur( me, V, C, 120000, lambda R: np.where( R[ :, 0 ] < -.36, .042, np.where( R[ :, 0 ] > .32, .007, np.where( R[ :, 2 ] < .2, .006, .022 ) ) ), rad=.00038, lift=.45 ); f.materials.append( M_( 'fur', lambda: coat_mat( 'fur', hair=True ) ) ); return [ me, f ] + [ ball( ( .362, s * .031, .525 ), .0085, M_( 'eye', glossy_black ) ) for s in ( 1, -1 ) ]
def duck( drake=True ):
	ch = [ [ ( -.17, 0, .07, .045 ), ( -.06, 0, .045, .085 ), ( .06, 0, .04, .082 ), ( .12, 0, .06, .06 ) ], [ ( .12, 0, .09, .042 ), ( .145, 0, .15, .030 ), ( .155, 0, .20, .033 ), ( .172, 0, .208, .031 ) ], [ ( -.20, 0, .09, .025 ), ( -.27, 0, .105, .008 ) ] ]; me = flesh( 'duck', ch, .0045, 5, [ ( ( .222, 0, .195 ), ( .034, .015, .0065 ), ( 0, .12, 0 ) ), ( ( -.05, .062, .085 ), ( .15, .034, .045 ), ( .25, .06, .10 ) ), ( ( -.05, -.062, .085 ), ( .15, .034, .045 ), ( -.25, .06, -.10 ) ) ] )
	def col( V ):
		x, y, z = V.T
		if drake: C = np.tile( ( .36, .34, .31 ), ( len( V ), 1 ) ); C[ x > .085 ] = ( .16, .06, .03 ); C[ z > .125 ] = ( .75, .73, .7 ); C[ z > .140 ] = ( .008, .085, .035 ); C[ x < -.16 ] = ( .02, .02, .022 ); w_ = ( np.abs( y ) > .055 ) & ( x < .04 ) & ( z > .07 ); C[ w_ ] = ( .20, .16, .13 ); C[ w_ & ( np.abs( x + .10 ) < .022 ) ] = ( .03, .07, .30 )
		else: s = .5 + .5 * np.sin( x * 190 + 2.5 * np.sin( z * 140 + y * 60 ) ); C = np.array( ( .10, .062, .036 ) ) * ( 1 - s[ :, None ] ) + np.array( ( .40, .29, .19 ) ) * s[ :, None ]
		C[ x > .194 ] = ( .50, .36, .05 ) if drake else ( .42, .20, .05 ); return C
	V, C = paint( me, col ); me.materials.append( M_( 'plume', lambda: coat_mat( 'plume', .42, .45 ) ) ); f = fur( me, V, C, 40000, lambda R: np.where( R[ :, 0 ] > .19, 0, .009 ), rad=.0011, lift=.08, flow=( -1, 0, 0 ) ); f.materials.append( M_( 'fur', lambda: coat_mat( 'fur', hair=True ) ) ); return [ me, f ] + [ ball( ( .183, s * .0275, .217 ), .0052, M_( 'eye', glossy_black ) ) for s in ( 1, -1 ) ]
def bird( flap=.3, eagle=False ):
	ch = [ [ ( -.16, 0, 0, .025 ), ( -.04, 0, 0, .055 ), ( .08, 0, .005, .055 ), ( .16, 0, .02, .033 ), ( .20, 0, .025, .030 ) ], [ ( .225, 0, .02, .013 ), ( .265, 0, .01, .004 ) ] ]; me = flesh( 'bird', ch, .006, 4 ); base = ( .075, .045, .028 ) if eagle else ( .80, .80, .80 ); V, C = paint( me, lambda V: np.where( ( V[ :, 0 ] > .225 )[ :, None ], ( .55, .33, .05 ), np.where( ( V[ :, 0 ] > .12 )[ :, None ] & eagle, ( .7, .66, .6 ), base ) ) ); pm = M_( 'plume', lambda: coat_mat( 'plume', .42, .45 ) ); me.materials.append( pm ); Vw, Fw, Cw = [], [], []; span = 1.0 if eagle else .62
	for s in ( 1, -1 ):  # wings: inner arm, then separate primaries
		n_ = 26
		for k in range( n_ ):
			u = ( k + .5 ) / n_; y0 = .03 + span * min( u * 1.35, .72 ); prim = max( 0, u - .62 ) / .38; L = ( .20 if eagle else .15 ) * ( 1 + ( .8 if eagle else 1.15 ) * prim ) * ( .8 + .2 * math.sin( u * 3 ) ); ang = math.pi - prim * ( 1.35 if eagle else 1.5 ); rt = np.array( ( .075 + .05 * math.sin( u * 3.1 ) - .05 * prim, y0, flap * y0 * ( 1 - .5 * y0 ) + .02 ) ); d = np.array( ( math.cos( ang ), math.sin( ang ), flap * .35 * prim ) ); w_ = np.array( ( -d[ 1 ], d[ 0 ], 0 ) ) * ( .026 if eagle else .020 ); b = len( Vw )
			for t, q in ( ( 0, .7 ), ( .35, 1.1 ), ( .75, 1. ), ( 1, .25 ) ):
				for e_ in ( -1, 0, 1 ): p = rt + d * L * t + w_ * q * e_ + ( 0, 0, -.012 * abs( e_ ) - .02 * t * t + .001 * k ); Vw.append( ( p[ 0 ], s * p[ 1 ], p[ 2 ] ) ); Cw.append( ( .02, .02, .022 ) if ( prim > .55 and not eagle and t > .3 ) else np.array( ( .055, .033, .02 ) if eagle else ( .48, .50, .53 ) ) * rng.uniform( .8, 1.2 ) )
			Fw += [ ( b + i * 3 + j, b + i * 3 + j + 1, b + i * 3 + j + 4, b + i * 3 + j + 3 ) for i in range( 3 ) for j in range( 2 ) ]
	for k in range( 9 ):
		a = ( k - 4 ) * .13; b = len( Vw )
		for t in ( 0, .5, 1 ):
			for e_ in ( -1, 0, 1 ): r = .15 + t * .15; Vw.append( ( -r * math.cos( a ) + .02, r * math.sin( a ) + e_ * .014, .004 * k * .2 - .004 * abs( e_ ) ) ); Cw.append( ( .72, .68, .62 ) if eagle else ( .78, .78, .78 ) )
		Fw += [ ( b + i * 3 + j, b + i * 3 + j + 1, b + i * 3 + j + 4, b + i * 3 + j + 3 ) for i in range( 2 ) for j in range( 2 ) ]
	o = mesh( 'wings', Vw, Fw, pm ); w = o.data; bpy.data.objects.remove( o ); w.attributes.new( 'coat', 'FLOAT_COLOR', 'POINT' ).data.foreach_set( 'color', np.c_[ np.clip( np.array( Cw ), 0, 1 ), np.ones( len( Cw ) ) ].astype( np.float32 ).ravel() ); return [ me, w ]
def fish( hue=0 ):
	me = flesh( 'fish', [ [ ( .16, 0, 0, .012 ), ( .11, 0, 0, .032 ), ( .03, 0, .002, .044 ), ( -.08, .006, 0, .030 ), ( -.17, .016, 0, .012 ) ] ], .005, 4, [ ( ( -.215, .026, 0 ), ( .040, .003, .042 ), ( 0, 0, -.2 ) ), ( ( 0, 0, .055 ), ( .05, .003, .022 ), ( 0, .2, 0 ) ), ( ( .06, .045, -.02 ), ( .03, .014, .003 ), ( .4, .2, .6 ) ), ( ( .06, -.045, -.02 ), ( .03, .014, .003 ), ( -.4, .2, -.6 ) ) ] ); c0 = ( ( .62, .16, .02 ), ( .75, .70, .62 ), ( .16, .15, .08 ) )[ hue ]
	V, C = paint( me, lambda V: np.where( ( fbm( V + hue, 14, 2 ) > .15 )[ :, None ] & ( hue < 2 ), ( .8, .77, .7 ) if hue == 0 else ( .6, .12, .02 ), c0 ) ); me.materials.append( M_( 'scale', lambda: coat_mat( 'scale', .22, .7 ) ) ); return [ me ]
def crab():
	leg = [ S2( [ ( .02 * k - .035, .045, .035, .008 ), ( .03 * k - .05, .095, .055, .007 ), ( .036 * k - .06, .135, .006, .003 ) ] ) for k in range( 4 ) ]; ch = [ c for l in leg for c in l ] + S2( [ ( .045, .05, .035, .010 ), ( .10, .075, .045, .011 ), ( .125, .045, .045, .018 ), ( .165, .025, .045, .005 ) ] ); me = flesh( 'crab', ch, .0032, 3, [ ( ( 0, 0, .038 ), ( .052, .070, .023 ), ( 0, 0, 0 ) ) ] ); V, C = paint( me, lambda V: np.where( ( V[ :, 2 ] < .025 )[ :, None ], ( .62, .42, .28 ), ( .50, .10, .035 ) ) ); me.materials.append( M_( 'scale', lambda: coat_mat( 'scale', .3, .6 ) ) ); return [ me ] + [ ball( ( .055, s * .02, .066 ), .006, M_( 'eye', glossy_black ) ) for s in ( 1, -1 ) ]
def butterfly( c ):
	V, F, C = [], [], []; o_ = [ ( 0, .002 ), ( .012, .010 ), ( .028, .026 ), ( .026, .036 ), ( .008, .034 ), ( -.004, .024 ), ( -.020, .028 ), ( -.026, .016 ), ( -.014, .004 ) ]; fl = rng.uniform( .3, 1.2 )
	for s in ( 1, -1 ):
		b = len( V ); V.append( ( .004, s * .012 * math.cos( fl ), .012 * math.sin( fl ) ) ); C.append( c )
		for x, y in o_: V.append( ( x, s * y * math.cos( fl ), y * math.sin( fl ) ) ); C.append( ( .02, .015, .012 ) if y > .015 else c )
		F += [ ( b, b + 1 + i, b + 1 + ( i + 1 ) % len( o_ ) ) for i in range( len( o_ ) ) ]
	o = mesh( 'bf', V, F, M_( 'plume', lambda: coat_mat( 'plume', .42, .45 ) ), False ); m = o.data; bpy.data.objects.remove( o ); m.attributes.new( 'coat', 'FLOAT_COLOR', 'POINT' ).data.foreach_set( 'color', np.c_[ np.array( C ), np.ones( len( C ) ) ].astype( np.float32 ).ravel() ); return [ m ]
