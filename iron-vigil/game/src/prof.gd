extends SceneTree
# where the time of one picture goes: -- t w h
const Film := preload( "res://src/film.gd" )
var f: Node3D; var k := 0; var step := -1; var t0 := 0; var T := 0.; var base := 0.; var names := [ "all", "no ssr", "no air", "no glow", "no sky", "no shadow", "no people", "no rain", "no debris", "no place", "no look" ]
func _initialize(): var a := OS.get_cmdline_user_args(); T = float( a[ 0 ] ); get_root().size = Vector2i( int( a[ 1 ] ), int( a[ 2 ] ) ); f = Film.new(); get_root().add_child( f ); f.build( int( a[ 1 ] ), int( a[ 2 ] ) ); f.at( T )
func _process( _d ):
	k += 1
	if k < 6: t0 = Time.get_ticks_msec(); return false
	if ( k - 6 ) % 3 == 2:
		var ms := ( Time.get_ticks_msec() - t0 ) / 3.; if step < 0: base = ms
		print( "%-10s %6.0f ms  saves %5.0f   %d triangles, %d draws" % [ names[ step + 1 ], ms, base - ms, RenderingServer.get_rendering_info( RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME ), RenderingServer.get_rendering_info( RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME ) ] ); step += 1; t0 = Time.get_ticks_msec()
		if step + 1 >= names.size(): quit(); return true
		f.at( T ); var n: String = names[ step + 1 ]
		if n == "no ssr": f.env.ssr_enabled = false
		if n == "no air": f.get_node( "air" ).visible = false
		if n == "no glow": f.env.glow_enabled = false
		if n == "no sky": f.env.background_mode = Environment.BG_COLOR
		else: f.env.background_mode = Environment.BG_SKY
		if n == "no shadow": f.burst.shadow_enabled = false; f.torch.shadow_enabled = false
		else: f.burst.shadow_enabled = true; f.torch.shadow_enabled = true
		if n == "no people":
			for c in f.crowds.values():
				for x in c:
					for m in x.mi: m.visible = false
		if n == "no rain": f.rain.visible = false
		if n == "no debris": f.debris.visible = false
		if n == "no place": f.pl.visible = false
		if n == "no look": f.look.set_shader_parameter( "kind", 0 )
	return false
