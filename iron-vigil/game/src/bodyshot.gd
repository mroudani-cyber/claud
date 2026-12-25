extends SceneTree
# bodyshot.gd : a fighter in a room, seen through his eyes and from outside.  -- out w h what time ...     what: eye | side | front | back | near ; do=... orders by time in DO="aim:.5,shoot:1,reload:2"
const Place := preload( "res://src/place.gd" ); const Fighter := preload( "res://src/fighter.gd" ); const Body := preload( "res://src/body.gd" )
var pl: Node3D; var me: Fighter; var cam: Camera3D; var env: Environment; var out := ""; var shots := []; var i := 0; var T := 0.; var orders := []; var wait := 0; var fixed := 1. / 60.; var room := "living"; var auto := false; var t0 := 0; var mode := ""
var stage := OS.get_environment( "STAGE" ) != ""
func set_stage( e: Environment ):  # a grey yard with one lamp: only to see how he moves
	e.background_color = Color( .30, .33, .37 ); e.ambient_light_color = Color( .7, .75, .85 ); e.ambient_light_energy = .7; e.ssao_enabled = false; e.glow_enabled = false; e.reflected_light_source = Environment.REFLECTION_SOURCE_BG; var sk := Sky.new(); sk.sky_material = ProceduralSkyMaterial.new(); sk.radiance_size = Sky.RADIANCE_SIZE_64; e.sky = sk; e.background_mode = Environment.BG_SKY; e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	var f := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2( 60, 60 ); f.mesh = pm; var sm := ShaderMaterial.new(); sm.shader = Shader.new(); sm.shader.code = "shader_type spatial; varying vec3 w; void vertex() { w = VERTEX; } void fragment() { vec2 g = abs( fract( w.xz * 2. ) - .5 ); ALBEDO = vec3( .22 ) * ( .55 + .45 * smoothstep( .47, .46, max( g.x, g.y ) ) ); ROUGHNESS = .9; }"; f.material_override = sm; pl.add_child( f ); var d := DirectionalLight3D.new(); d.rotation_degrees = Vector3( -50, 35, 0 ); d.shadow_enabled = true; d.light_energy = 1.6; d.directional_shadow_max_distance = 7.; d.shadow_normal_bias = 1.6; d.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; pl.add_child( d ); RenderingServer.directional_shadow_atlas_set_size( 4096, true ); get_root().positional_shadow_atlas_size = 512
func _initialize():
	var a := OS.get_cmdline_user_args(); out = a[ 0 ]; get_root().size = Vector2i( int( a[ 1 ] ), int( a[ 2 ] ) ); for k in range( 3, a.size(), 2 ): shots.append( [ a[ k ], float( a[ k + 1 ] ) ] )
	pl = Node3D.new() if stage else Place.new(); get_root().add_child( pl ); if not stage: pl.build( "vik1" ); pl.mirrors()
	cam = Camera3D.new(); get_root().add_child( cam ); cam.near = .02; cam.far = 200.; cam.current = true; cam.keep_aspect = Camera3D.KEEP_HEIGHT
	var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color( .004, .005, .007 ); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color.BLACK; e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED; e.tonemap_mode = Environment.TONE_MAPPER_AGX; e.tonemap_white = 8.; e.ssao_enabled = true; e.ssao_radius = .35; e.ssao_intensity = 1.6; e.ssao_light_affect = .15; e.ssao_ao_channel_affect = 0.; e.glow_enabled = true; e.glow_intensity = .16; e.glow_hdr_threshold = 1.2; if stage: set_stage( e )
	env = e; var w := WorldEnvironment.new(); w.environment = e; get_root().add_child( w )
	me = Fighter.new(); var p := ( OS.get_environment( "AT" ) if OS.get_environment( "AT" ) != "" else "3.4,3.6,205" ).split_floats( "," ); me.setup( OS.get_environment( "WHO" ) if OS.has_environment( "WHO" ) else "vigil", pl, [ "rifle", "pistol" ], OS.get_environment( "OUT" ) == "" ); me.pos = Vector3( p[ 0 ], .012, p[ 1 ] ); me.yaw = p[ 2 ]; me.ayaw = p[ 2 ]; if stage: me.pos = Vector3( 0, 0, 0 ); me.yaw = 0.; me.ayaw = 0.; me.body.far( OS.get_environment( "FAR" ) != "" )
	else: me.light( pl.room_light( room ) )
	for o in OS.get_environment( "DO" ).split( ",", false ): var q := o.split( ":" ); orders.append( [ float( q[ 1 ] ), q[ 0 ], float( q[ 2 ] ) if q.size() > 2 else 0. ] )
const Scope := preload( "res://src/scope.gd" ); var scope: Scope
func N_() -> Transform3D: return me.body.node.global_transform * me.tg
func tick( dt: float ):
	Body.by_hand = true; Body.clock += dt
	while not orders.is_empty() and T >= orders[ 0 ][ 0 ]:
		var o: Array = orders.pop_front(); var x: float = o[ 2 ]
		match o[ 1 ]:
			"nvg": me.body.nv = 1.
			"aim": me.aiming = true
			"rest": me.aiming = false
			"shoot": me.shoot()
			"auto": auto = x > 0.; me.trigger = auto
			"reload": me.reload()
			"empty": me.gun.rounds = 1
			"swap": me.swap( "pistol" if x < .5 else "rifle" )
			"walk": me.vel = Basis( Vector3.UP, deg_to_rad( me.yaw ) ) * Vector3( 0, 0, x )
			"side": me.vel = Basis( Vector3.UP, deg_to_rad( me.yaw ) ) * Vector3( x, 0, 0 )
			"sprint": me.sprint = x > 0.; me.vel = Basis( Vector3.UP, deg_to_rad( me.yaw ) ) * Vector3( 0, 0, x )
			"crouch": me.crouch = x
			"lean": me.lean = x
			"pitch": me.pitch = x; me.apitch = x
			"low": me.low = x
			"turn": mode = "turn"
	if auto: me.shoot()
	if mode == "turn": me.yaw += 60. * dt; me.ayaw = me.yaw
	if OS.get_environment( "GO" ) != "": me.pos += me.vel * dt
	me.update( dt ); T += dt
func _process( _d ):
	if wait > 0:
		wait -= 1
		if wait == 0: get_root().get_texture().get_image().save_png( "%s_%d.png" % [ out, i ] ); print( "shot %d t %.2f, %d ms a step" % [ i, T, t0 ] ); i += 1
		return false
	if i >= shots.size(): quit(); return true
	var u := Time.get_ticks_usec(); var n := 0
	while T < shots[ i ][ 1 ]: tick( fixed ); n += 1
	if n > 0: t0 = int( ( Time.get_ticks_usec() - u ) / 1000. / n )
	if OS.get_environment( "OUT" ) == "":
		if scope == null: scope = Scope.new(); scope.setup( pl, cam, env )
		scope.step( me, .2 ); scope.step( me, .2 ); scope.vpo.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	Body.flush(); var c := me.pos + Vector3( 0, 1.05, 0 ); var B := Basis( Vector3.UP, deg_to_rad( me.yaw ) ); var f: String = shots[ i ][ 0 ]; cam.fov = 52.
	match f:
		"eye": cam.global_transform = me.eye * Transform3D( Basis( Vector3.UP, PI ), Vector3.ZERO ); cam.fov = lerpf( 60., 47., me.aim )
		"front": cam.look_at_from_position( c + B * Vector3( .5, .3, 2.4 ), c )
		"side": cam.look_at_from_position( c + B * Vector3( 2.3, .2, .6 ), c )
		"right": cam.look_at_from_position( c + B * Vector3( -2.3, .2, .6 ), c )
		"back": cam.look_at_from_position( c + B * Vector3( .8, .6, -2.2 ), c )
		"near": cam.look_at_from_position( c + B * Vector3( -.75, .72, .85 ), c + B * Vector3( -.05, .42, .3 ) )
		"hr": var q := N_() * Vector3( 0, -.07, -.02 ); cam.look_at_from_position( q + B * Vector3( -.42, .10, .12 ), q ); cam.fov = 38.
		"hl": var q := N_() * Vector3( 0, -.03, .24 ); cam.look_at_from_position( q + B * Vector3( .46, .10, .05 ), q ); cam.fov = 42.
		"hu": var q := N_() * Vector3( 0, -.03, .12 ); cam.look_at_from_position( q + B * Vector3( .12, .62, -.25 ), q ); cam.fov = 46.
		"hip": cam.look_at_from_position( c + B * Vector3( -.45, .15, .95 ), c + B * Vector3( 0, -.22, .05 ) ); cam.fov = 40.
		"hipb": cam.look_at_from_position( c + B * Vector3( .5, .1, -1. ), c + B * Vector3( 0, -.22, .05 ) ); cam.fov = 40.
		"nape": cam.look_at_from_position( c + B * Vector3( -.45, .85, -.75 ), c + B * Vector3( -.10, .40, -.05 ) ); cam.fov = 40.
		"nearl": cam.look_at_from_position( c + B * Vector3( .85, .62, .85 ), c + B * Vector3( -.02, .42, .3 ) )
	env.tonemap_exposure = 1. if stage else pl.meter( cam.global_transform ) * 1.1; wait = ( 3 if stage else 10 ) if i == 0 else ( 1 if stage else 3 ); print( "at %.1f s" % ( Time.get_ticks_msec() / 1000. ) ); return false
