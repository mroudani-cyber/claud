class_name Rig extends SkeletonModifier3D
# The part of the animation that answers to the world: feet on uneven ground, aim, both arms on whatever they hold,
# recoil, look, leaning, breathing. Runs after the clips and before the springs. Character space: +Z forward, +X his left.
const FING := [ "index", "middle", "ring", "pinky" ]
var sk: Skeleton3D; var B := {}; var hinge := {}; var hand := {}; var knee := {}; var toe := {}; var fin := {}; var len_ := {}; var palm := {}
# inputs, written by the actor every tick
var twist := 0.; var pitch := 0.; var aim_yaw := 0.; var aim_w := 0.; var look := Vector3.ZERO; var look_w := 0.; var lean := Vector2.ZERO; var crouch := 0.; var foot_w := 1.; var ground: Callable; var root_y := 0.; var flinch := Vector3.ZERO; var breath := 0.; var effort := 0.; var drop := 0.; var spine_add := Vector3.ZERO; var head_add := Vector3.ZERO
var curl := { r = [ .25, .3, .34, .38, .2 ], l = [ .25, .3, .34, .38, .2 ] }; var curl_w := { r = 0., l = 0. }
var solve: Callable   # called once the torso is posed: the actor places weapons from the chest and fills in the arms
var gown := []; var clock := 0.; var fo := { l = 0., r = 0. }; var fn := { l = Vector3.UP, r = Vector3.UP }; var pelvis_off := 0.
static func fr( d: Vector3, s: Vector3 ) -> Basis: d = d.normalized(); s = ( s - d * s.dot( d ) ); s = s.normalized() if s.length_squared() > 1e-8 else d.cross( Vector3( .3, .5, .8 ) ).normalized(); return Basis( d, s, d.cross( s ) )
func setup( s: Skeleton3D ) -> void:
	sk = s
	for i in sk.get_bone_count(): B[ sk.get_bone_name( i ) ] = i
	for q: String in [ "l", "r" ]:
		var U := rest( "upperarm_" + q ); var L := rest( "lowerarm_" + q ); var H := rest( "hand_" + q ); var u := L.origin - U.origin; var l := H.origin - L.origin; var h := u.normalized().cross( l.normalized() ).normalized()
		hinge[ q ] = [ U.basis.inverse() * fr( u, h ), L.basis.inverse() * fr( l, h ) ]; len_[ "a" + q ] = [ u.length(), l.length() ]
		var k := []; for f: String in FING: k.append( rest( f + "_01_" + q ).origin )
			
		var mid: Vector3 = ( k[ 0 ] + k[ 1 ] + k[ 2 ] + k[ 3 ] ) * .25; var f_ := mid - H.origin; var n: Vector3 = ( k[ 0 ] - k[ 3 ] ).cross( f_ ).normalized() * ( 1. if q == "l" else -1. ); hand[ q ] = H.basis.inverse() * fr( f_, n ); palm[ q ] = H.affine_inverse() * mid  # columns: fingers, back of hand, thumb side (left: +, right: -)
		fin[ q ] = {}
		for f: String in FING + [ "thumb" ]:
			for j in 3:
				var b := "%s_0%d_%s" % [ f, j + 1, q ]; if not B.has( b ): continue
				var g := rest( b ); var ax: Vector3 = ( k[ 0 ] - k[ 3 ] ).normalized() * ( -1. if q == "l" else 1. )
				if f == "thumb": ax = ( f_.normalized() + n * .35 ).normalized() * ( 1. if q == "l" else -1. )
				fin[ q ][ b ] = [ B[ b ], g.basis.orthonormalized().inverse() * ax ]
		var T := rest( "thigh_" + q ); var C := rest( "calf_" + q ); var F := rest( "foot_" + q ); var t := C.origin - T.origin; var c := F.origin - C.origin; var kn := Vector3( 1, 0, 0 )
		knee[ q ] = [ T.basis.inverse() * fr( t, kn ), C.basis.inverse() * fr( c, kn ) ]; len_[ "k" + q ] = [ t.length(), c.length() ]; toe[ q ] = F.basis.inverse() * Basis()
func rest( b: String ) -> Transform3D: return sk.get_bone_global_rest( B[ b ] )
func g( b: String ) -> Transform3D: return sk.get_bone_global_pose( B[ b ] )
func put( b: String, t: Transform3D ) -> void: sk.set_bone_global_pose( B[ b ], t )
func turn( b: String, q: Basis ) -> void: var t := g( b ); t.basis = q * t.basis; put( b, t )
# ---- one move goes over into the next from exactly where the body is: what is left of the old pose melts away over the new one. Never a jump, never an arm that turns the long way round
var seen: Array[ Quaternion ] = []; var left_: Array[ Quaternion ] = []; var seen_p := Vector3.ZERO; var left_p := Vector3.ZERO; var melt := 1.; var melt_t := .2; var melt_go := 0; var moved: PackedInt32Array = []
func ease_( t: float ) -> void:
	if t <= 0.: return
	melt_go = 2; melt_t = t  # the player of clips lets go a frame later than it is told
func _carry( dt: float ) -> void:
	if moved.is_empty():
		for i in sk.get_bone_count(): var n_ := sk.get_bone_name( i ); if not ( n_.begins_with( "skirt" ) or n_.begins_with( "flap" ) or n_.begins_with( "hair" ) or n_.begins_with( "cape" ) or n_.begins_with( "jig" ) ): moved.append( i )
		seen.resize( moved.size() ); left_.resize( moved.size() ); melt_go = 0
	var pe: int = B.pelvis; var pp := sk.get_bone_pose_position( pe )
	if melt_go > 0:
		var far := ( seen_p - pp ).length() * 1.15; for i in moved.size(): left_[ i ] = ( seen[ i ] * sk.get_bone_pose_rotation( moved[ i ] ).inverse() ).normalized(); far = maxf( far, left_[ i ].get_angle() * .13 if left_[ i ].get_angle() <= PI else ( TAU - left_[ i ].get_angle() ) * .13 )
		melt_t = clampf( far, melt_t, .42 )  # a long way takes its time
	if melt_go > 0: left_p = seen_p - pp; melt = 0.; melt_go -= 1
	else: melt = minf( 1., melt + dt / melt_t )
	var w := 1. - melt * melt * ( 3. - 2. * melt )
	for i in moved.size():
		var q := sk.get_bone_pose_rotation( moved[ i ] ); if w > .001: q = ( Quaternion().slerp( left_[ i ], w ) * q ).normalized(); sk.set_bone_pose_rotation( moved[ i ], q )
		seen[ i ] = q
	if w > .001: pp += left_p * w; sk.set_bone_pose_position( pe, pp )
	seen_p = pp
func _process_modification_with_delta( dt: float ) -> void:
	if sk == null: return
	clock += dt; dt = minf( dt, .05 )
	hdt = minf( dt, .04 ); _carry( dt ); _legs( dt ); _torso()
	if solve.is_valid(): solve.call( dt )
	for q: String in [ "l", "r" ]: if curl_w[ q ] > .002: _curl( q )
	if B.has( "skirt_0_4" ): _skirt()
	if last.is_valid(): last.call( dt )
	face_x = g( "head" )
# ---- a foot that stands, stands: it keeps its place in the world until it lifts. Whoever turns on the spot steps round, one foot after the other
var pace := 0.; var plant := { l = { on = false, wait = false, p = Vector3.ZERO, yaw = 0., off = Vector3.ZERO, yo = 0., st = -1., v = Vector3.ZERO, yv = 0. }, r = { on = false, wait = false, p = Vector3.ZERO, yaw = 0., off = Vector3.ZERO, yo = 0., st = -1., v = Vector3.ZERO, yv = 0. } }
func _plant( q: String, F: Transform3D, rel: Transform3D, floor_: float, dt: float ) -> Transform3D:
	var L: Dictionary = plant[ q ]; var M: Dictionary = plant[ "r" if q == "l" else "l" ]; var X := sk.global_transform; var ball := F * rel.origin; var ry := rest( "ball_" + q ).origin.y; var hb := ball.y - ry; var wb := X * ball; var yaw := atan2( X.basis.z.x, X.basis.z.z ); var lim := .15 + .035 * pace; var up := 0.; var was: Vector3 = L.off; var wasy: float = L.yo; var h := maxf( hdt, .001 )
	if foot_w < .6 or ( L.off as Vector3 ).length() > .8 or L.on and wb.distance_to( L.p ) > 1.2: L.on = false; L.st = -1.; L.wait = false; L.off = Vector3.ZERO; L.yo = 0.; L.v = Vector3.ZERO; L.yv = 0.; was = L.off; wasy = 0.
	else:
		if hb > .05: L.wait = false
		if L.on:
			var o: Vector3 = L.p - wb; o.y = 0.; var y := wrapf( L.yaw - yaw, -PI, PI )
			if hb > .05: L.on = false
			elif o.length() > lim or absf( y ) > .62:
				if pace > 2.4: L.on = false; L.wait = true
				elif M.st < 0.: L.on = false; L.st = 0.
				else: o = o.limit_length( lim + .1 ); y = clampf( y, -.8, .8 ); L.off = o; L.yo = y
			else: L.off = o; L.yo = y
		elif hb < .03 and not L.wait and L.st < 0.: L.on = true; L.p = wb + L.off; L.yaw = yaw + L.yo
	if L.on: L.v = ( ( L.off as Vector3 ) - was ) / h; L.v = ( L.v as Vector3 ).limit_length( 7. ); L.yv = clampf( ( L.yo - wasy ) / h, -6., 6. )
	else: var w := 17. if L.st >= 0. else 13.; L.v += ( -( L.off as Vector3 ) * w * w - ( L.v as Vector3 ) * 2. * w ) * h; L.off += ( L.v as Vector3 ) * h; L.yv += ( -L.yo * w * w - L.yv * 2. * w ) * h; L.yo += L.yv * h  # it swings on from the speed it had
	if L.st >= 0.: L.st += dt / .27; up = sin( clampf( L.st, 0., 1. ) * PI ) * .055; if L.st >= 1.: L.st = -1.
	if absf( L.yo ) > .001: F = Transform3D( Basis( Vector3.UP, L.yo ), ball - Basis( Vector3.UP, L.yo ) * ball ) * F
	F.origin += X.basis.inverse() * ( L.off as Vector3 ) + Vector3( 0, up, 0 ); var sink := floor_ + ry - ( F * rel.origin ).y; if sink > 0. and foot_w > .3: F.origin.y += sink * foot_w  # no toe goes into the ground
	elif settle > 0. and sink > -.14: F.origin.y += ( sink + up ) * settle * foot_w  # and who squats still has both feet on it
	return F
# ---- off the ground: the leg he pushed with trails, the other swings up, then both reach for the floor. Landing sinks into the knees as deep as the fall was hard
var air_w := 0.; var air_to := 0.; var rise := 0.; var lead := "l"; var dip := 0.; var dip_v := 0.
func _air( q: String, F: Transform3D, P: Transform3D ) -> Transform3D:
	var hip := g( "thigh_" + q ).origin; var L: float = len_[ "k" + q ][ 0 ] + len_[ "k" + q ][ 1 ]; var go := clampf( pace / 4., 0., 1. ); var up := smoothstep( -1.5, 2.5, rise ); var first := q == lead; var sx := ( hip.x - P.origin.x ) * .25
	var a := Vector3( sx, -.74, .30 ) if first else Vector3( sx, -.90, -.36 ); var b := Vector3( sx, -.93, .17 ) if first else Vector3( sx, -.88, -.13 ); var s := Vector3( sx, -.90, .05 if first else -.04 ); var to := s.lerp( b.lerp( a, up ), go ) * L; to.x = sx
	var pitch := lerpf( .30, .55 if not first else .12, up ) ; var B_ := Basis( Vector3( 1, 0, 0 ), pitch ) * rest( "foot_" + q ).basis.orthonormalized(); return Transform3D( Basis( F.basis.get_rotation_quaternion().slerp( B_.get_rotation_quaternion(), air_w ) ), F.origin.lerp( hip + Basis( Vector3.UP, twist ) * to, air_w ) )
var face_x := Transform3D()  # the head as it ended up: outside of this the skeleton only shows the clip
func _legs( dt: float ) -> void:
	air_w = lerpf( air_w, air_to, 1. - exp( -( 15. if air_to > air_w else 20. ) * dt ) ); var n_ := maxi( 1, ceili( dt / .008 ) ); for i in n_: dip_v += ( -dip * 190. - dip_v * 19. ) * dt / n_; dip += dip_v * dt / n_
	var P := g( "pelvis" ); if absf( twist ) > .001: P.basis = Basis( Vector3.UP, twist ) * P.basis
	P.basis = Basis( Vector3( 1, 0, 0 ), lean.y * .5 ) * Basis( Vector3( 0, 0, 1 ), lean.x * .5 ) * P.basis; P.origin += Vector3( 0, -drop - clampf( dip, -.05, .34 ), 0 ); var low := 0.; var A := {}
	var rel := {}; for q: String in [ "l", "r" ]: rel[ q ] = g( "foot_" + q ).affine_inverse() * g( "ball_" + q )
	var keep := {}; for q: String in [ "l", "r" ]: keep[ q ] = P * ( g( "pelvis" ).affine_inverse() * g( "foot_" + q ) )
	for q: String in [ "l", "r" ]:
		var want := 0.; var nn := Vector3.UP
		if foot_w > .01 and ground.is_valid(): var r: Array = ground.call( keep[ q ].origin ); want = clampf( r[ 0 ], -.45, .45 ); nn = r[ 1 ]
		fo[ q ] = lerpf( fo[ q ], want * foot_w, 1. - exp( -26. * dt ) ); fn[ q ] = ( fn[ q ] as Vector3 ).lerp( nn, 1. - exp( -12. * dt ) ).normalized(); low = minf( low, fo[ q ] )
	pelvis_off = lerpf( pelvis_off, low, 1. - exp( -( 20. if low < pelvis_off else 10. ) * dt ) ); P.origin.y += pelvis_off; put( "pelvis", P )
	for q: String in [ "l", "r" ]:
		var F: Transform3D = keep[ q ]; var lift := clampf( ( F.origin.y - rest( "foot_" + q ).origin.y ) / .16, 0., 1. ); F.origin.y += fo[ q ] - 0.; var tilt := Quaternion( Vector3.UP, ( fn[ q ] as Vector3 ).lerp( Vector3.UP, lift * .8 + ( 1. - foot_w ) * .2 ).normalized() ); F.basis = Basis( tilt ) * F.basis; F = _plant( q, F, rel[ q ], fo[ q ], dt ); if air_w > .004: F = _air( q, F, P )
		var T := g( "thigh_" + q ); var kd := ( g( "calf_" + q ).origin - ( T.origin + F.origin ) * .5 ); var fwd: Vector3 = F.basis * ( toe[ q ] as Basis ) * Vector3( 0, 0, 1 ); var pole: Vector3 = kd.normalized() * 1.2 + fwd * .5 if kd.length() > .03 else fwd
		_two( "thigh_" + q, "calf_" + q, "foot_" + q, F.origin, pole, knee[ q ], len_[ "k" + q ], F.basis, 1., 1., true )
var settle := 0.; var fold := 0.; var last: Callable; var bench := 0.  # 0 to 1: she sits, and the cloth lies on whatever she sits on
func _skirt() -> void:  # a long skirt goes where knees and calves push it; the springs then make cloth of that
	var M := g( "pelvis" ) * rest( "pelvis" ).affine_inverse()
	if gown.is_empty():
		for c in 8:
			var r := PackedVector3Array(); var n := PackedInt32Array(); var b: Array[ Basis ] = []
			for j in 5: var t := rest( "skirt_%d_%d" % [ c, j ] ); r.append( t.origin ); b.append( t.basis ); n.append( B[ "skirt_%d_%d" % [ c, j ] ] )
			r.append( r[ 4 ] * 2. - r[ 3 ] ); gown.append( [ r, b, n ] )
	fold = smoothstep( .30, .62, 1. - ( g( "pelvis" ).origin.y - minf( g( "foot_l" ).origin.y, g( "foot_r" ).origin.y ) ) / maxf( rest( "pelvis" ).origin.y - rest( "foot_l" ).origin.y, .1 ) ) if bench < .01 else 0.; var low_ := minf( g( "foot_l" ).origin.y, g( "foot_r" ).origin.y ) - .06
	var P := PackedVector3Array(); var F := PackedVector3Array(); var side := PackedFloat32Array(); var ax := M.basis.x; var mid := M * Vector3( 0, .8, .0 )  # points down each leg, and how far each has left the line under its hip
	for q: String in [ "l", "r" ]:
		var h := g( "thigh_" + q ).origin; var k := g( "calf_" + q ).origin; var a := g( "foot_" + q ).origin; var hr := rest( "thigh_" + q ).origin; var fr_ := rest( "foot_" + q ).origin - hr
		for l: Vector3 in [ h.lerp( k, .45 ), h.lerp( k, .75 ), k, k.lerp( a, .35 ), k.lerp( a, .7 ), a + ( a - k ) * .1 ]: var f := l - h - M.basis * ( fr_ * clampf( ( h.y - l.y ) / -fr_.y, 0., 1. ) ); f.y = 0.; P.append( l ); F.append( f ); side.append( 1. if q == "l" else -1. )
	for c in 8:
		var G: Array = gown[ c ]; var r: PackedVector3Array = G[ 0 ]; var o := M * r[ 5 ] - mid; o.y = 0.; o = o.normalized(); var sx := o.dot( ax ); var D := PackedVector3Array(); D.resize( 6 )
		for j in range( 1, 6 ):
			var y := ( M * r[ j ] ).y; var push := [ Vector3.ZERO, Vector3.ZERO ]
			for i in 12:
				var dy := absf( P[ i ].y - y )
				if dy > .19: continue
				var f := F[ i ]; var n := f.length()
				if n < .01: continue
				var v := f * ( 1. + .045 * smoothstep( .02, .12, n ) / n ) * smoothstep( -.62, .05, o.dot( f ) / n ) * ( .25 + .75 * smoothstep( -.55, .15, sx * side[ i ] ) ) * ( 1. - smoothstep( .11, .19, dy ) ); var w := i / 6
				if v.length_squared() > ( push[ w ] as Vector3 ).length_squared(): push[ w ] = v
			var d: Vector3 = push[ 0 ] + push[ 1 ]; var up_ := D[ j - 1 ] * .94; D[ j ] = ( d if d.length_squared() > up_.length_squared() else up_ ).limit_length( .62 ) * 1.06
		for j in range( 4, 0, -1 ):
			var u := D[ j + 1 ] * ( j / ( j + 1. ) * .95 ); if u.length_squared() > D[ j ].length_squared(): D[ j ] = u
		var at := M * r[ 0 ]; var seat := g( "pelvis" ).origin.y - .10; var edge := maxf( P[ 2 ].z, P[ 8 ].z ) - .03; var laid := 0; var fz := M.basis.z; var of := o.dot( fz ); var lap := PackedVector3Array(); var run := 0.
		if ( bench > .01 or fold > .01 ) and of > -.25:  # in front the cloth lies along the thighs, over the knees and falls from there
			var s_ := clampf( sx * 1.5, -1., 1. ) * .5 + .5; var hp := g( "thigh_r" ).origin.lerp( g( "thigh_l" ).origin, s_ ); var kn := P[ 8 ].lerp( P[ 2 ], s_ ); var an := P[ 11 ].lerp( P[ 5 ], s_ ); var wide: Vector3 = M.basis.x * sx * .085; var high := lerpf( .02, .105, smoothstep( -.2, .55, of ) ); var U := Vector3.UP
			lap = PackedVector3Array( [ hp + U * ( high + .035 ) + wide, hp.lerp( kn, .6 ) + U * ( high + .01 ) + wide, kn + U * high * .95 + wide + fz * .01, kn + fz * .085 + U * .02 + wide, kn.lerp( an, .5 ) + fz * .10 + wide * 1.2, an + fz * .10 + wide * 1.4 ] ); if fold > .01: _lap_low( lap, kn, fz, low_ )
			run = maxf( 0., ( at - lap[ 0 ] ).dot( ( lap[ 1 ] - lap[ 0 ] ).normalized() ) )
		for j in 5:
			var v := M.basis * ( r[ j + 1 ] - r[ j ] ); var w := M * r[ j + 1 ] + D[ j + 1 ] - at; w = ( w.normalized() if w.length() > .01 else v.normalized() ) * v.length()
			if lap.size() > 0:
				run += v.length() * .96; var q := run; var to := lap[ 5 ]
				for i in 5:
					var l := lap[ i ].distance_to( lap[ i + 1 ] )
					if q <= l or i == 4: to = lap[ i ] + ( lap[ i + 1 ] - lap[ i ] ) / l * q; break
					q -= l
				w = w.lerp( to - at, maxf( bench, fold * smoothstep( -.25, .1, of ) ) )
			elif bench > .01 and at.y + w.y < seat + .02 and at.z < edge:  # no way down through the board: it spreads in folds, and what is left of it heaps up
				var flat: Vector3 = Vector3( o.x, 0, o.z ) * float( [ .16, .10, .05, .03, .02 ][ laid ] ) + Vector3( 0, seat + .02 + .012 * ( laid % 2 ) - at.y, 0 ); laid = mini( laid + 1, 4 ); w = w.lerp( flat, bench )
			sk.set_bone_global_pose( G[ 2 ][ j ], Transform3D( Basis( Quaternion( v.normalized(), w.normalized() ) ) * M.basis * G[ 1 ][ j ], at ) ); at += w
func _lap_low( lap: PackedVector3Array, kn: Vector3, fz: Vector3, low_: float ) -> void:  # crouched: over the knee it falls in front of the shin and spreads where it meets the ground
	for i in range( 3, 6 ):
		var q := lap[ i ]; var back := ( kn - q ).dot( fz ) + .07; if back > 0.: q += fz * back
		if i > 3 and q.y > kn.y - .10 * ( i - 2 ): q.y = kn.y - .16 * ( i - 2 )
		if q.y < low_ + .03: q += fz * minf( low_ + .03 - q.y, .16 ); q.y = low_ + .03 + .01 * ( i - 3 )
		lap[ i ] = q
var lp := Vector2.ZERO; var lv := Vector2.ZERO; var hdt := .016  # where the head points, on a spring
func _torso() -> void:
	var up := Vector3.UP; var br := sin( clock * ( 1.55 + effort * 2.8 ) ) * ( .006 + .016 * effort ); var share := [ .30, .34, .36 ]; var yaw := -twist + aim_yaw * aim_w
	for i in 3:
		var b := "spine_0%d" % ( i + 1 ); var w: float = share[ i ]; turn( b, Basis( up, yaw * w ) * Basis( Vector3( 1, 0, 0 ), -pitch * aim_w * w * .9 + br * ( 1. if i == 2 else -.3 ) + ( lean.y * .5 + spine_add.x + flinch.x ) * w ) * Basis( Vector3( 0, 0, 1 ), ( lean.x * .5 + spine_add.z + flinch.z ) * w ) * Basis( up, ( spine_add.y + flinch.y ) * w ) )
	var c := sin( clock * ( 1.55 + effort * 2.8 ) - .5 ) * ( .008 + .02 * effort ); for q: String in [ "l", "r" ]: turn( "clavicle_" + q, Basis( Vector3( 0, 0, 1 ), c * ( 1. if q == "l" else -1. ) ) )
	if head_add != Vector3.ZERO: turn( "neck_01", Basis.from_euler( head_add * .4 ) ); turn( "head", Basis.from_euler( head_add * .6 ) )
	if look_w > .01:
		var H := g( "head" ); var d := ( look - H.origin ); var cur := H.basis * ( rest( "head" ).basis.inverse() * Vector3( 0, 0, 1 ) ); var chest := g( "spine_03" ).basis * ( rest( "spine_03" ).basis.inverse() * Vector3( 0, 0, 1 ) )
		if d.length() > .05:
			d = d.normalized(); var y := clampf( Vector2( chest.x, chest.z ).angle_to( Vector2( d.x, d.z ) ), -1.15, 1.15 ); var dy := clampf( d.y, -.6, .6 ); lv += ( ( Vector2( y, dy ) - lp ) * 121. - lv * 22. ) * hdt; lp += lv * hdt; y = lp.x; var f := Vector3( chest.x, 0, chest.z ).normalized().rotated( up, -y ); f.y = lp.y; f = f.normalized(); var q := Quaternion( cur.normalized(), f ); var part := Quaternion.IDENTITY.slerp( q, .42 * look_w ); turn( "neck_01", Basis( part ) ); H = g( "head" ); cur = H.basis * ( rest( "head" ).basis.inverse() * Vector3( 0, 0, 1 ) ); turn( "head", Basis( Quaternion.IDENTITY.slerp( Quaternion( cur.normalized(), f ), look_w * .9 ) ) )
# two bones to a point; the plane they bend in comes from the pole
func _two( a: String, b: String, c: String, to: Vector3, pole: Vector3, fit: Array, L: Array, end: Basis, w: float, hw: float, leg := false ) -> void:
	var A := g( a ); var Bt := g( b ); var C := g( c ); if w < 1.: to = C.origin.lerp( to, w )
	var d := to - A.origin; var r := clampf( d.length(), .08, ( L[ 0 ] + L[ 1 ] ) * .9985 ); var n := d.normalized(); var al: float = ( L[ 0 ] * L[ 0 ] - L[ 1 ] * L[ 1 ] + r * r ) / ( 2. * r ); var hh := sqrt( maxf( L[ 0 ] * L[ 0 ] - al * al, 0. ) )
	if w < 1.: pole = ( Bt.origin - ( A.origin + C.origin ) * .5 ).normalized().lerp( pole.normalized(), w )
	var p := pole - n * pole.dot( n ); p = p.normalized() if p.length_squared() > 1e-6 else n.cross( Vector3( 1, 0, 0 ) ).normalized(); var E := A.origin + n * al + p * hh; var T := A.origin + n * r; var u := ( E - A.origin ).normalized(); var l := ( T - E ).normalized(); var h := p.cross( n ).normalized()
	A.basis = Basis( A.basis.get_rotation_quaternion().slerp( ( fr( u, h ) * ( fit[ 0 ] as Basis ).inverse() ).get_rotation_quaternion(), w ) ); put( a, A ); Bt = g( b ); Bt.basis = Basis( Bt.basis.get_rotation_quaternion().slerp( ( fr( l, h ) * ( fit[ 1 ] as Basis ).inverse() ).get_rotation_quaternion(), w ) ); put( b, Bt )
	C = g( c ); C.basis = Basis( C.basis.get_rotation_quaternion().slerp( end.get_rotation_quaternion(), hw ) ); put( c, C )
# hand frame: x = fingers, y = back of the hand; basis given that way
func reach( q: String, wrist: Vector3, frame: Basis, pole: Vector3, w: float, hw: float ) -> void:
	var end: Basis = frame.orthonormalized() * ( hand[ q ] as Basis ).inverse(); var L: Array = len_[ "a" + q ]; var S := g( "upperarm_" + q ).origin; var over: float = ( wrist - S ).length() - ( L[ 0 ] + L[ 1 ] ) * .985  # shoulder gives before the elbow locks
	if over > 0. and w > .01: var C := g( "clavicle_" + q ); var k := ( S - C.origin ); var qn := Quaternion( k.normalized(), ( k + ( wrist - S ).normalized() * minf( over, .09 ) ).normalized() ); C.basis = Basis( Quaternion.IDENTITY.slerp( qn, w ) ) * C.basis; put( "clavicle_" + q, C )
	_two( "upperarm_" + q, "lowerarm_" + q, "hand_" + q, wrist, pole, hinge[ q ], L, end, w, w * hw )
	# the forearm shares the turn of the wrist
	var LA := g( "lowerarm_" + q ); var H := g( "hand_" + q ); var ax := ( H.origin - LA.origin ).normalized(); var now: Vector3 = H.basis * ( hand[ q ] as Basis ).y; var own: Vector3 = LA.basis * ( ( rest( "lowerarm_" + q ).basis.inverse() * rest( "hand_" + q ).basis ) * ( hand[ q ] as Basis ).y ); now = ( now - ax * now.dot( ax ) ); own = ( own - ax * own.dot( ax ) )
	if now.length() > .2 and own.length() > .2: var t := own.normalized().signed_angle_to( now.normalized(), ax ); LA.basis = Basis( ax, t * .5 * w ) * LA.basis; put( "lowerarm_" + q, LA ); H = g( "hand_" + q ); H.basis = Basis( ax, -t * .5 * w ) * H.basis; put( "hand_" + q, H )
func _curl( q: String ) -> void:
	var w: float = curl_w[ q ]; var L: Array = curl[ q ]
	for f in 5:
		var name_: String = ( FING + [ "thumb" ] )[ f ]
		for j in 3:
			var b := "%s_0%d_%s" % [ name_, j + 1, q ]; if not fin[ q ].has( b ): continue
			var e: Array = fin[ q ][ b ]; var a: float = L[ f ] * ( [ .95, 1.25, .9 ][ j ] if f < 4 else [ .4, .7, .8 ][ j ] ); var rst := sk.get_bone_rest( e[ 0 ] ).basis.get_rotation_quaternion(); var want := rst * Quaternion( e[ 1 ], a ); sk.set_bone_pose_rotation( e[ 0 ], sk.get_bone_pose_rotation( e[ 0 ] ).slerp( want, w ) )
func hold( q: String, at: Vector3, f: Vector3, n: Vector3, pole: Vector3, w: float, along := .72, deep := .030 ) -> void:  # put the palm on a point of something
	var F := fr( f, n ); var k: float = ( palm[ q ] as Vector3 ).length() * sk.get_bone_global_rest( B[ "hand_" + q ] ).basis.get_scale().x; reach( q, at - F.x * k * along + F.y * deep, F, pole, w, 1. )
func palm_frame( q: String, along := .72, deep := .030 ) -> Transform3D:  # where a held thing sits now: x fingers, y back of hand, z thumb side
	var H := g( "hand_" + q ); var F := H.basis.orthonormalized() * ( hand[ q ] as Basis ); var k: float = ( palm[ q ] as Vector3 ).length() * H.basis.get_scale().x; return Transform3D( Basis( F.x, F.y, F.z * ( 1. if q == "l" else -1. ) ), H.origin + F.x * k * along - F.y * deep )
func on( bone: String, x: Transform3D ) -> Transform3D: return g( bone ) * rest( bone ).affine_inverse() * x
