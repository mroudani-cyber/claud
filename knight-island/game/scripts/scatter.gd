class_name Scatter extends Node3D
# Trees, undergrowth, flowers, rocks: streamed in 40 m cells around the eye, each with its own reach. Trees have near mesh, far mesh and photographs.
const REACH := { fern = 34., shrub = 75., dandelion = 26., celandine = 26., gazania = 28., periwinkle = 26., ursinia = 28., tuft = 30., tuft2 = 28., nettle = 40., weed = 32., searsia = 60., rooibos = 60., stone = 48., shell = 22., branch = 34., bark = 26., mossrock = 260., boulder = 700., coastrock = 700., log = 130., stump = 110., stump2 = 110., driftwood = 140. }
const TWO := { shrub = 15. }  # modelled down to the twigs this near, simpler beyond
const TREE := { fir = [ "fir_a", "fir_b", "fir_c" ], broad = [ "broad", "broad2" ], small = [ "small", "small2" ], sap = [ "sap_a", "sap_b", "sap_c" ] }
const SHADOW := [ "shrub", "mossrock", "boulder", "coastrock", "log", "stump", "stump2", "driftwood", "searsia", "rooibos", "fern" ]
const LOOSE := { stone = "Stone", shell = "Shell", branch = "Wood", bark = "Bark", driftwood = "Wood" }  # picked up or knocked about when touched
const ROCKY := [ "mossrock", "boulder", "coastrock", "log", "stump", "stump2" ]
const NC := 52; const NR := 98; const OX := 1075.; const OZ := 3275.  # one grid over island and city
var info: Dictionary; var data := {}; var meshes := {}; var live := {}; var bodies := {}; var parts := {}; var reach := 1.; var near := 16.; var mid := 42.; var eye := Vector3( 1e9, 0, 0 ); var queue: Array = []; var hulls := {}; var imp := {}; var dens := 1.; var body_info := {}; var tier := 2
static func glb( p: String ) -> Dictionary:
	var out := {}; var s: Node = ( load( p ) as PackedScene ).instantiate()
	for m: MeshInstance3D in s.find_children( "*", "MeshInstance3D", true, false ): out[ String( m.name ) ] = m.mesh
	s.free(); return out
func _init() -> void:
	info = JSON.parse_string( FileAccess.get_file_as_string( "res://place/place.json" ) ); var old := int( info.nc ); info.nc = NC
	for n: String in info.sets:
		data[ n ] = Land.f32( "res://place/%s.f32" % n ); parts[ n ] = {}
		for p: Array in info.sets[ n ].parts: _part( n, ( int( p[ 0 ] ) / old + 66 ) * NC + int( p[ 0 ] ) % old + 11, int( p[ 1 ] ), int( p[ 2 ] ), int( p[ 3 ] ) )
	if Town.on:  # what took root in the streets
		var T: Dictionary = JSON.parse_string( FileAccess.get_file_as_string( "res://city/place/place.json" ) )
		for n: String in T.sets: var a: PackedFloat32Array = data[ n ]; var o := a.size() / 16; a.append_array( _bed( Land.f32( "res://city/place/%s.f32" % n ) ) if n == "stone" else Land.f32( "res://city/place/%s.f32" % n ) ); data[ n ] = a; for p: Array in T.sets[ n ].parts: _part( n, int( p[ 0 ] ), int( p[ 1 ] ), int( p[ 2 ] ) + o, int( p[ 3 ] ) )
func _bed( a: PackedFloat32Array ) -> PackedFloat32Array:  # on the lip of a crater a rock lies as low as its lowest side
	for i in a.size() / 16:
		var o := i * 16; var x := a[ o + 3 ]; var z := a[ o + 11 ]; var r := Vector3( a[ o ], a[ o + 4 ], a[ o + 8 ] ).length() * .62; var y := a[ o + 7 ]; for q: Vector2 in [ Vector2( r, 0 ), Vector2( -r, 0 ), Vector2( 0, r ), Vector2( 0, -r ) ]: y = minf( y, Land.height( x + q.x, z + q.y ) + r * .05 )
		a[ o + 7 ] = y
	return a
func _part( n: String, c: int, v: int, from: int, many: int ) -> void:
	if not parts[ n ].has( c ): parts[ n ][ c ] = []
	parts[ n ][ c ].append( [ v, from, many ] )
func dress( mesh: Mesh, r: Vector2 ) -> ArrayMesh:
	var m: ArrayMesh = mesh.duplicate()
	for s in m.get_surface_count(): m.surface_set_material( s, Mats.scan( mesh.surface_get_material( s ).resource_name, r ) )
	return m
func quality( q: Dictionary ) -> void:
	tier = q.tier; reach = q.reach; near = q.near; mid = q.mid; dens = q.plants
	for k: Node in get_children(): k.queue_free()
	sleeves.clear(); sleeve_mesh.clear(); bodies.clear(); trunks.clear()
	live.clear(); meshes.clear(); queue.clear(); eye = Vector3( 1e9, 0, 0 )
	for n: String in REACH:
		var g := glb( "res://models/%s.glb" % n ); var L := []; var names := g.keys(); names.sort()
		if TWO.has( n ):
			meshes[ n + "f" ] = names.filter( func( k: String ) -> bool: return k.ends_with( "_L1" ) ).map( func( k: String ) -> ArrayMesh: return dress( g[ k ], Vector2( TWO[ n ] * minf( reach, 1.5 ), REACH[ n ] * reach ) ) )
			meshes[ n ] = names.filter( func( k: String ) -> bool: return k.ends_with( "_L0" ) ).map( func( k: String ) -> ArrayMesh: return dress( g[ k ], Vector2( 0, TWO[ n ] * minf( reach, 1.5 ) ) ) ); continue
		for k: String in names: L.append( dress( g[ k ], Vector2( 0, REACH[ n ] * reach ) ) )
		meshes[ n ] = L
	var row := 0; var cards := {}; if FileAccess.file_exists( "res://tex/imp.json" ): cards = JSON.parse_string( FileAccess.get_file_as_string( "res://tex/imp.json" ) )
	for n: String in TREE:
		var A := []; var B := []; var C := []; var f := .55 if n in [ "sap", "small" ] else 1.4 if n == "broad" else 1.
		for v: String in TREE[ n ]:
			var g := glb( "res://models/%s.glb" % v ); A.append( dress( g[ v + "_L0" ], Vector2( 0, near * f ) ) ); B.append( dress( g[ v + "_L1" ], Vector2( near * f, mid * f ) ) )
			if cards.has( v ):
				var m := ShaderMaterial.new(); m.shader = load( "res://shaders/impostor.gdshader" ); m.set_shader_parameter( "tc", Mats.tex( "imp_c" ) ); m.set_shader_parameter( "tn", Mats.tex( "imp_n" ) ); m.set_shader_parameter( "row", float( cards[ v ].row ) ); m.set_shader_parameter( "rows", float( cards.size() ) ); m.set_shader_parameter( "card", Vector2( cards[ v ].w, cards[ v ].h ) ); m.set_shader_parameter( "near", mid * f )
				var L: Array = Mats.LEAF[ { fir = "fir_tree_01_twig", broad = "spray_b", small = "spray_a", sap = "fir_sapling_medium_twigs" }[ n ] ]; m.set_shader_parameter( "tint", L[ 0 ] ); m.set_shader_parameter( "back", L[ 1 ] ); C.append( card_mesh( m, cards[ v ].w, cards[ v ].h ) )
		meshes[ n + "0" ] = A; meshes[ n + "1" ] = B; meshes[ n + "2" ] = C
	far_forest()
var blocks: Array = []; var place_ := {}
func far_forest() -> void:  # every tree as a picture of itself, in blocks of 160 m: few calls for the whole island
	blocks.clear(); place_.clear(); var nc := int( info.nc )
	for n: String in TREE:
		if meshes[ n + "2" ].is_empty(): continue
		var at_ := PackedInt32Array(); at_.resize( data[ n ].size() / 8 ); at_.fill( -1 ); var G := {}
		for c: int in parts[ n ]:
			for p: Array in parts[ n ][ c ]:
				var key := Vector3i( ( c % nc ) / 4, ( c / nc ) / 4, p[ 0 ] ); if not G.has( key ): G[ key ] = [ PackedFloat32Array(), [] ]
				( G[ key ][ 0 ] as PackedFloat32Array ).append_array( data[ n ].slice( p[ 1 ] * 16, ( p[ 1 ] + p[ 2 ] ) * 16 ) ); G[ key ][ 1 ].append( p )
		for key: Vector3i in G:
			var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_custom_data = true; m.mesh = meshes[ n + "2" ][ key.z ]; var buf: PackedFloat32Array = G[ key ][ 0 ]; m.instance_count = buf.size() / 16; m.buffer = buf
			var j := 0; for p: Array in G[ key ][ 1 ]: for q: int in p[ 2 ]: at_[ ( p[ 1 ] + q ) * 2 ] = blocks.size(); at_[ ( p[ 1 ] + q ) * 2 + 1 ] = j; j += 1
			var i := MultiMeshInstance3D.new(); i.multimesh = m; i.set_meta( "lod", "2" ); add_child( i ); blocks.append( [ i, Vector2( key.x * 160. - OX + 80., key.y * 160. - OZ + 80. ) ] )
		place_[ n ] = at_
func card_mesh( m: Material, w: float, h: float ) -> ArrayMesh:
	var A := []; A.resize( Mesh.ARRAY_MAX ); A[ Mesh.ARRAY_VERTEX ] = PackedVector3Array( [ Vector3( -w / 2, 0, 0 ), Vector3( w / 2, 0, 0 ), Vector3( -w / 2, h, 0 ), Vector3( w / 2, h, 0 ) ] ); A[ Mesh.ARRAY_NORMAL ] = PackedVector3Array( [ Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP ] ); A[ Mesh.ARRAY_TEX_UV ] = PackedVector2Array( [ Vector2( 0, 1 ), Vector2( 1, 1 ), Vector2( 0, 0 ), Vector2( 1, 0 ) ] ); A[ Mesh.ARRAY_INDEX ] = PackedInt32Array( [ 0, 2, 1, 1, 2, 3 ] )
	var a := ArrayMesh.new(); a.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, A ); a.surface_set_material( 0, m ); a.custom_aabb = AABB( Vector3( -w / 2, 0, -w / 2 ), Vector3( w, h, w ) ); return a
func cell_of( x: float, z: float ) -> int: return clampi( int( ( z + OZ ) / 40. ), 0, NR - 1 ) * NC + clampi( int( ( x + OX ) / 40. ), 0, NC - 1 )
func mm( key: String, set_: String, part: Array, shadow: bool ) -> MultiMeshInstance3D:
	var L: Array = meshes[ key ]; if part[ 0 ] >= L.size(): return null
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_custom_data = true; m.mesh = L[ part[ 0 ] ]; var n: int = part[ 2 ]; if REACH.has( set_ ) and not set_ in ROCKY: n = maxi( 1, roundi( n * dens ) )
	m.instance_count = n; m.buffer = data[ set_ ].slice( part[ 1 ] * 16, ( part[ 1 ] + n ) * 16 ); var i := MultiMeshInstance3D.new(); i.multimesh = m; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child( i ); return i
func follow( e: Vector3, all := false ) -> void:
	if e.distance_to( eye ) > 5. or all:
		eye = e; var want := {}
		for n: String in REACH:
			if TWO.has( n ): _near( n, TWO[ n ] * minf( reach, 1.5 ), n, want ); _near( n, REACH[ n ] * reach, n + "f", want )
			else: _near( n, REACH[ n ] * reach, n, want )
		for n: String in TREE: var f := .55 if n in [ "sap", "small" ] else 1.4 if n == "broad" else 1.; _near( n, near * f, n + "0", want ); _near( n, mid * f, n + "1", want )
		for b: Array in blocks: var c := Vector2( absf( e.x - b[ 1 ].x ) - 80., absf( e.z - b[ 1 ].y ) - 80. ).max( Vector2.ZERO ).length(); ( b[ 0 ] as MultiMeshInstance3D ).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if tier > 0 and c < 150. else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for k: String in live.keys(): if not want.has( k ): for i: Node in live[ k ]: i.queue_free()
			
		for k: String in live.keys(): if not want.has( k ): live.erase( k )
		queue.clear()
		for k: String in want: if not live.has( k ): queue.append( want[ k ] )
		queue.sort_custom( func( a: Array, b: Array ) -> bool: return a[ 3 ] < b[ 3 ] )
	var t := Time.get_ticks_usec()
	while queue.size() and ( all or Time.get_ticks_usec() - t < 1500 ):
		var q: Array = queue.pop_front(); var L := []; var key: String = q[ 0 ]; var last := key.right( 1 )
		for p: Array in parts[ q[ 1 ] ][ q[ 2 ] ]: var i := mm( key, q[ 1 ], p, q[ 1 ] in SHADOW or last in [ "0", "1" ] ); if i: L.append( i )
		for i: Node in L: i.set_meta( "lod", last if TREE.has( q[ 1 ] ) else "p" )
		live[ key + str( q[ 2 ] ) ] = L
func _near( n: String, r: float, key: String, want: Dictionary ) -> void:
	var nc := int( info.nc ); var R := int( ceil( r / 40. ) ); var cx := int( ( eye.x + OX ) / 40. ); var cz := int( ( eye.z + OZ ) / 40. ); var P: Dictionary = parts[ n ]
	for j in range( maxi( cz - R, 0 ), mini( cz + R + 1, NR ) ): for i in range( maxi( cx - R, 0 ), mini( cx + R + 1, nc ) ):
		var c := j * nc + i; if not P.has( c ): continue
		var d := Vector2( maxf( absf( eye.x - ( i * 40. - OX + 20. ) ) - 20., 0. ), maxf( absf( eye.z - ( j * 40. - OZ + 20. ) ) - 20., 0. ) ).length(); if d < r + 3.: want[ key + str( c ) ] = [ key, n, c, d ]
func xform( set_: String, i: int ) -> Transform3D:
	var a: PackedFloat32Array = data[ set_ ]; var o := i * 16; return Transform3D( Vector3( a[ o ], a[ o + 4 ], a[ o + 8 ] ), Vector3( a[ o + 1 ], a[ o + 5 ], a[ o + 9 ] ), Vector3( a[ o + 2 ], a[ o + 6 ], a[ o + 10 ] ), Vector3( a[ o + 3 ], a[ o + 7 ], a[ o + 11 ] ) )
func variant( set_: String, i: int ) -> int:
	var t := xform( set_, i ).origin
	for p: Array in parts[ set_ ].get( cell_of( t.x, t.z ), [] ): if i >= p[ 1 ] and i < p[ 1 ] + p[ 2 ]: return p[ 0 ]
	return 0
func mark( set_: String, i: int, slot: int, v: float ) -> void:  # 1 hidden, 2 burnt, 3 wet: remembered, and shown wherever it is drawn now
	data[ set_ ][ i * 16 + 12 + slot ] = v; var t := xform( set_, i ).origin; var c := cell_of( t.x, t.z ); var P: Array = parts[ set_ ].get( c, [] )
	if place_.has( set_ ): var q := i * 2; var w: int = place_[ set_ ][ q ]; if w >= 0 and w < blocks.size() and place_[ set_ ][ q + 1 ] < ( blocks[ w ][ 0 ] as MultiMeshInstance3D ).multimesh.instance_count: var o := i * 16 + 12; ( blocks[ w ][ 0 ] as MultiMeshInstance3D ).multimesh.set_instance_custom_data( place_[ set_ ][ q + 1 ], Color( data[ set_ ][ o ], data[ set_ ][ o + 1 ], data[ set_ ][ o + 2 ], data[ set_ ][ o + 3 ] ) )
	for key: String in ( [ set_ + "0", set_ + "1" ] if TREE.has( set_ ) else [ set_, set_ + "f" ] if TWO.has( set_ ) else [ set_ ] ):
		var L: Array = live.get( key + str( c ), [] )
		for k in P.size(): if i >= P[ k ][ 1 ] and i < P[ k ][ 1 ] + P[ k ][ 2 ] and k < L.size():
			var m: MultiMesh = L[ k ].multimesh; var j: int = i - P[ k ][ 1 ]; if j < m.instance_count: var o := i * 16 + 12; m.set_instance_custom_data( j, Color( data[ set_ ][ o ], data[ set_ ][ o + 1 ], data[ set_ ][ o + 2 ], data[ set_ ][ o + 3 ] ) )
# ---- things you can bump into, near the player only
func hull( n: String, v: int ) -> Shape3D:
	var k := n + str( v ); if not hulls.has( k ): var m: ArrayMesh = meshes[ n ][ v ]; hulls[ k ] = m.create_convex_shape( true, true )
	return hulls[ k ]
func solids( p: Vector3 ) -> void:
	var nc := int( info.nc ); var want := {}; var cx := int( ( p.x + OX ) / 40. ); var cz := int( ( p.z + OZ ) / 40. )
	for j in range( cz - 1, cz + 2 ): for i in range( cx - 1, cx + 2 ): if i >= 0 and j >= 0 and i < nc and j < NR: want[ j * nc + i ] = true
	for c: int in bodies.keys(): if not want.has( c ): bodies[ c ].queue_free(); bodies.erase( c ); trunks.erase( c )
	for c: int in want:
		if bodies.has( c ): continue
		var b := StaticBody3D.new(); b.collision_layer = 1; var L := []; var thin := StaticBody3D.new(); thin.collision_layer = 32; var L2 := []; var wood := StaticBody3D.new(); wood.collision_layer = 1; var L3 := []; trunks[ c ] = wood.get_rid()
		for n: String in TREE: for q: Array in parts[ n ].get( c, [] ): for i in range( q[ 1 ], q[ 1 ] + q[ 2 ] ):
			if data[ n ][ i * 16 + 13 ] > .5: continue
			var t := xform( n, i ); var s := t.basis.y.length(); var r := trunk_r( n, q[ 0 ] ) * s
			if r < .05: var ct := CollisionShape3D.new(); var yt := CylinderShape3D.new(); yt.radius = .05; yt.height = 1.5; ct.shape = yt; ct.position = t.origin + Vector3( 0, .7, 0 ); thin.add_child( ct ); L2.append( [ n, i, q[ 0 ] ] ); continue  # saplings: a blade finds them, a body brushes past
			var cs := CollisionShape3D.new(); var cy := CylinderShape3D.new(); cy.radius = r; cy.height = 6. * minf( s, 1.2 ); cs.shape = cy; cs.position = t.origin + Vector3( 0, cy.height * .5 - .4, 0 ); wood.add_child( cs ); L3.append( [ n, i, q[ 0 ] ] )
		for n: String in ROCKY: for q: Array in parts[ n ].get( c, [] ): for i in range( q[ 1 ], q[ 1 ] + q[ 2 ] ):
			if data[ n ][ i * 16 + 13 ] > .5: continue
			var t := xform( n, i ); var s := t.basis.y.length(); var cs := CollisionShape3D.new(); var h := hull( n, q[ 0 ] ) as ConvexPolygonShape3D; var hp := h.points; for k in hp.size(): hp[ k ] *= s
			var h2 := ConvexPolygonShape3D.new(); h2.points = hp; cs.shape = h2; cs.transform = Transform3D( t.basis.orthonormalized(), t.origin ); b.add_child( cs ); L.append( [ n, i, q[ 0 ] ] )
		b.set_meta( "list", L ); b.add_child( thin ); thin.set_meta( "list", L2 ); b.add_child( wood ); wood.set_meta( "list", L3 ); add_child( b ); bodies[ c ] = b
var trunks := {}
func trunk_rids() -> Array[ RID ]: var A: Array[ RID ] = []; A.assign( trunks.values() ); return A
static func trunk_r( n: String, v: int ) -> float: return { fir = [ .25, .23, .24 ][ v % 3 ], broad = .50, small = .085, sap = .045 }[ n ]
func rebuild_solids( set_: String, i: int ) -> void:
	var t := xform( set_, i ).origin; var c := cell_of( t.x, t.z ); if bodies.has( c ): bodies[ c ].queue_free(); bodies.erase( c )
func around( set_: String, p: Vector3, r: float ) -> Array:  # indices of loose things near a point
	var out := []; var A: PackedFloat32Array = data[ set_ ]
	var C := {}; for u: Vector2 in [ Vector2( -1, -1 ), Vector2( 1, -1 ), Vector2( -1, 1 ), Vector2( 1, 1 ) ]: C[ cell_of( p.x + u.x * minf( r, 39. ), p.z + u.y * minf( r, 39. ) ) ] = 1
	for c: int in C: for q: Array in parts[ set_ ].get( c, [] ): for i in range( q[ 1 ], q[ 1 ] + q[ 2 ] ):
		var o := i * 16; if A[ o + 13 ] < .5 and Vector2( A[ o + 3 ] - p.x, A[ o + 11 ] - p.z ).length() < r and absf( A[ o + 7 ] - p.y ) < 1.5: out.append( i )
	return out

# ---------------------------------------------------------------- bark in relief on the trunks at hand
var sleeves := {}; var sleeve_mesh := {}; var sleeve_t := 0.
func _sleeve( n: String, v: int ) -> ArrayMesh:
	var key := "%s%d" % [ n, v ]; if sleeve_mesh.has( key ): return sleeve_mesh[ key ]
	var src: ArrayMesh = meshes[ n + "0" ][ v ]; var out := ArrayMesh.new()
	for s in src.get_surface_count():
		var m: ShaderMaterial = src.surface_get_material( s ); if not "bark" in m.resource_name: continue
		var a := src.surface_get_arrays( s ); if a[ Mesh.ARRAY_TEX_UV ] == null: continue
		var d: Array = Land.core.dense( a, 3.4, .021 if tier > 2 else .030 ); if ( d[ 12 ] as PackedInt32Array ).is_empty(): continue
		out.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, d ); var c: ShaderMaterial = m.duplicate(); c.resource_name = m.resource_name; c.set_shader_parameter( "puff", 1. ); c.set_shader_parameter( "loose", 1. ); c.set_shader_parameter( "range", Vector2( 0, 1e5 ) ); out.surface_set_material( out.get_surface_count() - 1, c )
	sleeve_mesh[ key ] = out; return out
func close_up( e: Vector3, dt: float ) -> void:
	sleeve_t -= dt; if sleeve_t > 0. or tier < 1: return
	sleeve_t = .2; var want := {}; var ci := int( ( e.x + OX ) / 40. ); var cj := int( ( e.z + OZ ) / 40. )
	for n: String in [ "fir", "broad" ]:
		var a: PackedFloat32Array = data[ n ]
		for j in range( cj - 1, cj + 2 ): for i in range( ci - 1, ci + 2 ):
			for q: Array in parts[ n ].get( j * int( info.nc ) + i, [] ):
				for k in range( q[ 1 ], q[ 1 ] + q[ 2 ] ): var o: int = k * 16; if a[ o + 13 ] < .5 and Vector3( a[ o + 3 ] - e.x, ( a[ o + 7 ] - e.y ) * .4, a[ o + 11 ] - e.z ).length_squared() < 90.: want[ n + str( k ) ] = [ n, k, q[ 0 ], Vector2( a[ o + 3 ] - e.x, a[ o + 11 ] - e.z ).length() ]
	for k: String in sleeves.keys(): if not want.has( k ): ( sleeves[ k ] as Node ).queue_free(); sleeves.erase( k )
	var made := 0; var L := want.keys(); L.sort_custom( func( x: String, y: String ) -> bool: return want[ x ][ 3 ] < want[ y ][ 3 ] )
	for k: String in L.slice( 0, 7 ):
		if sleeves.has( k ) or made > 0: continue
		var w: Array = want[ k ]; var m := MeshInstance3D.new(); m.mesh = _sleeve( w[ 0 ], w[ 2 ] ); m.transform = xform( w[ 0 ], w[ 1 ] ); add_child( m ); var o: int = w[ 1 ] * 16 + 12; var D: PackedFloat32Array = data[ w[ 0 ] ]; m.set_instance_shader_parameter( "state", Vector4( D[ o ], 0., D[ o + 2 ], D[ o + 3 ] ) ); sleeves[ k ] = m; made += 1
