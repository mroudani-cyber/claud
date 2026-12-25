extends Node3D
# mounted.gd : the place behind the heavy weapon of a gun truck: the ring turns, the barrel rises, the man who holds it stands where the ring takes him
const Fleet := preload( "res://src/fleet.gd" ); const HEAVY := { v0 = 880., bullet = .030, drag = .0008, auto = true, mass = 38. }
var car: Node3D; var ring: Node3D; var gun: Node3D; var w: Node3D; var yaw := 0.; var pitch_ := 0.; var turn_ := 0.; var turnv := 0.; var cool := 0.; var kick := 0.; var hot := 0.; var shots_ := 0
func setup( c: Node3D ): car = c; w = c.w; ring = c.P.ring; gun = c.P.gun; ring.get_parent().add_child( self ); position = Vector3( 0, 1.17, -2.36 )
func aimyaw() -> float: return car.yaw + turn_
func muzzle() -> Transform3D: var T := gun.global_transform; return Transform3D( T.basis.orthonormalized(), T * Vector3( 0, 0, 1.36 ) )
func turn_to( at: Vector3, err: Vector2, dt: float ) -> bool:  # -> does it point there
	yaw = car.yaw; var d := at - gun.global_position; var wy := wrapf( rad_to_deg( atan2( d.x, d.z ) ) - car.yaw + err.x, -180., 180. ); var wp := clampf( rad_to_deg( atan2( d.y, Vector2( d.x, d.z ).length() ) ) + err.y, -12., 40. ); wy = clampf( wy, -75., 75. )
	var e := wrapf( wy - turn_, -180., 180. ); turnv = lerpf( turnv, clampf( e * 5., -75., 75. ), 1. - exp( -dt * 7. ) ); turn_ += turnv * dt; pitch_ = move_toward( pitch_, -wp, dt * 40. )
	cool -= dt; kick = maxf( 0., kick - dt * .35 ); hot = maxf( 0., hot - dt * .15 ); ring.rotation.y = deg_to_rad( turn_ ); gun.rotation.x = deg_to_rad( pitch_ ); gun.position.z = gun_z() - kick
	var r := deg_to_rad( turn_ ); position = ring.position + Vector3( 0, 1.17 - 1.72, 0 ) + Vector3( -sin( r ), 0, -cos( r ) ) * .80; rotation.y = 0.; return absf( e ) < 2.5
func gun_z() -> float: return 0.
func fire( ex: Array ) -> bool:
	if cool > 0.: return false
	cool = 60. / 520.; kick = .022; hot = minf( 1., hot + .05 ); shots_ += 1; var T := muzzle(); var not_: Array = ex.duplicate(); not_.append( car.solid.get_rid() ); w.shots.fire( T.origin, ( T.basis.z + Vector3( randf() - .5, randf() - .5, randf() - .5 ) * .009 ).normalized(), HEAVY, not_ ); w.fx.flash( T, T.origin, "rifle", hot ); w.ears.at( "heavy", T.origin, 8., 1., 16. ); car.spv += Vector3( 0, 0, .05 ) * signf( sin( deg_to_rad( turn_ ) ) ); return true
var u := 0.
func seat() -> Dictionary:  # for the man who stands here ( fighter.gd: riding ), in this place's own space
	var I := global_transform.affine_inverse() * gun.global_transform; var B := I.basis.orthonormalized(); var F := Basis( Vector3.UP, deg_to_rad( turn_ ) )
	return { seat = Vector3( 0, .80, 0 ) + F * Vector3( 0, 0, .02 ), grips = [ I * Vector3( .085, .0, -.47 ), I * Vector3( -.085, .0, -.47 ) ], turn = B, pegs = [ F * Vector3( .16, -.01, .10 ), F * Vector3( -.16, -.01, -.02 ) ], foot = 0., gas = 0., brake = 0., lean = 0., u = 0., a = 0., face = F }
