class_name Fx extends Node3D
# Everything that puffs, sprays, sparks, glows and leaves a mark. Pools, so nothing is made while you play.
var air := {}; var pools := {}; var marks: Array[ Decal ] = []; var mk := 0; var lights: Array[ OmniLight3D ] = []; var lt := 0; var tracers: Array = []; var quality_ := 2; var flash_q: MeshInstance3D; var flash_m: ShaderMaterial; var flash_t := 0.; var puff_tex: Texture2D; var spark_tex: Texture2D; var chips := {}
const KIND := {  # count, life, speed, spread, gravity, size, grow, colour, alpha, shader hot, drag, up
	smoke = [ 14, 2.6, 2.6, 14., -.10, .16, 5.5, Color( .62, .62, .64 ), .34, 0., 2.6, 0. ], dust = [ 16, 1.4, 2.4, 42., 1.2, .14, 4., Color( .40, .33, .24 ), .42, 0., 2.4, 0. ], sand = [ 18, 1.2, 3.0, 36., 4., .10, 3.6, Color( .66, .55, .39 ), .50, 0., 1.6, 0. ], stone = [ 12, 1.1, 2.2, 45., 1., .09, 4., Color( .55, .53, .50 ), .45, 0., 3., 0. ],
	wood = [ 9, .8, 1.8, 40., 2., .07, 3., Color( .50, .38, .24 ), .40, 0., 3., 0. ], spray = [ 26, .9, 3.6, 24., 9., .07, 3., Color( .86, .90, .92 ), .42, 0., .4, 1. ], mist = [ 16, 1.5, 1.6, 60., 2.6, .22, 3.6, Color( .86, .90, .93 ), .22, 0., 1.4, 1. ], fur = [ 9, 1.1, 1.3, 60., 1.4, .05, 2.4, Color( .42, .33, .25 ), .5, 0., 3., 0. ], leaf = [ 22, 2.4, 2.4, 70., 1.6, .045, 1., Color( .14, .20, .05 ), 1., 0., 1.8, 0. ], breath = [ 4, 1.3, .7, 12., -.1, .05, 5., Color( .85, .88, .92 ), .12, 0., 2., 0. ], burst = [ 60, 4.5, 3.6, 180., 1.3, .055, 1., Color( .16, .21, .05 ), 1., 0., 1.6, 0. ] }
func _ready() -> void:
	puff_tex = load( "res://fx/puff.png" ); spark_tex = load( "res://fx/spark.png" ); flash_m = ShaderMaterial.new(); flash_m.shader = load( "res://shaders/flash.gdshader" ); flash_q = MeshInstance3D.new(); var fq := ArrayMesh.new(); fq = _star(); flash_q.mesh = fq; flash_q.material_override = flash_m; flash_q.cast_shadow = 0; flash_q.visible = false; add_child( flash_q )
	for i in 4: var l := OmniLight3D.new(); l.light_energy = 0.; l.visible = false; l.omni_range = 9.; l.shadow_enabled = false; add_child( l ); lights.append( l )
func quality( q: Dictionary ) -> void:
	quality_ = q.tier; for k in air: air[ k ].queue_free()
	air.clear(); var f: float = [ .35, .65, 1., 1.5 ][ q.tier ]
	_air( "rain", 0, int( 3200 * f ), Vector3( 20, 12, 20 ) ); _air( "land", 1, int( 1300 * f ), Vector3( 15, 1, 15 ) ); _air( "leaves", 2, int( 420 * f ), Vector3( 34, 12, 34 ) ); _air( "sand", 3, int( 520 * f ), Vector3( 40, 1, 40 ) ); _air( "motes", 4, int( 360 * f ), Vector3( 12, 6, 12 ) ); _air( "flies", 5, int( 220 * f ), Vector3( 44, 5, 44 ) ); _air( "butterflies", 6, int( 26 * f ), Vector3( 46, 1, 46 ) ); _air( "spindrift", 7, int( 420 * f ), Vector3( 80, 1, 80 ) )
	if marks.is_empty(): for i in 48: var d := Decal.new(); d.size = Vector3( .1, .16, .1 ); d.cull_mask = 1; d.distance_fade_enabled = true; d.distance_fade_begin = 26.; d.distance_fade_length = 8.; d.visible = false; add_child( d ); marks.append( d )
	if pools.is_empty(): for k: String in KIND: pools[ k ] = [ 0, [] ]; for i in ( 3 if k != "burst" else 2 ): pools[ k ][ 1 ].append( _pool( k ) )
	if not pools.has( "spark" ): pools.spark = [ 0, [ _sparks( Color( 1., .72, .34 ), 5., 22, .5 ), _sparks( Color( 1., .72, .34 ), 5., 22, .5 ) ] ]; pools.drops = [ 0, [ _drops(), _drops(), _drops(), _drops() ] ]
func _star() -> ArrayMesh:
	var s := SurfaceTool.new(); s.begin( Mesh.PRIMITIVE_TRIANGLES )
	for b: Basis in [ Basis(), Basis( Vector3.UP, PI * .5 ), Basis( Vector3.FORWARD, PI * .25 ) ]:
		var P := [ Vector2( -1, -1 ), Vector2( 1, -1 ), Vector2( 1, 1 ), Vector2( -1, -1 ), Vector2( 1, 1 ), Vector2( -1, 1 ) ]
		for p: Vector2 in P: s.set_uv( p * .5 + Vector2( .5, .5 ) ); s.add_vertex( ( b * Vector3( 0, p.y, p.x * 1.5 + .7 ) if b != Basis( Vector3.FORWARD, PI * .25 ) else Vector3( p.x, p.y, .12 ) ) * .20 )
	return s.commit()
func _air( n: String, kind: int, count: int, span: Vector3 ) -> void:
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; var q := QuadMesh.new(); q.size = Vector2( 1, 1 ); m.mesh = q; m.instance_count = count; var i := MultiMeshInstance3D.new(); i.multimesh = m; for k in count: m.set_instance_transform( k, Transform3D() )
	var s := ShaderMaterial.new(); s.shader = load( "res://shaders/air.gdshader" ); s.set_shader_parameter( "kind", kind ); s.set_shader_parameter( "span", span ); s.set_shader_parameter( "amount", 0. ); i.material_override = s; i.cast_shadow = 0; i.custom_aabb = AABB( Vector3( -4000, -1000, -4000 ), Vector3( 8000, 3000, 8000 ) ); i.visible = false; add_child( i ); air[ n ] = i
func set_air( n: String, a: float ) -> void: var i: MultiMeshInstance3D = air[ n ]; i.visible = a > .003; if i.visible: ( i.material_override as ShaderMaterial ).set_shader_parameter( "amount", clampf( a, 0., 1. ) )
func roofs( L: Array ) -> void: for n in air: for i in mini( L.size(), 2 ): ( air[ n ].material_override as ShaderMaterial ).set_shader_parameter( [ "roof_a", "roof_b" ][ i ], L[ i ] )
func _base( n: int, life: float ) -> GPUParticles3D: var p := GPUParticles3D.new(); p.amount = n; p.lifetime = life; p.one_shot = true; p.explosiveness = .92; p.emitting = false; p.local_coords = false; p.cast_shadow = 0; p.visibility_aabb = AABB( Vector3( -8, -8, -8 ), Vector3( 16, 16, 16 ) ); p.fixed_fps = 0; p.interpolate = false; add_child( p ); return p
func _pool( k: String ) -> GPUParticles3D:
	var a: Array = KIND[ k ]; var p := _base( a[ 0 ], a[ 1 ] ); var m := ParticleProcessMaterial.new(); m.direction = Vector3( 0, 0, 1 ); m.spread = a[ 3 ]; m.initial_velocity_min = a[ 2 ] * .3; m.initial_velocity_max = a[ 2 ]; m.gravity = Vector3( 0, -a[ 4 ], 0 ); m.damping_min = a[ 10 ]; m.damping_max = a[ 10 ] * 1.4; m.scale_min = a[ 5 ] * .6; m.scale_max = a[ 5 ] * 1.3; m.angle_min = 0.; m.angle_max = 6.28; m.angular_velocity_min = -20.; m.angular_velocity_max = 20.
	var c := Curve.new(); c.max_value = 12.; c.add_point( Vector2( 0, 1. ) ); c.add_point( Vector2( .35, lerpf( 1., a[ 6 ], .65 ) ) ); c.add_point( Vector2( 1, a[ 6 ] ) ); var ct := CurveTexture.new(); ct.curve = c; m.scale_curve = ct; var g := Gradient.new(); g.set_color( 0, Color( 1, 1, 1, a[ 8 ] ) ); g.set_color( 1, Color( 1, 1, 1, 0 ) ); g.add_point( .3, Color( 1, 1, 1, a[ 8 ] * .7 ) ); var gt := GradientTexture1D.new(); gt.gradient = g; m.color_ramp = gt; m.color = a[ 7 ]; m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; m.emission_sphere_radius = .03
	if k == "burst": m.emission_sphere_radius = 1.6
	p.process_material = m; var q := QuadMesh.new(); q.size = Vector2( 1, 1 )
	if k in [ "leaf", "burst" ]:
		q.size = Vector2( .7, 1.1 ); var s := StandardMaterial3D.new(); s.vertex_color_use_as_albedo = true; s.cull_mode = BaseMaterial3D.CULL_DISABLED; s.roughness = .8; m.particle_flag_rotate_y = false; m.angular_velocity_min = -300.; m.angular_velocity_max = 300.; m.angle_max = 360.; s.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR; s.albedo_texture = _leaf(); q.material = s
	else: var s := ShaderMaterial.new(); s.shader = load( "res://shaders/puff.gdshader" ); s.set_shader_parameter( "puff", puff_tex ); q.material = s
	p.draw_pass_1 = q; return p
static var leaf_tex: ImageTexture
static func _leaf() -> ImageTexture:
	if leaf_tex: return leaf_tex
	var im := Image.create( 32, 48, true, Image.FORMAT_RGBA8 )
	for y in 48: for x in 32: var v := y / 47. * 2. - 1.; var u := ( x / 31. * 2. - 1. ); var w := ( 1. - v * v ) * ( .75 - .2 * v ); var e := absf( u ) < w; im.set_pixel( x, y, Color( 1, 1, 1, 1. if e else 0. ) * ( Color( .7, .7, .6, 1 ) if absf( u ) < .07 else Color( 1, 1, 1, 1 ) ) )
	im.generate_mipmaps(); leaf_tex = ImageTexture.create_from_image( im ); return leaf_tex
func _sparks( c: Color, v: float, n: int, life: float ) -> GPUParticles3D:
	var p := _base( n, life ); var m := ParticleProcessMaterial.new(); m.direction = Vector3( 0, 0, 1 ); m.spread = 48.; m.initial_velocity_min = v * .3; m.initial_velocity_max = v; m.gravity = Vector3( 0, -9.8, 0 ); m.scale_min = .5; m.scale_max = 1.; m.particle_flag_align_y = true; m.color = c; p.process_material = m; var q := QuadMesh.new(); q.size = Vector2( .006, .055 ); var s := StandardMaterial3D.new(); s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; s.albedo_color = Color( c.r * 5., c.g * 5., c.b * 5. ); s.cull_mode = BaseMaterial3D.CULL_DISABLED; s.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; q.material = s; p.draw_pass_1 = q; return p
func _drops() -> GPUParticles3D:
	var p := _base( 40, .9 ); var m := ParticleProcessMaterial.new(); m.direction = Vector3( 0, 0, 1 ); m.spread = 32.; m.initial_velocity_min = 1.; m.initial_velocity_max = 4.2; m.gravity = Vector3( 0, -9.8, 0 ); m.scale_min = .5; m.scale_max = 1.3; m.particle_flag_align_y = true; p.process_material = m; var q := SphereMesh.new(); q.radius = .008; q.height = .032; q.radial_segments = 6; q.rings = 3; var s := StandardMaterial3D.new(); s.albedo_color = Color( .82, .88, .9, .65 ); s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; s.roughness = .05; s.metallic_specular = .8; q.material = s; p.draw_pass_1 = q; return p
func puff( k: String, at: Vector3, dir := Vector3.UP, size := 1., tint := Color( 0, 0, 0, 0 ) ) -> void:
	var a: Array = pools[ k ]; var p: GPUParticles3D = a[ 1 ][ a[ 0 ] ]; a[ 0 ] = ( a[ 0 ] + 1 ) % a[ 1 ].size(); var d := dir.normalized(); p.global_transform = Transform3D( Basis.looking_at( -d, Vector3.UP if absf( d.y ) < .95 else Vector3.RIGHT ), at )
	if KIND.has( k ):
		var K: Array = KIND[ k ]; var m: ParticleProcessMaterial = p.process_material; m.scale_min = K[ 5 ] * .6 * size; m.scale_max = K[ 5 ] * 1.3 * size; m.initial_velocity_min = K[ 2 ] * .3 * sqrt( size ); m.initial_velocity_max = K[ 2 ] * sqrt( size ); m.color = K[ 7 ] if tint.a <= 0. else tint; var w := Land.wind_v * .25; if not k in [ "spray", "sand", "wood" ]: m.gravity = Vector3( w.x, -K[ 4 ], w.y )
		if k == "burst": m.emission_sphere_radius = 1.6 * size; m.scale_min = K[ 5 ] * .6; m.scale_max = K[ 5 ] * 1.3
	p.restart(); p.emitting = true
func splash( at: Vector3, r: float, h: float ) -> void:  # crown, column and mist, by what the core says of the hit
	var s := clampf( r * 3.4, .25, 5. ); puff( "spray", at, Vector3.UP, s * .8 + h * .25 ); puff( "drops", at, Vector3.UP ); if r > .12: puff( "mist", at, Vector3.UP, s * .7 )
func mark( at: Vector3, n: Vector3, size: float, tex: Texture2D, tint := Color( .05, .045, .04 ), life := 60. ) -> Decal:
	var d := marks[ mk ]; mk = ( mk + 1 ) % marks.size(); d.texture_albedo = tex; d.modulate = tint; d.size = Vector3( size, .18, size ); d.global_transform = Transform3D( Basis( Quaternion( Vector3.UP, n ) if n.dot( Vector3.DOWN ) < .999 else Quaternion( Vector3.RIGHT, PI ) ) * Basis( Vector3.UP, randf() * TAU ), at ); d.visible = true; d.albedo_mix = .95; d.set_meta( "die", Time.get_ticks_msec() + life * 1000. ); return d
func light( at: Vector3, c: Color, e: float, r: float, fade := 14. ) -> void: var l := lights[ lt ]; lt = ( lt + 1 ) % lights.size(); l.global_position = at; l.light_color = c; l.light_energy = e; l.omni_range = r; l.visible = true; l.set_meta( "fade", fade )
func muzzle( x: Transform3D, big: float ) -> void:
	flash_q.global_transform = x.orthonormalized().scaled_local( Vector3.ONE * big * randf_range( .85, 1.2 ) ); flash_m.set_shader_parameter( "seed", randf() ); flash_q.visible = true; flash_t = .055; light( x.origin + x.basis.z * .15, Color( 1., .70, .38 ), 9. * big, 11., 26. ); puff( "smoke", x.origin + x.basis.z * .08, x.basis.z, big ); puff( "spark", x.origin, x.basis.z )
func tracer( a: Vector3, b: Vector3 ) -> void:
	if a.distance_to( b ) < 4.: return
	var i := MeshInstance3D.new() if tracers.size() < 16 else tracers.pop_front()[ 0 ] as MeshInstance3D
	if i.mesh == null: var c := BoxMesh.new(); c.size = Vector3( .012, .012, 1 ); i.mesh = c; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color( 3., 2.2, 1.1 ); m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; i.material_override = m; i.cast_shadow = 0; add_child( i )
	tracers.append( [ i, a, b, 0. ] ); i.visible = true
func step( dt: float ) -> void:
	if flash_t > 0.: flash_t -= dt; flash_m.set_shader_parameter( "power", clampf( flash_t / .045, 0., 1. ) ); flash_q.visible = flash_t > 0.
	for l in lights: if l.visible: l.light_energy *= exp( -float( l.get_meta( "fade", 14. ) ) * dt ); l.visible = l.light_energy > .03
	for t: Array in tracers:
		if not t[ 0 ].visible: continue
		var L: float = ( t[ 1 ] as Vector3 ).distance_to( t[ 2 ] ); t[ 3 ] += dt * 380.; if t[ 3 ] > L: t[ 0 ].visible = false; continue
		var d: Vector3 = ( t[ 2 ] - t[ 1 ] ).normalized(); var s := minf( 5., L - t[ 3 ] ); t[ 0 ].global_transform = Transform3D( Basis.looking_at( d, Vector3.UP if absf( d.y ) < .95 else Vector3.RIGHT ).scaled_local( Vector3( 1, 1, maxf( s, .1 ) ) ), t[ 1 ] + d * ( t[ 3 ] + s * .5 ) )
	var now := Time.get_ticks_msec(); for d in marks: if d.visible and now > d.get_meta( "die", 0. ): d.visible = false
class Flame extends Node3D:  # a fire that burns somewhere, with its light, smoke and sparks
	var size := 1.; var on := 1.; var want := 1.; var light: OmniLight3D; var L: Array[ MeshInstance3D ] = []; var smoke: GPUParticles3D; var embers: GPUParticles3D; var mat: ShaderMaterial; var t := randf() * 9.; var snd: AudioStreamPlayer3D
	func _init( s := 1., puffs := true ) -> void:
		size = s; mat = ShaderMaterial.new(); mat.shader = load( "res://shaders/flame.gdshader" ); var q := PlaneMesh.new(); q.orientation = PlaneMesh.FACE_Z; q.size = Vector2( .62, 1. ); q.center_offset = Vector3( 0, .5, 0 ); q.subdivide_depth = 6
		for i in ( 5 if s > .3 else 2 ): var m := MeshInstance3D.new(); m.mesh = q; m.material_override = mat; m.cast_shadow = 0; var a := i * 2.4; m.position = Vector3( cos( a ), 0, sin( a ) ) * ( 0. if i == 0 else .22 ) * s; m.scale = Vector3.ONE * s * ( 1. if i == 0 else .7 ); m.extra_cull_margin = 1.; add_child( m ); L.append( m )
		light = OmniLight3D.new(); light.light_color = Color( 1., .52, .20 ); light.omni_range = 3. + 6. * sqrt( s ); light.omni_attenuation = 1.3; light.position.y = .5 * s; light.light_energy = 0.; add_child( light )
		if puffs:
			smoke = GPUParticles3D.new(); smoke.amount = 14; smoke.lifetime = 4.; smoke.local_coords = false; smoke.cast_shadow = 0; var m := ParticleProcessMaterial.new(); m.direction = Vector3.UP; m.spread = 9.; m.initial_velocity_min = .7; m.initial_velocity_max = 1.3; m.gravity = Vector3( 0, .25, 0 ); m.scale_min = .25 * s; m.scale_max = .5 * s; m.angle_max = 6.28; var c := Curve.new(); c.max_value = 6.; c.add_point( Vector2( 0, .8 ) ); c.add_point( Vector2( 1, 4.5 ) ); var ct := CurveTexture.new(); ct.curve = c; m.scale_curve = ct; var g := Gradient.new(); g.set_color( 0, Color( .2, .19, .18, 0. ) ); g.set_color( 1, Color( .5, .5, .5, 0. ) ); g.add_point( .15, Color( .22, .21, .2, .24 ) ); g.add_point( .5, Color( .4, .4, .4, .12 ) ); var gt := GradientTexture1D.new(); gt.gradient = g; m.color_ramp = gt; smoke.process_material = m; var sq := QuadMesh.new(); var sm := ShaderMaterial.new(); sm.shader = load( "res://shaders/puff.gdshader" ); sm.set_shader_parameter( "puff", load( "res://fx/puff.png" ) ); sq.material = sm; smoke.draw_pass_1 = sq; smoke.position.y = .8 * s; smoke.visibility_aabb = AABB( Vector3( -6, -1, -6 ), Vector3( 12, 14, 12 ) ); add_child( smoke )
		embers = GPUParticles3D.new(); embers.amount = 10 if s > .3 else 4; embers.lifetime = 1.8; embers.local_coords = false; embers.cast_shadow = 0; var e := ParticleProcessMaterial.new(); e.direction = Vector3.UP; e.spread = 20.; e.initial_velocity_min = .8 * sqrt( s ); e.initial_velocity_max = 2.4 * sqrt( s ); e.gravity = Vector3( 0, .6, 0 ); e.turbulence_enabled = true; e.turbulence_noise_strength = .8; e.scale_min = .4; e.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE; e.emission_sphere_radius = .15 * s; embers.process_material = e; var eq := QuadMesh.new(); eq.size = Vector2( .012, .012 ); var em := StandardMaterial3D.new(); em.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; em.albedo_color = Color( 6., 2., .4 ); em.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; em.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; eq.material = em; embers.draw_pass_1 = eq; add_child( embers )
	func step( dt: float ) -> void:
		t += dt; on = move_toward( on, want, dt * .6 ); var f := .82 + .12 * sin( t * 11.3 ) + .08 * sin( t * 23.7 ) + .05 * sin( t * 41. ); mat.set_shader_parameter( "power", on ); light.light_energy = 2.6 * on * f * sqrt( size ) * ( .6 if size < .3 else 1. ); light.visible = on > .02; for m in L: m.visible = on > .02; m.scale = Vector3.ONE * size * ( 1. if m == L[ 0 ] else .7 ) * ( .35 + .65 * on )
		embers.emitting = on > .3; if smoke: smoke.emitting = on > .05 or want > 0.
