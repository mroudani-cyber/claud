class_name Actor extends CharacterBody3D
# A person: body, clips, rig, springs, and what the weather does to them.
var who := "knight"; var model: Node3D; var sk: Skeleton3D; var rig: Rig; var tree: AnimationTree; var ap: AnimationPlayer; var bt: AnimationNodeBlendTree; var skins: Array[ MeshInstance3D ] = []; var sims: Array[ SpringBoneSimulator3D ] = []; var gait := {}
var afloat := 0.; var was_wet := false; const grav := { 5: .62, 8: .40, 7: .5 }; var gown_k := 1.7; var slip := Node3D.new(); var faced := 0.; var seen := Vector3.ZERO  # the air cloth and hair feel: dragged along by the body, so a run streams them a little and not flat
var yaw := 0.; var vel := Vector3.ZERO; var speed := 0.; var phase := 0.; var state := "move"; var crouching := false; var swimming := false; var airborne := false; var air_t := 0.; var act_until := 0.; var act_name := ""; var act_whole := false; var slot := 0; var now := 0.
var soak := 0.; var line := -99.; var mud := 0.; var soot := 0.; var breath := 0.; var cold := 0.; var acc := Vector3.ZERO; var last_v := Vector3.ZERO; var step_side := 0; var health := 100.; var dead := false; var sat := false
const LOOPS := [ "idle", "talk", "walk", "walkback", "jogback", "stroll", "jog", "sprint", "crouch", "sneak", "fall", "swim", "tread", "sitting", "sittalk", "folded", "guard", "shield", "chop", "pistol", "dance", "lantern", "lean", "carry" ]
const CROUCH := -.62  # the clip folds at the waist; a man in plate keeps his back up
signal stepped( foot: Vector3, hard: float )
func _init( w := "knight" ) -> void: who = w
func _ready() -> void:
	collision_layer = 2; collision_mask = 1 | 8; floor_max_angle = deg_to_rad( 50 ); floor_snap_length = .45; safe_margin = .02; var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = .34 if who == "knight" else .27; s.height = 1.86 if who == "knight" else 1.6; c.shape = s; cap = c; c.position.y = s.height * .5; add_child( c )
	model = load( "res://chars/%s.glb" % who ).instantiate(); add_child( model ); skins = Wardrobe.dress( model, who ); sk = model.find_children( "*", "Skeleton3D", true, false )[ 0 ]; ap = model.find_children( "*", "AnimationPlayer", true, false )[ 0 ]; gait = JSON.parse_string( FileAccess.get_file_as_string( "res://chars/%s.json" % who ) )
	for a in ap.get_animation_list(): ap.get_animation( a ).loop_mode = Animation.LOOP_LINEAR if String( a ) in LOOPS else Animation.LOOP_NONE
	_tree(); rig = Rig.new(); rig.look_w = .8; rig.look = Vector3( 0, 1.72 if who == "knight" else 1.5, 8 ); rig.curl_w = { r = .8, l = .8 }; rig.curl = { r = [ .22, .28, .34, .40, .12 ], l = [ .22, .28, .34, .40, .12 ] }; sk.add_child( rig ); rig.setup( sk ); rig.ground = _foot; _springs()
var cap: CollisionShape3D
func lie( on: bool ) -> void: var s: CapsuleShape3D = cap.shape; var h := 1.86 if who == "knight" else 1.6; s.height = .9 if on else h; cap.position.y = 1.2 if on else h * .5  # a swimmer is not a post
func clip( n: String ) -> AnimationNodeAnimation: var a := AnimationNodeAnimation.new(); a.animation = n; return a
func _tree() -> void:
	bt = AnimationNodeBlendTree.new(); var add := func( n: String, node: AnimationNode, L: Array ) -> void:
		bt.add_node( n, node ); for i in L.size(): bt.connect_node( n, i, L[ i ] )
	var b2 := func() -> AnimationNodeBlend2: var b := AnimationNodeBlend2.new(); b.sync = true; return b
	for n: String in [ "idle", "walk", "walkback", "jog", "jogback", "sprint", "crouch", "sneak", "fall", "swim", "tread", "sitting", "folded" ]: add.call( "c_" + n, clip( n ), [] )
	add.call( "run", b2.call(), [ "c_jog", "c_sprint" ] ); add.call( "fwd", b2.call(), [ "c_walk", "run" ] ); add.call( "back", b2.call(), [ "c_walkback", "c_jogback" ] ); add.call( "dir", b2.call(), [ "fwd", "back" ] ); add.call( "ts", AnimationNodeTimeScale.new(), [ "dir" ] ); add.call( "stand", b2.call(), [ "c_idle", "c_folded" ] ); add.call( "move", b2.call(), [ "stand", "ts" ] )
	add.call( "cts", AnimationNodeTimeScale.new(), [ "c_sneak" ] ); add.call( "low", b2.call(), [ "c_crouch", "cts" ] ); add.call( "sts", AnimationNodeTimeScale.new(), [ "c_swim" ] ); add.call( "wet", b2.call(), [ "c_tread", "sts" ] )
	var tr := AnimationNodeTransition.new(); tr.xfade_time = .24
	for i in 5: tr.add_input( [ "move", "crouch", "air", "swim", "sit" ][ i ] ); tr.set_input_reset( i, false )
	add.call( "base", tr, [ "move", "low", "c_fall", "wet", "c_sitting" ] ); var last := "base"; var flt := []; var an := ap.get_animation( "idle" )
	for t in an.get_track_count():
		var p := an.track_get_path( t ); var bn := String( p.get_concatenated_subnames() )
		if not ( bn in [ "pelvis", "Root" ] or bn.begins_with( "thigh" ) or bn.begins_with( "calf" ) or bn.begins_with( "foot" ) or bn.begins_with( "ball" ) ): flt.append( p )
	for i in 3:
		var o := AnimationNodeOneShot.new(); o.sync = true; o.fadein_time = .10; o.fadeout_time = .28; for p: NodePath in flt: o.set_filter_path( p, true )
		add.call( "a%d" % i, clip( "interact" ), [] ); add.call( "t%d" % i, AnimationNodeTimeScale.new(), [ "a%d" % i ] ); add.call( "o%d" % i, o, [ last, "t%d" % i ] ); last = "o%d" % i
	bt.connect_node( "output", 0, last ); tree = AnimationTree.new(); tree.tree_root = bt; model.add_child( tree ); tree.anim_player = tree.get_path_to( ap ); tree.active = true; tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; tree.set( "parameters/base/transition_request", "move" )
func has_clip( n: String ) -> bool: return ap.has_animation( n )
func act( n: String, rate := 1., upper := false, fin := .10, fout := .28 ) -> float:  # play once over everything else; answers how long it lasts
	if not has_clip( n ): return 0.
	var old := slot; slot = ( slot + 1 ) % 3
	# later layers win: fade the older ones when a lower layer starts
	for i in 3: if i != slot and tree.get( "parameters/o%d/active" % i ): tree.set( "parameters/o%d/request" % i, AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT )
	old = old; var o: AnimationNodeOneShot = bt.get_node( "o%d" % slot ); o.fadein_time = fin; o.fadeout_time = fout; o.filter_enabled = upper; ( bt.get_node( "a%d" % slot ) as AnimationNodeAnimation ).animation = n; tree.set( "parameters/t%d/scale" % slot, rate ); tree.set( "parameters/o%d/request" % slot, AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE )
	# a clip that goes round has no end of its own: it is danced for a few rounds and then stopped by hand (tick)
	var L := ap.get_animation( n ).length / rate; act_round = n in LOOPS; if act_round: L *= ceilf( ( 5.6 if n == "dance" else 2.4 ) / L )
	act_until = now + L - fout * .5; act_name = n; act_whole = not upper; return L
func stop_act( quick := 0. ) -> void:
	for i in 3: if quick > 0.: ( bt.get_node( "o%d" % i ) as AnimationNodeOneShot ).fadeout_time = quick
	for i in 3: tree.set( "parameters/o%d/request" % i, AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT )
func busy() -> bool: return now < act_until
func to_state( s: String ) -> void: if s != state: state = s; tree.set( "parameters/base/transition_request", s )
func P( k: String, v: float ) -> void: tree.set( "parameters/" + k, v )
func locomotion( dt: float, v: Vector3, face: float ) -> void:  # v in the world; the body faces "face" and its legs turn toward where it goes
	var flat := Vector3( v.x, 0, v.z ); speed = flat.length(); var L := flat.rotated( Vector3.UP, -face ); var tw := 0.; var back := 0.
	if speed > .25: tw = atan2( L.x, L.z ); if absf( tw ) > 1.75: tw = wrapf( tw + PI, -PI, PI ); back = 1.
	rig.twist = lerp_angle( rig.twist, clampf( tw, -1.3, 1.3 ), 1. - exp( -9. * dt ) ); var cad := .74 + .095 * speed; var sw: float = gait.walk.speed * gait.walk.length; var sj: float = gait.jog.speed * gait.jog.length; var ss: float = gait.sprint.speed * gait.sprint.length; var stride := speed / cad; var a := clampf( ( stride - sw ) / ( sj - sw ), 0., 1. ); var run := smoothstep( 4.6, 7., speed ); var tot := lerpf( sw, lerpf( sj, ss, run ), a ); cad = speed / maxf( tot, .1 ); var m := smoothstep( .05, .7, speed )
	P( "fwd/blend_amount", a ); P( "back/blend_amount", a ); P( "run/blend_amount", run ); P( "dir/blend_amount", lerpf( tree.get( "parameters/dir/blend_amount" ), back, 1. - exp( -12. * dt ) ) ); P( "ts/scale", cad if speed > .05 else .0 ); P( "move/blend_amount", lerpf( tree.get( "parameters/move/blend_amount" ), m, 1. - exp( -10. * dt ) ) ); var sn: float = gait.sneak.speed * gait.sneak.length; P( "low/blend_amount", m ); P( "cts/scale", clampf( speed / sn, 0., 1.6 ) ); P( "wet/blend_amount", smoothstep( .2, 1.2, speed ) ); P( "sts/scale", clampf( .5 + speed * .35, .5, 1.5 ) )
	rig.spine_add.x = lerpf( rig.spine_add.x, -( .13 + .20 * smoothstep( 1., 6., speed ) ) if state == "move" and not busy() else CROUCH if state == "crouch" else 0., 1. - exp( -6. * dt ) )
	if state in [ "move", "crouch" ] and speed > .3:
		phase += ( cad if state == "move" else speed / sn ) * dt; var s := int( floor( phase * 2. ) )
		if s != step_side: step_side = s; stepped.emit( to_global( Vector3( .13 if s % 2 == 0 else -.13, 0, .12 ) ), clampf( speed / 6., .15, 1. ) * ( .4 if crouching else 1. ) )
	var A := ( vel - last_v ) / maxf( dt, .001 ); last_v = vel; acc = acc.lerp( A.limit_length( 25. ), 1. - exp( -7. * dt ) ); var la := acc.rotated( Vector3.UP, -face ); rig.lean = rig.lean.lerp( Vector2( clampf( -la.x * .012, -.16, .16 ), clampf( la.z * .010, -.10, .14 ) + ( .04 if speed > 5. else 0. ) ), 1. - exp( -8. * dt ) )
var climb := 0.; var nose := 0.; var nose_to := 0.; var sunk := false  # diving: which way the body points, up or down
func step_up( dt: float, hv: Vector3 ) -> void:  # roots, stairs and stones are stepped on, not walked into
	var x := global_transform; var d := hv.normalized() * maxf( hv.length() * dt, .06 ); if not test_move( x, d ): return
	var up := x.translated( Vector3( 0, .46, 0 ) ); if test_move( x, Vector3( 0, .46, 0 ) ) or test_move( up, d * 1.5 ): return
	var c := KinematicCollision3D.new(); if test_move( up.translated( d * 1.5 ), Vector3( 0, -.46, 0 ), c ): if c.get_normal().y > .7: var h := .46 + c.get_travel().y; if h > .03: global_position.y += h * ( 1. - exp( -22. * dt ) ) + .012; climb = .07  # and not pulled back down before the foot is over the edge
func _foot( p: Vector3 ) -> Array:  # height of the ground under a foot, relative to the body's own floor
	var w := to_global( p ); var y := Land.height( w.x, w.z ); var n: Vector3 = Land.normal( w.x, w.z ); var q := PhysicsRayQueryParameters3D.create( Vector3( w.x, global_position.y + .7, w.z ), Vector3( w.x, global_position.y - .6, w.z ), 1 ); var h: Dictionary = get_world_3d().direct_space_state.intersect_ray( q ) if is_inside_tree() else {}
	if h: y = h.position.y; n = h.normal
	return [ y - global_position.y, n.rotated( Vector3.UP, -rotation.y ) ]
func _springs() -> void:
	slip.top_level = true; add_child( slip ); slip.global_position = global_position; seen = global_position
	if who == "knight":
		var c := Wardrobe.springs( sk, [ "cape_0", "cape_1", "cape_2", "cape_3", "cape_4" ], .55, .42, .62, .035, slip ); sims.append( c )
		for q: String in [ "l", "r" ]: Wardrobe.capsule( c, "thigh_" + q, .155, .5, Vector3( 0, .22, 0 ) ); Wardrobe.capsule( c, "calf_" + q, .115, .5, Vector3( 0, .2, 0 ) ); Wardrobe.capsule( c, "upperarm_" + q, .09, .3, Vector3( 0, .12, 0 ) )
		Wardrobe.capsule( c, "pelvis", .295, .66, Vector3( 0, -.05, 0 ), Vector3.RIGHT ); Wardrobe.capsule( c, "spine_02", .20, .46, Vector3( 0, .04, -.0 ), Vector3.RIGHT )
	else:
		var L := []; for i in 8: L.append( "skirt_%d" % i )
		var c := Wardrobe.springs( sk, L, 1.7, .45, .40, .02, slip ); sims.append( c )
		for q: String in [ "l", "r" ]: Wardrobe.capsule( c, "thigh_" + q, .070, .40, Vector3( 0, .2, 0 ) ); Wardrobe.capsule( c, "calf_" + q, .055, .40, Vector3( 0, .2, 0 ) )
		var H := []; for i in 7: H.append( "hair_%d" % i )
		var h := Wardrobe.springs( sk, H, .7, .4, .5, .012, slip ); sims.append( h ); Wardrobe.capsule( h, "spine_03", .115, .34, Vector3( 0, .17, .01 ), Vector3.RIGHT ); Wardrobe.capsule( h, "neck_01", .055, .2, Vector3( 0, .06, 0 ) ); Wardrobe.capsule( h, "head", .088, .2, Vector3( 0, .085, -.005 ) )
		for q: String in [ "l", "r" ]: Wardrobe.capsule( h, "upperarm_" + q, .06, .26, Vector3( 0, .06, 0 ) )
		var b := SpringBoneSimulator3D.new(); sk.add_child( b ); b.setting_count = 2
		for i in 2: var n: String = "breast_" + [ "l", "r" ][ i ]; b.set_root_bone_name( i, n ); b.set_end_bone_name( i, n ); b.set_extend_end_bone( i, true ); b.set_end_bone_length( i, .1 ); b.set_stiffness( i, 5. ); b.set_drag( i, .5 ); b.set_gravity( i, 0. )
		sims.append( b )
func weather( dt: float, rain: float, sheltered: float, wl: float, sun: float ) -> void:
	soak = clampf( soak + ( rain * ( 1. - sheltered ) * .16 - ( .012 + sun * .02 ) * ( 1. - rain ) ) * dt, 0., 1. ); var y := global_position.y
	if wl > y + .03: line = maxf( line, wl ) if line > -50. else wl; mud = maxf( 0., mud - dt * .5 ); soot = maxf( 0., soot - dt * .3 ) if wl > y + 1. else soot
	elif line > -50.: line -= dt * ( .012 + sun * .02 ); if line < y - .1: line = -99.
	var up_ := 0.
	if swimming and wl > -50.: var hy := rig.g( "head" ).origin.y; var tall := clampf( ( hy - rig.g( "pelvis" ).origin.y ) / .5, 0., 1. ); up_ = clampf( lerpf( -.01, .15, tall ) + wl - y - hy, 0., 2. )
	afloat = lerpf( afloat, up_, 1. - exp( -( 5. if swimming else 11. ) * dt ) ); if not swimming: afloat = minf( afloat, maxf( wl - y - .25, 0. ) )  # out of the water nothing holds a body up
	if sunk: up_ = 0.; afloat = lerpf( afloat, 0., 1. - exp( -3. * dt ) )
	nose = lerpf( nose, nose_to if swimming else 0., 1. - exp( -4. * dt ) ); var B_ := Basis( Vector3( 1, 0, 0 ), -nose ); var pv := Vector3( 0, 1.25, 0 ); model.transform = Transform3D( B_, pv - B_ * pv + Vector3( 0, afloat if afloat > .002 else 0., 0 ) ) if absf( nose ) > .003 else Transform3D( Basis(), Vector3( 0, afloat if afloat > .002 else 0., 0 ) )
	if swimming != was_wet:
		was_wet = swimming
		for s in sims:
			for i in s.setting_count: if s.setting_count > 2: s.set_gravity( i, .03 if swimming else grav[ s.setting_count ] ); s.set_drag( i, .8 if swimming else .43 )
	for i in skins: i.set_instance_shader_parameter( "soak", Vector4( soak, line, mud, soot ) )
	var w := Vector4( Land.wind_v.x, Land.wind_v.y, Land.wind_v.length(), 0 ); var f := Vector3( w.x, 0, w.y ).rotated( Vector3.UP, -rotation.y ) * ( .035 + .02 * sin( now * 2.3 ) + .015 * sin( now * 5.1 ) ) * .55
	if who == "wife":
		rig.bench = move_toward( rig.bench, 1. if state == "sit" else 0., dt * 3. ); var firm := lerpf( 1.7, 7., maxf( smoothstep( .6, 3.6, speed ), rig.bench ) )  # striding legs carry the skirt with them
		if absf( firm - gown_k ) > .2:
			gown_k = firm; for i in 8: sims[ 0 ].set_stiffness( i, firm )
	f.x *= .3; f.z *= .25 if f.z > 0. else 1.; f = f.limit_length( .34 )  # broadside wind presses cloth on the body more than it carries it off
	for s in sims: s.external_force = f if s.setting_count > 2 else Vector3.ZERO
# ---- the body in water and in grass: legs, trunk and hands each push what is really round them
var part_ := {}; var spray_t := 0.
func stir( dt: float, n: Node3D, wl: float ) -> void:
	if dt <= 0.: return
	var X := sk.global_transform; var id := 10 if who == "knight" else 40; var big := 1. if who == "knight" else .85; var deep := wl - global_position.y; spray_t -= dt
	if deep < -.4 or wl < -100.:
		if not airborne and not n.hero == null: n.core.grass_body( global_position.x, global_position.z, .62 if who == "knight" else .60, vel.x, vel.z, clampf( dt * ( 2. + speed * 3. ), 0., 1. ) )
		if part_.is_empty(): return
	var L := []; var hip: Vector3 = X * rig.g( "pelvis" ).origin; var chest: Vector3 = X * rig.g( "spine_03" ).origin
	var hd: Vector3 = X * rig.g( "head" ).origin; if swimming: L = [ [ chest, .19 * big, .40 * smoothstep( .75, .2, wl - chest.y ) ], [ hip, .17 * big, .30 * smoothstep( .75, .2, wl - hip.y ) ], [ hd, .10, .12 * smoothstep( .6, .1, wl - hd.y ) ] ]
	else:
		if wl > hip.y: L.append( [ hip.lerp( chest, clampf( ( wl - hip.y ) / maxf( chest.y - hip.y, .05 ), 0., 1. ) ), .22 * big, minf( wl - hip.y + .35, .8 ) ] )
		else: L.append( [ hip, .2, 0. ] )
	for s: String in [ "l", "r" ]:
		var f: Vector3 = X * rig.g( "foot_" + s ).origin; var c: Vector3 = X * rig.g( "calf_" + s ).origin; var t: Vector3 = X * rig.g( "thigh_" + s ).origin; var q := f; var r := .085 * big; f.y -= .08
		if wl > c.y: q = c.lerp( t, clampf( ( wl - c.y ) / maxf( absf( t.y - c.y ), .05 ), 0., 1. ) ); r = .115 * big
		elif wl > f.y: q = f.lerp( c, clampf( ( wl - f.y ) / maxf( absf( c.y - f.y ), .05 ), 0., 1. ) )
		L.append( [ q, r, clampf( wl - f.y, 0., .8 ) * ( smoothstep( .8, .25, wl - q.y ) if swimming else 1. ) if wl > f.y else 0. ] ); var h: Vector3 = X * rig.g( "hand_" + s ).origin; L.append( [ h, .07 * big, clampf( wl - h.y + .05, 0., .3 ) if absf( wl - h.y ) < .35 else 0. ] )
	for i in L.size():
		var q: Vector3 = L[ i ][ 0 ]; var sub: float = L[ i ][ 2 ]; var o: Array = part_.get( i, [ q, 0., Vector3.ZERO ] ); var v: Vector3 = ( q - o[ 0 ] ) / dt; if v.length() > 14.: v = Vector3.ZERO
		v = ( o[ 2 ] as Vector3 ).lerp( v, .6 ); n.core.water_body( id + i, q.x, q.z, L[ i ][ 1 ], sub, v.x, v.z ); var flat := Vector2( v.x, v.z ).length()
		if sub > .01 and o[ 1 ] <= .01 and v.y < -.7: n.fx.kick_up( Vector3( q.x, wl, q.z ), Vector3( v.x * .35, 1.1 - v.y * .35, v.z * .35 ), clampf( -v.y * .3, .25, 1. ) )  # goes in
		elif sub > .02 and flat > 1.5 and spray_t <= 0. and L[ i ][ 1 ] > .08: spray_t = .055; n.fx.kick_up( Vector3( q.x, wl, q.z ) + Vector3( v.x, 0, v.z ).normalized() * L[ i ][ 1 ], Vector3( v.x * .42, .5 + flat * .34, v.z * .42 ), clampf( ( flat - 1.2 ) * .30, .15, 1. ) )  # ploughs through
		elif sub <= .01 and o[ 1 ] > .01 and v.y > .5: n.fx.kick_up( Vector3( q.x, wl + .05, q.z ), Vector3( v.x * .5, v.y * .5, v.z * .5 ), .25 )  # comes out dripping
		part_[ i ] = [ q, sub, v ]
	if deep < -.6: part_.clear()
var act_round := false; var leg_q := Quaternion(); var stiff_t := 0.; var thaws := 0
func _thaw( dt: float ) -> void:  # legs that stand still under a moving body: whatever holds them lets go
	if speed < .8 or swimming or airborne or state == "sit" or ( busy() and act_whole ): stiff_t = 0.; return
	var q := sk.get_bone_pose_rotation( rig.B.calf_l ); stiff_t = stiff_t + dt if q.angle_to( leg_q ) < .3 * dt else 0.; leg_q = q
	if stiff_t > .20:
		stiff_t = -.4; thaws += 1; tree.active = false; tree.active = true
		for i in 3: tree.set( "parameters/o%d/request" % i, AnimationNodeOneShot.ONE_SHOT_REQUEST_ABORT )
func tick( dt: float ) -> void:
	now += dt; var d := global_position - seen; seen = global_position
	if d.length() > 1.5:
		slip.global_position = seen; for s in sims: s.reset()
	else:
		slip.global_position += d * Vector3( .78, .70, .78 ); var q := Basis( Vector3.UP, wrapf( rotation.y - faced, -PI, PI ) * .82 ); slip.global_transform = Transform3D( q * slip.global_basis, seen + q * ( slip.global_position - seen ) )
	faced = rotation.y
	if act_round and not busy(): act_round = false; stop_act()
	tree.advance( dt ); _thaw( dt )
