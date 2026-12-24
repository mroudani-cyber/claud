extends SceneTree
# walktest.gd : walks through a place without pictures and says what happened.  -- place x z yaw ; DO as for playshot
const World := preload( "res://src/world.gd" ); var w: Node3D; var T := 0.; var orders := []; var end := 8.; var says := 0.
func _initialize():
	var a := OS.get_cmdline_user_args(); w = World.new(); get_root().add_child( w ); w.setup( a[ 0 ], Vector3( float( a[ 1 ] ), .02, float( a[ 2 ] ) ), float( a[ 3 ] ) ); w.still(); end = float( a[ 4 ] )
	for o in OS.get_environment( "DO" ).split( ",", false ): var q := o.split( ":" ); orders.append( [ float( q[ 0 ] ), q[ 1 ], float( q[ 2 ] ) if q.size() > 2 else 1. ] )
func _physics_process( dt: float ) -> bool:
	while not orders.is_empty() and T >= orders[ 0 ][ 0 ]:
		var o: Array = orders.pop_front(); var m = w.me; var x: float = o[ 2 ]
		match o[ 1 ]:
			"go": m.want.move.y = x
			"side": m.want.move.x = x
			"yaw": m.ty = x
			"pitch": m.tp = x
			"aim": m.want.aim = x > 0.
			"fire": m.want.fire = x > 0.
			"sprint": m.want.sprint = x > 0.
			"crouch": m.want.crouch = x > 0.
			_: m.act.append( o[ 1 ] )
	var u := Time.get_ticks_usec(); w.doors._physics_process( dt ); var u1 := Time.get_ticks_usec(); w.me._physics_process( dt ); var u2 := Time.get_ticks_usec(); w._physics_process( dt ); var u3 := Time.get_ticks_usec(); T += dt
	if T >= says: says += .5; print( "%.1f  at %s  v %.2f  room %s  floor %s %s  low %.2f  near %s  doors %s  rounds %d holes %d chips %d cases %d | us %d %d %d" % [ T, w.me.position.snapped( Vector3.ONE * .01 ), w.me.v.length(), w.pl.where( w.me.position ), w.me.is_on_floor(), w.me.floor_, w.me.low, w.me.near_.get( "say", "-" ), w.doors.all.map( func( q ): return int( q.a ) ), w.me.me.gun.rounds, w.fx.nh, w.fx.chips.size(), w.fx.cases.size(), u1 - u, u2 - u1, u3 - u2 ] )
	if T > end: quit()
	return false
