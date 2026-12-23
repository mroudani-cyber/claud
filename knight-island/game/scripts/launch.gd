class_name Launch extends Boat
# The harbour launch: a steel hull that sits deep at rest, lifts its bow, climbs on its own wave and planes; an outboard that pushes where it points. He drives, she sits beside him.
const LEN := 6.4; const BERTH := Vector4( 223.6, -416.5, PI, 0 ); const HELM := Vector3( -.44, .44, -.06 )
var motor := Node3D.new(); var prop: MeshInstance3D; var wheel := Node3D.new(); var rudder := 0.; var gas := 0.; var rpm := 0.; var snd := {}; var lamp: SpotLight3D; var air_ := 0.; var turn_p := 0.; var plane := 0.; var start_t := 0.; var spray_t := 0.; var ply := []; var hits := 0; var wake: Wake
func build( nature: Nature, p: Player, m: Wife ) -> void:
	n = nature; kn = p; wife = m; motor_ = true; var g := Scatter.glb( "res://models/launch.glb" ); var K := { paint = 0, steel = 1, rubber = 2, leather = 3, cowl = 4, glass = 4 }; var made := {}
	for k: String in [ "hull", "motor", "prop", "wheel" ]:
		var me: ArrayMesh = g[ k ]; var i := MeshInstance3D.new(); i.mesh = me
		for s in me.get_surface_count():
			var q := me.surface_get_material( s ).resource_name.replace( "launch_", "" ); var key := q + ( "" if k == "hull" else "m" )
			if q == "deck": i.set_surface_override_material( s, Mats.scan( "boat_wood", Vector2( 0, 1e5 ), true ) ); continue
			if not made.has( key ): var mt := ShaderMaterial.new(); mt.shader = load( "res://shaders/%s.gdshader" % ( "pane" if q == "glass" else "launch" ) ); mt.set_shader_parameter( "kind", K[ q ] ); mt.set_shader_parameter( "moves", k != "hull" ); made[ key ] = mt
			i.set_surface_override_material( s, made[ key ] )
		if k == "hull": add_child( i )
		elif k == "motor": motor.position = Vector3( 0, .42, -3.28 ); motor.add_child( i ); add_child( motor )
		elif k == "prop": prop = i; i.position = Vector3( 0, -.74, -.40 ); motor.add_child( i )
		else: wheel.add_child( i ); wheel.transform = Transform3D( Basis( Vector3( 1, 0, 0 ), -1.05 ), Vector3( -.44, .82, .75 ) ); add_child( wheel )
	body = AnimatableBody3D.new(); body.sync_to_physics = false; body.collision_layer = 1; body.collision_mask = 0; body.set_meta( "mat", "Iron" ); var c := CollisionShape3D.new(); c.shape = ( g.hull as ArrayMesh ).create_trimesh_shape(); body.add_child( c ); add_child( body )
	lamp = SpotLight3D.new(); lamp.position = Vector3( 0, 1.05, 1.75 ); lamp.rotation = Vector3( -.10, PI, 0 ); lamp.light_color = Color( 1., .93, .80 ); lamp.spot_range = 60.; lamp.spot_angle = 22.; lamp.light_energy = 0.; lamp.visible = false; add_child( lamp ); berth( BERTH ); wake = Wake.new( 1.15 ); add_child( wake )
	for q: String in [ "engine", "coast" ]: snd[ q ] = Sound.loop_at( q, motor, -80., 7. )
func seat( a: Actor ) -> Transform3D:
	var b := Basis.from_euler( Vector3( tilt.x, yaw, tilt.y ) ); var him := a == kn.k; var q: String = "k" if him else "w"; var pel := a.to_local( a.sk.global_transform * a.rig.g( "pelvis" ).origin ); if a.state == "sit": low[ q ] = ( low.get( q, pel ) as Vector3 ).lerp( pel, .12 )
	var o: Vector3 = low.get( q, Vector3( 0, .5, 0 ) ); var at := HELM + Vector3( 0, .17 if him else .15, -.03 ); if not him: at.x *= -1.
	return Transform3D( b, global_position + b * ( at - Vector3( 0, o.y, o.z ) ) )
func board() -> void:
	if on: return
	super(); start_t = 1.3; get_tree().create_timer( .5 ).timeout.connect( func() -> void: if on: Sound.play( "starter", motor.global_position, -4., 1.12 ) )
func hello() -> void: kn.hud.toast( "The harbour launch", "Forward for the throttle, back to slow and reverse, left and right to steer, sprint for full power" )
func line_() -> String: return [ "This one has an engine. Thank God.", "Hold on to something, she says. To what?", "Half the harbour will hear us." ].pick_random()
func drive( mv: Vector2, hard_: bool ) -> void: way = mv; fast = hard_ and mv.y > .3
func step( dt: float ) -> void:
	start_t -= dt; var live := on and start_t < 0.; if not on or not mate and not wife.stay and not hop.has( kn.k ): way = Vector2.ZERO; fast = false
	if on and not mate and not wife.stay and not hop.has( kn.k ): wait += dt
	var p := global_position; var f := Vector3( sin( yaw ), 0, cos( yaw ) ); var s := Vector3( f.z, 0, -f.x )
	gas = move_toward( gas, ( way.y * ( 1. if fast else .62 ) if way.y > 0. else way.y * .38 ) if live else 0., dt * 1.1 ); rudder = lerpf( rudder, way.x, 1. - exp( -4.5 * dt ) ); motor.rotation.y = rudder * .48; wheel.basis = Basis( Vector3( 1, 0, 0 ), -1.05 ) * Basis( Vector3( 0, 0, 1 ), rudder * 1.9 )
	# push of the screw, the hump before the plane, then little but skin
	plane = smoothstep( 4.5, 8.5, v ); var in_sea := 1. if air_ <= 0. else .05; var thrust := gas * 9.2 * in_sea; var hump := .55 * exp( -pow( ( absf( v ) - 5. ) / 1.7, 2. ) ); v += ( thrust - ( v * absf( v ) * lerpf( .085, .028, plane ) + v * .10 + signf( v ) * hump * 2.6 * minf( absf( v ), 1. ) ) * in_sea ) * dt
	var bite := clampf( absf( v ) / 5., 0., 1. ) + absf( gas ) * .55; w += ( -rudder * bite * lerpf( 1.15, 1.5, plane ) * ( 1. if v > -.3 or gas > 0. else -1. ) * in_sea - w * 1.55 ) * dt; yaw = wrapf( yaw + w * dt, -PI, PI ); v -= absf( w ) * v * .16 * dt; turn_p = lerpf( turn_p, -w * v * .16, 1. - exp( -1.6 * dt ) ); hv_side = turn_p
	var ahead := p + f * signf( v ) * ( LEN * .5 + absf( v ) * dt + .15 ); var sh := maxf( Land.height( ahead.x, ahead.z ), Land.height( p.x + f.x * signf( v ) * 1.8, p.z + f.z * signf( v ) * 1.8 ) ); var wl := level( p.x, p.z )
	if absf( v ) > .02 and ( sh > wl - .34 or not clear( p + Vector3( 0, .45, 0 ), ahead + Vector3( 0, .45, 0 ) ) ):
		var k := absf( v ); if k > .8: hits += 1; Sound.play( "crash" if k > 5. else "thump", ahead, clampf( -14. + k * 1.8, -14., 3. ), .9, 12. ); n.shake = maxf( n.shake, minf( .9, k * .09 ) ); if k > 8. and on: kn.harm( ( k - 7. ) * 4., Vector3.ZERO )
		v = -v * .16; gas = 0.
	for q: float in [ -1., 1. ]:
		if not clear( p + Vector3( 0, .4, 0 ), p + Vector3( 0, .4, 0 ) + s * q * 1.22 ) and on: p -= s * q * dt * 1.1
	p += ( f * v + s * turn_p ) * dt; p.x = clampf( p.x, -1400., 1400. ); p.z = clampf( p.z, -3300., 900. )
	# buoyancy: pushes only while there is water under the hull; off the back of a wave it flies
	var a := level( p.x + f.x * 2.1, p.z + f.z * 2.1 ); var b := level( p.x - f.x * 2.1, p.z - f.z * 2.1 ); var c := level( p.x + s.x * .7, p.z + s.z * .7 ); var d := level( p.x - s.x * .7, p.z - s.z * .7 ); var up := ( a + b + c + d ) * .25 + plane * .16 - .03; var deep := up - heave
	if deep > -.10:
		hv += ( deep * 52. - ( hv ) * 6.5 ) * dt
		if air_ > .12: var slam := clampf( -hv * .3, 0., 1. ); hv *= .45; Sound.play( "splash", p, -12. + slam * 14., .8 ); n.shake = maxf( n.shake, slam * .5 ); for q: float in [ -1., 1. ]: n.splash( p + f * 1.2 + s * q * 1.1, 3., 2. + slam * 4. )
		air_ = 0.
	else: air_ += dt; hv -= 9.8 * dt
	heave += hv * dt; if absf( heave - up ) > 2.4: heave = up; hv = 0.
	var want := Vector2( -atan2( a - b, 4.2 ) * lerpf( 1., .55, plane ) - .10 * exp( -pow( ( v - 5.2 ) / 2.4, 2. ) ) - .045 * plane - gas * .02, atan2( c - d, 1.4 ) * .5 + clampf( w * v * .032, -.36, .36 ) ); if air_ > 0.: want.x = tilt.x + .02
	tv += ( ( want - tilt ) * 26. - tv * 6.5 ) * dt; tilt += tv * dt; tilt = tilt.clamp( Vector2( -.5, -.5 ), Vector2( .5, .5 ) ); global_transform = Transform3D( Basis.from_euler( Vector3( tilt.x, yaw, tilt.y ) ), Vector3( p.x, heave, p.z ) )
	rpm = lerpf( rpm, ( .42 + absf( gas ) * ( 1.7 if air_ <= 0. else 2.3 ) ) if live else 0., 1. - exp( -5. * dt ) ); prop.rotation.z += rpm * 40. * dt; var P := func( q: String, v_: float ) -> void: var l: AudioStreamPlayer3D = snd[ q ]; l.volume_db = lerpf( l.volume_db, linear_to_db( maxf( v_, .0002 ) ), 1. - exp( -12. * dt ) ); l.pitch_scale = maxf( .05, rpm * 1.15 + .02 )
	P.call( "engine", ( .06 + .62 * absf( gas ) ) if live else 0. ); P.call( "coast", ( .42 - .2 * absf( gas ) ) if live else 0. )
	var night := live and ( n.skies.hour > 18.3 or n.skies.hour < 6.7 ); lamp.visible = night; lamp.light_energy = 14. if night else 0.; if live and Horde.me and Engine.get_process_frames() % 50 == 0: Horde.me.hear( global_position, 40. )
	# the wake: a hollow under the stern, two arms from the bow, white water behind the screw
	stir_t -= dt
	if stir_t < 0. and absf( v ) > .4 and air_ <= 0.:
		stir_t = .06; var q := p + f * LEN * lerpf( .40, .05, plane ); var k := absf( v ); var dep := maxf( wl - Land.height( p.x, p.z ), .3 ); for e: float in [ -1., 1. ]: n.core.water_hit( q.x + s.x * e * .95, q.z + s.z * e * .95, 5. + k * 1.6, .5 + k * .16, dep )
		q = p - f * LEN * .54; n.core.water_hit( q.x, q.z, 10. + 26. * absf( gas ), .8 + k * .16, dep )
	wake.step( p - f * LEN * .47, f, v, air_ <= 0., dt )
	spray_t -= dt; if spray_t < 0. and v > 4. and air_ <= 0.:
		spray_t = .07; for e: float in [ -1., 1. ]: var q := p + f * lerpf( 2.2, .9, plane ) + s * e * 1.12; q.y = level( q.x, q.z ); n.fx.splash( q, .30 + v * .025, .25 + v * .055 )
		if absf( gas ) > .3: var q := p - f * LEN * .60; q.y = level( q.x, q.z ); n.fx.splash( q, .55, .25 + v * .03 )
	if on and not mate and not wife.stay and not hop.has( kn.k ):
		var dw := wife.global_position.distance_to( global_position ); if dw > 14.: wife.global_position = kn.safe; wife.seen = kn.safe
		if dw < 3.8 or wait > 5.: join()
func legs( a: Actor, him: bool ) -> void:
	var inv := a.sk.global_transform.affine_inverse() * global_transform; var x0 := -.44 if him else .44
	for q: String in [ "l", "r" ]: var sd := 1. if q == "l" else -1.; var at: Vector3 = inv * Vector3( x0 + .13 * sd, .145, .44 ); a.rig._two( "thigh_" + q, "calf_" + q, "foot_" + q, at, Vector3( .10 * sd, 1., .4 ), a.rig.knee[ q ], a.rig.len_[ "k" + q ], ( a.rig.toe[ q ] as Basis ).inverse(), 1., 1., true )
func hands( a: Actor ) -> void:  # both on the wheel, and they go round with it as far as arms go
	var inv := a.sk.global_transform.affine_inverse() * global_transform
	for i in 2:
		var q := "r" if i == 0 else "l"; var sd := -1. if i == 0 else 1.; var ang_ := ( PI if i == 0 else 0. ) + sd * .35 + clampf( rudder * 1.9, -.95, .95 ); var o := Transform3D( Basis( Vector3( 1, 0, 0 ), -1.05 ), wheel.position ); var r := Vector3( cos( ang_ ), sin( ang_ ), 0 ) * .185; var at: Vector3 = inv * ( o * r ); var bar := ( inv.basis * o.basis * Vector3( -sin( ang_ ), cos( ang_ ), 0 ) ).normalized(); var out_ := ( inv.basis * o.basis * r ).normalized(); var fing := ( inv.basis * o.basis * Vector3( 0, 0, 1 ) ).normalized(); if absf( fing.dot( bar ) ) > .9: fing = out_
		a.rig.hold( q, at, ( fing + out_ * .25 ).normalized(), ( out_ * .2 + Vector3( 0, .9, 0 ) ).normalized(), Vector3( -.75 if q == "r" else .75, -.6, -.5 ), 1., .60, .0145 ); a.rig.curl_w[ q ] = 1.; a.rig.curl[ q ] = [ 1.35, 1.4, 1.45, 1.45, .9 ]
