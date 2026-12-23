class_name Horde extends Node3D
# The Ashen: who is left in the City. A fever made for the war burns them from inside; they sleep standing, wake to noise and light, and come. Bodies by infected.py.
static var me: Horde
const KIND := {  # life, walk, run, reach, harm, height, how deaf 0..1
	jacket = [ 62., .85, 2.3, 1.45, 11., 1.72, 0. ], suit = [ 58., .80, 2.4, 1.45, 11., 1.84, 0. ], shirt = [ 46., 1.0, 5.1, 1.45, 9., 1.64, 0. ], skirt = [ 40., .90, 3.6, 1.35, 7., 1.58, 0. ], brute = [ 430., 1.05, 4.6, 2.35, 30., 2.30, .3 ] }
const LIFT := { jacket = 5.5, suit = 6., shirt = 5., skirt = 5., brute = 1.1 }
static var mats := {}; static var scenes := {}
var n: Nature; var pl: Player; var L: Array[ Ashen ] = []; var tick_ := 0.; var job := -1; var crowd := 1.; var town := true; var felled := 0; var most := 12; var quiet_t := 0.; var noises: Array = []; var i_ := 0; var alarm := 0.
class Ashen extends CharacterBody3D:
	var kind := "jacket"; var h: Horde; var K: Array; var sk: Skeleton3D; var mi: MeshInstance3D; var ap: AnimationPlayer; var hp := 60.; var state := "sleep"; var t := 0.; var yaw := 0.; var spd := 0.; var clock := randf() * 9.; var dead := false; var heat := .3; var cold := 0.; var clip := ""; var lag := 0.; var strike := -1.; var hitted := false; var to := Vector3.ZERO; var seen := 0.; var call_t := randf_range( 2., 9. ); var fall := 0.; var stag := 0.; var head := -1; var step_t := 0.; var vy := 0.; var story := false; var last := Vector3.ZERO; var stuck := 0.; var side := 1.; var blood := randf(); var rate := 1.; var knock := Vector3.ZERO; var turn := 1.; var tag := ""
	func play( c: String, blend := .22, r := 1. ) -> void:
		rate = r; if c == clip and not c in [ "claw", "hook", "hit", "hithead", "knock", "smash" ]: return
		clip = c; ap.play( c, blend ); if c in [ "claw", "hook", "hit", "hithead", "knock" ]: ap.seek( 0., false )
	func look() -> void: mi.set_instance_shader_parameter( "who", Vector4( turn, heat, blood, cold ) )
	func hurt( E: float, p: Vector3, dir: Vector3 ) -> void:
		if dead: return
		var a := clampf( sqrt( E ) * 2.1, 16., 120. ); var hy := ( sk.global_transform * sk.get_bone_global_pose( head ) ).origin + Vector3( 0, .10, 0 ); var skull := p.distance_to( hy ) < ( .27 if kind != "brute" else .36 ); a *= ( 2.7 if skull else 1. ) * ( .42 if kind == "brute" and not skull else 1. ); hp -= a; heat = minf( 1., heat + .25 ); blood = minf( 1., blood + .15 )
		h.n.fx.puff( "ember", p, -dir + Vector3( 0, .4, 0 ), .8 ); h.n.fx.puff( "ash", p, -dir, .8 ); Sound.play( "ash_hit", p, -4., 1. if kind != "brute" else .72 )
		if state in [ "sleep", "wander", "eat" ]: h.wake( self )
		if hp <= 0.: die( dir, a, skull ); return
		stag += a; var most_ := 15. if kind != "brute" else 130.
		if stag > most_ and strike < .0 or stag > most_ * 2.4:
			stag = 0.; strike = -1.; if a > 60. and kind != "brute" or stag > most_ * 3.: state = "down"; t = 0.; knock = Vector3( dir.x, 0, dir.z ).normalized() * 3.; play( "knock", .06 )
			else: state = "reel"; t = 0.; knock = Vector3( dir.x, 0, dir.z ).normalized() * 1.1; play( "hithead" if skull else "hit", .05, 1.15 )
	func die( dir: Vector3, a: float, skull: bool ) -> void:
		dead = true; state = "dead"; t = 0.; collision_layer = 0; strike = -1.; h.felled += 1; Sound.play( "ash_die", global_position + Vector3( 0, 1.4, 0 ), -2., 1. if kind != "brute" else .7 ); knock = Vector3( dir.x, 0, dir.z ).normalized() * clampf( a / 40., .4, 3. )
		if skull and a > 55. and kind != "brute":  # a skull of ash does not hold
			var q := ( sk.global_transform * sk.get_bone_global_pose( head ) ).origin + Vector3( 0, .12, 0 ); sk.set_bone_pose_scale( head, Vector3.ONE * .001 ); h.n.fx.puff( "ash", q, Vector3.UP + dir * .6, 2.2 ); h.n.fx.puff( "ember", q, Vector3.UP + dir, 2. )
		play( "death" if randf() < .6 or kind == "brute" else "knock", .10, 1.15 ); h.fell.emit( self )
signal fell( who: Ashen )
static func material( nm: String, mn: String ) -> ShaderMaterial:
	var key := nm + mn; if mats.has( key ): return mats[ key ]
	var m := ShaderMaterial.new(); m.shader = load( "res://shaders/ashen.gdshader" ); m.set_shader_parameter( "kind", { skin = 0, cloth = 1, shoe = 2, hair = 3 }.get( mn, 4 ) ); m.set_shader_parameter( "crack", load( "res://infected/crack.png" ) ); m.set_shader_parameter( "lift", LIFT[ nm ] if mn in [ "cloth", "shoe" ] else 9. if nm == "suit" and mn == "skin" else 1. )
	if mn == "cloth": m.set_shader_parameter( "dye", { suit = .9, jacket = .62, shirt = .75, skirt = .7, brute = .5 }.get( nm, 0. ) )
	var f := "res://infected/%s_%s.webp" % [ nm, mn ]; if ResourceLoader.exists( f ): m.set_shader_parameter( "tc", load( f ) )
	f = "res://infected/%s_cloth_n.webp" % nm; if mn == "cloth" and ResourceLoader.exists( f ): m.set_shader_parameter( "tn", load( f ) ); m.set_shader_parameter( "bumped", true )
	mats[ key ] = m; return m
func _ready() -> void: me = self
func build( n__: Nature, p: Player, q: Dictionary ) -> void:
	n = n__; pl = p; quality( q ); pl.did.connect( _did ); if not Town.on: return
	var T := Game.me.town.things; var stop := PackedByteArray(); var dims := PackedFloat32Array()
	for t: Dictionary in T.info: stop.append( 1 if t.solid in [ "car", "mesh", "box" ] or t.set == "cars" else 0 ); dims.append( t.mesh[ 0 ][ 4 ][ 0 ] / 2. ); dims.append( t.mesh[ 0 ][ 4 ][ 2 ] / 2. )
	Land.core.horde_solid( stop, dims )
func quality( q: Dictionary ) -> void: most = [ 7, 12, 18, 24 ][ q.tier ]
func spawn( k: String, at: Vector3, yaw := randf() * TAU, state := "sleep" ) -> Ashen:
	if not scenes.has( k ): scenes[ k ] = load( "res://infected/%s.glb" % k )
	var a := Ashen.new(); a.kind = k; a.h = self; a.K = KIND[ k ]; a.hp = a.K[ 0 ] * randf_range( .85, 1.15 ); a.yaw = yaw; a.turn = randf(); a.state = state; a.collision_layer = 16; a.collision_mask = 1; a.set_meta( "beast", a ); a.set_meta( "mat", "Ash" ); a.floor_max_angle = 1.
	var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = .27 if k != "brute" else .48; s.height = a.K[ 5 ]; c.shape = s; c.position.y = a.K[ 5 ] * .5 + .02; a.add_child( c )
	var o: Node3D = scenes[ k ].instantiate(); a.add_child( o ); a.sk = o.find_children( "*", "Skeleton3D" )[ 0 ]; a.mi = o.find_children( "*", "MeshInstance3D" )[ 0 ]; a.ap = o.find_children( "*", "AnimationPlayer" )[ 0 ]; a.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; a.head = a.sk.find_bone( "head" )
	for i in a.mi.mesh.get_surface_count(): a.mi.set_surface_override_material( i, material( k, ( a.mi.mesh.surface_get_material( i ) as Material ).resource_name ) )
	for c_: String in [ "idle", "walk", "run", "trot", "smash", "crouch" ]: if a.ap.has_animation( c_ ): a.ap.get_animation( c_ ).loop_mode = Animation.LOOP_LINEAR
	a.mi.extra_cull_margin = .6; add_child( a ); a.global_position = Vector3( at.x, Land.height( at.x, at.z ) if at.y < -900. or Land.height( at.x, at.z ) > at.y else at.y, at.z ); a.rotation.y = yaw; a.scale = Vector3.ONE; o.scale *= randf_range( .95, 1.05 ); a.last = a.global_position; a.play( "idle", 0. ); a.ap.advance( randf() * 3. ); a.look(); L.append( a ); return a
func clear( all := true ) -> void:
	for a in L.duplicate(): if all or not a.story: L.erase( a ); a.queue_free()
func alive() -> int: return L.filter( func( a: Ashen ) -> bool: return not a.dead ).size()
func near( p: Vector3, r: float ) -> int: return L.filter( func( a: Ashen ) -> bool: return not a.dead and a.global_position.distance_to( p ) < r ).size()
# ---- what they hear and see
func _did( w: String ) -> void:
	if w == "shoot": hear( pl.k.global_position, 85. )
	elif w.begins_with( "cut_" ) and w != "cut_Fur": hear( pl.k.global_position, 16. )
	elif w.begins_with( "shot_" ): pass
func hear( p: Vector3, r: float ) -> void:
	for a in L: if not a.dead and a.global_position.distance_to( p ) < r * ( 1. - a.K[ 6 ] ) and a.state in [ "sleep", "wander", "eat", "search" ]: a.to = p; if a.state != "search": a.state = "search"; a.t = -randf_range( .1, .9 ); a.seen = 0.
func wake( a: Ashen, call := true ) -> void:
	if a.dead or a.state in [ "hunt", "scream", "claw", "still", "come" ]: return
	a.state = "hunt"; a.t = 0.; a.seen = 6.; if call: for b in L: if b != a and not b.dead and b.global_position.distance_to( a.global_position ) < 13. and b.state in [ "sleep", "wander", "eat", "search" ]: b.state = "search"; b.to = pl.k.global_position; b.t = -randf_range( .2, 1.2 )
	if a.kind == "skirt" and call and alarm <= 0.: a.state = "scream"; a.t = 0.; a.play( "hithead", .15, .45 ); Sound.play( "ash_scream", a.global_position + Vector3( 0, 1.5, 0 ), 6., 1., 30. ); alarm = 25.; hear( a.global_position, 95. )
	elif randf() < .7: Sound.play( "ash_roar" if a.kind == "brute" else "ash_call", a.global_position + Vector3( 0, 1.5, 0 ), 2. if a.kind == "brute" else -3., 1., 14. )
func follow( dt: float ) -> void:
	var hero := pl.k.global_position; var eye := pl.cam.global_position; tick_ -= dt; alarm -= dt; var F := -pl.cam.global_basis.z
	if job >= 0 and WorkerThreadPool.is_task_completed( job ): WorkerThreadPool.wait_for_task_completion( job ); job = -1; Land.core.horde_take()
	if tick_ <= 0. and job < 0 and ( L.size() or Town.inside( hero ) ): tick_ = .45; job = WorkerThreadPool.add_task( func() -> void: Land.core.horde_work( hero ) )
	_people( dt, hero, eye, F ); i_ += 1
	for j in range( L.size() - 1, -1, -1 ):
		var a := L[ j ]; var d := a.global_position.distance_to( eye ); a.lag += dt; var every := 1 if d < 26. else 2 if d < 55. else 4; if ( j + i_ ) % every: continue
		var q := a.lag; a.lag = 0.; _live( a, minf( q, .4 ), hero, d ); a.mi.visible = d < 170.; if a.mi.visible: a.ap.advance( q * a.rate )
		if ( a.dead and a.t > 9. and ( d > 45. or ( a.global_position - eye ).dot( F ) < 0. ) ) or not a.story and d > 175.: L.remove_at( j ); a.queue_free()
func _people( dt: float, hero: Vector3, eye: Vector3, F: Vector3 ) -> void:  # the streets are never empty for long, and nobody appears before his eyes
	if not town or not Town.inside( hero ) or pl.title or pl.film: return
	quiet_t -= dt; if quiet_t > 0.: return
	quiet_t = .5; var have := alive()
	var night: bool = Game.me.skies.hour < 6.2 or Game.me.skies.hour > 19.5; if have >= int( most * crowd * ( 1.15 if night else .8 ) ): return
	for tr in 6:
		var an := randf() * TAU; var r := randf_range( 34., 92. ); var p := hero + Vector3( sin( an ) * r, 0, cos( an ) * r ); if not Land.core.horde_open( p.x, p.z ): continue
		var w: Vector3 = Land.core.horde_way( p.x, p.z ); if w.y < 30. or w.y > 190. or p.x > -650. and p.x < -370. and p.z > -2420. and p.z < -2090.: continue
		p.y = Land.height( p.x, p.z ); var to := p + Vector3( 0, 1.5, 0 ) - eye; if to.normalized().dot( F ) > .55 and to.length() < 120. and get_world_3d().direct_space_state.intersect_ray( PhysicsRayQueryParameters3D.create( eye, p + Vector3( 0, 1.5, 0 ), 1 ) ).is_empty() and to.length() < 80.: continue
		var k: String = [ "jacket", "suit", "jacket", "suit", "shirt", "skirt" ][ randi() % 6 ]; var g := randi_range( 1, 4 ) if randf() < .5 else 1; var y0 := randf() * TAU
		for q in g: var o := p + Vector3( randf_range( -3, 3 ), 0, randf_range( -3, 3 ) ); if Land.core.horde_open( o.x, o.z ): o.y = Land.height( o.x, o.z ); var b := spawn( k if q == 0 else [ "jacket", "suit", "shirt", "skirt" ][ randi() % 4 ], o, y0 + randf_range( -1, 1 ), "sleep" if randf() < ( .7 if not night else .35 ) else "wander" ); b.to = o
		return
func sees( a: Ashen, hero: Vector3, d: float ) -> bool:
	var night: bool = Game.me.skies.hour < 6.2 or Game.me.skies.hour > 19.5; var far := ( 30. if a.state != "sleep" else 8. ) * ( .5 if pl.k.crouching else 1. ) * ( .6 if night and not ( pl.k.mode == "torch" and pl.torch_lit ) else 1.2 if night else 1. ) * ( 1. + minf( pl.hv.length(), 6. ) * .06 ); if d > far: return false
	var v := hero - a.global_position; if d > 3.2 and Vector3( sin( a.yaw ), 0, cos( a.yaw ) ).dot( Vector3( v.x, 0, v.z ).normalized() ) < .25: return false
	return get_world_3d().direct_space_state.intersect_ray( PhysicsRayQueryParameters3D.create( a.global_position + Vector3( 0, a.K[ 5 ] * .9, 0 ), hero + Vector3( 0, 1.2, 0 ), 1 ) ).is_empty()
func _live( a: Ashen, dt: float, hero: Vector3, d_eye: float ) -> void:
	a.t += dt; a.clock -= dt; a.stag = maxf( 0., a.stag - dt * 9. ); var p := a.global_position; var v := hero - p; v.y = 0.; var d := v.length(); var K := a.K; var want := 0.; var dir := Vector3.ZERO; var hot := .28
	if a.dead:
		a.cold = minf( 1., a.cold + dt * .22 ); a.heat = maxf( 0., a.heat - dt * .3 ); a.knock *= exp( -5. * dt ); a.global_position += a.knock * dt; a.global_position.y = lerpf( a.global_position.y, Land.height( p.x, p.z ), 1. - exp( -8. * dt ) ) if absf( Land.height( p.x, p.z ) - p.y ) < 3. else p.y; if a.cold < 1.: a.look()
		return
	var down: bool = pl.k.dead or pl.frozen
	if a.clock <= 0.:
		a.clock = randf_range( .16, .28 ); if a.state in [ "sleep", "wander", "eat", "search" ] and not down and sees( a, hero, d ): wake( a )
		elif a.state == "hunt": a.seen = 6. if sees( a, hero, d ) or d < 5. else a.seen - .22
		if a.state in [ "sleep", "wander", "eat" ] and d < 14. and pl.hv.length() > 3.2 and randf() < .10: a.state = "search"; a.to = hero; a.t = -.3
	a.call_t -= dt; if a.call_t < 0.: a.call_t = randf_range( 5., 17. ) * ( .5 if a.state == "hunt" else 1. ); if d < 45.: Sound.play( "ash_breath" if a.state != "hunt" else "ash_call", p + Vector3( 0, 1.5, 0 ), -9. if a.state != "hunt" else -6., 1. if a.kind != "brute" else .7 )
	match a.state:
		"still": a.play( a.clip if a.clip in [ "crouch", "idle" ] else "idle", .4, .5 ); hot = a.heat
		"come": var v2 := a.to - p; v2.y = 0.; hot = .2; if v2.length() > 1.2: dir = v2.normalized(); want = .62
		"sleep": a.play( "idle", .4, .55 ); if a.t > 22. and randf() < dt * .05: a.state = "wander"; a.to = p + Vector3( randf_range( -14, 14 ), 0, randf_range( -14, 14 ) ); a.t = 0.
		"wander", "search":
			var w := a.to - p; w.y = 0.; hot = .30 if a.state == "wander" else .55
			if a.t < 0.: a.play( "idle", .3 ); a.yaw = lerp_angle( a.yaw, atan2( w.x, w.z ), 1. - exp( -2.5 * dt ) )
			elif w.length() < 1.6 or a.t > 45.:
				a.play( "idle", .3 )
				if a.t > 5. or a.state == "wander": a.state = "sleep"; a.t = 0.
			else: dir = _way( a, w, 1.e9 if a.state == "wander" else a.to.distance_to( hero ) ); want = K[ 1 ] if a.state == "wander" else lerpf( K[ 1 ], K[ 2 ], .35 )
		"scream": a.yaw = lerp_angle( a.yaw, atan2( v.x, v.z ), 1. - exp( -6. * dt ) ); hot = 1.; if a.t > 1.9: a.state = "hunt"; a.t = 0.
		"reel": hot = .8; if a.t > .62: a.state = "hunt"; a.t = 0.; a.seen = 6.
		"down": hot = .7; if a.t > 1.6: a.state = "up"; a.t = 0.; a.play( "rise", .25, 1.5 )
		"up": if a.t > 1.5: a.state = "hunt"; a.t = 0.; a.seen = 6.
		"charge":
			hot = 1.; want = 6.4; dir = a.to; a.play( "run", .15, 1.1 ); if d < 2.0 and dir.dot( v.normalized() ) > .3 and not a.hitted: a.hitted = true; pl.harm( 26., -dir ); pl.hv += dir * 8.; n.shake = 1.; Sound.play( "ash_slam", p, 2. )
			if a.t > 1.7 or a.stuck > .25: a.state = "reel"; a.t = 0.; a.play( "hit", .1, .8 ); if a.stuck > .25: n.shake = maxf( n.shake, .6 ); Sound.play( "ash_slam", p, 0. ); n.fx.puff( "dust", p + dir + Vector3.UP, -dir, 2.5 )
		"hunt":
			hot = 1.; if down: a.state = "wander"; a.to = p + v.normalized() * -9.; a.t = 0.
			elif a.seen < -8.: a.state = "search"; a.to = hero; a.t = 0.
			if a.strike >= 0.:
				a.strike += dt; a.yaw = lerp_angle( a.yaw, atan2( v.x, v.z ), 1. - exp( -( 6. if a.strike < .35 else 1.2 ) * dt ) ); var at := .50 if a.kind != "brute" else .72
				if a.strike >= at and not a.hitted:
					a.hitted = true; var f := Vector3( sin( a.yaw ), 0, cos( a.yaw ) ); Sound.play( "swing", p + Vector3( 0, 1.3, 0 ), -8., .8 ); if a.kind == "brute": Sound.play( "ash_slam", p + f, 0. ); n.shake = maxf( n.shake, .5 * smoothstep( 14., 2., d ) ); n.fx.puff( "dust", p + f * 1.4, Vector3.UP, 2. )
					if d < K[ 3 ] + .25 and f.dot( v.normalized() ) > .35 and absf( hero.y - p.y ) < 1.6: pl.harm( K[ 4 ] * randf_range( .8, 1.2 ), -v.normalized() ); if a.kind == "brute": pl.hv += v.normalized() * 6.
				if a.strike > ( 1.05 if a.kind != "brute" else 1.5 ): a.strike = -1.; a.t = 0.
			elif d < K[ 3 ] and absf( hero.y - p.y ) < 1.7 and ( a.kind == "brute" or L.filter( func( b: Ashen ) -> bool: return b.strike >= 0. ).size() < 3 ) and a.t > ( .25 if a.kind != "brute" else .8 ): a.strike = 0.; a.hitted = false; a.play( "smash" if a.kind == "brute" else "claw" if randf() < .65 else "hook", .12, 1.25 if a.kind != "brute" else 1.1 ); Sound.play( "ash_call", p + Vector3( 0, 1.5, 0 ), -5., 1.15 if a.kind != "brute" else .7 )
			elif d > K[ 3 ] * .8:
				dir = _way( a, v, 0. ); want = K[ 2 ] if a.kind != "brute" else K[ 1 ] * 1.5; if a.kind in [ "jacket", "suit" ] and a.turn > .72: want = 4.4
				if a.kind == "brute" and d > 6. and d < 17. and a.t > 4.5 and a.seen > 5. and v.normalized().dot( Vector3( sin( a.yaw ), 0, cos( a.yaw ) ) ) > .92: a.state = "charge"; a.t = 0.; a.to = v.normalized(); a.hitted = false; a.stuck = 0.; Sound.play( "ash_roar", p + Vector3( 0, 1.8, 0 ), 5., 1., 24. )
	if a.t < 0.: want = 0.
	# one does not walk through the other
	if d_eye < 60.:
		var push := Vector3.ZERO; for b in L: if b != a and not b.dead: var o := p - b.global_position; o.y = 0.; var l := o.length(); var r: float = .75 if a.kind != "brute" and b.kind != "brute" else 1.15; if l < r and l > .01: push += o / l * ( r - l ) * 3.
		if d < .75: push -= v.normalized() * ( .75 - d ) * 6.
		if push.length() > .05: dir = ( dir * maxf( want, .2 ) + push ); want = minf( dir.length(), maxf( want, 1.2 ) ); dir = dir.normalized()
	a.spd = move_toward( a.spd, want, dt * ( 5. if want > a.spd else 8. ) ); a.knock *= exp( -4.5 * dt ); if want > .05 and a.state != "charge" and a.strike < 0.: a.yaw = lerp_angle( a.yaw, atan2( dir.x, dir.z ), 1. - exp( -( 3.2 + a.spd ) * dt ) )
	var go := ( Vector3( sin( a.yaw ), 0, cos( a.yaw ) ) if dir == Vector3.ZERO else dir ) * a.spd + a.knock; a.rotation.y = a.yaw; var gy := Land.height( p.x, p.z )
	if d_eye < 45.: a.vy = -1. if a.is_on_floor() else a.vy - 13. * dt; a.velocity = go + Vector3( 0, a.vy, 0 ); a.floor_snap_length = .5; _step( a, go, dt ); a.velocity *= dt / maxf( get_physics_process_delta_time() if Engine.is_in_physics_frame() else get_process_delta_time(), .0001 ); a.move_and_slide(); a.global_position.y = maxf( a.global_position.y, gy - .3 )
	else: a.global_position += go * dt; a.global_position.y = lerpf( p.y, Land.height( a.global_position.x, a.global_position.z ), 1. - exp( -12. * dt ) )
	var made := Vector2( a.global_position.x - p.x, a.global_position.z - p.z ).length(); a.stuck = a.stuck + dt if want > .5 and made < want * dt * .25 else maxf( 0., a.stuck - dt * 2. ); if a.stuck > .9: a.stuck = 0.; a.side = -a.side; a.global_position += Vector3( cos( a.yaw ), .05, -sin( a.yaw ) ) * a.side * .35
	if a.strike < 0. and a.state in [ "wander", "search", "hunt", "come" ]:
		if a.spd < .25: a.play( "idle", .3 )
		elif a.spd < 1.7: a.play( "walk", .3, clampf( a.spd / .95, .5, 1.7 ) )
		elif a.spd < 3.1: a.play( "trot", .25, clampf( a.spd / 2.4, .7, 1.4 ) )
		else: a.play( "run", .25, clampf( a.spd / 4.6, .75, 1.35 ) )
	if a.spd > .3 and d_eye < 30.: a.step_t -= dt * ( 1. + a.spd * .35 ); if a.step_t < 0.: a.step_t = .55; Sound.play( "step_" + Land.surface( p.x, p.z ), p, -20. if a.kind != "brute" else -8., .9 if a.kind != "brute" else .6, 5. ); if a.kind == "brute": n.shake = maxf( n.shake, .16 * smoothstep( 14., 3., d_eye ) )
	a.heat = lerpf( a.heat, hot, 1. - exp( -1.8 * dt ) ); if d_eye < 90.: a.look()
	if n.wet > .6 and a.heat > .6 and d_eye < 25. and randf() < dt * .5: n.fx.puff( "dust", p + Vector3( 0, 1.6, 0 ), Vector3.UP, .5 )  # rain steams on them
func _way( a: Ashen, straight: Vector3, off: float ) -> Vector3:
	var s := straight.normalized(); if off > 25.: return s
	var w: Vector3 = Land.core.horde_way( a.global_position.x, a.global_position.z ); if w.y < 0. or straight.length() < 3.5 and w.y < 6.: return s
	return Vector3( w.x, 0, w.z ) if Vector2( w.x, w.z ).length() > .1 else s
func _step( a: Ashen, hv: Vector3, dt: float ) -> void:
	if hv.length() < .2: return
	var x := a.global_transform; var d := hv.normalized() * maxf( hv.length() * dt, .06 ); if not a.test_move( x, d ): return
	var up := x.translated( Vector3( 0, .5, 0 ) ); if a.test_move( x, Vector3( 0, .5, 0 ) ) or a.test_move( up, d * 1.5 ): return
	a.global_position.y += .5 * ( 1. - exp( -14. * dt ) ) + .012
func _exit_tree() -> void: if job >= 0: WorkerThreadPool.wait_for_task_completion( job )
