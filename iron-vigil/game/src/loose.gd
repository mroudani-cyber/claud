extends Node3D
# loose.gd : things with weight. While they rest they are part of the room's skins and cost nothing; touched, each becomes a body of its own. Pottery and glass burst into the real pieces of their own skin
const FRAIL := { ceramic = 2.7, glass = 2.4, picture = 3.4, lamp = 3.1, plant = 3.0 }   # m/s it survives when it meets a hard floor
const SOUND := { ceramic = "glass", glass = "glass", metal = "clank", wood = "knock", card = "cloth", book = "bump", cloth = "cloth", plush = "cloth", leather = "cloth", fruit = "bump", plastic = "click", picture = "knock", lamp = "knock", plant = "knock", tv = "bump", wicker = "cloth" }
const KIND := { ceramic = "tile", glass = "glass", metal = "metal", wood = "wood", card = "wood", book = "cloth", cloth = "cloth", plush = "cloth", leather = "cloth", fruit = "soil", plastic = "wood", picture = "glass", lamp = "tile", plant = "soil", tv = "glass", wicker = "wood" }
var pl: Node3D; var fx: Node3D; var hear: Callable; var all := []; var bits := []; var hung := []; var clouts := 0; var out := {}
func setup( place: Node3D ):
	pl = place; var i := -1
	for t in pl.js.get( "things", [] ):
		i += 1; if t == null: all.append( {} ); continue
		var q := { i = i, t = t, awake = false, dead = false, body = null, v = Vector3.ZERO, quiet = 0., mid = ( pl.v3( t.lo ) + pl.v3( t.hi ) ) * .5 }; all.append( q )
		if t.way == "cloth": continue
		if t.way == "hang": hang( q ); continue
		var b := RigidBody3D.new(); b.mass = maxf( .02, t.kg ); b.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC; b.freeze = true; b.position = q.mid; b.collision_layer = 8 if t.kg > 3. else 16; b.collision_mask = 2 | 8 | 16; b.set_meta( "kind", KIND.get( t.stuff, "wood" ) ); b.set_meta( "thing", i ); b.continuous_cd = t.kg < 3.; var pm := PhysicsMaterial.new(); pm.friction = { ceramic = .45, glass = .4, metal = .4, cloth = .9, plush = .9, book = .55 }.get( t.stuff, .55 ); pm.bounce = { ceramic = .15, glass = .15, metal = .2, wood = .22, fruit = .3, plastic = .3 }.get( t.stuff, .03 ); b.physics_material_override = pm; b.angular_damp = .4
		for h in t.hulls: var s := CollisionShape3D.new(); var c := ConvexPolygonShape3D.new(); c.points = pl.cut( h ).to_vector3_array(); s.shape = c; b.add_child( s )
		add_child( b ); q.body = b
func flesh( q: Dictionary, host: Node3D ):  # gives it its own skins and takes them out of the room's
	q.skins = []
	for p in q.t.parts:
		var s: Dictionary = pl.js.surf[ int( p[ 0 ] ) ]; var v0 := int( p[ 1 ] ); var vn := int( p[ 2 ] ); var A := []; A.resize( Mesh.ARRAY_MAX ); var V := part( s.P, v0, vn, 12 ).to_vector3_array()
		for k in vn: V[ k ] -= q.mid
		A[ Mesh.ARRAY_VERTEX ] = V; A[ Mesh.ARRAY_NORMAL ] = part( s.N, v0, vn, 12 ).to_vector3_array(); A[ Mesh.ARRAY_TANGENT ] = part( s.T, v0, vn, 16 ).to_float32_array(); A[ Mesh.ARRAY_TEX_UV ] = part( s.U, v0, vn, 8 ).to_vector2_array(); A[ Mesh.ARRAY_COLOR ] = part( s.C, v0, vn, 16 ).to_color_array(); var F := part( s.F, int( p[ 3 ] ) * 3, int( p[ 4 ] ) * 3, 4 ).to_int32_array()
		for k in F.size(): F[ k ] -= v0
		A[ Mesh.ARRAY_INDEX ] = F; var me := ArrayMesh.new(); me.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A ); var mi := MeshInstance3D.new(); mi.mesh = me; mi.material_override = pl.stuff( s.mat, "PV", s.room ); mi.layers = 1 | pl.MOVE; host.add_child( mi ); q.skins.append( mi ); mi.set_meta( "mat", s.mat ); if pl.mats[ s.mat ].kind in [ "glow", "glass", "lace" ]: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if s.lamp >= 0: pl.lamps[ int( s.lamp ) ].skins.append( mi )
		var z := PackedByteArray(); z.resize( vn * 12 ); pl.gone_( int( p[ 0 ] ), v0, z )
	if q.t.stuff == "tv":
		q.glow = []
		for o in pl.get_children():
			if o.has_meta( "l" ) and o.global_position.distance_to( q.mid ) < .6: q.glow.append( o ); o.reparent( host, true )
	var l := int( q.t.lamp )
	if l >= 0: for o in pl.lamps[ l ].lights: if o.has_meta( "tv" ) or o is OmniLight3D: o.reparent( host, true )
func part( r, a: int, n: int, size: int ) -> PackedByteArray: return pl.b.slice( int( r[ 0 ] ) + a * size, int( r[ 0 ] ) + ( a + n ) * size )
func wake( q: Dictionary, deep := 0 ):
	if q.is_empty() or q.awake or q.dead or q.body == null: return
	q.awake = true; var b: RigidBody3D = q.body; flesh( q, b ); b.freeze = false; b.contact_monitor = true; b.max_contacts_reported = 3; b.body_entered.connect( func( o ): meet( q, o ) )
	if deep < 4:   # what stands on it or leans on it
		var lo: Vector3 = pl.v3( q.t.lo ) - Vector3( .012, .004, .012 ); var hi: Vector3 = pl.v3( q.t.hi ) + Vector3( .012, .03, .012 )
		for o in all:
			if o.is_empty() or o.awake or o.dead or o.body == null or o.t.way == "hung": continue
			var a: Vector3 = pl.v3( o.t.lo ); var c: Vector3 = pl.v3( o.t.hi ); if a.x < hi.x and c.x > lo.x and a.z < hi.z and c.z > lo.z and a.y < hi.y and c.y > lo.y and a.y >= lo.y - .02: wake( o, deep + 1 )
func shove( b: Object, J: Vector3, at: Vector3 ):  # J in newton seconds
	if not b.has_meta( "thing" ): return
	var q: Dictionary = all[ b.get_meta( "thing" ) ]; wake( q ); if q.dead: return
	( q.body as RigidBody3D ).apply_impulse( J.limit_length( q.t.kg * 9. ), at - q.body.global_position ); ( q.body as RigidBody3D ).sleeping = false
func shot( b: Object, at: Vector3, n: Vector3, d: Vector3, J: float, e: float ):  # a bullet left J of its momentum and e of its energy in it
	if b.has_meta( "bit" ): ( b as RigidBody3D ).apply_impulse( d * minf( J, .1 ), at - b.global_position ); return
	if not b.has_meta( "thing" ): return
	var q: Dictionary = all[ b.get_meta( "thing" ) ]; var k: String = q.t.stuff
	if k in [ "ceramic", "glass" ]: burst( q, at, d * 3.2 ); return
	shove( b, d * maxf( J, 2.4 ), at )   # a bullet that goes clean through leaves almost nothing; a third of its momentum reads better and is still physics
	match k:
		"picture", "lamp": burst( q, at, d * 1.6 )
		"plant": if at.y < q.body.global_position.y + .02: burst( q, at, d * 1.4 )
		"tv": screen_off( q ); fx.puff( 1, at, n, .1, .7, 3.2, .4, Color( .25, .25, .26 ), 0., Vector3( 0, .25, 0 ) ); for i in 26: fx.spark( at, ( n + Vector3( randf() - .5, randf() - .2, randf() - .5 ) * 1.6 ) * randf_range( 1., 5. ), randf_range( .2, .8 ), Color( 1., .8, .5 ), 22. )
		"book", "card": for i in 9: fx.chip( at, ( Vector3( randf() - .5, randf(), randf() - .5 ) * 2. + d * ( randf() - .4 ) * 2.5 ), Vector3( randf_range( .003, .009 ), .0003, randf_range( .003, .008 ) ), Color( .78, .75, .66 ) )
		"plush", "cloth": for i in 8: fx.puff( 1, at, Vector3( randf() - .5, randf(), randf() - .5 ), .03, .07, 3.5, .5, Color( .8, .78, .72 ), 0., Vector3( randf() - .5, .3, randf() - .5 ) * .7 )
func meet( q: Dictionary, o: Object ):  # it struck something
	if q.dead or q.quiet > 0.: return
	var b: RigidBody3D = q.body; var v: float = ( q.v - b.linear_velocity ).length(); if v < .5: return
	q.quiet = .12; var soft := 1.6 if o != null and o.get_meta( "kind", "wood" ) == "cloth" else 1.0 if o != null and o.get_meta( "kind", "wood" ) in [ "tile", "stone", "metal" ] else 1.25
	if FRAIL.has( q.t.stuff ) and v > FRAIL[ q.t.stuff ] * soft: burst.call_deferred( q, b.global_position, q.v * .35 ); return
	if hear.is_valid(): hear.call( SOUND.get( q.t.stuff, "knock" ), b.global_position, clampf( -20. + 9. * log( v * maxf( .3, q.t.kg ) ), -28., 0. ) )
func dark( q: Dictionary ):  # its light goes out for good
	var l := int( q.t.lamp ); if l < 0 or out.has( l ): return
	out[ l ] = true; for o in pl.lamps[ l ].lights: o.queue_free()
	pl.lamps[ l ].lights.clear(); for m in pl.lamps[ l ].skins: if is_instance_valid( m ): m.set_instance_shader_parameter( "own", 0. )
	var left := 0.; var had := 0.
	for x in pl.js.lights: if x.room == q.t.room: had += x.lumen; left += 0. if x.lamp != null and out.has( int( x.lamp ) ) else x.lumen
	pl.lamp( q.t.room, left / maxf( had, 1. ) )
func screen_off( q: Dictionary ):  # a set that is hit goes black: what is left is dark glass
	if q.get( "off", false ): return
	q.off = true
	for o in q.get( "glow", [] ): if is_instance_valid( o ): o.queue_free()
	for m in q.skins:
		if m.get_meta( "mat" ) != "screen": continue
		var b := StandardMaterial3D.new(); b.albedo_color = Color( .012, .012, .014 ); b.roughness = .12; m.material_override = b
func burst( q: Dictionary, at: Vector3, v: Vector3 ):
	if q.dead: return
	if not q.awake: wake( q )
	q.dead = true; var b: RigidBody3D = q.body; if q.t.lamp >= 0: dark( q )
	var keep := [ "leaf", "bark" ] if q.t.stuff == "plant" else [ "oak", "darkwood", "print", "paperplain", "cardcover" ] if q.t.stuff == "picture" else [ "shade", "linen", "brass", "iron" ] if q.t.stuff == "lamp" else []; var left := false; var c0 := Color( .8, .78, .74 )
	for mi in q.skins:
		if String( mi.get_meta( "mat" ) ) in keep: left = true; continue
		mi.visible = false; if mi.get_meta( "mat" ) in [ "bulb", "opal", "shade", "print" ]: continue
		var A: Array = mi.mesh.surface_get_arrays( 0 ); var V: PackedVector3Array = A[ Mesh.ARRAY_VERTEX ]; var F: PackedInt32Array = A[ Mesh.ARRAY_INDEX ]; var N: PackedVector3Array = A[ Mesh.ARRAY_NORMAL ]; var C: PackedColorArray = A[ Mesh.ARRAY_COLOR ]; if F.size() < 12: continue
		var n := clampi( int( 6. + q.t.kg * 14. ), 7, 18 ); var seeds := []; for k in n: seeds.append( V[ F[ randi() % F.size() ] ] )
		var P := []; var M := []; var L := []; for k in n: P.append( PackedVector3Array() ); M.append( PackedVector3Array() ); L.append( PackedColorArray() )
		for f in range( 0, F.size(), 3 ):
			var m := ( V[ F[ f ] ] + V[ F[ f + 1 ] ] + V[ F[ f + 2 ] ] ) / 3.; var bd := 1e9; var bi := 0
			for k in n: var dd: float = m.distance_squared_to( seeds[ k ] ); if dd < bd: bd = dd; bi = k
			for k in 3: P[ bi ].append( V[ F[ f + k ] ] ); M[ bi ].append( N[ F[ f + k ] ] ); L[ bi ].append( C[ F[ f + k ] ] )
		var th := .0028
		for k in n:
			var p: PackedVector3Array = P[ k ]; if p.size() < 6: continue
			var m := Vector3.ZERO; for x in p: m += x
			m /= p.size(); var cnt := p.size(); var pp := PackedVector3Array(); var nn := PackedVector3Array(); var cc := PackedColorArray()
			for x in cnt: pp.append( p[ x ] - m ); nn.append( M[ k ][ x ] ); cc.append( L[ k ][ x ] )
			for f in range( 0, cnt, 3 ): for x in [ 0, 2, 1 ]: pp.append( p[ f + x ] - m - M[ k ][ f + x ] * th ); nn.append( -M[ k ][ f + x ] ); cc.append( c0 )
			var G: Transform3D = b.global_transform; var w := G * m; bit( G * Transform3D( Basis(), m ), pp, nn, cc, mi.material_override, q.t.kg / n, b.linear_velocity + v * randf_range( .2, 1. ) * exp( -w.distance_to( at ) * 4. ) + ( w - b.global_position ).normalized() * randf_range( .3, 1.6 ) )
	var kind: String = KIND.get( q.t.stuff, "tile" ); fx.puff( 1, b.global_position, Vector3.UP, .06, .4, 1.4, .3, fx.DUST.get( kind, Color.GRAY ) )
	for i in 14: fx.chip( b.global_position, ( Vector3( randf() - .5, randf() * .8, randf() - .5 ) * 3.4 + v * .4 ), Vector3.ONE * randf_range( .001, .004 ), Color( .12, .08, .05 ) if q.t.stuff == "plant" else c0 )
	if hear.is_valid(): hear.call( { picture = "frame", lamp = "china", ceramic = "china", plant = "china" }.get( q.t.stuff, "glass" ), b.global_position, -2. )
	if not left: b.collision_layer = 0; b.queue_free()
	else: b.apply_central_impulse( v * q.t.kg * .3 )
func bit( T: Transform3D, P: PackedVector3Array, N: PackedVector3Array, C: PackedColorArray, m: Material, kg: float, v: Vector3 ):
	var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = P; A[ Mesh.ARRAY_NORMAL ] = N; A[ Mesh.ARRAY_COLOR ] = C; var U := PackedVector2Array(); var Tn := PackedFloat32Array(); for x in P: U.append( Vector2( x.x + x.z, x.y ) ); Tn.append_array( [ 1., 0., 0., 1. ] )
	A[ Mesh.ARRAY_TEX_UV ] = U; A[ Mesh.ARRAY_TANGENT ] = Tn; var me := ArrayMesh.new(); me.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A ); var mi := MeshInstance3D.new(); mi.mesh = me; mi.material_override = m
	var b := RigidBody3D.new(); b.mass = clampf( kg, .004, 1. ); b.collision_layer = 32; b.collision_mask = 2 | 8; b.continuous_cd = true; b.angular_damp = .8; b.set_meta( "bit", true ); b.set_meta( "kind", "glass" ); var pm := PhysicsMaterial.new(); pm.friction = .55; pm.bounce = .16; b.physics_material_override = pm; var s := CollisionShape3D.new(); var c := ConvexPolygonShape3D.new(); var few := PackedVector3Array(); var st := maxi( 1, P.size() / 26 )
	for i in range( 0, P.size(), st ): few.append( P[ i ] )
	c.points = few; c.margin = .001; s.shape = c; b.add_child( s ); b.add_child( mi ); add_child( b ); b.global_transform = T; b.linear_velocity = v; b.angular_velocity = Vector3( randf() - .5, randf() - .5, randf() - .5 ) * 16.; bits.append( b )
	if bits.size() > 110: var o = bits.pop_front(); if is_instance_valid( o ): o.queue_free()
func shard( T: Transform3D, p: PackedVector2Array, m: Vector2, th: float, mat: Material, v: Vector3 ):  # a piece of a pane: a flat plate
	var V := PackedVector3Array(); var N := PackedVector3Array(); var C := PackedColorArray(); var n := p.size(); var s := 1. if ( p[ 1 ] - p[ 0 ] ).cross( m - p[ 0 ] ) > 0. else -1.
	for i in n:
		var a := p[ i ] - m; var b := p[ ( i + 1 ) % n ] - m; if s < 0.: var x := a; a = b; b = x
		for z in [ 1., -1. ]:
			var o := Vector3( 0, 0, z * th * .5 ); V.append_array( [ o, Vector3( b.x, b.y, 0 ) + o, Vector3( a.x, a.y, 0 ) + o ] if z > 0. else [ o, Vector3( a.x, a.y, 0 ) + o, Vector3( b.x, b.y, 0 ) + o ] ); for k in 3: N.append( Vector3( 0, 0, z ) ); C.append( Color.WHITE )
	bit( T, V, N, C, mat, area_( p ) * th * 2500., v )
static func area_( p: PackedVector2Array ) -> float:
	var a := 0.; for i in p.size(): a += p[ i ].cross( p[ ( i + 1 ) % p.size() ] )
	return absf( a ) * .5
# ---- what swings from its top
func hang( q: Dictionary ):
	var n := Node3D.new(); var top: Vector3 = pl.v3( q.t.top ); add_child( n ); n.position = top; q.node = n; q.top = top; q.len = maxf( .25, ( top.y - pl.v3( q.t.lo ).y ) * ( .85 if q.t.stuff == "lamp" else .5 ) ); q.w = Vector2.ZERO; q.wv = Vector2.ZERO; q.big = 1.1 if q.t.stuff == "lamp" else .35; hung.append( q )
	for p in q.t.parts:
		var mi: MeshInstance3D = pl.skins[ int( p[ 0 ] ) ]; var mt := mi.transform; if pl.shades[ int( p[ 0 ] ) ] != null: pl.shades[ int( p[ 0 ] ) ].queue_free(); pl.shades[ int( p[ 0 ] ) ] = null; mi.layers = 1 | pl.MOVE
		mi.reparent( n, false ); mi.transform = Transform3D( mt.basis, mt.origin - top )
	if q.t.lamp >= 0: for o in pl.lamps[ int( q.t.lamp ) ].lights: var ot: Transform3D = o.transform; o.reparent( n, false ); o.transform = Transform3D( ot.basis, ot.origin - top )
	var b := AnimatableBody3D.new(); b.sync_to_physics = false; b.collision_layer = 16; b.collision_mask = 0; b.set_meta( "kind", KIND.get( q.t.stuff, "cloth" ) if q.t.stuff != "lamp" else "metal" ); b.set_meta( "swing", q.i ); b.position = q.mid - top
	for h in q.t.hulls: var s := CollisionShape3D.new(); var c := ConvexPolygonShape3D.new(); c.points = pl.cut( h ).to_vector3_array(); s.shape = c; b.add_child( s )
	n.add_child( b ); q.body = b
func swing( q: Dictionary, J: Vector3, at: Vector3 ): var arm: float = clampf( ( q.top.y - at.y ) / q.len, .1, 1.3 ); q.wv += Vector2( J.x, J.z ) * arm / ( q.t.kg * q.len ); q.still = false
func step( dt: float, air: Callable ):
	for q in all: if not q.is_empty() and q.awake and not q.dead and is_instance_valid( q.body ): q.v = q.body.linear_velocity; q.quiet -= dt
	for q in hung:
		var a: Vector3 = air.call( q.mid ) if air.is_valid() else Vector3.ZERO; var f: float = .10 if q.t.stuff == "lamp" else 1.3
		q.wv += ( Vector2( a.x, a.z ) * f - q.w * 9.8 / q.len - q.wv * ( .22 if q.t.stuff == "lamp" else 2.2 ) ) * dt; q.w += q.wv * dt; if q.w.length() > q.big: q.w = q.w.limit_length( q.big ); q.wv *= -.2
		if q.w.distance_to( q.get( "was", Vector2( 9, 9 ) ) ) > .0025: q.was = q.w; q.node.basis = Basis( Vector3( q.w.y, 0, -q.w.x ).normalized(), q.w.length() ) if q.w.length() > 1e-4 else Basis()
func near_feet( p: Vector3, v: Vector3 ):  # small things on the floor are kicked along; broken glass cracks underfoot
	if v.length() < .4: return
	var s := PhysicsShapeQueryParameters3D.new(); var c := CapsuleShape3D.new(); c.radius = .20; c.height = .5; s.shape = c; s.transform = Transform3D( Basis(), p + Vector3( 0, .25, 0 ) + v.normalized() * .1 ); s.collision_mask = 16 | 32
	for h in get_world_3d().direct_space_state.intersect_shape( s, 10 ):
		var o: Object = h.collider
		if o.has_meta( "thing" ):
			var q: Dictionary = all[ o.get_meta( "thing" ) ]
			if q.t.way != "free" or q.dead: continue
			wake( q ); var d: Vector3 = q.body.global_position - p; d.y = 0.; var want := v * 1.15 + d.normalized() * .4 + Vector3( 0, .5, 0 )
			if q.body.linear_velocity.dot( v.normalized() ) < v.length(): q.body.linear_velocity = q.body.linear_velocity.lerp( want, .5 )
		elif o.has_meta( "bit" ):
			var b: RigidBody3D = o
			if b.linear_velocity.length() < v.length() * .5: b.apply_central_impulse( ( v * .5 + Vector3( randf() - .5, .3, randf() - .5 ) ) * b.mass * .5 )
		elif o.has_meta( "swing" ):
			swing( all[ o.get_meta( "swing" ) ], v * .05, p + Vector3( 0, 1, 0 ) )
