class_name Knight extends Actor
# The knight's arms and how he handles them. Weapons live in body space; each has grips, the hands go to the grips.
const MODES := [ "sword", "shotgun", "revolver", "axe", "torch" ]
var boat: Boat; var arms := {}; var nodes := {}; var mode := "sword"; var next_mode := ""; var draw_t := -1.; var in_hand := "sword"; var shield_on := true; var helm := true
var aim := 0.; var aiming := false; var block := 0.; var blocking := false; var ready_w := 1.; var kick := Spring.new( 260., 19. ); var kick_r := Spring.new( 210., 15. ); var body_kick := Spring.new( 120., 14. ); var hang := { sword = Pend.new(), holster = Pend.new(), shotgun = Pend.new( 90., 9. ), axe = Pend.new(), shield = Pend.new( 110., 11. ), helm = Pend.new( 80., 7. ) }
var pump := -1.; var pumped := false; var load_t := -1.; var loads := 0; var shells := 6; var rounds := 6; var cyl := 0.; var cyl_to := 0.; var ham := 0.; var trig := 0.; var open_ := 0.; var bob := 0.; var sprinting := false; var gun_x := Transform3D(); var muzzle := Transform3D(); var push_l := 0.; var tired := 0.; var two := 0.; var hand_w := 0.; var sway := Vector2.ZERO
signal event( what: String, at: Transform3D )
class Spring:
	var x := Vector3.ZERO; var v := Vector3.ZERO; var k: float; var c: float
	func _init( k_ := 200., c_ := 16. ) -> void: k = k_; c = c_
	func step( dt: float, to := Vector3.ZERO ) -> Vector3:
		var n := maxi( 1, ceili( dt / .008 ) ); for i in n: v += ( ( to - x ) * k - v * c ) * dt / n; x += v * dt / n
		return x
class Pend extends Spring:
	func _init( k_ := 60., c_ := 5. ) -> void: super( k_, c_ )
const X := Vector3( 1, 0, 0 ); const Y := Vector3( 0, 1, 0 ); const Z := Vector3( 0, 0, 1 )
static func T( p: Vector3, z: Vector3, y: Vector3 ) -> Transform3D: z = z.normalized(); var x := y.cross( z ).normalized(); return Transform3D( Basis( x, z.cross( x ), z ), p )
static func E( p: Vector3, pitch_: float, yaw_: float, roll := 0. ) -> Transform3D: return Transform3D( Basis( Y, yaw_ ) * Basis( X, -pitch_ ) * Basis( Z, roll ), p )
# stowed places, in rest pose space: [ bone, transform ]
var STOW := { helm = [ "pelvis", E( Vector3( -.25, .85, -.29 ), -.15, -2.5 ) ], sword = [ "pelvis", T( Vector3( .235, 1.015, .055 ), Vector3( .10, -.80, -.62 ), Vector3( 1, .15, 0 ) ) ], shotgun = [ "spine_03", T( Vector3( -.075, 1.44, -.255 ), Vector3( .50, -.86, .02 ), Vector3( 0, .05, -1 ) ) ], revolver = [ "thigh_r", T( Vector3( -.262, .965, .0 ), Vector3( -.02, -1, .10 ), Vector3( .0, .1, 1 ) ) ], axe = [ "pelvis", T( Vector3( .20, .72, -.17 ), Vector3( .55, 0, -.85 ), Vector3( .0, 1, .06 ) ) ], torch = [ "pelvis", T( Vector3( -.225, .83, -.115 ), Vector3( -1, .1, -.2 ), Vector3( .10, 1, .22 ) ) ], shield = [ "spine_03", T( Vector3( .0, 1.20, -.250 ), Vector3( 0, .06, -1 ), Vector3( 0, 1, 0 ) ) ] }
func _init() -> void: super( "knight" )
func _ready() -> void:
	super()
	for n: String in [ "sword", "scabbard", "holster", "shotgun", "revolver", "axe", "torch", "shield" ]:
		var m: Node3D = load( "res://chars/arm_%s.glb" % n ).instantiate(); sk.add_child( m ); skins.append_array( Wardrobe.dress( m, "knight" ) ); arms[ n ] = m
		for c in m.find_children( "*", "MeshInstance3D", true, false ): nodes[ n + "/" + c.name ] = [ c, ( c as Node3D ).transform ]
	for i: MeshInstance3D in model.find_children( "helm_*", "MeshInstance3D", true, false ):  # the same helmet once more, free of the head, to be carried and hung up
		hat = MeshInstance3D.new(); hat.mesh = i.mesh; for s in i.mesh.get_surface_count(): hat.set_surface_override_material( s, i.get_active_material( s ) )
		sk.add_child( hat ); skins.append( hat )
	for i in 4: var b := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3( .020, 1., .004 ); b.mesh = bm; b.material_override = Wardrobe.get_( "knight", "leather" ); b.visible = false; sk.add_child( b ); straps.append( b )
	sims[ 0 ].modification_processed.connect( _hat_ride )
	rig.solve = _solve; set_helm( true )
# ---- the helmet: the right hand lifts it off, the left helps if it is free, and it hangs on his belt by its strap
const HAT_C := Vector3( 0, 1.72, .07 ); const HAT_S := 2.1; var hat: MeshInstance3D; var hair_m: MeshInstance3D; var hat_t := -1.; var hat_to := true; var hat_had := ""; var hat_u := 0.
var straps: Array[ MeshInstance3D ] = []; var ride := 0.
func _hat_ride() -> void:  # after the cape has moved: the helmet lies on it, and the strap runs round its edge to the belt
	for b in straps: b.visible = hat_u >= 1. and hat.visible
	if hat_u < .7 or not hat.visible: return
	var P := rig.g( "pelvis" ) * rig.rest( "pelvis" ).affine_inverse(); var out := P.basis * Vector3( -.25, 0, -1. ); out.y = 0.; out = out.normalized(); var push := 0.; var h := hat.transform * HAT_C
	for c in 4: for b in range( 1, 6 ):  # how far the cloth stands out where the helmet hangs
		var n := "cape_%d_%d" % [ c, b ]; if not rig.B.has( n ): continue
		var d := rig.g( n ).origin - h; var al := d.dot( out ); var w := 1. - smoothstep( .16, .34, ( d - out * al ).length() ); push = maxf( push, ( al + .125 ) * w )
	ride = clampf( push, 0., .6 ); hat.position += out * ride * smoothstep( .7, 1., hat_u ); if hat_u < 1.: return
	var top := hat.transform * ( HAT_C + Vector3( 0, .185, -.06 ) ); var bow := P * Vector3( -.185, 1.02, .03 ); var bend := P * Vector3( -.325, 1.01, -.10 ) + out * ride * .45; var bend2 := bend.lerp( top, .5 ) + out * .02 + Vector3( 0, .012, 0 )
	for q: Array in [ [ 0, bow, bend ], [ 1, bend, bend2 ], [ 2, bend2, top ], [ 3, top, hat.transform * ( HAT_C + Vector3( 0, .13, .03 ) ) ] ]:
		var a: Vector3 = q[ 1 ]; var d: Vector3 = q[ 2 ] - a; var L := d.length(); var y := d / maxf( L, .001 ); var z := ( out - y * y.dot( out ) ).normalized(); straps[ q[ 0 ] ].transform = Transform3D( Basis( y.cross( z ), y * ( L + .006 ), z ), a + d * .5 )
func set_helm( on: bool ) -> void: helm = on; hat_to = on; hat_t = -1.; hat_u = 0. if on else 1.; _hat_show()
func _hat_show() -> void:
	var worn := helm and hat_t < 0.; hat.visible = not worn; for i: MeshInstance3D in model.find_children( "*", "MeshInstance3D", true, false ):
		if i.name.begins_with( "helm_" ): i.visible = worn
		if i.name.begins_with( "hair_" ): i.visible = hat_u > .10; hair_m = i  # pressed flat for as long as the steel is on it
func hands_full() -> bool: return draw_t >= 0. or hat_t >= 0.
func move_helm( on: bool ) -> bool:
	if hands_full() or load_t >= 0. or pump >= 0.: return false
	if swimming or in_hand == "": set_helm( on ); return true
	hat_to = on; hat_t = 0.; hat_had = in_hand; _hat_show(); return true
func hat_finish() -> void: if hat_t >= 0.: in_hand = hat_had; set_helm( hat_to )
func _hat_at( u: float ) -> Transform3D:  # where its middle is on the way from his head to his belt
	var K := [ rig.on( "head", Transform3D( Basis(), HAT_C ) ) ]; if u <= 0.: return K[ 0 ]
	var P := rig.g( "pelvis" ) * rig.rest( "pelvis" ).affine_inverse(); var a: Vector3 = hang.helm.x; var S_: Transform3D = STOW.helm[ 1 ]; var fw := P.basis.z; fw.y = 0.; var sw := Basis.from_euler( a ); var h := Transform3D( sw * Basis.looking_at( -fw.normalized(), Y ) * S_.basis, P * ( S_.origin + Vector3( 0, .15, 0 ) ) + sw * Vector3( 0, -.15, 0 ) ); if u >= 1.: return h
	K.append( K[ 0 ] * Transform3D( Basis( X, .10 ), Vector3( 0, .30, .0 ) ) ); K.append( chest() * E( Vector3( -.27, .02, .40 ), .10, -.35 ) ); K.append( h ); var T_ := [ 0., .30, .62, 1. ]; var i := 0 if u < T_[ 1 ] else 1 if u < T_[ 2 ] else 2; var f: float = ( u - T_[ i ] ) / ( T_[ i + 1 ] - T_[ i ] )
	var p0: Vector3 = K[ i - 1 ].origin if i > 0 else 2. * K[ 0 ].origin - K[ 1 ].origin; var p3: Vector3 = K[ i + 2 ].origin if i < 2 else h.origin + Vector3( .1, .1, -.1 ); var o: Vector3 = ( K[ i ].origin as Vector3 ).cubic_interpolate( K[ i + 1 ].origin, p0, p3, f ); if i > 0: o += chest().basis * ( Vector3( -.16, 0, 0 ) if i == 2 else Vector3( -.15, .03, .13 ) ) * sin( f * PI )
	return Transform3D( Basis( ( K[ i ].basis as Basis ).get_rotation_quaternion().slerp( ( K[ i + 1 ].basis as Basis ).get_rotation_quaternion(), smoothstep( 0., 1., f ) ) ), o )
func _hat( C: Transform3D ) -> void:
	if hat_t < 0.:
		if hat.visible: hat.transform = _hat_at( hat_u ) * Transform3D( Basis(), -HAT_C )
		return
	var k := smoothstep( .28, .82, hat_t ); hat_u = 1. - k if hat_to else k; hair_m.visible = hat_u > .10; var x := _hat_at( hat_u ); hat.transform = x * Transform3D( Basis(), -HAT_C ); var pole := C.basis * Vector3( -.75, -.55, -.30 ); rig.head_add = Vector3( .22 * smoothstep( .10, .30, hat_t ) * ( 1. - smoothstep( .45, .65, hat_t ) ) if not hat_to else .22 * smoothstep( .45, .65, hat_t ) * ( 1. - smoothstep( .80, .95, hat_t ) ), 0, 0 )
	var w := smoothstep( .12, .28, hat_t ) * ( 1. - smoothstep( .82, .90, hat_t ) ); rig.hold( "r", x * Vector3( -.128, -.085, .055 ), x.basis * Vector3( .12, .80, .58 ), x.basis * Vector3( -1., .05, .1 ), pole, w ); rig.curl_w.r = 1.; rig.curl.r = [ .55, .6, .62, .62, .35 ]
	if not shield_on: rig.hold( "l", x * Vector3( .128, -.085, .055 ), x.basis * Vector3( -.12, .80, .58 ), x.basis * Vector3( 1., .05, .1 ), C.basis * Vector3( .75, -.55, -.30 ), w * ( 1. - smoothstep( .34, .56, hat_u ) ) ); rig.curl_w.l = 1.; rig.curl.l = [ .55, .6, .62, .62, .35 ]
	if hat_had != "": _reach_stowed( mode, smoothstep( 0., .10, hat_t ) * ( 1. - smoothstep( .13, .20, hat_t ) ) + smoothstep( .84, .90, hat_t ) * ( 1. - smoothstep( .93, 1., hat_t ) ) )
func _reach_stowed( n: String, w: float ) -> void:  # the hand travels to where the thing hangs
	if w < .001: return
	var gp: Vector3 = { sword = Vector3( 0, 0, -.075 ), shotgun = Vector3( 0, -.045, -.08 ), revolver = Vector3( 0, -.06, -.03 ), axe = Vector3( 0, .20, 0 ), torch = Vector3( 0, -.16, 0 ) }[ n ]
	var f := Vector3( .5, -.2, -.6 ) if n in [ "shotgun" ] else Vector3( .5, -.5, -.3 ) if n in [ "sword", "axe" ] else Vector3( 0, -1, -.1 ); var nn := Vector3( -.3, .9, -.2 ) if n == "shotgun" else Vector3( 0, .3, 1 ) if n == "sword" else Vector3( -1, 0, 0 ); rig.hold( "r", stowed( n ) * gp, f, nn, Vector3( -1., -.1, -.3 ), w )
func part( n: String, offset: Transform3D ) -> void: if nodes.has( n ): nodes[ n ][ 0 ].transform = nodes[ n ][ 1 ] * offset
func want( m: String ) -> void: if m != mode and draw_t < 0.: next_mode = m; draw_t = 0.; load_t = -1.; pump = -1.
func fire_kick( hard: float ) -> void:
	kick.v += Vector3( randf_range( -.4, .4 ), randf_range( .3, .9 ), -4.4 ) * hard; kick_r.v += Vector3( -randf_range( 7.5, 9.5 ), randf_range( -2.2, 1.6 ), randf_range( -2., 2. ) ) * hard; body_kick.v += Vector3( -1.5, randf_range( -.9, -.4 ), randf_range( -.2, .2 ) ) * hard
func _physics_nothing() -> void: pass
func handle( dt: float ) -> void:  # timers of the hands; called once per frame before the tree
	if hat_t >= 0.:
		var was := hat_t; hat_t += dt / HAT_S
		if was < .12 and hat_t >= .12: in_hand = ""; event.emit( "stow", Transform3D() )
		if was < .28 and hat_t >= .28: event.emit( "grip", Transform3D() )
		if was < .82 and hat_t >= .82: event.emit( "hang", Transform3D() )
		if was < .91 and hat_t >= .91: in_hand = hat_had; event.emit( "draw", Transform3D() )
		if hat_t >= 1.: hat_finish()
	aim = move_toward( lerpf( aim, 1. if aiming and draw_t < 0. else 0., 1. - exp( -11. * dt ) ), 1. if aiming and draw_t < 0. else 0., dt * .4 ); block = lerpf( block, 1. if blocking else 0., 1. - exp( -16. * dt ) ); trig = maxf( 0., trig - dt * 7. ); ham = move_toward( ham, 0., dt * 5. ) if mode == "revolver" else ham; cyl = lerpf( cyl, cyl_to, 1. - exp( -22. * dt ) )
	if draw_t >= 0.:
		var was := draw_t; draw_t += dt / .62
		if was < .32 and draw_t >= .32: in_hand = ""; event.emit( "stow", Transform3D() )
		if was < .62 and draw_t >= .62: in_hand = next_mode; mode = next_mode; shield_on = mode in [ "sword", "revolver", "torch" ]; event.emit( "draw", Transform3D() )
		if draw_t >= 1.: draw_t = -1.
	if pump >= 0.:
		var was := pump; pump += dt / .52
		if was < .42 and pump >= .42: event.emit( "eject", gun_x * Transform3D( Basis(), Vector3( -.02, .03, .11 ) ) )
		if pump >= 1.: pump = -1.; pumped = true
	if load_t >= 0.:
		var was := load_t; load_t += dt / ( .58 if mode == "shotgun" else 2.1 )
		if mode == "shotgun" and was < .72 and load_t >= .72: shells = mini( shells + 1, 6 ); event.emit( "load", gun_x )
		if mode == "revolver" and was < .28 and load_t >= .28: event.emit( "dump", gun_x )
		if mode == "revolver" and was < .86 and load_t >= .86: rounds = 6; event.emit( "load", gun_x )
		if load_t >= 1.: load_t = 0. if mode == "shotgun" and shells < 6 and loads > 1 else -1.; loads -= 1
	open_ = lerpf( open_, 1. if load_t >= 0. and mode == "revolver" and load_t < .84 else 0., 1. - exp( -14. * dt ) )
func chest() -> Transform3D: var g := rig.g( "spine_03" ); return Transform3D( g.basis.orthonormalized() * rig.rest( "spine_03" ).basis.orthonormalized().inverse(), g.origin )
func _solve( dt: float ) -> void:
	var C := chest(); var la := acc.rotated( Vector3.UP, -rotation.y ); var ph := phase * TAU * 2.; var run := clampf( speed / 6.5, 0., 1. ) if state == "move" else 0.; kick.step( dt ); kick_r.step( dt ); body_kick.step( dt ); rig.flinch = body_kick.x
	bob = lerpf( bob, run, 1. - exp( -8. * dt ) ); var B_ := Vector3( sin( ph * .5 ) * .016, -absf( sin( ph * .5 ) ) * .022, 0 ) * bob * ( 1. - aim * .6 )
	# stowed gear swings
	var ang: Vector3 = Vector3( clampf( -la.z * .05, -.5, .5 ) + sin( ph ) * .06 * bob, 0, clampf( la.x * .05, -.5, .5 ) + sin( ph * .5 ) * .07 * bob )
	for k: String in hang: ( hang[ k ] as Spring ).step( dt, ang * ( .35 if k in [ "shotgun", "shield" ] else 1. ) )
	for n: String in [ "sword", "shotgun", "revolver", "axe", "torch" ]:
		if n != in_hand: arms[ n ].transform = stowed( n )
	arms.scabbard.transform = stowed( "sword" ); var ho := stowed( "revolver" ); arms.holster.transform = ho * HOL
	# ---- left arm and shield
	var gun := in_hand == "shotgun"; var pulling := draw_t >= 0.
	if shield_on:
		var rest_ := Vector3( .13, -.17, .31 ); var go := Vector3( .23, -.15, .22 ); var up_ := Vector3( -.015, .16, .40 ); var side := Vector3( .02, .02, .36 ); var p := rest_.lerp( go, bob ); var out := Vector3( .42, .05, .9 ).lerp( Vector3( .85, .1, .5 ), bob ); var pole := Vector3( .75, -.62, -.25 )
		if in_hand == "revolver": p = p.lerp( side + Vector3( .10, -.06, .02 ), aim ); out = out.lerp( Vector3( .22, .0, 1. ), aim )
		p = p.lerp( up_, block ) + B_ + Vector3( 0, 0, push_l * .20 ); out = out.lerp( Vector3( .06, .10, 1 ), block ); pole = pole.lerp( Vector3( .95, -.30, -.05 ), block ); p += Vector3( 0, 0, kick.x.z * .3 )
		if load_t >= 0. and in_hand == "revolver": p = p.lerp( Vector3( .02, -.12, .30 ), .8 )
		var wrist := C * p; var o := ( C.basis * out ).normalized(); var el := ( C.basis * pole ).normalized(); var S_ := rig.g( "upperarm_l" ).origin; var guess := ( wrist - ( S_ + ( wrist - S_ ) * .45 + el * .2 ) ).normalized(); rig.reach( "l", wrist, Rig.fr( guess, o ), el, 1., 1. ); var hw := rig.g( "hand_l" ).origin; var e := rig.g( "lowerarm_l" ).origin; var x := ( e - hw ).normalized(); var z := ( o - x * o.dot( x ) ).normalized(); var Bs := Basis( x, z.cross( x ), z )
		arms.shield.transform = Transform3D( Bs, hw + x * .105 + z * .078 + Bs * Vector3( 0, .02, 0 ) ); rig.curl_w.l = 1.; rig.curl.l = [ 1.1, 1.12, 1.15, 1.15, .7 ]
	else: arms.shield.transform = stowed( "shield" ); rig.curl_w.l = lerpf( rig.curl_w.l, 1. if gun or in_hand == "axe" and two > .3 else 0., 1. - exp( -12. * dt ) )
	# ---- right hand
	rig.curl_w.r = 1. if in_hand != "" else .4
	match in_hand:
		"shotgun": _shotgun( C, B_, dt )
		"revolver": _revolver( C, B_, dt )
		"sword", "axe", "torch": _blade( C, dt )
	_hat( C )
	if pulling:
		var n := mode if draw_t < .47 else next_mode; var w := smoothstep( 0., .28, draw_t ) * ( 1. - smoothstep( .66, 1., draw_t ) ); _reach_stowed( n, w )
		if in_hand == next_mode and in_hand != "" and draw_t > .6 and in_hand in [ "sword", "axe", "torch" ]: _blade( C, 0. )
	if boat and boat.here( self ) and not boat.hop.has( self ): boat.legs( self, true ); boat.hands( self )
func stowed( n: String ) -> Transform3D:
	var s: Array = STOW[ n ]; var x := rig.on( s[ 0 ], s[ 1 ] ); var k: String = "holster" if n == "revolver" else n
	if hang.has( k ): var a: Vector3 = ( hang[ k ] as Spring ).x; var top := x.origin; x = Transform3D( Basis.from_euler( a ), Vector3.ZERO ) * Transform3D( x.basis, Vector3.ZERO ); x.origin = top
	if n == "shield" and in_hand != "shotgun": x.origin += ( rig.g( "spine_03" ) * rig.rest( "spine_03" ).affine_inverse() ).basis * Vector3( 0, .01, -.085 )  # room for the gun slung under it
	return x
func _shotgun( C: Transform3D, b: Vector3, dt: float ) -> void:
	var low := C * E( Vector3( -.115, -.075, .30 ), -.62, .52, .15 ); var port := C * E( Vector3( -.02, -.03, .34 ), .62, .95, -.25 ); var A := Transform3D( Basis( Vector3.UP, rig.aim_yaw * ( 1. - rig.aim_w ) ), C.origin ); var sh := rig.g( "upperarm_r" ).origin; var up_ := Transform3D( Basis( Vector3.UP, rig.aim_yaw * rig.aim_w ) * Basis( X, -pitch_() ), Vector3( sh.x + .055, sh.y + .035, sh.z + .015 ) ) * E( Vector3( 0, 0, .385 ), 0., 0. ); A = A
	var x := low.interpolate_with( port, smoothstep( .55, .9, bob ) * ( 1. - aim ) ).interpolate_with( up_, smoothstep( 0., 1., aim ) ); x.origin += C.basis * b; var tilt := 0.
	if load_t >= 0.: tilt = 1.; x = x.interpolate_with( C * E( Vector3( -.10, -.02, .33 ), .10, .42, -.55 ), .85 * smoothstep( 0., .2, load_t + float( loads < 5 ) ) )
	x = x * Transform3D( Basis.from_euler( Vector3( kick_r.x.x, kick_r.x.y, kick_r.x.z ) * .55 ), kick.x * .55 ); x = x * E( Vector3.ZERO, sway.y, sway.x )
	var sl := 0.; if pump >= 0.: sl = sin( clampf( pump, 0., 1. ) * PI ) ** .8 * .095; x = x * E( Vector3( 0, -.008 * sin( pump * PI ), 0 ), .05 * sin( pump * PI ), 0., -.06 * sin( pump * PI ) )
	arms.shotgun.transform = x; gun_x = x; muzzle = x * Transform3D( Basis(), Vector3( 0, .024, .69 ) ); part( "shotgun/forend", Transform3D( Basis(), Vector3( 0, 0, -sl ) ) ); part( "shotgun/bolt", Transform3D( Basis(), Vector3( 0, 0, -sl ) ) ); part( "shotgun/hammer", Transform3D( Basis( X, -.66 * ( 1. if sl > .03 or not pumped else ham ) ), Vector3.ZERO ) ); part( "shotgun/trigger", Transform3D( Basis( X, trig * .3 ), Vector3.ZERO ) )
	rig.hold( "r", x * Vector3( .004, -.052, -.088 ), x.basis * Vector3( .10, -.52, .85 ), x.basis * Vector3( -.93, .30, .20 ), C.basis * Vector3( -.62, -.80, -.10 ), 1. ); rig.curl.r = [ .62 + trig * .35, 1.12, 1.16, 1.18, .75 ]
	var fore := x * Vector3( .006, -.020, .335 - sl ); var f := x.basis * Vector3( -.78, .10, .62 ); var n := x.basis * Vector3( .18, -.98, .0 ); var pole := C.basis * Vector3( .55, -.95, .05 )
	if load_t >= 0.:
		var pouch := rig.on( "pelvis", Transform3D( Basis(), Vector3( .17, 1.05, .16 ) ) ).origin; var port_ := x * Vector3( .01, -.055, .075 ); var k := load_t; var at := fore.lerp( pouch, smoothstep( 0., .30, k ) ) if k < .34 else pouch.lerp( port_, smoothstep( .34, .66, k ) ) if k < .70 else ( port_ + x.basis * Vector3( 0, .01, .02 ) * smoothstep( .70, .80, k ) ).lerp( fore, smoothstep( .84, 1., k ) ); rig.hold( "l", at, f.lerp( Vector3( -.2, -.9, .3 ), sin( clampf( k / .5, 0., 1. ) * PI ) ), n.lerp( Vector3( .8, -.2, .5 ), sin( clampf( k / .6, 0., 1. ) * PI ) ), pole, 1. ); rig.curl.l = [ .9, .95, 1., 1., .8 ]
	else: rig.hold( "l", fore, f, n, pole, 1. - ( smoothstep( 0., .2, draw_t ) if draw_t >= 0. and next_mode != "shotgun" else 0. ) ); rig.curl.l = [ .80, .86, .92, .95, .55 ]
func pitch_() -> float: return rig.pitch
func _revolver( C: Transform3D, b: Vector3, dt: float ) -> void:
	var low := C * E( Vector3( -.20, -.27, .30 ), -.75, .18 ); var sh := rig.g( "upperarm_r" ).origin; var up_ := Transform3D( Basis( Vector3.UP, rig.aim_yaw * rig.aim_w ) * Basis( X, -pitch_() ), Vector3( sh.x + .075, sh.y + .085, sh.z ) ) * E( Vector3( 0, 0, .56 ), 0., 0. ); var x := low.interpolate_with( up_, smoothstep( 0., 1., aim ) ); x.origin += C.basis * b
	if load_t >= 0.: x = x.interpolate_with( C * E( Vector3( -.08, -.04, .34 ), .25, .45 ), smoothstep( 0., .15, load_t ) * ( 1. - smoothstep( .9, 1., load_t ) ) )
	x = x * Transform3D( Basis.from_euler( kick_r.x * 1.25 ), kick.x * .4 ); x = x * E( Vector3.ZERO, sway.y, sway.x ); arms.revolver.transform = x; gun_x = x; muzzle = x * Transform3D( Basis(), Vector3( 0, .018, .22 ) )
	var br := Transform3D( Basis( X, .75 * open_ ), Vector3.ZERO ); part( "revolver/barrel_with_rib", br ); var hx: Transform3D = nodes[ "revolver/barrel_with_rib" ][ 1 ]; var cx: Transform3D = nodes[ "revolver/cylinder" ][ 1 ]; nodes[ "revolver/cylinder" ][ 0 ].transform = hx * br * hx.affine_inverse() * cx * Transform3D( Basis( Z, cyl ), Vector3.ZERO ); part( "revolver/barrel_latch", Transform3D( Basis( X, .3 * open_ ), Vector3.ZERO ) ); part( "revolver/hammer", Transform3D( Basis( X, -.7 * ham ), Vector3.ZERO ) ); part( "revolver/trigger", Transform3D( Basis( X, .25 * trig ), Vector3.ZERO ) )
	rig.hold( "r", x * Vector3( .002, -.058, -.022 ), x.basis * Vector3( .06, -.30, .95 ), x.basis * Vector3( -1., 0, .06 ), C.basis * Vector3( -.7, -.85, -.1 ), 1. ); rig.curl.r = [ .62 + trig * .4, 1.15, 1.18, 1.2, .55 ]
func _blade( _C: Transform3D, dt: float ) -> void:  # held the way the clip moves the hand
	var tw := 0. if busy() or two > .3 else 1. - .55 * bob if state in [ "move", "crouch" ] else 0.; arm_rest = lerpf( arm_rest, tw, 1. - exp( -( 7. if tw > arm_rest else 22. ) * dt ) )
	if arm_rest > .01 and ( draw_t < 0. or draw_t > .62 ):
		var hp := Vector3( -.27, -.30, .15 ); var t_ := Vector3( -.12, -.38, .92 ); if in_hand == "torch": hp = Vector3( -.25, .02, .33 ); t_ = Vector3( -.25, .92, .30 )
		elif in_hand == "axe": hp = Vector3( -.27, -.33, .10 ); t_ = Vector3( .05, -.12, .99 )
		elif blocking: hp = Vector3( -.30, -.12, .10 ); t_ = Vector3( -.20, .62, .76 )
		t_ = t_.normalized(); var n_ := Vector3( -1, 0, -.12 ); var w_ := arm_rest * ( smoothstep( .62, 1., draw_t ) if draw_t >= 0. else 1. ); rig.hold( "r", _C * ( hp + Vector3( 0, sin( phase * TAU * 2. ) * .012 * bob, 0 ) ), _C.basis * t_.cross( n_ ), _C.basis * n_, _C.basis * Vector3( -.55, -.35, -.85 ), w_, .70, .030 )
	var h := rig.palm_frame( "r", .70, .030 ); var f := h.basis.x; var n := h.basis.y; var t := h.basis.z
	if in_hand == "sword": var z := ( t * .955 + f * .30 ).normalized(); arms.sword.transform = Transform3D( Basis( n.cross( z ).normalized(), n, z ).orthonormalized(), h.origin + z * .080 ); rig.curl.r = [ 1.02, 1.1, 1.14, 1.16, .8 ]; muzzle = arms.sword.transform * Transform3D( Basis(), Vector3( 0, 0, .8 ) )
	elif in_hand == "torch": var up_ := ( t * .9 + Vector3.UP * .5 + f * .1 ).normalized(); var x_ := up_.cross( f ).normalized(); arms.torch.transform = Transform3D( Basis( x_, up_, x_.cross( up_ ) ), h.origin + up_ * .10 ); rig.curl.r = [ 1.08, 1.14, 1.16, 1.18, .8 ]; muzzle = arms.torch.transform * Transform3D( Basis(), Vector3( 0, .24, 0 ) )
	else:
		var up_ := ( t * .97 + f * .24 ).normalized(); var x_ := up_.cross( f ).normalized(); var grip := lerpf( .10, -.10, two ); arms.axe.transform = Transform3D( Basis( x_, up_, x_.cross( up_ ) ), h.origin - up_ * grip ); rig.curl.r = [ 1.06, 1.12, 1.15, 1.17, .8 ]; muzzle = arms.axe.transform * Transform3D( Basis(), Vector3( 0, .345, .14 ) )
		if two > .02: var a: Transform3D = arms.axe.transform; rig.hold( "l", a * Vector3( 0, -.30, 0 ), a.basis * Vector3( -.2, .1, 1 ), a.basis * Vector3( .97, 0, .2 ), Vector3( .6, -.8, .2 ), two ); rig.curl.l = [ 1.06, 1.12, 1.15, 1.17, .8 ]
var HOL := Transform3D(); var arm_rest := 0.
func cam_rand( s: float ) -> Vector3: var a := randf() * TAU; var r := sqrt( randf() ) * s; return ( global_basis.x * cos( a ) + Vector3.UP * sin( a ) ) * r
