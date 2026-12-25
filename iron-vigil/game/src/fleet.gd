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
static func stuff( pl: Node3D, mat: String ) -> Material:  # the place's own material, lit from its lattice, with the shade between the parts
	var k := "%d|%s" % [ pl.get_instance_id(), mat ]
	if not stuffs.has( k ):
		var m: ShaderMaterial = ( pl.stuff( mat, "PV", "street" ) as ShaderMaterial ).duplicate(); var sk: String = "wheels" + str( pl.mats[ mat ].kind ) + str( m.shader.get_instance_id() )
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
