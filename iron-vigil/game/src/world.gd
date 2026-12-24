extends Node3D
# world.gd : a place and everything alive in it, one clock for all: 120 steps a second
const Place := preload( "res://src/place.gd" ); const Solid := preload( "res://src/solid.gd" ); const Doors := preload( "res://src/doors.gd" ); const Fx := preload( "res://src/fx.gd" ); const Shots := preload( "res://src/shots.gd" ); const Ears := preload( "res://src/ears.gd" ); const Player := preload( "res://src/player.gd" ); const Body := preload( "res://src/body.gd" )
var pl: Node3D; var fx: Node3D; var shots: Node3D; var ears: Node3D; var doors: Node3D; var me: CharacterBody3D; var env: Environment; var exp_ := -1.; var T := 0.; var glass := {}
func setup( place: String, at: Vector3, yaw: float ):
	pl = Place.new(); add_child( pl ); pl.build( place ); Solid.build( pl ); pl.mirrors(); doors = Doors.new(); add_child( doors ); doors.setup( pl ); ears = Ears.new(); add_child( ears ); ears.setup(); fx = Fx.new(); add_child( fx ); fx.setup( pl ); fx.lit( pl.room_light() ); fx.hear = func( n, p, db ): ears.at( n, p, db )
	shots = Shots.new(); add_child( shots ); shots.fx = fx; shots.struck = struck; doors.tell = func( w, p ): ears.at( { latch = "shut", thud = "bump", smash = "smash", bump = "bump", close = "shut" }[ w ], p, { latch = -20., thud = -3., smash = 2., bump = -8., close = -8. }[ w ] )
	me = Player.new(); me.fx = fx; me.shots = shots; me.ears = ears; me.doors = doors; add_child( me ); me.setup( self, pl, at, yaw ); ears.wall = func( a, b ): return pl.where( a ) != pl.where( b ) and not me.ray( a, b, 1 ).is_empty()
	env = Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color( .004, .005, .007 ); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color.BLACK; env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED; env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_white = 8.; env.ssao_enabled = true; env.ssao_radius = .35; env.ssao_intensity = 1.6; env.ssao_light_affect = .15; env.ssao_ao_channel_affect = 0.; env.glow_enabled = true; env.glow_intensity = .16; env.glow_hdr_threshold = 1.2; var w := WorldEnvironment.new(); w.environment = env; add_child( w )
func still():  # tests turn the clock by hand
	for n in [ self, me, doors ]: n.set_physics_process( false ); n.set_process( false )
func struck( c: Object, h: Dictionary, q: Dictionary ):
	if c.has_meta( "door" ): for d in doors.all: if d.n == c.get_meta( "door" ) and not d.shut: d.v += 14. * signf( ( q.v as Vector3 ).dot( d.n.global_basis.z ) ); d.to = -1.
func _physics_process( dt: float ):
	T += dt; shots.step( dt ); fx.step( dt )
func _process( dt: float ):
	Body.flush(); var e: float = pl.meter( me.cam.global_transform ) * 1.1; if exp_ < 0.: exp_ = e
	exp_ = exp( lerpf( log( exp_ ), log( e ), 1. - exp( -dt * ( 1.6 if e < exp_ else .8 ) ) ) ); env.tonemap_exposure = exp_
