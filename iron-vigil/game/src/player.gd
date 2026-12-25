extends CharacterBody3D
# player.gd : the commander himself: weight, stairs, doors, looking like a camera on a chest that a steady man carries, but smoother
const Fighter := preload( "res://src/fighter.gd" ); const Solid := preload( "res://src/solid.gd" )
const Scope := preload( "res://src/scope.gd" ); var scope := Scope.new(); var me := Fighter.new(); var pl: Node3D; var fx: Node3D; var shots: Node3D; var ears: Node3D; var doors: Node3D; var loose: Node3D; var cam: Camera3D
var want := { move = Vector2.ZERO, look = Vector2.ZERO, aim = false, fire = false, sprint = false, crouch = false, lean = 0. }; var act := []   # orders for one time: reload, use, kick, swap
var ty := 0.; var tp := 0.; var ay := 0.; var ap := 0.; var cy := 0.; var cp := 0.; var cyv := 0.; var cpv := 0.; var v := Vector3.ZERO; var low := 0.; var crouch := 0.; var lean := 0.; var fresh := false; var cap := CapsuleShape3D.new(); var cs := CollisionShape3D.new(); var yy := 0.; var yv := 0.; var fall := 0.; var bodyyaw := 0.; var exposure := 1.; var expo := -1.; var fov := 58.; var fovk := 1.; var hint := ""; var near_ := {}; var health := 1.; var stamina := 1.; var floor_ := "wood"; var wait := []; var shotn := 0; var hurtt := 9.; var tilt := Vector3.ZERO; var tiltv := Vector3.ZERO; var threadt := 0.; var backt := 0.; var clash := 0.; var backd := Vector3.ZERO; var got := []; var hitdir := Vector3.ZERO; var god := false; var died: Callable
static var outfit := "vigil"   # what he wears: the Knight's armour, or the kit of the city's guard
func setup( world: Node3D, place: Node3D, at: Vector3, yaw: float, weapons := [ "rifle", "pistol" ] ):
	pl = place; collision_layer = 4; collision_mask = 1 | 8 | 64; cap.radius = .27; cap.height = 1.80; cs.shape = cap; cs.position.y = .90; add_child( cs ); floor_snap_length = .30; floor_max_angle = deg_to_rad( 50. ); position = at; ty = yaw; ay = yaw; cy = yaw; bodyyaw = yaw; yy = at.y; set_meta( "kind", "flesh" )
	var had := world.get_child_count(); me.setup( outfit, world, weapons, true ); for k in range( had, world.get_child_count() ): pl.soul( world.get_child( k ) )
	me.light( pl.room_light() ); me.ground = ground_at; me.tell = told; cam = Camera3D.new(); cam.near = .025; cam.far = 2400.; cam.keep_aspect = Camera3D.KEEP_HEIGHT; world.add_child( cam ); cam.current = true
func zoom_() -> float: return 58. / maxf( 4., cam.fov ) * lerpf( 1., scope.power if "power" in scope else 3., me.aim )
func ray( a: Vector3, b: Vector3, mask := 1 ) -> Dictionary: var q := PhysicsRayQueryParameters3D.create( a, b, mask, [ get_rid() ] ); return get_world_3d().direct_space_state.intersect_ray( q )
func ground_at( p: Vector3 ) -> float: var h := ray( Vector3( p.x, position.y + .55, p.z ), Vector3( p.x, position.y - .45, p.z ) ); return h.position.y if not h.is_empty() else position.y
func told( w: String, d: Dictionary ):
	match w:
		"foot":
			var h := ray( position + Vector3( 0, .3, 0 ), position - Vector3( 0, .3, 0 ), 2 ); if not h.is_empty(): floor_ = h.collider.get_meta( "kind", "wood" )
			var n: String = { stone = "step_stone", tile = "step_stone", metal = "step_metal", cloth = "step_rug", soil = "step_wet" }.get( floor_, "step_wood" ); var hard: float = d.get( "hard", .5 ); ears.own( n, lerpf( -19., -7., clampf( hard, 0., 1. ) ) - 7. * crouch ); if me.spr > .4: ears.own( "armour", -23. )
		"case": var g := me.gun; var T: Transform3D = me.body.node.global_transform * me.tg; var s := g.name == "pistol"; fx.case_( T * ( g.pts.get( "port", Vector3( -.02, .02, 0 ) ) ), velocity + T.basis * Vector3( -randf_range( 1.8, 2.9 ), randf_range( 1.0, 2.0 ), randf_range( -.9, .3 ) ), T.basis * Basis( Vector3( 1, 0, 0 ), PI / 2 ), s )
		"drop": wait.append( [ .42, "magdrop" ] )
		"cloth", "magout", "magnew", "magin", "seat", "release", "catch", "draw": ears.own( w if w != "magnew" else "cloth", { cloth = -16., magnew = -18., draw = -10. }.get( w, -7. ) )
func shake( a: float ): tiltv += Vector3( randf_range( -1., 1. ), randf_range( -1., 1. ), randf_range( -1., 1. ) ) * a * 60.
# ---- the machine
var ride: Node3D; var uses := []; var mount := 1.; var from_ := Transform3D(); var quiet_ := 9.; var maydown := true   # uses: { n = Node3D, off, r, say, do, on } what else a hand or a word can be laid on
func sit( b: Node3D ):
	if ride != null or b.carried: return
	ride = b; b.rider = true; me.ride = b; mount = 0.; from_ = cam.global_transform; collision_mask = 0; v = Vector3.ZERO; ty = cy; tp = clampf( tp, -30., 25. ); ears.own( "cloth", -9. ); ears.own( "armour", -12. ); b.solid.collision_layer = 2; me.reset = true; crouch = 0.; low = 0.; lean = 0.
func rise():
	if ride == null or absf( ride.u ) > 1.6 or not maydown: return
	var b := ride; var B := Basis( Vector3.UP, deg_to_rad( b.yaw ) ); var best := b.position + Vector3( 0, .05, 0 )
	for d in [ Vector3( .78, 0, -.35 ), Vector3( -.78, 0, -.35 ), Vector3( .78, 0, -1.3 ), Vector3( -.78, 0, -1.3 ), Vector3( 0, 0, -1.7 ), Vector3( 0, 0, 1.9 ) ]:
		var p: Vector3 = b.position + B * d; var h := ray( p + Vector3( 0, 1.2, 0 ), p - Vector3( 0, .6, 0 ) ); if h.is_empty(): continue
		var s := PhysicsShapeQueryParameters3D.new(); var c := CapsuleShape3D.new(); c.radius = .27; c.height = 1.75; s.shape = c; s.transform = Transform3D( Basis(), h.position + Vector3( 0, .92, 0 ) ); s.collision_mask = 1 | 64; s.exclude = [ get_rid() ]; if get_world_3d().direct_space_state.intersect_shape( s, 1 ).is_empty(): best = h.position + Vector3( 0, .02, 0 ); break
	position = best; yy = best.y; yv = 0.; from_ = cam.global_transform; mount = 0.; me.body.carry += best - b.position; me.body.rush = Vector3.ZERO; ride = null; me.ride = null; b.rider = false; b.u = 0.; b.solid.collision_layer = 3; collision_mask = 1 | 8 | 64; velocity = Vector3.ZERO; v = Vector3.ZERO; cap.height = 1.8; cs.position = Vector3( 0, .9, 0 ); me.gun.node.visible = true; me.reset = true; ears.own( "cloth", -9. )
func drop():  # out of the saddle without a word ( he is set down somewhere else )
	if ride == null: return
	var b := ride; ride = null; me.ride = null; b.rider = false; b.u = 0.; b.solid.collision_layer = 3; collision_mask = 1 | 8 | 64; cap.height = 1.8; cs.position = Vector3( 0, .9, 0 ); me.gun.node.visible = true; me.reset = true; me.body.rush = Vector3.ZERO; mount = 1.
func on_bike( dt: float ):
	for x in act:
		if x == "use": rise()
	act.clear(); if ride == null: return
	var L: Vector2 = want.look; want.look = Vector2.ZERO; quiet_ = 0. if L.length() > .02 else quiet_ + dt; var held := health <= 0.; var dy: float = ride.step( dt, 0. if held else want.move.y, 0. if held else want.move.x, want.sprint ); var home_: float = ride.yaw - ride.steer * 14.; ty += L.x + dy; var off := wrapf( ty - home_, -180., 180. )
	if quiet_ > .8 and absf( ride.u ) > 1.: off *= exp( -dt * 1.8 ); tp = lerpf( tp, 9.5, 1. - exp( -dt * 1.2 ) )
	ty = home_ + clampf( off, -118., 118. ); tp = clampf( tp + L.y, -50., 48. ); ay = lerp_angle( deg_to_rad( ay ), deg_to_rad( ty ), 1. - exp( -dt * 22. ) ) * 180. / PI; ap = lerpf( ap, tp, 1. - exp( -dt * 22. ) ); cy = ay; cp = ap; cyv = 0.; cpv = 0.
	me.body.carry += ride.position - position; me.body.rush = ride.fwd() * ride.u; position = ride.position; yy = position.y; velocity = ride.fwd() * ride.u; v = velocity; cap.height = 1.35; cs.position = Vector3( 0, 1.05, 0 ) + ride.global_basis * Vector3( 0, 0, -.25 ); me.yaw = cy; me.pitch = cp; me.ayaw = ay; me.apitch = ap; me.vel = velocity; stamina = clampf( stamina + dt / 9., 0., 1. ); me.tired = move_toward( me.tired, 0., dt * .1 )
	if absf( ride.u ) > 3.: tiltv += Vector3( randf_range( -1., 1. ), randf_range( -.4, .4 ), randf_range( -.6, .6 ) ) * minf( absf( ride.u ), 14. ) * .32
	me.update( dt ); eye_( dt, fov + 9. * clampf( absf( ride.u ) / 20., 0., 1. ) )
func eye_( dt: float, f: float ):  # the last bit: shaking, sitting down, getting up
	var a := Fighter.spring( tilt, tiltv, Vector3.ZERO, 15., .55, dt ); tilt = a[ 0 ]; tiltv = a[ 1 ]; hurtt += dt; mercy = maxf( 0., mercy - dt ); if hurtt > 5.: health = move_toward( health, 1., dt * .22 )
	var E := me.eye * Transform3D( Basis( Vector3.UP, PI ), Vector3.ZERO ); E.basis = ( E.basis * Basis.from_euler( tilt * .0045 ) ).orthonormalized(); mount = minf( 1., mount + dt / .75 )
	if mount < 1.: var k := Fighter.ease_( mount ); E = Transform3D( Basis( from_.basis.get_rotation_quaternion().slerp( E.basis.get_rotation_quaternion(), k ) ), from_.origin.lerp( E.origin, k ) + Vector3( 0, .10 * sin( k * PI ), 0 ) )
	cam.global_transform = E; cam.fov = f; scope.step( me, dt ); look_for()
func use():
	if near_.is_empty(): return
	match near_.k:
		"own": near_.q.do.call()
		"door":
			var q: Dictionary = near_.q; var sd: float = doors.side( q, cam.global_position ); var away: Vector3 = q.n.get_parent_node_3d().global_basis * q.base.z; var gone_: float = ( position - q.n.global_position ).dot( away )
			if q.a < 45. and not ( q.lock and not q.broken ) and gone_ > 0. and gone_ < 1.12: backd = away; backt = clampf( ( 1.22 - gone_ ) / 2.4 + .12, .15, .6 )   # it comes towards him: a step back
			var H: Transform3D = doors.handle( q, sd ); var into: Vector3 = -H.basis.z * sd; me.reach_for( H.origin - into * .02 + Vector3( 0, .012, 0 ) - H.basis.x * -q.s * .01, into, Vector3( 0, -1, 0 ), Fighter.PINCH, .30 ); wait.append( [ .30, "do", func(): var r: String = doors.use( q, crouch > .5 ); ears.at( "handle" if r != "locked" else "bump", H.origin, -6. ); hint = r if r == "locked" else "" ] )
		"lamp": var r: String = near_.room; me.reach_for( near_.p, near_.d, Vector3( 0, -1, 0 ), Fighter.PINCH, .12 ); wait.append( [ .32, "do", func(): pl.lamp( r, 0. if pl.lampon.get( r, 1. ) > .5 else 1. ); ears.at( "click", near_.get( "p", position ), -6. ) ] )
func kick():
	var d := -cam.global_basis.z; var b := {}; var bd := 1.55
	for q in doors.all:
		var m: Vector3 = doors.mid( q ) - cam.global_position
		if absf( m.y ) > 1.5: continue
		m.y = 0; if m.length() < bd and m.normalized().dot( Vector3( d.x, 0, d.z ).normalized() ) > .6: bd = m.length(); b = q
	tiltv += Vector3( -90., 0, 30. ); if b.is_empty(): return
	wait.append( [ .16, "do", func(): if doors.kick( b, d ): shake( .8 ); fx.puff( 1, doors.mid( b ), d, .3, 1.4, 2.2, .3, Color( .6, .55, .5 ) ) ] )
func _physics_process( dt: float ):
	for w in wait: w[ 0 ] -= dt; if w[ 0 ] <= 0.: if w[ 1 ] is String and w[ 1 ] != "do": ears.at( w[ 1 ], position + Vector3( 0, .05, 0 ), -8. )
	for w in wait: if w[ 0 ] <= 0. and w[ 1 ] == "do": w[ 2 ].call()
	wait = wait.filter( func( w ): return w[ 0 ] > 0. )
	if ride != null: on_bike( dt ); return
	for a in act:
		match a:
			"reload": me.reload()
			"swap": me.swap( "pistol" if me.gun.name == "rifle" else "rifle" )
			"use": use()
			"kick": kick()
	act.clear()
	# ways of going: heavy to start, heavy to stop
	var on := is_on_floor(); var mv: Vector2 = want.move.limit_length( 1. ); var spr: bool = want.sprint and mv.y > .5 and crouch < .3 and not me.busy() and stamina > .02 and not want.aim; crouch = move_toward( crouch, 1. if want.crouch or crouch > .05 and not want.crouch and test_move( transform, Vector3( 0, .5, 0 ) ) else 0., dt * 3.4 )
	var sp := lerpf( 2.75, 1.35, crouch ); if want.aim: sp = minf( sp, 1.55 )
	if spr: sp = 5.1
	if mv.y < -.1: sp *= .72
	elif absf( mv.x ) > .3 and not spr: sp *= .86
	var B := Basis( Vector3.UP, deg_to_rad( cy ) ); var to := B * Vector3( -mv.x, 0, mv.y ) * sp; backt -= dt; if backt > 0.: to = backd * 2.4
	var ac := ( 10.5 if to.length() > v.length() else 13. ) if on else 1.5; v = v.lerp( to, 1. - exp( -dt * ac ) ); stamina = clampf( stamina + ( -dt / 14. if spr else dt / 9. ), 0., 1. ); me.tired = move_toward( me.tired, 1. - stamina, dt * .3 )
	velocity = Vector3( v.x, velocity.y - 9.8 * dt if not on else -.4, v.z ); fall = minf( fall, velocity.y ); var h := lerpf( 1.80, 1.22, crouch ); cap.height = h; cs.position.y = h * .5; var was := position; var was_v := v; var step_ := on and v.length() > .1
	if step_:  # stairs: up over an edge of a hand's breadth
		var d := Vector3( v.x, 0, v.z ) * dt * 1.6; if test_move( transform, d ) and not test_move( transform, Vector3( 0, .24, 0 ) ) and not test_move( transform.translated( Vector3( 0, .24, 0 ) ), d.normalized() * .12 ): var hh := ray( position + d.normalized() * ( .27 + .09 ) + Vector3( 0, .30, 0 ), position + d.normalized() * .36 - Vector3( 0, .05, 0 ) ); if not hh.is_empty() and hh.normal.y > .7 and hh.position.y > position.y + .02: position.y = hh.position.y + .005
	move_and_slide(); if is_on_floor() and not on and fall < -2.: me.hbv.y += fall * .32; me.rpv.y += fall * .08; ears.own( "bump", clampf( -14. - fall * 1.6, -14., -3. ) ); shake( -fall * .05 )
	if is_on_floor(): fall = 0.
	for i in get_slide_collision_count():
		var c := get_slide_collision( i ); var o := c.get_collider(); if o != null and o.has_meta( "door" ): for q in doors.all: if q.n == o.get_meta( "door" ): doors.push( q, position, minf( to.length(), 3.2 ) * absf( to.normalized().dot( doors.handle( q, 1. ).basis.z ) ) ); if spr and q.shut: kick()
	if loose: barge( dt, to, was_v )
	clash -= dt; if loose and Engine.get_physics_frames() % 3 == 0: loose.near_feet( position, v )
	var real := ( position - was ) / dt; var top_ := maxf( Vector2( was_v.x, was_v.z ).length(), to.length() ) + .05; var rh := Vector2( real.x, real.z ).limit_length( top_ ); real.x = rh.x; real.z = rh.y; v = v.lerp( Vector3( real.x, 0, real.z ), .3 )
	var a := Fighter.spring( Vector3( yy, 0, 0 ), Vector3( yv, 0, 0 ), Vector3( position.y, 0, 0 ), 22., .95, dt ); yy = a[ 0 ].x; yv = a[ 1 ].x
	# looking: the weapon goes where he wants, the eye comes after it, softly
	var L: Vector2 = want.look; want.look = Vector2.ZERO; ty += L.x; tp = clampf( tp + L.y, -78., 72. ); ay = lerpf( ay, ty, 1. - exp( -dt * 38. ) ); ap = lerpf( ap, tp, 1. - exp( -dt * 38. ) ); var w := lerpf( 15., 24., me.aim ); var s2 := Fighter.spring( Vector3( cy, cp, 0 ), Vector3( cyv, cpv, 0 ), Vector3( ay, ap, 0 ), w, 1., dt ); cy = s2[ 0 ].x; cp = s2[ 0 ].y; cyv = s2[ 1 ].x; cpv = s2[ 1 ].y; var df := clampf( ay - cy, -9., 9. ); cy = ay - df
	lean = move_toward( lean, want.lean, dt * 4.5 ); if absf( lean ) > .02: var e := cam.global_position; var hw := ray( position + Vector3( 0, h - .2, 0 ), position + Vector3( 0, h - .2, 0 ) + B * Vector3( -signf( lean ) * .50, 0, 0 ) ); if not hw.is_empty(): lean *= .6
	# nothing goes into a wall: the weapon is drawn in when there is no room before it
	var f := B * Vector3( 0, 0, 1 ); var o1 := Vector3( position.x, yy + h - .30, position.z ); var len_ := .98 if me.gun and me.gun.name == "rifle" else .72; var r1 := ray( o1, o1 + Basis( Vector3.UP, deg_to_rad( cy ) ) * Basis( Vector3( 1, 0, 0 ), deg_to_rad( cp ) ) * Vector3( -.08, 0, len_ ), 1 | 8 ); var gap: float = 1. if r1.is_empty() else r1.position.distance_to( o1 ) / len_; low = move_toward( low, clampf( ( .97 - gap ) * 2.6, 0., 1. ), dt * 5. )
	me.pos = Vector3( position.x, yy, position.z ); me.yaw = cy; me.pitch = cp; me.ayaw = ay; me.apitch = ap; me.vel = Vector3( v.x, 0, v.z ); me.aiming = want.aim; me.sprint = spr; me.crouch = crouch; me.lean = lean; me.low = low; me.trigger = want.fire
	if want.fire:
		if not fresh or me.gun.K.auto:
			var s := me.shoot()
			if not s.is_empty(): shot( s )
			elif not fresh and ( me.gun.held or me.gun.rounds <= 0 ) and not me.busy(): ears.own( "dry", -8. ); if me.gun.spare > 0: me.reload()
		fresh = true
	else: fresh = false
	ap += me.apitch - ap; ay += me.ayaw - ay; tp = clampf( tp + ( me.apitch - tp ) * ( 1. if want.fire else 0. ), -78., 72. ) if false else tp
	me.update( dt ); tick_gun( dt ); eye_( dt, lerpf( fov, fov * ( .80 if me.gun and me.gun.name == "rifle" else .84 ), smoothstep( 0., 1., me.aim ) ) + 3.5 * me.spr )
func shot( s: Dictionary ):
	shots.fire( cam.global_position.lerp( s.from, .0 ) + s.dir * .25 if me.aim > .8 and cam.global_position.distance_to( s.from ) > .2 and not ray( cam.global_position, s.from, 2 ).is_empty() else s.from, ( s.dir + Vector3( randf() - .5, randf() - .5, randf() - .5 ) * .0009 ).normalized(), me.gun.K, [ get_rid() ] ); fx.flash( s.T, s.from, me.gun.name, me.gun.hot ); shotn += 1; tp += .10 * me.gun.K.rise * ( 1. - .3 * crouch ) * -1.; ty += randf_range( -.10, .08 ) * me.gun.K.rise
	ears.own( me.gun.name, -3. ); ears.own( "rifle_room", -9. if me.gun.name == "rifle" else -15., 1. if me.gun.name == "rifle" else 1.15 ); threadt = .5
func tick_gun( dt: float ):
	threadt -= dt; if threadt < 0. and me.gun and me.gun.hot > .12: threadt = .22; var T: Transform3D = me.body.node.global_transform * me.tg; fx.thread( T * me.gun.pts.muzzle, me.gun.hot )
func flat_( x: Vector3 ) -> Vector3: return Vector3( x.x, 0, x.z ).normalized()
func look_for():  # what can be used here
	near_ = {}; var p := cam.global_position; var d := -cam.global_basis.z; var best := .30
	if ride != null: if absf( ride.u ) < 1.6 and maydown: near_ = { k = "down", say = "Get off" }
	if ride != null: return
	for q in uses:
		if not q.on or not is_instance_valid( q.n ): continue
		var h: Vector3 = q.n.global_transform * ( q.off as Vector3 ); var k := h - p; var fl := Vector2( k.x, k.z ).length(); if fl < float( q.r ) and flat_( k ).dot( flat_( d ) ) > .45: near_ = { k = "own", q = q, p = h, say = q.say }; return
	var here: String = pl.where( position )
	for q in doors.all:
		if here != q.m.room and here != q.m.room2 or absf( doors.mid( q ).y - p.y ) > 1.5: continue
		for sd in [ 1., -1. ]:
			var H: Vector3 = doors.handle( q, sd ).origin; if doors.side( q, p ) != sd: continue
			var k := H - p; var far_ := Vector2( k.x, k.z ).length(); var c := maxf( flat_( k ).dot( flat_( d ) ), flat_( doors.mid( q ) - p ).dot( flat_( d ) ) ) - far_ * .12; if far_ < 1.75 and c > best: best = c; near_ = { k = "door", q = q, p = H, say = ( "Open" if q.a < 45. else "Close" ) if not q.lock else "Locked" }
	for l in pl.get_meta( "switches", [] ): var k: Vector3 = l.p - p; if k.length() < 1.3 and k.normalized().dot( d ) > maxf( best, .92 ): best = k.normalized().dot( d ); near_ = { k = "lamp", room = l.room, p = l.p, d = -l.n, say = "Light" }
var soft := 1.; var mercy := 0.   # how hard blows land on him, and the breath after getting up again
func hurt( dmg: float, from: Vector3 ):
	if health <= 0. or god or mercy > 0.: return
	dmg *= soft
	hitdir = flat_( from - position ); health -= dmg; if health <= 0.: health = 0.; if died.is_valid(): died.call()
	hurtt = 0.; shake( 1.4 ); me.hbv += Vector3( randf() - .5, -.3, randf() - .5 ) * .5; ears.own( "armour", -5. )

var leant := {}
func barge( dt: float, to: Vector3, was_v: Vector3 ):  # he weighs 110 kg with all he wears: what he runs into takes its share of his momentum, what he leans on gets what his legs give
	var go := was_v if was_v.length() > .6 else to; go.y = 0.
	for k in leant.keys():
		leant[ k ] -= dt
		if leant[ k ] <= 0.: leant.erase( k )
	if go.length() < .15: return
	var d := go.normalized(); var s := PhysicsShapeQueryParameters3D.new(); var c := CapsuleShape3D.new(); c.radius = .30; c.height = 1.5; s.shape = c; s.transform = Transform3D( Basis(), position + Vector3( 0, .85, 0 ) + d * ( .10 + go.length() * dt * 2. ) ); s.collision_mask = 8; s.exclude = [ get_rid() ]
	for h in get_world_3d().direct_space_state.intersect_shape( s, 6 ):
		var o: Object = h.collider
		if not o.has_meta( "thing" ): continue
		var q: Dictionary = loose.all[ o.get_meta( "thing" ) ]
		if q.dead or q.t.way != "free": continue
		var b: RigidBody3D = o; var at := position + d * .32; at.y = clampf( lerpf( b.global_position.y, .75, .25 ), .1, 1.1 ); var its: float = b.linear_velocity.dot( d ) if q.awake else 0.; var rel: float = was_v.dot( d ) - its
		if rel > 1.1 and not leant.has( q.i ):
			leant[ q.i ] = .35; var J: float = 110. * q.t.kg / ( 110. + q.t.kg ) * rel * 1.15; loose.shove( o, d * J + Vector3( 0, J * .08, 0 ), at ); v -= d * J / 110.
			if rel > 2.2 and clash <= 0.: clash = .5; shake( .25 * rel * minf( 1., q.t.kg / 12. ) ); me.hbv -= d * .05 * rel; me.rpv.y -= .12 * rel; ears.own( "bump", clampf( -16. + rel * 2.4, -14., 0. ) ); ears.own( "armour", -9. )
		elif to.length() > .2 and its < minf( to.length(), 1.1 ): loose.shove( o, d * minf( 300., 60. + q.t.kg * 9. ) * dt, at )
