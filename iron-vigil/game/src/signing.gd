extends Node3D
# the signature: a gold nib, wet ink, a lamp on the left. One unit is a centimetre
var ink: ShaderMaterial; var paper: ShaderMaterial; var pen: Node3D; var lamp: SpotLight3D; var fill: OmniLight3D; var S: Array; var T_end := 0.; const O := Vector3( 3.05, 0., 5.28 )   # where the hand begins on the sheet, in centimetres from its corner
func setup():
	S = JSON.parse_string( FileAccess.get_file_as_string( "res://sky/sign.json" ) ); T_end = S[ -1 ].t[ -1 ]
	var q := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2( 14.2, 9.6 ); q.mesh = pm; q.position = Vector3( 5.5, 0, 3.4375 ); paper = ShaderMaterial.new(); paper.shader = load( "res://fx/paper.gdshader" ); paper.set_shader_parameter( "ta", tex( "res://sky/page.png" ) ); paper.set_shader_parameter( "tn", tex( "res://sky/page_n.png" ) ); q.material_override = paper; add_child( q ); var ds := MeshInstance3D.new(); var dm := PlaneMesh.new(); dm.size = Vector2( 90, 90 ); ds.mesh = dm; ds.position = Vector3( 5., -.03, 4. ); var dg := StandardMaterial3D.new(); dg.albedo_color = Color( .05, .024, .016 ); dg.roughness = .34; dg.clearcoat_enabled = true; ds.material_override = dg; add_child( ds )
	var P := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var U2 := PackedVector2Array(); var Ta := PackedFloat32Array(); var I := PackedInt32Array()
	for s in S:
		var n: int = s.p.size(); var L := [ 0. ]
		for i in range( 1, n ): L.append( L[ -1 ] + Vector2( s.p[ i ][ 0 ], s.p[ i ][ 1 ] ).distance_to( Vector2( s.p[ i - 1 ][ 0 ], s.p[ i - 1 ][ 1 ] ) ) )
		for i in range( -1, n + 1 ):
			var j := clampi( i, 0, n - 1 ); var a := at_p( s, maxi( j - 1, 0 ) ); var b := at_p( s, mini( j + 1, n - 1 ) ); var d := ( b - a ).normalized() if a.distance_to( b ) > 1e-6 else Vector3( 1, 0, 0 ); var w: float = maxf( s.w[ j ], .10 ) * .05; var c := at_p( s, j ) + d * ( w * ( -1. if i < 0 else 1. if i == n else 0. ) ); var r := Vector3( -d.z, 0, d.x )
			for e in [ -1., 1. ]:
				P.append( c + r * w * e + Vector3( 0, .0022, 0 ) ); N.append( Vector3.UP ); U.append( Vector2( s.t[ j ], e ) ); U2.append( Vector2( ( L[ j ] * .1 ) / w + ( 0. if i < 0 else 1. ), ( ( L[ -1 ] - L[ j ] ) * .1 ) / w + ( 0. if i == n else 1. ) ) ); Ta.append_array( [ d.x, d.y, d.z, 1. ] )
			if i >= 0:
				var k := P.size(); I.append_array( [ k - 4, k - 3, k - 2, k - 3, k - 1, k - 2 ] )
	var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = P; A[ Mesh.ARRAY_NORMAL ] = N; A[ Mesh.ARRAY_TEX_UV ] = U; A[ Mesh.ARRAY_TEX_UV2 ] = U2; A[ Mesh.ARRAY_TANGENT ] = Ta; A[ Mesh.ARRAY_INDEX ] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A ); ink = ShaderMaterial.new(); ink.shader = load( "res://fx/ink.gdshader" ); m.surface_set_material( 0, ink ); var mi := MeshInstance3D.new(); mi.mesh = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child( mi )
	pen = Node3D.new(); add_child( pen )
	for p in JSON.parse_string( FileAccess.get_file_as_string( "res://sky/pen.json" ) ):
		var st := SurfaceTool.new(); st.begin( Mesh.PRIMITIVE_TRIANGLES ); st.set_smooth_group( 0 ); var i := 0
		for v in p.P:
			if p.has( "uv" ): st.set_uv( Vector2( p.uv[ i ][ 0 ], p.uv[ i ][ 1 ] ) )
			st.add_vertex( Vector3( v[ 0 ], v[ 1 ], v[ 2 ] ) * 100. ); i += 1
		for f in p.F:
			for v in f: st.add_index( int( v ) )
		st.generate_normals(); var g: Material
		if p.mat == "nib":
			g = ShaderMaterial.new(); g.shader = nib()
		else:
			g = StandardMaterial3D.new(); g.cull_mode = BaseMaterial3D.CULL_DISABLED
			match p.mat:
				"gold": g.albedo_color = Color( .98, .80, .46 ); g.metallic = 1.; g.roughness = .16
				"steel": g.albedo_color = Color( .80, .79, .78 ); g.metallic = 1.; g.roughness = .10
				_: g.albedo_color = Color( .012, .011, .011 ) if p.c == 0 else Color( .03, .03, .032 ); g.roughness = .07 if p.c == 0 else .35; g.clearcoat_enabled = p.c == 0; g.clearcoat_roughness = .03
		var o := MeshInstance3D.new(); o.mesh = st.commit(); o.material_override = g; pen.add_child( o )
	lamp = SpotLight3D.new(); lamp.light_color = Color( 1., .80, .56 ); lamp.light_energy = 3.4; lamp.spot_range = 90.; lamp.spot_angle = 30.; lamp.spot_attenuation = 0.; lamp.spot_angle_attenuation = .5; lamp.light_size = 2.2; lamp.shadow_enabled = true; lamp.shadow_bias = .35; lamp.shadow_normal_bias = 3.; lamp.position = Vector3( -20., 26., -14. ); add_child( lamp ); lamp.look_at_from_position( lamp.position, Vector3( 5., 0., 4.6 ) )
	var kick := SpotLight3D.new(); kick.light_color = Color( 1., .88, .70 ); kick.light_energy = 1.7; kick.spot_range = 60.; kick.spot_angle = 24.; kick.spot_attenuation = 0.; kick.light_size = 3.; kick.light_cull_mask = 2; add_child( kick ); kick.look_at_from_position( Vector3( -9., 7., 17. ), Vector3( 5., 1.5, 4.6 ) ); kick.name = "kick"
	for o in pen.get_children(): o.layers = 3
	fill = OmniLight3D.new(); fill.light_color = Color( .50, .66, 1. ); fill.light_energy = .10; fill.omni_range = 80.; fill.omni_attenuation = 0.; fill.position = Vector3( 34., 18., 20. ); add_child( fill )
	# the hand itself stays outside the picture; what it keeps from the lamp does not
	for b in [ [ Vector3( 3.6, 2.6, 4.2 ), Vector3( 6.8, 2.2, 8. ), 1.9 ], [ Vector3( 2.2, 3.1, 2.4 ), Vector3( 3.6, 3.0, 4. ), .85 ], [ Vector3( 2.9, 2.2, 1.7 ), Vector3( 4.0, 3.1, 3.9 ), .8 ] ]:
		var c := MeshInstance3D.new(); var cm := CapsuleMesh.new(); var ab: Vector3 = b[ 1 ] - b[ 0 ]; cm.radius = b[ 2 ]; cm.height = ab.length() + b[ 2 ] * 2.; c.mesh = cm; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; pen.add_child( c ); c.set_meta( "hand", true ); c.position = ( b[ 0 ] + b[ 1 ] ) / 2.; c.basis = Basis( Quaternion( Vector3.UP, ab.normalized() ) )
func tex( p: String ) -> ImageTexture: var i := Image.load_from_file( p ); i.generate_mipmaps(); return ImageTexture.create_from_image( i )
func nib() -> Shader:
	var s := Shader.new(); s.code = "shader_type spatial;\nrender_mode cull_disabled, specular_schlick_ggx;\nfloat ln( float d, float w ) { return smoothstep( w, w * .4, abs( d ) ); }\nvoid fragment() { vec2 p = UV; float hole = length( p - vec2( 0., 14.6 ) ); if( hole < .62 ) discard; float slit = ln( p.x, .055 ) * step( p.y, 14.2 ); float rim = min( abs( hole - .85 ), 9. ); float w = p.y < 18. ? 0. : 1.; float b = ln( length( p - vec2( 0., 24. ) ) - 6.4, .09 ) + ln( length( p - vec2( 0., 24. ) ) - 5.9, .05 ) + ln( rim, .06 ) + ln( abs( p.x ) - ( p.y - 3. ) * .165 + .02, .05 ) * step( 6., p.y ) * step( p.y, 17. ); b += ln( sin( p.x * 9. ) * .12 + sin( p.y * 7. ) * .02, .03 ) * step( 19.4, p.y ) * .5; ALBEDO = mix( vec3( .96, .74, .38 ), vec3( .55, .36, .14 ), clamp( b, 0., 1. ) * .75 ) * ( 1. - .97 * slit ); METALLIC = 1. - slit; float g = fract( sin( floor( p.x * 60. ) * 91.7 ) * 4375.5 ); ROUGHNESS = .13 + .10 * g + .25 * clamp( b, 0., 1. ); }"; return s
func at_p( s: Dictionary, i: int ) -> Vector3: return O + Vector3( s.p[ i ][ 0 ], 0., -s.p[ i ][ 1 ] ) * .1
func tip( t: float ) -> Vector3:  # where the point is; between strokes it hops
	for k in S.size():
		var s: Dictionary = S[ k ]; var n: int = s.t.size()
		if t <= s.t[ 0 ]:
			var b := at_p( s, 0 )
			if k == 0: return b + Vector3( -.3, .9, -.2 ) * clampf( ( s.t[ 0 ] - t ) / .25, 0., 1. )
			var p: Dictionary = S[ k - 1 ]; var a := at_p( p, p.t.size() - 1 ); var u: float = ( t - p.t[ -1 ] ) / ( s.t[ 0 ] - p.t[ -1 ] ); return a.lerp( b, u * u * ( 3. - 2. * u ) ) + Vector3( 0, .34 * sin( u * PI ), 0 )
		if t <= s.t[ n - 1 ]:
			var lo := 0; var hi := n - 1
			while hi - lo > 1:
				var m := ( lo + hi ) / 2
				if s.t[ m ] <= t: lo = m
				else: hi = m
			return at_p( s, lo ).lerp( at_p( s, hi ), ( t - s.t[ lo ] ) / maxf( s.t[ hi ] - s.t[ lo ], 1e-6 ) )
	var z: Dictionary = S[ -1 ]; var e := at_p( z, z.t.size() - 1 ); var x := t - T_end; return e + Vector3( 3.4, 2.6, .5 ) * minf( x * x * 2.2 + x * .5, 9. )
func at( t: float ):  # seconds since the pen came near
	ink.set_shader_parameter( "t", t ); var p := tip( t ); pen.position = p; var lean := Vector3( .40 + .02 * sin( t * 3. ), .78, .46 + .02 * sin( t * 2.3 ) ).normalized(); var x := Vector3( 1, 0, -.2 ).cross( lean ).normalized(); var B := Basis( lean.cross( x ).normalized() * -1., Vector3.ZERO, lean ); B.y = B.z.cross( B.x ); pen.basis = B; pen.visible = t < T_end + 1.2
	for c in pen.get_children():
		if c.has_meta( "hand" ): c.visible = true
