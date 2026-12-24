extends SceneTree
# squeezes the sheets for the graphics card: godot --headless -s src/tex.gd -- name name ...
func _init():
	for n in OS.get_cmdline_user_args():
		for k in [ "_a", "_b" ]:
			var f := "res://tex/%s%s.png" % [ n, k ]; if not FileAccess.file_exists( f ): continue
			var o := "res://tex/c/%s%s.res" % [ n, k ]; DirAccess.make_dir_recursive_absolute( "res://tex/c" )
			if FileAccess.file_exists( o ) and FileAccess.get_modified_time( o ) > FileAccess.get_modified_time( f ): continue
			var t := Time.get_ticks_msec(); var im := Image.load_from_file( f ); im.generate_mipmaps(); im.compress( Image.COMPRESS_BPTC, Image.COMPRESS_SOURCE_SRGB if k == "_a" else Image.COMPRESS_SOURCE_GENERIC ); ResourceSaver.save( im, o ); print( "%s%s %d x %d in %.1f s, format %d" % [ n, k, im.get_width(), im.get_height(), ( Time.get_ticks_msec() - t ) / 1000.0, im.get_format() ] )
	quit()
