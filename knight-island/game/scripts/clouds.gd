class_name Clouds extends Node
# Clouds with a body. They stand at their own height, drift with the wind, gather over the mountain, thicken with the weather, and the sun is asked at every place on the ground whether one is in its way.
# The sky is drawn a strip at a time into one of three pictures; the other two are shown, moved on by the wind and blended, so nothing jumps.
const SPAN := 6000.; const TURN := 62400.
var domes: Array[ SubViewport ] = []; var strips: Array[ ColorRect ] = []; var mats: Array[ ShaderMaterial ] = []; var shade := SubViewport.new(); var shade_m := ShaderMaterial.new(); var born := [ {}, {}, {} ]; var size := Vector2i( 2048, 512 ); var frames := 48
var at := 0; var part := 0; var full := 2; var drift := Vector2( 9000., -4000. ); var carried := Vector2.ZERO; var phase := .13; var shade_t := 0.; var shade_at := Vector2.ZERO; var shade_from := Vector2.ZERO; var shade_px := 256
var deck := Vector4( 950, 2000, .25, 0 ); var cover := .25; var way := Vector2.RIGHT; var look := {}; var sky: ShaderMaterial; var eye := Vector3.ZERO; var strength := 1.; var fixed := false
static func volume( path: String, n: Vector3i, f: Image.Format, mips: bool ) -> ImageTexture3D:
	var d := FileAccess.get_file_as_bytes( path ); var L: Array[ Image ] = []; var o := 0; var s := n; var b := 8 if f == Image.FORMAT_RGBAH else 1
	while true:
		for z in s.z: L.append( Image.create_from_data( s.x, s.y, false, f, d.slice( o, o + s.x * s.y * b ) ) ); o += s.x * s.y * b
		if not mips or s == Vector3i.ONE: break
		s = ( s / 2 ).max( Vector3i.ONE )
	var t := ImageTexture3D.new(); t.create( f, n.x, n.y, n.z, mips, L ); return t
static func hill_map() -> ImageTexture:  # the island as the wind feels it: only its great shapes
	var n := 48; var im := Image.create( n, n, false, Image.FORMAT_RF )
	for j in n: for i in n:
		var p := Vector2( ( i + .5 ) / n - .5, ( j + .5 ) / n - .5 ) * SPAN; var s := 0.; var w := 0.
		for q: Vector2 in [ Vector2.ZERO, Vector2( 160, 0 ), Vector2( -160, 0 ), Vector2( 0, 160 ), Vector2( 0, -160 ), Vector2( 230, 230 ), Vector2( -230, 230 ), Vector2( 230, -230 ), Vector2( -230, -230 ) ]: var g := p + q; s += clampf( Land.height( g.x, g.y ), 0., 260. ) if maxf( absf( g.x ), absf( g.y ) ) < 630. else 0.; w += 1.
		im.set_pixel( i, j, Color( clampf( s / w / 130., 0., 1. ), 0, 0 ) )
	return ImageTexture.create_from_image( im )
func setup( sky_: ShaderMaterial, volumes: Dictionary ) -> void:
	sky = sky_; var hills := hill_map(); var sh: Shader = load( "res://shaders/dome.gdshader" )
	for i in 3:
		var v := SubViewport.new(); v.disable_3d = true; v.use_hdr_2d = true; v.transparent_bg = true; v.gui_disable_input = true; v.render_target_clear_mode = SubViewport.CLEAR_MODE_NEVER; v.render_target_update_mode = SubViewport.UPDATE_DISABLED; v.size = size; add_child( v ); var m := ShaderMaterial.new(); m.shader = sh; var r := ColorRect.new(); r.material = m; v.add_child( r ); domes.append( v ); strips.append( r ); mats.append( m )
	shade.disable_3d = true; shade.gui_disable_input = true; shade.render_target_update_mode = SubViewport.UPDATE_DISABLED; shade.size = Vector2i( shade_px, shade_px ); add_child( shade ); shade_m.shader = load( "res://shaders/shade.gdshader" ); var sr := ColorRect.new(); sr.material = shade_m; sr.size = Vector2( 2048, 2048 ); shade.add_child( sr )
	for m: ShaderMaterial in mats + [ shade_m ]: m.set_shader_parameter( "shape", volumes.shape ); m.set_shader_parameter( "fine", volumes.fine ); m.set_shader_parameter( "hills", hills )
	for m in mats: m.set_shader_parameter( "air", volumes.air ); m.set_shader_parameter( "mist", volumes.haze ); m.set_shader_parameter( "streaks", load( "res://fx/noise.png" ) )
	RenderingServer.global_shader_parameter_set( "cloud_map", shade.get_texture() )
func quality( tier: int ) -> void:
	var s: Vector2i = [ Vector2i( 1280, 320 ), Vector2i( 2048, 512 ), Vector2i( 3072, 768 ), Vector2i( 4096, 1024 ) ][ tier ]; frames = [ 40, 48, 60, 64 ][ tier ]; shade_px = [ 192, 256, 320, 448 ][ tier ]; if fixed: s = Vector2i( 1024, 256 ); shade_px = 160
	if s != size: size = s; for v in domes: v.size = s
	shade.size = Vector2i( shade_px, shade_px ); for m in mats: m.set_shader_parameter( "steps", [ 48, 60, 80, 110 ][ tier ] )
	full = 2
func now() -> void: full = 3  # all three pictures anew: none may keep the light of another hour
func step( dt: float, e: Vector3, wind: Vector2, storm: float, rain: float, set_: Dictionary ) -> void:
	# weather: a fair sky holds a few heaps high up; a storm is one low dark body five times as thick
	var jump := e.distance_to( eye ) > 350.; eye = e; look = set_; var v := wind * 1.9; if v.length() > .1: way = way.slerp( v.normalized(), 1. - exp( -dt * .05 ) ) if way.dot( v.normalized() ) > -.98 else v.normalized()
	drift = Vector2( fposmod( drift.x + v.x * dt, TURN ), fposmod( drift.y + v.y * dt, TURN ) ); carried += v * dt; phase = fposmod( phase + dt * .00022, 1. )
	cover = Clouds.how_much( storm ); deck = Vector4( lerpf( 1000., 520., smoothstep( .35, 1., storm ) ), lerpf( 2050., 3300., smoothstep( .1, 1., storm ) ), cover, rain )
	if jump: full = maxi( full, 2 )
	if full > 0: full -= 1; part = 0; _begin(); _strip( 0, size.y ); _done(); _shadow(); _tell( 1. ); return
	if part == 0: _begin()
	var a := part * size.y / frames; var b := ( part + 1 ) * size.y / frames; _strip( a, b - a ); part += 1; _tell( float( part ) / frames )
	if part >= frames: part = 0; _done(); _tell( 0. )
	shade_t -= dt; if shade_t < 0.: shade_t = .9; _shadow()
static func how_much( storm: float ) -> float: return remap( storm, 0., .10, .27, .40 ) if storm < .10 else remap( storm, .10, .42, .40, .64 ) if storm < .42 else remap( storm, .42, .72, .64, .90 ) if storm < .72 else remap( minf( storm, 1. ), .72, 1., .90, 1. )
func _common( m: ShaderMaterial ) -> void: m.set_shader_parameter( "deck", deck ); m.set_shader_parameter( "drift", Vector4( drift.x, drift.y, phase, 420. ) ); m.set_shader_parameter( "way", way )
func _begin() -> void:
	var m := mats[ at ]; _common( m ); for k: String in look: m.set_shader_parameter( k, look[ k ] )
	m.set_shader_parameter( "size", Vector2( size ) ); m.set_shader_parameter( "eye", eye ); m.set_shader_parameter( "seed", float( randi() % 64 ) ); m.set_shader_parameter( "veil_", clampf( .62 - .3 * cover + .25 * sin( phase * TAU * 3. ), .15, .8 ) ); born[ at ] = { eye = eye, carried = carried }
func _strip( y: int, h: int ) -> void: strips[ at ].position = Vector2( 0, y ); strips[ at ].size = Vector2( size.x, h ); domes[ at ].render_target_update_mode = SubViewport.UPDATE_ONCE
func _done() -> void:  # the picture just finished becomes the newer one
	sky.set_shader_parameter( "dome_b", domes[ at ].get_texture() ); sky.set_shader_parameter( "dome_a", domes[ ( at + 2 ) % 3 ].get_texture() if not born[ ( at + 2 ) % 3 ].is_empty() else domes[ at ].get_texture() ); sky.set_shader_parameter( "base", deck.x - eye.y ); at = ( at + 1 ) % 3
func _tell( k: float ) -> void:
	var b: Dictionary = born[ ( at + 2 ) % 3 ]; var a: Dictionary = born[ ( at + 1 ) % 3 ]; if b.is_empty(): return
	if a.is_empty(): a = b
	var f := func( q: Dictionary ) -> Vector3: var s: Vector2 = carried - q.carried; var g: Vector3 = eye - q.eye; return Vector3( s.x - g.x, -g.y, s.y - g.z )
	var x: Vector3 = f.call( a ); var y: Vector3 = f.call( b ); RenderingServer.global_shader_parameter_set( "sky_a", Vector4( x.x, x.y, x.z, k ) ); RenderingServer.global_shader_parameter_set( "sky_b", Vector4( y.x, y.y, y.z, 0. ) ); var c := shade_at + carried - shade_from; RenderingServer.global_shader_parameter_set( "cloud_rect", Vector4( c.x, c.y, 1. / SPAN, strength ) )
func _shadow() -> void:
	shade_at = ( Vector2( eye.x, eye.z ) / 200. ).round() * 200. - Vector2( SPAN, SPAN ) * .5; shade_from = carried; _common( shade_m ); shade_m.set_shader_parameter( "sunv", Skies.sun_v ); shade_m.set_shader_parameter( "rect", Vector4( shade_at.x, shade_at.y, SPAN, 0 ) ); shade_m.set_shader_parameter( "size", float( shade_px ) ); shade.render_target_update_mode = SubViewport.UPDATE_ONCE
