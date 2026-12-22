# The skiff that lies at the jetty: overlapping planks on ribs, three thwarts, floorboards above the water line, two oars.  blender -b -P boat.py -- game/models/boat.glb [look.png]
# Made with its bow to +z of the game (Blender -y), water line at height 0. Picture places in metres, along the grain.
import bpy, sys, math, numpy as np
A = sys.argv[ sys.argv.index( '--' ) + 1: ]; bpy.ops.wm.read_factory_settings( use_empty=True ); R = np.random.default_rng( 4 )
W = bpy.data.materials.new( 'boat_wood' ); L, B, KEEL = 4.7, .80, -.26
def mesh( name, V, F, UV ):
	me = bpy.data.meshes.new( name ); me.from_pydata( [ tuple( map( float, v ) ) for v in V ], [], F ); u = me.uv_layers.new( name='UVMap' ); k = 0
	for p in me.polygons:
		p.use_smooth = False
		for i in p.loop_indices: u.data[ i ].uv = UV[ me.loops[ i ].vertex_index ]
	me.materials.append( W ); o = bpy.data.objects.new( name, me ); bpy.context.scene.collection.objects.link( o ); return o
def beam_( t ): a = abs( t ); return B * ( 1 - a ** 2.7 ) ** .60 if t > 0 else B * ( 1 - a ** 3.2 * .46 )  # t 1 at the bow, -1 at the transom
def top( t ): return .36 + .20 * max( t, 0 ) ** 2 + .07 * min( t, 0 ) ** 2
def low( t ): return KEEL + ( .34 * max( t - .35, 0 ) ** 1.7 / .65 ** 1.7 if t > .35 else .10 * max( -t - .5, 0 ) ** 2 / .25 )
def skin( t, s ): x = beam_( t ) * math.sin( s * math.pi / 2 ) ** .72; y = low( t ) + ( top( t ) - low( t ) ) * ( .22 * s + .78 * s ** 2.3 ); return np.array( ( x, -t * L / 2, y ) )
T = np.concatenate( ( np.linspace( -1, .8, 30 ), np.linspace( .84, 1., 9 ) ) ); parts = []; N = 7
for side in ( -1, 1 ):
	for k in range( N ):  # each plank laps over the one below
		s0, s1 = k / N + .004, ( k + 1.16 ) / N if k < N - 1 else 1.; V, F, U = [], [], []; off = R.random() * 5
		for i, t in enumerate( T ):
			a, b = skin( t, max( s0, .02 ) ), skin( t, s1 ); e = skin( t, min( 1, s0 + .02 ) ) - skin( t, max( .015, s0 - .02 ) ); n = np.array( ( e[ 2 ], 0, -e[ 0 ] ) ); n /= np.linalg.norm( n ) + 1e-9; w = .016; ln = ( t + 1 ) * L / 2 + off; d = np.linalg.norm( b - a )
			for p, q, v in ( ( a + n * w, 0, 0 ), ( b + n * .002, 0, d ), ( b - n * .012, 0, d + .015 ), ( a + n * ( w - .014 ), 0, -.015 ) ): V.append( ( p[ 0 ] * side, p[ 1 ], p[ 2 ] ) ); U.append( ( ln, v + k * .21 ) )
		for i in range( len( T ) - 1 ):
			for j in range( 4 ): f = ( i * 4 + j, i * 4 + ( j + 1 ) % 4, ( i + 1 ) * 4 + ( j + 1 ) % 4, ( i + 1 ) * 4 + j ); F.append( f if side > 0 else f[ ::-1 ] )
		parts.append( mesh( 'p', V, F, U ) )
def box( c, d, rot=0., pitch=0., along=0, seed=None ):  # lengths d; the grain runs along axis "along"
	c, h = np.array( c, float ), np.array( d ) / 2; V, F, U = [], [], []; o = R.random( 2 ) * 4; cz, sz, cx, sx = math.cos( rot ), math.sin( rot ), math.cos( pitch ), math.sin( pitch )
	for ax in range( 3 ):
		for sg in ( -1, 1 ):
			p, q = [ i for i in range( 3 ) if i != ax ]; b = len( V )
			for u, v in ( ( -1, -1 ), ( 1, -1 ), ( 1, 1 ), ( -1, 1 ) ): w = np.zeros( 3 ); w[ ax ], w[ p ], w[ q ] = sg * h[ ax ], u * h[ p ], v * h[ q ]; g = ( w[ along ], w[ p if p != along else q ] ) if ax != along else ( w[ p ], w[ q ] ); U.append( ( g[ 0 ] + o[ 0 ], g[ 1 ] + o[ 1 ] ) ); w = np.array( ( w[ 0 ], w[ 1 ] * cx - w[ 2 ] * sx, w[ 1 ] * sx + w[ 2 ] * cx ) ); V.append( c + np.array( ( w[ 0 ] * cz - w[ 1 ] * sz, w[ 0 ] * sz + w[ 1 ] * cz, w[ 2 ] ) ) )
			f = ( b, b + 1, b + 2, b + 3 ); F.append( f if ( sg > 0 ) == ( ax != 1 ) else f[ ::-1 ] )
	parts.append( mesh( 'b', V, F, U ) )
def pipe( P, r, sides=8, cap=True, seed=0. ):
	P = [ np.array( p, float ) for p in P ]; r = r if hasattr( r, '__len__' ) else [ r ] * len( P ); V, F, U = [], [], []; ln = 0.
	for i, p in enumerate( P ):
		d = P[ min( i + 1, len( P ) - 1 ) ] - P[ max( i - 1, 0 ) ]; d /= np.linalg.norm( d ); s = np.cross( d, ( 0, 0, 1 ) if abs( d[ 2 ] ) < .9 else ( 1, 0, 0 ) ); s /= np.linalg.norm( s ); u = np.cross( s, d ); ln += np.linalg.norm( p - P[ i - 1 ] ) if i else 0.
		for j in range( sides + 1 ): a = j / sides * 2 * math.pi; V.append( p + ( s * math.cos( a ) + u * math.sin( a ) ) * r[ i ] ); U.append( ( ln + seed, j / sides * 2 * math.pi * max( r[ i ], .012 ) ) )
	m = sides + 1; F = [ ( i * m + j, i * m + j + 1, ( i + 1 ) * m + j + 1, ( i + 1 ) * m + j ) for i in range( len( P ) - 1 ) for j in range( sides ) ]
	if cap: F += [ tuple( range( sides - 1, -1, -1 ) ), tuple( range( ( len( P ) - 1 ) * m, ( len( P ) - 1 ) * m + sides ) ) ]
	o = mesh( 'c', V, F, U ); parts.append( o )
	for q in o.data.polygons: q.use_smooth = len( q.vertices ) == 4
# ribs, rails, keel, stem, transom
for t in np.linspace( -.86, .84, 13 ):
	for side in ( -1, 1 ): pipe( [ ( skin( t, s )[ 0 ] * side * .975, skin( t, s )[ 1 ], skin( t, s )[ 2 ] + .012 ) for s in np.linspace( .08, .985, 9 ) ], .016, 6 )
for side in ( -1, 1 ): pipe( [ ( skin( t, 1. )[ 0 ] * side, skin( t, 1. )[ 1 ], top( t ) + .012 ) for t in T ], .027, 8 ); pipe( [ ( skin( t, .93 )[ 0 ] * side * .955, skin( t, 1. )[ 1 ], top( t ) - .05 ) for t in T[ :-5 ] ], .018, 6 )
pipe( [ ( 0, -t * L / 2, low( t ) - .015 ) for t in np.linspace( -1, .9, 14 ) ] + [ ( 0, -L / 2 * .985, .06 ), ( 0, -L / 2 * 1.005, .32 ), ( 0, -L / 2 * 1.03, top( 1 ) + .14 ) ], [ .034 ] * 14 + [ .036, .036, .030 ], 8 )
V = [ skin( -1, s ) for s in np.linspace( .02, 1, 14 ) ]; V = [ ( v[ 0 ], v[ 1 ], v[ 2 ] ) for v in V ] + [ ( -v[ 0 ], v[ 1 ], v[ 2 ] ) for v in V[ ::-1 ] ]; m = len( V )
V2 = V + [ ( v[ 0 ], v[ 1 ] - .03, v[ 2 ] ) for v in V ]; mesh_ = mesh( 't', V2, [ tuple( range( m ) )[ ::-1 ], tuple( range( m, 2 * m ) ) ], [ ( v[ 0 ], v[ 2 ] ) for v in V2 ] ); parts.append( mesh_ )
for i, x in enumerate( np.linspace( -.50, .50, 7 ) ):  # floorboards above the water line
	h = [ t for t in np.linspace( -.97, .97, 80 ) if skin( t, .62 )[ 0 ] > abs( x ) + .02 or beam_( t ) * .80 > abs( x ) + .07 ]; a, b = max( min( h ), -.96 ), min( max( h ), .62 - .34 * abs( x ) ); box( ( x, -( a + b ) / 2 * L / 2, .085 + R.normal( 0, .002 ) ), ( .155, ( b - a ) * L / 2, .020 ), 0, 0, 1 )
for t, w in ( ( -.74, .34 ), ( -.06, .24 ), ( .46, .22 ) ): bw = beam_( t ) * .945; [ box( ( 0, -t * L / 2 + d, .335 ), ( bw * 2, w / 2 - .006, .028 ), 0, 0, 0 ) for d in ( -w / 4, w / 4 ) ]; box( ( 0, -t * L / 2, .21 ), ( .05, .05, .24 ), 0, 0, 2 )
box( ( 0, 1.02, .13 ), ( 1.0, .05, .07 ), 0, 0, 0 )  # what his feet push against
for side in ( -1, 1 ):  # rowlocks
	x = skin( -.18, 1. )[ 0 ] * side; box( ( x, .18 * L / 2, top( -.18 ) + .04 ), ( .05, .20, .05 ), 0, 0, 1 ); [ pipe( [ ( x, .18 * L / 2 + d, top( -.18 ) + .05 ), ( x, .18 * L / 2 + d, top( -.18 ) + .15 ) ], .010, 6 ) for d in ( -.042, .042 ) ]
bpy.ops.object.select_all( action='DESELECT' )
for o in parts: o.select_set( True )
bpy.context.view_layer.objects.active = parts[ 0 ]; bpy.ops.object.join(); hull = bpy.context.view_layer.objects.active; hull.name = 'hull'; parts.clear()
# one oar: the rowlock at 0, the grip toward +x, the blade out to -x
pipe( [ ( x, 0, 0 ) for x in ( .80, .66, .64, .3, 0, -.8, -1.45 ) ], [ .017, .017, .024, .026, .027, .024, .021 ], 10 ); V, F, U = [], [], []; n = 12
for i in range( n ):
	k = i / ( n - 1 ); x = -1.35 - k * .72; w = .022 + .062 * min( 1, k * 2.4 ) ** .8 * ( 1 - max( 0, k - .93 ) * 3 ); th = .016 * ( 1 - k * .62 ) + .002; [ ( V.append( ( x, yy * th * .5, zz * w ) ), U.append( ( k * .72, zz * w + yy * .4 ) ) ) for yy, zz in ( ( -1, -1 ), ( -1.7, 0 ), ( -1, 1 ), ( 1, 1 ), ( 1.7, 0 ), ( 1, -1 ) ) ]
F = [ ( i * 6 + j, i * 6 + ( j + 1 ) % 6, ( i + 1 ) * 6 + ( j + 1 ) % 6, ( i + 1 ) * 6 + j ) for i in range( n - 1 ) for j in range( 6 ) ] + [ tuple( range( 6 ) )[ ::-1 ], tuple( range( ( n - 1 ) * 6, n * 6 ) ) ]; parts.append( mesh( 'bl', V, F, U ) ); pipe( [ ( .05, 0, 0 ), ( -.05, 0, 0 ) ], .031, 10 )
bpy.ops.object.select_all( action='DESELECT' )
for o in parts: o.select_set( True )
bpy.context.view_layer.objects.active = parts[ 0 ]; bpy.ops.object.join(); oar = bpy.context.view_layer.objects.active; oar.name = 'oar'
for o in ( hull, oar ):
	o.data.update(); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all( action='DESELECT' ); o.select_set( True )
	if o == oar: bpy.ops.object.mode_set( mode='EDIT' ); bpy.ops.mesh.select_all( action='SELECT' ); bpy.ops.mesh.normals_make_consistent( inside=False ); bpy.ops.object.mode_set( mode='OBJECT' )
	print( o.name, len( o.data.polygons ), [ round( v, 2 ) for v in o.dimensions ] )
bpy.ops.object.select_all( action='SELECT' ); bpy.ops.export_scene.gltf( filepath=A[ 0 ], export_format='GLB', export_tangents=True, export_yup=True )
if len( A ) > 1:
	sc = bpy.context.scene; W.use_nodes = True; W.node_tree.nodes[ 'Principled BSDF' ].inputs[ 0 ].default_value = ( .32, .2, .11, 1 ); oar.location = ( .74, .42, .53 ); oar.rotation_euler = ( 0, -.2, .3 + math.pi ); cam = bpy.data.cameras.new( 'c' ); co = bpy.data.objects.new( 'c', cam ); sc.collection.objects.link( co ); co.location = ( 3.6, -4.2, 2.9 ); from mathutils import Vector; co.rotation_euler = ( Vector( ( 0, 0, .1 ) ) - co.location ).to_track_quat( '-Z', 'Y' ).to_euler(); sc.camera = co
	l = bpy.data.objects.new( 's', bpy.data.lights.new( 's', 'SUN' ) ); l.data.energy = 4; l.rotation_euler = ( .7, .3, .4 ); sc.collection.objects.link( l ); sc.world = bpy.data.worlds.new( 'w' ); sc.world.use_nodes = True; sc.world.node_tree.nodes[ 'Background' ].inputs[ 0 ].default_value = ( .5, .6, .7, 1 ); sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.render.resolution_x, sc.render.resolution_y = 900, 640; sc.render.filepath = A[ 1 ]; bpy.ops.render.render( write_still=True )
