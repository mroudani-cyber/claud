class_name Boat extends Node3D
# The skiff between the island and the city. He rows with his back to the bow, she sits in the stern and looks past him. It rides the water that is really there.
const LONG := 4.7; const LOCK := Vector3( .77, .47, -.42 ); const HOME := Vector3( 220.1, 0, -420. ); const PIER := Vector3( 217.5, 0, -388.2 ); const SEAT := .335
var n: Nature; var kn: Player; var wife: Wife; var on := false; var mate := false; var yaw := PI; var v := 0.; var w := 0.; var beat := 0.; var pull := 0.; var way := Vector2.ZERO; var fast := false; var oars: Array[ MeshInstance3D ] = []; var ang := [ 0., 0. ]; var dip := [ 0., 0. ]; var body: AnimatableBody3D; var heave := 0.; var hv := 0.; var tilt := Vector2.ZERO; var tv := Vector2.ZERO; var hop := {}; var moor := Vector4( HOME.x, HOME.z, PI, 0 ); var wait := 0.; var had := ""; var had_shield := true; var stir_t := 0.; var low := { }; var told := false; var wet := [ false, false ]; var motor_ := false; var hv_side := 0.
func build( nature: Nature, p: Player, m: Wife ) -> void:
	n = nature; kn = p; wife = m; var g := Scatter.glb( "res://models/boat.glb" )
	for k: String in [ "hull", "oar", "oar" ]:
		var me: ArrayMesh = g[ k ]; var i := MeshInstance3D.new(); i.mesh = me; for s in me.get_surface_count(): i.set_surface_override_material( s, Mats.scan( me.surface_get_material( s ).resource_name, Vector2( 0, 1e5 ), true ) )
		add_child( i ); if k == "oar": oars.append( i )
	body = AnimatableBody3D.new(); body.sync_to_physics = false; body.collision_layer = 1; body.collision_mask = 0; body.set_meta( "mat", "Wood" ); var c := CollisionShape3D.new(); c.shape = ( g.hull as ArrayMesh ).create_trimesh_shape(); body.add_child( c ); add_child( body ); berth( moor )
func clear( a: Vector3, b: Vector3 ) -> bool: var q := PhysicsRayQueryParameters3D.create( a, b, 1 ); q.exclude = [ body.get_rid() ]; return get_world_3d().direct_space_state.intersect_ray( q ).is_empty()
func berth( q: Vector4 ) -> void: moor = q; global_position = Vector3( q.x, level( q.x, q.y ), q.y ); yaw = q.z; heave = global_position.y; v = 0.; w = 0.
func level( x: float, z: float ) -> float: return Land.calm( x, z )
func here( a: Actor ) -> bool: return a == kn.k and on or a == wife and mate
# ---- where they sit, how they get in and out
func seat( a: Actor ) -> Transform3D:
	var b := Basis.from_euler( Vector3( tilt.x, yaw, tilt.y ) ); var him := a == kn.k; var q: String = "k" if him else "w"; var pel := a.to_local( a.sk.global_transform * a.rig.g( "pelvis" ).origin ); if a.state == "sit": low[ q ] = ( low.get( q, pel ) as Vector3 ).lerp( pel, .12 )
	var o: Vector3 = low.get( q, Vector3( 0, .5, 0 ) ); var at := Vector3( 0, SEAT + .10, -.10 ) if him else Vector3( 0, SEAT + .09, -1.72 ); var turn := Basis( Vector3.UP, PI if him else 0. ); return Transform3D( b * turn, global_position + b * ( at - turn * Vector3( 0, o.y, o.z ) ) )
func ride( a: Actor, dt: float ) -> bool:  # puts one of them where he belongs; true while in the air between boat and land
	var x := seat( a )
	if hop.has( a ):
		var h: Dictionary = hop[ a ]; h.t = minf( 1., h.t + dt / .62 ); var k := smoothstep( 0., 1., h.t ); var to: Vector3 = x.origin if h.in_ else h.to; a.global_position = ( h.from as Vector3 ).lerp( to, k ) + Vector3( 0, sin( k * PI ) * .42, 0 ); a.rotation = Vector3( 0, lerp_angle( h.yaw, x.basis.get_euler().y if h.in_ else h.yaw, k ), 0 )
		if h.t >= 1.: hop.erase( a ); if h.in_: a.rotation = x.basis.get_euler(); n.core.water_hit( global_position.x, global_position.z, .9, .5, .9 ); hv -= .5; Sound.play( "thump", global_position, -4., 1.1 )
		return true
	a.global_transform = x; return false
func board() -> void:
	if on: return
	var k := kn.k; k.hat_finish(); had = k.in_hand; had_shield = k.shield_on; k.in_hand = ""; k.shield_on = false; kn.swim = false; kn.swinging = false; k.swimming = false; kn.crouch_on = false; on = true; wait = 0.; hop[ k ] = { t = 0., from = k.global_position, in_ = true, yaw = k.yaw }; kn.cy = yaw; kn.cp = -.12; body.collision_layer = 0; kn.did.emit( "boat" )
	if not told: told = true; hello()
func hello() -> void: kn.hud.toast( "The skiff", "Forward and back to row, left and right to turn, sprint to pull hard" )
func line_() -> String: return [ "Mind the oars.", "Row, then. I'll watch the shore.", "It's further than it looks." ].pick_random()
func drop() -> void:  # out of it at once: the story moves on
	if not on: return
	on = false; mate = false; kn.k.in_hand = had; kn.k.shield_on = had_shield; body.collision_layer = 1; hop.clear()
func join() -> void: mate = true; hop[ wife ] = { t = 0., from = wife.global_position, in_ = true, yaw = wife.yaw }; wife.say( line_(), "" )
func shore( taken := Vector3.INF ) -> Vector3:  # the nearest place one can step out on
	var sp := get_world_3d().direct_space_state; var wl := global_position.y; var best := Vector3.INF; var bd := 9.
	for r: float in ( [ 1.5, 2.1, 2.8, 3.6, 4.4 ] if not motor_ else [ 1.8, 2.4, 3.1, 3.9, 4.7, 5.5 ] ):
		for i in 16:
			var a := i / 16. * TAU; var p := global_position + Vector3( sin( a ), 0, cos( a ) ) * r; var q := PhysicsRayQueryParameters3D.create( p + Vector3( 0, 4.6, 0 ), p + Vector3( 0, -.6, 0 ), 1 ); var h := sp.intersect_ray( q ); var y: float = h.position.y if h else Land.height( p.x, p.z )
			if y < wl + .12 or y > wl + 3.1 or h and h.normal.y < .7 or taken != Vector3.INF and Vector2( p.x - taken.x, p.z - taken.z ).length() < .9: continue
			p.y = y; q = PhysicsRayQueryParameters3D.create( p + Vector3( 0, .3, 0 ), p + Vector3( 0, 1.9, 0 ), 1 ); if sp.intersect_ray( q ): continue
			var d := r + ( y - wl ) * .4; if d < bd: bd = d; best = p
		if best != Vector3.INF: return best
	return best
func beside( to: Vector3 ) -> Vector3:  # solid, level and dry, next to where he lands
	var sp := get_world_3d().direct_space_state
	for r: float in [ .95, 1.3, 1.8, 2.5 ]:
		for i in 12:
			var ang_ := i / 12. * TAU; var p := to + Vector3( sin( ang_ ), 0, cos( ang_ ) ) * r; var h := sp.intersect_ray( PhysicsRayQueryParameters3D.create( p + Vector3( 0, 1.4, 0 ), p + Vector3( 0, -.8, 0 ), 1 ) ); var y: float = maxf( h.position.y if h else -99., Land.height( p.x, p.z ) )
			if absf( y - to.y ) > .6 or y < level( p.x, p.z ) + .12: continue
			var lip := false
			for e_: Vector3 in [ Vector3( .45, 0, 0 ), Vector3( -.45, 0, 0 ), Vector3( 0, 0, .45 ), Vector3( 0, 0, -.45 ) ]:
				var h2 := sp.intersect_ray( PhysicsRayQueryParameters3D.create( p + e_ + Vector3( 0, 1.4, 0 ), p + e_ + Vector3( 0, -.8, 0 ), 1 ) ); if maxf( h2.position.y if h2 else -99., Land.height( p.x + e_.x, p.z + e_.z ) ) < y - .4: lip = true
			if lip: continue  # not on the edge of the quay
			p.y = y; if sp.intersect_ray( PhysicsRayQueryParameters3D.create( to + Vector3( 0, .9, 0 ), p + Vector3( 0, .9, 0 ), 1 ) ).is_empty(): return p
	return to
func leave() -> void:
	var to := shore(); if to == Vector3.INF: return
	var k := kn.k; on = false; k.in_hand = had; k.shield_on = had_shield; k.yaw = atan2( to.x - k.global_position.x, to.z - k.global_position.z ); k.rotation = Vector3( 0, k.yaw, 0 ); hop[ k ] = { t = 0., from = k.global_position, to = to, in_ = false, yaw = k.yaw }; kn.safe = to; kn.hv = Vector3.ZERO; kn.vy = 0.
	if not mate: moor = Vector4( global_position.x, global_position.z, yaw, 0 ); body.collision_layer = 1; return
	mate = false
	var t3 := beside( to ); if t3 == to: t3 = shore( to )
	wife.yaw = k.yaw; wife.rotation = Vector3( 0, k.yaw, 0 ); hop[ wife ] = { t = -.5, from = wife.global_position, to = t3 if t3 != Vector3.INF else to, in_ = false, yaw = k.yaw }; moor = Vector4( global_position.x, global_position.z, yaw, 0 ); body.collision_layer = 1
# ---- the boat itself
func drive( mv: Vector2, hard_: bool ) -> void: way = mv; fast = hard_ and mv.y > .3
func step( dt: float ) -> void:
	if not on: way = Vector2.ZERO; fast = false
	elif not mate and not wife.stay and not hop.has( kn.k ): wait += dt; way = Vector2.ZERO  # not without her
	var p := global_position; var f := Vector3( sin( yaw ), 0, cos( yaw ) ); var s := Vector3( f.z, 0, -f.x ); var go := maxf( absf( way.y ), absf( way.x ) * .7 ); var busy_ := go > .1
	if busy_ or beat > 0. and beat < .46: beat = fposmod( beat + dt / ( 1.35 if fast else 1.75 ) * ( 1. if busy_ else .6 ), 1. )
	elif beat > 0.: beat = fposmod( move_toward( beat, 0. if beat < .5 else 1., dt * .8 ), 1. )
	pull = sin( clampf( beat / .46, 0., 1. ) * PI ) if beat < .46 else 0.; var push := pull * ( 8. if fast else 3.4 ) * way.y; v += ( push - v * absf( v ) * .055 - v * .10 ) * dt; w += ( -way.x * pull * 1.5 * ( 1. if way.y > -.3 else -1. ) - w * 1.15 ) * dt; v += Land.wind_v.dot( Vector2( f.x, f.z ) ) * .006 * dt; yaw = wrapf( yaw + w * dt, -PI, PI )
	# banks, piles and walls
	var ahead := p + f * signf( v ) * ( LONG * .5 + absf( v ) * dt + .1 ); var sh := maxf( Land.height( ahead.x, ahead.z ), Land.height( p.x + f.x * signf( v ) * 1.3, p.z + f.z * signf( v ) * 1.3 ) )
	if absf( v ) > .02 and ( sh > p.y - .16 or not clear( p + Vector3( 0, .30, 0 ), ahead + Vector3( 0, .30, 0 ) ) ):
		if absf( v ) > .8: Sound.play( "thump", ahead, -2., .7 ); n.shake = maxf( n.shake, minf( .5, absf( v ) * .10 ) )
		v = -v * .18
	for q: float in [ -1., 1. ]: if not clear( p + Vector3( 0, .3, 0 ), p + Vector3( 0, .3, 0 ) + s * q * 1.02 ) and on: p -= s * q * dt * .8
	p += f * v * dt; p.x = clampf( p.x, -1400., 1400. ); p.z = clampf( p.z, -3300., 900. )
	# it floats on the water under its bow, stern and sides
	var a := level( p.x + f.x * 1.5, p.z + f.z * 1.5 ); var b := level( p.x - f.x * 1.5, p.z - f.z * 1.5 ); var c := level( p.x + s.x * .5, p.z + s.z * .5 ); var d := level( p.x - s.x * .5, p.z - s.z * .5 ); var up := ( a + b + c + d ) * .25; hv += ( ( up - heave ) * 46. - hv * 8. ) * dt; heave += hv * dt; if absf( heave - up ) > 1.2: heave = up; hv = 0.
	var want := Vector2( -atan2( a - b, 3. ) - pull * signf( way.y ) * .012 - clampf( v, 0., 6. ) * .006, atan2( c - d, 1. ) * .6 + w * .05 ); tv += ( ( want - tilt ) * 34. - tv * 6. ) * dt; tilt += tv * dt; tilt = tilt.clamp( Vector2( -.5, -.5 ), Vector2( .5, .5 ) )
	global_transform = Transform3D( Basis.from_euler( Vector3( tilt.x, yaw, tilt.y ) ), Vector3( p.x, heave, p.z ) )
	_oars( dt ); stir_t -= dt; if stir_t < 0. and absf( v ) > .4: stir_t = .11; var q := p + f * signf( v ) * LONG * .42; n.core.water_hit( q.x, q.z, .55, clampf( absf( v ) * .10, .05, .5 ), .25 ); q = p - f * signf( v ) * LONG * .5; n.core.water_hit( q.x, q.z, .45, -clampf( absf( v ) * .06, .03, .3 ), .15 )
	if not on and p.distance_to( kn.k.global_position ) > 240. and kn.k.global_position.distance_to( HOME ) < 60.: berth( Vector4( HOME.x, HOME.z, PI, 0 ) )
	if on and not mate and not wife.stay and not hop.has( kn.k ):  # she comes too
		var dw := wife.global_position.distance_to( global_position ); if dw > 14.: wife.global_position = kn.safe; wife.seen = kn.safe
		if dw < 3.4 or wait > 5.: join()
func _oars( dt: float ) -> void:  # 0 to .46 the blade is in the water and goes aft, then it is lifted and swings forward again
	for i in 2:
		var sd := 1. if i == 0 else -1.; var turn_ := clampf( way.x * sd, -1., 1. ); var amp := clampf( go_() * ( 1. - .5 * maxf( 0., -turn_ ) ), 0., 1. ) if on else 0.; var bw := beat; var rev := -1. if way.y < -.3 or absf( way.y ) < .2 and turn_ < 0. else 1.
		var sw := ( cos( bw / .46 * PI ) if bw < .46 else -cos( ( bw - .46 ) / .54 * PI ) ) * rev; var inw := smoothstep( 0., .07, bw ) * smoothstep( .47, .40, bw ); var rest_ := not on or go_() < .05 and beat == 0.
		ang[ i ] = lerpf( ang[ i ], .14 if rest_ else .40 + sw * .34 * amp, 1. - exp( -( 16. if not rest_ else 4. ) * dt ) ); dip[ i ] = lerpf( dip[ i ], .06 if rest_ else lerpf( .0, .25, inw ), 1. - exp( -18. * dt ) )
		# the grip goes toward the stern as the blade goes toward the bow
		var g := Vector3( -sd * cos( ang[ i ] ), dip[ i ] + .10, -sin( ang[ i ] ) ).normalized(); if not on: g = Vector3( -sd * .16, .12, -1. ).normalized()
		var z := g.cross( Vector3.UP ).normalized(); var y := z.cross( g ).normalized(); oars[ i ].transform = Transform3D( Basis( g, y, z ), Vector3( LOCK.x * sd, LOCK.y, LOCK.z ) )
		var tip := global_transform * ( Vector3( LOCK.x * sd, LOCK.y, LOCK.z ) - g * 1.85 ); var inside := tip.y < level( tip.x, tip.z ) + .03 and not rest_
		if inside and not wet[ i ]: n.core.water_hit( tip.x, tip.z, .30, .9, .7 ); n.splash( Vector3( tip.x, level( tip.x, tip.z ), tip.z ), 2.2, 1.5 + absf( v ) * .2 ); Sound.play( "plop", tip, -9., randf_range( .75, .95 ) )
		elif inside and Engine.get_process_frames() % 4 == i: n.core.water_hit( tip.x, tip.z, .28, .35, .4 )
		wet[ i ] = inside
func go_() -> float: return maxf( absf( way.y ), absf( way.x ) )
func legs( a: Actor, him: bool ) -> void:  # feet on the boards
	var inv := a.sk.global_transform.affine_inverse() * global_transform; for q: String in [ "l", "r" ]:
		var sd := 1. if q == "l" else -1.; var at: Vector3 = inv * ( Vector3( -.17 * sd, .20, -.97 ) if him else Vector3( .075 * sd, .175, -1.27 ) ); var F := Basis( Vector3( 1, 0, 0 ), -.55 if him else 0. ); a.rig._two( "thigh_" + q, "calf_" + q, "foot_" + q, at, Vector3( .12 * sd, 1., .35 ), a.rig.knee[ q ], a.rig.len_[ "k" + q ], F * ( a.rig.toe[ q ] as Basis ).inverse(), 1., 1., true )
func hands( a: Actor ) -> void:  # both fists on the grips, arms out at the catch, elbows back at the finish
	var inv := a.sk.global_transform.affine_inverse() * global_transform
	for i in 2:
		var sd := 1. if i == 0 else -1.; var q := "r" if i == 0 else "l"; var o := oars[ i ].transform; var at: Vector3 = inv * ( o * Vector3( .655, 0, 0 ) ); var bar := ( inv.basis * o.basis.x ).normalized(); var fing := bar.cross( Vector3.UP ).normalized(); fing = fing if fing.z > 0. else -fing
		a.rig.hold( q, at, ( fing + Vector3( 0, -.15, 0 ) ).normalized(), ( Vector3.UP + Vector3( 0, 0, -.25 ) ).normalized(), Vector3( -.7 if q == "r" else .7, -.55, -.75 ), 1., .74, .024 ); a.rig.curl_w[ q ] = 1.; a.rig.curl[ q ] = [ 1.25, 1.3, 1.35, 1.35, .9 ]
# ---- across without the rowing: a quarter of an hour goes by
static func quay() -> Vector3:  # where the skiff lies on the other side
	var z := -1060.; while z > -1300. and Land.height( 74., z ) < -.9: z -= .5
	return Vector3( 74., 0, z + 1.6 )
func far_side() -> bool: return global_position.z < -760.
