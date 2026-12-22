class_name Ivy extends Node3D
# Sprays of modelled ivy leaves on the walls round the eye. IslandCore finds the places by the facade's own rule.
var sets: Array[ MultiMeshInstance3D ] = []; var mat: ShaderMaterial; var was := Vector3( 9e9, 0, 0 ); var town: Town; var reach := 30.; var houses := PackedFloat32Array()
const HALF := [ [ 0., 0. ], [ .20, -.24 ], [ .44, -.24 ], [ .58, -.06 ], [ .50, .14 ], [ .66, .30 ], [ .70, .48 ], [ .46, .56 ], [ .34, .74 ], [ .19, 1.0 ], [ 0., 1.18 ] ]
static func spray( seed_: int, leaves: int, size: float ) -> ArrayMesh:
	var r := RandomNumberGenerator.new(); r.seed = seed_; var st := SurfaceTool.new(); st.begin( Mesh.PRIMITIVE_TRIANGLES ); var base := 0
	for i in leaves:
		var a := r.randf() * TAU; var q := sqrt( r.randf() ) * .52; var deep := r.randf(); var at := Vector3( cos( a ) * q, sin( a ) * q, .02 + deep * .17 * ( 1.1 - q ) ); var s := size * r.randf_range( .042, .105 ) * ( 1.15 - .3 * deep ); var tw := Vector2( r.randf(), r.randf() )
		var b := Basis.from_euler( Vector3( deg_to_rad( r.randfn( -34., 20. ) ), deg_to_rad( r.randfn( 0., 26. ) ), PI + r.randfn( 0., .75 ) ), EULER_ORDER_ZYX )
		for side: float in [ 1., -1. ]:
			var c0 := base
			for k in HALF.size() + 1:
				var x: float = 0. if k == 0 else HALF[ k - 1 ][ 0 ] * side; var y: float = .38 if k == 0 else HALF[ k - 1 ][ 1 ]; var z := .13 * absf( x ) - .24 * ( x * x + y * y ) * ( .6 + tw.x ); var n := Vector3( -.13 * signf( x if k > 0 else side * .4 ) + .48 * x * ( .6 + tw.x ), .48 * y * ( .6 + tw.x ), 1. ).normalized()
				st.set_normal( b * n ); st.set_uv( Vector2( x, y ) ); st.set_uv2( tw ); st.set_color( Color( maxf( y, 0. ) * .8, 0, 0, clampf( .25 + deep * .85, 0., 1. ) ) ); st.add_vertex( at + b * Vector3( x, y, z ) * s ); base += 1
			for k in HALF.size() - 1: if side > 0.: st.add_index( c0 ); st.add_index( c0 + k + 1 ); st.add_index( c0 + k + 2 )
			else: st.add_index( c0 ); st.add_index( c0 + k + 2 ); st.add_index( c0 + k + 1 )
	return st.commit()
func build( t: Town, h: PackedFloat32Array, tier: int ) -> void:
	town = t; houses = h; mat = ShaderMaterial.new(); mat.shader = load( "res://shaders/ivy.gdshader" )
	for i in 3:
		var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_custom_data = true; m.mesh = spray( 5 + i, [ 26, 48, 80, 110 ][ tier ], 1.25 ); var o := MultiMeshInstance3D.new(); o.multimesh = m; o.material_override = mat; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if tier > 1 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; o.custom_aabb = AABB( Vector3( -4000, -80, -4000 ), Vector3( 8000, 800, 8000 ) ); add_child( o ); sets.append( o )
	reach = [ 14., 22., 30., 40. ][ tier ]; mat.set_shader_parameter( "reach", reach )
func follow( eye: Vector3 ) -> void:
	if eye.distance_to( was ) < 3.: return
	was = eye; var all := PackedFloat32Array()
	if eye.z < Town.Z + 60.:
		for a: Array in town.tiles:
			if absf( eye.x - a[ 2 ].x ) > 64. + reach or absf( eye.z - a[ 2 ].y ) > 64. + reach: continue
			var t: Dictionary = a[ 1 ]; all.append_array( Land.core.ivy_spots( town.part( t.v ).to_vector3_array(), town.part( t.uv ).to_vector2_array(), town.part( t.uv2 ).to_vector2_array(), town.part( t.i ).to_int32_array(), houses, a[ 0 ].position, eye, reach + 3., .40 ) )
	var n := all.size() / 16; for i in 3:
		var c := ( n + 2 - i ) / 3; var b := PackedFloat32Array(); for k in c: var o := ( k * 3 + i ) * 16; b.append_array( all.slice( o, o + 16 ) )
		var m := sets[ i ].multimesh; if m.instance_count < c: m.instance_count = nearest_po2( c + 64 )
		m.visible_instance_count = c; if c > 0: b.resize( m.instance_count * 16 ); m.buffer = b
