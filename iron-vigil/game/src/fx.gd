extends Node3D
# fx.gd : everything small that flies, glows, drifts or stays: smoke, dust, sparks, chips, cases, bullet marks, the flash. Fixed numbers of each, the oldest makes way
const Solid := preload( "res://src/solid.gd" ); const KIND := [ "plaster", "wood", "metal", "tile", "stone", "cloth", "glass" ]; const WIDE := { plaster = .13, wood = .10, metal = .06, tile = .16, stone = .14, cloth = .05, glass = .34 }
const DUST := { plaster = Color( .66, .64, .60 ), wood = Color( .46, .36, .25 ), metal = Color( .20, .20, .20 ), tile = Color( .62, .56, .52 ), stone = Color( .46, .44, .42 ), cloth = Color( .42, .41, .40 ), glass = Color( .72, .74, .76 ), soil = Color( .16, .12, .08 ), flesh = Color( .10, .008, .006 ) }
const CHIP := { plaster = Color( .62, .60, .56 ), wood = Color( .50, .34, .19 ), metal = Color( .35, .35, .35 ), tile = Color( .58, .40, .30 ), stone = Color( .40, .38, .36 ), cloth = Color( .5, .5, .5 ), glass = Color( .55, .60, .60 ), soil = Color( .10, .07, .05 ), flesh = Color( .09, .005, .004 ) }
var puffs := []; var sparks := []; var chips := []; var cases := []; var mm := {}; var mats := {}; var nh := 0; var flashes := []; var pl: Node3D; var room := {}; var hear: Callable; var light: OmniLight3D; var lt := 0.; var shot := Vector4(); var t := 0.
static func pic( p: String ) -> Image: var i := Image.load_from_file( ProjectSettings.globalize_path( p ) ) if OS.has_feature( "editor" ) else ( load( p ) as Texture2D ).get_image(); i.generate_mipmaps(); return i
static func layers( a: Array ) -> Texture2DArray:
	var t_ := Texture2DArray.new(); var l: Array[Image] = []; l.assign( a ); t_.create_from_images( l ); return t_
func many( n: String, mesh: Mesh, count: int, sh: String, order := 0 ) -> MultiMesh:
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_custom_data = true; m.use_colors = n == "puff"; m.mesh = mesh; m.instance_count = count; m.visible_instance_count = 0; var i := MultiMeshInstance3D.new(); i.multimesh = m; i.custom_aabb = AABB( Vector3( -500, -50, -500 ), Vector3( 1000, 200, 1000 ) ); i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var sm := ShaderMaterial.new(); sm.shader = load( sh ); sm.render_priority = order; i.material_override = sm; add_child( i ); mm[ n ] = m; mats[ n ] = sm; return m
func setup( place: Node3D ):
	pl = place; var q := QuadMesh.new(); q.size = Vector2.ONE; many( "puff", q, 160, "res://fx/puff.gdshader", 4 ); var s := QuadMesh.new(); s.size = Vector2( 1, 1 ); many( "spark", s, 220, "res://fx/spark.gdshader", 5 ); pass
	var a := []; var b := []
	for n in [ "jet", "dust", "thread", "burst" ]: a.append( pic( "res://fx/tex/%s_a.png" % n ) ); b.append( pic( "res://fx/tex/%s_b.png" % n ) )
	mats.puff.set_shader_parameter( "sa", layers( a ) ); mats.puff.set_shader_parameter( "sb", layers( b ) )
	many( "chip", shard(), 260, "res://fx/chip.gdshader" ); many( "case", hull( .0048, .044 ), 60, "res://fx/chip.gdshader" ); many( "case9", hull( .0049, .019 ), 40, "res://fx/chip.gdshader" )
	for n in [ "case", "case9" ]: mats[ n ].set_shader_parameter( "metal", 1. ); mats[ n ].set_shader_parameter( "rough", .26 )
	light = OmniLight3D.new(); light.light_color = Color( 1., .70, .42 ); light.omni_range = 9.; light.omni_attenuation = 2.; light.light_energy = 0.; light.shadow_enabled = true; light.shadow_caster_mask = 0xFFFFF & ~1 if pl.js.has( "things" ) and pl.js.name != "varen" else 0xFFFFF; light.light_specular = 1.; light.visible = false; add_child( light )
static func shard() -> ArrayMesh:  # a broken bit, nine corners
	var r := RandomNumberGenerator.new(); r.seed = 5; var p := []; for i in 6: var a := TAU * i / 6.; p.append( Vector3( cos( a ) * r.randf_range( .6, 1.2 ), r.randf_range( -.25, .25 ), sin( a ) * r.randf_range( .35, .8 ) ) )
	var st := SurfaceTool.new(); st.begin( Mesh.PRIMITIVE_TRIANGLES ); var u := Vector3( .1, .5, 0 ); var d := Vector3( -.1, -.4, .1 )
	for i in 6: for q in [ [ p[ i ], p[ ( i + 1 ) % 6 ], u ], [ p[ ( i + 1 ) % 6 ], p[ i ], d ] ]: st.set_normal( ( q[ 2 ] - q[ 0 ] ).cross( q[ 1 ] - q[ 0 ] ).normalized() ); for x in q: st.add_vertex( x )
	return st.commit()
static func hull( r: float, l: float ) -> ArrayMesh:  # an empty case, lying along y: rim, groove, body, neck
	var pr := [ [ 0., 0. ], [ r * .55, 0. ], [ r, 0. ], [ r, .0011 ], [ r * .86, .0015 ], [ r * .86, .0026 ], [ r, .0034 ], [ r * .97, l * .74 ], [ r * .66 if l > .03 else r * .96, l * .83 ], [ r * .66 if l > .03 else r * .95, l ], [ r * .58 if l > .03 else r * .86, l ], [ r * .58 if l > .03 else r * .86, l * .5 ] ]; var st := SurfaceTool.new(); st.begin( Mesh.PRIMITIVE_TRIANGLES ); var N := 14
	for i in pr.size() - 1:
		var a: Array = pr[ i ]; var b: Array = pr[ i + 1 ]; var n2 := Vector2( b[ 1 ] - a[ 1 ], a[ 0 ] - b[ 0 ] ).normalized()
		for k in N:
			var c := []; for w in [ [ a, k ], [ a, k + 1 ], [ b, k + 1 ], [ a, k ], [ b, k + 1 ], [ b, k ] ]: var g: float = TAU * w[ 1 ] / N; c.append( [ Vector3( cos( g ) * w[ 0 ][ 0 ], w[ 0 ][ 1 ] - l * .5, sin( g ) * w[ 0 ][ 0 ] ), Vector3( cos( g ) * n2.x, n2.y, sin( g ) * n2.x ) ] )
			for x in c: st.set_normal( x[ 1 ] ); st.add_vertex( x[ 0 ] )
	return st.commit()
func lit( l: Dictionary ):  # the room whose air it is
	if room == l or l.is_empty(): return
	room = l
	for n in mats:
		if n == "spark": continue
		var m: ShaderMaterial = mats[ n ]; for i in 3: m.set_shader_parameter( "p%d" % i, l.t[ i ] )
		m.set_shader_parameter( "plo", l.lo ); m.set_shader_parameter( "phi", l.hi ); m.set_shader_parameter( "pn", l.n ); m.set_shader_parameter( "have", 1. ); if l.has( "who" ): m.set_shader_parameter( "pr", l.who )
var most := 160
func many_( n: int ):  # more smoke at a time
	if n > most: most = n; mm.puff.visible_instance_count = 0; mm.puff.instance_count = n; mm.puff.visible_instance_count = 0
func puff( kind: int, p: Vector3, dir: Vector3, s0: float, s1: float, life: float, al: float, c: Color, hot := 0., v := Vector3.ZERO, f0 := 0., f1 := 63. ):
	if puffs.size() >= most: puffs.pop_front()
	puffs.append( { k = kind, p = p, d = dir.normalized(), s0 = s0, s1 = s1, l = life, t = 0., a = al, c = Color( c.r, c.g, c.b, hot ), v = v, f0 = f0, f1 = f1, r = signf( randf() - .5 ) } )
func spark( p: Vector3, v: Vector3, life: float, c: Color, hot := 14., g := 9.8, w := .0006 ):
	if sparks.size() >= 220: sparks.pop_front()
	sparks.append( { p = p, v = v, l = life, t = 0., c = c, h = hot, g = g, w = w, b = 0 } )
func chip( p: Vector3, v: Vector3, s: Vector3, c: Color ):
	if chips.size() >= 260: chips.pop_front()
	chips.append( { p = p, v = v, s = s, c = c, B = Basis( Vector3( randf() - .5, randf() - .5, randf() - .5 ).normalized(), randf() * TAU ), w = Vector3( randf() - .5, randf() - .5, randf() - .5 ) * 50., rest = false, t = 0. } )
func case_( p: Vector3, v: Vector3, B: Basis, small: bool ):
	if cases.size() >= 60: cases.pop_front()
	cases.append( { p = p, v = v, B = B, w = B * Vector3( randf_range( -6., 6. ), 0, randf_range( 16., 30. ) ), k = "case9" if small else "case", rest = false, t = 0., n = 0 } )
func ray( a: Vector3, b: Vector3, mask := 2 ) -> Dictionary: var q := PhysicsRayQueryParameters3D.create( a, b, mask ); q.hit_back_faces = true; return get_world_3d().direct_space_state.intersect_ray( q )
var marks_ := []; var decalt := {}
func dt_( n: String ) -> Texture2D:
	if not decalt.has( n ): decalt[ n ] = ImageTexture.create_from_image( pic( "res://fx/tex/hole_%s.png" % n ) )
	return decalt[ n ]
func hole( p: Vector3, n: Vector3, kind: String, size := 1., host: Node3D = null ):  # thrown onto the true surface, so it bends with it, ends where it ends and goes where it goes
	if not kind in KIND or ( kind == "glass" and not ( host != null and host.has_meta( "thing" ) ) ): return
	var d: Decal; if marks_.size() >= 220: var old = marks_.pop_front(); if is_instance_valid( old ): d = old
	if d == null: d = Decal.new(); d.upper_fade = .02; d.lower_fade = .02; d.normal_fade = .35; d.distance_fade_enabled = true; d.distance_fade_begin = 22.; d.distance_fade_length = 8.
	elif d.get_parent(): d.get_parent().remove_child( d )
	var v := randi() % 3; d.texture_albedo = dt_( "%s_%d_c" % [ kind, v ] ); d.texture_normal = dt_( "%s_%d_n" % [ kind, v ] ); d.texture_orm = dt_( "%s_%d_o" % [ kind, v ] )
	var s: float = WIDE[ kind ] * size * randf_range( .85, 1.15 ); d.size = Vector3( s, minf( .024, s * .5 ), s ); var up := Vector3.UP if absf( n.y ) < .9 else Vector3( 0, 0, 1 ); var x := up.cross( n ).normalized(); var a := 0. if kind == "wood" else randf() * TAU; x = x.rotated( n, a ); var h: Node3D = host if host != null else pl; h.add_child( d ); d.global_transform = Transform3D( Basis( x, n, x.cross( n ) ), p ); d.cull_mask = 1; marks_.append( d ); nh += 1
func hit( p: Vector3, n: Vector3, d: Vector3, kind: String, e := 1., out := false, host: Node3D = null ):  # a bullet goes in ( or comes out ) here
	var c: Color = DUST.get( kind, DUST.wood ); var ch: Color = CHIP.get( kind, CHIP.wood ); var r := d - n * 2. * d.dot( n ); var w := ( n * 1.0 + r * .35 ).normalized(); if out: w = d
	if kind != "flesh": hole( p, n, kind, 1.15 if out else 1., host )
	match kind:
		"metal":
			for i in int( 14 * e ) + 4: spark( p, ( w + Vector3( randf() - .5, randf() - .5, randf() - .5 ) * 1.5 ).normalized() * randf_range( 2., 13. ), randf_range( .06, .45 ), Color( 1., .62, .26 ), 26. )
			puff( 1, p, w, .10, .34, .7, .35, c )
		"cloth": puff( 1, p, w, .10, .40, 1.3, .38, c ); for i in 5: chip( p, w * randf_range( .5, 2.5 ) + Vector3( randf() - .5, randf(), randf() - .5 ), Vector3.ONE * .0016, ch )
		"glass":   # powder and needles fly out on both sides, most of them back at the gun; no dust cloud, no splinters of wood
			puff( 1, p, w, .05, .26, .55, .30, Color( .80, .83, .84 ) )
			for i in int( 26 * e ) + 8: var s := randf_range( .0008, .0034 ); chip( p + n * .004, ( ( n if randf() < .6 else d ) + Vector3( randf() - .5, randf() - .4, randf() - .5 ) * .9 ).normalized() * randf_range( 1., 7. ), Vector3( s, s * .3, s * randf_range( .5, 2. ) ), Color( .72, .80, .80 ) )
			for i in 5: spark( p, ( n + Vector3( randf() - .5, randf() - .5, randf() - .5 ) * 1.4 ).normalized() * randf_range( 2., 6. ), randf_range( .08, .2 ), Color( .9, .95, 1. ), 1.6, 9.8, .0004 )
		"flesh": puff( 1, p, w, .07, .26, .5, .55, c ); for i in 9: chip( p, ( w + Vector3( randf() - .5, randf() - .3, randf() - .5 ) * .9 ) * randf_range( 1., 4. ), Vector3.ONE * randf_range( .0010, .0028 ), ch )
		_:
			var big := 1. if kind in [ "plaster", "stone", "tile", "soil" ] else .6; puff( 1, p, w, .16 * big, .95 * big, 2.6, .72, c, 0., w * .25, 1., 62. ); puff( 1, p + n * .02, ( n + Vector3( 0, .5, 0 ) ).normalized(), .10 * big, 1.35 * big, 4.6, .26, c, 0., w * .12, 12., 63. )
			for i in int( ( 15 if kind != "wood" else 11 ) * e ) + 4: var s := randf_range( .0014, .0062 ) if randf() < .85 else randf_range( .006, .011 ); chip( p + n * .004, ( w + Vector3( randf() - .5, randf() - .35, randf() - .5 ) * 1.1 ).normalized() * randf_range( .8, 6.5 ), Vector3( s, s * .5, s ) if kind != "wood" else Vector3( s * 2.4, s * .22, s * .32 ), ch )
			if kind in [ "stone", "tile" ]: for i in 4: spark( p, ( w + Vector3( randf() - .5, randf() - .5, randf() - .5 ) ).normalized() * randf_range( 3., 9. ), randf_range( .04, .14 ), Color( 1., .7, .4 ), 12. )
	if hear.is_valid(): hear.call( { metal = "clank", glass = "glass", wood = "crackwood", flesh = "cloth" }.get( kind, "hit" ), p, -4. )
func flash( T: Transform3D, muzzle: Vector3, kind: String, hot: float, inside := true ):  # T: the gun; muzzle: in the world. Real flash hiders leave a small one, not every time the same
	var d := T.basis.z.normalized(); var pi := kind == "pistol"; var big := randf_range( .35, 1. ) * ( .8 if pi else 1. ); light.global_position = muzzle + d * .10; light.light_energy = 9. * big; light.visible = true; lt = .045; shot = Vector4( muzzle.x, muzzle.y, muzzle.z, 0. ) + Vector4( d.x, d.y, d.z, 0. ) * .06; shot.w = 1.1 * big; var m: MeshInstance3D
	for f in flashes: if not f.visible: m = f
	if m == null: m = MeshInstance3D.new(); var bx := BoxMesh.new(); bx.size = Vector3( .24, .24, .24 ); m.mesh = bx; m.mesh = bx; var sm := ShaderMaterial.new(); sm.shader = load( "res://fx/muzzle.gdshader" ); m.material_override = sm; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child( m ); flashes.append( m )
	m.global_transform = Transform3D( T.basis.orthonormalized(), muzzle ); var sh: ShaderMaterial = m.material_override; sh.set_shader_parameter( "seed", randf() * 50. ); sh.set_shader_parameter( "power", big ); sh.set_shader_parameter( "slots", 5 if not pi else 1 ); m.visible = true; m.set_meta( "t", .034 )
	var c := Color( .62, .61, .60 ); puff( 0, muzzle + d * .16, d + Vector3( randf() - .5, randf() - .5, randf() - .5 ) * .12, .34 * ( .7 if pi else 1. ), .95 if inside else .8, 1.5 + randf() * .7, .30 + .14 * hot, c, 0., d * .5 ); puff( 0, muzzle + d * .26, d + Vector3( 0, .25, 0 ), .3, 1.5, 4.2, .10 + .10 * hot, c, 0., d * .28 + Vector3( 0, .06, 0 ), 20., 63. )
	for i in randi() % 4: spark( muzzle, ( d + Vector3( randf() - .5, randf() - .5, randf() - .5 ) * .35 ) * randf_range( 8., 26. ), randf_range( .02, .09 ), Color( 1., .66, .3 ), 10., 9.8, .0003 )
func thread( p: Vector3, hot: float ): puff( 2, p + Vector3( 0, .10, 0 ), Vector3.UP, .22, .34, 2.4, .20 * hot, Color( .6, .6, .6 ), 0., Vector3( 0, .10, 0 ), randf_range( 6., 16. ), 63. )
func step( dt: float ):
	t += dt; lt -= dt; if light.visible: light.light_energy *= exp( -dt * 60. ); if lt <= 0.: light.visible = false
	shot.w *= exp( -dt * 55. ); mats.puff.set_shader_parameter( "shot", shot )
	for f in flashes: if f.visible: f.set_meta( "t", f.get_meta( "t" ) - dt ); if f.get_meta( "t" ) <= 0.: f.visible = false
	var m: MultiMesh = mm.puff; var i := 0; puffs = puffs.filter( func( q ): return q.t < q.l )
	var cam := get_viewport().get_camera_3d(); var cp := cam.global_position if cam else Vector3.ZERO; if puffs.size() > 1: puffs.sort_custom( func( a, b ): return a.p.distance_squared_to( cp ) > b.p.distance_squared_to( cp ) )
	for q in puffs:
		q.t += dt; q.p += q.v * dt; q.v = q.v * exp( -dt * 1.6 ) + Vector3( 0, .02 * dt, 0 ); var u: float = clampf( q.t / q.l, 0., 1. ); var s: float = lerpf( q.s0, q.s1, 1. - pow( 1. - u, 2.4 ) ); var fade := ( 1. - smoothstep( .45, 1., u ) ) * smoothstep( 0., .02, u ); m.set_instance_transform( i, Transform3D( Basis( q.d * s, Vector3.UP * s, Vector3.BACK * s ), q.p + ( q.d * s * .32 if q.k < 2 else Vector3( 0, s * .3, 0 ) ) ) ); m.set_instance_custom_data( i, Color( q.k, lerpf( q.f0, q.f1, 1. - pow( 1. - u, 1.7 ) ), q.a * fade, q.r ) ); m.set_instance_color( i, q.c ); i += 1
	m.visible_instance_count = i; m = mm.spark; i = 0; sparks = sparks.filter( func( q ): return q.t < q.l )
	for q in sparks:
		q.t += dt; q.v.y -= q.g * dt; q.v *= exp( -dt * 1.2 ); var to: Vector3 = q.p + q.v * dt
		if q.g > 0. and q.b < 2: var h := ray( q.p, to ); if not h.is_empty(): q.v = q.v.bounce( h.normal ) * .42; to = h.position + h.normal * .002; q.b += 1
		q.p = to; m.set_instance_transform( i, Transform3D( Basis( Vector3( q.w * 2., 0, 0 ), q.v * -.013, Vector3( 0, 0, 1 ) ), q.p ) ); m.set_instance_custom_data( i, Color( q.c.r, q.c.g * ( 1. - .4 * q.t / q.l ), q.c.b * ( 1. - .7 * q.t / q.l ), q.h * ( 1. - q.t / q.l ) ) ); i += 1
	m.visible_instance_count = i; m = mm.chip; i = 0
	for q in chips:
		if not q.rest:
			q.t += dt; q.v.y -= 9.8 * dt; q.v *= exp( -dt * .5 ); var to: Vector3 = q.p + q.v * dt; var h := ray( q.p, to ) if q.v.length() > .3 or q.t > .1 else {}
			if not h.is_empty():
				to = h.position + h.normal * q.s.y * .6; q.rest = h.normal.y > .6 and q.v.length() < 1.2
				if q.rest: q.B = Basis( Quaternion( Vector3.UP, h.normal ) ) * Basis( Vector3.UP, randf() * TAU )
				else: q.v = q.v.bounce( h.normal ) * .32; q.w *= .6
			elif q.t > 6.: q.rest = true
			q.p = to; if not q.rest and q.w.length() > .01: q.B = Basis( ( q.w as Vector3 ).normalized(), q.w.length() * dt ) * q.B
		m.set_instance_transform( i, Transform3D( q.B * Basis.from_scale( q.s ), q.p ) ); m.set_instance_custom_data( i, q.c ); i += 1
	m.visible_instance_count = i; var nc := { "case": 0, "case9": 0 }
	for q in cases:
		if not q.rest:
			q.t += dt; q.v.y -= 9.8 * dt; var to: Vector3 = q.p + q.v * dt; var h := ray( q.p, to + q.v.normalized() * .005 )
			if not h.is_empty():
				to = h.position + h.normal * .0058; q.n += 1; var hit_: float = -q.v.dot( h.normal ); if hit_ > .5 and hear.is_valid() and q.n < 5: hear.call( "shell", h.position, -16. + 5. * clampf( hit_ - 1., -1., 2. ) )
				q.v = q.v.bounce( h.normal ) * randf_range( .30, .50 ); q.w = Vector3( randf() - .5, randf() - .5, randf() - .5 ) * 26. * clampf( hit_, 0., 1.5 )
				if h.normal.y > .7 and hit_ < .55: q.rest = true; var ax: Vector3 = q.B.y; ax = ( ax - h.normal * ax.dot( h.normal ) ).normalized(); q.B = Basis( h.normal, ax, h.normal.cross( ax ) )
			elif q.t > 8.: q.rest = true
			q.p = to; if not q.rest and q.w.length() > .01: q.B = ( Basis( q.w.normalized(), q.w.length() * dt ) * q.B ).orthonormalized()
		var k: int = nc[ q.k ]; if k < mm[ q.k ].instance_count: mm[ q.k ].set_instance_transform( k, Transform3D( q.B, q.p ) ); mm[ q.k ].set_instance_custom_data( k, Color( .80, .62, .30 ) ); nc[ q.k ] = k + 1
	for n in nc: mm[ n ].visible_instance_count = nc[ n ]
