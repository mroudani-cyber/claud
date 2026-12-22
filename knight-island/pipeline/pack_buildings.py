# Built places -> game: single things as meshes in world space, repeated things as placement lists, loose props as spawn points.
#   blender -b -P pack_buildings.py -- temple|cottage|camp|beach
import bpy, sys, os, json, numpy as np
D = os.path.dirname( os.path.abspath( __file__ ) ); G = D + '/../game'; view = sys.argv[ -1 ]; bpy.ops.wm.open_mainfile( filepath=f'{ D }/build/b_{ view }.blend' ); os.makedirs( G + '/places', exist_ok=True )
sys.path.insert( 0, D )
TAKE = { 'temple': ( { 'temple': 110000, 'bridge': 26000 }, [ 'ivy_temple', 'pads', 'lilies' ] ), 'cottage': ( { 'cottage_walls': 9000, 'cottage_stone': 9000, 'cottage_wood': 16000, 'glass': 99, 'fence': 1600, 'log_stack': 1200 }, [ 'tiles', 'ivy_cottage' ] ), 'camp': ( { 'tent': 1200, 'tent_poles': 200, 'guy_ropes': 80, 'cooking_tripod': 200, 'cauldron': 600, 'firewood': 280, 'log_stack': 1200 }, [] ), 'beach': ( {}, [] ) }[ view ]
PROP = { 'wine_barrel_01': 'barrel', 'wooden_bucket_01': 'bucket', 'wooden_crate_01': 'crate', 'wooden_stool_01': 'stool', 'wicker_basket_01': 'basket', 'treasure_chest': 'chest', 'wooden_lantern_01': 'lantern', 'wooden_picnic_table': 'picnic', 'wooden_axe_02': 'axe2', 'wooden_axe': 'axe', 'stone_fire_pit': 'firepit', 'rusted_spade_01': 'spade', 'tree_stump_01': 'stump', 'tree_stump_02': 'stump2', 'wooden_barrels_01_barrel0': 'barrel' }
T = lambda me: sum( len( p.vertices ) - 2 for p in me.polygons ); sc = bpy.context.scene; keep, lists, props = [], {}, {}
for n, lim in TAKE[ 0 ].items():
	o = bpy.data.objects.get( n )
	if not o: print( '## missing', n ); continue
	me = bpy.data.meshes.new_from_object( o.evaluated_get( bpy.context.evaluated_depsgraph_get() ) ); me.transform( o.matrix_world ); q = bpy.data.objects.new( f'{ view }_{ n }', me ); sc.collection.objects.link( q )
	if T( me ) > lim: bpy.context.view_layer.objects.active = q; d = q.modifiers.new( 'd', 'DECIMATE' ); d.ratio = lim / T( me ); d.use_collapse_triangulate = True; me2 = bpy.data.meshes.new_from_object( q.evaluated_get( bpy.context.evaluated_depsgraph_get() ) ); q.modifiers.clear(); q.data = me2
	sm = np.zeros( len( q.data.polygons ), bool ) if n not in ( 'cauldron', 'tent', 'guy_ropes' ) else np.ones( len( q.data.polygons ), bool ); q.data.polygons.foreach_set( 'use_smooth', sm )
	if n in ( 'temple', 'bridge', 'cottage_walls', 'cottage_stone' ): q.data.polygons.foreach_set( 'use_smooth', np.ones( len( q.data.polygons ), bool ) ); q.data.set_sharp_from_angle( angle=.6 )
	keep.append( q ); print( '##', q.name, T( q.data ) )
if view == 'beach':  # the jetty: join the instances
	dg = bpy.context.evaluated_depsgraph_get(); parts = [ ( it.object.data.copy(), it.matrix_world.copy() ) for it in dg.object_instances if it.is_instance and it.parent and it.parent.name == 'jetty' ]
	pl = [ [ list( r ) for r in m ] for _, m in parts ]; json.dump( [ [ m[ 0 ][ 3 ], m[ 1 ][ 3 ], m[ 2 ][ 3 ] ] for m in pl ], open( f'{ G }/places/jetty.json', 'w' ) ); print( '## jetty', len( pl ), pl[ 0 ] )
else:
	dg = bpy.context.evaluated_depsgraph_get(); meshes = {}
	for it in dg.object_instances:
		if it.is_instance and it.parent and it.parent.name in TAKE[ 1 ]:
			nm = f'{ it.parent.name }_{ len( [ k for k in meshes if k[ 0 ] == it.parent.name and k != ( it.parent.name, it.object.name ) ] ) }' if ( it.parent.name, it.object.name ) not in meshes else meshes[ ( it.parent.name, it.object.name ) ][ 0 ]
			if ( it.parent.name, it.object.name ) not in meshes: meshes[ ( it.parent.name, it.object.name ) ] = ( nm, it.object.original )
			m = it.matrix_world; lists.setdefault( nm, [] ).append( [ m[ r ][ c ] for r in range( 3 ) for c in range( 4 ) ] )
	for ( pn, on ), ( nm, src ) in meshes.items():
		me = bpy.data.meshes.new_from_object( src ); q = bpy.data.objects.new( 'inst_' + nm, me ); sc.collection.objects.link( q ); lim = { 'tiles': 28, 'pads': 14, 'lilies': 170 }.get( pn, 10 )
		if T( me ) > lim: d = q.modifiers.new( 'd', 'DECIMATE' ); d.ratio = lim / T( me ); q.data = bpy.data.meshes.new_from_object( q.evaluated_get( bpy.context.evaluated_depsgraph_get() ) ); q.modifiers.clear()
		q.data.polygons.foreach_set( 'use_smooth', np.ones( len( q.data.polygons ), bool ) ); keep.append( q ); A = np.array( lists[ nm ] ).reshape( -1, 3, 4 )
		# to the game's axes: x, z, -y
		R = np.array( ( ( 1, 0, 0 ), ( 0, 0, 1 ), ( 0, -1, 0 ) ), float ); Bm = R @ A[ :, :, :3 ] @ R.T; Tm = ( R @ A[ :, :, 3:4 ] ); buf = np.concatenate( [ Bm, Tm ], 2 ).astype( np.float32 ).reshape( -1, 12 )
		if pn.startswith( 'ivy' ): buf = buf[ np.random.default_rng( 1 ).permutation( len( buf ) )[ :26000 ] ]
		buf.tofile( f'{ G }/places/{ view }_{ nm }.f32' ); print( '##', nm, len( buf ), T( q.data ) )
	for o in bpy.data.objects:
		if o.type != 'MESH' or not o.name.endswith( '.001' ): continue
		k = next( ( p for p in sorted( PROP, key=len, reverse=True ) if o.name.startswith( p ) ), None )
		if not k: continue
		key = PROP[ k ] + ( o.name[ -5 ] if k.endswith( 'barrel0' ) else '' ); C = np.array( [ o.matrix_world @ v.co for v in o.data.vertices ] ); props.setdefault( key, [] ).append( ( C, o.matrix_world.to_euler().z ) )
	P = []
	for k, v in props.items(): C = np.concatenate( [ a for a, _ in v ] ); lo, hi = C.min( 0 ), C.max( 0 ); P.append( { 'tag': 'barrel' if k.startswith( 'barrel' ) else k, 'at': [ round( float( ( lo[ 0 ] + hi[ 0 ] ) / 2 ), 3 ), round( float( lo[ 2 ] ), 3 ), round( float( -( lo[ 1 ] + hi[ 1 ] ) / 2 ), 3 ) ], 'yaw': round( v[ 0 ][ 1 ], 3 ), 'size': [ round( float( x ), 2 ) for x in hi - lo ] } )
	json.dump( P, open( f'{ G }/places/{ view }_props.json', 'w' ) ); print( '## props', [ ( p[ 'tag' ], p[ 'size' ] ) for p in P ] )
if keep:
	bpy.ops.object.select_all( action='DESELECT' ); [ o.select_set( True ) for o in keep ]
	bpy.ops.export_scene.gltf( filepath=f'{ G }/places/{ view }.glb', use_selection=True, export_materials='EXPORT', export_image_format='NONE', export_yup=True, export_animations=False, export_vertex_color='NONE' if view != 'temple' else 'MATERIAL', export_attributes=False )
