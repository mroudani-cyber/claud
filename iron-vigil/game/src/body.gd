extends RefCounted
# body.gd : a body the engine moves joint by joint. Turns are whole-body turns against the standing pose, as in the workshop ( man.py ).
# Space: feet at zero, y up, +z ahead, +x the body's left. Every body is one line in one sheet of numbers which the shader reads.
const Folk := preload( "res://src/folk.gd" )
const PEL := 0; const BEL := 1; const WAI := 2; const CHE := 3; const NEC := 4; const HEA := 5; const L := 6; const R := 14; const CLA := 0; const ARM := 1; const FOR := 2; const HAN := 3; const THI := 4; const SHA := 5; const FOO := 6; const TOE := 7
const W := 512; const H := 128
static var data: PackedFloat32Array; static var sheet: ImageTexture; static var img: Image; static var used := 0; static var fresh := false; static var idle: Array[int] = []
static func line() -> int:
	if sheet == null: data.resize( W * H * 4 ); img = Image.create_empty( W, H, false, Image.FORMAT_RGBAF ); sheet = ImageTexture.create_from_image( img )
	if not idle.is_empty(): return idle.pop_back()
	used += 1; if used > H: push_error( "too many bodies" )
	return min( used - 1, H - 1 )
static func flush():  # once a frame, after everybody has moved
	if fresh: fresh = false; img.set_data( W, H, false, Image.FORMAT_RGBAF, data.to_byte_array() ); sheet.update( img )
static func put( row: int, b: int, m: Transform3D ):
	var o := ( row * W + b * 3 ) * 4; var x := m.basis.x; var y := m.basis.y; var z := m.basis.z; var t := m.origin; data[ o ] = x.x; data[ o + 1 ] = y.x; data[ o + 2 ] = z.x; data[ o + 3 ] = t.x; data[ o + 4 ] = x.y; data[ o + 5 ] = y.y; data[ o + 6 ] = z.y; data[ o + 7 ] = t.y; data[ o + 8 ] = x.z; data[ o + 9 ] = y.z; data[ o + 10 ] = z.z; data[ o + 11 ] = t.z; fresh = true
static func frame( d: Vector3, p: Vector3 ) -> Basis: d = d.normalized(); var x := d.cross( p ).normalized(); return Basis( x, d, x.cross( d ) )
static func rv( x: float, y := 0., z := 0. ) -> Basis: return Basis.from_euler( Vector3( deg_to_rad( x ), deg_to_rad( y ), deg_to_rad( z ) ), EULER_ORDER_YXZ )
static func part_turn( b: Basis, f: float ) -> Basis: return Basis( Quaternion.IDENTITY.slerp( b.orthonormalized().get_rotation_quaternion(), f ) )

var name: String; var q: Dictionary; var J := PackedVector3Array(); var par := PackedInt32Array(); var G: Array[Basis] = []; var P := PackedVector3Array(); var root := Vector3.ZERO; var open := 0.; var S := 1.
var flex := [ PackedFloat32Array(), PackedFloat32Array() ]; var rest: PackedFloat32Array; var fj := [ [], [] ]; var ex := []; var node: Node3D; var mi: MeshInstance3D; var shade: MeshInstance3D; var row := 0; var row2 := -1; var bones := {}; var s0 := [ Vector3(), Vector3() ]; var F0 := [ Basis(), Basis() ]; var pa := [ Vector3(), Vector3() ]; var rh := [ Basis(), Basis() ]; var hidden := PackedInt32Array(); var len_ := {}; var plates := []; var sh: Dictionary; var away := 0; var room := {}
static func v( a ) -> Vector3: return Vector3( a[ 0 ], a[ 1 ], a[ 2 ] )
func setup( n: String, parent: Node3D, first := false ):
	name = n; q = Folk.person( n ); S = q.S; row = line(); var i := 0
	for b in q.bones: bones[ b ] = i; i += 1
	for b in q.names: J.append( v( q.J[ b ] ) ); par.append( -1 if q.par[ b ] == null else q.names.find( q.par[ b ] ) ); G.append( Basis() ); P.append( v( q.J[ b ] ) )
	for e in 2:
		var o := L if e == 0 else R; var x := 1. if e == 0 else -1.; s0[ e ] = ( J[ o + HAN ] - J[ o + FOR ] ).normalized(); F0[ e ] = frame( s0[ e ], Vector3( 0, 0, 1 ) ); pa[ e ] = Vector3( -x * cos( deg_to_rad( 42. ) ), -sin( deg_to_rad( 42. ) ), 0. ); rh[ e ] = Basis( pa[ e ], s0[ e ], Vector3( 0, 0, 1 ) ).transposed()   # rows: palm, fingers, thumb at rest
		flex[ e ].resize( 20 ); var fi := int( bones[ "lf00" if e == 0 else "rf00" ] )
		for k in 5:
			for j in 3: var f: Dictionary = q.fingers[ k ][ j ]; var ax := v( f.ax ); fj[ e ].append( [ fi + k * 3 + j, v( f.p ) * Vector3( x, 1, 1 ), ( ax if e == 0 else Vector3( ax.x, -ax.y, -ax.z ) ).normalized() ] )
	rest = PackedFloat32Array( q.restflex )
	for e in 2:
		for k in 15: flex[ e ][ k ] = rest[ k ]
	for x in q.extra: if bones.has( x[ 0 ] ): ex.append( [ int( bones[ x[ 0 ] ] ), v( x[ 1 ] ), q.names.find( x[ 2 ] ), q.names.find( x[ 3 ] ), float( x[ 4 ] ), x[ 5 ] == "lift", ( x[ 5 ] as String ).begins_with( "swing" ), x[ 5 ] == "swing" ] )
	for c in q.get( "chains", [] ):
		var c_ := { a = q.names.find( c.a ), b = int( bones[ c.name + "0" ] ), p = PackedVector3Array(), x = PackedVector3Array(), o = PackedVector3Array(), l = PackedFloat32Array(), stiff = float( c.stiff ), drag = float( c.drag ), r = float( c.r ), cloth = ( c.name as String ).substr( 0, 2 ) in [ "sc", "ct" ] or c.name == "bld" }
		for p in c.p: c_.p.append( v( p ) )
		for k in c_.p.size() - 1: c_.l.append( c_.p[ k ].distance_to( c_.p[ k + 1 ] ) )
		chains.append( c_ )
	if q.has( "shield" ): sh = { c = v( q.shield.c ), n = v( q.shield.n ), up = v( q.shield.up ), T = int( q.shield.T ), off = q.shield.off, b = int( bones[ "sw0" ] ) }
	seen_ = first; node = Node3D.new(); parent.add_child( node ); mi = MeshInstance3D.new(); mi.mesh = Folk.live_mesh( n, sheet ); mi.set_instance_shader_parameter( "row", row ); node.add_child( mi )
	wear(); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; shade = double( n, node, row ); shade.custom_aabb = AABB( Vector3( -.8, -.1, -.8 ), Vector3( 1.6, 2.1, 1.6 ) )
	if first:  # he does not see his own head, but it throws its shadow
		row2 = line(); shade.set_instance_shader_parameter( "row", row2 )
		for b in q.bones:
			if b in [ "head", "neck", "nvg" ] or b.begins_with( "nape" ) or b.begins_with( "neck" ) or b.begins_with( "pl" ): hidden.append( int( bones[ b ] ) )
static func double( n: String, host: Node3D, r: int ) -> MeshInstance3D:  # what the lamps see of him: a hundredth of his triangles
	var s := MeshInstance3D.new(); s.mesh = Folk.live_mesh( n, sheet, 2 ); s.set_instance_shader_parameter( "row", r ); s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; host.add_child( s ); return s
func light( l: Dictionary ):
	if room == l: return
	room = l; Folk.dress( mi, name, l, away )
	for i in cm.size(): Folk.dress( cm[ i ], name, l, 3 + i )
func far( on: bool ):
	var a := 1 if on else 0
	if a != away:
		away = a; mi.mesh = Folk.live_mesh( name, sheet, a ); Folk.dress( mi, name, room, a )
		if on: undress()
		else: wear()
func near_( d: float, zoom: float ):  # how much of him is drawn: all of it only where it can be seen
	var e := d / maxf( zoom, 1. ); far( e > ( 6.2 if away else 7.4 ) )
func gone(): undress(); node.queue_free(); idle.append( row ); if row2 >= 0: idle.append( row2 )
func fk():
	P[ 0 ] = root
	for i in range( 1, 22 ): var p := par[ i ]; P[ i ] = P[ p ] + G[ p ] * ( J[ i ] - J[ p ] )
func fk_arm( e: int ):
	var o := L if e == 0 else R
	for i in range( o, o + 4 ): var p := par[ i ]; P[ i ] = P[ p ] + G[ p ] * ( J[ i ] - J[ p ] )
func at( b: int, p: Vector3 ) -> Vector3: return P[ b ] + G[ b ] * ( p - J[ b ] )
func limb( a: Vector3, b: Vector3, l0: float, l1: float, pole: Vector3 ) -> Array:  # middle and end of two bones towards b, bent to the pole
	var d := b - a; var l := clampf( d.length(), .05, ( l0 + l1 ) * .9992 ); d = d.normalized(); var ca := clampf( ( l0 * l0 + l * l - l1 * l1 ) / ( 2. * l0 * l ), -1., 1. ); var pp := ( pole - d * pole.dot( d ) ).normalized(); return [ a + d * l0 * ca + pp * l0 * sqrt( 1. - ca * ca ), a + d * l ]
func arm( e: int, w: Vector3, hand: Basis, pole: Vector3 ):  # wrist to w, the hand turned so; the shoulder goes along
	var o := L if e == 0 else R; var x := 1. if e == 0 else -1.; var C := G[ CHE ]; var s := P[ CHE ] + C * ( J[ o + ARM ] - J[ CHE ] ); var l0 := J[ o + FOR ].distance_to( J[ o + ARM ] ); var l1 := J[ o + HAN ].distance_to( J[ o + FOR ] ); var t := C.transposed() * ( w - s ); var far_ := t.length() / ( l0 + l1 )
	var pro := clampf( ( far_ - .62 ) * 52., 0., 20. ) * clampf( t.z * 3., -.6, 1. ) + clampf( -t.x * x * 30., 0., 12. ); var ele := clampf( ( t.y + .12 ) * 55., -3., 26. ); G[ o ] = C * rv( 0., -x * pro, x * ele ); P[ o ] = P[ CHE ] + C * ( J[ o ] - J[ CHE ] ); s = P[ o ] + G[ o ] * ( J[ o + ARM ] - J[ o ] )
	var m := limb( s, w, l0, l1, pole ); var d: Vector3 = ( m[ 0 ] - s ).normalized(); var f: Vector3 = ( m[ 1 ] - m[ 0 ] ).normalized(); var F: Basis = F0[ e ].transposed(); var bd := f - d * f.dot( d ); if bd.length() < .02: bd = pole
	G[ o + ARM ] = frame( d, bd ) * F; var A := frame( f, -d + f * f.dot( d ) ) * F; var r := ( A.transposed() * hand ).orthonormalized().get_rotation_quaternion(); var ax := Vector3( r.x, r.y, r.z ); var an := 2. * atan2( ax.dot( s0[ e ] ), r.w ); an = wrapf( an, -PI, PI ); G[ o + FOR ] = A * Basis( s0[ e ], an * .55 ); G[ o + HAN ] = hand; fk_arm( e )
func hand_basis( e: int, f: Vector3, p: Vector3 ) -> Basis: f = f.normalized(); p = ( p - f * p.dot( f ) ).normalized(); var t := p.cross( f ) * ( 1. if e == 0 else -1. ); return ( Basis( p, f, t ) * rh[ e ] ).orthonormalized()
func leg( e: int, ankle: Vector3, foot: Basis, pole: Vector3, toe := 0. ):
	var o := L if e == 0 else R; var h := P[ PEL ] + G[ PEL ] * ( J[ o + THI ] - J[ PEL ] ); var m := limb( h, ankle, J[ o + SHA ].distance_to( J[ o + THI ] ), J[ o + FOO ].distance_to( J[ o + SHA ] ), pole ); var z := Vector3( 0, 0, 1 )
	G[ o + THI ] = frame( m[ 0 ] - h, pole ) * frame( J[ o + SHA ] - J[ o + THI ], z ).transposed(); G[ o + SHA ] = frame( m[ 1 ] - m[ 0 ], pole ) * frame( J[ o + FOO ] - J[ o + SHA ], z ).transposed(); G[ o + FOO ] = foot; G[ o + TOE ] = foot * rv( -toe )
	for i in range( o + THI, o + 8 ): var p := par[ i ]; P[ i ] = P[ p ] + G[ p ] * ( J[ i ] - J[ p ] )
func skin( i: int ) -> Transform3D: return Transform3D( G[ i ], P[ i ] - G[ i ] * J[ i ] )
func nvp() -> Vector3:
	for x in q.extra: if x[ 0 ] == "nvg": return v( x[ 1 ] )
	return Vector3()
func write():
	for i in 22: put( row, i, skin( i ) )
	for e in 2:
		var M := skin( ( L if e == 0 else R ) + HAN ); var A := M; var fl: PackedFloat32Array = flex[ e ]
		for k in 15:
			var f: Array = fj[ e ][ k ]; var b := Basis( f[ 2 ], deg_to_rad( fl[ k ] - rest[ k ] ) ); if k % 3 == 0: A = M; b = Basis( pa[ e ] if e == 0 else -pa[ e ], deg_to_rad( fl[ 15 + k / 3 ] ) ) * b
			var p: Vector3 = f[ 1 ]; A = A * Transform3D( b, p - b * p ); put( row, f[ 0 ], A )
	for x in ex:
		var a: int = x[ 2 ]; var b: int = x[ 3 ]; var f: float = x[ 4 ]; var p: Vector3 = x[ 1 ]; var r: Basis; var c := at( a, p )
		if x[ 5 ]: var u := ( G[ a ].transposed() * G[ b ] ).orthonormalized().get_rotation_quaternion(); var w := u.get_axis() * u.get_angle() if absf( u.w ) < .99999 else Vector3(); r = G[ a ] * Basis( Vector3( 0, 0, 1 ), w.z * .3 ) * Basis( Vector3( .85, 0., -.527 * signf( p.x ) ).normalized(), w.x * f if w.x < 0. else w.x * .12 )
		elif x[ 6 ]:   # a shoulder: all of it goes forward with the arm, and one strip slides over the other when the arm is lifted sideways
			var d0: Vector3 = ( J[ b + 1 ] - J[ b ] ).normalized(); var d := G[ a ].transposed() * G[ b ] * d0; var sg := signf( d0.x ); var ab := asin( clampf( d.x * sg, -1., 1. ) ) - asin( d0.x * sg ); var sp := .74 + .22 * f if x[ 7 ] else .85
			var pi_ := clampf( atan2( d.z, -d.y ), -.9, 1.9 ) * smoothstep( .12, .45, Vector2( d.y, d.z ).length() ); r = G[ a ] * Basis( Vector3( 1, 0, 0 ), -pi_ * sp ) * Basis( Vector3( 0, 0, 1 ), sg * ab * f ); c = c.lerp( at( b, p ), .6 )
		else: r = G[ a ] * part_turn( G[ a ].transposed() * G[ b ], f ); c = c.lerp( at( b, p ), f )
		put( row, x[ 0 ], Transform3D( r, c - r * p ) )
	if not sh.is_empty(): shield()
	if bones.has( "nvg" ): var np := nvp(); var hb := skin( HEA ); var nb := Basis( Vector3( 1, 0, 0 ), deg_to_rad( lerpf( -136., 0., nv ) ) ); put( row, bones.nvg, hb * Transform3D( nb, np - nb * np ) if not bare else Transform3D( Basis().scaled( Vector3.ONE * 1e-5 ), hb * np ) )
	if cl_: put( row, bones.bld0, skin( PEL ) ); cling()
	hang()
	if row2 >= 0:
		var o := row * W * 4; var n := int( bones.size() ) * 12
		for i in n: data[ row2 * W * 4 + i ] = data[ o + i ]
		for b in hidden:
			for i in 12: data[ o + b * 12 + i ] = 0.
			data[ o + b * 12 + 3 ] = root.x; data[ o + b * 12 + 7 ] = root.y; data[ o + b * 12 + 11 ] = root.z
	fresh = true
# ---- what he wears touches ( native/cling.c ): plates push each other aside, cloth lies on what is beneath it, the sword hangs on its slings
static var solver: Object; static var first_ := {}; var cl_ := 0; var cm: Array[MeshInstance3D] = []; var props := {}; var boxes := PackedFloat32Array(); var boxt := 0; var last2 := -1.; var spent := 0; var deep := false; var seen_ := false; var nv := 0.; static var keep := false; static var fed := []
func wear():
	if cl_ or OS.has_environment( "PLAIN" ) or not q.has( "cling" ) or not ClassDB.class_exists( "Cling" ): return
	if solver == null: solver = ClassDB.instantiate( "Cling" )
	if not first_.has( name ): first_[ name ] = solver.make( preload( "res://src/raw.gd" ).bytes( "res://folk/%s.cling" % name ) )
	cl_ = int( solver.run( 1, first_[ name ], PackedFloat32Array(), PackedFloat32Array() )[ 0 ] ); put( row, bones[ "loose" ], Transform3D() ); for b in q.cling.loose: loose_.append( int( bones[ b ] ) )
	for i in q.cloths.size():
		var m: ArrayMesh = Folk.live_mesh( name, sheet, 3 + i ).duplicate(); m.custom_aabb = AABB( Vector3( -1.6, -1.2, -1.6 ), Vector3( 3.2, 3.8, 3.2 ) ); var x := MeshInstance3D.new(); x.mesh = m; x.set_instance_shader_parameter( "row", row ); node.add_child( x ); cm.append( x ); if not room.is_empty(): Folk.dress( x, name, room, 3 + i )
		if seen_ and q.cloths[ i ] == "scarf": x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
func undress():
	if task >= 0: WorkerThreadPool.wait_for_task_completion( task ); task = -1
	fix.clear(); job = {}
	if cl_: solver.run( 2, cl_, PackedFloat32Array(), PackedFloat32Array() ); cl_ = 0
	for x in cm: x.queue_free()
	cm.clear()
func around_( T: Transform3D ):  # the hard things of the world near him, as boxes
	boxes.clear(); if not node.is_inside_tree(): return
	var s := PhysicsShapeQueryParameters3D.new(); var b := SphereShape3D.new(); b.radius = 1.35; s.shape = b; s.transform = Transform3D( Basis(), T.origin + Vector3( 0, .75, 0 ) ); s.collision_mask = 1 | 8; var ss := node.get_world_3d().direct_space_state; if ss == null: return
	for h in ss.intersect_shape( s, 24 ):
		var o: CollisionObject3D = h.collider; if o is CharacterBody3D: continue
		var own := o.shape_find_owner( h.shape ); var sp := o.shape_owner_get_shape( own, 0 ); if sp is not BoxShape3D: continue
		var x: Transform3D = o.global_transform * o.shape_owner_get_transform( own ); var z: Vector3 = sp.size * .5; for i in 3: boxes.append_array( [ x.basis.x[ i ], x.basis.y[ i ], x.basis.z[ i ], x.origin[ i ] ] )
		boxes.append_array( [ z.x, z.y, z.z ] )
var bare := false   # no goggles on the helmet
var task := -1; var job := {}; var fix := {}; var loose_ := PackedInt32Array(); var dist_ := 0.   # the contacts are worked out beside the game, on the other cores: what comes back is how each piece lies against where it would hang, and that is laid on wherever he is by then
static func tf( A: PackedFloat32Array, o: int ) -> Transform3D: return Transform3D( Basis( Vector3( A[ o ], A[ o + 4 ], A[ o + 8 ] ), Vector3( A[ o + 1 ], A[ o + 5 ], A[ o + 9 ] ), Vector3( A[ o + 2 ], A[ o + 6 ], A[ o + 10 ] ) ), Vector3( A[ o + 3 ], A[ o + 7 ], A[ o + 11 ] ) )
static func work( j: Dictionary, sv: Object, id: int, nc: int ):
	j.R = sv.run( 0, id, j.A, j.B ); var m := []
	for i in nc: m.append( sv.buf( id, i ) )
	j.m = m
func done_():
	if not job.has( "R" ) or job.R.is_empty(): return
	for b in loose_: fix[ b ] = tf( job.A, b * 12 ).affine_inverse() * tf( job.R, b * 12 )
	for i in cm.size(): if not job.m[ i ].is_empty(): RenderingServer.mesh_surface_update_vertex_region( cm[ i ].mesh.get_rid(), 0, 0, job.m[ i ] )
func cling():
	var now := clock if by_hand else Time.get_ticks_usec() / 1e6; var o := row * W * 4; var t0 := Time.get_ticks_usec()
	if task >= 0 and WorkerThreadPool.is_task_completed( task ): WorkerThreadPool.wait_for_task_completion( task ); task = -1; done_()
	if task < 0 and ( by_hand or last2 < 0. or now - last2 >= ( .0125 if dist_ < 4. else .021 if dist_ < 9. else .05 ) and ( dist_ < 24. or fix.is_empty() ) ):
		var dt := clampf( now - last2, 0., .05 ) if last2 >= 0. else 0.; last2 = now; var T := node.global_transform; var air := wind - rush * .24; var n := int( q.cling.bones ); var A := data.slice( o, o + n * 12 )
		for g in q.cling.guns: var x: Transform3D = props.get( g, Transform3D( Basis(), Vector3( 0, -40, 0 ) ) ); for i in 3: A.append_array( [ x.basis.x[ i ], x.basis.y[ i ], x.basis.z[ i ], x.origin[ i ] ] )
		boxt -= 1; if boxt <= 0: boxt = 6; around_( T ); if rush != Vector3.ZERO: boxes.clear()
		if carry != Vector3.ZERO: for i in range( 0, boxes.size(), 15 ): for k in 3: boxes[ i + 3 + 4 * k ] -= carry[ k ]
		T.origin -= carry
		var B := PackedFloat32Array(); for i in 3: B.append_array( [ T.basis.x[ i ], T.basis.y[ i ], T.basis.z[ i ], T.origin[ i ] ] )
		B.append_array( [ dt, clampi( ceili( dt / .0032 ), 1, 8 ), air.x, air.y, air.z, 0. ] ); B.append_array( boxes ); job = { A = A, B = B }
		if keep: fed.append( [ A, B.slice( 0, 18 ) ] )
		if by_hand or dt == 0.: work( job, solver, cl_, cm.size() ); done_()
		else: task = WorkerThreadPool.add_task( work.bind( job, solver, cl_, cm.size() ), true )
	for b in fix: put( row, b, tf( data, o + b * 12 ) * fix[ b ] )
	spent = Time.get_ticks_usec() - t0
# ---- what hangs from him: scarf, plume, belt end, coat tails, cables. Chains of points with weight; they lag, swing, lie against the body, feel the wind
var chains := []; var last_ := -1.; static var wind := Vector3( .5, 0., .3 ); static var clock := 0.; static var by_hand := false
var carry := Vector3.ZERO; var rush := Vector3.ZERO   # on the machine: how far it has carried him ( cloth moves with him ), and how fast the air comes
func hang():
	if chains.is_empty(): return
	var now := clock if by_hand else Time.get_ticks_usec() / 1e6; var dt := clampf( now - last_, 0., .05 ) if last_ >= 0. else 0.; last_ = now; var T := node.global_transform; T.origin -= carry; var air := wind - rush * .24; var n := clampi( ceili( dt / .0085 ), 1, 5 ); var h := dt / n
	# what they may not go into: trunk, thighs, head - as round bars in the world
	var bars := [ [ T * at( PEL, J[ PEL ] + Vector3( 0, -.05, 0 ) ), T * at( CHE, J[ CHE ] + Vector3( 0, .16, 0 ) ), .165 ], [ T * at( L + THI, J[ L + THI ] ), T * at( L + THI, J[ L + SHA ] ), .105 ], [ T * at( R + THI, J[ R + THI ] ), T * at( R + THI, J[ R + SHA ] ), .105 ], [ T * at( HEA, J[ HEA ] + Vector3( 0, .06, -.01 ) ), T * at( HEA, J[ HEA ] + Vector3( 0, .10, .02 ) ), .135 ] ]
	for c in chains:
		if cl_ and c.cloth: continue
		var A := T.basis * G[ c.a ]; var np: int = c.p.size(); var p0: Vector3 = T * at( c.a, c.p[ 0 ] ); var x: PackedVector3Array = c.x; var o: PackedVector3Array = c.o
		if x.size() != np or x[ 0 ].distance_to( p0 ) > 1.5:
			x.resize( np ); o.resize( np )
			for k in np: x[ k ] = T * at( c.a, c.p[ k ] ); o[ k ] = x[ k ]
		var from := x[ 0 ]
		for s in n:
			var base := from.lerp( p0, float( s + 1 ) / n ); var keep: float = exp( -float( c.drag ) * h )
			for k in range( 1, np ):
				var gust: Vector3 = air * ( .7 + .5 * sin( now * 2.1 + k * .7 + x[ k ].x ) ) * c.drag * .55; var vel: Vector3 = ( x[ k ] - o[ k ] ) * keep; o[ k ] = x[ k ]; x[ k ] += vel + ( Vector3( 0, -9.81, 0 ) + gust ) * h * h
			x[ 0 ] = base
			for it in 5:
				for k in range( 1, np ):
					var d := x[ k ] - x[ k - 1 ]; var l: float = c.l[ k - 1 ]; var want: Vector3 = ( A * ( c.p[ k ] - c.p[ k - 1 ] ) ) if k == 1 else ( x[ k - 1 ] - x[ k - 2 ] ).normalized() * l
					if k > 1: want = want.lerp( A * ( c.p[ k ] - c.p[ k - 1 ] ), .5 )
					d = d.lerp( want, minf( 1., float( c.stiff ) * ( 1.6 if k == 1 else .5 ) ) ); d = d.normalized() * l
					if k == 1: x[ 1 ] = x[ 0 ] + d
					else: var e := x[ k - 1 ] + d - x[ k ]; x[ k ] += e * .7; x[ k - 1 ] -= e * .3 if k > 1 else Vector3.ZERO
				for k in range( 1, np ):
					for b in bars:
						var ab: Vector3 = b[ 1 ] - b[ 0 ]; var u := clampf( ( x[ k ] - b[ 0 ] ).dot( ab ) / ab.length_squared(), 0., 1. ); var q_: Vector3 = b[ 0 ] + ab * u; var w := x[ k ] - q_; var m: float = b[ 2 ] + c.r - w.length()
						if m > 0. and w.length() > 1e-4 and not ( c.a == HEA and b[ 2 ] == .135 ): x[ k ] += w.normalized() * m; o[ k ] = o[ k ].lerp( x[ k ], .25 )
			for k in range( 1, np ): x[ k ] = x[ k - 1 ] + ( x[ k ] - x[ k - 1 ] ).normalized() * c.l[ k - 1 ]
		c.x = x; c.o = o; var I := T.affine_inverse()
		for k in np - 1:
			var r0: Vector3 = A * ( c.p[ k + 1 ] - c.p[ k ] ).normalized(); var r1 := ( x[ k + 1 ] - x[ k ] ).normalized(); var Q := Basis( Quaternion( r0, r1 ) ) if r0.dot( r1 ) > -.999 else Basis(); var M := I.basis * ( Q * A ); put( row, c.b + k, Transform3D( M, I * x[ k ] - M * c.p[ k ] ) )
func shield():  # packed on the forearm .. a wall; it hangs in a bearing and rights itself
	var A := skin( L + FOR ); var n: Vector3 = A.basis * sh.n; var u: Vector3 = A.basis * sh.up; var w := ( Vector3.UP - n * n.y ).normalized(); var an := atan2( u.cross( w ).dot( n ), u.dot( w ) ) * minf( 1., open * 2.2 ) if open > 0. else 0.; var Q := Basis( n.normalized(), an ); var c: Vector3 = A * sh.c; A = Transform3D( Q, c - Q * c ) * A; var t: float = open * ( float( sh.T ) - 1. ); var i := int( t ); var k: float = t - i; var o0: Array = sh.off[ i ]; var o1: Array = sh.off[ mini( i + 1, sh.T - 1 ) ]
	if open < .35:   # folded it lies close along the outside of the arm, away from the eye
		var s_ := 1. - smoothstep( 0., .35, open ); var fa := ( P[ L + HAN ] - P[ L + FOR ] ).normalized(); var ce: Vector3 = P[ L + FOR ]; var R_ := Basis( fa, sh.get( "roll", -1.9 ) * s_ ); A = Transform3D( R_, ce - R_ * ce ) * Transform3D( Basis(), -n.normalized() * .040 * s_ ) * A
	for j in o0.size(): put( row, sh.b + j, A * Transform3D( Basis(), v( o0[ j ] ).lerp( v( o1[ j ] ), k ) ) )
