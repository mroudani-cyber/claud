extends Node3D
var land: Land; var skies: Skies; var cam: Camera3D; var n := 0; var shots: Array = []; var args := {}; var scatter: Scatter; var grass: Grass; var places: Places
const Q := { tier = 2, reflect = 2, shadow = 2, ao = 1, gi = false, volume = false, bloom = true, reach = 1., near = 18., mid = 46., plants = 1., grass = 2 }
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): var s := a.split( "=" ); args[ s[ 0 ] ] = s[ 1 ] if s.size() > 1 else "1"
	if not ( args.has( "views" ) or args.has( "model" ) or args.has( "chars" ) or args.has( "pose" ) or args.has( "impostors" ) ): set_process( false ); var g := Game.new(); g.args = args; add_child( g ); return
	if args.has( "impostors" ): var b: Node = load( "res://scripts/impbake.gd" ).new(); add_child( b ); set_process( false ); b.run(); return
	if args.has( "model" ): show_model(); return
	if args.has( "chars" ): show_chars(); return
	if args.has( "pose" ): show_pose(); return
	var Q := Q.duplicate(); if args.has( "fast" ): Q.shadow = 1; Q.grass = 1; Q.near = 10.; Q.mid = 26.; Q.reflect = 1
	get_viewport().msaa_3d = int( args.get( "msaa", "0" ) ) as Viewport.MSAA
	land = Land.new(); add_child( land ); land.build( Q ); skies = Skies.new(); add_child( skies ); skies.quality( Q, RenderingServer.get_current_rendering_method() == "forward_plus" )
	RenderingServer.global_shader_parameter_set( "wind", Vector4( .95, .3, float( args.get( "wind", "4" ) ), 20 ) ); skies.hour = float( args.get( "hour", "15" ) ); skies.storm = float( args.get( "storm", "0" ) ); RenderingServer.global_shader_parameter_set( "wet", skies.storm )
	RenderingServer.global_shader_parameter_set( "hero", Vector3( 0, -500, 0 ) ); RenderingServer.global_shader_parameter_set( "mate", Vector3( 0, -500, 0 ) )
	places = Places.new(); add_child( places ); places.build(); scatter = Scatter.new(); add_child( scatter ); scatter.quality( Q ); grass = Grass.new(); add_child( grass ); grass.quality( Q )
	cam = Camera3D.new(); cam.far = 70000.; cam.near = .08; cam.fov = 62.; add_child( cam ); skies.put( 0., 5., 0. )
	for v in args.get( "views", "beach,lake,falls,air,sea" ).split( "," ): shots.append( v )
const V := { beach = [ [ 42, 2.0, 437 ], [ 0, 2.5, 380 ] ], lake = [ [ -29, 7.4, 34 ], [ -72, 12, 57 ] ], falls = [ [ 88, 38, -76 ], [ 71, 44, -114 ] ], air = [ [ 330, 190, 480 ], [ 5, 25, -10 ] ], sea = [ [ 60, 3, 480 ], [ 160, 1, 560 ] ], path = [ [ 60, 0, 300 ], [ 50, 6, 210 ] ], forest = [ [ -289, 0, 71 ], [ -260, 20, 60 ] ], cottage = [ [ 109, 23.2, -30 ], [ 117, 24.5, -48 ] ], camp = [ [ 38, 9.5, 159 ], [ 29, 9.3, 149 ] ], temple = [ [ -58, 10.2, 74 ], [ -78, 13, 60 ] ], jetty = [ [ -128, 2.6, 390 ], [ -136, 1.5, 412 ] ], meadow = [ [ 60, 0, 90 ], [ 90, 14, 40 ] ], bridge = [ [ 62, 21, -28 ], [ 71, 21, -39 ] ] }
func _process( dt: float ) -> void:
	if shots.is_empty(): get_tree().quit(); return
	var v: Array = V[ shots[ 0 ] ]; var p := Vector3( v[ 0 ][ 0 ], v[ 0 ][ 1 ], v[ 0 ][ 2 ] ); p.y = maxf( p.y, maxf( Land.height( p.x, p.z ), Land.fresh( p.x, p.z ) ) + 1.7 ); cam.position = p; cam.look_at( Vector3( v[ 1 ][ 0 ], v[ 1 ][ 1 ], v[ 1 ][ 2 ] ) ); land.tick = 0.; land.follow( p, dt, 1. ); scatter.follow( p, n == 0 ); grass.follow( p ); n += 1
	if n == 3: get_viewport().get_texture().get_image().save_png( OS.get_environment( "OUT" ) + "/%s.png" % shots[ 0 ] ); print( shots[ 0 ], " prims ", Performance.get_monitor( Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME ), " draws ", Performance.get_monitor( Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME ) ); shots.pop_front(); n = 0

func show_model() -> void:  # model=broad_L0,fir_a_L1 dist=20 : look at single models under the game's own light
	land = Land.new(); add_child( land ); var g := RenderingServer; land.build( Q ); land.visible = false; skies = Skies.new(); add_child( skies ); skies.quality( Q, true ); skies.hour = float( args.get( "hour", "14" ) ); skies.put( 0., 3., 0. ); g.global_shader_parameter_set( "wind", Vector4( .95, .3, float( args.get( "wind", "2" ) ), 20 ) ); g.global_shader_parameter_set( "hero", Vector3( 0, -500, 0 ) ); g.global_shader_parameter_set( "mate", Vector3( 0, -500, 0 ) )
	var x := 0.; var H := 1.; var F := MeshInstance3D.new(); F.mesh = PlaneMesh.new(); F.mesh.size = Vector2( 400, 400 ); var fm := StandardMaterial3D.new(); fm.albedo_color = Color( .18, .17, .15 ); F.material_override = fm; add_child( F ); F.position.y = 300.
	for k: String in args.model.split( "," ):
		var name_ := k; var file := k.left( k.rfind( "_" ) ); var M := Scatter.glb( "res://models/%s.glb" % file ); var m: ArrayMesh = M[ name_ ].duplicate(); for s in m.get_surface_count(): m.surface_set_material( s, Mats.scan( m.surface_get_material( s ).resource_name, Vector2( 0, 1e5 ), true ) ); 
			
		var i := MeshInstance3D.new(); i.mesh = m; var b := m.get_aabb(); i.position = Vector3( x - b.position.x, 300., 0 ); x += b.size.x * 1.1; H = maxf( H, b.size.y ) if x > b.size.x * 1.2 else b.size.y; add_child( i )
	cam = Camera3D.new(); cam.fov = 40.; cam.far = 2000.; cam.near = .02; add_child( cam ); var d := maxf( x / 1.78, H ) * 1.55 + .1; cam.position = Vector3( x * .5, 300. + H * .55, d ); cam.look_at( Vector3( x * .5, 300. + H * .5, 0 ) ); set_process( false )
	for f in 8: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png( OS.get_environment( "OUT" ) + "/model.png" ); get_tree().quit()

func show_chars() -> void:  # chars=knight,wife clip=idle t=0.3 cams=full,face,back : the characters on the open meadow
	land = Land.new(); add_child( land ); land.build( Q ); skies = Skies.new(); add_child( skies ); skies.quality( Q, RenderingServer.get_current_rendering_method() == "forward_plus" ); skies.hour = float( args.get( "hour", "15" ) ); skies.put( 0., 3., 0. ); get_viewport().msaa_3d = int( args.get( "msaa", "2" ) ) as Viewport.MSAA
	var b := Vector3( 30, 0, 300 ); b.y = Land.height( b.x, b.z ); var yaw := float( args.get( "yaw", "0" ) ); var k := 0; var P: Array[ Vector3 ] = []; set_process( false )
	for who: String in args.chars.split( ",", false ):
		var m: Node3D = load( "res://chars/%s.glb" % who ).instantiate(); add_child( m ); m.position = b + Vector3( k * 1.3, 0, 0 ); m.position.y = Land.height( m.position.x, m.position.z ); P.append( m.position ); m.rotation.y = deg_to_rad( yaw ); Wardrobe.dress( m, who ); k += 1
		var ap: AnimationPlayer = m.find_children( "*", "AnimationPlayer", true, false )[ 0 ]; ap.play( args.get( "clip", "idle" ) ); ap.seek( float( args.get( "t", "0.3" ) ), true ); ap.pause()
		if args.has( "nohelm" ): for i: MeshInstance3D in m.find_children( "helm_*", "MeshInstance3D", true, false ): i.visible = false
	if args.has( "arms" ):
		var j := 0
		for w: String in args.arms.split( "," ): var m: Node3D = load( "res://chars/arm_%s.glb" % w ).instantiate(); Wardrobe.dress( m, "knight" ); add_child( m ); m.position = b + Vector3( ( j % 3 - 1 ) * .85, 1.75 - .7 * ( j / 3 ), 0 ); m.rotation = Vector3( 0, deg_to_rad( float( args.get( "ay", "90" ) ) ), 0 ); j += 1; P = [ b ]
	cam = Camera3D.new(); cam.near = .03; cam.far = 70000; add_child( cam ); land.follow( b, .1, 60. ); RenderingServer.global_shader_parameter_set( "hero", b )
	for v: String in args.get( "cams", "full" ).split( "," ):
		var c := P[ 0 ] if P.size() == 1 else ( P[ 0 ] + P[ 1 ] ) * .5; var fc := P[ int( args.get( "who", "0" ) ) ]
		match v:
			"full": cam.fov = 32.; cam.position = c + Vector3( 0, 1.35, 4.3 ); cam.look_at( c + Vector3( 0, .93, 0 ) )
			"side": cam.fov = 32.; cam.position = c + Vector3( 4., 1.35, 1.2 ); cam.look_at( c + Vector3( 0, .93, 0 ) )
			"back": cam.fov = 32.; cam.position = c + Vector3( -.8, 1.5, -4.3 ); cam.look_at( c + Vector3( 0, .93, 0 ) )
			"face": cam.fov = 24.; cam.position = fc + Vector3( .28, 1.66, 1.15 ); cam.look_at( fc + Vector3( 0, float( args.get( "fy", "1.62" ) ), 0 ) )
			"arms": cam.fov = 26.; cam.position = b + Vector3( 0, 1.5, 4. ); cam.look_at( b + Vector3( 0, 1.4, 0 ) )
			"bust": cam.fov = 32.; cam.position = fc + Vector3( .5, 1.55, 1.7 ); cam.look_at( fc + Vector3( 0, 1.32, 0 ) )
		for f in 3: await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png( OS.get_environment( "OUT" ) + "/%s_%s.png" % [ args.get( "tag", "c" ), v ] ); print( v, " prims ", Performance.get_monitor( Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME ) )
	get_tree().quit()

func show_pose() -> void:  # pose=1 mode=shotgun aim block v=x,z act=slash_a at=0.2 cams=.. : the knight handled by hand, no world needed
	land = Land.new(); add_child( land ); land.build( Q ); skies = Skies.new(); add_child( skies ); skies.quality( Q, RenderingServer.get_current_rendering_method() == "forward_plus" ); skies.hour = float( args.get( "hour", "15" ) ); skies.put( 0., 3., 0. ); get_viewport().msaa_3d = Viewport.MSAA_4X
	var b := Vector3( float( args.get( "x", "30" ) ), 0, float( args.get( "z", "300" ) ) ); b.y = Land.height( b.x, b.z ); set_process( false ); var who: String = args.get( "who", "knight" ); var k: Actor = Knight.new() if who == "knight" else Actor.new( who ); add_child( k ); k.position = b; var v := Vector3.ZERO
	if args.has( "v" ): var q: PackedStringArray = args.v.split( "," ); v = Vector3( float( q[ 0 ] ), 0, float( q[ 1 ] ) )
	if who == "knight": k.mode = args.get( "mode", "sword" ); k.in_hand = k.mode; k.shield_on = k.mode in [ "sword", "revolver", "torch" ]; k.aiming = args.has( "aim" ); k.blocking = args.has( "block" ); k.two = float( args.get( "two", "0" ) ); if args.has( "nohelm" ): k.set_helm( false )
	if args.has( "hat" ): var q: PackedStringArray = args.hat.split( "," ); k.STOW.helm[ 1 ] = Knight.E( Vector3( float( q[ 0 ] ), float( q[ 1 ] ), float( q[ 2 ] ) ), float( q[ 3 ] ), float( q[ 4 ] ), float( q[ 5 ] ) )
	k.rig.pitch = float( args.get( "pitch", "0" ) ); var at := float( args.get( "at", "0.8" ) ); var n := 70 + int( at * 60 ); var fire := int( args.get( "fire", "-1" ) ); await get_tree().physics_frame; await get_tree().physics_frame
	if args.has( "nosim" ): k.sims[ 0 ].active = false
	if args.has( "nocol" ): for q in k.sims[ 0 ].get_children(): q.queue_free()
	if args.has( "nocape" ): for i: MeshInstance3D in k.find_children( "*cape*", "MeshInstance3D", true, false ): i.visible = false
	if args.has( "hide" ): for i: MeshInstance3D in k.find_children( "*%s*" % args.hide, "MeshInstance3D", true, false ): i.visible = false; print( "hidden ", i.name )
	if args.has( "state" ): k.to_state( args.state ); k.rig.foot_w = 0. if args.state in [ "swim", "air" ] else 1.
	for i in n:
		if i == 70:
			if args.has( "act" ): k.act( args.act, 1., args.has( "upper" ) )
			if args.has( "load" ): k.load_t = 0.; k.shells = 2; k.loads = 9
			if args.has( "to" ): k.want( args.to )
			if args.has( "helmet" ): k.set_helm( args.helmet == "on" ); k.move_helm( args.helmet == "off" )
		if fire >= 0 and i == n - fire: k.fire_kick( 1. ); k.pump = 0. if args.has( "pump" ) else -1.
		k.vel = v; k.rig.aim_w = 1. if args.has( "aim" ) else 0.; k.locomotion( 1. / 60., v, 0. ); if who == "knight": k.handle( 1. / 60. )
		k.tick( 1. / 60. ); k.weather( 1. / 60., float( args.get( "rain", "0" ) ), 0., -999., 1. ); await get_tree().process_frame if i % 12 == 0 else get_tree().physics_frame
		if i % 12 != 0: k.sk.advance( 1. / 60. ) if k.sk.has_method( "advance" ) else null
	cam = Camera3D.new(); cam.near = .03; cam.far = 70000; add_child( cam ); land.follow( b, .1, 60. ); var a := deg_to_rad( float( args.get( "a", "25" ) ) ); var hh := float( args.get( "h", "1.35" ) ); var d := float( args.get( "d", "4.4" ) ); var ty := float( args.get( "ty", ".95" ) ); cam.fov = 30.; cam.position = b + Vector3( sin( a ) * d, hh, cos( a ) * d ); cam.look_at( b + Vector3( 0, ty, 0 ) )
	for f in 2: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png( OS.get_environment( "OUT" ) + "/%s.png" % args.get( "tag", "c" ) ); get_tree().quit()
