# Poly Haven scans -> game meshes: lighter, with wind weights and crown shade in the vertex colours.
#   blender -b -P export_plants.py -- group     (trees | plants | rocks | props)
# colour: R how far the wind bends it, G how loosely it hangs, B its own phase, A light that reaches it
import bpy, bmesh, sys, os, json, math, numpy as np
from mathutils import Vector
H = os.path.abspath( os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../..' ) ); M = H + '/island/raw/models/'; OUT = H + '/knight-island/game/models'; MAN = H + '/knight-island/pipeline/build/'
os.makedirs( OUT, exist_ok=True ); os.makedirs( MAN, exist_ok=True ); group = sys.argv[ sys.argv.index( '--' ) + 1 ]; only = sys.argv[ sys.argv.index( '--' ) + 2: ]; mats = {}; rng = np.random.default_rng( 3 ); report = []
def load( model, names ):
	with bpy.data.libraries.load( M + f'{ model }/{ model }.blend' ) as ( a, b ): b.objects = [ n for n in a.objects if n in names or names == '*' ]
	r = []
	for o in b.objects:
		if o is None or o.type != 'MESH': continue
		bpy.context.scene.collection.objects.link( o ); o.parent = None; o.location = ( 0, 0, 0 ) if names != '*' else o.location; r.append( o )
	return r
def uv_fix( me ):  # some scans keep their UVs as a plain attribute
	if me.uv_layers: return
	c = [ a for a in me.attributes if a.domain == 'CORNER' and a.data_type in ( 'FLOAT2', 'FLOAT_VECTOR' ) and not a.name.startswith( '.' ) and 'normal' not in a.name ]
	if not c: return
	a = next( ( x for x in c if 'uv' in x.name.lower() ), c[ 0 ] ); k = 2 if a.data_type == 'FLOAT2' else 3; v = np.empty( len( a.data ) * k, np.float32 ); a.data.foreach_get( 'vector', v ); v = v.reshape( -1, k )[ :, :2 ].copy(); l = me.uv_layers.new( name='uv0' ); l.data.foreach_set( 'uv', v.ravel() )
def tris( me ): return sum( len( p.vertices ) - 2 for p in me.polygons )
def note_mat( m ):  # which pictures a material uses
	if not m or m.name in mats: return
	r = {}
	for x in ( m.node_tree.nodes if m.node_tree else [] ):
		if x.type == 'TEX_IMAGE' and x.image:
			p = bpy.path.abspath( x.image.filepath, library=x.image.library ); f = os.path.basename( p ).lower()
			for k, t in ( ( 'diff', '_diff' ), ( 'diff', '_color' ), ( 'diff', '_col_' ), ( 'alpha', '_alpha' ), ( 'nor', '_nor' ), ( 'rough', '_rough' ), ( 'metal', '_metal' ), ( 'rough', '_arm' ), ( 'mask', '_mask' ), ( 'disp', '_disp' ) ):
				if t in f and ( k not in r or m.name.split( '.' )[ 0 ] in f ): r[ k ] = p
	mats[ m.name ] = r
def dec( o, target ):
	n = tris( o.data )
	if n <= target: return
	bpy.context.view_layer.objects.active = o; d = o.modifiers.new( 'd', 'DECIMATE' ); d.ratio = target / n; d.use_collapse_triangulate = True; me = bpy.data.meshes.new_from_object( o.evaluated_get( bpy.context.evaluated_depsgraph_get() ) ); o.modifiers.clear(); o.data = me
def bake( o ): me = bpy.data.meshes.new_from_object( o.evaluated_get( bpy.context.evaluated_depsgraph_get() ) ); o.modifiers.clear(); o.data = me; return o
def split_mats( o ):  # one object per material
	r = []
	for i, m in enumerate( o.data.materials ):
		me = o.data.copy(); bm = bmesh.new(); bm.from_mesh( me ); bmesh.ops.delete( bm, geom=[ f for f in bm.faces if f.material_index != i ], context='FACES' ); bm.to_mesh( me ); bm.free()
		if not me.polygons: continue
		me.materials.clear(); me.materials.append( m ); me.polygons.foreach_set( 'material_index', np.zeros( len( me.polygons ), np.int32 ) ); q = bpy.data.objects.new( m.name if m else 'x', me ); bpy.context.scene.collection.objects.link( q ); r.append( q )
	bpy.data.objects.remove( o ); return r
def comps( me ):  # connected pieces (cards, twigs) by vertex
	n = len( me.vertices ); e = np.empty( len( me.edges ) * 2, np.int32 ); me.edges.foreach_get( 'vertices', e ); e = e.reshape( -1, 2 ); lab = np.arange( n )
	while True:
		m = np.minimum( lab[ e[ :, 0 ] ], lab[ e[ :, 1 ] ] ); new = lab.copy(); np.minimum.at( new, e[ :, 0 ], m ); np.minimum.at( new, e[ :, 1 ], m ); new = new[ new ]
		if ( new == lab ).all(): break
		lab = new
	return np.unique( lab, return_inverse=True )[ 1 ]
def thin( o, keep, grow ):  # keep a share of the loose pieces and make those larger
	me = o.data; c = comps( me ); n = c.max() + 1; ok = rng.random( n ) < keep; V = np.empty( len( me.vertices ) * 3, np.float32 ); me.vertices.foreach_get( 'co', V ); V = V.reshape( -1, 3 ); cnt = np.bincount( c ); C = np.stack( [ np.bincount( c, V[ :, k ] ) / cnt for k in range( 3 ) ], 1 )
	V = C[ c ] + ( V - C[ c ] ) * grow; me.vertices.foreach_set( 'co', V.ravel() ); bm = bmesh.new(); bm.from_mesh( me ); bm.verts.ensure_lookup_table(); bmesh.ops.delete( bm, geom=[ bm.verts[ i ] for i in np.nonzero( ~ ok[ c ] )[ 0 ] ], context='VERTS' ); bm.to_mesh( me ); bm.free()
def join( objs, name ):
	bpy.ops.object.select_all( action='DESELECT' ); [ o.select_set( True ) for o in objs ]
	for o in objs: uv_fix( o.data ); [ o.data.uv_layers.remove( l ) for l in list( o.data.uv_layers )[ 1: ] ]; o.data.uv_layers and setattr( o.data.uv_layers[ 0 ], 'name', 'uv0' )
	bpy.context.view_layer.objects.active = objs[ 0 ]; len( objs ) > 1 and bpy.ops.object.join(); o = objs[ 0 ]; o.name = name; o.data.name = name; return o
def paint( o, tree=True, leaf_words=( 'leav', 'twig', 'needle' ) ):
	me = o.data; n = len( me.vertices ); V = np.empty( n * 3, np.float32 ); me.vertices.foreach_get( 'co', V ); V = V.reshape( -1, 3 ); z0, z1 = V[ :, 2 ].min(), V[ :, 2 ].max(); t = ( V[ :, 2 ] - z0 ) / max( z1 - z0, 1e-3 )
	mi = np.empty( len( me.polygons ), np.int32 ); me.polygons.foreach_get( 'material_index', mi ); leafm = np.array( [ any( w in ( m.name.lower() if m else '' ) for w in leaf_words ) for m in me.materials ] or [ False ] ); lv = np.zeros( n, bool )
	for p in me.polygons:
		if leafm[ min( p.material_index, len( leafm ) - 1 ) ]: lv[ list( p.vertices ) ] = True
	c = comps( me ); ph = rng.random( c.max() + 1 )[ c ]; r = np.hypot( V[ :, 0 ], V[ :, 1 ] ); R = max( np.percentile( r, 98 ), .05 )
	if tree and lv.any():
		L = V[ lv ]; mid = L.mean( 0 ); ext = np.maximum( np.percentile( np.abs( L - mid ), 97, axis=0 ), .1 ); nb = 14; band = np.clip( ( t * nb ).astype( int ), 0, nb - 1 ); rb = np.array( [ np.percentile( r[ lv & ( band == b ) ], 92 ) if ( lv & ( band == b ) ).sum() > 20 else R * .3 for b in range( nb ) ] ); rb = np.convolve( np.pad( rb, 1, mode='edge' ), [ .25, .5, .25 ], 'valid' )
		depth = np.clip( r / np.maximum( rb[ band ], .2 ), 0, 1 ); ao = np.clip( .30 + .55 * depth ** 1.4 + .25 * np.clip( ( V[ :, 2 ] - mid[ 2 ] ) / ext[ 2 ], -1, 1 ), .18, 1 ); ao = np.where( lv, ao, np.where( t > .35, .45 + .4 * depth, .95 ) )
	else: ao = np.clip( .35 + .75 * t, 0, 1 )
	flex = np.where( lv, .35 + .65 * np.clip( r / R, 0, 1 ), np.clip( r / R, 0, 1 ) * .5 ) if tree else t
	col = np.stack( [ t ** 1.6, flex, ph, ao ], 1 ).astype( np.float32 ); a = me.color_attributes.new( 'Col', 'FLOAT_COLOR', 'POINT' ); a.data.foreach_set( 'color', col.ravel() ); me.color_attributes.active_color = a
	if tree and lv.any():  # rounder light on the crown
		N = np.empty( len( me.corner_normals ) * 3, np.float32 ); me.corner_normals.foreach_get( 'vector', N ); N = N.reshape( -1, 3 ); vi = np.empty( len( me.loops ), np.int32 ); me.loops.foreach_get( 'vertex_index', vi )
		out = V - ( mid - ( 0, 0, ext[ 2 ] * .4 ) ); out /= np.maximum( np.linalg.norm( out, axis=1, keepdims=True ), 1e-4 ); flip = np.sign( ( N * out[ vi ] ).sum( 1, keepdims=True ) ); flip[ flip == 0 ] = 1; Q = np.where( lv[ vi ][ :, None ], N * flip * .35 + out[ vi ] * .65, N ); Q /= np.maximum( np.linalg.norm( Q, axis=1, keepdims=True ), 1e-4 ); me.normals_split_custom_set( Q.tolist() )
def save( objs, f ):
	bpy.ops.object.select_all( action='DESELECT' )
	for o in objs: o.select_set( True ); [ note_mat( m ) for m in o.data.materials ]; report.append( ( o.name, tris( o.data ), [ round( x, 2 ) for x in o.dimensions ] ) )
	bpy.ops.export_scene.gltf( filepath=f'{ OUT }/{ f }.glb', use_selection=True, export_materials='EXPORT', export_image_format='NONE', export_vertex_color='ACTIVE', export_yup=True, export_animations=False, export_tangents=False )
def fresh(): [ bpy.data.objects.remove( o ) for o in list( bpy.data.objects ) ]
bpy.ops.wm.read_factory_settings( use_empty=True )
if group == 'trees':
	def firs( tag, model, src, lim ):
		o = load( model, [ src ] )[ 0 ]; o.data.transform( o.matrix_world ); uv_fix( o.data ); P = split_mats( o ); full = []
		for lod in ( 0, 1 ):
			Q = []
			for p in P:
				q = p.copy(); q.data = p.data.copy(); bpy.context.scene.collection.objects.link( q ); nm = p.data.materials[ 0 ].name
				if 'twig' in nm:
					n = tris( q.data ); want = lim[ lod ]; k = min( 1, want / n ); thin( q, k, min( 1 / math.sqrt( k ), 1.9 ) if k < 1 else 1 )
				elif 'trunk' in nm: dec( q, ( 2600, 420 )[ lod ] )
				elif 'dead' in nm: thin( q, ( .6, .0001 )[ lod ], 1 ); dec( q, ( 900, 100 )[ lod ] )
				else: dec( q, ( 3600, 500 )[ lod ] )
				if q.data.polygons: Q.append( q )
			j = join( Q, f'{ tag }_L{ lod }' ); paint( j ); full.append( j )
		save( full, tag ); fresh()
	T = [ ( 'fir_a', 'fir_tree_01', 'fir_tree_01_a_LOD2', ( 15000, 4200 ) ), ( 'fir_b', 'fir_tree_01', 'fir_tree_01_b_LOD2', ( 12000, 3400 ) ), ( 'fir_c', 'fir_tree_01', 'fir_tree_01_c_LOD2', ( 5000, 2400 ) ), ( 'sap_a', 'fir_sapling_medium', 'fir_sapling_medium_a_LOD2', ( 4400, 1500 ) ), ( 'sap_b', 'fir_sapling_medium', 'fir_sapling_medium_b_LOD2', ( 3200, 1200 ) ), ( 'sap_c', 'fir_sapling_medium', 'fir_sapling_medium_c_LOD2', ( 2800, 1000 ) ) ]
	for t in T: ( not only or t[ 0 ] in only ) and firs( *t )
	def broad( tag, model, src, leaf_keep, grow, br, tr ):
		o = load( model, [ src ] )[ 0 ]; o.data.transform( o.matrix_world ); uv_fix( o.data ); P = split_mats( o ); full = []
		for lod in ( 0, 1 ):
			Q = []
			for p in P:
				q = p.copy(); q.data = p.data.copy(); bpy.context.scene.collection.objects.link( q ); nm = p.data.materials[ 0 ].name
				if 'leav' in nm: thin( q, leaf_keep[ lod ], grow[ lod ] )
				elif 'branch' in nm: thin( q, ( br[ 0 ], .00001 )[ lod ], 1.25 ); dec( q, br[ 1 ] )
				else: dec( q, tr[ lod ] )
				if q.data.polygons: Q.append( q )
			j = join( Q, f'{ tag }_L{ lod }' ); paint( j ); full.append( j )
		save( full, tag ); fresh()
	if not only or 'broad' in only: broad( 'broad', 'jacaranda_tree', 'jacaranda_tree_LOD1', ( .016, .004 ), ( 2.1, 3.4 ), ( .03, 5000 ), ( 3800, 600 ) )
	if not only or 'small' in only: broad( 'small', 'tree_small_02', 'tree_small_02_LOD1', ( .045, .011 ), ( 2.3, 3.9 ), ( .06, 2600 ), ( 2400, 420 ) )
if group == 'plants':
	S = { 'shrub': ( 'shrub_02', [ f'shrub_02_{ c }_LOD2' for c in 'abcd' ] ), 'fern': ( 'fern_02', [ f'fern_02_{ c }' for c in 'abcd' ] ), 'dandelion': ( 'dandelion_01', [ f'dandelion_01_{ c }_LOD2' for c in 'abcd' ] ), 'celandine': ( 'celandine_01', [ f'celandine_01_geonodes_{ c }_LOD1' for c in 'abcd' ] ),
		'periwinkle': ( 'periwinkle_plant', [ f'periwinkle_plant_0{ c }_LOD3' for c in ( 1, 2, 3 ) ] ), 'ursinia': ( 'flower_ursinia', [ f'flower_ursinia_{ c }_LOD2' for c in 'abc' ] ), 'gazania': ( 'flower_gazania', [ f'flower_gazania_{ c }_LOD1' for c in 'efgh' ] ), 'tuft': ( 'grass_medium_01', [ f'grass_medium_01_{ c }_LOD1' for c in ( 'tall_a', 'tall_b', 'tall_c', 'mid_a', 'mid_b', 'mid_c' ) ] ), 'tuft2': ( 'grass_medium_02', [ f'grass_medium_02_{ c }' for c in 'abcde' ] ),
		'nettle': ( 'nettle_plant', [ f'nettle_plant_tall_{ c }_LOD3' for c in 'ab' ] ), 'weed': ( 'weed_plant_02', [ f'weed_plant_02_{ c }_LOD2' for c in 'abc' ] ), 'rooibos': ( 'wild_rooibos_bush', [ f'wild_rooibos_bush_{ c }_LOD3' for c in 'abcd' ] ), 'searsia': ( 'searsia_lucida', [ f'searsia_lucida_{ c }_LOD2' for c in 'ef' ] ) }
	for tag, ( model, names ) in S.items():
		if only and tag not in only: continue
		L = load( model, names ); R = []
		for i, o in enumerate( sorted( L, key=lambda o: o.name ) ):
			bake( o ); o.data.transform( o.matrix_world ); o.matrix_world.identity(); uv_fix( o.data )
			if tag == 'searsia': P = split_mats( o ); [ dec( p, 1500 ) for p in P if 'leav' not in p.data.materials[ 0 ].name ]; o = join( P, 'x' )
			V = np.array( [ v.co for v in o.data.vertices ] ); o.data.transform( __import__( 'mathutils' ).Matrix.Translation( ( -V[ :, 0 ].mean(), -V[ :, 1 ].mean(), -V[ :, 2 ].min() - .005 ) ) ); j = join( [ o ], f'{ tag }_{ i }' ); paint( j, False ); R.append( j )
		R and save( R, tag ); fresh()
if group == 'rocks':
	S = { 'mossrock': ( 'rock_moss_set_01', [ f'rock_moss_set_01_rock0{ k }' for k in range( 1, 7 ) ], 2400 ), 'stone': ( 'rock_moss_set_02', [ f'rock_moss_set_02_rock{ k }' for k in ( '07', '08', '09', 10, 11 ) ], 700 ), 'boulder': ( 'namaqualand_boulder_04', [ 'namaqualand_boulder_04_LOD3' ], 3200 ), 'boulder2': ( 'namaqualand_boulder_05', [ 'namaqualand_boulder_05_LOD2' ], 2400 ), 'coastrock': ( 'coast_rocks_05', [ 'coast_rocks_05_LOD3' ], 6000 ), 'sandrock': ( 'sand_rocks_small_01', [ 'sand_rocks_small_01_LOD3' ], 6000 ), 'cliff': ( 'coastal_cliff_02', [ 'coastal_cliff_02_LOD3' ], 14000 ), 'landrock': ( 'coast_land_rocks_04', [ 'coast_land_rocks_04_LOD3' ], 9000 ), 'stump': ( 'tree_stump_01', '*', 3500 ), 'stump2': ( 'tree_stump_02', '*', 3500 ), 'log': ( 'dead_tree_trunk_02', [ 'dead_tree_trunk_02_LOD3' ], 3500 ), 'driftwood': ( 'dead_tree_trunk', '*', 2500 ), 'roots': ( 'root_cluster_01', '*', 7000 ), 'bark': ( 'bark_debris_01', [ f'bark_debris_01_{ c }_LOD3' for c in 'abcd' ], 260 ), 'branch': ( 'dry_branches_medium_01', [ f'dry_branches_medium_01_{ c }' for c in 'abc' ], 420 ), 'shell': ( 'lambis_shell', '*', 1200 ) }
if group == 'props':
	S = { k: ( v, '*', n ) for k, v, n in ( ( 'chest', 'treasure_chest', 7000 ), ( 'barrel', 'wine_barrel_01', 4200 ), ( 'crate', 'wooden_crate_01', 3500 ), ( 'bucket', 'wooden_bucket_01', 2600 ), ( 'lantern', 'wooden_lantern_01', 3800 ), ( 'stool', 'wooden_stool_01', 2400 ), ( 'axe', 'wooden_axe', 3300 ), ( 'axe2', 'wooden_axe_02', 2200 ), ( 'firepit', 'stone_fire_pit', 3900 ), ( 'picnic', 'wooden_picnic_table', 4200 ), ( 'spade', 'rusted_spade_01', 2200 ), ( 'basket', 'wicker_basket_01', 4500 ), ( 'bust', 'marble_bust_01', 6000 ), ( 'horse', 'horse_statue_01', 6000 ), ( 'lionhead', 'lion_head', 6000 ), ( 'gnome', 'garden_gnome', 5000 ), ( 'plane', 'hand_plane_no4', 2500 ) ) }; S[ 'pier' ] = ( 'modular_wooden_pier', [ f'modular_wooden_pier_section_0{ k }' for k in ( 1, 2, 3 ) ], 5200 )
if group in ( 'rocks', 'props' ):
	for tag, ( model, names, lim ) in S.items():
		if only and tag not in only: continue
		L = load( model, names ); R = []
		if names == '*':
			L = [ o for o in L if 'LOD' not in o.name or 'LOD0' in o.name ]; bpy.context.view_layer.update()
			for o in L: mw = o.matrix_world.copy(); bake( o ); o.data.transform( mw ); o.matrix_world.identity()
			tot = sum( tris( o.data ) for o in L ); [ dec( o, max( 60, int( tris( o.data ) * min( 1, lim / tot ) ) ) ) for o in L ]; L = [ join( L, tag + '_0' ) ]
		for i, o in enumerate( sorted( L, key=lambda o: o.name ) ):
			if names != '*': bake( o ); o.data.transform( o.matrix_world ); o.matrix_world.identity(); dec( o, lim )
			V = np.array( [ v.co for v in o.data.vertices ] ); o.data.transform( __import__( 'mathutils' ).Matrix.Translation( ( -( V[ :, 0 ].min() + V[ :, 0 ].max() ) / 2, -( V[ :, 1 ].min() + V[ :, 1 ].max() ) / 2, -V[ :, 2 ].min() ) ) ); j = join( [ o ], f'{ tag }_{ i }' ); [ p.__setattr__( 'use_smooth', True ) for p in j.data.polygons ]; R.append( j )
		R and save( R, tag ); fresh()
json.dump( mats, open( f'{ MAN }/mats_{ group }{ "_" + only[ 0 ] if only else "" }.json', 'w' ), indent=1 )
for r in report: print( '##', *r )
