class_name Skies extends Node3D
# Time of day and weather, seen: the light of the air worked out beforehand (pipeline/bake_sky.py), clouds with a body in it (clouds.gd), sun, moon, stars, haze, exposure.
var info: Array; var clouds: Clouds; var mat: ShaderMaterial; var env: Environment; var we: WorldEnvironment; var sun: DirectionalLight3D; var twin: DirectionalLight3D; var sky: Sky
var hour := 15.0; var storm := 0.0; var flash := 0.0; var last := -1.0; var bolt_at := Vector3( 0, 1, 0 )
static var sun_v := Vector3.UP; var want := {}; var have := {}; var tick := 0.; var told := -9.
func _ready() -> void:
	info = JSON.parse_string( FileAccess.get_file_as_string( "res://sky/air.json" ) ); var V := { air = Clouds.volume( "res://sky/air.vol", Vector3i( 64, 32, 49 ), Image.FORMAT_RGBAH, false ), haze = Clouds.volume( "res://sky/haze.vol", Vector3i( 64, 32, 49 ), Image.FORMAT_RGBAH, false ), shape = Clouds.volume( "res://sky/shape.vol", Vector3i( 128, 128, 128 ), Image.FORMAT_R8, true ), fine = Clouds.volume( "res://sky/fine.vol", Vector3i( 64, 64, 64 ), Image.FORMAT_R8, true ) }
	mat = ShaderMaterial.new(); mat.shader = load( "res://shaders/sky.gdshader" ); mat.set_shader_parameter( "air", V.air ); mat.set_shader_parameter( "mist", V.haze ); mat.set_shader_parameter( "shape", V.shape ); mat.set_shader_parameter( "fine", V.fine ); clouds = Clouds.new(); add_child( clouds ); clouds.setup( mat, V ); sky = Sky.new(); sky.sky_material = mat; sky.radiance_size = Sky.RADIANCE_SIZE_256; sky.process_mode = Sky.PROCESS_MODE_REALTIME
	env = Environment.new(); env.background_mode = Environment.BG_SKY; env.sky = sky; env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.set( "tonemap_agx_contrast", 1.6 ); env.set( "tonemap_agx_white", 9. )
	env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_EXPONENTIAL; env.fog_aerial_perspective = .55; env.fog_sky_affect = 0.; we = WorldEnvironment.new(); we.environment = env; if Settings.plus(): var C := Compositor.new(); C.compositor_effects = [ Purge.new() ]; we.compositor = C
	add_child( we )
	sun = DirectionalLight3D.new(); sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.directional_shadow_max_distance = 160.; sun.light_angular_distance = .5; sun.shadow_bias = .04; sun.shadow_normal_bias = 1.2; sun.directional_shadow_blend_splits = true; sun.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; sun.layers = Mirror.HIDE; add_child( sun ); twin = DirectionalLight3D.new(); twin.layers = Mirror.ONLY; twin.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; add_child( twin )  # the mirror has its own sun, without shadows
func quality( q: Dictionary, plus: bool ) -> void:
	clouds.quality( q.tier )
	sun.shadow_enabled = q.shadow > 0; sun.directional_shadow_mode = [ 0, DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS, DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS, DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS ][ q.shadow ]; sun.directional_shadow_max_distance = [ 0., 70., 130., 220. ][ q.shadow ]; sun.directional_shadow_blend_splits = q.shadow > 2
	RenderingServer.directional_shadow_atlas_set_size( [ 1024, 2048, 4096, 8192 ][ q.shadow ], true ); RenderingServer.directional_soft_shadow_filter_set_quality( [ 0, 1, 2, 3 ][ q.shadow ] )
	env.glow_enabled = q.bloom; env.glow_intensity = .30; env.glow_bloom = 0.; env.glow_hdr_threshold = 2.6; env.glow_hdr_scale = 1.2; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.adjustment_enabled = true; env.adjustment_contrast = 1.10; env.adjustment_saturation = 1.12
	if plus:
		env.ssao_enabled = q.ao > 0; env.ssao_radius = 1.4; env.ssao_intensity = 2.2; env.ssil_enabled = q.ao > 1; env.ssr_enabled = q.reflect > 1; env.sdfgi_enabled = q.gi; env.sdfgi_use_occlusion = true; env.sdfgi_cascades = 4; env.sdfgi_min_cell_size = .25; env.sdfgi_energy = .9
		env.volumetric_fog_enabled = q.volume; env.volumetric_fog_density = .0018; env.volumetric_fog_length = 90.; env.volumetric_fog_gi_inject = .4; env.volumetric_fog_anisotropy = .5; env.volumetric_fog_ambient_inject = .25
# The sky lights the whole island again each time it changes, so its changes go out a few times a second, not every frame.
func sm( n: String, v: Variant ) -> void: want[ n ] = v
func push() -> void:
	for n: String in want:
		if not have.has( n ) or have[ n ] != want[ n ]: have[ n ] = want[ n ]; mat.set_shader_parameter( n, want[ n ] )
func row( el: float ) -> float: return clampf( ( el + 14. ) / 72., 0., 1. )
func of( k: String, el: float ) -> Vector3:  # a colour from the table of the air
	var x := row( el ) * ( info.size() - 1 ); var i := mini( int( x ), info.size() - 2 ); var a: Array = info[ i ][ k ]; var b: Array = info[ i + 1 ][ k ]; return Vector3( a[ 0 ], a[ 1 ], a[ 2 ] ).lerp( Vector3( b[ 0 ], b[ 1 ], b[ 2 ] ), x - i )
static func ray( az: float, el: float ) -> Vector3: var a := deg_to_rad( az ); var e := deg_to_rad( el ); return Vector3( sin( a ) * cos( e ), sin( e ), cos( a ) * cos( e ) )
static func grey( v: Vector3, k: float ) -> Vector3: var l := v.dot( Vector3( .2126, .7152, .0722 ) ); return v.lerp( Vector3( l, l, l ), k )
static func hue( v: Vector3 ) -> Vector3: return v / maxf( maxf( v.x, v.y ), maxf( v.z, .0001 ) )
func put( dt: float, wind: float, rain: float ) -> void:
	flash = maxf( flash - dt * 4.5, 0. )
	# the sun: up in the east, over the south; at night the moon lights the land
	var day := ( hour - 6. ) / 12.; var real := sin( day * PI ) * 52.; var az := lerpf( 100., -100., day ); var night := smoothstep( -3., -9., real ); var moon := ray( 30., 38. ); var true_sun := ray( az, real ); var by_moon := real < -5.; var v := moon if by_moon else ray( az, maxf( real, 3. ) ); sun_v = v; sun.look_at_from_position( v * 10., Vector3.ZERO, Vector3.UP )
	var cover := Clouds.how_much( storm ); var under := smoothstep( .66, 1., cover ); var bright := lerpf( .045 * smoothstep( -5., -9., real ), smoothstep( -5., 14., real ), 0. if by_moon else 1. )
	var tr := of( "sun", maxf( real, 1.2 ) ); var col3 := hue( tr ).lerp( Vector3( 1, 1, 1 ), .28 ) if not by_moon else Vector3( .62, .74, 1. ); var col := Color( col3.x, col3.y, col3.z ); var full := 3.3 * bright
	sun.light_color = col; sun.light_energy = full * lerpf( 1., lerpf( .30, .55, night ), under ) * ( 1. + 1.3 * night ) + flash * 6.; clouds.strength = 1.
	twin.transform = sun.transform; twin.light_color = sun.light_color; twin.light_energy = sun.light_energy * .82
	# the air: as bright as an eye used to it would call it
	var amb := lerpf( 1., .20, smoothstep( 14., -6., real ) ); amb = lerpf( amb, .055, smoothstep( -4., -13., real ) ); var P := Vector3( .64 * amb * ( 1. - night ), .036 * night, .17 )
	sm( "sol", Vector4( true_sun.x, true_sun.y, true_sun.z, row( real ) ) ); sm( "luna", Vector4( moon.x, moon.y, moon.z, row( 38. ) ) ); sm( "power", P ); sm( "disc", ( hue( of( "sun", maxf( real, .3 ) ) ) * smoothstep( -1.2, 2., real ) ) ); sm( "stars", night ); sm( "turned", hour / 24. ); sm( "broken", smoothstep( .3, .5, cover ) * ( 1. - smoothstep( .9, 1., cover ) ) * smoothstep( -1., 4., real ) )
	var up := grey( of( "amb", real ) * P.x + of( "amb", 38. ) * Vector3( .70, .85, 1.10 ) * P.y, P.z ); var hz := grey( of( "horizon", real ) * P.x * .40 + of( "horizon", 38. ) * Vector3( .70, .85, 1.10 ) * P.y * .40, lerpf( .45, .68, smoothstep( 12., 2., real ) * ( 1. - night ) ) ); var blue_ := smoothstep( 1.5, -4., real ); hz = hz.lerp( grey( hz, .9 ) * Vector3( .86, .94, 1.16 ), blue_ * .85 ); hz = hue( hz ) * minf( maxf( hz.x, maxf( hz.y, hz.z ) ), 1.15 ) * .82
	var high := sun_at( "sun_up", real, by_moon ) * bright; var top := sun_at( "sun_high", real, by_moon ) * maxf( bright, smoothstep( -8., 0., real ) * .5 if not by_moon else 0. ); var dull := grey( up + high * 3.3 * maxf( v.y, .05 ) * .5, .75 ) * .23 * Vector3( .93, .98, 1.06 ); hz = hz.lerp( dull, under )
	sm( "haze", hz ); sm( "haze_amt", lerpf( .24, .92, under ) )
	var m := maxf( maxf( hz.x, hz.y ), maxf( hz.z, .001 ) ); env.fog_light_color = Color( hz.x / m, hz.y / m, hz.z / m ); env.fog_light_energy = m * .85; env.fog_sun_scatter = .06 * ( 1. - under ); env.fog_density = lerpf( .00017, .0011, storm * storm ) + rain * .0007 + smoothstep( 9., 5.5, hour if hour < 9. else 9. ) * .001
	env.fog_height = lerpf( 400., 135., under ); env.fog_height_density = -.02 * under  # in low cloud the summit is gone
	var dusk_ := smoothstep( 5., -2.5, real ) * ( 1. - night ); env.ambient_light_sky_contribution = 1. - .75 * maxf( night, dusk_ * .8 ); env.ambient_light_color = Color( .62, .66, .92 ).lerp( Color( .48, .66, 1. ), night ); env.ambient_light_energy = glow_ * ( 1. + 2.2 * dusk_ + night * lerpf( 1.5, .25, smoothstep( .15, .9, used ) ) ); env.set( "tonemap_agx_contrast", lerpf( 1.6, 1.25, maxf( night, dusk_ ) ) ); var eye_ := get_viewport().get_camera_3d(); sunny = move_toward( sunny, in_sun( eye_, dt ), dt * .7 ); used = lerpf( used, Town.open_at( eye_.global_position ) if eye_ else 1., minf( 1., dt * 1.5 ) ); env.tonemap_exposure = lerpf( lerpf( lerpf( 2.5, 1.45, sunny ), 1.35, night ), 1., smoothstep( .10, 1., used ) ) * lerpf( lerpf( .98, 1.95, under ) * lerpf( 1., 2.5, dusk_ ), 2.6, night ) * lerpf( 1., 1.35, smoothstep( 14., 0., real ) * ( 1. - night ) )
	var c := get_viewport().get_camera_3d(); var e := c.global_position if c else Vector3.ZERO; if absf( hour - drawn ) > .35 or absf( storm - drawn_s ) > .2: clouds.now()
	drawn = hour; drawn_s = storm; var w := Land.wind_v if Land.wind_v.length() > .01 else Vector2( wind, 0. ); clouds.step( dt, e, w, storm, rain, { sol = want.sol, luna = want.luna, power = P, sunv = v, beam = high * 3.3, beam_high = top * 3.3, above = up, below = ( up + high * 3.3 * maxf( v.y, 0. ) ) * Vector3( .075, .085, .065 ) * ( 1. - .85 * under ), haze = hz, murk = under } )
	tick -= dt; if tick <= 0. or flash > 0. or absf( hour - told ) > .03: tick = .12; told = hour; push()
	var g := RenderingServer; g.global_shader_parameter_set( "bolt", Vector4( bolt_at.x, bolt_at.y, bolt_at.z, flash ) ); g.global_shader_parameter_set( "daylight", amb * lerpf( 1., .6, under ) ); g.global_shader_parameter_set( "sun_dir", v ); sun_now = v; g.global_shader_parameter_set( "amb_light", Vector4( up.x, up.y, up.z, sun.light_energy ) ); g.global_shader_parameter_set( "sun_color", Color( col.r, col.g, col.b, clampf( bright * lerpf( 1., .30, under ) + .02, 0., 1. ) ) )
var glow_ := .24; var sunny := 0.; var asked := 0.; var said := 0.; var used := 1.; var sun_now := Vector3( .3, .8, .5 ); var drawn := -9.; var drawn_s := 0.
func sun_at( k: String, real: float, by_moon: bool ) -> Vector3: return Vector3( .62, .74, 1. ) if by_moon else of( k, maxf( real, -2.5 ) ).lerp( hue( of( k, maxf( real, -2.5 ) ) ), .5 )
func in_sun( e: Camera3D, dt: float ) -> float:  # does the sun fall on the street he stands in? Then the eye closes
	asked -= dt; if asked > 0. or not e: return said
	asked = .3; said = 0.; if not Town.inside( e.global_position ) or sun_now.y < .05: return said
	var sp := e.get_world_3d().direct_space_state; var hit := 0.; var f := -e.global_basis.z; f.y = 0.; f = f.normalized()
	for k: float in [ 0., 7., 16. ]:
		var p := e.global_position + f * k; p.y = maxf( p.y, Land.height( p.x, p.z ) + 1.5 ); if not sp.intersect_ray( PhysicsRayQueryParameters3D.create( p, p + sun_now * 160., 1 ) ): hit += 1.
	said = hit / 3.; return said
