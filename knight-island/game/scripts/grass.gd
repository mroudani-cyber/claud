class_name Grass extends Node3D
# kinds in MORE: 1 stalk, 2 low leaf, 3 flower, 5 the same flowers with every petal modelled, 6 their shadow
# Blades, stalks with ears, low leaves and flowers near you; further out fewer and wider, as far as the eye can tell them apart.
#   size of tile, count per m², points along, out to, width, share kept at the far end, kind
const BLADES := [ [], [ [ 5., 180., 3, 9., .014, .55 ], [ 10., 44., 2, 34., .029, .42 ], [ 24., 7., 1, 90., .070, .45 ] ], [ [ 4., 370., 4, 9., .0120, .55 ], [ 10., 105., 2, 34., .024, .40 ], [ 24., 20., 1, 110., .064, .40 ], [ 48., 2.6, 1, 220., .16, .5 ] ], [ [ 4., 560., 5, 11., .0105, .55 ], [ 10., 160., 3, 42., .021, .40 ], [ 24., 30., 1, 140., .048, .36 ], [ 48., 4.4, 1, 340., .14, .45 ] ] ]
const MORE := [ [], [ [ 5., 14., 8, 16., .0040, .5, 1 ], [ 5., 80., 3, 8., .013, .5, 2 ], [ 5., 16., 14, 5., .001, .4, 5, 0., 20. ], [ 5., 16., 5, 5., .001, .4, 6, 0., 20. ], [ 5., 16., 5, 20., .001, .4, 3, 5., 20. ] ], [ [ 5., 26., 10, 26., .0036, .4, 1 ], [ 4., 170., 3, 12., .012, .5, 2 ], [ 5., 26., 14, 6., .001, .4, 5, 0., 30. ], [ 5., 26., 6, 6., .001, .4, 6, 0., 30. ], [ 5., 26., 6, 30., .001, .4, 3, 6., 30. ] ], [ [ 5., 36., 12, 38., .0034, .4, 1 ], [ 4., 260., 4, 16., .011, .5, 2 ], [ 5., 40., 14, 9., .001, .4, 5, 0., 42. ], [ 5., 40., 7, 9., .001, .4, 6, 0., 42. ], [ 5., 40., 7, 42., .001, .4, 3, 9., 42. ] ] ]
var shade_ := false; var q_ := {}; var rings: Array = []; static var end := 0.; static var cache := {}
func quality( q: Dictionary ) -> void:
	for c in get_children(): c.queue_free()
	q_ = q; rings.clear(); end = 0.; if q.grass <= 0: RenderingServer.global_shader_parameter_set( "grass_end", 0. ); return
	var far: float = clampf( float( q.get( "reach", 1. ) ), .5, 1.6 ); var r0 := 0.
	for d: Array in BLADES[ q.grass ]: var r1: float = d[ 3 ] * ( far if d[ 3 ] > 20. else 1. ); _ring( d, 0, r0, r1 ); r0 = r1
	end = r0; shade_ = q.shadow > 1; for d: Array in MORE[ q.grass ]: if d[ 6 ] != 6 or shade_: _ring( d, d[ 6 ], d[ 7 ] if d.size() > 7 else 0., d[ 3 ] * ( far if d[ 6 ] < 5 else 1. ) )
	RenderingServer.global_shader_parameter_set( "grass_end", end )
func _ring( d: Array, kind: int, r0: float, r1: float ) -> void:
	var m := ShaderMaterial.new(); m.shader = load( "res://shaders/grass.gdshader" ); m.set_shader_parameter( "kind", mini( kind, 3 ) ); m.set_shader_parameter( "rich", 1. if kind == 5 else 0. ); m.set_shader_parameter( "tile", d[ 0 ] ); m.set_shader_parameter( "range", Vector2( r0, r1 ) ); m.set_shader_parameter( "wide", d[ 4 ] ); m.set_shader_parameter( "edge", clampf( r1 * .22, 2., 40. ) ); m.set_shader_parameter( "stay", Vector4( r0, r1, d[ 5 ], 0 ) )
	if d.size() > 7: m.set_shader_parameter( "edge", 2. ); m.set_shader_parameter( "stay", Vector4( 0, d[ 8 ], d[ 5 ], 0 ) )  # both flower rings thin out alike, so one takes over from the other plant by plant
	var casts: bool = shade_ and ( kind == 0 and r0 < 1. and ( q_.tier > 2 or not Settings.phone() ) )
	var key := "%s|%s|%s|%s" % [ d[ 0 ], d[ 1 ], d[ 2 ], kind ]; if not cache.has( key ): var am := ArrayMesh.new(); am.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, Land.core.grass_tile( d[ 0 ], int( d[ 1 ] * d[ 0 ] * d[ 0 ] ), d[ 2 ], 3 if kind == 6 else kind ), [], {}, 0 ); cache[ key ] = am
	var mesh: ArrayMesh = cache[ key ]; var pad := clampf( r1 * .11, 1., 20. ); var R := int( ceil( ( r1 + pad ) / d[ 0 ] ) ); var T := []
	for j in range( -R, R + 1 ): for i in range( -R, R + 1 ):
		if Vector2( maxf( absf( i ) - 1., 0. ), maxf( absf( j ) - 1., 0. ) ).length() * d[ 0 ] > r1 + pad or Vector2( absf( i ) + 1., absf( j ) + 1. ).length() * d[ 0 ] < r0 - pad: continue
		var n := MeshInstance3D.new(); n.mesh = mesh; n.material_override = m; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if kind == 6 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON if casts else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.layers = Mirror.HIDE if kind > 0 or r0 < 20. or r0 > 100. else 1; add_child( n ); T.append( [ n, i, j ] )
	rings.append( { s = d[ 0 ], tiles = T, at = Vector2( 1e9, 0 ), kind = kind } )
func follow( e: Vector3 ) -> void:
	for r: Dictionary in rings:
		var c := Vector2( floorf( e.x / r.s ), floorf( e.z / r.s ) ); if c == r.at: continue
		r.at = c; var S: float = r.s; var P := PackedVector2Array(); for t: Array in r.tiles: P.append( Vector2( ( c.x + t[ 1 ] ) * S, ( c.y + t[ 2 ] ) * S ) )
		var B: PackedVector2Array = Land.core.tiles_at( P, S, mini( r.kind, 3 ) ); for i in r.tiles.size(): var n: MeshInstance3D = r.tiles[ i ][ 0 ]; var b := B[ i ]; n.visible = b.y > b.x; if n.visible: n.position = Vector3( P[ i ].x, 0, P[ i ].y ); n.custom_aabb = AABB( Vector3( -.9, b.x - .3, -.9 ), Vector3( S + 1.8, b.y - b.x + 2.4, S + 1.8 ) )
