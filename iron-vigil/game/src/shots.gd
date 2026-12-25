extends Node3D
# shots.gd : bullets that fly: speed, air, fall, what they go through, what they bounce off. Two steps of the world per picture, each a straight piece of the way
const Solid := preload( "res://src/solid.gd" ); var fx: Node3D; var all := []; var struck: Callable; var me_: RID   # struck( body, hit, bullet, momentum left, energy left ) when it meets somebody or something that answers
func fire( from: Vector3, dir: Vector3, K: Dictionary, who = null ): all.append( { p = from, v = dir * K.v0, m = K.bullet, k = K.drag, t = 0., who = who, by = who, pass_ = [], n = 0, d = 0. } )
func ray( a: Vector3, b: Vector3, ex: Array ) -> Dictionary: var q := PhysicsRayQueryParameters3D.create( a, b, 2 | 4 | 8 | 16 | 32 ); q.hit_back_faces = true; q.exclude = ex; return get_world_3d().direct_space_state.intersect_ray( q )
func step( dt: float ):
	all = all.filter( func( q ): return q.t < 2.5 and q.v.length() > 60. and q.n < 9 )
	for q in all: q.t += dt; fly( q, dt )
func fly( q: Dictionary, dt: float ):
	var left := dt; var guard := 0
	while left > 1e-5 and guard < 10:
		guard += 1; var sp: float = q.v.length(); if sp < 60.: return
		var to: Vector3 = q.p + q.v * left; var h := ray( q.p, to, [] if q.who == null else q.who )
		if h.is_empty(): q.p = to; q.d += sp * left; q.v += Vector3( 0, -9.8, 0 ) * left; q.v *= exp( -q.k * sp * left ); return
		var gone: float = q.p.distance_to( h.position ); q.d += gone; left -= gone / sp; var d: Vector3 = q.v / sp; var n: Vector3 = h.normal; if n.dot( d ) > 0.: n = -n
		var c: Object = h.collider
		if c.has_meta( "civ" ):   # one of the crowd: only his own bullets count, the others are for the walls
			if q.by != null and me_ in q.by and struck.is_valid(): struck.call( c, h, q, 0., 0. ); q.v = Vector3.ZERO; return
			q.p = h.position + d * .5; q.who = q.by; continue
		var kind: String = c.get_meta( "kind", "wood" ); var e: float = .5 * q.m * sp * sp; q.n += 1; q.who = null
		var host: Node3D = c if c is Node3D and ( not c is StaticBody3D or c is AnimatableBody3D ) and not c.has_meta( "bit" ) else null; var self_: bool = c.has_meta( "pane" ) or c.has_meta( "cloth" )
		if c.has_meta( "cloth" ) or c.has_meta( "pane" ):   # a sheet: hardly slows it
			var lost: float = .035 if c.has_meta( "pane" ) else .006; if c.has_meta( "pane" ): fx.hit( h.position, n, d, "glass", 1. ); q.v = ( d + Vector3( randf() - .5, randf() - .5, randf() - .5 ) * .02 ).normalized() * sp * ( 1. - lost )
			if struck.is_valid(): struck.call( c, h, q, q.m * sp * lost, e * lost * 2. )
			q.p = h.position + d * .004; continue
		if c.has_meta( "foe" ) or c is CharacterBody3D:   # somebody: the trunk keeps it, a limb lets some of it go on
			fx.hit( h.position, n, d, kind, clampf( e / 1800., .3, 1. ), false, host )
			if kind == "metal" and e > 700.: fx.hit( h.position + d * .01, n, d, "flesh", .6 )
			if struck.is_valid(): struck.call( c, h, q, q.m * sp, e )
			if e < 900. or not c.has_meta( "part" ) or c.get_meta( "part" ) in [ "chest", "pelvis", "head" ]: q.v = Vector3.ZERO; return
			q.v = ( d + Vector3( randf() - .5, randf() - .5, randf() - .5 ) * .25 ).normalized() * sp * .55; q.p = h.position + d * .16; continue
		var hard: float = Solid.HARD.get( kind, 1500. ); var graz := -d.dot( n )
		if graz < .26 and kind in [ "metal", "stone", "tile" ] and randf() < .85:
			fx.hit( h.position, n, d, kind, .6, false, host )
			if struck.is_valid(): struck.call( c, h, q, q.m * sp * .5, e * .4 )
			q.v = ( d - n * 2. * d.dot( n ) + Vector3( randf() - .5, randf() - .5, randf() - .5 ) * .18 ).normalized() * sp * randf_range( .35, .6 ); q.p = h.position + n * .004; continue
		fx.hit( h.position, n, d, kind, clampf( e / 1800., .3, 1.2 ), false, host )
		# how thick is it: look back from the other side
		var thick := -1.; var out := {}
		for w in [ .03, .10, .28, .50 ]:
			var back := ray( h.position + d * w, h.position + d * .0015, [] )
			if not back.is_empty() and back.position.distance_to( h.position ) > .0012: thick = back.position.distance_to( h.position ); out = back; break
			if back.is_empty() and w < .05 and kind in [ "glass", "cloth", "metal" ]: thick = .004; out = { position = h.position + d * .004, normal = -n, collider = c }; break
		if thick < 0.:
			if struck.is_valid(): struck.call( c, h, q, q.m * sp, e )
			q.v = Vector3.ZERO; return
		var need: float = thick * hard * ( 1. + .3 * randf() ) + ( 12. if kind == "glass" else 0. ); if need > e:
			if struck.is_valid(): struck.call( c, h, q, q.m * sp, e )
			q.v = Vector3.ZERO; return
		var o: Vector3 = out.position; var on: Vector3 = out.normal; if on.dot( d ) < 0.: on = -on
		if thick > .003 or kind != "glass": fx.hit( o, on, d, out.collider.get_meta( "kind", kind ), .7, true, host )
		q.v = ( d + Vector3( randf() - .5, randf() - .5, randf() - .5 ) * clampf( need / e, 0., 1. ) * .22 ).normalized() * sqrt( 2. * ( e - need ) / q.m ); q.p = o + d * .003; if struck.is_valid(): struck.call( c, h, q, q.m * maxf( 0., sp - q.v.length() ), need )
