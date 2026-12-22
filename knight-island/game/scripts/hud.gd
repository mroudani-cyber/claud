class_name Hud extends CanvasLayer
# On-screen: crosshair, ammunition, breath and blood, compass, words, and the touch controls. Drawn, not pictured, so it is sharp on any screen.
const BONE := Color( .94, .90, .82 ); const GOLD := Color( .84, .68, .38 ); const RED := Color( .72, .16, .11 )
const PLACES := { "Cottage" = Vector3( 117, 0, -46 ), "Falls" = Vector3( 74, 0, -112 ), "Camp" = Vector3( 30, 0, 150 ), "Temple" = Vector3( -78, 0, 60 ), "Jetty" = Vector3( -134, 0, 404 ), "The skiff" = Vector3( 214, 0, -398 ), "The City" = Vector3( 74, 0, -1130 ), "Deep wood" = Vector3( -275, 0, 60 ) }
var pl: Player; var n: Nature; var c := Pad.new(); var under := ColorRect.new(); var black := ColorRect.new(); var sub := Label.new(); var note := Label.new(); var note2 := Label.new(); var sub_t := 0.; var note_t := 0.; var fade := 0.; var touch := false; var show := false; var tex := {}; var title_f: Font; var text_f: Font; var fps_l := Label.new(); var show_fps := false
func buzz( ms: int ) -> void: if touch and Settings.opt.vibrate: Input.vibrate_handheld( ms, .6 )
func _ready() -> void:
	layer = 5; title_f = load( "res://ui/title.woff2" ); text_f = load( "res://ui/text.woff2" ); for i: String in Knight.MODES + [ "dagger", "shield", "helm" ]: tex[ i ] = load( "res://ui/%s.png" % i )
	touch = Settings.phone(); var m := ShaderMaterial.new(); m.shader = load( "res://shaders/under.gdshader" ); under.material = m; under.set_anchors_preset( Control.PRESET_FULL_RECT ); under.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child( under ); c.h = self; c.set_anchors_preset( Control.PRESET_FULL_RECT ); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child( c )
	for a: Array in [ [ sub, 40, text_f, -210, BONE ], [ note, 34, title_f, 0, BONE ], [ note2, 32, text_f, 0, BONE ] ]:
		var l: Label = a[ 0 ]; l.add_theme_font_override( "font", a[ 2 ] ); l.add_theme_font_size_override( "font_size", a[ 1 ] ); l.add_theme_color_override( "font_color", a[ 4 ] ); l.add_theme_color_override( "font_shadow_color", Color( 0, 0, 0, .55 ) ); l.add_theme_constant_override( "shadow_offset_x", 0 ); l.add_theme_constant_override( "shadow_offset_y", 2 ); l.add_theme_constant_override( "shadow_outline_size", 14 ); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.mouse_filter = Control.MOUSE_FILTER_IGNORE; l.anchor_left = .22; l.anchor_right = .78; add_child( l )
	sub.anchor_top = 1.; sub.anchor_bottom = 1.; sub.offset_top = -190; sub.offset_bottom = -60; sub.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM; note.offset_top = 150; note2.offset_top = 196; fps_l.position = Vector2( 40, 1000 ); fps_l.add_theme_font_size_override( "font_size", 24 ); add_child( fps_l ); black.color = Color( 0, 0, 0, 0 ); black.set_anchors_preset( Control.PRESET_FULL_RECT ); black.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child( black )
func say( t: String ) -> void: sub.text = t; sub_t = 2.4 + t.length() * .06
func toast( a: String, b: String ) -> void: note.text = a; note2.text = b; note_t = 4.6; Sound.ui( "clang", -26. )
func step( dt: float ) -> void:
	sub_t -= dt; note_t -= dt; sub.modulate.a = clampf( sub_t * 2., 0., 1. ) if show else 0.; note.modulate.a = clampf( note_t * 1.5, 0., 1. ) * clampf( ( 4.6 - note_t ) * 3., 0., 1. ) * float( show ); note2.modulate.a = note.modulate.a; black.color.a = fade; fps_l.visible = show_fps; if show_fps: fps_l.text = "%d fps   scale %.2f" % [ Engine.get_frames_per_second(), get_viewport().scaling_3d_scale ]
	var e := pl.cam.global_position; var u := smoothstep( .02, -.05, e.y - Land.water_level( e.x, e.z ) ) if Land.water_level( e.x, e.z ) > -100. else 0.; var m: ShaderMaterial = under.material; m.set_shader_parameter( "under", u ); m.set_shader_parameter( "hurt", clampf( pl.hurt * .5 + ( 1. - pl.k.health / 100. ) * .9, 0., 1. ) ); m.set_shader_parameter( "drops", clampf( n.rain * .8 * ( 1. - n.sheltered( e ) ), 0., .6 ) if Settings.q.tier > 1 else 0. ); n.snd.under( u ); under.visible = Settings.q.tier > 0 or u > 0. or pl.hurt > 0.
	c.visible = show; c.step( dt ); c.queue_redraw()
func _input( e: InputEvent ) -> void:
	if e is InputEventScreenTouch or e is InputEventScreenDrag: touch = true
	elif e is InputEventKey or e is InputEventJoypadButton or e is InputEventMouseMotion and e.device != InputEvent.DEVICE_ID_EMULATION and not Settings.phone(): touch = false
	if show and touch and not pl.frozen: c.finger( e )
class Pad extends Control:
	var h: Hud; var B := {}; var on := {}; var stick_i := -1; var s0 := Vector2.ZERO; var s1 := Vector2.ZERO; var look_i := -1; var lock := false; var hit := 0.; var wheel := false; var glow := {}
	func at( n: String ) -> Vector2: var b: Array = B[ n ]; return Vector2( size.x + b[ 0 ] if b[ 0 ] < 0 else b[ 0 ], size.y + b[ 1 ] if b[ 1 ] < 0 else b[ 1 ] )
	func _init() -> void: B = { attack = [ -235, -235, 100 ], aim = [ -455, -150, 72 ], roll = [ -430, -345, 62 ], jump = [ -240, -455, 64 ], reload = [ -88, -385, 54 ], crouch = [ -630, -110, 54 ], throw = [ -88, -520, 54 ], swap = [ -100, -690, 74 ], use = [ -640, -290, 66 ], menu = [ 90, 80, 46 ], call = [ 210, 80, 46 ], helm = [ 330, 80, 46 ] }
	func act( n: String, down: bool ) -> void:
		var p := h.pl; if down: glow[ n ] = 1.
		match n:
			"attack": p.held.attack = down; if down: p.tap( "attack" )
			"aim":
				if h.pl.k.mode in [ "shotgun", "revolver" ]:
					if down: p.held.aim = not p.held.get( "aim", false )
				else: p.held.aim = down
			"swap":
				if down: p.cycle( 1 ); p.held.aim = false
			"menu":
				if down: h.get_parent().menu( true )
			_:
				if n in [ "jump", "crouch" ]: p.held[ n ] = down
				if down: p.tap( n )
	func finger( e: InputEvent ) -> void:
		if e is InputEventScreenTouch:
			if e.pressed:
				for n: String in B: if at( n ).distance_to( e.position ) < B[ n ][ 2 ] * 1.18 and ( n != "use" or h.pl.hint ): on[ e.index ] = n; act( n, true ); return
				if e.position.x < size.x * .42 and stick_i < 0: stick_i = e.index; s0 = e.position; s1 = e.position; lock = false
				elif look_i < 0: look_i = e.index
			else:
				if on.has( e.index ): act( on[ e.index ], false ); on.erase( e.index )
				if e.index == stick_i: stick_i = -1; h.pl.stick = Vector2.ZERO; h.pl.held.sprint = false
				if e.index == look_i: look_i = -1
		elif e is InputEventScreenDrag:
			if e.index == stick_i:
				s1 = e.position; var d := s1 - s0; var R := 120.; if d.length() > R * 1.6: s0 = s1 - d.normalized() * R * 1.6
				var v := ( d / R ).limit_length( 1. ); h.pl.stick = Vector2( v.x, -v.y ); h.pl.held.sprint = d.length() > R * 1.35 and v.y < -.5
			elif e.index == look_i or on.get( e.index, "" ) in [ "attack", "aim" ]: h.pl.look += e.relative * .0034
	func drop() -> void: on.clear(); stick_i = -1; look_i = -1; h.pl.stick = Vector2.ZERO; h.pl.held.clear()
	func step( dt: float ) -> void: for k: String in glow: glow[ k ] = maxf( 0., glow[ k ] - dt * 4. )
	func pic( t: Texture2D, p: Vector2, s: float, col: Color ) -> void: draw_texture_rect( t, Rect2( p + Vector2( 0, 3 ) - Vector2.ONE * s * .5, Vector2.ONE * s ), false, Color( 0, 0, 0, col.a * .55 ) ); draw_texture_rect( t, Rect2( p - Vector2.ONE * s * .5, Vector2.ONE * s ), false, col )
	func words( f: Font, p: Vector2, t: String, s: int, col: Color, mid := true ) -> void: var w := f.get_string_size( t, HORIZONTAL_ALIGNMENT_LEFT, -1, s ).x if mid else 0.; draw_string_outline( f, p - Vector2( w * .5, 0 ), t, HORIZONTAL_ALIGNMENT_LEFT, -1, s, 8, Color( 0, 0, 0, col.a * .5 ) ); draw_string( f, p - Vector2( w * .5, 0 ), t, HORIZONTAL_ALIGNMENT_LEFT, -1, s, col )
	func _draw() -> void:
		var p := h.pl; var k := p.k; var mid := size * .5; var bone := Hud.BONE; if not Settings.opt.hud:
			if h.touch: _touch()
			return
		# crosshair
		var gun := k.mode in [ "shotgun", "revolver" ]; if gun and k.aim > .3:
			var g := ( 30. if k.mode == "shotgun" else 11. ) * ( 1. + p.hv.length() * .3 + k.kick.x.length() * 9. ); var a := smoothstep( .3, 1., k.aim ); for q in 4: var d := Vector2.RIGHT.rotated( q * PI * .5 + ( PI * .25 if k.mode == "shotgun" else 0. ) ); draw_line( mid + d * g, mid + d * ( g + 12. ), Color( 0, 0, 0, .45 * a ), 5. ); draw_line( mid + d * g, mid + d * ( g + 12. ), Color( bone, a ), 2. )
		draw_circle( mid, 3.4, Color( 0, 0, 0, .4 ) ); draw_circle( mid, 2., Color( bone, .8 ) )
		_compass( Vector2( mid.x, 58 ) ); var L := 62. if not h.touch else 62.; var y := size.y - 66. if not h.touch else 150.; var lw := 330.
		if k.health < 99.5: _bar( Vector2( L, y ), lw, k.health / 100., Hud.RED )
		if p.under or p.breath < .98: _bar( Vector2( mid.x - 150., size.y * .86 ), 300., p.breath, Color( .55, .82, .92 ) )
		if p.stamina < .99: _bar( Vector2( L, y + 18. ), lw * .8, p.stamina, Color( .78, .74, .60 ) )
		if h.touch: _touch()
		else:
			var q := size - Vector2( 150, 118 ); pic( h.tex[ k.mode ], q, 150., Color( bone, .92 ) ); _ammo( q + Vector2( -92, -8 ) ); if p.daggers > 0: pic( h.tex.dagger, size - Vector2( 292, 70 ), 46., Color( bone, .7 ) ); words( h.text_f, size - Vector2( 322, 60 ), str( p.daggers ), 28, Color( bone, .8 ) )
		if p.hint and p.hint.has( "text" ) and not h.touch: var t: String = p.hint.text; var o := Vector2( mid.x, size.y * .70 ); var w := h.text_f.get_string_size( t, HORIZONTAL_ALIGNMENT_LEFT, -1, 34 ).x; draw_circle( o - Vector2( w * .5 + 34, 11 ), 22., Color( 0, 0, 0, .5 ) ); draw_arc( o - Vector2( w * .5 + 34, 11 ), 22., 0, TAU, 32, Color( bone, .8 ), 2., true ); words( h.text_f, o - Vector2( w * .5 + 34, 1 ), "E", 28, bone ); words( h.text_f, o + Vector2( 8, 0 ), t, 34, bone )
	func _bar( q: Vector2, w: float, v: float, c: Color ) -> void: draw_rect( Rect2( q - Vector2( 2, 2 ), Vector2( w + 4, 11 ) ), Color( 0, 0, 0, .45 ) ); draw_rect( Rect2( q, Vector2( w * clampf( v, 0., 1. ), 7 ) ), Color( c, .92 ) )
	func _ammo( q: Vector2 ) -> void:
		var k := h.pl.k; if not k.mode in [ "shotgun", "revolver" ]: return
		var have := k.shells if k.mode == "shotgun" else k.rounds; for i in 6: var o := q - Vector2( i * 17., 0 ); draw_rect( Rect2( o - Vector2( 5, 17 ), Vector2( 10, 34 ) ), Color( 0, 0, 0, .45 ) ); draw_rect( Rect2( o - Vector2( 3, 15 ), Vector2( 6, 30 ) ), Color( Hud.RED if k.mode == "shotgun" else Hud.GOLD, .95 ) if i < have else Color( 1, 1, 1, .14 ) ); if i < have: draw_rect( Rect2( o + Vector2( -3, 9 ), Vector2( 6, 6 ) ), Hud.GOLD )
	func _compass( o: Vector2 ) -> void:
		var yaw := h.pl.cy; var W := 330.; var F := 1.15; for i in 24: var a := wrapf( yaw - i * TAU / 24., -PI, PI ); if absf( a ) < F: var x := a / F * W; var f := 1. - pow( absf( a ) / F, 3. ); var big := i % 6 == 0; draw_line( o + Vector2( x, 6 ), o + Vector2( x, 18 if big else 12 ), Color( Hud.BONE, .7 * f ), 2. ); if big: words( h.title_f, o + Vector2( x, -4 ), [ "S", "E", "N", "W" ][ i / 6 ], 26, Color( Hud.BONE, .9 * f ) )
		var e := h.pl.k.global_position
		for n: String in Hud.PLACES: var v: Vector3 = Hud.PLACES[ n ] - e; v.y = 0.; var a := wrapf( yaw - atan2( v.x, v.z ), -PI, PI ); var d := v.length(); if absf( a ) < F and d > 14.: var x := a / F * W; var f := 1. - pow( absf( a ) / F, 3. ); var q := o + Vector2( x, 30 ); draw_colored_polygon( [ q + Vector2( 0, -7 ), q + Vector2( 6, 0 ), q + Vector2( 0, 7 ), q + Vector2( -6, 0 ) ], Color( Hud.GOLD, f ) ); if absf( a ) < .14: words( h.text_f, q + Vector2( 0, 34 ), "%s  %d m" % [ n, int( d ) ], 26, Color( Hud.BONE, .9 ) )
	func _touch() -> void:
		var p := h.pl; var k := p.k; var b := Hud.BONE; if stick_i >= 0: draw_circle( s0, 124., Color( 0, 0, 0, .16 ) ); draw_arc( s0, 124., 0, TAU, 64, Color( b, .30 ), 3., true ); var d := ( s1 - s0 ).limit_length( 124. ); draw_circle( s0 + d, 50., Color( b, .34 ) ); if p.held.get( "sprint", false ): draw_arc( s0, 134., -PI * .75, -PI * .25, 24, Color( Hud.GOLD, .9 ), 5., true )
		for n: String in B:
			if n == "use" and not ( p.hint and p.hint.has( "text" ) ): continue
			if n == "reload" and not k.mode in [ "shotgun", "revolver", "torch" ]: continue
			var o := at( n ); var r: float = B[ n ][ 2 ]; var g: float = glow.get( n, 0. ); var lit: bool = n == "aim" and p.held.get( "aim", false ) or n == "crouch" and p.crouch_on; draw_circle( o, r, Color( .06, .05, .04, .30 + .1 * g ) ); draw_arc( o, r, 0, TAU, 56, Color( Hud.GOLD if lit else b, .95 if lit else .38 + g * .5 ), 3., true ); var c := Color( b, .88 )
			match n:
				"attack": pic( h.tex[ k.mode ], o, r * 1.45, c ); if k.mode in [ "shotgun", "revolver" ]: _ammo( o + Vector2( 43, -r - 30 ) )
				"aim":
					if k.mode in [ "sword", "torch" ]: pic( h.tex.shield if k.mode == "sword" else h.tex.torch, o, r * 1.05, c )
					else: draw_arc( o, r * .42, 0, TAU, 32, c, 3., true ); for q in 4: var d := Vector2.RIGHT.rotated( q * PI * .5 ); draw_line( o + d * r * .30, o + d * r * .60, c, 3., true )
				"throw": pic( h.tex.dagger, o - Vector2( 6, 0 ), r * 1.2, c ); words( h.text_f, o + Vector2( r * .52, r * .62 ), str( p.daggers ), 30, c )
				"swap": var m: String = Knight.MODES[ ( Knight.MODES.find( k.mode ) + 1 ) % 5 ]; pic( h.tex[ m ], o, r * 1.3, Color( b, .75 ) )
				"jump": for q in 2: var y := -r * .10 + q * r * .34; draw_polyline( [ o + Vector2( -r * .36, y + r * .1 ), o + Vector2( 0, y - r * .28 ), o + Vector2( r * .36, y + r * .1 ) ], c, 4.5, true )
				"roll": draw_arc( o, r * .40, -PI * .1, PI * 1.45, 28, c, 4.5, true ); var e := o + Vector2( cos( -PI * .1 ), sin( -PI * .1 ) ) * r * .40; draw_colored_polygon( [ e + Vector2( -14, 0 ), e + Vector2( 14, 0 ), e + Vector2( 0, -20 ) ], c )
				"crouch": draw_polyline( [ o + Vector2( -r * .36, -r * .16 ), o + Vector2( 0, r * .2 ), o + Vector2( r * .36, -r * .16 ) ], c, 4.5, true ); draw_line( o + Vector2( -r * .36, r * .42 ), o + Vector2( r * .36, r * .42 ), c, 4.5, true )
				"reload": draw_arc( o, r * .42, PI * .1, PI * 1.6, 28, c, 4.5, true ); var e := o + Vector2( cos( PI * 1.6 ), sin( PI * 1.6 ) ) * r * .42; draw_colored_polygon( [ e + Vector2( -4, -15 ), e + Vector2( 19, -2 ), e + Vector2( -4, 13 ) ], c )
				"menu": for q in 3: draw_line( o + Vector2( -16, -12 + q * 12 ), o + Vector2( 16, -12 + q * 12 ), c, 3.5, true )
				"call": draw_arc( o + Vector2( 0, -7 ), 9., 0, TAU, 20, c, 3.5, true ); draw_arc( o + Vector2( 0, 21 ), 17., PI * 1.12, PI * 1.88, 20, c, 3.5, true )
				"helm": pic( h.tex.helm, o, r * 1.35, Color( Hud.GOLD if not k.helm else b, .92 ) )
				"use": draw_circle( o, r * .16, Color( Hud.GOLD, .95 ) ); draw_arc( o, r * .42, 0, TAU, 32, Color( Hud.GOLD, .9 ), 3., true ); words( h.text_f, o + Vector2( 0, r + 34 ), p.hint.text, 32, b )
