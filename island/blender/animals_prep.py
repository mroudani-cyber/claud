# Real animals: museum scans and artists' models (animals_credits.json), cleaned for the island.
# Stands and scale cubes come off, true size, facing +x, feet at z=0; coats become strand fur.
#   blender -b -P blender/animals_prep.py -- name...     ->  build/animals/<name>.blend
import bpy, bmesh, sys, os, math, numpy as np
from mathutils import Vector, Matrix
sys.path.insert( 0, os.path.dirname( os.path.abspath( __file__ ) ) )
ROOT = os.path.dirname( os.path.dirname( os.path.abspath( __file__ ) ) ); os.makedirs( ROOT + '/build/animals', exist_ok=True )
#        size axis+metres   facing(deg from +x)  faces  options
SPEC = dict( gull=( 'x', .60, 0, 49000, dict( cut=.16 ) ), gull2=( 'x', 1.40, -90, 120000, {} ), eagle=( 'z', .95, -50, 120000, {} ), raven=( 'z', .75, -45, 120000, {} ), owl=( 'z', .56, -60, 120000, {} ), buzzard=( 'x', 1.30, -90, 160000, {} ), pintail=( 'x', .56, 0, 200000, dict( cut=.40, gamma=1 ) ), pheasant=( 'x', .85, 180, 160000, {} ), kingfisher=( 'z', .17, -110, 12000, {} ), puffin=( 'z', .30, -20, 120000, {} ), woodpecker=( 'z', .55, 0, 120000, {} ),
	trout=( 'x', .34, 0, 60000, dict( solo=1, pca=1 ) ), trout2=( 'x', .38, 0, 60000, dict( solo=1, pca=1 ) ), carp=( 'x', .55, 0, 80000, dict( solo=1, pca=1 ) ), crab=( 'x', .16, 0, 120000, dict( solo=1 ) ), bluecrab=( 'x', .20, 0, 120000, {} ), frog=( 'x', .07, 0, 120000, dict( solo=1 ) ), doe=( 'z', 1.40, -90, 44000, dict( fur=1 ) ), wolf=( 'z', .88, -90, 31000, dict( fur=1 ) ), boat_venus=( 'x', 5.4, 0, 50000, {} ) )
for name in sys.argv[ sys.argv.index( '--' ) + 1: ]:
	ax, metres, face, faces, opt = SPEC[ name ]; bpy.ops.wm.read_factory_settings( use_empty=True ); bpy.ops.import_scene.gltf( filepath=f'{ ROOT }/raw/animals/{ name }.glb' ); s = bpy.context.scene; arm = [ o for o in s.objects if o.type == 'ARMATURE' ]
	if arm: print( 'bones', [ b.name for b in arm[ 0 ].data.bones ] )
	bpy.context.view_layer.update(); O = [ o for o in s.objects if o.type == 'MESH' and 'sphere' not in o.name.lower() ]; dg = bpy.context.evaluated_depsgraph_get(); new = []
	for o in O: me = bpy.data.meshes.new_from_object( o.evaluated_get( dg ), preserve_all_data_layers=True, depsgraph=dg ); me.transform( o.matrix_world ); n = bpy.data.objects.new( name, me ); s.collection.objects.link( n ); new.append( n )
	for o in list( s.objects ):
		if o not in new: bpy.data.objects.remove( o, do_unlink=True )
	bpy.ops.object.select_all( action='DESELECT' ); [ o.select_set( True ) for o in new ]; bpy.context.view_layer.objects.active = new[ 0 ]
	if len( new ) > 1: bpy.ops.object.join()
	o = bpy.context.view_layer.objects.active; me = o.data; bm = bmesh.new(); bm.from_mesh( me ); size = max( o.dimensions ); bmesh.ops.remove_doubles( bm, verts=bm.verts, dist=size * 1e-5 )
	if opt.get( 'solo' ):  # keep the animal, drop the cube that gave the scan its scale
		seen, parts = set(), []
		for v in bm.verts:
			if v in seen: continue
			st, c = [ v ], []; seen.add( v )
			while st:
				a = st.pop(); c.append( a )
				for e in a.link_edges: b = e.other_vert( a ); b not in seen and ( seen.add( b ), st.append( b ) )
			parts.append( c )
		parts.sort( key=len, reverse=True ); print( name, 'parts', [ len( p ) for p in parts[ :6 ] ] ); P0 = np.array( [ v.co for v in parts[ 0 ] ] ); c0, r0 = P0.mean( 0 ), np.linalg.norm( P0 - P0.mean( 0 ), axis=1 ).max(); kill = []
		for p in parts[ 1: ]: ( np.linalg.norm( np.mean( [ v.co for v in p ], 0 ) - c0 ) > r0 * .45 or len( p ) > 2000 ) and kill.extend( p )
		bmesh.ops.delete( bm, geom=kill, context='VERTS' )
	bm.to_mesh( me ); bm.free(); V = np.empty( len( me.vertices ) * 3, np.float32 ); me.vertices.foreach_get( 'co', V ); V = V.reshape( -1, 3 ).astype( float )
	if opt.get( 'pca' ): c = V.mean( 0 ); w, U = np.linalg.eigh( np.cov( ( V - c ).T ) ); x, z = U[ :, 2 ], U[ :, 1 ]; z = z * ( np.sign( z[ 2 ] ) or 1 ); y = np.cross( z, x ); V = ( V - c ) @ np.c_[ x, y, z ]
	a = math.radians( -face ); V = V @ np.array( ( ( math.cos( a ), -math.sin( a ), 0 ), ( math.sin( a ), math.cos( a ), 0 ), ( 0, 0, 1 ) ) ).T if 'pca' not in opt else V
	ext = np.ptp( V, axis=0 ); long = { 'x': ext[ 0 ] if face in ( 0, 180 ) else ext[ 1 ], 'z': ext[ 2 ] }[ ax ]; V *= metres / long; lo, hi = V.min( 0 ), V.max( 0 ); V -= ( ( lo[ 0 ] + hi[ 0 ] ) / 2, ( lo[ 1 ] + hi[ 1 ] ) / 2, lo[ 2 ] ); me.vertices.foreach_set( 'co', V.astype( np.float32 ).ravel() ); me.update()
	if 'cut' in opt: bm = bmesh.new(); bm.from_mesh( me ); z = opt[ 'cut' ] * V[ :, 2 ].max(); bmesh.ops.delete( bm, geom=[ v for v in bm.verts if v.co.z < z ], context='VERTS' ); [ setattr( v.co, 'z', v.co.z - z ) for v in bm.verts ]; bm.to_mesh( me ); bm.free()
	if len( me.polygons ) > faces * 1.1: d = o.modifiers.new( 'd', 'DECIMATE' ); d.ratio = faces / len( me.polygons ); bpy.ops.object.modifier_apply( modifier='d' ); me = o.data
	me.polygons.foreach_set( 'use_smooth', [ True ] * len( me.polygons ) )
	for m in [ m for m in me.materials if m and m.node_tree ]:
		nt = m.node_tree
		if not any( n.type == 'BSDF_PRINCIPLED' for n in nt.nodes ):  # unlit scan: it would glow; give it a surface that takes light
			vc = next( ( n for n in nt.nodes if n.type in ( 'VERTEX_COLOR', 'TEX_IMAGE' ) ), None ); out = next( n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' ); q = nt.nodes.new( 'ShaderNodeBsdfPrincipled' ); nt.links.new( vc.outputs[ 0 ], q.inputs[ 0 ] ); nt.links.new( q.outputs[ 0 ], out.inputs[ 0 ] )
		for p in [ n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED' ]:
			if opt.get( 'gamma' ) and p.inputs[ 0 ].is_linked: g = nt.nodes.new( 'ShaderNodeGamma' ); g.inputs[ 1 ].default_value = 1.7; k = p.inputs[ 0 ].links[ 0 ].from_socket; nt.links.new( k, g.inputs[ 0 ] ); nt.links.new( g.outputs[ 0 ], p.inputs[ 0 ] )
			if name in ( 'gull2', 'owl' ) and p.inputs[ 0 ].is_linked: g = nt.nodes.new( 'ShaderNodeHueSaturation' ); g.inputs[ 'Saturation' ].default_value = .35 if name == 'gull2' else .9; g.inputs[ 'Value' ].default_value = .95 if name == 'gull2' else .6; k = p.inputs[ 0 ].links[ 0 ].from_socket; nt.links.new( k, g.inputs[ 'Color' ] ); nt.links.new( g.outputs[ 0 ], p.inputs[ 0 ] )
			if name == 'doe' and p.inputs[ 0 ].is_linked: g = nt.nodes.new( 'ShaderNodeHueSaturation' ); g.inputs[ 'Saturation' ].default_value = .5; g.inputs[ 'Hue' ].default_value = .53; g.inputs[ 'Value' ].default_value = .6; k = p.inputs[ 0 ].links[ 0 ].from_socket; nt.links.new( k, g.inputs[ 'Color' ] ); nt.links.new( g.outputs[ 0 ], p.inputs[ 0 ] )
			for sk, val in ( ( 'Metallic', 0 ), ( 'Roughness', .25 if name in ( 'trout', 'trout2', 'carp', 'frog' ) else .55 ) ):
				for l in list( p.inputs[ sk ].links ): nt.links.remove( l )
				p.inputs[ sk ].default_value = val
	if opt.get( 'fur' ):
		import wildlife as W; from kit import mat, nd
		n = len( me.vertices ); V = np.empty( n * 3, np.float32 ); me.vertices.foreach_get( 'co', V ); V = V.reshape( -1, 3 ).astype( float ); lv = np.empty( len( me.loops ), int ); me.loops.foreach_get( 'vertex_index', lv ); uv = np.empty( len( me.loops ) * 2, np.float32 ); me.uv_layers[ 0 ].data.foreach_get( 'uv', uv ); uv = uv.reshape( -1, 2 ) % 1; C = np.full( ( n, 3 ), .3 ); mi = np.repeat( [ p.material_index for p in me.polygons ], [ p.loop_total for p in me.polygons ] )
		for k, m in enumerate( me.materials ):
			if not ( m and m.node_tree ): continue
			P = [ q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED' ]; im = None
			if P and P[ 0 ].inputs[ 0 ].is_linked:
				q = P[ 0 ].inputs[ 0 ].links[ 0 ].from_node
				while q.type != 'TEX_IMAGE' and any( i.is_linked for i in q.inputs ): q = next( i for i in q.inputs if i.is_linked ).links[ 0 ].from_node
				im = q.image if q.type == 'TEX_IMAGE' else None
			if im: px = np.empty( len( im.pixels ), np.float32 ); im.pixels.foreach_get( px ); iw, ih = im.size; px = px.reshape( ih, iw, 4 )[ :, :, :3 ]; sel = mi == k; C[ lv[ sel ] ] = px[ np.minimum( ( uv[ sel, 1 ] * ih ).astype( int ), ih - 1 ), np.minimum( ( uv[ sel, 0 ] * iw ).astype( int ), iw - 1 ) ]
			print( name, 'material', k, m.name, 'image', im and im.name )
		C = np.where( C < .04045, C / 12.92, ( ( C + .055 ) / 1.055 ) ** 2.4 ); g_ = C.mean( 1, keepdims=True ); C = ( C * .1 + g_ * ( 1.30, .98, .66 ) * .9 ) * .72 if name == 'doe' else C * .62; H = V[ :, 2 ].max(); xm = V[ :, 0 ].max(); wolf = name == 'wolf'
		L = lambda R: ( .034 if wolf else .013 ) * np.clip( ( R[ :, 2 ] / H - .06 ) / .35, .22, 1 ) * np.where( R[ :, 0 ] > xm - ( .24 if wolf else .20 ), .25, 1 )
		h = W.fur( me, V, C, 260000 if wolf else 300000, L, flow=lambda R: np.c_[ -np.clip( R[ :, 2 ] / H * 2 - .5, .1, 1 ), np.zeros( len( R ) ), -np.clip( 1.15 - R[ :, 2 ] / H, .25, 1 ) ], rad=.00035 if wolf else .00028, lift=.28 if wolf else .16 ); hm, nt, ou = mat( 'fur_' + name ); hb = nd( nt, 'BsdfHairPrincipled' ); hb.parametrization = 'COLOR'; hb.inputs[ 'Roughness' ].default_value = .38; hb.inputs[ 'Radial Roughness' ].default_value = .5; nt.links.new( nd( nt, 'Attribute', attribute_name='coat' ).outputs[ 'Color' ], hb.inputs[ 'Color' ] ); nt.links.new( hb.outputs[ 0 ], ou.inputs[ 0 ] ); h.materials.append( hm ); s.collection.objects.link( bpy.data.objects.new( name + '_fur', h ) )
	o.name = name; bpy.data.orphans_purge(); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile( filepath=f'{ ROOT }/build/animals/{ name }.blend', compress=False ); print( 'READY', name, [ round( x, 3 ) for x in o.dimensions ], len( me.polygons ) )
