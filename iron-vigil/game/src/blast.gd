extends Node3D
# blast.gd : what blows up and what burns: shells, charges, fires with their smoke. The sound comes when it has come ( 343 metres a second ), so does the blow
var w: Node3D; var fires := []; var late := []; var shells := []; var hot: OmniLight3D; var ht := 0.; var nz: ImageTexture3D; var haze := Vector3( 1.3, 1.4, 1.6 ); var few := false; var rings := 0.; var hits: Callable; static var burn_: Shader
func setup( world: Node3D ):
	w = world; nz = w.city.sky.get_shader_parameter( "nz" ); var c: Color = w.env.fog_light_color.srgb_to_linear(); haze = Vector3( c.r, c.g, c.b ); if burn_ == null: burn_ = load( "res://fx/burning.gdshader" )
	hot = OmniLight3D.new(); hot.light_color = Color( 1., .62, .30 ); hot.omni_range = 45.; hot.omni_attenuation = 1.4; hot.light_energy = 0.; hot.shadow_enabled = false; hot.visible = false; add_child( hot )
	w.fx.many_( 360 )
func fire( p: Vector3, wide := .8, flame := 2., high := 22., secs := 1e9, drift := Vector2( -6., 2. ), thick := 1., host: Node3D = null, tint := .10 ) -> Dictionary:
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); var r := wide * .8 + high * .17 + 1.5; var lo := Vector3( minf( 0., drift.x ) - r, -.1, minf( 0., drift.y ) - r ); var hi := Vector3( maxf( 0., drift.x ) + r, high, maxf( 0., drift.y ) + r ); b.size = hi - lo; var am := b.get_mesh_arrays(); var V: PackedVector3Array = am[ Mesh.ARRAY_VERTEX ]; for i in V.size(): V[ i ] += ( hi + lo ) * .5
	am[ Mesh.ARRAY_VERTEX ] = V; var me := ArrayMesh.new(); me.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, am ); m.mesh = me; var s := ShaderMaterial.new(); s.shader = burn_; for x in [ [ "nz", nz ], [ "high", high ], [ "wide", wide ], [ "flame", flame ], [ "drift", drift ], [ "haze", haze ], [ "thick", thick ], [ "seed", randf() * 40. ], [ "lo", lo ], [ "hi", hi ], [ "tint", tint ], [ "life", 0. ], [ "steps", 14 if few else 34 ] ]: s.set_shader_parameter( x[ 0 ], x[ 1 ] )
	m.material_override = s; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.layers = 2; var h: Node3D = host if host != null else self; h.add_child( m ); m.top_level = true; m.global_position = p
	var l: OmniLight3D = null; if flame > .3: l = OmniLight3D.new(); l.light_color = Color( 1., .55, .22 ); l.omni_range = 5. + flame * 4.; l.omni_attenuation = 1.6; l.light_energy = 0.; l.shadow_enabled = false; m.add_child( l ); l.position = Vector3( 0, flame * .45, 0 )
	var a: AudioStreamPlayer3D = null; var snd: AudioStream = w.ears.pick( "fire" ) if flame > .3 else null; if snd != null: a = AudioStreamPlayer3D.new(); a.stream = preload( "res://src/drive.gd" ).round_( snd ); a.unit_size = 1.5 + flame; a.bus = "World"; a.volume_db = -2.; m.add_child( a ); a.play( randf() * 3. )
	var q := { n = m, s = s, l = l, a = a, t = 0., secs = secs, flame = flame, k = randf() * 10., host = host, off = p - host.global_position if host else Vector3.ZERO }; fires.append( q ); return q
func quench( q: Dictionary ): q.secs = q.t
func shell( from: Vector3, to: Vector3, v0: float, then: Callable ): shells.append( { p = from, to = to, t = 0., d = from.distance_to( to ) / v0, from = from, then = then } )
func muzzle( T: Transform3D, big := 1. ):  # a gun of 120 millimetres
	var p := T.origin; var d := T.basis.z.normalized(); var fx = w.fx; glare( p + d * 1.5, 900. * big, .10 )
	for i in 7: fx.puff( 0, p + d * .5 * i * big, d + Vector3( randf() - .5, randf() - .5, randf() - .5 ) * .5, 1.2 * big, ( 3. + randf() * 2. ) * big, .5 + randf() * .4, .9, Color( .5, .47, .44 ), 1., d * ( 9. - i ), 0., 40. )
	for i in 9: var s := ( T.basis.x * ( -1. if i % 2 else 1. ) + d * randf_range( .2, 1.4 ) ).normalized(); fx.puff( 1, p + d * .4 + s * .4, s, 1. * big, randf_range( 3.5, 6. ) * big, randf_range( 3., 6. ), .55, Color( .60, .59, .57 ), 0., s * randf_range( 3., 8. ) + Vector3( 0, .5, 0 ), 0., 60. )
	for i in 16: fx.spark( p, ( d + Vector3( randf() - .5, randf() - .5, randf() - .5 ) * .5 ) * randf_range( 20., 60. ), randf_range( .1, .4 ), Color( 1., .7, .35 ), 18., 9.8, .0012 )
	sound( "cannon", p, 8. ); dust( p, 6. * big )
func dust( p: Vector3, r: float ):  # the blow lifts the wet off the road
	for i in 8: var a := TAU * i / 8. + randf() * .5; var d := Vector3( cos( a ), .12, sin( a ) ); w.fx.puff( 1, Vector3( p.x, .1, p.z ) + d * r * .25, d, 1., r * .55, randf_range( 1.6, 2.8 ), .26, Color( .62, .62, .62 ), 0., d * r * .8, 4., 63. )
func glare( p: Vector3, e: float, s: float ): hot.global_position = p; hot.light_energy = e; hot.visible = true; ht = s
func boom( p: Vector3, n := Vector3.UP, size := 1., kind := "stone", hurts := true ):
	var fx = w.fx; var c: Color = fx.DUST.get( kind, fx.DUST.stone ); glare( p + n * 1.2 * size, 1400. * size, .16 )
	for i in 9: var d := ( n + Vector3( randf() - .5, randf() - .5, randf() - .5 ) * 1.7 ).normalized(); fx.puff( 3 if i % 3 else 1, p + d * .4 * size, d, 1.1 * size, randf_range( 2.6, 4.2 ) * size, randf_range( .45, .9 ), .95, Color( .20, .17, .15 ), 1., d * randf_range( 4., 9. ) * size, 0., 50. )
	for i in 14: var d := ( n * 1.4 + Vector3( randf() - .5, randf() - .2, randf() - .5 ) * 1.6 ).normalized(); fx.puff( 0 if i % 2 else 1, p, d, 1. * size, randf_range( 3.5, 7.5 ) * size, randf_range( 3.5, 8.5 ), .85, c * randf_range( .5, 1. ), .0, d * randf_range( 4., 13. ) * size, 0., 63. )
	for i in 70: var s := randf_range( .012, .05 ) * ( 1. if randf() < .8 else 2.6 ) * size; fx.chip( p + n * .1, ( n * 1.2 + Vector3( randf() - .5, randf() - .1, randf() - .5 ) * 1.7 ).normalized() * randf_range( 4., 21. ) * sqrt( size ), Vector3( s, s * randf_range( .4, .8 ), s * randf_range( .6, 1.2 ) ), fx.CHIP.get( kind, fx.CHIP.stone ) * randf_range( .7, 1.1 ) )
	for i in 34: fx.spark( p, ( n + Vector3( randf() - .5, randf() - .3, randf() - .5 ) * 1.6 ).normalized() * randf_range( 8., 34. ), randf_range( .2, .9 ), Color( 1., .62, .26 ), 24., 9.8, .0014 )
	scorch( p, n, 2.6 * size ); dust( p, 7. * size ) if n.y > .5 else null
	sound( "blast", p, 7. + 4. * log( size ) ); var me = w.me; var at: Vector3 = me.position + Vector3( 0, 1.1, 0 ); var l := at.distance_to( p ); late.append( [ l / 343., func(): me.shake( clampf( 26. * size / maxf( l, 3. ), 0., 5. ) ); if l < 9. * size: rings = 1. ] )
	if hurts and l < 9. * size:
		var q := PhysicsRayQueryParameters3D.create( p + n * .5, at, 1 ); q.exclude = [ me.get_rid() ]; var free_: bool = me.get_world_3d().direct_space_state.intersect_ray( q ).is_empty(); if free_: me.hurt( clampf( 1.15 * pow( 1. - l / ( 9. * size ), 1.6 ), 0., 1.1 ), p )
	for f in w.foes: if not f.dead and hurts: var d: Vector3 = f.heart() - p; if d.length() < 7. * size: f.hit( "chest", f.heart(), ( d.normalized() + Vector3( 0, .5, 0 ) ).normalized(), 60. * size, 5000. * ( 1. - d.length() / ( 7. * size ) ) )
	for q in w.loose.all: if q.get( "n" ) is RigidBody3D and is_instance_valid( q.n ) and not q.dead: var d: Vector3 = q.n.global_position - p; if d.length() < 8. * size: w.loose.shove( q.n, ( d.normalized() + Vector3( 0, .4, 0 ) ) * 90. * size / maxf( 1., d.length() ), q.n.global_position )
	w.noise( p, 60. ); if hits.is_valid(): hits.call( p, size )
var scars := []
func scorch( p: Vector3, n: Vector3, s: float ):
	if burnt == null: burnt = soot()
	var d := Decal.new(); d.texture_albedo = burnt; d.size = Vector3( s, .8, s ); var x := Vector3.UP.cross( n ).normalized() if absf( n.y ) < .9 else Vector3.RIGHT; add_child( d ); d.global_transform = Transform3D( Basis( x, n, x.cross( n ) ).rotated( n, randf() * TAU ), p ); d.cull_mask = 1; scars.append( d ); if scars.size() > 14: scars.pop_front().queue_free()
static var burnt: Texture2D
static func soot() -> Texture2D:
	var i := Image.create( 128, 128, false, Image.FORMAT_RGBA8 ); var f := FastNoiseLite.new(); f.frequency = .035; f.fractal_octaves = 4
	for y in 128: for x in 128: var q := Vector2( x - 63.5, y - 63.5 ) / 64.; var a := q.angle(); var ray := .5 + .5 * f.get_noise_2d( cos( a ) * 60., sin( a ) * 60. ); var r := q.length() * ( 1.35 - .5 * ray ) + f.get_noise_2d( x * 2., y * 2. ) * .22; i.set_pixel( x, y, Color( .012, .011, .010, clampf( ( 1. - r ) * 1.7, 0., .96 ) ) )
	i.generate_mipmaps(); return ImageTexture.create_from_image( i )
func sound( n: String, p: Vector3, db: float ):
	var c: Camera3D = w.me.cam; var l := c.global_position.distance_to( p ); late.append( [ l / 343., func(): w.ears.at( n, p, db, 1., 22. ); if l > 25.: w.ears.at( "far_" + n if w.ears.S.has( "far_" + n ) else "thunder", p, db - 3., 1.15, 40. ) ] )
func step( dt: float ):
	ht -= dt; if hot.visible: hot.light_energy *= exp( -dt * 16. ); if ht <= 0. and hot.light_energy < 2.: hot.visible = false
	for q in late: q[ 0 ] -= dt; if q[ 0 ] <= 0.: q[ 1 ].call()
	late = late.filter( func( q ): return q[ 0 ] > 0. )
	for q in shells: q.t += dt; if q.t >= q.d: q.then.call()
	shells = shells.filter( func( q ): return q.t < q.d ); rings = move_toward( rings, 0., dt / 4.5 ); var bus := AudioServer.get_bus_index( "World" )
	if bus >= 0 and rings > 0.: AudioServer.set_bus_volume_db( bus, -14. * rings )
	for q in fires:
		q.t += dt; var k := clampf( q.t / 1.6, 0., 1. ) * clampf( ( float( q.secs ) + 6. - q.t ) / 6., 0., 1. ); q.s.set_shader_parameter( "life", k ); if q.host != null and is_instance_valid( q.host ): q.n.global_position = q.host.global_transform * q.off
		if q.l: q.l.light_energy = 7. * float( q.flame ) * k * ( .82 + .12 * sin( q.t * 11. + q.k ) + .10 * sin( q.t * 17.3 + q.k * 2. ) )
		if q.a: q.a.volume_db = linear_to_db( maxf( k, .001 ) ) - 2.
	for q in fires: if q.t > float( q.secs ) + 6. or not is_instance_valid( q.n ): if is_instance_valid( q.n ): q.n.queue_free()
	fires = fires.filter( func( q ): return is_instance_valid( q.n ) and q.t <= float( q.secs ) + 6. )
