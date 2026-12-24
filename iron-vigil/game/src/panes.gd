extends Node3D
# panes.gd : sheets of glass. A bullet makes a small hole and a star of cracks: the faster, the more of them ( Vandenberghe 2013: number ~ root of the speed ). New cracks stop at old ones. What touches nothing but cracks falls out, and after enough hits the whole sheet comes down; teeth stay in the frame
var all := []; var pl: Node3D; var fx: Node3D; var loose: Node3D; var hear: Callable
func setup( place: Node3D ):
	pl = place
	for m in pl.js.marks:
		if m.kind != "pane" or not m.has( "glass" ): continue
		var n := Node3D.new(); var z: Vector3 = pl.v3( m.z ).normalized(); var T := Transform3D( Basis( Vector3.UP.cross( z ), Vector3.UP, z ), pl.v3( m.pos ) ); var door: Node3D = null
		if m.get( "door" ) != null: door = pl.hold[ int( m.door ) ]; door.add_child( n ); n.global_transform = T
		else: pl.add_child( n ); n.transform = T
		var q := { n = n, w = float( m.w ), h = float( m.h ), th = float( m.thick ), mat = String( m.glass ), room = String( m.room ), polys = [], lines = [], hits = 0, gone = 0., door = door, body = null, shape = ConcavePolygonShape3D.new(), mi = MeshInstance3D.new(), dead = false }
		q.polys.append( { p = PackedVector2Array( [ Vector2( -q.w, -q.h ) / 2., Vector2( q.w, -q.h ) / 2., Vector2( q.w, q.h ) / 2., Vector2( -q.w, q.h ) / 2. ] ), t = Vector2.ZERO } )
		var b: PhysicsBody3D = AnimatableBody3D.new() if door else StaticBody3D.new(); if door: ( b as AnimatableBody3D ).sync_to_physics = false
		b.collision_layer = 2; b.collision_mask = 0; b.set_meta( "kind", "glass" ); b.set_meta( "pane", all.size() ); if door: b.set_meta( "door", door )
		q.shape.backface_collision = true; var s := CollisionShape3D.new(); s.shape = q.shape; b.add_child( s ); n.add_child( b ); q.body = b; q.mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child( q.mi ); all.append( q ); build( q )
static func area( p: PackedVector2Array ) -> float:
	var a := 0.; for i in p.size(): a += p[ i ].cross( p[ ( i + 1 ) % p.size() ] )
	return absf( a ) * .5
static func mid( p: PackedVector2Array ) -> Vector2:
	var c := Vector2.ZERO; for v in p: c += v
	return c / p.size()
static func close_( p: PackedVector2Array, c: Vector2 ) -> float:
	var d := 1e9
	for v in p: d = minf( d, v.distance_to( c ) )
	return d
static func side( p: PackedVector2Array, a: Vector2, d: Vector2, sg: float ) -> PackedVector2Array:  # what lies on one side of a line
	var o := PackedVector2Array(); var n := p.size()
	for i in n:
		var u := p[ i ]; var v := p[ ( i + 1 ) % n ]; var du := d.cross( u - a ) * sg; var dv := d.cross( v - a ) * sg
		if du >= 0.: o.append( u )
		if ( du > 0. and dv < 0. ) or ( du < 0. and dv > 0. ): o.append( u.lerp( v, du / ( du - dv ) ) )
	return o
static func through( p: PackedVector2Array, a: Vector2, d: Vector2 ) -> Vector2:  # where a line enters and leaves a convex piece, along d
	var t0 := -1e9; var t1 := 1e9; var n := p.size(); var s := 1. if ( p[ 1 ] - p[ 0 ] ).cross( mid( p ) - p[ 0 ] ) > 0. else -1.
	for i in n:
		var e := p[ ( i + 1 ) % n ] - p[ i ]; if e.length_squared() < 1e-12: continue
		var f := e.cross( a - p[ i ] ) * s; var g := e.cross( d ) * s
		if absf( g ) < 1e-9: if f < 0.: return Vector2( 1, -1 )
		elif g > 0.: t0 = maxf( t0, -f / g )
		else: t1 = minf( t1, -f / g )
	return Vector2( t0, t1 )
func held( q: Dictionary, p: PackedVector2Array ) -> bool:
	var n := 0
	for v in p: if absf( v.x ) > q.w * .5 - .0015 or absf( v.y ) > q.h * .5 - .0015: n += 1
	return n > 1
func hit( i: int, at: Vector3, dir: Vector3, speed: float ):
	var q: Dictionary = all[ i ]; if q.dead: return
	var L: Vector3 = q.n.global_transform.affine_inverse() * at; var c := Vector2( L.x, L.y ); var dl: Vector3 = q.n.global_basis.inverse() * dir; q.hits += 1; var slow := speed < 60.
	var n := clampi( int( .62 * sqrt( speed ) ) + randi() % 4, 5, 22 ); var hole := .0045 + .004 * randf(); var an := []; var a0 := randf() * TAU
	for k in n: an.append( a0 + TAU * ( k + randf_range( -.34, .34 ) ) / n )
	var home := -1
	for k in q.polys.size(): if Geometry2D.is_point_in_polygon( c, q.polys[ k ].p ): home = k; break
	if home < 0: return
	var P: Dictionary = q.polys[ home ]; q.polys.remove_at( home ); var far_ := []
	for a in an: var d := Vector2( cos( a ), sin( a ) ); far_.append( through( P.p, c, d ).y )
	var rings := [ hole, randf_range( .018, .045 ), randf_range( .07, .16 ) ]; var fell := []
	for k in n:
		var k2 := ( k + 1 ) % n; var d1 := Vector2( cos( an[ k ] ), sin( an[ k ] ) ); var d2 := Vector2( cos( an[ k2 ] ), sin( an[ k2 ] ) ); var w := side( side( P.p, c, d1, 1. ), c, d2, -1. ); if w.size() < 3 or area( w ) < 1e-7: continue
		var jag: float = -log( randf() + .02 ) * .085 + .03; if slow or randf() < .20 + .06 * q.hits: jag = 9.
		q.lines.append( [ c + d1 * hole, c + d1 * minf( far_[ k ], jag ), randf_range( .0005, .0013 ) ] )
		if randf() < .5: q.lines.append( [ c + d1.rotated( .1 ) * hole, c + d1.rotated( randf_range( .05, .3 ) ) * randf_range( .012, .03 ), .0008 ] )
		for r in rings:   # cut across from ray to ray
			if r > minf( far_[ k ], far_[ k2 ] ) * .92: continue
			var u: Vector2 = c + d1 * float( r ); var v: Vector2 = c + d2 * float( r ) * randf_range( .9, 1.1 ); var e := ( v - u ).normalized(); var inn := side( w, u, e, 1. ); var out := side( w, u, e, -1. )
			if close_( inn, c ) > close_( out, c ) + 1e-6: var x := inn; inn = out; out = x   # the inner piece is the one at the hole
			if r == hole: fell.append( inn )
			else:
				if r == rings[ 1 ] or randf() < .4: q.lines.append( [ u, v, randf_range( .0005, .0010 ) ] )
				if r == rings[ 1 ] and randf() < ( .55 if slow else .16 + .05 * q.hits ): fell.append( inn )
				else: q.polys.append( { p = inn, t = lean( .012 ) } )
			w = out
			if w.size() < 3: break
		if w.size() > 2: q.polys.append( { p = w, t = lean( .006 ) } )
		if jag > far_[ k ] - .001:   # it runs on into the next pieces until an old crack stops it
			var from: Vector2 = c + d1 * ( far_[ k ] + .0005 ); var go := 0
			while go < 4 and randf() < .55:
				go += 1; var at_ := -1
				for j in q.polys.size(): if Geometry2D.is_point_in_polygon( from + d1 * .001, q.polys[ j ].p ): at_ = j; break
				if at_ < 0: break
				var o: Dictionary = q.polys[ at_ ]; var t := through( o.p, from, d1 ); var A_ := side( o.p, from, d1, 1. ); var B_ := side( o.p, from, d1, -1. ); if A_.size() < 3 or B_.size() < 3 or t.y < .002: break
				q.polys[ at_ ] = { p = A_, t = lean( .006 ) }; q.polys.append( { p = B_, t = lean( .006 ) } ); q.lines.append( [ from, from + d1 * t.y, randf_range( .0005, .0010 ) ] ); from += d1 * ( t.y + .0005 )
	# what holds, what falls
	var all_down: bool = slow or q.hits >= 4 + ( int( q.w * 97. ) % 3 ) or q.gone > .22 * q.w * q.h; var stay := []
	for o in q.polys:
		var h := held( q, o.p ); var near := clampf( 1. - mid( o.p ).distance_to( c ) / .35, 0., 1. ); var p: float = .10 * near * q.hits if not h else .0
		if all_down: p = 1. if not h else ( .78 if area( o.p ) > .004 else .35 )
		if randf() < p: fell.append( o.p )
		else: stay.append( o )
	q.polys = stay; q.lines = q.lines.filter( func( l ): return not all_down ) if all_down else q.lines
	for p in fell: q.gone += area( p )
	drop( q, fell, dl, c, speed ); if q.polys.is_empty(): q.dead = true
	build( q ); if hear.is_valid(): hear.call( "pane" if all_down else "glass", at, 3. if all_down else -3. )
func lean( a: float ) -> Vector2: return Vector2( randfn( 0., a ), randfn( 0., a ) )
func drop( q: Dictionary, fell: Array, dl: Vector3, c: Vector2, speed: float ):
	fell.sort_custom( func( a, b ): return area( a ) > area( b ) ); var n := 0; var G: Transform3D = q.n.global_transform
	for p in fell:
		var a := area( p ); if a < 1e-6: continue
		var m := mid( p ); var push := dl * ( .4 + 1.6 * randf() ) * exp( -m.distance_to( c ) * 5. ) * ( 1.6 if speed > 60. else 1.2 ) + Vector3( randfn( 0., .12 ), randfn( 0., .1 ), randfn( 0., .22 ) )
		if a > .0006 and n < 22: n += 1; loose.shard( G * Transform3D( Basis(), Vector3( m.x, m.y, 0 ) ), p, m, q.th, pl.stuff( q.mat, "PV", q.room ), G.basis * push )
		else: for k in 2: fx.chip( G * Vector3( m.x, m.y, 0 ), G.basis * ( push * 1.6 + Vector3( randf() - .5, randf() - .3, randf() - .5 ) ), Vector3( 1., .35, .8 ) * clampf( sqrt( a ) * .5, .0012, .008 ), Color( .62, .68, .67 ) )
func build( q: Dictionary ):
	var me := ArrayMesh.new(); var V := PackedVector3Array(); var N := PackedVector3Array(); var F := PackedVector3Array(); var whole: bool = q.hits == 0
	q.polys = q.polys.filter( func( o ): return o.p.size() > 2 and area( o.p ) > 1e-7 )
	for o in q.polys:
		var p: PackedVector2Array = o.p; var m := mid( p ); var nn := Vector3( o.t.x, o.t.y, 1. ).normalized(); var s := 1. if ( p[ 1 ] - p[ 0 ] ).cross( m - p[ 0 ] ) > 0. else -1.
		for i in p.size():
			var a := p[ i ]; var b := p[ ( i + 1 ) % p.size() ]
			if not whole: a = a.move_toward( m, .0003 ); b = b.move_toward( m, .0003 )
			var A := Vector3( a.x, a.y, 0 ); var B := Vector3( b.x, b.y, 0 ); var M := Vector3( m.x, m.y, 0 ); F.append_array( [ M, A, B ] )
			if s > 0.: var x := A; A = B; B = x
			V.append_array( [ M, A, B, M, B, A ] ); N.append_array( [ nn, nn, nn, -nn, -nn, -nn ] )
	if V.size(): skin( me, V, N, pl.stuff( q.mat, "PV", q.room ) )
	var W := PackedVector3Array(); var X := PackedVector3Array()
	for l in q.lines:
		var a: Vector2 = l[ 0 ]; var b: Vector2 = l[ 1 ]; var e: Vector2 = ( b - a ).orthogonal().normalized() * float( l[ 2 ] ) * .5
		for z in [ 1., -1. ]:
			var o := Vector3( 0, 0, z * q.th * .52 ); var A := Vector3( a.x + e.x, a.y + e.y, 0 ) + o; var B := Vector3( a.x - e.x, a.y - e.y, 0 ) + o; var C := Vector3( b.x, b.y, 0 ) + o; W.append_array( [ A, B, C ] if z > 0. else [ A, C, B ] ); for k in 3: X.append( Vector3( 0, 0, z ) )
	if W.size(): skin( me, W, X, pl.stuff( "paperplain", "PV", q.room ) )
	q.mi.mesh = me; q.shape.set_faces( F ); ( q.body as PhysicsBody3D ).collision_layer = 2 if F.size() else 0
static func skin( me: ArrayMesh, V: PackedVector3Array, N: PackedVector3Array, m: Material ):
	var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = V; A[ Mesh.ARRAY_NORMAL ] = N; var U := PackedVector2Array(); var T := PackedFloat32Array(); var C := PackedColorArray()
	for v in V: U.append( Vector2( v.x, -v.y ) ); T.append_array( [ 1., 0., 0., 1. ] ); C.append( Color( 1, 1, 1, 0 ) )
	A[ Mesh.ARRAY_TEX_UV ] = U; A[ Mesh.ARRAY_TANGENT ] = T; A[ Mesh.ARRAY_COLOR ] = C; me.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A ); me.surface_set_material( me.get_surface_count() - 1, m )
