extends SceneTree
# loads every script and shader of the game; says which ones do not load
func _initialize() -> void:
	var bad := 0; var n := 0
	for d: String in [ "res://scripts", "res://shaders", "res://ui", "res://city" ]:
		if not DirAccess.dir_exists_absolute( d ): continue
		for f in DirAccess.get_files_at( d ):
			if f.get_extension() not in [ "gd", "gdshader" ]: continue
			n += 1; var r: Variant = load( d.path_join( f ) )
			if r == null or ( r is GDScript and not ( r as GDScript ).can_instantiate() and not ( r as GDScript ).is_abstract() ): bad += 1; print( "BAD ", d.path_join( f ) )
	print( "LOADED ", n, " bad ", bad ); quit( 1 if bad else 0 )
