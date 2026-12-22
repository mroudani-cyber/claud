# lighter middle distance firs: fewer branch faces
import bpy, sys, os
G = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game/models/' )
for t in ( 'fir_a', 'fir_b', 'fir_c' ):
	bpy.ops.wm.read_factory_settings( use_empty=True ); bpy.ops.import_scene.gltf( filepath=G + t + '.glb' )
	for o in [ o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith( t + '_L1' ) ]:
		n = len( o.data.polygons )
		if n < 9000: print( t, 'already light', n ); continue
		bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all( action='DESELECT' ); o.select_set( True ); bpy.ops.object.mode_set( mode='EDIT' ); bpy.ops.mesh.separate( type='MATERIAL' ); bpy.ops.object.mode_set( mode='OBJECT' ); P = [ q for q in bpy.context.selected_objects ]
		for q in P:
			if 'bark' in q.data.materials[ 0 ].name: m = q.modifiers.new( 'd', 'DECIMATE' ); m.ratio = .24; bpy.context.view_layer.objects.active = q; bpy.ops.object.modifier_apply( modifier='d' )
		bpy.ops.object.select_all( action='DESELECT' ); [ q.select_set( True ) for q in P ]; bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); o.name = o.data.name = t + '_L1'; print( t, n, len( o.data.polygons ) )
	bpy.ops.object.select_all( action='SELECT' ); bpy.ops.export_scene.gltf( filepath=G + t + '.glb', use_selection=True, export_materials='EXPORT', export_image_format='NONE', export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_yup=True, export_animations=False )
