extends CharacterBody3D
# foe.gd : a soldier of the Halberd Group. The same body and the same weapons as the commander; a mind of his own. He sees with eyes, hears with ears, tells the others, looks for cover, waits his turn, comes round the other side. When he falls, he falls as 95 kg with joints
const Fighter := preload( "res://src/fighter.gd" ); const Body := preload( "res://src/body.gd" )
var me := Fighter.new(); var w: Node3D; var cap := CapsuleShape3D.new(); var cs := CollisionShape3D.new(); var id := 0; var name_ := ""
var life := 1.; var dead := false; var v := Vector3.ZERO; var yaw := 0.; var ay := 0.; var ap := 0.; var crouch := 0.; var yy := 0.; var yv := 0.
var js := []; var fell: Node3D; var parts := []; var rids: Array[RID] = []; var rag := []; var ragt := 0.; var still := false
# ---- what he knows
var prey: Callable; var far_see := 45.; var stand_: Node3D; var preyt := 0.; var state := "guard"; var sure := 0.; var sees := false; var last := Vector3.ZERO; var lastt := 99.; var seent := 0.; var ear := Vector3.INF; var post: PackedVector3Array; var posti := 0; var rest_ := 0.; var way: PackedVector3Array; var wi := 0; var goal := Vector3.INF; var fast := false; var duck := false; var plan := ""; var plant := 0.; var react := 0.; var burst := 0; var fired := 0; var pause := 0.; var err := Vector2( 4, 3 ); var errt := Vector2.ZERO; var tick := 0.; var look := Vector3.INF; var glance := 0.; var stuck := 0.; var fear := 0.; var blind := 0.; var talked := 0.; var stagger := 0.; var doorw := 0.; var hold := false; var shut := 0.
func setup( world: Node3D, at: Vector3, yaw_: float, gun_ := "rifle", patrol := PackedVector3Array() ):
	w = world; id = w.foes.size(); position = at; yy = at.y; yaw = yaw_; ay = yaw_; post = patrol; collision_layer = 64; collision_mask = 1 | 8 | 64; cap.radius = .25; cap.height = 1.78; cs.shape = cap; cs.position.y = .89; add_child( cs ); floor_snap_length = .3
	var had := w.get_child_count(); me.setup( "halberd", w, [ gun_ ], false ); for k in range( had, w.get_child_count() ): w.pl.soul( w.get_child( k ) )
	me.body.nv = 0.; me.body.mi.extra_cull_margin = 1.2; me.light( w.pl.room_light() ); me.ground = ground_at; me.tell = told; me.gun.spare = 90; me.t = randf() * 20.; tick = randf() * .1
	for d in PARTS:
		var b := RigidBody3D.new(); b.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC; b.freeze = true; b.collision_layer = 4; b.collision_mask = 0; b.mass = d.kg; b.set_meta( "foe", self ); b.set_meta( "part", d.n ); b.set_meta( "kind", d.kind ); var s := CollisionShape3D.new()
		if d.has( "box" ): var x := BoxShape3D.new(); x.size = d.box; s.shape = x
		else: var x := CapsuleShape3D.new(); x.radius = d.r; x.height = d.l; s.shape = x
		var a: Vector3 = me.body.J[ d.b ]; var o: Vector3 = d.c if d.has( "c" ) else ( a + me.body.J[ d.to ] ) * .5 + d.get( "o", Vector3.ZERO ); var B := Basis()
		if d.has( "to" ): B = Body.frame( a - me.body.J[ d.to ], Vector3( 0, 0, 1 ) )
		var pm := PhysicsMaterial.new(); pm.friction = .7; pm.bounce = .02; b.physics_material_override = pm; b.add_child( s ); w.add_child( b ); parts.append( { d = d, b = b, off = Transform3D( B, o ) } ); rids.append( b.get_rid() )
	rids.append( get_rid() )
const PARTS := [
	{ n = "pelvis", b = 0, c = Vector3( 0, 1.03, -.01 ), box = Vector3( .34, .24, .25 ), kg = 15., kind = "flesh", hurt = .42, up = -1 }, { n = "chest", b = 3, c = Vector3( 0, 1.34, -.01 ), box = Vector3( .37, .40, .27 ), kg = 33., kind = "metal", hurt = .36, up = 0, pt = Vector3( 0, 1.16, -.02 ), sw = 22., tw = 14. }, { n = "head", b = 5, c = Vector3( 0, 1.72, .012 ), r = .118, l = .29, kg = 7., kind = "metal", hurt = 1.2, up = 1, pt = Vector3( 0, 1.57, -.04 ), sw = 32., tw = 40. },
	{ n = "larm", b = 7, to = 8, r = .058, l = .34, kg = 4., kind = "metal", hurt = .2, up = 1, sw = 75., tw = 40. }, { n = "lfore", b = 8, to = 9, r = .050, l = .36, kg = 3.6, kind = "metal", hurt = .16, up = 3, hinge = -1. }, { n = "rarm", b = 15, to = 16, r = .058, l = .34, kg = 4., kind = "metal", hurt = .2, up = 1, sw = 75., tw = 40. }, { n = "rfore", b = 16, to = 17, r = .050, l = .36, kg = 3.6, kind = "metal", hurt = .16, up = 5, hinge = -1. },
	{ n = "lthigh", b = 10, to = 11, r = .085, l = .47, kg = 11., kind = "flesh", hurt = .26, up = 0, sw = 48., tw = 20. }, { n = "lshank", b = 11, to = 12, r = .062, l = .50, kg = 6.5, kind = "metal", hurt = .2, up = 7, hinge = 1. }, { n = "rthigh", b = 18, to = 19, r = .085, l = .47, kg = 11., kind = "flesh", hurt = .26, up = 0, sw = 48., tw = 20. }, { n = "rshank", b = 19, to = 20, r = .062, l = .50, kg = 6.5, kind = "metal", hurt = .2, up = 9, hinge = 1. } ]
const CARRY := { 0: 0, 1: 0, 2: 1, 3: 1, 4: 1, 5: 2, 6: 1, 7: 3, 8: 4, 9: 4, 14: 1, 15: 5, 16: 6, 17: 6, 10: 7, 11: 8, 12: 8, 13: 8, 18: 9, 19: 10, 20: 10, 21: 10 }
func ray( a: Vector3, b: Vector3, mask := 1 ) -> Dictionary: var q := PhysicsRayQueryParameters3D.create( a, b, mask, rids ); return get_world_3d().direct_space_state.intersect_ray( q )
func ground_at( p: Vector3 ) -> float: var h := ray( Vector3( p.x, position.y + .5, p.z ), Vector3( p.x, position.y - .45, p.z ) ); return h.position.y if not h.is_empty() else position.y
func eye() -> Vector3: return position + Vector3( 0, lerpf( 1.70, 1.14, crouch ), 0 )
func heart() -> Vector3: return position + Vector3( 0, lerpf( 1.32, .85, crouch ), 0 )
func told( n: String, d: Dictionary ):
	match n:
		"foot": w.ears.at( { stone = "step_stone", tile = "step_stone", metal = "step_metal", cloth = "step_rug", soil = "step_wet" }.get( floor_(), "step_wood" ), position, lerpf( -13., -2., clampf( d.get( "hard", .5 ), 0., 1. ) ) - 6. * crouch, .94 ); if v.length() > 2.: w.ears.at( "armour", heart(), -15., .9 )
		"case": var T: Transform3D = me.body.node.global_transform * me.tg; w.fx.case_( T * ( me.gun.pts.get( "port", Vector3( -.02, .02, 0 ) ) ), v + T.basis * Vector3( -2.3, 1.5, -.3 ), T.basis * Basis( Vector3( 1, 0, 0 ), PI / 2 ), me.gun.name == "pistol" )
		"magout", "magin", "seat", "release": w.ears.at( n, heart(), -5. )
func floor_() -> String: var h := ray( position + Vector3( 0, .3, 0 ), position - Vector3( 0, .3, 0 ), 2 ); return "wood" if h.is_empty() else h.collider.get_meta( "kind", "wood" )
func say( what: String, every := 4. ): if w.T - talked > every: talked = w.T; w.bark( self, what )
# ---- senses
func can_see( a: Vector3, b: Vector3 ) -> bool:  # through clear glass yes, through frosted no
	var ex := rids.duplicate(); ex.append( w.me.get_rid() ); var g := 0
	while g < 4:
		g += 1; var q := PhysicsRayQueryParameters3D.create( a, b, 2 | 8 | 16, ex ); q.hit_back_faces = true; var h := get_world_3d().direct_space_state.intersect_ray( q )
		if h.is_empty(): return true
		var c: Object = h.collider
		if c.has_meta( "pane" ) and w.panes.all[ c.get_meta( "pane" ) ].mat == "window" or c.collision_layer & 16 and not c.has_meta( "cloth" ): ex.append( h.rid ); continue
		return false
	return false
func sense( dt: float ):
	var p: CharacterBody3D = w.me; var e := eye(); var tgt: Vector3 = p.cam.global_position; var d := tgt - e; var far_ := d.length(); var f := Basis( Vector3.UP, deg_to_rad( yaw ) ) * Vector3( 0, 0, 1 ); var c := d.normalized().dot( f ); sees = false; lastt += dt
	if p.health > 0. and far_ < far_see and ( c > ( .42 if state == "guard" else .1 ) or far_ < 1.3 ) and blind <= 0.:
		if can_see( e, tgt + Vector3( 0, .04, 0 ) ) or can_see( e, p.position + Vector3( 0, .85, 0 ) ):
			sees = true; var lit: float = clampf( w.pl.level( p.position + Vector3( 0, 1.2, 0 ) ) * 2.2, .12, 1. ); var rate := ( 6. / maxf( 1., far_ * .55 ) ) * lit * lerpf( 1., .45, p.crouch ) * ( .55 + .45 * clampf( p.v.length() / 2., 0., 1. ) ) * smoothstep( .2, .8, c )
			if state != "guard": rate *= 5.
			sure = minf( 1., sure + rate * dt ); look = tgt
			if sure >= 1.: last = p.position; lastt = 0.; w.shared( self, p.position )
	if not sees: sure = maxf( 0. if state == "guard" else .4, sure - dt * .12 )
	if sure >= 1. and state != "fight": state = "fight"; react = randf_range( .28, .55 ); err = Vector2( randf_range( 2.5, 5. ) * signf( randf() - .5 ), randf_range( 1.5, 3.5 ) ); plan = ""; say( "contact", 6. )
func heard( p: Vector3, loud: float ):  # loud: how far it carries, metres
	if dead: return
	var d := position.distance_to( p ); if w.pl.where( position ) != w.pl.where( p ): d *= 1.7
	if d > loud: return
	if state == "guard": state = "hunt"; plan = ""; pause = randf_range( .3, .9 ); say( "noise", 7. )
	if state == "hunt" or lastt > 2.: ear = p + Vector3( randf() - .5, 0, randf() - .5 ) * d * .15; look = ear + Vector3( 0, 1.3, 0 ); if state == "hunt": goto( ear, loud > 15. )
	sure = maxf( sure, .5 )
func known( p: Vector3 ):  # another one saw him
	if dead: return
	last = p; lastt = minf( lastt, .6 ); if state != "fight": state = "fight"; react = randf_range( .5, 1.1 ); plan = ""
# ---- ways
func goto( p: Vector3, quick := false, hold_ := false ):
	if stand_ != null: return
	goal = p; fast = quick; hold = hold_; way = w.nav.way( position, p ); wi = 1; stuck = 0.
func there() -> bool: return goal == Vector3.INF
func walk( dt: float ) -> Vector3:
	if goal == Vector3.INF: return Vector3.ZERO
	if way.is_empty() or wi >= way.size(): goal = Vector3.INF; return Vector3.ZERO
	var to := way[ wi ] - position; to.y = 0.
	if to.length() < ( .16 if wi == way.size() - 1 else .30 ): wi += 1; return walk( dt ) if wi < way.size() else Vector3.ZERO
	var d := to.normalized()
	for q in w.doors.all:   # a leaf in the way: opened by hand, or with the boot when there is no time
		var m: Vector3 = w.doors.mid( q ) - position; m.y = 0.; var k: Vector3 = w.pl.v3( q.m.pos ) if q.has( "never" ) else q.n.global_position; if absf( k.y - position.y ) > 1.2: continue
		if m.length() < 1.05 and m.normalized().dot( d ) > .5 and ( q.shut or q.a < 40. ) and doorw <= 0.:
			doorw = .9
			if q.lock and not q.broken:
				q.wear = q.get( "wear", 0 ) + 1; w.doors.rattle( q, d, 1. ); w.ears.at( "bump", w.doors.mid( q ), 2. )
				if q.wear >= 3 and not q.get( "hold", false ): q.lock = false; q.broken = true; w.doors.kick( q, d )
			elif state == "fight" or fast: w.doors.kick( q, d ); say( "breach", 9. )
			else: me.reach_for( w.doors.handle( q, w.doors.side( q, eye() ) ).origin, d, Vector3( 0, -1, 0 ), Fighter.PINCH, .3 ); w.doors.use( q, true ); w.ears.at( "handle", w.doors.mid( q ), -8. )
	if doorw > .35: return d * .25
	var sp := 4.1 if fast and not duck else 1.55 if state == "guard" else 2.35; if duck: sp = 1.3
	for o in w.foes: if o != self and not o.dead: var s: Vector3 = position - o.position; s.y = 0.; var l := s.length(); if l < .75 and l > .01: d += s / l * ( .75 - l ) * 1.6
	return d.limit_length( 1. ) * sp
# ---- decisions, some ten a second
func think( dt: float ):
	plant += dt; rest_ -= dt; fear = maxf( 0., fear - dt * .22 ); doorw -= dt; glance -= dt; blind -= dt
	match state:
		"guard":
			duck = false; me_aim( false )
			if there():
				if glance <= 0.: glance = randf_range( 1.2, 3.4 ); look = eye() + Basis( Vector3.UP, deg_to_rad( yaw + randf_range( -70., 70. ) ) ) * Vector3( 0, randf_range( -.4, .1 ), 3 )
				if post.size() > 1 and rest_ <= 0.: posti = ( posti + 1 ) % post.size(); goto( post[ posti ] ); look = Vector3.INF; rest_ = randf_range( 3., 7. )
			else: rest_ = randf_range( 2.5, 6. )
			if sees and sure > .35: state = "hunt"; plan = ""; pause = .4; goto( w.me.position ); say( "noise", 7. )
		"hunt":
			duck = false
			if there():
				if glance <= 0.: glance = randf_range( .6, 1.4 ); look = eye() + Basis( Vector3.UP, deg_to_rad( yaw + randf_range( -100., 100. ) ) ) * Vector3( 0, -.2, 3 )
				if plant > 3.2: plant = 0.; var c: PackedVector3Array = w.nav.around( last if lastt < 60. else ear if ear != Vector3.INF else position, 5., 1 ); if not c.is_empty(): goto( c[ 0 ] ); look = Vector3.INF
				if w.T - talked > 14.: say( "search", 10. )
		"fight": fight( dt )
func fight( dt: float ):
	var g := me.gun; var p: CharacterBody3D = w.me; var dry: bool = g.rounds <= 0 or g.held
	if p.health <= 0.: state = "guard"; plan = ""; return
	if g.spare < 30: g.spare = 90
	if sees and me.aim > .5 or shut > .2:   # his eyes may see what his barrel does not: then he finds a place from which it does
		var m_: Vector3 = me.body.node.global_transform * me.tg * g.pts.muzzle; shut = shut + dt if sees and not can_see( m_, p.position + Vector3( 0, lerpf( 1.3, .8, p.crouch ), 0 ) ) else 0.
	elif sees and me.lo > .4: shut += dt
	if shut > .5:
		shut = 0.; var best := Vector3.INF; var bs := 1e9
		for c in w.nav.around( position, 3.2, 16 ):
			var l: float = c.distance_to( p.position ); if l > 1.3 and can_see( c + Vector3( 0, 1.3, 0 ), p.position + Vector3( 0, 1.3, 0 ) ): var s: float = c.distance_to( position ) + maxf( 0., 2.2 - l ) * 2.; if s < bs: bs = s; best = c
		if best != Vector3.INF: goto( best, true ); plan = "stand"; plant = 0.; duck = false; return
	if ( dry or ( g.rounds < 9 and not sees and lastt > 1.5 ) ) and not me.busy() and g.spare > 0:
		if me.reload(): say( "reload", 5. ); if plan != "cover": cover( true )
	if lastt > 9. and not sees: state = "hunt"; plan = ""; plant = 0.; goto( last ); say( "lost", 8. ); return
	if plan == "" or ( there() and plant > lerpf( 2.2, 1.1, float( id % 3 ) / 2. ) + pause ):
		plant = 0.; var mine: bool = w.token( self )
		if plan == "cover" and not sees and lastt < 6. and not me.busy(): out_again(); plan = "push"; duck = false   # out again
		elif fear > .7 or life < .4 and randf() < .6: cover( true )
		elif sees and mine:
			plan = "stand"; duck = randf() < .4 and can_see( position + Vector3( 0, 1.1, 0 ), p.cam.global_position )
			if fired > 6 and randf() < .3 and w.T - seent > 5.: seent = w.T; cover( false )
		elif sees: cover( false )
		elif lastt > 2.2 and mine: plan = "push"; duck = false; goto( last, lastt > 4., true ); say( "push", 8. )
		elif lastt > 1.6: flank()
		else: plan = "wait"; duck = randf() < .5
	if plan == "push" and sees: goal = Vector3.INF; plan = "stand"
	if not sees: look = last + Vector3( 0, 1.35, 0 )
func cover( deep: bool ):  # the nearest place from which he can not be seen; if it is not deep, one step from it he can
	var from: Vector3 = w.me.cam.global_position; var best := Vector3.INF; var bs := 1e9
	for c in w.nav.around( position, 5.5, 14 ):
		if can_see( from, c + Vector3( 0, .75, 0 ) ): continue
		var up := can_see( from, c + Vector3( 0, 1.62, 0 ) ); var s := position.distance_to( c ) + ( 0. if up != deep else 2. ) + maxf( 0., 2.5 - c.distance_to( from ) ) * 3. + randf()
		for o in w.foes: if o != self and not o.dead and ( o.goal if o.goal != Vector3.INF else o.position ).distance_to( c ) < .9: s += 4.
		if s < bs: bs = s; best = c
	plan = "cover"; if best != Vector3.INF: goto( best, true ); duck = false
	else: duck = true
func out_again(): var c: PackedVector3Array = w.nav.around( last, 3.5, 1 ); goto( c[ 0 ] if randf() < .5 and not c.is_empty() else last, false, true )
func flank():
	var side := Vector3( last.z - position.z, 0, position.x - last.x ).normalized() * ( 1. if id % 2 == 0 else -1. ); var best := Vector3.INF; var bs := -1e9
	for c in w.nav.around( last, 6., 12 ): var s: float = ( c - last ).normalized().dot( side ) * 2. - absf( c.distance_to( last ) - 3.5 ) + ( 1.5 if w.pl.where( c ) != w.pl.where( position ) else 0. ); if s > bs: bs = s; best = c
	plan = "flank"; duck = false; if best != Vector3.INF: goto( best, true ); say( "flank", 9. )
func me_aim( on: bool ): me.aiming = on
func _physics_process( dt: float ):
	if dead: ragdoll( dt ); return
	if stand_ != null: gunner( dt ); return
	stagger = maxf( 0., stagger - dt ); tick -= dt; if tick <= 0.: tick += .1; sense( .1 ); think( .1 )
	# feet
	var to := walk( dt ) if pause <= 0. or state == "fight" else Vector3.ZERO; pause = maxf( 0., pause - dt ); if stagger > 0.: to *= .2
	if state == "fight" and sees and not fast: to *= .6
	v = v.lerp( to, 1. - exp( -dt * 9. ) ); crouch = move_toward( crouch, 1. if ( duck or plan == "cover" and there() and me.busy() ) and v.length() < 1.6 else 0., dt * 3. ); velocity = Vector3( v.x, velocity.y - 9.8 * dt if not is_on_floor() else -.4, v.z ); cap.height = lerpf( 1.78, 1.25, crouch ); cs.position.y = cap.height * .5; var was := position
	if is_on_floor() and v.length() > .1:
		var d := Vector3( v.x, 0, v.z ) * dt * 1.6; if test_move( transform, d ) and not test_move( transform, Vector3( 0, .24, 0 ) ) and not test_move( transform.translated( Vector3( 0, .24, 0 ) ), d.normalized() * .12 ): var hh := ray( position + d.normalized() * .35 + Vector3( 0, .30, 0 ), position + d.normalized() * .35 - Vector3( 0, .05, 0 ) ); if not hh.is_empty() and hh.normal.y > .7 and hh.position.y > position.y + .02: position.y = hh.position.y + .005
	move_and_slide()
	for i in get_slide_collision_count():
		var o := get_slide_collision( i ).get_collider(); if o == null: continue
		if o.has_meta( "door" ): for q in w.doors.all: if q.n == o.get_meta( "door" ): w.doors.push( q, position, minf( v.length(), 2.6 ) )
		if o.has_meta( "thing" ): w.loose.shove( o, v.normalized() * 260. * dt, position + v.normalized() * .3 + Vector3( 0, .5, 0 ) )
	if not there() and to.length() > .5: stuck = stuck + dt if ( position - was ).length() / dt < .3 else maxf( 0., stuck - dt * 2. ); if stuck > 1.1: stuck = 0.; goto( goal, fast )
	var a := Fighter.spring( Vector3( yy, 0, 0 ), Vector3( yv, 0, 0 ), Vector3( position.y, 0, 0 ), 20., .95, dt ); yy = a[ 0 ].x; yv = a[ 1 ].x
	# eyes and weapon
	var at := look; if at == Vector3.INF or ( state == "guard" or state == "hunt" and not sees ) and not there(): var f := v if v.length() > .4 else Basis( Vector3.UP, deg_to_rad( yaw ) ) * Vector3( 0, 0, 1 ); at = eye() + f.normalized() * 4. + Vector3( 0, -.25, 0 )
	if state == "fight" and sees: at = w.me.position + Vector3( 0, lerpf( 1.33, .85, w.me.crouch ), 0 ) + w.me.v * position.distance_to( w.me.position ) / 800.
	var hunts := prey.is_valid() and state == "guard" and there(); if hunts: at = prey.call( self )
	var d := at - eye(); var wy := rad_to_deg( atan2( d.x, d.z ) ); var wp := -rad_to_deg( atan2( d.y, Vector2( d.x, d.z ).length() ) )
	if state == "fight": err = err.lerp( errt, 1. - exp( -dt * ( 2.6 if sees else .5 ) ) ); if randf() < dt * 3.5: errt = Vector2( randfn( 0., 1. ), randfn( 0., .8 ) ) * ( .85 + v.length() * .5 + fear * 1.6 + w.me.v.length() * .14 + stagger * 6. ); wy += err.x; wp += err.y
	var turn := wrapf( wy - ay, -180., 180. ); var most := ( 420. if state == "fight" else 170. ) * dt; ay += clampf( turn * ( 1. - exp( -dt * 11. ) ), -most, most ); ap = clampf( lerpf( ap, wp, 1. - exp( -dt * 10. ) ), -60., 60. ); yaw = ay
	react -= dt; if not sees: react = maxf( react, .16 )
	var arms: bool = state == "fight" and stagger <= 0.; me.aiming = arms and not fast and ( sees or lastt < 3. ); me.sprint = v.length() > 3.2; me.low = 0. if state != "guard" else .75; me.pos = Vector3( position.x, yy, position.z ); me.yaw = yaw; me.pitch = ap; me.ayaw = ay; me.apitch = ap; me.vel = Vector3( v.x, 0, v.z ); me.crouch = crouch
	if arms and sees and react <= 0. and absf( turn ) < 5. and me.lo < .4 and shut < .15 and w.may_shoot( self ):
		if burst <= 0: burst = randi_range( 2, 5 ) if me.gun.K.auto else 1; react = 0.
		if not friend_there():
			var s := me.shoot()
			if not s.is_empty():
				burst -= 1; fired += 1; w.shots.fire( s.from, ( s.dir + Vector3( randf() - .5, randf() - .5, randf() - .5 ) * .006 ).normalized(), me.gun.K, rids ); w.fx.flash( s.T, s.from, me.gun.name, me.gun.hot ); w.ears.at( me.gun.name, s.from, 5., .97, 9. ); w.noise( s.from, 45., self ); if burst <= 0: react = randf_range( .30, .85 )
	if hunts:   # on people who run: over their heads, into them, he does not care
		me.aiming = true; me.low = 0.; preyt -= dt
		if preyt <= 0. and absf( turn ) < 6. and me.lo < .4 and me.aim > .7:
			if burst <= 0: burst = randi_range( 2, 5 )
			var s := me.shoot()
			if not s.is_empty():
				burst -= 1; w.shots.fire( s.from, s.dir, me.gun.K, rids ); w.fx.flash( s.T, s.from, me.gun.name, me.gun.hot ); w.ears.at( me.gun.name, s.from, 5., .97, 9. ); if burst <= 0: preyt = randf_range( .5, 1.8 )
			elif me.gun.rounds <= 0 and not me.busy(): me.gun.spare = 90; me.reload()
	ap += me.apitch - ap; ay += me.ayaw - ay; me.body.dist_ = position.distance_to( w.me.position ); me.body.near_( me.body.dist_, w.me.zoom_() ); me.update( dt ); pose()
func gunner( dt: float ):  # behind the heavy weapon on a truck: he turns it with his whole body, it lies still and kicks little
	stagger = maxf( 0., stagger - dt ); tick -= dt; if tick <= 0.: tick += .1; sense( .1 )
	var g: Node3D = stand_; position = g.global_position; yy = position.y; var at: Vector3 = w.me.position + Vector3( 0, lerpf( 1.25, .8, w.me.crouch ), 0 ) + w.me.v * position.distance_to( w.me.position ) / 850. if sees else last + Vector3( 0, 1.1, 0 ) if lastt < 6. else prey.call( self ) if prey.is_valid() else position + g.global_basis * Vector3( 0, 1.2, 20. )
	err = err.lerp( errt, 1. - exp( -dt * 2. ) ); if randf() < dt * 3.: errt = Vector2( randfn( 0., 1. ), randfn( 0., .7 ) ) * ( 1.0 + w.me.v.length() * .13 + stagger * 8. )
	var on: bool = g.turn_to( at, err, dt * ( .4 if stagger > 0. else 1. ) ); react = maxf( 0., react - dt ); var want: bool = on and stagger <= 0. and ( sees or lastt < 1.2 or prey.is_valid() and lastt > 9. )
	if want and react <= 0. and g.fire( rids ): burst += 1; w.noise( position, 60., self ); if burst >= 9: burst = 0; react = randf_range( .7, 1.5 )
	yaw = g.aimyaw(); ay = yaw; me.yaw = yaw; me.pitch = g.pitch_; me.ayaw = yaw; me.apitch = g.pitch_; me.body.dist_ = position.distance_to( w.me.position ); me.body.near_( me.body.dist_, w.me.zoom_() ); me.update( dt ); pose()
func friend_there() -> bool:
	var d: Vector3 = w.me.cam.global_position - eye(); var l := d.length(); d /= l
	for o in w.foes: if o != self and not o.dead: var k: Vector3 = o.heart() - eye(); var t := k.dot( d ); if t > .3 and t < l and ( k - d * t ).length() < .38: return true
	return false
func pose():  # the parts a bullet finds are where the limbs are
	var N := me.body.node.global_transform
	for p in parts: ( p.b as RigidBody3D ).global_transform = N * me.body.skin( p.d.b ) * p.off
# ---- being hit
func hit( part: String, at: Vector3, d: Vector3, J: float, e: float ):
	if dead: for p in parts: if p.d.n == part: p.b.sleeping = false; still = false; ragt = minf( ragt, 3. ); p.b.apply_impulse( d * J * 1.6, at - p.b.global_position )
	if dead: return
	var dmg := .2
	for p in parts: if p.d.n == part: dmg = p.d.hurt
	dmg *= clampf( e / 1500., .25, 1.15 ); life -= dmg; fear = minf( 1., fear + .35 ); stagger = maxf( stagger, .12 + dmg * .5 ); var B := me.body.node.global_basis.transposed(); var l := B * d; me.hbv += l * J * .12 * ( 1.4 if part == "head" else 1. ); me.rav += Vector3( randf_range( -60, 60 ), randf_range( -90, 90 ), randf_range( -60, 60 ) ) * dmg * 2.; v += d * J * .06; err += Vector2( randf_range( -7, 7 ), randf_range( -5, 5 ) ) * dmg * 2.
	if part.ends_with( "thigh" ) or part.ends_with( "shank" ): me.hbv.y -= .5; v *= .4
	w.shared( self, w.me.position )
	if life <= 0.: die( part, at, d, J )
	elif randf() < .5: say( "hurt", 1.2 )
func die( part: String, at: Vector3, d: Vector3, J: float ):
	dead = true; state = "dead"; stand_ = null; w.fallen( self ); cs.set_deferred( "disabled", true ); collision_layer = 0; var N := me.body.node.global_transform
	for p in parts:
		var b: RigidBody3D = p.b; b.global_transform = N * me.body.skin( p.d.b ) * p.off; b.set_meta( "x0", b.global_transform ); b.collision_mask = 2 | 8; b.freeze = false; b.continuous_cd = true; b.linear_velocity = v * .9; b.angular_damp = 9.; b.linear_damp = .15; b.can_sleep = true
		if p.d.up >= 0: joint( p, parts[ p.d.up ], N )
	rag.clear(); for i in CARRY: rag.append( [ i, parts[ CARRY[ i ] ].b, ( parts[ CARRY[ i ] ].b as RigidBody3D ).global_transform.affine_inverse() * N * me.body.skin( i ) ] )
	for p in parts: if p.d.n == part: p.b.apply_impulse( d * ( J * 2.2 + 6. ), at - p.b.global_position )
	# the weapon falls out of his hands
	var g: Node3D = me.gun.node; var G := RigidBody3D.new(); G.mass = me.gun.K.mass; G.collision_layer = 16; G.collision_mask = 2 | 8; G.continuous_cd = true; G.set_meta( "gun", { name = me.gun.name, n = me.gun.rounds + mini( me.gun.spare, 30 ) } ); G.set_meta( "kind", "metal" ); w.add_child( G ); fell = G; G.global_transform = g.global_transform; var s := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = Vector3( .05, .16, .72 ) if me.gun.name == "rifle" else Vector3( .035, .13, .20 ); s.shape = x; s.position = Vector3( 0, -.03, .05 if me.gun.name == "rifle" else 0. ); G.add_child( s ); g.reparent( G, true ); G.linear_velocity = v + Vector3( randf() - .5, .3, randf() - .5 ); G.angular_velocity = Vector3( randf() - .5, randf() - .5, randf() - .5 ) * 5.; w.guns_.append( G )
	me.gun.write()
func joint( p: Dictionary, q: Dictionary, N: Transform3D ):
	var pt: Vector3 = p.d.get( "pt", me.body.J[ p.d.b ] ); var up: int = { 0: 0, 1: 3, 3: 7, 5: 15, 7: 10, 9: 18 }.get( int( p.d.up ), 0 ); var S: Transform3D = N * me.body.skin( up ); var j: Joint3D
	if p.d.has( "hinge" ):   # knee, elbow: only one way, and only so far
		var A := me.body.G[ up ].transposed() * me.body.G[ p.d.b ]; var ax := Vector3( 1, 0, 0 )
		if p.d.hinge < 0.: var f: Vector3 = ( me.body.J[ p.d.to ] - me.body.J[ p.d.b ] ).normalized(); var u: Vector3 = ( me.body.J[ p.d.b ] - me.body.J[ up ] ).normalized(); var fb := A * f; ax = u.cross( fb ).normalized() if u.cross( fb ).length() > .08 else Vector3( 1, 0, 0 ); var now := u.angle_to( fb ); var h := HingeJoint3D.new(); lim( h, -now, deg_to_rad( 145. ) - now ); j = h
		else: var r := A.get_rotation_quaternion(); var now := 2. * atan2( r.x, r.w ); now = wrapf( now, -PI, PI ); var h := HingeJoint3D.new(); lim( h, -now, deg_to_rad( 135. ) - now ); j = h
		var z := ( S.basis * ax ).normalized(); var x := z.cross( Vector3( .3, .9, .2 ) ).normalized(); w.add_child( j ); j.global_transform = Transform3D( Basis( x, z.cross( x ), z ), S * pt )
	else:
		var c := ConeTwistJoint3D.new(); c.swing_span = deg_to_rad( p.d.sw ); c.twist_span = deg_to_rad( p.d.tw ); j = c; w.add_child( j ); var x: Vector3 = ( N * me.body.skin( p.d.b ) ).basis * ( ( me.body.J[ p.d.to ] - me.body.J[ p.d.b ] ).normalized() if p.d.has( "to" ) else Vector3.UP ); x = x.normalized(); var y := x.cross( Vector3( .2, .3, .9 ) ).normalized(); j.global_transform = Transform3D( Basis( x, y, x.cross( y ) ), S * pt )
	js.append( j ); j.exclude_nodes_from_collision = true; j.node_a = j.get_path_to( q.b ); j.node_b = j.get_path_to( p.b )
func lim( h: HingeJoint3D, a: float, b: float ): h.set_flag( HingeJoint3D.FLAG_USE_LIMIT, true ); h.set_param( HingeJoint3D.PARAM_LIMIT_LOWER, -b ); h.set_param( HingeJoint3D.PARAM_LIMIT_UPPER, -a )   # the engine counts the other way round
func ragdoll( dt: float ):
	if still: return
	ragt += dt; var c: RigidBody3D = parts[ 0 ].b; var hip := c.global_position; me.body.node.global_transform = Transform3D( Basis(), Vector3( hip.x, hip.y - .2, hip.z ) ); var I := me.body.node.global_transform.affine_inverse(); var quiet := true
	for p in parts: p.b.angular_damp = lerpf( 9., 1.6, clampf( ragt / .7, 0., 1. ) ) + 6. * smoothstep( 1.8, 4., ragt ); p.b.linear_damp = 5. * smoothstep( 1.8, 4., ragt ); if p.b.linear_velocity.length() > .05: quiet = false   # the last strength leaves him
	for r in rag: var T: Transform3D = I * ( r[ 1 ] as RigidBody3D ).global_transform * r[ 2 ]; me.body.G[ r[ 0 ] ] = T.basis.orthonormalized(); me.body.P[ r[ 0 ] ] = T.basis * me.body.J[ r[ 0 ] ] + T.origin
	me.body.root = me.body.P[ 0 ]; me.body.write()
	if ragt > 3. and quiet or ragt > 9.:
		still = true
		for p in parts: p.b.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
