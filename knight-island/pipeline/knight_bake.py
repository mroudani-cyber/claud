# Full sculpt -> game mesh: normal and occlusion maps, and the texture islands (to take the painted light out of the colour).
import bpy, sys, os, numpy as np
R = os.path.dirname( os.path.abspath( __file__ ) ); OUT = sys.argv[ -2 ]; kind = sys.argv[ -1 ]; bpy.ops.wm.open_mainfile( filepath=R + '/build/knight.blend' ); O = bpy.data.objects; rig = O[ 'rig' ]; rig.data.pose_position = 'REST'; sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 1 if kind == 'NORMAL' else 24; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
with bpy.data.libraries.load( R + '/build/knight_hi.blend' ) as ( s, d ): d.objects = list( s.objects )
hi = [ o for o in d.objects ]; [ sc.collection.objects.link( o ) for o in hi ]; lo = [ O[ 'shell' ], O[ 'helm_' ] ]
if kind == 'NORMAL':
	T, I = [], []; n = 0
	for o in lo:
		me = o.data; me.calc_loop_triangles(); uv = np.empty( len( me.loops ) * 2, np.float32 ); me.uv_layers[ 0 ].data.foreach_get( 'uv', uv ); uv = uv.reshape( -1, 2 ); lt = np.empty( len( me.loop_triangles ) * 3, np.int32 ); me.loop_triangles.foreach_get( 'loops', lt ); vi = np.empty( len( me.loops ), np.int32 ); me.loops.foreach_get( 'vertex_index', vi ); key = np.unique( np.concatenate( [ vi[ :, None ], np.round( uv * 8192 ).astype( np.int32 ) ], 1 ), axis=0, return_inverse=True )[ 1 ].ravel(); lt = lt.reshape( -1, 3 ); K = key[ lt ]; lab = np.arange( key.max() + 1 )
		while True:
			m = lab[ K ].min( 1 ); l2 = lab.copy(); np.minimum.at( l2, K.ravel(), np.repeat( m, 3 ) ); l2 = l2[ l2 ]
			if ( l2 == lab ).all(): break
			lab = l2
		u, ii = np.unique( lab[ K[ :, 0 ] ], return_inverse=True ); T.append( uv[ lt ] ); I.append( ii.ravel() + n ); n += len( u ); print( '## islands', len( u ) )
	np.savez( OUT + '/uv.npz', t=np.concatenate( T ), i=np.concatenate( I ) )
size = 4096 if kind == 'NORMAL' else 2048; im = bpy.data.images.new( 'bake', size, size, float_buffer=False ); im.colorspace_settings.name = 'Non-Color'
m = lo[ 0 ].data.materials[ 0 ]; m.use_nodes = True; nd = m.node_tree.nodes.new( 'ShaderNodeTexImage' ); nd.image = im; m.node_tree.nodes.active = nd
for o in O: o.hide_render = o not in lo + hi
sc.render.bake.use_selected_to_active = True; sc.render.bake.cage_extrusion = .006; sc.render.bake.max_ray_distance = .014; sc.render.bake.margin = 12
for k, ( l, h ) in enumerate( zip( lo, [ next( o for o in hi if 'armour' in o.name ), next( o for o in hi if 'helm' in o.name ) ] ) ):
	bpy.ops.object.select_all( action='DESELECT' ); h.select_set( True ); l.select_set( True ); bpy.context.view_layer.objects.active = l; sc.render.bake.use_clear = k == 0; bpy.ops.object.bake( type=kind )
im.filepath_raw = f'{ OUT }/{ kind.lower() }.png'; im.file_format = 'PNG'; im.save(); print( '## baked', kind )
