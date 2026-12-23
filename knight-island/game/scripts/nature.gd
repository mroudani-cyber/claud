class_name Nature extends Node3D
# The island as one system: weather drives water, sand, leaves and fire; whatever hits anything goes through hit(); trees, props and stones obey the core.
const MAT := [ "Water", "Sand", "Soil", "Mud", "Grass", "Leaf", "Wood", "Bark", "Stone", "Marble", "ClayTile", "Plaster", "Iron", "Steel", "Brass", "Gold", "Glass", "Cloth", "Rope", "Leather", "Flesh", "Fur", "Feather", "Bone", "Shell", "Mushroom", "Ash" ]
const RHO := { Wood = 620., Bark = 480., Stone = 2600., Shell = 1900., Iron = 7600., Steel = 7800., Brass = 8400., Cloth = 300., Leather = 860., Bone = 1700., Rope = 400. }
const PROP := { barrel = [ "Wood", 34. ], bucket = [ "Wood", 3.2 ], crate = [ "Wood", 14. ], basket = [ "Wood", 1.4 ], chest = [ "Wood", 30. ], stool = [ "Wood", 4. ], stump = [ "Wood", 90. ], stump2 = [ "Wood", 120. ], spade = [ "Wood", 2.2 ], axe = [ "Wood", 1.7 ], axe2 = [ "Wood", 2.4 ], lantern = [ "Iron", 1.6 ], picnic = [ "Wood", 5. ], bust = [ "Marble", 60. ], horse = [ "Marble", 900. ], lionhead = [ "Marble", 80. ] }
const N := 256; const DX := .09; const GROUND := 20.48; const MN := 192; const MDX := .125
var core: IslandCore; var land: Land; var skies: Skies; var scatter: Scatter; var fx: Fx; var snd: Sound; var hero: Node3D; var mate: Node3D; var cam: Camera3D
var kind := "auto"; var now_kind := "clear"; var next_t := 90.; var wind := 4.; var wind_to := 4.; var wdir := .3; var wdir_to := .3; var rain := 0.; var rain_to := 0.; var storm := 0.; var storm_to := 0.; var wet := 0.; var hour_rate := 1. / 75.; var bolt_t := 9.; var thunders: Array = []; var gust_ := 0.; var time := 0.; var clock := 0.; var shake := 0.; var season := .2
var rip_tex: ImageTexture; var gnd_tex: ImageTexture; var rip_t := 0.; var gnd_t := 0.; var energy := 0.; var solid_at := Vector3( 1e9, 0, 0 )
var bodies: Array[ RigidBody3D ] = []; var was_in := {}; var trees: Array = []; var tree_id := {}; var stumps := {}; var fires: Array = []; var animals: Array = []; var burn := {}; var shelters: Array = []; var lit := {}; var hot_t := 0.; var rate := 30.
signal fell( at: Vector3 ); signal said( t: String ); signal bitten( who: Node3D, harm: float )
const WEATHER := { clear = [ 3., 0., 0. ], breezy = [ 7.5, .10, 0. ], cloudy = [ 5.5, .42, 0. ], rain = [ 7., .72, .45 ], storm = [ 17., 1., 1. ] }
func _ready() -> void:
	core = Land.core; core.fields_setup( N, DX, MN, MDX ); core.water_wind( wind, wdir, .2, 8., .4 ); core.fields_swap(); core.fields_work( .02, 0., 0., 0., .05 ); gnd_tex = ImageTexture.create_from_image( core.ground_step( .01, 0., 0., 0. ) ); var g := RenderingServer; var P: Array = core.fields_take(); rip_tex = ImageTexture.create_from_image( P[ 6 ] ); touch_tex = ImageTexture.create_from_image( P[ 7 ] )
	for k in 2: var A := Texture2DArray.new(); A.create_from_images( [ P[ k ], P[ 2 + k ], P[ 4 + k ] ] ); wave_tex.append( A ); g.global_shader_parameter_set( [ "wave_a", "wave_b" ][ k ], A )
	g.global_shader_parameter_set( "ripple_map", rip_tex ); g.global_shader_parameter_set( "touch_map", touch_tex ); g.global_shader_parameter_set( "ground_map", gnd_tex ); g.global_shader_parameter_set( "season", season )
	shelters = [ [ Vector3( 118, 21.5, -48 ), 4.9, 26.5 ], [ Vector3( 27.4, 8.5, 147.5 ), 1.5, 10.2 ] ]; props()
# ---------------------------------------------------------------- weather
func set_weather( k: String, now := false ) -> void:
	kind = k; if k != "auto": _go( k )
	if now: wind = wind_to; rain = rain_to; storm = storm_to; wet = clampf( rain * 1.5, 0., 1. )
func _go( k: String ) -> void: now_kind = k; var w: Array = WEATHER[ k ]; wind_to = w[ 0 ] * randf_range( .85, 1.15 ); storm_to = w[ 1 ]; rain_to = w[ 2 ]; wdir_to = wdir + randf_range( -.8, .8 )
func sheltered( p: Vector3 ) -> float:
	for s: Array in shelters: if Vector2( p.x - s[ 0 ].x, p.z - s[ 0 ].z ).length() < s[ 1 ] and p.y < s[ 2 ]: return 1.
	return .55 if Land.masks( p.x, p.z ).r > .6 else 0.
func step( dt: float ) -> void:
	time += dt; clock += dt; next_t -= dt
	if kind == "auto" and next_t < 0.: next_t = randf_range( 80., 200. ); var o := { clear = [ "breezy", "cloudy", "breezy" ], breezy = [ "clear", "cloudy", "cloudy" ], cloudy = [ "rain", "breezy", "clear" ], rain = [ "storm", "cloudy", "cloudy" ], storm = [ "rain", "rain" ] }; var L: Array = o[ now_kind ]; _go( L[ randi() % L.size() ] )
	wind = lerpf( wind, wind_to, 1. - exp( -.10 * dt ) ); storm = move_toward( storm, storm_to, dt * .035 ); rain = move_toward( rain, rain_to if storm > .5 or rain_to <= 0. else 0., dt * .05 ); wdir = lerp_angle( wdir, wdir_to, 1. - exp( -.05 * dt ) ); wet = move_toward( wet, 1. if rain > .05 else 0., dt * ( rain * .05 if rain > .05 else .008 + .006 * wind * .1 ) )
	gust_ = lerpf( gust_, .5 + .5 * sin( time * .37 ) * sin( time * .91 + 1. ) * sin( time * .171 ), 1. - exp( -dt ) ); var v := wind * ( .72 + .56 * gust_ ); var d := Vector2( cos( wdir ), sin( wdir ) ); Land.wind_v = d * v; skies.storm = storm; skies.hour = fposmod( skies.hour + dt * hour_rate, 24. ); run += dt * v
	var g := RenderingServer; g.global_shader_parameter_set( "wind", Vector4( d.x, d.y, v, fposmod( run, 6000. ) ) ); g.global_shader_parameter_set( "rain", rain ); g.global_shader_parameter_set( "wet", wet ); if hero: g.global_shader_parameter_set( "hero", hero.global_position )
	if mate: g.global_shader_parameter_set( "mate", mate.global_position )
	core.weather( v, wdir, rain * 38., 14. + 6. * Skies.sun_v.y - storm * 4., maxf( Skies.sun_v.y, 0. ) * ( 1. - storm ) ); sea_t -= dt
	if sea_t < 0.: sea_t = .5; var s: Dictionary = core.sea( v, 60000. ); for k: String in Land.sea_state: if s.has( k ): Land.sea_state[ k ] = lerpf( Land.sea_state[ k ], s[ k ], .06 )
	g.global_shader_parameter_set( "sea", Vector4( minf( Land.sea_state.height, 2.6 ), Land.sea_state.period, maxf( Land.sea_state.length, 6. ), Land.sea_state.white ) )
	var e := cam.global_position if cam else Vector3.ZERO; var night := 1. - smoothstep( 5.6, 7., skies.hour ) + smoothstep( 18.6, 20., skies.hour ); var sh := sheltered( e )
	fx.set_air( "rain", rain ); fx.set_air( "land", rain ); fx.set_air( "leaves", clampf( core.leaf_loss( v, .5 ) * 160. + smoothstep( 5., 17., v ) * .7, 0.02, 1. ) ); fx.set_air( "sand", smoothstep( 6.5, 15., v ) * ( 1. - wet ) ); fx.set_air( "motes", ( 1. - rain ) * ( 1. - night ) * ( 1. - storm ) ); fx.set_air( "flies", night * ( 1. - rain ) * smoothstep( 9., 4., v ) ); fx.set_air( "butterflies", ( 1. - night ) * ( 1. - rain ) * smoothstep( 8., 5., v ) ); fx.set_air( "spindrift", smoothstep( 9., 18., v ) )
	bed_t -= dt
	if bed_t < 0.:
		bed_t = .1; var m := Land.masks( e.x, e.z ); var shore := smoothstep( 34., 1., e.y ) * smoothstep( 300., 430., Vector2( e.x, e.z ).length() ) + smoothstep( 9., 1., e.y ) * .25; var st := 0.; var fa := 0.
		for q: Array in Land.info.river: var dd := Vector2( q[ 0 ] - e.x, -q[ 1 ] - e.z ).length(); st = maxf( st, smoothstep( 32., 3., dd ) )
		for q: Vector3 in falls_at: fa = maxf( fa, smoothstep( 130., 8., e.distance_to( q ) ) )
		snd.bed( "wind", smoothstep( 1., 18., v ) * .75 + .03, .1 ); snd.bed( "leaves", smoothstep( 2., 15., v ) * ( .25 + m.r * .7 ), .1 ); snd.bed( "stream", st * .30, .1 ); snd.bed( "falls", fa * fa * .75, .1 ); snd.bed( "sea", shore * ( .35 + .05 * v ), .1 ); snd.bed( "rain", minf( rain * 1.6, .8 ) * .55 * ( 1. - .5 * sh ), .1 ); snd.bed( "downpour", smoothstep( .5, 1., rain ) * .5, .1 ); snd.bed( "crickets", night * ( 1. - rain ) * .10 * smoothstep( .8, .1, shore ), .1 )
	_lightning( dt ); _water( dt ); _trees( dt ); _loose( dt ); _fires( dt )
	hot_t -= dt
	if hot_t < 0.: hot_t = .25; _core_events( core.world_step( .25 ) )
	shake = maxf( 0., shake - dt * 1.7 )
	if hero and hero.global_position.distance_to( solid_at ) > 6.: solid_at = hero.global_position; scatter.solids( solid_at )
var loud := false; var sea_t := 0.; var bed_t := 0.; var run := 20.
var falls_at: Array = []
func _lightning( dt: float ) -> void:
	if storm > .8 and rain > .5:
		bolt_t -= dt
		if bolt_t < 0.: bolt_t = randf_range( 5., 19. ); var a := randf() * TAU; var near := randf() < .22; var d := randf_range( 45., 120. ) if near else randf_range( 300., 2200. ); var e := cam.global_position; strike_sky( Vector3( e.x + cos( a ) * d, 0, e.z + sin( a ) * d ), near )
	for t: Array in thunders.duplicate():
		t[ 0 ] -= dt
		if t[ 0 ] < 0.: thunders.erase( t ); Sound.ui( "thunder", t[ 1 ] ); shake = maxf( shake, t[ 2 ] )
func strike_sky( p: Vector3, near: bool ) -> void:
	skies.flash = 1.; skies.bolt_at = Vector3( p.x - cam.global_position.x, skies.clouds.deck.x + 500., p.z - cam.global_position.z ); var d := Vector2( p.x - cam.global_position.x, p.z - cam.global_position.z ).length(); thunders.append( [ d / 343., lerpf( 2., -16., clampf( d / 1800., 0., 1. ) ), .5 if near else 0. ] )
	if not near: return
	var best := -1; var bs := ""; var by := -1.
	for s: String in [ "fir", "broad" ]: for i: int in scatter.around( s, p, 30. ): var t := scatter.xform( s, i ); var y := t.origin.y + t.basis.y.length() * 10.; if y > by: by = y; best = i; bs = s
	p.y = maxf( Land.height( p.x, p.z ), 0. )
	if best >= 0: p = scatter.xform( bs, best ).origin; ignite_tree( bs, best ); var tr := tree_of( bs, best ); tr.shock = randf() < .5
	bolt( p ); core.lightning( p.x, p.z ); core.noise( p.x, p.z, 165. )
	if Land.water_level( p.x, p.z ) > p.y: splash( p, 60., 40. )
func bolt( p: Vector3 ) -> void:
	var s := SurfaceTool.new(); s.begin( Mesh.PRIMITIVE_TRIANGLES ); var q := p + Vector3( randf_range( -60, 60 ), maxf( skies.clouds.deck.x + 40. - p.y, 200. ), randf_range( -60, 60 ) ); var a := q; var side := ( cam.global_transform.basis.x ); 
	for i in 26:
		var k := ( i + 1 ) / 26.; var b := q.lerp( p, k ) + Vector3( randf_range( -6, 6 ), 0, randf_range( -6, 6 ) ) * ( 1. - k ) * 1.4; var w := side * lerpf( .5, .16, k )
		for v: Vector3 in [ a - w, a + w, b + w, a - w, b + w, b - w ]: s.add_vertex( v )
		a = b
	var m := MeshInstance3D.new(); m.mesh = s.commit(); var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.albedo_color = Color( 9, 10, 14 ); mt.cull_mode = BaseMaterial3D.CULL_DISABLED; mt.disable_fog = true; m.material_override = mt; m.cast_shadow = 0; add_child( m ); fx.light( p + Vector3.UP * 4., Color( .75, .82, 1. ), 40., 60., 7. ); get_tree().create_timer( .16 ).timeout.connect( m.queue_free )
# ---------------------------------------------------------------- water and the ground's memory
var wave_tex: Array[ Texture2DArray ] = []; var touch_tex: ImageTexture; var job := -1; var blind := DisplayServer.get_name() == "headless"; var owed := 0.; var tide := 0.
func _exit_tree() -> void: if job >= 0: WorkerThreadPool.wait_for_task_completion( job ); job = -1
func _water( dt: float ) -> void:  # sea, pool and meadow are worked out on another core; here the finished step goes to the screen and the next one starts
	if hero == null: return
	var h := hero.global_position; gnd_t += dt; owed += dt; tide = fposmod( tide + dt, 7300. ); var g := RenderingServer; var v := wind; var lake := Vector2( lerpf( .10, .60, smoothstep( 3., 16., v ) ), lerpf( .60, 1.30, smoothstep( 1.5, 10., v ) ) ); var br := clampf( .40 + .42 * Land.sea_state.height, .4, 1.35 ); var d := Land.wind_v.normalized()
	g.global_shader_parameter_set( "wtime", tide ); g.global_shader_parameter_set( "swell", Vector4( lake.x, lake.y, br, Land.sea_state.white ) ); core.sea_look( tide, lake.x, lake.y, br, d.x, d.y, fposmod( run, 6000. ) )
	if job >= 0 and ( blind or WorkerThreadPool.is_task_completed( job ) ):  # with no screen time runs faster than the clock, so wait for the answer
		WorkerThreadPool.wait_for_task_completion( job ); job = -1; var P: Array = core.fields_take()
		for k in 6: wave_tex[ k % 2 ].update_layer( P[ k ], k / 2 )
		rip_tex.update( P[ 6 ] ); touch_tex.update( P[ 7 ] ); g.global_shader_parameter_set( "ripple_rect", Vector4( P[ 8 ].x, P[ 8 ].y, N * DX, 1. ) )
	if job < 0: core.water_wind( v, wdir, minf( Land.sea_state.height, 2.6 ), clampf( Land.sea_state.length, 6., 70. ), .34 + .5 * storm ); core.fields_swap(); job = WorkerThreadPool.add_task( core.fields_work.bind( minf( owed, .1 ), h.x, h.z, rain, .014 ), true ); owed = 0.
	if gnd_t > .066: gnd_tex.update( core.ground_step( gnd_t, h.x, h.z, .010 + rain * .06 + maxf( 0., Land.wind_v.length() - 6. ) * .006 ) ); gnd_t = 0.
func splash( p: Vector3, mass: float, speed: float, loud := true ) -> Dictionary:
	var wl := Land.water_level( p.x, p.z ); var dep := maxf( wl - Land.height( p.x, p.z ), .02 ); var s: Dictionary = core.water_hit( p.x, p.z, mass, speed, dep ); var at := Vector3( p.x, wl + .01, p.z ); if cam.global_position.distance_to( at ) < 90.: fx.splash( at, s.radius, s.height )
	if loud: Sound.play( "splash" if mass > 4. else "plop", at, clampf( -14. + 5. * log( maxf( mass * speed, .1 ) ), -18., 6. ), 1., 6. )
	return s
func in_water( p: Vector3 ) -> float: return Land.water_level( p.x, p.z ) - p.y  # how deep a point is, negative above
func footstep( who: Actor, p: Vector3, hard: float ) -> void:
	var wl := Land.water_level( p.x, p.z ); var g := Land.height( p.x, p.z ); var y := who.global_position.y; var srf := Land.surface( p.x, p.z ); var steel := who.who == "knight"
	if wl > y + .02:
		var d := wl - y
		if d < .35: core.water_hit( p.x, p.z, 1.2 + 4. * d, .8 + hard * 2.2, maxf( d, .05 ) )
		Sound.play( "step_water", p, -12. + hard * 10., 1. if d < .3 else .8 )
		if hard > .5 or d < .3: fx.puff( "drops", Vector3( p.x, wl, p.z ) )
		
	else:
		var built := y > g + .12; if built: srf = "wood" if p.x < -100. or p.distance_to( Vector3( 31, 9, 150 ) ) < 9. else "stone"
		else:
			var soft: float = { sand = 1., soil = .55 + .4 * wet, grass = .15 + .35 * wet, leaves = .2, stone = 0. }.get( srf, .2 ); core.ground_stamp( p.x, p.z, .155, .062, atan2( cos( who.rotation.y ), sin( who.rotation.y ) ), soft * ( .6 + .4 * hard ), .85, 0. if who.soak < .3 else .8 ); if srf in [ "soil", "grass" ] and wet > .5: who.mud = minf( who.mud + .012 * hard, .8 )
			if srf == "sand" and hard > .4: fx.puff( "sand", p, Vector3( 0, 1, 0 ) - who.global_basis.z * .8, .45 * hard )
			if srf == "soil" and hard > .7 and wet < .4: fx.puff( "dust", p, Vector3.UP, .5 )
		Sound.play( "step_" + srf, p, -17. + hard * 10. + ( 2. if steel else -5. ), .92 if steel else 1.12, 5. )
	if steel: Sound.play( "armour", p + Vector3.UP, -24. + hard * 11., 1., 5. )
	core.noise( p.x, p.z, 48. + hard * 26. if steel else 38. + hard * 16. )
# ---------------------------------------------------------------- a ray through the world, and what a blow does
func ray( a: Vector3, b: Vector3, mask := 1 | 2 | 8 | 16 | 32, skip: Array = [] ) -> Dictionary:
	var sp := get_world_3d().direct_space_state; var q := PhysicsRayQueryParameters3D.create( a, b, mask ); q.exclude = skip; var r := sp.intersect_ray( q ); var to: Vector3 = r.position if r else b; var o := {}; var L := a.distance_to( to ); var wa := in_water( a ); var last := a
	if wa < 0.:
		var n := mini( int( L / 1.4 ) + 1, 90 )
		for i in range( 1, n + 1 ):
			var p := a.lerp( to, float( i ) / n )
			if in_water( p ) > 0. and Land.water_level( p.x, p.z ) > Land.height( p.x, p.z ):
				for k in 6:
					var m := last.lerp( p, .5 )
					if in_water( m ) > 0.: p = m
					else: last = m
				return { pos = p, normal = Vector3.UP, mat = "Water", under = r, dist = a.distance_to( p ) }
			last = p
	if r.is_empty(): return {}
	o = { pos = r.position, normal = r.normal, dist = L, node = r.collider, mat = "Soil" }; var c: Object = r.collider
	if c.has_meta( "list" ): var e: Array = c.get_meta( "list" )[ clampi( r.shape, 0, c.get_meta( "list" ).size() - 1 ) ]; o.set = e[ 0 ]; o.idx = e[ 1 ]; o.var = e[ 2 ]; o.mat = "Bark" if Scatter.TREE.has( e[ 0 ] ) else "Wood" if e[ 0 ] in [ "log", "stump", "stump2" ] else "Stone"
	elif c.has_meta( "mat" ): var m: String = c.get_meta( "mat" ); o.mat = m if m != "ground" else { water = "Soil", stone = "Stone", sand = "Sand", soil = "Soil", grass = "Grass", leaves = "Soil" }[ Land.surface( r.position.x, r.position.z ) ]
	elif c is Actor: o.mat = "Steel" if ( c as Actor ).who == "knight" else "Cloth"
	if c.has_meta( "beast" ): o.beast = c.get_meta( "beast" ); o.mat = "Fur"
	return o
func hit( r: Dictionary, dir: Vector3, b: Dictionary ) -> int:  # b: mat, mass, speed, edge, sharp. Answers the core's outcome.
	if r.is_empty(): return 0
	var p: Vector3 = r.pos; var n: Vector3 = r.normal; var E: float = .5 * b.mass * b.speed * b.speed; var bullet: bool = b.speed > 90.; var m: String = r.mat; var db: float = -9. + ( 0. if bullet else 4. ); core.noise( p.x, p.z, 78. )
	if m == "Water":
		var s := splash( p, b.mass, b.speed ); fx.puff( "spray", p, Vector3.UP, 1.3 if bullet else 1.8 )
		if r.under and r.under.has( "position" ) and p.distance_to( r.under.position ) < 1.2: core.ground_stamp( r.under.position.x, r.under.position.z, .06, .06, 0., .5, 0., 0. )
		return 10 if s else 10
	var wetness := wet; var S: Dictionary = core.strike( MAT.find( m ), 400. if not r.has( "node" ) or not r.node is RigidBody3D else ( r.node as RigidBody3D ).mass, 1., wetness, .3, MAT.find( b.mat ), b.mass, b.speed, b.edge, b.sharp ); var out: int = S.out
	if r.has( "beast" ) and r.beast is Horde.Ashen: r.beast.hurt( E, p, dir ); return out
	if r.has( "beast" ): r.beast.hurt( E, p, dir ); fx.puff( "fur", p, n - dir * .3, 1. ); Sound.play( "thump", p, -4. ); return out
	if r.node is Actor: Sound.play( "clang" if m == "Steel" else "thump", p, -6. ); ( r.node as Actor ).act( "hit", 1., true ); return out
	if r.has( "set" ) and Scatter.TREE.has( r.set ): _chop( r, dir, b, bullet ); return out
	match m:
		"Grass", "Soil", "Mud", "Sand":
			fx.puff( "sand" if m == "Sand" else "dust", p, n, 1.1 if bullet else .8, Color( 0, 0, 0, 0 ) if m == "Sand" or wet < .4 else Color( .20, .15, .10 ) ); if m == "Grass": fx.puff( "leaf", p, n, .5 )
			Sound.play( "dirt", p, db ); core.ground_stamp( p.x, p.z, .07 if bullet else .16, .07 if bullet else .05, atan2( dir.x, dir.z ), .9, .6, 0. ); if bullet: fx.mark( p, n, .09, hole(), Color( .10, .07, .05 ) )
		"Stone", "Marble", "ClayTile", "Plaster", "Shell", "Bone":
			fx.puff( "stone", p, n, 1.2 if bullet else .7, Color( .80, .78, .72 ) if m in [ "Marble", "Plaster" ] else Color( .50, .28, .18 ) if m == "ClayTile" else Color( 0, 0, 0, 0 ) ); Sound.play( "stone", p, db ); if m != "Plaster" and b.mat in [ "Steel", "Iron", "Brass" ]: fx.puff( "spark", p, n + dir.bounce( n ) ); 
			fx.mark( p, n, .10 if bullet else .16, hole(), Color( .70, .68, .64 ) if m != "Plaster" else Color( .45, .40, .34 ) ); if bullet and absf( dir.dot( n ) ) < .45: Sound.play( "ricochet", p, -9. )
			if not bullet and m in [ "Stone", "Marble" ]: Sound.play( "clang", p, -8. )
		"Wood", "Bark": fx.puff( "wood", p, n, 1.2 ); Sound.play( "chop", p, db ); fx.mark( p, n, .07 if bullet else .20, hole() if bullet else slit(), Color( .10, .07, .04 ) if bullet else Color( .62, .46, .27 ) )
		"Iron", "Steel", "Brass", "Gold": fx.puff( "spark", p, n ); Sound.play( "clang", p, db ); fx.mark( p, n, .05, hole(), Color( .08, .08, .08 ) ); if bullet: Sound.play( "ricochet", p, -10. )
		"Glass": fx.puff( "stone", p, n, .6, Color( .8, .9, .9 ) ); Sound.play( "case", p, 0., .8 ); Sound.play( "case", p, -3., 1.2 )
		_: fx.puff( "fur", p, n, .8, Color( .5, .45, .38 ) ); Sound.play( "thump", p, db )
	if r.node is RigidBody3D: var rb: RigidBody3D = r.node; var J: float = b.mass * b.speed * ( 1.6 if not bullet else 1. ); rb.sleeping = false; rb.apply_impulse( dir * minf( J, rb.mass * 9. ), p - rb.global_position ); rb.set_meta( "hurt", rb.get_meta( "hurt", 0. ) + E ); if rb.has_meta( "breaks" ) and rb.get_meta( "hurt" ) > 22. * rb.mass: shatter( rb, dir )  # blows add up; staves give in the end
	return out
static var hole_: ImageTexture; static var slit_: ImageTexture
static func hole() -> ImageTexture:
	if hole_: return hole_
	var im := Image.create( 64, 64, true, Image.FORMAT_RGBA8 ); var g := RandomNumberGenerator.new(); g.seed = 3; var R := []; for i in 24: R.append( g.randf_range( .55, 1. ) )
	for y in 64: for x in 64: var d := Vector2( x - 31.5, y - 31.5 ) / 32.; var a := fposmod( d.angle() / TAU, 1. ) * 24.; var i := int( a ); var r: float = lerpf( R[ i ], R[ ( i + 1 ) % 24 ], a - i ); var l := d.length(); im.set_pixel( x, y, Color( 1, 1, 1, 1. ) * lerpf( .15, 1., smoothstep( .14, .34, l ) ) * Color( 1, 1, 1, 1 ) ); var c := im.get_pixel( x, y ); c.a = smoothstep( r, r * .5, l ); im.set_pixel( x, y, c )
	im.generate_mipmaps(); hole_ = ImageTexture.create_from_image( im ); return hole_
static func slit() -> ImageTexture:
	if slit_: return slit_
	var im := Image.create( 64, 64, true, Image.FORMAT_RGBA8 ); for y in 64: for x in 64: var u := absf( x - 31.5 ) / 32.; var v := absf( y - 31.5 ) / 32.; var w := .22 * ( 1. - u * u ); var c := lerpf( .35, 1., smoothstep( .0, w, v ) ); im.set_pixel( x, y, Color( c, c, c, smoothstep( w, w * .7, v ) ) )
	im.generate_mipmaps(); slit_ = ImageTexture.create_from_image( im ); return slit_
# ---------------------------------------------------------------- trees
func tree_of( s: String, i: int ) -> Dictionary:
	var k := s + str( i ); if tree_id.has( k ): return tree_id[ k ]
	var x := scatter.xform( s, i ); var v := scatter.variant( s, i ); var sc := x.basis.y.length(); var mesh: Mesh = scatter.meshes[ s + "0" ][ v ]; var H: float = mesh.get_aabb().size.y * sc; var r := Scatter.trunk_r( s, v ) * sc; var t := { set = s, idx = i, v = v, x = x, H = H, r = r, id = core.tree_add( r * 2., H, mesh.get_aabb().size.x * sc * .5 ), cut = 0., state = 0, node = null, cy = .55 if r > .1 else .15, shock = false, t = 0., chips = 0 }; tree_id[ k ] = t; trees.append( t ); return t
func _chop( r: Dictionary, dir: Vector3, b: Dictionary, bullet: bool ) -> void:
	var t := tree_of( r.set, r.idx ); var p: Vector3 = r.pos; var n: Vector3 = r.normal; if t.state > 0: return
	if t.chips == 0: t.cy = clampf( p.y - t.x.origin.y, .18, 1.6 )
	t.chips += 1; var was: float = t.cut; t.cut = core.tree_chop( t.id, MAT.find( b.mat ), b.mass * ( 1. if bullet else 28. * pow( maxf( t.r, .05 ) / .265, 1.5 ) ), b.speed, b.edge, b.sharp, atan2( dir.z, dir.x ) ); fx.puff( "wood", p, n, 1.6 if not bullet else 1.1 ); Sound.play( "chop", p, 0. if not bullet else -5., clampf( 1.25 - t.r * .7, .7, 1.4 ) ); fx.mark( p, n, clampf( t.r * 1.1, .10, .42 ) if not bullet else .06, slit() if not bullet else hole(), Color( .72, .54, .32 ) if not bullet else Color( .16, .11, .07 ), 600. ); shiver( t, .4 + b.mass * .2 )
	if loud: print( "chop ", t.set, t.idx, " id ", t.id, " state ", t.state, " cut ", t.cut, " v ", b.speed, " x ", t.x.origin, " r ", t.r )
	if was < .55 and t.cut >= .55: Sound.play( "creak", p, 0. ); said.emit( "It leans" )
func shiver( t: Dictionary, k: float ) -> void: if t.H > 2.: fx.puff( "burst", t.x.origin + Vector3.UP * minf( t.H * .45, 7. ), Vector3.DOWN, clampf( k, .3, 1.4 ) )
func _trees( dt: float ) -> void:
	for t: Dictionary in trees:
		if t.state >= 3 or ( t.state == 0 and t.cut <= 0. and not t.shock and Land.wind_v.length() < 15. ): continue
		if t.shock and t.state == 0: t.shock = false; core.tree_chop( t.id, 13, 60., 40., .3, 1., randf() * TAU )
		var S: Array = core.tree_step( t.id, dt )
		if S.is_empty(): continue
		if t.state == 0 and S[ 0 ] >= 1: _fell( t )
		if t.state == 1:
			var a: float = S[ 1 ]; var d := Vector3( cos( S[ 2 ] ), 0, sin( S[ 2 ] ) ); t.t += dt; t.dir = d; var lift := smoothstep( 0., .6, t.t ); var ground := Land.normal( t.x.origin.x, t.x.origin.z ); var slope := asin( clampf( ground.dot( d ), -1., 1. ) ); var full := PI * .5 + slope - .02; a = minf( a, full ); var piv: Vector3 = t.x.origin + Vector3.UP * t.cy * lift * .8; ( t.node as Node3D ).global_transform = Transform3D( Basis( Vector3.UP.cross( d ).normalized(), a ) * t.x.basis, piv )
			if S[ 0 ] >= 2 or a >= full - .001: _landed( t, S[ 4 ] )
func _still( n: String, leaves: float ) -> ShaderMaterial:  # dead wood does not bend in the wind: stump and log are solid, only the needles still tremble
	var m: ShaderMaterial = Mats.scan( n, Vector2( 0, 1e5 ), true ).duplicate(); m.resource_name = n; m.set_shader_parameter( "stiff", 0. if "bark" in n or "trunk" in n or leaves <= 0. else leaves ); return m
func _fell( t: Dictionary ) -> void:
	t.state = 1; t.t = 0.; scatter.mark( t.set, t.idx, 1, 1. ); scatter.rebuild_solids( t.set, t.idx ); solid_at = Vector3( 1e9, 0, 0 ); var n := Node3D.new(); add_child( n ); n.global_transform = t.x; t.node = n; var src: ArrayMesh = scatter.meshes[ t.set + "0" ][ t.v ]; var m: ArrayMesh = src.duplicate()
	for s in m.get_surface_count(): var q_ := _still( ( src.surface_get_material( s ) as Material ).resource_name, .30 ); m.surface_set_material( s, q_ )
	var i := MeshInstance3D.new(); i.mesh = m; n.add_child( i ); t.mesh = i; var sc: float = t.x.basis.y.length(); n.add_child( _face( t.r / sc * 1.04, Vector3( 0, .01, 0 ), true ) )
	var st := Node3D.new(); add_child( st ); st.global_position = t.x.origin; var c := MeshInstance3D.new(); var cm := CylinderMesh.new(); cm.top_radius = t.r * 1.0; cm.bottom_radius = t.r * 1.25; cm.height = t.cy + .5; cm.cap_top = false; cm.cap_bottom = false; cm.radial_segments = 20; c.mesh = cm; c.position.y = ( t.cy - .5 ) * .5; var bark: ShaderMaterial = null; for s in src.get_surface_count(): var q: ShaderMaterial = src.surface_get_material( s ); if "bark" in q.resource_name or "trunk" in q.resource_name: bark = q
	c.material_override = _still( bark.resource_name if bark else "bark_pine", 0. ); ( c.material_override as ShaderMaterial ).set_shader_parameter( "has_col", 0. ); st.add_child( c ); st.add_child( _face( t.r, Vector3( 0, t.cy, 0 ), false ) ); var sb := StaticBody3D.new(); sb.set_meta( "mat", "Wood" ); var cs := CollisionShape3D.new(); var cy := CylinderShape3D.new(); cy.radius = t.r * 1.1; cy.height = t.cy + .5; cs.shape = cy; cs.position.y = ( t.cy - .5 ) * .5; sb.add_child( cs ); st.add_child( sb )
	if t.r > .1: Sound.play( "crack", t.x.origin + Vector3.UP, 4., 1., 14. ); Sound.play( "treefall", t.x.origin + Vector3.UP * 3., 3., clampf( 1.3 - t.H * .02, .7, 1.4 ), 18. )
	else: Sound.play( "crack", t.x.origin + Vector3.UP, -8., 1.5 )
	core.noise( t.x.origin.x, t.x.origin.z, 96. ); shiver( t, 1.2 ); fell.emit( t.x.origin )
func _face( r: float, p: Vector3, down: bool ) -> MeshInstance3D:
	var f := MeshInstance3D.new()
	var d := CylinderMesh.new()
	d.top_radius = r
	d.bottom_radius = r
	d.height = .012
	d.radial_segments = 22
	f.mesh = d
	f.scale = Vector3.ONE
	var m := ShaderMaterial.new()
	m.shader = load( "res://shaders/rings.gdshader" )
	m.set_shader_parameter( "seed", randf() )
	f.material_override = m
	f.position = p
	if down: f.rotation.x = PI
	return f
func _landed( t: Dictionary, E: float ) -> void:  # from here it is a loose log with a crown: it rolls, slides, floats
	t.state = 3; var n: Node3D = t.node; var d: Vector3 = t.dir; var p: Vector3 = n.global_position; var big: float = clampf( t.H / 14., .15, 1.6 )
	for k in 3:
		var q: Vector3 = p + d * t.H * ( .3 + .3 * k ); q.y = Land.height( q.x, q.z ); var wl := Land.water_level( q.x, q.z ); 
		if wl > q.y + .05: splash( q, 120. * big, 8. )
		else: fx.puff( "dust", q + Vector3.UP * .2, Vector3.UP, 3.2 * big )
	fx.puff( "burst", p + d * t.H * .7 + Vector3.UP, Vector3.UP, 1.5 * big ); shake = maxf( shake, .55 * big * smoothstep( 40., 5., cam.global_position.distance_to( p + d * t.H * .5 ) ) ); core.noise( p.x, p.z, 105. )
	var rb := RigidBody3D.new(); rb.collision_layer = 8; rb.collision_mask = 1 | 8; rb.mass = clampf( core.tree_mass( t.id ), 4., 4000. ); rb.set_meta( "mat", "Bark" ); rb.set_meta( "vol", rb.mass / 620. ); rb.set_meta( "h", t.r * 2. ); rb.set_meta( "log", t ); rb.angular_damp = 1.4; rb.linear_damp = .25; var sl := PhysicsMaterial.new(); sl.friction = .45; rb.physics_material_override = sl; rb.contact_monitor = true; rb.max_contacts_reported = 6; add_child( rb ); var L: float = t.H * .82; var ax := n.global_basis.y.normalized(); rb.global_transform = Transform3D( n.global_basis.orthonormalized(), p + ax * L * .5 ); n.reparent( rb, true )
	for k in 3: var cs := CollisionShape3D.new(); var cy := CylinderShape3D.new(); cy.radius = t.r * [ 1., .78, .5 ][ k ]; cy.height = L / 3.; cs.shape = cy; cs.position = Vector3( 0, ( k - 1 ) * L / 3., 0 ); rb.add_child( cs )
	if t.H > 3. and t.set != "broad": var cr := CollisionShape3D.new(); var sp := SphereShape3D.new(); sp.radius = clampf( t.H * .05, .2, .8 ); cr.shape = sp; cr.position = Vector3( 0, L * .30, 0 ); rb.add_child( cr )
	bodies.append( rb ); for w in 5: get_tree().create_timer( 1.2 + w * 1.1 ).timeout.connect( _unhang.bind( rb, L ) )
func _unhang( rb: RigidBody3D, L: float ) -> void:  # caught in a neighbour's crown: the branch that holds it gives way
	if not is_instance_valid( rb ) or rb.linear_velocity.length() > .5: return
	var o := rb.global_position; var hang := o.y - Land.height( o.x, o.z ); if hang < maxf( 1.2, L * .12 ): return
	for b in rb.get_colliding_bodies(): if b != self and b.get_meta( "mat", "" ) != "" or b is RigidBody3D: rb.add_collision_exception_with( b )
	rb.sleeping = false; rb.apply_central_impulse( Vector3( randf() - .5, -1., randf() - .5 ) * rb.mass ); Sound.play( "crack", o, -4., 1.1 )
# ---------------------------------------------------------------- loose things
func props() -> void:
	for f: String in [ "cottage", "camp" ]:
		for q: Dictionary in JSON.parse_string( FileAccess.get_file_as_string( "res://places/%s_props.json" % f ) ):
			var tag: String = q.tag; var at := Vector3( q.at[ 0 ], q.at[ 1 ], q.at[ 2 ] )
			if tag == "firepit":
				var s := Node3D.new(); add_child( s ); s.position = at; s.rotation.y = q.yaw; var L := _meshes( tag, q.size ); L.pop_back()
				for m: Mesh in L: var i := MeshInstance3D.new(); i.mesh = m; s.add_child( i )
				fire( at + Vector3( 0, .12, 0 ), .8, -1., true ); continue
			if PROP.has( tag ):
				var b := prop( tag, at + Vector3( 0, .03, 0 ), q.yaw, q.size )
				if tag == "lantern": lamp( b )
static var cached := {}
func _meshes( tag: String, size: Array ) -> Array:
	var g := Scatter.glb( "res://models/%s.glb" % tag ); var out := []; var bb := AABB(); var first := true
	for k: String in g: var a: AABB = g[ k ].get_aabb(); bb = a if first else bb.merge( a ); first = false
	for k: String in g:
		var m: ArrayMesh = g[ k ].duplicate()
		for s in m.get_surface_count(): m.surface_set_material( s, Mats.scan( m.surface_get_material( s ).resource_name, Vector2( 0, 1e5 ), true ) )
		out.append( m )
	out.append( bb ); return out
func prop( tag: String, at: Vector3, yaw: float, size: Array ) -> RigidBody3D:
	var L := _meshes( tag, size ); var bb: AABB = L.pop_back(); var P: Array = PROP[ tag ]; var s: float = maxf( size[ 0 ], maxf( size[ 1 ], size[ 2 ] ) ) / maxf( maxf( bb.size.x, bb.size.y ), bb.size.z ); s = clampf( s, .2, 5. ); if absf( s - 1. ) < .12: s = 1.
	return _body( L, P[ 0 ], P[ 1 ], Transform3D( Basis( Vector3.UP, yaw ), at ), s, bb, tag )
func _body( L: Array, mat: String, mass_: float, x: Transform3D, s: float, bb: AABB, tag: String, hull: Mesh = null ) -> RigidBody3D:
	var b := RigidBody3D.new(); b.collision_layer = 8; b.collision_mask = 1 | 2 | 8; b.mass = mass_; b.set_meta( "mat", mat ); b.set_meta( "tag", tag ); b.set_meta( "vol", mass_ / ( RHO.get( mat, 600. ) * ( .45 if tag in [ "barrel", "bucket", "crate", "chest" ] else 1. ) ) ); b.set_meta( "h", minf( bb.size.y, minf( bb.size.x, bb.size.z ) * 2. ) * s ); b.linear_damp = .08; b.angular_damp = .35; b.can_sleep = true; var pm := PhysicsMaterial.new(); pm.friction = .7; pm.bounce = { Wood = .28, Stone = .2, Iron = .15 }.get( mat, .2 ); b.physics_material_override = pm; b.contact_monitor = true; b.max_contacts_reported = 2; b.body_entered.connect( _knock.bind( b ) )
	if tag in [ "barrel", "crate", "bucket", "basket", "stool" ]: b.set_meta( "breaks", true )
	var c0 := bb.get_center() * s
	for m: Mesh in L:
		var i := MeshInstance3D.new()
		i.mesh = m
		i.scale = Vector3.ONE * s
		i.position = -c0
		b.add_child( i )
		var cs := CollisionShape3D.new()
		var h := ( hull if hull else m ).create_convex_shape( true, true ) as ConvexPolygonShape3D
		var hp := h.points
		for k in hp.size(): hp[ k ] = hp[ k ] * s - c0
		var h2 := ConvexPolygonShape3D.new(); h2.points = hp; cs.shape = h2; b.add_child( cs )
	add_child( b ); b.global_transform = x * Transform3D( Basis(), c0 ); bodies.append( b ); var id: int = core.thing_add( MAT.find( mat ), mass_, bb.size.length() * s * .4, x.origin.x, x.origin.z, x.origin.y, false ); b.set_meta( "id", id ); burn[ id ] = b; return b
func forget( b: RigidBody3D ) -> void: bodies.erase( b ); was_in.erase( b ); burn.erase( b.get_meta( "id", -1 ) ); core.thing_drop( b.get_meta( "id", -1 ) ); b.queue_free()  # it lies among the scenery again
func lamp( b: RigidBody3D ) -> void: var l := OmniLight3D.new(); l.light_color = Color( 1., .66, .34 ); l.omni_range = 7.; l.light_energy = 1.1; b.add_child( l ); b.set_meta( "lamp", l )
func _knock( other: Node, b: RigidBody3D ) -> void:
	var v := b.linear_velocity.length() + b.angular_velocity.length() * .2; if v < .7 or time - float( b.get_meta( "kt", -1. ) ) < .12: return
	b.set_meta( "kt", time ); var m: String = b.get_meta( "mat" ); Sound.play( { Wood = "chop", Bark = "chop", Stone = "stone", Marble = "stone", Iron = "clang", Steel = "clang", Brass = "case", Shell = "stone" }.get( m, "thump" ), b.global_position, clampf( -26. + v * 3.2 + log( b.mass + 1. ) * 2., -28., 2. ), clampf( 1.5 - log( b.mass + 1. ) * .16, .7, 1.5 ), 5. ); core.noise( b.global_position.x, b.global_position.z, 45. + v * 4. )
	if other is RigidBody3D: ( other as RigidBody3D ).sleeping = false
	if v > 11. and b.has_meta( "breaks" ): shatter.call_deferred( b, b.linear_velocity.normalized() )
func shatter( b: RigidBody3D, dir: Vector3 ) -> void:  # staves and boards, each its own body
	if b.is_queued_for_deletion(): return
	var p := b.global_position; bodies.erase( b ); burn.erase( b.get_meta( "id", -1 ) ); fx.puff( "wood", p, Vector3.UP, 2.6 ); fx.puff( "dust", p, Vector3.UP, 1.2 ); Sound.play( "crack", p, 0. ); Sound.play( "chop", p, 0., .8 ); var h: float = maxf( b.get_meta( "h", .5 ), .25 )
	for i in 9:
		var s := RigidBody3D.new(); s.collision_layer = 8; s.collision_mask = 1 | 8; s.mass = b.mass / 10.; s.set_meta( "mat", "Wood" ); s.set_meta( "vol", s.mass / 560. ); s.set_meta( "h", .06 ); s.set_meta( "die", time + 40. ); var m := MeshInstance3D.new(); var bx := BoxMesh.new(); bx.size = Vector3( randf_range( .06, .11 ), h * randf_range( .5, 1. ), .022 ); m.mesh = bx; m.material_override = Mats.house( "wood", true ); var cs := CollisionShape3D.new(); var bs := BoxShape3D.new(); bs.size = bx.size; cs.shape = bs; s.add_child( m ); s.add_child( cs ); add_child( s ); var a := i * TAU / 9.; s.global_position = p + b.global_basis * Vector3( cos( a ), 0, sin( a ) ) * .22; s.global_basis = b.global_basis.orthonormalized() * Basis( Vector3.UP, -a ); s.linear_velocity = b.linear_velocity * .5 + Vector3( cos( a ), randf_range( .5, 1.6 ), sin( a ) ) * randf_range( 1., 2.6 ) + dir * 1.6; s.angular_velocity = Vector3( randf_range( -8, 8 ), randf_range( -8, 8 ), randf_range( -8, 8 ) ); bodies.append( s )
	b.queue_free()
func loosen( set_: String, i: int, push: Vector3 ) -> RigidBody3D:  # a stone, shell or branch that was scenery becomes a thing
	var x := scatter.xform( set_, i ); scatter.mark( set_, i, 1, 1. ); var v := scatter.variant( set_, i ); var m: ArrayMesh = ( scatter.meshes[ set_ ][ v ] as ArrayMesh ).duplicate(); var s := x.basis.y.length(); for k in m.get_surface_count(): m.surface_set_material( k, Mats.scan( ( scatter.meshes[ set_ ][ v ].surface_get_material( k ) as Material ).resource_name, Vector2( 0, 1e5 ), true ) )
	var bb := m.get_aabb(); var mat: String = Scatter.LOOSE.get( set_, "Stone" ); var vol := bb.size.x * bb.size.y * bb.size.z * s * s * s * .5; var b := _body( [ m ], mat, clampf( vol * RHO.get( mat, 1000. ), .02, 60. ), Transform3D( x.basis.orthonormalized(), x.origin + Vector3.UP * .01 ), s, bb, set_ ); b.linear_velocity = push; b.angular_velocity = Vector3( randf_range( -5, 5 ), randf_range( -5, 5 ), randf_range( -5, 5 ) ); return b
var loose_t := 0.
func kick( p: Vector3, v: Vector3 ) -> void:  # feet through loose things
	if bodies.size() > 70 or v.length() < 1.2: return
	for s: String in Scatter.LOOSE: for i: int in scatter.around( s, p, .30 ): loosen( s, i, v * randf_range( .35, .7 ) + Vector3( randf_range( -.4, .4 ), randf_range( .4, 1.3 ), randf_range( -.4, .4 ) ) ); return
func _loose( dt: float ) -> void:
	for i_ in range( bodies.size() - 1, -1, -1 ):
		if not is_instance_valid( bodies[ i_ ] ) or bodies[ i_ ].is_queued_for_deletion(): bodies.remove_at( i_ ); continue
		var b: RigidBody3D = bodies[ i_ ]
		if b.has_meta( "die" ) and time > b.get_meta( "die" ): bodies.erase( b ); was_in.erase( b ); b.queue_free(); continue
		var p := b.global_position; if p.y < -60.: bodies.erase( b ); b.queue_free(); continue
		var wl := Land.water_level( p.x, p.z ); var h: float = b.get_meta( "h", .2 ); var log_: bool = b.has_meta( "log" ); var L: float = b.get_meta( "log" ).H * .8 if log_ else 0.; if b.sleeping and wl < p.y - h and not log_: continue
		var pts: Array = [ p ] if not log_ else [ p - b.global_basis.y * L * .38, p, p + b.global_basis.y * L * .38 ]; var tot := 0.
		for q: Vector3 in pts:
			var w := Land.water_level( q.x, q.z ); if w < -100. or w <= Land.height( q.x, q.z ): continue
			var sub := clampf( ( w - ( q.y - h * .5 ) ) / maxf( h, .02 ), 0., 1. ); tot = maxf( tot, sub ); if sub <= 0.: continue
			b.sleeping = false; var vol: float = b.get_meta( "vol", b.mass / 700. ) / pts.size(); b.apply_force( Vector3.UP * 1000. * 9.81 * vol * sub, q - p + Vector3( 0, h * .1, 0 ) ); var fl := flow( q.x, q.z ); var rel := b.linear_velocity - Vector3( fl.x, 0, fl.y ); b.apply_force( -rel * b.mass * ( 1.6 + rel.length() * .7 ) * sub / pts.size(), Vector3.ZERO ); b.apply_torque( -b.angular_velocity * b.mass * .10 * sub * maxf( h * h, .01 ) )
		var was: float = was_in.get( b, 0. )
		if tot > .15 and was <= .02:
			var v := b.linear_velocity.length()
			if v > .6: splash( Vector3( p.x, wl, p.z ), b.mass, v )
			if b.has_meta( "lamp" ): b.get_meta( "lamp" ).visible = false; Sound.play( "sizzle", p )
		if tot > .1 and randf() < dt * 3.: core.water_hit( p.x, p.z, minf( b.mass, 6. ) * .1, .35 + b.linear_velocity.length() * .4, 1. )
		was_in[ b ] = tot
		if b.has_meta( "id" ): core.thing_move( b.get_meta( "id" ), p.x, p.z, p.y )
static var flow_im: Image
static func flow( x: float, z: float ) -> Vector2:
	if flow_im == null: flow_im = Image.create_from_data( Land.N, Land.N, false, Image.FORMAT_RGBAH, FileAccess.get_file_as_bytes( "res://land/flow.f16" ) )
	var c := flow_im.get_pixel( clampi( roundi( ( x + Land.SIZE * .5 ) / Land.CELL ), 0, Land.N - 1 ), clampi( roundi( ( z + Land.SIZE * .5 ) / Land.CELL ), 0, Land.N - 1 ) ); return Vector2( c.r, c.g )
# ---------------------------------------------------------------- fire
func fire( at: Vector3, size: float, life: float, tended := false, on: Node3D = null ) -> Dictionary:
	if fires.size() > 11: return {}
	var f := Fx.Flame.new( size ); ( on if on else self as Node3D ).add_child( f ); f.global_position = at; f.top_level = on != null; var d := { node = f, life = life, tended = tended, on = on, at = at, size = size, doused = 0. }; f.on = 0.; f.want = 1.; Sound.loop_at( "fire", f, -8. + size * 5., 3. ); fires.append( d ); if not tended: Sound.play( "ignite", at, -4. )
	return d
func ignite_tree( s: String, i: int ) -> void:
	var t := tree_of( s, i ); if t.get( "burning", false ) or wet > .85 and storm < .5: return
	t.burning = true; var d := fire( t.x.origin + Vector3.UP * minf( t.H * .3, 3. ), clampf( t.H * .22, .7, 3. ), 38. ); if d: d.tree = t
func ignite( p: Vector3, r: float, power: float ) -> bool:  # hold a flame here: whatever can burn warms up
	var any := false
	for b in bodies: if is_instance_valid( b ) and b.has_meta( "id" ) and b.global_position.distance_to( p ) < r + b.get_meta( "h", .2 ): core.thing_heat( b.get_meta( "id" ), power * maxf( b.mass, .3 ) * 1.8 ); any = true
	for f: Dictionary in fires: if f.node.want <= 0. and f.at.distance_to( p ) < r + .7 and rain < .3: f.node.want = 1.; f.doused = 0.; Sound.play( "ignite", p )
	for s: String in Scatter.TREE:
		for i: int in scatter.around( s, p, r + .35 ): var t := tree_of( s, i ); t.heat = t.get( "heat", 0. ) + power * ( 1. - .85 * wet ); if t.heat > 2.6e5: ignite_tree( s, i )
		any = true
	return any
func _fires( dt: float ) -> void:
	for d: Dictionary in fires.duplicate():
		var f: Fx.Flame = d.node; if not is_instance_valid( f ): fires.erase( d ); continue
		if d.on and is_instance_valid( d.on ): d.at = d.on.global_position + Vector3.UP * .2; f.global_position = d.at
		f.step( dt ); var p: Vector3 = d.at; var wl := Land.water_level( p.x, p.z )
		if wl > p.y:
			if f.want > 0.: Sound.play( "sizzle", p ); fx.puff( "mist", p, Vector3.UP, 1.4 )
			f.want = 0.; f.on = 0.
		if rain > .25 and sheltered( p ) < .9:
			d.doused += dt * rain
			if d.doused > ( 9. if d.tended else 6. ) * maxf( d.size, .5 ) and f.want > 0.: f.want = 0.; Sound.play( "sizzle", p ); fx.puff( "mist", p, Vector3.UP, 1.2 )
			
		elif d.tended and f.want <= 0. and rain < .02 and randf() < dt * .02: f.want = 1.; d.doused = 0.
		if d.life > 0.:
			d.life -= dt
			if d.has( "tree" ):
				var t: Dictionary = d.tree
				t.char = minf( t.get( "char", 0. ) + dt / 24., 1. )
				if t.state == 0 and int( t.char * 12. ) != t.get( "cs", -1 ): t.cs = int( t.char * 12. ); scatter.mark( t.set, t.idx, 2, t.char )
				if randf() < dt * .05 * Land.wind_v.length() * .3 and wet < .4: spread( p )
			if d.life <= 0.: f.want = 0.
		if f.want <= 0. and f.on <= 0. and not d.tended: fires.erase( d ); f.queue_free()
		if f.want > 0. and hero and hero is Actor and ( hero as Actor ).global_position.distance_to( p ) < 2.2: var a := hero as Actor; a.soak = maxf( 0., a.soak - dt * .10 ); if a.global_position.distance_to( p ) < .7 * d.size: a.soot = minf( 1., a.soot + dt * .2 )
func spread( p: Vector3 ) -> void:
	var q := p + Vector3( Land.wind_v.x, 0, Land.wind_v.y ).normalized() * randf_range( 2., 7. ); for s: String in [ "fir", "sap", "small", "broad" ]: for i: int in scatter.around( s, q, 2.5 ): ignite_tree( s, i ); return
func _core_events( E: Array ) -> void:
	for e: Array in E:
		if not burn.has( e[ 1 ] ) or not is_instance_valid( burn[ e[ 1 ] ] ): continue
		var b: RigidBody3D = burn[ e[ 1 ] ]
		if e[ 0 ] == 0: fire( b.global_position, clampf( b.get_meta( "h", .3 ) * 1.1, .25, 1.2 ), 26., false, b )
		elif e[ 0 ] == 8:
			b.set_meta( "mat", "Ash" )
			for i in b.find_children( "*", "MeshInstance3D", true, false ): ( i as MeshInstance3D ).set_instance_shader_parameter( "state", Vector4( .5, 0, 1, 0 ) )
			
		elif e[ 0 ] == 4: shatter( b, Vector3.UP )
