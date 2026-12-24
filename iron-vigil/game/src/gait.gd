extends RefCounted
# gait.gd : how feet go. Measured walks and runs, mixed for the speed, feet stay where they were put down, steps aside when somebody turns on the spot
static var sets: Array = []
static func ready_():
	if sets.is_empty(): sets = JSON.parse_string( FileAccess.get_file_as_string( "res://folk/gait.json" ) )
var ph := 0.; var foot := [ {}, {} ]; var dir := 0.; var mv := 0.; var landed := 0.; var side := 0; var back := false; var hip := Vector3.ZERO; var turn := Vector3.ZERO; var speed := 0.; var land := [ false, false ]; var air := 0.
static func pick( a: Array, u: float ) -> Vector3: var x := u * a.size(); var i := int( x ) % a.size(); var j := ( i + 1 ) % a.size(); var k := x - floorf( x ); return Vector3( lerpf( a[ i ][ 0 ], a[ j ][ 0 ], k ), lerpf( a[ i ][ 1 ], a[ j ][ 1 ], k ), lerpf( a[ i ][ 2 ], a[ j ][ 2 ], k ) )
static func one( a: Array, u: float ) -> float: var x := u * a.size(); var i := int( x ) % a.size(); return lerpf( a[ i ], a[ ( i + 1 ) % a.size() ], x - floorf( x ) )
func step( dt: float, vel: Vector3, leg: float, body: Transform3D, stand: Array, ground: Callable ):  # vel: in the body's space ; stand: two Transform3D, where feet rest when still ; -> foot[ e ].t in body space, hip ( shift ), turn ( degrees )
	ready_(); landed = 0.; land = [ false, false ]; speed = Vector2( vel.x, vel.z ).length(); var k := leg / .87; var want := smoothstep( .06, .45, speed ); mv = move_toward( mv, want, dt * ( 5. if want > mv else 4. ) )
	if speed > .12:
		var a := atan2( vel.x, vel.z ); var b := absf( a ) > 1.92 if not back else absf( a ) > 1.66; back = b; var t := wrapf( a - PI, -PI, PI ) if b else a; dir = lerp_angle( dir, t, 1. - exp( -dt * 9. ) )
	var vs := sqrt( k ); var i := 0
	while i < sets.size() - 2 and speed > float( sets[ i + 1 ].v ) * vs: i += 1
	var A: Dictionary = sets[ i ]; var B: Dictionary = sets[ i + 1 ]; var u := clampf( ( speed / vs - A.v ) / ( B.v - A.v ), 0., 1.3 ); if i == 1: u = smoothstep( .28, .78, u )   # between a walk and a run there is no half way
	var amp := 1.; if i == 0 and speed < A.v * vs: amp = maxf( sqrt( speed / ( A.v * vs ) ), .35 )
	var stride := lerpf( A.stride, B.stride, u ) * leg * amp; ph = fposmod( ph + dt * speed / stride * ( -1. if back else 1. ), 1. ); var Rd := Basis( Vector3.UP, dir ); var hy := clampf( rad_to_deg( dir ), -60., 60. ) * .55; var o0 := pick( A.pos, ph ).lerp( pick( B.pos, ph ), clampf( u, 0., 1. ) ) * leg; hip = Rd * Vector3( o0.x, o0.y, o0.z * .5 ) * mv * amp; turn = ( pick( A.pel, ph ).lerp( pick( B.pel, ph ), clampf( u, 0., 1. ) ) * amp + Vector3( 0, hy, 0 ) ) * mv; var inv := body.affine_inverse()
	for e in 2:
		var s := "l" if e == 0 else "r"; var f: Dictionary = foot[ e ]; var an := pick( A[ s ].an, ph ).lerp( pick( B[ s ].an, ph ), clampf( u, 0., 1. ) ) * leg; var ft := pick( A[ s ].ft, ph ).lerp( pick( B[ s ].ft, ph ), clampf( u, 0., 1. ) ); var dn := lerpf( one( A[ s ].down, ph ), one( B[ s ].down, ph ), clampf( u, 0., 1. ) ) > .5; var st: Transform3D = stand[ e ]; var x0 := st.origin.x
		an.y = st.origin.y + an.y * lerpf( .55, 1., amp ); var go := Rd * Vector3( an.x + x0 * lerpf( .85, .35, clampf( ( speed - 1.5 ) / 2.5, 0., 1. ) ), 0., an.z * amp ); go.y = an.y; var rot := Basis( Vector3.UP, dir * .8 + deg_to_rad( 6. if e == 0 else -6. ) ) * Basis.from_euler( Vector3( deg_to_rad( ft.x * lerpf( .6, 1., amp ) ), deg_to_rad( ft.y * .4 ), deg_to_rad( ft.z * .5 ) ), EULER_ORDER_YXZ )
		if f.is_empty(): f.lock = body * st.origin; f.yaw = body.basis * st.basis; f.on = true; f.sw = 1.; f.from = f.lock; f.fyaw = f.yaw; f.t = st; f.toe = 0.; f.gy = 0.; f.w = 0.
		# standing: the foot stays. If it stands wrong for too long, a step
		var ideal := body * st.origin; var iy: Basis = body.basis * st.basis; var other: Dictionary = foot[ 1 - e ]; var off := Vector2( ideal.x - f.lock.x, ideal.z - f.lock.z ).length(); var ya: float = f.yaw.z.angle_to( iy.z )
		if mv < .5 and f.sw >= 1. and ( off > .13 or ya > .62 ) and other.get( "sw", 1. ) >= 1.: f.sw = 0.; f.from = f.lock; f.fyaw = f.yaw
		var sp: Vector3 = f.lock; var sy: Basis = f.yaw; var lift := 0.
		if f.sw < 1.:
			f.sw = minf( 1., f.sw + dt / .30 ); var c: float = f.sw; c = c * c * c * ( 10. - 15. * c + 6. * c * c ); sp = ( f.from as Vector3 ).lerp( ideal, c ); sy = f.fyaw.slerp( iy, c ); lift = sin( PI * f.sw ) * ( .035 + minf( .05, off * .2 ) )
			if f.sw >= 1.: f.lock = ideal; f.yaw = iy; land[ e ] = true; landed = maxf( landed, .25 )
		# going: on the ground the foot keeps its place in the world
		var w := body * go; if dn and mv > .3:
			if not f.on: f.on = true; f.plant = w; land[ e ] = true; landed = maxf( landed, clampf( speed * .28, .2, 1.4 ) ); side = e
			var pl: Vector3 = f.get( "plant", w ); var er := Vector3( pl.x - w.x, 0, pl.z - w.z ); if er.length() > .16: er = er.normalized() * .16; f.plant = w + er
			f.er = er
		else: f.on = false; f.er = f.get( "er", Vector3() ) * exp( -dt * 16. )
		w += f.er; var gw := w; var p := sp.lerp( gw, mv ); if mv > .5: f.lock = gw; f.yaw = body.basis * Basis( Vector3.UP, dir * .8 ); f.sw = 1.
		var g: float = ground.call( p ) - body.origin.y; f.gy = lerpf( f.gy, g, 1. - exp( -dt * 22. ) ); var q := inv * p; q.y = lerpf( st.origin.y + lift, go.y, mv ) + f.gy; f.t = Transform3D( ( body.basis.transposed() * sy ).orthonormalized().slerp( rot.orthonormalized(), mv ), q ); var pitch := rad_to_deg( asin( clampf( -f.t.basis.z.y, -1., 1. ) ) ); f.toe = clampf( pitch, 0., 48. ) if dn or mv < .5 else clampf( pitch * .3, 0., 20. )
