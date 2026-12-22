# One found model (car, hydrant, crate ...) made ready for the city: true length, three weights, one picture sheet.
#   blender -b -P city_things.py -- <model.glb|gltf> <name> <length m> <out folder> <picture size> <faces near,mid,far> [turn degrees] [keep-regex] [drop-regex]
import bpy, sys, math, os, re, numpy as np
from mathutils import Matrix, Vector
a = sys.argv[ sys.argv.index( '--' ) + 1: ]; SRC, NAME, LEN, OUT, PX = a[ 0 ], a[ 1 ], float( a[ 2 ] ), a[ 3 ], int( a[ 4 ] ); TRI = [ int( x ) for x in a[ 5 ].split( ',' ) ]; TURN = float( a[ 6 ] ) if len( a ) > 6 else 0; KEEP = a[ 7 ] if len( a ) > 7 else ''; DROP = a[ 8 ] if len( a ) > 8 else ''
bpy.ops.wm.read_factory_settings( use_empty=True ); sc = bpy.context.scene
if SRC.startswith( 'kit:' ): sys.path.insert( 0, os.path.dirname( os.path.abspath( __file__ ) ) ); import city_kit; city_kit.build( SRC[ 4: ] )
else: bpy.ops.import_scene.gltf( filepath=SRC )
sc.frame_set( 0 )
obs = [ o for o in sc.objects if o.type == 'MESH' and len( o.data.polygons ) and ( not KEEP or re.search( KEEP, o.name, re.I ) ) and not ( DROP and ( re.search( DROP, o.name, re.I ) or any( m and re.search( DROP, m.name, re.I ) for m in o.data.materials ) ) ) ]
print( 'parts:', [ o.name for o in obs ][ :60 ] ); dg = bpy.context.evaluated_depsgraph_get(); parts = []
for o in obs:
	me = bpy.data.meshes.new_from_object( o.evaluated_get( dg ), preserve_all_data_layers=True, depsgraph=dg ); me.transform( o.matrix_world )
	if o.matrix_world.determinant() < 0: me.flip_normals()
	if not me.uv_layers: me.uv_layers.new( name='UVMap' )
	me.uv_layers[ 0 ].name = 'src'
	for l in list( me.uv_layers )[ 1: ]: me.uv_layers.remove( l )
	n = bpy.data.objects.new( o.name, me ); parts.append( n )
for o in list( sc.objects ): bpy.data.objects.remove( o )
for n in parts: sc.collection.objects.link( n ); n.select_set( True )
bpy.context.view_layer.objects.active = parts[ 0 ]
if len( parts ) > 1: bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active; ob.name = NAME; me = ob.data
CUT = [ float( x ) for x in a[ 9 ].split( ',' ) ] if len( a ) > 9 else [ 0. ]  # a scan's own piece of ground is cut away: height at the left and right side, then what is left of the width
if any( CUT ):
	import bmesh
	bm = bmesh.new(); bm.from_mesh( me ); P = np.array( [ v.co[ : ] for v in bm.verts ] ); lo, hi = P.min( 0 ), P.max( 0 ); side = int( np.argmin( ( hi - lo )[ :2 ] ) ); z = lambda f: lo[ 2 ] + ( hi[ 2 ] - lo[ 2 ] ) * f
	def off( co, no ): bmesh.ops.bisect_plane( bm, geom=bm.verts[ : ] + bm.edges[ : ] + bm.faces[ : ], plane_co=co, plane_no=no, clear_inner=True )
	c0, c1 = CUT[ 0 ], CUT[ min( 1, len( CUT ) - 1 ) ]; tilt = math.atan2( z( c1 ) - z( c0 ), hi[ side ] - lo[ side ] ); no = [ 0, 0, math.cos( tilt ) ]; no[ side ] = -math.sin( tilt ); at = [ 0, 0, z( c0 ) ]; at[ side ] = lo[ side ]; off( at, no )
	if len( CUT ) > 3:
		for x, k in ( ( CUT[ 2 ], 1 ), ( CUT[ 3 ], -1 ) ): q = [ 0, 0, 0 ]; q[ side ] = x; e = [ 0, 0, 0 ]; e[ side ] = k; off( q, e )
	bm.to_mesh( me ); bm.free(); me.transform( Matrix.Rotation( tilt if side == 0 else -tilt, 4, 'Y' if side == 0 else 'X' ) )
co = np.empty( len( me.vertices ) * 3, np.float32 ); me.vertices.foreach_get( 'co', co ); co = co.reshape( -1, 3 ); lo, hi = np.percentile( co, .05, 0 ), np.percentile( co, 99.95, 0 ); d = hi - lo
M = Matrix.Translation( Vector( ( -( lo[ 0 ] + hi[ 0 ] ) / 2, -( lo[ 1 ] + hi[ 1 ] ) / 2, -co[ :, 2 ].min() ) ) ); long = max( d[ 0 ], d[ 1 ] ) if LEN > 0 else d[ 2 ]; s = abs( LEN ) / long if LEN else 1.
R = Matrix.Rotation( math.radians( TURN + ( 90 if LEN > 0 and d[ 0 ] > d[ 1 ] else 0 ) ), 4, 'Z' ); me.transform( R @ Matrix.Scale( s, 4 ) @ M ); print( NAME, 'was', d.round( 2 ), 'scale', round( s, 3 ), 'tris', sum( len( p.vertices ) - 2 for p in me.polygons ) )
def reduce( o, want ):
	n = sum( len( p.vertices ) - 2 for p in o.data.polygons )
	if n > want * 1.05: m = o.modifiers.new( 'd', 'DECIMATE' ); m.ratio = want / n; m.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply( modifier='d' )
bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set( mode='EDIT' ); bpy.ops.mesh.select_all( action='SELECT' ); bpy.ops.mesh.remove_doubles( threshold=.0004, use_sharp_edge_from_normals=True ) ; bpy.ops.mesh.delete_loose(); bpy.ops.mesh.normals_make_consistent( inside=False ) if SRC.startswith( 'kit:' ) else None; bpy.ops.object.mode_set( mode='OBJECT' ); reduce( ob, TRI[ 0 ] )
# a sheet of its own
sh = me.uv_layers.new( name='sheet' ); me.uv_layers.active = sh; bpy.ops.object.mode_set( mode='EDIT' ); bpy.ops.mesh.select_all( action='SELECT' ); bpy.ops.uv.smart_project( angle_limit=math.radians( 62 ), island_margin=.0015 if PX > 600 else .003, area_weight=.3 ); bpy.ops.uv.pack_islands( margin=.0025, rotate=True ); bpy.ops.object.mode_set( mode='OBJECT' )
me.uv_layers[ 'src' ].active_render = True; me.uv_layers.active = me.uv_layers[ 'sheet' ]
sc.render.engine = 'CYCLES'; sc.cycles.samples = 2; sc.cycles.use_denoising = False; sc.render.bake.margin = 6; sc.render.bake.use_clear = True; sc.world = bpy.data.worlds.new( 'w' ); sc.world.light_settings.distance = max( .15, abs( LEN ) * .12 )
def rig( m ):  # hooks for reading one input of a material as plain light
	m.use_nodes = True; nt = m.node_tree; b = next( ( n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED' ), None ); out = next( ( n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output ), None ) or nt.nodes.new( 'ShaderNodeOutputMaterial' )
	uvm = nt.nodes.new( 'ShaderNodeUVMap' ); uvm.uv_map = 'src'
	for n in nt.nodes:
		if n.type == 'UVMAP' and n != uvm: n.uv_map = 'src'
		if n.type == 'TEX_IMAGE' and not n.inputs[ 0 ].is_linked: nt.links.new( uvm.outputs[ 0 ], n.inputs[ 0 ] )
		if n.type == 'NORMAL_MAP': n.uv_map = 'src'
	old = out.inputs[ 0 ].links[ 0 ].from_socket if out.inputs[ 0 ].is_linked else None; e = nt.nodes.new( 'ShaderNodeEmission' ); t = nt.nodes.new( 'ShaderNodeTexImage' ); nt.nodes.active = t
	glass = bool( re.search( r'glass|window|windshield|windscreen', m.name, re.I ) ) and not re.search( 'frame|trim|rubber', m.name, re.I )
	if b:
		al = b.inputs[ 'Alpha' ]
		if not al.is_linked and al.default_value < .95: glass = True
		if b.inputs[ 'Transmission Weight' ].default_value > .3: glass = True
	return dict( m=m, nt=nt, b=b, out=out, old=old, e=e, t=t, glass=glass )
if not me.materials: me.materials.append( bpy.data.materials.new( 'plain' ) )
for i, m in enumerate( me.materials ):
	if m is None: me.materials[ i ] = bpy.data.materials.new( 'plain' )
rigs = [ rig( m ) for m in { m.name: m for m in me.materials }.values() ]; print( 'glass:', [ r[ 'm' ].name for r in rigs if r[ 'glass' ] ] )
ob.select_set( True ); bpy.context.view_layer.objects.active = ob
def bake( n, what, spp=2, data=True ):
	im = bpy.data.images.new( n, PX, PX, alpha=False, float_buffer=False ); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; sc.cycles.samples = spp
	for r in rigs:
		L = r[ 'nt' ].links; r[ 't' ].image = im
		if what in ( 'NORMAL', 'AO' ):
			if r[ 'old' ]: L.new( r[ 'old' ], r[ 'out' ].inputs[ 0 ] )
		else:
			L.new( r[ 'e' ].outputs[ 0 ], r[ 'out' ].inputs[ 0 ] ); ei = r[ 'e' ].inputs[ 0 ]
			for l in list( ei.links ): L.remove( l )
			if what == 'glass':
				ei.default_value = ( 1, 1, 1, 1 ) if r[ 'glass' ] else ( 0, 0, 0, 1 )
				if r[ 'b' ] and r[ 'b' ].inputs[ 'Alpha' ].is_linked and not r[ 'glass' ]: iv = r[ 'nt' ].nodes.new( 'ShaderNodeInvert' ); L.new( r[ 'b' ].inputs[ 'Alpha' ].links[ 0 ].from_socket, iv.inputs[ 1 ] ); L.new( iv.outputs[ 0 ], ei )
			elif r[ 'b' ] is None:  # a scan with its light painted in
				im_ = next( ( n for n in r[ 'nt' ].nodes if n.type == 'TEX_IMAGE' and n != r[ 't' ] and n.image ), None )
				if what == 'Base Color' and im_: L.new( im_.outputs[ 0 ], ei )
				else: v = { 'Roughness': .8, 'Metallic': 0. }.get( what, .4 ); ei.default_value = ( v, v, v, 1 )
			else:
				k = r[ 'b' ].inputs[ what ]
				if k.is_linked: L.new( k.links[ 0 ].from_socket, ei )
				else: v = k.default_value; ei.default_value = ( v, v, v, 1 ) if isinstance( v, float ) else tuple( v )
	bpy.ops.object.bake( type=what if what in ( 'NORMAL', 'AO' ) else 'EMIT' ); im.filepath_raw = f'{ OUT }/{ NAME }_{ n }.png'; im.file_format = 'PNG'; im.save()
bake( 'c', 'Base Color', data=False ); bake( 'r', 'Roughness' ); bake( 'm', 'Metallic' ); bake( 'g', 'glass' ); bake( 'n', 'NORMAL' ); bake( 'a', 'AO', 12 )
me.uv_layers.remove( me.uv_layers[ 'src' ] ); me.uv_layers[ 0 ].active_render = True; me.materials.clear(); me.materials.append( bpy.data.materials.new( 'thing' ) )
for l in list( me.color_attributes ): me.color_attributes.remove( l )
objs = [ ob ]; ob.name = NAME + '_L0'
import bmesh
def shed( o, small ):  # bolts, handles and wipers go first
	bm = bmesh.new(); bm.from_mesh( o.data ); seen = set(); gone = []
	for f in bm.faces:
		if f in seen: continue
		part, st = [], [ f ]; seen.add( f )
		while st:
			q = st.pop(); part.append( q )
			for e in q.edges:
				for g in e.link_faces:
					if g not in seen: seen.add( g ); st.append( g )
		P = np.array( [ v.co for q in part for v in q.verts ] )
		if np.linalg.norm( P.max( 0 ) - P.min( 0 ) ) < small: gone += part
	if len( gone ) < len( bm.faces ): bmesh.ops.delete( bm, geom=gone, context='FACES' )
	bm.to_mesh( o.data ); bm.free()
big = max( ob.dimensions )
for i in range( 1, len( TRI ) ):
	c = ob.copy(); c.data = ob.data.copy(); c.name = f'{ NAME }_L{ i }'; sc.collection.objects.link( c ); k = 0
	for f in ( ( .06, .10, .15, .2 ) if i == 1 else ( .12, .2, .3, .4 ) ):
		shed( c, big * f ); reduce( c, TRI[ i ] ); k = sum( len( p.vertices ) - 2 for p in c.data.polygons )
		if k < TRI[ i ] * 1.4: break
	objs.append( c )
print( NAME, [ sum( len( p.vertices ) - 2 for p in o.data.polygons ) for o in objs ], [ round( x, 2 ) for x in ob.dimensions ] )
for o in objs: o.select_set( True )
bpy.ops.export_scene.gltf( filepath=f'{ OUT }/{ NAME }.glb', export_format='GLB', use_selection=True, export_materials='NONE', export_tangents=False, export_apply=True )

# a look at it from its front left corner
for o in objs[ 1: ]: o.hide_render = True
m = bpy.data.materials.new( 'look' ); m.use_nodes = True; t = m.node_tree.nodes.new( 'ShaderNodeTexImage' ); t.image = bpy.data.images.load( f'{ OUT }/{ NAME }_c.png' ); b = next( n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED' ); m.node_tree.links.new( t.outputs[ 0 ], b.inputs[ 'Base Color' ] ); b.inputs[ 'Roughness' ].default_value = .6; ob.data.materials.clear(); ob.data.materials.append( m )
l = bpy.data.lights.new( 's', 'SUN' ); l.energy = 4; lo_ = bpy.data.objects.new( 's', l ); lo_.rotation_euler = ( .7, .2, -.6 ); sc.collection.objects.link( lo_ ); sc.world.use_nodes = True; sc.world.node_tree.nodes[ 'Background' ].inputs[ 0 ].default_value = ( .5, .6, .7, 1 ) if 'Background' in sc.world.node_tree.nodes else ( 1, 1, 1, 1 )
cam = bpy.data.cameras.new( 'c' ); cam.lens = 50; co_ = bpy.data.objects.new( 'c', cam ); D = Vector( ob.dimensions ).length; co_.location = Vector( ( .75, -1.25, .6 ) ) * D * .95 + Vector( ( 0, 0, ob.dimensions.z / 2 ) ); co_.rotation_euler = ( Vector( ( 0, 0, ob.dimensions.z / 2 ) ) - co_.location ).to_track_quat( '-Z', 'Y' ).to_euler(); sc.collection.objects.link( co_ ); sc.camera = co_
sc.cycles.samples = 8; sc.render.resolution_x, sc.render.resolution_y = 480, 320; sc.render.filepath = f'{ OUT }/{ NAME }_look.jpg'; sc.render.image_settings.file_format = 'JPEG'; sc.view_settings.view_transform = 'AgX'; bpy.ops.render.render( write_still=True )
