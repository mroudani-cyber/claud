# Everything the knight carries. The shotgun, revolver, sword come from the earlier kit; the shield, axe, dagger, torch and shells are made here.
# Frame: forward = -Y (game +Z), up = +Z (game +Y). Moving parts stay separate nodes on their real pivots.
import sys, os; sys.path.insert( 0, os.path.dirname( os.path.abspath( __file__ ) ) )
from charlib import *; import json
SC = ( 'scabbard', 'chape', 'locket', 'throat', 'frog' ); KB = HOME + '/gun-knight-locomotion-test/'; J = json.load( open( KB + 'game/public/assets/knight.json' ) )[ 'weapons' ]; bpy.ops.wm.open_mainfile( filepath=KB + 'build/knight.blend' ); O = bpy.data.objects; mats = {}
print( 'HOLSTER', ( O[ 'holster' ].matrix_world.inverted() @ O[ 'revolver' ].matrix_world ), O[ 'holster' ].matrix_world, O[ 'sword' ].matrix_world )
for w in ( 'shotgun', 'revolver', 'sword', 'holster' ):
	root = O[ w ]; I = root.matrix_world.inverted(); 
	for q in J[ w ][ 'parts' ]:
		o = O.get( q[ 'node' ] )
		if not o: print( 'MISSING', q[ 'node' ] ); continue
		piv = ( I @ o.matrix_world ).translation.copy() if q.get( 'moves' ) else Vector(); apply_all( o ); o.data.transform( Matrix.Translation( -piv ) @ I ); o[ 'w' ] = w; o[ 'mv' ] = bool( q.get( 'moves' ) ); o[ 'mat' ] = q[ 'mat' ]; o[ 'piv' ] = tuple( piv ); o[ 'part' ] = q[ 'part' ]
for o in list( O ):
	if 'w' not in o.keys(): bpy.data.objects.remove( o )
made = {}
def finish( w, objs ):  # static parts joined by material under one root, moving ones on their pivots
	root = bpy.data.objects.new( w, None ); bpy.context.scene.collection.objects.link( root ); out = [ root ]; by = {}
	for o in objs:
		if not o.get( 'uv' ): cube_uv( o, .22 )
		smooth( o, 38 ); setmat( o, o[ 'mat' ] )
		if o.get( 'mv' ): n = o[ 'part' ].split( '_', 1 )[ -1 ]; piv = o[ 'piv' ]; join( [ o ], n ); o.location = piv; o.parent = root; out.append( o )
		else: by.setdefault( o[ 'mat' ], [] ).append( o )
	for m, L in by.items(): q = join( L, f'{ w }_{ m }' ); q.parent = root; out.append( q )
	V = np.concatenate( [ arr( o.data.vertices, 'co', 3 ) + np.array( o.location ) for o in out[ 1: ] ] ); print( 'ARM', w, sum( ntris( o ) for o in out[ 1: ] ), V.min( 0 ).round( 3 ), V.max( 0 ).round( 3 ), [ o.name for o in out[ 1: ] ] ); export( 'arm_' + w + '.glb', out, False )
	for o in out: bpy.data.objects.remove( o )
def mesh( V, F, mat, uv=None, **k ):
	me = bpy.data.meshes.new( 'm' ); me.from_pydata( [ tuple( map( float, v ) ) for v in V ], [], F ); o = bpy.data.objects.new( 'm', me ); bpy.context.scene.collection.objects.link( o ); o[ 'mat' ] = mat
	if uv is not None: vi = arr( me.loops, 'vertex_index', 1, np.int32 ); me.uv_layers.new( name='uv0' ).data.foreach_set( 'uv', np.array( uv, np.float32 )[ vi ].ravel() ); o[ 'uv' ] = 1
	bm = bmesh.new(); bm.from_mesh( me ); k.get( 'fix', True ) and bmesh.ops.recalc_face_normals( bm, faces=bm.faces ); bm.to_mesh( me ); bm.free(); return o
def bevel( o, w=.002, s=2 ): only( [ o ] ); m = o.modifiers.new( 'b', 'BEVEL' ); m.width = w; m.segments = s; m.limit_method = 'ANGLE'; m.angle_limit = .6; bpy.ops.object.modifier_apply( modifier='b' ); return o
def tube( path, radii, mat, n=14, flat=1., ax=None ):  # loft of ellipses along a path
	P = np.array( path, float ); T = np.gradient( P, axis=0 ); T /= np.linalg.norm( T, axis=1, keepdims=True ); up = np.array( ax or ( 1, 0, 0 ), float ); V, F, U = [], [], []; L = np.concatenate( [ [ 0 ], np.cumsum( np.linalg.norm( np.diff( P, axis=0 ), axis=1 ) ) ] )
	for i, ( p, t ) in enumerate( zip( P, T ) ):
		a = up - t * ( up @ t ); a /= np.linalg.norm( a ); b = np.cross( t, a ); r = radii[ i ] if hasattr( radii, '__len__' ) else radii
		for j in range( n + 1 ): q = j / n * 2 * np.pi; V.append( p + a * np.cos( q ) * r * flat + b * np.sin( q ) * r ); U.append( ( j / n * .18, L[ i ] * 2. ) )
	for i in range( len( P ) - 1 ):
		for j in range( n ): k = i * ( n + 1 ) + j; F.append( ( k, k + 1, k + n + 2, k + n + 1 ) )
	for i, e in ( ( 0, 0 ), ( len( P ) - 1, 1 ) ): c = len( V ); V.append( P[ i ] ); U.append( ( .5, .5 ) ); F += [ ( c, i * ( n + 1 ) + j + 1, i * ( n + 1 ) + j ) if not e else ( c, i * ( n + 1 ) + j, i * ( n + 1 ) + j + 1 ) for j in range( n ) ]
	return mesh( V, F, mat, U )
def lathe( prof, mat, at=( 0, 0, 0 ), axis='z', n=24 ):  # (radius, along)
	V, F = [], []
	for r, h in prof:
		for j in range( n ): q = j / n * 2 * np.pi; c, s = r * np.cos( q ), r * np.sin( q ); V.append( np.array( ( c, s, h ) if axis == 'z' else ( c, h, s ) if axis == 'y' else ( h, c, s ) ) + at )
	for i in range( len( prof ) - 1 ):
		for j in range( n ): F.append( ( i * n + j, i * n + ( j + 1 ) % n, ( i + 1 ) * n + ( j + 1 ) % n, ( i + 1 ) * n + j ) )
	F.append( tuple( range( n ) )[ ::-1 ] ); F.append( tuple( range( ( len( prof ) - 1 ) * n, len( prof ) * n ) ) ); return mesh( V, F, mat )
for w in ( 'shotgun', 'revolver', 'sword', 'holster' ): finish( w, [ o for o in list( O ) if o.get( 'w' ) == w and not any( k in o[ 'part' ] for k in SC ) ] )
finish( 'scabbard', [ o for o in list( O ) if o.get( 'w' ) == 'sword' and any( k in o[ 'part' ] for k in SC ) ] )
# ---- the shield: bent boards under painted canvas, steel rim and boss, two leather grips. Face looks to -Y, point down. Origin between the grips.
W, H, R = .30, .74, .46; hw = lambda v: W * ( 1. if v < .34 else math.sqrt( max( 0., 1 - ( ( v - .34 ) / .66 ) ** 2.35 ) ) ); top = lambda u: .022 * ( 1 - u * u )
def sp( u, v, d=0. ): x = u * max( hw( v ), .004 ); a = x / R; z = H * ( .46 - v ) + top( u ) * ( 1 - v ); return np.array( ( math.sin( a ) * ( R + d ), -( math.cos( a ) * ( R + d ) - R ) - .030 * math.sin( v * 2.7 ) - .035, z ) )
nu, nv = 28, 34; vs = [ ( j / nv ) ** .9 if j else 0. for j in range( nv ) ] + [ .9985 ]; g = [ [ ( i / nu * 2 - 1, v ) for i in range( nu + 1 ) ] for v in vs ]
def sheet( d, mat, uvf ): V = [ sp( u, v, d ) for r in g for u, v in r ]; U = [ uvf( u * hw( v ) / W, v ) for r in g for u, v in r ]; F = [ ( j * ( nu + 1 ) + i, j * ( nu + 1 ) + i + 1, ( j + 1 ) * ( nu + 1 ) + i + 1, ( j + 1 ) * ( nu + 1 ) + i ) for j in range( nv ) for i in range( nu ) ]; F = F if d < .005 else [ f[ ::-1 ] for f in F ]; return mesh( V, F, mat, U, fix=False )
front = sheet( .013, 'shield', lambda u, v: ( u * .5 + .5, 1 - v ) ); back = sheet( .0, 'oak', lambda u, v: ( u * .7, v * 1.6 ) )
outl = [ ( i / 24 * 2 - 1, 0. ) for i in range( 25 ) ] + [ ( 1., v ) for v in vs[ 1: ] ] + [ ( -1., v ) for v in vs[ :0:-1 ] ]; ring = [ sp( u, v, .0065 ) for u, v in outl ]; P = np.array( ring + ring[ :1 ] )
keep = [ 0 ]
for i in range( 1, len( P ) ):
	if np.linalg.norm( P[ i ] - P[ keep[ -1 ] ] ) > .006: keep.append( i )
P = P[ keep ]; P[ -1 ] = P[ 0 ]; rim = tube( P, .0105, 'steel', 10, 1., ( 0, 1, 0 ) ); L = [ front, back, rim ]
def dome( at, n, r, h, mat, prof=None ):
	o = lathe( prof or [ ( r, 0 ), ( r, h * .25 ), ( r * .85, h * .62 ), ( r * .5, h * .92 ), ( r * .02, h ) ], mat, n=20 if r > .01 else 10 ); o.data.transform( Matrix.Translation( Vector( at ) ) @ Vector( ( 0, 0, 1 ) ).rotation_difference( Vector( n ) ).to_matrix().to_4x4() ); return o
def nrm( u, v ): a, b, c = sp( u, v ), sp( u + .01, v ), sp( u, v + .01 ); n = np.cross( b - a, c - a ); n /= np.linalg.norm( n ); return n if n[ 1 ] < 0 else -n
L.append( dome( sp( 0, .40, .012 ), nrm( 0, .40 ), .078, .05, 'steel', [ ( .098, 0 ), ( .098, .004 ), ( .082, .006 ), ( .078, .016 ), ( .066, .034 ), ( .044, .047 ), ( .016, .054 ), ( .011, .062 ), ( .001, .070 ) ] ) )
for k in range( 8 ): a = k / 8 * 2 * np.pi; u, v = math.cos( a ) * .088 / W, .40 + math.sin( a ) * .088 / H; L.append( dome( sp( u, v, .016 ), nrm( u, v ), .006, .005, 'brass' ) )
for u, v in outl[ ::4 ]:
	uu, vv = u * ( 1 - .085 ), v + ( .035 if v < .02 else 0 )
	if vv < .93: L.append( dome( sp( uu, vv, .013 ), nrm( uu, vv ), .0055, .004, 'brass' ) )
for z, x0, x1, dy, wd in ( ( .005, .075, .195, .070, .022 ), ( -.012, -.165, -.075, .062, .016 ) ):  # grips: forearm strap and hand strap
	V, F, U = [], [], []; n = 14
	for i in range( n + 1 ):
		t = i / n; x = x0 + ( x1 - x0 ) * t; b = sp( x / W, .46 - z / H, 0. ); y = b[ 1 ] + .002 + dy * math.sin( t * math.pi ) ** .7
		for s in ( -1, 1 ):
			for q in ( 0, .004 ): V.append( ( x, y + q, z + s * wd ) ); U.append( ( t * .5, s * .08 + q ) )
	for i in range( n ): a = i * 4; b = a + 4; F += [ ( a, b, b + 2, a + 2 ), ( a + 1, a + 3, b + 3, b + 1 ), ( a, a + 1, b + 1, b ), ( a + 2, b + 2, b + 3, a + 3 ) ]
	L.append( mesh( V, F, 'leather', U ) )
	for x in ( x0, x1 ):
		for s in ( -.5, .5 ): L.append( dome( sp( x / W, .46 - ( z + s * wd ) / H, -.001 ) + np.array( ( 0, .004, 0 ) ), ( 0, 1, 0 ), .005, .003, 'brass' ) )
finish( 'shield', L )
# ---- felling axe: ash haft along +Z(up the haft), edge to -Y
hz = np.linspace( -.36, .40, 22 ); haft = tube( [ ( 0, .012 * math.sin( ( z + .36 ) * 7 ), z ) for z in hz ], [ .0155 + .004 * ( z < -.32 ) + .002 * abs( math.sin( z * 5 ) ) for z in hz ], 'ash', 16, .72 )
prof = [ ( .050, .028, .013 ), ( .020, .032, .016 ), ( -.010, .030, .0165 ), ( -.035, .024, .012 ), ( -.070, .030, .0075 ), ( -.105, .050, .0045 ), ( -.128, .066, .0022 ), ( -.140, .073, .0004 ) ]; V, F = [], []
for y, h, t in prof:
	low = .035 * max( 0, ( -y - .03 ) / .11 ) ** 1.4; bow = .012 if y < -.13 else 0
	for z, x in ( ( h, .6 ), ( h * .3, 1. ), ( -h * .3 - low * .3, 1. ), ( -h - low, .6 ) ): V.append( ( t * x, y - bow * ( 1 - ( z / .08 ) ** 2 ) * .6, .345 + z ) )
	for z, x in ( ( -h - low, .6 ), ( -h * .3 - low * .3, 1. ), ( h * .3, 1. ), ( h, .6 ) ): V.append( ( -t * x, y - bow * ( 1 - ( z / .08 ) ** 2 ) * .6, .345 + z ) )
for i in range( len( prof ) - 1 ):
	for j in range( 8 ): F.append( ( i * 8 + j, i * 8 + ( j + 1 ) % 8, ( i + 1 ) * 8 + ( j + 1 ) % 8, ( i + 1 ) * 8 + j ) )
F += [ tuple( range( 8 ) )[ ::-1 ], tuple( range( 56, 64 ) ) ]; head = bevel( mesh( V[ :48 ] , [ f for f in F[ :40 ] ] + [ tuple( range( 8 ) )[ ::-1 ] ], 'gunmetal' ), .0015 ); edge = mesh( V[ 40: ], [ tuple( i - 40 for i in f ) for f in F[ 40:56 ] ] + [ tuple( range( 16, 24 ) ) ], 'blade' ); finish( 'axe', [ haft, head, edge, tube( [ ( 0, .004, -.30 + i * .013 ) for i in range( 12 ) ], .0215, 'leather', 14, .78 ) ] )
# ---- dagger: blade to -Y
def blade( y0, y1, w0, t0, mat='blade', tip=.28 ):
	V, F = [], []; n = 14
	for i in range( n + 1 ): s = i / n; k = 1 if s < 1 - tip else max( 1 - ( ( s - 1 + tip ) / tip ) ** 1.6, .01 ); y = y0 + ( y1 - y0 ) * s; w, t = w0 * k * ( 1 - .25 * s ), t0 * ( 1 - .45 * s ) * max( k, .2 ); V += [ ( 0, y, w ), ( t, y, 0 ), ( 0, y, -w ), ( -t, y, 0 ) ]
	for i in range( n ):
		for j in range( 4 ): F.append( ( i * 4 + j, i * 4 + ( j + 1 ) % 4, i * 4 + 4 + ( j + 1 ) % 4, i * 4 + 4 + j ) )
	F += [ ( 3, 2, 1, 0 ), tuple( range( n * 4, n * 4 + 4 ) ) ]; return mesh( V, F, mat )
finish( 'dagger', [ blade( -.052, -.30, .0145, .0042 ), lathe( [ ( .030, -.045 ), ( .033, -.048 ), ( .033, -.052 ), ( .020, -.056 ) ], 'gunmetal', axis='y' ), lathe( [ ( .011, -.046 ), ( .0135, -.02 ), ( .0125, .01 ), ( .0145, .045 ) ], 'walnut', axis='y' ), lathe( [ ( .018, .044 ), ( .026, .049 ), ( .026, .054 ), ( .010, .060 ) ], 'brass', axis='y' ) ] )
# ---- torch: burning end up
zz = np.linspace( -.26, .20, 12 ); finish( 'torch', [ tube( [ ( .004 * math.sin( z * 20 ), .004 * math.cos( z * 17 ), z ) for z in zz ], [ .013 + .004 * ( z + .26 ) for z in zz ], 'ash', 10 ), tube( [ ( 0, 0, .13 + i * .012 ) for i in range( 15 ) ], [ .026 + .010 * math.sin( i / 14 * 3.0 ) + .0025 * ( i % 2 ) for i in range( 15 ) ], 'pitch', 14 ), lathe( [ ( .024, .118 ), ( .029, .120 ), ( .029, .134 ), ( .024, .136 ) ], 'gunmetal' ) ] )
# ---- shotgun shell and revolver case (axis -Y = forward)
finish( 'shell', [ lathe( [ ( .0100, .024 ), ( .0112, .0235 ), ( .0112, .0215 ), ( .0102, .021 ), ( .0102, .004 ) ], 'brass', axis='y', n=16 ), lathe( [ ( .0100, .004 ), ( .0100, -.034 ), ( .0085, -.0365 ), ( .003, -.035 ) ], 'hull', axis='y', n=16 ) ] ); finish( 'case', [ lathe( [ ( .0055, .017 ), ( .0064, .0165 ), ( .0064, .015 ), ( .0057, .0145 ), ( .0056, -.016 ), ( .0048, -.0162 ), ( .0047, .010 ) ], 'brass', axis='y', n=14 ) ] )
