extends SceneTree
# panetest.gd : 40 first shots at every window: none may lose more than a tenth of its glass
const World := preload( "res://src/world.gd" ); var w: Node3D; var n := 0
func _physics_process( _d ) -> bool:
	n += 1
	if n == 1: w = World.new(); get_root().add_child( w ); w.setup( "vik1", Vector3( 3.72, .02, 2.7 ), 0. ); w.still()
	if n == 3: run()
	return false
func run():
	var bad := 0; var most := 0.; var c := 0
	for i in w.panes.all.size():
		var p: Dictionary = w.panes.all[ i ]; var keep: Array = p.polys.duplicate( true )
		for k in 40: seed( k * 77 + i ); p.polys = keep.duplicate( true ); p.gone = 0.; p.hits = 0; p.lines = []; p.dead = false; w.panes.hit( i, p.n.global_position + p.n.global_basis * Vector3( randf_range( -.42, .42 ) * p.w, randf_range( -.42, .42 ) * p.h, 0 ), p.n.global_basis.z, 800. ); var g: float = p.gone / ( p.w * p.h ); most = maxf( most, g ); c += 1; bad += 1 if g > .1 else 0
	print( "%d first shots, most glass lost %.1f%%; %d faults" % [ c, most * 100., bad ] ); quit()
