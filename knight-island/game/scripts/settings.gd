class_name Settings
# What the player chose, kept between runs. Pictures quality in one step, every part adjustable after.
const NAMES := [ "Light", "High", "Ultra", "Max" ]
const PRESET := [
	{ tier = 0, reflect = 0, shadow = 1, ao = 0, gi = false, volume = false, bloom = true, reach = .6, near = 9., mid = 24., plants = .5, grass = 1, msaa = 0, scale = .67, far = .8 },
	{ tier = 1, reflect = 1, shadow = 2, ao = 0, gi = false, volume = false, bloom = true, reach = .85, near = 13., mid = 34., plants = .8, grass = 2, msaa = 1, scale = .8, far = 1. },
	{ tier = 2, reflect = 2, shadow = 2, ao = 1, gi = false, volume = false, bloom = true, reach = 1., near = 18., mid = 46., plants = 1., grass = 2, msaa = 1, scale = .9, far = 1.1 },
	{ tier = 3, reflect = 3, shadow = 3, ao = 2, gi = true, volume = true, bloom = true, reach = 1.3, near = 26., mid = 64., plants = 1., grass = 3, msaa = 2, scale = 1., far = 1.3 } ]
static var q := {}; static var preset := 2; static var opt := { fps = 60, auto_res = true, fov = 62., sens = 1., invert = false, volume = .8, beds = .8, shake = 1., hud = true, vibrate = true, plus = false, blood = false, side = 1., full = true }; static var windowed := false; static var was_full: Variant = null
static var as_phone := false
static func phone() -> bool: return as_phone or OS.has_feature( "mobile" )
static func plus() -> bool: return RenderingServer.get_current_rendering_method() == "forward_plus"
static func start() -> void:
	var c := ConfigFile.new(); preset = 1 if phone() else 2; var gpu := RenderingServer.get_video_adapter_name(); if phone() and "Adreno" in gpu and gpu.to_int() % 1000 >= 740: preset = 2
	if not phone() and RenderingServer.get_video_adapter_type() == RenderingDevice.DEVICE_TYPE_INTEGRATED_GPU: preset = 1
	var strong := RegEx.create_from_string( "RTX (\\d+)|RX (\\d{4})" ).search( gpu ); if strong and ( strong.get_string( 1 ).to_int() % 100 >= 60 or strong.get_string( 2 ).to_int() % 1000 >= 700 or strong.get_string( 2 ).to_int() > 9000 ): preset = 3
	q = PRESET[ preset ].duplicate(); if c.load( "user://settings.cfg" ) == OK:
		preset = c.get_value( "g", "preset", preset ); q = PRESET[ clampi( preset, 0, 3 ) ].duplicate()
		for k: String in q: q[ k ] = c.get_value( "q", k, q[ k ] )
		for k: String in opt: opt[ k ] = c.get_value( "o", k, opt[ k ] )
static func save() -> void:
	if Array( OS.get_cmdline_user_args() ).any( func( x: String ) -> bool: return x.begins_with( "auto=" ) ): return  # a test run leaves no trace
	var c := ConfigFile.new(); c.set_value( "g", "preset", preset ); for k: String in q: c.set_value( "q", k, q[ k ] )
	for k: String in opt: c.set_value( "o", k, opt[ k ] )
	c.save( "user://settings.cfg" )
static func choose( p: int ) -> void: preset = p; q = PRESET[ p ].duplicate(); save()
static func renderer( full: bool ) -> void:  # the phone starts on the light renderer; the full one is chosen here and used from the next start
	opt.plus = full; var c := ConfigFile.new(); if full: c.set_value( "rendering", "renderer/rendering_method.mobile", "forward_plus" ); c.save( "user://graphics.cfg" )
	elif FileAccess.file_exists( "user://graphics.cfg" ): DirAccess.remove_absolute( "user://graphics.cfg" )
	save()
static func display( v: Viewport ) -> void:
	if not phone() and not windowed and opt.full != was_full: was_full = opt.full; DisplayServer.window_set_mode( DisplayServer.WINDOW_MODE_FULLSCREEN if opt.full else DisplayServer.WINDOW_MODE_MAXIMIZED )
	v.msaa_3d = ( [ Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X ][ q.msaa ] if deep_ok else Viewport.MSAA_DISABLED ) as Viewport.MSAA; v.screen_space_aa = ( Viewport.SCREEN_SPACE_AA_SMAA if q.msaa > 0 and not deep_ok else Viewport.SCREEN_SPACE_AA_DISABLED ) as Viewport.ScreenSpaceAA; v.scaling_3d_scale = q.scale; v.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if q.scale < .99 and plus() else Viewport.SCALING_3D_MODE_BILINEAR; v.fsr_sharpness = .4; v.use_debanding = true; v.anisotropic_filtering_level = Viewport.ANISOTROPY_8X if q.tier > 1 else Viewport.ANISOTROPY_4X; v.mesh_lod_threshold = [ 4., 2.5, 1.5, 1. ][ q.tier ]
	Engine.max_fps = opt.fps; DisplayServer.window_set_vsync_mode( DisplayServer.VSYNC_ENABLED if opt.fps > 0 else DisplayServer.VSYNC_DISABLED ); AudioServer.set_bus_volume_db( 0, linear_to_db( maxf( opt.volume, .0001 ) ) ); if AudioServer.get_bus_index( "Beds" ) > 0: AudioServer.set_bus_volume_db( AudioServer.get_bus_index( "Beds" ), linear_to_db( maxf( opt.beds, .0001 ) ) )

static var deep_ok := true  # does this graphics driver still hand out the depth picture when edges are multisampled? Without it the sea is a solid blue sheet, so ask once, at the start
static func probe( host: Node ) -> void:
	var v := SubViewport.new(); v.size = Vector2i( 32, 32 ); v.own_world_3d = true; v.msaa_3d = Viewport.MSAA_2X; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS; host.add_child( v ); var c := Camera3D.new(); c.near = .1; c.far = 10.; v.add_child( c )
	var wall := MeshInstance3D.new(); wall.mesh = BoxMesh.new(); wall.position.z = -1.; wall.scale = Vector3( 3, 3, 1 ); var wm := StandardMaterial3D.new(); wm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; wm.albedo_color = Color.BLACK; wall.material_override = wm; v.add_child( wall )
	var eye := MeshInstance3D.new(); var q_ := QuadMesh.new(); q_.size = Vector2.ONE; eye.mesh = q_; eye.position.z = -.3; var sh := Shader.new(); sh.code = "shader_type spatial;render_mode unshaded,depth_draw_never;uniform highp sampler2D d:hint_depth_texture,filter_nearest;void fragment(){ALBEDO=vec3(step(.02,texture(d,SCREEN_UV).r));ALPHA=.99;}"; var m := ShaderMaterial.new(); m.shader = sh; eye.material_override = m; v.add_child( eye )
	for i in 3: await RenderingServer.frame_post_draw
	var im := v.get_texture().get_image(); deep_ok = im == null or im.is_empty() or im.get_pixel( 16, 16 ).r > .4; v.queue_free(); if not deep_ok: print( "multisampled depth is empty here: smoothing edges on the finished picture instead" )
