extends RefCounted
# fleet.gd : what drives: made in the workshop ( make/fleet.py ), put together here part by part, each part on its own hinge
const Raw := preload( "res://src/raw.gd" ); const Place := preload( "res://src/place.gd" )
static var H := {}; static var b: PackedByteArray; static var meshes := {}; static var stuffs := {}
static func v( a ) -> Vector3: return Vector3( a[ 0 ], a[ 1 ], a[ 2 ] )
static func need():
	if H.is_empty(): H = JSON.parse_string( FileAccess.get_file_as_string( "res://world/fleet.json" ) ); b = Raw.bytes( "res://world/fleet.bin" )
static func cut( r ) -> PackedByteArray: return b.slice( int( r[ 0 ] ), int( r[ 0 ] ) + int( r[ 1 ] ) )
static func mesh( model: String, part: String ) -> ArrayMesh:
	var k := model + "|" + part
	if not meshes.has( k ):
		var me := ArrayMesh.new()
		for s in H[ model ].parts[ part ].s:
			var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = cut( s.P ).to_vector3_array(); A[ Mesh.ARRAY_NORMAL ] = cut( s.N ).to_vector3_array(); A[ Mesh.ARRAY_TANGENT ] = cut( s.T ).to_float32_array(); A[ Mesh.ARRAY_TEX_UV ] = cut( s.U ).to_vector2_array(); A[ Mesh.ARRAY_COLOR ] = cut( s.C ).to_color_array(); A[ Mesh.ARRAY_INDEX ] = cut( s.F ).to_int32_array(); me.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A )
		meshes[ k ] = me
	return meshes[ k ]
static func light( o: Node3D, pl: Node3D, room: String ):  # it drove from the street onto the square: the light of where it is now
	if o.get_meta( "room", "street" ) == room: return
	o.set_meta( "room", room ); var P: Dictionary = o.get_meta( "parts" ); var q: Dictionary = o.get_meta( "q" )
	for n in P:
		var mi: MeshInstance3D = P[ n ].get_child( 0 ); var i := 0
		for s in q.parts[ n ].s: mi.set_surface_override_material( i, stuff( pl, s.mat, room ) ); i += 1
	for m in o.get_meta( "belt", { m = [] } ).m:
		var i := 0
		for s in q.parts.link.s: m.mesh.surface_set_material( i, stuff( pl, s.mat, room ) ); i += 1
static func stuff( pl: Node3D, mat: String, room := "street" ) -> Material:  # the place's own material, lit from its lattice, with the shade between the parts
	var k := "%d|%s|%s" % [ pl.get_instance_id(), mat, room ]
	if not stuffs.has( k ):
		var m: ShaderMaterial = ( pl.stuff( mat, "PV", room ) as ShaderMaterial ).duplicate(); var sk: String = "wheels" + str( pl.mats[ mat ].kind ) + str( m.shader.get_instance_id() )
		if not Place.shaders.has( sk ): var s := Shader.new(); s.code = m.shader.code.replace( "#include", "#define WHEELS\n#include" ); Place.shaders[ sk ] = s
		m.shader = Place.shaders[ sk ]; stuffs[ k ] = m
	return stuffs[ k ]
static func build( model: String, pl: Node3D ) -> Node3D:  # Node3D with "parts": name -> the node one turns
	need(); var o := Node3D.new(); var parts := {}; var q: Dictionary = H[ model ]; o.name = model
	for n in q.parts:
		var p: Dictionary = q.parts[ n ]; if n == "link": continue
		var d := Node3D.new(); d.name = n; d.position = v( p.pivot ); o.add_child( d ); parts[ n ] = d; dress( d, model, n, pl )
	for l in [ [ "gun", "ring" ], [ "gun", "turret" ], [ "front", "fork" ], [ "rear", "swing" ] ]:   # what hangs on what
		if parts.has( l[ 0 ] ) and parts.has( l[ 1 ] ): var c: Node3D = parts[ l[ 0 ] ]; var h: Node3D = parts[ l[ 1 ] ]; var at := c.position - h.position; o.remove_child( c ); h.add_child( c ); c.position = at
	o.set_meta( "parts", parts ); o.set_meta( "q", q ); return o
static func dress( d: Node3D, model: String, n: String, pl: Node3D ):
	var mi := MeshInstance3D.new(); mi.mesh = mesh( model, n ); d.add_child( mi ); var i := 0; var g := MeshInstance3D.new(); var clear := false; mi.layers = Place.SOUL
	for s in H[ model ].parts[ n ].s: mi.set_surface_override_material( i, stuff( pl, s.mat ) ); i += 1
static func hulls( o: Node3D, layer: int, parts: Array ) -> AnimatableBody3D:  # solid for bodies and bullets: a hull round each part named
	var bd := AnimatableBody3D.new(); bd.sync_to_physics = false; bd.collision_layer = layer; bd.collision_mask = 0; bd.set_meta( "kind", "metal" ); o.add_child( bd ); var P: Dictionary = o.get_meta( "parts" )
	for n in parts:
		var c := CollisionShape3D.new(); var me: ArrayMesh = ( P[ n ].get_child( 0 ) as MeshInstance3D ).mesh; c.shape = me.create_convex_shape( true, true ); c.position = o.to_local( P[ n ].global_position ) if o.is_inside_tree() else P[ n ].position; bd.add_child( c )
	return bd

# ---- the shade under it: how much of the sky each bit of ground still sees ( the exact share a rectangle takes, seen from below )
static func share( a: float, b: float, h: float ) -> float: var x := a / h; var y := b / h; var p := sqrt( 1. + x * x ); var r := sqrt( 1. + y * y ); return ( x / p * atan( y / p ) + y / r * atan( x / r ) ) / TAU
static func shade( o: Node3D, plates: Array, w: float, l: float ) -> Decal:  # plates: [ x0, x1, z0, z1, height above ground ]
	var N := 48; var M := 96; var W := w + 1.7; var L := l + 1.7; var i := Image.create( N, M, false, Image.FORMAT_RGBA8 ); var c := Image.create( N, M, false, Image.FORMAT_RGBA8 )
	for k in M:
		for j in N:
			var x := ( ( j + .5 ) / N - .5 ) * W; var z := ( ( k + .5 ) / M - .5 ) * L; var open_ := 1.
			for q in plates: var h: float = q[ 4 ]; open_ *= 1. - clampf( share( q[ 1 ] - x, q[ 3 ] - z, h ) - share( q[ 0 ] - x, q[ 3 ] - z, h ) - share( q[ 1 ] - x, q[ 2 ] - z, h ) + share( q[ 0 ] - x, q[ 2 ] - z, h ), 0., 1. )
			var e := smoothstep( 0., .16, minf( minf( j + .5, N - j - .5 ) / N, minf( k + .5, M - k - .5 ) / M ) ); i.set_pixel( j, k, Color( 0, 0, 0, clampf( ( 1. - open_ ) * .94 * e, 0., .94 ) ) ); c.set_pixel( j, k, Color( 0., .9, 0., 1. ) )
	var d := Decal.new(); d.texture_albedo = ImageTexture.create_from_image( i ); d.texture_orm = ImageTexture.create_from_image( c ); d.size = Vector3( W, .7, L ); d.upper_fade = .25; d.lower_fade = .25; d.cull_mask = 1; d.normal_fade = .3; o.add_child( d ); return d
const PLATES := { percheron = [ [ -.05, .05, -1.10, -.55, .05 ], [ -.05, .05, .62, 1.15, .05 ], [ -.17, .17, -.55, .45, .30 ] ], hauler = [ [ -1.22, 1.22, -4.6, 4.25, .95 ], [ .85, 1.2, 2.6, 3.5, .06 ], [ -1.2, -.85, 2.6, 3.5, .06 ], [ .75, 1.22, -3.55, -1.3, .07 ], [ -1.22, -.75, -3.55, -1.3, .07 ] ], guntruck = [ [ -.98, .98, -2.6, 2.7, .42 ], [ .75, 1.05, -1.85, -1.2, .05 ], [ -1.05, -.75, -1.85, -1.2, .05 ], [ .75, 1.05, 1.4, 2.05, .05 ], [ -1.05, -.75, 1.4, 2.05, .05 ] ], tank = [ [ -1.75, 1.75, -3.7, 3.4, .55 ], [ 1.08, 1.68, -2.8, 2.6, .05 ], [ -1.68, -1.08, -2.8, 2.6, .05 ] ] }
# ---- a tank's belts: links laid round the wheels
static func belt( W: Array ) -> PackedVector2Array:  # the line round the wheels ( z, y ), closed, evenly spaced
	var pts := PackedVector2Array()
	for q in W: for k in 48: pts.append( Vector2( q[ 0 ], q[ 1 ] ) + Vector2.from_angle( TAU * k / 48. ) * ( float( q[ 2 ] ) + .028 ) )
	return Geometry2D.convex_hull( pts )
static func treads( o: Node3D, pl: Node3D ):
	var q: Dictionary = o.get_meta( "q" ); var t: Dictionary = q.meta.track; var line := belt( t.w ); var len_ := 0.
	for i in line.size() - 1: len_ += line[ i ].distance_to( line[ i + 1 ] )
	var n := roundi( len_ / float( t.pitch ) ); var a := []
	for sd in [ 1., -1. ]:
		var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.mesh = mesh( "tank", "link" ).duplicate(); var i := 0
		for s in q.parts.link.s: m.mesh.surface_set_material( i, stuff( pl, s.mat ) ); i += 1
		m.instance_count = n; var mi := MultiMeshInstance3D.new(); mi.multimesh = m; mi.position.x = float( t.z ) * sd; mi.layers = Place.SOUL; o.add_child( mi ); a.append( m )
	o.set_meta( "belt", { line = line, len = len_, n = n, m = a, at = [ 0., 0. ] } ); lay( o, 0, 0. ); lay( o, 1, 0. )
static func lay( o: Node3D, e: int, run: float ):  # run: metres this side has gone
	var b: Dictionary = o.get_meta( "belt" ); var st: float = b.len / b.n; var line: PackedVector2Array = b.line; b.at[ e ] = run; var s := fposmod( -run, st ); var i := 0; var had := 0.; var seg := line[ 0 ].distance_to( line[ 1 ] )
	for k in int( b.n ):
		var w := s + k * st
		while w > had + seg and i < line.size() - 2: had += seg; i += 1; seg = line[ i ].distance_to( line[ i + 1 ] )
		var p := line[ i ].lerp( line[ i + 1 ], clampf( ( w - had ) / maxf( seg, 1e-5 ), 0., 1. ) ); var d := ( line[ i + 1 ] - line[ i ] ).normalized(); var z := Vector3( 0, d.y, d.x ); var y := Vector3( 0, d.x, -d.y ); b.m[ e ].set_instance_transform( k, Transform3D( Basis( y.cross( z ), y, z ), Vector3( 0, p.y, p.x ) ) )
