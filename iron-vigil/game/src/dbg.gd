extends SceneTree
const World := preload( "res://src/world.gd" ); var w: Node3D; var n := 0; var q: Dictionary
func _physics_process( _d ) -> bool:
	n += 1
	if n == 1: w = World.new(); get_root().add_child( w ); w.setup( "vik1", Vector3( 6.6, .02, 7.55 ), -90. ); w.still()
	if n < 5: return false
	if n == 5:
		for x in w.loose.all:
			if not x.is_empty() and x.t.name == "table" and x.t.room == "kitchen": q = x
		w.me.want.move.y = 1.; w.me.want.sprint = OS.get_environment( "RUN" ) == "1"
	w.doors._physics_process( 1. / 120. ); w.me._physics_process( 1. / 120. ); w._physics_process( 1. / 120. )
	if n % 20 == 0: print( n, " me ", w.me.position.snapped( Vector3.ONE * .01 ), " v ", w.me.v.snapped( Vector3.ONE * .01 ), " table ", ( q.body.global_position - q.mid ).snapped( Vector3.ONE * .001 ), " v ", q.body.linear_velocity.snapped( Vector3.ONE * .01 ), " awake ", q.awake, " mass ", q.body.mass, " contacts ", q.body.get_colliding_bodies().map( func( o ): return str( w.loose.all[ o.get_meta( "thing" ) ].t.name ) if o.has_meta( "thing" ) else str( o.get_meta( "kind", "?" ) ) ), " leant ", w.me.leant, " hits ", range( w.me.get_slide_collision_count() ).map( func( z ): return str( w.loose.all[ w.me.get_slide_collision( z ).get_collider().get_meta( "thing" ) ].t.name if w.me.get_slide_collision( z ).get_collider().has_meta( "thing" ) else "wall" ) + str( w.me.get_slide_collision( z ).get_normal().snapped( Vector3.ONE * .1 ) ) ) )
	return n > 200
