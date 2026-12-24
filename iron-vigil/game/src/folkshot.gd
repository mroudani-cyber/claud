extends SceneTree
# people for a look: $GD --path . -s src/folkshot.gd -- out w h name:clip:time:x:z:yaw ... @ex,ey,ez,ax,ay,az,fov
const Folk := preload( "res://src/folk.gd" ); const Place := preload( "res://src/place.gd" )
var f := 0; var out := ""; var cams := []; var ci := 0; var cam: Camera3D
func _initialize():
	var a := OS.get_cmdline_user_args(); out = a[ 0 ]; get_root().size = Vector2i( int( a[ 1 ] ), int( a[ 2 ] ) ); cam = Camera3D.new(); get_root().add_child( cam ); cam.near = .05
	for s in a.slice( 3 ):
		if s[ 0 ] == "@": cams.append( ( s as String ).substr( 1 ).split_floats( "," ) ); continue
		var q := ( s as String ).split( ":" ); var o := Folk.many( q[ 0 ], q[ 1 ], [ [ Transform3D( Basis( Vector3.UP, deg_to_rad( float( q[ 5 ] ) ) ), Vector3( float( q[ 3 ] ), 0, float( q[ 4 ] ) ) ), float( q[ 2 ] ), 1., float( q[ 6 ] ) if q.size() > 6 else 0. ] ] ); get_root().add_child( o )
	var g := MeshInstance3D.new(); var p := PlaneMesh.new(); p.size = Vector2( 40, 40 ); g.mesh = p; var m := StandardMaterial3D.new(); m.albedo_texture = Place.sheet( "asphalt_a" ); m.roughness = .5; m.uv1_scale = Vector3( 13, 13, 1 ); g.material_override = m; get_root().add_child( g )
	var night := OS.get_environment( "NIGHT" ) != ""; var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color( .30, .33, .38 ) if not night else Color( .004, .005, .008 ); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color( .62, .68, .78 ) if not night else Color( .10, .11, .15 ); e.ambient_light_energy = 1.; e.tonemap_mode = Environment.TONE_MAPPER_AGX; e.tonemap_exposure = 1.1; e.ssao_enabled = true; e.ssao_radius = .4; e.ssao_intensity = 2.2; e.glow_enabled = night; var w := WorldEnvironment.new(); w.environment = e; get_root().add_child( w )
	if night: for x in [ -5., 6. ]: var l := OmniLight3D.new(); l.position = Vector3( x, 5.5, -2. + x * .5 ); l.light_color = Color( 1., .82, .58 ); l.light_energy = 14.; l.omni_range = 26.; l.omni_attenuation = 1.6; l.shadow_enabled = true; l.light_size = .15; get_root().add_child( l )
	else: var l := DirectionalLight3D.new(); l.rotation_degrees = Vector3( -42, 38, 0 ); l.light_energy = 2.6; l.light_color = Color( 1., .95, .88 ); l.shadow_enabled = true; l.directional_shadow_max_distance = 16; l.light_angular_distance = .6; get_root().add_child( l )
	RenderingServer.global_shader_parameter_set( "now", 0. ); aim()
func aim(): var c = cams[ ci ]; cam.look_at_from_position( Vector3( c[ 0 ], c[ 1 ], c[ 2 ] ), Vector3( c[ 3 ], c[ 4 ], c[ 5 ] ) ); cam.fov = c[ 6 ]
func _process( _d ):
	f += 1
	if f == 3: get_root().get_texture().get_image().save_png( out + "_%d.png" % ci ); ci += 1; f = 1; print( "shot at %d ms" % Time.get_ticks_msec() ); ( aim() if ci < cams.size() else quit() )
	return false
