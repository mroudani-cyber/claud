extends Node3D
# drive.gd : lorries, gun trucks and tanks on their way: a path, a man who steers along it, wheels that roll as far as it goes, springs under a heavy body
const Fleet := preload( "res://src/fleet.gd" ); const Fighter := preload( "res://src/fighter.gd" )
const SORT := { hauler = { base = 4.15, up = .55, acc = 1.1, brk = 3.2, w = 5.2, z = .42, r = .53, turn = 34. }, guntruck = { base = 3.25, up = .42, acc = 2.6, brk = 5.5, w = 9., z = .38, r = .43, turn = 34. }, tank = { base = 4.3, up = 0., acc = 1.5, brk = 4., w = 5.5, z = .30, r = .335, turn = 28. } }
var o: Node3D; var P: Dictionary; var K: Dictionary; var model := ""; var w: Node3D; var hull := Node3D.new(); var solid: AnimatableBody3D; var path := PackedVector3Array(); var pi_ := 0; var top := 0.; var u := 0.; var a := 0.; var yaw := 0.; var steer := 0.; var run := [ 0., 0. ]; var sp := Vector3.ZERO; var spv := Vector3.ZERO; var back := false; var done: Callable; var way := 0.; var gone := 0.; var shadow_: Decal; var voice: AudioStreamPlayer3D; var idle: AudioStreamPlayer3D; var base0 := {}; var lr := 0.; var off := false
func setup( world: Node3D, m: String, at: Vector3, yaw_: float, solid_parts := [ "body" ] ):
	w = world; model = m; K = SORT[ m ]; o = Fleet.build( m, w.pl ); add_child( o ); P = o.get_meta( "parts" ); o.add_child( hull ); position = at; yaw = yaw_; rotation.y = deg_to_rad( yaw )
	for n in P: if n in [ "body", "doorL", "doorR", "ramp", "ring", "turret" ]: o.remove_child( P[ n ] ); hull.add_child( P[ n ] )
	if m == "tank": Fleet.treads( o, w.pl ); o.position.y = -.065
	var S: Vector2 = { hauler = Vector2( 2.5, 9. ), guntruck = Vector2( 2.1, 5.5 ), tank = Vector2( 3.5, 7.3 ) }[ m ]; shadow_ = Fleet.shade( self, Fleet.PLATES[ m ], S.x, S.y )
	solid = AnimatableBody3D.new(); solid.sync_to_physics = false; solid.collision_layer = 1 | 2; solid.collision_mask = 0; solid.set_meta( "kind", "metal" ); solid.set_meta( "car", self ); add_child( solid )
	for n in solid_parts: var c := CollisionShape3D.new(); c.shape = ( ( P[ n ].get_child( 0 ) as MeshInstance3D ).mesh as ArrayMesh ).create_convex_shape( true, true ); c.position = P[ n ].position; solid.add_child( c )
	settle()
func engine( loop: String, still_: String, db := 0., unit := 9. ):  # two recordings: standing and pulling
	for k in 2:
		var s: AudioStream = w.ears.pick( [ loop, still_ ][ k ] ); if s == null: continue
		var x := AudioStreamPlayer3D.new(); x.stream = round_( s ); x.unit_size = unit; x.max_db = 3.; x.volume_db = db; x.bus = "World"; x.attenuation_filter_cutoff_hz = 7000.; hull.add_child( x ); x.position = Vector3( 0, 1., 1. ); x.play( randf() * 2. )
		if k == 0: voice = x
		else: idle = x
static func round_( s: AudioStream ) -> AudioStream:
	if s is AudioStreamWAV: s = s.duplicate(); s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_begin = 0; s.loop_end = int( s.get_length() * s.mix_rate )
	return s
func go( pts: PackedVector3Array, speed: float, then := Callable(), backwards := false ):
	var c := PackedVector3Array( [ position ] ); c.append_array( pts )
	for k in 3:   # corners cut, twice and once more: a line a driver would take
		var r := PackedVector3Array( [ c[ 0 ] ] )
		for i in range( 1, c.size() - 1 ): var a_ := minf( .25, 6. / maxf( c[ i ].distance_to( c[ i - 1 ] ), .1 ) ); var b_ := minf( .25, 6. / maxf( c[ i ].distance_to( c[ i + 1 ] ), .1 ) ); r.append( c[ i ].lerp( c[ i - 1 ], a_ ) ); r.append( c[ i ].lerp( c[ i + 1 ], b_ ) )
		r.append( c[ c.size() - 1 ] ); c = r
	path = PackedVector3Array()
	for i in range( 1, c.size() ): var m := maxi( 1, ceili( c[ i ].distance_to( c[ i - 1 ] ) / 1.5 ) ); for j in m: path.append( c[ i - 1 ].lerp( c[ i ], float( j + 1 ) / m ) )
	pi_ = 0; top = speed; done = then; back = backwards
func stop(): path = PackedVector3Array(); top = 0.
func ground( p: Vector3 ) -> float:
	var q := PhysicsRayQueryParameters3D.create( p + Vector3( 0, 1.2, 0 ), p - Vector3( 0, 1.2, 0 ), 1, [ solid.get_rid() ] ); var h := get_world_3d().direct_space_state.intersect_ray( q ); return h.position.y if not h.is_empty() and h.position.y < position.y + .45 else position.y
var gy := [ 0., 0., 0. ]; var gt := 0.
var roomt := 0.
static func open_room( p: Vector3 ) -> String: return "out" if p.x < -.5 else "street" if p.x < 119. and absf( p.z ) < 9. else "bridge"
func settle(): for k in 3: gy[ k ] = position.y
func step( dt: float ):
	var f := Vector3( sin( deg_to_rad( yaw ) ), 0, cos( deg_to_rad( yaw ) ) ); var sg := -1. if back else 1.; var want := 0.; var ws := 0.
	if pi_ < path.size():
		var ahead := 1.5 + absf( u ) * .55 + ( 2.6 if model == "hauler" else 1.2 ); while pi_ < path.size() - 1 and Vector2( path[ pi_ ].x - position.x, path[ pi_ ].z - position.z ).length() < ahead: pi_ += 1
		var left := Vector2( path[ pi_ ].x - position.x, path[ pi_ ].z - position.z ).length()
		for i in range( pi_, path.size() - 1 ): left += path[ i ].distance_to( path[ i + 1 ] )
		var to := path[ pi_ ] - position; var along := to.dot( f ) * sg; want = minf( top, sqrt( 2. * float( K.brk ) * .45 * maxf( 0., left - .15 ) ) )
		if pi_ == path.size() - 1 and ( left < .25 or along < .02 and left < 3. ):
			path = PackedVector3Array(); want = 0.; var c := done; done = Callable()
			if c.is_valid(): c.call()
		else:
			var e := wrapf( rad_to_deg( atan2( to.x * sg, to.z * sg ) ) - yaw, -180., 180. ); var l := maxf( left if pi_ == path.size() - 1 else to.length(), 1. )
			var se := sin( deg_to_rad( e ) ) if absf( e ) < 90. else signf( e ); if absf( se ) > .02: want = minf( want, maxf( 1.6, sqrt( 2.6 * l / ( 2. * absf( se ) ) ) ) )   # slow enough for the bend
			ws = clampf( rad_to_deg( atan( 2. * float( K.base ) * se / l ) ), -float( K.turn ), float( K.turn ) ) * sg if model != "tank" else clampf( e * 1.6, -26., 26. ); want *= clampf( 1.15 - absf( e ) / 70., .25, 1. )
	var ua := absf( u ); var na := clampf( ( want - ua ) * 1.8, -float( K.brk ), float( K.acc ) ); a = move_toward( a, na, dt * 6. ); ua = maxf( 0., ua + a * dt ); if want < .02 and ua < .05: ua = 0.; a = 0.
	u = ua * sg; steer = move_toward( steer, ws, dt * 45. ); var dy := rad_to_deg( u * tan( deg_to_rad( steer ) ) / float( K.base ) ) if model != "tank" else steer * clampf( ua * .6 + .35 * float( absf( steer ) > 3. ), 0., 1. )
	yaw += dy * dt; f = Vector3( sin( deg_to_rad( yaw ) ), 0, cos( deg_to_rad( yaw ) ) ); position += f * u * dt; gone += absf( u ) * dt
	gt -= dt; if gt <= 0. and ( ua > .01 or gt < -5. or gone == 0. ): gt = .05; var hb: float = float( K.base ) * .5; var s := Vector3( f.z, 0, -f.x ) * .9; gy[ 0 ] = ground( position + f * hb ); gy[ 1 ] = ground( position - f * hb ); gy[ 2 ] = ground( position + s ) - ground( position - s )
	position.y = lerpf( position.y, ( float( gy[ 0 ] ) + float( gy[ 1 ] ) ) * .5, 1. - exp( -dt * 14. ) ); var gp := atan2( float( gy[ 0 ] ) - float( gy[ 1 ] ), float( K.base ) ); rotation = Vector3( lerp_angle( rotation.x, -gp, 1. - exp( -dt * 10. ) ), deg_to_rad( yaw ), 0. )
	# the body on its springs: heave, nose, roll
	var lat := u * deg_to_rad( dy ); var rough := ua * .010 * ( 1.6 if model == "tank" else 1. ); var to3 := Vector3( randf_range( -1., 1. ) * rough * .35, -a * sg * ( .010 if model != "tank" else .012 ) + randf_range( -1., 1. ) * rough * .12, lat * .014 ); var q := Fighter.spring( sp, spv, to3, float( K.w ), float( K.z ), dt ); sp = q[ 0 ]; spv = q[ 1 ]
	var shiver := .0009 if not off else 0.; hull.transform = Transform3D( Basis.from_euler( Vector3( sp.y, 0, sp.z + sin( Time.get_ticks_msec() * .09 ) * shiver * .4 ) ), Vector3( 0, sp.x * .3 + sin( Time.get_ticks_msec() * .071 ) * shiver, 0 ) ); solid.transform = hull.transform
	roomt -= dt
	if roomt <= 0.: roomt = .15; Fleet.light( o, w.pl, open_room( position ) )
	# what rolls
	if ua > .0005 or absf( dy ) > .01:
		if model == "tank":
			for e in 2:
				var ds := ( u + deg_to_rad( dy ) * 1.38 * ( -1. if e == 0 else 1. ) ) * dt; run[ e ] += ds; Fleet.lay( o, e, run[ e ] )
				for n in [ "0", "1", "2", "3", "4", "5" ]: P[ "LR"[ e ] + n ].rotation.x = run[ e ] / .335
				P[ "LR"[ e ] + "S" ].rotation.x = run[ e ] / .31; P[ "LR"[ e ] + "I" ].rotation.x = run[ e ] / .29
		else:
			run[ 0 ] += u * dt; var front := [ "w0", "w1" ] if model == "hauler" else [ "w2", "w3" ]
			for n in P: if n.begins_with( "w" ): P[ n ].basis = Basis( Vector3.UP, deg_to_rad( steer ) if n in front else 0. ) * Basis( Vector3( 1, 0, 0 ), run[ 0 ] / float( K.r ) )
	if voice: lr = lerpf( lr, clampf( ua / 7. + maxf( a, 0. ) * .22, 0., 1. ), 1. - exp( -dt * 3. ) ); voice.pitch_scale = .72 + .62 * lr; voice.volume_db = linear_to_db( clampf( lr * 1.3, .0001, 1. ) ) + ( -80. if off else 0. )
	if idle: idle.pitch_scale = 1. + .35 * lr; idle.volume_db = linear_to_db( clampf( 1. - lr * .8, .0001, 1. ) ) + ( -80. if off else 0. )
