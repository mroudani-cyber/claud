class_name Reef extends Node3D
# What grows under water, in the sea, the river, the lake and under the quays of the City. Cells of plants are planted round the eye as it moves, each kind with its own reach.
const KINDS := [ # near shapes, far shape, cell, step, full shape to, seen to, throws a shadow
	[ [ "eel_0", "eel_1" ], "eel_far", 10., .34, 13., 60., false ], [ [ "kelp_0", "kelp_1" ], "kelp_far", 16., .95, 26., 90., true ], [ [ "tall_0" ], "tall_far", 24., 2.3, 26., 130., true ], [ [ "wrack_0" ], "wrack_far", 10., .42, 13., 45., false ], [ [ "red_0" ], "red_far", 10., .50, 11., 34., false ],
	[ [ "ulva_0" ], "ulva_far", 10., .62, 11., 34., false ], [ [ "foil_0" ], "foil_far", 12., .55, 15., 55., false ], [ [ "pond_0" ], "pond_far", 12., .75, 15., 65., false ], [ [ "eel_1", "eel_0" ], "eel_far", 10., .32, 13., 50., false ] ]
var shapes := {}; var live: Array = []; var mats: Array = []; var near := 1.; var far := 1.; var shade := false; var todo: Array = []; var eye := Vector3( 1e9, 0, 0 ); var planted := 0
func _init() -> void: shapes = Scatter.glb( "res://models/weed.glb" )
func quality( q: Dictionary ) -> void:
	near = [ .55, .8, 1., 1.5 ][ q.tier ]; far = [ .5, .75, 1., 1.35 ][ q.tier ]; shade = q.tier > 1; for c in get_children(): c.queue_free()
	live.clear(); mats.clear(); todo.clear(); eye = Vector3( 1e9, 0, 0 )
	for i in KINDS.size():
		live.append( {} ); var P := []
		for a in 2: var m := ShaderMaterial.new(); m.shader = load( "res://shaders/weed.gdshader" ); m.set_shader_parameter( "tc", load( "res://tex/weed_c.png" ) ); m.set_shader_parameter( "tn", load( "res://tex/weed_n.png" ) ); m.set_shader_parameter( "kind", i ); m.set_shader_parameter( "reach", Vector2( KINDS[ i ][ 4 ] * near, KINDS[ i ][ 5 ] * far ) ); m.set_shader_parameter( "afar", a == 1 ); P.append( m )
		mats.append( P )
func follow( e: Vector3, now := false ) -> void:
	if live.is_empty(): return
	if e.distance_to( eye ) > 2.5 or now:
		eye = e; todo.clear()
		for i in KINDS.size():
			var K: Array = KINDS[ i ]; var s: float = K[ 2 ]; var r: float = K[ 5 ] * far; var have: Dictionary = live[ i ]; var c := Vector2i( floori( e.x / s ), floori( e.z / s ) ); var R := ceili( r / s ); var up := maxf( e.y - 2., 0. ); if up > r: R = -1
			for k: Vector2i in have.keys():
				if _off( k, s, e ) > r + s:
					for n in have[ k ]: n.queue_free()
					have.erase( k )
			for j in range( -R, R + 1 ): for q in range( -R, R + 1 ):
				var k := c + Vector2i( q, j )
				if have.has( k ): _show( have[ k ], _off( k, s, e ), K ); continue
				var d := _off( k, s, e ); if d < r: todo.append( [ d / r, i, k ] )
		todo.sort_custom( func( a: Array, b: Array ) -> bool: return a[ 0 ] < b[ 0 ] )
	var t0 := Time.get_ticks_usec()
	while todo.size() > 0 and ( now or Time.get_ticks_usec() - t0 < 900 ): var a: Array = todo.pop_front(); _plant( a[ 1 ], a[ 2 ] )
func _off( k: Vector2i, s: float, e: Vector3 ) -> float: return Vector2( maxf( absf( e.x - ( k.x + .5 ) * s ) - s * .5, 0. ), maxf( absf( e.z - ( k.y + .5 ) * s ) - s * .5, 0. ) ).length()
func _show( L: Array, d: float, K: Array ) -> void: if L.size() > 0: L[ 0 ].visible = d < K[ 4 ] * near * 1.25; L[ 1 ].visible = d + K[ 2 ] * 1.42 > K[ 4 ] * near * .75
func _plant( i: int, k: Vector2i ) -> void:
	var K: Array = KINDS[ i ]; var s: float = K[ 2 ]; var B: PackedFloat32Array = Land.core.weed_cell( i, k.x * s, k.y * s, s, K[ 3 ] ); var L := []; var n := B.size() / 16; planted += n
	if n > 0:
		var lo := 1e9; var hi := -1e9; for q in n: lo = minf( lo, B[ q * 16 + 7 ] ); hi = maxf( hi, B[ q * 16 + 12 ] )
		for a in 2:
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = shapes[ K[ 1 ] if a else K[ 0 ][ posmod( k.x + k.y, K[ 0 ].size() ) ] ]; mm.instance_count = n; mm.buffer = B; var m := MultiMeshInstance3D.new(); m.multimesh = mm; m.material_override = mats[ i ][ a ]; m.layers = Mirror.HIDE; m.custom_aabb = AABB( Vector3( k.x * s - 1.5, lo - .3, k.y * s - 1.5 ), Vector3( s + 3., hi - lo + 1., s + 3. ) )
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shade and K[ 6 ] and a == 0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child( m ); L.append( m )
		_show( L, _off( k, s, eye ), K )
	live[ i ][ k ] = L
