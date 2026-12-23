class_name Car extends Node3D
# One car at a time has a man in it. Real weight on four springs, tyres that grip until they slide, an engine with gears, bumpers that push what stands in the way. The car is one of those that stood in the street all along.
const KIND := {  # front axle, rear axle, wheel, inside edge of the wheel, weight, power in Nm, top speed m/s, seat height, drive (0 rear, 1 all)
	taxi = [ 1.66, -1.38, .36, .62, 1750., 370., 46., .56, 0 ], cab = [ 1.74, -1.39, .355, .60, 1750., 370., 46., .56, 0 ], police = [ 1.53, -1.40, .34, .64, 1850., 470., 55., .54, 0 ], jeep = [ 1.31, -1.06, .40, .58, 1500., 330., 36., .72, 1 ], hummer = [ 1.68, -1.69, .50, .72, 2900., 620., 34., .95, 1 ], c10 = [ 1.73, -1.35, .38, .64, 1800., 400., 42., .72, 0 ], pickup = [ 1.61, -1.24, .36, .52, 1700., 380., 42., .72, 0 ], jpickup = [ 1.61, -1.35, .32, .54, 1350., 260., 38., .60, 0 ],
	boxtruck = [ 2.66, -1.76, .38, .60, 4200., 720., 30., 1.0, 0 ], ambu = [ 2.57, -1.37, .34, .72, 3600., 680., 34., .95, 0 ], ambu2 = [ 2.01, -1.52, .355, .58, 3200., 640., 36., .90, 0 ], garbage = [ 2.69, -2.44, .52, .76, 9500., 1500., 24., 1.4, 0 ], mrap = [ 2.26, -2.02, .645, .72, 9000., 1700., 28., 1.5, 1 ] }
const GEAR := [ 3.4, 2.05, 1.42, 1.0, .74 ]; const FINAL := 3.7
var n: Nature; var kn: Player; var wife: Wife; var on := false; var mate := false; var yaw := 0.; var v := 0.; var ang := [ .16, .16 ]; var fast := false; var hop := {}; var wait := 0.; var b: RigidBody3D; var id := -1; var K: Array = []; var nm := ""; var hub: Array[ Node3D ] = []; var spin := [ 0., 0., 0., 0. ]; var turn := [ 0., 0., 0., 0. ]; var sag := [ 0., 0., 0., 0. ]; var was_sag := [ 0., 0., 0., 0. ]; var touch := [ false, false, false, false ]; var slide := 0.; var way := Vector2.ZERO; var steer := 0.; var gas := 0.; var brake := 0.; var hand_ := false; var rpm := 800.; var gear := 0; var back := false; var running := false; var start_t := 0.; var life := 100.; var had := ""; var had_shield := true; var had_helm := true; var snd := {}; var lamps: Array[ SpotLight3D ] = []; var stop_l: OmniLight3D; var last_v := Vector3.ZERO; var hit_t := 0.; var noise_t := 0.; var puff_t := 0.; var told := false; var cut := {}; var bb := AABB(); var parked: Array = []; var free_look := 0.; var com := Vector3.ZERO; var hits := 0
func build( nature: Nature, p: Player, m: Wife ) -> void: n = nature; kn = p; wife = m
func T() -> Things: return ( Game.me as Game ).town.things
func here( a: Actor ) -> bool: return a == kn.k and on or a == wife and mate
static func alive( i: int ) -> bool: return hash( i * 7919 + 13 ) % 100 < 55  # after so many days half of them still turn over
func near( p: Vector3 ) -> Dictionary:  # a car he could get into from here
	if p.z > Town.Z + 40. or not Town.on: return {}
	var best := {}; var bd := 1.5
	if b and is_instance_valid( b ) and not on: var d := _gap( b.global_transform, bb, p ); if d < bd: bd = d; best = { i = id, alive = life > 0. }
	var t := T(); if not t.ready_: return best
	for i: int in Land.core.things_round( p, 5.5 ):
		var q: Dictionary = t.info[ Land.core.things_kind( i ) ]; if not KIND.has( q.name ): continue
		var s: Array = q.mesh[ 0 ][ 4 ]; var d := _gap( Land.core.things_at( i ), AABB( Vector3( -s[ 0 ] * .5, 0, -s[ 2 ] * .5 ), Vector3( s[ 0 ], s[ 1 ], s[ 2 ] ) ), p ); if d < bd: bd = d; best = { i = i, alive = alive( i ) }
	return best
func _gap( x: Transform3D, a: AABB, p: Vector3 ) -> float: var l := x.affine_inverse() * p; return Vector2( maxf( absf( l.x ) - a.size.x * .5, 0. ), maxf( absf( l.z ) - a.size.z * .5, 0. ) ).length()
# ---- body and wheels apart: a triangle that lies wholly in a wheel's drum belongs to the wheel
func _cut( k: int, name_: String ) -> Array:
	if cut.has( name_ ): return cut[ name_ ]
	var q: Array = KIND[ name_ ]; var m: ArrayMesh = ( T().sets[ k * 3 ] as MultiMeshInstance3D ).multimesh.mesh; var A := m.surface_get_arrays( 0 ); var V: PackedVector3Array = A[ Mesh.ARRAY_VERTEX ]; var F: PackedInt32Array = A[ Mesh.ARRAY_INDEX ]; var r: float = q[ 2 ]; var own := PackedByteArray(); own.resize( V.size() ); var R := ( r * 1.035 ) * ( r * 1.035 )
	for i in V.size():
		var p := V[ i ]; var o := 0;
		if absf( p.x ) > q[ 3 ] - .07:
			for w in 2: var dz: float = p.z - q[ w ]; var dy := p.y - r; if dz * dz + dy * dy < R: o = 1 + w * 2 + ( 1 if p.x < 0. else 0 )
		own[ i ] = o
	var I: Array = [ PackedInt32Array(), PackedInt32Array(), PackedInt32Array(), PackedInt32Array(), PackedInt32Array() ]
	for i in range( 0, F.size(), 3 ):
		var o := own[ F[ i ] ]; if own[ F[ i + 1 ] ] != o or own[ F[ i + 2 ] ] != o: o = 0
		I[ o ].append( F[ i ] ); I[ o ].append( F[ i + 1 ] ); I[ o ].append( F[ i + 2 ] )
	var out: Array = []; var c := []
	for o in 5:
		var at := Vector3.ZERO; var B: Array = []; B.resize( Mesh.ARRAY_MAX ); var map := {}; var nv := PackedVector3Array(); var nn := PackedVector3Array(); var nu := PackedVector2Array(); var ni := PackedInt32Array(); var NO: PackedVector3Array = A[ Mesh.ARRAY_NORMAL ]; var UV: PackedVector2Array = A[ Mesh.ARRAY_TEX_UV ]
		if o > 0: at = Vector3( ( q[ 3 ] + bb.size.x * .5 ) * .5 * ( 1. if o % 2 == 1 else -1. ), r, q[ ( o - 1 ) / 2 ] )
		for i: int in I[ o ]:
			if not map.has( i ): map[ i ] = nv.size(); nv.append( V[ i ] - at ); nn.append( NO[ i ] ); nu.append( UV[ i ] )
			ni.append( map[ i ] )
		B[ Mesh.ARRAY_VERTEX ] = nv; B[ Mesh.ARRAY_NORMAL ] = nn; B[ Mesh.ARRAY_TEX_UV ] = nu; B[ Mesh.ARRAY_INDEX ] = ni; var am := ArrayMesh.new(); if ni.size(): am.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, B ); am.surface_set_material( 0, m.surface_get_material( 0 ) )
		out.append( am ); c.append( at )
	cut[ name_ ] = [ out, c ]; return cut[ name_ ]
func take( i: int ) -> void:  # lift it out of the scenery
	if i == id and b and is_instance_valid( b ): return
	if b and is_instance_valid( b ): give()
	var t := T(); var k: int = Land.core.things_kind( i ); nm = t.info[ k ].name; K = KIND[ nm ]; var x: Transform3D = Land.core.things_at( i ); var s: Array = t.info[ k ].mesh[ 0 ][ 4 ]; bb = AABB( Vector3( -s[ 0 ] * .5, 0, -s[ 2 ] * .5 ), Vector3( s[ 0 ], s[ 1 ], s[ 2 ] ) ); id = i; life = 100.; var P := _cut( k, nm )
	if t.hard.has( i ): t.hard[ i ].queue_free(); t.hard.erase( i )
	var own := Color( Land.core.things_tell( i, 0 ), Land.core.things_tell( i, 1 ), Land.core.things_tell( i, 2 ), Land.core.things_tell( i, 3 ) ); Land.core.things_hide( i, true ); t.was = Vector3( 9e9, 0, 0 )
	b = RigidBody3D.new(); b.collision_layer = 8 | 32; b.collision_mask = 1 | 8; b.mass = K[ 4 ]; b.set_meta( "mat", "Iron" ); b.set_meta( "car", true ); b.can_sleep = false; b.contact_monitor = true; b.max_contacts_reported = 6; b.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM; com = Vector3( 0, K[ 2 ] * 1.25, ( K[ 0 ] + K[ 1 ] ) * .5 + .10 ); b.center_of_mass = com; b.linear_damp = 0.; b.angular_damp = .25; b.continuous_cd = true; var pm := PhysicsMaterial.new(); pm.friction = .25; pm.bounce = .08; b.physics_material_override = pm
	b.inertia = Vector3( s[ 1 ] * s[ 1 ] + s[ 2 ] * s[ 2 ], s[ 0 ] * s[ 0 ] + s[ 2 ] * s[ 2 ], s[ 0 ] * s[ 0 ] + s[ 1 ] * s[ 1 ] * 1.4 ) * float( K[ 4 ] ) / 12.
	var y0: float = K[ 2 ] * .82; for q: Array in [ [ Vector3( s[ 0 ] * .94, s[ 1 ] * .56 - y0, s[ 2 ] * .97 ), Vector3( 0, ( s[ 1 ] * .56 + y0 ) * .5, 0 ) ], [ Vector3( s[ 0 ] * .78, s[ 1 ] * .42, s[ 2 ] * ( .46 if s[ 1 ] < 2.2 else .80 ) ), Vector3( 0, s[ 1 ] * .76, 0. if s[ 1 ] < 2.2 else -s[ 2 ] * .07 ) ] ]: var c := CollisionShape3D.new(); var h := BoxShape3D.new(); h.size = q[ 0 ]; c.shape = h; c.position = q[ 1 ]; b.add_child( c )
	var bodym := MeshInstance3D.new(); bodym.mesh = P[ 0 ][ 0 ]; bodym.set_instance_shader_parameter( "own", own ); b.add_child( bodym ); hub.clear()
	for w in 4: var h := Node3D.new(); var mi := MeshInstance3D.new(); mi.mesh = P[ 0 ][ w + 1 ]; mi.set_instance_shader_parameter( "own", own ); h.add_child( mi ); h.position = P[ 1 ][ w + 1 ]; b.add_child( h ); hub.append( h ); sag[ w ] = 0.; was_sag[ w ] = 0.; turn[ w ] = 0.; spin[ w ] = 0.
	lamps.clear(); for sd: float in [ 1., -1. ]: var l := SpotLight3D.new(); l.position = Vector3( sd * s[ 0 ] * .34, K[ 2 ] * 2.0, s[ 2 ] * .5 + .05 ); l.rotation = Vector3( -.06, PI, 0 ); l.light_color = Color( 1., .90, .72 ); l.spot_range = 42.; l.spot_angle = 30.; l.spot_attenuation = 1.1; l.light_energy = 0.; l.shadow_enabled = Settings.q.tier > 1 and sd > 0.; l.visible = false; b.add_child( l ); lamps.append( l )
	stop_l = OmniLight3D.new(); stop_l.light_color = Color( 1., .08, .03 ); stop_l.omni_range = 3.5; stop_l.light_energy = 0.; stop_l.position = Vector3( 0, K[ 2 ] * 2.2, -s[ 2 ] * .5 - .15 ); b.add_child( stop_l )
	add_child( b ); b.global_transform = Transform3D( x.basis.orthonormalized(), x.origin + Vector3( 0, .06, 0 ) ); snd = {}; for q: String in [ "engine", "coast", "skid", "roll" ]: snd[ q ] = Sound.loop_at( q, b, -80., 7. )
func give() -> void:  # back among the scenery where it stands
	if b and is_instance_valid( b ): Land.core.things_put( id, b.global_transform ); Land.core.things_hide( id, false ); T().was = Vector3( 9e9, 0, 0 ); b.queue_free()
	b = null; id = -1; running = false
# ---- in and out
func seat( a: Actor ) -> Transform3D: var sd := 1. if a == kn.k else -1.; var x := b.global_transform; var o := x * Vector3( sd * .37, float( K[ 7 ] ) - .62, .05 ); return Transform3D( x.basis.orthonormalized(), o )
func board( i: int ) -> void:
	if on or not hop.is_empty(): return
	take( i ); var k := kn.k; k.hat_finish(); had = k.in_hand; had_shield = k.shield_on; k.in_hand = ""; k.shield_on = false; kn.swinging = false; kn.crouch_on = false; on = true; wait = 0.; hop[ k ] = { t = 0., from = k.global_position, in_ = true, yaw = k.yaw }; yaw = _yaw(); kn.cy = yaw; kn.cp = -.16; Sound.play( "cardoor", b.global_position ); start_t = 1.5; running = false; get_tree().create_timer( .55 ).timeout.connect( func() -> void: if on: Sound.play( "starter", b.global_position, -2. ) ); kn.did.emit( "car" ); last_v = Vector3.ZERO
	if not told: told = true; kn.hud.toast( "She turns over", "Forward and back to drive, left and right to steer, jump for the handbrake, reload for the horn" )
func join() -> void: mate = true; hop[ wife ] = { t = 0., from = wife.global_position, in_ = true, yaw = wife.yaw }; wife.say( [ "Do you even remember how?", "They will hear us in the next street.", "Slowly, Tomas. Slowly." ].pick_random(), "" ); Sound.play( "cardoor", b.global_position, -3. )
func drop() -> void:  # out of it at once: the story moves on
	if not on: return
	on = false; mate = false; running = false; kn.k.in_hand = had; kn.k.shield_on = had_shield; kn.k.model.visible = true; wife.model.visible = true; hop.clear(); give()
func shore( taken := Vector3.INF ) -> Vector3:  # a free place beside a door
	if b == null: return Vector3.INF
	var sp := get_world_3d().direct_space_state; var x := b.global_transform
	for q: Array in [ [ 1., .1 ], [ -1., .1 ], [ 1., -1.2 ], [ -1., -1.2 ], [ 1., 1.3 ], [ -1., 1.3 ], [ .3, -1.9 ], [ .3, 1.9 ] ]:
		var p := x * Vector3( q[ 0 ] * ( bb.size.x * .5 + .55 ), .4, q[ 1 ] * bb.size.z * .33 ); p.y = Land.height( p.x, p.z ); if taken != Vector3.INF and taken.distance_to( p ) < .8 or absf( p.y - x.origin.y ) > 1.6: continue
		var c := CapsuleShape3D.new(); c.radius = .32; c.height = 1.7; var pq := PhysicsShapeQueryParameters3D.new(); pq.shape = c; pq.transform = Transform3D( Basis(), p + Vector3( 0, 1.2, 0 ) ); pq.collision_mask = 1 | 8; if sp.intersect_shape( pq, 1 ).is_empty(): return p
	return Vector3.INF
func leave() -> void:
	var to := shore(); if to == Vector3.INF or absf( v ) > 3.: return
	var k := kn.k; on = false; running = false; k.in_hand = had; k.shield_on = had_shield; k.model.visible = true; k.global_position = seat( k ).origin; k.yaw = atan2( to.x - k.global_position.x, to.z - k.global_position.z ); k.rotation = Vector3( 0, k.yaw, 0 ); hop[ k ] = { t = 0., from = k.global_position, to = to, in_ = false, yaw = k.yaw }; kn.safe = to; kn.hv = Vector3.ZERO; kn.vy = 0.; Sound.play( "cardoor", b.global_position )
	if mate: mate = false; wife.model.visible = true; var t3 := shore( to ); wife.global_position = seat( wife ).origin; wife.yaw = k.yaw; wife.rotation = Vector3( 0, k.yaw, 0 ); hop[ wife ] = { t = -.3, from = wife.global_position, to = t3 if t3 != Vector3.INF else to + Vector3( .6, 0, .3 ), in_ = false, yaw = k.yaw }
func ride( a: Actor, dt: float ) -> bool:
	if hop.has( a ):
		var h: Dictionary = hop[ a ]; h.t = minf( 1., h.t + dt / .55 ); var k := smoothstep( 0., 1., h.t ); var x := seat( a ); var to: Vector3 = x.origin if h.in_ else h.to; a.global_position = ( h.from as Vector3 ).lerp( to, k ) + Vector3( 0, sin( k * PI ) * .16, 0 ); a.rotation = Vector3( 0, lerp_angle( h.yaw, x.basis.get_euler().y if h.in_ else h.yaw, k ), 0 )
		if h.t >= 1.: hop.erase( a ); if h.in_: a.model.visible = false
		return true
	a.global_transform = seat( a ); a.model.visible = false; return false
func drive( mv: Vector2, hard_: bool ) -> void: way = mv; fast = hard_; hand_ = kn.pressed( "jump" )
func go_() -> float: return maxf( absf( way.y ), absf( way.x ) )
func far_side() -> bool: return true
func honk() -> void: Sound.play( "horn", b.global_position, 0., 1., 20. ); Horde.me.hear( b.global_position, 60. )
func _yaw() -> float: var f := b.global_basis.z; return atan2( f.x, f.z )
# ---- what the road does to it: called for every tick of the physics
func _physics_process( dt: float ) -> void:
	if b == null or not is_instance_valid( b ) or n == null: return
	var x := b.global_transform; var up := x.basis.y; var f := x.basis.z; var lv := b.linear_velocity; v = lv.dot( f ); yaw = _yaw(); var spd := absf( v ); if not on or start_t > 0. or life <= 0.: way = Vector2.ZERO if not on else Vector2( way.x, 0 )
	# pedals
	var ask := way.y; var fwd_ := ask > .05 and not ( v < -1.2 ); var rev := ask < -.05 and v < 1.; back = rev or back and ask < -.05 and v < 1.; gas = move_toward( gas, ask if fwd_ else -ask * .8 if back else 0., dt * 3.4 ); brake = move_toward( brake, 1. if ( ask < -.05 and not back ) or ( ask > .05 and v < -1.2 ) else .0, dt * 6. ); if not on: brake = 1.; hand_ = true
	if on and absf( ask ) < .05: brake = maxf( brake, clampf( ( 4. - spd ) * .3, .03, .8 ) )  # off the pedals: the engine holds it back, then it is held
	var lim := lerpf( .62, .10, clampf( spd / 32., 0., 1. ) ** .7 ); steer = move_toward( steer, -way.x * lim, dt * lerpf( 1.9, 1.0, clampf( spd / 25., 0., 1. ) ) )
	# engine: the turns follow the driven wheels, the box changes up and down by itself
	var r: float = K[ 2 ]; var wr := absf( ( spin[ 2 ] + spin[ 3 ] ) * .5 ); var ratio: float = ( 3.2 if back else GEAR[ gear ] ) * FINAL; var want := clampf( wr * ratio * 9.55, 800. + gas * 900., 5600. ); rpm = lerpf( rpm, want if running else 0., 1. - exp( -9. * dt ) )
	if not back:
		if rpm > 4300. + gas * 700. and gear < 4: gear += 1
		elif rpm < 1700. + gas * 500. and gear > 0: gear -= 1
	var tq: float = K[ 5 ] * ( .62 + .38 * sin( clampf( rpm / 5600., 0., 1. ) * PI ) ) * gas * ( 1.12 if fast else .85 ) * ratio * ( 0. if not running or spd > K[ 6 ] * ( .25 if back else 1. ) else 1. ) * ( -1. if back else 1. ) * clampf( life / 40., .3, 1. ); var drag := lv * -( .42 + .42 * bb.size.x * bb.size.y * .35 ) * lv.length(); b.apply_central_force( drag )
	var m: float = K[ 4 ]; var kk := m * 9.8 / 4. / ( .11 if m < 2500. else .13 ); var cc := 2. * sqrt( kk * m / 4. ) * .42; var rest := .11 if m < 2500. else .13; var wet: float = clampf( n.wet, 0., 1. ); var sp := get_world_3d().direct_space_state; slide = 0.; var on_ground := 0; var Q := PhysicsRayQueryParameters3D.new(); Q.collision_mask = 1 | 8; Q.exclude = [ b.get_rid() ]
	for i in 4:
		var front := i < 2; var loc := Vector3( hub[ i ].position.x, r, K[ 0 if front else 1 ] ); var top := x * ( loc + Vector3( 0, .30, 0 ) ); Q.from = top; Q.to = top - up * ( .30 + r + .22 ); var h := sp.intersect_ray( Q ); var gy := Land.height( top.x, top.z ); var nn := Land.normal( top.x, top.z ); var len_ := 9.
		if h: len_ = top.distance_to( h.position ) - .30; nn = h.normal
		if up.y > .3: var l2 := ( top.y - gy ) / up.y - .30; if l2 < len_: len_ = l2; nn = Land.normal( top.x, top.z )
		var s := clampf( r - len_ + 0., -.22, .26 ); touch[ i ] = len_ < r + .20; was_sag[ i ] = sag[ i ]; sag[ i ] = s if touch[ i ] else move_toward( sag[ i ], -.12, dt * 1.6 ); hub[ i ].position.y = r + maxf( sag[ i ], -.12 ); var j := i ^ 1
		var driven: bool = K[ 8 ] == 1 or not front; if not touch[ i ]: spin[ i ] += ( tq / ( 4. if K[ 8 ] == 1 else 2. ) if driven else 0. ) / ( m * .02 * r * r + 1. ) * dt; spin[ i ] *= exp( -( .3 + brake * 8. ) * dt ); continue
		on_ground += 1; var pc := x * Vector3( loc.x, r + s - r, loc.z ); var arm := pc - x.origin; var pv := lv + b.angular_velocity.cross( pc - x * com ); var N := maxf( 0., kk * ( s + rest ) + cc * -pv.dot( nn ) + ( sag[ i ] - sag[ j ] ) * kk * .35 ); if s > .17: N += ( s - .17 ) * kk * 6.
		N = minf( N, m * 9.8 * 1.6 ); b.apply_force( nn * N, arm )
		var fd := f; if front: fd = f.rotated( up, steer )
		fd = ( fd - nn * fd.dot( nn ) ).normalized(); var sd := nn.cross( fd ).normalized(); var vf := pv.dot( fd ); var vs := pv.dot( sd ); var gl := Land.masks( pc.x, pc.z ).g if false else 0.; var mu := lerpf( 1.05, .72, wet ) * ( 1. if m < 5000. else .85 ); var top_f := mu * N
		var drive_ := tq / ( 4. if K[ 8 ] == 1 else 2. ) / r if driven else 0.; var bk := brake * mu * m * 9.8 * ( .30 if front else .20 ) + ( mu * m * 9.8 * .30 if hand_ and not front else 0. ) + m * 9.8 * .004; var quarter := m * .25; var Fx := drive_ - clampf( vf * quarter / dt * .8, -bk, bk ); var hold := mu * ( .62 if hand_ and not front and spd > 2. else 1. ) * N; var Fy := -vs * quarter / dt * .42; var a := atan2( absf( vs ), maxf( absf( vf ), 1.4 ) ); var cap := hold * ( 1. if a < .16 else lerpf( 1., .78, clampf( ( a - .16 ) / .5, 0., 1. ) ) ); Fy = clampf( Fy, -cap, cap ); var tot := Vector2( Fx, Fy ).length()
		var over := tot / maxf( top_f, 1. ); if over > 1.: Fx /= over; Fy /= over
		b.apply_force( fd * Fx + sd * Fy, arm + Vector3( 0, .10 * m / 1700. * .6, 0 ) * up.y ); var free := vf / r; spin[ i ] = lerpf( spin[ i ], 0. if bk > top_f * .95 and absf( vf ) > .5 else free + ( signf( tq ) * ( over - 1. ) * 9. if driven and over > 1. and absf( Fx ) > absf( Fy ) else 0. ), 1. - exp( -20. * dt ) ); var sl := maxf( clampf( ( a - .15 ) * 3., 0., 1. ) if absf( vs ) > 1.4 else 0., clampf( absf( spin[ i ] - free ) * r * .16, 0., 1. ) ); slide = maxf( slide, sl )
		if sl > .35 and puff_t < 0.: puff_t = .05; n.fx.puff( "dust" if wet < .4 else "mist", pc + Vector3( 0, .08, 0 ), -fd * .5 + Vector3( 0, .6, 0 ), .6 + sl )
	if on_ground == 0: pass
	elif up.y < .25 and lv.length() < 1.5: b.apply_torque( f * m * 9. * signf( x.basis.x.y ) )  # on its side: rock it back
	_hits( lv ); last_v = lv
func _hits( lv: Vector3 ) -> void:
	hit_t -= .016; var dv := lv - last_v; var c := b.get_colliding_bodies(); if c.is_empty(): return
	var was := last_v.length()
	for o: Node in c:
		if o.has_meta( "thing" ) and o is StaticBody3D and was > 2.6: _shove( o )
	var k := Vector3( dv.x, minf( absf( dv.y ), 6. ) * .3, dv.z ).length(); if k < 1.6 or hit_t > 0.: return
	hit_t = .25; hits += 1; var at := b.global_transform * Vector3( 0, .6, bb.size.z * .5 * signf( last_v.dot( b.global_basis.z ) ) ); Sound.play( "crash", at, clampf( -16. + k * 2.2, -16., 5. ), clampf( 1.25 - k * .03, .8, 1.25 ), 14. ); n.shake = maxf( n.shake, clampf( k * .09, .1, .9 ) ); n.fx.puff( "spark", at, Vector3.UP, clampf( k * .3, .5, 2.5 ) ); n.fx.puff( "dust", at, Vector3.UP, clampf( k * .3, .6, 2.5 ) ); life = maxf( 0., life - maxf( 0., k - 3. ) * 2.6 ); Horde.me.hear( at, 30. + k * 3. )
	if k > 7. and on: kn.harm( ( k - 6. ) * 3., Vector3.ZERO )
	if k > 5.: var ms: MeshInstance3D = b.get_child( 2 ); var w: Color = ms.get_instance_shader_parameter( "own" ); if w.g < .5: w.g = 1.; ms.set_instance_shader_parameter( "own", w ); Sound.play( "break", at )
	if life <= 0. and running: running = false; n.fx.puff( "smoke", at, Vector3.UP, 4. ); if on: kn.hud.toast( "She's done", "This one won't run again" )
func _shove( o: Node ) -> void:  # what stands in the street is only as fast as it is heavy
	var i: int = o.get_meta( "thing" ); var t := T(); var q: Dictionary = t.info[ Land.core.things_kind( i ) ]; if t.bodies.has( i ) or q.solid == "mesh" and q.kg > 1000. or q.kg > K[ 4 ] * 5.: return
	if t.bodies.size() > Things.MOST: return
	var r := t.wake( i ); if r: r.sleeping = false; r.collision_mask = 1 | 8; var d := last_v; var share: float = K[ 4 ] / ( K[ 4 ] + q.kg ); r.linear_velocity = d * share * .9; r.angular_velocity = Vector3( randf_range( -.5, .5 ), randf_range( -1., 1. ), 0 ) * minf( d.length() * .1, 1.5 ); b.linear_velocity = last_v * ( share if q.kg > 100. else .97 )
func step( dt: float ) -> void:
	if b == null or not is_instance_valid( b ): return
	puff_t -= dt; start_t -= dt; if on and start_t < 0. and not running and life > 0. and hop.is_empty(): running = true; rpm = 1100.; n.fx.puff( "smoke", b.global_transform * Vector3( -.4, .3, -bb.size.z * .5 - .2 ), -b.global_basis.z, 1.2 )
	for i in 4: turn[ i ] = fposmod( turn[ i ] + spin[ i ] * dt, TAU ); hub[ i ].basis = Basis( Vector3.UP, steer if i < 2 else 0. ) * Basis( Vector3( 1, 0, 0 ), turn[ i ] )
	var night: bool = ( n.skies.hour > 18.3 or n.skies.hour < 6.7 or n.storm > .7 ) and on and running; for l in lamps: l.visible = night; l.light_energy = 9. if night else 0.
	stop_l.light_energy = ( 1.6 if brake > .3 and on else .35 if night else 0. ); stop_l.visible = stop_l.light_energy > 0.
	var g := func( q: String, a: float, pt: float ) -> void: var p: AudioStreamPlayer3D = snd[ q ]; p.volume_db = lerpf( p.volume_db, linear_to_db( maxf( a, .0002 ) ), 1. - exp( -14. * dt ) ); p.pitch_scale = maxf( pt, .05 )
	var pit := rpm / 2000. * ( .82 if K[ 4 ] > 2500. else 1. ); g.call( "engine", ( .10 + .75 * gas ) if running else 0., pit ); g.call( "coast", ( .55 - .35 * gas ) if running else 0., pit ); g.call( "skid", slide * .8 * clampf( absf( v ) * .2, .2, 1. ), .85 + .3 * slide ); g.call( "roll", clampf( absf( v ) / 24., 0., .8 ), .6 + clampf( absf( v ) / 40., 0., .8 ) )
	noise_t -= dt; if on and running and noise_t < 0.: noise_t = .7; Horde.me.hear( b.global_position, 24. + 22. * gas )
	if on: _strike( dt )
	if life < 45. and running and puff_t < 0.: puff_t = .12; n.fx.puff( "smoke", b.global_transform * Vector3( 0, bb.size.y * .5, bb.size.z * .4 ), Vector3.UP, 1.4 )
	if on and not mate and not wife.stay and wife.visible and not hop.has( kn.k ):
		wait += dt; var dw := wife.global_position.distance_to( b.global_position ); if dw < 4. or wait > 5. and absf( v ) < 2.: join()
	if on and not mate and wait > 0. and not wife.stay and absf( v ) > 6. and wife.global_position.distance_to( b.global_position ) > 25.: join()
	if not on and hop.is_empty() and b.global_position.distance_to( kn.k.global_position ) > 70.: give()
func _strike( _dt: float ) -> void:  # what stands before the bumper
	var x := b.global_transform.affine_inverse(); var sp := b.linear_velocity.length(); if sp < 2.: return
	for a in Horde.me.L:
		if a.dead: continue
		var l := x * a.global_position; if absf( l.x ) < bb.size.x * .5 + .28 and absf( l.z ) < bb.size.z * .5 + .35 and l.y > -1.2 and l.y < bb.size.y:
			var d := b.linear_velocity.normalized(); a.hurt( sp * sp * 26. / ( 3. if a.kind == "brute" else 1. ), a.global_position + Vector3( 0, .9, 0 ), d ); a.knock = d * minf( sp * .8, 9. ); a.global_position += b.linear_velocity * .03; Sound.play( "thump", a.global_position, 2., .7 ); n.shake = maxf( n.shake, .25 ); b.linear_velocity *= .97 if a.kind != "brute" else .72; life -= .7 if a.kind != "brute" else 7.
