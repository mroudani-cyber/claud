class_name Fauna extends Node3D
# Everything alive on the island. Each kind lives where it would, hears what the core hears, and flees, flies, dives or hunts.
const K := {  # move, length, rough, gloss, colour
	carp = [ 1, .55, .35, .6 ], trout = [ 1, .34, .3, .6 ], trout2 = [ 1, .38, .3, .6 ], gull = [ 4, .5, .8, .3 ], gull2 = [ 2, .70, .8, .3 ], buzzard = [ 2, .65, .85, .25 ], eagle = [ 4, .8, .85, .25 ], raven = [ 4, .5, .55, .45 ], owl = [ 4, .33, .9, .2 ], pheasant = [ 4, .36, .7, .3 ], puffin = [ 4, .28, .7, .35 ], woodpecker = [ 4, .3, .8, .25 ], pintail = [ 5, .4, .7, .35 ], crab = [ 3, .19, .4, .5 ], bluecrab = [ 3, .22, .35, .5 ], frog = [ 6, .09, .3, .6 ], doe = [ 0, 1.4, .85, .2 ], wolf = [ 0, 1.2, .9, .2 ] }
static var mats := {}; static var meshes := {}
var n: Nature; var L: Array[ Beast ] = []; var tier := 2; var i := 0
class Beast extends Node3D:
	var kind := ""; var f: Fauna; var mi: Array = []; var body: CharacterBody3D; var home := Vector3.ZERO; var state := "rest"; var t := 0.; var clock := randf() * 9.; var vel := Vector3.ZERO; var yaw := 0.; var fear := 0.; var hp := 30.; var dead := false; var to := Vector3.ZERO; var id := -1; var act := Vector4.ZERO; var ap: AnimationPlayer; var wait := 0.; var wings: MeshInstance3D; var perch := false; var y_to := 0.; var next_call := randf_range( 4., 40. ); var near := false; var lead: Beast; var wet_ := 0.; var strike_t := -1.; var fur := []; var wait_ := randf_range( .5, 5. ); var y_v := 0.; var pitch := 0.; var side := 1.; var yaw_to := 0.; var spd := 0.; var circle := 2.; var step_ := 0.; var bank := 0.
	func hurt( E: float, p: Vector3, dir: Vector3 ) -> void:
		hp -= clampf( sqrt( E ) * 1.6, 6., 120. ); f.n.core.noise( p.x, p.z, 92. ); fear = 1.; to = global_position + Vector3( dir.x, 0, dir.z ).normalized() * 40.; if kind in [ "wolf" ]: Sound.play( "yelp", p )
		elif kind == "doe": Sound.play( "bark", p, -4. )
		if hp <= 0. and not dead: die( dir )
		elif kind == "wolf": state = "flee" if hp < 25. else "hunt"; t = 0.
	func die( dir: Vector3 ) -> void:
		dead = true; state = "dead"; t = 0.; if ap: ap.play( "fall", .12 )
		else: vel = dir * 2. + Vector3( 0, 1.5, 0 )
		if body: body.collision_layer = 0
	func face( v: Vector3, dt: float, k := 5. ) -> void: if Vector2( v.x, v.z ).length() > .05: yaw = lerp_angle( yaw, atan2( v.x, v.z ), 1. - exp( -k * dt ) )
func _ready() -> void: pass
static func material( k: String ) -> ShaderMaterial:
	if mats.has( k ): return mats[ k ]
	var c: Array = K[ k ]; var m := ShaderMaterial.new(); m.shader = load( "res://shaders/fauna.gdshader" ); m.set_shader_parameter( "tc", load( "res://fauna/%s_c.png" % k ) ); m.set_shader_parameter( "tn", load( "res://fauna/%s_n.png" % k ) ); m.set_shader_parameter( "move", c[ 0 ] ); m.set_shader_parameter( "len", c[ 1 ] ); m.set_shader_parameter( "rough", c[ 2 ] ); m.set_shader_parameter( "gloss", c[ 3 ] )
	match k:
		"gull2": m.set_shader_parameter( "root", .07 ); m.set_shader_parameter( "dihedral", .62 ); m.set_shader_parameter( "tips", 1. ); m.set_shader_parameter( "thin", 1. )
		"buzzard": m.set_shader_parameter( "root", .12 ); m.set_shader_parameter( "dihedral", .05 )
		"gull": m.set_shader_parameter( "neck", .32 )
		"raven": m.set_shader_parameter( "neck", .22 )
		"eagle": m.set_shader_parameter( "neck", .52 )
		"owl": m.set_shader_parameter( "neck", .16 )
		"pheasant": m.set_shader_parameter( "neck", .24 )
		"puffin": m.set_shader_parameter( "neck", .18 )
		"pintail": m.set_shader_parameter( "neck", .16 )
		"woodpecker": m.set_shader_parameter( "neck", .06 )
	mats[ k ] = m; return m
static func mesh( k: String ) -> Mesh:
	if not meshes.has( k ): var g := Scatter.glb( "res://fauna/%s.glb" % k ); meshes[ k ] = g.values()[ 0 ]
	return meshes[ k ]
func build( nature: Nature, q: Dictionary ) -> void:
	n = nature; tier = q.tier; var g := RandomNumberGenerator.new(); g.seed = 41; var S := func( k: String, p: Vector3, s := 1. ) -> Beast: return add( k, p, s, g )
	var spot := func( c: Vector3, r: float, ok: Callable ) -> Vector3:
		for a in 60: var p := c + Vector3( g.randf_range( -r, r ), 0, g.randf_range( -r, r ) ); p.y = Land.height( p.x, p.z ); if ok.call( p ): return p
		return Vector3( 0, -999, 0 )
	var dry := func( p: Vector3 ) -> bool: return p.y > 1.2 and Land.fresh( p.x, p.z ) < p.y and Land.normal( p.x, p.z ).y > .86 and Land.masks( p.x, p.z ).g < .4
	var meadow := func( p: Vector3 ) -> bool: return dry.call( p ) and Land.masks( p.x, p.z ).r < .35 and Land.masks( p.x, p.z ).b < .3
	var wood := func( p: Vector3 ) -> bool: return dry.call( p ) and Land.masks( p.x, p.z ).r > .5
	var lead: Beast = null
	for c: Vector3 in [ Vector3( 72, 0, 62 ), Vector3( -170, 0, 90 ) ]:
		lead = null
		for k in ( 4 if tier > 0 else 3 ): var p: Vector3 = spot.call( c, 22., meadow ); if p.y > -900.: var b: Beast = S.call( "doe", p, g.randf_range( .92, 1.05 ) ); b.lead = lead; if lead == null: lead = b
	lead = null; for k in 3: var p: Vector3 = spot.call( Vector3( -262, 0, 30 ), 34., wood ); if p.y > -900.: var b: Beast = S.call( "wolf", p, g.randf_range( .95, 1.08 ) ); b.lead = lead; b.hp = 60.; if lead == null: lead = b
	for k in 4: var p: Vector3 = spot.call( Vector3( 40, 0, 200 ), 90., meadow ); if p.y > -900.: S.call( "pheasant", p )
	for k in 12: var a := g.randf() * TAU; S.call( "gull2", Vector3( cos( a ) * 60. - 60., g.randf_range( 9., 26. ), 420. + sin( a ) * 50. ) )
	var sandy := func( p: Vector3 ) -> bool: return p.y > .35 and p.y < 2.4 and Land.normal( p.x, p.z ).y > .93
	for k in 7: var p: Vector3 = spot.call( Vector3( 20, 0, 425 ), 70., sandy ); if p.y > -900.: S.call( "gull", p )
	for k in 9: var p: Vector3 = spot.call( Vector3( 10, 0, 430 ), 85., sandy ); if p.y > -900.: S.call( "crab" if k % 3 else "bluecrab", p, g.randf_range( .7, 1.1 ) )
	var cliff := func( p: Vector3 ) -> bool: return p.y > 3. and p.y < 40. and Land.masks( p.x, p.z ).b < .5 and Vector2( p.x, p.z ).length() > 330. and Land.normal( p.x, p.z ).y > .75
	var pc: Vector3 = spot.call( Vector3( 250, 0, 330 ), 160., cliff )
	if pc.y > -900.: for k in 9: var p: Vector3 = spot.call( pc, 9., func( v: Vector3 ) -> bool: return v.y > 2. and Land.normal( v.x, v.z ).y > .7 ); if p.y > -900.: S.call( "puffin", p, g.randf_range( .92, 1.08 ) )
	var deep := func( p: Vector3 ) -> bool: return Land.fresh( p.x, p.z ) - p.y > .75
	for k in 9: var p: Vector3 = spot.call( Vector3( -4, 0, 44 ), 40., deep ); if p.y > -900.: p.y = Land.fresh( p.x, p.z ) - .45; S.call( "carp", p, g.randf_range( .8, 1.25 ) )
	for k in 7: var p: Vector3 = spot.call( Vector3( -4, 0, 44 ), 40., deep ); if p.y > -900.: p.y = Land.fresh( p.x, p.z ); S.call( "pintail", p, g.randf_range( .92, 1.05 ) )
	for k in 16: var r: Array = Land.info.river[ g.randi() % Land.info.river.size() ]; var p := Vector3( r[ 0 ], r[ 2 ], -r[ 1 ] ); if Land.fresh( p.x, p.z ) - Land.height( p.x, p.z ) > .4: p.y = Land.fresh( p.x, p.z ) - .22; S.call( "trout" if k % 2 else "trout2", p, g.randf_range( .8, 1.2 ) )
	var bank := func( p: Vector3 ) -> bool: var w := Land.fresh( p.x, p.z ); return w < -100. and absf( Land.fresh( p.x + 1.6, p.z ) - p.y ) < .5 or w < -100. and absf( Land.fresh( p.x - 1.6, p.z ) - p.y ) < .5
	for k in 7: var p: Vector3 = spot.call( Vector3( -4, 0, 44 ), 52., bank ); if p.y > -900.: S.call( "frog", p )
	S.call( "buzzard", Vector3( 60, 70, -30 ) ); S.call( "buzzard", Vector3( -120, 80, 60 ) )
func perches( tops: Array ) -> void: for a: Array in tops: var b := add( a[ 0 ], a[ 1 ], 1. ); b.perch = true
func add( k: String, p: Vector3, s := 1., g: RandomNumberGenerator = null ) -> Beast:
	var b := Beast.new(); b.kind = k; b.f = self; b.home = p; b.yaw = randf() * TAU if g == null else g.randf() * TAU; add_child( b ); b.position = p; b.scale = Vector3.ONE * s; b.y_to = p.y; var rigged := k in [ "doe", "wolf" ]
	if rigged:
		var m: Node3D = ( load( "res://fauna/%s.glb" % k ) as PackedScene ).instantiate(); b.add_child( m ); b.ap = m.find_children( "*", "AnimationPlayer", true, false )[ 0 ]
		for c: MeshInstance3D in m.find_children( "*", "MeshInstance3D", true, false ): c.material_override = material( k ); b.mi.append( c )
		for a in b.ap.get_animation_list(): b.ap.get_animation( a ).loop_mode = Animation.LOOP_NONE if a in [ "fall", "bite", "howl" ] else Animation.LOOP_LINEAR
		b.ap.playback_default_blend_time = .25; b.ap.play( "graze" if k == "doe" else "idle" ); b.ap.seek( randf() * 5. ); b.state = "graze"
	else: var m := MeshInstance3D.new(); m.mesh = mesh( k ); m.material_override = material( k ); m.extra_cull_margin = .3; b.add_child( m ); b.mi.append( m )
	if k in [ "gull", "eagle", "raven", "owl", "puffin", "pheasant", "woodpecker" ]:
		b.wings = MeshInstance3D.new()
		b.wings.mesh = mesh( "gull2" if k in [ "gull", "puffin" ] else "buzzard" )
		var wm: ShaderMaterial = material( "gull2" if k in [ "gull", "puffin" ] else "buzzard" )
		if k != "gull": wm = wm.duplicate(); wm.set_shader_parameter( "tint", { raven = Vector3( .10, .10, .12 ), eagle = Vector3( .72, .52, .34 ), owl = Vector3( 1.7, 1.5, 1.2 ), puffin = Vector3( .10, .10, .11 ), pheasant = Vector3( .95, .55, .30 ), woodpecker = Vector3( .9, .85, .85 ) }[ k ] )
		b.wings.material_override = wm; b.wings.scale = Vector3.ONE * { gull = 1., eagle = 1.7, raven = .82, owl = .8, puffin = .45, pheasant = .7, woodpecker = .36 }[ k ]; b.wings.visible = false; b.add_child( b.wings )
	b.body = CharacterBody3D.new(); b.body.collision_layer = 16; b.body.collision_mask = 0; b.body.set_meta( "beast", b ); b.body.set_meta( "mat", "Fur" ); var cs := CollisionShape3D.new(); var L_: float = K[ k ][ 1 ]
	if rigged: var c := CapsuleShape3D.new(); c.radius = .22; c.height = 1.3; cs.shape = c; cs.rotation.x = PI * .5; cs.position.y = .75 if k == "doe" else .55
	else: var c := SphereShape3D.new(); c.radius = maxf( L_ * .32, .07 ); cs.shape = c; cs.position.y = L_ * .3 if K[ k ][ 0 ] >= 3 else 0.
	b.body.add_child( cs ); b.add_child( b.body ); b.id = n.core.animal_add( p.x, p.z, { doe = 1.2, wolf = .35, pheasant = 1.1, frog = .6, crab = .7, bluecrab = .7, pintail = .8, gull = .8, puffin = .6 }.get( k, .8 ), { doe = 9.5, wolf = 8.5 }.get( k, 4. ) ); b.hp = { doe = 45., wolf = 60. }.get( k, 8. ); L.append( b ); return b
func coat( b: Beast, on: bool ) -> void:  # real hair, near only
	if on == ( b.fur.size() > 0 ): return
	if not on:
		for c: MeshInstance3D in b.mi: c.material_override = material( b.kind )
		b.fur = []; return
	var N := [ 0, 5, 8, 12 ][ tier ] as int; if N == 0: return
	var key := "fur_" + b.kind; if not mats.has( key ):
		var top: ShaderMaterial = null
		for k in range( N, 0, -1 ): var m := ShaderMaterial.new(); m.shader = load( "res://shaders/fur.gdshader" ); m.set_shader_parameter( "tc", load( "res://fauna/%s_c.png" % b.kind ) ); m.set_shader_parameter( "shell", k / float( N ) ); m.set_shader_parameter( "depth_", .011 if b.kind == "doe" else .026 ); m.set_shader_parameter( "dens", 420. if b.kind == "doe" else 330. ); m.next_pass = top; top = m
		var base: ShaderMaterial = material( b.kind ).duplicate(); base.next_pass = top; mats[ key ] = base
	for c: MeshInstance3D in b.mi: c.material_override = mats[ key ]
	b.fur = [ 1 ]
func step( dt: float, eye: Vector3 ) -> void:
	var night := Skies.sun_v.y < .02 or n.skies.hour < 5.8 or n.skies.hour > 19.2
	for b in L:
		var d := b.global_position.distance_to( eye ); var far: float = 150. if b.kind in [ "doe", "wolf", "gull2", "buzzard" ] else 60. if K[ b.kind ][ 1 ] > .25 else 26.; if b.kind in [ "gull2", "buzzard" ]: far = 420.
		b.near = d < far; b.visible = b.near; if b.ap: b.ap.active = b.near
		if not b.near:
			b.wait += dt
			if b.wait < .5: continue
			dt = minf( b.wait, .5 ); b.wait = 0.
		if b.ap: coat( b, d < 14. )
		b.t += dt; b.clock += dt; b.fear = maxf( b.fear * exp( -.12 * dt ), n.core.animal_fear( b.id ) if d < 140. else 0. ); live( b, dt, d, night ); n.core.animal_move( b.id, b.global_position.x, b.global_position.z ); b.next_call -= dt
		if b.next_call < 0. and d < 160. and not b.dead: voice( b, night )
		for c: MeshInstance3D in b.mi:
			if K[ b.kind ][ 0 ] > 0: c.set_instance_shader_parameter( "act", b.act )
			var w := n.wet * .8 if n.rain > .05 else b.wet_; c.set_instance_shader_parameter( "soaked", w )
		if b.wings and b.wings.visible: b.wings.set_instance_shader_parameter( "act", b.act )
func voice( b: Beast, night: bool ) -> void:
	b.next_call = randf_range( 14., 60. ); var p := b.global_position
	match b.kind:
		"gull2", "gull": Sound.play( "gull", p, -8., 1., 14. )
		"raven": Sound.play( "raven", p, -6., 1., 12. )
		"owl": if night: Sound.play( "owl", p, -8., 1., 14. )
		"wolf": if night and b.state == "graze" and randf() < .5: b.ap.play( "howl" ); b.ap.queue( "idle" ); b.t = 0.; b.state = "howl"; Sound.play( "howl", p, 2., 1., 30. )
		"frog": if n.skies.hour > 17. or n.skies.hour < 9. or n.rain > .1: Sound.play( "frog", p, -10., 1., 5. ); b.next_call = randf_range( 3., 12. )
		"pintail": Sound.play( "duck", p, -10., 1., 7. )
		"pheasant": if not night: Sound.play( "pheasant", p, -6., 1., 12. )
		"woodpecker": if not night: Sound.play( "peck", p, -4., 1., 12. ); b.strike_t = 0.
		"buzzard": Sound.play( "gull", p, -14., 1.4, 20. )
	if not night and b.kind in [ "doe", "pheasant" ] and n.rain < .1 and randf() < .8: var e := n.cam.global_position; Sound.play( "song", e + Vector3( randf_range( -26, 26 ), 6, randf_range( -26, 26 ) ), -12., 1., 9. )
func ground( p: Vector3 ) -> float: return Land.height( p.x, p.z )
func seat( b: Beast, dt: float, tilt := true ) -> void:  # stand on the slope
	var p := b.global_position; var y := ground( p ); var g := Land.normal( p.x, p.z ) if tilt else Vector3.UP; var f := Vector3( sin( b.yaw ), 0, cos( b.yaw ) ); f = ( f - g * f.dot( g ) ).normalized(); var s := b.scale.x; b.global_position.y = lerpf( p.y, y, 1. - exp( -14. * dt ) ) if absf( p.y - y ) < 2. else y; var q := Basis( g.cross( f ).normalized(), g, f ); b.global_basis = b.global_basis.orthonormalized().slerp( q, 1. - exp( -9. * dt ) ).scaled( Vector3.ONE * s )
func walkable( p: Vector3 ) -> bool: return p.y > .5 and Land.normal( p.x, p.z ).y > .72 and Land.fresh( p.x, p.z ) - p.y < .35
func live( b: Beast, dt: float, d: float, night: bool ) -> void:
	var p := b.global_position; var hero := n.hero.global_position if n.hero else Vector3( 1e6, 0, 0 ); var away := p - hero; away.y = 0.
	if b.dead:
		if not b.ap:
			if b.wings: b.wings.visible = false; b.mi[ 0 ].visible = true
			var w := Land.water_level( p.x, p.z ); b.vel.y -= 9.8 * dt; p += b.vel * dt; var y := maxf( ground( p ), w - .03 if w > -100. else -99. ) + .04; if p.y < y: p.y = y; b.vel *= .0 if b.vel.length() < 2. else .3
			b.global_position = p; b.rotation.z = lerp_angle( b.rotation.z, PI * .55, 1. - exp( -5. * dt ) ); b.act.y = 0.
		else: seat( b, dt )
		return
	match b.kind:
		"doe", "wolf": _beast( b, dt, d, night, hero, away )
		"carp", "trout", "trout2":
			if b.t > b.wait_: b.t = 0.; b.wait_ = randf_range( 2., 6. ); var a := randf() * TAU; var r := randf_range( 2., 9. ); b.to = ( b.home if b.kind != "carp" else p ) + Vector3( cos( a ), 0, sin( a ) ) * r
			if away.length() < 3.5 and hero.y < p.y + 1.: b.to = p + away.normalized() * 6.; b.fear = 1.
			var v := b.to - p; v.y = 0.; var sp := lerpf( .35, 2.6, clampf( b.fear, 0., 1. ) ) * clampf( v.length(), 0., 1. ); b.face( v, dt, 3. ); b.vel = b.vel.lerp( Vector3( sin( b.yaw ), 0, cos( b.yaw ) ) * sp, 1. - exp( -3. * dt ) ); var q := p + b.vel * dt; var w := Land.fresh( q.x, q.z ); var g := ground( q ); if w - g < .32: b.to = b.home; b.yaw += dt * 3.; q = p; w = Land.fresh( q.x, q.z ); g = ground( q )
			if b.state == "leap":
				b.y_v -= 9.8 * dt; q.y = p.y + b.y_v * dt; b.pitch = lerpf( b.pitch, -b.y_v * .28, .2 ); if b.y_v < 0. and q.y < w - .1: b.state = "rest"; n.splash( Vector3( q.x, w, q.z ), .7, 3. ); b.pitch = 0.
			else:
				q.y = lerpf( p.y, clampf( w - .22 - .18 * sin( b.clock * .3 + b.home.x ), g + .12, w - .10 ), 1. - exp( -1.5 * dt ) ); if b.kind != "carp" and randf() < dt * .012 and d < 40.: b.state = "leap"; b.y_v = randf_range( 3., 4. ); q.y = w; n.splash( Vector3( q.x, w, q.z ), .5, 2.5 )
				if randf() < dt * .04 and d < 30.: n.core.water_hit( q.x, q.z, .02, .6, .5 )
			b.global_position = q; b.basis = Basis( Vector3.UP, b.yaw ).rotated( Vector3( cos( b.yaw ), 0, -sin( b.yaw ) ), b.pitch ).scaled( b.scale ); b.act.x = fposmod( b.act.x + dt * ( .8 + b.vel.length() * 1.7 ), 100. ); b.act.y = clampf( .45 + b.vel.length() * .5, 0., 1.3 )
		"pintail":
			if b.state == "fly": _fly( b, dt, d ); return
			if b.t > b.wait_: b.t = 0.; b.wait_ = randf_range( 3., 9. ); var a := randf() * TAU; b.to = b.home + Vector3( cos( a ), 0, sin( a ) ) * randf_range( 1., 10. )
			if away.length() < 6.: b.to = p + away.normalized() * 8.; b.fear = maxf( b.fear, .5 )
			var v := b.to - p; v.y = 0.; b.face( v, dt, 1.6 ); var sp := clampf( v.length() * .4, 0., .30 + b.fear * 1.4 ); var q := p + Vector3( sin( b.yaw ), 0, cos( b.yaw ) ) * sp * dt; var w := Land.fresh( q.x, q.z ); if w - ground( q ) < .2: b.to = b.home; q = p; b.yaw += dt; w = Land.fresh( p.x, p.z )
			q.y = w + .012 * sin( b.clock * 2.1 ); b.global_position = q; b.rotation = Vector3( .03 * sin( b.clock * 1.7 ), b.yaw, .035 * sin( b.clock * 1.3 ) ); b.act.z = .5 * sin( b.clock * .45 ) * smoothstep( .2, .6, sin( b.clock * .21 ) ); var dab := smoothstep( .86, .95, sin( b.clock * .27 + b.home.z ) ); b.act.w = dab * 1.5
			if d < 16.: n.core.water_body( 900 + b.id, q.x, q.z, .13, .09, sin( b.yaw ) * sp, cos( b.yaw ) * sp )
		"gull2", "buzzard": _soar( b, dt )
		"crab", "bluecrab":
			if b.t > b.wait_: b.t = 0.; b.wait_ = randf_range( 1.5, 6. ); b.state = "go" if randf() < .5 else "rest"; b.side = 1. if randf() < .5 else -1.; b.yaw_to = b.yaw + randf_range( -.7, .7 )
			var sp := .16 if b.state == "go" else 0.; if away.length() < 2.6: sp = .9; b.yaw_to = atan2( away.x, away.z ) + PI * .5 * b.side; b.fear = 1.
			b.yaw = lerp_angle( b.yaw, b.yaw_to, 1. - exp( -4. * dt ) ); var q := p + Vector3( cos( b.yaw ), 0, -sin( b.yaw ) ) * b.side * sp * dt; q.y = ground( q ); if q.y < -.6 or q.y > 3.2: b.side = -b.side; q = p
			b.global_position = q; seat( b, dt ); b.act.x = fposmod( b.act.x + dt * sp * 9., 100. ); b.act.y = move_toward( b.act.y, clampf( sp * 6., 0., 1. ), dt * 5. ); if sp > .1 and randf() < dt * 6. and d < 14.: n.core.ground_stamp( q.x, q.z, .05, .015, b.yaw, .35, 0., 0. )
		"frog":
			if b.state == "hop":
				b.vel.y -= 9.8 * dt; p += b.vel * dt; var w := Land.water_level( p.x, p.z ); b.act.y = 1.; b.global_position = p
				if w > ground( p ) + .05 and p.y < w: n.splash( Vector3( p.x, w, p.z ), .05, 2. ); b.state = "under"; b.t = 0.; b.visible = false;
				elif p.y <= ground( p ) and b.vel.y < 0.: b.state = "rest"; b.t = 0.; b.act.y = 0.; seat( b, 1. )
			elif b.state == "under":
				b.visible = false
				if b.t > 14. and away.length() > 7.: b.global_position = b.home; b.state = "rest"; b.t = 0.; seat( b, 1. )
				
			else:
				seat( b, dt ); if away.length() < 2.4 or randf() < dt * .03:
					var w := p
					for a in 8: var q := p + Vector3( cos( a * TAU / 8. ), 0, sin( a * TAU / 8. ) ) * 1.6; if Land.fresh( q.x, q.z ) > ground( q ): w = q
					var v := ( w - p ) if w != p and away.length() < 2.4 else Vector3( randf_range( -1, 1 ), 0, randf_range( -1, 1 ) ); v = v.normalized() * randf_range( 1.2, 1.7 ); b.yaw = atan2( v.x, v.z ); b.vel = Vector3( v.x, 2.2, v.z ); b.state = "hop"; b.basis = Basis( Vector3.UP, b.yaw ).scaled( b.scale )
		_: _bird( b, dt, d, night, away )
func _beast( b: Beast, dt: float, d: float, night: bool, hero: Vector3, away: Vector3 ) -> void:
	var p := b.global_position; var wolf := b.kind == "wolf"; var A := b.ap; var dist := away.length(); var want := 0.; var dir := Vector3.ZERO; var seen: bool = dist < ( 17. if not ( n.hero as Actor ).crouching else 7. )
	if wolf and b.state in [ "graze", "roam", "howl" ] and dist < 26. and ( night or dist < 9. ) and b.hp > 25.: b.state = "hunt"; b.t = 0.; Sound.play( "growl", p, -2. )
	if not wolf and b.state != "flee" and ( b.fear > .35 or seen and dist < 13. ): b.state = "flee"; b.t = 0.; b.to = p + away.normalized().rotated( Vector3.UP, randf_range( -.6, .6 ) ) * 60.; if randf() < .4: Sound.play( "bark", p, -8. )
	if b.lead and is_instance_valid( b.lead ) and b.lead.state == "flee" and b.state != "flee" and p.distance_to( b.lead.global_position ) < 26. and not b.lead.dead: b.state = "flee"; b.t = 0.; b.to = b.lead.to + Vector3( randf_range( -6, 6 ), 0, randf_range( -6, 6 ) )
	match b.state:
		"graze":
			if b.t > b.wait_: b.t = 0.; b.wait_ = randf_range( 7., 18. ); b.state = "roam"; var c := b.lead.global_position if b.lead and not b.lead.dead else b.home; b.to = c + Vector3( randf_range( -13, 13 ), 0, randf_range( -13, 13 ) ); return
			var look := seen or b.fear > .12; var c := "idle" if look or wolf else "graze"; if A.current_animation != c: A.play( c, .5 )
		"howl": if b.t > 5.2: b.state = "graze"; b.t = 0.
			
		"roam": want = 1.; dir = b.to - p; dir.y = 0.; if dir.length() < 1.5 or b.t > 24.: b.state = "graze"; b.t = 0.
			
		"flee": want = 9.; dir = b.to - p; dir.y = 0.; if dir.length() < 6. or b.t > 9.: b.state = "graze" if dist > 24. and b.fear < .3 else "flee"; b.t = 0.; b.wait_ = 8.; b.home = p if b.home.distance_to( p ) < 160. else b.home; if b.state == "flee": b.to = p + away.normalized().rotated( Vector3.UP, randf_range( -.8, .8 ) ) * 50.
			
		"hunt":
			var side := Vector3( -away.z, 0, away.x ).normalized() * ( 1. if b.get_index() % 2 else -1. ); var burning := 0.; for f: Dictionary in n.fires: if f.at.distance_to( p ) < 9. and f.node.on > .3: burning = 1.
			if burning > 0. or ( n.hero as Knight and ( n.hero as Knight ).in_hand == "torch" and dist < 7. ) or b.fear > .85 and b.hp < 45.: b.state = "flee"; b.t = 0.; b.to = p + away.normalized() * 60.; return
			if dist > 60. or ( n.hero as Actor ).dead or Land.water_level( hero.x, hero.z ) > ground( hero ) + .9: b.state = "graze"; b.t = 0.; return
			if b.strike_t >= 0.:
				b.strike_t += dt; b.face( -away, dt, 7. ); if b.strike_t > .30 and b.strike_t - dt <= .30: Sound.play( "growl", p, 0., 1.15 ); if dist < 1.9: n.bitten.emit( b, 9. )
				if b.strike_t > .85: b.strike_t = -1.; b.t = 0.; b.circle = randf_range( 1.4, 3.6 )
				seat( b, dt ); return
			if dist > 6. or b.t < b.circle: want = 8. if dist > 7. else 2.8; dir = -away.normalized() * clampf( ( dist - 3.6 ) * .6, -1., 1. ) + side * ( 1. if dist < 9. else .15 )
			elif dist < 1.7: b.strike_t = 0.; A.play( "bite", .08 ); seat( b, dt ); return
			else: want = 7.; dir = -away
	if want > 0.:
		dir = dir.normalized(); var best := dir; var bs := -9.
		for a: float in [ 0., .5, -.5, 1.1, -1.1, 1.9, -1.9 ]:
			var v := dir.rotated( Vector3.UP, a )
			var q := p + v * ( 1.2 + want * .35 )
			q.y = ground( q )
			var sc := cos( a ) - ( 0. if walkable( q ) else 3. ) - absf( q.y - p.y ) * .12
			if d < 60. and want > 1.5 and sc > bs: if not n.ray( p + Vector3.UP * .5, q + Vector3.UP * .5, 1 ).is_empty() and absf( a ) < 3.: sc -= .8
			if sc > bs: bs = sc; best = v
		b.face( best, dt, 4.5 if want < 3. else 3.4 ); var f := Vector3( sin( b.yaw ), 0, cos( b.yaw ) ); var up := Land.normal( p.x, p.z ).dot( f ); b.spd = lerpf( b.spd, want * clampf( 1. + up * .5, .5, 1.15 ), 1. - exp( -2.8 * dt ) ); b.global_position += f * b.spd * dt; var s := b.scale.x; var c := "walk" if b.spd < 1.9 else "trot" if b.spd < 5. else "run"; if A.current_animation != c: var k := A.current_animation_position / maxf( A.current_animation_length, .1 ) if A.current_animation in [ "walk", "trot", "run" ] else 0.; A.play( c, .22 ); A.seek( k * A.current_animation_length )
		A.speed_scale = clampf( b.spd / ( { doe = { walk = 1.1, trot = 3.4, run = 9.5 }, wolf = { walk = 1., trot = 2.9, run = 8.5 } }[ b.kind ][ c ] * s ), .5, 1.6 ) * 1.25
		if b.spd > 4. and d < 45.: b.step_ += dt * b.spd; if b.step_ > 3.: b.step_ = 0.; Sound.play( "step_grass", p, -10., .8, 8. ); fx_step( b )
	else: b.spd = 0.; A.speed_scale = 1.25
	var w := Land.water_level( p.x, p.z ); if d < 18.: n.core.grass_body( p.x, p.z, .55 * b.scale.x, sin( b.yaw ) * b.spd, cos( b.yaw ) * b.spd, dt * 3. ); if w > p.y + .06: b.wet_ = 1.; for i in 2: var e: Vector3 = Vector3( sin( b.yaw ), 0, cos( b.yaw ) ) * ( .38 if i == 0 else -.42 ); n.core.water_body( 700 + b.id * 2 + i, p.x + e.x, p.z + e.z, .11, minf( w - p.y, .8 ), sin( b.yaw ) * b.spd, cos( b.yaw ) * b.spd )
	b.wet_ = maxf( 0., b.wet_ - dt * .02 ); seat( b, dt )
func fx_step( b: Beast ) -> void:
	var p := b.global_position
	if Land.water_level( p.x, p.z ) > p.y: n.splash( p, 8., 2.5 )
	elif Land.surface( p.x, p.z ) in [ "sand", "soil" ]: n.fx.puff( "sand", p, Vector3.UP, .6 )
func _bird( b: Beast, dt: float, d: float, night: bool, away: Vector3 ) -> void:
	if b.state == "fly": _fly( b, dt, d ); return
	var p := b.global_position; var L_ := away.length(); var runner := b.kind in [ "pheasant", "gull", "puffin" ]
	if L_ < ( 7. if b.kind != "pheasant" else 5. ) and p.distance_to( n.hero.global_position ) < 9. or b.fear > .5: b.fear = 1.; take_off( b, away ); return
	if b.perch: b.rotation = Vector3( 0, b.yaw, 0 ); b.act.z = clampf( 1.1 * sin( b.clock * .37 + b.home.x ) * smoothstep( -.2, .5, sin( b.clock * .9 ) ), -1.2, 1.2 ) * ( 1.4 if b.kind == "owl" else .7 ); b.act.w = .12 * sin( b.clock * 1.1 ); if b.strike_t >= 0.: b.strike_t += dt; b.act.w = .5 * maxf( sin( b.strike_t * TAU * 18. ), 0. ); if b.strike_t > .75: b.strike_t = -1.
		
	if b.perch: return
	if b.t > b.wait_: b.t = 0.; b.wait_ = randf_range( 1.5, 7. ); b.state = [ "rest", "peck", "go", "rest", "go" ][ randi() % 5 ]; b.yaw_to = b.yaw + randf_range( -1.6, 1.6 ); if p.distance_to( b.home ) > 14.: b.state = "go"; b.yaw_to = atan2( b.home.x - p.x, b.home.z - p.z )
	var sp := { go = .45, rest = 0., peck = 0. }.get( b.state, 0. ) as float; if L_ < 11. and runner: sp = 1.5; b.yaw_to = atan2( away.x, away.z ) + .5 * sin( b.home.x )
	b.yaw = lerp_angle( b.yaw, b.yaw_to, 1. - exp( -4. * dt ) ); var q := p + Vector3( sin( b.yaw ), 0, cos( b.yaw ) ) * sp * dt; q.y = ground( q ); if not walkable( q ): q = p; b.yaw_to += PI * dt * 2.
	b.global_position = q; seat( b, dt ); b.act.x = fposmod( b.act.x + dt * ( sp * 3.4 + ( 1.2 if sp > 0. else 0. ) ), 100. ); b.act.y = move_toward( b.act.y, 1. if sp > 0. else 0., dt * 6. ); b.act.z = .8 * sin( b.clock * .6 + b.home.z ) * smoothstep( 0., .5, sin( b.clock * 1.3 ) ) * ( 1. - b.act.y ); b.act.w = move_toward( b.act.w, ( 1.15 + .35 * sin( b.clock * 9. ) ) if b.state == "peck" and sp <= 0. else 0., dt * 5. )
func take_off( b: Beast, away: Vector3 ) -> void:
	b.state = "fly"; b.t = 0.; b.perch = false; b.vel = ( away.normalized() if away.length() < 60. else Vector3( randf_range( -1, 1 ), 0, randf_range( -1, 1 ) ).normalized() ) * 3. + Vector3( 0, 3.4, 0 ); b.y_to = b.global_position.y + randf_range( 7., 14. ); b.to = b.home + away.normalized() * randf_range( 40., 80. ); Sound.play( "flaps", b.global_position, -4., 1.2 if b.kind in [ "puffin", "woodpecker" ] else 1. ); if b.wings: b.wings.visible = true; b.mi[ 0 ].visible = false
	if b.kind == "pheasant": Sound.play( "pheasant", b.global_position )
	if b.kind == "gull": Sound.play( "gull", b.global_position, -2. )
func _fly( b: Beast, dt: float, d: float ) -> void:  # away, round, and home when it is quiet again
	var p := b.global_position; var v := b.to - p; v.y = 0.; var back := b.t > 16. and b.fear < .3; if back: b.to = b.home; v = b.home - p; v.y = 0.
	elif v.length() < 14.: var a := randf() * TAU; b.to = b.home + Vector3( cos( a ), 0, sin( a ) ) * randf_range( 35., 80. )
	var y := maxf( b.y_to, maxf( ground( p ), 0. ) + 7. ); if back and v.length() < 34.: y = b.home.y + v.length() * .28
	b.face( v, dt, 1.1 if not back or v.length() > 10. else 3.5 ); var sp := lerpf( 9.5, 2.6, smoothstep( 12., 1., v.length() ) if back else 0. ); var up := clampf( ( y - p.y ) * .7, -3.2, 3.6 ); b.vel = b.vel.lerp( Vector3( sin( b.yaw ) * sp, up, cos( b.yaw ) * sp ), 1. - exp( -2.2 * dt ) ); b.global_position = p + b.vel * dt; var turn := wrapf( atan2( v.x, v.z ) - b.yaw, -PI, PI ); b.bank = lerpf( b.bank, clampf( -turn, -.7, .7 ), 1. - exp( -2. * dt ) ); b.basis = ( Basis( Vector3.UP, b.yaw ) * Basis( Vector3.RIGHT, -b.vel.y * .07 ) * Basis( Vector3.BACK, b.bank ) ).scaled( b.scale )
	var flap := 1. if b.vel.y > -.4 or b.t < 2. else .15; b.act.x = fposmod( b.act.x + dt * { puffin = 8., woodpecker = 7., pheasant = 7., gull = 3., raven = 3.4, eagle = 2., owl = 2.8 }.get( b.kind, 3.4 ), 100. ); b.act.y = move_toward( b.act.y, flap, dt * 2. )
	if back and v.length() < .8 and p.y - b.home.y < 1.2: b.global_position = b.home; b.state = "rest"; b.t = 0.; b.act = Vector4.ZERO; b.basis = Basis( Vector3.UP, b.yaw ).scaled( b.scale ); b.mi[ 0 ].visible = true; b.perch = b.kind in [ "eagle", "raven", "owl", "woodpecker" ]; if b.wings: b.wings.visible = false
func _soar( b: Beast, dt: float ) -> void:
	var p := b.global_position; var R := 34. if b.kind == "gull2" else 60.; var c := b.home; var r := p - c; r.y = 0.; var tang := Vector3( -r.z, 0, r.x ).normalized(); var v := tang + r.normalized() * clampf( ( R + 14. * sin( b.clock * .13 + b.home.x ) - r.length() ) * .05, -1., 1. ) + Vector3( Land.wind_v.x, 0, Land.wind_v.y ) * .02; b.face( v, dt, .9 )
	var sp := 8.5 if b.kind == "gull2" else 10.; var y := b.home.y + 5. * sin( b.clock * .21 + b.home.z ); y = maxf( y, maxf( ground( p ), 0. ) + 6. ); b.vel = b.vel.lerp( Vector3( sin( b.yaw ) * sp, clampf( ( y - p.y ) * .4, -1.8, 1.8 ), cos( b.yaw ) * sp ), 1. - exp( -1.4 * dt ) ); b.global_position = p + b.vel * dt; var turn := wrapf( atan2( v.x, v.z ) - b.yaw, -PI, PI ); b.bank = lerpf( b.bank, clampf( -turn * 2.2 - .28, -.8, .8 ), 1. - exp( -1.5 * dt ) )
	b.basis = ( Basis( Vector3.UP, b.yaw ) * Basis( Vector3.RIGHT, ( .28 if b.kind == "gull2" else .20 ) - b.vel.y * .06 ) * Basis( Vector3.BACK, b.bank ) ).scaled( b.scale ); var flap := smoothstep( .1, .6, sin( b.clock * .5 + b.home.x * 3. ) ) if b.kind == "gull2" else smoothstep( .75, .95, sin( b.clock * .4 ) ); b.act.x = fposmod( b.act.x + dt * ( 2.7 if b.kind == "gull2" else 2. ), 100. ); b.act.y = move_toward( b.act.y, maxf( flap, 1. if b.vel.y > .9 else 0. ), dt * 1.2 )
