extends Node
# main.gd : title, settings, pause, what is written over the picture, and the player's hands on keyboard, mouse or gamepad
const Player := preload( "res://src/player.gd" ); const OUTFITS := [ "vigil", "guard" ]; const Place := preload( "res://src/place.gd" ); const World := preload( "res://src/world.gd" ); const TALES := [ { name = "First Rain", script = preload( "res://src/mission1.gd" ), place = "salt14", at = Vector3( 9.1, -3.06, 1.35 ), yaw = 0. }, { name = "The Long Street", script = preload( "res://src/mission2.gd" ), place = "varen", at = Vector3( 60.2, .03, 6.3 ), yaw = -118. } ]; static var which := -1; static var straight := false; var reached := 0; static var part := 0; const Touch := preload( "res://src/touch.gd" ); var pad: Control; var hand := false; var ms: Node; const CFG := "user://settings.cfg"
var w: Node3D; var F := {}; var ui: CanvasLayer; var hud: Control; var menu: Control; var box: VBoxContainer; var head: Label; var cover: ColorRect; var busy: Label; var todo := 0; var note: Label; var state := "load"; var n := 0; var ammo: Label; var hint: Label; var tell: Label; var hurt: ColorRect; var tc: Camera3D; var tt := 0.; var tellt := 0.
var S := { outfit = 0, full = true, vsync = true, scale = 1., aa = 2, shadow = 2, ao = true, sens = .10, fov = 58., vol = .9, invert = false, glow = true, count = false, smooth = true, detail = -1, sheets = 1 }
const DETAIL := [ { scale = .67, aa = 0, shadow = 0, ao = false, glow = false, sheets = 0 }, { scale = .85, aa = 1, shadow = 1, ao = false, glow = true, sheets = 0 }, { scale = 1., aa = 1, shadow = 2, ao = true, glow = true, sheets = 1 }, { scale = 1., aa = 2, shadow = 3, ao = true, glow = true, sheets = 1 } ]
static func guess() -> int:  # what the card in this machine can carry, until it has been measured
	var n := RenderingServer.get_video_adapter_name().to_lower(); var t := RenderingServer.get_video_adapter_type()
	if t != RenderingDevice.DEVICE_TYPE_DISCRETE_GPU: return 0
	for s in [ "rtx 40", "rtx 50", "rtx 308", "rtx 309", "rx 79", "rx 69", "rx 90" ]: if n.contains( s ): return 3
	for s in [ "rtx", "rx 6", "rx 7", "arc", "1070", "1080", "5700" ]: if n.contains( s ) and not n.contains( "laptop" ): return 2
	return 1
func font( k: String ) -> Font: return F[ k ]
func lab( s: String, k: String, z: int, c := Color( .94, .95, .94 ) ) -> Label: var l := Label.new(); l.text = s; l.add_theme_font_override( "font", font( k ) ); l.add_theme_font_size_override( "font_size", z ); l.add_theme_color_override( "font_color", c ); l.add_theme_color_override( "font_shadow_color", Color( 0, 0, 0, .55 ) ); l.add_theme_constant_override( "shadow_offset_y", 1 ); return l
func _ready():
	for f in [ "InterDisplay-Thin", "InterDisplay-Light", "Inter-Regular", "Inter-Medium", "Inter-SemiBold" ]: F[ f.get_slice( "-", 1 ) ] = load( "res://type/%s.otf" % f )
	var c := ConfigFile.new()
	if c.load( CFG ) == OK:
		for k in S: S[ k ] = c.get_value( "s", k, S[ k ] )
	reached = clampi( int( c.get_value( "s", "reached", 0 ) ), 0, TALES.size() - 1 ); if which < 0: which = reached; part = int( c.get_value( "s", "part", 0 ) )
	for a in OS.get_cmdline_user_args(): if a.begins_with( "--mission=" ): which = clampi( int( a.get_slice( "=", 1 ) ) - 1, 0, TALES.size() - 1 ); reached = maxi( reached, which )
	hand = Touch.phone()
	if hand and c.get_value( "s", "phone", 0 ) != 1: S.merge( { scale = .67, aa = 1, shadow = 1, ao = false, fov = 58., smooth = true }, true )
	if hand: S.ao = false; S.vsync = true; get_tree().quit_on_go_back = false
	if not hand and S.detail == -1: S.detail = guess(); S.merge( DETAIL[ S.detail ], true )
	Place.half = S.sheets == 0 and not hand
	if "--window" in OS.get_cmdline_user_args(): S.full = false
	process_mode = Node.PROCESS_MODE_ALWAYS; ui = CanvasLayer.new(); add_child( ui ); hud = Control.new(); hud.set_anchors_and_offsets_preset( Control.PRESET_FULL_RECT ); hud.mouse_filter = Control.MOUSE_FILTER_IGNORE; ui.add_child( hud ); hud.visible = false
	nvr = ColorRect.new(); nvr.set_anchors_and_offsets_preset( Control.PRESET_FULL_RECT ); nvr.mouse_filter = Control.MOUSE_FILTER_IGNORE; nvm = ShaderMaterial.new(); nvm.shader = load( "res://fx/nvg.gdshader" ); nvr.material = nvm; nvr.visible = false; hud.add_child( nvr )
	hurt = ColorRect.new(); hurt.set_anchors_and_offsets_preset( Control.PRESET_FULL_RECT ); hurt.color = Color( .3, 0, 0, 0 ); hurt.mouse_filter = Control.MOUSE_FILTER_IGNORE; hud.add_child( hurt )
	ammo = lab( "", "Medium", 34 ); ammo.set_anchors_and_offsets_preset( Control.PRESET_BOTTOM_RIGHT ); ammo.offset_left = -420; ammo.offset_right = -64; ammo.offset_top = -104; ammo.offset_bottom = -54; ammo.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; hud.add_child( ammo )
	hint = lab( "", "Medium", 24 ); hint.set_anchors_and_offsets_preset( Control.PRESET_CENTER_BOTTOM ); hint.offset_left = -400; hint.offset_right = 400; hint.offset_top = -270; hint.offset_bottom = -230; hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; hud.add_child( hint )
	tell = lab( "", "Regular", 21, Color( .90, .92, .92, .9 ) ); tell.position = Vector2( 64, 56 ); hud.add_child( tell )
	menu = Control.new(); menu.set_anchors_and_offsets_preset( Control.PRESET_FULL_RECT ); ui.add_child( menu ); var sh := TextureRect.new(); var gt := GradientTexture2D.new(); var gr := Gradient.new(); gr.set_color( 0, Color( 0, 0, 0, .82 ) ); gr.set_color( 1, Color( 0, 0, 0, .12 ) ); gt.gradient = gr; sh.texture = gt; sh.set_anchors_and_offsets_preset( Control.PRESET_FULL_RECT ); sh.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; sh.stretch_mode = TextureRect.STRETCH_SCALE; menu.add_child( sh )
	head = lab( "IRON VIGIL", "Thin", 92 ); head.position = Vector2( 120, 150 ); menu.add_child( head ); box = VBoxContainer.new(); box.position = Vector2( 124, 340 ); box.add_theme_constant_override( "separation", 8 ); menu.add_child( box )
	var v := lab( "Test build 0.4", "Regular", 18, Color( .8, .82, .84, .7 ) ); v.set_anchors_and_offsets_preset( Control.PRESET_BOTTOM_LEFT ); v.offset_left = 126; v.offset_top = -80; menu.add_child( v ); menu.visible = false
	cover = ColorRect.new(); cover.color = Color( .010, .011, .013 ); cover.set_anchors_and_offsets_preset( Control.PRESET_FULL_RECT ); ui.add_child( cover ); note = lab( "Loading", "Light", 30 ); note.set_anchors_and_offsets_preset( Control.PRESET_CENTER ); note.offset_left = -500; note.offset_right = 500; note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; cover.add_child( note ); busy = note
	seed( Time.get_ticks_usec() ); apply()
func apply():
	var c := ConfigFile.new()
	for k in S: c.set_value( "s", k, S[ k ] )
	c.set_value( "s", "reached", reached ); c.set_value( "s", "part", part if which == reached else 0 )
	if hand: c.set_value( "s", "phone", 1 )
	c.save( CFG ); var r := get_viewport(); if not hand: DisplayServer.window_set_mode( DisplayServer.WINDOW_MODE_FULLSCREEN if S.full else DisplayServer.WINDOW_MODE_WINDOWED )
	DisplayServer.window_set_vsync_mode( DisplayServer.VSYNC_ENABLED if S.vsync else DisplayServer.VSYNC_DISABLED )
	r.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if S.scale < .99 and not hand else Viewport.SCALING_3D_MODE_BILINEAR; r.scaling_3d_scale = S.scale; r.msaa_3d = [ Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X, Viewport.MSAA_8X ][ S.aa ]; r.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if S.aa == 0 else Viewport.SCREEN_SPACE_AA_DISABLED
	RenderingServer.positional_soft_shadow_filter_set_quality( [ RenderingServer.SHADOW_QUALITY_HARD, RenderingServer.SHADOW_QUALITY_SOFT_LOW, RenderingServer.SHADOW_QUALITY_SOFT_HIGH, RenderingServer.SHADOW_QUALITY_SOFT_ULTRA ][ S.shadow ] ); r.positional_shadow_atlas_size = ( [ 1024, 2048, 4096, 4096 ] if hand else [ 2048, 4096, 8192, 8192 ] )[ S.shadow ]
	AudioServer.set_bus_volume_db( 0, linear_to_db( maxf( S.vol, .0001 ) ) )
	World.casters = [ 1, 3, 5, 9 ][ S.shadow ]; RenderingServer.environment_set_ssao_quality( RenderingServer.ENV_SSAO_QUALITY_MEDIUM if S.aa < 2 else RenderingServer.ENV_SSAO_QUALITY_HIGH, S.aa < 2, .5, 2, 50., 300. )
	if w: w.env.ssao_enabled = S.ao; w.env.glow_enabled = S.glow; w.me.fov = S.fov
func clear():
	for c in box.get_children(): box.remove_child( c ); c.queue_free()
func row( s: String, f: Callable ) -> Button:
	var b := Button.new(); b.text = s; b.flat = true; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.custom_minimum_size = Vector2( 560, 46 if not hand else 74 if head.text != "Settings" else 66 ); b.add_theme_font_override( "font", font( "Regular" ) ); b.add_theme_font_size_override( "font_size", 34 if hand else 28 ); b.add_theme_color_override( "font_color", Color( .84, .86, .86 ) ); b.add_theme_color_override( "font_hover_color", Color( 1., .84, .58 ) ); b.add_theme_color_override( "font_focus_color", Color( 1., .84, .58 ) ); b.pressed.connect( f ); box.add_child( b ); return b
func home():
	clear(); head.text = "IRON VIGIL"; head.position.y = 150; box.position.y = 340; row( "Continue" if state == "pause" or part > 0 else "Play", play ).grab_focus(); row( "Missions", tales ); row( "Settings", settings ); row( "Controls", controls )
	if state == "pause": row( "Start again", func(): begin( which ) )
	row( "Quit", func(): get_tree().quit() )
func tales():
	clear(); head.text = "Missions"
	for i in TALES.size(): var b := row( "%d   %s" % [ i + 1, TALES[ i ].name ] if i <= reached else "%d   Not reached yet" % ( i + 1 ), begin.bind( i ) ); b.disabled = i > reached
	row( "Back", home )
func begin( i: int ):
	which = i; part = 0; straight = true; state = "end"; get_tree().paused = false; get_tree().reload_current_scene()
func pick( name_: String, key: String, vals: Array, says: Array ):
	var i := 0
	for j in vals.size(): if is_equal_approx( float( vals[ j ] ), float( S[ key ] ) ): i = j
	var b: Button; b = row( "%s      %s" % [ name_, says[ i ] ], func(): var j := ( vals.find( vals[ i ] ) + 1 ) % vals.size(); S[ key ] = vals[ j ]; apply(); var at := b.get_index(); settings(); ( box.get_child( at ) as Button ).grab_focus() )
func level() -> int:  # which of the ready-made sets it is
	for i in 4:
		var same := true
		for k in DETAIL[ i ]: if not is_equal_approx( float( DETAIL[ i ][ k ] ), float( S[ k ] ) ): same = false
		if same: return i
	return 4
func settings():
	clear(); head.text = "Settings"
	if hand: head.position.y = 70; box.position.y = 220
	pick( "Outfit", "outfit", [ 0, 1 ], [ "The Knight", "Soldier" ] )
	if not hand: pick( "Window", "full", [ true, false ], [ "Full screen", "Windowed" ] ); pick( "Sync to screen", "vsync", [ true, false ], [ "On", "Off" ] )
	if not hand: row( "Graphics      %s" % [ "Low", "Medium", "High", "Ultra", "Own" ][ level() ], func(): var j := ( level() + 1 ) % 4 if level() < 4 else 0; S.detail = j; S.merge( DETAIL[ j ], true ); apply(); settings(); ( box.get_child( 0 ) as Button ).grab_focus() ); pick( "Textures", "sheets", [ 0, 1 ], [ "Half ( next start )" if not Place.half else "Half", "Full ( next start )" if Place.half else "Full" ] )
	pick( "Render scale", "scale", [ 1., .85, .77, .67, .5 ], [ "100 %", "85 %", "77 %", "67 %", "50 %" ] ); pick( "Edge smoothing", "aa", [ 0, 1, 2, 3 ], [ "Fast", "2x", "4x", "8x" ] ); pick( "Shadows", "shadow", [ 0, 1, 2, 3 ], [ "Low", "Medium", "High", "Ultra" ] )
	if not hand: pick( "Contact shading", "ao", [ true, false ], [ "On", "Off" ] )
	pick( "Field of view", "fov", [ 50., 58., 66., 74. ], [ "80", "90", "100", "107" ] ); pick( "Look speed" if hand else "Mouse speed", "sens", [ .04, .06, .08, .10, .13, .17, .22 ], [ "1", "2", "3", "4", "5", "6", "7" ] ); pick( "Invert look", "invert", [ false, true ], [ "Off", "On" ] ); pick( "Volume", "vol", [ 0., .25, .5, .75, .9, 1. ], [ "Off", "25 %", "50 %", "75 %", "90 %", "100 %" ] ); pick( "Keep it smooth", "smooth", [ true, false ], [ "On", "Off" ] ); pick( "Show frames per second", "count", [ false, true ], [ "Off", "On" ] ); row( "Back", home )
func key( k: int ) -> String: return OS.get_keycode_string( DisplayServer.keyboard_get_keycode_from_physical( k ) )
func controls():
	clear(); head.text = "Controls"
	for q in [ [ "Left thumb", "Walk; push far to run" ], [ "Right thumb", "Look around" ], [ "Cartridges", "Fire. Keep the thumb there to turn while firing" ], [ "Cross", "Aim; then 2x to 6x beside it" ], [ "Yellow ring", "Open a door, switch a light" ], [ "Arrows on the left", "Lean round a corner" ], [ "Two rings", "Night vision" ] ] if hand else [ [ "%s %s %s %s" % [ key( KEY_W ), key( KEY_A ), key( KEY_S ), key( KEY_D ) ], "Walk" ], [ key( KEY_N ), "Night vision" ], [ "Shift", "Run" ], [ key( KEY_C ), "Crouch" ], [ "%s  %s" % [ key( KEY_Q ), key( KEY_E ) ], "Lean" ], [ "Right mouse", "Aim" ], [ "Left mouse", "Fire" ], [ key( KEY_R ), "Reload" ], [ key( KEY_F ), "Open or close a door" ], [ key( KEY_V ), "Kick" ], [ "1  2  or wheel", "Rifle, pistol" ], [ "Wheel while aiming", "Scope 2x to 6x" ], [ key( KEY_L ), "Lights in this room" ], [ "Esc", "Pause" ] ]:
		var h := HBoxContainer.new(); var z := 34 if hand else 24; var a := lab( q[ 0 ], "Medium", z ); a.custom_minimum_size.x = 370 if hand else 260; h.add_child( a ); h.add_child( lab( q[ 1 ], "Regular", z, Color( .84, .86, .86 ) ) ); box.add_child( h )
	row( "Back", home )
func play():
	if Player.outfit != OUTFITS[ int( S.outfit ) ]: straight = true; state = "end"; get_tree().paused = false; get_tree().reload_current_scene(); return   # he goes and changes
	var first := state == "title"; state = "play"; w.seent = 0.; menu.visible = false; hud.visible = true; get_tree().paused = false; w.me.cam.current = true; Input.emulate_mouse_from_touch = not hand
	if not hand: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if first:
		if "from" in ms: ms.from = part
		ms.run()
func say_( s: String ): tell.text = s; tellt = 9.
func stop():
	Input.emulate_mouse_from_touch = true; if pad: pad.drop()
	state = "pause"; get_tree().paused = true; menu.visible = true; hud.visible = false; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; home()
func _notification( what ):
	if what in [ NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED ] and state == "play" and not "--window" in OS.get_cmdline_user_args(): stop()
	if what != NOTIFICATION_WM_GO_BACK_REQUEST: return
	if state == "play": stop()
	elif state in [ "pause", "title" ] and head.text != "IRON VIGIL": home()
	elif state == "pause": play()
func _unhandled_input( e: InputEvent ):
	if state != "play": if state == "pause" and e is InputEventKey and e.pressed and e.physical_keycode == KEY_ESCAPE: play(); return
	if state != "play": return
	var m = w.me
	if e is InputEventMouseMotion: var k: float = S.sens * lerpf( 1., .62 if m.me.gun == null or m.me.gun.name != "rifle" else 1.5 / m.scope.zoom, m.me.aim ); m.want.look += Vector2( -e.relative.x, e.relative.y * ( -1. if S.invert else 1. ) ) * k
	elif e is InputEventMouseButton and e.pressed and e.button_index in [ MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN ]:
		if m.me.aim > .5 and m.me.gun and m.me.gun.name == "rifle": m.scope.change( 1 if e.button_index == MOUSE_BUTTON_WHEEL_UP else -1 )
		else: m.act.append( "swap" )
	elif e is InputEventJoypadButton and e.pressed:
		match e.button_index:
			JOY_BUTTON_X: m.act.append( "use" if not m.near_.is_empty() else "reload" )
			JOY_BUTTON_Y: m.act.append( "swap" )
			JOY_BUTTON_DPAD_UP: w.goggles()
			JOY_BUTTON_RIGHT_STICK: m.act.append( "kick" )
			JOY_BUTTON_START: stop()
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.physical_keycode:
			KEY_ESCAPE: stop()
			KEY_R: m.act.append( "reload" )
			KEY_F: m.act.append( "use" )
			KEY_N: w.goggles()
			KEY_V: m.act.append( "kick" )
			KEY_1: if m.me.gun and m.me.gun.name != "rifle": m.act.append( "swap" )
			KEY_2: if m.me.gun and m.me.gun.name != "pistol": m.act.append( "swap" )
			KEY_L: var r: String = w.pl.where( m.position ); w.pl.lamp( r, 0. if w.pl.lampon.get( r, 1. ) > .5 else 1. ); w.ears.own( "click", -8. )
var nvr: ColorRect; var nvm: ShaderMaterial
static func goggled( r: ColorRect, m: ShaderMaterial, w_ ):
	r.visible = w_.nvs > .001; if not r.visible: return
	var z: Vector2 = r.get_viewport_rect().size; for a in [ [ "t", Time.get_ticks_msec() / 1000. ], [ "asp", z.x / z.y ], [ "slide", smoothstep( .25, .85, w_.nvs ) ], [ "on", smoothstep( .8, 1., w_.nvs ) ], [ "dark", smoothstep( 6., 60., w_.exp_ ) ] ]: m.set_shader_parameter( a[ 0 ], a[ 1 ] )
func dn( k: int ) -> float: return 1. if Input.is_physical_key_pressed( k ) else 0.
func ax( a: int ) -> float: var x := Input.get_joy_axis( 0, a ); return x if absf( x ) > .14 else 0.
var ft := .016; var keepw := 0.; var less := 0.; var lesst := 0.; var fps: Label
func watch( dt: float ):  # how long a picture takes; when the machine can not keep up, first the scope and then the fineness gives way, and comes back when there is time
	ft = lerpf( ft, minf( dt, .2 ), .05 ); lesst += dt
	if fps == null: fps = lab( "", "Medium", 20, Color( .8, 1., .8, .9 ) ); fps.set_anchors_and_offsets_preset( Control.PRESET_TOP_RIGHT ); fps.offset_left = -330; fps.offset_right = -40; fps.offset_top = 30; fps.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; hud.add_child( fps )
	fps.visible = S.count; if S.count: fps.text = "%d FPS   %.1f ms   %d %%" % [ roundi( 1. / ft ), ft * 1000., roundi( get_viewport().scaling_3d_scale * 100. ) ]
	if lesst < .75: return
	lesst = 0.; var was := less; keepw -= .75; if ft > .0195: keepw = 20.   # it waits a while before it asks for more again
	less = 0. if not S.smooth else clampf( less + ( .15 if ft > .0195 else -.05 if ft < .0172 and keepw <= 0. else 0. ), 0., 1. ); w.me.scope.slow = clampf( less * 1.6, 0., 1. )
	if less >= .9 and S.smooth and S.detail > 0 and not hand and level() < 4: S.detail -= 1; S.merge( DETAIL[ S.detail ], true ); less = .2; apply(); say_( "Graphics set to %s so that it runs smoothly" % [ "Low", "Medium", "High" ][ S.detail ] ); return
	if less != was: var k: float = S.scale * lerpf( 1., .55, clampf( less * 1.4 - .4, 0., 1. ) ); var r := get_viewport(); r.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if k < .99 and not hand else Viewport.SCALING_3D_MODE_BILINEAR; r.scaling_3d_scale = k
func again():  # a mission is over: the next one, or back to the beginning
	part = 0; var more := which + 1 < TALES.size(); which = mini( which + 1, TALES.size() - 1 ); reached = maxi( reached, which ); apply(); straight = more; state = "end"; get_tree().paused = false; get_tree().reload_current_scene()
func _process( dt: float ):
	if state == "play" and ms and "from" in ms and ms.beat > part and ms.beat < 4: part = ms.beat; apply()   # how far he has come is kept
	if state == "load":
		n += 1
		if n == 4:
			Player.outfit = OUTFITS[ int( S.outfit ) ]; w = World.new(); add_child( w ); w.process_mode = Node.PROCESS_MODE_PAUSABLE; var M: Dictionary = TALES[ which ]; w.setup( M.place, M.at, M.yaw ); ms = M.script.new(); add_child( ms ); ms.setup( w, hud, F ); ms.ended = again; tc = Camera3D.new(); w.add_child( tc ); tc.near = .05; tc.fov = 58; tc.current = true; tc.fov = 90; tc.look_at_from_position( Vector3( 0, 150, 0 ), Vector3( 0, 0, 0 ), Vector3.FORWARD ); apply(); DisplayServer.window_set_vsync_mode( DisplayServer.VSYNC_DISABLED ); todo = 15 * ( w.pl.caught.size() + ( w.city.pl.caught.size() if w.city and w.city.pl != w.pl else 0 ) )   # from up there every room is in sight: only then does the engine take the pictures they mirror
		if n == 5 and hand: pad = Touch.new(); pad.main = self; hud.add_child( pad ); w.hard_ *= .7; ammo.visible = false; hint.visible = false; w.me.scope.fine = 512; w.me.scope.vpo.positional_shadow_atlas_size = 1024
		if n > 4: busy.text = "Loading   %d %%" % mini( 99, roundi( 100. * ( n - 4 ) / todo ) )
		if n > 4 and n >= 14 + todo: state = "title"; w.seent = 1e9; tc.fov = 58; busy.visible = false; apply(); cover.visible = false; menu.visible = true; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; home(); if straight: straight = false; play()
		return
	if state == "title" and which > 0: tt += dt; tc.look_at_from_position( Vector3( 92. + .5 * sin( tt * .09 ), 1.75, 1.6 ), Vector3( 60., 3.2 + .3 * sin( tt * .07 ), -1. ) ); return
	if state == "title": tt += dt; tc.look_at_from_position( Vector3( 1.0 + .25 * sin( tt * .11 ), 1.5 + .04 * sin( tt * .17 ), 3.9 + .15 * sin( tt * .08 ) ), Vector3( 3.6 + .5 * sin( tt * .07 ), .95, 1.4 ) ); return
	if state != "play": return
	watch( dt ); var m = w.me; var held: bool = ms.dying or ms.over
	m.want.move = Vector2( dn( KEY_D ) - dn( KEY_A ) + ax( JOY_AXIS_LEFT_X ), dn( KEY_W ) - dn( KEY_S ) - ax( JOY_AXIS_LEFT_Y ) ); m.want.look += Vector2( -ax( JOY_AXIS_RIGHT_X ), ax( JOY_AXIS_RIGHT_Y ) ) * dt * 150.; m.want.sprint = dn( KEY_SHIFT ) > 0. or Input.is_joy_button_pressed( 0, JOY_BUTTON_LEFT_STICK ); m.want.crouch = dn( KEY_C ) + dn( KEY_CTRL ) > 0. or Input.is_joy_button_pressed( 0, JOY_BUTTON_B ); m.want.lean = dn( KEY_E ) - dn( KEY_Q ); m.want.aim = Input.is_mouse_button_pressed( MOUSE_BUTTON_RIGHT ) or ax( JOY_AXIS_TRIGGER_LEFT ) > .4; m.want.fire = Input.is_mouse_button_pressed( MOUSE_BUTTON_LEFT ) or ax( JOY_AXIS_TRIGGER_RIGHT ) > .4
	if pad:
		var q: Dictionary = pad.step( dt ); if q.go != Vector2.ZERO: m.want.move = q.go
		m.want.look += q.look * S.sens * ( Vector2( 1, -1 ) if S.invert else Vector2.ONE ); m.want.sprint = m.want.sprint or q.run; m.want.crouch = m.want.crouch or q.crouch; m.want.aim = q.aim or ax( JOY_AXIS_TRIGGER_LEFT ) > .4; m.want.fire = q.fire or ax( JOY_AXIS_TRIGGER_RIGHT ) > .4
		if q.lean != 0.: m.want.lean = q.lean
	if held: m.want.move = Vector2.ZERO; m.want.fire = false; m.want.sprint = false; m.act.clear()
	goggled( nvr, nvm, w ); var g = m.me.gun; ammo.text = "%d / %d" % [ g.rounds, g.spare ] if g else ""; hint.text = ( m.near_.say if m.near_.get( "q", {} ).get( "lock", false ) else "%s   %s" % [ key( KEY_F ), m.near_.say ] ) if not m.near_.is_empty() else ""; hurt.color.a = clampf( 1. - m.health, 0., .6 ); tellt -= dt; tell.modulate.a = clampf( tellt, 0., 1. )
