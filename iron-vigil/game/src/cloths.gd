extends Node3D
# cloths.gd : curtains. A hanging sheet swings as a hanging chain does: its tension is the weight below, so waves run down it at sqrt( g * what hangs below ). Wind presses on it by its speed squared; bullets tear holes and tug
const NX := 13; const NY := 11; const G := 9.8
var all := []; var pl: Node3D
func setup( place: Node3D ):
	pl = place; var i := -1
	for t in pl.js.get( "things", [] ):
		i += 1; if t == null or t.way != "cloth": continue
		var R := PackedVector3Array(); for p in t.grid: R.append( pl.v3( p ) )
		var im := Image.create_empty( NX, NY, false, Image.FORMAT_RGBAF ); var q := { i = i, t = t, R = R, d = PackedVector3Array(), v = PackedVector3Array(), im = im, tex = ImageTexture.create_from_image( im ), data = PackedFloat32Array(), holes = PackedVector4Array(), nh = 0, mats = [], kg = t.kg / ( t.size[ 0 ] * t.size[ 1 ] ), h = float( t.size[ 1 ] ), w = float( t.size[ 0 ] ), n = Vector3.ZERO, e = 1., busy = 1., room = t.room }
		q.d.resize( NX * NY ); q.v.resize( NX * NY ); q.data.resize( NX * NY * 4 ); q.holes.resize( 12 ); var M: Array = t.pose; q.n = Vector3( M[ 6 ], M[ 7 ], M[ 8 ] ).normalized(); q.x = Vector3( M[ 0 ], M[ 1 ], M[ 2 ] ).normalized()
		for p in t.parts:
			var mi: MeshInstance3D = pl.skins[ int( p[ 0 ] ) ]; var m: ShaderMaterial = pl.stuff( mi.get_meta( "mat" ), "VL", t.room ).duplicate(); m.shader = pl.shader_cloth( mi.get_meta( "mat" ) ); m.set_shader_parameter( "sag", q.tex ); m.set_shader_parameter( "torn", q.holes ); m.set_shader_parameter( "sheet", Vector2( q.w, q.h ) ); mi.material_override = m; mi.extra_cull_margin = 1.2; q.mats.append( m )
		var b := StaticBody3D.new(); b.collision_layer = 16; b.collision_mask = 0; b.set_meta( "kind", "cloth" ); b.set_meta( "cloth", all.size() ); var s := CollisionShape3D.new(); var c := ConcavePolygonShape3D.new(); c.backface_collision = true; var F := PackedVector3Array()
		for y in NY - 1: for x in NX - 1: var o := y * NX + x; F.append_array( [ R[ o ], R[ o + 1 ], R[ o + NX ], R[ o + 1 ], R[ o + NX + 1 ], R[ o + NX ] ] )
		c.set_faces( F ); s.shape = c; b.add_child( s ); add_child( b ); all.append( q )
func nearest( q: Dictionary, at: Vector3 ) -> int:
	var b := 0; var bd := 1e9
	for k in NX * NY: var dd: float = ( q.R[ k ] + q.d[ k ] ).distance_squared_to( at ); if dd < bd: bd = dd; b = k
	return b
func hit( i: int, at: Vector3, d: Vector3, J: float, r := .0045 ):
	var q: Dictionary = all[ i ]; var k := nearest( q, at ); var x := k % NX; var y := k / NX; q.busy = 3.
	for yy in range( maxi( 1, y - 1 ), mini( NY, y + 2 ) ): for xx in range( maxi( 0, x - 1 ), mini( NX, x + 2 ) ): q.v[ yy * NX + xx ] += d * J * ( .9 if xx == x and yy == y else .35 )
	var u := Vector2( x / float( NX - 1 ), y / float( NY - 1 ) ); var ex: Vector3 = q.R[ y * NX + mini( x + 1, NX - 1 ) ] - q.R[ y * NX + maxi( x - 1, 0 ) ]; u.x += clampf( ( at - q.R[ k ] - q.d[ k ] ).dot( ex.normalized() ) / maxf( ex.length(), .01 ), -.5, .5 ) * 2. / ( NX - 1 ); u.y -= ( at.y - q.R[ k ].y - q.d[ k ].y ) / q.h
	q.holes[ q.nh % 12 ] = Vector4( clampf( u.x, 0, 1 ), clampf( u.y, 0, 1 ), r, randf() * 9. ); q.nh += 1; for m in q.mats: m.set_shader_parameter( "torn", q.holes )
func space( q: Dictionary ) -> PackedFloat32Array:  # how far each point can swing into the room before it lies against something
	var o := PackedFloat32Array(); var sp := get_world_3d().direct_space_state
	for k in NX * NY:
		var free := 1.; var p: Vector3 = q.R[ k ]
		for sd in [ -.08, 0., .08 ]: var r := PhysicsRayQueryParameters3D.create( p + q.x * sd - q.n * .02, p + q.x * sd + q.n * 1., 1 ); r.hit_from_inside = true; var h := sp.intersect_ray( r ); if h: free = minf( free, maxf( 0., ( h.position - p ).dot( q.n ) - .05 ) )
		o.append( free )
	for y in range( NY - 2, -1, -1 ): for x in NX: o[ y * NX + x ] = minf( o[ y * NX + x ], o[ ( y + 1 ) * NX + x ] + .22 )   # it bends over an edge, it does not break
	return o
func step( dt: float, air: Callable, who: Vector3, whov: Vector3, eye: Vector3 ):
	dt = minf( dt, 1. / 50. )
	for q in all:
		var mid_: Vector3 = q.R[ NX * NY / 2 ]; if mid_.distance_to( eye ) > 14.: continue
		var a: Vector3 = air.call( mid_ ); var close := Vector2( mid_.x - who.x, mid_.z - who.z ).length() < 1.6; q.busy -= dt
		if a.length() < .05 and not close and q.busy < 0.: continue
		if a.length() > .05 or close: q.busy = 2.
		if not q.has( "room_" ): q.room_ = space( q )
		var dy: float = q.h / ( NY - 1 ); var dx: float = absf( q.t.x1 - q.t.x0 ) / ( NX - 1 ) + .03; var d: PackedVector3Array = q.d; var v: PackedVector3Array = q.v; var R: PackedVector3Array = q.R; var press: float = .6 * 1.2 / maxf( q.kg, .08 ) * ( .35 if q.kg < .13 else 1. ); var stiff := 1.6 / ( dx * dx ) * .02
		for y in range( 1, NY ):
			var below: float = q.h - y * dy; var T1: float = G * ( below + dy * .5 ) / ( dy * dy ); var T2: float = G * maxf( 0., below - dy * .5 ) / ( dy * dy ) if y < NY - 1 else 0.
			for x in NX:
				var o := y * NX + x; var c := d[ o ]; var f := ( d[ o - NX ] - c ) * T1
				if y < NY - 1: f += ( d[ o + NX ] - c ) * T2
				if x > 0: f += ( d[ o - 1 ] - c ) * stiff
				if x < NX - 1: f += ( d[ o + 1 ] - c ) * stiff
				var g := .75 + .45 * sin( R[ o ].x * 5.1 + R[ o ].y * 3.3 + T * 3.7 ) * sin( R[ o ].x * 2.3 - T * 2.1 ); var rel := a * g - v[ o ]; f += rel * rel.length() * press; f -= v[ o ] * .55; f.y = 0.; v[ o ] += f * dt
		for y in range( 1, NY ):
			for x in NX:
				var o := y * NX + x; var c := d[ o ] + v[ o ] * dt; var reach: float = y * dy * ( .5 if q.kg < .13 else .26 ); if c.length() > reach: c = c.limit_length( reach ); v[ o ] *= .7
				var into: float = c.dot( q.n ); if into < -.055: c -= q.n * ( into + .055 ); v[ o ] -= q.n * minf( 0., v[ o ].dot( q.n ) ) * 1.2   # the wall behind
				elif into > q.room_[ o ]: c -= q.n * ( into - q.room_[ o ] ); v[ o ] -= q.n * maxf( 0., v[ o ].dot( q.n ) ) * 1.2   # what stands in front
				if close and R[ o ].y > who.y - .1 and R[ o ].y < who.y + 1.9: var p := R[ o ] + c - who; p.y = 0.; var l := p.length(); if l < .33 and l > .001: c += p / l * ( .33 - l ); v[ o ] = v[ o ].lerp( whov, .3 )
				d[ o ] = c
		q.d = d; q.v = v; var D: PackedFloat32Array = q.data
		for x in NX:
			var up := 0.
			for y in NY:
				var o := y * NX + x; if y > 0: var s := d[ o ] - d[ o - NX ]; up += dy - sqrt( maxf( .01, dy * dy - s.x * s.x - s.z * s.z ) )
				D[ o * 4 ] = d[ o ].x; D[ o * 4 + 1 ] = up; D[ o * 4 + 2 ] = d[ o ].z
		q.data = D; q.im.set_data( NX, NY, false, Image.FORMAT_RGBAF, D.to_byte_array() ); q.tex.update( q.im )
	T += dt
var T := 0.
