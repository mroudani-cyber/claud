class_name Town extends Node3D
# The city over the water: Lower Manhattan as surveyed, twenty years after the last siren. Walls come ready from city_mesh.py; everything else is laid out here as the hero comes near.
const Z := -940.; const X0 := -1060.; const Z0 := -3250.; const W := 2048; const H := 2304
static var on := false; static var kinds: Image; static var info := {}
var wall_mat: ShaderMaterial; var street_mat: ShaderMaterial; var street: MeshInstance3D; var tiles: Array = []; var bodies := {}; var field := PackedFloat32Array(); var raw := PackedByteArray(); var sun_tex: ImageTexture; var sun_was := Vector3( 9, 9, 9 ); var job := -1; var job_im: Image; var tick := 0.; var keep: Array = []; var trees: Scatter; var ground_near := {}; var sharp := 0; var ivy: Ivy; var things: Things
static func pic( f: String ) -> Image: var i := Image.new(); i.load_png_from_buffer( FileAccess.get_file_as_bytes( f ) ); return i
static func maps() -> void:  # before anything asks how high the ground is
	if on or not FileAccess.file_exists( "res://city/city.json" ): return
	info = JSON.parse_string( FileAccess.get_file_as_string( "res://city/city.json" ) ); var h := pic( "res://city/town_h.png" ); var v := pic( "res://city/town_veg.png" ); var t := pic( "res://city/town_top.png" ); kinds = pic( "res://city/town_kind.png" ); h.convert( Image.FORMAT_RGBA8 ); v.convert( Image.FORMAT_RGBA8 ); t.convert( Image.FORMAT_RGBA8 )
	Land.core.town_set( h.get_data(), W, H, X0, Z0, v.get_data(), t.get_data(), 4 ); var g := RenderingServer; for a: Array in [ [ "town_h", h ], [ "town_veg", v ], [ "town_sky", pic( "res://city/town_sky.png" ) ], [ "town_kind", kinds ] ]: var x := ImageTexture.create_from_image( a[ 1 ] ); hold.append( x ); g.global_shader_parameter_set( a[ 0 ], x )
	var tt := ImageTexture.create_from_image( Land.core.town_tops() ); hold.append( tt ); g.global_shader_parameter_set( "town_top", tt ); skyline = pic( "res://city/town_sky.png" ); skyline.convert( Image.FORMAT_RGBA8 ); Land.core.town_sky_set( skyline.get_data(), skyline.get_width(), skyline.get_height() ); DirAccess.make_dir_recursive_absolute( "user://scans" ); var ck := Scans.cracks( Settings.q.tier ); hold.append( ck ); g.global_shader_parameter_set( "town_crack", ck ); on = true
static var hold: Array = []; static var skyline: Image
static func open_at( p: Vector3 ) -> float: return lerpf( 1., skyline.get_pixel( clampi( int( ( p.x - X0 ) / 4. ), 0, 511 ), clampi( int( ( p.z - Z0 ) / 4. ), 0, 575 ) ).r, smoothstep( 60., 20., p.y ) ) if on and p.z < Z else 1.
static func inside( p: Vector3 ) -> bool: return on and p.z < Z
static func surface( x: float, z: float ) -> String:
	var y: float = Land.core.town_height( x, z ); if y < -.05: return "water"
	var c := kinds.get_pixel( clampi( int( ( x - X0 ) / 2. ), 0, W / 2 - 1 ), clampi( int( ( z - Z0 ) / 2. ), 0, H / 2 - 1 ) ); return "leaves" if c.g > .7 else "soil" if c.g > .45 else "stone"
func build( q: Dictionary, say: Callable = Callable() ) -> void:
	if not on: return
	var b := FileAccess.get_file_as_bytes( "res://city/walls.bin" ); raw = b.slice( 8 ).decompress( int( info.size ), FileAccess.COMPRESSION_DEFLATE )
	var hb := FileAccess.get_file_as_bytes( "res://city/houses.bin" ); var n := int( info.houses ); var rows := ceili( n / 256. ); var px := PackedFloat32Array(); px.resize( 256 * rows * 6 * 4 ); var src := hb.to_float32_array()
	for i in n: for t in 6: for c in 4: px[ ( ( i / 256 * 6 + t ) * 256 + i % 256 ) * 4 + c ] = src[ i * 24 + t * 4 + c ]
	var houses := ImageTexture.create_from_image( Image.create_from_data( 256, rows * 6, false, Image.FORMAT_RGBAF, px.to_byte_array() ) ); keep.append( houses )
	wall_mat = ShaderMaterial.new(); wall_mat.shader = load( "res://shaders/facade.gdshader" ); street_mat = ShaderMaterial.new(); street_mat.shader = load( "res://shaders/street.gdshader" )
	sharp = Scans.edge( q.tier ); var sc: Array = await Scans.arrays( q.tier, func( f: float ) -> void: if say.is_valid(): await say.call( f * .5 ) )
	for m: ShaderMaterial in [ wall_mat, street_mat ]: m.set_shader_parameter( "colors", sc[ 0 ] ); m.set_shader_parameter( "normals", sc[ 1 ] )
	wall_mat.set_shader_parameter( "houses", houses ); wall_mat.set_shader_parameter( "signs", load( "res://city/signs.png" ) ); wall_mat.set_shader_parameter( "spray", load( "res://city/spray.webp" ) )
	var i := 0
	for t: Dictionary in info.tiles:
		var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = part( t.v ).to_vector3_array(); A[ Mesh.ARRAY_NORMAL ] = part( t.nn ).to_vector3_array(); A[ Mesh.ARRAY_TEX_UV ] = part( t.uv ).to_vector2_array(); A[ Mesh.ARRAY_TEX_UV2 ] = part( t.uv2 ).to_vector2_array(); A[ Mesh.ARRAY_INDEX ] = part( t.i ).to_int32_array()
		var m := ArrayMesh.new(); m.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A ); m.surface_set_material( 0, wall_mat ); var o := MeshInstance3D.new(); o.mesh = m; o.position = Vector3( t.at[ 0 ], 0, t.at[ 1 ] ); add_child( o ); tiles.append( [ o, t, Vector2( t.at[ 0 ], t.at[ 1 ] ) ] ); i += 1
		if say.is_valid() and i % 30 == 0: await say.call( .5 + .15 * float( i ) / info.tiles.size() )
	ivy = Ivy.new(); add_child( ivy ); ivy.build( self, src, q.tier ); things = Things.new(); add_child( things ); await things.build( q, func( f: float ) -> void: if say.is_valid(): await say.call( .65 + .35 * f ) ); field = Land.core.town_field(); street = MeshInstance3D.new(); street.material_override = street_mat; street.custom_aabb = AABB( Vector3( -5000, -80, -5000 ), Vector3( 10000, 200, 10000 ) ); street.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child( street ); shade( Vector3( .3, .8, .5 ) ); quality( q )
func part( a: Array ) -> PackedByteArray: return raw.slice( int( a[ 0 ] ), int( a[ 0 ] ) + int( a[ 1 ] ) )
func quality( q: Dictionary ) -> void:
	if not on or street == null: return
	things.quality( q ); street.mesh = Game.me.land.net( [ .5, .32, .25, .20 ][ q.tier ], [ 32, 40, 64, 80 ][ q.tier ], 9, false ) if Game.me and Game.me.land else null; for m: ShaderMaterial in [ wall_mat, street_mat ]: m.set_shader_parameter( "full", 1. if q.tier > 0 else 0. ); m.set_shader_parameter( "march", [ 0, 6, 14, 18 ][ q.tier ] )
func shade( sun: Vector3 ) -> void: _shade( sun ); _shown( sun )
func _shade( sun: Vector3 ) -> void: job_im = Land.core.town_shade( sun )
func _shown( sun: Vector3 ) -> void:
	if sun_tex == null: sun_tex = ImageTexture.create_from_image( job_im ); RenderingServer.global_shader_parameter_set( "town_sun", sun_tex )
	else: sun_tex.update( job_im )
	sun_was = sun
var asked := Vector3.ZERO
func follow( eye: Vector3, hero: Vector3, sun: Vector3, dt: float ) -> void:
	if not on or street == null: return
	street.position = Vector3( snappedf( eye.x, 4. ), 0, snappedf( eye.z, 4. ) ); tick -= dt
	if job >= 0:
		if WorkerThreadPool.is_task_completed( job ): WorkerThreadPool.wait_for_task_completion( job ); job = -1; _shown( asked )
	elif sun.distance_to( sun_was ) > .004: asked = sun; job = WorkerThreadPool.add_task( _shade.bind( sun ) )
	ivy.follow( eye ); things.follow( eye, hero, dt ); if tick > 0.: return
	tick = .3; solids( hero )
func solids( p: Vector3, r := 70. ) -> void:  # what can be touched exists only round the hero
	var want := {}
	if p.z < Z + 150.:
		for a: Array in tiles: if absf( p.x - a[ 2 ].x ) < 64. + r and absf( p.z - a[ 2 ].y ) < 64. + r: want[ a[ 0 ] ] = a
		var i0 := floori( ( p.x - r - X0 ) / 128. ); var j0 := floori( ( p.z - r - Z0 ) / 128. ); for j in range( j0, floori( ( p.z + r - Z0 ) / 128. ) + 1 ): for i in range( i0, floori( ( p.x + r - X0 ) / 128. ) + 1 ): if i >= 0 and j >= 0 and i < W / 128 and j < H / 128: want[ Vector2i( i, j ) ] = null
	for k: Variant in bodies.keys(): if not want.has( k ): bodies[ k ].queue_free(); bodies.erase( k )
	for k: Variant in want:
		if bodies.has( k ): continue
		var b := StaticBody3D.new(); b.collision_layer = 1; var c := CollisionShape3D.new(); b.add_child( c )
		if k is Vector2i:
			var d := PackedFloat32Array(); for j in 129: var o: int = mini( k.y * 128 + j, H - 1 ) * W + k.x * 128; d.append_array( field.slice( o, o + 128 ) ); d.append( field[ o + ( 128 if k.x < W / 128 - 1 else 127 ) ] )
			var s := HeightMapShape3D.new(); s.map_width = 129; s.map_depth = 129; s.map_data = d; c.shape = s; b.position = Vector3( X0 + k.x * 128. + 64.5, 0, Z0 + k.y * 128. + 64.5 ); b.set_meta( "mat", "ground" )
		else: var s := ConcavePolygonShape3D.new(); s.set_faces( part( want[ k ][ 1 ].hard ).to_vector3_array() ); s.backface_collision = true; c.shape = s; b.position = k.position; b.set_meta( "mat", "Stone" )
		add_child( b ); bodies[ k ] = b
func _exit_tree() -> void: if job >= 0: WorkerThreadPool.wait_for_task_completion( job )
