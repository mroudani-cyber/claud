class_name Game extends Node3D
# Builds the island behind a loading screen, then runs everything in one order, once a frame.
const JOURNAL := { under = [ "You went under in full plate", "Green light, and your own heart" ], boat = [ "You took the skiff out", "Two oars and a grey horizon" ], car = [ "You drove through the dead streets", "Eight cylinders in all that silence" ], city = [ "You set foot in the City", "Where everyone was, once" ], shoot = [ "You fired a gun on the island", "Something loud" ], shot_Water = [ "A bullet rang the water like a bell", "Lead meets lake" ], cut_Water = [ "You cut the water, and it closed again", "A blade for the river" ], throw = [ "A dagger left your hand", "From your hand, at a distance" ], chop = [ "Your axe bit a living trunk", "Steel meets bark" ], fell = [ "A tree came down", "The tallest thing falls" ], burnt = [ "You set something alight", "Wood, warmth, wind" ], roll = [ "You rolled in full plate", "Down and up again" ], swim = [ "You swam in armour", "Deep enough" ], dive = [ "You fell into the water from a height", "A long way into the wet" ], campfire = [ "You lit the camp fire", "Cold stones, dry wood" ], helm = [ "You showed your face", "Under the steel" ], block = [ "The shield held", "Something wants your throat" ], bash = [ "You struck with the shield", "The shield can also ask questions" ], kick = [ "You kicked something that did not deserve it", "It was just standing there" ], Cottage = [ "Home, by the stream", "A roof with ivy" ], Falls = [ "You stood under the falls", "Follow the river up" ], Camp = [ "You found the camp", "Smoke on the south meadow" ], Temple = [ "You found the drowned temple", "White stone by the lake" ], Jetty = [ "You walked out on the jetty", "Boards over the sea" ], "Deep wood" = [ "You went into the deep wood", "West, where it is dark" ], rain = [ "You stood in the rain", "Wait for the sky" ], storm = [ "You met the storm", "When the sea turns white" ], night = [ "You saw the night here", "When the owls begin" ], doe = [ "You came close to a deer", "Walk softly" ], wolf = [ "A wolf looked at you", "West, after dark" ], gull2 = [ "Gulls turned over your head", "White wings" ], carp = [ "A carp passed under you", "Look down into the lake" ], frog = [ "You found a frog", "Small, on the bank" ], crab = [ "A crab ran sideways", "On the sand" ], puffin = [ "You found the puffins", "Cliffs, out east" ], owl = [ "An owl turned its head", "It sees you first" ], talk = [ "She had something to say", "Ask her" ] }
const TIPS := [ "Rain leaves rings on every pool. So does everything else.", "A tree leans the way the last cuts asked it to.", "Wolves keep away from a torch.", "Wet wood will not burn. Wait for the sun.", "Walk, and the deer may let you pass.", "Footprints in the sand last until the wind or the tide.", "She will wait if you ask her." ]
static var me: Game
var land: Land; var town: Town; var skies: Skies; var mirror: Mirror; var scatter: Scatter; var grass: Grass; var reef: Reef; var places: Places; var nature: Nature; var fauna: Fauna; var horde: Horde; var story: Campaign; var car: Car; var launch: Launch; var boats: Array[ Boat ] = []; var fx: Fx; var snd: Sound; var player: Player; var wife: Wife; var hud: Hud; var boat: Boat; var menu_: Menu; var journal := {}; var ready_ := false; var day_i := 2; var seen_t := 2.; var load_l: CanvasLayer; var load_b: ColorRect; var load_tip: Label; var slow := 0.; var heavy := 0.; var cut := 0; var wary := 3.; var up_at := -99.; var ease_t := 0.; var scale_now := 1.; var save_t := 20.; var ft := .016; var orbit := 0.; var args := {}; var boot_t := 0.; var healthy := false; var paused := false
func _ready() -> void:
	me = self; Settings.start(); if not InputMap.has_action( "fwd" ): Player.keys()
	if Settings.phone() and FileAccess.file_exists( "user://graphics.cfg" ): DirAccess.remove_absolute( "user://graphics.cfg" )  # a trial: written again once this start proves healthy
	_loading(); if args.has( "auto" ): get_viewport().disable_3d = true  # a test run spends nothing on pictures nobody sees
	await get_tree().process_frame; await get_tree().process_frame; if DisplayServer.get_name() != "headless": await Settings.probe( self )
	var q := Settings.q; var plus := Settings.plus(); snd = Sound.new(); add_child( snd ); Settings.windowed = args.has( "auto" ) or args.has( "window" ); Settings.display( get_viewport() ); scale_now = q.scale; if Settings.phone() and Settings.opt.auto_res: scale_now = minf( q.scale, .7 ); get_viewport().scaling_3d_scale = scale_now  # climbs from here while the phone keeps up
	_say( .06 ); await get_tree().process_frame; land = Land.new(); add_child( land ); land.build( q ); _say( .30 ); await get_tree().process_frame; skies = Skies.new(); add_child( skies ); skies.quality( q, plus ); skies.hour = 9.2
	_say( .36 ); await get_tree().process_frame; places = Places.new(); add_child( places ); places.build(); _say( .52 ); await get_tree().process_frame; scatter = Scatter.new(); add_child( scatter ); scatter.quality( q ); _say( .60 ); await get_tree().process_frame; town = Town.new(); add_child( town ); await town.build( q, func( _x: float ) -> void: await get_tree().process_frame ); _say( .66 ); await get_tree().process_frame; reef = Reef.new(); add_child( reef ); reef.quality( q ); grass = Grass.new(); add_child( grass ); grass.quality( q ); _say( .72 ); await get_tree().process_frame
	fx = Fx.new(); add_child( fx ); fx.quality( q ); nature = Nature.new(); nature.land = land; nature.skies = skies; nature.scatter = scatter; nature.fx = fx; nature.snd = snd; add_child( nature ); _say( .78 ); await get_tree().process_frame
	player = Player.new(); player.n = nature; player.fx = fx; add_child( player ); nature.hero = player.k; nature.cam = player.cam; player.cam.make_current(); _say( .84 ); await get_tree().process_frame; wife = Wife.new(); wife.n = nature; wife.kn = player; add_child( wife ); player.wife = wife; nature.mate = wife; wife.warp( player.k.global_position ); _say( .90 ); await get_tree().process_frame
	hud = Hud.new(); hud.pl = player; hud.n = nature; add_child( hud ); player.hud = hud; boat = Boat.new(); add_child( boat ); boat.build( nature, player, wife ); player.boat = boat; player.k.boat = boat; wife.boat = boat; launch = Launch.new(); add_child( launch ); launch.build( nature, player, wife ); boats = [ boat, launch ]; player.boats = boats; car = Car.new(); add_child( car ); car.build( nature, player, wife ); player.car = car; wife.car = car; fauna = Fauna.new(); add_child( fauna ); fauna.build( nature, q ); horde = Horde.new(); add_child( horde ); horde.build( nature, player, q ); nature.animals = fauna.L; fauna.perches( perch_list() ); story = Campaign.new(); add_child( story ); story.start_( self ); menu_ = Menu.new(); menu_.game = self; add_child( menu_ ); _say( .96 ); await get_tree().process_frame
	fx.roofs( [ Vector4( 118, 26.5, -48, 4.9 ), Vector4( 27.4, 10.2, 147.5, 1.5 ) ] ); nature.falls_at = [ Vector3( 74, 46, -112 ) ]; mirror = Mirror.new(); mirror.skies = skies; mirror.mats = [ land.sea_mat, land.fresh_mat, land.near_mat ]; add_child( mirror ); mirror.quality( q ); player.cam.cull_mask = 0xFFFFF & ~Mirror.ONLY; for m: ShaderMaterial in mirror.mats: m.set_shader_parameter( "mirror_tex", mirror.v.get_texture() )
	fx.fall_mist( Vector3( 71., Land.fresh( 72., -105. ) + .1 if Land.fresh( 72., -105. ) > 0. else 34.9, -107.2 ), Vector3( 1, 0, 0 ), 4.6 ); wife.says.connect( hud.say ); player.did.connect( note ); nature.fell.connect( func( _p: Vector3 ) -> void: note( "fell" ) ); nature.bitten.connect( func( w: Node3D, a: float ) -> void: if w.global_position.distance_to( player.k.global_position ) < 2.4: player.harm( a, w.global_position - player.k.global_position ) ); load_(); nature.scatter.follow( player.k.global_position, true ); ready_ = true
	for i in 4: await get_tree().process_frame
	_say( 1. ); var tw := create_tween(); tw.tween_property( load_l.get_child( 0 ), "modulate:a", 0., .8 ); tw.tween_callback( load_l.queue_free ); menu_.open( "title" )
	if args.has( "auto" ): var t: Node = load( "res://scripts/autotest.gd" ).new(); t.set( "g", self ); add_child( t )
func perch_list() -> Array:
	var L := [ [ "eagle", Vector3( -78, 0, 60 ) ], [ "owl", Vector3( 122, 0, -41 ) ], [ "raven", Vector3( 113, 0, -50 ) ], [ "raven", Vector3( -72, 0, 52 ) ], [ "raven", Vector3( 34, 0, 146 ) ] ]; var o := []; var sp := get_world_3d().direct_space_state
	for a: Array in L: var best := Vector3( 0, -999, 0 )
		
	for a: Array in L:
		var best := Vector3( 0, -999, 0 ); for i in 40: var p: Vector3 = a[ 1 ] + Vector3( randf_range( -5, 5 ), 0, randf_range( -5, 5 ) ); var h := sp.intersect_ray( PhysicsRayQueryParameters3D.create( Vector3( p.x, 90, p.z ), Vector3( p.x, Land.height( p.x, p.z ) + 1.6, p.z ), 1 ) ); if h and h.normal.y > .8 and h.position.y > best.y: best = h.position
		if best.y > -900.: o.append( [ a[ 0 ], best ] )
	return o
func _loading() -> void:
	load_l = CanvasLayer.new(); load_l.layer = 20; add_child( load_l ); var r := Control.new(); r.set_anchors_preset( Control.PRESET_FULL_RECT ); load_l.add_child( r ); var bg := ColorRect.new(); bg.color = Menu.INK; bg.set_anchors_preset( Control.PRESET_FULL_RECT ); r.add_child( bg ); if ResourceLoader.exists( "res://ui/loading.jpg" ): var t := TextureRect.new(); t.texture = load( "res://ui/loading.jpg" ); t.set_anchors_preset( Control.PRESET_FULL_RECT ); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED; r.add_child( t )
	var l := Label.new(); l.text = "Knight Island"; l.add_theme_font_override( "font", load( "res://ui/title.woff2" ) ); l.add_theme_font_size_override( "font_size", 104 ); l.add_theme_color_override( "font_color", Hud.BONE ); l.add_theme_color_override( "font_shadow_color", Color( 0, 0, 0, .7 ) ); l.add_theme_constant_override( "shadow_outline_size", 14 ); l.anchor_top = 1.; l.anchor_bottom = 1.; l.offset_left = 110; l.offset_top = -330; r.add_child( l ); load_tip = Label.new(); load_tip.text = TIPS.pick_random(); load_tip.add_theme_font_override( "font", load( "res://ui/text.woff2" ) ); load_tip.add_theme_font_size_override( "font_size", 36 ); load_tip.add_theme_color_override( "font_color", Hud.BONE ); load_tip.add_theme_color_override( "font_shadow_color", Color( 0, 0, 0, .8 ) ); load_tip.add_theme_constant_override( "shadow_outline_size", 8 ); load_tip.anchor_top = 1.; load_tip.anchor_bottom = 1.; load_tip.offset_left = 114; load_tip.offset_top = -190; r.add_child( load_tip )
	var back := ColorRect.new(); back.color = Color( 1, 1, 1, .15 ); back.anchor_top = 1.; back.anchor_bottom = 1.; back.anchor_right = 1.; back.offset_left = 116; back.offset_right = -116; back.offset_top = -96; back.offset_bottom = -92; r.add_child( back ); load_b = ColorRect.new(); load_b.color = Hud.GOLD; load_b.anchor_bottom = 1.; load_b.anchor_right = 0.; back.add_child( load_b )
func _say( x: float ) -> void:
	if args.has( "auto" ): print( "load ", x, "  ", Time.get_ticks_msec() )
	if is_instance_valid( load_b ): load_b.anchor_right = x
func note( k: String ) -> void:
	if not JOURNAL.has( k ) or journal.has( k ) or player.title: return
	journal[ k ] = 1; hud.toast( JOURNAL[ k ][ 0 ], "Journal  %d of %d" % [ journal.size(), JOURNAL.size() ] )
func menu( on: bool ) -> void:
	if on: menu_.open( "pause" ); hud.c.drop(); player.frozen = true; paused = true; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; hud.show = false; save_()
	else:
		menu_.open( "" ); if player.title: player.title = false; player.cam_at = player.k.global_position + Vector3( 0, 1.5, 0 ); hud.fade = 1.; create_tween().tween_property( hud, "fade", 0., .9 )
		player.frozen = false; paused = false; hud.show = true; if not hud.touch: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
func travel( city: bool, rowing := false ) -> void:  # to the other shore while the picture is dark
	if hud.fade > 0.: return
	var tw := create_tween(); tw.tween_property( hud, "fade", 1., .7 ); await tw.finished; skies.hour = fposmod( skies.hour + .3, 24. )
	var boat := player.boat; var q := Boat.quay() if city else Boat.HOME; var yw := PI if city else 0.; if rowing: boat.global_position = Vector3( q.x, 0, q.z + ( 26. if city else -26. ) ); boat.yaw = yw; boat.heave = 0.; boat.v = 1.5; player.cy = yw; player.cam_at = boat.global_position + Vector3( 0, 1.3, 0 )
	else:
		if boat.on: boat.on = false; boat.mate = false; player.k.in_hand = boat.had; player.k.shield_on = boat.had_shield; boat.body.collision_layer = 1
		boat.hop.clear(); boat.berth( Vector4( q.x, q.z, PI * .5 if city else PI, 0 ) ); var to := Vector3( q.x, 0, q.z - 9. ) if city else Boat.PIER + Vector3( 0, 0, 5. ); player.place( to, PI if city else 0. ); wife.warp( to )
	town.follow( player.cam.global_position, player.k.global_position, skies.sun_now, 1. ); scatter.follow( player.k.global_position, true ); grass.follow( player.k.global_position ); reef.follow( player.k.global_position, true ); for i in 12: await get_tree().process_frame
	if city: note( "city" )
	create_tween().tween_property( hud, "fade", 0., 1.1 )
func _hole() -> void:  # the sea stays out of the boat that is nearest
	var c := player.cam.global_position; var b := boat if boat.global_position.distance_to( c ) < launch.global_position.distance_to( c ) else launch; RenderingServer.global_shader_parameter_set( "boat_at", Vector4( b.global_position.x, b.global_position.z, b.yaw, 2. if b.motor_ else 1. ) )
func quit() -> void: save_(); get_tree().quit()
func _notification( w: int ) -> void:
	if not ready_: return
	if w == NOTIFICATION_WM_GO_BACK_REQUEST: menu( true ) if not paused and not player.title else menu_.open( "pause" if not player.title else "title" ) if not menu_.page in [ "pause", "title" ] else ( menu( false ) if not player.title else quit() )
	elif w in [ NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_CLOSE_REQUEST ]: save_(); if w == NOTIFICATION_APPLICATION_PAUSED and not paused and not player.title: menu( true )
func _input( e: InputEvent ) -> void:
	if e is InputEventKey and e.pressed and not e.echo and ( e.keycode == KEY_F11 or e.keycode == KEY_ENTER and e.alt_pressed ) and not Settings.phone(): Settings.opt.full = not Settings.opt.full; apply( false ); get_viewport().set_input_as_handled(); return
	if ready_ and e.is_action_pressed( "menu" ) and not e.is_echo():
		if not paused and not player.title: menu( true )
		elif menu_.page in [ "settings", "journal", "credits" ]: menu_.open( "title" if player.title else "pause" )
		elif not player.title: menu( false )
func save_() -> void:
	if args.has( "auto" ) or player == null or player.title: Settings.save(); return
	var p := player.safe; var f := FileAccess.open( "user://save.json", FileAccess.WRITE ); if f: f.store_string( JSON.stringify( { at = [ p.x, p.y, p.z ], yaw = player.k.yaw, hour = skies.hour, kind = nature.kind, journal = journal.keys(), mode = player.k.mode, day = day_i, helm = player.k.helm, story = story.save_(), boat = [ boat.moor.x, boat.moor.y, boat.moor.z ], launch = [ launch.moor.x, launch.moor.y, launch.moor.z ] } ) )
	Settings.save()
func load_() -> void:
	if args.has( "auto" ) or not FileAccess.file_exists( "user://save.json" ): return
	var d: Variant = JSON.parse_string( FileAccess.get_file_as_string( "user://save.json" ) ); if not d is Dictionary: return
	for k: String in d.get( "journal", [] ): journal[ k ] = 1
	skies.hour = d.get( "hour", 9.2 ); nature.set_weather( d.get( "kind", "auto" ), true ); day_i = int( d.get( "day", 2 ) ); nature.hour_rate = [ 0., 24. / 3600., 24. / 1800., 24. / 600. ][ clampi( day_i, 0, 3 ) ]; var a: Array = d.get( "at", [] ); if a.size() == 3 and absf( a[ 0 ] ) < 1050. and a[ 2 ] < 600. and a[ 2 ] > -3240.: player.place( Vector3( a[ 0 ], 0, a[ 2 ] ), d.get( "yaw", 0. ) ); player.k.position.y = maxf( float( a[ 1 ] ), Land.height( a[ 0 ], a[ 2 ] ) ) + .1; wife.warp( player.k.position )
	var bt: Array = d.get( "boat", [] ); if bt.size() == 3 and absf( bt[ 0 ] ) < 1400. and bt[ 1 ] < 900. and bt[ 1 ] > -3300.: boat.berth( Vector4( bt[ 0 ], bt[ 1 ], bt[ 2 ], 0 ) )
	bt = d.get( "launch", [] ); if bt.size() == 3 and absf( bt[ 0 ] ) < 1400. and bt[ 1 ] < 900. and bt[ 1 ] > -3300.: launch.berth( Vector4( bt[ 0 ], bt[ 1 ], bt[ 2 ], 0 ) )
	var m: String = d.get( "mode", "sword" ); if m in Knight.MODES: player.k.mode = m; player.k.in_hand = m; player.k.shield_on = m in [ "sword", "revolver", "torch" ]
	player.k.set_helm( d.get( "helm", true ) ); story.load_( d.get( "story", {} ) )
func apply( all := true ) -> void:
	var q := Settings.q; Settings.save(); Settings.display( get_viewport() ); scale_now = q.scale; heavy = 0.; slow = 0.; wary = 3.; if not all: return
	cut = 0
	skies.quality( q, Settings.plus() ); land.apply( q ); town.quality( q ); mirror.quality( q ); scatter.quality( q ); grass.quality( q ); reef.quality( q ); fx.quality( q ); fx.roofs( [ Vector4( 118, 26.5, -48, 4.9 ), Vector4( 27.4, 10.2, 147.5, 1.5 ) ] ); fauna.tier = q.tier; horde.quality( q ); nature.rate = [ 30., 40., 60., 60. ][ q.tier ]; scatter.follow( player.cam.global_position, true ); grass.follow( player.cam.global_position )
func _process( dt: float ) -> void:
	if not ready_: return
	var raw := dt; dt = minf( dt, .1 ); tick( dt * ( 0. if paused else 1. ), dt ); _govern( raw ); boot_t += raw
	if not healthy and boot_t > 15.: healthy = true; if Settings.phone() and Settings.opt.plus and Settings.plus(): Settings.renderer( true )
func tick( dt: float, real: float ) -> void:
	if player.title:
		orbit += real * .035; var a := orbit + 2.2; var c := Vector3( -30, 9, 52 ); var p := c + Vector3( cos( a ) * 74., 15. + 5. * sin( a * 1.7 ), sin( a ) * 74. ); p.y = maxf( p.y, Land.height( p.x, p.z ) + 9. ); player.cam.global_transform = Transform3D( Basis.looking_at( Vector3( -70, 13, 58 ) - p ), p ); player.cam.fov = 48.
	if dt > 0.: for b_: Boat in boats: b_.step( minf( dt, .05 ) )
	if dt > 0.: _hole(); car.step( minf( dt, .05 ) ); player.step( dt ); var s := dt if player.hitstop <= 0. else dt * .2; wife.step( s ); nature.step( s ); fauna.step( s, player.cam.global_position ); horde.follow( s ); _shade(); fx.step( s ); _seen( dt )
	var e := player.cam.global_position; land.focus = player.k.global_position; land.follow( e, real, Settings.q.reach ); scatter.follow( e ); scatter.close_up( e, real ); grass.follow( e ); reef.follow( e ); skies.put( dt, nature.wind, nature.rain ); town.follow( e, player.k.global_position, skies.sun_now, real ); mirror.follow( player.cam, real ); hud.step( real ); save_t -= dt; if save_t < 0.: save_t = 30.; save_()
var near_i := Image.create_empty( 40, 1, false, Image.FORMAT_RGBAF ); var near_t: ImageTexture
func _shade() -> void:  # what stands on the ground keeps the sky off it
	var c := 0; var L: Array = [ player.k.sk, wife.sk ]; var e := player.cam.global_position; var N: Array = horde.L.filter( func( a: Horde.Ashen ) -> bool: return a.global_position.distance_to( e ) < 32. ); N.sort_custom( func( a: Horde.Ashen, b: Horde.Ashen ) -> bool: return a.global_position.distance_to( e ) < b.global_position.distance_to( e ) ); for a: Horde.Ashen in N.slice( 0, 6 ): L.append( a.sk )
	for sk: Skeleton3D in L:
		if not sk.is_visible_in_tree(): continue
		if not sk.has_meta( "ns" ): sk.set_meta( "ns", [ "foot_l", "foot_r", "calf_l", "calf_r", "pelvis" ].map( func( n: String ) -> int: return sk.find_bone( n ) ) )
		var ns: Array = sk.get_meta( "ns" ); for i in 5:
			if ns[ i ] < 0: continue
			var p := sk.global_transform * sk.get_bone_global_pose( ns[ i ] ).origin; near_i.set_pixel( c, 0, Color( p.x, p.y, p.z, [ .19, .19, .17, .17, .44 ][ i ] ) ); c += 1
	if near_t == null: near_t = ImageTexture.create_from_image( near_i ); RenderingServer.global_shader_parameter_set( "near_ones", near_t )
	else: near_t.update( near_i )
	RenderingServer.global_shader_parameter_set( "near_n", c )
func _seen( dt: float ) -> void:
	seen_t -= dt; if seen_t > 0. or player.title: return
	seen_t = .7; var p := player.k.global_position; for k: String in Hud.PLACES: var v: Vector3 = Hud.PLACES[ k ] - p; v.y = 0.; if v.length() < 17.: note( k )
	if nature.rain > .3: note( "rain" )
	if nature.storm > .9: note( "storm" )
	if skies.hour > 21. or skies.hour < 4.5: note( "night" )
	if nature.fires.size() > 1 and nature.fires.any( func( f: Dictionary ) -> bool: return not f.tended ): note( "burnt" )
	for b in fauna.L: if b.visible and JOURNAL.has( b.kind ) and not journal.has( b.kind ) and b.global_position.distance_to( p ) < { doe = 14., wolf = 24., gull2 = 30., owl = 14. }.get( b.kind, 5. ) and player.cam.is_position_in_frustum( b.global_position + Vector3( 0, .4, 0 ) ): note( b.kind ); break
func _govern( dt: float ) -> void:  # give up a little sharpness before giving up smoothness; if that is not enough, thin what costs most
	ft = lerpf( ft, dt, .05 ); if not Settings.opt.auto_res or args.has( "auto" ) or paused: return
	ease_t -= dt; if ease_t > 0.: return
	ease_t = .5; var goal := 1. / maxf( float( Settings.opt.fps ) if Settings.opt.fps > 0 else 60., 30. ); var top: float = Settings.q.scale; var low := minf( top, .55 ); var was := scale_now
	if ft > goal * 1.12:
		slow = 0.; if scale_now > low: scale_now = maxf( low, scale_now - .05 )
		else:
			heavy += .5; if heavy > 3. and cut < 2: heavy = 0.; cut += 1; _lighten()
	elif ft < goal * 1.03:
		heavy = 0.; if scale_now < top: slow += .5; if slow > wary: slow = 0.; scale_now = minf( top, scale_now + .05 )
	else: slow = 0.; heavy = 0.
	if scale_now < was and up_at > boot_t - 6.: wary = minf( wary * 2., 60. )  # it was too much a moment ago: wait longer before trying again
	if scale_now > was: up_at = boot_t
	if absf( was - scale_now ) > .001: get_viewport().scaling_3d_scale = scale_now
func _lighten() -> void:
	var r: Dictionary = Settings.q.duplicate(); r.grass = mini( r.grass, 1 ) if cut > 0 else r.grass
	if cut > 1: r.shadow = mini( r.shadow, 1 ); r.ao = 0; r.volume = false; r.gi = false
	r.reflect = mini( r.reflect, 2 - cut ); mirror.quality( r )  # the mirrored island is a second drawing: smaller first, then the sky alone
	if cut == 1: grass.quality( r ); grass.follow( player.cam.global_position )
	else: skies.quality( r, Settings.plus() )