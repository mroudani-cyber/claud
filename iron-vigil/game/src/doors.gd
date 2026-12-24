extends Node3D
# doors.gd : leaves on hinges. They have weight, swing, stop at the wall, fall into the lock, can be opened by hand, pushed, kicked in or shot to pieces at the lock
var all := []; var tell: Callable; var panes: Node3D
func setup( pl: Node3D ):
	for d in pl.doors: var m: Dictionary = d.get_meta( "m" ); all.append( { n = d, m = m, a = float( m.open ), v = 0., to = -1., base = d.transform.basis, s = 1. if m.mirror else -1., lock = m.lock, shut = m.open < 1, max = maxf( 92., m.open ), broken = false, hurry = 1. } ); d.set_meta( "i", all.size() - 1 )
func mid( q: Dictionary ) -> Vector3: var B: Basis = q.base * Basis( Vector3.UP, q.s * deg_to_rad( q.a ) ); return ( q.n as Node3D ).get_parent_node_3d().global_transform * ( q.n.position + B * Vector3( -q.s * q.m.w * .5, 1.02, 0 ) )
func handle( q: Dictionary, side: float ) -> Transform3D: var B: Basis = q.n.get_parent_node_3d().global_basis * q.base * Basis( Vector3.UP, q.s * deg_to_rad( q.a ) ); return Transform3D( B, q.n.get_parent_node_3d().global_transform * ( q.n.position + q.base * Basis( Vector3.UP, q.s * deg_to_rad( q.a ) ) * Vector3( -q.s * ( q.m.w - .11 ), 1.06, side * .075 ) ) )
func side( q: Dictionary, p: Vector3 ) -> float: var B: Basis = q.n.get_parent_node_3d().global_basis * q.base * Basis( Vector3.UP, q.s * deg_to_rad( q.a ) ); return 1. if ( p - q.n.global_position ).dot( B.z ) > 0. else -1.   # which face is towards p
func use( q: Dictionary, soft := false ) -> String:
	if q.lock and not q.broken: return "locked"
	if q.a > 45.: q.to = 0. ; q.hurry = .55 if soft else 1.
	else: q.to = q.max * .97; q.hurry = .5 if soft else 1.
	if q.shut: q.shut = false; if tell.is_valid(): tell.call( "latch", mid( q ) )
	return "opens" if q.to > 0. else "closes"
func kick( q: Dictionary, dir: Vector3, f := 1. ) -> bool:  # -> did it give way
	rattle( q, dir, f )
	var z: Vector3 = q.n.get_parent_node_3d().global_basis * q.base.z; var way := signf( dir.dot( z ) * 1. ); var opens := way > 0.   # leaves turn to their +z side
	if q.shut and ( not opens or q.get( "hold", false ) ) and not q.broken: if tell.is_valid(): tell.call( "thud", mid( q ) ); return false
	if q.shut: if tell.is_valid(): tell.call( "smash", mid( q ) ); q.broken = q.lock; q.shut = false; q.lock = false
	q.to = -1.; q.v = 620. * f * ( 1. if opens else -1. ); return true
func push( q: Dictionary, p: Vector3, speed: float ):  # somebody walks into it
	if q.shut: return
	var sd := side( q, p ); q.v = lerpf( q.v, -sd * speed * 78., .22 ); q.to = -1.
func _physics_process( dt: float ):
	for q in all:
		if q.to < 0. and absf( q.v ) < .4: q.v = 0.; continue
		if q.to >= 0.: var e: float = q.to - q.a; q.v += ( clampf( e * 6. * q.hurry, -190. * q.hurry, 190. * q.hurry ) - q.v ) * minf( 1., dt * 9. ); if absf( e ) < .5 and absf( q.v ) < 12.: q.to = -1.
		q.v *= exp( -dt * 1.1 ); q.a += q.v * dt
		if q.a > q.max: q.a = q.max; if q.v > 160. and tell.is_valid(): tell.call( "bump", mid( q ) )
		if q.a >= q.max: q.v *= -.22
		if q.a < 0.:
			q.a = 0.; if tell.is_valid() and q.v < -20.: tell.call( "close", mid( q ) )
			if not q.broken: q.shut = true; q.v = 0.; q.to = -1.
			else: q.v *= -.3
		q.n.transform.basis = q.base * Basis( Vector3.UP, q.s * deg_to_rad( q.a - float( q.m.open ) ) )
func inertia( q: Dictionary ) -> float: return ( 14. if q.m.style == "glass" else 21. ) * q.m.w * q.m.w / 3.   # a leaf turning on its hinge: m w^2 / 3
func shot( n: Node3D, at: Vector3, J: Vector3 ):  # what a bullet leaves in it turns it
	for q in all:
		if q.n != n: continue
		var r: Vector3 = at - q.n.global_position; r.y = 0.; var H := handle( q, 1. ); var L: float = r.cross( J ).y * float( q.s ); q.v += rad_to_deg( L / inertia( q ) ) if not q.shut else 0.; if not q.shut: q.to = -1.
		var far_ := Vector2( at.x - H.origin.x, at.z - H.origin.z ).length(); if absf( at.y - H.origin.y ) < .16 and far_ < .13 and J.length() > 2.: q.wear = q.get( "wear", 0 ) + 1; if q.wear >= 2 and q.shut and not q.get( "hold", false ): q.broken = true; q.lock = false; q.shut = false; q.v = 40.; if tell.is_valid(): tell.call( "smash", H.origin )
func rattle( q: Dictionary, dir: Vector3, f: float ):  # a boot or a shoulder: its glass takes it badly
	if panes == null: return
	for i in panes.all.size(): var p: Dictionary = panes.all[ i ]; if p.door == q.n and not p.dead: q.boots = q.get( "boots", 0 ) + f; if q.boots >= 2.4: panes.hit( i, p.n.global_position + p.n.global_basis * Vector3( randf_range( -.1, .1 ), randf_range( -.25, .1 ), 0 ), dir, 12. )
