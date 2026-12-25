extends Node3D
# city.gd : the street the house stands in ( Varenholm, Salt Street ), its morning light, sky, haze and rain
const Place := preload( "res://src/place.gd" ); const Solid := preload( "res://src/solid.gd" ); const AT := Vector3( -51.9, -3.25, -7.7 )   # where the town's own corner lies, seen from the house
const WB := Vector3( .90, 1.03, 1.40 ); const LO := Vector3( -.15, -3.4, -.12 ); const HI := Vector3( 18.35, 9.35, 10.5 ); const ROW := Vector2( -52., 65.5 )   # the house ; the whole row of houses it stands in
var at := AT; var pl: Node3D; var sky: ShaderMaterial; var rain: MultiMeshInstance3D; var rainm: ShaderMaterial; var t := 0.; var thunder: Callable; var fall := .6
static func light():  # before anything is built: the eye takes daylight for white, so lamps look warm
	Place.WB = WB; for q in [ [ "wb", WB ], [ "flash", Color( 1, 1, 1 ) ], [ "wet", 1. ], [ "rain", .6 ], [ "grid", 1. ] ]: RenderingServer.global_shader_parameter_set( q[ 0 ], q[ 1 ] )
static func noise() -> ImageTexture3D:
	var f := preload( "res://src/raw.gd" ).bytes( "res://sky/noise.bin" ); var n := 96; var im: Array[Image] = []
	var o := 0; var l := n
	while l > 0:
		for z in l: im.append( Image.create_from_data( l, l, false, Image.FORMAT_RGBA8, f.slice( o + z * l * l * 4, o + ( z + 1 ) * l * l * 4 ) ) )
		o += l * l * l * 4; l /= 2
	var x := ImageTexture3D.new(); x.create( Image.FORMAT_RGBA8, n, n, n, true, im ); return x
func setup( env: Environment, quick := false, own: Node3D = null ):
	if own: pl = own; at = Vector3.ZERO; heaven( env ); return   # one stands in the town itself
	pl = Place.new(); add_child( pl ); pl.position = AT; pl.lattice = false; pl.build( "varen" )
	for m in pl.rooms.get( "f14", [] ): m.visible = false   # painted windows for when nobody goes in
	var keep: Dictionary = pl.rooms; var col: Array = pl.js.col; pl.rooms = { r14 = keep.get( "r14", [] ) }; Solid.build( pl ); pl.rooms = keep
	var st: StaticBody3D = pl.get_meta( "floor" ); st.collision_layer = 3; st.set_meta( "kind", "metal" )   # the parked cars
	var gr := StaticBody3D.new(); gr.collision_layer = 3; gr.collision_mask = 0; gr.set_meta( "kind", "stone" ); add_child( gr )
	for b in [ [ Vector3( 7., -3.45, -7.7 ), Vector3( 130., .4, 15.6 ) ], [ Vector3( 7., 3., -17.4 ), Vector3( 130., 14., 4. ) ] ]: var c := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = b[ 1 ]; c.shape = x; c.position = b[ 0 ]; gr.add_child( c )   # the roadway, the houses opposite
	if not quick:
		pl.mirrors( 256 )
		for p in pl.caught: if p.get_meta( "room" ) == "bridge": p.queue_free()
		pl.caught = pl.caught.filter( func( p ): return p.get_meta( "room" ) != "bridge" )
	heaven( env )
func heaven( env: Environment ):
	sky = ShaderMaterial.new(); sky.shader = load( "res://fx/day.gdshader" ); sky.set_shader_parameter( "nz", noise() ); var s := Sky.new(); s.sky_material = sky; s.radiance_size = Sky.RADIANCE_SIZE_32; s.process_mode = Sky.PROCESS_MODE_INCREMENTAL; env.sky = s; env.background_mode = Environment.BG_SKY; env.background_energy_multiplier = 1.
	var hz := Vector3( 1.62, 1.50, 1.30 ) * WB * .92; env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_DEPTH; env.fog_density = 1.; env.fog_depth_begin = 13.; env.fog_depth_end = 760.; env.fog_depth_curve = .46; env.fog_light_color = Color( hz.x, hz.y, hz.z ).linear_to_srgb(); env.fog_light_energy = 1.; env.fog_sky_affect = 0.; env.fog_sun_scatter = 0.
	drops()
func drops():
	rain = MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; var q := QuadMesh.new(); q.size = Vector2( 2, 1 ); mm.mesh = q; mm.instance_count = 9000; var r := RandomNumberGenerator.new(); r.seed = 4
	for i in mm.instance_count: mm.set_instance_transform( i, Transform3D() ); mm.set_instance_custom_data( i, Color( r.randf(), r.randf(), r.randf(), r.randf() ) )
	rain.multimesh = mm; rainm = ShaderMaterial.new(); rainm.shader = load( "res://fx/rain.gdshader" ); rain.material_override = rainm; rain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; rain.custom_aabb = AABB( Vector3( -1e4, -1e4, -1e4 ), Vector3( 2e4, 2e4, 2e4 ) ); add_child( rain ); var l: Dictionary = pl.room_light( "street" )
	for i in 3: rainm.set_shader_parameter( "p%d" % i, l.t[ i ] )
	rainm.set_shader_parameter( "plo", l.lo + at ); rainm.set_shader_parameter( "phi", l.hi + at ); rainm.set_shader_parameter( "pn", l.n ); rainm.set_shader_parameter( "lit", 1. ); rainm.set_shader_parameter( "bright", .22 ); rainm.set_shader_parameter( "box", Vector3( 26., 16., 26. ) ); rainm.set_shader_parameter( "dry0", Vector3( ROW.x, -20., LO.z ) if at != Vector3.ZERO else Vector3( 0, -900, 0 ) ); rainm.set_shader_parameter( "dry1", Vector3( ROW.y, 9.35, HI.z ) if at != Vector3.ZERO else Vector3( 1, -899, 1 ) )
func step( dt: float, eye: Vector3 ): t += dt; RenderingServer.global_shader_parameter_set( "now", t ); rainm.set_shader_parameter( "eye", eye )
func outside( p: Vector3 ) -> bool: return p.z < LO.z or p.z > HI.z or p.y > HI.y or p.x < LO.x or p.x > HI.x
