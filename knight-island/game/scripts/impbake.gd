extends Node
# Development tool: photographs each tree from eight sides (colour, then normals) into one sheet.
const W := 256; const H := 512; const L := [ "fir_a", "fir_b", "fir_c", "broad", "broad2", "small", "small2", "sap_a", "sap_b", "sap_c" ]
const SH := "shader_type spatial;\nrender_mode unshaded, cull_disabled, depth_prepass_alpha;\nuniform sampler2D tc : source_color, filter_linear_mipmap; uniform sampler2D tn; uniform bool nrm; uniform bool leaf;\nvoid fragment(){ vec4 c = texture( tc, UV ), n = texture( tn, UV ); if ( leaf ) { ALPHA = c.a; ALPHA_SCISSOR_THRESHOLD = .4; } vec3 m = vec3( n.xy * 2. - 1., 0. ); m.z = sqrt( max( 1. - dot( m.xy, m.xy ), .05 ) ); vec3 N = normalize( TANGENT * m.x + BINORMAL * m.y + NORMAL * m.z ); if ( leaf && N.z < 0. ) N.z = -N.z; ALBEDO = nrm ? pow( N * .5 + .5, vec3( 2.2 ) ) : c.rgb * mix( .55, 1., COLOR.a ); }"
func run() -> void:
	var vp := SubViewport.new(); vp.size = Vector2i( W * 2, H * 2 ); vp.transparent_bg = true; vp.own_world_3d = true; vp.msaa_3d = Viewport.MSAA_4X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child( vp ); var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; vp.add_child( cam )
	var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_CLEAR_COLOR; e.environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR; vp.add_child( e ); var sh := Shader.new(); sh.code = SH; var J := {}; var A := Image.create( W * 8, H * L.size(), false, Image.FORMAT_RGBA8 ); var B := A.duplicate()
	for r in L.size():
		var g := Scatter.glb( "res://models/%s.glb" % L[ r ] ); var mesh: ArrayMesh = g[ L[ r ] + "_L0" ].duplicate(); var bb := mesh.get_aabb(); var rad := 0.
		for x: float in [ bb.position.x, bb.end.x ]: rad = maxf( rad, absf( x ) )
		for z: float in [ bb.position.z, bb.end.z ]: rad = maxf( rad, absf( z ) )
		var h := bb.end.y * 1.03; var w := rad * 2.04; J[ L[ r ] ] = { row = r, w = w, h = h }; var M := []
		for s in mesh.get_surface_count(): var n := Mats.base( mesh.surface_get_material( s ).resource_name ).to_lower().replace( ".", "_" ); var m := ShaderMaterial.new(); m.shader = sh; m.set_shader_parameter( "tc", Mats.tex( n + "_c" ) ); m.set_shader_parameter( "tn", Mats.tex( n + "_n" ) ); m.set_shader_parameter( "leaf", Mats.LEAF.has( n ) ); mesh.surface_set_material( s, m ); M.append( m )
		var i := MeshInstance3D.new(); i.mesh = mesh; i.scale = Vector3( h * .5 / w, 1, h * .5 / w ) if false else Vector3.ONE; vp.add_child( i ); cam.keep_aspect = Camera3D.KEEP_HEIGHT; cam.size = h; cam.near = .1; cam.far = 80.
		vp.size = Vector2i( int( H * 2 * w / h ), H * 2 )
		for a in 8:
			var t := TAU * a / 8.; cam.position = Vector3( sin( t ) * 40., h * .48, cos( t ) * 40. ); cam.look_at( Vector3( 0, h * .48, 0 ) )
			for k in 2:
				for m: ShaderMaterial in M: m.set_shader_parameter( "nrm", k == 1 )
				for f in 3: await RenderingServer.frame_post_draw
				var im := vp.get_texture().get_image(); im.convert( Image.FORMAT_RGBA8 ); im.resize( W, H, Image.INTERPOLATE_LANCZOS ); [ A, B ][ k ].blit_rect( im, Rect2i( 0, 0, W, H ), Vector2i( a * W, r * H ) )
		i.queue_free(); print( "photographed ", L[ r ] )
	A.save_png( "res://tex/imp_c.png" ); B.save_png( "res://tex/imp_n.png" ); FileAccess.open( "res://tex/imp.json", FileAccess.WRITE ).store_string( JSON.stringify( J ) ); get_tree().quit()
