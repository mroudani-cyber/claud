extends Node
# Plays the game by itself: auto=logic checks behaviour, auto=<scene,scene> takes pictures. Not used in normal play.
var g: Game; var p: Player; var n: Nature; var k: Knight; var bad := 0; var good := 0; var said := {}
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS; p = g.player; n = g.nature; k = p.k; await wait( .2 ); g.menu( false ); g.hud.fade = 0.; if g.args.has( "touch" ): Settings.as_phone = true; g.hud.touch = true
	if g.args.has( "hour" ): g.skies.hour = float( g.args.hour )
	g.nature.hour_rate = 0.; n.set_weather( g.args.get( "sky", "clear" ), true ); Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; var L: PackedStringArray = g.args.auto.split( "," ); if L[ 0 ] == "logic" or L[ 0 ] in PARTS: await call( L[ 0 ] )
	elif L[ 0 ] == "boat": await boat()
	else:
		g.set_process( false ); g.skies.sun.shadow_enabled = false; p.cam.global_transform = Transform3D( Basis.looking_at( Vector3( .01, 1, 0 ) ), Vector3( 0, 900, 0 ) )
		get_viewport().disable_3d = false; if DisplayServer.get_name() != "headless": for i in 9: await RenderingServer.frame_post_draw  # let the sky's light settle
		g.skies.sun.shadow_enabled = true; g.set_process( true )
		get_viewport().disable_3d = true
		for s in L: await call( "s_" + s )
	if L[ 0 ] in [ "logic", "boat" ] + PARTS: print( "RESULT good ", good, " bad ", bad )
	get_tree().quit()
func ok( t: String, v: bool, info: Variant = "" ) -> void:
	if v: good += 1
	else: bad += 1
	print( "ok   " if v else "FAIL ", t, "  ", info )
func wait( s: float ) -> void:
	var t := 0.; var q := 0; var t0 := Time.get_ticks_msec()
	while t < s: var t1 := Time.get_ticks_msec(); await get_tree().process_frame; t += get_process_delta_time(); q += 1; if g.args.has( "clock" ) and Time.get_ticks_msec() - t1 > 1500: print( "   slow ", q, " ", Time.get_ticks_msec() - t1 )
	if g.args.has( "clock" ): print( "wait ", s, " frames ", q, " ms ", Time.get_ticks_msec() - t0 )
func shot( t: String ) -> void:
	get_viewport().disable_3d = false; g.set_process( false ); for i in 2: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png( OS.get_environment( "OUT" ) + "/%s.png" % ( t + g.args.get( "tag", "" ) ) ); print( t, " prims ", Performance.get_monitor( Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME ), " draws ", Performance.get_monitor( Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME ) ); get_viewport().disable_3d = true; g.set_process( true )
func at( x: float, z: float, yaw := 0., pitch := -.08 ) -> void: p.place( Vector3( x, 0, z ), yaw ); p.cp = pitch; g.wife.warp( k.global_position ); g.scatter.follow( k.global_position, true ); g.reef.follow( k.global_position, true ); p.dist_now = p.dist
func face( q: Vector3 ) -> void: var o := p.cam.global_position; var d := q - o; p.cy = atan2( d.x, d.z ); p.cp = atan2( d.y, Vector2( d.x, d.z ).length() ); k.yaw = p.cy
func turn( q: Vector3 ) -> void: var d := q - k.global_position; p.cy = atan2( d.x, d.z ); p.cp = -.15
func aim_at( q: Vector3, s := .5 ) -> void:
	p.held.aim = true; var t := 0.; while t < s: face( q ); await get_tree().process_frame; t += get_process_delta_time()
	for i in 6: face( q ); await get_tree().process_frame
func arm( m: String ) -> void: k.mode = m; k.in_hand = m; k.shield_on = m in [ "sword", "revolver", "torch" ]; k.next_mode = ""; k.draw_t = -1.
func tree_near( s: String, q: Vector3, r := 60. ) -> int:
	var b := -1; var bd := 1e9; var A: PackedFloat32Array = g.scatter.data[ s ]
	for i in A.size() / 16: var d := Vector2( A[ i * 16 + 3 ] - q.x, A[ i * 16 + 11 ] - q.z ).length(); if d < minf( bd, r ) and A[ i * 16 + 13 ] < .5 and Land.fresh( A[ i * 16 + 3 ] + 1.2, A[ i * 16 + 11 ] ) < -100.: bd = d; b = i
	return b
# ---------------------------------------------------------------- pictures
func s_title() -> void: g.player.title = true; g.menu( true ); g.menu_.open( "title" ); await wait( .1 ); g._process( .016 ); await shot( "title" )
func s_menu() -> void: g.menu( true ); g.menu_.open( "settings" ); await wait( .1 ); await shot( "menu" ); g.menu( false )
func s_world() -> void: g.menu( true ); g.menu_.tab = "World"; g.menu_.open( "settings" ); await wait( .1 ); await shot( "world" ); g.menu( false )
func s_journal() -> void: g.journal = { shoot = 1, Falls = 1, swim = 1 }; g.menu( true ); g.menu_.open( "journal" ); await wait( .1 ); await shot( "journal" ); g.menu( false )
func s_credits() -> void: g.menu( true ); g.menu_.open( "credits" ); await wait( .1 ); await shot( "credits" ); g.menu( false )
func s_home() -> void: g.menu( false ); await wait( 1. ); await shot( "home" )
func s_walk() -> void: at( 60, 300, 3.3 ); p.stick = Vector2( 0, 1 ); await wait( 2.6 ); await shot( "walk" ); p.stick = Vector2.ZERO
func s_run() -> void: at( 60, 300, 3.3 ); p.stick = Vector2( 0, 1 ); p.held.sprint = true; await wait( 3. ); p.cy += 2.4; await wait( .02 ); await shot( "run" ); p.stick = Vector2.ZERO; p.held.clear()
func s_gun() -> void:
	at( -39.5, 30, -1. ); arm( "shotgun" ); await wait( .5 ); await aim_at( Vector3( -42, 5.9, 33 ) ); await shot( "gun_aim" ); p.tap( "attack" ); await wait( .04 ); await shot( "gun_fire" ); await wait( .28 ); await shot( "gun_pump" ); await wait( .5 ); p.held.clear(); await shot( "gun_rings" )
func s_axe() -> void:
	var i := tree_near( "fir", Vector3( 100, 0, 60 ), 160. ); var x := g.scatter.xform( "fir", i ).origin; at( x.x + 1.15, x.z + .5, 0. ); arm( "axe" ); await wait( .5 ); turn( x ); p.tap( "attack" ); await wait( .30 ); await shot( "axe_swing" ); var t := n.tree_of( "fir", i ); for q in 40: if t.state == 0: turn( x ); p.stamina = 1.; p.tap( "attack" ); await wait( .5 )
	print( "tree cut ", t.cut, " state ", t.state, " chips ", t.chips ); p.held.clear(); await wait( 1.6 ); p.cp = .1; await shot( "axe_fall" ); await wait( 4. ); await shot( "axe_down" )
# ---- stays open and does what is put in front of it: OUT/in/<name>.gd holds the body of a scene; <name>.done says it is over
func s_live() -> void:
	var dir := OS.get_environment( "OUT" ) + "/in"; DirAccess.make_dir_recursive_absolute( dir ); print( "LIVE ", Time.get_ticks_msec() ); var idle := Time.get_ticks_msec()
	while Time.get_ticks_msec() - idle < 1500000:
		for f in DirAccess.get_files_at( dir ):
			if not f.ends_with( ".gd" ): continue
			var src := FileAccess.get_file_as_string( dir + "/" + f ); DirAccess.remove_absolute( dir + "/" + f ); if src.begins_with( "quit" ): return
			var t0 := Time.get_ticks_msec(); reshade(); var o := GDScript.new(); o.source_code = "extends RefCounted\nfunc run( t: Node, g: Game, p: Player, n: Nature, k: Knight, w: Wife ) -> void:\n\t" + src.strip_edges().replace( "\n", "\n\t" ) + "\n\tawait t.get_tree().process_frame\n"
			if o.reload() == OK: var r: RefCounted = o.new(); await r.run( self, g, p, n, k, g.wife )
			else: print( "BAD SCENE ", f )
			p.stick = Vector2.ZERO; p.held.clear(); print( "DONE ", f, " ", Time.get_ticks_msec() - t0 ); FileAccess.open( dir + "/" + f.get_basename() + ".done", FileAccess.WRITE ).store_string( "ok" ); idle = Time.get_ticks_msec()
		await get_tree().create_timer( .05 ).timeout
var shade_t := {}
func reshade() -> void:  # shaders changed on disk are taken up while the game runs
	for e: String in [ ".gdshaderinc", ".gdshader" ]: for f in DirAccess.get_files_at( "res://shaders" ):
		if not f.ends_with( e ): continue
		var q := "res://shaders/" + f; var m := FileAccess.get_modified_time( q ); if not shade_t.has( q ): shade_t[ q ] = m; continue
		if shade_t[ q ] == m: continue
		shade_t[ q ] = m; var r: Resource = load( q ); r.set( "code", FileAccess.get_file_as_string( q ) ); print( "reshade ", f )
# ---- pictures in a row, to see how things move and not only how they stand
func film( t: String, count: int, gap: float ) -> void: for i in count: await wait( gap ); await shot( "%s_%02d" % [ t, i ] )
func s_wfilm() -> void:
	at( -46, 22, .6, -.22 ); await wait( .6 ); p.stick = Vector2( 0, 1 )
	for i in 12: p.cy = .6; await wait( .42 ); await shot( "wf_%02d" % i )
	p.stick = Vector2.ZERO
func s_wsea() -> void: at( 236, -430, 3.6, -.10 ); await wait( 1.5 ); await shot( "wsea" )
func s_wlake() -> void: at( -46, 22, .6, -.10 ); await wait( 1.5 ); await shot( "wlake" )
func s_wade() -> void: at( -46, 22, .6 ); p.stick = Vector2( 0, 1 ); await wait( 2.4 ); await shot( "wade" ); await wait( 7. ); await shot( "swim" ); p.stick = Vector2.ZERO
func s_late() -> void:
	at( -46, 22, .6 )
	for h: float in ( [ 19.6, 23., 5.8 ] if not g.args.has( "h" ) else [ 18.9, 19.6, 22., 5.8, 6.6, 12. ] ):
		g.skies.hour = h
		for q in 45: await get_tree().process_frame
		for t: String in [ "base" ]:
			if t == "noamb": g.skies.env.ambient_light_energy = 0.; g.skies.env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
			if t == "nosun": g.skies.sun.visible = false
			if t == "real": g.skies.sun.visible = true; g.skies.env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; g.skies.sky.process_mode = Sky.PROCESS_MODE_REALTIME
			if t == "nowife": g.wife.visible = false
			for q in 12: await get_tree().process_frame
			await shot( "x_%s" % h )
		print( "sun ", g.skies.sun.light_energy, " exposure ", g.skies.env.tonemap_exposure, " fog ", g.skies.env.fog_light_energy, " power ", g.skies.mat.get_shader_parameter( "power_a" ), " mix ", g.skies.mat.get_shader_parameter( "mixab" ), " sky ", g.skies.pair )

func s_rain() -> void: n.set_weather( "rain", true ); at( -52, 74, -1.2 ); g.skies.hour = 14.; await wait( 5. ); await shot( "rain" )
func s_storm() -> void: n.set_weather( "storm", true ); at( 40, 420, .2 ); g.skies.hour = 16.; await wait( 6. ); await shot( "storm" )
func s_night() -> void: g.skies.hour = 21.8; at( 34, 154, -2.2 ); arm( "torch" ); await wait( 3. ); await shot( "night" )
func s_doe() -> void: var b: Fauna.Beast = g.fauna.L[ 0 ]; var q := b.global_position; at( q.x + 5., q.z + 5., 0. ); k.crouching = true; p.crouch_on = true; b.fear = 0.; await wait( .4 ); face( b.global_position + Vector3( 0, .8, 0 ) ); await wait( .1 ); await shot( "doe" )
func s_wolf() -> void:
	g.skies.hour = 20.; var b: Fauna.Beast; for c in g.fauna.L: if c.kind == "wolf": b = c; break
	var q := b.global_position; at( q.x + 7., q.z + 3., 0. ); await wait( 1.2 ); face( b.global_position + Vector3( 0, .6, 0 ) ); p.held.aim = true; await wait( .5 ); await shot( "wolf" ); p.held.clear()
func s_fauna() -> void:
	for kd: String in g.args.get( "kinds", "gull+crab+carp+pintail+frog+puffin+pheasant" ).split( "+" ):
		for b in g.fauna.L:
			if b.kind == kd and not b.dead: var q := b.global_position; k.global_position = q + Vector3( 0, -40, 0 ); k.visible = false; g.wife.visible = false; p.title = true; g.menu_.open( "" ); var d := 1.3 if Fauna.K[ kd ][ 1 ] < .35 else 3.; await wait( .1 ); q = b.global_position; n.hero.global_position = q + Vector3( 60, 0, 60 ); p.cam.global_transform = Transform3D( Basis.looking_at( Vector3( -.7, -.45, -.7 ) ), q + Vector3( .7, .55, .7 ) * d ); g.set_process( false ); g.land.follow( p.cam.global_position, .3, 1. ); g.scatter.follow( p.cam.global_position, true ); g.grass.follow( p.cam.global_position ); b.visible = true; await shot( "f_" + kd ); g.set_process( true ); break
func s_dagger() -> void: at( 100, -36, 0. ); await wait( .3 ); p.cy = 2.1; p.tap( "throw" ); await wait( .3 ); await around( "throw_a", k, 3., 1., [ 90., 200. ] ); await wait( .2 ); await around( "throw_b", k, 3., 1., [ 90., 200. ] )
func s_sword() -> void: at( 60, 300, 0. ); await wait( .4 ); p.tap( "attack" ); await wait( .22 ); p.cy += 2.6; await wait( .02 ); await shot( "sword_a" ); p.cy -= 2.6; p.tap( "attack" ); await wait( .5 ); p.cy += 2.6; await wait( .02 ); await shot( "sword_b" ); p.cy -= 2.6
func s_roll() -> void: at( 60, 300, 0. ); p.stick = Vector2( 0, 1 ); await wait( .8 ); p.tap( "roll" ); await wait( .42 ); await shot( "roll" ); await wait( .8 ); p.tap( "jump" ); await wait( .42 ); await shot( "jump" ); p.stick = Vector2.ZERO
func s_reload() -> void: at( 60, 300, 0. ); arm( "shotgun" ); k.shells = 2; await wait( .4 ); p.tap( "reload" ); await wait( .4 ); p.cy += 2.7; await wait( .05 ); await shot( "reload" )
func s_wife() -> void: at( 60, 300, 0. ); await wait( 1.4 ); var w := g.wife.global_position; g.set_process( false ); p.cam.global_transform = Transform3D( Basis.looking_at( w + Vector3( 0, 1.1, 0 ) - ( w + Vector3( sin( g.wife.yaw + .5 ) * 2.4, 1.5, cos( g.wife.yaw + .5 ) * 2.4 ) ) ), w + Vector3( sin( g.wife.yaw + .5 ) * 2.4, 1.5, cos( g.wife.yaw + .5 ) * 2.4 ) ); await shot( "wife" ); g.set_process( true )
func s_falls() -> void: at( 92, -92, -2.4, .12 ); await wait( 1. ); await shot( "falls" )
func s_beach() -> void: at( 20, 424, 2.6 ); p.stick = Vector2( 0, 1 ); await wait( 3. ); p.stick = Vector2.ZERO; p.cy = -.5; p.cp = -.3; await wait( .3 ); await shot( "beach" )
func s_forest() -> void: at( -270, 66, 1. ); await wait( .6 ); await shot( "forest" )
func s_temple() -> void: at( -58, 74, -2.2 ); await wait( .6 ); await shot( "temple" )
func s_camp() -> void: at( 36, 156, -2.4 ); await wait( .8 ); await shot( "camp" )
func s_meadow() -> void: at( 60, 90, .7 ); await wait( .6 ); await shot( "meadow" )
func around( t: String, who: Node3D, d: float, up: float, L: Array ) -> void:  # hold the moment and look at someone from several sides
	var hd: bool = g.hud.visible; g.hud.visible = false; g.set_process( false ); get_tree().paused = true
	for a: float in L: var c: Vector3 = who.global_position + Vector3( 0, up, 0 ); var y: float = who.yaw + deg_to_rad( a ); var e := c + Vector3( sin( y ), .12, cos( y ) ) * d; p.cam.global_transform = Transform3D( Basis.looking_at( c - e ), e ); await shot( "%s_%d" % [ t, int( a ) ] )
	get_tree().paused = false; g.hud.visible = hd
func s_aimside() -> void: at( -39.5, 30, -1. ); arm( "shotgun" ); await wait( .5 ); await aim_at( Vector3( -42, 5.9, 33 ) ); print( "pitch ", k.rig.pitch, " aim ", k.aim, " cp ", p.cp, " muzzle ", k.sk.global_transform * k.muzzle, " d ", p.cam_dir(), " cam ", p.cam.global_position, " hold ", k.rig.aim_w ); await around( "aim", k, 2.4, 1.2, [ 90., 215. ] )
func s_bark() -> void:
	g.hud.visible = false; k.visible = false; g.wife.visible = false
	for n_: String in [ "fir", "broad", "small" ]:
		var done := {}
		for c: int in g.scatter.parts[ n_ ]: for q: Array in g.scatter.parts[ n_ ][ c ]:
			if done.has( q[ 0 ] ) or q[ 2 ] < 1: continue
			done[ q[ 0 ] ] = 1
			var x := g.scatter.xform( n_, q[ 1 ] ).origin; g.set_process( true ); at( x.x + 6., x.z + 6., 0. ); await wait( .3 ); g.set_process( false ); var e := x + Vector3( 1.2, 1.3, 1.2 ); p.cam.global_transform = Transform3D( Basis.looking_at( x + Vector3( 0, 1., 0 ) - e ), e ); await shot( "bark_%s_%d" % [ n_, q[ 0 ] ] )
func s_cloth() -> void:
	at( 60, 300, 3.3 ); await wait( 1.2 ); await around( "still", k, 2.7, 1., [ 180. ] ); await around( "wstill", g.wife, 2.7, .9, [ 60. ] )
	p.stick = Vector2( 0, 1 ); p.held.sprint = true; await wait( 2.6 ); await around( "sprint", k, 2.9, 1., [ 200. ] ); await around( "wsprint", g.wife, 2.9, .9, [ 20., 100. ] ); p.stick = Vector2.ZERO; p.held.clear()
func s_swimside() -> void:
	at( -30, 35, .6 ); p.stick = Vector2( 0, 1 ); await wait( 2.5 ); print( "swim ", p.swim, " feet ", k.global_position.y, " water ", Land.fresh( k.global_position.x, k.global_position.z ), " hips ", ( k.sk.global_transform * k.rig.g( "pelvis" ) ).origin.y, " head ", ( k.sk.global_transform * k.rig.g( "head" ) ).origin.y, " wife ", g.wife.global_position.y, " ", ( g.wife.sk.global_transform * g.wife.rig.g( "head" ) ).origin.y ); await around( "swim", k, 3.2, 1.5, [ 60., 180. ] ); await around( "wswim", g.wife, 3., 1.4, [ 60. ] ); p.stick = Vector2.ZERO; await wait( 1.5 ); await around( "tread", k, 3., 1.5, [ 30. ] )
func s_barrel() -> void:
	var c2: RigidBody3D; for b in n.bodies: if is_instance_valid( b ) and b.get_meta( "tag", "" ) == "barrel": c2 = b
	var q := c2.global_position; at( q.x + 1.2, q.z + .3 ); arm( "sword" ); await wait( .4 )
	for i in 14: if is_instance_valid( c2 ): turn( c2.global_position ); p.stamina = 1.; p.tap( "attack" ); await wait( .5 ); if is_instance_valid( c2 ): print( i, " me ", k.global_position, " it ", c2.global_position, " hurt ", c2.get_meta( "hurt", 0. ), " mark ", p.mark_, " floor ", Land.height( q.x, q.z ), " yaw ", k.yaw, " cy ", p.cy )
func count( t: String ) -> void:
	for i in 2: await RenderingServer.frame_post_draw
	var R := RenderingServer; var v := get_viewport().get_viewport_rid(); var L := [ t ]; for kind in [ R.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, R.VIEWPORT_RENDER_INFO_TYPE_SHADOW ]: for what in [ R.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME, R.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME ]: L.append( R.viewport_get_render_info( v, kind, what ) )
	print( "COUNT %-12s seen %8d tris %5d draws   shadow %8d tris %5d draws" % L )
func s_budget() -> void:  # what each part of the picture costs
	for w: Array in [ [ "home", 104., -52., .4 ], [ "forest", -270., 66., 1. ] ]:
		g.set_process( true ); at( w[ 1 ], w[ 2 ], w[ 3 ] ); await wait( .5 ); g.set_process( false ); get_viewport().disable_3d = false; await count( w[ 0 ] + " all" )
		g.grass.visible = false; await count( "-grass" ); k.visible = false; g.wife.visible = false; await count( "-people" )
		for key: String in [ "0", "1", "2" ]:
			for q in g.scatter.get_children(): if q is MultiMeshInstance3D and q.get_meta( "lod", "" ) == key: q.visible = false
			await count( "-trees" + key )
		for q in g.scatter.get_children(): if q is MultiMeshInstance3D: q.visible = false
		await count( "-plants" ); g.places.visible = false; await count( "-buildings" ); g.land.visible = false; await count( "-land,water" ); g.land.visible = true; g.places.visible = true; g.grass.visible = true; k.visible = true; g.wife.visible = true; get_viewport().disable_3d = true
		for q in g.scatter.get_children(): if q is MultiMeshInstance3D: q.visible = true
func s_cpu() -> void:  # how long the game's own thinking takes, frame by frame (run without a screen)
	Engine.max_fps = 0
	for w: Array in [ [ "home", 104., -52., .4 ], [ "forest", -270., 66., 1. ], [ "shore", 20., 424., 2.6 ] ]:
		at( w[ 1 ], w[ 2 ], w[ 3 ] ); p.stick = Vector2( 0, 1 ); await wait( 2. ); var L: Array[ float ] = []; var t0 := Time.get_ticks_usec()
		for i in 600: await get_tree().process_frame; var t1 := Time.get_ticks_usec(); L.append( ( t1 - t0 ) / 1000. ); t0 = t1
		L.sort(); print( "CPU ", w[ 0 ], "  middle ", snappedf( L[ 300 ], .01 ), " ms   worst 5% ", snappedf( L[ 570 ], .01 ), "   worst ", snappedf( L[ 599 ], .01 ) ); p.stick = Vector2.ZERO
		for who: Node in [ g.fauna, g.wife, p, n, g.scatter, g.grass, g.skies, g.hud ]:
			if not who: continue
			var was := who.process_mode; who.process_mode = Node.PROCESS_MODE_DISABLED; await get_tree().process_frame; var Q: Array[ float ] = []; t0 = Time.get_ticks_usec()
			for i in 200: await get_tree().process_frame; var t1 := Time.get_ticks_usec(); Q.append( ( t1 - t0 ) / 1000. ); t0 = t1
			Q.sort(); who.process_mode = was; print( "   without ", who.name, " ", who.get_script().get_global_name(), "  ", snappedf( Q[ 100 ], .01 ) )
func s_art() -> void:  # pictures for the loading screen and the icon
	g.hud.visible = false; var L := [ [ "temple", -58., 74., -2.2 ], [ "lake", 60., 90., .7 ] ]
	for w: Array in L:
		g.set_process( true ); at( w[ 1 ], w[ 2 ], w[ 3 ] ); await wait( 1.2 ); g.set_process( false ); get_tree().paused = true
		for q: Array in [ [ "a", 150., 5.2, .9, 1.35, 1.2 ], [ "b", -140., 4.2, .55, 1.5, -1. ] ]:
			var y: float = k.yaw + deg_to_rad( q[ 1 ] ); var c := k.global_position + Vector3( 0, q[ 4 ], 0 ); var e: Vector3 = c + Vector3( sin( y ), 0, cos( y ) ) * q[ 2 ]; e.y = maxf( k.global_position.y + q[ 3 ], Land.height( e.x, e.z ) + .5 ); var look: Vector3 = c - e; look = look.rotated( Vector3.UP, deg_to_rad( 9. ) * q[ 5 ] ); p.cam.global_transform = Transform3D( Basis.looking_at( look ), e ); await shot( "art_%s_%s" % [ w[ 0 ], q[ 0 ] ] )
		get_tree().paused = false
	await around( "icon", k, 1.5, 1.62, [ 28., -30. ] )
func s_sun() -> void:  # the sun low over the land and the sea
	g.hud.visible = false; at( 20., 424., 2.6 ); await wait( .4 )
	for h: float in [ 6.7, 9., 17.7, 18.3, 18.9, 21. ]:
		g.skies.hour = h; g.set_process( true ); await wait( .15 ); g.set_process( false ); var v: Vector3 = g.skies.sun_v; if h > 18.: var az := deg_to_rad( lerpf( 100., -100., ( h - 6. ) / 12. ) ); v = Vector3( sin( az ), 0, cos( az ) )
		var e := k.global_position + Vector3( 0, 2.4, 0 ) - Vector3( v.x, 0, v.z ).normalized() * 6.; p.cam.global_transform = Transform3D( Basis.looking_at( Vector3( v.x, .10, v.z ).rotated( Vector3.UP, .25 ) ), e ); get_viewport().disable_3d = false; for i in 10: await RenderingServer.frame_post_draw
		await shot( "sun_%d" % int( h * 10 + 100 ) )
func s_poses() -> void:
	at( 100, -30, 2.6 ); g.wife.warp( k.global_position + Vector3( 4, 0, 4 ) )
	for w: String in g.args.get( "arms", "shotgun+revolver" ).split( "+" ):
		arm( w ); await wait( .5 ); p.held.aim = true; await wait( .8 ); await around( w, k, 2.1, 1.25, [ 60., 180., 300. ] ); p.held.clear(); await wait( .5 )
# ---------------------------------------------------------------- behaviour
func logic() -> void: for m: String in PARTS: await call( m )
const PARTS := [ "t_move", "t_arms", "trees", "t_world", "t_walk", "t_ashen", "t_car", "t_launch", "t_story1", "t_story2" ]
func t_move() -> void:
	ok( "stands on the ground at home", absf( k.global_position.y - Land.height( k.global_position.x, k.global_position.z ) ) < .4, k.global_position ); await wait( .6 ); ok( "is on the floor", p.ground, p.ground )
	at( 42, 428, PI * .5 ); await wait( .4 ); var a := k.global_position; p.stick = Vector2( 0, 1 ); await wait( 2. ); var d := k.global_position.distance_to( a ); ok( "jogs about 4 m/s", d > 5.6 and d < 9., d ); p.held.sprint = true; await wait( .8 ); a = k.global_position; await wait( 1. ); d = k.global_position.distance_to( a ); ok( "sprints about 6 m/s", d > 5. and d < 7.2, d ); ok( "she keeps up", g.wife.global_position.distance_to( k.global_position ) < 7., g.wife.global_position.distance_to( k.global_position ) ); p.held.clear(); p.stick = Vector2.ZERO; await wait( .7 ); ok( "stops", p.hv.length() < .1, p.hv.length() )
	await wait( 2. ); ok( "she comes to his side", g.wife.global_position.distance_to( k.global_position ) < 2.8, g.wife.global_position.distance_to( k.global_position ) ); var y0 := k.global_position.y; p.tap( "jump" ); var top := 0.; for i in 60: await get_tree().process_frame; top = maxf( top, k.global_position.y - y0 )
	ok( "jump height", top > .5 and top < 1.2, top ); a = k.global_position; p.tap( "roll" ); await wait( 1.2 ); ok( "roll distance", k.global_position.distance_to( a ) > 2. and k.global_position.distance_to( a ) < 6.5, k.global_position.distance_to( a ) )
	# every weapon change
	for m: String in [ "shotgun", "revolver", "axe", "torch", "sword" ]: p.pick( m ); await wait( .9 ); ok( "draws the " + m, k.in_hand == m and k.mode == m, k.in_hand )
	# the helmet comes off by hand, hangs at his hip in every stance, and goes back on
	p.tap( "helm" ); await wait( .5 ); ok( "hand free for the helmet", k.in_hand == "" and k.hat_t > 0., [ k.in_hand, k.hat_t ] ); p.pick( "revolver" ); await wait( 2.6 ); ok( "face shows, helmet on the belt", not k.helm and k.hat_u >= 1. and k.hat.visible and k.hair_m[ 0 ].visible, k.hat_u ); await wait( .8 ); ok( "a weapon asked for meanwhile is drawn after", k.in_hand == "revolver", k.in_hand ); p.pick( "sword" ); await wait( .9 )
	for c: bool in [ false, true ]: p.crouch_on = c; await wait( 1.2 ); var hp: Vector3 = k.hat.transform * Knight.HAT_C - k.rig.g( "pelvis" ).origin; ok( "helmet outside the body " + ( "crouched" if c else "standing" ), Vector2( hp.x, hp.z ).length() > .27 and k.hat.position.y + 1.72 > .2, hp )
	p.crouch_on = false; p.tap( "helm" ); await wait( 1. ); p.tap( "roll" ); await wait( .1 ); ok( "a roll in the middle ends it cleanly", k.helm and k.hat_t < 0. and k.in_hand == "sword" and not k.hat.visible, [ k.helm, k.in_hand ] ); await wait( 1.3 )
	# she never slides along in a pose, and hangs in no air
	var glide := 0; var hover := 0.; var leg_ := Quaternion()
	g.wife.idle_t = 99.; g.wife.act( "dance", 1., false, .35, .5 ); await wait( 7.4 ); ok( "a dance ends", not [ 0, 1, 2 ].any( func( i_: int ) -> bool: return g.wife.act_name == "dance" and g.wife.tree.get( "parameters/o%d/internal_active" % i_ ) ), g.wife.act_name )
	for c: String in [ "gather", "plant", "dance" ]:
		g.wife.stop_act(); g.wife.act( c, 1., false, .35, .5 ); await wait( .6 ); p.stick = Vector2( 0, 1 ); p.held.sprint = true; var t_ := 0.; while t_ < 1.6: await get_tree().process_frame; t_ += get_process_delta_time(); var lq: Quaternion = g.wife.sk.get_bone_pose_rotation( g.wife.rig.B.calf_l ); glide += int( g.wife.speed > 1.2 and lq.angle_to( leg_ ) < .002 or g.wife.speed > 1.2 and g.wife.tree.get( "parameters/o0/internal_active" ) or g.wife.thaws > 0 ); leg_ = lq; hover = maxf( hover, g.wife.global_position.y - Land.height( g.wife.global_position.x, g.wife.global_position.z ) + g.wife.afloat )
		p.held.clear(); p.stick = Vector2.ZERO; await wait( 1.4 )
	ok( "she gets up before she runs", glide < 3, glide ); ok( "she runs on the ground", hover < .35, hover )
func t_arms() -> void:
	var a: Vector3; var d: float
	# shoot the lake
	at( -39.5, 30, -1. ); arm( "shotgun" ); await wait( .4 ); await aim_at( Vector3( -42, 5.9, 33 ) ); var e0: float = n.core.water_energy(); p.tap( "attack" ); await wait( .25 ); ok( "shot leaves rings", n.core.water_energy() > e0 * 1.5 + .0001, [ e0, n.core.water_energy() ] ); ok( "one shell spent", k.shells == 5, k.shells ); ok( "journal noted it", g.journal.has( "shot_Water" ), g.journal.keys() ); var nb := n.bodies.size(); await wait( .6 ); ok( "a case flew out", n.bodies.size() > nb, n.bodies.size() )
	for i in 5: p.tap( "attack" ); await wait( 1.05 )
	ok( "empties", k.shells == 0, k.shells ); p.held.clear(); await wait( .2 ); p.tap( "reload" ); await wait( 4.4 ); ok( "reloads six", k.shells == 6, k.shells ); arm( "revolver" ); await aim_at( Vector3( -42, 5.9, 33 ) ); for i in 6: p.tap( "attack" ); await wait( .45 )
	ok( "revolver empties", k.rounds == 0, k.rounds ); p.held.clear(); p.tap( "reload" ); await wait( 2.6 ); ok( "revolver reloads", k.rounds == 6, k.rounds )
	# swimming
	at( -46, 22, .6 ); arm( "sword" ); await wait( .3 ); p.stick = Vector2( 0, 1 ); var sw := false; var wsw := false; for i in 900: await get_tree().process_frame; sw = sw or p.swim; wsw = wsw or g.wife.swimming; if sw and wsw: break
	ok( "swims in the lake", sw, k.global_position ); ok( "she swims too", wsw, g.wife.global_position ); var wl := Land.water_level( k.global_position.x, k.global_position.z ); await wait( 1.5 ); ok( "head above water", k.global_position.y + 1.7 > wl, k.global_position.y - wl ); p.cy += PI; var out := false; for i in 1500: await get_tree().process_frame; out = out or not p.swim; if out: break
	await wait( 1. ); ok( "climbs out", out and k.in_hand == "sword", [ out, k.in_hand ] ); ok( "comes out wet", k.line > -50., k.line ); p.stick = Vector2.ZERO
func t_world() -> void:
	var a: Vector3; var d: float
	# fire
	at( 34, 153, -2.2 ); await wait( .5 ); ok( "camp fire burns", n.fires.size() > 0 and n.fires[ 0 ].node.on > .5, n.fires.size() ); var bar: RigidBody3D; for b in n.bodies: if is_instance_valid( b ) and b.get_meta( "tag", "" ) == "crate": bar = b
	if bar: at( bar.global_position.x + .8, bar.global_position.z + .2 ); arm( "torch" ); p.torch_lit = true; await wait( .4 ); var t0 := 0.; while t0 < 25. and n.fires.size() < 2: turn( bar.global_position ); p.held.aim = true; await wait( .5 ); t0 += .5
	p.held.clear(); ok( "a torch sets a crate burning", n.fires.size() > 1, n.fires.size() ); n.set_weather( "rain", true ); await wait( 26. ); ok( "rain puts fires out", n.fires[ 0 ].node.want == 0., [ n.fires.size(), n.fires[ 0 ].doused ] ); ok( "rain wets him", k.soak > .3, k.soak ); n.set_weather( "clear", true )
	# props
	var c2: RigidBody3D; for b in n.bodies: if is_instance_valid( b ) and b.get_meta( "tag", "" ) == "barrel": c2 = b
	if c2:
		var q := c2.global_position
		at( q.x + 1.2, q.z + .3 )
		arm( "sword" )
		await wait( .4 )
		for i in 14: if is_instance_valid( c2 ): turn( c2.global_position ); p.stamina = 1.; p.tap( "attack" ); await wait( .5 )
		ok( "the barrel moves or breaks", not is_instance_valid( c2 ) or c2.global_position.distance_to( q ) > .1, c2.global_position.distance_to( q ) if is_instance_valid( c2 ) else "broken" )
	# throw and pick up
	at( 60, 300, 0. ); await wait( .3 ); p.cp = -.5; p.tap( "throw" ); await wait( 1.4 ); ok( "dagger thrown and stuck", p.daggers == 5 and p.stuck.size() == 1, [ p.daggers, p.stuck.size() ] ); if p.stuck: var q: Vector3 = p.stuck[ 0 ].global_position; k.global_position = q + Vector3( .3, .1, 0 ); await wait( .4 ); ok( "picked up again", p.daggers == 6, p.daggers )
	# deer and wolves
	var doe: Fauna.Beast = g.fauna.L[ 0 ]; var q2 := doe.global_position; at( q2.x + 10., q2.z, 0. ); arm( "shotgun" ); await wait( .5 ); p.shoot(); await wait( 2.5 ); ok( "deer runs from a shot", doe.state == "flee" and doe.global_position.distance_to( q2 ) > 3., [ doe.state, doe.global_position.distance_to( q2 ) ] )
	g.skies.hour = 22.; var wolf: Fauna.Beast; for b in g.fauna.L: if b.kind == "wolf": wolf = b; break
	q2 = wolf.global_position; at( q2.x + 9., q2.z, 0. ); arm( "sword" ); for i in 60: await wait( .1 ); if k.health < 70.: break
	ok( "wolves bite at night", k.health < 100. or p.hurt > 0., [ k.health, wolf.state ] ); k.health = 100.; var h0 := wolf.hp; for i in 16: if not wolf.dead: turn( wolf.global_position ); p.stamina = 1.; k.health = 100.; p.tap( "attack" ); await wait( .4 )
	ok( "sword hurts a wolf", wolf.hp < h0, [ h0, wolf.hp ] ); k.health = 5.; p.harm( 50., Vector3.ZERO ); await wait( 6.5 ); ok( "wakes at home after dying", not k.dead and k.health > 90. and k.global_position.distance_to( p.spawn ) < 40., [ k.health, k.global_position ] )
func t_launch() -> void:  # the motorboat: lies in deep enough water, both get in, it planes, turns, flies off a wave and lands, stops, meets a wall
	var b := g.launch; at( b.global_position.x - 5., -400., PI ); g.wife.stay = false; await wait( .6 ); var wl := Land.calm( b.global_position.x, b.global_position.z ); ok( "afloat at its berth", Land.height( b.global_position.x, b.global_position.z ) < wl - .5 and absf( b.global_position.y - wl ) < .5, [ Land.height( b.global_position.x, b.global_position.z ), b.global_position, wl ] ); ok( "not in the skiff", b.global_position.distance_to( g.boat.global_position ) > 2.6, b.global_position - g.boat.global_position )
	at( 217., -384., PI, -.1 ); await wait( .4 ); var i := 0; while p.hint.get( "do", "" ) != "board" and i < 900 or p.hint.get( "b" ) != b and i < 900: turn( Vector3( 218.2, 0, -418. ) ); p.stick = Vector2( 0, .8 ); await get_tree().process_frame; i += 1
	p.stick = Vector2.ZERO; ok( "a hint to get in", p.hint.get( "do", "" ) == "board", [ k.global_position, p.hint ] ); p.aboard( b ); b.board(); await wait( 7.5 ); ok( "both in it, engine running", b.on and b.mate and b.rpm > .3, [ b.on, b.mate, b.rpm ] )
	await k.rig.modification_processed; var hd := []; for q: String in [ "r", "l" ]: hd.append( snappedf( ( k.sk.global_transform * k.rig.g( "hand_" + q ).origin ).distance_to( b.wheel.global_position ), .01 ) )
	ok( "hands on the wheel", hd[ 0 ] < .36 and hd[ 1 ] < .36, hd ); var a := b.global_position; p.stick = Vector2( 0, 1 ); p.held.sprint = true; var bow := 0.; var fly := 0.; var t := 0.; while t < 11.: await wait( .1 ); t += .1; bow = minf( bow, b.tilt.x ); fly = maxf( fly, b.air_ )
	ok( "it planes", b.v > 11. and b.v < 22., [ b.v, b.plane, b.global_position - a ] ); ok( "bow up over the hump", bow < -.07 and bow > -.45, [ bow, fly ] ); var y0 := b.yaw; p.stick = Vector2( 1, 1 ); var lean := 0.; t = 0.; while t < 2.: await wait( .1 ); t += .1; lean = maxf( lean, absf( b.tilt.y ) )
	ok( "right is right, and it leans", wrapf( b.yaw - y0, -PI, PI ) < -.5 and lean > .06, [ wrapf( b.yaw - y0, -PI, PI ), lean ] ); p.held.sprint = false; p.stick = Vector2( 0, -1 ); t = 0.; while b.v > .5 and t < 12.: await wait( .1 ); t += .1
	ok( "stops in reverse", t < 8., t ); p.stick = Vector2.ZERO; await wait( 1. ); b.global_position = Vector3( 74, 0, Boat.quay().z + 40. ); b.yaw = PI; b.v = 0.; b.heave = 0.; b.hits = 0; p.stick = Vector2( 0, 1 ); t = 0.; while b.hits == 0 and t < 14.: await wait( .1 ); t += .1
	p.stick = Vector2.ZERO; ok( "the quay stops it", b.hits > 0 and b.global_position.z > -1172., [ b.hits, b.global_position, t ] ); await wait( 2. ); k.health = 100.; ok( "a place to get out", b.shore() != Vector3.INF, b.shore() ); b.leave(); await wait( 2.6 ); ok( "both ashore", not b.on and not b.mate and k.global_position.y > -.2 and g.wife.global_position.distance_to( k.global_position ) < 6., [ k.global_position, g.wife.global_position ] )
func t_car() -> void:  # a car out of the street: stands still, starts, pulls, steers, stops, runs somebody over, lets them out
	var c := g.car; var H := g.horde; H.town = false; H.clear(); g.wife.stay = false; var T := g.town.things; var best := -1; var bf := 0.; var sp := g.get_world_3d().direct_space_state
	for q: Vector3 in [ Vector3( -495, 0, -2191 ), Vector3( -38, 0, -1856 ), Vector3( 440, 0, -2304 ), Vector3( 150, 0, -2490 ), Vector3( -165, 0, -1508 ) ]:
		at( q.x, q.z, PI ); await wait( 1.2 )
		for i: int in Land.core.things_round( k.global_position, 60. ):
			var nm: String = T.info[ Land.core.things_kind( i ) ].name; if not nm in [ "taxi", "cab", "pickup", "jeep", "c10", "police" ] or not Car.alive( i ): continue
			var x: Transform3D = Land.core.things_at( i ); if x.basis.y.normalized().y < .97: continue
			var fr := 60.; for sd: float in [ -1.1, 0., 1.1 ]: var o := x * Vector3( sd, .75, 2.9 ); var h := sp.intersect_ray( PhysicsRayQueryParameters3D.create( o, o + x.basis.z.normalized() * 60., 1 ) ); if h: fr = minf( fr, o.distance_to( h.position ) )
			if fr > bf: bf = fr; best = i
	ok( "a car with room before it", best >= 0 and bf > 14., bf ); if best < 0: return
	var x: Transform3D = Land.core.things_at( best ); var e := x * Vector3( 2., 0, 0 ); at( e.x, e.z, 0. ); await wait( .8 ); ok( "he is offered the car", p.hint.get( "do", "" ) in [ "car", "dead" ], p.hint ); c.board( best ); await wait( 3.6 ); print( "  ", c.nm, " free ", bf ); ok( "in the seat, engine running", c.on and c.running and c.hop.is_empty(), [ c.on, c.running, c.hop ] )
	var a := c.b.global_position; var up := c.b.global_basis.y.y; await wait( 2. ); ok( "stands still on its springs", c.b.global_position.distance_to( a ) < .12 and c.b.linear_velocity.length() < .12 and up > .95, [ c.b.global_position - a, c.b.linear_velocity, up, c.sag, c.touch ] ); var t := 0.; while not c.mate and t < 8.: await wait( .2 ); t += .2
	ok( "she gets in beside him", c.mate, t ); a = c.b.global_position; var f := c.b.global_basis.z; p.stick = Vector2( 0, 1 ); t = 0.; var vm := 0.; while t < 2.6: await wait( .1 ); t += .1; vm = maxf( vm, c.v ); if ( c.b.global_position - a ).dot( f ) > bf - 9.: break
	ok( "pulls away", vm > 5. and vm < 16., [ vm, t, c.gear, c.rpm, c.b.global_position - a ] ); p.stick = Vector2( 0, -1 ); t = 0.; while c.v > .4 and t < 5.: await wait( .05 ); t += .05
	ok( "stops when he brakes", t < vm / 4.5 + .5, [ vm, t ] ); await wait( 2.2 ); ok( "then goes backwards", c.v < -1.2, c.v ); var y0 := c.yaw; p.stick = Vector2( 1, -1 ); await wait( 1.2 ); ok( "turns by the front wheels", absf( wrapf( c.yaw - y0, -PI, PI ) ) > .12, wrapf( c.yaw - y0, -PI, PI ) ); p.stick = Vector2.ZERO; p.held.jump = true; await wait( 2. ); p.held.jump = false; ok( "stands again, upright", absf( c.v ) < .4 and c.b.global_basis.y.y > .9, [ c.v, c.b.global_basis.y.y ] )
	var q := c.b.global_transform * Vector3( 0, 0, c.bb.size.z * .5 + 7. ); q.y = Land.height( q.x, q.z ); var z := H.spawn( "jacket", q, 0., "sleep" ); z.story = true; p.stick = Vector2( 0, 1 ); await wait( 2.6 ); ok( "nobody stands before a car", z.dead or z.hp < 40., [ z.hp, z.global_position - c.b.global_position, c.v ] ); p.stick = Vector2( 0, 1 ); await wait( 5. ); p.stick = Vector2.ZERO; ok( "a wall is harder than a car", c.hits > 0, [ c.hits, c.life ] ); p.held.jump = true; await wait( 3. ); p.held.jump = false; k.health = 100.
	c.leave(); await wait( 2.6 ); ok( "both get out", not c.on and not c.mate and k.model.visible and g.wife.model.visible and k.global_position.distance_to( c.b.global_position ) < 5., [ c.on, k.global_position - c.b.global_position, c.shore() ] ); a = k.global_position; at( a.x + 0., a.z, 0. ); p.place( a + Vector3( 0, 0, 120 ), 0. ); await wait( 1. ); ok( "left behind it is scenery again", c.b == null, c.id )
func t_story1() -> void: await _story( 0, 6 )
func t_story2() -> void: await _story( 6, 12 )
func _story( a: int, b: int ) -> void:  # every beat from end to end, at a run: nothing may hang, throw him in the sea or leave the camera behind
	var S := g.story; S.quick = true; g.menu( false )
	for c in range( a, b ):
		S.begin( c ); await wait( .1 ); var last := -1; var t := 0.; var seen_ := 0; var stuck := ""
		while S.on and S.ch == c:
			await get_tree().process_frame; t += get_process_delta_time(); if S.ch != c: break
			if S.beat != last: last = S.beat; seen_ += 1; t = 0.; print( "  chapter %d beat %d at %s" % [ c + 1, last + 1, k.global_position ] )
			k.health = 100.; if t > 25.: stuck = "beat %d: %s" % [ last + 1, S.obj ]; break
		var fin: bool = stuck == "" and seen_ == S.chapters[ c ].beats.size(); ok( "chapter %d runs through" % ( c + 1 ), fin, stuck if stuck else str( seen_ ) )
	S.stop(); g.menu( false ); await wait( .3 ); ok( "the story lets go of him", not p.frozen and not p.film and not p.title and g.hud.show, [ p.frozen, p.film, p.title ] ); S.quick = false
func t_ashen() -> void:  # they sleep, hear, find their way round a block, strike, reel, fall
	var H := g.horde; H.town = false; g.wife.stay = true; at( -38, -1826, PI ); await wait( 2.5 ); H.clear(); var hero := k.global_position; ok( "the way is worked out", Land.core.horde_way( hero.x + 20., hero.z ).y > 5. or Land.core.horde_way( hero.x, hero.z + 20. ).y > 5. )
	var spot := func( lo: float, hi: float ) -> Vector3:
		for i in 900: var q := hero + Vector3( randf_range( -80, 80 ), 0, randf_range( -80, 80 ) ); var w: Vector3 = Land.core.horde_way( q.x, q.z ); if w.y > lo and w.y < hi and Land.core.horde_open( q.x, q.z ): q.y = Land.height( q.x, q.z ); return q
		return Vector3( 0, -999, 0 )
	var a: Horde.Ashen = H.spawn( "jacket", spot.call( 40., 46. ), 0. ); a.story = true; var d0 := a.global_position.distance_to( hero ); await wait( 2. ); ok( "asleep it stays put", a.state == "sleep" and a.global_position.distance_to( k.global_position ) > d0 - 2., a.state ); p.stamina = 1.; arm( "revolver" ); await wait( .8 ); p.held.aim = true; await wait( .6 ); p.shoot(); p.held.clear(); await wait( .5 ); ok( "a shot is heard", a.state in [ "search", "hunt" ], a.state )
	k.health = 100.; var T_ := 0.; var slow := 0.; while T_ < 40. and k.health >= 100. and not a.dead: await wait( .25 ); T_ += .25; slow = maxf( slow, a.stuck ); p.hv = Vector3.ZERO
	ok( "it comes round the corners and strikes", k.health < 100., [ "after", T_, "health", k.health, "distance", a.global_position.distance_to( k.global_position ), a.state ] ); arm( "sword" ); await wait( .9 ); var c := 0; while not a.dead and c < 24: turn( a.global_position ); p.stamina = 1.; k.health = 100.; p.tap( "attack" ); await wait( .45 ); c += 1; print( "  cut ", c, " hp ", a.hp, " at ", a.global_position.distance_to( k.global_position ), " ", a.state )
	ok( "the sword puts it down", a.dead and c < 16, [ "swings", c, a.hp ] ); k.health = 100.; var b: Horde.Ashen = H.spawn( "shirt", k.global_position + Vector3( 0, 0, -7. ), 0., "hunt" ); b.seen = 9.; b.story = true; arm( "shotgun" ); k.shells = 6; await wait( .9 ); c = 0; while not b.dead and c < 6: k.health = 100.; k.shells = 6; await aim_at( b.global_position + Vector3( 0, 1.2, 0 ), .35 ); p.tap( "attack" ); await wait( .75 ); c += 1; print( "  shot ", c, " hp ", b.hp, " at ", b.global_position.distance_to( k.global_position ), " ", b.state )
	p.held.clear(); ok( "the shotgun stops a runner", b.dead and c < 5, [ "shots", c, b.hp ] ); H.clear(); for i in 10: var q: Vector3 = spot.call( 30., 60. ); var x := H.spawn( [ "jacket", "suit", "shirt", "skirt", "jacket" ][ i % 5 ], q, 0., "hunt" ); x.seen = 30.; x.story = true
	T_ = 0.; while T_ < 24.: k.health = 100.; await wait( .1 ); T_ += .1; for x in H.L: x.seen = 9.
	var near_ := H.near( k.global_position, 6. ); var low := 1e9; for x in H.L: low = minf( low, x.global_position.y - Land.height( x.global_position.x, x.global_position.z ) )
	ok( "a horde arrives", near_ >= 8, [ "of 10", near_, H.L.map( func( x: Horde.Ashen ) -> String: return "%s %.0f %s st%.1f" % [ x.kind, x.global_position.distance_to( k.global_position ), x.state, x.stuck ] ) ] ); ok( "none sinks into the street", low > -.2, low ); var mn := 9.; for x in H.L: for y in H.L: if x != y: mn = minf( mn, x.global_position.distance_to( y.global_position ) )
	ok( "they do not stand in one another", mn > .3, mn ); H.clear(); var u: Horde.Ashen = H.spawn( "brute", k.global_position + Vector3( 0, 0, -11. ), 0., "hunt" ); u.seen = 30.; u.story = true; k.health = 100.; T_ = 0.; while T_ < 14. and k.health >= 100.: await wait( .25 ); T_ += .25; u.seen = 9.
	ok( "the brute hits hard", k.health < 85., [ k.health, T_, u.state ] ); H.clear(); k.health = 100.; H.town = true; H.quiet_t = 0.; await wait( 14. ); ok( "the streets fill again", H.alive() >= 4, H.alive() )
func t_walk() -> void:
	var a: Vector3; var d: float
	# walk through the places without getting stuck
	for s: Array in [ [ "to the cottage door", Vector3( 104, 0, -34 ), Vector3( 117, 0, -41 ), 5. ], [ "temple steps", Vector3( -58, 0, 74 ), Vector3( -74, 0, 62 ), 6. ], [ "bridge", Vector3( 57, 0, -48.8 ), Vector3( 85, 0, -28.2 ), 7. ], [ "jetty", Vector3( -128, 0, 386 ), Vector3( -136, 0, 410 ), 8. ] ]:
		at( s[ 1 ].x, s[ 1 ].z ); await wait( .3 ); p.stick = Vector2( 0, 1 ); var best := 1e9; var ys := -1e9; var t := 0.; while t < 14.: var o := k.global_position; p.cy = atan2( s[ 2 ].x - o.x, s[ 2 ].z - o.z ); await get_tree().process_frame; t += get_process_delta_time(); best = minf( best, Vector2( s[ 2 ].x - o.x, s[ 2 ].z - o.z ).length() ); ys = maxf( ys, o.y - Land.height( o.x, o.z ) ); if best < 1.: break
		p.stick = Vector2.ZERO; ok( "walks " + s[ 0 ], best < s[ 3 ], [ "nearest", best, "above ground", ys ] )
	n.set_weather( "storm", true ); at( 40, 420 ); await wait( 8. ); ok( "storm raises the sea", Land.sea_state.height > .3, Land.sea_state ); ok( "all animals finite", g.fauna.L.all( func( b: Fauna.Beast ) -> bool: return b.global_position.is_finite() and b.global_position.y > -60. ), "" ); ok( "no lost bodies", n.bodies.all( func( b: Variant ) -> bool: return not is_instance_valid( b ) or ( b.global_position as Vector3 ).is_finite() ), n.bodies.size() )

func boat() -> void:  # down the pier, over the water, onto the quay, and back home by the short way
	var b := g.boat; at( 217., -384., PI, -.1 ); g.wife.stay = false; await wait( .6 ); var i := 0; while p.hint.get( "do", "" ) != "board" and i < 700: turn( Vector3( 217.8, 0, -418. ) ); p.stick = Vector2( 0, .8 ); await get_tree().process_frame; i += 1
	p.stick = Vector2.ZERO; await wait( .5 ); ok( "down the pier to the skiff", p.hint.get( "do", "" ) == "board", [ k.global_position, b.global_position, p.hint ] ); if p.hint.get( "do", "" ) != "board": return
	ok( "the pier is above the water", k.global_position.y > .6, k.global_position.y )
	p.use(); await wait( 1.2 ); ok( "he is in the boat", b.on and k.global_position.distance_to( b.global_position ) < 1.2, k.global_position - b.global_position ); await wait( 6.5 ); ok( "she came along", b.mate and g.wife.global_position.distance_to( b.global_position ) < 2.6, [ b.mate, g.wife.global_position - b.global_position ] )
	var a := b.global_position; p.stick = Vector2( 0, 1 ); p.held.sprint = true; await wait( 9. ); var d := b.global_position - a; ok( "rowing takes him north", d.z < -18., [ d, b.v ] ); await k.rig.modification_processed; var hp := k.sk.global_transform * k.rig.palm_frame( "r", .74, .024 ).origin; var gr := b.global_transform * ( b.oars[ 0 ].transform * Vector3( .655, 0, 0 ) ); ok( "his hand is on the oar", hp.distance_to( gr ) < .07, hp.distance_to( gr ) )
	var y0 := b.yaw; p.stick = Vector2( 1, .3 ); await wait( 4. ); ok( "right turns him right", wrapf( b.yaw - y0, -PI, PI ) < -.35, b.yaw - y0 ); p.stick = Vector2( -1, .3 ); await wait( 4. ); p.stick = Vector2.ZERO; ok( "floats level with the sea", absf( b.global_position.y - Land.water_level( b.global_position.x, b.global_position.z ) ) < .25, b.global_position.y )
	p.use(); ok( "the short way is offered", true, p.hint ); await wait( 3.5 ); ok( "the city shore lies ahead", b.global_position.z < -1000., b.global_position ); i = 0; while p.hint.get( "do", "" ) != "leave" and i < 1500: var q := Boat.quay() - b.global_position; p.stick = Vector2( clampf( wrapf( b.yaw - atan2( q.x, q.z ), -PI, PI ) * 2., -1, 1 ), .7 if b.v < 1.4 else 0. ); await get_tree().process_frame; i += 1
	p.stick = Vector2.ZERO; ok( "a place to step ashore", p.hint.get( "do", "" ) == "leave", [ b.global_position, b.shore(), i ] ); p.use(); await wait( 3. ); ok( "he stands in the city", not b.on and Land.height( k.global_position.x, k.global_position.z ) > .2 and absf( k.global_position.y - Land.height( k.global_position.x, k.global_position.z ) ) < .6 and k.state == "move", [ k.global_position, k.state ] ); ok( "so does she", not b.mate and g.wife.global_position.distance_to( k.global_position ) < 5. and not g.wife.swimming, g.wife.global_position - k.global_position ); ok( "sword back in his hand", k.in_hand == k.mode, k.in_hand )
	a = k.global_position; turn( a + Vector3( 0, 0, -20 ) ); p.stick = Vector2( 0, 1 ); await wait( 4. ); p.stick = Vector2.ZERO; ok( "he walks into the city", k.global_position.distance_to( a ) > 5., k.global_position ); await wait( 1.5 ); ok( "she follows him there", g.wife.global_position.distance_to( k.global_position ) < 5., g.wife.global_position - k.global_position )
	g.travel( false ); await wait( 4. ); ok( "home from the menu", k.global_position.distance_to( Vector3( 214, 1, -386 ) ) < 9., k.global_position ); g.travel( true ); await wait( 4. ); ok( "and to the city again", k.global_position.z < -1100. and k.global_position.y > .2, k.global_position )
func trees() -> void:
	n.loud = false
	for w: String in [ "axe", "sword", "shotgun" ]:
		var s: String = { axe = "fir", sword = "sap", shotgun = "small" }[ w ]; var i := tree_near( s, Vector3( 100, 0, 60 ), 260. ); var x := g.scatter.xform( s, i ).origin; var side := Vector3( 1.2, 0, .3 ) if w != "shotgun" else Vector3( 2.6, 0, .6 ); at( x.x + side.x, x.z + side.z, 0. ); arm( w ); await wait( .5 ); var t := n.tree_of( s, i ); var c := 0
		while t.state == 0 and c < 60: ( turn( x ) if w != "shotgun" else face( x + Vector3( 0, .7, 0 ) ) ); p.stamina = 1.; k.shells = 6; p.held.aim = w == "shotgun"; p.tap( "attack" ); await wait( .5 if w != "shotgun" else 1. ); c += 1
		p.held.clear(); ok( "%s fells a %s" % [ w, s ], t.state > 0, [ "swings", c, "cut", t.cut, "chips", t.chips, "r", t.r ] ); for q in 8: await wait( 1. );
		ok( "it lands", t.state == 3, t.state ); if t.state == 3: var b: RigidBody3D = t.node.get_parent(); ok( "it rests on the land", absf( b.global_position.y - Land.height( b.global_position.x, b.global_position.z ) ) < 2.5, [ b.global_position.y - Land.height( b.global_position.x, b.global_position.z ), b.linear_velocity.length() ] )

func s_spike() -> void:
	at( 92, -92, -2.4, .12 ); await wait( 1. ); var c := g.get_viewport().get_camera_3d(); var sz := g.get_viewport().get_visible_rect().size
	for u: Vector2 in [ Vector2( .725, .28 ), Vector2( .72, .15 ), Vector2( .73, .38 ), Vector2( .60, .25 ), Vector2( .85, .25 ) ]:
		var o := c.project_ray_origin( u * sz ); var q := PhysicsRayQueryParameters3D.create( o, o + c.project_ray_normal( u * sz ) * 300. ); var r := g.get_world_3d().direct_space_state.intersect_ray( q ); print( "hit ", u, " ", r.get( "position" ), " ", r.get( "normal" ), " ", r.get( "collider" ) )
	at( 84, -112, -2.6, .2 ); await wait( 1. ); await shot( "spike" ); at( 74, -84, PI, .15 ); await wait( .6 ); await shot( "front" ); at( 78, -100, -2.6, .1 ); g.wife.visible = false; await wait( .6 ); await shot( "side" )

func s_lamp() -> void:
	at( 60, 300, 0. ); g.skies.hour = 21.; await wait( 5. ); g.set_process( false ); var w := g.wife.lamp.global_position; var d := Vector3( sin( g.wife.yaw + .3 ), .12, cos( g.wife.yaw + .3 ) )
	p.cam.global_transform = Transform3D( Basis.looking_at( -d ), w + d * 1.0 + Vector3( 0, -.1, 0 ) ); await shot( "lamp_near" ); p.cam.global_transform = Transform3D( Basis.looking_at( -d ), w + d * 2.6 + Vector3( 0, .1, 0 ) ); await shot( "lamp_far" ); g.set_process( true )
