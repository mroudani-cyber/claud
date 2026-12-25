extends Node3D
# a place as the workshop wrote it: skins, light, lamps, doors, solid shapes
static var mats: Dictionary = {}
static var shaders: Dictionary = {}
static var tex: Dictionary = {}
const Raw := preload( "res://src/raw.gd" ); const SOUL := 1 << 10; const MOVE := 1 << 19; var shades: Array = []; var bits := {}; static var dull: StandardMaterial3D; static var dull2: StandardMaterial3D; var lattice := true; var js: Dictionary; var b: PackedByteArray; var lc: Texture2DArray; var ld: Texture2DArray; var grids := {}; var rooms := {}; var doors: Array[Node3D] = []; var lamps: Array = []; var cache := {}; var own := {}; var caught: Array[ReflectionProbe] = []; var lods := {}; var all := {}; var lampon := {}; var hold := {}; var skins: Array[MeshInstance3D] = []
static var half := false   # weaker cards: every sheet at half its size, a quarter of the memory
static func thin( im: Image ) -> Image:
	if not half or im == null or im.get_width() < 1024 or not im.has_mipmaps(): return im
	var o := im.get_mipmap_offset( 1 ); return Image.create_from_data( im.get_width() / 2, im.get_height() / 2, true, im.get_format(), im.get_data().slice( o ) )
static func sheet( n: String ) -> Texture2D:
	if not tex.has( n ):
		var f := "res://tex/c/%s.res" % n; tex[ n ] = ImageTexture.create_from_image( thin( load( f ) ) ) if ResourceLoader.exists( f ) else null
		if tex[ n ] == null: push_error( "no sheet " + n )
	return tex[ n ]
func v3( a ) -> Vector3: return Vector3( a[ 0 ], a[ 1 ], a[ 2 ] )
func cut( r ) -> PackedByteArray: return b.slice( int( r[ 0 ] ), int( r[ 0 ] ) + int( r[ 1 ] ) )
func shader( kind: String, way: String, smooth_: bool ) -> Shader:
	var k := kind + way + ( "s" if smooth_ else "" )
	if not shaders.has( k ):
		var s := Shader.new(); var mode := "diffuse_lambert, specular_schlick_ggx"
		if kind in [ "leaf", "lace" ]: mode += ", cull_disabled"
		if kind in [ "glass", "lace" ]: mode += ", blend_mix, depth_draw_opaque"
		s.code = "shader_type spatial;\nrender_mode %s;\n#define KIND_%s\n#define %s\n%s#include \"res://sh/uber.gdshaderinc\"\n" % [ mode, kind.to_upper(), way, "#define SMOOTH\n" if smooth_ else "" ]; shaders[ k ] = s
	return shaders[ k ]
func shader_cloth( mat: String ) -> Shader:
	var kind: String = mats[ mat ].kind; var k := "cloth" + kind
	if not shaders.has( k ):
		var s := Shader.new(); var c: String = shader( kind, "VL", false ).code.replace( "#include", "#define CLOTH\n#include" )
		if not "cull_disabled" in c: c = c.replace( "specular_schlick_ggx;", "specular_schlick_ggx, cull_disabled;" )
		s.code = c; shaders[ k ] = s
	return shaders[ k ]
func stuff( mat: String, way: String, room: String ) -> Material:
	var key := mat + "|" + way + ( "|" + room if way == "PV" or room == "out" else "" )
	if cache.has( key ): return cache[ key ]
	var q: Dictionary = mats[ mat ]; var kind: String = q.kind; var sm: bool = q.has( "rough" ) and not kind in [ "print", "screen", "pane" ]; var g := ShaderMaterial.new(); g.shader = shader( { "mirror": "solid", "window": "glass" }.get( kind, kind ), way, sm )
	if room == "out": g.set_shader_parameter( "open", 1. ); g.set_shader_parameter( "skye", float( js.get( "skye", .0044 ) ) )
	if kind == "pane": pass
	elif kind in [ "print", "screen" ]: g.set_shader_parameter( "ta", sheet( "print_a" ) )
	elif sm: g.set_shader_parameter( "tb", sheet( "fine_b" ) )
	else: g.set_shader_parameter( "ta", sheet( q.tex + "_a" ) ); g.set_shader_parameter( "tb", sheet( q.tex + "_b" ) ); g.set_shader_parameter( "m", q.m )
	if q.has( "mul" ): g.set_shader_parameter( "mul", v3( q.mul ) )
	if q.has( "mean" ) and q.has( "mul" ): g.set_shader_parameter( "mean", v3( q.mean ) )
	if q.has( "r" ): g.set_shader_parameter( "rg", Vector2( q.r[ 0 ], q.r[ 1 ] ) )
	for p in [ "rough", "metal", "f0", "sheen", "thru", "bump" ]:
		if q.has( p ): g.set_shader_parameter( p, float( q[ p ] ) )
	if way == "LM": g.set_shader_parameter( "lc", lc ); g.set_shader_parameter( "ld", ld )
	if way == "PV": feel( g, room )
	cache[ key ] = g; return g
func feel( g: ShaderMaterial, room: String ):  # light for moving things from a room's lattice
	if not all.is_empty(): g.set_shader_parameter( "pr", all.who )
	elif not grids.has( room ): return
	var q: Dictionary = all if not all.is_empty() else grids[ room ]; for i in 3: g.set_shader_parameter( "p%d" % i, q.t[ i ] )
	g.set_shader_parameter( "plo", q.lo ); g.set_shader_parameter( "phi", q.hi ); g.set_shader_parameter( "pn", q.n )
func build( n: String ) -> Node3D:
	var t := Time.get_ticks_msec()
	if mats.is_empty(): mats = JSON.parse_string( FileAccess.get_file_as_string( "res://mats.json" ) )
	js = JSON.parse_string( FileAccess.get_file_as_string( "res://world/%s.json" % n ) ); b = Raw.bytes( "res://world/%s.bin" % n ); var w := int( js.lm.w ); var h := int( js.lm.h ); var ic: Array[Image] = []; var id: Array[Image] = []
	for i in 3: ic.append( Image.create_from_data( w, h, false, Image.FORMAT_RGBAH, cut( js.lm.c[ i ] ) ) ); id.append( Image.create_from_data( w, h, false, Image.FORMAT_RGBA8, cut( js.lm.d[ i ] ) ) )
	lc = Texture2DArray.new(); lc.create_from_images( ic ); ld = Texture2DArray.new(); ld.create_from_images( id )
	for g in js.probes:
		var q := { lo = v3( g.lo ), hi = v3( g.hi ), n = v3( g.n ), t = [] }
		for i in 3:
			var d := cut( g.c[ i ] ); var im: Array[Image] = []; var s := int( g.n[ 0 ] ) * int( g.n[ 1 ] ) * 8
			for z in int( g.n[ 2 ] ): im.append( Image.create_from_data( int( g.n[ 0 ] ), int( g.n[ 1 ] ), false, Image.FORMAT_RGBAH, d.slice( z * s, ( z + 1 ) * s ) ) )
			var x := ImageTexture3D.new(); x.create( Image.FORMAT_RGBAH, int( g.n[ 0 ] ), int( g.n[ 1 ] ), int( g.n[ 2 ] ), false, im ); q.t.append( x )
		grids[ g.room ] = q
	fuse( 0, 1. )
	if lattice and Raw.has( "res://world/%s.air" % n ):  # one lattice for the whole place: for whatever moves
		var ah: Dictionary = JSON.parse_string( FileAccess.get_file_as_string( "res://world/%s.air.json" % n ) ); var d := Raw.bytes( "res://world/%s.air" % n ); var nx := int( ah.n[ 0 ] ); var ny := int( ah.n[ 1 ] ); var nz := int( ah.n[ 2 ] ); all = { id = "all", lo = v3( ah.lo ), hi = v3( ah.hi ), n = v3( ah.n ), t = [], names = ah.rooms }; var o := 0
		for i in 4:
			var im: Array[Image] = []; var z_ := nx * ny * ( 8 if i < 3 else 1 ); var fm := Image.FORMAT_RGBAH if i < 3 else Image.FORMAT_R8
			for z in nz: im.append( Image.create_from_data( nx, ny, false, fm, d.slice( o, o + z_ ) ) ); o += z_
			var x := ImageTexture3D.new(); x.create( fm, nx, ny, nz, false, im )
			if i < 3: all.t.append( x )
			else: all.who = x
	for i in js.marks.size(): lamps.append( { m = js.marks[ i ], skins = [], lights = [] } )
	for i in js.marks.size():
		var m: Dictionary = js.marks[ i ]
		if m.kind == "door": var d := Node3D.new(); var z := v3( m.z ).normalized(); d.transform = Transform3D( Basis( Vector3.UP.cross( z ), Vector3.UP, z ), v3( m.pos ) ); add_child( d ); d.set_meta( "m", m ); doors.append( d ); hold[ i ] = d
	var lj = JSON.parse_string( FileAccess.get_file_as_string( "res://world/%s.lod.json" % n ) ) if FileAccess.file_exists( "res://world/%s.lod.json" % n ) else []; var lf := Raw.bytes( "res://world/%s.lod" % n ) if lj.size() == js.surf.size() else PackedByteArray(); var si := -1
	for s in js.surf:
		si += 1; var far_ := {}
		if s.mat in [ "window", "frost" ] and js.has( "things" ): skins.append( null ); continue   # panes.gd makes them, so that they can break
		if not lf.is_empty():
			for q in lj[ si ]: far_[ float( q[ 0 ] ) ] = lf.slice( int( q[ 1 ] ), int( q[ 1 ] ) + int( q[ 2 ] ) ).to_int32_array()
		var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = cut( s.P ).to_vector3_array(); A[ Mesh.ARRAY_NORMAL ] = cut( s.N ).to_vector3_array(); A[ Mesh.ARRAY_TANGENT ] = cut( s.T ).to_float32_array(); A[ Mesh.ARRAY_TEX_UV ] = cut( s.U ).to_vector2_array(); A[ Mesh.ARRAY_COLOR ] = cut( s.C ).to_color_array(); A[ Mesh.ARRAY_INDEX ] = cut( s.F ).to_int32_array(); var fl := 0; var way := "PV" if s.dyn >= 0 else "LM" if s.has( "L" ) else "VL"
		if way == "LM": A[ Mesh.ARRAY_TEX_UV2 ] = cut( s.L ).to_vector2_array()
		if s.has( "G" ): A[ Mesh.ARRAY_TEX_UV2 ] = cut( s.G ).to_vector2_array()
		if way == "VL":
			for i in 3: A[ Mesh.ARRAY_CUSTOM0 + i ] = cut( s[ "c%d" % i ] ); fl |= Mesh.ARRAY_CUSTOM_RGBA_HALF << ( Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT + i * Mesh.ARRAY_FORMAT_CUSTOM_BITS )
			A[ Mesh.ARRAY_CUSTOM3 ] = cut( s.c3 ); fl |= Mesh.ARRAY_CUSTOM_RGBA8_UNORM << ( Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT + 3 * Mesh.ARRAY_FORMAT_CUSTOM_BITS )
		var me := ArrayMesh.new(); me.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A, [], far_, fl ); var mi := MeshInstance3D.new(); mi.mesh = me; mi.material_override = stuff( s.mat, way, s.room ); mi.name = "%s_%s_%s" % [ s.room, s.mat, way ]; mi.set_meta( "room", s.room ); mi.set_meta( "mat", s.mat ); mi.set_meta( "si", si ); skins.append( mi ); if not far_.is_empty(): lods[ mi ] = far_
		var fi := int( s.get( "fine", 0 ) )
		if fi > 0:
			mi.visibility_range_end = 30. if fi == 1 else 75.; mi.visibility_range_end_margin = 3.
			if fi == 1: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if mats[ s.mat ].kind in [ "glow", "glass", "window", "frost", "lace" ] and s.mat != "shade": mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		( hold[ int( s.dyn ) ] if s.dyn >= 0 else self ).add_child( mi ); if not rooms.has( s.room ): rooms[ s.room ] = []
		rooms[ s.room ].append( mi )
		if s.lamp >= 0: lamps[ int( s.lamp ) ].skins.append( mi )
		shades.resize( skins.size() )
		if s.dyn >= 0:
			mi.layers = 1
			if mi.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and js.name != "varen": var c_ := copy( s, A, far_ ); c_.layers = MOVE; c_.reparent( hold[ int( s.dyn ) ], false ); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			elif js.name == "varen": mi.layers = 1 | MOVE
		elif js.has( "things" ) and js.name != "varen" and mi.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF: shades[ -1 ] = copy( s, A, far_ )
	for i in js.lights.size():
		var l: Dictionary = js.lights[ i ]
		if l.kind == "key" and l.lumen > .05: var o := OmniLight3D.new(); o.position = v3( l.pos ); o.light_color = lin( v3( l.color ) ); o.light_energy = l.lumen / ( 4 * PI ) / 100. / PI * lum_( v3( l.color ) ) * lum_( v3( l.color ) / lum_( v3( l.color ) ) * WB ); o.omni_range = 7.; o.omni_attenuation = 2.; o.light_size = l.size; o.shadow_enabled = true; o.set_meta( "sh", true ); o.shadow_caster_mask = bit( l.room ) | SOUL | MOVE | 2 if js.has( "things" ) and js.name != "varen" else 0xFFFFF; o.shadow_bias = .03; o.shadow_normal_bias = .6; o.light_specular = 1.; add_child( o ); if l.lamp != null: lamps[ int( l.lamp ) ].lights.append( o )
		if l.kind == "area": tv( l )
	if n == "vik1":   # the bare plate outside was only there to throw light back up; outside.gd puts real land there
		for i in js.surf.size(): if js.surf[ i ].room == "out" and js.surf[ i ].mat == "asphalt" and skins[ i ] != null: skins[ i ].visible = false
	print( "%s ready in %d ms" % [ n, Time.get_ticks_msec() - t ] ); return self
func bit( room: String ) -> int:  # every room has a layer of its own, on which only the plain copies for its lamps lie
	if not bits.has( room ): var n := bits.size() % 16; bits[ room ] = 1 << ( n + 2 if n < 8 else n + 3 )
	return bits[ room ]
func copy( s: Dictionary, A: Array, far_: Dictionary ) -> MeshInstance3D:  # what a lamp sees of a skin: only where it is, and coarser. A lamp looks six ways at once, so this is what counts
	if dull == null: dull = StandardMaterial3D.new(); dull.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; dull2 = dull.duplicate(); dull2.cull_mode = BaseMaterial3D.CULL_DISABLED
	var I_: PackedInt32Array = A[ Mesh.ARRAY_INDEX ]
	for e in far_: if e <= .009 and far_[ e ].size() < I_.size(): I_ = far_[ e ]
	var a := []; a.resize( Mesh.ARRAY_MAX ); a[ Mesh.ARRAY_VERTEX ] = A[ Mesh.ARRAY_VERTEX ]; a[ Mesh.ARRAY_INDEX ] = I_; var me := ArrayMesh.new(); me.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, a ); var mi := MeshInstance3D.new(); mi.mesh = me; mi.material_override = dull2 if mats[ s.mat ].kind == "leaf" else dull; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; mi.layers = bit( s.room ); add_child( mi ); return mi
func gone_( i: int, v0: int, z: PackedByteArray ):  # a thing is taken out of the room's skin, and out of its copy
	RenderingServer.mesh_surface_update_vertex_region( skins[ i ].mesh.get_rid(), 0, v0 * 12, z )
	if shades[ i ] != null: RenderingServer.mesh_surface_update_vertex_region( shades[ i ].mesh.get_rid(), 0, v0 * 12, z ); shades[ i ].visible = false; shades[ i ].visible = true   # the lamps look again
func lum_( c: Vector3 ) -> float: return maxf( c.x, maxf( c.y, c.z ) )
static var WB := Vector3( .81, 1.05, 1.82 )   # what the eye takes for white; by day something else ( city.gd )
func lin( c: Vector3 ) -> Color: c = c / lum_( c ) * WB; c /= lum_( c ); return Color( c.x, c.y, c.z ).linear_to_srgb()   # the engine turns it back
func tv( l: Dictionary ):
	var o = ClassDB.instantiate( "AreaLight3D" ); var z := v3( l.dir ); o.transform = Transform3D( Basis( v3( l.ux ), -z.cross( v3( l.ux ) ), -z ), v3( l.pos ) ); o.set_meta( "l", l ); o.name = "tv"; o.light_specular = 0.; o.light_color = lin( v3( l.color ) ); o.light_energy = l.lumen / 100. / ( PI * PI ) * lum_( v3( l.color ) ) * lum_( v3( l.color ) / lum_( v3( l.color ) ) * WB ); o.area_size = Vector2( l.shape[ 0 ], l.shape[ 1 ] ) * 2.; o.area_attenuation = 2.; o.area_range = 9.; o.shadow_enabled = false; add_child( o ); if l.lamp != null: lamps[ int( l.lamp ) ].lights.append( o )
func free_( lo: Vector3, hi: Vector3 ) -> Vector3:  # where a room is looked at from: right under a lamp the lamp would fill half of what is seen, and stand on every wall
	var m := ( lo + hi ) / 2. - Vector3( 0, .05, 0 ); var best := m; var bs := -1e9
	for i in 7:
		for k in 7:
			var c := Vector3( lerpf( lo.x, hi.x, .26 + .08 * i ), m.y, lerpf( lo.z, hi.z, .26 + .08 * k ) ); var near := 1.5
			for l in js.lights: var q := v3( l.pos ); if q.y > lo.y and q.y < hi.y and q.x > lo.x and q.x < hi.x and q.z > lo.z and q.z < hi.z: near = minf( near, c.distance_to( q ) )
			for o in js.col:   # nor from inside a cupboard
				var w_: Array = o.m; var r := c - Vector3( w_[ 9 ], w_[ 10 ], w_[ 11 ] ); var out := 0.
				for x in 3: out = maxf( out, absf( r.x * w_[ x * 3 ] + r.y * w_[ x * 3 + 1 ] + r.z * w_[ x * 3 + 2 ] ) - o.d[ x ] / 2. )
				if out < .3: near -= 2.; break
			var s := near - .22 * c.distance_to( m ); if s > bs: bs = s; best = c
	return best
func mirrors( size := 256 ):  # what each room looks like from its middle, for reflections
	for g in js.probes: var p := ReflectionProbe.new(); var lo := v3( g.lo ) - Vector3.ONE * .06; var hi := v3( g.hi ) + Vector3.ONE * .06; p.position = ( lo + hi ) / 2; p.size = hi - lo; p.origin_offset = free_( lo, hi ) - p.position if g.room != "roof" else Vector3( 4.5, lo.y + 1.7, 3. ) - p.position; p.box_projection = true; p.blend_distance = .05; p.cull_mask = 0xFFFFF & ~SOUL; p.interior = not ( g.room in [ "roof", "out" ] or js.name == "varen" ); p.ambient_mode = ReflectionProbe.AMBIENT_DISABLED; p.enable_shadows = false; p.max_distance = 30; p.set_meta( "room", g.room ); caught.append( p ); p.update_mode = ReflectionProbe.UPDATE_ONCE; p.reflection_mask = 0xFFFFF if not g.room in [ "out", "street", "bridge" ] else 0xFFFFD if lattice else 1; add_child( p )
static var fuses: Image; static var fuset: ImageTexture
static func fuse( i: int, k: float ):  # power of room number i for things that move
	if fuses == null: fuses = Image.create( 64, 1, false, Image.FORMAT_R8 ); fuses.fill( Color.WHITE ); fuset = ImageTexture.create_from_image( fuses ); RenderingServer.global_shader_parameter_set( "power", fuset.get_rid() )
	fuses.set_pixel( i, 0, Color( k, k, k ) ); fuset.update( fuses )
func lamp( room: String, k: float ):  # the room's own lamps, 0 .. 1
	lampon[ room ] = k
	for mi in rooms.get( room, [] ): mi.set_instance_shader_parameter( "own", k )
	for i in lamps.size():
		var m: Dictionary = lamps[ i ].m; if m.room != room or m.kind != "lamp": continue
		for l in lamps[ i ].lights: if not l.has_meta( "e" ): l.set_meta( "e", l.light_energy ); l.light_energy = l.get_meta( "e" ) * k; l.visible = k > .002
	if not all.is_empty(): fuse( all.names.find( room ) + 1, k )
	gleam( room, lerpf( .04, 1., k ) )
func where( p: Vector3 ) -> String:  # which room is that
	var best := ""; var bd := 1e9
	for g in js.probes: var lo := v3( g.lo ); var hi := v3( g.hi ); var d := ( ( lo - p ).max( p - hi ).max( Vector3.ZERO ) * Vector3( 1, .3, 1 ) ).length(); if d < bd: bd = d; best = g.room
	return best
func gleam( room: String, k: float ):  # the caught pictures do not know that the lamps went out
	for p in caught:
		if p.get_meta( "room" ) == room: p.intensity = k
func level( p: Vector3 ) -> float:  # light falling in at a point, in 100 lux : what a light meter would say
	var e := 0.; var here := ""
	for g in js.probes:
		var lo := v3( g.lo ) - Vector3.ONE * .1; var hi := v3( g.hi ) + Vector3.ONE * .1
		if p.x < lo.x or p.y < lo.y or p.z < lo.z or p.x > hi.x or p.y > hi.y or p.z > hi.z: continue
		here = g.room; var q := ( ( p - v3( g.lo ) ) / ( v3( g.hi ) - v3( g.lo ) ) ).clamp( Vector3.ZERO, Vector3.ONE ) * ( v3( g.n ) - Vector3.ONE ); var i := ( int( round( q.z ) ) * int( g.n[ 1 ] ) + int( round( q.y ) ) ) * int( g.n[ 0 ] ) + int( round( q.x ) )
		for c in 3: var o := int( g.c[ c ][ 0 ] ) + i * 8; e += ( b.decode_half( o ) * .2126 + b.decode_half( o + 2 ) * .7152 + b.decode_half( o + 4 ) * .0722 ) * ( .45 if c == 0 else 1. )
	e *= PI
	for l in js.lights: if l.kind == "key" and l.room == here and l.lumen > .05: e += l.lumen / 100. / ( 4 * PI ) / maxf( 1.2, v3( l.pos ).distance_squared_to( p ) ) * .5
	return e
var metered := 8.
func meter( c: Transform3D ) -> float:  # exposure: mean of what lies ahead; dark places stay darker than bright ones, as they do for the eye
	var s := 0.; var w := 0.
	for t in [ [ 0., 1. ], [ 1., 1.5 ], [ 2., 1.5 ], [ 3., 1. ] ]: var e := level( c.origin - c.basis.z * t[ 0 ] ); if e > 0.: s += log( maxf( e, 1e-4 ) ) * t[ 1 ]; w += t[ 1 ]
	if w <= 0.: return metered   # between two measured places: as it was a step ago
	metered = 1.25 * pow( exp( s / maxf( w, .01 ) ) + .004, -.80 ); return metered
static func soul( n: Node ):  # people come and go: they are not in the caught pictures of the rooms
	if n is VisualInstance3D and not n is Light3D: n.layers = SOUL
	for c in n.get_children(): soul( c )
func room_light( room := "" ) -> Dictionary:
	if room == "" and not all.is_empty(): return all
	var q: Dictionary = grids[ room ]; return { id = room, t = q.t, lo = q.lo, hi = q.hi, n = q.n }
func air( m: ShaderMaterial, names: Array ):  # sky light and lamp light of up to three lattices, for the mist
	for i in names.size():
		var g: Dictionary = {}
		for p in js.probes: if p.room == names[ i ]: g = p
		var nx := int( g.n[ 0 ] ); var ny := int( g.n[ 1 ] ); var nz := int( g.n[ 2 ] ); var a := cut( g.c[ 1 ] ); var c := cut( g.c[ 2 ] ); var o := PackedByteArray(); o.resize( a.size() )
		for k in nx * ny * nz:
			for j in 3: o.encode_half( k * 8 + j * 2, a.decode_half( k * 8 + j * 2 ) + c.decode_half( k * 8 + j * 2 ) )
			o.encode_half( k * 8 + 6, 1. )
		var im: Array[Image] = []; var s := nx * ny * 8
		for z in nz: im.append( Image.create_from_data( nx, ny, false, Image.FORMAT_RGBAH, o.slice( z * s, ( z + 1 ) * s ) ) )
		var x := ImageTexture3D.new(); x.create( Image.FORMAT_RGBAH, nx, ny, nz, false, im ); m.set_shader_parameter( "s%d" % i, grids[ names[ i ] ].t[ 0 ] ); m.set_shader_parameter( "l%d" % i, x ); m.set_shader_parameter( "lo%d" % i, v3( g.lo ) ); m.set_shader_parameter( "hi%d" % i, v3( g.hi ) ); m.set_shader_parameter( "n%d" % i, v3( g.n ) )
