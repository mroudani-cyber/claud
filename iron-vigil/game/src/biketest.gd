extends SceneTree
# biketest.gd : he sits down, rides the long street, brakes, turns, gets off. Without a picture: numbers. With out w h: pictures too ( name:what, what = eye | side | front | back )
const World := preload( "res://src/world.gd" ); const Bike := preload( "res://src/bike.gd" ); var w; var b; var a; var t := 0.; var n := 0; var c: Camera3D; var peak := 0.; var lmax := 0.; var t10 := -1.; var stopd := -1.; var ph := 0; var s0 := 0.; var shots := []; var got := 0; var hold := 0; var bad := 0
func _initialize():
	a = OS.get_cmdline_user_args(); if a.size() > 2: get_root().size = Vector2i( int( a[ 1 ] ), int( a[ 2 ] ) )
	w = World.new(); get_root().add_child( w ); w.setup( "varen", Vector3( 8., .05, 2.6 ), 90. ); w.still(); b = Bike.new(); w.add_child( b ); b.setup( w, Vector3( 8., -.05, 1.6 ), 90. ); if a.size() > 2: for q in w.pl.caught: if q.get_meta( "room" ) != "street": q.queue_free()
	w.pl.caught = w.pl.caught.filter( func( q ): return q.get_meta( "room" ) == "street" )
	c = Camera3D.new(); w.add_child( c ); c.near = .05
	for i in range( 3, a.size() ): shots.append( a[ i ].split( ":" ) )
const Body := preload( "res://src/body.gd" )
func step( mv: Vector2, sp := false, look := Vector2.ZERO ):
	w.me.want.move = mv; w.me.want.sprint = sp; w.me.want.look = look; w.me._physics_process( 1. / 120. ); w._physics_process( 1. / 120. ); Body.by_hand = true; Body.clock += 1. / 120.; t += 1. / 120.; peak = maxf( peak, b.u ); lmax = maxf( lmax, absf( rad_to_deg( b.lean ) ) )
	for e in 2: var g: Vector3 = b.seat().grips[ e ]; var hand: Vector3 = w.me.me.body.P[ ( 6 if e == 0 else 14 ) + 3 ]; if w.me.ride and hand.distance_to( g ) > .16: bad += 1
var plan := []
func _physics_process( _d ) -> bool:
	if a.size() > 2: return false
	run_all(); quit( 1 if bad > 20 or t10 < 0. or stopd < 0. or stopd > 26. else 0 ); return true
func run_all():
	await_steps( 30, Vector2.ZERO ); w.me.sit( b ); await_steps( 110, Vector2.ZERO ); var t0 := t; var x0: float = b.position.x
	while b.position.x < 70.: step( Vector2( 0, 1 ), true ); if t10 < 0. and b.u > 10.: t10 = t - t0
	var v0: float = b.u; x0 = b.position.x
	while b.u > .3 and b.position.x < 130.: step( Vector2( 0, -1 ) )
	stopd = b.position.x - x0; print( "0 to 10 m/s in %.2f s, top %.1f m/s ; from %.1f to 0 in %.1f m ( %.2f g )" % [ t10, peak, v0, stopd, v0 * v0 / 2. / maxf( stopd, .1 ) / 9.81 ] ); lmax = 0.
	b.position = Vector3( -50, 0, 8 ); b.yaw = 90.; b.u = 9.; var y0: float = b.yaw; t0 = t
	for i in 240: step( Vector2( 1. if i > 40 else 0., .15 ) )
	print( "curve at %.1f m/s: leans %.1f deg, turned %.0f deg in %.1f s, now at %s" % [ b.u, lmax, y0 - b.yaw, t - t0, b.position ] )
	while absf( b.u ) > .3: step( Vector2( 0, -1 ) )
	await_steps( 60, Vector2.ZERO ); w.me.act.append( "use" ); await_steps( 100, Vector2.ZERO ); print( "off: ", w.me.ride == null, " he stands ", w.me.position.distance_to( b.position ), " m beside, y ", w.me.position.y, "  hands off the bars: ", bad )
func await_steps( n_: int, mv: Vector2 ): for i in n_: step( mv )
func _process( _d ) -> bool:
	if a.size() <= 2: return false
	if got >= shots.size(): quit(); return true
	n += 1; if n < 4: return false
	if n == 4:
		await_steps( 10, Vector2.ZERO ); w.me.sit( b ); await_steps( 110, Vector2.ZERO )
	if hold == 0:
		var q: PackedStringArray = shots[ got ]; match q[ 2 ] if q.size() > 2 else "":
			"go": while b.u < 11.: step( Vector2( 0, 1 ), true )
			"right": for i in 55: step( Vector2( .55, .4 ), true )
			"left": for i in 110: step( Vector2( -.55, .4 ), true )
			"down": for i in 60: step( Vector2( 0, .3 ), true, Vector2( 0, .55 ) )
			"look": for i in 70: step( Vector2( 0, .3 ), true, Vector2( -.9, .3 ) )
			"stop": while b.u > .2: step( Vector2( 0, -1 ) )
		if q.size() > 2 and q[ 2 ] == "stop": await_steps( 90, Vector2.ZERO )
		var v: String = q[ 1 ]; if v == "eye": w.me.cam.current = true
		else:
			c.current = true; c.fov = 42; var B := Basis( Vector3.UP, deg_to_rad( b.yaw ) ); var o: Vector3 = { side = Vector3( -2.6, 1.1, .5 ), left = Vector3( 2.6, 1.1, .5 ), front = Vector3( -1.2, 1.25, 3.0 ), back = Vector3( 1.3, 1.6, -3.0 ), hand = Vector3( -.75, 1.35, .95 ) }[ v ]; c.look_at_from_position( b.position + B * o, b.position + B * ( Vector3( 0, .9, 0 ) if v != "hand" else Vector3( -.3, 1.05, .3 ) ) )
	w.env.tonemap_exposure = w.pl.meter( get_root().get_camera_3d().global_transform ) * 1.1; preload( "res://src/body.gd" ).flush(); hold += 1
	if hold > ( 14 if got == 0 else 3 ): get_root().get_texture().get_image().save_png( "%s_%s.png" % [ a[ 0 ], shots[ got ][ 0 ] ] ); print( shots[ got ], " u %.1f lean %.1f steer %.2f " % [ b.u, rad_to_deg( b.lean ), b.steer ], b.position ); got += 1; hold = 0
	return false
