extends Node3D
# world.gd : a place and everything alive in it, one clock for all: 120 steps a second
const Place := preload( "res://src/place.gd" ); const Solid := preload( "res://src/solid.gd" ); const Doors := preload( "res://src/doors.gd" ); const Fx := preload( "res://src/fx.gd" ); const Shots := preload( "res://src/shots.gd" ); const Ears := preload( "res://src/ears.gd" ); const Player := preload( "res://src/player.gd" ); const Body := preload( "res://src/body.gd" ); const Panes := preload( "res://src/panes.gd" ); const Loose := preload( "res://src/loose.gd" ); const Cloths := preload( "res://src/cloths.gd" ); const Outside := preload( "res://src/outside.gd" ); const City := preload( "res://src/city.gd" ); var city: Node3D; var out: Node3D; var late := []; var place_ := ""; var hard_ := .085
var pl: Node3D; var fx: Node3D; var shots: Node3D; var ears: Node3D; var doors: Node3D; var me: CharacterBody3D; var env: Environment; var exp_ := -1.; var T := 0.; var glass := {}; var loose: Node3D; var panes: Node3D; var cloths: Node3D; var vents := []; var odd := false
const HOUSE := [ "vik1", "salt14" ]
func setup( place: String, at: Vector3, yaw: float ):
	RenderingServer.global_shader_parameter_set( "gap", Vector4.ZERO ); RenderingServer.global_shader_parameter_set( "town", City.AT if place == "salt14" else Vector3.ZERO )
	place_ = place; if place in [ "salt14", "varen" ]: City.light()
	pl = Place.new(); add_child( pl ); pl.build( place ); Solid.build( pl ); pl.mirrors(); doors = Doors.new(); add_child( doors ); doors.setup( pl ); ears = Ears.new(); add_child( ears ); ears.setup(); fx = Fx.new(); add_child( fx ); fx.setup( pl ); fx.lit( pl.room_light() ); fx.hear = func( n, p, db ): ears.at( n, p, db )
	loose = Loose.new(); add_child( loose ); loose.fx = fx
	loose.hear = func( n, p, db ): ears.at( n, p, db )
	loose.setup( pl ); panes = Panes.new(); add_child( panes ); panes.fx = fx; panes.loose = loose; panes.hear = loose.hear; panes.setup( pl ); cloths = Cloths.new(); add_child( cloths ); cloths.setup( pl ); doors.panes = panes; find_vents()
	shots = Shots.new(); add_child( shots ); shots.fx = fx; shots.struck = struck; doors.tell = func( w, p ): ears.at( { latch = "shut", thud = "bump", smash = "smash", bump = "bump", close = "shut" }[ w ], p, { latch = -20., thud = -3., smash = 2., bump = -8., close = -8. }[ w ] )
	me = Player.new(); me.fx = fx; me.shots = shots; me.ears = ears; me.doors = doors; me.loose = loose; add_child( me ); me.setup( self, pl, at, yaw ); shots.me_ = me.get_rid(); ears.wall = func( a, b ): return pl.where( a ) != pl.where( b ) and not me.ray( a, b, 1 ).is_empty()
	env = Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color( .004, .005, .007 ); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color.BLACK; env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED; env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_white = 8.; env.ssao_enabled = true; env.ssao_radius = .35; env.ssao_intensity = 1.6; env.ssao_light_affect = .15; env.ssao_ao_channel_affect = 0.; env.glow_enabled = true; env.glow_intensity = .16; env.glow_hdr_threshold = 1.2; var w := WorldEnvironment.new(); w.environment = env; add_child( w )
	me.scope.setup( self, me.cam, env )
	if place == "salt14" and not OS.has_environment( "NOCITY" ): city = City.new(); add_child( city ); city.setup( env, OS.has_environment( "QUICK" ) )
	elif place == "varen": city = City.new(); add_child( city ); city.setup( env, false, pl )
	elif place in HOUSE:
		out = Outside.new(); add_child( out ); out.setup( env, Vector2( 0., 11. ), Vector2( 0., 10.4 ) ); out.thunder = func( at_, wait, dist ): late.append( [ T + wait, at_, dist ] )
# ---- the others
const Foe := preload( "res://src/foe.gd" ); const Nav := preload( "res://src/nav.gd" ); var nav: Node3D; var foes := []; var guns_ := []; var told_ := {}; var step_t := 0.; var on_bark: Callable; var on_civ: Callable; var on_fall: Callable; var on_down: Callable; var aimers := []
func foe( at: Vector3, yaw: float, gun := "rifle", patrol := PackedVector3Array() ) -> CharacterBody3D:
	if nav == null: nav = Nav.new(); add_child( nav ); nav.build( pl )
	var f := Foe.new(); add_child( f ); f.setup( self, at, yaw, gun, patrol ); foes.append( f ); return f
func bark( f, what: String ): if on_bark.is_valid(): on_bark.call( f, what )
func shared( f, p: Vector3 ):  # over the radio: it takes them a moment
	for o in foes: if o != f and not o.dead and o.lastt > 1. and o.position.distance_to( f.position ) < 22.: told_[ o ] = [ T + randf_range( .5, 1.2 ), p ] if not told_.has( o ) else told_[ o ]
func noise( p: Vector3, loud: float, who = null ): for o in foes: if o != who: o.heard( p, loud )
func token( f ) -> bool:  # not all at once: two press, the others move
	aimers = aimers.filter( func( o ): return is_instance_valid( o ) and not o.dead and o.state == "fight" and ( o.sees or o.plan == "push" ) )
	if aimers.has( f ): return true
	if aimers.size() < 2: aimers.append( f ); return true
	return false
func may_shoot( f ) -> bool: return token( f )
func fallen( f ):
	if on_fall.is_valid(): on_fall.call( f )
	ears.at( "armour", f.position, 4., .8 ); ears.at( "bump", f.position, 0., .85 )
	for o in foes: if o != f and not o.dead and o.position.distance_to( f.position ) < 9.: o.fear = minf( 1., o.fear + .3 ); o.say( "down", 1. ); break
func others( dt: float ):
	if foes.is_empty(): return
	nav.step( 24 ); for o in told_.keys(): if T >= told_[ o ][ 0 ]: o.known( told_[ o ][ 1 ] ); told_.erase( o )
	step_t -= dt; if step_t <= 0. and me.v.length() > .8: step_t = .45; noise( me.position, 1.2 if me.crouch > .5 else 9. if me.v.length() > 3.4 else 4. )
	if me.shotn != shotn_: shotn_ = me.shotn; noise( me.position, 45. )
	for g in guns_: if is_instance_valid( g ) and g.global_position.distance_to( me.position + Vector3( 0, .3, 0 ) ) < .85: var q: Dictionary = g.get_meta( "gun" ); if me.me.guns.has( q.name ) and q.n > 0: me.me.guns[ q.name ].spare += q.n; q.n = 0; ears.own( "magin", -10. ); me.got = [ T, q.name ]
var shotn_ := 0
func still():  # tests turn the clock by hand
	for n in [ self, me, doors ]: n.set_physics_process( false ); n.set_process( false )
func struck( c: Object, h: Dictionary, q: Dictionary, J: float, e: float ):
	var d: Vector3 = ( q.v as Vector3 ).normalized() if q.v.length() > 1. else -h.normal
	if c.has_meta( "civ" ):
		if on_civ.is_valid(): on_civ.call()
		return
	if c == me: me.hurt( clampf( e / 1500., .2, 1.1 ) * hard_, h.position ); return
	if c.has_meta( "foe" ) and q.by != null and not me.get_rid() in q.by: return   # their own fire does not tell them where he is
	if c.has_meta( "foe" ): c.get_meta( "foe" ).hit( c.get_meta( "part" ), h.position, d, J, e ); return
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
	for q in vents: if pl.where( p ) == q.room: var r: Vector3 = p - q.p; o += Vector3( .25 * sin( T * .7 + p.x ), 0, 1. ) * 1.25 * g / ( 1. + r.length_squared() * .55 )
	return o
var seen := {}; var seent := 0.; var born := Engine.get_frames_drawn()
static var casters := 9; var castt := 0.
func dim( dt: float ):  # only so many lamps throw shadows as the card can bear: the ones nearest to him
	castt -= dt
	if castt > 0.: return
	castt = .25; var L := []
	for l in pl.lamps:
		for o in l.lights: if o is OmniLight3D and is_instance_valid( o ) and o.has_meta( "sh" ): L.append( [ o.global_position.distance_squared_to( me.position ) + ( 0. if o.visible else 1e4 ), o ] )
	L.sort_custom( func( a, b ): return a[ 0 ] < b[ 0 ] )
	for i in L.size(): var on: bool = i < casters; if L[ i ][ 1 ].shadow_enabled != on: L[ i ][ 1 ].shadow_enabled = on
func portals():  # what lies behind shut doors is not drawn: his room, the ones next to it, and further on only through what stands open or is of glass
	var here: String = pl.where( me.position ); var on := {}; on[ here ] = true; var near := []
	for q in doors.all: if q.m.room == here or q.m.get( "room2", "" ) == here: var r: String = q.m.get( "room2", "" ) if q.m.room == here else q.m.room; on[ r ] = true; near.append( r )
	for k in 2:
		for q in doors.all:
			if not ( q.a > 1. or q.m.style == "glass" ): continue
			var a: String = q.m.room; var b: String = q.m.get( "room2", "" )
			if a in near and not on.has( b ): on[ b ] = true; near.append( b )
			elif b in near and not on.has( a ): on[ a ] = true; near.append( a )
	if on == seen: return
	seen = on
	for r in pl.rooms:
		for mi in pl.rooms[ r ]: if is_instance_valid( mi ) and not mi.get_parent() in pl.hold.values(): mi.visible = on.has( r ) or r in [ "stair", "entry", "out", "" ] and mi.get_meta( "mat", "" ) != "asphalt"
	for l in pl.lamps:
		for o in l.lights: if is_instance_valid( o ) and not ( o as Node ).is_queued_for_deletion(): o.visible = on.has( l.m.room ) and o.light_energy > .001
func _physics_process( dt: float ):
	seent -= dt
	if seent <= 0. and place_ in HOUSE and Engine.get_frames_drawn() - born > 14 * pl.caught.size(): seent = .1; portals()  # first every room has to have its picture taken for the reflections
	T += dt; if city: city.step( dt, me.cam.global_position )
	if out:
		out.step( dt )
		for q in late: if T >= q[ 0 ]: ears.at( "thunder", me.position + ( q[ 1 ] as Vector3 ).normalized() * 6., clampf( 6. - 12. * log( q[ 2 ] / 900. ), -16., 5. ), clampf( 1.12 - q[ 2 ] / 9000., .7, 1.1 ), 12. ); q[ 0 ] = 1e12
		late = late.filter( func( q ): return q[ 0 ] < 1e11 )
	others( dt ); shots.step( dt ); fx.step( dt ); loose.step( dt, wind ); odd = not odd; if odd: cloths.step( dt * 2., wind, me.position, me.v, me.cam.global_position )
func _process( dt: float ):
	dim( dt )
	Body.flush(); var e: float = pl.meter( me.cam.global_transform ) * 1.1; if exp_ < 0.: exp_ = e
	exp_ = exp( lerpf( log( exp_ ), log( e ), 1. - exp( -dt * ( 1.6 if e < exp_ else .8 ) ) ) ); env.tonemap_exposure = exp_ * ( gain( exp_ ) if nvs > .55 else 1. )
	var was := nvs; nvs = move_toward( nvs, 1. if nvg else 0., dt * 2.4 ); if was != nvs: me.me.body.nv = smoothstep( 0., 1., nvs )
	if ( was < .92 and nvs >= .92 ) or ( was > .08 and nvs <= .08 ): ears.own( "catch", -11., 1.35 )
static func gain( e: float ) -> float: return lerpf( 1., 26., smoothstep( 1.2, 9., e ) )   # the tubes turn themselves up
var nvg := false; var nvs := 0.
func goggles(): nvg = not nvg; ears.own( "cloth", -9. ); ears.own( "click", -7., .8 )
