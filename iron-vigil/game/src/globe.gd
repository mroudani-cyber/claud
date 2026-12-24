extends Node3D
# the Earth, the Moon and the line between them. One unit is the Earth's radius ( 6371 km )
const PADS := [ [ 28.5, -80.6, 5 ], [ 34.6, -120.6, 2 ], [ 26., -97.2, 6 ], [ 5.2, -52.8, 3 ], [ 45.9, 63.3, 2 ], [ 40.9, 100.3, 3 ], [ 19.6, 111., 3 ], [ 13.7, 80.2, 3 ], [ 30.4, 131., 2 ], [ 69.3, 16., 4 ], [ -39.3, 177.9, 2 ], [ 62.9, 40.6, 2 ], [ -2.4, -44.4, 1 ] ]
const HOME := Vector2( 59.4, 5.3 ); const SITE := Vector2( 41., -19. ); const MOON_R := .2727
var earth: MeshInstance3D; var em: ShaderMaterial; var hm: ShaderMaterial; var moon: MeshInstance3D; var mm: ShaderMaterial; var arcs: ShaderMaterial; var arcn: MeshInstance3D; var ring: ShaderMaterial; var ringn: MeshInstance3D; var beam: ShaderMaterial; var beamn: MeshInstance3D; var stars: MeshInstance3D; var sun := Vector3( .27, -.66, -.70 ).normalized(); var mc := Vector3( 0, 0, 1 )
static func at_ll( la: float, lo: float ) -> Vector3: var a := deg_to_rad( la ); var o := deg_to_rad( lo ); return Vector3( cos( a ) * sin( o ), sin( a ), cos( a ) * cos( o ) )
func tex( p: String ) -> ImageTexture: var i := Image.load_from_file( p ); i.generate_mipmaps(); return ImageTexture.create_from_image( i )
func ball( r: float, m: Material ) -> MeshInstance3D: var o := MeshInstance3D.new(); var s := SphereMesh.new(); s.radius = r; s.height = r * 2.; s.radial_segments = 360; s.rings = 180; o.mesh = s; o.material_override = m; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child( o ); return o
func mat( f: String ) -> ShaderMaterial: var m := ShaderMaterial.new(); m.shader = load( f ); return m
func setup( noise: Texture3D, px: Vector2 ):
	em = mat( "res://fx/earth.gdshader" ); em.set_shader_parameter( "ta", tex( "res://sky/earth.png" ) ); em.set_shader_parameter( "nz", noise ); em.set_shader_parameter( "sun", sun ); em.set_shader_parameter( "dead", at_ll( HOME.x, HOME.y ) ); earth = ball( 1., em ); hm = mat( "res://fx/haze.gdshader" ); hm.set_shader_parameter( "sun", sun ); ball( 1.05, hm )
	mm = mat( "res://fx/moon.gdshader" ); mm.set_shader_parameter( "ta", tex( "res://sky/moon.png" ) ); mm.set_shader_parameter( "site", at_ll( SITE.x, SITE.y ) ); moon = ball( MOON_R, mm ); mc = ( at_ll( 34., 12. ) * 60.3 ); moon.position = mc; var f := -mc.normalized(); var x := Vector3.UP.cross( f ).normalized(); moon.basis = Basis( x, f.cross( x ), f )
	# stars: how many there are of each brightness follows the real count, ten to the power .51 for each class
	var P := PackedVector3Array(); var C := PackedColorArray(); var r := RandomNumberGenerator.new(); r.seed = 8
	for i in 5200:
		var d := Vector3( r.randfn(), r.randfn(), r.randfn() ).normalized(); var m := 6.2 + log( maxf( r.randf(), 1e-5 ) ) / log( 10. ) / .51; var b := pow( 10., -.4 * ( m - 1. ) ); var k := r.randf(); var c := Color( 1., .86, .72 ).lerp( Color( .74, .84, 1. ), k ); P.append( d * 700. ); C.append( Color( c.r * b, c.g * b, c.b * b ) )
	var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = P; A[ Mesh.ARRAY_COLOR ] = C; var am := ArrayMesh.new(); am.add_surface_from_arrays( Mesh.PRIMITIVE_POINTS, A, [], {}, 0 ); stars = MeshInstance3D.new(); stars.mesh = am; var s := Shader.new(); s.code = "shader_type spatial;\nrender_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled;\nuniform float power = 1.; uniform float h = 1080.;\nvarying float m;\nvoid vertex() { float b = max( COLOR.r, max( COLOR.g, COLOR.b ) ); m = max( 1., sqrt( b * 60. ) ); POINT_SIZE = clamp( 1.5 * m, 1.5, 7. ) * h / 1080.; }\nvoid fragment() { float q = length( POINT_COORD - .5 ) * 2.; ALBEDO = COLOR.rgb * exp( -q * q * 4. ) * power * 2.2 / m; }"; var sm := ShaderMaterial.new(); sm.shader = s; stars.material_override = sm; stars.custom_aabb = AABB( Vector3( -1e3, -1e3, -1e3 ), Vector3( 2e3, 2e3, 2e3 ) ); add_child( stars )
	# 212 flights in one year, 1,904 in the next: up from the real launch sites, round once, out to the Moon
	var lines := []; var site := moon.position + moon.basis * at_ll( SITE.x, SITE.y ) * MOON_R
	for i in 2116:
		var w := 0
		for p in PADS: w += p[ 2 ]
		var k := r.randi() % w; var pad: Array = PADS[ 0 ]
		for p in PADS:
			k -= p[ 2 ]
			if k < 0:
				pad = p; break
		var a := at_ll( pad[ 0 ] + r.randfn( 0., .25 ), pad[ 1 ] + r.randfn( 0., .3 ) ); var east := Vector3.UP.cross( a ).normalized().rotated( a, r.randf_range( -.55, .55 ) ); var h := 1.035 + r.randf() * .05; var g := mc.normalized(); var pts := []
		var ax := a.cross( east ).normalized(); var off := Vector3( r.randfn(), r.randfn(), r.randfn() ) * .07; var ga := a.signed_angle_to( g - ax * ax.dot( g ), ax ); var sweep := fposmod( ga, TAU ) - .5
		if sweep < .5: sweep += TAU
		for j in 104:
			var u := j / 45. * .72 if j < 46 else .72 + .28 * pow( ( j - 45 ) / 58., .8 )
			if u < .72:
				var v := u / .72; var hh := 1. + ( h - 1. ) * ( 1. - exp( -v * 14. ) ); pts.append( a.rotated( ax, sweep * v * v * ( 1.4 - .4 * v ) ) * hh )
			else:
				var v := ( u - .72 ) / .28; var p0 := a.rotated( ax, sweep ) * h; var d0 := ax.cross( p0 ).normalized() * 9.; var m1 := site - g * 14. + off * 26.; pts.append( p0 * pow( 1. - v, 3. ) + ( p0 + d0 ) * 3. * v * pow( 1. - v, 2. ) + m1 * 3. * v * v * ( 1. - v ) + ( site + off * .9 ) * v * v * v )
		var t0: float = r.randf() * 3.4 if i < 212 else 4. + 4.6 * pow( r.randf(), .7 ); lines.append( { p = pts, c = Color( 1., .80, .54 ) * r.randf_range( .4, 1. ), t = t0, v = r.randf_range( .20, .30 ) } )
	arcs = mat( "res://fx/line.gdshader" ); arcs.set_shader_parameter( "px", px ); arcn = ribbon( lines, arcs )
	var rp := []
	for i in 361: rp.append( Vector3( cos( i * TAU / 360. ), 0, sin( i * TAU / 360. ) ) )
	ring = mat( "res://fx/line.gdshader" ); ring.set_shader_parameter( "px", px ); ringn = ribbon( [ { p = rp, c = Color( 1., .84, .60 ), t = 0., v = 1. } ], ring ); var ax2 := at_ll( 48., 20. ).cross( Vector3( .2, 1., .1 ) ).normalized(); ringn.basis = Basis( Quaternion( Vector3.UP, ax2 ) ).scaled( Vector3.ONE * 1.045 )
	var hp := at_ll( HOME.x, HOME.y ); var bp := []
	for i in 200: bp.append( site.lerp( hp, i / 199. ) )
	beam = mat( "res://fx/line.gdshader" ); beam.set_shader_parameter( "px", px ); beam.set_shader_parameter( "tail", 9. ); beamn = ribbon( [ { p = bp, c = Color( 1., .86, .62 ), t = 0., v = 1. } ], beam )
func ribbon( lines: Array, m: ShaderMaterial ) -> MeshInstance3D:
	var P := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var W := PackedVector2Array(); var C := PackedColorArray(); var I := PackedInt32Array()
	for l in lines:
		var n: int = l.p.size()
		for i in n:
			var d: Vector3 = ( l.p[ mini( i + 1, n - 1 ) ] - l.p[ maxi( i - 1, 0 ) ] ).normalized()
			for e in [ -1., 1. ]:
				P.append( l.p[ i ] ); N.append( d ); U.append( Vector2( float( i ) / ( n - 1 ), e ) ); W.append( Vector2( l.t, l.v ) ); C.append( l.c )
			if i > 0:
				var k := P.size(); I.append_array( [ k - 4, k - 3, k - 2, k - 3, k - 1, k - 2 ] )
	var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = P; A[ Mesh.ARRAY_NORMAL ] = N; A[ Mesh.ARRAY_TEX_UV ] = U; A[ Mesh.ARRAY_TEX_UV2 ] = W; A[ Mesh.ARRAY_COLOR ] = C; A[ Mesh.ARRAY_INDEX ] = I; var am := ArrayMesh.new(); am.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A ); var o := MeshInstance3D.new(); o.mesh = am; o.material_override = m; o.custom_aabb = AABB( Vector3( -1e3, -1e3, -1e3 ), Vector3( 2e3, 2e3, 2e3 ) ); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child( o ); return o
func look( cam: Camera3D, p: Vector3, to: Vector3, up := Vector3.UP, fov := 40. ): cam.look_at_from_position( p, to, up ); cam.fov = fov; hm.set_shader_parameter( "eye_o", p )
