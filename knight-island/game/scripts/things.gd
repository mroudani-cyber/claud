class_name Things extends Node3D
# Cars, checkpoints, lamps, fire escapes, rubbish: all the hard things of the city (pipeline/city_place.py). Three weights each by distance, solid round the hero, and what a man can move is a real body while he is near.
const DIR := "res://city/"; const LOOSE_NEAR := 5.; const LOOSE_FAR := 26.; const MOST := 40
var info: Array = []; var sets: Array = []; var reach := PackedFloat32Array(); var was := Vector3( 9e9, 0, 0 ); var mats: Array[ ShaderMaterial ] = []; var hard := {}; var bodies := {}; var shapes := {}; var low: Array = []; var tick := 0.; var ready_ := false; var walls := {}; var cards := MultiMeshInstance3D.new(); var flat := PackedByteArray()
static func edge( set_: String, tier: int ) -> int: return [ 512, 1024, 2048, 2048 ][ tier ] if set_ == "cars" else [ 256, 512, 1024, 1024 ][ tier ]
func build( q: Dictionary, say := Callable() ) -> void:
	if not FileAccess.file_exists( DIR + "things.json" ): return
	var j: Dictionary = JSON.parse_string( FileAccess.get_file_as_string( DIR + "things.json" ) ); info = j.models; var b := FileAccess.get_file_as_bytes( DIR + "things.bin" ).decompress( int( j.size ), FileAccess.COMPRESSION_DEFLATE ); var dims := PackedFloat32Array(); var A := {}
	for s: String in [ "cars", "props" ]: A[ s ] = await Scans.stack( DIR + s + "/", edge( s, q.tier ), func( f: float ) -> void: if say.is_valid(): await say.call( ( f * .6 ) if s == "cars" else .6 + f * .4 ) )
	for k in info.size():
		var t: Dictionary = info[ k ]; var m := ShaderMaterial.new(); m.shader = load( "res://shaders/thing.gdshader" ); m.set_shader_parameter( "tc", A[ t.set ][ 0 ] ); m.set_shader_parameter( "tn", A[ t.set ][ 1 ] ); m.set_shader_parameter( "layer", float( t.layer ) ); m.set_shader_parameter( "car", 1. if t.solid == "car" or t.name == "heli" else 0. ); m.set_shader_parameter( "soft", 1. if t.mat in [ "Cloth", "Wood" ] else 0. )
		mats.append( m ); dims.append( t.mesh[ 0 ][ 4 ][ 0 ] / 2. ); dims.append( t.mesh[ 0 ][ 4 ][ 2 ] / 2. ); m.set_shader_parameter( "tarp", 1. if t.name == "covered" else 0. ); m.set_shader_parameter( "tall", float( t.mesh[ 0 ][ 4 ][ 1 ] ) )
		for l in 3:
			var w: Array = t.mesh[ l ]; var g: Array = Land.core.mesh_open( b, int( w[ 0 ] ), int( w[ 1 ] ), int( w[ 2 ] ), Vector3( w[ 3 ][ 0 ], w[ 3 ][ 1 ], w[ 3 ][ 2 ] ), Vector3( w[ 4 ][ 0 ], w[ 4 ][ 1 ], w[ 4 ][ 2 ] ) ); var S := []; S.resize( Mesh.ARRAY_MAX ); S[ Mesh.ARRAY_VERTEX ] = g[ 0 ]; S[ Mesh.ARRAY_NORMAL ] = g[ 1 ]; S[ Mesh.ARRAY_TEX_UV ] = g[ 2 ]; S[ Mesh.ARRAY_INDEX ] = g[ 3 ]
			var a := ArrayMesh.new(); a.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, S ); a.surface_set_material( 0, m ); if l == 2: low.append( a )
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = a; var o := MultiMeshInstance3D.new(); o.multimesh = mm; o.custom_aabb = AABB( Vector3( -4000, -80, -4000 ), Vector3( 8000, 800, 8000 ) ); o.visible = false; add_child( o ); sets.append( o )
	var rows := FileAccess.get_file_as_bytes( DIR + "things.f32" ).to_float32_array(); Land.core.things_set( rows, dims ); ready_ = true
	var quad := PlaneMesh.new(); quad.size = Vector2( 2, 2 ); var cm := ShaderMaterial.new(); cm.shader = load( "res://shaders/card.gdshader" ); cm.render_priority = -4; quad.material = cm; var mc := MultiMesh.new(); mc.transform_format = MultiMesh.TRANSFORM_3D; mc.use_custom_data = true; mc.mesh = quad; cards.multimesh = mc; cards.custom_aabb = AABB( Vector3( -4000, -80, -4000 ), Vector3( 8000, 800, 8000 ) ); cards.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child( cards )
	for t: Dictionary in info: flat.append( 1 if t.solid in [ "car", "mesh", "box" ] and t.mesh[ 0 ][ 4 ][ 0 ] * t.mesh[ 0 ][ 4 ][ 2 ] > .5 and t.mesh[ 0 ][ 4 ][ 0 ] > .3 and ( t.solid == "car" or t.mesh[ 0 ][ 4 ][ 1 ] < 1.7 ) else 0 )
	quality( q )
func quality( q: Dictionary ) -> void:
	if info.is_empty(): return
	reach.resize( info.size() * 3 ); var f: float = [ .40, .62, 1., 1.5 ][ q.tier ]
	for k in info.size(): for l in 3: reach[ k * 3 + l ] = info[ k ].reach[ l ] * f
	for k in sets.size(): sets[ k ].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if k % 3 < ( 2 if q.tier > 1 else 1 ) else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for m in mats: m.set_shader_parameter( "full", 1. if q.tier > 0 else 0. )
	was = Vector3( 9e9, 0, 0 )
func show_( eye: Vector3 ) -> void:
	was = eye; var cd: PackedFloat32Array = Land.core.things_cards( eye, 140., flat ); cards.multimesh.instance_count = cd.size() / 16; if cd.size(): cards.multimesh.buffer = cd
	var L: Array = Land.core.things_near( eye, reach )
	for k in L.size(): var b: PackedFloat32Array = L[ k ]; var o: MultiMeshInstance3D = sets[ k ]; o.visible = b.size() > 0; if b.size(): o.multimesh.instance_count = b.size() / 16; o.multimesh.buffer = b
func follow( eye: Vector3, hero: Vector3, dt: float ) -> void:
	if not ready_: return
	if eye.z > Town.Z + 900.: return
	if eye.distance_to( was ) > 4.: show_( eye )
	tick -= dt; if tick > 0.: return
	tick = .15; solids( hero ); loose( hero )
# ---- what stops a man, a bullet, a thrown thing
func shape( k: int ) -> Shape3D:
	if not shapes.has( k ): shapes[ k ] = low[ k ].create_trimesh_shape() if info[ k ].solid in [ "mesh", "car" ] else low[ k ].create_convex_shape( true, true ); if shapes[ k ] is ConcavePolygonShape3D: shapes[ k ].backface_collision = true
	return shapes[ k ]
func solids( p: Vector3, r := 34. ) -> void:
	var want := {}; if p.z < Town.Z + 40.: for i: int in Land.core.things_round( p, r ): want[ i ] = true
	for i: int in hard.keys(): if not want.has( i ): hard[ i ].queue_free(); hard.erase( i )
	for i: int in want:
		if hard.has( i ) or bodies.has( i ): continue
		var k: int = Land.core.things_kind( i ); if info[ k ].loose and p.distance_to( Land.core.things_at( i ).origin ) < LOOSE_NEAR + 2.: continue
		var x: Transform3D = Land.core.things_at( i ); var s := x.basis.y.length(); var b := StaticBody3D.new(); b.collision_layer = 1; var c := CollisionShape3D.new(); c.shape = shape( k )
		if absf( s - 1. ) > .01: c.shape = scaled( k, s )
		b.add_child( c ); b.set_meta( "mat", info[ k ].mat ); b.set_meta( "thing", i ); add_child( b ); b.global_transform = Transform3D( x.basis.orthonormalized(), x.origin ); hard[ i ] = b
func scaled( k: int, s: float ) -> Shape3D:
	var o := shape( k )
	if o is ConvexPolygonShape3D:
		var h := ConvexPolygonShape3D.new(); var v: PackedVector3Array = o.points; for a in v.size(): v[ a ] *= s
		h.points = v; return h
	var f := ConcavePolygonShape3D.new(); var w: PackedVector3Array = o.get_faces(); for a in w.size(): w[ a ] *= s
	f.set_faces( w ); f.backface_collision = true; return f
func hurt( i: int, p: Vector3 ) -> void:  # a shot or a blow: the panes of a car go
	if info[ Land.core.things_kind( i ) ].set == "cars" and Land.core.things_tell( i, 1 ) < .5: Land.core.things_mark( i, 1, 1. ); was = Vector3( 9e9, 0, 0 )
# ---- what can be pushed, kicked, shot over
func loose( p: Vector3 ) -> void:
	for i: int in bodies.keys():
		var b: RigidBody3D = bodies[ i ]; if not is_instance_valid( b ) or b.is_queued_for_deletion(): bodies.erase( i ); continue
		if b.global_position.distance_to( p ) > LOOSE_FAR and ( b.sleeping or b.global_position.distance_to( p ) > LOOSE_FAR * 2. ): lay( i, b )
	if p.z > Town.Z + 40.: return
	for i: int in Land.core.things_round( p, LOOSE_NEAR ): if info[ Land.core.things_kind( i ) ].loose and bodies.size() < MOST: wake( i )
func wake( i: int ) -> RigidBody3D:
	var k: int = Land.core.things_kind( i ); var t: Dictionary = info[ k ]; var x: Transform3D = Land.core.things_at( i ); var s := x.basis.y.length(); if hard.has( i ): hard[ i ].queue_free(); hard.erase( i )
	var m: ArrayMesh = ( sets[ k * 3 ] as MultiMeshInstance3D ).multimesh.mesh; var b: RigidBody3D = Game.me.nature._body( [ m ], t.mat, float( t.kg ) * s * s * s, Transform3D( x.basis.orthonormalized(), x.origin ), s, m.get_aabb(), t.name, low[ k ] ); b.set_meta( "thing", i ); b.sleeping = true
	var v := Color( Land.core.things_tell( i, 0 ), Land.core.things_tell( i, 1 ), Land.core.things_tell( i, 2 ), Land.core.things_tell( i, 3 ) ); for c: Node in b.get_children(): if c is MeshInstance3D: c.set_instance_shader_parameter( "own", v ); c.set_meta( "s", s )
	bodies[ i ] = b; Land.core.things_hide( i, true ); was = Vector3( 9e9, 0, 0 ); return b
func lay( i: int, b: RigidBody3D ) -> void:  # back among the scenery, where it came to rest
	var c: MeshInstance3D; for n: Node in b.get_children(): if n is MeshInstance3D: c = n
	Land.core.things_put( i, c.global_transform ); Land.core.things_hide( i, false ); bodies.erase( i ); Game.me.nature.forget( b ); was = Vector3( 9e9, 0, 0 )
