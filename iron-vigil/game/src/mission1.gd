extends Node
# mission1.gd : "First Rain". Salt Street 14, a grey wet morning, 07:40. In at the street door, up two floors, one man behind a locked door, and the roof
const Folk := preload( "res://src/folk.gd" ); const Body := preload( "res://src/body.gd" ); const Place := preload( "res://src/place.gd" ); const START := Vector3( 9.1, -3.06, 1.35 )
var pace := 1.   # tests hurry the talking
var w: Node3D; var me: CharacterBody3D; var ui: Control; var subs: Label; var goal: Label; var goalt := 0.; var card: Label; var card2: Label; var veil: ColorRect; var white: ColorRect; var F := {}
var lines := {}; var ear: AudioStreamPlayer; var spot: AudioStreamPlayer3D; var talk := []; var beat := 0; var wave := []; var spec := []; var cp := START; var cpyaw := 0.; var dying := false; var over := false; var barks := []; var barkt := 0.; var target := Vector3.INF; var mark: Label; var T := 0.; var brandt: MeshInstance3D; var ball: MeshInstance3D; var sun: DirectionalLight3D; var blast := -1.; var cloud: ShaderMaterial; var ended: Callable; var log_ := []
signal tick
func setup( world: Node3D, root: Control, fonts: Dictionary ):
	w = world; me = w.me; F = fonts; process_mode = Node.PROCESS_MODE_PAUSABLE; lines = JSON.parse_string( FileAccess.get_file_as_string( "res://vo.json" ) ); ui = Control.new(); ui.set_anchors_and_offsets_preset( Control.PRESET_FULL_RECT ); ui.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child( ui )
	ear = AudioStreamPlayer.new(); ear.bus = "Voice"; add_child( ear ); spot = AudioStreamPlayer3D.new(); spot.bus = "Room"; spot.unit_size = 5.; spot.max_db = 4.; w.add_child( spot )
	veil = rect( Color( 0, 0, 0, 1 ) ); white = rect( Color( 1., .99, .96, 0 ) )
	subs = text( "Medium", 25 ); subs.set_anchors_and_offsets_preset( Control.PRESET_CENTER_BOTTOM ); subs.offset_left = -560; subs.offset_right = 560; subs.offset_top = -200; subs.offset_bottom = -120; subs.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; subs.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM; subs.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	goal = text( "Medium", 24 ); goal.position = Vector2( 64, 60 ); mark = text( "SemiBold", 19 ); mark.modulate.a = 0.
	card = text( "Thin", 88 ); card.set_anchors_and_offsets_preset( Control.PRESET_CENTER ); card.offset_left = -900; card.offset_right = 900; card.offset_top = -90; card.offset_bottom = 20; card.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; card2 = text( "Light", 27 ); card2.set_anchors_and_offsets_preset( Control.PRESET_CENTER ); card2.offset_left = -900; card2.offset_right = 900; card2.offset_top = 30; card2.offset_bottom = 120; card2.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; card.modulate.a = 0.; card2.modulate.a = 0.
	me.died = died; w.on_bark = bark; w.on_fall = func( _f ): barkt = 0.; if randf() < .5: near_voice( "hurt", _f )
	stage()
func stage():
	for d in [ [ 3.72, .01, 6.4 ], [ 1.24, 3.11, 6.4 ] ]: var q: Dictionary = door( Vector3( d[ 0 ], d[ 1 ], d[ 2 ] ) ); q.lock = true; q.shut = true; q.a = 0.; q.hold = true
	if FileAccess.file_exists( "res://folk/brandt.json" ):
		var mm := Folk.many( "brandt", "slump", [ [ Transform3D( Basis( Vector3.UP, deg_to_rad( -90. ) ), Vector3( 2.07, 3.09, 8.95 ) ), 0., 1., 0. ] ], w.pl.room_light( "b_small" ) ); mm.custom_aabb = AABB( Vector3( -4, 0, 0 ), Vector3( 12, 9, 14 ) ); w.add_child( mm )
func rect( c: Color ) -> ColorRect: var r := ColorRect.new(); r.color = c; r.set_anchors_and_offsets_preset( Control.PRESET_FULL_RECT ); r.mouse_filter = Control.MOUSE_FILTER_IGNORE; ui.add_child( r ); return r
func text( f: String, z: int ) -> Label: var l := Label.new(); l.add_theme_font_override( "font", F[ f ] ); l.add_theme_font_size_override( "font_size", z ); l.add_theme_color_override( "font_color", Color( .95, .95, .93 ) ); l.add_theme_color_override( "font_shadow_color", Color( 0, 0, 0, .75 ) ); l.add_theme_constant_override( "shadow_outline_size", 7 ); l.mouse_filter = Control.MOUSE_FILTER_IGNORE; ui.add_child( l ); return l
func door( at: Vector3 ) -> Dictionary:
	var best := {}; var bd := 1e9
	for q in w.doors.all: var d: float = w.pl.v3( q.m.pos ).distance_to( at ); if d < bd: bd = d; best = q
	return best
# ---- time and words
func _process( dt: float ):
	sweept += dt; if sweept > 1.: sweept = 0.; sweep()
	T += dt; goalt += dt; goal.modulate.a = clampf( 1.2 - ( goalt - 9. ), .42, 1. ) * clampf( goalt * 2., 0., 1. ); barkt -= dt
	var c: Camera3D = me.cam
	if target != Vector3.INF and not over:
		var d := c.global_position.distance_to( target ); var on := not c.is_position_behind( target ) and d > 1.8; mark.modulate.a = move_toward( mark.modulate.a, .8 if on else 0., dt * 3. )
		if on: var p := c.unproject_position( target ); var z: Vector2 = ui.size; mark.text = "◆\n%d m" % roundi( d ); mark.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; mark.position = Vector2( clampf( p.x, 60, z.x - 60 ), clampf( p.y, 60, z.y - 120 ) ) - mark.size * .5
	else: mark.modulate.a = move_toward( mark.modulate.a, 0., dt * 3. )
	if blast >= 0.: burn( dt )
	tick.emit()
func wait( s: float ): var e := T + s; while T < e: await tick
func until( f: Callable ): while not f.call(): await tick
func say( n: String, at = null ):  # a line from the script: in his ear, or from a place in the house
	var q: Dictionary = lines[ n ]; var s: AudioStream = AudioStreamWAV.load_from_file( "res://snd/vo/%s.wav" % n ) if OS.has_feature( "editor" ) else load( "res://snd/vo/%s.wav" % n ); log_.append( n )
	if at == null: ear.stream = s; ear.volume_db = -3. if n[ 0 ] != "k" else -1.5; ear.play()
	else: spot.stream = s; spot.global_position = at; spot.volume_db = 5.; spot.play()
	subs.text = "%s:  %s" % [ q.who, q.say ]; await wait( ( float( q.t ) + .15 ) * pace ); subs.text = ""
func lines_( a: Array, gap := .35 ):
	for x in a:
		if x is Array: await say( x[ 0 ], x[ 1 ] )
		else: await say( x )
		await wait( gap )
func aim_( s: String, at := Vector3.INF ): goal.text = s; goalt = 0.; target = at
func bark( f, what: String ): if barkt <= 0. and not over: barkt = 1.6; near_voice( what, f )
func near_voice( what: String, f ):
	var n := []; for k in lines: if ( k as String ).begins_with( what + "_" ): n.append( k )
	if n.is_empty() or not is_instance_valid( f ): return
	var a := AudioStreamPlayer3D.new(); var k: String = n.pick_random(); a.stream = AudioStreamWAV.load_from_file( "res://snd/vo/%s.wav" % k ) if OS.has_feature( "editor" ) else load( "res://snd/vo/%s.wav" % k ); a.bus = "Room"; a.unit_size = 4.; a.volume_db = 2.; a.pitch_scale = [ .94, 1., .90, 1.04 ][ f.id % 4 ]; w.add_child( a ); a.global_position = f.position + Vector3( 0, 1.6, 0 ); a.play(); a.finished.connect( a.queue_free )
# ---- soldiers, falling, starting again
func men( a: Array ): spec = a; place()
func place():
	wave.clear()
	for q in spec: var f = w.foe( q[ 0 ], q[ 1 ], q[ 2 ] if q.size() > 2 else "rifle", q[ 3 ] if q.size() > 3 else PackedVector3Array() ); wave.append( f )
func down() -> bool: return wave.all( func( f ): return f.dead )
func away( f ):  # taken out of the world with all he has
	w.foes.erase( f ); w.told_.erase( f ); w.aimers.erase( f ); f.set_physics_process( false )
	for j in f.js: if is_instance_valid( j ): j.queue_free()
	for p in f.parts: p.b.queue_free()
	if is_instance_valid( f.fell ): f.fell.queue_free()
	f.me.body.gone(); for g in f.me.guns.values(): Body.idle.append( g.row ); if is_instance_valid( g.node ): g.node.queue_free()
	f.queue_free()
var sweept := 0.
func sweep( most := 9, dark := false ):  # the oldest of the fallen are taken away while nobody looks: a computer has only so many hands
	var lie: Array = w.foes.filter( func( f ): return f.dead ); var n := lie.size() - most
	for f in lie:
		if n <= 0: return
		var p: Vector3 = f.parts[ 0 ].b.global_position if not f.parts.is_empty() else f.position
		if dark or p.distance_to( me.position ) > 14. and ( me.cam.is_position_behind( p ) or p.distance_to( me.position ) > 70. ): n -= 1; wave.erase( f ); away( f )
func eased( again: bool ):  # who falls often is hit a little less hard, until the next stretch is done
	me.soft = maxf( .45, me.soft - .11 ) if again else minf( 1., me.soft + .3 )
func died():
	if dying or over: return
	dying = true; me.want.fire = false; var s := create_tween(); s.tween_property( veil, "color:a", 1., 1.1 ); await wait( 1.9 )
	for f in wave: if not f.dead: away( f )
	sweep( 0, true ); eased( true ); me.mercy = 3.; me.position = cp; me.yy = cp.y; me.yv = 0.; me.v = Vector3.ZERO; me.velocity = Vector3.ZERO; me.ty = cpyaw; me.ay = cpyaw; me.cy = cpyaw; me.tp = 0.; me.ap = 0.; me.cp = 0.; me.health = 1.; me.hurtt = 9.
	for g in me.me.guns.values(): g.rounds = maxi( g.rounds, int( g.K.mag ) ); g.spare = maxi( g.spare, int( g.K.mag ) * 3 )
	place(); await wait( .4 ); s = create_tween(); s.tween_property( veil, "color:a", 0., 1. ); dying = false
func save( p: Vector3, yaw: float ): cp = p; cpyaw = yaw; eased( false )
func title( a: String, b: String, s: float ):
	card.text = a; card2.text = b; var t := create_tween(); t.tween_property( card, "modulate:a", 1., 1.2 ); t.parallel().tween_property( card2, "modulate:a", 1., 1.6 ); await wait( s ); t = create_tween(); t.tween_property( card, "modulate:a", 0., 1. ); t.parallel().tween_property( card2, "modulate:a", 0., 1. ); await wait( 1. )
func near( p: Vector3, r: float ) -> bool: var d := me.position - p; return Vector2( d.x, d.z ).length() < r and absf( d.y ) < 1.4
# ---- the story
func run():
	beat = 0; await wait( .6 ); title( "FIRST RAIN", "Varenholm, Salt Street 14     3 November 2030, 07:40", 4.2 ); await wait( 1.2 ); var s := create_tween(); s.tween_property( veil, "color:a", 0., 3.2 ); await wait( 3.4 )
	aim_( "Find Ilya Brandt: second floor, on the left", Vector3( 7.9, 1.2, 5.6 ) ); men( [ [ Vector3( 3.72, .02, 5.55 ), 0. ], [ Vector3( 2.5, .02, 3.0 ), 60. ] ] )
	await lines_( [ "q01", "k01", "q02", "k02", "q03", "k03" ] )
	await until( func(): return me.position.y > -1.9 or down() ); beat = 1; save( Vector3( 9.3, -3.06, 5.9 ), 0. )
	if not down():
		for h in [ [ "h01", 1 ], [ "h02", 0 ], [ "h03", 1 ] ]: if wave[ h[ 1 ] ].state == "guard" and not wave[ h[ 1 ] ].dead: await say( h[ 0 ], wave[ h[ 1 ] ].position + Vector3( 0, 1.6, 0 ) ); await wait( .3 )
		aim_( "Halberd soldiers are at a family's door. Stop them", Vector3( 7.57, 1.2, 6.06 ) )
	await until( down ); beat = 2; await wait( 1.1 ); var bath := Vector3( 3.72, 1.3, 6.6 ); aim_( "Somebody is behind the bathroom door", Vector3( 3.72, 1.3, 6.35 ) )
	await until( func(): return near( Vector3( 3.72, .02, 5.8 ), 1.5 ) ); save( Vector3( 5.0, .02, 5.6 ), 90. ); await lines_( [ [ "w01", bath ], "k04", [ "w02", bath ], "k05", [ "w03", bath ], "q04", "k06" ] )
	aim_( "Go up to Brandt's flat", Vector3( 7.57, 4.3, 6.06 ) ); men( [ [ Vector3( 9.0, 3.13, 5.5 ), 180. ], [ Vector3( 2.6, 3.13, 3.6 ), 200. ], [ Vector3( 6.2, 3.13, 3.3 ), 0. ], [ Vector3( 5.9, 3.13, 7.3 ), 170., "pistol" ] ] )
	await until( func(): return me.position.y > 1.0 or down() ); beat = 3; save( Vector3( 6.6, .02, 5.6 ), 90. )
	if not down():
		for h in [ [ "h04", 2 ], [ "h05", 1 ] ]: if wave[ h[ 1 ] ].state == "guard" and not wave[ h[ 1 ] ].dead: await say( h[ 0 ], wave[ h[ 1 ] ].position + Vector3( 0, 1.6, 0 ) ); await wait( .3 )
	await until( down ); beat = 4; save( Vector3( 6.6, 3.13, 5.6 ), -90. ); await wait( 1.2 ); aim_( "See what Brandt was working on", desk() ); await say( "q05" )
	await until( func(): return near( desk(), 1.9 ) and me.cam.global_position.direction_to( desk() ).dot( -me.cam.global_basis.z ) > .5 ); await wait( .6 ); await lines_( [ "k07", "q06", "k08" ] )
	var shut := door( Vector3( 1.24, 3.11, 6.4 ) ); var in_ := Vector3( 1.24, 4.2, 6.9 ); aim_( "One door is still locked", Vector3( 1.24, 4.25, 6.35 ) ); await until( func(): return near( Vector3( 1.24, 3.13, 5.8 ), 1.4 ) ); beat = 5
	await lines_( [ [ "b01", in_ ], "k09", [ "b02", in_ ], "k10", [ "b03", in_ ] ] ); w.ears.at( "handle", w.doors.mid( shut ), -2. ); shut.lock = false; shut.hold = false; await wait( .5 ); w.doors.use( shut, true ); aim_( "Go in", Vector3( 1.9, 3.9, 8.9 ) )
	await until( func(): return near( Vector3( 1.3, 3.13, 7.9 ), 1.35 ) ); target = Vector3.INF; goal.text = ""; var h_ := Vector3( 1.95, 3.85, 8.95 ); await lines_( [ [ "b04", h_ ], "k11", [ "b05", h_ ], [ "b06", h_ ], "k12", [ "b07", h_ ], [ "b08", h_ ], "k13", [ "b09", h_ ] ], .6 )
	beat = 6; save( Vector3( 1.3, 3.13, 7.4 ), 180. ); aim_( "Get to the roof", Vector3( 7.57, 10.5, 6.1 ) ); lines_( [ "k14", "q07", "k15" ] )
	await until( func(): return me.position.y > 9.0 and w.pl.where( me.position ) == "roof" ); beat = 7; target = SUMMIT; aim_( "Look across the river", SUMMIT ); var t0 := T
	await until( func(): return T - t0 > 1.2 and ( me.cam.global_position.direction_to( SUMMIT ).dot( -me.cam.global_basis.z ) > .72 or T - t0 > 9. ) ); target = Vector3.INF; goal.text = ""; flash(); await wait( 9.5 )
	await lines_( [ "q08", "k16" ], .9 ); over = true; me.want.move = Vector2.ZERO; s = create_tween(); s.tween_property( veil, "color:a", 1., 2.6 ); await wait( 3. ); await title( "IRON VIGIL", "Next: The Long Street", 5. ); if ended.is_valid(): ended.call()
func desk() -> Vector3: return Vector3( 2.4, 3.9, 1.0 )
# ---- the hall across the river: a light that was never seen coming, then its sound, two kilometres late
const SUMMIT := Vector3( 180., 26., -900. )
func flash():
	blast = 0.; ball = MeshInstance3D.new(); var m := BoxMesh.new(); m.size = Vector3( 4.4, 5., 4.4 ); ball.mesh = m; cloud = ShaderMaterial.new(); cloud.shader = load( "res://fx/cloud.gdshader" ); m.material = cloud; ball.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; w.add_child( ball )
	cloud.set_shader_parameter( "nz", w.city.sky.get_shader_parameter( "nz" ) ); var c: Color = w.env.fog_light_color.srgb_to_linear(); cloud.set_shader_parameter( "haze", Vector3( c.r, c.g, c.b ) ); ball.position = SUMMIT * Vector3( 1, 0, 1 ) + Vector3( 0, 470, 0 ); ball.scale = Vector3.ONE * 188.; m.custom_aabb = AABB( Vector3( -2.2, -2.5, -2.2 ), Vector3( 4.4, 5., 4.4 ) )
	sun = DirectionalLight3D.new(); sun.light_color = Color( 1., .97, .92 ); sun.shadow_enabled = true; sun.directional_shadow_max_distance = 60.; w.add_child( sun ); sun.look_at_from_position( SUMMIT + Vector3( 0, 190, 0 ), Vector3( 9, 9, 5 ) )
func burn( dt: float ):
	var was := blast; blast += dt; var e := smoothstep( 0., .05, blast ) * ( exp( -( blast - .9 ) * 1.1 ) if blast > .9 else 1. ); white.color.a = clampf( e * 1.15, 0., 1. ) if blast < 6. else 0.; sun.light_energy = 60. * e; sun.visible = e > .002; cloud.set_shader_parameter( "age", blast )
	if was < 2.9 and blast >= 2.9:  # one kilometre at 343 metres a second
		w.ears.own( "thunder", 7., .62 ); w.ears.own( "slam", 0., .6 ); me.shake( 6. ); w.noise( me.position, 0. )
	if blast > 2.9 and blast < 5.5: me.shake( .10 * ( 5.5 - blast ) )
