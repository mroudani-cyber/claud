extends SceneTree
# frames of the film: $GD --path . -s src/filmshot.gd -- out w h scale t t t ...    or   -- out w h scale from:to:fps
const Film := preload( "res://src/film.gd" )
var f: Node3D; var ts := []; var i := 0; var k := 0; var out := ""; var many := false; var warm := 5
func _initialize():
	var a := OS.get_cmdline_user_args(); out = a[ 0 ]; get_root().size = Vector2i( int( a[ 1 ] ), int( a[ 2 ] ) ); get_root().scaling_3d_scale = float( a[ 3 ] ); RenderingServer.directional_soft_shadow_filter_set_quality( RenderingServer.SHADOW_QUALITY_SOFT_LOW ); RenderingServer.screen_space_roughness_limiter_set_active( true, 1., .2 )
	if ":" in a[ 4 ]:
		many = true; var r := ( a[ 4 ] as String ).split_floats( ":" ); var n := int( round( ( r[ 1 ] - r[ 0 ] ) * r[ 2 ] ) ); var o := int( round( r[ 0 ] * r[ 2 ] ) )
		for j in n:
			if not FileAccess.file_exists( out + "_%05d.png" % ( o + j ) ): ts.append( [ ( o + j ) / r[ 2 ], o + j ] )
	else:
		for j in a.slice( 4 ): ts.append( [ float( j ), ts.size() ] )
	f = Film.new(); get_root().add_child( f ); f.build( int( a[ 1 ] ), int( a[ 2 ] ) ); print( "built at %d ms, %d frames" % [ Time.get_ticks_msec(), ts.size() ] ); if ts.is_empty(): quit(); return
	f.at( ts[ 0 ][ 0 ] )
func _process( _d ):
	if i >= ts.size(): return true
	k += 1; var need: int = 2 if many and i > 0 else warm
	if k >= need:
		get_root().get_texture().get_image().save_png( out + ( "_%05d.png" if many else "_%d.png" ) % ts[ i ][ 1 ] ); print( "frame %d t %.2f at %.1f s, %d triangles" % [ i, ts[ i ][ 0 ], Time.get_ticks_msec() / 1000., RenderingServer.get_rendering_info( RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME ) ] ); i += 1; k = 0
		if i >= ts.size(): quit(); return true
		f.at( ts[ i ][ 0 ] )
	return false
