class_name Grass extends Node3D
# Blades near, thinner further out; three sizes of tile carried along with the eye.
var rings: Array = []
func quality( q: Dictionary ) -> void:
	for c in get_children(): c.queue_free()
	rings.clear(); if q.grass <= 0: return
	var D: Array = [ [], [ [ 5., 90., 4, 11., 1. ], [ 10., 22., 2, 28., 2.2 ] ], [ [ 5., 240., 4, 11., 1. ], [ 10., 60., 2, 32., 1.9 ], [ 20., 11., 1, 75., 4.5 ] ], [ [ 5., 420., 4, 16., .9 ], [ 10., 120., 3, 44., 1.6 ], [ 20., 18., 1, 110., 4. ] ] ][ q.grass ]; var r0 := 0.
	for d: Array in D:
		var m := ShaderMaterial.new(); m.shader = load( "res://shaders/grass.gdshader" ); m.set_shader_parameter( "colors", load( "res://land/ground_color.png" ) ); m.set_shader_parameter( "range", Vector2( r0, d[ 3 ] ) ); m.set_shader_parameter( "wide", .0040 * d[ 4 ] ); m.set_shader_parameter( "edge", 3. if d[ 3 ] < 20. else 8. )
		var mesh := tile( d[ 0 ], int( d[ 1 ] * d[ 0 ] * d[ 0 ] ), d[ 2 ] ); var R := int( ceil( ( d[ 3 ] + 4. ) / d[ 0 ] ) ); var T := []
		for j in range( -R, R + 1 ): for i in range( -R, R + 1 ):
			if Vector2( maxf( absf( i ) - 1., 0. ), maxf( absf( j ) - 1., 0. ) ).length() * d[ 0 ] > d[ 3 ] + 4. or Vector2( absf( i ) + 1., absf( j ) + 1. ).length() * d[ 0 ] < r0 - 8.: continue
			var n := MeshInstance3D.new(); n.mesh = mesh; n.material_override = m; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child( n ); T.append( [ n, i, j ] )
		rings.append( { s = d[ 0 ], tiles = T, at = Vector2( 1e9, 0 ) } ); r0 = d[ 3 ]
func tile( s: float, n: int, seg: int ) -> ArrayMesh:
	var V := PackedVector3Array(); var U := PackedVector2Array(); var U2 := PackedVector2Array(); var I := PackedInt32Array(); var g := RandomNumberGenerator.new(); g.seed = 7; var k := int( ceil( sqrt( n ) ) ); var c := s / k
	for a in k * k:
		var root := Vector2( ( a % k + g.randf() ) * c, ( a / k + g.randf() ) * c ); var o := V.size()
		for y in seg + 1:
			var t := y / float( seg )
			if y == seg: V.append( Vector3( root.x, .4, root.y ) ); U.append( Vector2( 0, 1 ) ); U2.append( root )
			else: for x: float in [ -1., 1. ]: V.append( Vector3( root.x, t * .4, root.y ) ); U.append( Vector2( x, t ) ); U2.append( root )
		for y in seg:
			var b := o + y * 2
			if y == seg - 1: I.append_array( [ b, b + 1, b + 2 ] )
			else: I.append_array( [ b, b + 1, b + 2, b + 1, b + 3, b + 2 ] )
	var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = V; A[ Mesh.ARRAY_TEX_UV ] = U; A[ Mesh.ARRAY_TEX_UV2 ] = U2; A[ Mesh.ARRAY_INDEX ] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A ); return m
func follow( e: Vector3 ) -> void:
	for r: Dictionary in rings:
		var c := Vector2( floorf( e.x / r.s ), floorf( e.z / r.s ) ); if c == r.at: continue
		r.at = c
		for t: Array in r.tiles:
			var p := Vector3( ( c.x + t[ 1 ] ) * r.s, 0, ( c.y + t[ 2 ] ) * r.s ); var lo := 1e9; var hi := -1e9; var any := false
			for j in 3: for i in 3:
				var x: float = p.x + i * r.s * .5; var z: float = p.z + j * r.s * .5; var y := Land.height( x, z ); lo = minf( lo, y ); hi = maxf( hi, y ); var m := Land.masks( x, z ); any = any or ( y > .5 and m.b < .5 and m.g < .6 )
			var n: MeshInstance3D = t[ 0 ]; n.visible = any; n.position = p; n.custom_aabb = AABB( Vector3( -.5, lo - 1.5, -.5 ), Vector3( r.s + 1., hi - lo + 3.5, r.s + 1. ) )
