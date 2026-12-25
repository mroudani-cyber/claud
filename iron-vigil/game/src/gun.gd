extends RefCounted
# gun.gd : a weapon of many parts that move: bolt, trigger, magazine, case. Measures in metres, the bore along +z through zero
const Body := preload( "res://src/body.gd" ); const Folk := preload( "res://src/folk.gd" )
const KINDS := {
	rifle = { name = "VR-9", mass = 4.3, mag = 30, rpm = 780., v0 = 860., bullet = .0087, throw_ = .076, auto = true, kick = 1., rise = 1., drag = .0011, smoke = 1., caliber = .0068 },
	pistol = { name = "V-17", mass = 1.0, mag = 17, rpm = 420., v0 = 360., bullet = .0080, throw_ = .040, auto = false, kick = .72, rise = 2.2, drag = .0034, smoke = .45, caliber = .009 } }
var name: String; var q: Dictionary; var K: Dictionary; var node := Node3D.new(); var mi := MeshInstance3D.new(); var row := 0; var bones := {}; var at := {}; var pts := {}; var grips := {}; var room := {}
var rounds := 0; var spare := 0; var bolt := 0.; var boltv := 0.; var cyc := -1.; var held := false; var trig := 0.; var magt := Transform3D(); var mag_on := true; var charge := 0.; var chamber := true; var cover := 0.; var shell := -1.; var shellp := Vector3.ZERO; var hot := 0.; var sel := 0.; var ejected := false; var zoomed := 0.
func setup( n: String, parent: Node3D ):
	name = n; q = Folk.person( n ); K = KINDS[ n ]; row = Body.line(); var i := 0
	for b in q.bones: bones[ b ] = i; i += 1
	for b in q.at: at[ b ] = Body.v( q.at[ b ] )
	for b in q.pts: pts[ b ] = Body.v( q.pts[ b ] )
	for g in q.grips: var x: Dictionary = q.grips[ g ]; grips[ g ] = { w = Body.v( x.W ), f = Body.v( x.f ), p = Body.v( x.p ), fl = PackedFloat32Array( x.flex + x.spread ) }
	mi.mesh = Folk.live_mesh( n, Body.sheet ); mi.custom_aabb = AABB( Vector3( -.7, -.7, -.7 ), Vector3( 1.4, 1.4, 1.6 ) ); mi.set_instance_shader_parameter( "row", row ); node.add_child( mi ); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var sh := Body.double( n, node, row ); sh.custom_aabb = AABB( Vector3( -.3, -.3, -.5 ), Vector3( .6, .6, 1.3 ) ); parent.add_child( node ); rounds = K.mag; spare = K.mag * 6
func light( l: Dictionary ):
	if room == l: return
	room = l; Folk.dress( mi, name, l )
func put( b: String, t: Transform3D ): if bones.has( b ): Body.put( row, bones[ b ], t )
func fire():  # the bolt goes back, throws the case and takes a new round, or stays back when there is none
	rounds -= 1; cyc = 0.; ejected = false; hot = minf( 1., hot + .05 )
func step( dt: float ) -> bool:  # -> true in the moment the case leaves
	var out := false; var T: float = K.throw_; hot = maxf( 0., hot - dt * .045 )
	if cyc >= 0.:  # real times: 25 ms back, 35 ms forward
		cyc += dt; var back := .024 if name == "rifle" else .020; var fwd := .036 if name == "rifle" else .030
		if cyc < back: bolt = T * sin( PI * .5 * cyc / back )
		elif rounds <= 0: bolt = T * .93; held = true; cyc = -1.
		elif cyc < back + fwd: var u := ( cyc - back ) / fwd; bolt = T * ( 1. - u * u )
		else: bolt = 0.; cyc = -1.
		if not ejected and ( cyc > back * .72 or cyc < 0. ): ejected = true; out = true
	elif held: bolt = T * .93
	else: bolt = move_toward( bolt, charge * T, dt * 3. )
	cover = move_toward( cover, 1. if bolt > .004 or cover > 0. else 0., dt * 14. ); return out
func write():
	var z := Vector3( 0, 0, 1 ); put( "gun", Transform3D() ); put( "bolt", Transform3D( Basis(), -z * bolt ) ); put( "slide", Transform3D( Basis(), -z * bolt ) ); put( "lens", Transform3D( Basis(), -z * bolt if name == "pistol" else Vector3() ) )
	put( "barrel", Transform3D( Basis( Vector3( 1, 0, 0 ), deg_to_rad( minf( 1., bolt / .006 ) * -2.2 ) ), Vector3( 0, 0, -minf( bolt, .004 ) ) ) ); put( "charge", Transform3D( Basis(), -z * charge * K.throw_ ) ); var c: Vector3 = at.get( "cover", Vector3() ); var cb := Basis( z, deg_to_rad( 118. ) * cover ); put( "cover", Transform3D( cb, c - cb * c ) )
	var t: Vector3 = at.trigger; var tb := Basis( Vector3( 1, 0, 0 ), deg_to_rad( trig * ( 13. ) ) ); put( "trigger", Transform3D( tb, t - tb * t ) ); var s: Vector3 = at.get( "selector", Vector3() ); var sb := Basis( Vector3( 1, 0, 0 ), sel ); put( "selector", Transform3D( sb, s - sb * s ) ); put( "mag", magt if mag_on else Transform3D( Basis.from_scale( Vector3.ZERO ), Vector3.ZERO ) )
	if bones.has( "zoom" ): var zp: Vector3 = at.zoom; var zb := Basis( z, zoomed ); put( "zoom", Transform3D( zb, zp - zb * zp ) )
	var none := Transform3D( Basis.from_scale( Vector3.ZERO ), Vector3.ZERO ); put( "round", Transform3D() if mag_on and rounds > 0 and bolt > .02 else none ); put( "shell", Transform3D( Basis(), -z * bolt ) if cyc >= 0. and not ejected else none )
