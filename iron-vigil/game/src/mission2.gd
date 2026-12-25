extends "res://src/mission1.gd"
# mission2.gd : "The Long Street". Forty minutes after the light over the river: four thousand people, one street, one bridge. The machine comes on a truck; Halberd on the square; a gun truck; then soldiers who believe he did it, and their tanks
const Crowd := preload( "res://src/crowd.gd" ); const Blast := preload( "res://src/blast.gd" ); const Drive := preload( "res://src/drive.gd" ); const Bike := preload( "res://src/bike.gd" ); const Mounted := preload( "res://src/mounted.gd" ); const Fighter := preload( "res://src/fighter.gd" )
const FROM := Vector3( 60.2, .03, 6.3 ); const FACE := -118.
var crowd: Node3D; var blasts: Node3D; var bike: Node3D; var lorry: Node3D; var raider: Node3D; var post_: Node3D; var tanks := []; var ones := []; var friends := []; var ida; var oskar; var few := false; var mob: AudioStreamPlayer3D; var feet: AudioStreamPlayer3D; var flow_n := 0; var flowt := 0.; var acts := []; var shellt := 9.; var cries := 3.; var bikecp := Vector3.INF; var bikeyaw := 0.; var gunfoe = null; var count := 0; var held_n := 150
func stage():
	few = OS.has_environment( "PHONE" ) or OS.has_feature( "mobile" ); blasts = Blast.new(); w.add_child( blasts ); blasts.few = few; blasts.setup( w ); w.on_civ = hitciv
	crowd = Crowd.new(); w.add_child( crowd ); held_n = 40 if few else 150; crowd.setup( w, [ "x_anna", "x_henrik" ] if few else [ "x_anna", "x_henrik", "x_kofi", "x_yuki" ], 0 if few else 5 )
	# what burns already: behind the houses, on the square, two cars
	blasts.fire( Vector3( -64, 13, 30 ), 6., 5., 95., 1e9, Vector2( -34, 9 ), 1.5, null, .07 ); blasts.fire( Vector3( 41, 15, -34 ), 5., 0., 80., 1e9, Vector2( -30, 8 ), 1.3, null, .08 ); blasts.fire( Vector3( -44, .4, 23.6 ), 1.5, 2.6, 34., 1e9, Vector2( -11, 3 ), 1.2 ); blasts.fire( Vector3( -16, .9, -13 ), 1.2, 2.1, 26., 1e9, Vector2( -8, 2 ), 1. )
	mob = around( "mob", -5. ); feet = around( "feet", -8. ); crowd.spread( held_n, Rect2( -34, -7, 142, 14 ) ); crowd.warm( [ "out", "street", "bridge" ] ); crowd.past = func( _q ): count += 1
	lorry = Drive.new(); w.add_child( lorry ); lorry.setup( w, "hauler", Vector3( -32, .0, 76 ), 180. ); lorry.engine( "truck_go", "truck_idle", -1., 9. ); lorry.P.ramp.position.z += 2.62; crowd.shy.append( [ lorry, 4.8, 1.3 ] )
	bike = Bike.new(); w.add_child( bike ); bike.setup( w, lorry.position, 90. ); bike.engine(); bike.carried = true; bike.solid.collision_layer = 0; me.uses.append( { n = bike, off = Vector3( 0, .95, -.1 ), r = 1.7, say = "Get on", do = func(): bikecp = Vector3.INF; me.sit( bike ), on = false } )
	for q in [ [ "x_mara", .33 ], [ "x_jonas", .62 ] ]: var o := Crowd.One.new(); w.add_child( o ); o.setup( w, q[ 0 ], Vector3( -32, 1.2, 76 ), 90., q[ 1 ], [ "stay", "walk", "run", "guide", "push", "hold" ] ); ones.append( o )
	ida = ones[ 0 ]; oskar = ones[ 1 ]
	for q in [ [ Vector3( 224.5, .05, 5.6 ), -84., 0. ], [ Vector3( 226.5, .05, -1.9 ), -97., 1. ], [ Vector3( 229., .05, 2.2 ), -90., 0. ] ].slice( 0, 1 if few else 3 ): friend( q[ 0 ], q[ 1 ], q[ 2 ] )
func around( n: String, db: float ) -> AudioStreamPlayer3D:
	var s: AudioStream = w.ears.pick( n ); var a := AudioStreamPlayer3D.new(); if s == null: return a
	a.stream = Drive.round_( s ); a.bus = "World"; a.unit_size = 11.; a.volume_db = db; a.max_db = 1.; w.add_child( a ); a.play( randf() * 4. ); return a
func level_( _p: Vector3, y: float ) -> float: return y
func friend( at: Vector3, yaw: float, crouch: float ):
	var had := w.get_child_count(); var f := Fighter.new(); f.setup( "guard", w, [ "rifle" ], false ); for k in range( had, w.get_child_count() ): w.pl.soul( w.get_child( k ) )
	f.body.nv = 0.; f.body.mi.extra_cull_margin = 1.2; f.light( w.pl.room_light( "bridge" ) ); f.pos = at; f.yaw = yaw; f.ayaw = yaw; f.ground = level_.bind( at.y ); f.crouch = crouch; f.t = randf() * 9.; f.body.dist_ = 99.; friends.append( { f = f, yaw = yaw, t = randf() * 3., look = 0., n = 0 } )
# ---- every step of the clock
func _physics_process( dt: float ):
	if crowd == null: return
	crowd.step( dt ); blasts.step( dt ); lorry.step( dt ); if raider: raider.step( dt )
	for q in tanks: q.d.step( dt ); aim_gun( q, dt )
	for a in acts: a.t += dt; a.f.call( a.t )
	acts = acts.filter( func( a ): return a.t < a.s )
	if bike.carried: carry_( dt )
	elif not bike.rider: bike.step( dt, 0., 0., true )
	for o in ones: o.step( dt )
	for q in friends:
		var f = q.f; var d: float = f.pos.distance_to( me.position ); f.body.dist_ = d; f.body.near_( d, me.zoom_() ); q.n += 1; if d > 60. and q.n % 24 or d > 25. and q.n % 4: continue
		q.t -= dt * ( 24. if d > 60. else 4. if d > 25. else 1. ); if q.t < 0.: q.t = randf_range( 1.5, 4. ); q.look = randf_range( -26., 26. )
		f.aiming = false; f.low = .55; f.ayaw = lerpf( f.ayaw, float( q.yaw ) + float( q.look ), 1. - exp( -dt * 3. ) ); f.apitch = 2.; f.pitch = 2.; f.vel = Vector3.ZERO; f.update( minf( dt * ( 24. if d > 60. else 4. if d > 25. else 1. ), .05 ) )
	# the sound of many people, from where most of them are
	var c := Vector3.ZERO; var n := 0.; var p := me.position
	for q in crowd.all: if not q.gone: var k: float = 1. / ( 4. + p.distance_to( q.p ) ); c += q.p * k; n += k
	if n > 0. and mob.stream != null: c /= n; mob.position = c + Vector3( 0, 1.5, 0 ); feet.position = c; var many := clampf( n * 1.6, .02, 1. ); mob.volume_db = -3. + linear_to_db( many ); feet.volume_db = -6. + linear_to_db( many )
	cries -= dt
	if cries < 0. and n > .3 and not over: cries = randf_range( 5., 11. ); cry()
	flowt -= dt
	if flow_n > 0 and flowt < 0.: flowt = .9 if few else .20; if crowd.alive() < held_n: var y := randf_range( -5., 5. ); var q: Dictionary = again_( Vector3( -31. + randf() * 3., 0, 24. + y ) if randf() < .4 else Vector3( -52., 0, 14. + y ) ); if not q.is_empty(): flow_n -= 1
func _process( dt: float ): super( dt ); if crowd: crowd.draw()
func again_( p: Vector3 ) -> Dictionary:  # somebody new out of a side street, nobody sees him appear
	if me.position.distance_to( p ) < 26. and not me.cam.is_position_behind( p ) or crowd.way( p ) == Vector3.ZERO: return {}
	for q in crowd.all: if q.gone: q.gone = false; q.p = p; q.v = Vector3.ZERO; q.wait = 0.; q.dye = randf(); return q
	return crowd.add( p )
func cry():
	var best = null; var bd := 26.
	for q in crowd.all: if not q.gone: var d: float = q.p.distance_to( me.position ); if d < bd and d > 1.5 and randf() < .5: bd = d; best = q
	if best == null: return
	if randf() < .25 and beat in [ 1, 2 ]: w.ears.at( "scream", best.p + Vector3( 0, 1.6, 0 ), -4., 1., 6. ); return
	var a := AudioStreamPlayer3D.new(); var k := "crowd_%d" % ( randi() % 6 ); a.stream = voice_( k ); a.bus = "Room"; a.unit_size = 5.; w.add_child( a ); a.global_position = best.p + Vector3( 0, 1.6, 0 ); a.play(); a.finished.connect( a.queue_free )
func voice_( k: String ) -> AudioStream: return AudioStreamWAV.load_from_file( "res://snd/vo/%s.wav" % k ) if OS.has_feature( "editor" ) else load( "res://snd/vo/%s.wav" % k )
func act_( s: float, f: Callable ): acts.append( { t = 0., s = s, f = f } )
# ---- the truck, its ramp, the two who bring the machine
var cx := 3.0; var cv := 0.; var walked := 0.
func deck( z: float ) -> float:  # how high the way is, z metres behind the middle of the truck
	return 1.18 if z < 4.61 else maxf( 1.16 - ( z - 4.61 ) * .432, 0. )
func behind( z: float, x := 0., y := 0. ) -> Vector3: var B := Basis( Vector3.UP, deg_to_rad( lorry.yaw ) ); return lorry.position + B * Vector3( x, 0, -z ) + Vector3( 0, y, 0 )
func gy_( p: Vector3 ) -> float:
	var l: Vector3 = Basis( Vector3.UP, -deg_to_rad( lorry.yaw ) ) * ( p - lorry.position ); if absf( l.x ) < .55 and -l.z < 7.25 or absf( l.x ) < 1.2 and -l.z < 4.55: return lorry.position.y + maxf( deck( -l.z ), crowd.ground( p ) - lorry.position.y )
	return crowd.ground( p )
func carry_( _dt: float ):  # the machine in the box, on the ramp, on the way to where it stands
	var a := behind( cx - .88 ); var b := behind( cx + .88 ); var ya := lorry.position.y + deck( cx - .88 ); var yb := lorry.position.y + deck( cx + .88 ); if cx - .88 > 7.3: ya = crowd.ground( a )
	if cx + .88 > 7.3: yb = crowd.ground( b )
	bike.gyf = yb; bike.gyr = ya; bike.yaw = lorry.yaw + 180.; bike.position = ( a + b ) * .5; bike.position.y = ( ya + yb ) * .5; bike.pitch = atan2( ya - yb, 1.75 ); bike.runf = walked / .336; bike.runr = walked / .348; bike.foot = 0.; bike.pose( _dt )
func roll( to: float, speed: float ):  # metres behind the truck, slow at both ends
	var from := cx; var s := absf( to - from ) / speed * 1.25; var t0 := T; var w0 := walked
	while T - t0 < s: var k := smoothstep( 0., 1., ( T - t0 ) / s ) * .5 + .5 * ( T - t0 ) / s; cx = lerpf( from, to, k ); walked = w0 + cx - from; await tick
	cx = to; walked = w0 + to - from
func gates( open_: bool, s := 2.4 ):
	var P: Dictionary = lorry.P; w.ears.at( "gate", behind( 4.6, 0., 2. ), 1., 1., 8. ); act_( s + .05, func( t: float ): var k := Fighter.ease_( clampf( t / s, 0., 1. ) ); k = k if open_ else 1. - k; P.doorL.rotation.y = -deg_to_rad( 250. * k ); P.doorR.rotation.y = deg_to_rad( 250. * k ) )
func ramp( out_: bool ):
	var P: Dictionary = lorry.P; var z0: float = -4.61; w.ears.at( "ramp", behind( 5., 0., 1. ), -6. if out_ else -10., 1.3, 7. ); act_( 2.65, func( t: float ): var s := t if out_ else 2.6 - t; P.ramp.position.z = z0 + 2.62 * ( 1. - Fighter.ease_( clampf( s / 1.7, 0., 1. ) ) ); var k := clampf( ( s - 1.7 ) / .85, 0., 1. ); P.ramp.rotation.x = -.408 * k * k )
	if out_: await wait( 2.55 ); plank( true )
	else: plank( false )
	if out_: w.ears.at( "ramp", behind( 7.2 ), 1., 1., 9. ); blasts.dust( behind( 7.2 ), 1.6 )
var planks: AnimatableBody3D
func plank( on: bool ):  # one can walk up it
	if planks == null:
		planks = AnimatableBody3D.new(); planks.sync_to_physics = false; planks.collision_mask = 0; planks.set_meta( "kind", "metal" ); var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3( .97, .09, 2.75 ); c.shape = b; c.position.z = -1.375; planks.add_child( c ); lorry.P.ramp.add_child( planks )
	planks.collision_layer = 3 if on else 0
func deliver():
	lorry.go( PackedVector3Array( [ Vector3( -32, 0, 56 ), Vector3( -31, 0, 30 ), Vector3( -28, 0, 15 ), Vector3( -16, 0, 3. ), Vector3( -2, 0, 0 ), Vector3( 30, 0, 0 ), Vector3( 66., 0, .2 ) ] ), 10.5, func(): w.ears.at( "brakes", lorry.position, -1., 1., 9. ) ); await until( func(): return lorry.path.is_empty() and absf( lorry.u ) < .05 ); await wait( .7 )
	ida.gy = gy_; oskar.gy = gy_; ida.position = behind( 3.9, -.72, 1.18 ); oskar.position = behind( 4.1, .72, 1.18 ); ida.yaw = deg_to_rad( lorry.yaw + 180. ); oskar.yaw = ida.yaw; gates( true ); await wait( 2.0 ); await ramp( true ); ida.go( [ behind( 4.3, -.15 ), behind( 7.5, -.1 ), behind( 7.7, -1.15 ) ] ); await wait( 1.5 ); oskar.go( [ behind( 4.4, .15 ), behind( 7.5, .1 ), behind( 7.6, 1.15 ) ] ); await wait( 4.2 )
	for o in ones: o.face = atan2( ( behind( 5.2 ) - o.position ).x, ( behind( 5.2 ) - o.position ).z ); o.play( "guide" )
	var t0 := T; await until( func(): return me.position.distance_to( behind( 8. ) ) < 13. or T - t0 > 14. ); var o_: Vector3 = oskar.position + Vector3( 0, 1.6, 0 ); say( "o01", o_ ); await roll( 6.6, .62 ); var i_: Vector3 = ida.position + Vector3( 0, 1.5, 0 ); say( "i01", i_ ); await roll( 8.75, .55 )
	# from the foot of the ramp they push it by hand: she at the bar, he behind
	var hz := cx; var B0 := Basis( Vector3.UP, deg_to_rad( lorry.yaw + 180. ) ); for o in ones: o.path = PackedVector3Array()
	var side := func(): for q in [ [ ida, Vector3( .62, 0, -.04 ) ], [ oskar, Vector3( -.62, 0, -1.10 ) ] ]: var p: Vector3 = behind( cx ) + B0 * ( q[ 1 ] as Vector3 ); q[ 0 ].position = Vector3( p.x, gy_( p ), p.z )
	for q in [ [ ida, Vector3( .62, 0, -.04 ) ], [ oskar, Vector3( -.62, 0, -1.10 ) ] ]: q[ 0 ].go( [ behind( cx ) + B0 * ( q[ 1 ] as Vector3 ) ] )
	await until( func(): return ida.path.is_empty() and oskar.path.is_empty() ); for o in ones: o.face = deg_to_rad( lorry.yaw + 180. ); o.play( "hold" )
	await wait( .8 ); for o in ones: o.play( "push" ); o.pace = .78; o.put()
	var t1 := T; var from := cx; while T - t1 < 3.4: cx = from + ( T - t1 ) * .92; walked += .0; bike.runf = ( cx - from ) / .336; side.call(); await tick
	walked += cx - from; for o in ones: o.play( "hold" )
	await wait( .5 ); bike.carried = false; bike.stand = 0.; bike.solid.collision_layer = 3; bike.u = 0.; me.uses[ 0 ].on = true; bikecp = bike.position; bikeyaw = bike.yaw; await wait( .9 ); aim_( "Take the machine", bike.position + Vector3( 0, 1., 0 ) ); marked = true
	ida.go( [ bike.position + B0 * Vector3( 1.5, 0, .3 ) ], false, func(): ida.play( "stay" ) ); oskar.go( [ bike.position + B0 * Vector3( -1.35, 0, -.9 ) ], false, func(): oskar.play( "stay" ) )
var marked := false
func pack():  # they go back in, the doors shut, the truck goes back over the bridge
	ida.go( [ behind( 7.6, -.1 ), behind( 3.6, -.6 ) ], true, func(): ida.play( "stay" ) ); await wait( 1.2 ); oskar.go( [ behind( 7.6, .1 ), behind( 3.4, .6 ) ], true, func(): oskar.play( "stay" ) ); await until( func(): return ida.path.is_empty() and oskar.path.is_empty() ); await ramp( false ); await wait( 2.7 ); gates( false ); await wait( 2.6 )
	for o in ones: o.queue_free()
	ones.clear(); lorry.go( PackedVector3Array( [ Vector3( 110, 0, 0 ), Vector3( 180, 0, 0 ), Vector3( 212, 0, -4.4 ), Vector3( 231, 0, -4.6 ) ] ), 8. )
# ---- men, trucks, tanks
func died():
	if dying or over: return
	dying = true; me.want.fire = false; var s := create_tween(); s.tween_property( veil, "color:a", 1., 1.1 ); await wait( 1.9 ); me.drop()
	for f in wave: if not f.dead: away( f )
	sweep( 0, true ); eased( true ); me.mercy = 3.; gunfoe = null; me.position = cp; me.yy = cp.y; me.yv = 0.; me.v = Vector3.ZERO; me.velocity = Vector3.ZERO; me.ty = cpyaw; me.ay = cpyaw; me.cy = cpyaw; me.tp = 0.; me.ap = 0.; me.cp = 0.; me.health = 1.; me.hurtt = 9.; blasts.rings = 0.
	if beat > 0 and not bike.carried: bike.position = bikecp if bikecp != Vector3.INF else cp + Vector3( 2.2, 0, 0 ); bike.u = 0.; bike.yaw = bikeyaw
	for g in me.me.guns.values(): g.rounds = maxi( g.rounds, int( g.K.mag ) ); g.spare = maxi( g.spare, int( g.K.mag ) * 5 )
	place(); await wait( .4 ); s = create_tween(); s.tween_property( veil, "color:a", 0., 1. ); dying = false
func hitciv():
	if dying or over: return
	goal.text = "They are the ones you came for"; goalt = 0.; died()
func place():
	super()
	for f in wave: f.far_see = 62.; if halb: f.prey = prey_
	if with_gun and raider: mount_()
var halb := false; var with_gun := false
func prey_( f ) -> Vector3:
	var best := Vector3( 6, 2.4, 0 ); var bd := 1e9
	for q in crowd.all: if not q.gone: var d: float = f.position.distance_squared_to( q.p ); if d < bd and d > 30.: bd = d; best = q.p + Vector3( .8 * sin( T * .7 + f.id ), 1.9 + .7 * sin( T + f.id ), .8 )
	return best
func mount_():
	var f = w.foe( raider.position, raider.yaw ); wave.append( f ); f.stand_ = post_; f.me.ride = post_; f.collision_layer = 0; f.collision_mask = 0; f.far_see = 80.; f.state = "fight"; f.sure = 1.; f.last = me.position; f.lastt = 0.; f.life = 1.3; gunfoe = f
func enter():  # the gun truck
	raider = Drive.new(); w.add_child( raider ); raider.setup( w, "guntruck", Vector3( -32, .0, 76 ), 180. ); raider.engine( "gun_go", "gun_idle", 0., 8. ); crowd.shy.append( [ raider, 2.9, 1.2 ] ); post_ = Mounted.new(); post_.setup( raider ); with_gun = true; mount_(); raider.go( PackedVector3Array( [ Vector3( -32, 0, 56 ), Vector3( -31, 0, 30 ), Vector3( -29.5, 0, 21 ), Vector3( -25.5, 0, 14.5 ), Vector3( -19.5, 0, 11. ), Vector3( -16.5, 0, 10.5 ) ] ), 11., func(): w.ears.at( "brakes", raider.position, -4., 1.3 ) )
func tank( at: Vector3, yaw: float ) -> Dictionary:
	var d := Drive.new(); w.add_child( d ); d.setup( w, "tank", at, yaw, [ "body", "turret" ] ); d.engine( "tank_go", "tank_idle", 3., 14. ); crowd.shy.append( [ d, 4., 1.9 ] ); var q := { d = d, aim = Vector3.INF, ty = 0., tv = 0., gp = 0., kick = 0., ready = false }; tanks.append( q ); return q
func aim_gun( q: Dictionary, dt: float ):
	var d = q.d; var g: Node3D = d.P.gun; var t: Node3D = d.P.turret; q.kick = move_toward( q.kick, 0., dt * .42 ); g.position.z = 1.30 - float( q.kick ); q.ready = false; if q.aim == Vector3.INF: return
	var k: Vector3 = q.aim - t.global_position; var e := wrapf( rad_to_deg( atan2( k.x, k.z ) ) - d.yaw - float( q.ty ), -180., 180. ); q.tv = move_toward( float( q.tv ), clampf( e * 2.2, -34., 34. ), dt * 40. ); q.ty += float( q.tv ) * dt; t.rotation.y = deg_to_rad( q.ty ); var p := clampf( -rad_to_deg( atan2( k.y - .4, Vector2( k.x, k.z ).length() ) ), -14., 6. ); q.gp = move_toward( float( q.gp ), p, dt * 9. ); g.rotation.x = deg_to_rad( q.gp ); q.ready = absf( e ) < .8 and absf( float( q.gp ) - p ) < .5
func shoot_( q: Dictionary, size := 1.3 ):
	var g: Node3D = q.d.P.gun; var T_ := Transform3D( g.global_basis.orthonormalized(), g.global_transform * Vector3( 0, 0, 5.2 ) ); q.kick = .34; q.d.spv += Vector3( 0, .55, 0 ); blasts.muzzle( T_ ); me.shake( clampf( 40. / T_.origin.distance_to( me.position ), 0., 3. ) ); var to: Vector3 = q.aim; var d := ( to - T_.origin ).normalized()
	var r := PhysicsRayQueryParameters3D.create( T_.origin, T_.origin + d * 400., 2, [ q.d.solid.get_rid() ] ); var h: Dictionary = w.get_world_3d().direct_space_state.intersect_ray( r ); var at: Vector3 = h.position if not h.is_empty() else to; var n: Vector3 = h.normal if not h.is_empty() else Vector3.UP
	blasts.shell( T_.origin, at, 900., func(): blasts.boom( at, n, size, "stone" ); if randf() < .5: blasts.fire( at + n * .3, .7 * size, 1.4 * size, 18., 40., Vector2( -6, 2 ), .9 ) )
func shelling( spots: Array ):  # one after the other, never without a warning: the gun looks there first
	for s in spots:
		if over: return
		var q: Dictionary = tanks[ 0 ]; q.aim = s; var t0 := T; await until( func(): return q.ready or T - t0 > 7. ); await wait( .5 ); if dying: await until( func(): return not dying )
		shoot_( q ); await wait( 5.2 )
# ---- the story
func onride() -> bool: return me.ride != null
var from := 0   # where the story is taken up again
func skip():  # the earlier stretches are behind him: the truck is gone, the machine stands by him
	beat = from; marked = true; if from < 3: flow_n = 900
	for o in ones: o.queue_free()
	ones.clear(); lorry.position = Vector3( 231, 0, -4.6 ); bike.carried = false; bike.stand = 0.; bike.solid.collision_layer = 3; bike.u = 0.; me.uses[ 0 ].on = true; for g in me.me.guns.values(): g.spare = int( g.K.mag ) * 6
	var q: Array = { 1: [ Vector3( 44, 0, 1.6 ), -90. ], 2: [ Vector3( -4., 0, -8. ), -60. ], 3: [ Vector3( 8., 0, -1. ), 90. ] }[ from ]; save( q[ 0 ], q[ 1 ] ); me.position = cp; me.yy = 0.; for x in [ "ty", "ay", "cy" ]: me.set( x, cpyaw )
	bike.position = Vector3( cp.x + 1.4, 0, cp.z - 2.2 ); bike.yaw = cpyaw; await wait( .5 ); create_tween().tween_property( veil, "color:a", 0., 1.2 )
func run():
	if from == 0:
		beat = 0; me.position = FROM; me.yy = FROM.y; for x in [ "ty", "ay", "cy" ]: me.set( x, FACE )
		await wait( .6 ); title( "THE LONG STREET", "Varenholm, Salt Street     3 November 2030, 08:21", 4.2 ); await wait( 1.2 ); var s := create_tween(); s.tween_property( veil, "color:a", 0., 3.2 ); save( FROM, FACE ); flow_n = 1200; await wait( 3.0 )
		for g in me.me.guns.values(): g.spare = int( g.K.mag ) * 6
		await lines_( [ "q20", "k20", "q21", "k21", "q22", "k22" ], .3 ); deliver(); await say( "q23" ); aim_( "The green truck", lorry.position ); while not marked: if lorry != null: target = lorry.position + Vector3( 0, 3.9, 0 ); await tick
		var talked := false; var words := func(): var o: Vector3 = oskar.position + Vector3( 0, 1.6, 0 ); var i: Vector3 = ida.position + Vector3( 0, 1.5, 0 ); await lines_( [ [ "o02", o ], "k23", [ "i02", i ], [ "o03", o ], "k24", [ "i03", i ] ], .3 )
		await until( func(): return me.position.distance_to( bike.position ) < 5. or onride() ); if not onride(): await words.call()
	else: await skip()
	if from < 2:
		aim_( "Get on", bike.position + Vector3( 0, 1., 0 ) ); await until( onride );
		beat = 1; bikecp = Vector3.INF; aim_( "Ride to the square", Vector3( -4, 1.2, 0 ) ); lines_( [ "q24", "k25" ] ); halb = true
		men( [ [ Vector3( -14.5, .02, -5.6 ), 70. ], [ Vector3( -19., .02, 3.4 ), 95. ], [ Vector3( -8.5, .02, -12.4 ), 40. ], [ Vector3( -31.6, .02, -3.4 ), 85. ], [ Vector3( -9.4, .02, 13.6 ), 140. ], [ Vector3( -26., .02, 12. ), 100. ] ] ); await until( func(): return me.position.x < 30. ); save( Vector3( 24.9, .0, -4.1 ), -90. ); bikecp = Vector3( 23.4, 0, .6 ); bikeyaw = -90.
		if from == 0: pack()
		await until( down ); halb = false; await wait( .9 ); await say( "k26" );
	if from < 3:
		beat = 2; spec = []; save( Vector3( -4., .0, -8. ), -60. ); bikecp = Vector3( -1.5, 0, -3. ); aim_( "Gun truck from the north side", Vector3( -30, 2, 28 ) ); enter(); await lines_( [ "q25", "k27" ], .2 )
		await until( func(): return raider.path.is_empty() or gunfoe != null and gunfoe.dead ); var out_ := [ [ Vector3( -23.6, .02, 14.2 ), 130. ], [ Vector3( -20.4, .02, 14.8 ), 120. ] ]; for q in out_: var f = w.foe( q[ 0 ], q[ 1 ] ); wave.append( f ); f.far_see = 62.; f.known( me.position )
		spec = out_; target = Vector3.INF; await until( down ); with_gun = false; raider.off = true; blasts.fire( Vector3( 0, 1.1, 1.6 ), .8, 1.5, 22., 1e9, Vector2( -7, 2 ), 1.1, raider ); await wait( 1.2 ); await say( "q26" )
	beat = 3; spec = []; save( Vector3( 8., .0, -1. ), 90. ); bikecp = Vector3( 10., 0, 1. ); aim_( "Back down the street. Hold it for four minutes", Vector3( 79, 1.2, 0 ) ); lines_( [ "r20", "k28" ] ); await until( func(): return me.position.x > 70. ); save( Vector3( 82., .0, -1.6 ), -90. ); bikecp = Vector3( 86., 0, 1.4 ); bikeyaw = 90.; flow_n = 0; target = Vector3.INF; goal.text = "Hold the street"; goalt = 0.
	var a := tank( Vector3( -32, 0, 73 ), 180. ); a.d.go( PackedVector3Array( [ Vector3( -32, 0, 56 ), Vector3( -31, 0, 26 ), Vector3( -26, 0, 9 ), Vector3( -11, 0, 1.5 ), Vector3( 3, 0, 0 ) ] ), 6. ); var b := tank( Vector3( -32, 0, 84 ), 180. ); act_( 7., func( t: float ): if t > 6.9 and b.d.path.is_empty(): b.d.go( PackedVector3Array( [ Vector3( -32, 0, 56 ), Vector3( -31, 0, 28 ), Vector3( -28, 0, 14 ), Vector3( -19, 0, 4.2 ) ] ), 6. ) )
	men( [ [ Vector3( 33., .02, -5.6 ), 90. ], [ Vector3( 30., .02, 5.7 ), 90. ], [ Vector3( 26., .02, -5.9 ), 90. ], [ Vector3( 22., .02, 6. ), 90. ] ] ); push_(); await lines_( [ "q27", "k29" ], .2 ); var t0 := T; await until( func(): return down() or T - t0 > 70. * pace )
	shelling( [ Vector3( 58, 9.5, 7.7 ), Vector3( 47, 7.5, -7.7 ), Vector3( 71, 11, -7.7 ) ] ); await say( "r21" ); men( spec.filter( func( _q ): return false ) + [ [ Vector3( 24., .02, -5.6 ), 90. ], [ Vector3( 21., .02, 5.7 ), 90. ], [ Vector3( 18., .02, -5.9 ), 90. ], [ Vector3( 15., .02, 6. ), 90. ], [ Vector3( 12., .02, -5.4 ), 90. ] ] ); push_(); t0 = T; await until( func(): return T - t0 > 12. * pace and down() or T - t0 > 90. * pace )
	await say( "r22" ); beat = 4; for f in wave: if not f.dead: f.goto( Vector3( 40, 0, 5.6 ) )
	save( Vector3( 88., .0, -1. ), 90. ); aim_( "Get over the bridge", Vector3( 222, 1.4, 0 ) ); say( "k30" ); a.d.go( PackedVector3Array( [ Vector3( 60, 0, 0 ), Vector3( 122, 0, 0 ), Vector3( 150, 0, 0 ) ] ), 6.5 ); b.d.go( PackedVector3Array( [ Vector3( -4, 0, 1 ), Vector3( 60, 0, 0 ), Vector3( 104, 0, 0 ) ] ), 5.5 ); chase()
	await until( func(): return me.position.x > 214. ); beat = 5; me.god = true; save( Vector3( 224., .0, -.6 ), -90. ); target = Vector3.INF; goal.text = ""; me.health = 1.; await wait( 1.2 ); await say( "r23", friends[ 0 ].f.pos + Vector3( 0, 1.7, 0 ) ); aim_( "Look back", Vector3( 180, 2, 0 ) ); var t1 := T; await until( func(): return me.cam.global_position.direction_to( Vector3( 180, 2, 0 ) ).dot( -me.cam.global_basis.z ) > .8 or T - t1 > 8. )
	target = Vector3.INF; goal.text = ""; await empty_bridge(); await say( "k31" ); await blow(); await wait( 5. ); me.god = true
	await lines_( [ "q28", "k32", "q29", "k33", "q30" ], .7 ); over = true; me.want.move = Vector2.ZERO; var s := create_tween(); s.tween_property( veil, "color:a", 1., 2.6 ); await wait( 3. ); await title( "IRON VIGIL", "Next: House Rules", 5. ); if ended.is_valid(): ended.call()
func push_(): for f in wave: f.known( me.position ); f.goto( Vector3( f.position.x + 20., 0, f.position.z ), true )
func chase():  # shells fall behind him, never on him
	while beat == 4 and not over:
		await wait( 3.6 ); if beat != 4 or dying: continue
		var q: Dictionary = tanks[ 0 ]; var x := me.position.x - randf_range( 15., 24. ); q.aim = Vector3( x, .1, randf_range( -3.5, 3.5 ) ) if randf() < .5 or x > 118. else Vector3( x, randf_range( 5., 10. ), 7.7 * signf( randf() - .5 ) ); var t0 := T; await until( func(): return q.ready or T - t0 > 4. ); if x - q.d.position.x > 14. and beat == 4 and not dying: shoot_( q, 1.1 )
func empty_bridge():  # nobody is on it when it goes
	flow_n = 0; var on := func( q ) -> bool: return not q.gone and q.p.x > 140. and q.p.x < 204.
	for q in crowd.all: if q.p.x <= 140.: q.gone = true
	var t2 := T; await until( func(): return T - t2 > 26. or not crowd.all.any( on ) )
	for q in crowd.all: if q.p.x < 204.: q.gone = true
func blow():
	for q in tanks: q.d.stop(); q.aim = Vector3( 210, 1, 0 )
	for i in 7: blasts.boom( Vector3( 168. + i * 4.4, -.4, ( -6.5 if i % 2 else 6.5 ) ), Vector3( 0, 1, 0 ), 1.8, "stone", false ); await wait( .11 )
	RenderingServer.global_shader_parameter_set( "gap", Vector4( 166., 197., 1., 0. ) ); open_gap(); for i in 5: blasts.fire( Vector3( 168. + i * 6.6, -9., randf_range( -5., 5. ) ), 5.5, 0., 34., 9. + i * 1.5, Vector2( -12, 5 ), 1.8, null, .06 )
	var box := StaticBody3D.new(); box.collision_layer = 1; box.collision_mask = 0; var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3( .6, 3., 17. ); c.shape = b; box.add_child( c ); w.add_child( box ); box.position = Vector3( 199.4, 1.4, 0 ); blasts.fire( Vector3( 164.6, .2, -4. ), .9, 1.6, 22., 1e9, Vector2( -8, 3 ), 1. )
func open_gap():  # what fell: slabs of the road that turn over on their way down, and the torn ends of the deck
	var m: Material = w.pl.stuff( "granite" if w.pl.mats.has( "granite" ) else "setts", "PV", "bridge" ); var rough := FastNoiseLite.new(); rough.frequency = .9
	for i in 16:
		var z := Vector3( randf_range( 2.6, 5.6 ), .75, randf_range( 2.4, 4.6 ) ); var mi := MeshInstance3D.new(); mi.mesh = slab( z, rough, i ); mi.material_override = m; w.add_child( mi ); var p := Vector3( 168.5 + ( i % 8 ) * 3.8, -.45, -3.9 if i < 8 else 3.9 ); var spin := Vector3( randf() - .5, ( randf() - .5 ) * .4, randf() - .5 ) * 1.3; var v0 := Vector3( randf() - .5, randf_range( .5, 3. ), randf() - .5 ); var late_ := randf() * .25; mi.position = p
		act_( 3.4, func( t: float ): var s := maxf( 0., t - late_ ); mi.position = p + v0 * s + Vector3( 0, -4.9 * s * s, 0 ); mi.basis = Basis.from_euler( spin * s ); if t > 3.3: mi.visible = false )
	for e in 2: var mi := MeshInstance3D.new(); mi.mesh = slab( Vector3( 1.7, 1.25, 16.2 ), rough, 40 + e ); mi.material_override = m; w.add_child( mi ); mi.position = Vector3( 165.6 if e == 0 else 197.2, -.80, 0 )
static func slab( z: Vector3, n: FastNoiseLite, seed_: int ) -> ArrayMesh:  # a broken piece: a box whose faces are not flat
	var b := BoxMesh.new(); b.size = z; b.subdivide_width = int( z.x * 5. ); b.subdivide_height = int( z.y * 5. ); b.subdivide_depth = int( z.z * 5. ); var a := b.get_mesh_arrays(); return b_( a[ Mesh.ARRAY_VERTEX ], a[ Mesh.ARRAY_INDEX ], z, n, seed_ )
static func b_( V: PackedVector3Array, I: PackedInt32Array, z: Vector3, n: FastNoiseLite, seed_: int ) -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin( Mesh.PRIMITIVE_TRIANGLES ); st.set_smooth_group( -1 )
	for i in I:
		var p := V[ i ]; var o := Vector3( n.get_noise_3d( p.x * 1.5 + seed_ * 9., p.y * 1.5, p.z * 1.5 ), n.get_noise_3d( p.y + 50. + seed_, p.z, p.x ) * .25, n.get_noise_3d( p.z * 1.5, p.x * 1.5 + 90., p.y * 1.5 + seed_ ) ) * 1.1; if p.y > z.y * .49: o.y = 0.
		st.set_color( Color( .68, .68, .70, .9 ) ); st.set_uv( Vector2( p.x + p.y, p.z + p.y ) * .5 ); st.add_vertex( p + o )
	st.generate_normals(); st.generate_tangents(); return st.commit()
