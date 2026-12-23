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
# ---- nothing he carries goes into him: the core knows how far his armour stands off every bone and moves each thing out of it, a little turned, a little shifted
const ARMS_ := 7680; const LEGS_ := 480; const TRUNK := 15; const ALL_ := TRUNK | LEGS_; const HEAD_ := 16  # which parts of the body count
var fit_id := {}; var fit_bones: Array = []; var fit_was := {}; var fit_dt := .016
func _fit_load() -> void:
	var j: Dictionary = JSON.parse_string( FileAccess.get_file_as_string( "res://chars/fit.json" ) ); Land.core.gear_body( PackedFloat32Array( j.seg ), PackedFloat32Array( j.r ), int( j.nt ), int( j.na ) ); fit_bones = j.bones
	for n: String in j.gear: fit_id[ n ] = Land.core.gear_item( PackedFloat32Array( j.gear[ n ] ) )
func _fit_pose() -> void:
	var a := []; for b: String in fit_bones: a.append( rig.g( b ) * rig.rest( b ).affine_inverse() )
	Land.core.gear_pose( a )
func fit( n: String, x: Transform3D, mask: int, hold_: Vector3, move := 1., turn_ := 6., off := .006, most := 1.1 ) -> Transform3D:  # starts from where it lay a moment ago, so it slides and never jumps
	if fit_id.is_empty(): return x
	var d: Transform3D = fit_was.get( n, Transform3D() ); d = d.interpolate_with( Transform3D(), 1. - exp( -7. * fit_dt ) ); var y: Transform3D = Land.core.gear_fit( fit_id[ n.trim_suffix( "_" ).trim_suffix( "#" ) ], x * d, mask, hold_, move, turn_, off, most ); fit_was[ n ] = x.affine_inverse() * y; return y
func off_ground( x: Transform3D, by: Vector3, tip: Vector3, room := .025 ) -> Transform3D:  # what is long and hangs low is turned about the point it is held by until its end lies on the ground, never in it
	var e := x * tip; if swimming or airborne or e.y > .5 or not rig.ground.is_valid(): return x
	var o := x * by; var d := e - o; var L := d.length(); var fl: float = rig.ground.call( e )[ 0 ] + room; if e.y >= fl or L < .05: return x
	var up := clampf( ( fl - o.y ) / L, -.98, .98 ); var f := Vector3( d.x, 0, d.z ); f = f.normalized() if f.length() > .02 else Vector3( 0, 0, 1 ); var b := Basis( Quaternion( d / L, f * sqrt( 1. - up * up ) + Vector3( 0, up, 0 ) ) ); return Transform3D( b * x.basis, o + b * ( x.origin - o ) )
func follow_hand( q: String, a: Transform3D, b: Transform3D ) -> void:  # the thing in this hand has moved from a to b: the hand goes with it
	var d := b * a.affine_inverse(); if d.origin.length() + ( d.basis.x - Vector3.RIGHT ).length() < .0012 and ( d.basis.y - Vector3.UP ).length() < .001: return
	var H := rig.g( "hand_" + q ); var U := rig.g( "upperarm_" + q ).origin; var pole := rig.g( "lowerarm_" + q ).origin - ( U + H.origin ) * .5; var w := d * H.origin; var F := d.basis.orthonormalized() * H.basis.orthonormalized() * ( rig.hand[ q ] as Basis ); rig.reach( q, w, F, pole, 1., 1. )
func _ready() -> void:
	super()
	for n: String in [ "sword", "scabbard", "holster", "shotgun", "revolver", "axe", "torch", "shield" ]:
		var m: Node3D = load( "res://chars/arm_%s.glb" % n ).instantiate(); sk.add_child( m ); skins.append_array( Wardrobe.dress( m, "knight" ) ); arms[ n ] = m
		for c in m.find_children( "*", "MeshInstance3D", true, false ): nodes[ n + "/" + c.name ] = [ c, ( c as Node3D ).transform ]
	for i: MeshInstance3D in model.find_children( "helm_*", "MeshInstance3D", true, false ):  # the same helmet once more, free of the head, to be carried and hung up
		hat = MeshInstance3D.new(); hat.mesh = i.mesh; for s in i.mesh.get_surface_count(): hat.set_surface_override_material( s, i.get_active_material( s ) )
		sk.add_child( hat ); skins.append( hat )
	for i in 4: var b := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3( .020, 1., .004 ); b.mesh = bm; b.material_override = Wardrobe.get_( "knight", "leather" ); b.visible = false; sk.add_child( b ); straps.append( b )
	for i: MeshInstance3D in model.find_children( "cape_*", "MeshInstance3D", true, false ): cape = Cloth.new( sk, i, func( _v: Vector3, w: Dictionary ) -> bool: return w.get( "spine_03", 0. ) > .5, .30 ); skins.append( cape.mi ); cape.mi.set_instance_shader_parameter( "soak", Vector4( 0, -99, 0, 0 ) )
	for i: MeshInstance3D in model.find_children( "skirt_*", "MeshInstance3D", true, false ): kilt = Cloth.new( sk, i, func( v: Vector3, _w: Dictionary ) -> bool: return v.y > .90, .10, false, func( v: Vector3 ) -> Vector3: var q := clampf( ( .90 - v.y ) / .31, 0., 1. ); return Vector3( v.x * ( 1. + .22 * q ), v.y - .02 * q, v.z * ( 1. + .30 * q ) ), .05 ); kilt.aside = true; skins.append( kilt.mi )
	_fit_load(); rig.solve = _solve; set_helm( true )
# ---- the helmet: the right hand lifts it off, the left helps if it is free, and it hangs on his belt by its strap
const HAT_C := Vector3( 0, 1.72, .07 ); const HAT_S := 2.1; var hat: MeshInstance3D; var hair_m: Array[ MeshInstance3D ] = []; var hat_t := -1.; var hat_to := true; var hat_had := ""; var hat_u := 0.
var straps: Array[ MeshInstance3D ] = []; var ride := 0.
func _hat_ride() -> void:  # after the cape has moved: the helmet lies on it, and the strap runs round its edge to the belt
	for b in straps: b.visible = hat_u >= 1. and hat.visible
	if hat_u < .7 or not hat.visible: return
	var P := rig.g( "pelvis" ) * rig.rest( "pelvis" ).affine_inverse(); var out := P.basis * Vector3( -.25, 0, -1. ); out.y = 0.; out = out.normalized(); var push := 0.; var h := hat.transform * HAT_C
	if cape: push = Land.core.cloth_reach( cape.id, h, out, .15 ) + .125  # how far the cloth stands out where the helmet hangs
	ride = clampf( push, 0., .6 ); hat.position += out * ride * smoothstep( .7, 1., hat_u ); if hat_u < 1.: return
	var top := hat.transform * ( HAT_C + Vector3( 0, .185, -.06 ) ); var bow := P * Vector3( -.185, 1.02, .03 ); var bend := P * Vector3( -.325, 1.01, -.10 ) + out * ride * .45; var bend2 := bend.lerp( top, .5 ) + out * .02 + Vector3( 0, .012, 0 )
	for q: Array in [ [ 0, bow, bend ], [ 1, bend, bend2 ], [ 2, bend2, top ], [ 3, top, hat.transform * ( HAT_C + Vector3( 0, .13, .03 ) ) ] ]:
		var a: Vector3 = q[ 1 ]; var d: Vector3 = q[ 2 ] - a; var L := d.length(); var y := d / maxf( L, .001 ); var z := ( out - y * y.dot( out ) ).normalized(); straps[ q[ 0 ] ].transform = Transform3D( Basis( y.cross( z ), y * ( L + .006 ), z ), a + d * .5 )
func set_helm( on: bool ) -> void: helm = on; hat_to = on; hat_t = -1.; hat_u = 0. if on else 1.; _hat_show()
func _hat_show() -> void:
	var worn := helm and hat_t < 0.; hat.visible = not worn; for i: MeshInstance3D in model.find_children( "*", "MeshInstance3D", true, false ):
		if i.name.begins_with( "helm_" ): i.visible = worn
		if i.name.begins_with( "hair" ) or i.name.begins_with( "beard" ): i.visible = hat_u > .10; if not i in hair_m: hair_m.append( i )  # pressed flat for as long as the steel is on it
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
	var k := smoothstep( .28, .82, hat_t ); hat_u = 1. - k if hat_to else k; for h_ in hair_m: h_.visible = hat_u > .10
	var x := _hat_at( hat_u ); hat.transform = x * Transform3D( Basis(), -HAT_C ); var pole := C.basis * Vector3( -.75, -.55, -.30 ); rig.head_add = Vector3( .22 * smoothstep( .10, .30, hat_t ) * ( 1. - smoothstep( .45, .65, hat_t ) ) if not hat_to else .22 * smoothstep( .45, .65, hat_t ) * ( 1. - smoothstep( .80, .95, hat_t ) ), 0, 0 )
	var w := smoothstep( .12, .28, hat_t ) * ( 1. - smoothstep( .82, .90, hat_t ) ); rig.hold( "r", x * Vector3( -.128, -.085, .055 ), x.basis * Vector3( .12, .80, .58 ), x.basis * Vector3( -1., .05, .1 ), pole, w ); rig.curl_w.r = 1.; rig.curl.r = [ .55, .6, .62, .62, .35 ]
	if not shield_on: rig.hold( "l", x * Vector3( .128, -.085, .055 ), x.basis * Vector3( -.12, .80, .58 ), x.basis * Vector3( 1., .05, .1 ), C.basis * Vector3( .75, -.55, -.30 ), w * ( 1. - smoothstep( .34, .56, hat_u ) ) ); rig.curl_w.l = 1.; rig.curl.l = [ .55, .6, .62, .62, .35 ]
	if hat_had != "": _reach_stowed( mode, smoothstep( 0., .10, hat_t ) * ( 1. - smoothstep( .13, .20, hat_t ) ) + smoothstep( .84, .90, hat_t ) * ( 1. - smoothstep( .93, 1., hat_t ) ) )
func _reach_stowed( n: String, w: float ) -> void:  # the hand travels to where the thing hangs
	if w < .001: return
	var gp: Vector3 = { sword = Vector3( 0, 0, -.075 ), shotgun = Vector3( 0, -.045, -.08 ), revolver = Vector3( 0, -.06, -.03 ), axe = Vector3( 0, .20, 0 ), torch = Vector3( 0, -.16, 0 ) }[ n ]
	var f := Vector3( .5, -.2, -.6 ) if n in [ "shotgun" ] else Vector3( .5, -.5, -.3 ) if n in [ "sword", "axe" ] else Vector3( 0, -1, -.1 ); var nn := Vector3( -.3, .9, -.2 ) if n == "shotgun" else Vector3( 0, .3, 1 ) if n == "sword" else Vector3( -1, 0, 0 ); rig.hold( "r", ( arms[ n ].transform if n != in_hand else stowed( n ) ) * gp, f, nn, Vector3( -1., -.1, -.3 ), w )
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
		var was := draw_t; draw_t += dt / .78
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
	var C := chest(); var la := acc.rotated( Vector3.UP, -rotation.y ); var ph := phase * TAU * 2.; var run := clampf( speed / 6.5, 0., 1. ) if state == "move" else 0.; kick.step( dt ); kick_r.step( dt ); body_kick.step( dt ); rig.flinch = body_kick.x; fit_dt = dt; _fit_pose()
	bob = lerpf( bob, run, 1. - exp( -8. * dt ) ); var B_ := Vector3( sin( ph * .5 ) * .016, -absf( sin( ph * .5 ) ) * .022, 0 ) * bob * ( 1. - aim * .6 )
	# stowed gear swings
	var ang: Vector3 = Vector3( clampf( -la.z * .05, -.5, .5 ) + sin( ph ) * .06 * bob, 0, clampf( la.x * .05, -.5, .5 ) + sin( ph * .5 ) * .07 * bob )
	for k: String in hang: ( hang[ k ] as Spring ).step( dt, ang * ( .35 if k in [ "shotgun", "shield" ] else 1. ) )
	# ---- left arm and shield
	var gun := in_hand == "shotgun"; var pulling := draw_t >= 0.
	if shield_on:
		var rest_ := Vector3( .13, -.17, .31 ); var go := Vector3( .23, -.15, .22 ); var up_ := Vector3( -.015, .16, .40 ); var side := Vector3( .02, .02, .36 ); var p := rest_.lerp( go, bob ); var out := Vector3( .42, .05, .9 ).lerp( Vector3( .85, .1, .5 ), bob ); var pole := Vector3( .75, -.62, -.25 )
		if in_hand == "revolver": p = p.lerp( side + Vector3( .10, -.06, .02 ), aim ); out = out.lerp( Vector3( .22, .0, 1. ), aim )
		p = p.lerp( up_, block ) + B_ + Vector3( 0, 0, push_l * .20 ); out = out.lerp( Vector3( .06, .10, 1 ), block ); pole = pole.lerp( Vector3( .95, -.30, -.05 ), block ); p += Vector3( 0, 0, kick.x.z * .3 )
		if load_t >= 0. and in_hand == "revolver": p = p.lerp( Vector3( .02, -.12, .30 ), .8 )
		var kn_ := rig.g( "calf_l" ).origin; var up_k := ( kn_ - rig.g( "thigh_l" ).origin ).normalized(); knee_up = lerpf( knee_up, 0. if tumble else smoothstep( -.75, -.15, up_k.y ), 1. - exp( -18. * dt ) )
		var wrist := C * p; var o := ( C.basis * out ).normalized(); var el := ( C.basis * pole ).normalized(); wrist = wrist.lerp( Vector3( kn_.x - .07, maxf( kn_.y + .20, .55 ), maxf( kn_.z, .12 ) + .20 ), knee_up ); o = o.lerp( Vector3( .22, .30, .92 ).normalized(), knee_up ).normalized(); el = el.lerp( Vector3( 1., -.12, .05 ), knee_up ).normalized();  # held over the raised knee, its foot in front of the shin
		var S_ := rig.g( "upperarm_l" ).origin; var guess := ( wrist - ( S_ + ( wrist - S_ ) * .45 + el * .2 ) ).normalized(); rig.reach( "l", wrist + C.basis * push_off, Rig.fr( guess, o ), el, 1., 1. )
		for i in 5:  # the shield is strapped to the forearm: where it would touch him, the arm holds it further off
			var s0 := _strapped( o ); var s1 := fit( "shield", s0, ALL_ | HEAD_ | 512, Vector3( 0, .1, 0 ), 1., 1.2, .012, .55 ); fit_was.erase( "shield" ); s1.origin.y += _dug( s1 ); var by := s1.origin - s0.origin; if by.length() < .003 and s0.basis.z.angle_to( s1.basis.z ) < .02: break
			push_off = push_off.lerp( push_off + C.basis.inverse() * by, .8 ).limit_length( .30 ); o = ( s1.basis.z ).normalized(); guess = ( wrist + C.basis * push_off - ( S_ + ( wrist - S_ ) * .45 + el * .2 ) ).normalized(); rig.reach( "l", wrist + C.basis * push_off, Rig.fr( guess, o ), el, 1., 1. ); _fit_pose()
		push_off *= exp( -5. * dt ); arms.shield.transform = _strapped( o ); rig.curl_w.l = 1.; rig.curl.l = [ 1.1, 1.12, 1.15, 1.15, .7 ]
	else: rig.curl_w.l = lerpf( rig.curl_w.l, 1. if gun or in_hand == "axe" and two > .3 else 0., 1. - exp( -12. * dt ) )
	# ---- right hand
	rig.curl_w.r = 1. if in_hand != "" else .4
	match in_hand:
		"shotgun": _shotgun( C, B_, dt )
		"revolver": _revolver( C, B_, dt )
		"sword", "axe", "torch": _blade( C, dt )
	_hat( C )
	if pulling:
		var n := mode if draw_t < .35 else next_mode; var w := smoothstep( 0., .28, draw_t ) * ( 1. - smoothstep( .66, 1., draw_t ) ); _reach_stowed( n, w )
		if in_hand == next_mode and in_hand != "" and draw_t > .6 and in_hand in [ "sword", "axe", "torch" ]: _blade( C, 0. )
	_steady( C, dt )
	if boat and boat.here( self ) and not boat.hop.has( self ): boat.legs( self, true ); boat.hands( self )
	_hung(); _kilt( dt ); _drape( dt )
var hand_at := Transform3D(); var hand_go := 0.
func _steady( C: Transform3D, dt: float ) -> void:  # while he puts one thing away and takes another the hand travels: no arm is in two places within a blink. What it holds goes along
	var H := rig.g( "hand_r" ); H.basis = H.basis.orthonormalized(); var to := C.affine_inverse() * H; hand_go = .35 if draw_t >= 0. or hat_t >= 0. else maxf( 0., hand_go - dt )
	if hand_go <= 0.: hand_at = to; return
	var way := to.origin - hand_at.origin; if draw_t < 0. and hat_t < 0. and way.length() < .01: hand_go = 0.; hand_at = to; return
	var e := 1. - exp( -34. * dt ); var q0 := hand_at.basis.get_rotation_quaternion(); var q1 := to.basis.get_rotation_quaternion(); var an := q0.angle_to( q1 ); var at := Transform3D( Basis( q0.slerp( q1, minf( e, 26. * dt / maxf( an, .001 ) ) ) ), hand_at.origin + ( way * e ).limit_length( 7.5 * dt ) ); hand_at = at; var X := C * at
	var S_ := rig.g( "upperarm_r" ).origin; var el := rig.g( "lowerarm_r" ).origin - ( S_ + H.origin ) * .5; if el.length() < .03: el = Vector3( -1, -.4, -.4 )
	rig.reach( "r", X.origin, X.basis * ( rig.hand.r as Basis ), el.normalized(), 1., 1. )
	if in_hand != "" and arms.has( in_hand ): var N_ := rig.g( "hand_r" ); N_.basis = N_.basis.orthonormalized(); arms[ in_hand ].transform = N_ * H.affine_inverse() * ( arms[ in_hand ].transform as Transform3D ); var a_: Transform3D = arms[ in_hand ].transform; var b_ := fit( in_hand + "#", a_, ALL_ | HEAD_, Vector3.ZERO, .6, 5., .012 ); follow_hand( "r", a_, b_ ); arms[ in_hand ].transform = b_
var cape: Cloth; const BELT: Array[ Vector3 ] = [ Vector3( .31, .84, -.180 ), Vector3( .25, .94, -.212 ), Vector3( .215, 1.0, -.212 ), Vector3( .165, 1.09, -.194 ), Vector3( .14, 1.15, -.183 ), Vector3( .105, 1.22, -.160 ), Vector3( .07, 1.27, -.138 ), Vector3( .03, 1.34, -.145 ), Vector3( 0, 1.40, -.148 ), Vector3( -.04, 1.46, -.145 ) ]; const BELT_W: Array[ float ] = [ .06, .27, .38, .49, .60, .70, .80, .92, .97, .97 ]  # his sword belt across the back, and how much each point of it follows the chest
var kilt: Cloth
func _kilt( dt: float ) -> void:  # the skirt of his coat lies on the plates of his legs
	if kilt == null: return
	var c := PackedFloat32Array(); var put_ := func( a: Vector3, b: Vector3, r: float ) -> void: c.append_array( [ a.x, a.y, a.z, b.x, b.y, b.z, r, 3. ] )
	var H: Array[ Vector3 ] = []
	for q: String in [ "l", "r" ]: var h := rig.g( "thigh_" + q ).origin; var k := rig.g( "calf_" + q ).origin; var a := rig.g( "foot_" + q ).origin; var m := h.lerp( k, .5 ); H.append( h ); put_.call( h.lerp( k, .12 ), m, .150 ); put_.call( m, k, .132 ); put_.call( k, a, .118 )
	put_.call( H[ 0 ], H[ 1 ], .135 ); kilt.step( Vector3( Land.wind_v.x, 0, Land.wind_v.y ) * .3, vel, .15 if swimming else 1.2, 6. if swimming else 4.5, 0, .0, c, .75, -9. if swimming or airborne else .012, dt )
func _drape( dt: float ) -> void:
	if cape == null: return
	var bp := rig.g( "pelvis" ) * rig.rest( "pelvis" ).affine_inverse(); var bs := rig.g( "spine_03" ) * rig.rest( "spine_03" ).affine_inverse(); var belt := PackedVector3Array(); for i in BELT.size(): belt.append( ( bp * BELT[ i ] ).lerp( bs * BELT[ i ], BELT_W[ i ] ) )
	var c := PackedFloat32Array(); var put_ := func( n: String, a: Vector3, b: Vector3, r: float, over: float ) -> void: var x: Transform3D = arms[ n ].transform; var p := x * a; var q := x * b; c.append_array( [ p.x, p.y, p.z, q.x, q.y, q.z, r, over ] )
	put_.call( "scabbard", Vector3( 0, 0, .0 ), Vector3( 0, 0, .92 ), .050, 0. ); if in_hand != "sword": put_.call( "sword", Vector3( 0, 0, -.25 ), Vector3.ZERO, .045, 0. )
	if in_hand != "axe": put_.call( "axe", Vector3( 0, -.34, 0 ), Vector3( 0, .38, 0 ), .042, 0. ); put_.call( "axe", Vector3( 0, .335, -.04 ), Vector3( 0, .335, .14 ), .042, 0. ); put_.call( "axe", Vector3( 0, .255, .13 ), Vector3( 0, .40, .13 ), .028, 2. )
	if in_hand != "revolver": put_.call( "revolver", Vector3( 0, 0, 0 ), Vector3( 0, -.10, -.035 ), .038, 2. )
	put_.call( "holster", Vector3( 0, 0, -.07 ), Vector3( 0, 0, .23 ), .050, 2. )
	for i in belt.size() - 1: var p := belt[ i ]; var q := belt[ i + 1 ]; c.append_array( [ p.x, p.y, p.z, q.x, q.y, q.z, .072, 2. ] )
	if in_hand != "torch": put_.call( "torch", Vector3( 0, -.24, 0 ), Vector3( 0, .30, 0 ), .064, 2. )
	if in_hand != "shotgun": put_.call( "shotgun", Vector3( 0, -.03, -.28 ), Vector3( 0, 0, .64 ), .055, 1. )
	if not shield_on: put_.call( "shield", Vector3( 0, .16, 0 ), Vector3( 0, -.16, 0 ), .22, 1. )
	var body_ := func( a: Vector3, b: Vector3, r: float ) -> void: c.append_array( [ a.x, a.y, a.z, b.x, b.y, b.z, r, 3. ] )  # it never comes through him, however fast he sits down or turns
	body_.call( rig.g( "pelvis" ).origin, rig.g( "spine_03" ).origin, .12 ); for q: String in [ "l", "r" ]: var h := rig.g( "thigh_" + q ).origin; var k_ := rig.g( "calf_" + q ).origin; body_.call( h, k_, .13 ); body_.call( k_, rig.g( "foot_" + q ).origin, .10 )
	cape.step( Vector3( Land.wind_v.x, 0, Land.wind_v.y ) * .55, vel, .12 if swimming else 1.15, 5. if swimming else 2.2, ALL_ | 512 | 2048, .014, c, .55, -9. if swimming or airborne else .015, dt, .012 if crouching else 0. ); _hat_ride()
func _hung() -> void:  # last of all, when arms and legs are where they will be seen
	_fit_pose()
	for n: String in [ "sword", "shotgun", "revolver", "axe", "torch" ]:
		if n != in_hand and n != "sword" and n != "revolver": arms[ n ].transform = fit( n + "_", stowed( n ), ALL_ | ( 5120 if n == "torch" and draw_t < 0. and hat_t < 0. else 0 ), Vector3( 0, 0, -.1 ) if n == "shotgun" else Vector3( 0, .1, 0 ), 1., 5. )
	var ss := fit( "scabbard" if in_hand == "sword" else "sword_", stowed( "sword" ), ALL_ | 1536, Vector3( 0, 0, .06 ), .6, 8. ); ss = off_ground( ss, Vector3.ZERO, Vector3( 0, 0, .94 ) ); arms.scabbard.transform = ss; if in_hand != "sword": arms.sword.transform = ss
	if in_hand != "axe": arms.axe.transform = off_ground( arms.axe.transform, Vector3( 0, .30, 0 ), Vector3( 0, -.37, 0 ) )
	var ho := fit( "holster", stowed( "revolver" ), ALL_ | 5120, Vector3( 0, 0, -.05 ), 1., 5. ); if in_hand != "revolver": ho = fit( "revolver_", ho, ALL_, Vector3( 0, 0, -.05 ), 1., 5. )
	arms.holster.transform = ho * HOL; if in_hand != "revolver": arms.revolver.transform = ho
	if not shield_on: arms.shield.transform = fit( "shield_", stowed( "shield" ), ALL_, Vector3( 0, .1, 0 ), 1., 3. )
var push_off := Vector3.ZERO; var knee_up := 0.
func _dug( x: Transform3D ) -> float:  # how deep the edge of the shield is in the ground
	if swimming or airborne or not rig.ground.is_valid(): return 0.
	var low := Vector3( 0, 9., 0 ); for q: Vector3 in RIM: var p := x * q; if p.y < low.y: low = p
	return maxf( 0., float( rig.ground.call( low )[ 0 ] ) + .02 - low.y ) if low.y < .4 else 0.
const RIM: Array[ Vector3 ] = [ Vector3( 0, -.41, 0 ), Vector3( .17, -.24, 0 ), Vector3( -.17, -.24, 0 ), Vector3( .27, 0, 0 ), Vector3( -.27, 0, 0 ), Vector3( .28, .35, 0 ), Vector3( -.28, .35, 0 ) ]
func _strapped( o: Vector3 ) -> Transform3D: var hw := rig.g( "hand_l" ).origin; var x := ( rig.g( "lowerarm_l" ).origin - hw ).normalized(); var z := ( o - x * o.dot( x ) ).normalized(); var b := Basis( x, z.cross( x ), z ); return Transform3D( b, hw + x * .105 + z * .078 + b * Vector3( 0, .02, 0 ) )
func stowed( n: String ) -> Transform3D:
	var s: Array = STOW[ n ]; var x := rig.on( s[ 0 ], s[ 1 ] ); var k: String = "holster" if n == "revolver" else n
	if hang.has( k ): var a: Vector3 = ( hang[ k ] as Spring ).x; var top := x.origin; x = Transform3D( Basis.from_euler( a ), Vector3.ZERO ) * Transform3D( x.basis, Vector3.ZERO ); x.origin = top
	if n == "shield" and in_hand != "shotgun": x.origin += ( rig.g( "spine_03" ) * rig.rest( "spine_03" ).affine_inverse() ).basis * Vector3( 0, .01, -.085 )  # room for the gun slung under it
	return x
var squat := 0.; var tumble := false
func _shotgun( C: Transform3D, b: Vector3, dt: float ) -> void:
	squat = move_toward( squat, 1. if crouching and not tumble else 0., dt * 3. )
	var low := C * E( Vector3( -.075, -.095, .395 ) + Vector3( .015, .02, .045 ) * squat, -.58 + .16 * squat, .66 + .10 * squat, .15 ); var port := C * E( Vector3( -.02, -.03, .34 ), .62, .95, -.25 ); var A := Transform3D( Basis( Vector3.UP, rig.aim_yaw * ( 1. - rig.aim_w ) ), C.origin ); var sh := rig.g( "upperarm_r" ).origin; var up_ := Transform3D( Basis( Vector3.UP, rig.aim_yaw * rig.aim_w ) * Basis( X, -pitch_() ), Vector3( sh.x + .055, sh.y + .035, sh.z + .015 ) ) * E( Vector3( 0, 0, .385 ), 0., 0. ); A = A
	var x := low.interpolate_with( port, smoothstep( .55, .9, bob ) * ( 1. - aim ) ).interpolate_with( up_, smoothstep( 0., 1., aim ) ); x.origin += C.basis * b; var tilt := 0.
	if load_t >= 0.: tilt = 1.; x = x.interpolate_with( C * E( Vector3( -.10, -.02, .33 ), .10, .42, -.55 ), .85 * smoothstep( 0., .2, load_t + float( loads < 5 ) ) )
	x = x * Transform3D( Basis.from_euler( Vector3( kick_r.x.x, kick_r.x.y, kick_r.x.z ) * .55 ), kick.x * .55 ); x = x * E( Vector3.ZERO, sway.y, sway.x )
	var sl := 0.; if pump >= 0.: sl = sin( clampf( pump, 0., 1. ) * PI ) ** .8 * .095; x = x * E( Vector3( 0, -.008 * sin( pump * PI ), 0 ), .05 * sin( pump * PI ), 0., -.06 * sin( pump * PI ) )
	x = fit( "shotgun", x, LEGS_ | 1 if aim > .75 else ALL_, Vector3( 0, 0, -.05 ), 1., 3., .01 )
	_grasp( x, C ); if aim < .5 and draw_t < 0.: _fit_pose(); x = fit( "shotgun#", x, ( ALL_ | HEAD_ | 2048 ) if aim < .3 else 2048 | LEGS_ | 1, Vector3( .004, -.052, -.088 ), .25, 6., .012 ); _grasp( x, C )  # the stock keeps off his own arm
	arms.shotgun.transform = x; gun_x = x; muzzle = x * Transform3D( Basis(), Vector3( 0, .024, .69 ) ); part( "shotgun/forend", Transform3D( Basis(), Vector3( 0, 0, -sl ) ) ); part( "shotgun/bolt", Transform3D( Basis(), Vector3( 0, 0, -sl ) ) ); part( "shotgun/hammer", Transform3D( Basis( X, -.66 * ( 1. if sl > .03 or not pumped else ham ) ), Vector3.ZERO ) ); part( "shotgun/trigger", Transform3D( Basis( X, trig * .3 ), Vector3.ZERO ) )
	rig.curl.r = [ .62 + trig * .35, 1.12, 1.16, 1.18, .75 ]
	var fore := x * Vector3( .006, -.020, .335 - sl ); var f := x.basis * Vector3( -.78, .10, .62 ); var n := x.basis * Vector3( .18, -.98, .0 ); var pole := C.basis * Vector3( .55, -.95, .05 )
	if load_t >= 0.:
		var pouch := rig.on( "pelvis", Transform3D( Basis(), Vector3( .17, 1.05, .16 ) ) ).origin; var port_ := x * Vector3( .01, -.055, .075 ); var k := load_t; var at := fore.lerp( pouch, smoothstep( 0., .30, k ) ) if k < .34 else pouch.lerp( port_, smoothstep( .34, .66, k ) ) if k < .70 else ( port_ + x.basis * Vector3( 0, .01, .02 ) * smoothstep( .70, .80, k ) ).lerp( fore, smoothstep( .84, 1., k ) ); rig.hold( "l", at, f.lerp( Vector3( -.2, -.9, .3 ), sin( clampf( k / .5, 0., 1. ) * PI ) ), n.lerp( Vector3( .8, -.2, .5 ), sin( clampf( k / .6, 0., 1. ) * PI ) ), pole, 1. ); rig.curl.l = [ .9, .95, 1., 1., .8 ]
	else: rig.hold( "l", fore, f, n, pole, 1. - ( smoothstep( 0., .2, draw_t ) if draw_t >= 0. and next_mode != "shotgun" else 0. ) ); rig.curl.l = [ .80, .86, .92, .95, .55 ]
func _grasp( x: Transform3D, C: Transform3D ) -> void: rig.hold( "r", x * Vector3( .004, -.052, -.088 ), x.basis * Vector3( .10, -.52, .85 ), x.basis * Vector3( -.93, .30, .20 ), C.basis * Vector3( -.62, -.80, -.10 ).lerp( Vector3( -1.2, -.25, -.12 ), 1. - aim ), 1. )
func pitch_() -> float: return rig.pitch
func _revolver( C: Transform3D, b: Vector3, dt: float ) -> void:
	var low := C * E( Vector3( -.20, -.27, .30 ), -.75, .18 ); var sh := rig.g( "upperarm_r" ).origin; var up_ := Transform3D( Basis( Vector3.UP, rig.aim_yaw * rig.aim_w ) * Basis( X, -pitch_() ), Vector3( sh.x + .075, sh.y + .085, sh.z ) ) * E( Vector3( 0, 0, .56 ), 0., 0. ); var x := low.interpolate_with( up_, smoothstep( 0., 1., aim ) ); x.origin += C.basis * b
	if load_t >= 0.: x = x.interpolate_with( C * E( Vector3( -.08, -.04, .34 ), .25, .45 ), smoothstep( 0., .15, load_t ) * ( 1. - smoothstep( .9, 1., load_t ) ) )
	x = x * Transform3D( Basis.from_euler( kick_r.x * 1.25 ), kick.x * .4 ); x = x * E( Vector3.ZERO, sway.y, sway.x ); x = fit( "revolver", x, ALL_, Vector3.ZERO, 1., 1.5, .02 ); arms.revolver.transform = x; gun_x = x; muzzle = x * Transform3D( Basis(), Vector3( 0, .018, .22 ) )
	var br := Transform3D( Basis( X, .75 * open_ ), Vector3.ZERO ); part( "revolver/barrel_with_rib", br ); var hx: Transform3D = nodes[ "revolver/barrel_with_rib" ][ 1 ]; var cx: Transform3D = nodes[ "revolver/cylinder" ][ 1 ]; nodes[ "revolver/cylinder" ][ 0 ].transform = hx * br * hx.affine_inverse() * cx * Transform3D( Basis( Z, cyl ), Vector3.ZERO ); part( "revolver/barrel_latch", Transform3D( Basis( X, .3 * open_ ), Vector3.ZERO ) ); part( "revolver/hammer", Transform3D( Basis( X, -.7 * ham ), Vector3.ZERO ) ); part( "revolver/trigger", Transform3D( Basis( X, .25 * trig ), Vector3.ZERO ) )
	rig.hold( "r", x * Vector3( .002, -.058, -.022 ), x.basis * Vector3( .06, -.30, .95 ), x.basis * Vector3( -1., 0, .06 ), C.basis * Vector3( -.7, -.85, -.1 ), 1. ); rig.curl.r = [ .62 + trig * .4, 1.15, 1.18, 1.2, .55 ]
func _blade( _C: Transform3D, dt: float ) -> void:  # held the way the clip moves the hand
	var tw := 0. if busy() or two > .3 else 1. - .55 * bob if state in [ "move", "crouch" ] else 0.; arm_rest = lerpf( arm_rest, tw, 1. - exp( -( 7. if tw > arm_rest else 22. ) * dt ) )
	if arm_rest > .01 and ( draw_t < 0. or draw_t > .62 ):
		var hp := Vector3( -.27, -.30, .15 ); var t_ := Vector3( -.12, -.38, .92 ); if in_hand == "torch": hp = Vector3( -.25, .02, .33 ); t_ = Vector3( -.25, .92, .30 )
		elif in_hand == "axe": hp = Vector3( -.27, -.33, .10 ); t_ = Vector3( .05, -.12, .99 )
		elif blocking: hp = Vector3( -.30, -.12, .10 ); t_ = Vector3( -.20, .62, .76 )
		t_ = t_.normalized(); var n_ := Vector3( -1, 0, -.12 ); var w_ := arm_rest * ( smoothstep( .62, 1., draw_t ) if draw_t >= 0. else 1. ); rig.hold( "r", _C * ( hp + Vector3( 0, sin( phase * TAU * 2. ) * .012 * bob, 0 ) ), _C.basis * t_.cross( n_ ), _C.basis * n_, _C.basis * Vector3( -.55, -.35, -.85 ), w_, .70, .030 )
	_grip(); var a_: Transform3D = arms[ in_hand ].transform; var b_ := fit( in_hand, a_, ALL_ | HEAD_, { sword = Vector3( 0, 0, -.08 ), axe = Vector3( 0, -.05, 0 ), torch = Vector3( 0, -.1, 0 ) }[ in_hand ], .6, 5., .012 ); b_ = off_ground( b_, Vector3( 0, 0, -.08 ), Vector3( 0, 0, .93 ) ) if in_hand == "sword" else off_ground( b_, Vector3.ZERO, Vector3( 0, .39, .10 ) if in_hand == "axe" else Vector3( 0, .30, 0 ) ); follow_hand( "r", a_, b_ ); arms[ in_hand ].transform = b_
	if in_hand == "axe" and two > .02: rig.hold( "l", b_ * Vector3( 0, -.30, 0 ), b_.basis * Vector3( -.2, .1, 1 ), b_.basis * Vector3( .97, 0, .2 ), Vector3( .6, -.8, .2 ), two )
func _grip() -> void:
	var h := rig.palm_frame( "r", .70, .030 ); var f := h.basis.x; var n := h.basis.y; var t := h.basis.z
	if in_hand == "sword": var z := ( t * .955 + f * .30 ).normalized(); arms.sword.transform = Transform3D( Basis( n.cross( z ).normalized(), n, z ).orthonormalized(), h.origin + z * .080 ); rig.curl.r = [ 1.02, 1.1, 1.14, 1.16, .8 ]; muzzle = arms.sword.transform * Transform3D( Basis(), Vector3( 0, 0, .8 ) )
	elif in_hand == "torch": var up_ := ( t * .9 + Vector3.UP * .5 + f * .1 ).normalized(); var x_ := up_.cross( f ).normalized(); arms.torch.transform = Transform3D( Basis( x_, up_, x_.cross( up_ ) ), h.origin + up_ * .10 ); rig.curl.r = [ 1.08, 1.14, 1.16, 1.18, .8 ]; muzzle = arms.torch.transform * Transform3D( Basis(), Vector3( 0, .24, 0 ) )
	else:
		var up_ := ( t * .97 + f * .24 ).normalized(); var x_ := up_.cross( f ).normalized(); var grip := lerpf( .10, -.10, two ); arms.axe.transform = Transform3D( Basis( x_, up_, x_.cross( up_ ) ), h.origin - up_ * grip ); rig.curl.r = [ 1.06, 1.12, 1.15, 1.17, .8 ]; muzzle = arms.axe.transform * Transform3D( Basis(), Vector3( 0, .345, .14 ) )
		if two > .02: var a: Transform3D = arms.axe.transform; rig.hold( "l", a * Vector3( 0, -.30, 0 ), a.basis * Vector3( -.2, .1, 1 ), a.basis * Vector3( .97, 0, .2 ), Vector3( .6, -.8, .2 ), two ); rig.curl.l = [ 1.06, 1.12, 1.15, 1.17, .8 ]
var HOL := Transform3D(); var arm_rest := 0.
func cam_rand( s: float ) -> Vector3: var a := randf() * TAU; var r := sqrt( randf() ) * s; return ( global_basis.x * cos( a ) + Vector3.UP * sin( a ) ) * r
