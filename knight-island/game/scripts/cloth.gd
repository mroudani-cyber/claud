class_name Cloth extends RefCounted
# A piece of clothing that is real cloth: the core moves every corner of its mesh (native/ext.cpp cloth_*), and this draws the result in place of the skinned one.
var id := -1; var mi: MeshInstance3D; var mesh := ArrayMesh.new(); var arr := []; var sk: Skeleton3D; var binds: Array = []; var skins_: Array = []; var mat: Material
func _init( s: Skeleton3D, src: MeshInstance3D, pin: Callable, bend := .15 ) -> void:
	sk = s; arr = src.mesh.surface_get_arrays( 0 ); var V: PackedVector3Array = arr[ Mesh.ARRAY_VERTEX ]; var B: PackedInt32Array = arr[ Mesh.ARRAY_BONES ]; var W: PackedFloat32Array = arr[ Mesh.ARRAY_WEIGHTS ]; var per := B.size() / V.size(); var P := PackedFloat32Array(); P.resize( V.size() ); var used := {}
	for i in src.skin.get_bind_count():
		var n := src.skin.get_bind_name( i ); var b := sk.find_bone( n ) if n != &"" else src.skin.get_bind_bone( i ); binds.append( [ i, b, src.skin.get_bind_pose( i ), sk.get_bone_name( b ) ] ); skins_.append( Transform3D() )
	for i in V.size():
		var w := {}
		for j in per: if W[ i * per + j ] > .001: used[ B[ i * per + j ] ] = true; w[ binds[ B[ i * per + j ] ][ 3 ] ] = W[ i * per + j ]
		P[ i ] = 1. if pin.call( V[ i ], w ) else 0.
	binds = binds.filter( func( q: Array ) -> bool: return used.has( q[ 0 ] ) ); id = Land.core.cloth_new( V, arr[ Mesh.ARRAY_INDEX ], B, W, arr[ Mesh.ARRAY_TEX_UV ], P, arr[ Mesh.ARRAY_NORMAL ], bend )
	mat = src.get_active_material( 0 ); if mat is ShaderMaterial: ( mat as ShaderMaterial ).set_shader_parameter( "flutter", 0. )  # it has a wind of its own now
	mi = MeshInstance3D.new(); mi.name = "cloth_" + src.name; mi.mesh = mesh; mi.layers = src.layers; mi.cast_shadow = src.cast_shadow; sk.add_child( mi ); src.visible = false; src.set_meta( "cloth", true )
	arr[ Mesh.ARRAY_BONES ] = null; arr[ Mesh.ARRAY_WEIGHTS ] = null; for i in arr.size(): if i in [ Mesh.ARRAY_CUSTOM0, Mesh.ARRAY_CUSTOM1, Mesh.ARRAY_CUSTOM2, Mesh.ARRAY_CUSTOM3, Mesh.ARRAY_TEX_UV2 ]: arr[ i ] = null
func step( wind: Vector3, move: Vector3, weight: float, thick: float, mask: int, off: float, caps: PackedFloat32Array, carry: float, floor_: float, dt: float ) -> void:
	for q: Array in binds: skins_[ q[ 0 ] ] = sk.get_bone_global_pose( q[ 1 ] ) * ( q[ 2 ] as Transform3D )
	var r: Array = Land.core.cloth_step( id, sk.global_transform, skins_, wind, move, weight, thick, mask, off, caps, carry, floor_, dt ); arr[ Mesh.ARRAY_VERTEX ] = r[ 0 ]; arr[ Mesh.ARRAY_NORMAL ] = r[ 1 ]; arr[ Mesh.ARRAY_TANGENT ] = r[ 2 ]
	mesh.clear_surfaces(); mesh.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, arr ); mi.set_surface_override_material( 0, mat )
