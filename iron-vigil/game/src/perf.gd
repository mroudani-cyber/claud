extends SceneTree
# perf.gd : what a mission asks of the graphics card.  -- place name:x,y,z,yaw,pitch ...   memory once, then per view: draw calls, triangles, objects; OFF=1 also what each part of the world adds
const World := preload( "res://src/world.gd" )
var w: Node3D; var L := []; var i := 0; var wait := 0; var cam: Camera3D; var a: PackedStringArray; var off := 0; var base := []
var I := RenderingServer
func mem( s: String ): print( "%-26s video %5.0f MB  textures %5.0f  buffers %5.0f" % [ s, I.get_rendering_info( I.RENDERING_INFO_VIDEO_MEM_USED ) / 1048576., I.get_rendering_info( I.RENDERING_INFO_TEXTURE_MEM_USED ) / 1048576., I.get_rendering_info( I.RENDERING_INFO_BUFFER_MEM_USED ) / 1048576. ] )
func _initialize():
	a = OS.get_cmdline_user_args(); get_root().size = Vector2i( 640, 360 ); for k in range( 1, a.size() ): var q := a[ k ].split( ":" ); L.append( [ q[ 0 ], PackedFloat32Array( Array( q[ 1 ].split_floats( "," ) ) ) ] )
	mem( "empty" ); w = World.new(); get_root().add_child( w ); w.setup( a[ 0 ], Vector3( 9.1, -3.06, 1.35 ) if a[ 0 ] == "salt14" else Vector3( 8., .05, 0. ), 0. ); w.still(); w.seent = 1e9; cam = Camera3D.new(); cam.fov = 58; cam.near = .03; cam.far = 3000; get_root().add_child( cam ); mem( "world built" )
	for k in int( OS.get_environment( "FOES" ) ): w.foe( Vector3( 2.2 + .5 * k, 0., 5.5 ) if a[ 0 ] == "salt14" else Vector3( 14. + 5 * k, 0., 1. ), 90. )
	if OS.has_environment( "LAMPS" ): w.casters = int( OS.get_environment( "LAMPS" ) )
	var P: Array = w.pl.caught; print( "probes %d   lights %d (shadows %d)   meshes %d   bodies %d" % [ P.size(), w.find_children( "*", "Light3D", true, false ).size(), w.find_children( "*", "Light3D", true, false ).filter( func( q ): return q.shadow_enabled ).size(), w.find_children( "*", "GeometryInstance3D", true, false ).size(), w.find_children( "*", "PhysicsBody3D", true, false ).size() ] )
func who( mask: int ):  # which casters the lamps see, by layer
	var by := {}
	for m in w.find_children( "*", "GeometryInstance3D", true, false ):
		if m.cast_shadow == 0 or not m.is_visible_in_tree() or not m.layers & mask: continue
		var n := 0
		if m is MeshInstance3D and m.mesh:
			for k in m.mesh.get_surface_count(): n += m.mesh.surface_get_array_index_len( k ) / 3
		elif m is MultiMeshInstance3D and m.multimesh and m.multimesh.mesh:
			for k in m.multimesh.mesh.get_surface_count(): n += m.multimesh.mesh.surface_get_array_index_len( k ) / 3 * maxi( 0, m.multimesh.visible_instance_count if m.multimesh.visible_instance_count >= 0 else m.multimesh.instance_count )
		var p: Node = m
		while p.get_parent() != w and p.get_parent() != get_root() and p.get_parent() != w.city: p = p.get_parent()
		var k := "%s/%s layers %x" % [ p.get_parent().get_script().resource_path.get_file() if p.get_parent().get_script() else "", p.get_script().resource_path.get_file() if p.get_script() else p.name, m.layers ]; by[ k ] = by.get( k, 0 ) + n
	var L_ := by.keys(); L_.sort_custom( func( a_, b_ ): return by[ a_ ] > by[ b_ ] )
	for k in L_.slice( 0, 14 ): print( "   %8dk  %s" % [ by[ k ] / 1000, k ] )
func now() -> Array:
	var v := get_root().get_viewport_rid(); var T := I.VIEWPORT_RENDER_INFO_TYPE_VISIBLE; var S := I.VIEWPORT_RENDER_INFO_TYPE_SHADOW
	return [ I.viewport_get_render_info( v, T, I.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME ), I.viewport_get_render_info( v, T, I.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME ) / 1000, I.viewport_get_render_info( v, S, I.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME ), I.viewport_get_render_info( v, S, I.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME ) / 1000, I.get_rendering_info( I.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME ), I.get_rendering_info( I.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME ) / 1000 ]
func _physics_process( _d ) -> bool: return false
func _process( _d ) -> bool:
	if i >= L.size(): mem( "at the end" ); quit(); return true
	if wait == 0:
		var v: PackedFloat32Array = L[ i ][ 1 ]; var p := Vector3( v[ 0 ], v[ 1 ], v[ 2 ] ); w.me.position = p - Vector3( 0, 1.7, 0 ); for n in [ w.doors, w.me, w ]: n._physics_process( .01 )
		cam.transform = Transform3D( Basis.from_euler( Vector3( -deg_to_rad( v[ 4 ] ), deg_to_rad( v[ 3 ] + 180. ), 0 ) ), p ); cam.make_current(); w._process( .02 ); cam.make_current(); if w.place_ in w.HOUSE: w.portals()
	wait += 1
	if OS.has_environment( "EACH" ) and wait > 1:
		var f := now(); print( "   frame %d  shadows %5d draws %6dk" % [ wait, f[ 2 ], f[ 3 ] ] )
	if wait > ( int( OS.get_environment( "EACH" ) ) if OS.has_environment( "EACH" ) else 5 if i == 0 else 4 ):
		var n := now(); print( "%-12s eye %5d draws %6dk tris | shadows %5d draws %6dk tris | all views %5d draws %6dk tris" % ( [ L[ i ][ 0 ] ] + n ) )
		if i < 2: who( 0xFFFFF & ~1 )
		i += 1; wait = 0
	return false
