extends SceneTree
# tourshot.gd : one start, many pictures: from two corners of every room.  -- out w h name:x,y,z,yaw,pitch ...
const World := preload( "res://src/world.gd" )
var w: Node3D; var L: Array = []; var out := ""; var i := 0; var wait := 0; var cam: Camera3D
func _initialize():
	var a := OS.get_cmdline_user_args(); out = a[ 0 ]; get_root().size = Vector2i( int( a[ 1 ] ), int( a[ 2 ] ) ); for k in range( 3, a.size() ): var q := a[ k ].split( ":" ); L.append( [ q[ 0 ], PackedFloat32Array( Array( q[ 1 ].split_floats( "," ) ) ) ] )
	seed( 7 ); w = World.new(); get_root().add_child( w ); w.setup( "salt14", Vector3( 9.1, -3.06, 1.35 ), 0. ); w.still(); w.seent = 1e9; cam = Camera3D.new(); cam.fov = 74; cam.near = .03; cam.far = 3000; get_root().add_child( cam ); for q in w.pl.caught: q.visible = false
	if OS.has_environment( "SPOTS" ): for q in w.pl.caught: print( "%s from %s, middle %s" % [ q.get_meta( "room" ), q.position + q.origin_offset, q.position ] )
func _physics_process( _d ) -> bool: return false
func _process( _d ) -> bool:
	if i >= L.size(): quit(); return true
	var v: PackedFloat32Array = L[ i ][ 1 ]; var p := Vector3( v[ 0 ], v[ 1 ], v[ 2 ] )
	if wait == 0:
		if i == 0: for n in [ w.doors, w.me, w ]: n._physics_process( .01 )
		var B = w.me.me.body; B.mi.visible = false; for q in B.cm: q.visible = false
		for g in w.me.me.guns.values(): g.node.visible = false
		w.me.position = p - Vector3( 0, 1.7, 0 ); var here: String = w.pl.where( p - Vector3( 0, .6, 0 ) ); for q in w.pl.caught: q.visible = q.get_meta( "room" ) == here; q.update_mode = ReflectionProbe.UPDATE_ALWAYS if OS.has_environment( "ALWAYS" ) else q.update_mode
		cam.transform = Transform3D( Basis.from_euler( Vector3( -deg_to_rad( v[ 4 ] ), deg_to_rad( v[ 3 ] + 180. ), 0 ) ), p ); cam.make_current(); w._process( 3. ); cam.make_current(); w.exp_ = w.pl.meter( cam.global_transform ) * 1.1; w.env.tonemap_exposure = w.exp_
	if wait == 0:   # room+noprobe, room+noao, room+nolamp: the same place without one thing
		var how: String = L[ i ][ 0 ].get_slice( "+", 1 ); w.env.ssao_enabled = how != "noao"
		cam.cull_mask = 0xFFFFF if not how.begins_with( "cull" ) else 0xFFFFF & ~1024
		if how.begins_with( "cull" ): for q in w.pl.caught: q.visible = false
		if how.begins_with( "ball" ):   # three balls, polished to dull, hung where the room is taken from: they show what was taken
			for q in w.pl.caught:
				if q.visible: for b in 3: var o := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = .12; sm.height = .24; o.mesh = sm; var mt := StandardMaterial3D.new(); mt.metallic = 1.; mt.roughness = [ .0, .3, .6 ][ b ]; o.material_override = mt; o.layers = 1024; get_root().add_child( o ); o.global_position = q.position + q.origin_offset + cam.global_basis.x * ( b - 1 ) * .27
		if how == "noprobe": for q in w.pl.caught: q.visible = false
		for q in w.find_children( "*", "Light3D", true, false ): if how == "nolamp": q.set_meta( "was", q.visible ); q.visible = false
	wait += 1
	if wait > ( maxi( 12, int( OS.get_environment( "WARM" ) ) ) if i == 0 or L[ i ][ 0 ].get_slice( "+", 0 ) != L[ i - 1 ][ 0 ].get_slice( "+", 0 ) else 3 ): get_root().get_texture().get_image().save_png( "%s_%s.png" % [ out, L[ i ][ 0 ] ] ); print( "%s at %.0f s, %.2f" % [ L[ i ][ 0 ], Time.get_ticks_msec() / 1000., w.exp_ ] ); i += 1; wait = 0
	return false
