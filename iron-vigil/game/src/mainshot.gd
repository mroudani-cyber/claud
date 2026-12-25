extends SceneTree
# mainshot.gd : the game as the player gets it: loads, takes a picture of the title, presses Play, walks him to places and takes pictures.  -- out x,y,z,yaw,pitch ...
var m; var a: PackedStringArray; var i := 0; var k := 0; var said := false
func _initialize(): a = OS.get_cmdline_user_args(); get_root().size = Vector2i( 960, 540 ); m = load( "res://src/main.gd" ).new(); get_root().add_child( m )
func snap( n: String ): get_root().get_texture().get_image().save_png( "%s_%s.png" % [ a[ 0 ], n ] ); print( "%s at %.0f s, frame %d, %s" % [ n, Time.get_ticks_msec() / 1000., Engine.get_frames_drawn(), m.state ] )
func _process( _d ) -> bool:
	k += 1
	if m.state == "load": if k == 60: snap( "load" )
	if m.state == "load": return false
	if m.state == "title":
		if not said: said = true; k = 0; print( "loaded at %.0f s, frame %d" % [ Time.get_ticks_msec() / 1000., Engine.get_frames_drawn() ] )
		if k == 8: snap( "title" ); m.play(); k = 0
		return false
	if k == 6: snap( "start" )
	if k < 6: return false
	if i + 1 >= a.size(): quit(); return true
	var v := a[ i + 1 ].split_floats( "," ); var q = m.w.me
	if k == 7: q.position = Vector3( v[ 0 ], v[ 1 ], v[ 2 ] ); q.tp = v[ 4 ]; q.ty = v[ 3 ]
	if k == 14: snap( str( i ) ); i += 1; k = 6
	return false
