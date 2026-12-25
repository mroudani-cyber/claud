extends "res://src/mission2test.gd"
# mission2shot.gd : plays the second mission and takes pictures on the way.  -- out w h name:beat+seconds[:x,y,z,tx,ty,tz[,fov]] ...   no place given: from his eyes. LIST in the order they happen
var a; var jobs := []; var since := 0.; var lastb := -1; var cam: Camera3D; var busy := 0; var cur
func _initialize():
	super(); a = OS.get_cmdline_user_args(); get_root().size = Vector2i( int( a[ 1 ] ), int( a[ 2 ] ) ); RenderingServer.render_loop_enabled = false
	for i in range( 3, a.size() ): var q: PackedStringArray = a[ i ].split( ":" ); var t: PackedStringArray = q[ 1 ].split( "+" ); jobs.append( { n = q[ 0 ], b = int( t[ 0 ] ), s = float( t[ 1 ] ), c = q[ 2 ].split_floats( "," ) if q.size() > 2 else PackedFloat64Array(), look = q[ 3 ] if q.size() > 3 else "" } )
func _process( dt: float ) -> bool:
	if n == 3:   # the rooms have their pictures taken once, from above
		RenderingServer.render_loop_enabled = true; cam = Camera3D.new(); w.add_child( cam ); cam.near = .05; cam.current = true; cam.look_at_from_position( Vector3( 60, 150, 0 ), Vector3( 60, 0, 0 ), Vector3.FORWARD ); w.process_mode = Node.PROCESS_MODE_DISABLED; ms.process_mode = Node.PROCESS_MODE_DISABLED; busy += 1
		for q in w.pl.caught: if q.get_meta( "room" ) == "out" and OS.has_environment( "FEW" ): q.queue_free()
		if busy < 46: return false
		busy = 0; n = 4; RenderingServer.render_loop_enabled = false; w.process_mode = Node.PROCESS_MODE_INHERIT; ms.process_mode = Node.PROCESS_MODE_PAUSABLE; w.me.cam.current = true; print( "pictures taken" ); mem(); return false
	if busy > 0:
		busy += 1; if busy < 5: return false
		get_root().get_texture().get_image().save_png( "%s_%s.png" % [ a[ 0 ], cur.n ] ); mem(); print( "PIC %s at %.1f s  %s ride %s" % [ cur.n, T, w.me.position.snapped( Vector3.ONE * .1 ), w.me.ride != null ] ); busy = 0; RenderingServer.render_loop_enabled = false; w.process_mode = Node.PROCESS_MODE_INHERIT; ms.process_mode = Node.PROCESS_MODE_PAUSABLE; w.me.cam.current = true
		if jobs.is_empty(): quit(); return true
	if n > 4:
		if ms.beat != lastb: lastb = ms.beat; since = 0.
		since += dt
		if not jobs.is_empty() and ( ms.beat == jobs[ 0 ].b and since >= jobs[ 0 ].s or ms.beat > jobs[ 0 ].b ):
			cur = jobs.pop_front(); busy = 1; RenderingServer.render_loop_enabled = true
			if cur.c.size() >= 6:
				var o: Vector3 = { "": Vector3.ZERO, "bike": ms.bike.position, "truck": ms.lorry.position, "me": w.me.position, "raider": ms.raider.position if ms.raider else Vector3.ZERO, "tank": ms.tanks[ 0 ].d.position if not ms.tanks.is_empty() else Vector3.ZERO }[ cur.look ]
				cam.current = true; cam.look_at_from_position( o + Vector3( cur.c[ 0 ], cur.c[ 1 ], cur.c[ 2 ] ), o + Vector3( cur.c[ 3 ], cur.c[ 4 ], cur.c[ 5 ] ) ); cam.fov = cur.c[ 6 ] if cur.c.size() > 6 else 55.
			ms.crowd.draw(); w.env.tonemap_exposure = w.pl.meter( get_root().get_camera_3d().global_transform ) * 1.1; w.process_mode = Node.PROCESS_MODE_DISABLED; ms.process_mode = Node.PROCESS_MODE_DISABLED; return false
	return super( dt )
func mem(): print( "PIPES ", [ Performance.get_monitor( Performance.PIPELINE_COMPILATIONS_MESH ), Performance.get_monitor( Performance.PIPELINE_COMPILATIONS_SURFACE ), Performance.get_monitor( Performance.PIPELINE_COMPILATIONS_DRAW ), Performance.get_monitor( Performance.PIPELINE_COMPILATIONS_SPECIALIZATION ) ], " MEM tex %d buf %d all %d MB static %d" % [ Performance.get_monitor( Performance.RENDER_TEXTURE_MEM_USED ) / 1e6, Performance.get_monitor( Performance.RENDER_BUFFER_MEM_USED ) / 1e6, Performance.get_monitor( Performance.RENDER_VIDEO_MEM_USED ) / 1e6, OS.get_static_memory_usage() / 1e6 ] )
