class_name Cloth extends RefCounted
# A piece of clothing that is real cloth: the core moves every corner of its mesh (native/ext.cpp cloth_*), and this draws the result in place of the skinned one.
var id := -1; var V0 := PackedVector3Array(); var mi: MeshInstance3D; var mesh := ArrayMesh.new(); var arr := []; var sk: Skeleton3D; var binds: Array = []; var skins_: Array = []; var mat: Material
func _init( s: Skeleton3D, src: MeshInstance3D, pin: Callable, bend := .15, fine := true, cut := Callable(), step_ := 0. ) -> void:
	sk = s; arr = src.mesh.surface_get_arrays( 0 ); if step_ > 0.: arr = finer( arr, step_, cut )
	var V: PackedVector3Array = arr[ Mesh.ARRAY_VERTEX ]; var B: PackedInt32Array = arr[ Mesh.ARRAY_BONES ]; var W: PackedFloat32Array = arr[ Mesh.ARRAY_WEIGHTS ]; var per := B.size() / V.size(); var P := PackedFloat32Array(); P.resize( V.size() ); var used := {}
	V0 = V.duplicate()
	for i in src.skin.get_bind_count():
		var n := src.skin.get_bind_name( i ); var b := sk.find_bone( n ) if n != &"" else src.skin.get_bind_bone( i ); binds.append( [ i, b, src.skin.get_bind_pose( i ), sk.get_bone_name( b ) ] ); skins_.append( Transform3D() )
	for i in V.size():
		var w := {}
		for j in per: if W[ i * per + j ] > .001: used[ B[ i * per + j ] ] = true; w[ binds[ B[ i * per + j ] ][ 3 ] ] = W[ i * per + j ]
		P[ i ] = 1. if pin.call( V[ i ], w ) else 0.
	binds = binds.filter( func( q: Array ) -> bool: return used.has( q[ 0 ] ) ); id = Land.core.cloth_new( V, arr[ Mesh.ARRAY_INDEX ], B, W, arr[ Mesh.ARRAY_TEX_UV ], P, arr[ Mesh.ARRAY_NORMAL ], bend, fine )
	var F: Array = Land.core.cloth_fine( id ); var A: PackedInt32Array = F[ 1 ]; var B2: PackedInt32Array = F[ 2 ]; arr[ Mesh.ARRAY_INDEX ] = F[ 0 ]  # twice as fine as the mesh it is worked out on
	for q: int in [ Mesh.ARRAY_TEX_UV, Mesh.ARRAY_COLOR ]:
		if arr[ q ] == null: continue
		var o: Variant = arr[ q ]; var t: Variant = o.duplicate(); t.resize( A.size() )
		for i in A.size(): t[ i ] = ( o[ A[ i ] ] + o[ B2[ i ] ] ) * .5
		arr[ q ] = t
	mat = src.get_active_material( 0 ); if mat is ShaderMaterial: ( mat as ShaderMaterial ).set_shader_parameter( "flutter", 0. )  # it has a wind of its own now
	mi = MeshInstance3D.new(); mi.name = "cloth_" + src.name; mi.mesh = mesh; mi.layers = src.layers; mi.cast_shadow = src.cast_shadow; sk.add_child( mi ); src.visible = false; src.set_meta( "cloth", true )
	arr[ Mesh.ARRAY_BONES ] = null; arr[ Mesh.ARRAY_WEIGHTS ] = null; for i in arr.size(): if i in [ Mesh.ARRAY_CUSTOM0, Mesh.ARRAY_CUSTOM1, Mesh.ARRAY_CUSTOM2, Mesh.ARRAY_CUSTOM3, Mesh.ARRAY_TEX_UV2 ]: arr[ i ] = null
var torn := 0
func pose() -> Array:
	var o := []
	for q: Array in binds: o.append( sk.get_bone_global_pose( q[ 1 ] ) * ( q[ 2 ] as Transform3D ) )
	return o
func step( wind: Vector3, move: Vector3, weight: float, thick: float, mask: int, off: float, caps: PackedFloat32Array, carry: float, floor_: float, dt: float, hold := 0., at := [], show := true ) -> void:
	if at.is_empty(): at = pose()
	collect(); for i in binds.size(): skins_[ binds[ i ][ 0 ] ] = at[ i ]
	var X := sk.global_transform; if not aside or not show: _take( Land.core.cloth_step( id, X, skins_, wind, move, weight, thick, mask, off, caps, carry, floor_, dt, hold ), show ); return
	job = WorkerThreadPool.add_task( func() -> void: got = Land.core.cloth_step( id, X, skins_, wind, move, weight, thick, mask, off, caps, carry, floor_, dt, hold ), true ); collect.call_deferred()  # on another core, while the rest of the frame goes on (his cape above all); fetched after the last bone has moved. Only for cloth that does not ask for the armour (mask 0)
var aside := false; var job := -1; var got := []
func collect() -> void:
	if job < 0: return
	WorkerThreadPool.wait_for_task_completion( job ); job = -1; _take( got, true )
func _take( r: Array, show: bool ) -> void:
	torn = r[ 3 ]; if not show: return
	arr[ Mesh.ARRAY_VERTEX ] = r[ 0 ]; arr[ Mesh.ARRAY_NORMAL ] = r[ 1 ]; arr[ Mesh.ARRAY_TANGENT ] = r[ 2 ]
	mesh.clear_surfaces(); mesh.add_surface_from_arrays( Mesh.PRIMITIVE_TRIANGLES, arr ); mi.set_surface_override_material( 0, mat )

static func finer( a: Array, most: float, cut: Callable ) -> Array:  # no thread longer than this: long edges get corners of their own, which take after their two ends
	var V: PackedVector3Array = a[ Mesh.ARRAY_VERTEX ]; var N: PackedVector3Array = a[ Mesh.ARRAY_NORMAL ]; var U: PackedVector2Array = a[ Mesh.ARRAY_TEX_UV ]; var C: PackedColorArray = a[ Mesh.ARRAY_COLOR ] if a[ Mesh.ARRAY_COLOR ] != null else PackedColorArray(); var B: PackedInt32Array = a[ Mesh.ARRAY_BONES ]; var W: PackedFloat32Array = a[ Mesh.ARRAY_WEIGHTS ]; var I: PackedInt32Array = a[ Mesh.ARRAY_INDEX ]; var per := B.size() / V.size(); var loose := PackedByteArray(); loose.resize( V.size() )
	if cut.is_valid(): for i in V.size(): var w := V[ i ]; V[ i ] = cut.call( w ); loose[ i ] = int( V[ i ] != w )
	for go in 6:
		var mid := {}; var J := PackedInt32Array(); var split := false
		for t in range( 0, I.size(), 3 ):
			var q := [ I[ t ], I[ t + 1 ], I[ t + 2 ] ]; var m := [ -1, -1, -1 ]; var c := 0
			for e in 3:
				var x: int = q[ e ]; var y: int = q[ ( e + 1 ) % 3 ]; if V[ x ].distance_squared_to( V[ y ] ) <= most * most or loose[ x ] + loose[ y ] == 0: continue
				var k := Vector2i( mini( x, y ), maxi( x, y ) )
				if not mid.has( k ):
					mid[ k ] = V.size(); V.append( ( V[ x ] + V[ y ] ) * .5 ); N.append( ( N[ x ] + N[ y ] ).normalized() ); U.append( ( U[ x ] + U[ y ] ) * .5 ); loose.append( 1 ); if C.size() > 0: C.append( ( C[ x ] + C[ y ] ) * .5 )
					var w := {}; for j in per: w[ B[ x * per + j ] ] = w.get( B[ x * per + j ], 0. ) + W[ x * per + j ] * .5; w[ B[ y * per + j ] ] = w.get( B[ y * per + j ], 0. ) + W[ y * per + j ] * .5
					var o := w.keys(); o.sort_custom( func( f: int, g: int ) -> bool: return w[ f ] > w[ g ] ); var sum := 0.; for j in mini( per, o.size() ): sum += w[ o[ j ] ]
					for j in per: B.append( o[ j ] if j < o.size() else 0 ); W.append( w[ o[ j ] ] / maxf( sum, 1e-6 ) if j < o.size() else 0. )
				m[ e ] = mid[ k ]; c += 1
			if c == 0: J.append_array( q ); continue
			split = true
			if c == 3: J.append_array( [ q[ 0 ], m[ 0 ], m[ 2 ], m[ 0 ], q[ 1 ], m[ 1 ], m[ 2 ], m[ 1 ], q[ 2 ], m[ 0 ], m[ 1 ], m[ 2 ] ] ); continue
			if c == 1:
				for e in 3: if m[ e ] >= 0: J.append_array( [ q[ e ], m[ e ], q[ ( e + 2 ) % 3 ], m[ e ], q[ ( e + 1 ) % 3 ], q[ ( e + 2 ) % 3 ] ] )
				continue
			for e in 3:
				if m[ e ] >= 0: continue
				var p0: int = q[ e ]; var p1: int = q[ ( e + 1 ) % 3 ]; var p2: int = q[ ( e + 2 ) % 3 ]; var a_: int = m[ ( e + 1 ) % 3 ]; var b_: int = m[ ( e + 2 ) % 3 ]; J.append_array( [ p2, b_, a_ ] )
				if V[ p0 ].distance_squared_to( V[ a_ ] ) < V[ p1 ].distance_squared_to( V[ b_ ] ): J.append_array( [ p0, p1, a_, p0, a_, b_ ] )
				else: J.append_array( [ p0, p1, b_, p1, a_, b_ ] )
		I = J; if not split: break
	a = a.duplicate(); a[ Mesh.ARRAY_VERTEX ] = V; a[ Mesh.ARRAY_NORMAL ] = N; a[ Mesh.ARRAY_TEX_UV ] = U; if C.size() > 0: a[ Mesh.ARRAY_COLOR ] = C
	a[ Mesh.ARRAY_BONES ] = B; a[ Mesh.ARRAY_WEIGHTS ] = W; a[ Mesh.ARRAY_INDEX ] = I; a[ Mesh.ARRAY_TANGENT ] = null; return a
