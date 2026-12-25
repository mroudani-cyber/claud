extends Node3D
# crowd.gd : people who run for their lives: each knows the way from where he stands ( make/town.py laid it out ), keeps off the others, off cars and off the man with the gun, stops when it is full, runs again. Nearest ones in full, others lighter
const Folk := preload( "res://src/folk.gd" ); const NAMES := [ "anna", "henrik", "jonas", "kofi", "lena", "mara", "piotr", "yuki" ]
var w: Node3D; var all := []; var names := NAMES; var sets := {}; var flow: PackedByteArray; var N := Vector2i(); var lo := Vector2(); var cell := .5; var shy := []; var held := false; var gate := 1e9; var over := 0; var fine := 5; var tick := 0.; var pool := []; var hurt: Callable; var t := 0.; var fear := 0.; var clips := [ "run", "run2", "walk", "react" ]; var past: Callable; var goal := 233.; var turn_ := 0
static func has() -> bool: return FileAccess.file_exists( "res://folk/x_anna.json" ) or FileAccess.file_exists( "res://folk/anna.json" )
func setup( world: Node3D, who := NAMES, best := 5 ):
	w = world; names = who; fine = best; var j: Dictionary = JSON.parse_string( FileAccess.get_file_as_string( "res://world/varen.flow.json" ) ); flow = FileAccess.get_file_as_bytes( "res://world/varen.flow" ); N = Vector2i( int( j.n[ 0 ] ), int( j.n[ 1 ] ) ); lo = Vector2( j.lo[ 0 ], j.lo[ 1 ] ); cell = j.cell
	for i in 20:
		var b := AnimatableBody3D.new(); b.sync_to_physics = false; b.collision_layer = 4; b.collision_mask = 0; b.set_meta( "kind", "flesh" ); b.set_meta( "civ", i ); var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = .24; s.height = 1.7; c.shape = s; c.position.y = .87; b.add_child( c ); b.position = Vector3( 0, -50, 0 ); add_child( b ); pool.append( [ b, -1 ] )
func room_at( p: Vector3 ) -> String: return "street" if p.x > 0. and p.x < 124. else "out" if p.x <= 0. else "bridge"
func set_( n: String, clip: String, lv: int, room: String ) -> Dictionary:
	var k := "%s|%s|%d|%s" % [ n, clip, lv, room ]
	if not sets.has( k ):
		var l := []; for i in ( 6 if lv == 0 else 48 ): l.append( [ Transform3D(), 0., 1., 0. ] )
		var mi := Folk.many( n, clip, l, w.pl.room_light( room ), lv ); mi.custom_aabb = AABB( Vector3( -60, -2, -40 ), Vector3( 310, 8, 90 ) ); add_child( mi ); mi.multimesh.visible_instance_count = 0; mi.visible = false; mi.layers = 2; if lv == 2: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		sets[ k ] = { mi = mi, mm = mi.multimesh, n = 0 }
	return sets[ k ]
func warm( rooms := [ "street" ] ):  # made before they are needed, or the picture stops
	for n in names: for c in clips: for r in rooms: for lv in ( [ 0, 1, 2 ] if fine > 0 else [ 1, 2 ] ): set_( n, c, lv, r )
func speed( n: String, c: String ) -> float: return maxf( .1, float( Folk.person( n ).clips[ c ].v ) )
func add( p: Vector3, calm := 0. ) -> Dictionary:
	var n: String = names[ all.size() % names.size() ]; var q := { n = n, p = p, v = Vector3.ZERO, clip = "react" if calm > 0. else "run2", pace = 1., start = randf() * 4., dye = randf_range( .02, 1. ), lane = randf_range( -.55, .55 ), quick = randf_range( .86, 1.14 ), yaw = randf() * TAU, wait = calm, i = all.size(), gone = false, tall = randf_range( .95, 1.05 ), stuck = 0., hold = 0. }; all.append( q ); return q
func cellat( p: Vector3 ) -> int:
	var x := int( ( p.x - lo.x ) / cell ); var z := int( ( p.z - lo.y ) / cell ); return -1 if x < 0 or z < 0 or x >= N.x or z >= N.y else x * N.y + z
func room_( p: Vector3 ) -> float: var i := cellat( p ); return 0. if i < 0 else flow[ N.x * N.y + i ] * .1
func way( p: Vector3 ) -> Vector3:
	var i := cellat( p ); if i < 0 or flow[ i ] == 0: return Vector3.ZERO
	var a := ( flow[ i ] - 1 ) / 253. * TAU - PI; return Vector3( sin( a ), 0, cos( a ) )
func spread( n: int, area: Rect2, calm := 0. ):  # so many people somewhere in here, where one can stand
	var had := 0; var tries := 0
	while had < n and tries < n * 40:
		tries += 1; var p := Vector3( randf_range( area.position.x, area.end.x ), 0, randf_range( area.position.y, area.end.y ) ); if room_( p ) < .35 or way( p ) == Vector3.ZERO: continue
		var ok := true
		for q in all: if not q.gone and q.p.distance_squared_to( p ) < .36: ok = false; break
		if ok: add( p, calm * randf_range( .3, 1. ) ); had += 1
func ground( p: Vector3 ) -> float: var a := absf( p.z ); return -.022 if p.x < 0. else -.015 - .0258 * maxf( 0., a - .4 ) if a < ( 4.56 if p.x < 125. else 4.86 ) else .018
func step( dt: float ):
	t += dt; tick -= dt; fear = maxf( 0., fear - dt * .1 ); if tick <= 0.: tick += .05; think( .05 )
	for q in all:
		if q.gone: continue
		q.p += q.v * dt; var y := ground( q.p ); q.p.y = lerpf( q.p.y, y, 1. - exp( -dt * 12. ) ); if q.v.length() > .3: q.yaw = lerp_angle( q.yaw, atan2( q.v.x, q.v.z ), 1. - exp( -dt * 7. ) )
func think( dt: float ):
	var grid := {}; var me: Vector3 = w.me.position; var mv: Vector3 = w.me.v; turn_ += 1
	for q in all:
		if q.gone: continue
		var c := Vector2i( floori( q.p.x ), floori( q.p.z ) ); if not grid.has( c ): grid[ c ] = []
		grid[ c ].append( q )
	var now: float = w.city.t
	for q in all:
		if q.gone: continue
		if q.p.x > goal: q.gone = true; over += 1; if past.is_valid(): past.call( q )
		if q.gone: continue
		q.wait -= dt; var top: float = speed( q.n, "run" ) * q.quick * ( .92 + .16 * minf( 1., fear ) ); var d := way( q.p ); if d == Vector3.ZERO: d = Vector3( 1, 0, -signf( q.p.z ) * .3 ).normalized()
		var side := Vector3( -d.z, 0, d.x ); var free: float = room_( q.p ); d = ( d + side * q.lane * clampf( free - .5, 0., 1. ) * .35 ).normalized(); var to := d * top
		if q.wait > 0. or held and q.p.x < gate and gate - q.p.x < 2.: to = Vector3.ZERO
		var c := Vector2i( floori( q.p.x ), floori( q.p.z ) ); var push := Vector3.ZERO; var before := 9.
		for x in range( -1, 2 ): for z in range( -1, 2 ): for o in grid.get( c + Vector2i( x, z ), [] ):
			if o == q: continue
			var k: Vector3 = q.p - o.p; k.y = 0.; var l := k.length(); if l < .82: push += k / maxf( l, .05 ) * ( .82 - l ) * 5.
			if l < 1.4 and -k.dot( d ) > l * .75: before = minf( before, l )
		if before < 1.4: to = to * clampf( ( before - .55 ) / .85, .12, 1. ) + side * ( .8 if q.i % 2 else -.8 ) * minf( 1., free )
		for s in shy:   # [ node, half length, half width ]
			if not is_instance_valid( s[ 0 ] ): continue
			var L: Vector3 = s[ 0 ].to_local( q.p ); var ex := absf( L.x ) - float( s[ 2 ] ) - .75; var ez := absf( L.z ) - float( s[ 1 ] ) - .75
			if ex < 0. and ez < 0.: var out := s[ 0 ].global_basis * ( Vector3( signf( L.x ), 0, 0 ) if ex > ez else Vector3( 0, 0, signf( L.z ) ) ) as Vector3; push += out * minf( 1.4, -maxf( ex, ez ) ) * 4.; to -= out * minf( 0., to.dot( out ) ) * .9
			elif ez < 2.2 and ez > 0. and ex < .1 and to.dot( s[ 0 ].global_basis.z * signf( L.z ) ) < 0.: to += s[ 0 ].global_basis.x * ( signf( L.x ) if absf( L.x ) > .15 else 1. ) * 2.2
		var m: Vector3 = q.p - me; m.y = 0.; var ml := m.length(); if ml < 1.5: push += m / maxf( ml, .05 ) * ( 1.5 - ml ) * ( 4. + mv.length() * .8 )
		elif ml < 9. and mv.length() > 5. and mv.normalized().dot( m / ml ) > .9: push += Vector3( -mv.z, 0, mv.x ).normalized() * ( 1. if Vector3( -mv.z, 0, mv.x ).dot( m ) > 0. else -1. ) * 2.4   # the machine comes: out of its way
		to = ( to + push ).limit_length( maxf( top, 2. ) ); var nx: Vector3 = q.p + ( q.v * .4 + to * .6 ) * .28
		if room_( nx ) < .12 or cellat( nx ) >= 0 and flow[ cellat( nx ) ] == 0:   # nobody runs into a wall
			if way( q.p ) != Vector3.ZERO: to = way( q.p ) * minf( to.length(), 1.8 )
		q.v = ( q.v as Vector3 ).lerp( to, 1. - exp( -dt * 5.5 ) ); var sp: float = q.v.length(); q.hold -= dt; var clip: String = q.clip
		if q.hold <= 0.: clip = "react" if sp < .35 else "walk" if sp < 1.75 else ( "run" if q.i % 2 else "run2" )
		if clip != q.clip: q.clip = clip; q.hold = .5; q.start = randf() * 3.; q.pace = 1.
		if clip != "react":   # feet that do not slide: the steps go as fast as he does
			var np := clampf( snappedf( sp / speed( q.n, clip ), .05 ), .45, 1.5 ); if absf( np - q.pace ) > .06: q.start += now * ( q.pace - np ); q.pace = np
	near_( me )
func near_( me: Vector3 ):  # those a bullet or a wheel could find have bodies
	var l := []; for q in all: if not q.gone and q.p.distance_squared_to( me ) < 3600.: l.append( [ q.p.distance_squared_to( me ), q ] )
	l.sort_custom( func( a, b ): return a[ 0 ] < b[ 0 ] )
	for i in pool.size(): var b: AnimatableBody3D = pool[ i ][ 0 ]; if i < l.size(): b.position = l[ i ][ 1 ].p; pool[ i ][ 1 ] = l[ i ][ 1 ].i
	else_( l.size() )
func else_( n: int ): for i in range( n, pool.size() ): if pool[ i ][ 1 ] >= 0: pool[ i ][ 0 ].position = Vector3( 0, -50, 0 ); pool[ i ][ 1 ] = -1
func draw():  # who is drawn how, for this picture
	for k in sets: sets[ k ].n = 0
	var c: Camera3D = get_viewport().get_camera_3d(); if c == null: return
	var e := c.global_position; var f := -c.global_basis.z; var wide := cos( deg_to_rad( minf( 88., c.fov * .5 * 1.9 + 8. ) ) ); var l := []
	for q in all:
		if q.gone: continue
		var d: Vector3 = q.p + Vector3( 0, .9, 0 ) - e; var s := d.length(); if s > 3. and d.dot( f ) / s < wide: continue
		l.append( [ s, q ] )
	l.sort_custom( func( a, b ): return a[ 0 ] < b[ 0 ] ); var i := 0
	for x in l:
		var q: Dictionary = x[ 1 ]; var lv := 0 if i < fine and x[ 0 ] < 7.5 else 1 if x[ 0 ] < 21. else 2; i += 1; var s := set_( q.n, q.clip, lv, room_at( q.p ) ); if s.n >= s.mm.instance_count: continue
		s.mm.set_instance_transform( s.n, Transform3D( Basis( Vector3.UP, q.yaw ).scaled( Vector3.ONE * float( q.tall ) ), q.p ) ); s.mm.set_instance_custom_data( s.n, Color( q.start, q.pace, q.dye, 0. ) ); s.n += 1
	for k in sets: var s: Dictionary = sets[ k ]; if s.mm.visible_instance_count != s.n: s.mm.visible_instance_count = s.n
	for k in sets: sets[ k ].mi.visible = sets[ k ].n > 0
func alive() -> int: return all.filter( func( q ): return not q.gone ).size()
# ---- one of them alone, with a part to play
class One extends Node3D:
	var n := ""; var w: Node3D; var mi := {}; var clip := ""; var path := PackedVector3Array(); var v := 0.; var top := 1.4; var face := INF; var yaw := 0.; var pace := 1.; var start := 0.; var then: Callable; var gy: Callable; var held := false; var dye := .0
	func setup( world: Node3D, name_: String, at: Vector3, yaw_: float, dye_ := .3, clips_ := [ "chat", "walk", "run2" ], room := "street" ):
		w = world; n = name_; position = at; yaw = yaw_; dye = dye_
		for c in clips_: var a: Array = []; for lv in [ 0, 1 ]: var m := Folk.many( n, c, [ [ Transform3D(), 0., 1., dye ] ], w.pl.room_light( room ), lv ); m.layers = 2; m.custom_aabb = AABB( Vector3( -1.5, -.5, -1.5 ), Vector3( 3, 3, 3 ) ); add_child( m ); m.visible = false; a.append( m ); mi[ c ] = a
		play( clips_[ 0 ] )
	func play( c: String ): if c != clip and mi.has( c ): clip = c; start = randf() * 3.; pace = 1.; put()
	func put(): for c in mi: for m in mi[ c ]: m.multimesh.set_instance_custom_data( 0, Color( start, pace, dye, 0. ) )
	func go( p: Array, quick := false, done := Callable() ): path = PackedVector3Array( p ); top = 3.2 if quick else 1.35; then = done
	func step( dt: float ):
		if not path.is_empty():
			var d := path[ 0 ] - position; d.y = 0.
			if d.length() < maxf( .12, v * dt * 1.5 ):
				path.remove_at( 0 )
				if path.is_empty():
					v = 0.; play( "chat" ); var tc := then; then = Callable()
					if tc.is_valid(): tc.call()
			else:
				var ty := atan2( d.x, d.z ); yaw = lerp_angle( yaw, ty, 1. - exp( -dt * 6. ) ); v = move_toward( v, top * clampf( cos( wrapf( ty - yaw, -PI, PI ) ), .1, 1. ), dt * 4. ); position += d.normalized() * v * dt; var c: String = "run2" if top > 2. else "walk"; play( c ); var np := clampf( snappedf( v / maxf( .1, float( Folk.person( n ).clips[ c ].v ) ), .1 ), .5, 1.4 ); if absf( np - pace ) > .09: start += w.city.t * ( pace - np ); pace = np; put()
		elif face != INF: yaw = lerp_angle( yaw, face, 1. - exp( -dt * 4. ) )
		if gy.is_valid(): position.y = lerpf( position.y, gy.call( position ), 1. - exp( -dt * 14. ) )
		rotation.y = yaw; var ca: Camera3D = get_viewport().get_camera_3d(); var close: bool = ca == null or ca.global_position.distance_to( global_position ) < 9.
		for k in mi: mi[ k ][ 0 ].visible = k == clip and close; mi[ k ][ 1 ].visible = k == clip and not close
