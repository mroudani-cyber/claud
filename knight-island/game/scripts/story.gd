class_name Story extends Node
# Tells the campaign: chapters made of beats, each beat a place to start again from. Words with voices, a camera that can leave him, a map table, a score that follows the fight.
static var me: Story
signal never
var g: Game; var pl: Player; var w: Wife; var H: Horde; var n: Nature; var on := false; var ch := 0; var beat := 0; var gen := 0; var L := {}; var obj := {}; var board := Board.new(); var cl := CanvasLayer.new(); var map := ColorRect.new(); var mm := ShaderMaterial.new(); var over := Overlay.new(); var bars := 0.; var bars_to := 0.; var cam_t := 0.; var shot := []; var sway := 0.; var skip := false; var voice := AudioStreamPlayer.new(); var mus := [ AudioStreamPlayer.new(), AudioStreamPlayer.new() ]; var mu := 0; var now_m := ""; var vol := [ -60., -60. ]; var duck := 0.; var things_: Array[ Node3D ] = []; var want := {}; var used_ := false; var clock := -1.; var clock_text := ""; var sub_ := []; var sub_t := 0.; var cards: Array = []; var card_t := 0.; var fight := false; var done := 0; var dof := CameraAttributesPractical.new(); var notes_ := {}; var hush := 0.; var marked := Vector3.INF; var deaths := 0; var played := 0.; var quick := false; var sky_ := []; var say_n := 0
var chapters: Array = []  # { title, where, beats = [ { at, yaw, hour, wx, run }, ... ] }
func start_( g_: Game ) -> void:
	me = self; g = g_; pl = g.player; w = g.wife; H = g.horde; n = g.nature; L = JSON.parse_string( FileAccess.get_file_as_string( "res://story/lines.json" ) ); lips = JSON.parse_string( FileAccess.get_file_as_string( "res://story/lips.json" ) ); feels = JSON.parse_string( FileAccess.get_file_as_string( "res://story/feel.json" ) ); cl.layer = 6; add_child( cl ); mm.shader = load( "res://shaders/brief.gdshader" ); map.material = mm; map.set_anchors_preset( Control.PRESET_FULL_RECT ); map.mouse_filter = Control.MOUSE_FILTER_IGNORE; map.visible = false; cl.add_child( map ); over.s = self; board.s = self
	for c: Control in [ over, board ]: c.set_anchors_preset( Control.PRESET_FULL_RECT ); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; cl.add_child( c )
	voice.bus = "Voice" if AudioServer.get_bus_index( "Voice" ) >= 0 else "Master"; add_child( voice ); for m: AudioStreamPlayer in mus: m.volume_db = -60.; m.bus = "Music" if AudioServer.get_bus_index( "Music" ) >= 0 else "Master"; add_child( m )
	dof.dof_blur_amount = .055; write()
func write() -> void: pass
# ---- begin, begin again, stop
func begin( c: int, b := 0 ) -> void:
	ch = clampi( c, 0, chapters.size() - 1 ); beat = b; on = true; g.menu( false ); pl.title = false; _run( true )
func stop() -> void: gen += 1; on = false; _clear(); music( "" ); pl.frozen = false; g.hud.show = true; H.town = true; H.clear(); w.hush = false; n.set_weather( Settings.opt.get( "weather", "auto" ) if Settings.opt.has( "weather" ) else "auto" )
func _clear() -> void:
	for t in things_: if is_instance_valid( t ): t.queue_free()
	things_.clear(); obj = {}; want = {}; clock = -1.; bars_to = 0.; bars = 0.; shot = []; map.visible = false; get_viewport().disable_3d = snap.is_valid(); cards = []; sub_t = 0.; over.title = ""; over.marks = []; over.way = []; voice.stop(); fight = false; _empty( false ); pl.film = false; pl.cam.attributes = null; board.dark = 0.; H.crowd = 1.; pl.k.visible = true; w.visible = true; marked = Vector3.INF
func _run( fresh: bool ) -> void:
	gen += 1; var m := gen; _clear(); H.clear(); var C: Dictionary = chapters[ ch ]; var B: Dictionary = C.beats[ beat ]; w.hush = true; w.stay = false
	if fresh and beat == 0 and C.has( "brief" ) and not quickstart: g.hud.show = false; pl.frozen = true; await brief( C )
	if gen != m: return
	quickstart = false; if fresh: board.dark = 1.; await _stage( B )
	if gen != m: return
	while gen == m:
		pl.spawn = pl.k.global_position; g.save_(); H.crowd = C.get( "crowd", .6 ); H.town = C.get( "town", true ); pl.frozen = false; g.hud.show = true; await ( B.run as Callable ).call()
		if gen != m: return
		beat += 1; played_b.call(); if beat < C.beats.size():
			B = C.beats[ beat ]; _drift( B ); continue
		beat = 0; ch += 1; done = maxi( done, ch )
		if ch >= chapters.size(): ch = 0; g.save_(); _end(); return
		g.save_(); _run( true ); return
func _end() -> void: stop(); g.menu( true ); g.menu_.open( "credits" )
func _drift( B: Dictionary ) -> void:  # on the way to the next place the day and the weather move towards what waits there
	if B.has( "wx" ) and B.wx != n.now_kind: n.set_weather( B.wx )
	var gap := fposmod( float( B.get( "hour", g.skies.hour ) ) - g.skies.hour, 24. ); if gap > 12.: gap = 0.
	n.hour_rate = maxf( B.get( "rate", 24. / 14400. ), gap / 200. )
func _stage( B: Dictionary ) -> void:  # everybody to their places while the picture is dark
	if B.has( "hour" ): g.skies.hour = B.hour
	n.set_weather( B.get( "wx", "cloudy" ), true ); n.hour_rate = B.get( "rate", 24. / 14400. ); for b_: Boat in g.boats: b_.drop()
	g.car.drop()
	pl.place( B.at, B.get( "yaw", 0. ) ); pl.k.dead = false; pl.k.health = 100.; pl.stamina = 1.; w.warp( pl.k.global_position ); w.visible = not B.get( "alone", false ); w.stay = B.get( "alone", false ); if B.has( "elin" ): w.global_position = B.elin; w.global_position.y = Land.height( B.elin.x, B.elin.z )
	pl.camera( 1. ); var e := pl.cam.global_position; g.town.follow( e, pl.k.global_position, g.skies.sun_now, 1. ); g.scatter.follow( pl.k.global_position, true ); g.grass.follow( pl.k.global_position ); g.reef.follow( pl.k.global_position, true ); for i in ( 3 if quick else 14 ): await get_tree().process_frame
	create_tween().tween_property( board, "dark", 0., .1 if quick else 1.2 )
# ---- what a beat may ask for. Each of them quietly never returns once the beat has been started afresh
func _f( m: int ) -> void:
	await get_tree().process_frame
	while g.paused: await get_tree().process_frame
	if gen != m: await never
func wait( s: float ) -> void:
	var m := gen; var t := 0.; if quick: s = minf( s, .05 )
	while t < s: await _f( m ); t += get_process_delta_time()
func fade( a: float, s := .8 ) -> void: var tw := create_tween(); tw.tween_property( board, "dark", a, s if not quick else .05 ); await wait( s )
func line( k: String, gap := .28 ) -> void:
	var m := gen; var q: Array = L[ k ]; skip = false; var s := load( "res://story/vo/%s.ogg" % k ) as AudioStream; voice.stream = s; voice.play(); sub_ = [ q[ 1 ], q[ 2 ], q[ 0 ] ]; var T: float = q[ 3 ]; sub_t = T + .5; duck = T + .2; say_n += 1; if quick: T = .02; voice.stop(); sub_t = 0.
	if q[ 0 ] == "e" and w.visible and w.speed < .4 and not w.busy() and shot.is_empty() and T > 1.6: w.act( "talk", 1., false, .3, .5 )
	var fc: Face = w.face if q[ 0 ] == "e" else pl.k.face if q[ 0 ] == "k" else null; if fc and lips.has( k ) and not map.visible: fc.say( lips[ k ][ 1 ], lips[ k ][ 0 ], feels.get( k, "" ) )
	var t := 0.; while t < T and not skip: await _f( m ); t += get_process_delta_time()
	if fc: fc.hush()
	if skip: voice.stop(); sub_t = .1; duck = 0.; skip = false
	await wait( gap )
func talk( ks: Array, gap := .30 ) -> void:
	for k: String in ks: await line( k, gap )
func voices( ks: Array ) -> void: talk( ks )  # while the game goes on
func aim( text: String, at := Vector3.INF, r := 0. ) -> void: obj = { text = text, at = at, r = r, t = 0. }; if text != "": Sound.ui( "tick", -14. )
func go( at: Vector3, r: float, text: String, both := false ) -> void:
	var m := gen; at.y = Land.height( at.x, at.z ); aim( text, at, r ); if quick: pl.place( at + Vector3( r * .3, 0, 0 ), pl.cy ); w.warp( pl.k.global_position ); await wait( .3 )
	while true:
		var d := Vector2( pl.k.global_position.x - at.x, pl.k.global_position.z - at.z ).length(); if d < r and ( not both or not w.visible or w.global_position.distance_to( pl.k.global_position ) < 9. ): break
		await _f( m )
	obj = {}
func prop( nm: String, at: Vector3, yaw := 0., s := 1. ) -> MeshInstance3D:  # one of the City's own things
	var T: Things = g.town.things; var o := MeshInstance3D.new(); for k in T.info.size(): if T.info[ k ].name == nm: o.mesh = ( T.sets[ k * 3 ] as MultiMeshInstance3D ).multimesh.mesh
	add_child( o ); o.global_transform = Transform3D( Basis( Vector3.UP, yaw ).scaled( Vector3.ONE * s ), Vector3( at.x, Land.height( at.x, at.z ) + at.y, at.z ) ); o.set_instance_shader_parameter( "own", Color( randf(), 0, 0, .35 ) ); things_.append( o ); return o
func use_at( at: Vector3, text: String, obj_text: String, r := 1.9, hold_s := 1.2, clip := "gather" ) -> void:
	var m := gen; at.y = Land.height( at.x, at.z ); aim( obj_text, at, r ); want = { at = at, text = text, r = r }; used_ = false; if quick: pl.place( at + Vector3( .8, 0, 0 ), pl.cy ); await wait( .1 ); used_ = true
	while not used_: await _f( m )
	want = {}; obj = {}; if clip != "": pl.k.act( clip, 1.6, false )
	await wait( hold_s )
func seek( places: Array, model: String, text: String, obj_text: String, found: Array ) -> void:  # several things to look for, in any order; each has its words
	var m := gen; var left: Array = []; for i in places.size(): var p: Vector3 = places[ i ]; left.append( { at = Vector3( p.x, Land.height( p.x, p.z ), p.z ), o = prop( model, Vector3( p.x, .02, p.z ), i * 1.7 ) } )
	var c := 0
	var near_ := func() -> Dictionary:
		var b: Dictionary = left[ 0 ]; for q: Dictionary in left: if q.at.distance_to( pl.k.global_position ) < b.at.distance_to( pl.k.global_position ): b = q
		return b
	while left:
		var best: Dictionary = near_.call(); var tx := "%s  %d of %d" % [ obj_text, c, places.size() ]; aim( tx, best.at, 1.9 ); want = { at = best.at, text = text, r = 2.0 }; used_ = false
		if quick: pl.place( best.at + Vector3( .8, 0, 0 ), pl.cy ); await wait( .1 ); used_ = true
		while not used_: await _f( m ); best = near_.call(); obj.at = best.at; want.at = best.at
		want = {}; pl.k.act( "gather", 1.6, false ); left.erase( best ); if is_instance_valid( best.o ): best.o.queue_free()
		if found.size() > c and found[ c ] != "": await line( found[ c ] )
		else: await wait( .8 )
		c += 1
	obj = {}
func foe( k: String, at: Vector3, state := "sleep", yaw := INF ) -> Horde.Ashen:
	var a := H.spawn( k, Vector3( at.x, Land.height( at.x, at.z ), at.z ), randf() * TAU if yaw == INF else yaw, state ); a.story = true; a.seen = 60.; a.to = pl.k.global_position; if state == "search": a.t = -.2
	return a
func ring_( at: Vector3, lo: float, hi: float ) -> Vector3:  # an open place round here, out of his sight if there is one
	var b := at; for i in 60:
		var an := randf() * TAU; var p := at + Vector3( sin( an ), 0, cos( an ) ) * randf_range( lo, hi ); if Land.height( p.x, p.z ) < .05 or not Land.core.horde_open( p.x, p.z ): continue
		b = p; var v := p - pl.cam.global_position; if v.normalized().dot( -pl.cam.global_basis.z ) < .5: break
	return b
func kill( list: Array, text: String ) -> void:
	var m := gen; aim( text ); fight = true; if quick: for a in list: if is_instance_valid( a ) and not a.dead: a.hp = 0.; a.die( Vector3.FORWARD, 30., false )
	while true:
		var left: Array = list.filter( func( a: Variant ) -> bool: return is_instance_valid( a ) and not a.dead ); if left.is_empty(): break
		var c := Vector3.ZERO; var nd := 1e9; for a in left: if a.global_position.distance_to( pl.k.global_position ) < nd: nd = a.global_position.distance_to( pl.k.global_position ); c = a.global_position
		obj.at = c; obj.soft = true; obj.text = "%s  %d left" % [ text, left.size() ] if left.size() > 1 else text; await _f( m )
	fight = false; obj = {}
func waves( at: Vector3, sets_: Array, text: String, lo := 22., hi := 40., from := Vector3.INF ) -> void:
	for i in sets_.size():
		var A: Array = []; for k: String in sets_[ i ]: A.append( foe( k, ring_( at, lo, hi ) if from == Vector3.INF else ring_( from, 0., 14. ), "hunt" ) )
		await kill( A, "%s  %d of %d" % [ text, i + 1, sets_.size() ] if sets_.size() > 1 else text ); await wait( 2.4 )
func hold( at: Vector3, r: float, secs: float, text: String, kinds: Array, most: int, extra := Callable() ) -> void:  # stay here until the time is up
	var m := gen; at.y = Land.height( at.x, at.z ); aim( text, at, r ); obj.zone = true; fight = true; clock_text = text; var T := secs if not quick else 1.; var t := 0.; var nx := 0.; var away := 0.; var mine: Array = []; var fired := false
	while t < T:
		await _f( m ); var dt := get_process_delta_time(); var inside := Vector2( pl.k.global_position.x - at.x, pl.k.global_position.z - at.z ).length() < r; if inside: t += dt; away = 0.
		else: away += dt
		clock = T - t; nx -= dt; mine = mine.filter( func( a: Variant ) -> bool: return is_instance_valid( a ) and not a.dead )
		if nx < 0. and mine.size() < most: nx = randf_range( .8, 2.2 ); mine.append( foe( kinds.pick_random(), ring_( at, 26., 46. ), "hunt" ) )
		for a in mine: a.seen = 9.
		if extra.is_valid() and not fired and t > T * .5: fired = true; extra.call()
	clock = -1.; fight = false; obj = {}; for a in mine: if is_instance_valid( a ): a.story = false; a.state = "wander"
func _calm() -> void:  # nobody talks with a wound in him or something at his throat: he stands, and what hunted him has lost him
	var k := pl.k; if k.dead: k.dead = false; k.act_until = 0.; pl.dead_t = 0.; g.hud.fade = 0.
	k.stop_act(); k.health = maxf( k.health, 60. ); pl.hurt = 0.; pl.roll = -1.; k.tumble = false; k.crouching = false
	for a: Horde.Ashen in H.L:
		if a.dead or a.global_position.distance_to( k.global_position ) > 40. or not a.state in [ "hunt", "scream", "reel", "search", "wander", "down", "up" ]: continue
		a.strike = -1.; a.global_position = ring_( k.global_position, 42., 70. ); a.state = "wander"; a.t = 0.; a.to = a.global_position + ( a.global_position - k.global_position ).normalized() * 20.
func film( shots: Array, keys: Array = [], keep := false ) -> void:  # [ seconds, from, to, look from, look to, fov, fov ]
	var m := gen; skip_shot = false; if not pl.film: _calm()
	pl.film = true; pl.frozen = true; g.hud.show = false; bars_to = 1.; g.hud.c.drop(); _empty( true ); if Settings.q.tier > 1: pl.cam.attributes = dof
	if keys: _words( keys, m )
	for a0: Array in shots:
		var a := _free( a0 ); var T: float = a[ 0 ] if not quick else .02; shot = a; cam_t = 0.; skip = false
		if snap.is_valid(): cam_t = T * .6; await snap.call( "c%02d_b%d" % [ ch + 1, beat + 1 ] )
		while cam_t < T: await _f( m ); cam_t += get_process_delta_time()
	while keys and not said_: await _f( m )
	shot = []; if not keep: film_end()
func _trees( st: String, p: Vector3, r: float ) -> Array:
	var out := []; var sc := n.scatter; var A: PackedFloat32Array = sc.data[ st ]; var C := {}; var m := int( ceil( r / 40. ) ); for i in range( -m, m + 1 ): for j in range( -m, m + 1 ): C[ sc.cell_of( p.x + i * 40., p.z + j * 40. ) ] = 1
	for c: int in C:
		for q: Array in sc.parts[ st ].get( c, [] ):
			for i in range( q[ 1 ], q[ 1 ] + q[ 2 ] ): var o := i * 16; if A[ o + 13 ] < .5 and Vector2( A[ o + 3 ] - p.x, A[ o + 11 ] - p.z ).length() < r: out.append( i )
	return out
func _free( s: Array ) -> Array:  # no camera stands in a tree, a wall or behind one: it walks round what it looks at until the view is open
	if s.size() < 5: return s
	var R := []; var sc := n.scatter; var mid: Vector3 = ( s[ 1 ] + s[ 3 ] ) * .5; var wide: float = ( s[ 1 ] as Vector3 ).distance_to( s[ 3 ] )
	for st: String in Scatter.TREE.keys():
		for i: int in _trees( st, mid, minf( wide * .5 + 26., 90. ) ):
			var x := sc.xform( st, i ); var ab: AABB = ( sc.meshes[ st + "0" ][ sc.variant( st, i ) ] as Mesh ).get_aabb(); var k := x.basis.y.length(); R.append( [ x.origin, ab.size.x * k * .42, ab.size.y * k * ( .12 if st == "fir" else .30 if st == "broad" else 0. ), ab.size.y * k ] )
	var sp := g.get_world_3d().direct_space_state
	var bad := func( a: Vector3, l: Vector3 ) -> float:
		var hit := sp.intersect_ray( PhysicsRayQueryParameters3D.create( a, a + ( l - a ) * .94, 1 | 8 ) ); if hit and ( hit.position as Vector3 ).distance_to( l ) > wide * ( .4 if wide > 12. else .12 ): return 12. + 6. * ( 1. - a.distance_to( hit.position ) / maxf( wide, .1 ) )  # a wall; the house one looks at is none
		if wide < 30. and sp.intersect_ray( PhysicsRayQueryParameters3D.create( l, l + ( a - l ) * .98, 1 | 8 ) ): return 12.
		var c := 0.; for q: Actor in [ pl.k, w ]:
			var hd := q.global_position + Vector3( 0, 1.55, 0 ); if hd.distance_to( l ) < .55 or wide > 12.: continue
			var u := clampf( ( hd - a ).dot( l - a ) / maxf( ( l - a ).length_squared(), .01 ), 0., 1. ); if hd.distance_to( a + ( l - a ) * u ) < .30 or hd.distance_to( a ) < .35: c += 5.  # nobody's head before the one who speaks
		for sd: float in ( [ -1., 1. ] if wide > 1.5 and wide < 12. else [] ):  # nor half a wall at the edge of the picture
			var e := l + ( l - a ).cross( Vector3.UP ).normalized() * sd * wide * .26; var h2 := sp.intersect_ray( PhysicsRayQueryParameters3D.create( a, e, 1 | 8 ) ); if h2 and a.distance_to( h2.position ) < wide * .7: c += 3.
		var A := Vector2( a.x, a.z ); var D := Vector2( l.x, l.z ) - A; var len2 := maxf( D.length_squared(), .01 )
		for t: Array in R:  # the line of sight against every crown: a cone over a bare trunk
			var o: Vector3 = t[ 0 ]; var O := Vector2( o.x, o.z ); var k := clampf( ( O - A ).dot( D ) / len2, 0., .97 ); var off := O.distance_to( A + D * k ); if off > t[ 1 ] + .5: continue
			var h: float = lerpf( a.y, l.y, k ) - o.y; if h < 0. or h > t[ 3 ]: continue
			var rr: float = maxf( t[ 1 ] * ( 1. - .75 * ( h - t[ 2 ] ) / maxf( t[ 3 ] - t[ 2 ], .1 ) ), .35 ) if h > t[ 2 ] else .35; if off < rr + ( .6 if k < .1 else 0. ): c += 6. if k < .15 else 2.
		return c
	var best := s; var bc: float = bad.call( s[ 1 ], s[ 3 ] ) + bad.call( s[ 2 ], s[ 4 ] ); if bc < .5: return s
	var C := []
	for up: float in ( [ 0., 1.5, 4., 9., 16. ] if wide > 6. else [ 0., .35 ] ):
		for i in 24: var ang := ( ( i + 1 ) / 2 ) * ( 1. if i % 2 else -1. ) * TAU / 24.; if wide <= 40. or absf( ang ) < .9: C.append( [ absf( ang ) * .9 + up * .15, ang, up ] )
	C.sort_custom( func( x: Array, y: Array ) -> bool: return x[ 0 ] < y[ 0 ] )
	for q: Array in C:
		if q[ 0 ] >= bc: break
		var a: Vector3 = s[ 3 ] + ( s[ 1 ] - s[ 3 ] ).rotated( Vector3.UP, q[ 1 ] ) + Vector3( 0, q[ 2 ], 0 ); var b: Vector3 = s[ 4 ] + ( s[ 2 ] - s[ 4 ] ).rotated( Vector3.UP, q[ 1 ] ) + Vector3( 0, q[ 2 ], 0 ); a.y = maxf( a.y, Land.height( a.x, a.z ) + .3 ); b.y = maxf( b.y, Land.height( b.x, b.z ) + .3 ); var c: float = bad.call( a, s[ 3 ] ) + bad.call( b, s[ 4 ] ) + q[ 0 ]
		if c < bc: bc = c; best = s.duplicate(); best[ 1 ] = a; best[ 2 ] = b
	return best
var said_ := true; var snap := Callable(); var held := []; var bare := true; var lips := {}; var feels := {}; var played_b := func() -> void: pass
func _words( keys: Array, m: int ) -> void: said_ = false; await talk( keys, .45 ); if gen == m: said_ = true
func _empty( on_: bool ) -> void:  # nobody talks to his wife with a sword in his hand and a steel lid on his face
	var k := pl.k
	if k.swimming or pl.boat.on or g.car.on: return
	if on_ and held.is_empty():
		k.hat_finish(); held = [ k.in_hand, k.shield_on, k.helm ]; k.in_hand = ""; k.shield_on = false; k.blocking = false
		if bare: k.set_helm( false )
	elif not on_ and held: k.in_hand = held[ 0 ]; k.shield_on = held[ 1 ]; k.set_helm( held[ 2 ] ); held = []
func film_end() -> void: _empty( false ); pl.film = false; pl.frozen = false; g.hud.show = true; bars_to = 0.; pl.cam.attributes = null; pl.cam_at = pl.k.global_position + Vector3( 0, 1.5, 0 ); shot = []
func card( rows: Array, s := 6. ) -> void: cards = rows; card_t = s
func face( a: Node3D, p: Vector3 ) -> void: a.yaw = atan2( p.x - a.global_position.x, p.z - a.global_position.z ); a.rotation.y = a.yaw; if a == pl.k: pl.cy = a.yaw
func pose( who: Actor, at: Vector3, look: Vector3 ) -> void:
	who.global_position = Vector3( at.x, Land.height( at.x, at.z ) + .03, at.z );
	if who == pl.k: pl.hv = Vector3.ZERO; pl.vy = 0.; pl.safe = who.global_position; pl.top_y = who.global_position.y
	face( who, look )
func at_( a: Vector3, up := 0. ) -> Vector3: return Vector3( a.x, Land.height( a.x, a.z ) + up, a.z )
func music( nm: String, over_s := 2.5 ) -> void:
	if nm == now_m: return
	now_m = nm; mu = 1 - mu; var p: AudioStreamPlayer = mus[ mu ]; if nm == "": p.stop(); return
	var s: AudioStreamOggVorbis = load( "res://story/music/%s.ogg" % nm ); s.loop = true; p.stream = s; p.volume_db = -60.; vol[ mu ] = -50.; p.play()
# ---- the map table
func brief( C: Dictionary ) -> void:
	var m := gen; music( "brief" ); map.visible = true; get_viewport().disable_3d = true; mm.set_shader_parameter( "lit", 0. ); create_tween().tween_method( func( v: float ) -> void: mm.set_shader_parameter( "lit", v ), 0., 1., 1.6 ); over.title = C.title; over.head = C.where; over.t = 0.; bars_to = 1.; bars = 1.; board.dark = 0.; over.n_ = ch + 1
	mm.set_shader_parameter( "tint", C.get( "tint", Vector3( 1., .62, .28 ) ) ); var i := 0
	for a: Dictionary in C.brief:
		mm.set_shader_parameter( "glitch", 1. ); create_tween().tween_method( func( v: float ) -> void: mm.set_shader_parameter( "glitch", v ), 1., 0., .35 ); Sound.ui( "tick", -8. ); over.marks = a.get( "marks", [] ); over.way = a.get( "way", [] ); over.mt = 0.; mm.set_shader_parameter( "burn", 0. )
		var live: bool = a.has( "live" ); var T_: float = L[ a.say ][ 3 ] if a.has( "say" ) else 4.; var T: float = a.get( "t", L[ a.say ][ 3 ] + .9 if a.has( "say" ) else 3.5 ) if not quick else .02; map.visible = not live; get_viewport().disable_3d = not live or snap.is_valid(); pl.film = live; if live: shot = [ T_ ] + a.live; cam_t = 0.; if a.has( "at" ): pl.k.global_position = at_( a.at ); if a.has( "hour" ): g.skies.hour = a.hour
		if a.has( "say" ): line( a.say )
		var t := 0.; skip = false
		if snap.is_valid():
			var u := .75; cam_t = T_ * u; if not live: look( ( a.eye[ 0 ] as Vector3 ).lerp( a.eye[ 1 ], u ), ( a.to[ 0 ] as Vector3 ).lerp( a.to[ 1 ], u ), lerpf( a.fov[ 0 ], a.fov[ 1 ], u ) if a.has( "fov" ) else 38., 2.2, a.get( "ring", Vector3.INF ) )
			over.t = 9.; over.mt = 6.; if a.has( "burn" ): mm.set_shader_parameter( "burn", .5 )
			await snap.call( "m%02d_%d" % [ ch + 1, i + 1 ] )
		while t < T:
			await _f( m ); t += get_process_delta_time(); if skip_shot: skip_shot = false; voice.stop(); sub_t = 0.; break
			var k := smoothstep( 0., 1., t / T ) * .75 + t / T * .25; cam_t = t
			if a.has( "burn" ): mm.set_shader_parameter( "burn", t / T )
			if not live: look( ( a.eye[ 0 ] as Vector3 ).lerp( a.eye[ 1 ], k ), ( a.to[ 0 ] as Vector3 ).lerp( a.to[ 1 ], k ), lerpf( a.fov[ 0 ], a.fov[ 1 ], k ) if a.has( "fov" ) else 38., t, a.get( "ring", Vector3.INF ) )
		i += 1
	create_tween().tween_property( board, "dark", 1., .5 ); await wait( .5 ); map.visible = false; get_viewport().disable_3d = snap.is_valid(); over.title = ""; over.marks = []; over.way = []; bars_to = 0.; shot = []; pl.film = false; pl.cam.attributes = null; music( C.get( "music", "dread" ) )
func look( e: Vector3, to: Vector3, fov: float, t: float, ring := Vector3.INF ) -> void:
	e += Vector3( sin( t * .7 ), sin( t * .9 + 1. ) * .6, sin( t * .6 + 2. ) ) * e.distance_to( to ) * .0014; var b := Basis.looking_at( to - e ); var s := get_viewport().get_visible_rect().size; var tn := tan( deg_to_rad( fov ) * .5 ); over.e = e; over.b = b; over.tn = tn
	mm.set_shader_parameter( "eye", e ); mm.set_shader_parameter( "cx", b.x ); mm.set_shader_parameter( "cy", b.y ); mm.set_shader_parameter( "cz", b.z ); mm.set_shader_parameter( "tan_", tn ); mm.set_shader_parameter( "aspect", s.x / s.y ); mm.set_shader_parameter( "ring", Vector4( ring.x, ring.z, fmod( t * 170., 520. ), 1. - fmod( t * 170., 520. ) / 520. ) if ring != Vector3.INF else Vector4.ZERO ); mm.set_shader_parameter( "far_", maxf( 1800., e.y * 5. ) )
# ---- every frame
func _process( dt: float ) -> void:
	if g == null: return
	for i in 2: vol[ i ] = move_toward( vol[ i ], ( -13. if now_m in [ "fight", "brief" ] else -15. ) - ( 7. if duck > 0. else 0. ) if i == mu and now_m != "" else -60., dt * ( 26. if i == mu else 16. ) ); mus[ i ].volume_db = vol[ i ]; if vol[ i ] < -58. and i != mu and mus[ i ].playing: mus[ i ].stop()
	if not on: board.queue_redraw(); return
	voice.stream_paused = g.paused; if g.paused: board.queue_redraw(); return
	played += dt; duck -= dt; sub_t -= dt; card_t -= dt; bars = move_toward( bars, bars_to, dt * 1.6 ); w.line_t = maxf( w.line_t, 20. ); sway += dt; if obj: obj.t = obj.get( "t", 0. ) + dt
	if shot.size() > 4 and not map.visible:
		if not g.car.on: pl.k.model.visible = true; w.model.visible = true
		var T: float = maxf( shot[ 0 ], .01 ); var k := clampf( cam_t / T, 0., 1. ); k = lerpf( k, smoothstep( 0., 1., k ), .7 ); var a: Vector3 = ( shot[ 1 ] as Vector3 ).lerp( shot[ 2 ], k ); var l: Vector3 = ( shot[ 3 ] as Vector3 ).lerp( shot[ 4 ], k ); var gy := Land.height( a.x, a.z ) + .12; a.y = maxf( a.y, gy )
		a += Vector3( sin( sway * .83 ) + sin( sway * 2.1 ) * .3, sin( sway * 1.07 + 2. ) + sin( sway * 1.9 ) * .3, sin( sway * .71 + 4. ) ) * .010; l += Vector3( sin( sway * .9 + 3. ), sin( sway * 1.3 ), sin( sway * .77 ) ) * .012 * a.distance_to( l ) * .2; pl.cam.global_transform = Transform3D( Basis.looking_at( l - a ), a ); pl.cam.fov = lerpf( shot[ 5 ] if shot.size() > 5 else 40., shot[ 6 ] if shot.size() > 6 else ( shot[ 5 ] if shot.size() > 5 else 40. ), k ); pl.fov_now = pl.cam.fov
		var d := a.distance_to( l ); dof.dof_blur_far_enabled = d < 14.; dof.dof_blur_far_distance = d * 1.35 + 1.; dof.dof_blur_far_transition = d * 2. + 3.; dof.dof_blur_near_enabled = d < 14. and d > 2.4; dof.dof_blur_near_distance = d * .55; dof.dof_blur_near_transition = d * .3
	if fight != ( now_m == "fight" ) and not map.visible and now_m != "brief":
		if fight and H.near( pl.k.global_position, 24. ) > 0: calm = now_m; music( "fight" )
		elif not fight: music( calm )
	if pl.k.dead and pl.dead_t > 3.9 and not falling: _fell()
	over.t += dt; over.mt += dt; over.visible = map.visible; if map.visible: over.queue_redraw()
	board.queue_redraw()
var calm := "dread"; var falling := false
func _fell() -> void:
	falling = true; deaths += 1; board.dark = 1.; gen += 1; await get_tree().create_timer( .5 ).timeout; pl.k.dead = false; pl.k.health = 100.; pl.k.act_until = 0.; pl.k.stop_act(); g.hud.fade = 0.; falling = false; music( chapters[ ch ].get( "music", "dread" ) ); quickstart = true; _run( true )
var quickstart := false
func hint() -> Dictionary:  # what the hands find to do here
	if not on or want.is_empty(): return {}
	return { do = "story", text = want.text } if pl.k.global_position.distance_to( want.at ) < want.r + .4 or Vector2( pl.k.global_position.x - want.at.x, pl.k.global_position.z - want.at.z ).length() < want.r else {}
func _input( e: InputEvent ) -> void:
	if not on or g.paused: return
	if ( map.visible or pl.film ) and ( e is InputEventScreenTouch and e.pressed or e.is_action_pressed( "use" ) or e.is_action_pressed( "jump" ) or e is InputEventMouseButton and e.pressed ): skip = true; cam_t = 1e6; skip_shot = true
var skip_shot := false
func save_() -> Dictionary: return { ch = ch, beat = beat, done = done, played = played, deaths = deaths, on = on }
func load_( d: Dictionary ) -> void: ch = int( d.get( "ch", 0 ) ); beat = int( d.get( "beat", 0 ) ); done = int( d.get( "done", 0 ) ); played = d.get( "played", 0. ); deaths = int( d.get( "deaths", 0 ) )
func begun() -> bool: return ch > 0 or beat > 0
# ---- words, bars, marks on the picture of the game
class Board extends Control:
	var s: Story; var dark := 0.; var tf: Font; var sf: Font
	func _ready() -> void: tf = load( "res://ui/title.woff2" ); sf = load( "res://ui/text.woff2" )
	func words( f: Font, p: Vector2, t: String, z: int, c: Color, al := 0. ) -> void: var wd := f.get_string_size( t, HORIZONTAL_ALIGNMENT_LEFT, -1, z ).x; draw_string_outline( f, p - Vector2( wd * al, 0 ), t, HORIZONTAL_ALIGNMENT_LEFT, -1, z, 9, Color( 0, 0, 0, c.a * .55 ) ); draw_string( f, p - Vector2( wd * al, 0 ), t, HORIZONTAL_ALIGNMENT_LEFT, -1, z, c )
	func _draw() -> void:
		if not s.on: return
		var B := Hud.BONE; var G := Hud.GOLD; if dark > .001: draw_rect( Rect2( Vector2.ZERO, size ), Color( 0, 0, 0, dark ) )
		if s.bars > .001 and not s.map.visible: var h := size.y * .105 * smoothstep( 0., 1., s.bars ); draw_rect( Rect2( 0, 0, size.x, h ), Color.BLACK ); draw_rect( Rect2( 0, size.y - h, size.x, h ), Color.BLACK )
		if s.card_t > 0. and s.cards:  # where and when, letter by letter
			var a := clampf( s.card_t * 1.2, 0., 1. ); var age := 6.5 - s.card_t; var y := size.y * .70; var left := int( age * 34. ); for i in s.cards.size(): var t: String = s.cards[ i ]; var c := clampi( left, 0, t.length() ); left -= t.length(); words( tf if i == 0 else sf, Vector2( size.x * .06, y ), t.left( c ) + ( "_" if c < t.length() and c > 0 else "" ), 58 if i == 0 else 36, Color( B if i else G, a ) ); y += 58 if i == 0 else 46
		if s.sub_t > 0. and s.sub_ and not s.g.paused:
			var a := clampf( s.sub_t * 3., 0., 1. ); var t: String = s.sub_[ 1 ]; var z := 38; var mw := minf( size.x * .66, 1300. ); var rows: Array = []; var r := ""
			for wd: String in t.split( " " ):
				var q := wd if r == "" else r + " " + wd; if sf.get_string_size( q, HORIZONTAL_ALIGNMENT_LEFT, -1, z ).x > mw: rows.append( r ); r = wd
				else: r = q
			rows.append( r ); var y := size.y * ( .945 if s.bars > .3 or s.map.visible else .90 ) - ( rows.size() - 1 ) * 46.; if s.g.hud.touch and s.bars < .3: y -= size.y * .05
			if s.sub_[ 0 ] != "": words( tf, Vector2( size.x * .5, y - 48 ), s.sub_[ 0 ], 25, Color( G, a ), .5 )
			for i in rows.size(): words( sf, Vector2( size.x * .5, y + i * 46. ), rows[ i ], z, Color( B, a ), .5 )
		if s.g.paused or s.pl.film or s.map.visible or s.obj.is_empty() or s.obj.text == "": return
		var o := s.obj; var a := clampf( o.t * 2., 0., 1. ); var x := 62. if not s.g.hud.touch else 62.; var y := 150. if not s.g.hud.touch else 236.; draw_colored_polygon( [ Vector2( x, y - 12 ), Vector2( x + 9, y - 3 ), Vector2( x, y + 6 ), Vector2( x - 9, y - 3 ) ], Color( G, a ) ); words( sf, Vector2( x + 24, y + 8 ), o.text, 36, Color( B, a ) )
		if s.clock >= 0.: words( tf, Vector2( size.x * .5, 168 ), "%d:%02d" % [ int( s.clock ) / 60, int( s.clock ) % 60 ], 64, Color( B if s.clock > 20. else Hud.RED.lightened( .25 ), a ), .5 )
		if o.at != Vector3.INF:
			var c := s.pl.cam; var p: Vector3 = o.at + Vector3( 0, 1.7 if not o.get( "soft", false ) else 2.3, 0 ); var d := s.pl.k.global_position.distance_to( o.at ); if o.get( "zone", false ) and d < o.r: return
			var q := c.unproject_position( p ); if c.is_position_behind( p ): q = Vector2( size.x - q.x, size.y * 1.5 )
			var m := Vector2( 110, 130 ); var e := Vector2( clampf( q.x, m.x, size.x - m.x ), clampf( q.y, m.y, size.y - m.y * 1.6 ) ); var k := 11. if not o.get( "soft", false ) else 7.; var f := a * ( .95 if d > 3. else .3 ); draw_colored_polygon( [ e + Vector2( 0, -k - 3 ), e + Vector2( k + 3, 0 ), e + Vector2( 0, k + 3 ), e + Vector2( -k - 3, 0 ) ], Color( 0, 0, 0, f * .5 ) ); draw_colored_polygon( [ e + Vector2( 0, -k ), e + Vector2( k, 0 ), e + Vector2( 0, k ), e + Vector2( -k, 0 ) ], Color( G if not o.get( "soft", false ) else Hud.RED.lightened( .15 ), f ) ); if d > 6. and not o.get( "soft", false ): words( sf, e + Vector2( 0, 42 ), "%d m" % int( d ), 28, Color( B, f ), .5 )
# ---- ink on the map table
class Overlay extends Control:
	var s: Story; var title := ""; var head: Array = []; var marks: Array = []; var way: Array = []; var t := 0.; var mt := 0.; var e := Vector3.ZERO; var b := Basis(); var tn := .4; var n_ := 1; var tf: Font; var sf: Font
	func _ready() -> void: tf = load( "res://ui/title.woff2" ); sf = load( "res://ui/text.woff2" )
	func pt( p: Vector3 ) -> Vector2: var q := b.inverse() * ( p - e ); return Vector2( 1e6, 0 ) if q.z > -1. else Vector2( .5 + q.x / -q.z / tn / ( size.x / size.y ) * .5, .5 - q.y / -q.z / tn * .5 ) * size
	func _draw() -> void:
		if title == "": return
		var B := Hud.BONE; var G := Hud.GOLD; var h := size.y * .085; draw_rect( Rect2( 0, 0, size.x, h ), Color( 0, 0, 0, .92 ) ); draw_rect( Rect2( 0, size.y - h * 2.1, size.x, h * 2.1 ), Color( 0, 0, 0, .80 ) ); draw_line( Vector2( 0, h ), Vector2( size.x, h ), Color( G, .35 ), 1.5 ); draw_line( Vector2( 0, size.y - h * 2.1 ), Vector2( size.x, size.y - h * 2.1 ), Color( G, .35 ), 1.5 )
		var L_ := size.x * .045; draw_string( tf, Vector2( L_, h * .66 ), "%s   %s" % [ [ "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII" ][ n_ - 1 ], title.left( int( t * 22. ) ) ], HORIZONTAL_ALIGNMENT_LEFT, -1, 38, G ); var hd: String = "   ".join( head ); var shown := hd.left( int( maxf( t - .6, 0. ) * 40. ) ); draw_string( sf, Vector2( size.x - L_ - sf.get_string_size( hd, HORIZONTAL_ALIGNMENT_LEFT, -1, 28 ).x, h * .64 ), shown, HORIZONTAL_ALIGNMENT_LEFT, -1, 28, Color( B, .75 ) )
		if not s.map.visible: return
		if way.size() > 1:  # the road ahead, drawn as it is spoken of
			var P := PackedVector2Array(); var full := 0.; for i in way.size() - 1: full += ( way[ i ] as Vector3 ).distance_to( way[ i + 1 ] )
			var go := full * clampf( mt / 3.2, 0., 1. ); P.append( pt( way[ 0 ] ) )
			for i in way.size() - 1:
				var l := ( way[ i ] as Vector3 ).distance_to( way[ i + 1 ] ); if go <= 0.: break
				P.append( pt( ( way[ i ] as Vector3 ).lerp( way[ i + 1 ], minf( 1., go / l ) ) ) ); go -= l
			if P.size() > 1: draw_polyline( P, Color( 0, 0, 0, .6 ), 9., true ); draw_polyline( P, Color( 1., .80, .5, .95 ), 3.5, true ); draw_circle( P[ -1 ], 7. + 2. * sin( t * 9. ), Color( 1., .85, .6 ) )
		for i in marks.size():
			var m: Array = marks[ i ]; var age := mt - .35 - i * .45; if age < 0.: continue
			var p := pt( m[ 0 ] ); if p.x > 1e5: continue
			var c: Color = Color( .95, .25, .12 ) if m.size() > 3 and m[ 3 ] else Color( 1., .80, .5 ); var r := 13. + 26. * ( 1. - clampf( age * 3., 0., 1. ) ); draw_arc( p, r, 0, TAU, 40, c, 2.5, true ); draw_circle( p, 3.5, c ); draw_arc( p, 13. + fmod( age, 1.6 ) * 34., 0, TAU, 40, Color( c, .5 * ( 1. - fmod( age, 1.6 ) / 1.6 ) ), 2., true )
			var side := 1. if p.x < size.x * .62 else -1.; var k := clampf( age * 3. - .4, 0., 1. ); var a := p + Vector2( side * 10., -10. ); var q := a + Vector2( side * 46., -46. ) * k; draw_line( a, q, c, 2., true ); var tw := tf.get_string_size( m[ 1 ], HORIZONTAL_ALIGNMENT_LEFT, -1, 30 ).x; tw = maxf( tw, sf.get_string_size( m[ 2 ], HORIZONTAL_ALIGNMENT_LEFT, -1, 27 ).x ) + 12.; if k >= 1.: var x := q.x if side > 0. else q.x - tw * clampf( age * 3. - 1.4, 0., 1. ); draw_line( q, q + Vector2( side * tw * clampf( age * 3. - 1.4, 0., 1. ), 0 ), c, 2., true ); draw_string( tf, Vector2( ( q.x if side > 0. else q.x - tw ) + 6., q.y - 10. ), ( m[ 1 ] as String ).left( int( maxf( age - .5, 0. ) * 40. ) ), HORIZONTAL_ALIGNMENT_LEFT, -1, 30, B ); draw_string( sf, Vector2( ( q.x if side > 0. else q.x - tw ) + 6., q.y + 33. ), ( m[ 2 ] as String ).left( int( maxf( age - .8, 0. ) * 44. ) ), HORIZONTAL_ALIGNMENT_LEFT, -1, 27, Color( B, .78 ) )
		draw_string( sf, Vector2( L_, h * 1.0 + 40. ), "%06.1f N   %06.1f W   ALT %04d" % [ absf( e.z ), absf( e.x ), int( e.y ) ], HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color( B, .45 ) )
