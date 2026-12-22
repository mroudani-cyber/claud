class_name Skies extends Node3D
# Time of day and weather, seen: photographed skies crossfaded, a sun that follows them, haze, exposure.
const T := [ [ 0., "night" ], [ 5.2, "night" ], [ 6.4, "dusk" ], [ 7.8, "morning" ], [ 11., "day" ], [ 15.5, "day" ], [ 17.8, "gold" ], [ 19.4, "dusk" ], [ 20.8, "night" ], [ 24., "night" ] ]
var info: Dictionary; var tex := {}; var mat: ShaderMaterial; var env: Environment; var we: WorldEnvironment; var sun: DirectionalLight3D; var twin: DirectionalLight3D; var sky: Sky
var hour := 15.0; var storm := 0.0; var flash := 0.0; var look := { }; var last := -1.0; var yaw := .12; var pair := [ "", "" ]
static var sun_v := Vector3.UP; var want := {}; var have := {}; var tick := 0.; var told := -9.
func _ready() -> void:
	info = JSON.parse_string( FileAccess.get_file_as_string( "res://sky/sky.json" ) )
	for k: String in [ "day", "gold", "storm", "dusk", "night", "morning" ]: tex[ k ] = load( "res://sky/%s.hdr" % k )
	mat = ShaderMaterial.new(); mat.shader = load( "res://shaders/sky.gdshader" ); sky = Sky.new(); sky.sky_material = mat; sky.radiance_size = Sky.RADIANCE_SIZE_256; sky.process_mode = Sky.PROCESS_MODE_REALTIME
	env = Environment.new(); env.background_mode = Environment.BG_SKY; env.sky = sky; env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.set( "tonemap_agx_contrast", 1.6 ); env.set( "tonemap_agx_white", 9. )
	env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_EXPONENTIAL; env.fog_aerial_perspective = .55; env.fog_sky_affect = 0.; we = WorldEnvironment.new(); we.environment = env; add_child( we )
	sun = DirectionalLight3D.new(); sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.directional_shadow_max_distance = 160.; sun.light_angular_distance = .5; sun.shadow_bias = .04; sun.shadow_normal_bias = 1.2; sun.directional_shadow_blend_splits = true; sun.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; sun.layers = Mirror.HIDE; add_child( sun ); twin = DirectionalLight3D.new(); twin.layers = Mirror.ONLY; twin.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; add_child( twin )  # the mirror has its own sun, without shadows
func quality( q: Dictionary, plus: bool ) -> void:
	sun.shadow_enabled = q.shadow > 0; sun.directional_shadow_mode = [ 0, DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS, DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS, DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS ][ q.shadow ]; sun.directional_shadow_max_distance = [ 0., 70., 130., 220. ][ q.shadow ]; sun.directional_shadow_blend_splits = q.shadow > 2
	RenderingServer.directional_shadow_atlas_set_size( [ 1024, 2048, 4096, 8192 ][ q.shadow ], true ); RenderingServer.directional_soft_shadow_filter_set_quality( [ 0, 1, 2, 3 ][ q.shadow ] )
	env.glow_enabled = q.bloom; env.glow_intensity = .55; env.glow_bloom = .02; env.glow_hdr_threshold = 1.35; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.adjustment_enabled = true; env.adjustment_contrast = 1.05; env.adjustment_saturation = 1.08
	if plus:
		env.ssao_enabled = q.ao > 0; env.ssao_radius = 1.4; env.ssao_intensity = 2.2; env.ssil_enabled = q.ao > 1; env.ssr_enabled = q.reflect > 1; env.sdfgi_enabled = q.gi; env.sdfgi_use_occlusion = true; env.sdfgi_cascades = 4; env.sdfgi_min_cell_size = .25; env.sdfgi_energy = .9
		env.volumetric_fog_enabled = q.volume; env.volumetric_fog_density = .0018; env.volumetric_fog_length = 90.; env.volumetric_fog_gi_inject = .4; env.volumetric_fog_anisotropy = .5; env.volumetric_fog_ambient_inject = .25
# The sky lights the whole island again each time it changes, so its changes go out a few times a second, not every frame.
func sm( n: String, v: Variant ) -> void: want[ n ] = v
func push() -> void:
	for n: String in want:
		if not have.has( n ) or have[ n ] != want[ n ]: have[ n ] = want[ n ]; mat.set_shader_parameter( n, want[ n ] )
func put( dt: float, wind: float, rain: float ) -> void:
	yaw = fposmod( yaw + dt * wind * .000012, 1. ); flash = maxf( flash - dt * 4.5, 0. ); var i := 0
	while i < T.size() - 2 and hour >= T[ i + 1 ][ 0 ]: i += 1
	var k := smoothstep( 0., 1., inverse_lerp( T[ i ][ 0 ], T[ i + 1 ][ 0 ], hour ) ); var a: String = T[ i ][ 1 ]; var b: String = T[ i + 1 ][ 1 ]; if a == b: k = 0.
	# the sun: up in the east, over the south, and at night the moon
	var day := ( hour - 6. ) / 12.; var el := sin( day * PI ) * 52.; var az := lerpf( 100., -100., day ); var night := smoothstep( -1., -8., el ); var faz := az; var fel := maxf( el, 3. ); if el < -2.: el = 38.; az = 30.
	el = maxf( el, 3. ); var v := Vector3( sin( deg_to_rad( az ) ) * cos( deg_to_rad( el ) ), sin( deg_to_rad( el ) ), cos( deg_to_rad( az ) ) * cos( deg_to_rad( el ) ) ); sun_v = v; sun.look_at_from_position( v * 10., Vector3.ZERO, Vector3.UP )
	var warm := smoothstep( 28., 4., el ) * ( 1. - night ); var clear := 1. - storm; var bright := lerpf( smoothstep( -1., 14., sin( day * PI ) * 52. ), .045, night ); var col := Color( 1., .95, .87 ).lerp( Color( 1., .58, .30 ), warm ).lerp( Color( .62, .74, 1. ), night )
	var amb := lerpf( 1., .20, smoothstep( 14., -6., sin( day * PI ) * 52. ) ); amb = lerpf( amb, .075, smoothstep( -4., -24., sin( day * PI ) * 52. ) ) * lerpf( 1., .50, storm ); var gain := 1.
	sun.light_color = col; sun.light_energy = 3.3 * bright * lerpf( 1., .04, smoothstep( .1, .8, storm ) ) + flash * 6.
	twin.transform = sun.transform; twin.light_color = sun.light_color; twin.light_energy = sun.light_energy * .82
	var s_mix := smoothstep( .15, .85, storm ); var tb: String = b; var ta: String = a
	if s_mix > .001: ta = a if k < .5 else b; tb = "storm"; k = s_mix
	if pair[ 0 ] != ta or pair[ 1 ] != tb: pair = [ ta, tb ]; sm( "a", tex[ ta ] ); sm( "b", tex[ tb ] )
	# turn each photograph so its bright side stands where the sun is
	var turn := atan2( cos( deg_to_rad( faz ) ), sin( deg_to_rad( faz ) ) ) / TAU + .5;  # the pictures follow the sun even when the moon lights the land
	sm( "yaw", fposmod( float( info[ ta ].u ) - turn, 1. ) ); sm( "yaw_b", fposmod( float( info[ tb ].u ) - turn, 1. ) )
	sm( "lift", Vector3( fel if ta in [ "night", "storm" ] else float( info[ ta ].el ), fel if tb in [ "night", "storm" ] else float( info[ tb ].el ), fel ) / 90. ); sm( "mixab", k ); sm( "power_a", amb * gain ); sm( "power_b", amb * gain ); sm( "sun", v ); sm( "disc", Vector3( col.r, col.g, col.b ) * bright * clear ); sm( "flash", flash ); sm( "nightly", ( 1. - k if ta == "night" else 0. ) + ( k if tb == "night" else 0. ) )
	var H: Array = info[ ta ].horizon; var H2: Array = info[ tb ].horizon; var hz := Vector3( H[ 0 ], H[ 1 ], H[ 2 ] ).lerp( Vector3( H2[ 0 ], H2[ 1 ], H2[ 2 ] ), k ) * amb; sm( "haze", hz ); sm( "haze_amt", lerpf( .25, .8, storm ) )
	var m := maxf( maxf( hz.x, hz.y ), .001 ); env.fog_light_color = Color( hz.x / m, hz.y / m, hz.z / m ); env.fog_light_energy = m * .85; env.fog_sun_scatter = .06 * clear; env.fog_density = lerpf( .0009, .0052, storm ) + rain * .0016 + smoothstep( 9., 5.5, absf( hour - 0. ) if hour < 9. else 9. ) * .001; env.fog_height = 0.; env.fog_height_density = 0.
	env.ambient_light_sky_contribution = 1.; env.ambient_light_energy = 1.; env.tonemap_exposure = lerpf( lerpf( .98, 1.12, storm ), 2.6, night ) * lerpf( 1., 1.35, smoothstep( 14., 0., sin( day * PI ) * 52. ) * ( 1. - night ) )
	tick -= dt; if tick <= 0. or flash > 0. or absf( hour - told ) > .03: tick = .12; told = hour; push()
	RenderingServer.global_shader_parameter_set( "daylight", amb ); RenderingServer.global_shader_parameter_set( "sun_dir", v ); RenderingServer.global_shader_parameter_set( "sun_color", Color( col.r, col.g, col.b, clampf( bright * clear * 1.0 + .04, 0., 1. ) ) )
