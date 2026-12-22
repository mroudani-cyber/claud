class_name Mats
# One material per scan, shared by everything that wears it.
const LEAF := { "fir_tree_01_twig": [ Vector3( .78, .88, .62 ), .32, 1., 0. ], "fir_sapling_medium_twigs": [ Vector3( .78, .9, .62 ), .34, 1., 0. ], "jacaranda_tree_leaves": [ Vector3( .50, .66, .30 ), .42, 1., 0. ], "tree_small_02_leaves": [ Vector3( .62, .74, .42 ), .42, 1., 0. ], "spray_a": [ Vector3( .74, .86, .50 ), .42, 1., 0. ], "spray_b": [ Vector3( .56, .70, .34 ), .42, 1., 0. ], "shrub_02": [ Vector3( 1.1, 1.15, .85 ), .7, 1., .7 ], "fern_02": [ Vector3( .74, .86, .5 ), .5, 1., .6 ], "grass_medium_01": [ Vector3( .60, .96, .40 ), .5, 1.2, .5 ], "grass_medium_02": [ Vector3( .72, .92, .42 ), .5, 1.2, .5 ], "dandelion_01": [ Vector3( 1.1, 1.1, 1. ), .8, 1., .4 ], "celandine_01": [ Vector3( 1.1, 1.1, 1. ), .8, 1., .4 ], "flower_gazania": [ Vector3( 1.1, 1.1, 1. ), .8, 1., .4 ], "flower_ursinia": [ Vector3( 1.1, 1.1, 1. ), .8, 1., .4 ], "periwinkle_plant": [ Vector3( .84, 1.12, 1.05 ), .8, 1., .4 ], "nettle_plant": [ Vector3( .60, 1.12, .62 ), .8, 1., .5 ], "weed_plant_02": [ Vector3( 1., 1.1, .8 ), .8, 1., .5 ], "searsia_lucida": [ Vector3.ONE, .7, 1., .6 ], "searsia_lucida_leaves": [ Vector3.ONE, .7, 1., .6 ], "wild_rooibos_bush_leaves": [ Vector3( .66, 1.02, .55 ), .7, 1., .5 ], "wild_rooibos_bush": [ Vector3( .76, 1.0, .62 ), .7, 1., .5 ] }
const SOLID := { "rock_moss_set_01": [ Vector3( .8, .8, .78 ), .35, .55 ], "rock_moss_set_02": [ Vector3( .75, .75, .72 ), .4, .3 ], "namaqualand_boulder_04": [ Vector3( .72, .72, .72 ), .65, .55 ], "namaqualand_boulder_05": [ Vector3( .75, .75, .75 ), .6, .4 ], "coast_rocks_05": [ Vector3( .8, .8, .8 ), .4, .1 ], "coastal_cliff_02": [ Vector3( .85, .85, .85 ), .4, .3 ], "coast_land_rocks_04": [ Vector3( .85, .85, .85 ), .4, .3 ], "tree_stump_01": [ Vector3( .85, .85, .85 ), 0., .45 ], "tree_stump_02": [ Vector3( .85, .85, .85 ), 0., .45 ], "dead_tree_trunk_02": [ Vector3( .8, .8, .8 ), 0., .6 ] }
const BUILD := { "temple_stone": [ 0, 2.2, Vector3( .92, .90, .82 ), .75, .7, 1 ], "fieldstone": [ 1, 1.9, Vector3( .95, .93, .88 ), .45, .6, -1 ], "plaster": [ 2, 2.6, Vector3( 1.12, 1.08, .98 ), .12, .8, -1 ], "wood": [ 3, 1.3, Vector3( .85, .78, .70 ), .10, .5, -1 ], "tile": [ 4, .9, Vector3( .95, .86, .78 ), .40, .3, -1 ], "bark": [ 5, .8, Vector3( .9, .9, .9 ), .2, .2, -1 ], "bark2": [ 5, .8, Vector3( .9, .9, .9 ), .2, .2, -1 ] }
const DEEP := { "bark_pine": .045, "bark_broad": .038, "bark_small": .024, "rock_moss_set_01": .06, "rock_moss_set_02": .05, "namaqualand_boulder_04": .07, "namaqualand_boulder_05": .07, "coast_rocks_05": .07, "coastal_cliff_02": .12, "coast_land_rocks_04": .09, "dead_tree_trunk": .03, "dead_tree_trunk_02": .03, "tree_stump_01": .035, "tree_stump_02": .035, "root_cluster_01": .03, "stone_fire_pit": .025, "boat_wood": .007, "sand_rocks_small_01": .015, "bark_debris_01": .008, "wicker_basket_01": .010, "lion_head": .012, "marble_bust_01": .003 }  # metres of relief; the rest: 6 mm
const GRAIN := { "coastal_cliff_02": Vector4( 1., 1.6, 5, 5.2 ), "coast_land_rocks_04": Vector4( .8, 1.3, 5, 3.4 ), "coast_rocks_05": Vector4( .7, 1.1, 5, 0 ), "namaqualand_boulder_04": Vector4( .7, 1.0, 5, 0 ), "namaqualand_boulder_05": Vector4( .7, .9, 5, 0 ), "rock_moss_set_01": Vector4( .8, 1.0, 5, 0 ), "rock_moss_set_02": Vector4( .7, .7, 5, 0 ) }  # strength, metres, scan, wider one
static var cache := {}
static var inst := {}
static func base( n: String ) -> String: return RegEx.create_from_string( "([._]\\d{3})+$" ).sub( n, "" ) if RegEx.create_from_string( "[._]00\\d$" ).search( n ) else n
static func tex( n: String ) -> Texture2D: return load( "res://tex/%s.png" % n ) if ResourceLoader.exists( "res://tex/%s.png" % n ) else null
static func scan( name: String, r: Vector2, single := false ) -> ShaderMaterial:
	var n := base( name ).to_lower().replace( ".", "_" ); var k := "%s|%s|%s" % [ n, r, single ]; if cache.has( k ): return cache[ k ]
	if tex( n + "_c" ) == null and n.ends_with( "_glass" ): n = n
	var m := ShaderMaterial.new(); var leaf := LEAF.has( n ); m.shader = load( "res://shaders/leaf.gdshader" if leaf else "res://shaders/solid.gdshader" ); m.resource_name = n; var c := tex( n + "_c" ); if c == null: push_warning( "no scan for " + n )
	m.set_shader_parameter( "tc", c ); m.set_shader_parameter( "tn", tex( n + "_n" ) ); m.set_shader_parameter( "range", r )
	if leaf:
		var L: Array = LEAF[ n ]
		if n in [ "spray_a", "spray_b" ]: m.set_shader_parameter( "fill", .05 ); m.set_shader_parameter( "cut", .5 )
		if n in [ "spray_a", "spray_b", "fir_tree_01_twig", "fir_sapling_medium_twigs" ]: m.set_shader_parameter( "thin", 1. )
		m.set_shader_parameter( "tint", L[ 0 ] ); m.set_shader_parameter( "back", L[ 1 ] ); m.set_shader_parameter( "stiff", L[ 2 ] ); m.set_shader_parameter( "touch", L[ 3 ] )
	else:
		var tree := "bark" in n or "trunk" in n or "branches" in n or "twigs" in n; tree = tree and not "dead_tree" in n and not "debris" in n and not "dry_" in n
		if SOLID.has( n ): var L: Array = SOLID[ n ]; m.set_shader_parameter( "tint", L[ 0 ] ); m.set_shader_parameter( "gray", L[ 1 ] ); m.set_shader_parameter( "moss", L[ 2 ] )
		if tree: m.set_shader_parameter( "stiff", 1. ); m.set_shader_parameter( "has_col", 1. ); m.set_shader_parameter( "tint", { bark_pine = Vector3( .72, .70, .70 ), bark_broad = Vector3( .85, .82, .84 ), bark_small = Vector3( .70, .64, .58 ) }.get( n, Vector3( .8, .78, .74 ) ) ); m.set_shader_parameter( "moss", .30 if n in [ "bark_pine", "bark_broad" ] else .16 )
		m.set_shader_parameter( "loose", 1. if single else 0. )
		if GRAIN.has( n ): m.set_shader_parameter( "gc", load( "res://land/ground_color.webp" ) ); m.set_shader_parameter( "gn", load( "res://land/ground_normal.webp" ) ); m.set_shader_parameter( "grain", GRAIN[ n ] )
		m.set_shader_parameter( "deep", DEEP.get( n, .006 ) )
	cache[ k ] = m; return m
static func house( name: String, local := false ) -> Material:
	var n := base( name ); var k := "h|%s|%s" % [ n, local ]; if cache.has( k ): return cache[ k ]
	if BUILD.has( n ):
		var L: Array = BUILD[ n ]; var m := ShaderMaterial.new(); m.shader = load( "res://shaders/build.gdshader" ); m.set_shader_parameter( "colors", load( "res://land/build_color.webp" ) ); m.set_shader_parameter( "normals", load( "res://land/build_normal.webp" ) )
		for q: Array in [ [ "layer", float( L[ 0 ] ) ], [ "size", L[ 1 ] ], [ "tint", L[ 2 ] ], [ "moss", L[ 3 ] ], [ "grime", L[ 4 ] ], [ "second", float( L[ 5 ] ) ], [ "local", local ], [ "deep", { temple_stone = .055, fieldstone = .10, plaster = .022, wood = .022, tile = .055, bark = .035, bark2 = .035 }[ n ] ] ]: m.set_shader_parameter( q[ 0 ], q[ 1 ] )
		cache[ k ] = m; return m
	if n in [ "ivy", "pad", "petal" ]:
		var m := ShaderMaterial.new(); m.shader = load( "res://shaders/small.gdshader" ); m.set_shader_parameter( "kind", { ivy = 0, pad = 1, petal = 2 }[ n ] ); cache[ k ] = m; return m
	if n == "glass": cache[ k ] = pane( Vector3( .84, .93, .88 ), 1. ); return cache[ k ]
	var s := StandardMaterial3D.new(); s.roughness = .7
	match n:
		"iron": s.albedo_color = Color( .06, .058, .055 ); s.metallic = .85; s.roughness = .52
		"rope": s.albedo_color = Color( .42, .34, .22 ); s.roughness = .95
		"canvas": s.albedo_color = Color( .55, .49, .38 ); s.roughness = .92; s.cull_mode = BaseMaterial3D.CULL_DISABLED; s.backlight_enabled = true; s.backlight = Color( .28, .22, .13 )
	cache[ k ] = s; return s
static func pane( tint: Vector3, warp: float, size := .16 ) -> ShaderMaterial:  # blown glass: bends what is behind it and mirrors what is before it
	var m := ShaderMaterial.new(); m.shader = load( "res://shaders/glass.gdshader" ); m.set_shader_parameter( "tint", tint ); m.set_shader_parameter( "warp", warp ); m.set_shader_parameter( "size", size ); return m
