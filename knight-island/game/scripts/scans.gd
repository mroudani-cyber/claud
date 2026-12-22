class_name Scans extends RefCounted
# Whole 4096 x 4096 scans. They travel as small pictures; the first start packs them for the graphics card, on every core, and keeps the result on disk.
const DIR := "res://city/scan/"; const VER := 4
static var got := {}  # edge length -> [ colour + height, slopes + roughness + shade ]
static func edge( tier: int ) -> int: return mini( int( info().get( "n", 1024 ) ), [ 1024, 2048, 2048, 4096 ][ tier ] )
static func info() -> Dictionary: var f := FileAccess.get_file_as_string( DIR + "scan.json" ); return JSON.parse_string( f ) if f != "" else {}
static func grey( i: int, k: String ) -> PackedByteArray: var im := Image.new(); im.load_webp_from_buffer( FileAccess.get_file_as_bytes( "%s%02d_%s.scan" % [ DIR, i, k ] ) ); im.convert( Image.FORMAT_L8 ); return im.get_data()
static func one( j: int, n: int, m: int, out: Array ) -> void:  # one layer's colours (even) or slopes (odd)
	var f := path( j, m ); if FileAccess.file_exists( f ): var d := FileAccess.get_file_as_bytes( f ); if d.size() > 64: out[ j ] = d; return
	var i := j / 2; var sk := int( round( log( float( n ) / m ) / log( 2. ) ) ); var mm := grey( i, "m" ); var d: PackedByteArray
	if j % 2 == 0: var im := Image.new(); im.load_webp_from_buffer( FileAccess.get_file_as_bytes( "%s%02d_c.scan" % [ DIR, i ] ) ); im.convert( Image.FORMAT_RGB8 ); d = Land.core.scan_pack( im.get_data(), PackedByteArray(), mm, n, sk )
	else: d = Land.core.scan_pack( grey( i, "x" ), grey( i, "y" ), mm, n, sk )
	var w := FileAccess.open( f + ".part", FileAccess.WRITE ); if w: w.store_buffer( d ); w.close(); DirAccess.rename_absolute( f + ".part", f )
	out[ j ] = d
static func cracks( tier: int ) -> Texture2D:  # the map of broken ground: 4096 points over 41 m
	var m := maxi( edge( tier ), 2048 ); var f := path( 99, m ); var d := FileAccess.get_file_as_bytes( f ) if FileAccess.file_exists( f ) else PackedByteArray()
	if d.size() < 64:
		var g := []; for k: String in [ "x", "y", "m" ]: var im := Image.new(); im.load_webp_from_buffer( FileAccess.get_file_as_bytes( DIR + "crack_%s.scan" % k ) ); im.convert( Image.FORMAT_L8 ); g.append( im )
		var n: int = g[ 0 ].get_width(); d = Land.core.scan_pack( g[ 0 ].get_data(), g[ 1 ].get_data(), g[ 2 ].get_data(), n, int( round( log( float( n ) / m ) / log( 2. ) ) ) ); var w := FileAccess.open( f, FileAccess.WRITE ); if w: w.store_buffer( d )
	var o := Image.create_from_data( m, m, true, Image.FORMAT_BPTC_RGBA, d ); if not RenderingServer.has_os_feature( "bptc" ): o.decompress()
	return ImageTexture.create_from_image( o )
static func path( j: int, m: int ) -> String: return "user://scans/%d_%d_%02d.bc7" % [ VER, m, j ]
static func arrays( tier: int, say := Callable() ) -> Array:
	var m := edge( tier ); if got.has( m ): return got[ m ]
	var inf := info(); var n := int( inf.n ); var L: int = inf.layers.size(); DirAccess.make_dir_recursive_absolute( "user://scans" ); var hard := OS.has_feature( "bptc" ) or RenderingServer.has_os_feature( "bptc" ); if not hard: m = 1024
	var out := []; out.resize( L * 2 ); var id := WorkerThreadPool.add_group_task( func( j: int ) -> void: one( j, n, m, out ), L * 2, maxi( 2, mini( OS.get_processor_count() - 1, 8 ) ), true, "scans" )
	while not WorkerThreadPool.is_group_task_completed( id ):
		if say.is_valid(): await say.call( float( WorkerThreadPool.get_group_processed_element_count( id ) ) / ( L * 2 ) )
		else: OS.delay_msec( 5 )
	WorkerThreadPool.wait_for_group_task_completion( id ); var R := []
	for k in 2:
		var ims: Array[ Image ] = []
		for i in L: var im := Image.create_from_data( m, m, true, Image.FORMAT_BPTC_RGBA, out[ i * 2 + k ] ); out[ i * 2 + k ] = null; ims.append( im ); if not hard: im.decompress()
		var t := Texture2DArray.new(); t.create_from_images( ims ); R.append( t )
	got = { m: R }; return R
