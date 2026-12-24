extends SceneTree
# lighter versions of every surface of a place, for the distance: $GD --headless --path . -s src/lod.gd -- varen
func _initialize():
	var n: String = OS.get_cmdline_user_args()[ 0 ]; var t := Time.get_ticks_msec(); var js: Dictionary = JSON.parse_string( FileAccess.get_file_as_string( "res://world/%s.json" % n ) ); var b := FileAccess.open( "res://world/%s.bin" % n, FileAccess.READ ); var out := FileAccess.open( "res://world/%s.lod" % n, FileAccess.WRITE ); var li := []; var sum := [ 0, 0, 0 ]
	var get_ := func( r ): b.seek( int( r[ 0 ] ) ); return b.get_buffer( int( r[ 1 ] ) )
	for s in js.surf:
		var F: PackedInt32Array = get_.call( s.F ).to_int32_array(); var l := []; sum[ 0 ] += F.size() / 3
		if F.size() > 360 and s.dyn < 0:
			var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = get_.call( s.P ).to_vector3_array(); A[ Mesh.ARRAY_NORMAL ] = get_.call( s.N ).to_vector3_array(); A[ Mesh.ARRAY_TEX_UV ] = get_.call( s.U ).to_vector2_array(); A[ Mesh.ARRAY_INDEX ] = F
			var im := ImporterMesh.new(); im.add_surface( Mesh.PRIMITIVE_TRIANGLES, A ); im.generate_lods( 60., 25., [] ); var c := im.get_surface_lod_count( 0 )
			for i in c:
				var q := im.get_surface_lod_indices( 0, i ); var by := q.to_byte_array(); l.append( [ im.get_surface_lod_size( 0, i ), out.get_position(), by.size() ] ); out.store_buffer( by )
				if i == c / 2: sum[ 1 ] += q.size() / 3
				if i == c - 1: sum[ 2 ] += q.size() / 3
		li.append( l )
	out.close(); var o := FileAccess.open( "res://world/%s.lod.json" % n, FileAccess.WRITE ); o.store_string( JSON.stringify( li ) ); print( "%s: %d triangles, half way %d, farthest %d, %d ms" % [ n, sum[ 0 ], sum[ 1 ], sum[ 2 ], Time.get_ticks_msec() - t ] ); quit()
