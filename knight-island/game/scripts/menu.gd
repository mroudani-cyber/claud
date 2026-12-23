class_name Menu extends CanvasLayer
# Title, pause, settings, journal, credits. Big targets, one hand, any screen.
const INK := Color( .055, .048, .040 )
var game: Node3D; var root := Control.new(); var page := "title"; var body: Control; var tab := "Picture"; var th := Theme.new(); var title_f: Font; var text_f: Font; var first: Control
func _ready() -> void:
	layer = 9; title_f = load( "res://ui/title.woff2" ); text_f = load( "res://ui/text.woff2" ); root.set_anchors_preset( Control.PRESET_FULL_RECT ); add_child( root ); th.default_font = text_f; th.default_font_size = 36; var B := Hud.BONE; var G := Hud.GOLD
	var bx := func( bg: Color, line: Color, w := 0 ) -> StyleBoxFlat: var s := StyleBoxFlat.new(); s.bg_color = bg; s.border_color = line; s.set_border_width_all( w ); s.content_margin_left = 26; s.content_margin_right = 26; s.content_margin_top = 12; s.content_margin_bottom = 12; return s
	th.set_stylebox( "normal", "Button", bx.call( Color( 1, 1, 1, .05 ), G ) ); th.set_stylebox( "hover", "Button", bx.call( Color( 1, 1, 1, .11 ), G ) ); th.set_stylebox( "pressed", "Button", bx.call( G, G ) ); th.set_stylebox( "hover_pressed", "Button", bx.call( G.lightened( .1 ), G ) ); th.set_stylebox( "focus", "Button", bx.call( Color( 0, 0, 0, 0 ), Color( G, .9 ), 2 ) ); th.set_stylebox( "disabled", "Button", bx.call( Color( 1, 1, 1, .02 ), G ) )
	th.set_color( "font_color", "Button", B ); th.set_color( "font_hover_color", "Button", B ); th.set_color( "font_focus_color", "Button", B ); th.set_color( "font_pressed_color", "Button", INK ); th.set_color( "font_hover_pressed_color", "Button", INK ); th.set_color( "font_disabled_color", "Button", Color( B, .35 ) ); th.set_color( "font_color", "Label", B )
	var tr := StyleBoxFlat.new(); tr.bg_color = Color( 1, 1, 1, .16 ); tr.content_margin_top = 4; tr.content_margin_bottom = 4; th.set_stylebox( "slider", "HSlider", tr ); var ga := StyleBoxFlat.new(); ga.bg_color = G; ga.content_margin_top = 4; ga.content_margin_bottom = 4; th.set_stylebox( "grabber_area", "HSlider", ga ); th.set_stylebox( "grabber_area_highlight", "HSlider", ga ); var im := Image.create( 44, 44, false, Image.FORMAT_RGBA8 )
	for y in 44: for x in 44: var d := Vector2( x - 21.5, y - 21.5 ).length(); im.set_pixel( x, y, Color( B.r, B.g, B.b, clampf( 21. - d, 0., 1. ) ) )
	var it := ImageTexture.create_from_image( im ); for k: String in [ "grabber", "grabber_highlight", "grabber_disabled" ]: th.set_icon( k, "HSlider", it )
	var sb := StyleBoxFlat.new(); sb.bg_color = Color( B, .25 ); sb.content_margin_left = 5; sb.content_margin_right = 5; for k: String in [ "grabber", "grabber_highlight", "grabber_pressed" ]: th.set_stylebox( k, "VScrollBar", sb )
	th.set_stylebox( "scroll", "VScrollBar", StyleBoxEmpty.new() ); root.theme = th; root.visible = false
func label( t: String, s := 36, f: Font = null, c := Hud.BONE ) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_size_override( "font_size", s )
	if f: l.add_theme_font_override( "font", f )
	l.add_theme_color_override( "font_color", c ); l.mouse_filter = Control.MOUSE_FILTER_IGNORE; return l
func button( t: String, go: Callable, w := 0. ) -> Button: var b := Button.new(); b.text = t; b.custom_minimum_size = Vector2( w, 88 ); b.pressed.connect( func() -> void: Sound.ui( "tick" ); go.call() ); return b
func open( p: String ) -> void:
	page = p; for c in root.get_children(): c.queue_free()
	root.visible = p != ""; first = null; if p == "": return
	var veil := ColorRect.new(); veil.set_anchors_preset( Control.PRESET_FULL_RECT ); var gm := ShaderMaterial.new(); var gs := Shader.new(); gs.code = "shader_type canvas_item;uniform float side=0.;void fragment(){float a=mix(.88,smoothstep(.95,.0,UV.x)*.86,side);COLOR=vec4(.045,.038,.031,a);}"; gm.shader = gs; gm.set_shader_parameter( "side", 1. if p in [ "title", "pause" ] else 0. ); veil.material = gm; root.add_child( veil ); var pad := MarginContainer.new(); pad.set_anchors_preset( Control.PRESET_FULL_RECT ); var safe := maxf( 60., DisplayServer.get_display_safe_area().position.x * 1080. / maxf( get_window().size.y, 1. ) + 40. ) if Settings.phone() else 110.; for q: String in [ "margin_left", "margin_right" ]: pad.add_theme_constant_override( q, int( safe ) )
	pad.add_theme_constant_override( "margin_top", 64 ); pad.add_theme_constant_override( "margin_bottom", 50 ); root.add_child( pad ); var v := VBoxContainer.new(); v.add_theme_constant_override( "separation", 18 ); pad.add_child( v )
	match p:
		"title", "pause":
			var top := Control.new(); top.size_flags_vertical = Control.SIZE_EXPAND_FILL; v.add_child( top ); v.add_child( label( "Knight Island", 118, title_f ) ); var gap := Control.new(); gap.custom_minimum_size.y = 26; v.add_child( gap ); var st: Story = game.story; var b := button( ( "Go on with the story" if st.begun() else "The story" ) if p == "title" else "Go on", func() -> void: ( st.begin( st.ch, st.beat ) if p == "title" else game.menu( false ) ), 520 ); first = b; var two_ := button( "Chapters" if p == "title" or not st.on else "Leave the story", ( open.bind( "chapters" ) if p == "title" or not st.on else func() -> void: st.stop(); game.menu( false ) ), 520 ); var free := button( "Wander freely", func() -> void: game.menu( false ), 520 )
			var over := button( "Go to the island" if game.player.k.global_position.z < Town.Z + 180. else "Go to the City", func() -> void: var c: bool = game.player.k.global_position.z > Town.Z + 180.; game.menu( false ); game.travel( c ), 520 ); for q: Button in ( [ b, two_, free ] if p == "title" else [ b, two_ ] ) + ( [] if st.on else [ over ] ) + [ button( "Journal", open.bind( "journal" ), 520 ), button( "Settings", open.bind( "settings" ), 520 ), button( "Credits", open.bind( "credits" ), 520 ), button( "Leave", func() -> void: game.quit(), 520 ) ]: q.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; q.alignment = HORIZONTAL_ALIGNMENT_LEFT; v.add_child( q )
		"chapters": _head( v, "Chapters" ); _chapters( v )
		"settings": _head( v, "Settings" ); _settings( v )
		"journal": _head( v, "Journal" ); _journal( v )
		"credits": _head( v, "Credits" ); var s := _scroll( v ); var t := label( FileAccess.get_file_as_string( "res://credits.txt" ) + "\nThis game uses Godot Engine, available under this license:\n\n" + Engine.get_license_text(), 30 ); t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; t.size_flags_horizontal = Control.SIZE_EXPAND_FILL; s.add_child( t )
	if first and not game.hud.touch: first.grab_focus.call_deferred()
func _head( v: Control, t: String ) -> void: var h := HBoxContainer.new(); v.add_child( h ); var l := label( t, 68, title_f ); l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; h.add_child( l ); var b := button( "Back", func() -> void: open( "title" if game.player.title else "pause" ), 220 ); h.add_child( b ); first = b
func _scroll( v: Control ) -> VBoxContainer: var s := ScrollContainer.new(); s.size_flags_vertical = Control.SIZE_EXPAND_FILL; s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; s.scroll_deadzone = 12; v.add_child( s ); var m := MarginContainer.new(); m.size_flags_horizontal = Control.SIZE_EXPAND_FILL; m.add_theme_constant_override( "margin_right", 34 ); s.add_child( m ); var o := VBoxContainer.new(); o.add_theme_constant_override( "separation", 14 ); m.add_child( o ); return o
func _journal( v: Control ) -> void:
	var o := _scroll( v ); var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override( "h_separation", 60 ); g.add_theme_constant_override( "v_separation", 14 ); var done: Dictionary = game.journal; v.add_child( label( "%d of %d found" % [ done.size(), Game.JOURNAL.size() ], 32, null, Hud.GOLD ) ); v.move_child( v.get_child( v.get_child_count() - 1 ), 1 ); o.add_child( g )
	for k: String in Game.JOURNAL: var on := done.has( k ); var l := label( Game.JOURNAL[ k ][ 0 ] if on else Game.JOURNAL[ k ][ 1 ], 34, null, Hud.BONE if on else Color( Hud.BONE, .42 ) ); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; l.custom_minimum_size.x = 640; g.add_child( l )
func _chapters( v: Control ) -> void:
	var st: Story = game.story; var o := _scroll( v ); var R := [ "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII" ]
	for i in st.chapters.size():
		var open_ := i <= maxi( st.done, st.ch ); var c: Dictionary = st.chapters[ i ]; var b := button( "%s   %s" % [ R[ i ], c.title if open_ else "..." ], func() -> void: st.begin( i ), 900 ); b.disabled = not open_; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; o.add_child( b )
func _settings( v: Control ) -> void:
	var t := HBoxContainer.new(); t.add_theme_constant_override( "separation", 10 ); v.add_child( t ); var grp := ButtonGroup.new(); var area := VBoxContainer.new(); area.size_flags_vertical = Control.SIZE_EXPAND_FILL; v.add_child( area )
	for n: String in [ "Picture", "Sound", "Controls", "World" ]: var b := Button.new(); b.text = n; b.toggle_mode = true; b.button_group = grp; b.custom_minimum_size = Vector2( 230, 84 ); b.button_pressed = n == tab; t.add_child( b ); b.pressed.connect( func() -> void: Sound.ui( "tick" ); tab = n; _tab( area ) )
	_tab( area )
func _tab( area: Control ) -> void:
	for c in area.get_children(): c.queue_free()
	var o := _scroll( area ); var q := Settings.q; var S := Settings.opt; var ap := func() -> void: game.apply()
	match tab:
		"Picture":
			chips( o, "Quality", "Everything below in one step.", Settings.NAMES, Settings.preset, func( i: int ) -> void: Settings.choose( i ); game.apply(); _tab( area ) )
			if Settings.phone(): chips( o, "Renderer", "Full adds screen-space reflections, bounced light and fog shafts. It works the phone hard. Takes effect the next time you open the game." if not S.plus or Settings.plus() else "Close the game and open it again to use it.", [ "Phone", "Full" ], int( S.plus ), func( i: int ) -> void: Settings.renderer( i == 1 ); _tab( area ) )
			if not Settings.phone(): chips( o, "Window", "F11 switches at any time.", [ "Window", "Full screen" ], int( S.full ), func( i: int ) -> void: S.full = i == 1; game.apply( false ) )
			slide( o, "Sharpness", "Share of the screen's own resolution the world is drawn at.", .5, 1., .05, q.scale, func( x: float ) -> void: q.scale = x; game.apply( false ), "%d%%", 100. )
			chips( o, "Hold the frame rate", "Lowers sharpness for a moment when the scene gets heavy.", [ "Off", "On" ], int( S.auto_res ), func( i: int ) -> void: S.auto_res = i == 1; game.apply( false ) )
			chips( o, "Frame limit", "", [ "30", "60", "120", "None" ], [ 30, 60, 120, 0 ].find( S.fps ), func( i: int ) -> void: S.fps = [ 30, 60, 120, 0 ][ i ]; game.apply( false ) ); part( o, "Shadows", "shadow", [ "Off", "Near", "High", "Full" ] ); part( o, "Water reflections", "reflect", [ "Sky only", "Low", "High", "Full" ] ); part( o, "Grass", "grass", [ "Off", "Thin", "Thick", "Dense" ] )
			chips( o, "Edge smoothing", "", [ "Off", "2x", "4x" ], q.msaa, func( i: int ) -> void: q.msaa = i; game.apply( false ) ); slide( o, "Draw distance", "How far trees keep their full shape.", .6, 1.6, .1, q.reach, func( x: float ) -> void: q.reach = x; game.apply(), "%d%%", 100. )
			if Settings.plus(): part( o, "Contact shade", "ao", [ "Off", "On", "Full" ] ); chips( o, "Bounced light", "", [ "Off", "On" ], int( q.gi ), func( i: int ) -> void: q.gi = i == 1; game.apply() ); chips( o, "Light shafts and fog", "", [ "Off", "On" ], int( q.volume ), func( i: int ) -> void: q.volume = i == 1; game.apply() )
			chips( o, "Bloom", "", [ "Off", "On" ], int( q.bloom ), func( i: int ) -> void: q.bloom = i == 1; game.apply() ); slide( o, "Field of view", "", 50., 85., 1., S.fov, func( x: float ) -> void: S.fov = x; Settings.save(), "%d°" ); chips( o, "Frame counter", "", [ "Off", "On" ], int( game.hud.show_fps ), func( i: int ) -> void: game.hud.show_fps = i == 1 )
		"Sound": slide( o, "Volume", "", 0., 1., .05, S.volume, func( x: float ) -> void: S.volume = x; game.apply( false ), "%d%%", 100. ); slide( o, "Wind and water", "", 0., 1., .05, S.beds, func( x: float ) -> void: S.beds = x; game.apply( false ), "%d%%", 100. )
		"Controls":
			slide( o, "Look speed", "", .3, 2.5, .05, S.sens, func( x: float ) -> void: S.sens = x; Settings.save(), "%d%%", 100. ); chips( o, "Look up and down", "", [ "Normal", "Inverted" ], int( S.invert ), func( i: int ) -> void: S.invert = i == 1; Settings.save() ); slide( o, "Camera shake", "", 0., 1.5, .1, S.shake, func( x: float ) -> void: S.shake = x; Settings.save(), "%d%%", 100. ); chips( o, "On-screen marks", "Compass, crosshair, ammunition.", [ "Hidden", "Shown" ], int( S.hud ), func( i: int ) -> void: S.hud = i == 1; Settings.save() )
			if Settings.phone(): chips( o, "Vibration", "", [ "Off", "On" ], int( S.vibrate ), func( i: int ) -> void: S.vibrate = i == 1; Settings.save() )
			else:
				var l := label( "Move  W A S D      Sprint  Shift      Jump  Space      Roll  Alt or X      Crouch  C\nStrike or fire  left button      Block or aim  right button      Throw dagger  G      Reload  R\nWeapons  1 to 5, Q or wheel      Use  E      Helmet  H      Call her or ask her to wait  T      Shoulder  V", 30, null, Color( Hud.BONE, .75 ) ); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; o.add_child( l )
		"World":
			chips( o, "Helmet", "He takes it off and hangs it on his belt." + ( " The button with the helmet does the same." if Settings.phone() else " The H key does the same." ), [ "On", "Off" ], int( not game.player.k.hat_to ), func( i: int ) -> void: if game.player.k.hat_to == ( i == 1 ): game.menu( false ); game.player.helmet() )
			var K := [ "auto", "clear", "breezy", "cloudy", "rain", "storm" ]; chips( o, "Weather", "", [ "Changing", "Clear", "Breeze", "Cloud", "Rain", "Storm" ], K.find( game.nature.kind ), func( i: int ) -> void: game.nature.set_weather( K[ i ], true ) ); var T := [ 6.6, 9., 13., 17.6, 19.2, 23. ]
			chips( o, "Time of day", "", [ "Dawn", "Morning", "Noon", "Evening", "Dusk", "Night" ], -1, func( i: int ) -> void: game.skies.hour = T[ i ] ); chips( o, "Length of a day", "", [ "Stopped", "1 hour", "30 min", "10 min" ], game.day_i, func( i: int ) -> void: game.day_i = i; game.nature.hour_rate = [ 0., 24. / 3600., 24. / 1800., 24. / 600. ][ i ] )
			o.add_child( button( "Take me back to the cottage", func() -> void: game.player.place( game.player.spawn, game.player.spawn_yaw ); game.wife.warp( game.player.k.global_position ); game.menu( false ), 640 ) ); o.get_child( -1 ).size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	ap = ap
func row( o: Control, t: String, d: String ) -> HBoxContainer:
	var h := HBoxContainer.new(); h.add_theme_constant_override( "separation", 24 ); h.custom_minimum_size.y = 92; var v := VBoxContainer.new(); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.alignment = BoxContainer.ALIGNMENT_CENTER; v.add_child( label( t, 38 ) ); v.get_child( 0 ).autowrap_mode = TextServer.AUTOWRAP_OFF
	if d != "": var l := label( d, 27, null, Color( Hud.BONE, .58 ) ); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; v.add_child( l )
	h.add_child( v ); var r := HBoxContainer.new(); r.custom_minimum_size.x = 860; r.size_flags_vertical = Control.SIZE_SHRINK_CENTER; r.add_theme_constant_override( "separation", 6 ); h.add_child( r ); o.add_child( h ); return r
func chips( o: Control, t: String, d: String, L: Array, at: int, go: Callable ) -> void:
	var r := row( o, t, d ); var g := ButtonGroup.new()
	for i in L.size(): var b := Button.new(); b.text = L[ i ]; b.toggle_mode = true; b.button_group = g; b.custom_minimum_size.y = 80; b.size_flags_horizontal = Control.SIZE_EXPAND_FILL; b.add_theme_font_size_override( "font_size", 32 if L.size() < 5 else 28 ); b.button_pressed = i == at; b.mouse_filter = Control.MOUSE_FILTER_PASS; r.add_child( b ); b.pressed.connect( func() -> void: Sound.ui( "tick" ); go.call( i ) )
func part( o: Control, t: String, key: String, L: Array ) -> void: chips( o, t, "", L, Settings.q[ key ], func( i: int ) -> void: Settings.q[ key ] = i; game.apply() )
func slide( o: Control, t: String, d: String, a: float, b: float, s: float, v: float, go: Callable, f: String, mul := 1. ) -> void:
	var r := row( o, t, d ); var h := HSlider.new(); h.min_value = a; h.max_value = b; h.step = s; h.value = v; h.size_flags_horizontal = Control.SIZE_EXPAND_FILL; h.custom_minimum_size.y = 80; var l := label( f % int( round( v * mul ) ), 32 ); l.custom_minimum_size.x = 110; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; r.add_child( h ); r.add_child( l ); h.value_changed.connect( func( x: float ) -> void: l.text = f % int( round( x * mul ) ); go.call( x ) )
