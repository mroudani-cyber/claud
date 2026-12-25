extends RefCounted
# people as the workshop wrote them: each movement is a sheet of points, one row of points after the other
const Place := preload( "res://src/place.gd" ); const Raw := preload( "res://src/raw.gd" )
static var have: Dictionary = {}
static var hairs: Texture2D; static var pore: Texture2D
static var shaders: Dictionary = {}
static func shader( kind: String, smooth_: bool, lit: bool, rig := false, out := false, hrig := false, live := 0 ) -> Shader:
	var k := kind + ( "s" if smooth_ else "" ) + ( "l" if lit else "" ) + ( "r" if rig else "" ) + ( "o" if out else "" ) + ( "h" if hrig else "" ) + ( "" if live == 0 else "v%d" % live )
	if not shaders.has( k ):
		var s := Shader.new(); s.code = "shader_type spatial;\nrender_mode diffuse_lambert, specular_schlick_ggx, cull_disabled;\n#define FOLK\n%s#define KIND_%s\n%s%s#include \"res://sh/uber.gdshaderinc\"\n" % [ ( "#define RIG\n" if live == 0 else "#define RIG\n#define LIVE\n" if live == 1 else "#define RIG\n#define LIVE\n#define GUN\n" ) if rig else "#define HRIG\n" if hrig else "", kind.to_upper(), ( "#define PV\n#define OPENAIR\n" if out else "#define PV\n" ) if lit else "", "#define SMOOTH\n" if smooth_ else "" ]; s.set_meta( "smooth", smooth_ ); s.set_meta( "live", live ); shaders[ k ] = s
	return shaders[ k ]
const OUT := { street = [ Vector3( -60, -.05, -7.7 ), Vector3( 125, 17, 7.7 ) ], out = [ Vector3( -57, -.02, -27 ), Vector3( 0, 17, 27 ) ], bridge = [ Vector3( 60, -.05, -400 ), Vector3( 400, -1, 400 ) ] }
const kinds := { face = "face", hair = "hair", eye = "eye", phonescreen = "glow", visorline = "glow", etched = "etch" }
static func cut( b: PackedByteArray, r ) -> PackedByteArray: return b.slice( int( r[ 0 ] ), int( r[ 0 ] ) + int( r[ 1 ] ) )
static func person( n: String ) -> Dictionary:
	if have.has( n ): return have[ n ]
	if Place.mats.is_empty(): Place.mats = JSON.parse_string( FileAccess.get_file_as_string( "res://mats.json" ) )
	if pore == null: var z := Image.create_from_data( 1024, 1024, false, Image.FORMAT_RGBA8, Raw.bytes( "res://folk/pores.bin" ) ); z.generate_mipmaps(); pore = ImageTexture.create_from_image( z )
	if hairs == null: var z := Image.create_from_data( 1024, 1024, false, Image.FORMAT_RGBA8, Raw.bytes( "res://folk/strands.bin" ) ); z.generate_mipmaps(); hairs = ImageTexture.create_from_image( z )
	var q: Dictionary = JSON.parse_string( FileAccess.get_file_as_string( "res://folk/%s.json" % n ) ); q.f = FileAccess.open( "res://folk/%s.bin" % n, FileAccess.READ ); q.got = {}; if q.f == null: q.raw = Raw.bytes( "res://folk/%s.bin" % n )
	if not q.has( "face" ): have[ n ] = q; return q
	var fc := Image.create_from_data( int( q.face.n ), int( q.face.n ), false, Image.FORMAT_RGBA8, part( q, q.face.d ) ); fc.generate_mipmaps(); q.facet = ImageTexture.create_from_image( fc ); fc = Image.create_from_data( int( q.face.n ), int( q.face.n ), false, Image.FORMAT_RGBA8, part( q, q.face.r ) ); fc.generate_mipmaps(); q.facer = ImageTexture.create_from_image( fc ); have[ n ] = q; return q
static func forget():
	for n in have:
		have[ n ].got = {}
		for c in have[ n ].clips.values(): c.erase( "vp" ); c.erase( "vn" )
static func part( q: Dictionary, r ) -> PackedByteArray:
	if q.f == null: return cut( q.raw, r )
	q.f.seek( int( r[ 0 ] ) ); return q.f.get_buffer( int( r[ 1 ] ) )
static func body( n: String, clip: String, light: Dictionary = {}, away := 0 ) -> ArrayMesh:  # light: a room's lattice
	var q := person( n ); var key := clip + str( light.get( "id", 0 ) ) + str( away )
	if q.got.has( key ): return q.got[ key ]
	var c: Dictionary = q.clips[ clip ]
	if q.has( "rig" ):
		if not c.has( "vp" ): c.vp = ImageTexture.create_from_image( Image.create_from_data( int( c.w ), int( c.h ), false, Image.FORMAT_RGBAF, part( q, c.p ) ) ); c.vn = c.vp
	elif not c.has( "vp" ): c.vp = ImageTexture.create_from_image( Image.create_from_data( 4096, int( c.h ), false, Image.FORMAT_RGBAH, part( q, c.p ) ) ); c.vn = ImageTexture.create_from_image( Image.create_from_data( 4096, int( c.h ), false, Image.FORMAT_RGBA8, part( q, c.n ) ) )
	var vp: Texture2D = c.vp; var vn: Texture2D = c.vn; var me := ArrayMesh.new(); var i := 0
	for p in [ q.parts, q.get( "far", [] ), q.get( "tiny", [] ) ][ away ] if away < 3 else q[ "cloth_" + q.cloths[ away - 3 ] ]:
		if int( p.n ) == 0: continue
		var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = part( q, p.P ).to_vector3_array(); A[ Mesh.ARRAY_TEX_UV ] = part( q, p.U ).to_vector2_array(); A[ Mesh.ARRAY_TEX_UV2 ] = part( q, p.I ).to_vector2_array(); A[ Mesh.ARRAY_COLOR ] = part( q, p.C ).to_color_array(); A[ Mesh.ARRAY_INDEX ] = part( q, p.F ).to_int32_array(); var no := PackedVector3Array(); no.resize( int( p.n ) ); no.fill( Vector3.UP ); A[ Mesh.ARRAY_NORMAL ] = part( q, p.N ).to_vector3_array() if p.has( "N" ) else no; me.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A, [], {}, 0 if away < 3 else Mesh.ARRAY_FLAG_USE_DYNAMIC_UPDATE ); me.surface_set_material( i, stuff( q, p, c, vp, vn, light ) ); i += 1
	me.custom_aabb = AABB( Vector3( c.lo[ 0 ], c.lo[ 1 ], c.lo[ 2 ] ), Vector3( c.hi[ 0 ] - c.lo[ 0 ], c.hi[ 1 ] - c.lo[ 1 ], c.hi[ 2 ] - c.lo[ 2 ] ) ); q.got[ key ] = me; return me
static func stuff( q: Dictionary, p: Dictionary, c: Dictionary, vp: Texture2D, vn: Texture2D, light: Dictionary ) -> Material:
	var g := ShaderMaterial.new(); var lit := not light.is_empty(); var m: String = p.mat; var rig := q.has( "rig" ); var live := 0 if not q.has( "live" ) else 2 if q.has( "gun" ) else 1
	if m == "scope": g.shader = SCOPE; g.set_shader_parameter( "vp", vp ); return g
	if m == "lens": g.shader = LENS; g.set_shader_parameter( "vp", vp ); return g
	match m:
		"face": g.shader = shader( "face", false, lit ); g.set_shader_parameter( "ta", q.facet ); g.set_shader_parameter( "tr", q.facer ); g.set_shader_parameter( "tb", pore ); g.set_shader_parameter( "f0", .028 )
		"hair": g.shader = shader( "hair", false, lit, false, false, p.has( "rig" ) ); g.set_shader_parameter( "ta", hairs ); g.set_shader_parameter( "f0", .046 )
		"eye": g.shader = shader( "eye", false, lit ); g.set_shader_parameter( "f0", .028 )
		"skinplain": g.shader = shader( "solid", false, lit, rig, false, false, live ); g.set_shader_parameter( "ta", Place.sheet( "leather_a" ) ); g.set_shader_parameter( "tb", Place.sheet( "leather_b" ) ); g.set_shader_parameter( "m", .16 ); g.set_shader_parameter( "mean", Vector3( Place.mats.leather.mean[ 0 ], Place.mats.leather.mean[ 1 ], Place.mats.leather.mean[ 2 ] ) ); g.set_shader_parameter( "rg", Vector2( .3, .36 ) ); g.set_shader_parameter( "bump", .3 ); g.set_shader_parameter( "f0", .028 )
		"phonescreen": g.shader = shader( "glow", true, lit ); g.set_shader_parameter( "mul", Vector3( .02, .02, .02 ) ); g.set_shader_parameter( "tb", Place.sheet( "fine_b" ) ); g.set_shader_parameter( "rough", .08 )
		"visorline": g.shader = shader( "glow", true, lit, rig, false, false, live ); g.set_shader_parameter( "mul", Vector3( .55, .78, .95 ) ); g.set_shader_parameter( "tb", Place.sheet( "fine_b" ) ); g.set_shader_parameter( "rough", .3 )
		"visorglass": g.shader = shader( "solid", true, lit, rig, false, false, live ); g.set_shader_parameter( "tb", Place.sheet( "fine_b" ) ); g.set_shader_parameter( "rough", .06 ); g.set_shader_parameter( "mul", Vector3( .006, .007, .009 ) ); g.set_shader_parameter( "f0", .06 )
		_:
			var s: Dictionary = Place.mats[ m ]; var sm := s.has( "rough" ); g.shader = shader( kinds.get( m, "solid" ), sm, lit, rig, false, false, live ); var white := m in [ "etched", "mail", "linen", "plate", "knit", "cotton", "cordura", "ripstop", "leather", "webbing", "rubber", "plastic", "metalgrey" ]
			if sm: g.set_shader_parameter( "tb", Place.sheet( "fine_b" ) )
			else: g.set_shader_parameter( "ta", Place.sheet( s.tex + "_a" ) ); g.set_shader_parameter( "tb", Place.sheet( s.tex + "_b" ) ); g.set_shader_parameter( "m", s.m )
			if live == 2:
				if s.has( "mul" ): g.set_shader_parameter( "mul", Vector3( s.mul[ 0 ], s.mul[ 1 ], s.mul[ 2 ] ) )
				if s.has( "mul" ) and s.has( "mean" ): g.set_shader_parameter( "mean", Vector3( s.mean[ 0 ], s.mean[ 1 ], s.mean[ 2 ] ) )
				if m == "metalgrey": g.set_shader_parameter( "skin_", 1. )   # a hard dark skin over aluminium: what is worn through shines
			elif white: g.set_shader_parameter( "mean", Vector3( s.mean[ 0 ], s.mean[ 1 ], s.mean[ 2 ] ) )  # the colour is the thing's own
			if s.has( "r" ): g.set_shader_parameter( "rg", Vector2( s.r[ 0 ], s.r[ 1 ] ) )
			if m == "etched": g.set_shader_parameter( "tr", Place.sheet( q.etch.tex ) ); g.set_shader_parameter( "etch_", float( q.etch.size ) )
			for k in [ "rough", "metal", "f0", "sheen" ]:
				if s.has( k ): g.set_shader_parameter( k, float( s[ k ] ) )
	if light.get( "id", "" ) in OUT:
		g.shader = shader( kinds.get( m, "solid" ), g.shader.get_meta( "smooth" ), lit, rig, true, m == "hair" and p.has( "rig" ), g.shader.get_meta( "live" ) ); var bx: Array = OUT[ light.id ]; g.set_shader_parameter( "blo", bx[ 0 ] ); g.set_shader_parameter( "bhi", bx[ 1 ] )
	if q.has( "org" ):
		g.set_shader_parameter( "org", Vector3( q.org[ 0 ], q.org[ 1 ], q.org[ 2 ] ) ); g.set_shader_parameter( "anchor", int( q.anchor ) )
		for k in 3: g.set_shader_parameter( "rest%d" % k, Vector3( q.rest[ k ][ 0 ], q.rest[ k ][ 1 ], q.rest[ k ][ 2 ] ) )
	g.set_shader_parameter( "vp", vp ); g.set_shader_parameter( "vn", vn ); g.set_shader_parameter( "frames", float( c.T ) ); g.set_shader_parameter( "fps", float( c.fps ) ); g.set_shader_parameter( "count", int( q.count ) ); g.set_shader_parameter( "looped", 1. if c.loop else 0. ); g.set_shader_parameter( "dye", float( p.dye ) )
	if lit:
		for i in 3: g.set_shader_parameter( "p%d" % i, light.t[ i ] )
		g.set_shader_parameter( "plo", light.lo ); g.set_shader_parameter( "phi", light.hi ); g.set_shader_parameter( "pn", light.n )
		if light.has( "who" ): g.set_shader_parameter( "pr", light.who )
	return g
# ---- bodies and weapons moved by the engine ( body.gd, gun.gd ): the mesh is made once, a room only changes what its surfaces are lit by
const LENS := preload( "res://fx/lens.gdshader" ); const SCOPE := preload( "res://fx/scope.gdshader" )
static func live_mesh( n: String, sheet_: Texture2D, away := 0 ) -> ArrayMesh:
	var q := person( n ); q.clips.live.vp = sheet_; q.clips.live.vn = sheet_; return body( n, "live", {}, away )
static func dress( mi: MeshInstance3D, n: String, light: Dictionary, away := 0 ):
	var q := person( n ); var key := "dress%s|%d" % [ light.get( "id", 0 ), away ]
	if not q.got.has( key ):
		var l := []; var c: Dictionary = q.clips.live
		for p in [ q.parts, q.get( "far", q.parts ) ][ away ] if away < 3 else q[ "cloth_" + q.cloths[ away - 3 ] ]:
			if int( p.n ) > 0: l.append( stuff( q, p, c, c.vp, c.vn, light ) )
		q.got[ key ] = l
	var a: Array = q.got[ key ]
	for i in a.size(): mi.set_surface_override_material( i, a[ i ] )
static func many( n: String, clip: String, who: Array, light: Dictionary = {}, away := 0 ) -> MultiMeshInstance3D:  # who: [ Transform3D, start in seconds, pace, dye ]
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = body( n, clip, light, away ); mm.instance_count = who.size(); var i := 0; var box := AABB()
	for w in who: mm.set_instance_transform( i, w[ 0 ] ); mm.set_instance_custom_data( i, Color( w[ 1 ], w[ 2 ], w[ 3 ], 0. ) ); i += 1
	var o := MultiMeshInstance3D.new(); o.multimesh = mm
	if light.get( "id", "" ) in OUT: o.layers = 2   # they mirror the street by themselves; the caught pictures of it are for the walls and cars
	return o
