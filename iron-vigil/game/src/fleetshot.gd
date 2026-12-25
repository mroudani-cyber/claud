extends SceneTree
# fleetshot.gd : the vehicles in the street, looked at from chosen places.  -- out w h model,x,z,yaw[;...] name:x,y,z,tx,ty,tz[,fov] ...
const World := preload( "res://src/world.gd" ); const Fleet := preload( "res://src/fleet.gd" ); var w; var n := 0; var c: Camera3D; var a; var i := 0; var hold := 0
func _initialize():
	a = OS.get_cmdline_user_args(); get_root().size = Vector2i( int( a[ 1 ] ), int( a[ 2 ] ) ); w = World.new(); get_root().add_child( w ); w.setup( "varen", Vector3( -40, .05, 20 ), 180. ); w.still(); w.me.visible = false
	for q in w.pl.caught: if q.get_meta( "room" ) != "street": q.queue_free()
	w.pl.caught = w.pl.caught.filter( func( q ): return q.get_meta( "room" ) == "street" )
	for t in a[ 3 ].split( ";" ):
		var q: PackedStringArray = t.split( "," ); var o := Fleet.build( q[ 0 ], w.pl ); w.add_child( o ); o.position = Vector3( float( q[ 1 ] ), -.03, float( q[ 2 ] ) ); o.rotation_degrees.y = float( q[ 3 ] )
		if q[ 0 ] == "hauler" and q.size() > 4: var P: Dictionary = o.get_meta( "parts" ); P.doorL.rotation.y = -deg_to_rad( 250 ); P.doorR.rotation.y = deg_to_rad( 250 ); P.ramp.rotation.x = -.42
	c = Camera3D.new(); w.add_child( c ); c.near = .05; c.current = true
func _process( _d ) -> bool:
	if i + 4 >= a.size(): quit(); return true
	var q: PackedStringArray = a[ i + 4 ].split( ":" ); var f := q[ 1 ].split_floats( "," ); c.look_at_from_position( Vector3( f[ 0 ], f[ 1 ], f[ 2 ] ), Vector3( f[ 3 ], f[ 4 ], f[ 5 ] ) ); c.fov = f[ 6 ] if f.size() > 6 else 50.; w.env.tonemap_exposure = w.pl.meter( c.global_transform ) * 1.1; hold += 1
	if hold > ( 16 if i == 0 else 3 ): get_root().get_texture().get_image().save_png( "%s_%s.png" % [ a[ 0 ], q[ 0 ] ] ); print( q[ 0 ], " ", Time.get_ticks_msec() / 1000. ); i += 1; hold = 0
	return false
