extends SceneTree
# pictures: $GD --path . -s src/shot.gd -- place out w h scale pose pose ...     pose: x,y,z,yaw,pitch,fov
const Place := preload( "res://src/place.gd" )
var frame := 0; var cam: Camera3D; var poses := []; var out := ""; var i := -1; var pl: Node3D; var wait := 10; var env: Environment
func _initialize():
	var a := OS.get_cmdline_user_args(); out = a[ 1 ]; get_root().size = Vector2i( int( a[ 2 ] ), int( a[ 3 ] ) ); get_root().scaling_3d_scale = float( a[ 4 ] ); poses = a.slice( 5 ); get_root().msaa_3d = Viewport.MSAA_DISABLED; var fine := OS.get_environment( "FINE" ) != ""; RenderingServer.positional_soft_shadow_filter_set_quality( RenderingServer.SHADOW_QUALITY_SOFT_HIGH if fine else RenderingServer.SHADOW_QUALITY_SOFT_LOW )
	pl = Place.new(); get_root().add_child( pl ); pl.build( a[ 0 ] ); pl.mirrors(); cam = Camera3D.new(); get_root().add_child( cam ); cam.near = .02; cam.far = 200.; cam.current = true
	var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color( .004, .005, .007 ); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color.BLACK; e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED; e.tonemap_mode = Environment.TONE_MAPPER_AGX; e.tonemap_white = 8.; e.ssao_enabled = true; e.ssao_radius = .35; e.ssao_intensity = 1.6; e.ssao_light_affect = .15; e.ssao_ao_channel_affect = 0.; e.ssr_enabled = true; e.ssr_max_steps = 96; e.glow_enabled = true; e.glow_intensity = .16; e.glow_bloom = .0; e.glow_hdr_threshold = 1.2
	env = e; var w := WorldEnvironment.new(); w.environment = e; get_root().add_child( w )
	var only := OS.get_environment( "ROOMS" ); if only != "": for r in pl.rooms: if not r in only.split( "," ): for m in pl.rooms[ r ]: m.visible = false
	if OS.get_environment( "WET" ) != "": RenderingServer.global_shader_parameter_set( "wet", float( OS.get_environment( "WET" ) ) ); RenderingServer.global_shader_parameter_set( "rain", .8 )
	RenderingServer.global_shader_parameter_set( "now", 3.3 )
	next()
func next():
	i += 1
	if i >= poses.size(): quit(); return
	var p := ( poses[ i ] as String ).split_floats( "," ); cam.position = Vector3( p[ 0 ], p[ 1 ], p[ 2 ] ); cam.rotation_degrees = Vector3( p[ 4 ], p[ 3 ], 0 ); cam.fov = p[ 5 ]; frame = 0; env.tonemap_exposure = pl.meter( cam.transform ) * ( float( OS.get_environment( "EXP" ) ) if OS.get_environment( "EXP" ) != "" else 1. ); print( "exposure %.2f, light at the eye %.1f lux" % [ env.tonemap_exposure, pl.level( cam.position ) * 100. ] )
func _process( _d ):
	frame += 1; print( "frame %d at %.1f s, %d triangles, %d draws" % [ frame, Time.get_ticks_msec() / 1000., RenderingServer.get_rendering_info( RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME ), RenderingServer.get_rendering_info( RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME ) ] )
	if frame == ( 8 if i == 0 else 5 ): var t := get_root().get_texture().get_image(); t.save_png( out + ( "_%d.png" % i ) ); print( "shot ", i ); next()
	return false
