extends Node3D
# outside.gd : what stands beyond the windows: a slope down to a river, woods, a village, hills, clouds with a moon behind them, and weather that comes nearer. The flat is on the second floor
const FLOOR := 6.4; const BASE := Color( .46, .30, .13 ); const MOON := Vector3( .25, .42, -.87 ); var sky: ShaderMaterial; var nz := FastNoiseLite.new(); var t := 0.; var next := 6.; var fl := 0.; var hits := []; var thunder: Callable; var bolt: MeshInstance3D; var bm: StandardMaterial3D; var lamps := []; var base := Vector3( .01, .01, .01 ); var mats := []
func setup( env: Environment, w: Vector2, d: Vector2 ):  # the house stands on w.x .. w.y by d.x .. d.y
	nz.seed = 7; nz.frequency = .0042; nz.fractal_octaves = 4
	var f := preload( "res://src/raw.gd" ).bytes( "res://sky/noise.bin" ); var n := 96; var im: Array[Image] = []
	for z in n: im.append( Image.create_from_data( n, n, false, Image.FORMAT_RGBA8, f.slice( z * n * n * 4, ( z + 1 ) * n * n * 4 ) ) )
	var tx := ImageTexture3D.new(); tx.create( Image.FORMAT_RGBA8, n, n, n, false, im ); sky = ShaderMaterial.new(); sky.shader = load( "res://fx/sky.gdshader" ); sky.set_shader_parameter( "nz", tx ); sky.set_shader_parameter( "moont", load( "res://sky/moon.png" ) if ResourceLoader.exists( "res://sky/moon.png" ) else ImageTexture.create_from_image( Image.load_from_file( "res://sky/moon.png" ) ) )
	sky.set_shader_parameter( "cover", .47 ); sky.set_shader_parameter( "moon_size", .0095 ); sky.set_shader_parameter( "town", 0. ); sky.set_shader_parameter( "moon_dir", MOON.normalized() ); var s := Sky.new(); s.sky_material = sky; s.radiance_size = Sky.RADIANCE_SIZE_32; s.process_mode = Sky.PROCESS_MODE_INCREMENTAL; env.sky = s; env.background_mode = Environment.BG_SKY; env.background_energy_multiplier = .42; RenderingServer.global_shader_parameter_set( "flash", BASE )
	land( w, d ); woods( w, d ); village(); lines()
func way( x: float ) -> float: return -46. + 14. * sin( x * .011 ) + 5. * sin( x * .031 + 1. )   # the road, and the river below it
func river( x: float ) -> float: return -205. + 38. * sin( x * .0062 + .6 ) + 12. * sin( x * .017 )
func high( x: float, z: float ) -> float:
	var r := z - river( x ); var h: float
	if z > -14.: h = -FLOOR + maxf( 0., z - 14. ) * .035
	else: h = -FLOOR - ( -14. - z ) * .085 - maxf( 0., -60. - z ) * .035
	if r < 24.: h = lerpf( h, -FLOOR - 24.6, smoothstep( 24., 9., r ) )
	if r < -12.: h = -FLOOR - 24.6 + ( -12. - r ) * .055 + pow( maxf( 0., -90. - r ) * .012, 1.7 ) * 6.
	var out := clampf( ( Vector2( x - 5.5, z - 5. ).length() - 24. ) / 60., 0., 1. ); h += nz.get_noise_2d( x, z ) * 15. * out * clampf( absf( r ) / 60., .0, 1. ) + pow( maxf( 0., Vector2( x, z ).length() - 420. ) * .004, 1.5 ) * 32. * ( .6 + nz.get_noise_2d( x * .4 + 500., z * .4 ) )
	var rd := absf( z - way( x ) ); if rd < 9.: h = lerpf( h, -FLOOR - ( -14. - way( x ) ) * .085, smoothstep( 9., 3.5, rd ) )
	return h
func wood( x: float, z: float ) -> float: var a := smoothstep( -.06, .16, nz.get_noise_2d( x * 1.3 + 90., z * 1.3 - 40. ) ); return a * smoothstep( 26., 46., Vector2( x - 5.5, z - 5. ).length() ) * smoothstep( 7., 12., absf( z - way( x ) ) ) * smoothstep( 15., 24., absf( z - river( x ) ) )
func sheet( V: PackedVector3Array, N: PackedVector3Array, C: PackedColorArray, F: PackedInt32Array, sh: String, U := PackedVector2Array() ) -> MeshInstance3D:
	var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = V; A[ Mesh.ARRAY_NORMAL ] = N; A[ Mesh.ARRAY_COLOR ] = C; A[ Mesh.ARRAY_INDEX ] = F
	if U.size(): A[ Mesh.ARRAY_TEX_UV ] = U
	var me := ArrayMesh.new(); me.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A ); var i := MeshInstance3D.new(); i.mesh = me; i.material_override = mat( sh ); i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return i
func mat( sh: String ) -> ShaderMaterial: var m := ShaderMaterial.new(); m.shader = load( "res://fx/%s.gdshader" % sh ); m.set_shader_parameter( "moon_dir", MOON.normalized() ); mats.append( m ); return m
func land( w: Vector2, d: Vector2 ):
	var V := PackedVector3Array(); var N := PackedVector3Array(); var C := PackedColorArray(); var F := PackedInt32Array(); var na := 224; var nr := 128; var c := Vector2( ( w.x + w.y ) / 2., ( d.x + d.y ) / 2. )
	for j in nr:
		var r := 1.5 * pow( 1300. / 1.5, float( j ) / ( nr - 1 ) )
		for i in na: var a := TAU * i / na; var x := c.x + cos( a ) * r; var z := c.y + sin( a ) * r; var h := high( x, z ); var e := maxf( .5, r * .02 ); V.append( Vector3( x, h, z ) ); N.append( Vector3( high( x - e, z ) - high( x + e, z ), 2. * e, high( x, z - e ) - high( x, z + e ) ).normalized() ); C.append( Color( wood( x, z ), smoothstep( 4.4, 3.0, absf( z - way( x ) ) ), 0., 0. ) )
	for j in nr - 1: for i in na: var i2 := ( i + 1 ) % na; F.append_array( [ j * na + i, ( j + 1 ) * na + i, j * na + i2, j * na + i2, ( j + 1 ) * na + i, ( j + 1 ) * na + i2 ] )
	add_child( sheet( V, N, C, F, "land" ) )
	V = PackedVector3Array(); N = PackedVector3Array(); C = PackedColorArray(); F = PackedInt32Array()
	for i in 200: var x := -900. + i * 9.; for k in 2: V.append( Vector3( x, -FLOOR - 23.4, river( x ) + ( 17. if k else -17. ) ) ); N.append( Vector3.UP ); C.append( Color( 0, 0, 1, 1 ) )
	for i in 199: F.append_array( [ i * 2, i * 2 + 2, i * 2 + 1, i * 2 + 1, i * 2 + 2, i * 2 + 3 ] )
	var rv := sheet( V, N, C, F, "land" ); ( rv.material_override as ShaderMaterial ).shader = load( "res://fx/land.gdshader" ); add_child( rv )
func pine( rows: int, arms: int, seed_: int, h: float ) -> MeshInstance3D:  # whorls of hanging boughs, each a bent spray with side twigs
	var rg := RandomNumberGenerator.new(); rg.seed = seed_; var V := PackedVector3Array(); var N := PackedVector3Array(); var C := PackedColorArray(); var F := PackedInt32Array(); var tr := Color( .075, .055, .040, 0. )
	for k in 2: for i in 7: var a := TAU * i / 6.; V.append( Vector3( cos( a ), 0, sin( a ) ) * h * .013 * ( 1. - k ) + Vector3( 0, k * h * .97, 0 ) ); N.append( Vector3( cos( a ), 0, sin( a ) ) ); C.append( tr )
	for i in 6: F.append_array( [ i, i + 7, i + 1, i + 1, i + 7, i + 8 ] )
	for r in rows:
		var u := ( r + .5 ) / rows; var y := h * ( .10 + .90 * pow( u, .92 ) ); var ln := h * .205 * pow( 1. - u, .82 ) + .12; var a0 := rg.randf() * TAU
		for i in arms:
			var a := a0 + TAU * ( i + rg.randf_range( -.3, .3 ) ) / arms; var l := ln * rg.randf_range( .72, 1.12 ); var d := Vector3( cos( a ), 0, sin( a ) ); var s := Vector3( -sin( a ), 0, cos( a ) ); var dr := rg.randf_range( .28, .55 ) * ( 1.1 - u ); var g := Color( .020, .036, .017 ).lerp( Color( .036, .058, .026 ), rg.randf() ); var tw := 5 if arms > 5 else 2
			for k in tw:   # side twigs along the bough make its outline ragged
				var q0 := float( k ) / tw; var q1 := q0 + 1.5 / tw; var p0 := d * l * q0 + Vector3( 0, y - dr * l * q0 * q0, 0 ); var p1 := d * l * minf( q1, 1.08 ) + Vector3( 0, y - dr * l * q1 * q1, 0 ); var wd := l * .24 * ( 1. - q0 * .62 ); var o := V.size(); var up := ( Vector3.UP * .7 + d * .5 ).normalized()
				for e in [ p0, p0.lerp( p1, .72 ) + s * wd - Vector3( 0, wd * .42, 0 ), p1, p0.lerp( p1, .72 ) - s * wd - Vector3( 0, wd * .42, 0 ) ]: V.append( e )
				N.append_array( [ up, ( up + s * .7 ).normalized(), ( up + d * .5 ).normalized(), ( up - s * .7 ).normalized() ] ); C.append_array( [ g * .42, g, g * 1.25, g ] ); for e in 4: C[ o + e ].a = 0. if e == 0 else 1.
				F.append_array( [ o, o + 1, o + 2, o, o + 2, o + 3 ] )
	return sheet( V, N, C, F, "tree" )
func broad( seed_: int, h: float ) -> MeshInstance3D:  # an oak in winter leaf: trunk, forks, clouds of small leaf sprays
	var rg := RandomNumberGenerator.new(); rg.seed = seed_; var V := PackedVector3Array(); var N := PackedVector3Array(); var C := PackedColorArray(); var F := PackedInt32Array(); var tr := Color( .07, .058, .045, 0. ); var tips := []
	var todo := [ [ Vector3.ZERO, Vector3( .04, 1, .02 ).normalized(), h * .30, h * .026, 0 ] ]
	while not todo.is_empty():
		var b: Array = todo.pop_back(); var p: Vector3 = b[ 0 ]; var d: Vector3 = b[ 1 ]; var q := p + d * float( b[ 2 ] ); var x := d.cross( Vector3( .3, .1, .9 ) ).normalized(); var z := d.cross( x ); var o := V.size()
		for k in 2: for i in 5: var a := TAU * i / 4.; var e := x * cos( a ) + z * sin( a ); V.append( ( q if k else p ) + e * float( b[ 3 ] ) * ( .68 if k else 1. ) ); N.append( e ); C.append( tr )
		for i in 4: F.append_array( [ o + i, o + i + 5, o + i + 1, o + i + 1, o + i + 5, o + i + 6 ] )
		if b[ 4 ] >= 4: tips.append( q ); continue
		for i in 3 if b[ 4 ] < 3 else 2: todo.append( [ q, ( d + Vector3( rg.randf_range( -1, 1 ), rg.randf_range( -.15, .5 ), rg.randf_range( -1, 1 ) ) * .85 ).normalized(), float( b[ 2 ] ) * rg.randf_range( .60, .80 ), float( b[ 3 ] ) * .62, b[ 4 ] + 1 ] )
	var mid := Vector3( 0, h * .62, 0 )
	for p in tips: for i in 9: var c: Vector3 = p + Vector3( rg.randfn(), rg.randfn() * .7, rg.randfn() ) * h * .035; var n := ( ( c - mid ).normalized() + Vector3( rg.randfn(), rg.randfn(), rg.randfn() ) * .4 ).normalized(); var x := n.cross( Vector3( rg.randf(), rg.randf(), rg.randf() ) ).normalized(); var z := n.cross( x ); var s := h * rg.randf_range( .012, .024 ); var o := V.size(); var g := Color( .050, .046, .018 ).lerp( Color( .075, .042, .018 ), rg.randf() ); g.a = 1.; V.append_array( [ c - x * s, c + z * s * .6, c + x * s, c - z * s * .6 ] ); N.append_array( [ n, n, n, n ] ); C.append_array( [ g, g, g, g ] ); F.append_array( [ o, o + 1, o + 2, o, o + 2, o + 3 ] )
	return sheet( V, N, C, F, "tree" )
func strew( m: MeshInstance3D, T: Array, near := 0., far_ := 0. ):
	if T.is_empty(): return
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = m.mesh; mm.instance_count = T.size(); var i := MultiMeshInstance3D.new(); i.multimesh = mm; i.material_override = m.material_override; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child( i ); for k in T.size(): mm.set_instance_transform( k, T[ k ] ); mm.set_instance_custom_data( k, Color( randf(), 0, 0 ) )
func woods( _w, _d ):
	var rg := RandomNumberGenerator.new(); rg.seed = 11; var near := [ [], [], [] ]; var fars := [ [], [] ]; var full := 0
	for i in 26000:
		var r := 30. + 900. * pow( rg.randf(), .72 ); var a := rg.randf() * TAU; var x := 5.5 + cos( a ) * r; var z := 5. + sin( a ) * r; if rg.randf() > wood( x, z ) * .92 + ( .018 if r < 130. else .004 ): continue
		if absf( z - way( x ) ) < 6. or absf( z - river( x ) ) < 19.: continue
		var s := rg.randf_range( .62, 1.25 ); var T := Transform3D( Basis( Vector3.UP, rg.randf() * TAU ).scaled( Vector3( s * rg.randf_range( .9, 1.1 ), s, s ) ), Vector3( x, high( x, z ) - .15, z ) ); full += 1
		if r < 130.: near[ rg.randi() % 3 ].append( T )
		else: fars[ rg.randi() % 2 ].append( T )
	for v in [ [ -9., -21., 1. ], [ 14.5, -24., .85 ], [ 24., -13., 1.1 ], [ 1.5, 27., .9 ], [ 16., 31., 1. ] ]: near[ 2 ].append( Transform3D( Basis( Vector3.UP, v[ 0 ] ).scaled( Vector3.ONE * v[ 2 ] ), Vector3( v[ 0 ], high( v[ 0 ], v[ 1 ] ) - .1, v[ 1 ] ) ) )
	strew( pine( 30, 9, 1, 19. ), near[ 0 ] ); strew( pine( 26, 8, 2, 15. ), near[ 1 ] ); strew( broad( 5, 13. ), near[ 2 ] ); strew( pine( 11, 5, 3, 19. ), fars[ 0 ] ); strew( pine( 9, 5, 4, 15. ), fars[ 1 ] )
func village():
	var V := PackedVector3Array(); var N := PackedVector3Array(); var C := PackedColorArray(); var F := PackedInt32Array(); var U := PackedVector2Array(); var hw := 4.6; var hd := 3.6; var e := 5.4; var rf := 8.6; var wall := Color( 1, 1, 1, 1 ); var tile := Color( 1, 1, 1, 0 )
	var quad := func( a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color, uw: float, uh: float ):
		var o := V.size(); var n := ( b - a ).cross( d - a ).normalized(); V.append_array( [ a, b, c, d ] ); N.append_array( [ n, n, n, n ] ); C.append_array( [ col, col, col, col ] ); U.append_array( [ Vector2( 0, 0 ), Vector2( uw, 0 ), Vector2( uw, uh ), Vector2( 0, uh ) ] ); F.append_array( [ o, o + 2, o + 1, o, o + 3, o + 2 ] )
	quad.call( Vector3( -hw, -3, hd ), Vector3( hw, -3, hd ), Vector3( hw, e, hd ), Vector3( -hw, e, hd ), wall, 9.2, 8.4 ); quad.call( Vector3( hw, -3, -hd ), Vector3( -hw, -3, -hd ), Vector3( -hw, e, -hd ), Vector3( hw, e, -hd ), wall, 9.2, 8.4 ); quad.call( Vector3( hw, -3, hd ), Vector3( hw, -3, -hd ), Vector3( hw, e, -hd ), Vector3( hw, e, hd ), wall, 6.9, 8.4 ); quad.call( Vector3( -hw, -3, -hd ), Vector3( -hw, -3, hd ), Vector3( -hw, e, hd ), Vector3( -hw, e, -hd ), wall, 6.9, 8.4 )
	quad.call( Vector3( -hw - .5, e - .4, hd + .5 ), Vector3( hw + .5, e - .4, hd + .5 ), Vector3( hw + .5, rf, 0 ), Vector3( -hw - .5, rf, 0 ), tile, 10., 5. ); quad.call( Vector3( hw + .5, e - .4, -hd - .5 ), Vector3( -hw - .5, e - .4, -hd - .5 ), Vector3( -hw - .5, rf, 0 ), Vector3( hw + .5, rf, 0 ), tile, 10., 5. )
	for s in [ 1., -1. ]: quad.call( Vector3( s * hw, e, s * hd ), Vector3( s * hw, e, -s * hd ), Vector3( s * hw, rf - .2, 0 ), Vector3( s * hw, rf - .2, 0 ), tile, 7., 3. )
	quad.call( Vector3( 1.6, 7., 1.5 ), Vector3( 2.4, 7., 1.5 ), Vector3( 2.4, 9.8, 1.5 ), Vector3( 1.6, 9.8, 1.5 ), tile, 1., 2. ); quad.call( Vector3( 2.4, 7., .8 ), Vector3( 1.6, 7., .8 ), Vector3( 1.6, 9.8, .8 ), Vector3( 2.4, 9.8, .8 ), tile, 1., 2. )
	var rg := RandomNumberGenerator.new(); rg.seed = 5; var T := []
	for i in 150:
		var x := rg.randf_range( -330., 330. ); var z := river( x ) - rg.randf_range( 24., 130. ) if i % 3 else way( x ) - rg.randf_range( 12., 34. ); var ok := Vector2( x - 5., z - 5. ).length() > 48. and ( i % 3 != 0 or absf( x ) > 34. )
		for o in T: if Vector2( o.origin.x - x, o.origin.z - z ).length() < 15.: ok = false
		if ok: T.append( Transform3D( Basis( Vector3.UP, rg.randi_range( 0, 3 ) * PI / 2. + rg.randf_range( -.25, .25 ) ).scaled( Vector3( rg.randf_range( .85, 1.4 ), rg.randf_range( .85, 1.15 ), 1. ) ), Vector3( x, high( x, z ) + .2, z ) ) )
	strew( sheet( V, N, C, F, "house", U ), T )
	var q := SphereMesh.new(); q.radius = .16; q.height = .3; var lm := StandardMaterial3D.new(); lm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; lm.albedo_color = Color( 1., .66, .32 ); lm.emission_enabled = true; lm.emission = Color( 1., .62, .30 ); lm.emission_energy_multiplier = 1.6; var pq := CylinderMesh.new(); pq.top_radius = .05; pq.bottom_radius = .08; pq.height = 6.; pq.radial_segments = 6; var pm := StandardMaterial3D.new(); pm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; pm.albedo_color = Color( .003, .003, .0035 )
	for i in 15:   # lamps along the road; the four nearest throw real light on it
		var x := -210. + i * 30.; var z := way( x ) + 5.; var p := Vector3( x, high( x, z ), z ); var a := MeshInstance3D.new(); a.mesh = q; a.material_override = lm; a.position = p + Vector3( 0, 6., 0 ); add_child( a ); var b := MeshInstance3D.new(); b.mesh = pq; b.material_override = pm; b.position = p + Vector3( 0, 3., 0 ); add_child( b ); for m in [ a, b ]: m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var h := MeshInstance3D.new(); var hq := QuadMesh.new(); hq.size = Vector2( 9., 9. ); h.mesh = hq; var hm := StandardMaterial3D.new(); hm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; hm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; hm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; hm.albedo_texture = halo(); hm.albedo_color = Color( .05, .032, .016 ); hm.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; hm.no_depth_test = false; h.material_override = hm; h.position = a.position; h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child( h )
		var g := h.duplicate(); hm = hm.duplicate(); hm.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED; hm.albedo_color = Color( .035, .024, .013 ); hm.cull_mode = BaseMaterial3D.CULL_DISABLED; g.material_override = hm; g.position = p + Vector3( 0, .35, -3. ); g.scale = Vector3.ONE * 1.8; g.rotation = Vector3( -PI / 2, 0, 0 ); add_child( g )
static var halot: GradientTexture2D
static func halo() -> GradientTexture2D:
	if halot == null: halot = GradientTexture2D.new(); halot.fill = GradientTexture2D.FILL_RADIAL; halot.fill_from = Vector2( .5, .5 ); halot.fill_to = Vector2( 1., .5 ); var g := Gradient.new(); g.offsets = PackedFloat32Array( [ 0., .06, .22, .55, 1. ] ); g.colors = PackedColorArray( [ Color( 1, 1, 1 ), Color( .45, .45, .45 ), Color( .12, .12, .12 ), Color( .025, .025, .025 ), Color( 0, 0, 0 ) ] ); halot.gradient = g
	return halot
func lines(): bolt = MeshInstance3D.new(); bm = StandardMaterial3D.new(); bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; bm.cull_mode = BaseMaterial3D.CULL_DISABLED; bm.albedo_color = Color( 1, 1, 1 ); bm.emission_enabled = true; bm.emission = Color( .75, .82, 1. ); bolt.material_override = bm; bolt.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; bolt.visible = false; add_child( bolt )
func strike( at: Vector3 ):  # a channel that forks on its way down; the strokes follow each other through the same path
	var V := PackedVector3Array(); var side := at.cross( Vector3.UP ).normalized(); var todo := [ [ Vector3( at.x, 950., at.z ), Vector3( at.x + randf_range( -200, 200 ), -30., at.z ), 1.9, 0 ] ]
	while not todo.is_empty():
		var b: Array = todo.pop_back(); var P := [ b[ 0 ], b[ 1 ] ]; var am: float = ( b[ 0 ] as Vector3 ).distance_to( b[ 1 ] ) * .17
		for k in 6:
			var Q := []
			for i in P.size() - 1: Q.append( P[ i ] ); Q.append( ( P[ i ] + P[ i + 1 ] ) * .5 + ( side * randf_range( -1, 1 ) + Vector3( 0, randf_range( -.4, .4 ), 0 ) ) * am )
			Q.append( P[ -1 ] ); P = Q; am *= .52
		for i in P.size() - 1:
			var wd: float = b[ 2 ] * ( 1. - .6 * i / P.size() ); var u: Vector3 = ( P[ i + 1 ] - P[ i ] ).cross( at ).normalized() * wd; V.append_array( [ P[ i ] - u, P[ i ] + u, P[ i + 1 ] + u, P[ i ] - u, P[ i + 1 ] + u, P[ i + 1 ] - u ] )
			if b[ 3 ] < 2 and randf() < .035: todo.append( [ P[ i ], P[ i ] + side * randf_range( -260., 260. ) + Vector3( 0, randf_range( -320., -90. ), 0 ), wd * .45, b[ 3 ] + 1 ] )
	var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = V; var me := ArrayMesh.new(); me.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A ); bolt.mesh = me; var dist := at.length(); hits = []; var o := 0.
	for i in randi_range( 2, 5 ): hits.append( [ t + o, randf_range( .5, 1. ) if i else 1. ] ); o += randf_range( .04, .13 )
	next = t + randf_range( 9., 26. ); fl = clampf( 1500. / dist, .25, 1.6 ); sky.set_shader_parameter( "bolt", Vector4( at.x, 1300., at.z, 0. ) ); if thunder.is_valid(): thunder.call( at, dist / 343., dist )
func step( dt: float ):
	t += dt; if t > next: var a := randf_range( -.75, .75 ); var r := randf_range( 900., 3800. ); strike( Vector3( sin( a ) * r, 0., -cos( a ) * r ) )
	if hits.is_empty(): return
	var e := 0.
	for h in hits: var q: float = t - h[ 0 ]; if q >= 0.: e = maxf( e, h[ 1 ] * exp( -q / .055 ) )
	bolt.visible = e > .08; bm.emission_energy_multiplier = 9. * e; var b: Vector4 = sky.get_shader_parameter( "bolt" ); b.w = e * .55 * fl; sky.set_shader_parameter( "bolt", b ); var k := 1. + 46. * e * fl; RenderingServer.global_shader_parameter_set( "flash", Color( BASE.r + k * .80 - .8, BASE.g + k * .74 - .74, BASE.b + k * .62 - .62 ) if e > .01 else BASE )
	if t > hits[ -1 ][ 0 ] + .6: hits = []
