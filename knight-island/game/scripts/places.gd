class_name Places extends Node3D
# Temple, bridge, cottage, camp and jetty, with their ivy, tiles and lilies.
const INST := { temple = [ [ "ivy_temple_0", "l", 26000 ], [ "pads_0", "p", 0 ], [ "lilies_0", "f", 0 ], [ "lilies_1", "f1", 0 ], [ "lilies_2", "f2", 0 ] ], cottage = [ [ "tiles_0", "t", 0 ], [ "ivy_cottage_0", "l", 0 ] ] }
func build() -> void:
	for v: String in [ "temple", "cottage", "camp" ]:
		var s: Node = ( load( "res://places/%s.glb" % v ) as PackedScene ).instantiate(); var inst := {}
		for m: MeshInstance3D in s.find_children( "*", "MeshInstance3D", true, false ):
			var n := String( m.name ); if n.begins_with( "inst_" ) or m.mesh.get_aabb().size.length() < 2.0 and v != "camp" and m.mesh.get_surface_count() == 1 and m.mesh.surface_get_material( 0 ).resource_name.split( "." )[ 0 ] in [ "ivy", "pad", "petal", "tile" ]: inst[ n.trim_prefix( "inst_" ) ] = m.mesh; continue
			var o := MeshInstance3D.new(); o.mesh = m.mesh; o.transform = m.transform; o.name = v + "_" + n
			for k in m.mesh.get_surface_count(): o.set_surface_override_material( k, Mats.house( m.mesh.surface_get_material( k ).resource_name ) )
			add_child( o ); var mt := m.mesh.surface_get_material( 0 ).resource_name.split( "." )[ 0 ]
			if mt != "rope": var b := StaticBody3D.new(); b.collision_layer = 1; b.set_meta( "mat", { temple_stone = "Marble", fieldstone = "Stone", plaster = "Plaster", wood = "Wood", bark = "Bark", bark2 = "Bark", glass = "Glass", canvas = "Cloth", iron = "Iron" }.get( mt, "Stone" ) ); b.set_meta( "part", o ); var c := CollisionShape3D.new(); c.shape = m.mesh.create_trimesh_shape(); b.add_child( c ); o.add_child( b )
		for f: String in DirAccess.get_files_at( "res://places" ):
			if not f.ends_with( ".f32" ) or not f.begins_with( v ): continue
			var key := f.trim_suffix( ".f32" ); var base: String = key.trim_prefix( v + "_" ); var mesh: Mesh = inst.get( base ); if mesh == null: mesh = inst.get( key ); if mesh == null: print( "no base mesh for ", key, " in ", inst.keys() ); continue
			var d := Land.f32( "res://places/" + f ); split( d, blade() if "ivy" in key else mesh, Mats.house( mesh.surface_get_material( 0 ).resource_name, "tile" in key ), 12. if "ivy" in key else 30. )
		s.free()
	jetty(); deck()
static func blade() -> ArrayMesh:  # what an ivy leaf is cut out of: folded along its middle, tip hanging
	var P := PackedVector3Array(); var N := PackedVector3Array(); var I := PackedInt32Array()
	for j in 3: for i in 3: var x := ( i - 1 ) * .62; var z := lerpf( -.68, .50, j / 2. ); P.append( Vector3( x, .02 + absf( x ) * .20 - .13 * pow( .5 - z, 2. ), z ) ); N.append( Vector3( -signf( x ) * .22, 1., -.18 * ( .5 - z ) ).normalized() )
	for j in 2: for i in 2: var a := j * 3 + i; I.append_array( [ a, a + 1, a + 3, a + 1, a + 4, a + 3 ] )
	var A := []; A.resize( Mesh.ARRAY_MAX ); A[ 0 ] = P; A[ 1 ] = N; A[ Mesh.ARRAY_INDEX ] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A ); return m
func deck() -> void:  # a smooth surface to walk on just above the bridge's cobbles
	var a := Vector3( 61.2, 0, -45.82 ); var b := Vector3( 80.2, 0, -31.65 ); var d := ( b - a ).normalized(); var r := Vector3( -d.z, 0, d.x ) * 1.45; var Y := [ 21.22, 21.33, 21.42, 21.60, 21.78, 21.95, 22.08, 22.18, 22.24, 22.27, 22.27, 22.25, 22.20, 22.12, 22.00, 21.84, 21.68, 21.50, 21.35, 21.22 ]; var P := PackedVector3Array(); var L_ := Y.size() - 1
	for i in L_: var p := a.lerp( b, float( i ) / L_ ); var q := a.lerp( b, float( i + 1 ) / L_ ); p.y = Y[ i ]; q.y = Y[ i + 1 ]; P.append_array( [ p - r, p + r, q + r, p - r, q + r, q - r ] )
	var sh := ConcavePolygonShape3D.new(); sh.set_faces( P ); sh.backface_collision = true; var c := CollisionShape3D.new(); c.shape = sh; var o := StaticBody3D.new(); o.collision_layer = 1; o.set_meta( "mat", "Stone" ); o.add_child( c ); add_child( o )
func split( d: PackedFloat32Array, mesh: Mesh, mat: Material, cell: float ) -> void:  # by cells, so what is out of view is not drawn
	var B := {}; for i in d.size() / 12: var k := Vector2i( int( floorf( d[ i * 12 + 3 ] / cell ) ), int( floorf( d[ i * 12 + 11 ] / cell ) ) ); if not B.has( k ): B[ k ] = PackedFloat32Array(); 
		
	for i in d.size() / 12: B[ Vector2i( int( floorf( d[ i * 12 + 3 ] / cell ) ), int( floorf( d[ i * 12 + 11 ] / cell ) ) ) ].append_array( d.slice( i * 12, i * 12 + 12 ) )
	for k: Vector2i in B: var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.mesh = mesh; m.instance_count = B[ k ].size() / 12; m.buffer = B[ k ]; var o := MultiMeshInstance3D.new(); o.multimesh = m; o.material_override = mat; o.visibility_range_end = 115. if cell < 20. else 0.; add_child( o )
func jetty() -> void:  # one in the south, and in the north the one the skiff lies at
	pier( Vector3( -135., 1.42, 393.3 ), 9, PI ); pier( Vector3( Boat.PIER.x, 1.42, Boat.PIER.z + 1.6 ), 11, 0. )
func pier( shore: Vector3, many: int, yaw: float ) -> void:  # sections butted end to end with their planks at one height
	var g := Scatter.glb( "res://models/pier.glb" ); var E := [ [ -1.76, 1.72, 3.21 ], [ -1.69, 1.23, 3.585 ], [ -1.69, 1.25, 3.32 ] ]; var z := 0.; var B := Basis( Vector3.UP, yaw )
	for i in many:
		var e: Array = E[ i % 3 ]; var m: ArrayMesh = g[ "pier_%d" % ( i % 3 ) ]; var o := MeshInstance3D.new(); o.mesh = m; o.transform = Transform3D( B, shore + B * Vector3( 0, -e[ 2 ], z - e[ 1 ] ) ); z -= e[ 1 ] - e[ 0 ] + .015; for k in m.get_surface_count(): o.set_surface_override_material( k, Mats.scan( m.surface_get_material( k ).resource_name, Vector2( 0, 1e5 ), true ) )
		add_child( o ); var b := StaticBody3D.new(); b.set_meta( "mat", "Wood" ); var c := CollisionShape3D.new(); c.shape = m.create_trimesh_shape(); b.add_child( c ); o.add_child( b )
	var w := StaticBody3D.new(); w.set_meta( "mat", "Wood" ); var bx := BoxShape3D.new(); bx.size = Vector3( 2.3, .06, -z ); var cs := CollisionShape3D.new(); cs.shape = bx; w.add_child( cs ); add_child( w ); w.transform = Transform3D( B, shore + B * Vector3( 0, -.028, z * .5 ) )  # no foot between two planks