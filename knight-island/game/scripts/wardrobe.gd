class_name Wardrobe
# Materials for everything a character wears or carries, and the springs that make cloth, hair and soft things move.
const DEEP := { armour = .0030, mail = .0040, leather = .0020, leather_dark = .0020, cloth = .0022, tabard = .0020, cape = .0020, gown = .0009, hose = .0020, boots = .0030, walnut = .0016, oak = .0022, ash = .0014, shield = .0045, pitch = .003 }  # metres a surface is worked in
static var cache := {}
static func t( n: String ) -> Texture2D: return load( "res://chars/%s.png" % n )
static func wear( key: String, c: String, n: String, p := {}, drape := false ) -> ShaderMaterial:
	if cache.has( key ): return cache[ key ]
	var m := ShaderMaterial.new(); m.resource_name = key; m.shader = load( "res://shaders/hose.gdshader" if key == "hose" else "res://shaders/mail.gdshader" if key == "mail" else "res://shaders/drape.gdshader" if drape else "res://shaders/wear.gdshader" ); m.set_shader_parameter( "tc", t( c + "_c" ) ); m.set_shader_parameter( "tn", t( n + "_n" ) ); m.set_shader_parameter( "td", t( str( p.get( "td", "steel" ) ) + "_n" ) )
	m.set_shader_parameter( "deep", DEEP.get( key, .0008 ) )
	for k: String in p:
		if k != "td": m.set_shader_parameter( k, p[ k ] )
	cache[ key ] = m; return m
static func strand( key: String, c: String, a: Color, b: Color, brow := false, flutter := 0. ) -> ShaderMaterial:
	if cache.has( key ): return cache[ key ]
	var m := ShaderMaterial.new(); m.shader = load( "res://shaders/hair_soft.gdshader" if RenderingServer.get_current_rendering_method() == "forward_plus" else "res://shaders/hair.gdshader" ); m.set_shader_parameter( "tc", t( c + "_c" ) ); m.set_shader_parameter( "tn", t( "hair_n" ) ); m.set_shader_parameter( "root_color", a ); m.set_shader_parameter( "tip_color", b ); m.set_shader_parameter( "grey", .5 if key == "knight_hair" else 0. ); m.set_shader_parameter( "flutter", flutter ); m.set_shader_parameter( "cut", .3 if brow else .34 ); cache[ key ] = m; return m
static func get_( who: String, n: String ) -> Material:
	n = n.get_slice( ".", 0 )
	match n:
		"armour": return wear( n, "armour", "armour", { metal = 1., detail = .16, detail_rep = 9., tint = Vector3( 1.06, 1.05, 1.04 ) } )
		"steel": return wear( n, "steel", "steel", { metal = 1., bump = .55, tint = Vector3( .62, .625, .64 ), rough_mul = 1.05 } )
		"gunmetal": return wear( n, "steel", "steel", { metal = 1., bump = .3, rep = Vector2( 2, 2 ), tint = Vector3( .20, .205, .22 ), rough_mul = 1.05 } )
		"steel_bright", "blade": return wear( "blade", "steel", "steel", { metal = 1., bump = .22, tint = Vector3( .92, .93, .95 ), rough_mul = .62 } )
		"brass", "brass_worn": return wear( "brass", "steel", "steel", { metal = 1., bump = .45, tint = Vector3( .95, .67, .30 ), rough_mul = .95 } )
		"mail": return wear( n, "mail", "mail", { metal = 1., weave = 1., tint = Vector3( .86, .86, .88 ), rough_mul = 1. } )
		"leather", "leather_dark": return wear( n, "leather", "leather", { tint = Vector3( .30, .29, .34 ) if n == "leather" else Vector3( .16, .16, .2 ), rough_mul = 1., bump = 1.2 } )
		"cloth": return wear( n, "cloth", "linen", { tint = Vector3( .21, .17, .14 ), bump = 2., cloth = 1., rep = Vector2( .8, .8 ) } )
		"tabard": return wear( n, "cloth", "linen", { bump = 2.2, tint = Vector3( .55, .06, .055 ) * .9, cloth = 1., rep = Vector2( 1.4, 1.4 ) }, true )
		"walnut": return wear( n, "walnut", "walnut", { tint = Vector3( .50, .27, .14 ), rough_mul = .62, bump = .6 } )
		"shield": return wear( n, "shield", "shield", {} )
		"oak": return wear( n, "walnut", "walnut", { tint = Vector3( .62, .42, .24 ), rough_add = .1 } )
		"ash": return wear( n, "walnut", "walnut", { tint = Vector3( .95, .70, .42 ), rough_mul = .9, rep = Vector2( 3, 1 ) } )
		"pitch": return wear( n, "linen", "linen", { tint = Vector3( .10, .075, .05 ), cloth = 1., rep = Vector2( 1.5, 2 ), bump = 2. } )
		"hull", "shell_red": return wear( "hull", "linen", "skin", { tint = Vector3( .75, .07, .05 ), rough_add = -.1 } )
		"cape": return wear( n, "cloth", "linen", { bump = 2.2, tint = Vector3( .55, .06, .055 ) * 1.1, cloth = 1., rep = Vector2( 2.2, 2.2 ), back = .35, has_hem = 1., flutter = 1. }, true )
		"gown": return wear( n, "gown", "gown", { cloth = 1., td = "linen", detail = .30, detail_rep = 16., back = .12, flutter = .8 }, true )
		"hose": return wear( n, "linen", "linen", { tint = Vector3( 1.9, 1.62, 1.22 ), cloth = 1., rep = Vector2( 1., 1. ) } )
		"boots": return wear( n, "boots", "boots", {} )
		"teeth": var m := ShaderMaterial.new(); m.shader = load( "res://shaders/teeth.gdshader" ); m.set_shader_parameter( "tc", t( "teeth_c" ) ); return m
		"bore": var b := StandardMaterial3D.new(); b.albedo_color = Color( .01, .01, .01 ); b.roughness = .9; return b
		"hair": return strand( who + "_hair", "hair", Color( .175, .12, .09 ), Color( .34, .24, .175 ), false, 1. ) if who == "wife" else strand( who + "_hair", "hair", Color( .135, .096, .072 ), Color( .27, .195, .14 ) )
		"fine": var b: ShaderMaterial = ( get_( who, "hair" ) as ShaderMaterial ).duplicate(); b.shader = load( "res://shaders/hair_fine.gdshader" ); b.render_priority = 1; return b
		"beard": var b := strand( who + "_beard", "hair", Color( .12, .082, .06 ), Color( .20, .135, .095 ) ); b.set_shader_parameter( "gloss", .30 ); b.set_shader_parameter( "grey", .8 if who == "knight" else 0. ); b.shader = load( "res://shaders/hair_fine.gdshader" ); return b
		"brows": var b := strand( who + "_brows", "hair", Color( .15, .105, .078 ), Color( .20, .14, .10 ) ); b.set_shader_parameter( "gloss", .18 ); b.shader = load( "res://shaders/hair_fine.gdshader" ); return b
		"brow", "lash":
			var bk := who + n
			if not cache.has( bk ): var m := ShaderMaterial.new(); m.shader = load( "res://shaders/lash.gdshader" ); m.set_shader_parameter( "tc", t( n + "_c" ) ); m.set_shader_parameter( "tint", ( Color( .13, .085, .06 ) if who == "knight" else Color( .10, .06, .04 ) ) if n == "brow" else Color( .03, .02, .015 ) ); m.set_shader_parameter( "amount", ( .42 if who == "knight" else .72 ) if n == "brow" else .9 ); m.render_priority = 1; cache[ bk ] = m
			return cache[ bk ]
		"skin":
			var k := who + "_skin"
			if not cache.has( k ): var m := ShaderMaterial.new(); m.shader = load( "res://shaders/skin.gdshader" ); m.set_shader_parameter( "tc", t( k + "_c" ) ); m.set_shader_parameter( "tn", t( k + "_n" ) ); m.set_shader_parameter( "td", t( "skin_n" ) ); m.set_shader_parameter( "fc", t( who + "_face_c" ) ); m.set_shader_parameter( "fn_", t( who + "_face_n" ) ); m.set_shader_parameter( "has_face", 1. ); m.set_shader_parameter( "tint", Vector3( .53, .445, .41 ) if who == "wife" else Vector3( .52, .43, .39 ) ); cache[ k ] = m
			return cache[ k ]
		"eye":
			var k := who + "_eye"
			if not cache.has( k ): var m := ShaderMaterial.new(); m.shader = load( "res://shaders/eye.gdshader" ); m.set_shader_parameter( "tc", t( k + "_c" ) ); m.set_shader_parameter( "iris", Vector3( .44, .50, .56 ) if who == "knight" else Vector3( .58, .52, .53 ) ); cache[ k ] = m
			return cache[ k ]
	push_warning( "no material " + n ); return Mats.house( n )
static func dress( root: Node, who: String ) -> Array[ MeshInstance3D ]:
	var out: Array[ MeshInstance3D ] = []
	for i: MeshInstance3D in root.find_children( "*", "MeshInstance3D", true, false ):
		for s in i.mesh.get_surface_count(): var m := i.mesh.surface_get_material( s ); i.set_surface_override_material( s, get_( who, "beard" if i.name.begins_with( "beard" ) else "brows" if i.name.begins_with( "brows" ) else "fine" if i.name.begins_with( "hairfine" ) else m.resource_name if m else "steel" ) )
		i.set_instance_shader_parameter( "soak", Vector4( 0, -99, 0, 0 ) ); out.append( i ); var hn := String( i.name ); var reach := 7. if RenderingServer.get_current_rendering_method() == "forward_plus" else 4.  # hair by hair near by, broader strips far away
		if hn.begins_with( "head" ) or hn.begins_with( "teeth" ) or hn.begins_with( "lash" ) or hn.begins_with( "eye" ): i.lod_bias = 8.
		if hn.begins_with( "hair" ) or hn.begins_with( "beard" ) or hn.begins_with( "brows" ): i.lod_bias = 12.
		if hn.begins_with( "hairfine" ): i.visibility_range_end = reach; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif hn.begins_with( "hair_" ): i.visibility_range_end = reach
		elif hn.begins_with( "hairfar" ): i.visibility_range_begin = reach
		elif hn.begins_with( "beard" ) or hn.begins_with( "brows" ): i.visibility_range_end = reach * 1.4; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return out
# ---- springs. Chains are bone runs name_0..name_n
static func capsule( sim: Node3D, bone: String, r: float, h: float, at := Vector3.ZERO, along := Vector3.UP ) -> void:
	var c := SpringBoneCollisionCapsule3D.new(); c.bone_name = bone; c.radius = r; c.height = h; c.position_offset = at; c.rotation_offset = Quaternion( Vector3.UP, along.normalized() ) if along.normalized().distance_to( Vector3.UP ) > .01 else Quaternion.IDENTITY; sim.add_child( c )
static func springs( sk: Skeleton3D, chains: Array, stiff: float, drag: float, grav: float, radius: float, center: Node3D ) -> SpringBoneSimulator3D:
	var s := SpringBoneSimulator3D.new(); sk.add_child( s ); s.setting_count = chains.size()
	for i in chains.size():
		s.set_center_from( i, SpringBoneSimulator3D.CENTER_FROM_NODE ); s.set_center_node( i, s.get_path_to( center ) )
		var c: String = chains[ i ]; var n := 0
		while sk.find_bone( "%s_%d" % [ c, n ] ) >= 0: n += 1
		s.set_root_bone_name( i, c + "_0" ); s.set_end_bone_name( i, "%s_%d" % [ c, n - 1 ] ); s.set_extend_end_bone( i, true ); s.set_end_bone_length( i, .12 ); s.set_stiffness( i, stiff ); s.set_drag( i, drag ); s.set_gravity( i, grav ); s.set_radius( i, radius ); s.set_enable_all_child_collisions( i, true )
	return s
