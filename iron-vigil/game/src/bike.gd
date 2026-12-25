extends Node3D
# bike.gd : the Percheron, 340 kg, with a man of 110 on it. A motorcycle, not a car on two wheels: it leans as far as the curve asks ( tan lean = v v / r g ), it is steered the other way first, brakes push its nose down, wet stones let go at .6 g
const Fleet := preload( "res://src/fleet.gd" ); const Drive := preload( "res://src/drive.gd" ); const Fighter := preload( "res://src/fighter.gd" ); const G := 9.81; const M := 450.; const BASE := 1.75; const HIGH := .62
var o: Node3D; var P: Dictionary; var w: Node3D; var u := 0.; var a := 0.; var yaw := 0.; var lean := 0.; var leanv := 0.; var steer := 0.; var grip := .60; var pitch := 0.; var xf := 0.; var xr := 0.; var vf := 0.; var vr := 0.; var runf := 0.; var runr := 0.; var slide := 0.; var rider := false; var stand := 1.; var solid: AnimatableBody3D; var hums := []; var gyf := 0.; var gyr := 0.; var hy := 0.; var hyv := 0.; var throttle := 0.; var brake := 0.; var bump := 0.; var lit := 0.; var hitt := 0.; var rail := 0.; var carried := false; var shadow_: Decal; var tyre: AudioStreamPlayer3D; var rough := 0.; var foot := 1.; var speed_ := 0.
func setup( world: Node3D, at: Vector3, yaw_: float ):
	w = world; o = Fleet.build( "percheron", w.pl ); add_child( o ); P = o.get_meta( "parts" ); position = at; yaw = yaw_; hy = at.y; gyf = at.y; gyr = at.y; shadow_ = Fleet.shade( self, Fleet.PLATES.percheron, .7, 2.3 )
	solid = AnimatableBody3D.new(); solid.sync_to_physics = false; solid.collision_layer = 1 | 2; solid.collision_mask = 0; solid.set_meta( "kind", "metal" ); solid.set_meta( "car", self ); add_child( solid )
	var c := CollisionShape3D.new(); c.shape = ( ( P.body.get_child( 0 ) as MeshInstance3D ).mesh as ArrayMesh ).create_convex_shape( true, true ); solid.add_child( c )
	for q in [ "front", "rear" ]: var c2 := CollisionShape3D.new(); var cy := CylinderShape3D.new(); cy.radius = .34; cy.height = .13; c2.shape = cy; c2.rotation.z = PI * .5; c2.position = Vector3( 0, .34, .89 if q == "front" else -.86 ); solid.add_child( c2 )
	lean = 0.; pose( 0. )
func engine():  # an electric machine: a motor that sings with its turns, tyres on stone
	for q in [ [ "bike_hum", -4. ], [ "bike_low", -5. ], [ "tyre", -8. ] ]:
		var s: AudioStream = w.ears.pick( q[ 0 ] ); if s == null: continue
		var x := AudioStreamPlayer3D.new(); x.stream = Drive.round_( s ); x.unit_size = 4.; x.max_db = 0.; x.volume_db = -80.; x.bus = "World"; add_child( x ); x.position = Vector3( 0, .5, 0 ); x.play(); hums.append( [ x, q[ 1 ] ] )
func ray( from: Vector3, to: Vector3, mask := 1 ) -> Dictionary: var q := PhysicsRayQueryParameters3D.create( from, to, mask, [ solid.get_rid(), w.me.get_rid() ] ); return get_world_3d().direct_space_state.intersect_ray( q )
func ground( p: Vector3, was: float ) -> float: var h := ray( Vector3( p.x, was + .50, p.z ), Vector3( p.x, was - .60, p.z ) ); return h.position.y if not h.is_empty() else was
func fwd() -> Vector3: return Vector3( sin( deg_to_rad( yaw ) ), 0, cos( deg_to_rad( yaw ) ) )
func step( dt: float, gas: float, turn: float, hard := false ) -> float:  # gas -1..1, turn 1 = right ; -> how much the way has turned ( degrees )
	hitt -= dt; var ua := absf( u ); throttle = move_toward( throttle, maxf( gas, 0. ), dt * 4. ); brake = move_toward( brake, maxf( -gas, 0. ) if u > .3 else 0., dt * 5. )
	# along: what the motor gives, what the tyres hold
	var alat := absf( u * u * tan( lean ) / maxf( u * u, .01 ) ) if false else G * absf( tan( lean ) ) if ua > 2. else 0.; var hold := sqrt( maxf( .04, grip * grip * G * G - minf( alat * alat, grip * grip * G * G * .92 ) ) )
	var top := 23. if hard else 14.; var pull := throttle * minf( ( 52000. if hard else 30000. ) / ( M * maxf( ua, 3.5 ) ), 7. ) * clampf( ( top - u ) / 2.5, 0., 1. ); var want := pull - brake * 8. * signf( u ) - ( .5 * 1.2 * .62 * u * ua + .018 * M * G * signf( u ) * minf( 1., ua * 2. ) ) / M - ( .55 * signf( u ) if gas == 0. and ua > .05 else 0. )
	if gas < 0. and u <= .3: want = ( -1.1 - u ) * 2.5   # walked backwards with the feet
	var give := clampf( want, -hold, hold ); slide = move_toward( slide, clampf( ( absf( want ) - hold ) / 3., 0., 1. ) if ua > 1. or throttle > .8 else 0., dt * 5. ); a = lerpf( a, give, 1. - exp( -dt * 12. ) ); u += a * dt
	if absf( gas ) < .05 and absf( u ) < .12: u = 0.; a *= .8
	ua = absf( u )
	# across: he asks for a curve; the machine leans into it, and only then turns
	var amax := grip * .88 * G; var wmax := minf( amax / maxf( ua, .5 ), ua * tan( deg_to_rad( 36. ) ) / BASE ); var ws := turn * wmax; var to := atan( ua * ws / G ); var n := maxi( 1, ceili( dt * 240. ) )
	for i in n: var h := dt / n; leanv += ( ( to - lean ) * 30. - leanv * 9.2 ) * h; lean += leanv * h
	var fast := smoothstep( 2.2, 5., ua ); var om := lerpf( ws * ( 1. - fast ), G * tan( lean ) / maxf( ua, 1. ), fast ); steer = lerpf( steer, clampf( atan( BASE * om / maxf( ua, 1.2 ) ) - leanv * .055 * fast + ( turn * .45 if ua < .8 else 0. ), -.62, .62 ), 1. - exp( -dt * 16. ) ); var dy := -rad_to_deg( om ) * signf( u if ua > .01 else 1. ) * dt; if ua < .05: dy = 0.
	yaw += dy
	# does anything stand in the way
	var f := fwd(); var go := f * u * dt; var sh := CapsuleShape3D.new(); sh.radius = .34; sh.height = 1.6; var q := PhysicsShapeQueryParameters3D.new(); q.shape = sh; q.collision_mask = 1 | 8 | 64; q.exclude = [ solid.get_rid(), w.me.get_rid() ]; q.transform = Transform3D( Basis( Vector3.UP, deg_to_rad( yaw ) ) * Basis( Vector3( 1, 0, 0 ), PI * .5 ), position + Vector3( 0, .92, 0 ) ); q.motion = go
	var sp := get_world_3d().direct_space_state; var c := sp.cast_motion( q )
	if ua > .001 and c[ 0 ] < 1.:
		q.transform.origin += go * minf( 1., c[ 1 ] + .02 ); var r := sp.get_rest_info( q ); var nn := -f * signf( u ); if not r.is_empty() and r.normal.length() > .1: nn = Vector3( r.normal.x, 0, r.normal.z ).normalized()
		go *= maxf( 0., c[ 0 ] - .02 ); var into := -nn.dot( f * signf( u ) ) * ua
		if hitt <= 0. and into > 1.2: hitt = .5; w.ears.at( "bump", position + f, clampf( -10. + into * 1.8, -8., 4. ) ); w.ears.at( "clank", position + f, clampf( -14. + into * 1.8, -12., 2. ) ); w.me.shake( into * .22 ); if into > 7.: w.me.hurt( ( into - 7. ) * .07, position + f * 2. )
		var o_ = instance_from_id( r.collider_id ) if not r.is_empty() else null
		if o_ != null and o_ is CharacterBody3D and "life" in o_ and ua > 3.: o_.hit( "chest", position + f + Vector3( 0, 1., 0 ), ( f + Vector3( 0, .25, 0 ) ).normalized(), ua * 26., ua * ua * 45. ); u *= .86
		else:
			var side := f - nn * f.dot( nn ); yaw += rad_to_deg( clampf( Vector3( f.x, 0, f.z ).signed_angle_to( side.normalized(), Vector3.UP ), -.6, .6 ) ) * dt * 5. if side.length() > .25 else 0.; u -= signf( u ) * minf( ua, into * 1.05 + .4 * dt ); var push := nn * .6 * dt; go += push
	position += go; runf += u * dt / .336; runr += ( u + slide * signf( gas ) * 5. ) * dt / .348
	# up and down: each wheel on its own ground, springs, dampers; the load goes forward and back
	var wf := position + f * .89; var wr := position - f * .86; gyf = lerpf( gyf, ground( wf, gyf ), 1. - exp( -dt * 45. ) ); gyr = lerpf( gyr, ground( wr, gyr ), 1. - exp( -dt * 45. ) )
	var y0 := ( gyf + gyr ) * .5; position.y = y0; pitch = atan2( gyr - gyf, BASE ); rough = lerpf( rough, clampf( ua / 12., 0., 1. ), dt * 3. ); var b := ( randf() - .5 ) * rough
	var load_ := M * a * HIGH / BASE; for i in n: var h := dt / n; vf += ( ( load_ * 1.0 ) / 210. - xf * 16500. / 210. - vf * 2. * .42 * sqrt( 16500. / 210. ) + b * 26. ) * h; xf = clampf( xf + vf * h, -.075, .075 ); vr += ( -load_ / 240. - xr * 24000. / 240. - vr * 2. * .42 * sqrt( 24000. / 240. ) + b * 22. ) * h; xr = clampf( xr + vr * h, -.06, .06 )
	speed_ = u; pose( dt ); noise_( dt ); return dy
var roomt := 0.
func pose( dt: float ):  # the machine as it stands now; xf, xr: how far the springs have come out
	roomt -= dt
	if roomt <= 0. and w.place_ == "varen": roomt = .15; Fleet.light( o, w.pl, "out" if position.x < -.5 else "street" if position.x < 119. and absf( position.z ) < 9. else "bridge" )
	foot = move_toward( foot, 0. if absf( u ) > 1.1 else 1., dt * 3.5 ); stand = move_toward( stand, 0. if rider or carried else 1., dt * 2.4 ); var tilt := lerpf( lean, -.105 if stand > 0. else -.05, maxf( stand, foot * float( rider ) ) )   # it rests to the left on its stand, or on his foot
	transform = Transform3D( Basis( Vector3.UP, deg_to_rad( yaw ) ) * Basis( Vector3( 1, 0, 0 ), pitch ) * Basis( Vector3( 0, 0, 1 ), tilt ), position )
	var nose := atan2( xr - xf, BASE ); o.transform = Transform3D( Basis( Vector3( 1, 0, 0 ), nose ), Vector3( 0, ( xf + xr ) * .5, 0 ) ); if P.is_empty(): return
	var S := Basis( Vector3( 0, .9, -.436 ).normalized(), -steer ); P.fork.basis = S; P.front.position = Vector3( 0, .336 - .9, .89 - .46 ) + Vector3( 0, -.9, .436 ) * xf; P.front.basis = Basis( Vector3( 1, 0, 0 ), runf ); P.swing.basis = Basis( Vector3( 1, 0, 0 ), xr / .6 ); P.rear.basis = Basis( Vector3( 1, 0, 0 ), runr ); P.stand.basis = Basis( Vector3( 1, 0, 0 ), lerpf( 1.45, 0., stand ) ); solid.transform = o.transform
func noise_( _dt: float ):
	var ua := absf( u )
	for i in hums.size():
		var x: AudioStreamPlayer3D = hums[ i ][ 0 ]; var v := 0.
		match i:
			0: v = clampf( .10 + throttle * .8 + ua * .02, 0., 1. ) * float( rider ); x.pitch_scale = .55 + ua * .075 + slide * .25
			1: v = clampf( .25 + ua * .03 + throttle * .4, 0., 1. ) * float( rider ); x.pitch_scale = .7 + ua * .035
			2: v = clampf( ua / 14., 0., 1. ); x.pitch_scale = .7 + ua * .02
		x.volume_db = linear_to_db( maxf( v, .0001 ) ) + float( hums[ i ][ 1 ] )
func seat() -> Dictionary:  # where he sits, holds and stands, in the machine's own space
	var q: Dictionary = o.get_meta( "q" ).meta; var T := o.transform; var F: Transform3D = P.fork.transform; var piv := Vector3( 0, .9, .46 ); var g := []; for x in q.grips: g.append( T * ( F * ( Fleet.v( x ) - piv ) ) )
	return { seat = T * Fleet.v( q.seat ), grips = g, turn = T.basis * F.basis, pegs = [ T * Fleet.v( q.pegs[ 0 ] ), T * Fleet.v( q.pegs[ 1 ] ) ], foot = foot, gas = throttle, brake = brake, lean = transform.basis.get_euler( EULER_ORDER_YXZ ).z, ground = -.0, u = u, a = a }
