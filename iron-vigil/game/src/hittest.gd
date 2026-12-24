extends SceneTree
# hittest.gd : shoots at one thing of every kind and says what became of it; then runs into furniture; then lets the wind blow
const World := preload( "res://src/world.gd" ); var w: Node3D; var n := 0; var list := []; var k := 0; var bad := 0
func start(): seed( 3 ); w = World.new(); get_root().add_child( w ); w.setup( "vik1", Vector3( 3.72, .02, 2.7 ), 0. ); w.still()
func say( ok: bool, s: String ): print( ( "pass  " if ok else "FAIL  " ) + s ); bad += 0 if ok else 1
func go( t: float ):
	for i in int( t * 120. ): await physics_frame; w.doors._physics_process( 1. / 120. ); w.me._physics_process( 1. / 120. ); w._physics_process( 1. / 120. )
func gun( a: Vector3, b: Vector3 ): w.shots.fire( a, ( b - a ).normalized(), w.me.me.gun.K, [ w.me.get_rid() ] )
func thing( s: String, room := "" ) -> Dictionary:
	for q in w.loose.all:   # one that a bullet can get at
		if q.is_empty() or q.t.name != s or q.dead or not ( room == "" or q.t.room == room ): continue
		if q.awake: q.mid = q.body.global_position
		if room != "": return q
		for d in [ Vector3( .45, .02, 0 ), Vector3( -.45, .02, 0 ), Vector3( 0, .02, .45 ), Vector3( 0, .02, -.45 ), Vector3( .3, .3, 0 ), Vector3( -.3, .3, 0 ), Vector3( 0, .3, .3 ), Vector3( 0, .3, -.3 ), Vector3( 0, .45, 0 ) ]:
			var h: Dictionary = w.shots.ray( q.mid + d, q.mid, [] ); if not h.is_empty() and h.collider == q.body: q.from = q.mid + d; return q
	return {}
func _physics_process( _d ) -> bool:
	n += 1
	if n == 1: start()
	if n == 3: run()
	return false
func run():
	var t0 := Time.get_ticks_msec(); await go( .3 )
	for a in [ [ "table", Vector3( 6.45, .02, 7.55 ), -90., false ], [ "table", Vector3( 5.35, .02, 6.75 ), 0., true ], [ "coffee_table", Vector3( 2.9, .02, 2.3 ), -90., true ] ]:
		var q := thing( a[ 0 ] ); var p0: Vector3 = q.body.global_position; w.me.position = a[ 1 ]; w.me.yy = .02; w.me.ty = a[ 2 ]; w.me.ay = a[ 2 ]; w.me.cy = a[ 2 ]; w.me.v = Vector3( sin( deg_to_rad( a[ 2 ] ) ), 0, cos( deg_to_rad( a[ 2 ] ) ) ) * ( 5. if a[ 3 ] else 1. ); w.me.want.move.y = 1.; w.me.want.sprint = a[ 3 ]; await go( 1.0 ); print( "   at ", w.me.position, " touching ", range( w.me.get_slide_collision_count() ).map( func( z ): return [ w.me.get_slide_collision( z ).get_collider().get_meta_list(), w.me.get_slide_collision( z ).get_normal() ] ) ); await go( .4 ); w.me.want.move.y = 0.; w.me.want.sprint = false; await go( .6 ); say( q.body.global_position.distance_to( p0 ) > ( .1 if a[ 3 ] else .005 ), "%s: %s into it moves it %.2f m, tilt %d deg" % [ a[ 0 ], "running" if a[ 3 ] else "walking", q.body.global_position.distance_to( p0 ), int( rad_to_deg( q.body.global_basis.y.angle_to( Vector3.UP ) ) ) ] )
	for s in [ "mug", "plate", "vase", "tumbler", "table_lamp", "photo", "frame", "book", "packet", "fruit", "pot", "chair", "bear", "tv", "plant" ]:
		var q := thing( s ); if q.is_empty(): say( false, s + " is not there" ); continue
		var from: Vector3 = q.mid + Vector3( 0, .25, 0 ); var c: Vector3 = Vector3( 2.5, 1.5, 2.5 ) if q.t.room == "living" else Vector3( 5.6, 1.6, 7.6 ) if q.t.room == "kitchen" else q.mid + Vector3( .8, .5, .8 ); from = q.get( "from", q.mid + ( c - q.mid ).normalized() * .45 ); gun( from, q.mid ); await go( .9 )
		var there: bool = is_instance_valid( q.body ); var moved: float = q.body.global_position.distance_to( q.mid ) if there else 9.; var frail: bool = q.t.stuff in [ "ceramic", "glass", "picture", "lamp", "plant" ]; var need: bool = q.dead if frail else q.get( "off", false ) if s == "tv" else moved > .002; if not need: print( "   struck from ", from, " hits ", w.shots.ray( from, q.mid, [] ).get( "collider" ), " own ", q.body, " J" ); say( need, "%-11s %-8s %.2f kg  %s  moved %.2f m  pieces %d" % [ s, q.t.stuff, q.t.kg, "broken" if q.dead else "whole", moved, w.loose.bits.size() ] ); if there and moved < 9.: say( q.body.global_position.y > -.2, s + " did not fall through the floor" )
	for i in w.panes.all.size():
		var p: Dictionary = w.panes.all[ i ]; if not ( i in [ 0, 4 ] or p.door != null ): continue
		var o: Vector3 = p.n.global_position; var z: Vector3 = p.n.global_basis.z; var s := ""; var shots := 0
		while shots < 9 and p.gone < .5 * p.w * p.h: shots += 1; gun( o + z * .3 + Vector3( randf_range( -.1, .1 ), randf_range( -.2, .2 ), 0 ), o + p.n.global_basis * Vector3( randf_range( -.15, .15 ), randf_range( -.25, .25 ), 0 ) ); await go( .12 ); s += " %d%%" % int( 100. * p.gone / ( p.w * p.h ) )
		say( shots > 1 and p.gone > .5 * p.w * p.h, "pane %d %s %s: gone after each shot%s, %d pieces left" % [ i, p.mat, "in a door" if p.door else p.room, s, p.polys.size() ] )
	var holes: int = w.fx.marks_.size(); var d: Dictionary = w.doors.all[ 0 ]; var m0 := Vector3.ZERO; gun( w.doors.mid( d ) + d.n.global_basis.z * .5 + Vector3( 0, -.75, 0 ), w.doors.mid( d ) + Vector3( 0, -.75, 0 ) ); await go( .1 ); var mk: Decal = null
	for m in w.fx.marks_:  # the one furthest from the hinge: near it a mark hardly moves
		if is_instance_valid( m ) and d.n.is_ancestor_of( m ) and ( mk == null or Vector2( m.global_position.x - d.n.global_position.x, m.global_position.z - d.n.global_position.z ).length() > Vector2( mk.global_position.x - d.n.global_position.x, mk.global_position.z - d.n.global_position.z ).length() ): mk = m
	say( mk != null, "a mark on a door belongs to the door (%d marks)" % w.fx.marks_.size() ); if mk: m0 = mk.global_position; d.shut = false; d.to = -1.; d.v = -160. if d.a > 40. else 160.; await go( .4 ); print( "   door from ", m0, " a ", d.a, " v ", d.v, " parent is leaf ", mk.get_parent() == d.n, " ", mk.get_parent().name ); say( mk.global_position.distance_to( m0 ) > .05, "and goes with it: %.2f m" % mk.global_position.distance_to( m0 ) )
	w.me.position = Vector3( 2.2, .02, 2.0 ); await go( 2. ); var mx := []
	for q in w.cloths.all:
		var a := 0.
		for v in q.d: a = maxf( a, v.length() )
		mx.append( "%s %.2f" % [ q.room, a ] )
	say( w.vents.size() > 0, "%d open panes; curtains moved by (m): %s" % [ w.vents.size(), ", ".join( mx ) ] )
	var u := Time.get_ticks_usec()
	for i in 60: w._physics_process( 1. / 120. )
	print( "a step of the world costs %.2f ms; test took %.1f s; %d faults" % [ ( Time.get_ticks_usec() - u ) / 60000., ( Time.get_ticks_msec() - t0 ) / 1000., bad ] ); quit()
