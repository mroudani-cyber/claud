class_name Wife extends Actor
# She goes where he goes, in her own way: keeps her side, minds the weather and the wolves, warms her hands, picks flowers, holds the light at night.
var n: Nature; var kn: Player; var stay := false; var moving := false; var hv := Vector3.ZERO; var vy := 0.; var idle_t := 6.; var line_t := 12.; var fear := 0.; var lamp: Node3D; var lamp_on := 0.; var lamp_l: OmniLight3D; var lamp_p := Knight.Pend.new( 70., 5. ); var probe_t := 0.; var steer := Vector3.ZERO; var fold := 0.; var said := {}; var stuck_t := 0.; var wake := 0.; var side := 1.; var boat: Boat; var spot := Vector3.INF; var ground := true; var near_fire := false; var skid := 0.; var rise := 0.; var fell_t := 0.
signal says( t: String )
func _init() -> void: super( "wife" )
func _ready() -> void:
	super(); stepped.connect( func( p: Vector3, h: float ) -> void: n.footstep( self, p, h ) ); lamp = Node3D.new(); sk.add_child( lamp ); var g := Scatter.glb( "res://models/lantern.glb" ); var m: ArrayMesh = ( g.values()[ 0 ] as ArrayMesh ).duplicate(); for s in m.get_surface_count(): m.surface_set_material( s, _pane() if ( m.surface_get_material( s ) as Material ).resource_name.ends_with( "_glass" ) else Mats.scan( ( m.surface_get_material( s ) as Material ).resource_name, Vector2( 0, 1e5 ), true ) )
	var b := m.get_aabb(); var i := MeshInstance3D.new(); i.mesh = m; var s := .30 / b.size.y; i.scale = Vector3.ONE * s; i.position = -Vector3( b.get_center().x, b.end.y, b.get_center().z ) * s; lamp.add_child( i ); lamp_l = OmniLight3D.new(); lamp_l.light_color = Color( 1., .64, .32 ); lamp_l.omni_range = 11.; lamp_l.omni_attenuation = 1.25; lamp_l.position.y = -.17; lamp.add_child( lamp_l ); _light(); lamp.visible = false; rig.solve = _solve; rig.last = _dress
	for i_: MeshInstance3D in model.find_children( "gown_*", "MeshInstance3D", true, false ): gown_src = i_; gown = Cloth.new( sk, i_, _sewn, .05, false, _wide, .042 ); gown.aside = true; skins.append( gown.mi )
# ---- her skirt is cloth: it falls over thighs and knees, swings when she walks and lies on the ground when she kneels
var kneel := 0.; var gown: Cloth; var gown_src: MeshInstance3D; var gown_near := false
func _sewn( v: Vector3, w: Dictionary ) -> bool:  # loose from just under the waist: a thigh that lifts must not come out through a seam
	var q := 0.
	for b_: String in w: if b_.begins_with( "skirt" ): q += w[ b_ ]
	if q >= .5: return false
	for b_: String in w: if "arm" in b_ or "hand" in b_ or "clav" in b_: return true
	return v.y > .93
func _wide( v: Vector3 ) -> Vector3:  # cut wide toward the hem, so that a knee in front and a foot behind both have room under it
	if absf( v.x ) > .30 or v.y > .93: return v
	var u := smoothstep( .0, 1., ( .93 - v.y ) / .80 ); return Vector3( v.x * ( 1. + .55 * u ), v.y, .04 + ( v.z - .04 ) * ( 1. + 1.25 * u ) )
func _dress( dt: float ) -> void:
	if gown == null: return
	var cam := get_viewport().get_camera_3d(); var near := cam != null and cam.global_position.distance_to( global_position ) < ( 26. if gown_near else 22. ) and is_visible_in_tree()
	var over := gown_at.distance_to( global_position ) > 1.4; gown_at = global_position; torn_t = torn_t + dt if gown.torn > 60 else 0.
	if near != gown_near: gown_near = near; gown.mi.visible = near; gown_src.visible = not near; sims[ 0 ].active = not near; over = true
	if not near: return
	var J := legs_( func( b: String ) -> Vector3: return rig.g( b ).origin ); if over or torn_t > .4: _put_on( J ); torn_t = 0.
	gown.step( Vector3( Land.wind_v.x, 0, Land.wind_v.y ) * .35, vel, .15 if swimming else 1.1, 6. if swimming else 4.2, 0, .0, _caps( J ), .72, -9. if swimming else .012, dt )
var gown_at := Vector3.INF; var torn_t := 0.
func legs_( f: Callable ) -> PackedVector3Array:
	var o := PackedVector3Array()
	for b: String in [ "thigh_l", "calf_l", "foot_l", "ball_l", "thigh_r", "calf_r", "foot_r", "ball_r" ]: o.append( f.call( b ) )
	return o
func _caps( J: PackedVector3Array ) -> PackedFloat32Array:
	var c := PackedFloat32Array(); var put_ := func( a: Vector3, b: Vector3, r: float ) -> void: c.append_array( [ a.x, a.y, a.z, b.x, b.y, b.z, r, 3. ] )
	put_.call( J[ 0 ], J[ 4 ], .100 )
	for i in [ 0, 4 ]: var m := J[ i ].lerp( J[ i + 1 ], .5 ); put_.call( J[ i ], m, .094 ); put_.call( m, J[ i + 1 ], .088 ); put_.call( J[ i + 1 ], J[ i + 2 ], .070 ); put_.call( J[ i + 2 ], J[ i + 3 ], .052 )
	if rig.bench > .3: var o := ( J[ 0 ] + J[ 4 ] ) * .5 + Vector3( 0, -.225, -.04 ); put_.call( o - Vector3( .30, 0, 0 ), o + Vector3( .30, 0, 0 ), .11 * smoothstep( .3, 1., rig.bench ) )  # what she sits on
	return c
func _put_on( J: PackedVector3Array ) -> void:  # after a cut or a jump: she is dressed standing, and goes over into the pose she is in before anyone looks
	var to := gown.pose(); var R := legs_( func( b: String ) -> Vector3: return rig.rest( b ).origin )
	for i in 22:
		var u := smoothstep( 0., 1., i / 18. ); var at := []; var L := PackedVector3Array()
		for x: Transform3D in to: at.append( Transform3D().interpolate_with( x, u ) )
		for q in 8: L.append( R[ q ].lerp( J[ q ], u ) )
		gown.step( Vector3.ZERO, Vector3.ZERO, 1., 6., 0, 0., _caps( L ), 1., .012, 1. if i == 0 else .033, 0., at, false )
func warp( p: Vector3 ) -> void: var q := p + Vector3( 1.2, 0, -1. ); q.y = Land.height( q.x, q.z ); global_position = q; hv = Vector3.ZERO; vy = 0.
func _solve( dt: float ) -> void:
	if boat and boat.here( self ) and not boat.hop.has( self ): boat.legs( self, false )
	if rig.bench > .01:  # hands lie on the cloth over her lap, not under it
		for q: String in [ "l", "r" ]:
			var H := rig.g( "hand_" + q ); var k_ := rig.g( "calf_" + q ).origin; var sd := 1. if q == "l" else -1.; if H.origin.distance_to( k_ ) > .42: continue
			var to := k_ + Vector3( -sd * .015, .155, -.115 ); rig.reach( q, H.origin.lerp( to, rig.bench ), Rig.fr( Vector3( -sd * .30, -.22, 1. ).normalized(), Vector3( 0, 1., .2 ).normalized() ), Vector3( sd * .8, -.4, -.5 ), 1., rig.bench ); rig.curl_w[ q ] = .8; rig.curl[ q ] = [ .32, .38, .42, .48, .2 ]
	var low := smoothstep( .35, .8, rig.fold ) * ( 1. - smoothstep( .3, .9, speed ) ) if rig.bench < .01 and not swimming and not busy() else 0.; kneel = move_toward( kneel, low, dt * 2.6 )
	if kneel > .01:  # crouched and still: one hand on each thigh, near the knee
		for q: String in [ "l", "r" ]:
			var sd := 1. if q == "l" else -1.; var H := rig.g( "hand_" + q ); var h := rig.g( "thigh_" + q ).origin; var k_ := rig.g( "calf_" + q ).origin; var up_ := clampf( ( k_.y - h.y ) * 3. + .5, 0., 1. ); var to := h.lerp( k_, lerpf( .62, .80, up_ ) ) + Vector3( sd * .01, .115, -.05 ); var w := smoothstep( 0., 1., kneel )
			rig.reach( q, H.origin.lerp( to, w ), Rig.fr( Vector3( -sd * .35, -.25, 1. ).normalized(), Vector3( 0, 1., .2 ).normalized() ), Vector3( sd * .8, -.3, -.6 ), 1., w ); rig.curl_w[ q ] = maxf( .8, w ); rig.curl[ q ] = [ .30, .36, .40, .46, .2 ]
	if lamp_on < .01: return
	var g := rig.g( "spine_03" ); var C := Transform3D( g.basis.orthonormalized() * rig.rest( "spine_03" ).basis.orthonormalized().inverse(), g.origin ); var at := C * Vector3( -.25, -.02, .27 ); rig.hold( "r", at, C.basis * Vector3( .15, .1, 1. ), Vector3( 0, 1, 0 ), Vector3( -.7, -.8, -.2 ), lamp_on, .72, .02 ); rig.curl_w.r = 1.; rig.curl.r = [ 1.1, 1.2, 1.25, 1.25, .8 ]
	var h := rig.palm_frame( "r", .72, .02 ); var la := acc.rotated( Vector3.UP, -rotation.y ); lamp_p.step( dt, Vector3( clampf( la.z * .06, -.5, .5 ), 0, clampf( -la.x * .06, -.5, .5 ) ) + Vector3( sin( phase * TAU ) * .10, 0, cos( phase * TAU ) * .06 ) * clampf( speed / 3., 0., 1. ) ); lamp.transform = Transform3D( Basis.from_euler( lamp_p.x ), h.origin )
func call_() -> void:
	if stay: stay = false; say( "Coming.", "" ); moving = true
	elif global_position.distance_to( kn.k.global_position ) > 9.: say( [ "Wait for me!", "I'm coming!" ].pick_random(), "wave" ); moving = true
	else: stay = true; say( "I'll wait here for you.", "yes" )
func sees_face() -> void:
	var d := global_position.distance_to( kn.k.global_position ); if d > 8. or line_t > 22. and said.has( "face" ): return
	said.face = 1; await get_tree().create_timer( 1.6 ).timeout; say( [ "There you are.", "I missed that face.", "Better. Now I can see who I'm talking to." ].pick_random(), "" )
func startle( p: Vector3 ) -> void:
	var d := global_position.distance_to( p ); if d < 14.: fear = maxf( fear, 1. - d / 14. ); if fear > .55 and randf() < .30 and line_t < 6.: act( "cower", .6, true, .08, .5 ); say( [ "By the saints, that's loud!", "Warn me first!", "My ears..." ].pick_random(), "" )
var hush := false; var car: Car
func say( t: String, clip_ := "" ) -> void:
	if not hush: says.emit( t ); face.chat = t.length() * .055
	line_t = randf_range( 26., 55. ); if clip_ != "" and not busy(): act( clip_, 1., speed > .4, .2, .4 )
func talk() -> void:
	yaw = atan2( kn.k.global_position.x - global_position.x, kn.k.global_position.z - global_position.z ); var h := n.skies.hour; var p := global_position; var L: Array = []
	if kn.k.health < 45.: L = [ "You're hurt. Sit by the water and drink." ]
	elif n.storm > .8: L = [ "Listen to that thunder. We should find a roof.", "The sea will be terrible tonight." ]
	elif n.rain > .2: L = [ "I like the rain on the lake. Look, every drop leaves its ring.", "My hem is soaked. Yours must be rusting." ]
	elif h > 19.5 or h < 5.: L = [ "Stay close. The wolves are out in the west wood.", "The fireflies are up. Look at them.", "I'll keep the lantern high." ]
	elif p.distance_to( Vector3( -78, 9, 60 ) ) < 30.: L = [ "Who built this, do you think? The ivy has had it for a hundred years.", "The lilies only open in the sun." ]
	elif p.distance_to( Vector3( 117, 22, -46 ) ) < 18.: L = [ "Home. The roof wants mending before winter.", "Bring some wood in if you go to the trees." ]
	elif p.distance_to( Vector3( 80, 40, -110 ) ) < 40.: L = [ "You can feel the spray from here.", "Don't you dare jump off that." ]
	elif Land.masks( p.x, p.z ).b > .5: L = [ "The crabs always run sideways. Watch.", "I could walk this beach all day." ]
	elif Land.masks( p.x, p.z ).r > .5: L = [ "Quiet. There are deer in here if you tread softly.", "If you fell one, mind which way it leans." ]
	else: L = [ "Lead on. I'm right behind you.", "The wind's turning. Look at the grass.", "What would you do without me?" ]
	say( L.pick_random(), "talk" ); idle_t = 9.
func _aboard( dt: float ) -> void:  # in the stern, facing him
	var up := boat.ride( self, dt ); hv = Vector3.ZERO; vel = hv; vy = 0.; swimming = false; crouching = false; moving = false; ground = true; stuck_t = 0.; line_t -= dt; if not up: yaw = boat.yaw
	to_state( "sit" ); rig.foot_w = 0.; var night := n.skies.hour > 18.4 or n.skies.hour < 6.; lamp_on = move_toward( lamp_on, 1. if night and not up else 0., dt * 2. ); lamp.visible = lamp_on > .3; lamp_l.light_energy = lamp_on * ( 1.5 + .12 * sin( now * 13. ) )
	var lk := kn.k.global_position + Vector3( 0, 1.1, 0 ) if fmod( now, 19. ) < 8. or boat.v < .4 else boat.global_position + Vector3( sin( boat.yaw + sin( now * .13 ) * .9 ), .02, cos( boat.yaw + sin( now * .13 ) * .9 ) ) * 60.; rig.look = rig.look.lerp( to_local( lk ), 1. - exp( -1.8 * dt ) ); rig.look_w = lerpf( rig.look_w, .8, 1. - exp( -4. * dt ) ); rig.effort = lerpf( rig.effort, .05, 1. - exp( -dt ) )
	locomotion( dt, hv, yaw ); tick( dt ); weather( dt, n.rain, 0., -999., maxf( Skies.sun_v.y, 0. ) * ( 1. - n.storm ) ); rig.curl_w.r = .8; rig.curl.r = [ .22, .28, .34, .40, .12 ]
	if line_t < 0.: say( ( [ "Look at the size of it.", "No smoke. No bells. Nobody.", "They built so high, and nobody is home.", "Keep it quiet when we land." ] if boat.global_position.z < -700. else [ "I can see the bottom here.", "The gulls think we have fish.", "Is that really all glass?" ] ).pick_random() )
func step( dt: float ) -> void:
	if boat and ( boat.here( self ) or boat.hop.has( self ) ): _aboard( minf( dt, .05 ) ); return
	if car and ( car.here( self ) or car.hop.has( self ) ):
		var up_ := car.ride( self, minf( dt, .05 ) ); hv = Vector3.ZERO; vel = hv; vy = 0.; ground = true; moving = false; stuck_t = 0.; to_state( "sit" ); rig.foot_w = 0.; if not up_: yaw = car.yaw
		locomotion( dt, hv, yaw ); tick( dt ); return
	dt = minf( dt, .05 ); var k := kn.k; var p := global_position; var kp := k.global_position; var d := Vector2( p.x - kp.x, p.z - kp.z ).length(); var wl := Land.calm( p.x, p.z ); var gy := Land.height( p.x, p.z ); var dep := maxf( wl - p.y, 0. ); fear = move_toward( fear, 0., dt * .22 ); line_t -= dt
	var night := n.skies.hour > 18.4 or n.skies.hour < 6.; var wolf := Vector3.INF; for b in n.animals: if b.kind == "wolf" and not b.dead and b.state == "hunt" and b.global_position.distance_to( p ) < 22.: wolf = b.global_position
	if wolf != Vector3.INF: fear = 1.; if not said.has( "wolf" ) or n.time - said.wolf > 60.: said.wolf = n.time; say( "Wolves! Behind you!", "" )
	# ---- where she wants to be
	var back := Vector3( sin( kn.cy ), 0, cos( kn.cy ) ); var left := Vector3( back.z, 0, -back.x ); var goal := kp + left * 1.25 * kn.side - back * ( 1.0 if not k.aiming else 1.6 )
	if k.speed > 1.: var f := Vector3( sin( k.yaw ), 0, cos( k.yaw ) ); goal = kp + Vector3( f.z, 0, -f.x ) * 1.15 - f * .7
	var tight := k.crouching and k.speed < 1. and not k.swimming  # down on one knee he needs room: the scabbard stands out behind him and the cape lies round him
	if tight: var f := Vector3( sin( k.yaw ), 0, cos( k.yaw ) ); var sd := Vector3( f.z, 0, -f.x ); goal = kp + sd * 1.75 * ( 1. if ( p - kp ).dot( sd ) > 0. else -1. ) + f * .25
	if wolf != Vector3.INF: goal = kp + ( kp - wolf ).normalized() * 1.4
	if spot != Vector3.INF: goal = spot; if k.speed > 2. or d > 9.: spot = Vector3.INF
	if stay: goal = p
	var to := goal - p; to.y = 0.; var gd := to.length(); if tight and not moving and not stay and spot == Vector3.INF and wolf == Vector3.INF and Vector2( p.x - kp.x, p.z - kp.z ).length() < 1.45 and not busy(): moving = true
	if not moving and gd > ( 1.5 if k.speed < .5 else .7 ) and not ( busy() and act_name in [ "gather", "warm", "talk" ] and k.speed < .5 and d < 4. ): moving = true
	if moving and gd < .35: moving = false; spot = Vector3.INF if spot == Vector3.INF else spot
	var top := 0.; if moving: top = clampf( ( k.speed if spot == Vector3.INF else 0. ) + ( gd - .5 ) * 1.1, .7, 6.2 ) if spot == Vector3.INF else 1.35
	if d > 55. or p.y < -30. or ( stuck_t > 4. and d > 8. ): if not stay or d > 160.: var b := kp - Vector3( sin( kn.cy ), 0, cos( kn.cy ) ) * 7.; if Land.height( b.x, b.z ) > Land.water_level( b.x, b.z ) - 1.: warp( b ); stuck_t = 0.; return
	probe_t -= dt
	if probe_t < 0. and moving:
		probe_t = .14; var w := to.normalized(); var best := w; var bs := -9.; var R := [ get_rid(), k.get_rid() ]
		for a: float in [ 0., .45, -.45, 1., -1., 1.7, -1.7 ]:
			var v := w.rotated( Vector3.UP, a ); var L := minf( 1.1 + speed * .25, gd + .3 ); var sc := cos( a ) + ( .12 if steer.dot( v ) > .8 else 0. ); if n.ray( p + Vector3( 0, .65, 0 ), p + Vector3( 0, .65, 0 ) + v * L, 1, R ): sc -= 1.2
			var q := p + v * 1.2; if absf( Land.height( q.x, q.z ) - p.y ) > 1.3 and Land.height( q.x, q.z ) < p.y: sc -= .9
			if sc > bs: bs = sc; best = v
		steer = best
	var swim_ := wl - p.y > 1.18 and wl - gy > 1.2; var want := steer * top if moving else Vector3.ZERO; if swim_ != swimming: swimming = swim_; if swim_: n.splash( Vector3( p.x, wl, p.z ), 30., 1.5 ); did_swim()
	if want.length() > .2 and busy() and act_whole: act_until = now; stop_act( .26 ); rise = .34  # up from the flowers first, then after him
	if rise > 0.: rise -= dt; want *= 1. - smoothstep( .10, .30, rise )
	if swimming:
		hv = hv.lerp( want.limit_length( 1.9 ), 1. - exp( -2.5 * dt ) )
		vy = lerpf( vy, clampf( ( wl - 1.22 - p.y ) * 5., -3., 3. ), 1. - exp( -6. * dt ) )
	else: want *= 1. - .6 * smoothstep( .15, 1.1, dep ); hv = hv.move_toward( want, ( 9. if moving else 12. ) * dt ); vy = -1. if ground else maxf( vy - 13. * dt, -30. );
	if ground and not swimming and hv.length() > .3: step_up( dt, hv )
	if ground and not swimming and not kn.swim and climb <= 0. and hv.length() > .05: _edge( p )
	climb -= dt; if climb > 0. and ground: vy = 0.
	floor_snap_length = .45 if ground and not swimming and climb <= 0. else 0.; velocity = hv + Vector3( 0, vy, 0 ); move_and_slide(); ground = is_on_floor() or p.y < gy + .03 or climb > 0.; fell_t = 0. if ground or swimming else fell_t + dt; var rv := get_real_velocity(); rv.y = 0.; if moving and rv.length() < top * .3:
		stuck_t += dt
	else: stuck_t = maxf( 0., stuck_t - dt * 2. )
	if global_position.y < Land.height( p.x, p.z ) - .4: global_position.y = Land.height( p.x, p.z )
	hv = hv.lerp( Vector3( rv.x, 0, rv.z ), .3 ); vel = hv; if hv.length() > .35: yaw = lerp_angle( yaw, atan2( hv.x, hv.z ), 1. - exp( -8. * dt ) )
	elif d < 5. and d > .4 and not busy(): var a := atan2( kp.x - p.x, kp.z - p.z ); if absf( wrapf( a - yaw, -PI, PI ) ) > 1.1: yaw = lerp_angle( yaw, a, 1. - exp( -2.6 * dt ) )
	rotation.y = yaw; crouching = k.crouching and d < 12. and wolf == Vector3.INF and not swimming and speed < ( 2.3 if crouching else 1.7 ); to_state( "swim" if swimming else "crouch" if crouching else "air" if fell_t > .16 else "move" ); rig.foot_w = lerpf( rig.foot_w, 0. if swimming or fell_t > .1 else 1., 1. - exp( -9. * dt ) )
	var lk: Vector3 = k.to_global( k.rig.face_x.origin + Vector3( 0, .06, 0 ) ) if wolf == Vector3.INF else wolf + Vector3( 0, .6, 0 ); if speed > 1.5: lk = p + hv.normalized() * 8. + Vector3( 0, 1.4, 0 )
	rig.look = rig.look.lerp( to_local( lk ), 1. - exp( -4. * dt ) ); rig.look_w = lerpf( rig.look_w, 0. if swimming else .8, 1. - exp( -4. * dt ) ); rig.effort = lerpf( rig.effort, clampf( speed / 7., 0., .8 ), 1. - exp( -.6 * dt ) ); var lamp_want := night and not swimming and not ( busy() and act_name != "talk" ); lamp_on = move_toward( lamp_on, 1. if lamp_want else 0., dt * 2. ); lamp.visible = lamp_on > .3; lamp_l.light_energy = lamp_on * ( 1.5 + .12 * sin( now * 13. ) + .08 * sin( now * 29. ) ); fold = move_toward( fold, 1. if ( n.rain > .1 or n.wind > 12. ) and speed < .3 and lamp_on < .1 else 0., dt * 1.4 ); P( "stand/blend_amount", smoothstep( 0., 1., fold ) )
	_idle( dt, k, d ); locomotion( dt, hv, yaw ); tick( dt ); stir( dt, n, wl ); weather( dt, n.rain, n.sheltered( p ), wl, maxf( Skies.sun_v.y, 0. ) * ( 1. - n.storm ) ); if lamp_on < .01: rig.curl_w.r = .8; rig.curl.r = [ .22, .28, .34, .40, .12 ]
func did_swim() -> void: if not said.has( "swim" ): said.swim = 1; say( "It's freezing!", "" )
func _idle( dt: float, k: Knight, d: float ) -> void:
	idle_t -= dt * ( 1. if speed < .3 else .15 ); near_fire = false; for f: Dictionary in n.fires: if f.node.want > 0. and f.at.distance_to( global_position ) < 3.4: near_fire = true
	if speed > .6: idle_t = maxf( idle_t, 3. )
	if busy() and act_whole: idle_t = maxf( idle_t, 5. )  # a while of nothing between one thing and the next
	if ( hush or kn.film ) and busy() and act_name in [ "gather", "plant", "dance", "warm" ]: stop_act( .4 ); act_until = now  # up from the flowers when it gets serious
	if hush or kn.film: return  # nobody picks flowers in the middle of a talk
	if idle_t < 0. and speed < .3 and not swimming and fear < .3 and not busy():
		idle_t = randf_range( 7., 17. ); var o := []; if near_fire: o = [ "warm", "warm", "dance" ]
		elif n.rain < .1 and lamp_on < .1 and Land.surface( global_position.x, global_position.z ) in [ "grass", "leaves" ]: o = [ "gather", "plant", "", "" ]
		elif n.rain < .1 and n.storm < .3: o = [ "dance", "", "" ]
		var c: String = o.pick_random() if o else ""; if c != "": act( c, 1., false, .35, .5 )
	if line_t < 0. and d < 7. and speed < 1.2:
		var w := ""; if n.rain > .15 and not said.has( "rain" ): w = "rain"; say( "Here comes the rain.", "" )
		elif n.storm > .85 and not said.has( "storm" ): w = "storm"; say( "That's no weather to be out in.", "" )
		elif n.skies.hour > 19. and not said.has( "night" ): w = "night"; say( "It's getting dark. I'll light the lantern.", "" )
		elif k.soak > .7 and not said.has( "wet" ): w = "wet"; say( "You're dripping. All that steel, and you jump in a lake.", "no" )
		elif k.soot > .3 and not said.has( "soot" ): w = "soot"; say( "You're black with soot.", "" )
		elif randf() < .4: talk()
		else: line_t = 20.
		if w != "": said[ w ] = 1
# The burning wick behind the panes, and the warm air round it.
func _light() -> void:
	var q := PlaneMesh.new(); q.orientation = PlaneMesh.FACE_Z; q.size = Vector2( .62, 1. ); q.center_offset = Vector3( 0, .5, 0 ); q.subdivide_depth = 4; var fm := ShaderMaterial.new(); fm.shader = load( "res://shaders/flame.gdshader" ); fm.set_shader_parameter( "power", 1.6 ); fm.render_priority = 1; q.material = fm
	var f := MeshInstance3D.new(); f.mesh = q; f.scale = Vector3.ONE * .085; f.position.y = -.245; f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; lamp.add_child( f )
	var gq := QuadMesh.new(); gq.size = Vector2( .30, .30 ); var gm := StandardMaterial3D.new(); gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; gm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; gm.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; gm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; gm.no_depth_test = false; gm.cull_mode = BaseMaterial3D.CULL_DISABLED; gm.albedo_color = Color( 1., .50, .16 ) * .9
	var gr := Gradient.new(); gr.offsets = PackedFloat32Array( [ 0., .25, 1. ] ); gr.colors = PackedColorArray( [ Color( 1, .92, .7, 1. ), Color( .8, .6, .35, .45 ), Color( 0, 0, 0, 0 ) ] ); var gt := GradientTexture2D.new(); gt.gradient = gr; gt.fill = GradientTexture2D.FILL_RADIAL; gt.fill_from = Vector2( .5, .5 ); gt.fill_to = Vector2( .5, 0. ); gt.width = 64; gt.height = 64; gm.albedo_texture = gt; gq.material = gm
	var gi := MeshInstance3D.new(); gi.mesh = gq; gi.position.y = -.20; gi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; lamp.add_child( gi )
func _pane() -> ShaderMaterial: var m := Mats.pane( Vector3( 1., .84, .58 ), .8, .05 ); m.set_shader_parameter( "local", true ); m.set_shader_parameter( "glow", Vector3( .42, .19, .055 ) ); return m
func _edge( p: Vector3 ) -> void:  # nobody walks off a quay backwards while looking at her husband
	for i in 16:
		var v := Vector3( sin( i * TAU / 8. ), 0, cos( i * TAU / 8. ) ); var o := hv.dot( v ); if o <= .01: continue
		var r := p + v * .8; var h := Land.height( r.x, r.z ); if h > p.y - .75 or Land.calm( r.x, r.z ) - h < .8: continue
		var pl := n.ray( r + Vector3( 0, .9, 0 ), r - Vector3( 0, .75, 0 ), 1, [ get_rid(), kn.k.get_rid() ] ); if pl and str( pl.get( "mat", "" ) ) != "Water": continue  # planks over the water
		hv -= v * o
