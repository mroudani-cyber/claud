extends RefCounted
# fighter.gd : somebody with a weapon. What he wants ( look, go, aim, crouch, lean, shoot, reload ) becomes a whole body: feet from measured steps, a spine that leans into it, a weapon with weight on springs, two hands that hold it.
# The eye leads: the body is built under it, so what the player sees is what the body does.
const Body := preload( "res://src/body.gd" ); const Gait := preload( "res://src/gait.gd" ); const Gun := preload( "res://src/gun.gd" )
var body := Body.new(); var gait := Gait.new(); var gun: Gun; var guns := {}; var tell: Callable   # tell( what, data )
var pos := Vector3.ZERO; var yaw := 0.; var pitch := 0.; var ayaw := 0.; var apitch := 0.; var vel := Vector3.ZERO; var ground := func( p: Vector3 ) -> float: return pos.y
var aiming := false; var sprint := false; var crouch := 0.; var lean := 0.; var low := 0.; var trigger := false
var aim := 0.; var spr := 0.; var lo := 0.; var t := 0.; var gp := Vector3( -.09, -.3, .1 ); var gpv := Vector3.ZERO; var gr := Vector3( 40, 0, 0 ); var grv := Vector3.ZERO; var sw := Vector3.ZERO; var swv := Vector3.ZERO; var sr := Vector3.ZERO; var srv := Vector3.ZERO; var rp := Vector3.ZERO; var rpv := Vector3.ZERO; var ra := Vector3.ZERO; var rav := Vector3.ZERO; var hb := Vector3.ZERO; var hbv := Vector3.ZERO; var cr := Vector3.ZERO; var crv := Vector3.ZERO
var act := {}; var eye := Transform3D(); var tg := Transform3D(); var ly := 0.; var lp := 0.; var tr := 0.; var since := 9.; var burst := 0; var reset := true; var hurt := 0.; var seen := false; var eo := Vector3( 0, .077, .095 ); var eyeh := 1.695; var calm := 1.; var still := false; var tired := 0.; var lhand := Transform3D(); var use := {}
func setup( who: String, parent: Node3D, weapons: Array, first := false ):
	seen = first; body.setup( who, parent, first ); eyeh = body.J[ Body.HEA ].y + eo.y - .05
	for w in weapons: var g := Gun.new(); g.setup( w, body.node ); guns[ w ] = g; g.node.visible = false
	if not weapons.is_empty(): gun = guns[ weapons[ 0 ] ]; gun.node.visible = true
func light( l: Dictionary ):
	body.light( l )
	for g in guns.values(): g.light( l )
static func spring( x: Vector3, v: Vector3, to: Vector3, w: float, z: float, dt: float ) -> Array:
	var n := maxi( 1, ceili( w * dt / .4 ) ); var h := dt / n
	for i in n: v += ( ( to - x ) * w * w - v * 2. * z * w ) * h; x += v * h
	return [ x, v ]
static func ease_( u: float ) -> float: u = clampf( u, 0., 1. ); return u * u * u * ( 10. - 15. * u + 6. * u * u )
static func n1( x: float, s: float ) -> float: return ( sin( x + s ) + .6 * sin( x * 1.73 + s * 2.1 ) + .4 * sin( x * 2.91 + s * 3.7 ) ) / 2.
# ---- hand positions as [ wrist, fingers, palm, the twenty joint angles ], in the body's space
func grip( n: String, off := Vector3.ZERO ) -> Array: var g: Dictionary = gun.grips[ n ]; return [ tg * ( g.w + off ), tg.basis * g.f, tg.basis * g.p, g.fl ]
static func mix( a: Array, b: Array, u: float, bow := Vector3.ZERO ) -> Array:
	var fl := PackedFloat32Array(); fl.resize( 20 ); var fa: PackedFloat32Array = a[ 3 ]; var fb: PackedFloat32Array = b[ 3 ]
	for i in 20: fl[ i ] = lerpf( fa[ i ], fb[ i ], u )
	return [ a[ 0 ].lerp( b[ 0 ], u ) + bow * 4. * u * ( 1. - u ), a[ 1 ].normalized().slerp( b[ 1 ].normalized(), u ), a[ 2 ].lerp( b[ 2 ], u ), fl ]
const LOOSE := [ 52, 62, 34, 55, 66, 36, 58, 68, 38, 60, 68, 38, 26, 30, 22, 0, 0, 0, 0, 0 ]; const OPEN := [ 12, 16, 9, 10, 15, 9, 12, 17, 10, 16, 20, 12, 20, 12, 8, 3, 0, 0, -3, 0 ]; const FIST := [ 78, 88, 55, 80, 92, 56, 82, 92, 56, 82, 90, 54, 38, 42, 30, 0, 0, 0, 0, 0 ]; const PINCH := [ 48, 52, 28, 52, 56, 30, 58, 66, 36, 62, 70, 40, 34, 24, 18, 0, 0, 0, 0, 0 ]
func near( bone: int, off: Vector3, f: Vector3, p: Vector3, fl ) -> Array: return [ body.P[ bone ] + body.G[ bone ] * off, body.G[ bone ] * f, body.G[ bone ] * p, PackedFloat32Array( fl ) ]   # a place on the body
# ---- what hands do in time: each entry [ second, which place, shifted by, bow of the way there ]
func spot( n: String, off: Vector3 ) -> Array:
	match n:
		"pouch": return near( Body.PEL, Vector3( .264, .025, .070 ) + off, Vector3( -.127, -.93, .353 ), Vector3( -.959, .12, -.238 ), gun.grips.mag.fl )
		"catch": return [ tg * ( gun.pts.catch + Vector3( .016, -.030, -.125 ) + off ), tg.basis * Vector3( -.10, .22, .97 ), tg.basis * Vector3( -.97, .1, -.1 ), PackedFloat32Array( OPEN ) ]
		"slide": return [ tg * ( Vector3( .050, .046, -.105 ) + off ), tg.basis * Vector3( -.52, .02, .60 ), tg.basis * Vector3( -.45, -.85, -.2 ), PackedFloat32Array( [ 42, 50, 30, 44, 52, 32, 46, 54, 34, 50, 56, 34, 24, 14, 10, 0, 0, 0, 0, 0 ] ) ]
		"chest": return near( Body.CHE, Vector3( .14, -.14, .25 ) + off, Vector3( -.6, .35, .6 ), Vector3( -.6, -.1, -.6 ), OPEN )
		"fore": if gun.name == "pistol": return guard( off )
	return grip( n, off )
func guard( off := Vector3.ZERO ) -> Array:   # a pistol is shot with one hand: the other is a loose fist before the breastbone, ready to push a door or a man, and works like any arm when he runs
	var s := cos( gait.ph * TAU - .15 ); var k := ease_( spr ); var p := Vector3( .125, -.115, .245 ).lerp( Vector3( .215, -.235 + .075 * s, .175 + .135 * s ), k ) + Vector3( 0, .006 * s, .004 * s ) * gait.mv
	return near( Body.CHE, p + off, Vector3( -.78, .42, .46 ).lerp( Vector3( -.22, .35 + .3 * s, .9 ), k ), Vector3( -.10, -.35, -.93 ).lerp( Vector3( -.95, -.05, -.25 ), k ), LOOSE )
func hand_track( tm: float, keys: Array ) -> Array:
	if tm <= keys[ 0 ][ 0 ]: return spot( keys[ 0 ][ 1 ], keys[ 0 ][ 2 ] )
	for i in range( 1, keys.size() ):
		if tm < keys[ i ][ 0 ]: var a: Array = keys[ i - 1 ]; var b: Array = keys[ i ]; return mix( spot( a[ 1 ], a[ 2 ] ), spot( b[ 1 ], b[ 2 ] ), ease_( ( tm - a[ 0 ] ) / ( b[ 0 ] - a[ 0 ] ) ), b[ 3 ] if b.size() > 3 else Vector3.ZERO )
	return spot( keys[ -1 ][ 1 ], keys[ -1 ][ 2 ] )
static func track( tm: float, keys: Array ) -> Vector3:
	if tm <= keys[ 0 ][ 0 ]: return keys[ 0 ][ 1 ]
	for i in range( 1, keys.size() ):
		if tm < keys[ i ][ 0 ]: return ( keys[ i - 1 ][ 1 ] as Vector3 ).lerp( keys[ i ][ 1 ], ease_( ( tm - keys[ i - 1 ][ 0 ] ) / ( keys[ i ][ 0 ] - keys[ i - 1 ][ 0 ] ) ) )
	return keys[ -1 ][ 1 ]
func busy() -> bool: return not act.is_empty()
func reload() -> bool:
	if busy() or gun == null or gun.rounds >= int( gun.K.mag ) + 1 or gun.spare <= 0: return false
	var empty := gun.held or gun.rounds == 0; var o := Vector3.ZERO; var a := { n = "reload", t = 0., empty = empty, i = 0 }
	if gun.name == "rifle":
		a.keys = [ [ .06, "fore", o ], [ .40, "mag", o, Vector3( .02, -.05, -.02 ) ], [ .50, "mag", o ], [ .68, "mag", Vector3( 0, -.15, -.02 ) ], [ 1.06, "pouch", o, Vector3( .06, .02, .08 ) ], [ 1.16, "pouch", o ], [ 1.50, "mag", Vector3( 0, -.15, -.02 ), Vector3( .05, -.02, .09 ) ], [ 1.66, "mag", Vector3( 0, .004, 0 ) ], [ 1.74, "mag", Vector3( 0, -.004, 0 ) ] ]
		a.keys += [ [ 1.98, "catch", Vector3( .014, 0, 0 ), Vector3( .03, 0, 0 ) ], [ 2.06, "catch", o ], [ 2.42, "fore", o, Vector3( .03, -.03, 0 ) ] ] if empty else [ [ 2.10, "fore", o, Vector3( .03, -.03, .0 ) ] ]
		a.ev = [ [ .16, "cloth" ], [ .46, "catch" ], [ .50, "magout" ], [ 1.02, "drop" ], [ 1.10, "magnew" ], [ 1.62, "magin" ], [ 1.66, "seat" ] ] + ( [ [ 2.06, "release" ] ] if empty else [] ); a.d = 2.42 if empty else 2.10
		a.gp = [ [ 0., Vector3() ], [ .34, Vector3( .055, .082, .045 ) ], [ .50, Vector3( .058, .088, .050 ) ], [ .62, Vector3( .055, .074, .048 ) ], [ 1.10, Vector3( .050, .060, .040 ) ], [ 1.52, Vector3( .058, .080, .050 ) ], [ 1.67, Vector3( .058, .098, .050 ) ], [ 1.85, Vector3( .030, .050, .020 ) ], [ a.d, Vector3() ] ]
		a.gr = [ [ 0., Vector3() ], [ .34, Vector3( -24, -15, 26 ) ], [ .55, Vector3( -20, -17, 31 ) ], [ 1.10, Vector3( -15, -13, 22 ) ], [ 1.50, Vector3( -23, -16, 30 ) ], [ 1.68, Vector3( -26, -14, 27 ) ], [ 1.92, Vector3( -12, -6, -14 if empty else 10 ) ], [ a.d, Vector3() ] ]
	else:
		a.keys = [ [ .02, "fore", o ], [ .30, "pouch", Vector3( -.015, .035, -.005 ), Vector3( .05, 0, .04 ) ], [ .62, "pouch", o ], [ .70, "pouch", o ], [ 1.02, "mag", Vector3( 0, -.13, -.04 ), Vector3( .03, -.02, .06 ) ], [ 1.16, "mag", Vector3( 0, .003, 0 ) ], [ 1.22, "mag", Vector3( 0, .003, 0 ) ] ]; a.ev = [ [ .10, "catch" ], [ .14, "magout" ], [ .16, "drop" ], [ .66, "magnew" ], [ 1.12, "magin" ], [ 1.16, "seat" ] ]
		if empty: a.keys += [ [ 1.46, "slide", o, Vector3( .05, .03, 0 ) ], [ 1.54, "slide", o ], [ 1.64, "slide", Vector3( 0, 0, -.045 ) ], [ 1.95, "fore", o, Vector3( .05, 0, -.02 ) ] ]; a.ev += [ [ 1.62, "release" ] ]; a.d = 1.95
		else: a.keys += [ [ 1.48, "fore", o, Vector3( .02, -.02, 0 ) ] ]; a.d = 1.48
		a.gp = [ [ 0., Vector3() ], [ .22, Vector3( .01, .055, -.09 ) ], [ 1.05, Vector3( .015, .050, -.10 ) ], [ 1.17, Vector3( .015, .064, -.10 ) ], [ 1.5, Vector3( .01, .035, -.07 ) ], [ a.d, Vector3() ] ]; a.gr = [ [ 0., Vector3() ], [ .22, Vector3( -24, -10, 26 ) ], [ 1.05, Vector3( -26, -12, 30 ) ], [ 1.4, Vector3( -14, 4, -8 if empty else 10 ) ], [ a.d, Vector3() ] ]
	act = a; return true
func swap( n: String ) -> bool:
	if busy() or gun == guns[ n ]: return false
	var o := Vector3.ZERO; var dn := Vector3( -.06, -.34, -.10 ); var dr := Vector3( 62, -8, 10 )
	act = { n = "swap", t = 0., d = .95, to = n, i = 0, ev = [ [ .05, "cloth" ], [ .42, "swap" ], [ .50, "draw" ] ], gp = [ [ 0., o ], [ .40, dn ], [ .44, dn ], [ .95, o ] ], gr = [ [ 0., o ], [ .40, dr ], [ .44, dr ], [ .95, o ] ], keys = [ [ 0., "fore", o ], [ .34, "chest", o ], [ .55, "chest", o ], [ .88, "fore", o ] ] }; return true
func event( w: String ):
	match w:
		"magout": gun.mag_on = true; act.hold = true; if gun.name == "pistol": gun.mag_on = false; act.hold = false
		"drop": gun.mag_on = false; act.hold = false
		"magnew": gun.mag_on = true; act.hold = true
		"magin": pass
		"seat": act.hold = false; gun.magt = Transform3D(); var ch := 1 if gun.rounds > 0 and not gun.held else 0; var n := mini( int( gun.K.mag ), gun.spare ); gun.spare += maxi( 0, gun.rounds - ch ) - n; gun.rounds = n + ch; rpv.y += .22; rav.x -= 26.
		"release": gun.held = false; gun.cyc = -1.; rpv.z += .16; rav.x += 22.
		"swap": gun.node.visible = false; gun = guns[ act.to ]; gun.node.visible = true
	if tell.is_valid(): tell.call( w, {} )
func shoot() -> Dictionary:  # -> where the bullet starts and which way, or nothing
	if gun == null or busy() or spr > .35 or lo > .6 or gun.held or gun.rounds <= 0 or since < 60. / gun.K.rpm: return {}
	since = 0.; burst += 1; var a := ( 1. - .35 * aim - .18 * crouch ) * ( 1.32 if gun.name == "pistol" else 1. ); var P: float = gun.K.bullet * gun.K.v0 * 1.35; var m: float = gun.K.mass + 3.6 * calm; gun.fire(); var held_ := clampf( burst / 6., 0., 1. )
	rpv += Vector3( randf_range( -.05, .05 ), randf_range( .02, .10 ), -P / m ) * a * 1.08; var up: float = 78. * gun.K.rise * a * lerpf( 1.1, .72, held_ ); rav += Vector3( -up * randf_range( .85, 1.15 ), randf_range( -.42, .36 ) * up, randf_range( -.5, .9 ) * up * .8 ); crv += Vector3( -13. * randf_range( .7, 1.2 ) * a, randf_range( -7., 7. ), randf_range( -9., 9. ) ) * gun.K.kick; apitch -= .16 * a * gun.K.rise * lerpf( 1., .5, held_ ); ayaw += randf_range( -.07, .06 ) * a
	var T := body.node.global_transform * tg; var d := ( T.basis * Vector3( 0, .066 / 50. if gun.name == "rifle" else .030 / 25., 1. ) ).normalized(); return { from = T * gun.pts.muzzle, dir = d, T = T }
# ---- on the machine: everything is said in its own space: seat, bars, pegs; the head stays level and looks where he looks
var ride: Node3D; var rlean := 0.; var hang_ := 0.; var saw := Vector3.ZERO; var sawv := Vector3.ZERO
func riding( dt: float ):
	t += dt; since += dt; aim = 0.; spr = 0.; trigger = false; var s: Dictionary = ride.seat(); var N := ride.global_transform; body.node.transform = N; pos = N.origin; var iv := N.basis.transposed()
	var q := spring( saw, sawv, Vector3( clampf( s.a * .030, -.10, .10 ), s.lean * .55, clampf( s.u / 22., 0., 1. ) ), 6.5, .8, dt ); saw = q[ 0 ]; sawv = q[ 1 ]   # his trunk goes back with the pull, forward with the brake, into the curve
	var fc: Basis = s.get( "face", Basis() ); var up_: bool = s.has( "face" )   # one can also stand behind something and hold it
	var lx := ( 9. if up_ else 15. ) + 11. * saw.z - rad_to_deg( saw.x ) * 1.0; var side := rad_to_deg( saw.y ) * .10; var br := sin( t * TAU * .26 ); body.root = s.seat + Vector3( -saw.y * .05, .155, -.02 ); body.G[ Body.PEL ] = fc * Body.rv( lx * .30 - ( 0. if up_ else 6. ), 0., side )
	for x in [ [ Body.BEL, .55 ], [ Body.WAI, .85 ], [ Body.CHE, 1.1 ] ]: body.G[ x[ 0 ] ] = fc * Body.rv( lx * float( x[ 1 ] ) + .5 * br, 0. if up_ else wrapf( yaw - ride.yaw, -180., 180. ) * .10 * float( x[ 1 ] ), side * 1.6 * float( x[ 1 ] ) )
	var lv := Basis.from_euler( Vector3( deg_to_rad( pitch ), deg_to_rad( yaw ), float( s.lean ) * .42 ), EULER_ORDER_YXZ ); var H := ( iv * lv ).orthonormalized(); body.G[ Body.HEA ] = H; body.G[ Body.NEC ] = Basis( body.G[ Body.CHE ].get_rotation_quaternion().slerp( H.get_rotation_quaternion(), .5 ) ); body.fk(); var E := body.at( Body.HEA, body.J[ Body.HEA ] + eo )
	eye = N * Transform3D( iv * lv * Body.rv( cr.x * .5 + hurt * 2. ), E ); var a := spring( cr, crv, Vector3.ZERO, 19., .5, dt ); cr = a[ 0 ]; crv = a[ 1 ]
	for e in 2:
		var x := 1. if e == 0 else -1.; var peg: Vector3 = s.pegs[ e ] + Vector3( x * .035, .105, -.075 ); var fb := fc * Body.rv( 0. if up_ else 6., x * 9. ); var pole := fc * Vector3( x * .30, .55, 1. )
		if e == 0 and s.foot > 0.:   # a foot on the ground when it stands
			var k := ease_( s.foot ); var gd := iv * ( Vector3( N.origin.x, N.origin.y + body.J[ Body.L + Body.FOO ].y + .02, N.origin.z ) + Basis( Vector3.UP, deg_to_rad( ride.yaw ) ) * Vector3( .33, 0, -.16 ) - N.origin ); peg = peg.lerp( gd, k ) + Vector3( .10, .05, 0 ) * sin( k * PI ); fb = Basis( fb.get_rotation_quaternion().slerp( ( iv * Basis( Vector3.UP, deg_to_rad( ride.yaw + 14. ) ) ).orthonormalized().get_rotation_quaternion(), k ) )
		body.leg( e, peg, fb, pole )
		var T: Basis = s.turn; var tw: float = 0. if e == 0 else -deg_to_rad( 24. ) * s.gas; var R := T * Basis( Vector3( 1, 0, 0 ), tw ); var f := R * Vector3( -x * .10, -.42, .90 ); var pm := R * Vector3( 0, -.90, -.42 ); var w: Vector3 = s.grips[ e ] - f.normalized() * .086 - pm.normalized() * .034 + T * Vector3( x * .004, 0, 0 )
		body.flex[ e ] = PackedFloat32Array( BAR ); if s.brake > .05: for i in 6: body.flex[ e ][ i ] = lerpf( BAR[ i ], [ 30., 44., 22., 32., 48., 24. ][ i ], s.brake )
		body.arm( e, w, body.hand_basis( e, f, pm ), T * Vector3( x * .75, -.62, -.35 ) )
	if gun != null: gun.magt = Transform3D(); gun.node.visible = gun.name == "rifle"; var C := body.G[ Body.CHE ]; tg = Transform3D( C * Body.rv( -62., 0., 90. ) * Basis( Vector3( 0, 0, 1 ), PI * .5 ), body.P[ Body.CHE ] + C * Vector3( .10, .02, -.255 ) ); gun.node.transform = tg; gun.step( dt )
	body.props = {}; body.write(); if gun != null: gun.write()
	reset = true; gp = Vector3( -.09, -.45, .1 ); gpv = Vector3.ZERO; act = {}
const BAR := [ 62, 74, 40, 66, 78, 42, 68, 80, 44, 70, 78, 44, 36, 40, 26, 0, 0, 0, 0, 0 ]
func update( dt: float ):
	if ride != null: riding( dt ); return
	t += dt; since += dt; if since > .28: burst = 0
	if reset: ly = ayaw; lp = apitch
	body.node.transform = Transform3D( Basis( Vector3.UP, deg_to_rad( yaw ) ), pos ); var N := body.node.transform; var lv := N.basis.transposed() * vel; aim = move_toward( aim, 1. if aiming and not sprint and lo < .5 and act.get( "n", "" ) != "swap" else 0., dt * 5.2 ); spr = move_toward( spr, 1. if sprint and not busy() else 0., dt * 4.6 ); lo = move_toward( lo, low, dt * 5. );
	var fy := body.J[ Body.L + Body.FOO ].y; var br := lerpf( .115, .085, spr ); var st := [ Transform3D( Basis( Vector3.UP, deg_to_rad( 9. ) ), Vector3( .118, fy, .115 + crouch * .12 ) ), Transform3D( Basis( Vector3.UP, deg_to_rad( -31. ) ), Vector3( -.128, fy, -.135 - crouch * .12 ) ) ]; var legl := body.J[ Body.L + Body.THI ].y - fy; gait.step( dt, lv, legl, N, st, ground )
	if gait.landed > 0.: hbv.y -= gait.landed * .20; rpv.y -= gait.landed * .055; rav.x += gait.landed * 9. * ( 1. - .6 * aim ); rav.z += gait.landed * ( 7. if gait.side == 0 else -7. ); if tell.is_valid(): tell.call( "foot", { hard = gait.landed, e = gait.side } )
	var a := spring( hb, hbv, Vector3.ZERO, 17., .62, dt ); hb = a[ 0 ]; hbv = a[ 1 ]; a = spring( cr, crv, Vector3.ZERO, 19., .5, dt ); cr = a[ 0 ]; crv = a[ 1 ]
	# the eye
	var cs := crouch * crouch * ( 3. - 2. * crouch ); var pr := deg_to_rad( pitch ); var brth := sin( t * TAU * lerpf( .24, .55, tired ) ); var E := Vector3( -lean * .24, lerpf( eyeh, eyeh - .56, cs ) - absf( lean ) * .045, .075 + cs * .06 + spr * .07 ); E += Basis( Vector3( 1, 0, 0 ), pr ) * eo - eo + Vector3( 0, -.02, .05 ) * maxf( 0., sin( pr ) ); E += Vector3( gait.hip.x * .75, gait.hip.y * .80, gait.hip.z * .4 ) + hb + Vector3( 0, .0022 * brth * ( 1. + tired ), 0 )
	var gy: float = lerpf( 0., minf( gait.foot[ 0 ].gy, gait.foot[ 1 ].gy ), .0 ); E.y += gy
	# the trunk under it
	var tn := gait.turn; var mv := gait.mv; body.root = Vector3( 0, body.J[ 0 ].y - .04 - cs * .50, -.03 - cs * .11 ) + gait.hip; body.G[ Body.PEL ] = Body.rv( 5. + cs * 6. + tn.x + spr * 7., -17. * ( 1. - mv ) * ( 1. - spr ) + tn.y, tn.z + lean * 5. )
	var lx := 8. + cs * 13. + pitch * .36 + spr * 11. + aim * 2.5 + .5 * brth + clampf( lv.z, -2., 4. ) * .8; var cy := -11. * ( 1. - spr ) - ( tn.y - clampf( rad_to_deg( gait.dir ), -60., 60. ) * .55 * mv ) * .75 + clampf( rad_to_deg( gait.dir ), -60., 60. ) * .10 * mv; var cz := lean * 17. - tn.z * .5
	for x in [ [ Body.BEL, .35 ], [ Body.WAI, .7 ], [ Body.CHE, 1. ] ]: var f: float = x[ 1 ]; body.G[ x[ 0 ] ] = Body.rv( lx * f, lerpf( tn.y, cy, f ) - ( 1. - mv ) * 17. * ( 1. - f ) * ( 1. - spr ), cz * f )
	var hr := lean * 7. + aim * ( 3. if seen or gun == null or gun.name == "pistol" else 9. ); body.G[ Body.HEA ] = Body.rv( pitch, 0., hr ); body.G[ Body.NEC ] = Body.rv( lerpf( lx, pitch, .5 ), cy * .4, lerpf( cz, hr, .5 ) ); body.fk(); body.root += E - body.at( Body.HEA, body.J[ Body.HEA ] + eo ); body.fk()
	var cam := Basis.from_euler( Vector3( deg_to_rad( pitch + cr.x * .5 + hurt * 2. ), deg_to_rad( cr.y * .35 ), deg_to_rad( lean * 5. + cr.z * .35 + tn.z * .16 * mv ) ), EULER_ORDER_YXZ ); eye = N * Transform3D( cam, E )
	# legs
	for e in 2: var f: Dictionary = gait.foot[ e ]; var fb: Basis = f.t.basis; var pole := fb.x.cross( Vector3.UP ).normalized() + Vector3( .22 if e == 0 else -.22, .15, 0 ) * lerpf( 1., .3, mv ); body.leg( e, f.t.origin, fb, pole, f.toe )
	if gun != null: weapon( dt, E, lv, brth ); body.props = { gun.name: tg } if gun.node.visible else {}; body.write(); gun.write()
	else: free_hands( dt, brth ); body.write()
	ly = ayaw; lp = apitch; reset = false
func weapon( dt: float, E: Vector3, lv: Vector3, brth: float ):
	var pist := gun.name == "pistol"; var hip := ( Vector3( -.092, -.138, .275 ) if seen else Vector3( -.112, -.182, .245 ) ) if not pist else Vector3( -.125, -.130, .470 ); var hr := Vector3( -1.2, 2.4, 3. ) if not pist else Vector3( 1.5, 3.4, 7. ); var ep: Vector3 = -gun.pts.eye if not pist else Vector3( 0, -.030, .47 if seen else .60 ); var tp := hip.lerp( ep, ease_( aim ) ); var tq := hr * ( 1. - aim ); tp += Vector3( 0, .018, -.03 ) * crouch * ( 1. - aim ); tq.z += -7. * crouch * ( 1. - aim )
	if not seen: tp.y -= .13 * spr; tq.x += 22. * spr; if not pist: tp += Vector3( -.118, -.052, .055 ) * ease_( aim )   # a closed helmet cannot lie on the stock: he holds it against the shoulder beside the cheek
	tp = tp.lerp( Vector3( -.070, -.128, .285 ) if not pist else Vector3( -.09, -.165, .36 ), spr ); tq = tq.lerp( Vector3( -6, 44, 26 ) if not pist else Vector3( -34, 14, 6 ), spr ); tp = tp.lerp( Vector3( -.07, -.20, .10 ), lo ); tq = tq.lerp( Vector3( 38, 14, 6 ), lo )
	if busy():
		act.t += dt; tp += Fighter_track( act.t, act.get( "gp", [] ) ) * ( 1. - .35 * aim ); tq += Fighter_track( act.t, act.get( "gr", [] ) )
		while act.i < act.ev.size() and act.t >= act.ev[ act.i ][ 0 ]: act.i += 1; event( act.ev[ act.i - 1 ][ 1 ] )
	var w := lerpf( 12.5, 16., aim ) * ( 1. if not pist else 1.25 ); var a := spring( gp, gpv, tp, w, .84, dt ); gp = a[ 0 ]; gpv = a[ 1 ]; a = spring( gr, grv, tq, w * .95, .78, dt ); gr = a[ 0 ]; grv = a[ 1 ]
	# weight: the weapon comes after the look, and swings a little past
	var dy := wrapf( ayaw - ly, -180., 180. ) / maxf( dt, .001 ); var dp := ( apitch - lp ) / maxf( dt, .001 ); var k := lerpf( 1., .30, aim ); var to := Vector3( clampf( -dp * .020, -5., 5. ), clampf( -dy * .020, -6.5, 6.5 ), clampf( dy * .016, -6., 6. ) ) * k; a = spring( sr, srv, to, 11.5, .58, dt ); sr = a[ 0 ]; srv = a[ 1 ]; a = spring( sw, swv, Vector3( clampf( -dy * .00009 - lv.x * .0045, -.03, .03 ), clampf( dp * .00008, -.02, .02 ), -clampf( lv.z, -4., 6. ) * .0022 ) * k, 10., .62, dt ); sw = a[ 0 ]; swv = a[ 1 ]
	a = spring( rp, rpv, Vector3.ZERO, 40., .85, dt ); rp = a[ 0 ]; rpv = a[ 1 ]; a = spring( ra, rav, Vector3.ZERO, 23., .52, dt ); ra = a[ 0 ]; rav = a[ 1 ]
	var ph := gait.ph * TAU; var m := gait.mv * minf( 1., gait.speed / 1.6 ); var big := lerpf( 1., 2.6, spr ) * lerpf( 1., .28, aim ); var bp := Vector3( cos( ph ) * .0062, -absf( cos( ph ) ) * .0052 + .003, sin( ph * 2. ) * .0024 ) * m * big; var bq := Vector3( sin( ph * 2. + .6 ) * .55, cos( ph + .4 ) * .75, cos( ph ) * 1.1 ) * m * big
	var tm := lerpf( 1., .45, aim ) * ( 1. + tired * 1.6 ) * ( .35 if still else 1. ) * ( 1.5 if pist else 1. ); bp += Vector3( n1( t * .7, 1. ) * .0016, .0018 * brth + n1( t * .9, 4. ) * .0010, 0 ) * tm; bq += Vector3( n1( t * 1.1, 2. ) * .28 + brth * .16 + n1( t * 9., 5. ) * .035, n1( t * .83, 7. ) * .30 + n1( t * 8., 9. ) * .03, n1( t * .6, 3. ) * .5 ) * tm
	var D := Basis.from_euler( Vector3( deg_to_rad( apitch ), deg_to_rad( wrapf( ayaw - yaw, -180., 180. ) ), deg_to_rad( lean * 4. ) ), EULER_ORDER_YXZ ); var Q := gr + sr + ra + bq; var c := Vector3( 0, -.02, -.20 ) if not pist else Vector3( 0, -.05, -.10 ); var B := Body.rv( Q.x, Q.y, Q.z ); tg = Transform3D( D, E ) * Transform3D( Basis(), gp + sw + rp + bp + c ) * Transform3D( B, -( B * c ) )
	gun.node.transform = tg; var ej := gun.step( dt ); if ej and tell.is_valid(): tell.call( "case", {} )
	tr = move_toward( tr, 1. if since < .06 or trigger and not busy() else 0., dt * 14. ); gun.trig = tr; var on := move_toward( 0., 1., clampf( ( 1. if aim > .3 or since < 1.2 or trigger else 0. ), 0., 1. ) ); fing = move_toward( fing, on, dt * 6. )
	var g0 := grip( "hold" ); var g1 := grip( "fire" ); var rh := mix( g0, g1, fing ); body.flex[ 1 ] = rh[ 3 ]; if fing > .5: body.flex[ 1 ][ 1 ] += tr * 7.; body.flex[ 1 ][ 2 ] += tr * 5.
	body.arm( 1, rh[ 0 ], body.hand_basis( 1, rh[ 1 ], rh[ 2 ] ), Vector3( -.62, -1., -.12 ).lerp( Vector3( -.50, -1., .05 ), aim ) if not pist else Vector3( -.16 if seen else -.34, -1., -.10 ) )
	var lh: Array = spot( "fore", Vector3.ZERO )
	if busy() and act.has( "keys" ): lh = hand_track( act.t, act.keys )
	elif not use.is_empty(): lh = use_hand( dt, lh )
	body.flex[ 0 ] = lh[ 3 ]; var hbz := body.hand_basis( 0, lh[ 1 ], lh[ 2 ] ); body.arm( 0, lh[ 0 ], hbz, Vector3( .95, -1., -.05 ) if seen else Vector3( .70, -1., .05 ) ); lhand = Transform3D( body.G[ Body.L + Body.HAN ], body.P[ Body.L + Body.HAN ] )
	if busy() and act.get( "hold", false ): var gm: Dictionary = gun.grips.mag; var h0 := Transform3D( body.hand_basis( 0, gm.f, gm.p ), gm.w ); gun.magt = tg.affine_inverse() * lhand * h0.affine_inverse()
	elif not busy(): gun.magt = Transform3D()
	if busy() and act.t >= act.d: act = {}
var fing := 0.
static func Fighter_track( tm: float, k: Array ) -> Vector3: return Vector3.ZERO if k.is_empty() else track( tm, k )
func reach_for( p: Vector3, f: Vector3, palm: Vector3, pose := OPEN, hold := .25 ): use = { t = 0., p = p, f = f, n = palm, fl = PackedFloat32Array( pose ), hold = hold }   # the left hand goes to a place in the world ( a handle, a bell ) and back
func use_hand( dt: float, lh: Array ) -> Array:
	use.t += dt; var iv := body.node.transform.affine_inverse(); var to := [ iv * use.p, iv.basis * use.f, iv.basis * use.n, use.fl ]; var u: float = use.t / .30; if use.t > .30 + use.hold: u = 1. - ( use.t - .30 - use.hold ) / .36
	if u < 0.: use = {}; return lh
	return mix( lh, to, ease_( u ), Vector3( .02, .02, 0 ) )
func free_hands( dt: float, brth: float ):  # nothing in them: they swing with the steps, or hang
	var ph := gait.ph * TAU; var m := gait.mv
	for e in 2:
		var x := 1. if e == 0 else -1.; var s := cos( ph - .15 + ( 0. if e == 0 else PI ) ) * ( -1. if gait.back else 1. ); var run := clampf( ( gait.speed - 1.9 ) / 1.6, 0., 1. ); var fx := lerpf( 3., lerpf( 1. + 16. * s, -14. + 33. * s, run ), m ); var el := lerpf( 14., lerpf( 20. + 9. * s, 92. + 12. * s, run ), m ); var ab := lerpf( 9., 12., run ) + brth * .4; var C := body.G[ Body.CHE ]; var f := deg_to_rad( fx ); var o := deg_to_rad( ab ); var i := deg_to_rad( lerpf( 13., 26., run ) ) * x; var d := Vector3( x * sin( o ), -cos( o ) * cos( f ), cos( o ) * sin( f ) ); var fr := Vector3( 0, sin( f ), cos( f ) ); fr = ( fr - d * fr.dot( d ) ).normalized(); var pl := fr * cos( i ) + d.cross( fr ) * sin( i ); var wv := d * cos( deg_to_rad( el ) ) + pl * sin( deg_to_rad( el ) ); var ob := Body.L if e == 0 else Body.R; var sh := body.P[ Body.CHE ] + C * ( body.J[ ob + 1 ] - body.J[ Body.CHE ] ); var l0 := body.J[ ob + 2 ].distance_to( body.J[ ob + 1 ] ); var l1 := body.J[ ob + 3 ].distance_to( body.J[ ob + 2 ] ); var w := sh + C * ( d * l0 + wv * l1 ); var pp := C * Vector3( -x, 0, .1 ); body.flex[ e ] = PackedFloat32Array( OPEN if run < .5 else PINCH ); body.arm( e, w, body.hand_basis( e, C * wv, pp ), C * ( d - wv * d.dot( wv ) ) )
