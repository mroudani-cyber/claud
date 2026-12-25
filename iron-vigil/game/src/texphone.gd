extends SceneTree
# the sheets for a telephone's graphics chip ( ASTC ), half as wide except where one looks closely: godot --headless -s src/texphone.gd -- <folder> name name ...
const NEAR := [ "print", "fine", "cordura", "leather" ]
func _init():
	var a := OS.get_cmdline_user_args(); DirAccess.make_dir_recursive_absolute( a[ 0 ] )
	for n in a.slice( 1 ):
		for k in [ "_a", "_b" ]:
			if not FileAccess.file_exists( "res://tex/c/%s%s.res" % [ n, k ] ): continue
			var o := "%s/%s%s.res" % [ a[ 0 ], n, k ]; if FileAccess.file_exists( o ): continue
			var im := Image.load_from_file( ProjectSettings.globalize_path( "res://tex/%s%s.png" % [ n, k ] ) ); if not n in NEAR: im.resize( im.get_width() / 2, im.get_height() / 2, Image.INTERPOLATE_TRILINEAR if false else Image.INTERPOLATE_LANCZOS )
			if im.get_format() != Image.FORMAT_RGBA8: im.convert( Image.FORMAT_RGBA8 )
			im.generate_mipmaps(); im.compress( Image.COMPRESS_ASTC, Image.COMPRESS_SOURCE_SRGB if k == "_a" else Image.COMPRESS_SOURCE_GENERIC, Image.ASTC_FORMAT_4x4 ); ResourceSaver.save( im, o, ResourceSaver.FLAG_COMPRESS ); print( n, k, " ", im.get_width(), " format ", im.get_format(), " ", FileAccess.get_file_as_bytes( o ).size() / 1024, " KB" )
	quit()
