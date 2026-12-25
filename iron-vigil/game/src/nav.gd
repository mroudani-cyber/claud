extends Node3D
# nav.gd : where one can walk: a net of points a hand's breadth apart over every floor and stair, tested with the true boxes. Loose things make a way dear, not impossible: one can push them
var STEP := .2
var star := AStar3D.new(); var at_ := {}; var pts := PackedVector3Array(); var turn := 0; var pl: Node3D; var shape := CapsuleShape3D.new(); var spot := []   # spot: per point { room }
func space() -> PhysicsDirectSpaceState3D: return get_world_3d().direct_space_state
func free_( p: Vector3, mask: int ) -> bool:
	var s := PhysicsShapeQueryParameters3D.new(); s.shape = shape; s.transform = Transform3D( Basis(), p + Vector3( 0, .92, 0 ) ); s.collision_mask = mask
	for h in space().intersect_shape( s, 6 ): if not h.collider.has_meta( "door" ): return false
	return true
func empty_( p: Vector3 ) -> bool:  # leaves of doors count here, as they stand now
	var s := PhysicsShapeQueryParameters3D.new(); s.shape = shape; s.transform = Transform3D( Basis(), p + Vector3( 0, .92, 0 ) ); s.collision_mask = 1 | 8; return space().intersect_shape( s, 1 ).is_empty()
func build( place: Node3D ):
	pl = place; STEP = .45 if pl.js.name == "varen" else .2; shape.radius = .25; shape.height = 1.2; star.clear(); at_.clear(); pts.clear()
	for g in pl.js.probes:
		if g.room == "out" and pl.js.name != "varen": continue
		var lo: Vector3 = pl.v3( g.lo ) - Vector3( .25, 0, .25 ); var hi: Vector3 = pl.v3( g.hi ) + Vector3( .25, 0, .25 ); if g.room == "bridge": lo.x = 118.
		if pl.js.name == "varen": hi.y = 2.2; lo.y = -.35
		for i in range( ceili( lo.x / STEP ), floori( hi.x / STEP ) + 1 ):
			for k in range( ceili( lo.z / STEP ), floori( hi.z / STEP ) + 1 ):
				var top := hi.y - .1; var guard := 0
				while top > lo.y - .3 and guard < 64:   # one floor below the other, as on stairs
					guard += 1; var q := PhysicsRayQueryParameters3D.create( Vector3( i * STEP + .007, top, k * STEP + .009 ), Vector3( i * STEP + .007, lo.y - .4, k * STEP + .009 ), 1 ); var h := space().intersect_ray( q )
					if h.is_empty(): break
					top = h.position.y - .3
					if h.normal.y < .6 or h.collider.has_meta( "door" ): continue
					var key := Vector3i( i, roundi( h.position.y / .5 ), k )
					if at_.has( key ) or not free_( h.position, 1 ): continue
					at_[ key ] = pts.size(); star.add_point( pts.size(), h.position ); pts.append( h.position )
	for key in at_:
		var a: int = at_[ key ]
		for d in [ Vector2i( 1, 0 ), Vector2i( 0, 1 ), Vector2i( 1, 1 ), Vector2i( 1, -1 ) ]:
			for u in [ 0, 1, -1 ]:
				var o := Vector3i( key.x + d.x, key.y + u, key.z + d.y )
				if not at_.has( o ): continue
				var b: int = at_[ o ]
				if absf( pts[ a ].y - pts[ b ].y ) < .34: star.connect_points( a, b )
	step( pts.size() )
func step( n := 40 ):  # a few points a moment: what stands about now
	for i in n:
		if pts.is_empty(): return
		turn = ( turn + 1 ) % pts.size(); star.set_point_weight_scale( turn, 1. if empty_( pts[ turn ] + Vector3( 0, .05, 0 ) ) else 7. )
func near( p: Vector3 ) -> int: return star.get_closest_point( p )
func way( a: Vector3, b: Vector3 ) -> PackedVector3Array:
	if pts.is_empty(): return PackedVector3Array()
	var w := star.get_point_path( near( a ), near( b ), true ); if w.size() < 3: return w
	var o := PackedVector3Array( [ w[ 0 ] ] ); var i := 0   # straight where one can go straight
	while i < w.size() - 1:
		var j := mini( w.size() - 1, i + 14 )
		while j > i + 1 and not clear_( w[ i ], w[ j ] ): j -= 1
		o.append( w[ j ] ); i = j
	return o
func clear_( a: Vector3, b: Vector3 ) -> bool:
	if absf( a.y - b.y ) > .06: return false
	var n := ceili( a.distance_to( b ) / ( STEP * .7 ) ); var w := 0.
	for i in range( 1, n ):
		var p := a.lerp( b, float( i ) / n ); var k := Vector3i( roundi( p.x / STEP ), roundi( p.y / .5 ), roundi( p.z / STEP ) )
		if not at_.has( k ) or star.get_point_weight_scale( at_[ k ] ) > 1.5: return false
	return true
func around( p: Vector3, r: float, n: int ) -> PackedVector3Array:  # some places one could go to near here
	var o := PackedVector3Array(); var g := 0
	while o.size() < n and g < n * 6:
		g += 1; var a := randf() * TAU; var d := sqrt( randf() ) * r; var c := p + Vector3( cos( a ) * d, 0, sin( a ) * d ); var i := near( c ); if pts[ i ].distance_to( c ) < .5: o.append( pts[ i ] )
	return o
