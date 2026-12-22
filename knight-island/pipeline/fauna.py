# Scanned animals -> game meshes: perch cut off, decimated, one baked texture pair, faces -Y (game +Z). Deer and wolf get a rig and clips.
# blender -b -P fauna.py -- <animals dir> name...
import bpy, bmesh, sys, os, math, numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname( os.path.abspath( __file__ ) ); sys.path.insert( 0, HERE ); OUT = HERE + '/../game/fauna/'; os.makedirs( OUT, exist_ok=True )
argv = sys.argv[ sys.argv.index( '--' ) + 1: ]; SRC = argv[ 0 ]
def line( V, a, b ): a, b = np.array( a ), np.array( b ); d = b - a; k = np.clip( ( V - a ) @ d / ( d @ d ), 0, 1 ); return np.linalg.norm( V - a - k[ :, None ] * d, axis=1 )
x, y, z = ( lambda V: V[ :, 0 ] ), ( lambda V: V[ :, 1 ] ), ( lambda V: V[ :, 2 ] )
#  name: heading (deg, 0 = +x), origin (x,y,z), scale, tris, texture, what to cut away
A = dict(
	bluecrab=( 90, ( 0, 0, 0 ), 1.1, 5000, 1024, None ), crab=( -90, ( 0, 0, 0 ), 1.2, 6000, 1024, None ), frog=( 180, ( 0, 0, 0 ), 1.25, 3500, 512, None ),
	buzzard=( 0, ( .10, 0, .42 ), 1., 7000, 1024, lambda V: ( z( V ) < .27 ) & ( x( V ) > -.12 ) ), eagle=( 0, ( .13, 0, .215 ), 1., 7000, 1024, lambda V: ( z( V ) < .215 ) & ( x( V ) > .0 ) ),
	owl=( 0, ( .01, 0, .25 ), 1., 6000, 1024, lambda V: ( z( V ) < .09 ) | ( ( z( V ) < .335 ) & ( y( V ) > .008 ) & ( x( V ) < .07 ) & ( x( V ) > -.09 ) ) | ( line( V, ( .08, -.1, .08 ), ( .02, -.02, .21 ) ) < .034 ) | ( ( line( V, ( .02, -.02, .20 ), ( -.17, .22, .41 ) ) < .03 ) & ( ( z( V ) < .305 ) | ( y( V ) > .045 ) ) ) | ( y( V ) > .068 ) | ( ( x( V ) < -.05 ) & ( line( V, ( -.02, .03, .29 ), ( -.17, .2, .41 ) ) < .024 ) ) | ( ( y( V ) > .04 ) & ( z( V ) < .36 ) & ( z( V ) > .30 ) & ( x( V ) < -.0 ) ) ),
	pheasant=( 0, ( .30, 0, .052 ), 1., 7000, 1024, lambda V: z( V ) < .052 ), puffin=( 0, ( 0, 0, .026 ), 1., 5000, 1024, lambda V: z( V ) < .026 ),
	raven=( 0, ( .06, 0, .325 ), .9, 7000, 1024, lambda V: ( ( z( V ) < .325 ) & ( x( V ) > -.09 ) ) | ( line( V, ( -.04, .02, .29 ), ( .12, 0, .27 ) ) < .035 ) ), woodpecker=( 90, ( 0, .010, .38 ), 1., 5000, 1024, lambda V: ( y( V ) > .010 ) & ( z( V ) < .485 ) | ( z( V ) < .24 ) ),
	gull=( -45, ( .0, 0, 0 ), 1., 6000, 1024, None ), gull2=( 0, ( 0, 0, .27 ), 1., 7000, 1024, None ), pintail=( 0, ( .04, 0, .045 ), 1.35, 6000, 1024, None ), kingfisher=None,
	carp=( 0, ( 0, 0, .08 ), 1., 4000, 1024, None ), trout=( 0, ( 0, 0, .07 ), 1., 3500, 1024, None ), trout2=( 0, ( 0, 0, .065 ), 1., 3500, 1024, None ),
	boat_venus=( 0, ( 0, 0, 0 ), 1., 9000, 2048, None ), doe=( 0, ( 0, 0, 0 ), 1., 11000, 2048, None ), wolf=( 0, ( 0, 0, 0 ), 1.05, 11000, 2048, None ) )
def lum( c ): return c @ np.array( [ .3, .59, .11 ], np.float32 )
def tint( n, c ):  # linear colour; undo museum light and greyed scans
	L = lum( c )[ ..., None ]; sm = lambda a, b, v: np.clip( ( v - a ) / ( b - a ), 0, 1 ) ** 2 * ( 3 - 2 * np.clip( ( v - a ) / ( b - a ), 0, 1 ) )
	if n == 'buzzard': return L * ( np.array( [ 1.00, .74, .50 ] ) * ( 1 - sm( .15, .6, L ) ) + np.array( [ 1.05, .95, .80 ] ) * sm( .15, .6, L ) )
	if n == 'eagle': return L ** 1.08 * ( np.array( [ .92, .62, .38 ] ) * ( 1 - sm( .15, .55, L ) ) + np.array( [ 1.05, .84, .56 ] ) * sm( .15, .55, L ) )
	if n == 'owl': L = np.clip( L * 1.35, 0, 1 ); return L * ( np.array( [ 1.10, .78, .46 ] ) * ( 1 - sm( .16, .40, L ) ) + np.array( [ 1.12, 1.05, .95 ] ) * sm( .16, .40, L ) )
	if n == 'puffin': s = c.max( -1, keepdims=True ) - c.min( -1, keepdims=True ); red = sm( .02, .12, c[ ..., :1 ] - c[ ..., 1:2 ] ); w = c * np.array( [ 1.04, 1.02, 1.42 ] ); g = lum( w )[ ..., None ]; w = g + ( w - g ) * .35; w = w * ( .35 + .95 * sm( .03, .30, g ) ); return w * ( 1 - red ) + c * np.array( [ 1.7, 1.05, .8 ] ) * red
	if n == 'raven': return L * .30 * np.array( [ .94, .96, 1.08 ] )
	if n == 'pintail': w = c * np.array( [ 1.02, .98, 1.08 ] ); return w * ( .8 + .35 * sm( .1, .5, L ) )
	if n == 'gull' or n == 'gull2': g = L; return ( g + ( c - g ) * .8 ) * 1.05
	if n == 'doe': g = L; k = g + ( c - g ) * .72; return k * np.array( [ .70, .80, .64 ] )
	if n == 'wolf': g = L; return ( g + ( c - g ) * 1.15 ) * np.array( [ .74, .70, .64 ] ) * ( .72 + .4 * sm( .05, .5, g ) )
	return c
def save( name, a ):
	im = bpy.data.images.new( name, a.shape[ 1 ], a.shape[ 0 ], alpha=False ); im.colorspace_settings.name = 'Non-Color'; b = np.ones( a.shape[ :2 ] + ( 4, ), np.float32 ); b[ ..., :a.shape[ 2 ] ] = a; im.pixels.foreach_set( b.ravel() ); im.filepath_raw = OUT + name + '.png'; im.file_format = 'PNG'; im.save(); bpy.data.images.remove( im )
def make( n ):
	yaw, org, sc, tris, res, cut = A[ n ]; bpy.ops.wm.open_mainfile( filepath='%s/%s.blend' % ( SRC, n ) )
	for o in list( bpy.data.objects ):
		if o.type != 'MESH': bpy.data.objects.remove( o )
	hi = bpy.data.objects[ n ]; me = hi.data; me.transform( hi.matrix_world ); hi.matrix_world = Matrix(); hi.parent = None
	V = np.empty( len( me.vertices ) * 3, np.float32 ); me.vertices.foreach_get( 'co', V ); V = V.reshape( -1, 3 )
	if cut is not None: k = cut( V ); bm = bmesh.new(); bm.from_mesh( me ); bm.verts.ensure_lookup_table(); bmesh.ops.delete( bm, geom=[ bm.verts[ i ] for i in np.nonzero( k )[ 0 ] ], context='VERTS' ); keep( bm ); bm.to_mesh( me ); bm.free()
	me.transform( Matrix.Scale( sc, 4 ) @ Matrix.Rotation( math.radians( -90 - yaw ), 4, 'Z' ) @ Matrix.Translation( -Vector( org ) ) ); hi.modifiers.clear()
	lo = hi.copy(); lo.data = me.copy(); lo.name = n + '_lo'; bpy.context.scene.collection.objects.link( lo ); bpy.context.view_layer.objects.active = lo
	for o in bpy.data.objects: o.select_set( o == lo )
	w = lo.modifiers.new( 'w', 'WELD' ); w.merge_threshold = max( hi.dimensions ) * dict( frog=5e-3, owl=2e-3 ).get( n, 1e-4 ); bpy.ops.object.modifier_apply( modifier='w' ); bm = bmesh.new(); bm.from_mesh( lo.data ); bmesh.ops.holes_fill( bm, edges=[ e for e in bm.edges if e.is_boundary ], sides=90 ) if n in ( 'frog', 'owl', 'puffin', 'raven', 'pheasant', 'woodpecker', 'crab' ) else None; bmesh.ops.triangulate( bm, faces=[ f for f in bm.faces if len( f.verts ) > 4 ] ); bm.to_mesh( lo.data ); bm.free(); d = lo.modifiers.new( 'd', 'DECIMATE' ); lo.data.calc_loop_triangles(); d.ratio = min( 1, tris / len( lo.data.loop_triangles ) ); d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply( modifier='d' )
	while lo.data.uv_layers: lo.data.uv_layers.remove( lo.data.uv_layers[ 0 ] )
	lo.data.uv_layers.new( name='u' ); bpy.ops.object.mode_set( mode='EDIT' ); bpy.ops.mesh.select_all( action='SELECT' ); bpy.ops.uv.smart_project( angle_limit=math.radians( 66 ), island_margin=.004, area_weight=.3 ); bpy.ops.object.mode_set( mode='OBJECT' ); lo.data.shade_smooth(); lo.data.materials.clear()
	m = bpy.data.materials.new( 'fauna' ); m.use_nodes = True; lo.data.materials.append( m ); t = m.node_tree.nodes.new( 'ShaderNodeTexImage' ); m.node_tree.nodes.active = t; s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 1; s.render.threads_mode = 'FIXED'; s.render.threads = 1; s.render.bake.margin = 6; size = max( hi.dimensions )
	hi.select_set( True ); R = {}
	for hm in hi.data.materials:  # whatever the material is, its colour goes out as light: scans come lit, unlit or mixed
		T_ = hm.node_tree; em = next( ( q for q in T_.nodes if q.type == 'EMISSION' ), None ); pr = next( ( q for q in T_.nodes if q.type == 'BSDF_PRINCIPLED' ), None ); src = em.inputs[ 'Color' ] if em else pr.inputs[ 'Specular Tint' if n == 'doe' else 'Base Color' ]; e = T_.nodes.new( 'ShaderNodeEmission' )
		so = src.links[ 0 ].from_socket if src.links else None
		while so and so.node.type in ( 'MIX', 'HUE_SAT' ) and any( i.links for i in so.node.inputs ): so = next( i for i in so.node.inputs if i.links ).links[ 0 ].from_socket  # back to the photograph: tints are lost on the way
		if so: T_.links.new( so, e.inputs[ 'Color' ] )
		else: e.inputs[ 'Color' ].default_value = src.default_value
		out = next( q for q in T_.nodes if q.type == 'OUTPUT_MATERIAL' ); T_.links.new( e.outputs[ 0 ], out.inputs[ 'Surface' ] )
	for kind, smp in ( ( 'EMIT', 2 ), ( 'NORMAL', 2 ), ( 'AO', 14 ) ):
		im = bpy.data.images.new( kind, res, res, float_buffer=True ); im.colorspace_settings.name = 'Non-Color'; t.image = im; s.cycles.samples = smp
		if kind == 'AO': s.world = s.world or bpy.data.worlds.new( 'w' ); s.world.light_settings.distance = size * .12
		bpy.ops.object.bake( type=kind, use_selected_to_active=True, cage_extrusion=size * ( .03 if n == 'frog' else .012 ), max_ray_distance=size * ( .07 if n == 'frog' else .03 ), margin=6 ); a = np.empty( res * res * 4, np.float32 ); im.pixels.foreach_get( a ); R[ kind ] = a.reshape( res, res, 4 )
	fill( R )
	c = np.clip( tint( n, R[ 'EMIT' ][ ..., :3 ] ), 0, 1 ); c = np.where( c < .0031308, c * 12.92, 1.055 * np.maximum( c, 1e-6 ) ** ( 1 / 2.4 ) - .055 ); save( n + '_c', c ); q = R[ 'NORMAL' ][ ..., :3 ]; rough = np.full( ( res, res ), .8 ); save( n + '_n', np.dstack( [ q[ ..., 0 ], q[ ..., 1 ], rough, R[ 'AO' ][ ..., 0 ] ] )[ ..., :3 ] if False else np.dstack( [ q[ ..., 0 ], q[ ..., 1 ], R[ 'AO' ][ ..., 0 ] ] ) )
	bpy.data.objects.remove( hi ); lo.name = n; lo.data.name = n; m.node_tree.nodes.remove( t ); clips = 0
	if n in ( 'doe', 'wolf' ): import quad; clips = quad.rig( n, lo, sc )
	for o in bpy.data.objects: o.select_set( True )
	bpy.ops.export_scene.gltf( filepath=OUT + n + '.glb', export_format='GLB', use_selection=True, export_yup=True, export_tangents=True, export_image_format='NONE', export_animations=bool( clips ), export_animation_mode='ACTIONS', export_optimize_animation_size=True, export_def_bones=False )
	print( 'FAUNA', n, len( lo.data.polygons ), [ round( v, 2 ) for v in lo.dimensions ], clips )
def fill( R ):  # where the ray missed the scan, take what lies next to it
	ok = R[ 'EMIT' ][ ..., :3 ].sum( -1 ) > .0015
	for _ in range( 40 ):
		if ok.all(): break
		cnt = sum( np.roll( ok, d, a ).astype( np.float32 ) for d in ( 1, -1 ) for a in ( 0, 1 ) ); new = ~ok & ( cnt > 0 )
		for k in R: acc = sum( np.roll( R[ k ] * ok[ ..., None ], d, a ) for d in ( 1, -1 ) for a in ( 0, 1 ) ); R[ k ][ new ] = ( acc / np.maximum( cnt, 1 )[ ..., None ] )[ new ]
		ok |= new
def keep( bm ):  # drop loose scraps after the cut
	seen = set(); G = []
	for v in bm.verts:
		if v in seen: continue
		st, g = [ v ], []; seen.add( v )
		while st:
			q = st.pop(); g.append( q )
			for e in q.link_edges:
				w = e.other_vert( q )
				if w not in seen: seen.add( w ); st.append( w )
		G.append( g )
	big = max( len( g ) for g in G ); bmesh.ops.delete( bm, geom=[ v for g in G if len( g ) < big * .02 for v in g ], context='VERTS' )
for n in argv[ 1: ]:
	try: make( n )
	except Exception as e: import traceback; traceback.print_exc(); print( 'FAIL', n, e )
