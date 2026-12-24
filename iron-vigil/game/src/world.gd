extends Node3D
# world.gd : a place and everything alive in it, one clock for all: 120 steps a second
const Place := preload( "res://src/place.gd" ); const Solid := preload( "res://src/solid.gd" ); const Doors := preload( "res://src/doors.gd" ); const Fx := preload( "res://src/fx.gd" ); const Shots := preload( "res://src/shots.gd" ); const Ears := preload( "res://src/ears.gd" ); const Player := preload( "res://src/player.gd" ); const Body := preload( "res://src/body.gd" ); const Panes := preload( "res://src/panes.gd" ); const Loose := preload( "res://src/loose.gd" ); const Cloths := preload( "res://src/cloths.gd" )
var pl: Node3D; var fx: Node3D; var shots: Node3D; var ears: Node3D; var doors: Node3D; var me: CharacterBody3D; var env: Environment; var exp_ := -1.; var T := 0.; var glass := {}; var loose: Node3D; var panes: Node3D; var cloths: Node3D; var vents := []; var odd := false
func setup( place: String, at: Vector3, yaw: float ):
	pl = Place.new(); add_child( pl ); pl.build( place ); Solid.build( pl ); pl.mirrors(); doors = Doors.new(); add_child( doors ); doors.setup( pl ); ears = Ears.new(); add_child( ears ); ears.setup(); fx = Fx.new(); add_child( fx ); fx.setup( pl ); fx.lit( pl.room_light() ); fx.hear = func( n, p, db ): ears.at( n, p, db )
	loose = Loose.new(); add_child( loose ); loose.fx = fx
	loose.hear = func( n, p, db ): ears.at( n, p, db )
	loose.setup( pl ); panes = Panes.new(); add_child( panes ); panes.fx = fx; panes.loose = loose; panes.hear = loose.hear; panes.setup( pl ); cloths = Cloths.new(); add_child( cloths ); cloths.setup( pl ); doors.panes = panes; find_vents()
	shots = Shots.new(); add_child( shots ); shots.fx = fx; shots.struck = struck; doors.tell = func( w, p ): ears.at( { latch = "shut", thud = "bump", smash = "smash", bump = "bump", close = "shut" }[ w ], p, { latch = -20., thud = -3., smash = 2., bump = -8., close = -8. }[ w ] )
	me = Player.new(); me.fx = fx; me.shots = shots; me.ears = ears; me.doors = doors; me.loose = loose; add_child( me ); me.setup( self, pl, at, yaw ); ears.wall = func( a, b ): return pl.where( a ) != pl.where( b ) and not me.ray( a, b, 1 ).is_empty()
	env = Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color( .004, .005, .007 ); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color.BLACK; env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED; env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_white = 8.; env.ssao_enabled = true; env.ssao_radius = .35; env.ssao_intensity = 1.6; env.ssao_light_affect = .15; env.ssao_ao_channel_affect = 0.; env.glow_enabled = true; env.glow_intensity = .16; env.glow_hdr_threshold = 1.2; var w := WorldEnvironment.new(); w.environment = env; add_child( w )
func still():  # tests turn the clock by hand
	for n in [ self, me, doors ]: n.set_physics_process( false ); n.set_process( false )
func struck( c: Object, h: Dictionary, q: Dictionary, J: float, e: float ):
	var d: Vector3 = ( q.v as Vector3 ).normalized() if q.v.length() > 1. else -h.normal
	if c.has_meta( "door" ): doors.shot( c.get_meta( "door" ), h.position, d * J )
	if c.has_meta( "pane" ): panes.hit( c.get_meta( "pane" ), h.position, d, q.v.length() )
	elif c.has_meta( "cloth" ): cloths.hit( c.get_meta( "cloth" ), h.position, d, 1.1 )
	elif c.has_meta( "swing" ):
		var s: Dictionary = loose.all[ c.get_meta( "swing" ) ]; loose.swing( s, d * J, h.position )
		if s.t.stuff == "lamp":
			if randf() < .4: loose.dark( s )
			for i in 12: fx.chip( h.position, ( Vector3( randf() - .5, -randf(), randf() - .5 ) + d * .6 ) * 3., Vector3.ONE * randf_range( .001, .004 ), Color( .8, .8, .76 ) )
	else:
		loose.shot( c, h.position, h.normal, d, J, e )
func find_vents():  # windows that stand open: the wind comes in there
	for t in pl.js.marks: if t.kind == "pane" and t.get( "door" ) == null and absf( float( t.z[ 0 ] ) ) > .2 and absf( float( t.z[ 2 ] ) ) > .2: vents.append( { p = pl.v3( t.pos ), room = t.room } )
func wind( p: Vector3 ) -> Vector3:  # metres a second at a place: gusts through the open windows, dying down with the distance, nothing behind walls
	var o := Vector3.ZERO; var g := .55 + .45 * sin( T * .43 ) + .35 * sin( T * 1.17 + 1.3 ) + .22 * sin( T * 2.9 + 4. ); if g < .05: g = .05
	for q in vents: if pl.where( p ) == q.room: var r: Vector3 = p - q.p; o += Vector3( .25 * sin( T * .7 + p.x ), 0, 1. ) * 2.6 * g / ( 1. + r.length_squared() * .55 )
	return o
func _physics_process( dt: float ):
	T += dt; shots.step( dt ); fx.step( dt ); loose.step( dt, wind ); odd = not odd; if odd: cloths.step( dt * 2., wind, me.position, me.v, me.cam.global_position )
func _process( dt: float ):
	Body.flush(); var e: float = pl.meter( me.cam.global_transform ) * 1.1; if exp_ < 0.: exp_ = e
	exp_ = exp( lerpf( log( exp_ ), log( e ), 1. - exp( -dt * ( 1.6 if e < exp_ else .8 ) ) ) ); env.tonemap_exposure = exp_
