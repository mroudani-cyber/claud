extends SceneTree
# foetest.gd : soldiers without a picture: do they walk, see, shoot, get hit, fall like bodies
const World := preload( "res://src/world.gd" ); var w: Node3D; var n := 0; var bad := 0; var busy := false; var shots0 := 0; var ground := {}
func say( ok: bool, t: String ): print( "pass  " if ok else "FAIL  ", t ); if not ok: bad += 1
func step(): for x in [ w.doors, w.me, w ]: x._physics_process( 1. / 120. )
func run(): 
	for f in w.foes: f.set_physics_process( false )
func go( s: float, each := func(): pass ):
	for i in int( s * 120 ):
		step()
		for f in w.foes: f._physics_process( 1. / 120. )
		each.call(); await physics_frame
func _physics_process( _d ) -> bool:
	n += 1; if n == 1: w = World.new(); get_root().add_child( w ); w.setup( "vik1", Vector3( 3.72, .02, 2.7 ), 0. ); w.still()
	if n == 5 and not busy: busy = true; test()
	return false
func mark( t: Array, a ):
	t[ 0 ] += 1. / 120.
	if t[ 1 ] < 0. and a.state == "fight": t[ 1 ] = t[ 0 ]
	if t[ 2 ] < 0. and w.me.health < 1.: t[ 2 ] = t[ 0 ]
func test():
	var t0 := Time.get_ticks_msec(); var P := PackedVector3Array( [ Vector3( 1.2, 0, 5.6 ), Vector3( 6.8, 0, 5.6 ), Vector3( 6.9, 0, 9.0 ) ] ); w.me.god = true
	w.me.position = Vector3( 9.3, .02, 1.6 ); w.me.yy = .02
	var a = w.foe( Vector3( 6.6, .02, 5.6 ), -90., "rifle", P ); print( "   net of %d points in %d ms" % [ w.nav.pts.size(), Time.get_ticks_msec() - t0 ] ); run(); say( w.nav.pts.size() > 700, "net is there" )
	var e: PackedVector3Array = w.nav.way( Vector3( 1.2, 0, 1.5 ), Vector3( 6.9, 0, 9. ) ); say( e.size() > 2 and e[ -1 ].distance_to( Vector3( 6.9, 0, 9. ) ) < .4, "a way from the living room to the kitchen: %d corners" % e.size() )
	var far_ := [ 0. ]; var p0: Vector3 = a.position; await go( 9., func(): far_[ 0 ] = maxf( far_[ 0 ], a.position.distance_to( p0 ) ) ); say( far_[ 0 ] > 3., "a guard walks his round: %.1f m away at the most, state %s" % [ far_[ 0 ], a.state ] ); say( a.state == "guard", "and has seen nobody behind a wall" )
	# he comes in sight
	w.me.position = Vector3( 1.0, .02, 5.6 ); w.me.yy = .02; w.me.ty = 90.; w.me.ay = 90.; w.me.cy = 90.; a.position = Vector3( 5.4, .02, 5.6 ); a.ay = -90.; a.goal = Vector3.INF; a.rest_ = 9.; a.glance = 9.; a.look = Vector3( 1, 1.5, 5.6 ); w.me.god = false; w.hard_ = .02
	var t := [ 0., -1., -1. ]; await go( 6., mark.bind( t, a ) )
	say( t[ 1 ] > 0. and t[ 1 ] < 2.5, "sees him after %.2f s" % t[ 1 ] ); say( t[ 2 ] > t[ 1 ], "first hit after %.2f s; health %.2f, %d rounds left, plan %s, at %s" % [ t[ 2 ], w.me.health, a.me.gun.rounds, a.plan, a.position.snapped( Vector3.ONE * .1 ) ] )
	# hit and fall
	w.me.god = true; var b = w.foe( Vector3( 3.7, .02, 2.6 ), 180. ); run(); await go( .2 ); var c: Vector3 = b.parts[ 1 ].b.global_position; var k := 0
	while not b.dead and k < 9: k += 1; c = b.parts[ 1 ].b.global_position; w.shots.fire( c + Vector3( 0, 0, -1.6 ), Vector3( 0, 0, 1 ), w.me.me.guns.rifle.K, [ w.me.get_rid() ] ); await go( .1 )
	say( b.dead and k in [ 2, 3, 4 ], "chest: down after %d rifle rounds" % k ); var low := [ 9., -9. ]; await go( 4.5, func(): for p in b.parts: low[ 0 ] = minf( low[ 0 ], p.b.global_position.y ) )
	var mx := 0.; var fast := 0.; for p in b.parts: mx = maxf( mx, p.b.global_position.y ); fast = maxf( fast, p.b.linear_velocity.length() )
	say( mx < .75, "he lies: highest part %.2f m, hip %.2f" % [ mx, b.parts[ 0 ].b.global_position.y ] ); say( low[ 0 ] > -.02, "nothing went through the floor: lowest %.3f" % low[ 0 ] ); say( fast < .3, "and is still: %.2f m/s" % fast )
	for q in [ [ 11, 10, "l knee" ], [ 19, 18, "r knee" ] ]: var r: Quaternion = ( b.me.body.G[ q[ 1 ] ].transposed() * b.me.body.G[ q[ 0 ] ] ).orthonormalized().get_rotation_quaternion(); var g := rad_to_deg( wrapf( 2. * atan2( r.x, r.w ), -PI, PI ) ); say( g > -12. and g < 150., "%s bent %.0f degrees, the right way" % [ q[ 2 ], g ] )
	for q in [ [ 8, 7, "l elbow" ], [ 16, 15, "r elbow" ] ]:
		var B: Object = b.me.body; var u: Vector3 = ( B.J[ q[ 0 ] ] - B.J[ q[ 1 ] ] ).normalized(); var f: Vector3 = ( B.J[ q[ 0 ] + 1 ] - B.J[ q[ 0 ] ] ).normalized(); var g := rad_to_deg( ( B.G[ q[ 1 ] ] * u ).angle_to( B.G[ q[ 0 ] ] * f ) ); say( g < 152., "%s bent %.0f degrees" % [ q[ 2 ], g ] )
	var gap := 0.
	for i in [ 8, 11, 16, 19 ]: gap = maxf( gap, ( b.me.body.P[ i ] as Vector3 ).distance_to( b.me.body.at( b.me.body.par[ i ], b.me.body.J[ i ] ) ) )
	say( gap < .03, "joints hold together: worst %.1f mm" % ( gap * 1000. ) )
	var h = w.foe( Vector3( 2.9, .02, 5.5 ), 90. ); run(); await go( .1 ); w.shots.fire( h.parts[ 2 ].b.global_position + Vector3( 0, 0, .7 ), Vector3( 0, 0, -1 ), w.me.me.guns.rifle.K, [ w.me.get_rid() ] ); await go( .2 ); say( h.dead, "head: one round" )
	var t1 := Time.get_ticks_usec(); for i in 60: a._physics_process( 1. / 120. )
	print( "a living soldier costs %.2f ms a step; test took %.1f s; %d faults" % [ ( Time.get_ticks_usec() - t1 ) / 60000., ( Time.get_ticks_msec() - t0 ) / 1000., bad ] ); quit()
