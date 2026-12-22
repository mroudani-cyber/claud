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
var sea_mat: ShaderMaterial
var fresh_mat: ShaderMaterial
var sea_node: MeshInstance3D
var tick := 0.0

static func f32( p: String ) -> PackedFloat32Array: return FileAccess.get_file_as_bytes( p ).to_float32_array()
static func tex_of( im: Image ) -> ImageTexture: return ImageTexture.create_from_image( im )

static func height( x: float, z: float ) -> float:
	var gx := clampf( ( x + SIZE * .5 ) / CELL, 0., N - 1.001 ); var gz := clampf( ( z + SIZE * .5 ) / CELL, 0., N - 1.001 ); var i := int( gx ); var j := int( gz ); var fx := gx - i; var fz := gz - j; var o := j * N + i
	var a := h[ o ]; var b := h[ o + 1 ]; var c := h[ o + N ]; var d := h[ o + N + 1 ]
	return a + ( b - a ) * fx + ( c - a ) * fz if fx + fz < 1. else d + ( c - d ) * ( 1. - fx ) + ( b - d ) * ( 1. - fz )
static func normal( x: float, z: float ) -> Vector3: return Vector3( height( x - .6, z ) - height( x + .6, z ), 1.2, height( x, z - .6 ) - height( x, z + .6 ) ).normalized()
static func fresh( x: float, z: float ) -> float:  # river or lake level, -999 where there is none
	var i := clampi( roundi( ( x + SIZE * .5 ) / CELL ), 0, N - 1 ); var j := clampi( roundi( ( z + SIZE * .5 ) / CELL ), 0, N - 1 ); return w[ j * N + i ]
static func masks( x: float, z: float ) -> Color:  # forest, rock, sand, path
	return mask.get_pixel( clampi( roundi( ( x + SIZE * .5 ) / CELL ), 0, N - 1 ), clampi( roundi( ( z + SIZE * .5 ) / CELL ), 0, N - 1 ) )
static var sea_state := { height = .3, period = 4., length = 24., white = .02 }
static func sea_level( x: float, z: float, t: float ) -> float:  # the same waves the shader draws, felt by whatever floats
	var dep := maxf( -height( x, z ), 0. ); var calm := smoothstep( .1, 7., dep ) * .92 + .08; var d := ( wind_v + Vector2( 1e-4, 0 ) ).normalized(); var amp: float = sea_state.height * .5 * calm; var L := maxf( sea_state.length, 6. ); var y := 0.
	for k: Array in [ [ .10, 1., .55 ], [ -.42, .61, .36 ], [ .71, .37, .24 ], [ -1.1, .21, .15 ] ]:
		var kk: float = TAU / ( L * k[ 1 ] ); y += amp * k[ 2 ] * sin( kk * d.rotated( k[ 0 ] ).dot( Vector2( x, z ) ) - sqrt( 9.81 * kk ) * t )
	return y
static func water_level( x: float, z: float ) -> float:
	var f := fresh( x, z )
	if f > -100.: return f
	return sea_level( x, z, Time.get_ticks_msec() * .001 ) if height( x, z ) < .6 else -999.
static func surface( x: float, z: float ) -> String:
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

func build( q: Dictionary ) -> void:
	var g := RenderingServer; var R := func( n: String, t: Texture2D ) -> void: g.global_shader_parameter_set( n, t )
	var hm := tex_of( Image.create_from_data( N, N, false, Image.FORMAT_RF, h.to_byte_array() ) ); var wm := tex_of( Image.create_from_data( N, N, false, Image.FORMAT_RF, w.to_byte_array() ) ); var fm := tex_of( Image.create_from_data( N, N, false, Image.FORMAT_RGBAH, FileAccess.get_file_as_bytes( "res://land/flow.f16" ) ) )
	for t: Array in [ [ "height_map", hm ], [ "water_map", wm ], [ "flow_map", fm ], [ "shape_map", load( "res://land/shape.png" ) ], [ "mask_map", load( "res://land/masks.png" ) ], [ "noise_map", load( "res://fx/noise.png" ) ] ]: R.call( t[ 0 ], t[ 1 ] ); keep.append( t[ 1 ] )
	ground_mat = ShaderMaterial.new(); ground_mat.shader = load( "res://shaders/land.gdshader" ); ground_mat.set_shader_parameter( "colors", load( "res://land/ground_color.png" ) ); ground_mat.set_shader_parameter( "normals", load( "res://land/ground_normal.png" ) )
	for q_: int in [ 64, 32, 16, 8, 4 ]: meshes.append( patch( q_ ) )
	for j in 16: for i in 16:
		var top := -999.; var low := 999.
		for a in 65: for b in 65:
			var v := h[ mini( j * 64 + a, N - 1 ) * N + mini( i * 64 + b, N - 1 ) ]; top = maxf( top, v ); low = minf( low, v )
		if top < -14.: continue
		var m := MeshInstance3D.new(); m.mesh = meshes[ 3 ]; m.material_override = ground_mat; m.position = Vector3( i * 80. - SIZE * .5, 0, j * 80. - SIZE * .5 ); m.custom_aabb = AABB( Vector3( 0, low - 4., 0 ), Vector3( 80, top - low + 8., 80 ) ); add_child( m ); chunks.append( m )
	var body := StaticBody3D.new(); body.collision_layer = 1; body.set_meta( "mat", "ground" ); var cs := CollisionShape3D.new(); var hs := HeightMapShape3D.new(); hs.map_width = N; hs.map_depth = N; hs.map_data = h; cs.shape = hs; cs.scale = Vector3( CELL, 1, CELL ); body.add_child( cs ); add_child( body )
	sea_mat = ShaderMaterial.new(); sea_mat.shader = load( "res://shaders/water.gdshader" ); sea_mat.set_shader_parameter( "waves", load( "res://fx/water.png" ) ); sea_mat.set_shader_parameter( "salt", true ); fresh_mat = sea_mat.duplicate(); fresh_mat.set_shader_parameter( "salt", false ); fresh_mat.set_shader_parameter( "churn", Vector4( 70., -107.5, 0., 13. ) )
	sea_node = MeshInstance3D.new(); sea_node.mesh = sea_mesh(); sea_node.material_override = sea_mat; sea_node.extra_cull_margin = 16384.; sea_node.sorting_offset = -50.; add_child( sea_node )
	var f := MeshInstance3D.new(); f.mesh = fresh_mesh(); f.material_override = fresh_mat; f.extra_cull_margin = 4.; add_child( f )
	apply( q )
var keep: Array = []
func apply( q: Dictionary ) -> void:
	for m: ShaderMaterial in [ sea_mat, fresh_mat ]: m.set_shader_parameter( "steps", [ 0, 12, 20, 32 ][ q.reflect ] )
	ground_mat.set_shader_parameter( "detail", 1. if q.tier > 0 else 0. )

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

func sea_mesh() -> ArrayMesh:
	var V := PackedVector3Array(); var C := PackedColorArray(); var I := PackedInt32Array(); var R := 116; var S := 144
	for r in R + 1: for s in S: var d := ( pow( r / 110., 3.1 ) * 7000. + r * .55 if r <= 110 else 7060. * pow( 1.45, r - 110. ) ); var a := TAU * ( s + ( r % 2 ) * .5 ) / S; V.append( Vector3( cos( a ) * d, 0, sin( a ) * d ) ); C.append( Color( 0, 0, 0 ) )
	for r in R: for s in S:
		var o := r * S + s; var q := r * S + ( s + 1 ) % S; I.append_array( [ o, o + S, q, q, o + S, q + S ] if r % 2 == 0 else [ o, o + S, q + S, o, q + S, q ] )
	var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = V; A[ Mesh.ARRAY_COLOR ] = C; A[ Mesh.ARRAY_INDEX ] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A ); return m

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

func follow( eye: Vector3, dt: float, reach: float ) -> void:
	sea_node.position = Vector3( snappedf( eye.x, .5 ), 0, snappedf( eye.z, .5 ) ); tick -= dt
	if tick > 0.: return
	tick = .25
	for c in chunks:
		var d := Vector2( maxf( absf( eye.x - c.position.x - 40. ) - 40., 0. ), maxf( absf( eye.z - c.position.z - 40. ) - 40., 0. ) ).length(); d = maxf( d, eye.y - 120. ) / reach
		var l := 0 if d < 60. else 1 if d < 170. else 2 if d < 380. else 3; if c.mesh != meshes[ l ]: c.mesh = meshes[ l ]
