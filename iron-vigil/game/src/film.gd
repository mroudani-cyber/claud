extends Node3D
# IRON VIGIL, the opening film. Played live by the engine: at( t ) puts the whole world where it is t seconds in, so that it can also be drawn frame by frame
const Place := preload( "res://src/place.gd" ); const Folk := preload( "res://src/folk.gd" ); const Signing := preload( "res://src/signing.gd" ); const Globe := preload( "res://src/globe.gd" ); const Marks := preload( "res://src/marks.gd" )
const NAMES := [ "anna", "jonas", "mara", "kofi", "henrik", "lena", "piotr", "yuki" ]
var moving := ""; var torch: SpotLight3D; var debris: MultiMeshInstance3D; var debm: ShaderMaterial; var pl: Node3D; var cam: Camera3D; var env: Environment; var sky: ShaderMaterial; var air: ShaderMaterial; var rain: MultiMeshInstance3D; var rainm: ShaderMaterial; var look: ShaderMaterial; var burst: DirectionalLight3D; var noise: ImageTexture3D
var crowds := {}; var trails: Array[MeshInstance3D] = []; var shot := ""; var px := Vector2( 1920, 1080 ); var ui: Control; var labels := {}; var exp0 := 1.; var gl0 := 1.; var last := Transform3D(); var rng := RandomNumberGenerator.new()
# name, from, to
const CUTS := [ [ "pen", 0., 13. ], [ "orbit", 13., 35. ], [ "phone", 35., 49. ], [ "cctv", 49., 60. ], [ "dash", 60., 70. ], [ "run", 70., 91. ], [ "thermal", 91., 110. ], [ "line", 110., 122. ], [ "title", 122., 134. ] ]
const CITY := [ "phone", "cctv", "dash", "run", "thermal" ]
var sign_: Node3D; var globe: Node3D; var marks: Control; var dark: Environment; var we: WorldEnvironment; var made := false; var dof: CameraAttributesPractical
func g( n: String, v ): RenderingServer.global_shader_parameter_set( n, v )
func ss( a: float, b: float, x: float ) -> float: x = clampf( ( x - a ) / ( b - a ), 0., 1. ); return x * x * ( 3. - 2. * x )
func wob( t: float, s: float, f := 1. ) -> float: return sin( t * 1.7 * f + s ) * .5 + sin( t * 2.9 * f + s * 2.3 ) * .3 + sin( t * 5.3 * f + s * 4.1 ) * .14 + sin( t * 9.1 * f + s * 1.7 ) * .06
func build( w: int, h: int ):
	px = Vector2( w, h ); cam = Camera3D.new(); add_child( cam ); cam.near = .03; cam.far = 1200.; cam.current = true
	var f := FileAccess.get_file_as_bytes( "res://sky/noise.bin" ); var n := 96; var im: Array[Image] = []; for z in n: im.append( Image.create_from_data( n, n, false, Image.FORMAT_RGBA8, f.slice( z * n * n * 4, ( z + 1 ) * n * n * 4 ) ) )
	var all: Array[Image] = im.duplicate(); var m := n; var cur := im
	while m > 1:
		var nx: Array[Image] = []; var k := m / 2
		for z in k: var a: Image = cur[ z * 2 ].duplicate(); a.blend_rect( cur[ z * 2 + 1 ], Rect2i( 0, 0, 0, 0 ), Vector2i.ZERO ); a.resize( k, k, Image.INTERPOLATE_BILINEAR ); nx.append( a )
		all.append_array( nx ); cur = nx; m = k
	noise = ImageTexture3D.new(); noise.create( Image.FORMAT_RGBA8, n, n, n, true, all )
	dark = Environment.new(); dark.background_mode = Environment.BG_COLOR; dark.background_color = Color.BLACK; dark.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; dark.ambient_light_color = Color( .5, .6, .8 ); dark.ambient_light_energy = .02; dark.tonemap_mode = Environment.TONE_MAPPER_AGX; dark.tonemap_white = 8.; dark.glow_enabled = true; dark.glow_intensity = .42; dark.glow_bloom = .02; dark.glow_hdr_threshold = .9; dark.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE; dark.sky = studio(); dark.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; dof = CameraAttributesPractical.new(); env = Environment.new(); sky = ShaderMaterial.new(); sky.shader = load( "res://fx/sky.gdshader" ); sky.set_shader_parameter( "nz", noise ); var mt := ImageTexture.create_from_image( pic( "res://sky/moon.png" ) ); sky.set_shader_parameter( "moont", mt ); var s := Sky.new(); s.sky_material = sky; s.radiance_size = Sky.RADIANCE_SIZE_128; s.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	env.background_mode = Environment.BG_SKY; env.sky = s; env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color.BLACK; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_white = 8.; env.ssao_enabled = true; env.ssao_radius = .5; env.ssao_intensity = 1.4; env.ssr_enabled = true; env.ssr_max_steps = 56; env.ssr_depth_tolerance = .4; env.glow_enabled = true; env.glow_intensity = .30; env.glow_bloom = .0; env.glow_hdr_threshold = 1.3; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	gl0 = env.glow_intensity
	for i in 7: env.set_glow_level( i, [ .9, .8, .6, .5, .35, .25, .15 ][ i ] ); dark.set_glow_level( i, [ .8, .8, .7, .6, .5, .35, .2 ][ i ] )
	we = WorldEnvironment.new(); we.environment = env; add_child( we )
	air = ShaderMaterial.new(); air.shader = load( "res://fx/air.gdshader" ); air.set_shader_parameter( "nz", noise ); var q := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2( 2, 2 ); q.mesh = qm; q.material_override = air; q.extra_cull_margin = 16384.; q.custom_aabb = AABB( Vector3( -1e4, -1e4, -1e4 ), Vector3( 2e4, 2e4, 2e4 ) ); q.sorting_offset = 50.; add_child( q ); air.render_priority = 100; q.name = "air"
	rain = MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; var rq := QuadMesh.new(); rq.size = Vector2( 2, 1 ); mm.mesh = rq; mm.instance_count = 9000; rng.seed = 4
	for i in mm.instance_count: mm.set_instance_transform( i, Transform3D() ); mm.set_instance_custom_data( i, Color( rng.randf(), rng.randf(), rng.randf(), rng.randf() ) )
	rain.multimesh = mm; rainm = ShaderMaterial.new(); rainm.shader = load( "res://fx/rain.gdshader" ); rain.material_override = rainm; rain.custom_aabb = AABB( Vector3( -1e4, -1e4, -1e4 ), Vector3( 2e4, 2e4, 2e4 ) ); add_child( rain ); rainm.render_priority = 101
	debris = MultiMeshInstance3D.new(); var dm := MultiMesh.new(); dm.transform_format = MultiMesh.TRANSFORM_3D; dm.use_custom_data = true; dm.mesh = rq; dm.instance_count = 2600
	for i in dm.instance_count: dm.set_instance_transform( i, Transform3D() ); dm.set_instance_custom_data( i, Color( rng.randf(), rng.randf(), rng.randf(), rng.randf() ) )
	debris.multimesh = dm; debm = ShaderMaterial.new(); debm.shader = load( "res://fx/debris.gdshader" ); debris.material_override = debm; debris.custom_aabb = AABB( Vector3( -1e4, -1e4, -1e4 ), Vector3( 2e4, 2e4, 2e4 ) ); debris.visible = false; add_child( debris ); debm.render_priority = 102
	torch = SpotLight3D.new(); torch.spot_angle = 41.; torch.spot_angle_attenuation = .7; torch.spot_range = 16.; torch.spot_attenuation = 2.; torch.light_energy = .38; torch.light_color = Color( .93, .97, 1. ); torch.light_size = .006; torch.shadow_enabled = true; torch.shadow_bias = .02; torch.position = Vector3( .055, .012, .01 ); torch.visible = false; cam.add_child( torch )   # the little lamp on the back of the telephone
	var st := SurfaceTool.new(); st.begin( Mesh.PRIMITIVE_TRIANGLES )
	for i in 97:
		for v in 2: st.set_uv( Vector2( pow( i / 96., 1.7 ), v ) ); st.add_vertex( Vector3( i, v, 0 ) )
	for i in 96:
		for qi in [ 0, 1, 2, 1, 3, 2 ]: st.add_index( i * 2 + qi )
	var ribbon := st.commit()
	for i in 6: var mi := MeshInstance3D.new(); mi.mesh = ribbon; var tm := ShaderMaterial.new(); tm.shader = load( "res://fx/trail.gdshader" ); tm.render_priority = 90; mi.material_override = tm; mi.custom_aabb = AABB( Vector3( -1e4, -1e4, -1e4 ), Vector3( 2e4, 2e4, 2e4 ) ); mi.visible = false; add_child( mi ); trails.append( mi )
	burst = DirectionalLight3D.new(); burst.shadow_enabled = true; burst.light_energy = 0.; burst.light_color = Color( 1., .93, .80 ); burst.directional_shadow_max_distance = 70.; burst.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS; burst.light_angular_distance = 1.2; burst.visible = false; burst.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; add_child( burst )
	var cl := CanvasLayer.new(); add_child( cl ); var r := ColorRect.new(); r.set_anchors_and_offsets_preset( Control.PRESET_FULL_RECT ); look = ShaderMaterial.new(); look.shader = load( "res://fx/look.gdshader" ); look.set_shader_parameter( "px", px ); r.material = look; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; cl.add_child( r ); ui = Control.new(); ui.set_anchors_and_offsets_preset( Control.PRESET_FULL_RECT ); ui.mouse_filter = Control.MOUSE_FILTER_IGNORE; cl.add_child( ui ); marks = Marks.new(); marks.set_anchors_and_offsets_preset( Control.PRESET_FULL_RECT ); ui.add_child( marks ); marks.setup( px )
	sign_ = Signing.new(); add_child( sign_ ); sign_.setup(); globe = Globe.new(); add_child( globe ); globe.setup( noise, px )
func studio() -> Sky:  # what the gold mirrors: a shaded lamp on the left, a tall window behind the writer, the dark room
	var sh := Shader.new(); sh.code = "shader_type sky;\nfloat box( vec3 d, vec3 n, vec3 u, vec2 s ) { float k = dot( d, n ); if( k <= .01 ) return 0.; vec3 r = normalize( cross( u, n ) ), v = cross( n, r ); vec2 p = abs( vec2( dot( d, r ), dot( d, v ) ) / k ); vec2 e = smoothstep( s + .06, s - .03, p ); return e.x * e.y; }\nvoid sky() { vec3 d = EYEDIR; vec3 c = vec3( .10, .055, .032 ) * smoothstep( .3, -.4, d.y ) + vec3( .020, .018, .017 ); c += vec3( 1., .70, .40 ) * 2.6 * box( d, normalize( vec3( -.72, .55, -.42 ) ), vec3( 0., 1., 0. ), vec2( .34, .22 ) ); float w = box( d, normalize( vec3( .55, .30, .78 ) ), vec3( 0., 1., 0. ), vec2( .42, .80 ) ); c += vec3( .34, .46, .72 ) * 1.1 * w; c += vec3( 1., .74, .48 ) * .9 * box( d, normalize( vec3( -.6, .25, .76 ) ), vec3( 0., 1., 0. ), vec2( .18, .5 ) ); COLOR = c; }"
	var m := ShaderMaterial.new(); m.shader = sh; var k := Sky.new(); k.sky_material = m; k.radiance_size = Sky.RADIANCE_SIZE_256; k.process_mode = Sky.PROCESS_MODE_QUALITY; return k
func make_city():
	if made: return
	made = true; pl = Place.new(); add_child( pl ); pl.build( "varen" ); pl.mirrors( 256 ); pl.air( air, [ "out", "street", "bridge" ] )
func pic( p: String ) -> Image: var i := Image.load_from_file( p ); i.generate_mipmaps(); return i
# --- people -------------------------------------------------------------------------------------------------
func crowd( id: String, who: Array, room: String, near_to: Vector3, near_r := 9. ):  # who: { n, clip, p, yaw, v, s, pace, dye, on, off, near, way, clock }
	# everybody exists in up to three versions; which one is drawn is chosen anew for each picture, by how large he stands in it
	var sets := {}; var li: Dictionary = pl.room_light( room ); var o := []
	for w in who:
		var k: String = "%s|%s" % [ w.n, w.clip ]
		if not sets.has( k ): sets[ k ] = { who = [], close = false }
		if not w.has( "near" ): w.near = ( w.p as Vector3 ).distance_to( near_to ) <= near_r
		sets[ k ].who.append( w ); sets[ k ].close = sets[ k ].close or w.near
	for k in sets:
		var a: PackedStringArray = k.split( "|" ); var q: Dictionary = { who = sets[ k ].who, mm = [], mi = [] }
		for lv in [ 0, 1, 2, 3 ]:  # 3: shadows of the closest ones, thrown by the light version
			if ( lv == 0 or lv == 3 ) and not sets[ k ].close: q.mm.append( null ); continue
			var l := []
			for w in q.who: l.append( [ Transform3D(), 0., 1., 0. ] )
			var mi := Folk.many( a[ 0 ], a[ 1 ], l, li, lv % 3 if lv < 3 else 1 ); mi.custom_aabb = AABB( Vector3( -90, -2, -90 ), Vector3( 420, 8, 180 ) ); mi.visible = false; add_child( mi ); q.mm.append( mi.multimesh ); q.mi.append( mi )
			if lv == 0: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if lv == 3: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			mi.set_meta( "mm", mi.multimesh )
		o.append( q )
	crowds[ id ] = o
var tally := [ 0, 0, 0, 0 ]
func move( id: String, _t: float ): need( id ); moving = id
func ground( p: Vector3 ) -> float:  # the street is arched so that the rain runs off, as real ones are
	var a := absf( p.z ); var kerb := 4.56 if p.x < 125. else 4.86
	return -.022 if p.x < 0. else -.015 - .0258 * maxf( 0., a - .4 ) if a < kerb else .018
func place_people( T: float, t: float ):  # after the camera has its place
	if moving == "" or not crowds.has( moving ): return
	var eye := cam.position; var fw := -cam.basis.z; var half := deg_to_rad( cam.fov ) * .5; var wide := atan( tan( half ) * px.x / px.y ); var lens := tan( half ) / .577; tally = [ 0, 0, 0, 0 ]
	for c in crowds[ moving ]:
		var n := [ 0, 0, 0, 0 ]
		for w in c.who:
			var on: float = w.get( "on", -1e9 )
			if t < on or t >= float( w.get( "off", 1e9 ) ): continue
			var u := maxf( 0., t - on ) if on > -1e8 else t; var v: float = w.v * w.pace; var yaw: float = w.yaw + ( w.turn * wob( u, w.dye * 40., .35 ) if w.has( "turn" ) else 0. ); var d := Vector3( sin( w.yaw ), 0., cos( w.yaw ) ); var p: Vector3 = w.p + d * v * u
			if w.has( "way" ):
				p = w.way.call( w, u ); var p2: Vector3 = w.way.call( w, u + .1 )
				if p2.distance_squared_to( p ) > 1e-6: yaw = atan2( p2.x - p.x, p2.z - p.z )
			p.y = ground( p ); var to := p + Vector3( 0, 1., 0 ) - eye; var dist := to.length(); var seen := dist < 3.5 or fw.angle_to( to ) < wide * 1.08 + 1.3 / dist
			if not seen and ( not burst.visible or dist > 16. ): continue
			var lv := 2 if dist * lens > 17. else 1 if dist * lens > 5.5 or not w.near or c.mm[ 0 ] == null else 0; var pace: float = w.pace; var start: float = w.s - ( T - t ) * pace
			if w.has( "clock" ): start = w.clock.call( w, t ) - T; pace = 1.
			var x := Transform3D( Basis( Vector3.UP, yaw ).scaled( Vector3.ONE * float( w.get( "tall", 1. ) ) ), p ); var cu := Color( start, pace, w.dye, 0. )
			for l in ( [ 0, 3 ] if lv == 0 else [ lv ] ): c.mm[ l ].set_instance_transform( n[ l ], x ); c.mm[ l ].set_instance_custom_data( n[ l ], cu ); n[ l ] += 1
		var k := 0
		for l in 4:
			if c.mm[ l ] == null: continue
			c.mm[ l ].visible_instance_count = n[ l ]; c.mi[ k ].visible = n[ l ] > 0; k += 1; tally[ l ] += n[ l ]
func speed( n: String, c: String ) -> float: return float( Folk.person( n ).clips[ c ].v )
func apart( p: Vector2, taken: Array, r: float ) -> bool:
	for q in taken: if p.distance_squared_to( q ) < r * r: return false
	return true
const SOLID := [ Rect2( -37.5, -6.5, 7., 7. ), Rect2( -31.8, -17.8, 19.5, 2.6 ), Rect2( -28., -10.6, 14., 2.4 ), Rect2( -13.6, 5.2, 5.4, 2.6 ), Rect2( -47., 22.4, 6., 2.4 ), Rect2( -9.6, 21.4, 3.4, 2.4 ), Rect2( -6., -17.4, 4., 6.4 ) ]
func open_( p: Vector2 ) -> bool:
	for r in SOLID: if r.grow( .25 ).has_point( p ): return false
	for q in [ Vector2( -12, -13 ), Vector2( -26, -13 ), Vector2( -42, -13 ), Vector2( -47, 0 ), Vector2( -44, 12 ), Vector2( -20, 22 ), Vector2( -6, 13 ), Vector2( -5, -9 ), Vector2( -8, -20 ), Vector2( -17, -20 ), Vector2( -26, -20 ), Vector2( -35, -20 ), Vector2( -44, -20 ), Vector2( -51, -13 ), Vector2( -51, 13 ), Vector2( -8, 20 ), Vector2( -17, 20 ), Vector2( -45, 20 ) ]: if p.distance_to( q ) < .8: return false
	return true
const EYE1 := Vector3( -21.6, 1.52, -13.2 )
func drop():  # only the people of the picture that is on are kept
	for k in crowds:
		for x in crowds[ k ]:
			for y in x.mi: y.queue_free()
	crowds = {}; Folk.forget()
func need( id: String ):
	if crowds.has( id ): return
	drop()
	match id: 
		"wait", "flee": people_square( id )
		"street": people_street()
		"bridge": people_bridge()
func people_square( id: String ):
	rng.seed = 21; var who := []; var taken := [ Vector2( EYE1.x, EYE1.z ) ]; var dph := {}
	for n in NAMES: dph[ n ] = 0.
	# the three friends in front of the phone, then everybody else who came to wait for the signature
	for f in [ [ "lena", 1.34, -.31 ], [ "kofi", 1.66, .05 ], [ "mara", 1.28, .37 ] ]:
		var a := deg_to_rad( 72. ) + float( f[ 2 ] ); var p := Vector3( EYE1.x + sin( a ) * f[ 1 ], 0., EYE1.z + cos( a ) * f[ 1 ] ); taken.append( Vector2( p.x, p.z ) ); who.append( { n = f[ 0 ], clip = "react", p = p, yaw = a + PI + rng.randf_range( -.12, .12 ), v = 0., s = -7.0, pace = 1., dye = 0., near = true } )
	var tries := 0
	while who.size() < 150 and tries < 6000:
		tries += 1; var c := rng.randf(); var p := Vector2( rng.randf_range( -31, -10 ), rng.randf_range( -14.9, -11.0 ) ) if c < .38 else Vector2( rng.randf_range( -55, -3 ), rng.randf_range( -24, 24 ) ); if not open_( p ) or not apart( p, taken, .95 if c < .38 else 1.15 ): continue
		if p.distance_to( Vector2( EYE1.x, EYE1.z ) ) < 3.4 and Vector2( sin( deg_to_rad( 72. ) ), cos( deg_to_rad( 72. ) ) ).dot( ( p - Vector2( EYE1.x, EYE1.z ) ).normalized() ) > .55: continue
		taken.append( p ); who.append( { n = NAMES[ rng.randi() % 8 ], clip = "react", p = Vector3( p.x, 0., p.y ), yaw = rng.randf() * TAU, v = 0., s = -7.0 + rng.randfn( 0., .22 ), pace = rng.randf_range( .94, 1.08 ), dye = rng.randf_range( .02, 1. ) } )
	if id == "wait": crowd( "wait", who, "out", EYE1, 5.5 ); return
	# the same people a minute later, seen from the lamp post: some run at once, some stand and look
	var run := []; rng.seed = 5
	for w in who:
		var a: Dictionary = w.duplicate(); a.s = 5.0; a.pace = .8; var go := .6 + absf( rng.randfn( 0., 1. ) ) * 1.5 + ( rng.randf_range( 2., 6. ) if rng.randf() < .16 else 0. ); a.off = go; a.near = false; run.append( a )
		var b: Dictionary = w.duplicate(); b.clip = "run" if rng.randf() < .55 else "run2"; b.on = go; b.near = false; b.v = speed( b.n, b.clip ); b.pace = rng.randf_range( .9, 1.12 ); b.s = rng.randf() * 2.; var to := Vector3( -32. + rng.randf_range( -4, 4 ), 0., 40. ) if b.p.z > -8. and b.p.x < -6. else Vector3( -70., 0., rng.randf_range( -30, -12 ) ); b.yaw = atan2( to.x - b.p.x, to.z - b.p.z ); b.turn = .18; run.append( b )
	for i in 46: var n: String = NAMES[ rng.randi() % 8 ]; var c := "run" if rng.randf() < .5 else "run2"; run.append( { n = n, clip = c, p = Vector3( rng.randf_range( 4., 52. ), 0., rng.randf_range( -4.6, 4.6 ) ), yaw = -PI / 2 + rng.randf_range( -.10, .22 ), v = speed( n, c ), s = rng.randf() * 2., pace = rng.randf_range( .92, 1.15 ), dye = rng.randf_range( .02, 1. ), turn = .1 } )
	crowd( "flee", run, "out", Vector3( -200, 0, 0 ), 1. )
# down the street, past the one who films
const HIT := 12.6; const FELL := Vector3( 29.9, .085, -.39 ); const WALL := Vector3( 32.35, 0., -.72 )
func people_street():
	var st := []; rng.seed = 12; var lanes := [ -6.6, -5.5, -2.2, -1.1, 0., 1.1, 2.2, 5.6, 6.6 ]
	for i in 120:
		var n: String = NAMES[ rng.randi() % 8 ]; var c := "run" if rng.randf() < .55 else "run2"; var x := rng.randf_range( 58., 112. ); var z: float = lanes[ rng.randi() % lanes.size() ] + rng.randf_range( -.4, .4 ); var ok := true
		for w in st: if absf( w.p.z - z ) < .55 and absf( w.p.x - x ) < 1.3: ok = false
		if not ok: continue
		st.append( { n = n, clip = c, p = Vector3( x, -.10 if absf( z ) < 4.6 else .02, z ), yaw = -PI / 2, v = speed( n, c ), s = rng.randf() * 2., pace = rng.randf_range( .92, 1.2 ), dye = rng.randf_range( .02, 1. ), turn = .06, near = absf( z ) < 3.4 and x < 80. and rng.randf() < .4 } )
	# who would still be on the way when the shields close is not there; nobody treads on the telephone
	st = st.filter( func( w ): return ( w.p.x - WALL.x + 1. ) / ( w.v * w.pace ) < HIT - 1.5 and absf( w.p.z - FELL.z ) > .62 )
	for i in 13:
		var row := absi( i - 6 ); var z: float = WALL.z + ( i - 6 ) * .655; var on: float = HIT - 6.55 if i == 6 else HIT - 4.95 + .045 * row + rng.randf_range( -.10, .06 )
		st.append( { n = "knight", clip = "guard", p = Vector3( WALL.x + ( 0. if i == 6 else rng.randf_range( -.05, .03 ) ), -.10 if absf( z ) < 4.6 else .02, z ), yaw = PI / 2, v = 0., s = 0., on = on, pace = 1., dye = 0., near = row < 2, tall = 1. if i == 6 else rng.randf_range( .965, 1.015 ), clock = braced.bind( i == 6 ) } )
	crowd( "street", st, "street", Vector3( -200, 0, 0 ), 1. )
# over the bridge: thousands one way, forty-four the other
func braced( w: Dictionary, t: float, first: bool ) -> float:  # his movement has one moment of its own, the blow ( 4.52 s ): it is laid on the moment the wave is there
	var u: float = t - w.on; var ready := 4.05; var b := t - HIT
	if b >= 0.: var c := 4.52 + b; return c if first or c < 6.6 else 6.6 + .55 * sin( ( c - 6.6 ) * .9 + w.p.z )
	if u < ready: return minf( u, 4.52 + b ) if first else u
	return lerpf( ready, 4.52, ss( -.30, 0., b ) ) + .05 * sin( u * 2.4 )
func people_bridge():
	var br := []; rng.seed = 33
	for i in 520:
		var n: String = NAMES[ rng.randi() % 8 ]; var x := rng.randf_range( 128., 250. ); var c := "run" if rng.randf() < .35 or x > 188. else "walk"; var z := rng.randf_range( -7.0, 7.0 if x > 170. else 4.4 ); var v := speed( n, c ); var pace := rng.randf_range( .95, 1.3 )
		if ( x - 196. ) / ( v * pace ) > 11.4: continue
		br.append( { n = n, clip = c, p = Vector3( x, -.05, z ), yaw = -PI / 2, v = v, s = rng.randf() * 2., pace = pace, dye = rng.randf_range( .02, 1. ), turn = .05 } )
	# they walk out in two files, spread over the width and close
	var sp := speed( "knight", "walk" )
	for i in 44:
		var a := Vector3( 158. + ( i / 2 ) * 1.35, -.05, 5.4 + ( i % 2 ) * 1.1 ); var k := 21 - i / 2; var q := i % 2; var to := Vector3( 196. + q * 1.15, -.05, -6.9 + ( k + .5 * q ) * .655 ); var L := to.x - 4.5 - a.x; var v: float = L / ( 11.6 + .02 * k ); br.append( { n = "knight", clip = "walk", p = a, yaw = PI / 2, v = v, s = rng.randf(), pace = v / sp, dye = 0., off = 11.6 + .02 * k, way = func( _w, u ): var f := ss( 3.2, 10.6, u ); return Vector3( a.x + v * u, a.y, lerpf( a.z, to.z + .66, f ) ) } )
		br.append( { n = "knight", clip = "guard", p = to, yaw = PI / 2, v = 0., s = -( 11.6 + .02 * k ), on = 11.6 + .02 * k, pace = 1., dye = 0. } )
	crowd( "bridge", br, "bridge", Vector3( -200, 0, 0 ), 1. )
# --- time ---------------------------------------------------------------------------------------------------
func at( T: float ):
	var c: Array = CUTS[ -1 ]
	for q in CUTS: if T >= q[ 1 ] and T < q[ 2 ]: c = q
	var t: float = T - c[ 1 ]; var L: float = c[ 2 ] - c[ 1 ]
	var city: bool = c[ 0 ] in CITY
	if city: make_city()
	if shot != c[ 0 ]:
		shot = c[ 0 ]
		for k in crowds:
			for x in crowds[ k ]:
				for y in x.mi: y.visible = false
	if pl: pl.visible = city
	sign_.visible = shot == "pen"; globe.visible = shot in [ "orbit", "line" ]; rain.visible = city; get_node( "air" ).visible = city; we.environment = env if city else dark; cam.attributes = null; cam.near = .03; cam.far = 1200.; marks.shot = shot; marks.t = t; marks.T = T; marks.queue_redraw()
	if not city:
		debris.visible = false; torch.visible = false
		for m in trails: m.visible = false
		burst.visible = false
		for p in [ "white", "brk", "fade" ]: look.set_shader_parameter( p, 0. )
		look.set_shader_parameter( "kind", 0 ); look.set_shader_parameter( "t", T ); dark.tonemap_exposure = 1.; cam.h_offset = 0.; call( "s_" + shot, t, L ); return
	g( "now", T ); g( "grid", 1. ); g( "cut", Vector4( 1, 1, 0, -100000 ) ); g( "therm", 0. ); g( "flash", Color( 1, 1, 1 ) ); g( "wet", 1. ); g( "rain", .7 ); burst.visible = false; rain.visible = true; air.set_shader_parameter( "front", 1000. ); air.set_shader_parameter( "thick", .55 ); air.set_shader_parameter( "wall", Vector4.ZERO ); debris.visible = false; sky.set_shader_parameter( "town", 1. ); air.set_shader_parameter( "mist", .0045 ); air.set_shader_parameter( "burst", Vector3.ZERO ); sky.set_shader_parameter( "sun_col", Vector3.ZERO ); sky.set_shader_parameter( "bolt", Vector4.ZERO ); look.set_shader_parameter( "frame", Vector4( 0, 0, 1, 1 ) ); look.set_shader_parameter( "white", 0. ); look.set_shader_parameter( "fade", 0. ); look.set_shader_parameter( "brk", 0. ); look.set_shader_parameter( "t", T ); look.set_shader_parameter( "turn", Vector2.ZERO ); exp0 = 1.; cam.rotation = Vector3.ZERO; env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.ssr_enabled = true; env.glow_enabled = true
	pl.gleam( "street", 1. )
	for m in trails: m.visible = false
	torch.visible = shot in [ "run", "phone" ]; torch.light_energy = .38; env.glow_intensity = gl0; moving = ""; call( "s_" + shot, t, L ); place_people( T, t ); rainm.set_shader_parameter( "eye", cam.position ); var lr: Dictionary = pl.grids[ "out" if cam.position.x < 0. else "street" if cam.position.x < 125. else "bridge" ]
	for i in 3: rainm.set_shader_parameter( "p%d" % i, lr.t[ i ] )
	rainm.set_shader_parameter( "plo", lr.lo ); rainm.set_shader_parameter( "phi", lr.hi ); rainm.set_shader_parameter( "pn", lr.n ); rainm.set_shader_parameter( "lit", 1. ); env.tonemap_exposure = pl.meter( cam.transform ) * exp0 if env.tonemap_mode == Environment.TONE_MAPPER_AGX else exp0
func hand( p: Vector3, yaw: float, pitch: float, t: float, a: float, f := 1. ):  # a hand that holds the camera
	cam.position = p + Vector3( wob( t, 1., f ), wob( t, 5., f ) * .8, wob( t, 9., f ) ) * .035 * a; cam.rotation = Vector3( pitch + wob( t, 13., f ) * .020 * a, yaw + wob( t, 17., f ) * .026 * a, wob( t, 23., f * .8 ) * .022 * a )
func s_phone( t: float, _L: float ):
	move( "wait", t ); look.set_shader_parameter( "kind", 1 ); var a := deg_to_rad( 72. ); var up := ss( 12.05, 12.75, t ); var w := ss( 13.35, 13.9, t ); hand( EYE1, a + PI + .05 * sin( t * .8 ) - w * .9, -.02 + up * .62 - w * .5, t, 1. + up * 1.4 ); cam.fov = 45. + 13. * ss( 12.0, 12.9, t ); exp0 = 1.55; torch.light_energy = .16; env.glow_intensity = gl0 * .55
	g( "rain", .35 ); air.set_shader_parameter( "mist", .003 )
	for i in 4: rise( i, ( t - 11.1 - .42 * i ) / 4.6, Vector3( 640 + 30 * i, 8, 170 + 34 * i ), Vector3( 610 + 20 * i, 300, 180 + 30 * i ), Vector3( 210 - 40 * i, 600, 30 + 60 * i ) )
func rise( i: int, u: float, a: Vector3, b: Vector3, c: Vector3, w := 4.5 ):  # one that is sent up to meet what comes down
	var m: ShaderMaterial = trails[ i ].material_override; trails[ i ].visible = u > 0.; m.set_shader_parameter( "a", a ); m.set_shader_parameter( "b", b ); m.set_shader_parameter( "c", c ); m.set_shader_parameter( "head", pow( clampf( u, 0., 1.4 ), 1.35 ) ); m.set_shader_parameter( "width", w ); m.set_shader_parameter( "hot", 30. ); m.set_shader_parameter( "nz", air.get_shader_parameter( "nz" ) )
func s_cctv( t: float, _L: float ):
	var u := floorf( t * 12. ) / 12.; g( "now", 49. + u ); move( "flee", u ); look.set_shader_parameter( "kind", 2 ); cam.position = Vector3( -1.2, 6.6, 19.5 ); aim( Vector3( -24., 0., -2. ) ); cam.fov = 58.; exp0 = 1.5; env.glow_intensity = gl0 * .6
func s_dash( t: float, _L: float ):
	for i in 3: rise( i, ( t - .8 - 1.1 * i ) / 5.5, Vector3( -240 - 40 * i, 4, -170 + 130 * i ), Vector3( -220 - 30 * i, 300, -160 + 120 * i ), Vector3( 40, 620, -60 + 60 * i ), 5. )
	look.set_shader_parameter( "kind", 3 ); var x := 214. - 9. * t + .35 * t * t; cam.position = Vector3( x, 1.32 + .01 * sin( t * 21. ), 1.5 ); cam.rotation = Vector3( .05, PI / 2, .002 * sin( t * 13. ) ); cam.fov = 80.; g( "cut", Vector4( 1, 14., 0, -80. + floorf( maxf( 0., t - 3. ) * 2. ) / 2. * 60. ) ); exp0 = 1.3
func s_run( t: float, _L: float ):
	# the flash is there at once, the wave needs eight and a half seconds for the way: three kilometres. Between the two somebody falls and somebody comes
	move( "street", t ); look.set_shader_parameter( "kind", 1 ); var fl := t - 4.; var h := t - HIT; exp0 = 1.2; cam.fov = 66.
	var u := minf( t, 6.5 ); var x := 56. - 3.9 * u; var p := Vector3( x, 1.5 + .05 * absf( sin( u * 8.6 ) ), -.6 + .3 * sin( u * .9 ) ); var yaw := -PI / 2 + .18 * sin( u * 1.1 ); var pit := -.02 + .03 * sin( u * 8.6 )
	if t < 6.5: hand( p, yaw, pit, t, 3.2, 1.5 )
	else:  # the fall: forward and down, twice off the stones, then it lies there
		var w := t - 6.5; var a := clampf( w / .58, 0., 1. ); var b := clampf( ( w - .58 ) / .34, 0., 1. ); var c := clampf( ( w - .92 ) / .20, 0., 1. ); var y := lerpf( 1.5, FELL.y, a * a ) + .16 * 4. * b * ( 1. - b ) + .04 * 4. * c * ( 1. - c ); var g := smooth3( p, FELL, clampf( w / 1.12, 0., 1. ) ); cam.position = Vector3( g.x, y, g.z ); var s1 := 1. - pow( 1. - clampf( w / 1.05, 0., 1. ), 2. ); cam.rotation = Vector3( lerpf( pit, .185, s1 ) - 1.1 * sin( PI * a ) + .5 * sin( PI * b ), -PI / 2 + .9 * sin( PI * a ) * ( 1. - b ) + .03, lerpf( 0., -.10, s1 ) + 2.1 * sin( PI * a ) * ( 1. - a ) + .5 * sin( PI * b ) )
		if h > 0.: var e := exp( -h * 1.1 ); cam.position.x -= .10 * ( 1. - exp( -h * 3. ) ); cam.position.y += .012 * e * sin( t * 57. ); cam.rotation += Vector3( .035 * sin( t * 71. ), .028 * sin( t * 53. + 1. ), .045 * sin( t * 61. + 2. ) + .05 * ( 1. - exp( -h * 4. ) ) ) * Vector3( e, e, 1. if e < .02 else e ); look.set_shader_parameter( "brk", .9 * exp( -h * 2.6 ) )
		var up := ss( 17.1, 20.0, t )   # a hand has the telephone again; it comes up to him
		if up > 0.:
			var f0 := cam.position; var q0 := cam.quaternion; var to := Vector3( WALL.x - .24, 1.02, WALL.z + .16 ); hand( Vector3( lerpf( f0.x, 31.18, up ), lerpf( f0.y, 1.06, ss( 17.1, 19.4, t ) ), lerpf( f0.z, -.20, up ) + .05 * sin( up * PI ) ), 0., 0., t, 2.4 * up, 1.2 ); var p1 := cam.position; aim( to + Vector3( sin( t * 1.7 ) * .025, sin( t * 2.3 ) * .02, sin( t * 1.3 ) * .03 ) ); cam.quaternion = q0.slerp( cam.quaternion, ss( 17.0, 18.9, t ) ); cam.position = p1; cam.fov = lerpf( 66., 52., up )
	air.set_shader_parameter( "wall", Vector4( WALL.x, WALL.z, 4.3, 1.42 ) ); debris.visible = h > 0. and h < 6.; debm.set_shader_parameter( "t", h ); debm.set_shader_parameter( "wall", Vector4( WALL.x + .3, WALL.z, 4.3, 1.42 ) )
	if fl > 0.:
		var pulse := exp( -fl * 1.5 ) * smoothstep( 0., .06, fl ); var ball := .0062 * exp( -maxf( 0., fl - 1. ) * .085 ) * ss( .5, 1.5, fl ); var e := pulse + ball; var hot := ss( 1.0, 7., fl ); var tint := Vector3( 1., .90, .76 ).lerp( Vector3( 1., .42, .13 ), hot ); burst.visible = true; burst.light_color = Color( tint.x, tint.y, tint.z ); burst.rotation = Vector3( -.13 - .012 * fl, PI / 2 + .06, 0. ); burst.light_energy = 900. * e; sky.set_shader_parameter( "sun_dir", Vector3( .985, .10 + .012 * fl, -.06 ).normalized() ); sky.set_shader_parameter( "sun_col", tint * ( 9. * pulse + 26. * ball ) ); air.set_shader_parameter( "burst", tint * 26. * e ); air.set_shader_parameter( "mist", .006 ); g( "flash", Color( tint.x, tint.y, tint.z ) * ( 900. * pulse + 190. * ball ) + Color( 1, 1, 1 ) ); exp0 = 1.2 / ( 1. + 60. * exp( -fl * 1.3 ) * ss( .15, .9, fl ) ); debm.set_shader_parameter( "burst", tint * e * 90. )
		look.set_shader_parameter( "white", ( 1. - ss( .10, .7, fl ) ) + .55 * exp( -maxf( 0., h ) * 5. ) * ss( -.05, .03, h ) ); g( "grid", 1. if fmod( fl, .23 ) > .11 or fl > 1.1 else .1 ); if fl > 1.1: g( "cut", Vector4( -1, 6., 0, -118. + ( fl - 1.1 ) * 30. ) )
		air.set_shader_parameter( "front", WALL.x + .4 - h * 170. if h < 0. else WALL.x + .4 - h * 34. ); air.set_shader_parameter( "thick", lerpf( .55, .10, ss( .6, 6.5, h ) ) ); g( "rain", .7 if h < 0. else .15 ); pl.gleam( "street", lerpf( 1., .10, ss( 1.1, 4.5, fl ) ) )
func s_thermal( t: float, _L: float ):
	move( "bridge", t ); look.set_shader_parameter( "kind", 4 ); g( "therm", 1. ); env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; exp0 = 1.; rain.visible = false; air.set_shader_parameter( "mist", 0. ); env.ssr_enabled = false; env.glow_enabled = false; var a := .5 + t * .035; var c := Vector3( lerpf( 178., 194.5, ss( 5., 11., t ) ), 0., 0. ); cam.position = c + Vector3( sin( a ) * 62., 58., -cos( a ) * 62. ); aim( c + Vector3( 0, 0, 0 ) ); cam.fov = lerpf( 40., 19., ss( 5., 9., t ) )

func aim( to: Vector3 ): cam.look_at_from_position( cam.position, to, Vector3.UP )
func smooth3( a: Vector3, b: Vector3, u: float ) -> Vector3: return a.lerp( b, u * u * ( 3. - 2. * u ) )
func s_pen( t: float, _L: float ):
	# the page out of the dark, the nib, the name; then the ink itself begins to burn and its last stroke becomes the edge of the world
	var w := t - 6.5; sign_.at( w ); look.set_shader_parameter( "fade", 1. - ss( 5.2, 6.6, t ) ); var e: float = sign_.T_end; var p: Vector3 = sign_.tip( clampf( w, .3, e ) ); var f := smooth3( Vector3( 4.4, .25, 4.9 ), p + Vector3( .25, .55, -.1 ), clampf( .45 + w * .12, 0., 1. ) ); var u := ss( e + .1, e + 2.6, w )
	var a := Vector3( f.x - 3.1 + w * .12, 3.0, f.z + 5.6 ); var far := Vector3( 6.55, 5.2, 5.85 ); cam.position = smooth3( a, far, u ); var to := smooth3( f, Vector3( 6.75, 0., 4.95 ), u ); aim( to ); cam.fov = lerpf( 25., 38., u ); cam.near = .2
	cam.attributes = dof; var d := cam.position.distance_to( p if w < e else to ); dof.dof_blur_far_enabled = true; dof.dof_blur_near_enabled = true; dof.dof_blur_far_distance = d + .55; dof.dof_blur_far_transition = 5.; dof.dof_blur_near_distance = d - .5; dof.dof_blur_near_transition = 3.5; dof.dof_blur_amount = .11 * ( 1. - u ) + .001; dark.tonemap_exposure = .9
	sign_.ink.set_shader_parameter( "glow", ss( e + .2, e + .7, w ) ); sign_.ink.set_shader_parameter( "run", ( w - e - .3 ) * 3.4 ); var k := ss( e + .5, e + 1.7, w ); sign_.paper.set_shader_parameter( "dark", k ); sign_.lamp.light_energy = 3.4 * ( 1. - k ); sign_.fill.light_energy = .10 * ( 1. - k )
func s_orbit( t: float, _L: float ):
	var home: Vector3 = globe.at_ll( 47., 8. ); var u := ss( 0., 6., t ); var v := ss( 12.5, 21., t ); var m: Vector3 = globe.moon.position; var side := home.cross( Vector3.UP ).normalized()
	var a0 := Vector3( 0., 1.0, 0. ) * 1.02 + side * -.32 + home * .52; var p1 := ( home * 1.0 + side * -.55 + Vector3( 0, .10, 0 ) ).normalized() * 3.1; var p0 := ( home * .55 + Vector3( 0, .95, 0 ) + side * -.25 ).normalized() * 1.32; var p := smooth3( p0, p1, u ).normalized() * lerpf( 1.32, 3.1, u ); p = p.rotated( Vector3.UP, t * .012 )
	var to := smooth3( Vector3( 0., .98, 0. ) - home * .62, Vector3( 0., .02, 0. ), u ); var up := Vector3.UP
	if v > 0.: var site: Vector3 = m + globe.moon.basis * globe.at_ll( 41., -19. ) * .2727; var e: Vector3 = site - m.normalized() * 1.05 + Vector3( .12, .42, .1 ); var w := pow( v, 2.4 ); p = p.lerp( e, w ); to = to.lerp( site.lerp( m, .45 ), ss( 0., .30, v ) )
	globe.look( cam, p, to, up, lerpf( 40., 34., u ) ); cam.near = .02; cam.far = 1000.; look.set_shader_parameter( "fade", 0. )
	globe.arcs.set_shader_parameter( "t", maxf( 0., ( t - 5.2 ) ) ); globe.arcs.set_shader_parameter( "wide", 1.15 ); globe.arcs.set_shader_parameter( "tail", .30 ); globe.arcs.set_shader_parameter( "power", .30 * ( 1. - .82 * ss( .15, .75, v ) ) ); globe.arcs.set_shader_parameter( "back", .10 ); globe.arcn.visible = t > 5.2 and t < 20.5
	globe.ringn.visible = t < 9.; globe.ring.set_shader_parameter( "t", .25 + t * .42 ); globe.ring.set_shader_parameter( "tail", .35 ); globe.ring.set_shader_parameter( "wide", 1.6 ); globe.ring.set_shader_parameter( "power", 1.4 * ( 1. - ss( 6., 9., t ) ) ); globe.beamn.visible = false; globe.em.set_shader_parameter( "out_r", -1. ); globe.mm.set_shader_parameter( "lit", ss( 14., 20., t ) ); globe.mm.set_shader_parameter( "fire", 0. ); globe.mm.set_shader_parameter( "sun", Vector3( -1., .22, .32 ) ); globe.em.set_shader_parameter( "drift", t * .0008 )
func s_line( t: float, _L: float ):
	# from the Moon the line comes down. Where it touches, the lamps go out
	var m: Vector3 = globe.moon.position; var site: Vector3 = m + globe.moon.basis * globe.at_ll( 41., -19. ) * .2727; var h: Vector3 = globe.at_ll( globe.HOME.x, globe.HOME.y ); globe.arcn.visible = false; globe.ringn.visible = false; globe.mm.set_shader_parameter( "lit", 1. ); globe.mm.set_shader_parameter( "sun", Vector3( -1., .22, .32 ) )
	if t < 5.:
		var e := site - m.normalized() * ( .62 - t * .02 ) + Vector3( .10, .20, .06 ); globe.look( cam, e, site.lerp( m, .25 ), Vector3.UP, 36. ); cam.near = .01; globe.mm.set_shader_parameter( "fire", ss( 3.2, 4.2, t ) * .9 + 1.6 * exp( -absf( t - 4.3 ) * 5. ) * ss( 3.6, 4.2, t ) ); globe.beamn.visible = t > 4.1; globe.beam.set_shader_parameter( "whole", 0. ); globe.beam.set_shader_parameter( "t", ( t - 4.1 ) * .9 )
	else:
		var w := t - 5.; var s := h.cross( Vector3.UP ).normalized(); var p := ( h + s * ( .30 - w * .010 ) + Vector3( 0, -.34, 0 ) ).normalized() * ( 1.62 - w * .018 ); globe.look( cam, p, h * .97 + s * .06, Vector3.UP, 38. ); cam.near = .01; globe.mm.set_shader_parameter( "fire", 1. ); globe.beamn.visible = w > .55; globe.beam.set_shader_parameter( "whole", 1. ); globe.beam.set_shader_parameter( "power", 1.5 + 5. * exp( -maxf( 0., w - .55 ) * 2.4 ) ); globe.beam.set_shader_parameter( "wide", 1.7 + 3. * exp( -maxf( 0., w - .55 ) * 2.4 ) ); globe.em.set_shader_parameter( "out_r", maxf( -1., ( w - 1.0 ) * .085 ) if w > 1. else -1. ); look.set_shader_parameter( "fade", ss( 5.9, 7., w ) ); look.set_shader_parameter( "white", .5 * exp( -absf( w - .6 ) * 14. ) )
func s_title( t: float, L: float ): cam.position = Vector3( 0, 900, 0 ); look.set_shader_parameter( "fade", 0. )
