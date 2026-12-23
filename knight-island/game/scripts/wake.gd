class_name Wake extends MeshInstance3D
# The trail a fast hull leaves: laid down behind it point by point, widening and riding the waves that pass under it
const LIFE := 16.; const MOST := 44; const AX := [ -1., -.84, -.5, -.18, .18, .5, .84, 1. ]
var P: Array = []; var last := Vector3( 1e9, 0, 0 ); var along := 0.; var im := ImmediateMesh.new(); var half := 1.
func _init( w: float ) -> void:
	half = w; mesh = im; cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; top_level = true; extra_cull_margin = 200.; sorting_offset = 4.; var m := ShaderMaterial.new(); m.shader = load( "res://shaders/wake.gdshader" ); m.set_shader_parameter( "foam_tex", load( "res://fx/foam.png" ) ); m.render_priority = 2; material_override = m
func step( at: Vector3, f: Vector3, v: float, on_water: bool, dt: float ) -> void:
	for q: Dictionary in P: q.t += dt
	while P and P[ 0 ].t > LIFE: P.pop_front()
	var d := Vector2( at.x - last.x, at.z - last.z ).length()
	if d > 60.: P.clear()
	if d > maxf( .7, v * .16 ) and absf( v ) > 1.2: along += d if d < 60. else 0.; last = at; P.append( { p = at, r = Vector3( f.z, 0, -f.x ), t = 0., k = clampf( ( absf( v ) - 1.2 ) / 6., .12, 1. ) if on_water else 0., u = along, v = absf( v ) } ); if P.size() > MOST: P.pop_front()
	im.clear_surfaces(); if P.size() < 2: visible = false; return
	visible = true; var rows: Array = []; var L := P.duplicate(); if absf( v ) > 1.2: L.append( { p = at, r = Vector3( f.z, 0, -f.x ), t = 0., k = clampf( ( absf( v ) - 1.2 ) / 6., .12, 1. ) if on_water else 0., u = along + d, v = absf( v ) } )
	for q: Dictionary in L:
		var w: float = half + q.v * q.t * .19 / ( 1. + q.t * .16 ); var row := PackedVector3Array(); for x: float in AX: var c: Vector3 = q.p + q.r * x * w; c.y = Land.calm( c.x, c.z ) + .015; row.append( c )
		rows.append( row )
	im.surface_begin( Mesh.PRIMITIVE_TRIANGLES )
	for i in L.size() - 1:
		for j in AX.size() - 1:
			for e: Array in [ [ i, j ], [ i + 1, j ], [ i + 1, j + 1 ], [ i, j ], [ i + 1, j + 1 ], [ i, j + 1 ] ]: var q: Dictionary = L[ e[ 0 ] ]; im.surface_set_color( Color( q.k * ( 1. if e[ 0 ] > 0 else 0. ), q.t / LIFE, 0 ) ); im.surface_set_normal( Vector3.UP ); im.surface_set_uv( Vector2( AX[ e[ 1 ] ], q.u ) ); im.surface_add_vertex( rows[ e[ 0 ] ][ e[ 1 ] ] )
	im.surface_end()
