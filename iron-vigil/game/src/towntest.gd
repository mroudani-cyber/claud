extends SceneTree
# towntest.gd : the open town as a place to walk in: does the ground carry, how long does the net take, does a way lead from the square to the far bank
const World := preload( "res://src/world.gd" ); var w: Node3D; var n := 0
func _process( _d: float ) -> bool:
	n += 1
	if n == 2: var t := Time.get_ticks_msec(); w = World.new(); get_root().add_child( w ); w.setup( "varen", Vector3( 61, .05, 6.4 ), 180. ); print( "built %.1f s" % ( ( Time.get_ticks_msec() - t ) / 1000. ) )
	if n == 8:
		var t := Time.get_ticks_msec(); w.foe( Vector3( 40, 0, 0 ), 90. ); print( "net %.1f s, %d points" % [ ( Time.get_ticks_msec() - t ) / 1000., w.nav.pts.size() ] ); t = Time.get_ticks_usec(); var q: PackedVector3Array = w.nav.way( Vector3( -40, 0, 10 ), Vector3( 234, 0, 0 ) ); print( "way %d corners in %.1f ms, ends %s" % [ q.size(), ( Time.get_ticks_usec() - t ) / 1000., q[ -1 ] if q.size() else "-" ] )
	if n == 200: print( "stands at ", w.me.position, " in ", w.pl.where( w.me.position ), " foe ", w.foes[ 0 ].position, " ", w.foes[ 0 ].state, " meter ", w.exp_, " mem %d MB" % ( OS.get_static_memory_usage() / 1048576 ) ); quit()
	return false
