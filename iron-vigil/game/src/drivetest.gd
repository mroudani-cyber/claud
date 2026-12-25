extends SceneTree
# drivetest.gd : truck, gun truck and tanks go their ways through the town: do they arrive, do they touch what stands there
const World := preload( "res://src/world.gd" ); const Drive := preload( "res://src/drive.gd" ); var w; var n := 0; var t := 0.; var l := []
func _process( dt: float ) -> bool:
	n += 1
	if n == 2:
		w = World.new(); get_root().add_child( w ); w.setup( "varen", Vector3( 100, .05, 6 ), 0. )
		var src := FileAccess.get_file_as_string( "res://src/mission2.gd" ); var y := 30.
		for q in [ [ "hauler", Vector3( -32, 0, 76 ), 180., [ Vector3( -32, 0, 56 ), Vector3( -31, 0, 30 ), Vector3( -28, 0, 15 ), Vector3( -16, 0, 3. ), Vector3( -2, 0, 0 ), Vector3( 30, 0, 0 ), Vector3( 66., 0, .2 ), Vector3( 110, 0, 0 ), Vector3( 180, 0, 0 ), Vector3( 212, 0, -4.4 ), Vector3( 231, 0, -4.6 ) ], 10.5 ], [ "guntruck", Vector3( -32, 0, 76 ), 180., [ Vector3( -32, 0, 56 ), Vector3( -31, 0, 30 ), Vector3( -29.5, 0, 21 ), Vector3( -25.5, 0, 14.5 ), Vector3( -19.5, 0, 11. ), Vector3( -16.5, 0, 10.5 ) ], 11. ], [ "tank", Vector3( -32, 0, 76 ), 180., [ Vector3( -32, 0, 56 ), Vector3( -31, 0, 26 ), Vector3( -26, 0, 9 ), Vector3( -11, 0, 1.5 ), Vector3( 3, 0, 0 ), Vector3( 60, 0, 0 ), Vector3( 122, 0, 0 ), Vector3( 150, 0, 0 ) ], 6.5 ], [ "tank", Vector3( -32, 0, 76 ), 180., [ Vector3( -32, 0, 56 ), Vector3( -31, 0, 28 ), Vector3( -28, 0, 14 ), Vector3( -19, 0, 4.2 ), Vector3( -4, 0, 2 ), Vector3( 60, 0, 0 ), Vector3( 104, 0, 0 ) ], 5.5 ] ]:
			var d := Drive.new(); w.add_child( d ); d.setup( w, q[ 0 ], q[ 1 ], q[ 2 ] ); d.go( PackedVector3Array( q[ 3 ] ), q[ 4 ] ); d.solid.collision_layer = 0; l.append( { d = d, n = q[ 0 ], end = q[ 3 ].back(), hit = {}, wide = 0., t = 0., lat = 0. } ); y += 9.
	if n < 4: return false
	t += dt; var going := 0
	for q in l:
		q.d.step( dt ); if q.d.path.is_empty(): continue
		going += 1; q.t = t; var z: Vector3 = { hauler = Vector3( 2.5, 1.6, 8.6 ), guntruck = Vector3( 2.1, 1.0, 5.4 ), tank = Vector3( 3.5, 1.0, 7. ) }[ q.n ]; var s := PhysicsShapeQueryParameters3D.new(); var b := BoxShape3D.new(); b.size = z; s.shape = b; s.transform = q.d.global_transform * Transform3D( Basis(), Vector3( 0, .5 + z.y * .5, 0 ) ); s.collision_mask = 1; q.lat = maxf( q.lat, absf( q.d.u * q.d.u * tan( deg_to_rad( q.d.steer ) ) / float( q.d.K.base ) ) if q.n != "tank" else 0. )
		for h in w.get_world_3d().direct_space_state.intersect_shape( s, 8 ): var o: Node3D = h.collider; var own = o.shape_find_owner( h.shape ); var p: Vector3 = ( o.global_transform * o.shape_owner_get_transform( own ) ).origin.snapped( Vector3.ONE * .1 ); if not q.hit.has( p ) and not ( p.z > 26.5 and p.z < 27.6 and p.x < -25. ): q.hit[ p ] = q.d.position.snapped( Vector3.ONE * .1 )
	if going == 0 or t > 110.:
		for q in l: var off: float = q.d.position.distance_to( q.end ); print( "%s %s: at %s, %.1f m from its end after %.0f s, sideways %.1f m/s2, touches %s" % [ "FAULT" if off > 3. or not q.hit.is_empty() else "ok   ", q.n, q.d.position.snapped( Vector3.ONE * .1 ), off, q.t, q.lat, q.hit ] )
		quit(); return true
	return false
