class_name Land extends Node3D
# The ground and the fresh and salt water. Everything that needs to know "how high is it here" asks this.
const N := 1017
const SIZE := 1270.0
const CELL := 1.25
static var h: PackedFloat32Array
static var w: PackedFloat32Array
static var mask: Image
static var shape: Image
static var info: Dictionary
static var core: IslandCore
static var wind_v := Vector2( 4, 0 )
var chunks: Array[ MeshInstance3D ] = []
var meshes: Array[ ArrayMesh ] = []
var ground_mat: ShaderMaterial
var fine_mat: ShaderMaterial
var fine_node: MeshInstance3D
var fine_r := 0.
var fine_snap := .32
var sea_mat: ShaderMaterial
var fresh_mat: ShaderMaterial
var sea_node: MeshInstance3D
var near_mat: ShaderMaterial
var near_node: MeshInstance3D
var grid_ := .16
var tick := 0.0

static func f32( p: String ) -> PackedFloat32Array: return FileAccess.get_file_as_bytes( p ).to_float32_array()
static func tex_of( im: Image ) -> ImageTexture: return ImageTexture.create_from_image( im )

static func height( x: float, z: float ) -> float:
	if z < Town.Z and Town.on: return core.town_height( x, z )
	var gx := clampf( ( x + SIZE * .5 ) / CELL, 0., N - 1.001 ); var gz := clampf( ( z + SIZE * .5 ) / CELL, 0., N - 1.001 ); var i := int( gx ); var j := int( gz ); var fx := gx - i; var fz := gz - j; var o := j * N + i
	var a := h[ o ]; var b := h[ o + 1 ]; var c := h[ o + N ]; var d := h[ o + N + 1 ]
	return a + ( b - a ) * fx + ( c - a ) * fz if fx + fz < 1. else d + ( c - d ) * ( 1. - fx ) + ( b - d ) * ( 1. - fz )
static func normal( x: float, z: float ) -> Vector3: return Vector3( height( x - .6, z ) - height( x + .6, z ), 1.2, height( x, z - .6 ) - height( x, z + .6 ) ).normalized()
static func fresh( x: float, z: float ) -> float:  # river or lake level, -999 where there is none
	if z < Town.Z: return -999.
	var i := clampi( roundi( ( x + SIZE * .5 ) / CELL ), 0, N - 1 ); var j := clampi( roundi( ( z + SIZE * .5 ) / CELL ), 0, N - 1 ); return w[ j * N + i ]
static func masks( x: float, z: float ) -> Color:  # forest, rock, sand, path
	if z < Town.Z: return Color( .2, 0, 0, 0 ) if Town.on and Town.surface( x, z ) == "leaves" else Color( 0, .6, 0, 0 )
	return mask.get_pixel( clampi( roundi( ( x + SIZE * .5 ) / CELL ), 0, N - 1 ), clampi( roundi( ( z + SIZE * .5 ) / CELL ), 0, N - 1 ) )
static var sea_state := { height = .3, period = 4., length = 24., white = .02 }
static func calm( x: float, z: float ) -> float: return core.water_calm( x, z )  # the same without the rings and wakes round whoever swims there
static func water_level( x: float, z: float ) -> float: return core.water_level( x, z )  # the surface the shader draws, felt by whatever floats
static func surface( x: float, z: float ) -> String:
	if z < Town.Z and Town.on: return Town.surface( x, z )
	var g := height( x, z ); var wl := fresh( x, z )
	if ( wl > -100. and wl - g > .06 ) or g < -.05: return "water"
	var m := masks( x, z )
	if m.g > .45: return "stone"
	if m.b > .4 or g < .6: return "sand"
	if m.a > .45: return "soil"
	return "leaves" if m.r > .5 else "grass"

func _init() -> void:
	h = f32( "res://land/height.f32" ); w = f32( "res://land/water.f32" ); mask = Image.load_from_file( "res://land/masks.png" ) if false else ( load( "res://land/masks.png" ) as Texture2D ).get_image(); shape = ( load( "res://land/shape.png" ) as Texture2D ).get_image()
	for im: Image in [ mask, shape ]: if im.is_compressed(): im.decompress()
	info = JSON.parse_string( FileAccess.get_file_as_string( "res://land/land.json" ) ); core = IslandCore.new()

static func _raw( f: String ) -> PackedByteArray:
	var i := ( load( f ) as Texture2D ).get_image()
	if i.is_compressed(): i.decompress()
	i.clear_mipmaps(); i.convert( Image.FORMAT_RGBA8 ); return i.get_data()
func build( q: Dictionary ) -> void:
	core.land_set( h, w, N, SIZE ); core.flow_set( FileAccess.get_file_as_bytes( "res://land/flow.f16" ) ); var ni := ( load( "res://fx/noise.png" ) as Texture2D ).get_image(); if ni.is_compressed(): ni.decompress()
	ni.clear_mipmaps(); ni.convert( Image.FORMAT_RGBA8 ); core.noise_set( ni.get_data() )
	Town.maps()
	var g := RenderingServer; var R := func( n: String, t: Texture2D ) -> void: g.global_shader_parameter_set( n, t )
	var hm := tex_of( Image.create_from_data( N, N, false, Image.FORMAT_RF, h.to_byte_array() ) ); var wm := tex_of( Image.create_from_data( N, N, false, Image.FORMAT_RF, w.to_byte_array() ) ); var fm := tex_of( Image.create_from_data( N, N, false, Image.FORMAT_RGBAH, FileAccess.get_file_as_bytes( "res://land/flow.f16" ) ) )
	for t: Array in [ [ "height_map", hm ], [ "water_map", wm ], [ "flow_map", fm ], [ "shape_map", load( "res://land/shape.png" ) ], [ "mask_map", load( "res://land/masks.png" ) ], [ "noise_map", load( "res://fx/noise.png" ) ], [ "shore_map", tex_of( core.shore_image() ) ], [ "grass_map", tex_of( core.veg_image( _raw( "res://land/masks.png" ), _raw( "res://land/shape.png" ) ) ) ] ]: R.call( t[ 0 ], t[ 1 ] ); keep.append( t[ 1 ] )
	ground_mat = ShaderMaterial.new(); ground_mat.shader = load( "res://shaders/land.gdshader" ); ground_mat.set_shader_parameter( "colors", load( "res://land/ground_color.webp" ) ); ground_mat.set_shader_parameter( "normals", load( "res://land/ground_normal.webp" ) )
	for q_: int in [ 64, 32, 16, 8, 4 ]: meshes.append( patch( q_ ) )
	for j in 16: for i in 16:
		var top := -999.; var low := 999.
		for a in 65: for b in 65:
			var v := h[ mini( j * 64 + a, N - 1 ) * N + mini( i * 64 + b, N - 1 ) ]; top = maxf( top, v ); low = minf( low, v )
		if top < -14.: continue
		var m := MeshInstance3D.new(); m.mesh = meshes[ 3 ]; m.material_override = ground_mat; m.position = Vector3( i * 80. - SIZE * .5, 0, j * 80. - SIZE * .5 ); m.custom_aabb = AABB( Vector3( 0, low - 4., 0 ), Vector3( 80, top - low + 8., 80 ) ); add_child( m ); chunks.append( m )
	var body := StaticBody3D.new(); body.collision_layer = 1; body.set_meta( "mat", "ground" ); var cs := CollisionShape3D.new(); var hs := HeightMapShape3D.new(); hs.map_width = N; hs.map_depth = N; hs.map_data = h; cs.shape = hs; cs.scale = Vector3( CELL, 1, CELL ); body.add_child( cs ); add_child( body )
	sea_mat = ShaderMaterial.new(); sea_mat.shader = load( "res://shaders/water.gdshader" ); sea_mat.set_shader_parameter( "foam_tex", load( "res://fx/foam.png" ) ); fresh_mat = sea_mat.duplicate(); fresh_mat.set_shader_parameter( "kind", 2 ); fresh_mat.set_shader_parameter( "churn", Vector4( 70., -107.5, 0., 13. ) ); near_mat = fresh_mat.duplicate(); near_mat.set_shader_parameter( "kind", 1 )
	sea_node = MeshInstance3D.new(); sea_node.material_override = sea_mat; sea_node.custom_aabb = AABB( Vector3( -60000, -40, -60000 ), Vector3( 120000, 80, 120000 ) ); sea_node.sorting_offset = -50.; sea_node.layers = Mirror.HIDE; add_child( sea_node )
	var f := MeshInstance3D.new(); f.mesh = fresh_mesh(); f.material_override = fresh_mat; f.extra_cull_margin = 4.; f.layers = Mirror.HIDE; add_child( f ); near_node = MeshInstance3D.new(); near_node.material_override = near_mat; near_node.custom_aabb = AABB( Vector3( -70, -200, -70 ), Vector3( 140, 600, 140 ) ); near_node.layers = Mirror.HIDE; add_child( near_node )
	fine_mat = ground_mat.duplicate(); fine_node = MeshInstance3D.new(); fine_node.material_override = fine_mat; fine_node.custom_aabb = AABB( Vector3( -16, -200, -16 ), Vector3( 32, 600, 32 ) ); add_child( fine_node )
	deep_node = MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2.ONE; deep_node.mesh = qm; deep_mat = ShaderMaterial.new(); deep_mat.shader = load( "res://shaders/depths.gdshader" ); deep_mat.render_priority = 100; deep_node.material_override = deep_mat; deep_node.custom_aabb = AABB( Vector3.ONE * -1e5, Vector3.ONE * 2e5 ); deep_node.layers = Mirror.HIDE; deep_node.visible = false; add_child( deep_node )
	apply( q )
var deep_node: MeshInstance3D; var deep_mat: ShaderMaterial
var keep: Array = []
func apply( q: Dictionary ) -> void:
	if deep_mat: deep_mat.set_shader_parameter( "marches", [ 0, 6, 10, 16 ][ q.tier ] )
	RenderingServer.global_shader_parameter_set( "carve", [ 0, 10, 18, 32 ][ q.tier ] )
	for m: ShaderMaterial in [ sea_mat, fresh_mat, near_mat ]: m.set_shader_parameter( "steps", [ 0, 8, 12, 20 ][ q.reflect ] ); m.set_shader_parameter( "taps", [ 1, 1, 2, 3 ][ q.reflect ] )
	var F: Array = [ [], [ .030, 40, 4 ], [ .022, 64, 4 ], [ .017, 80, 4 ] ][ q.tier ]; fine_node.visible = F.size() > 0; fine_r = 0.  # stones, roots and leaves near the hero are raised for real
	if F: fine_node.mesh = net( F[ 0 ], F[ 1 ], F[ 2 ], false ); fine_r = F[ 0 ] * F[ 1 ] * 8.; fine_snap = F[ 0 ] * 16.
	fine_mat.set_shader_parameter( "detail", 1. )
	ground_mat.set_shader_parameter( "detail", 1. if q.tier > 0 else 0. ); grid_ = [ .32, .20, .16, .12 ][ q.tier ]; var M: int = [ 32, 40, 48, 64 ][ q.tier ]; sea_node.mesh = net( grid_, M, 11, true ); near_node.mesh = net( grid_, M, 4, false ); half_ = grid_ * M * 8.
var half_ := 61.

func patch( n: int ) -> ArrayMesh:  # a square of ground; the shader lifts it; skirts hide the seams between levels
	var s := 80. / n; var V := PackedVector3Array(); var I := PackedInt32Array(); var k := n + 1
	for j in k: for i in k: V.append( Vector3( i * s, 0, j * s ) )
	for j in n: for i in n: var o := j * k + i; I.append_array( [ o, o + 1, o + k, o + 1, o + k + 1, o + k ] )
	for e in 4:
		var b := V.size()
		for i in k:
			var p: Vector3 = [ Vector3( i * s, 0, 0 ), Vector3( 80, 0, i * s ), Vector3( 80 - i * s, 0, 80 ), Vector3( 0, 0, 80 - i * s ) ][ e ]; V.append( p ); V.append( p - Vector3( 0, 1.2 + s * .8, 0 ) )
		for i in n: var o := b + i * 2; I.append_array( [ o, o + 1, o + 2, o + 2, o + 1, o + 3 ] )
	var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = V; A[ Mesh.ARRAY_INDEX ] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A ); return m

func net( s0: float, M: int, levels: int, skirt: bool ) -> ArrayMesh:  # squares round the eye, each ring twice as coarse as the one inside it; the seams share their corners
	var V := PackedVector3Array(); var U := PackedVector2Array(); var I := PackedInt32Array(); var k := 2 * M + 1
	for l in levels:
		var s := s0 * pow( 2., l ); var o := V.size(); var h := M / 2
		for j in k: for i in k:
			var x := i - M; var z := j - M; var gap := s
			if absi( x ) == M or absi( z ) == M:  # the rim speaks the language of the next ring
				gap = s * 2.; if absi( x ) == M and z & 1: z -= 1
				if absi( z ) == M and x & 1: x -= 1
			V.append( Vector3( x * s, 0, z * s ) ); U.append( Vector2( gap, 0 ) )
		for j in 2 * M: for i in 2 * M:
			if l > 0 and i >= M - h and i < M + h and j >= M - h and j < M + h: continue
			var a := o + j * k + i; if ( i + j ) & 1: I.append_array( [ a, a + 1, a + k, a + 1, a + k + 1, a + k ] )
			else: I.append_array( [ a, a + 1, a + k + 1, a, a + k + 1, a + k ] )
	if skirt:
		var r := s0 * pow( 2., levels - 1 ) * M; var o := V.size(); var gap := s0 * pow( 2., levels )
		for R: float in [ r, 58000. ]: for q in M * 4: var e := q / M; var f := ( q % M ) * 2. / M - 1.; V.append( [ Vector3( f, 0, -1 ), Vector3( 1, 0, f ), Vector3( -f, 0, 1 ), Vector3( -1, 0, -f ) ][ e ] * R ); U.append( Vector2( gap, 0 ) )
		for q in M * 4: var a := o + q; var b := o + ( q + 1 ) % ( M * 4 ); I.append_array( [ a, a + M * 4, b, b, a + M * 4, b + M * 4 ] )
	var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = V; A[ Mesh.ARRAY_TEX_UV ] = U; A[ Mesh.ARRAY_INDEX ] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A ); return m

func fresh_mesh() -> ArrayMesh:  # river and lake: twice as fine as the land, smooth across it
	var id := {}; var V := PackedVector3Array(); var C := PackedColorArray(); var I := PackedInt32Array(); var steep := FileAccess.get_file_as_bytes( "res://land/flow.f16" )
	var vert := func( i: int, j: int ) -> int:
		var k := j * N + i; if id.has( k ): return id[ k ]
		id[ k ] = V.size(); V.append( Vector3( i * CELL - SIZE * .5, w[ k ], j * CELL - SIZE * .5 ) ); C.append( Color( steep.decode_half( k * 8 + 4 ), 0, 0 ) ); return id[ k ]
	for j in N - 1: for i in N - 1:
		var k := j * N + i; if w[ k ] < -100. or w[ k + 1 ] < -100. or w[ k + N ] < -100. or w[ k + N + 1 ] < -100.: continue
		if w[ k ] < h[ k ] and w[ k + 1 ] < h[ k + 1 ] and w[ k + N ] < h[ k + N ] and w[ k + N + 1 ] < h[ k + N + 1 ]: continue
		var a: int = vert.call( i, j ); var b: int = vert.call( i + 1, j ); var c: int = vert.call( i, j + 1 ); var d: int = vert.call( i + 1, j + 1 ); I.append_array( [ a, b, c, b, d, c ] )
	var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = V; A[ Mesh.ARRAY_COLOR ] = C; A[ Mesh.ARRAY_INDEX ] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A, [], {}, Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS * 0 ); return m

var focus := Vector3( 1e9, 0, 0 )  # what the eye looks at: the hero
func follow( eye: Vector3, dt: float, reach: float ) -> void:
	var wl := water_level( eye.x, eye.z ); deep_node.visible = wl > -100. and eye.y < wl + .02; if deep_node.visible: deep_mat.set_shader_parameter( "level", wl ); deep_mat.set_shader_parameter( "fresh", 1. if fresh( eye.x, eye.z ) > -100. else 0. )
	var g2 := grid_ * 2.; sea_node.position = Vector3( snappedf( eye.x, g2 ), 0, snappedf( eye.z, g2 ) ); near_node.position = sea_node.position; tick -= dt
	for m: ShaderMaterial in [ fresh_mat, near_mat ]: m.set_shader_parameter( "net", Vector4( near_node.position.x, near_node.position.z, half_, 0 ) if near_node.visible else Vector4( 0, 0, -9, 0 ) )
	var mid := Vector2( snappedf( focus.x, fine_snap ), snappedf( focus.z, fine_snap ) ) if focus.distance_to( eye ) < 12. else Vector2( snappedf( eye.x, fine_snap ), snappedf( eye.z, fine_snap ) )
	fine_node.position = Vector3( mid.x, 0, mid.y ); fine_mat.set_shader_parameter( "fine", Vector4( mid.x, mid.y, fine_r, 1. ) ); ground_mat.set_shader_parameter( "fine", Vector4( mid.x, mid.y, fine_r if fine_node.visible else -9., 0. ) )
	if tick > 0.: return
	tick = .25; near_node.visible = core.fresh_near( eye.x, eye.z, half_ ) and eye.y < 260.
	for c in chunks:
		var d := Vector2( maxf( absf( eye.x - c.position.x - 40. ) - 40., 0. ), maxf( absf( eye.z - c.position.z - 40. ) - 40., 0. ) ).length(); d = maxf( d, eye.y - 120. ) / reach
		var l := 0 if d < 60. else 1 if d < 170. else 2 if d < 380. else 3; if c.mesh != meshes[ l ]: c.mesh = meshes[ l ]
