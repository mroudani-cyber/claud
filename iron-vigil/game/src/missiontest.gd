extends SceneTree
# missiontest.gd : somebody who plays the first mission from the door to the roof without a picture: walks the net, opens doors by hand, aims and really shoots. DIE=1: lets himself be shot once, to see the starting again
const World := preload( "res://src/world.gd" ); const Mission := preload( "res://src/mission1.gd" ); const Main := preload( "res://src/main.gd" )
var w: Node3D; var ms: Node; var n := 0; var T := 0.; var way := PackedVector3Array(); var wi := 0; var wt := 0.; var goal := Vector3.INF; var stuck := 0.; var was := Vector3.ZERO; var usew := 0.; var beat := -1; var falls := 0; var ends := false; var t0 := 0; var die := OS.has_environment( "DIE" ); var worst := 0.; var lost := 0
func _initialize(): seed( int( OS.get_environment( "SEED" ) ) if OS.has_environment( "SEED" ) else 3 )
func _process( dt: float ) -> bool:
	n += 1
	if n == 2:
		t0 = Time.get_ticks_msec(); w = World.new(); get_root().add_child( w ); w.setup( "salt14", Mission.START, 0. ); var F := {}
		for f in [ "InterDisplay-Thin", "InterDisplay-Light", "Inter-Regular", "Inter-Medium", "Inter-SemiBold" ]: F[ f.get_slice( "-", 1 ) ] = load( "res://type/%s.otf" % f )
		var hud := Control.new(); hud.size = get_root().get_visible_rect().size; get_root().add_child( hud ); ms = Mission.new(); get_root().add_child( ms ); ms.setup( w, hud, F ); ms.pace = .12; ms.ended = func(): ends = true
		ms.run(); print( "ready %.1f s" % ( ( Time.get_ticks_msec() - t0 ) / 1000. ) )
	if n < 4: return false
	T += dt; var m = w.me
	if n % 1200 == 0: print( "      .. %.1f s played in %.1f s; %s aim %s way %d/%d foes %s health %.2f" % [ T, ( Time.get_ticks_msec() - t0 ) / 1000., [ m.position.snapped( Vector3.ONE * .01 ), m.me.gun.rounds, m.me.gun.spare, m.me.aim, m.me.busy, m.want.fire, m.want.aim, m.ty, m.tp, m.me.gun.name ], goal, wi, way.size(), w.foes.map( func( f ): return [ f.state, snappedf( f.life, .1 ), f.position.snapped( Vector3.ONE * .1 ), f.sees, snappedf( f.react, .1 ), f.burst, f.me.gun.rounds, f.me.gun.spare, f.me.busy, f.plan, snappedf( f.me.aim, .1 ), snappedf( f.yaw, 1. ), snappedf( f.ap, 1. ) ] ), m.health ] )
	if ms.beat != beat: beat = ms.beat; print( "%6.1f s  beat %d  at %s in %s  health %.2f  rounds %d+%d  said %s" % [ T, beat, m.position.snapped( Vector3.ONE * .1 ), w.pl.where( m.position ), m.health, m.me.gun.rounds, m.me.gun.spare, " ".join( ms.log_ ) ] ); ms.log_.clear(); wt = 0.
	if ends or T > float( OS.get_environment( "MAX" ) if OS.has_environment( "MAX" ) else "400" ): print( "said %s\n%s  after %.0f s of play, %.0f s of work, fallen %d times, beat %d, at %s goal %s" % [ " ".join( ms.log_ ), "pass  played to the end" if ends else "FAIL  did not come to the end", T, ( Time.get_ticks_msec() - t0 ) / 1000., falls, beat, m.position, goal ] ); quit(); return true
	if ms.dying: falls += 0 if lost else 1; lost = 1; m.want.fire = false; m.want.move = Vector2.ZERO; wt = 0.; return false
	lost = 0; play( dt, m ); return false
var held_ := 0.
func play( dt: float, m ):
	var eye: Vector3 = m.cam.global_position; var foe = null; var bd := 99.
	for f in w.foes: if not f.dead and f.position.distance_to( m.position ) < bd and absf( f.position.y - m.position.y ) < 2.2 and m.ray( eye, f.heart(), 2 ).is_empty(): bd = f.position.distance_to( m.position ); foe = f
	usew -= dt; m.want.move = Vector2.ZERO; m.want.fire = false; m.want.aim = foe != null; m.want.sprint = false
	if foe != null and not ( die and falls == 0 ):
		var c: Vector3 = foe.parts[ 1 ].b.global_position; look( m, c - eye, 1. ); var d: Vector3 = ( c - eye ).normalized(); m.want.fire = ( -m.cam.global_basis.z ).dot( d ) > .9985 and m.me.aim > .8 and fmod( T, .5 ) < .3
		if m.me.gun.rounds == 0 and fmod( T, .3 ) < dt: m.act.append( "reload" )
		held_ = held_ + dt if m.me.aim < .5 else 0.
		if held_ > 1.: m.want.move = Vector2( sin( T * 1.7 ), -1. )   # the muzzle is against something: a step back
		if held_ > 2.2: held_ = 0.
		return
	if m.me.gun.rounds < 9 and m.me.gun.spare > 0 and fmod( T, .5 ) < dt: m.act.append( "reload" )
	var to: Vector3 = ms.target; for f in w.foes: if not f.dead and f in ms.wave: to = f.position; break
	if ms.beat == 7: look( m, Mission.SUMMIT - eye, 1. ); return
	if to == Vector3.INF: return
	wt -= dt
	if wt <= 0. or goal.distance_to( to ) > .6: wt = 1.5; goal = to; way = w.nav.way( m.position, to if ms.beat != 6 else Vector3( 6.6, 9.35, 4.4 ) ); wi = 1
	while wi < way.size() - 1 and Vector2( way[ wi ].x - m.position.x, way[ wi ].z - m.position.z ).length() < .22: wi += 1
	if wi >= way.size(): return
	var d: Vector3 = way[ wi ] - m.position; d.y = 0.
	if d.length() < .2 and wi == way.size() - 1:
		if ms.beat in [ 4 ]: look( m, ms.target - eye, 1. )
		return
	look( m, d + Vector3( 0, -.12, 0 ), .3 ); var q := deg_to_rad( m.ty ); var F: Vector3 = -m.cam.global_basis.z; F.y = 0.; F = F.normalized(); var R: Vector3 = F.cross( Vector3.UP ); m.want.move = Vector2( R.dot( d.normalized() ), F.dot( d.normalized() ) )
	if not m.near_.is_empty() and m.near_.k == "door" and m.near_.q.a < 40. and not m.near_.q.lock and usew <= 0.: usew = 1.4; m.act.append( "use" )
	if m.position.distance_to( was ) > .25: was = m.position; stuck = 0.
	stuck += dt
	if stuck > 6.: stuck = 0.; print( "       stuck at %s going to %s (%s), near %s" % [ m.position.snapped( Vector3.ONE * .01 ), way[ wi ], goal, m.near_.get( "say", "" ) ] ); m.want.move = Vector2( randf() - .5, -1 )
func look( m, d: Vector3, k: float ):
	var y := rad_to_deg( atan2( d.x, d.z ) ); var p := rad_to_deg( atan2( -d.y, Vector2( d.x, d.z ).length() ) ); m.ty += clampf( wrapf( y - m.ty, -180., 180. ), -9., 9. ) * k; m.tp += clampf( p - m.tp, -6., 6. ) * k
