extends SceneTree
# mission2test.gd : somebody who plays the second mission without a picture: walks to the machine, rides, aims and really shoots, holds the street, rides over the bridge. SEED, DIE=1, MAX
const World := preload( "res://src/world.gd" ); const Mission := preload( "res://src/mission2.gd" ); const Body := preload( "res://src/body.gd" )
var w: Node3D; var ms: Node; var n := 0; var T := 0.; var way := PackedVector3Array(); var wi := 0; var wt := 0.; var goal := Vector3.INF; var stuck := 0.; var was := Vector3.ZERO; var usew := 0.; var beat := -1; var falls := 0; var ends := false; var t0 := 0; var die := OS.has_environment( "DIE" ); var lost := false; var kills := 0; var slow := 0.; var slown := 0; var rode := 0.; var held_ := 0.; var worst := 0.
func _initialize(): seed( int( OS.get_environment( "SEED" ) ) if OS.has_environment( "SEED" ) else 3 )
func _process( dt: float ) -> bool:
	n += 1
	if n == 2:
		t0 = Time.get_ticks_msec(); w = World.new(); get_root().add_child( w ); w.setup( "varen", Mission.FROM, Mission.FACE ); print( "place %.1f s" % ( ( Time.get_ticks_msec() - t0 ) / 1000. ) ); var F := {}
		for f in [ "InterDisplay-Thin", "InterDisplay-Light", "Inter-Regular", "Inter-Medium", "Inter-SemiBold" ]: F[ f.get_slice( "-", 1 ) ] = load( "res://type/%s.otf" % f )
		var hud := Control.new(); hud.size = get_root().get_visible_rect().size; get_root().add_child( hud ); ms = Mission.new(); get_root().add_child( ms ); ms.setup( w, hud, F ); ms.pace = .12; ms.ended = func(): ends = true
		if OS.has_environment( "FROM" ): ms.from = int( OS.get_environment( "FROM" ) )
		ms.run(); print( "ready %.1f s" % ( ( Time.get_ticks_msec() - t0 ) / 1000. ) ); t0 = Time.get_ticks_msec()
	if n < 4: return false
	T += dt; var m = w.me
	if n % 1200 == 0: print( "   .. %.0f s in %.0f s: at %s ride %s health %.2f gun %d+%d aim %s foes %s crowd %d over %d" % [ T, ( Time.get_ticks_msec() - t0 ) / 1000., m.position.snapped( Vector3.ONE * .1 ), m.ride != null, m.health, m.me.gun.rounds, m.me.gun.spare, ms.target, ms.wave.map( func( f ): return "%s %.1f %s" % [ f.state, f.life, f.position.snapped( Vector3.ONE ) ] ), ms.crowd.alive(), ms.count ] )
	if ms.beat != beat: beat = ms.beat; print( "%6.1f s  beat %d  at %s  health %.2f  rounds %d+%d  said %s" % [ T, beat, m.position.snapped( Vector3.ONE * .1 ), m.health, m.me.gun.rounds, m.me.gun.spare, " ".join( ms.log_ ) ] ); ms.log_.clear(); wt = 0.
	if ends or T > float( OS.get_environment( "MAX" ) if OS.has_environment( "MAX" ) else "420" ): print( "said %s\n%s  %.0f s of play, %.0f s of work, fallen %d times, rode %.0f m, over the bridge %d, beat %d, at %s" % [ " ".join( ms.log_ ), ( "pass  played to the end" if m.position.x > 205. else "FAIL  ended on the wrong bank" ) if ends else "FAIL  did not come to the end", T, ( Time.get_ticks_msec() - t0 ) / 1000., falls, rode, ms.count, beat, m.position ] ); quit(); return true
	if ms.dying: falls += 0 if lost else 1; lost = true; m.want.fire = false; m.want.move = Vector2.ZERO; wt = 0.; return false
	if m.position.y < -1.5 or not m.position.is_finite(): print( "FAIL fell out of the world at ", m.position ); quit(); return true
	lost = false; play( dt, m ); return false
func play( dt: float, m ):
	var eye: Vector3 = m.cam.global_position; var foe = null; var bd := 42.; m.want.move = Vector2.ZERO; m.want.fire = false; m.want.sprint = false; m.want.aim = false; usew -= dt
	for f in w.foes: if not f.dead and f.position.distance_to( m.position ) < bd and m.ray( eye, f.heart(), 2 ).is_empty(): bd = f.position.distance_to( m.position ); foe = f
	var to: Vector3 = ms.target
	if ms.beat in [ 1, 2, 3 ]: for f in ms.wave: if not f.dead and ( ms.beat != 3 or f.position.distance_to( m.position ) < 45. ) and ( ms.beat != 1 or m.position.x < 26. ): to = f.position; break
	if m.ride != null:
		rode += absf( m.ride.u ) * dt
		if ( foe != null and bd < 45. and ms.beat < 4 or to == Vector3.INF or m.position.distance_to( to ) < 5. or ms.beat == 2 ) and usew <= 0.:
			m.want.sprint = true
			if absf( m.ride.u ) < 1.: usew = 1.; m.act.append( "use" )
		elif to != Vector3.INF: drive( dt, m, to )
		return
	if foe != null and not ( die and falls == 0 and ms.beat == 1 ) and ms.beat != 4:
		m.want.aim = true; var c: Vector3 = foe.parts[ 1 ].b.global_position + Vector3( 0, .1, 0 ) + foe.v * bd / 850.; look( m, c - eye, 1. ); var d: Vector3 = ( c - eye ).normalized(); m.want.fire = ( -m.cam.global_basis.z ).dot( d ) > ( .9985 if bd < 14. else .9998 ) and m.me.aim > .8 and fmod( T, .4 ) < .2; m.want.crouch = bd > 15. and fmod( T, 6. ) < 3.
		if m.me.gun.rounds == 0 and fmod( T, .3 ) < dt: m.act.append( "reload" )
		return
	m.want.crouch = false
	if m.me.gun.rounds < 12 and m.me.gun.spare > 0 and fmod( T, .5 ) < dt: m.act.append( "reload" )
	if ms.beat == 5: look( m, Vector3( 180, 2, 0 ) - eye, 1. ); return
	if to == Vector3.INF: return
	if ms.marked and ( ms.beat in [ 0, 3, 4 ] or ms.from == 1 and ms.beat == 1 and rode < 1. ) and ( ms.beat < 2 or m.position.distance_to( ms.bike.position ) < 14. and m.position.distance_to( to ) > 25. ): to = ms.bike.position - Vector3( 0, 0, 1.2 )
	if ms.marked and m.position.distance_to( ms.bike.position ) < 2.2 and ( ms.beat in [ 0, 3, 4 ] or ms.from == 1 and ms.beat == 1 and rode < 1. ):
		look( m, ms.bike.position + Vector3( 0, .8, 0 ) - eye, .6 )
		if not m.near_.is_empty() and m.near_.k == "own" and usew <= 0.: usew = 1.; m.act.append( "use" )
	wt -= dt; if wt <= 0. or goal.distance_to( to ) > 2.: wt = 1.5; goal = to; way = nav().way( m.position, to ); wi = 1
	while wi < way.size() - 1 and Vector2( way[ wi ].x - m.position.x, way[ wi ].z - m.position.z ).length() < .5: wi += 1
	if wi >= way.size(): return
	var d: Vector3 = way[ wi ] - m.position; d.y = 0.; if d.length() < .5 and wi == way.size() - 1: return
	if m.position.distance_to( ms.bike.position ) > 2.2 or ms.beat not in [ 0, 3, 4 ]: look( m, d + Vector3( 0, -.1, 0 ), .3 )
	var F: Vector3 = -m.cam.global_basis.z; F.y = 0.; F = F.normalized(); var R: Vector3 = F.cross( Vector3.UP ); m.want.move = Vector2( R.dot( d.normalized() ), F.dot( d.normalized() ) ); m.want.sprint = d.length() > 3.
	if m.position.distance_to( was ) > .4: was = m.position; stuck = 0.
	stuck += dt; if stuck > 6.: stuck = 0.; print( "       stuck at %s going to %s (%s)" % [ m.position.snapped( Vector3.ONE * .01 ), way[ wi ], goal ] )
func nav(): 
	if w.nav == null: w.nav = World.Nav.new(); w.add_child( w.nav ); w.nav.build( w.pl )
	return w.nav
func drive( dt: float, m, to: Vector3 ):
	wt -= dt; if wt <= 0. or goal.distance_to( to ) > 4.: wt = 1.; goal = to; way = nav().way( m.position, to ); wi = 1
	while wi < way.size() - 1 and Vector2( way[ wi ].x - m.position.x, way[ wi ].z - m.position.z ).length() < 4.: wi += 1
	if wi >= way.size(): return
	var d: Vector3 = way[ wi ] - m.position; var e := wrapf( rad_to_deg( atan2( d.x, d.z ) ) - m.ride.yaw, -180., 180. ); var top := 14. if absf( e ) < 12. else 6.; m.want.move = Vector2( clampf( -e / 25., -1., 1. ), 1. if m.ride.u < top else 0. ); if absf( e ) > 110. and m.ride.u < 1.5: m.want.move = Vector2( clampf( e / 25., -1., 1. ), -1. )
	if m.position.distance_to( was ) > .8: was = m.position; stuck = 0.
	stuck += dt; if stuck > 3.: m.want.move = Vector2( 1. if fmod( T, 4. ) < 2. else -1., -1. ); if stuck > 5.: stuck = 0.; print( "       the machine is stuck at %s yaw %.0f u %.1f going to %s" % [ m.position.snapped( Vector3.ONE * .01 ), m.ride.yaw, m.ride.u, way[ wi ] ] )
func look( m, d: Vector3, k: float ):
	var y := rad_to_deg( atan2( d.x, d.z ) ); var p := rad_to_deg( atan2( -d.y, Vector2( d.x, d.z ).length() ) ); m.ty += clampf( wrapf( y - m.ty, -180., 180. ), -9., 9. ) * k; m.tp += clampf( p - m.tp, -6., 6. ) * k
