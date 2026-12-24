extends SceneTree
# loosetest.gd : where every loose piece and cloth of the player lies while he stands in the house, measured from where it would hang
const World := preload( "res://src/world.gd" ); var w; var n := 0
func _process( _d ) -> bool:
	n += 1
	if n == 2: w = World.new(); get_root().add_child( w ); var p := OS.get_environment( "AT" ).split_floats( "," ); w.setup( OS.get_environment( "PLACE" ), Vector3( p[ 0 ], p[ 1 ], p[ 2 ] ), p[ 3 ] )
	if n < 5: return false
	if n == 6: for i in w.me.me.body.boxes.size() / 15: print( w.me.me.body.boxes.slice( i * 15, i * 15 + 15 ) )
	if n in [ 8, 60, 240 ]:
		var B = w.me.me.body; var s := ""; for b in B.fix: var f: Transform3D = B.fix[ b ]; var at: Vector3 = B.tf( B.data, B.row * B.W * 4 + b * 12 ).origin; s += "%s %.3f  " % [ B.bones.find_key( b ), f.origin.length() ]
		print( "node ", B.node.global_position, " pelvis ", B.at( 0, B.J[ 0 ] ), " knees ", B.at( 11, B.J[ 11 ] ), B.at( 19, B.J[ 19 ] ), " feet ", B.at( 12, B.J[ 12 ] ), B.at( 20, B.J[ 20 ] ) )
		print( n, " boxes ", B.boxes.size() / 15, "  ", s, " task ", B.task )
	if n > 240: quit()
	return false
