extends RefCounted
# raw.gd : a file as it is, or squeezed ( .z : eight bytes that tell its length, then zstandard ) as the telephone has it
static func has( f: String ) -> bool: return FileAccess.file_exists( f ) or FileAccess.file_exists( f + ".z" )
static func bytes( f: String ) -> PackedByteArray:
	if not FileAccess.file_exists( f + ".z" ): return FileAccess.get_file_as_bytes( f )
	var o := FileAccess.open( f + ".z", FileAccess.READ ); var n := o.get_64(); return o.get_buffer( o.get_length() - 8 ).decompress( n, FileAccess.COMPRESSION_ZSTD )
