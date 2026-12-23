class_name Player extends Node3D
# The player's side of the knight: camera, movement, weapons, and what his hands can do.
var k: Knight; var cam := Camera3D.new(); var n: Nature; var fx: Fx; var hud: Hud; var wife: Wife; var boat: Boat; var boats: Array[ Boat ] = []; var car: Car
var cy := 0.; var cp := -.08; var dist := 3.1; var side := 1.; var dist_now := 3.; var fov_now := 62.; var cam_at := Vector3.ZERO; var kick_p := 0.; var kick_y := 0.; var stick := Vector2.ZERO; var look := Vector2.ZERO; var held := {}; var frozen := true; var title := true
var hv := Vector3.ZERO; var vy := 0.; var ground := true; var air := 0.; var top_y := 0.; var stamina := 1.; var swim := false; var roll := -1.; var roll_v := Vector3.ZERO; var jump_t := -1.; var wake := 0.; var crouch_on := false
var combo := 0; var combo_until := 0.; var queued := false; var tip := []; var struck := {}; var swinging := false; var peak := 0.; var swooshed := false; var hitstop := 0.; var aim_hold := 0.; var fire_want := 0.; var cool := 0.; var pump_in := -1.; var throw_t := -1.; var daggers := 6; var flying: Array = []; var stuck: Array = []; var flame: Fx.Flame; var torch_lit := true; var torch_wet := 0.; var hint := {}; var hint_t := 0.; var breath_t := 2.; var dead_t := 0.; var spawn := Vector3( 108.5, 0, -34.5 ); var spawn_yaw := 2.4; var noise_r := 0.; var safe := Vector3.ZERO; var hurt := 0.; var bump := 0.; var bump_s := 1.; var mark_ := Vector3.INF
signal did( what: String )
const SHELL := preload( "res://chars/arm_shell.glb" ); const CASE := preload( "res://chars/arm_case.glb" ); const DAGGER := preload( "res://chars/arm_dagger.glb" )
static func keys() -> void:
	var K := { fwd = [ KEY_W, KEY_UP ], back = [ KEY_S, KEY_DOWN ], left = [ KEY_A, KEY_LEFT ], right = [ KEY_D, KEY_RIGHT ], sprint = [ KEY_SHIFT ], jump = [ KEY_SPACE ], roll = [ KEY_ALT, KEY_X ], crouch = [ KEY_C, KEY_CTRL ], reload = [ KEY_R ], use = [ KEY_E ], throw = [ KEY_G ], next = [ KEY_Q ], side = [ KEY_V ], helm = [ KEY_H ], call = [ KEY_T ], menu = [ KEY_ESCAPE, KEY_TAB ], w1 = [ KEY_1 ], w2 = [ KEY_2 ], w3 = [ KEY_3 ], w4 = [ KEY_4 ], w5 = [ KEY_5 ], attack = [], aim = [] }
	var J := { jump = JOY_BUTTON_A, roll = JOY_BUTTON_B, reload = JOY_BUTTON_X, next = JOY_BUTTON_Y, crouch = JOY_BUTTON_RIGHT_STICK, sprint = JOY_BUTTON_LEFT_STICK, throw = JOY_BUTTON_LEFT_SHOULDER, use = JOY_BUTTON_RIGHT_SHOULDER, menu = JOY_BUTTON_START, call = JOY_BUTTON_DPAD_UP, helm = JOY_BUTTON_DPAD_DOWN, side = JOY_BUTTON_DPAD_LEFT }
	for a: String in K:
		if not InputMap.has_action( a ): InputMap.add_action( a, .35 )
		for c: int in K[ a ]: var e := InputEventKey.new(); e.physical_keycode = c as Key; InputMap.action_add_event( a, e )
		if J.has( a ): var e := InputEventJoypadButton.new(); e.button_index = J[ a ]; InputMap.action_add_event( a, e )
	for q: Array in [ [ "attack", MOUSE_BUTTON_LEFT, JOY_AXIS_TRIGGER_RIGHT ], [ "aim", MOUSE_BUTTON_RIGHT, JOY_AXIS_TRIGGER_LEFT ] ]: var e := InputEventMouseButton.new(); e.button_index = q[ 1 ]; InputMap.action_add_event( q[ 0 ], e ); var j := InputEventJoypadMotion.new(); j.axis = q[ 2 ]; j.axis_value = 1.; InputMap.action_add_event( q[ 0 ], j )
func _ready() -> void:
	k = Knight.new(); add_child( k ); cam.near = .07; cam.far = 70000.; add_child( cam ); k.stepped.connect( func( p: Vector3, h: float ) -> void: n.footstep( k, p, h ) ); k.event.connect( _event ); flame = Fx.Flame.new( .20, false ); flame.on = 0.; flame.want = 0.; add_child( flame ); place( spawn, spawn_yaw )
func place( p: Vector3, yaw: float ) -> void: p.y = floor_at( p ) + .05; k.position = p; k.yaw = yaw; k.rotation.y = yaw; cy = yaw; cam_at = p + Vector3( 0, 1.5, 0 ); hv = Vector3.ZERO; vy = 0.; top_y = p.y; safe = p
func floor_at( p: Vector3 ) -> float: return Land.height( p.x, p.z )
func pressed( a: String ) -> bool: return not frozen and ( ( Input.is_action_pressed( a ) and not hud.touch ) or held.get( a, false ) )
func _unhandled_input( e: InputEvent ) -> void:
	if frozen or e.device == InputEvent.DEVICE_ID_EMULATION: return
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: look += e.relative * .0022
	elif e is InputEventMouseButton and e.pressed:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED and not hud.touch: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED; return
		if e.button_index in [ MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN ]: cycle( 1 if e.button_index == MOUSE_BUTTON_WHEEL_DOWN else -1 )
	for a: String in [ "attack", "jump", "roll", "crouch", "reload", "use", "throw", "next", "side", "helm", "call", "w1", "w2", "w3", "w4", "w5" ]: if e.is_action_pressed( a ) and not e.is_echo(): tap( a )
func tap( a: String ) -> void:
	if car and car.on: if a == "reload" and not frozen: car.honk(); return
	if frozen or k.dead or ( boat and boat.here( k ) or car and car.here( k ) ) and not a in [ "use", "side" ]: return
	match a:
		"attack": fire_want = .25; attack()
		"jump": if not swim: jump()
		"roll": dodge()
		"crouch":
			if swim:
				under = not under; k.sunk = under; if under: vy = -1.; did.emit( "under" )
			else: crouch_on = not crouch_on
		"reload": reload()
		"use": use()
		"throw": throw()
		"next": cycle( 1 )
		"side": side = -side; Settings.opt.side = side
		"helm": helmet()
		"call": wife.call_()
		_: if a.begins_with( "w" ): pick( Knight.MODES[ a.substr( 1 ).to_int() - 1 ] )
func helmet() -> void:
	if roll >= 0. or swinging or k.dead or not k.move_helm( not k.helm ): return
	if not k.hat_to: did.emit( "helm" ); show_t = 3.6 if hv.length() < .3 and not pressed( "aim" ) else 0.; wife.sees_face()
var show_t := 0.; var show_w := 0.; var moved := false  # the camera comes round to his face when he takes it off standing still
var wish := ""  # a weapon asked for while the hands were still busy with the last one
func cycle( d: int ) -> void: var m := wish if wish else k.next_mode if k.draw_t >= 0. else k.mode; pick( Knight.MODES[ posmod( Knight.MODES.find( m ) + d, 5 ) ] )
func pick( m: String ) -> void:
	wish = m if k.hands_full() and not swim else ""
	if swim or k.hands_full() or m == k.mode: return
	k.want( m ); swinging = false; k.two = 0.
	if m == "torch" and n.rain < .3: torch_lit = true; torch_wet = 0.
func head() -> Vector3: return k.global_position + Vector3( 0, 1.7, 0 )
func fwd() -> Vector3: return Vector3( sin( cy ), 0, cos( cy ) )
func aim_dir() -> Vector3: return Vector3( sin( cy ) * cos( cp ), sin( cp ), cos( cy ) * cos( cp ) )
# ---------------------------------------------------------------- one frame
func step( dt: float ) -> void:
	since_hurt += dt
	if hitstop > 0.: hitstop -= dt; dt *= .12
	dt = minf( dt, .05 ); hurt = move_toward( hurt, 0., dt * .7 ); var S: Dictionary = Settings.opt
	var js := Vector2( Input.get_joy_axis( 0, JOY_AXIS_RIGHT_X ), Input.get_joy_axis( 0, JOY_AXIS_RIGHT_Y ) ); if js.length() > .15 and not frozen: look += js * js.length() * dt * 2.6
	moved = look.length() > .004; var z := cam.fov / 62.; cy = wrapf( cy - look.x * S.sens * z, -PI, PI ); cp = clampf( cp - look.y * S.sens * z * ( -1. if S.invert else 1. ), -1.25, 1.2 ); k.sway = k.sway.lerp( Vector2( clampf( look.x * 1.6, -.10, .10 ), clampf( look.y * 1.6, -.08, .08 ) ), 1. - exp( -10. * dt ) ); look = Vector2.ZERO
	kick_p *= exp( -7. * dt ); kick_y *= exp( -7. * dt ); var mv := stick
	if not frozen:
		mv += Input.get_vector( "left", "right", "back", "fwd" )
		var jl := Vector2( Input.get_joy_axis( 0, JOY_AXIS_LEFT_X ), -Input.get_joy_axis( 0, JOY_AXIS_LEFT_Y ) )
		if jl.length() > .15: mv += jl
	else: mv = Vector2.ZERO
	mv = mv.limit_length( 1. ); if k.dead: mv = Vector2.ZERO; _dead( dt )
	if boat and ( boat.here( k ) or boat.hop.has( k ) ): _aboard( dt, mv ); return
	if car and ( car.here( k ) or car.hop.has( k ) ): _driving( dt, mv ); return
	k.tumble = roll >= 0.; var gun: bool = k.mode in [ "shotgun", "revolver" ]; var aimk := pressed( "aim" ) and not k.dead and not swim and roll < 0.; aim_hold = maxf( 0., aim_hold - dt ); k.aiming = gun and ( aimk or aim_hold > 0. ) and k.load_t < 0. and k.hat_t < 0.; k.blocking = k.mode in [ "sword", "torch" ] and aimk and not swinging and k.hat_t < 0.; var strafe := k.aiming or k.blocking or ( aimk and k.mode == "axe" )
	k.two = move_toward( k.two, 1. if k.mode == "axe" and k.draw_t < 0. and ( aimk or swinging or combo_until > k.now ) else 0., dt * 5. ); var sprint := pressed( "sprint" ) and mv.y > .3 and not strafe and stamina > .02 and not crouch_on and not swinging
	# ---- where to and how fast
	var p := k.global_position; var wl := Land.calm( p.x, p.z ); var gy := Land.height( p.x, p.z ); var dep := maxf( wl - p.y, 0. ); var f := fwd(); var r := Vector3( -f.z, 0, f.x ); var dir := f * mv.y + r * mv.x; var top := lerpf( 1.6, 4.1, smoothstep( .45, .95, mv.length() ) )
	if sprint: top = 6.4
	if crouch_on: top = 1.35
	if strafe: top = minf( top, 1.9 )
	if swinging: top = minf( top, 1.2 )
	if mv.y < -.2 and strafe: top *= .8
	top *= 1. - .62 * smoothstep( .15, 1.3, dep ); var nn := k.get_floor_normal() if ground else Vector3.UP; if dir.length() > .05: top *= clampf( 1. + nn.dot( dir.normalized() ) * .85, .35, 1.12 )
	if gy > .3 and Land.surface( p.x, p.z ) == "sand": top *= .9
	top *= 1. - clampf( Land.wind_v.length() - 9., 0., 12. ) * .012 * maxf( 0., -Land.wind_v.normalized().dot( Vector2( dir.x, dir.z ).normalized() ) )
	var want := dir.normalized() * top * minf( 1., mv.length() * 1.6 ) if mv.length() > .06 else Vector3.ZERO; stamina = clampf( stamina + dt * ( -.085 if sprint and hv.length() > 4. else .17 if hv.length() < 1. else .09 ), 0., 1. )
	# ---- swimming
	var deep := wl - gy; if not swim and wl - p.y > 1.36 and deep > 1.4: _into_water( true )
	elif swim and deep < 1.18: _into_water( false )
	if swim:
		var sp := 1.55 if not pressed( "sprint" ) else 2.35; var up_ := pressed( "jump" ); var fl := Nature.flow( p.x, p.z ); if under: _dive( dt, mv, r, sp, wl, gy, up_ )
		else:
			want = dir.normalized() * sp * minf( 1., mv.length() * 1.5 ) if mv.length() > .06 else Vector3.ZERO; hv = hv.lerp( want + Vector3( fl.x, 0, fl.y ) * .8, 1. - exp( -2.6 * dt ) ); var ty := wl - 1.40 - ( .06 if want.length() > .3 else 0. ); vy = lerpf( vy, clampf( ( ty - p.y ) * 6., -3., 3. ), 1. - exp( -7. * dt ) ); breath = minf( 1., breath + dt * .4 ); k.nose_to = 0.; k.sunk = false
		ground = false; air = 0.; top_y = p.y; stamina = clampf( stamina - dt * ( .10 if pressed( "sprint" ) else -.03 ), 0., 1. ); wake -= dt * ( .4 + hv.length() ); if wake < 0.: wake = randf_range( .7, 1.1 ); Sound.play( "step_water", head(), -13. if not under else -22., .75 if not under else .5 )
	elif roll >= 0.:
		roll += dt / 1.02; hv = roll_v * ( smoothstep( 0., .12, roll ) * ( 1. - smoothstep( .62, 1., roll ) ) ); vy -= 13. * dt; if roll >= 1.: roll = -1.
	else:
		var grip := 1. if ground else .10; if n.wet > .5 and Land.surface( p.x, p.z ) == "stone": grip *= .7
		if bump > 0.: bump -= dt; want = want.rotated( Vector3.UP, bump_s * .95 )
		hv = hv.move_toward( want, ( 13. if want.length() > hv.length() else 17. ) * grip * dt ) if ground else hv.move_toward( want, 2.6 * dt ); vy = maxf( vy - 13. * dt, -40. ) if not ground or vy > 0. else -1.
	if jump_t >= 0.: jump_t -= dt; if jump_t < 0.: vy = 4.7; ground = false; air = .2
	# ---- move the body, up small steps too
	if ground and roll < 0. and hv.length() > .3: k.step_up( dt, hv )
	k.climb -= dt; if k.climb > 0. and ground: vy = 0.
	k.floor_snap_length = .45 if ground and vy <= 0. and k.climb <= 0. else 0.; k.velocity = hv + Vector3( 0, vy, 0 ); var was := ground; var v0 := vy; k.move_and_slide(); ground = ( k.is_on_floor() or k.climb > 0. ) and vy <= .1; p = k.global_position; var rv := k.get_real_velocity(); if k.is_on_wall(): var wn2 := k.get_wall_normal(); wn2.y = 0.; if wn2.length() > .1: hv = hv.slide( wn2.normalized() ) if hv.dot( wn2 ) < 0. else hv
	if p.y < gy - ( .5 if not under else .95 ) and p.y < Land.height( p.x, p.z ) - ( .5 if not under else .95 ): k.global_position.y = Land.height( p.x, p.z ) + .02; vy = 0.
	for i in k.get_slide_collision_count():
		var c := k.get_slide_collision( i ); var o := c.get_collider(); if o is RigidBody3D: var rb: RigidBody3D = o; rb.sleeping = false; var push := -c.get_normal(); push.y = 0.; rb.apply_impulse( push * minf( 80. * dt * 2.4, rb.mass * .6 ), c.get_position() - rb.global_position )
	if not swim:
		if ground:
			if not was and air > .12: _landed( v0, dep )
			air = 0.; top_y = p.y; if k.is_on_floor() and dep < .4: safe = p
		else: air += dt; top_y = maxf( top_y, p.y ); if wl > p.y and was == false and v0 < -3. and not k.get_meta( "splash", false ): k.set_meta( "splash", true ); n.splash( Vector3( p.x, wl, p.z ), 90., -v0 ); did.emit( "dive" )
		if ground: k.set_meta( "splash", false )
	if ground and not swim and roll < 0. and want.length() > .6 and k.is_on_wall() and hv.length() < want.length() * .45: var wn := k.get_wall_normal(); wn.y = 0.; bump = .22; bump_s = 1. if wn.cross( want ).y < 0. else -1.  # round a trunk instead of stopping dead
	n.kick( p, hv )
	# ---- which way he faces
	var fy := k.yaw; if strafe and roll < 0.: fy = cy
	elif roll >= 0.: fy = atan2( roll_v.x, roll_v.z )
	elif swinging and combo_until > k.now: fy = swing_yaw()
	elif want.length() > .15: fy = atan2( want.x, want.z )
	k.yaw = lerp_angle( k.yaw, fy, 1. - exp( -( 16. if strafe or swinging else 9. ) * dt ) ); k.rotation.y = k.yaw; k.vel = hv; k.crouching = crouch_on and not swim; k.swimming = swim
	k.rig.air_to = 1. if not ground and not swim and air > .03 and not k.dead and roll < 0. and k.state != "air" else 0.; k.airborne = k.rig.air_to > 0.; k.rig.rise = vy; k.to_state( "swim" if swim else "air" if not ground and air > 1.25 else "crouch" if k.crouching else "move" ); k.rig.foot_w = lerpf( k.rig.foot_w, 0. if swim or air > .1 or roll >= 0. or k.dead else 1., 1. - exp( -10. * dt ) )
	var dy := wrapf( cy - k.yaw, -PI, PI ); k.rig.pitch = lerpf( k.rig.pitch, cp + kick_p * .5 if gun or k.blocking else cp * .3, 1. - exp( -18. * dt ) ); k.rig.aim_yaw = dy; k.rig.aim_w = k.aim if gun else k.block; var tgt := cam.global_position + aim_dir() * 12.; k.rig.look = k.to_local( tgt ) if absf( dy ) < 1.7 else Vector3( 0, 1.7, 8 ); k.rig.look_w = lerpf( k.rig.look_w, 0. if roll >= 0. or k.dead or swim else .85, 1. - exp( -6. * dt ) ); k.rig.effort = lerpf( k.rig.effort, 1. - stamina, 1. - exp( -1.5 * dt ) )
	k.locomotion( dt, hv, k.yaw ); k.handle( dt ); k.tick( dt ); k.weather( dt, n.rain, n.sheltered( p ), wl, maxf( Skies.sun_v.y, 0. ) * ( 1. - n.storm ) )
	k.stir( dt, n, wl ); _weapons( dt ); _flying( dt ); _torch( dt ); _breath( dt ); _hints( dt ); camera( dt )
	k.health = minf( 100., k.health + dt * ( 2.2 if hurt <= 0. else 0. ) ) if not k.dead else 0.
func aboard( b: Boat ) -> void: boat = b; k.boat = b; wife.boat = b
func _aboard( dt: float, mv: Vector2 ) -> void:  # he sits with his back to the way he goes and pulls
	boat.drive( mv, pressed( "sprint" ) ); var up := boat.ride( k, dt ); if boat.on and not up: k.yaw = wrapf( boat.yaw + ( 0. if boat.motor_ else PI ), -PI, PI )
	hv = Vector3.ZERO; vy = 0.; ground = true; air = 0.; top_y = k.global_position.y; swim = false; roll = -1.; aim_hold = 0.; k.vel = hv; k.crouching = false; k.swimming = false; k.aiming = false; k.blocking = false; k.to_state( "sit" if boat.on else "air" ); k.rig.foot_w = 0.; k.rig.aim_w = 0.; k.rig.pitch = 0.
	if boat.motor_ and absf( boat.v ) > 2.:
		if moved: car.free_look = 1.4
		car.free_look -= dt; if car.free_look < 0.: cy = lerp_angle( cy, boat.yaw, 1. - exp( -2. * dt ) ); cp = lerpf( cp, -.13, 1. - exp( -1.4 * dt ) )
	var beat := boat.go_() > .05 and not boat.motor_; var lk := wife.global_position + Vector3( 0, 1.1, 0 ) if boat.mate and fmod( k.now, 9. ) < 5.5 else k.global_position + Vector3( sin( boat.yaw + 1.3 ), .3, cos( boat.yaw + 1.3 ) ) * 6.; k.rig.look = k.rig.look.lerp( k.to_local( lk ), 1. - exp( -3. * dt ) ); k.rig.look_w = lerpf( k.rig.look_w, .7, 1. - exp( -4. * dt ) ); k.rig.effort = lerpf( k.rig.effort, .75 if boat.fast and beat else .25 if beat else 0., 1. - exp( -.4 * dt ) )
	k.locomotion( dt, hv, k.yaw ); k.rig.spine_add.x = lerpf( k.rig.spine_add.x, ( ( boat.ang[ 0 ] + boat.ang[ 1 ] ) * .5 - .16 ) * 1.05, 1. - exp( -14. * dt ) ) if boat.on and not up and not boat.motor_ else 0.; k.handle( dt ); k.tick( dt ); k.weather( dt, n.rain, 0., -999., maxf( Skies.sun_v.y, 0. ) * ( 1. - n.storm ) )
	_weapons( dt ); _flying( dt ); _torch( dt ); _breath( dt ); camera( dt ); hint_t -= dt; if hint_t > 0.: return
	hint_t = .25; hint = {}; if frozen or not boat.on or up: return
	if absf( boat.v ) < 1.6 and boat.shore() != Vector3.INF: hint = { do = "leave", text = "Step ashore" }
	elif boat.v > .5 or boat.shore() == Vector3.INF: hint = { do = "cross", text = ( "Go home" if boat.motor_ else "Row home" ) if boat.far_side() or boat.global_position.z < -560. and boat.yaw < PI * .5 and boat.yaw > -PI * .5 else "Cross to the City" if boat.motor_ else "Row to the City" }
func _driving( dt: float, mv: Vector2 ) -> void:
	car.drive( mv, pressed( "sprint" ) ); var up := car.ride( k, dt ); if car.on and not up: k.yaw = car.yaw
	hv = Vector3.ZERO; vy = 0.; ground = true; air = 0.; top_y = k.global_position.y; swim = false; roll = -1.; aim_hold = 0.; k.vel = hv; k.crouching = false; k.swimming = false; k.aiming = false; k.blocking = false; k.to_state( "sit" if car.on else "move" ); k.rig.foot_w = 0.; k.rig.aim_w = 0.; if car.on: safe = k.global_position
	k.locomotion( dt, hv, k.yaw ); k.handle( dt ); k.tick( dt ); _weapons( dt ); _flying( dt ); _torch( dt )
	if moved: car.free_look = 1.4
	car.free_look -= dt; if car.free_look < 0. and absf( car.v ) > 2.: cy = lerp_angle( cy, car.yaw + ( PI if car.v < -3. else 0. ), 1. - exp( -2.4 * dt ) ); cp = lerpf( cp, -.13, 1. - exp( -1.6 * dt ) )
	camera( dt ); hint_t -= dt; if hint_t > 0.: return
	hint_t = .25; hint = {}; if frozen or not car.on or up: return
	if absf( car.v ) < 2.4 and car.shore() != Vector3.INF: hint = { do = "leave", text = "Get out" }
var under := false; var breath := 1.; var bub := 0.
func _dive( dt: float, mv: Vector2, r: Vector3, sp: float, wl: float, gy: float, up_: bool ) -> void:  # where he looks, he goes; half a minute of air
	var k_ := k.global_position; var d := aim_dir() * mv.y + r * mv.x; d.y += ( 1. if up_ else 0. ) - ( .8 if held.get( "crouch", false ) or Input.is_action_pressed( "crouch" ) else 0. ); var w := d.limit_length( 1. ) * sp * .92; var v := Vector3( hv.x, vy, hv.z ).lerp( w + Vector3( 0, .10, 0 ), 1. - exp( -2.4 * dt ) ); hv = Vector3( v.x, 0, v.z ); vy = v.y
	if k_.y < gy - .72 and vy < 0.: vy = 0.; k.global_position.y = maxf( k_.y, gy - .78 )
	breath -= dt / 32.; k.nose_to = clampf( atan2( v.y, maxf( hv.length(), .35 ) ), -1.2, 1.2 ) if v.length() > .35 else 0.; bub -= dt; if bub < 0.: bub = randf_range( .5, 1.6 ); fx.puff( "bubble", k.sk.global_transform * k.rig.g( "head" ).origin, Vector3.UP, 1. )
	if breath < 0.: k.health -= dt * 14.; hurt = maxf( hurt, .5 ); if k.health <= 0. and not k.dead: harm( 1., Vector3.ZERO )
	if k_.y > wl - 1.5 and vy > -.05: under = false; k.sunk = false; if breath < .5: Sound.play( "breath", head(), -4. )
func _into_water( on: bool ) -> void:
	k.hat_finish(); swim = on; swinging = false; under = false; k.sunk = false; k.nose_to = 0.; k.lie( on ); if not on: k.global_position.y = maxf( k.global_position.y, Land.height( k.global_position.x, k.global_position.z ) + .02 )
	k.swimming = on; crouch_on = false
	if on:
		vy *= .3
		if k.in_hand != "": k.set_meta( "had", k.mode ); k.in_hand = ""; k.shield_on = false; Sound.play( "splash", k.global_position + Vector3.UP, -8. ); did.emit( "swim" )
	else: k.in_hand = k.get_meta( "had", "sword" ); k.mode = k.in_hand; k.shield_on = k.mode in [ "sword", "revolver", "torch" ]; ground = true; fx.puff( "drops", k.global_position + Vector3.UP, Vector3.DOWN )
func jump() -> void:
	if not ground or roll >= 0. or jump_t >= 0. or swinging or stamina < .08: return
	jump_t = .09; stamina -= .07; crouch_on = false; k.rig.dip_v += 1.5; k.rig.lead = "l" if fposmod( k.phase, 1. ) < .5 else "r"; n.footstep( k, k.global_position, .55 ); Sound.play( "leap", k.global_position + Vector3.UP, -9. ); if stamina < .35: Sound.play( "effort", head(), -16. )
func dodge() -> void:
	if not ground or roll >= 0. or stamina < .15 or swim: return
	var d := hv if hv.length() > .4 else Vector3( sin( k.yaw ), 0, cos( k.yaw ) ); roll_v = d.normalized() * 5.6; roll = 0.; k.hat_finish(); stamina -= .16; swinging = false; k.load_t = -1.; crouch_on = false; k.act( "roll", 1.44, false, .16, .22 ); Sound.play( "armour", head(), -3. ); Sound.play( "thump", k.global_position, -10. ); did.emit( "roll" )
	get_tree().create_timer( .42 ).timeout.connect( func() -> void: if roll >= 0.: n.footstep( k, k.global_position, .9 ); n.core.ground_stamp( k.global_position.x, k.global_position.z, .45, .30, k.yaw, .3, 1., 0. ) )
func _landed( v: float, dep: float ) -> void:
	var h := top_y - k.global_position.y; var hard := clampf( -v / 9., .15, 1. ); n.footstep( k, k.global_position + k.global_basis.x * .14, hard ); n.footstep( k, k.global_position - k.global_basis.x * .14, hard ); n.shake = maxf( n.shake, hard * .25 ); Sound.play( "touchdown", k.global_position + Vector3.UP * .5, lerpf( -20., -5., hard ) ); k.rig.dip_v += clampf( -v * .42, .5, 4.6 ); if h > 2.6: k.act( "land", 1.7, false, .06, .35 );
	if dep > .3: n.splash( k.global_position, 60., -v )
	if h > 4.2 and dep < .8: harm( ( h - 4.2 ) * 17., Vector3.UP )
var since_hurt := 9.; var film := false
func harm( a: float, from: Vector3 ) -> void:
	if k.dead or film or roll > .05 and roll < .7: return
	if k.blocking and from.length() > .1 and from.normalized().dot( fwd() ) > .3 and k.shield_on: Sound.play( "clang", head(), 0. ); k.push_l = -1.; k.kick.v += Vector3( 0, 0, -2.6 ); fx.puff( "spark", k.global_position + Vector3( 0, 1.2, 0 ) + fwd() * .5, -fwd() ); stamina -= .12; did.emit( "block" ); return
	if since_hurt < .30: return  # ten of them at once do not land ten blows in one moment
	k.health -= a; hurt = 1.; if since_hurt > 1.3 or a > 20.: k.act( "hit" if randf() < .6 else "hithead", 1., true )  # nor hold him helpless
	since_hurt = 0.; Sound.play( "pain", head(), -5. ); n.shake = maxf( n.shake, .3 ); k.body_kick.v += Vector3( -1., randf_range( -1, 1 ), 0 ); hud.buzz( 60 )
	if k.health <= 0.: k.health = 0.; k.dead = true; dead_t = 0.; k.act( "death", 1., false, .1, 0. ); k.act_until = INF; swinging = false; k.aiming = false; k.blocking = false
func _dead( dt: float ) -> void:
	dead_t += dt; hud.fade = smoothstep( 3., 4.6, dead_t )
	if dead_t > 5.2: k.dead = false; k.health = 100.; k.act_until = 0.; k.stop_act(); place( spawn, spawn_yaw ); wife.warp( k.global_position ); hud.fade = 0.; hud.say( "Easy. I pulled you out of there. Rest a little." )
# ---------------------------------------------------------------- weapons
func attack() -> void:
	if swim or k.dead or roll >= 0. or k.hands_full(): return
	match k.mode:
		"sword", "axe", "torch":
			if k.blocking and k.mode == "sword": bash(); return
			if swinging: queued = true; return
			_swing()
		_: k.load_t = -1. if k.mode == "shotgun" and k.shells > 0 else k.load_t; aim_hold = maxf( aim_hold, 1.1 ); fire_want = .8
func _swing() -> void:
	if stamina < .06: return
	if k.now > combo_until + .35: combo = 0
	var L: Array = [ [ "slash_a", .92, .5 ], [ "slash_b", .95, .5 ], [ "slash_c", 1.12, 1.15 ], [ "attack", 1.0, 1.15 ] ] if k.mode == "sword" else [ [ "chop", 1.05, .95 ] ] if k.mode == "axe" else [ [ "slash_a", .8, .55 ], [ "slash_b", .8, .55 ] ]; var c: Array = L[ combo % L.size() ]; combo += 1; queued = false; swinging = true; struck.clear(); tip = []; peak = 0.; swooshed = false; combo_until = k.now + c[ 2 ]; stamina -= .05 if k.mode != "axe" else .035; var far := k.mode == "sword" and combo % 4 in [ 1, 2 ]; k.act( c[ 0 ], c[ 1 ], hv.length() > 1.6, .12, .05 if far else .30 ); if far: combo_until = k.act_end - .03  # the recovery takes over before he straightens up
	if randf() < .4: Sound.play( "effort", head(), -13. )
	mark_ = target( 2.7 ); if mark_ != Vector3.INF: var d := mark_ - k.global_position; d.y = 0.; var L_ := d.length(); if L_ > 1.35: hv += d.normalized() * minf( ( L_ - 1.2 ) * 3.2, 3.4 )
	k.yaw = lerp_angle( k.yaw, swing_yaw(), .5 )
func swing_yaw() -> float: return cy if mark_ == Vector3.INF else atan2( mark_.x - k.global_position.x, mark_.z - k.global_position.z )
func target( far: float ) -> Vector3:  # what a blow would be meant for: near, and near the middle of the view
	var p := k.global_position; var best := Vector3.INF; var bs := 1.; var f := fwd(); var c := []
	for b in n.animals: if not b.dead and b.visible and b.global_position.distance_to( p ) < far: c.append( [ b.global_position, 1.1 ] )
	for b in n.bodies: if is_instance_valid( b ) and b.mass > 1. and b.global_position.distance_to( p ) < far - .5: c.append( [ b.global_position, .7 ] )
	for s: String in [ "fir", "broad", "small", "sap" ]: for i: int in n.scatter.around( s, p, far - .5 ): c.append( [ n.scatter.xform( s, i ).origin, .8 ] )
	for q: Array in c: var d: Vector3 = q[ 0 ] - p; d.y = 0.; var L_ := d.length(); var a := absf( f.signed_angle_to( d, Vector3.UP ) ) if L_ > .3 else 0.; var s: float = L_ / far * .5 + a / float( q[ 1 ] ); if s < bs: bs = s; best = q[ 0 ]
	return best
func bash() -> void:
	if stamina < .1 or cool > 0.: return
	cool = .8; stamina -= .1; k.push_l = 1.6; Sound.play( "swing", head(), -8. ); get_tree().create_timer( .12 ).timeout.connect( func() -> void: var a := k.global_position + Vector3( 0, 1.1, 0 ); var h := n.ray( a, a + fwd() * 1.35, 1 | 8 | 16 | 32 ); if h: n.hit( h, ( fwd() + Vector3( 0, .15, 0 ) ).normalized(), { mat = "Wood", mass = 7., speed = 5., edge = .3, sharp = 0. } ); hitstop = .05; n.shake = maxf( n.shake, .15 ) )
	did.emit( "bash" )
func blade() -> Array:  # points along the edge, in the world
	var X := k.sk.global_transform; match k.in_hand:
		"sword": var t: Transform3D = X * k.arms.sword.transform; return [ t * Vector3( 0, 0, .18 ), t * Vector3( 0, 0, .45 ), t * Vector3( 0, 0, .68 ), t * Vector3( 0, 0, .88 ) ]
		"axe": var t: Transform3D = X * k.arms.axe.transform; return [ t * Vector3( 0, .1, 0 ), t * Vector3( 0, .30, .06 ), t * Vector3( 0, .345, .15 ) ]
		"torch": var t: Transform3D = X * k.arms.torch.transform; return [ t * Vector3( 0, 0, 0 ), t * Vector3( 0, .24, 0 ) ]
	return []
func _weapons( dt: float ) -> void:
	if wish and not k.hands_full(): pick( wish )
	cool = maxf( 0., cool - dt ); k.push_l = move_toward( k.push_l, 0., dt * 9. ); fire_want -= dt; if pump_in >= 0.: pump_in -= dt; if pump_in < 0.: k.pump = 0.; k.pumped = false; Sound.play( "pump", k.sk.global_transform * k.gun_x.origin, -4. )
	if k.mode in [ "sword", "axe", "torch" ]:
		if not swinging: return
		var B := blade(); if B.is_empty(): swinging = false; return
		if tip.size() == B.size():
			var v: float = ( B[ -1 ] - tip[ -1 ] ).length() / maxf( dt, .001 ) - hv.length(); peak = maxf( peak, v ); if v > 6.5 and not swooshed: swooshed = true; Sound.play( "swing", B[ -1 ], -7. if k.mode != "axe" else -4., 1. if k.mode == "sword" else .8 )
			if v > 3.6:
				for i in B.size(): if ( B[ i ] - tip[ i ] ).length() > .004: _cut( tip[ i ], B[ i ], v )
				_cut( B[ 0 ], B[ -1 ], v, B[ -1 ] - tip[ -1 ] )
			elif peak > 6. and v < peak * .5 and struck.is_empty() and not k.has_meta( "reach" ): k.set_meta( "reach", 1 ); var a := k.global_position + Vector3( 0, 1.05, 0 ); var d := ( Vector3( sin( k.yaw ), clampf( cp, -.7, .4 ), cos( k.yaw ) ) ).normalized(); _cut( a, a + d * 1.7, 9., d )
		tip = B
		if k.now >= combo_until:
			swinging = false; tip.clear(); if k.has_meta( "reach" ): k.remove_meta( "reach" )
			if queued or pressed( "attack" ): _swing()
			elif k.mode == "sword" and combo % 4 in [ 1, 2 ]: k.act( "slash_ar" if combo % 4 == 1 else "slash_br", 1.5, hv.length() > 1., .1, .35 )
		return
	if fire_want > 0. and cool <= 0. and k.aim > .86: shoot()
	elif pressed( "attack" ) and k.mode == "revolver" and cool <= 0. and k.aim > .9 and false: shoot()
func _cut( a: Vector3, b: Vector3, v: float, d := Vector3.ZERO ) -> void:
	var h := n.ray( a, b, 1 | 8 | 16 | 32 ); if h.is_empty(): return
	var key: String = str( h.node.get_instance_id() if h.has( "node" ) and h.node else 0 ) + str( h.get( "idx", -1 ) ) + h.mat; if struck.has( key ): return
	struck[ key ] = true; if d == Vector3.ZERO: d = b - a
	d = d.normalized(); var axe := k.mode == "axe"; if k.mode == "torch": n.ignite( h.pos, .6, 9e4 ); if h.has( "beast" ): h.beast.hurt( 12., h.pos, d )
	n.hit( h, d, { mat = "Steel" if k.mode != "torch" else "Wood", mass = 1.9 if axe else 1.05, speed = 16. if axe else 7. if k.mode == "torch" else 14., edge = .10 if axe else .16, sharp = .95 if axe else .8 } )
	if h.mat != "Water" and not h.mat in [ "Grass", "Soil", "Sand" ]: hitstop = .07 if axe else .05; n.shake = maxf( n.shake, .16 ); k.kick.v += Vector3( 0, .3, -1.2 ); hud.buzz( 28 )
	did.emit( "cut_" + h.mat ); if h.has( "set" ) and Scatter.TREE.has( h.set ): did.emit( "chop" )
func shoot() -> void:
	fire_want = -1.; var gun := k.mode == "shotgun"
	if gun and k.shells <= 0 or not gun and k.rounds <= 0: Sound.play( "dry", head(), -8. ); k.trig = 1.; cool = .35; reload(); return
	k.trig = 1.; k.ham = 1.; var X := k.sk.global_transform * k.muzzle; var o := cam.global_position; var d := cam_dir(); var skip := [ k.get_rid() ]; var far := n.ray( o + d * maxf( dist_now - .2, .1 ), o + d * 400., 1 | 2 | 8 | 16 | 32, skip ); var aim_p: Vector3 = far.pos if far else o + d * 220.; if ( aim_p - X.origin ).dot( d ) < .4: aim_p = X.origin + d * 6.
	var dir := ( aim_p - X.origin ).normalized(); var hits := {}; var spread := ( .020 if gun else .0035 ) * ( 1. + hv.length() * .35 + ( 0. if k.aim > .97 else .8 ) )
	for i in ( 9 if gun else 1 ):
		var q := ( dir + k.cam_rand( spread ) ).normalized(); var h := n.ray( X.origin - q * .1, X.origin + q * ( 90. if gun else 260. ), 1 | 2 | 8 | 16 | 32, skip ); if i % 4 == 0: fx.tracer( X.origin, h.pos if h else X.origin + q * 90. )
		if h.is_empty(): continue
		var key: String = str( h.mat ) + str( h.node.get_instance_id() if h.has( "node" ) and h.node else 0 ); hits[ key ] = hits.get( key, 0 ) + 1; if hits[ key ] > 5 and h.mat != "Water": continue
		n.hit( h, q, { mat = "Brass", mass = .0036 if gun else .0095, speed = ( 390. if gun else 280. ) * exp( -h.dist * ( .012 if gun else .004 ) ), edge = .009, sharp = .25 } ); did.emit( "shot_" + h.mat )
	var W := Transform3D( Basis( dir.cross( Vector3.UP ).normalized() * -1., dir.cross( dir.cross( Vector3.UP ) ).normalized() * -1., dir ), X.origin ); fx.muzzle( W, 1. if gun else .7 ); Sound.play( "shotgun" if gun else "revolver", X.origin, 5., 1., 30. ); k.fire_kick( 1. if gun else .72 ); kick_p += ( .085 if gun else .05 ) * randf_range( .85, 1.15 ); kick_y += randf_range( -.018, .018 ); cp = clampf( cp + ( .012 if gun else .008 ), -1.25, 1.2 ); n.shake = maxf( n.shake, .42 if gun else .22 ); hud.buzz( 70 if gun else 40 ); n.core.noise( X.origin.x, X.origin.z, 138. ); wife.startle( X.origin )
	if gun: k.shells -= 1; cool = .95; pump_in = .24
	else: k.rounds -= 1; k.cyl_to += TAU / 6.; cool = .38
	aim_hold = maxf( aim_hold, .9 ); var ml := Land.water_level( X.origin.x, X.origin.z ); if ml > -50. and X.origin.y - ml < 1.6 and X.origin.y > ml: n.core.water_hit( X.origin.x + dir.x * .5, X.origin.z + dir.z * .5, .4, 3., 1. )
	did.emit( "shoot" )
func cam_dir() -> Vector3: return -cam.global_basis.z
func reload() -> void:
	if k.mode == "torch": if not torch_lit: if n.rain < .5 and not swim: torch_lit = true; torch_wet = 0.; Sound.play( "ignite", head(), -4. ); k.act( "interact", 2., true ); return
	if k.load_t >= 0. or k.hands_full() or k.pump >= 0. or swim: return
	if k.mode == "shotgun" and k.shells < 6: k.loads = 6 - k.shells; k.load_t = 0.; aim_hold = 0.
	elif k.mode == "revolver" and k.rounds < 6: Sound.play( "break", head(), -6. ); k.loads = 1; k.load_t = 0.; aim_hold = 0.
	did.emit( "reload" )
func _event( w: String, x: Transform3D ) -> void:
	var X := k.sk.global_transform * x
	match w:
		"eject": _brass( SHELL, X.origin, X.basis * Vector3( -2.6, 1.9, -.3 ), .010, .062 )
		"dump": for i in 6: _brass( CASE, X.origin + X.basis * Vector3( randf_range( -.02, .02 ), .03, 0 ), X.basis * Vector3( randf_range( -.8, .4 ), 1.1, -1.2 ) + Vector3( randf_range( -.3, .3 ), 0, randf_range( -.3, .3 ) ), .006, .032 ); 
		"load": Sound.play( "shell_in", X.origin, -7. ); if k.mode == "revolver": Sound.play( "break", X.origin, -8., 1.2 )
		"stow": Sound.play( "cloth", head(), -8. )
		"grip": Sound.play( "armour", head(), -8., 1.25 )
		"hang": Sound.play( "clang", head(), -20., .8 ); Sound.play( "armour", head(), -12. )
		"draw": Sound.play( { sword = "clang", axe = "armour", torch = "cloth" }.get( k.mode, "draw_gun" ), head(), -13. if k.mode == "sword" else -7., 1.35 if k.mode == "sword" else 1. ); if k.mode == "torch" and torch_lit: Sound.play( "ignite", head(), -8. )
func _brass( s: PackedScene, p: Vector3, v: Vector3, mass: float, long: float ) -> void:
	var b := RigidBody3D.new(); b.collision_layer = 8; b.collision_mask = 1; b.mass = mass; b.continuous_cd = true; b.set_meta( "mat", "Brass" ); b.set_meta( "vol", mass / 3000. ); b.set_meta( "h", .02 ); b.set_meta( "die", n.time + 30. ); var m: Node3D = s.instantiate(); Wardrobe.dress( m, "knight" ); b.add_child( m ); var c := CollisionShape3D.new(); var y := CylinderShape3D.new(); y.radius = .0095 if long > .05 else .006; y.height = long; c.shape = y; c.rotation.x = PI * .5; b.add_child( c ); var pm := PhysicsMaterial.new(); pm.bounce = .45; pm.friction = .4; b.physics_material_override = pm
	b.contact_monitor = true; b.max_contacts_reported = 1; b.body_entered.connect( func( _o: Node ) -> void: if b.linear_velocity.length() > .5 and n.time - float( b.get_meta( "kt", -1. ) ) > .1: b.set_meta( "kt", n.time ); Sound.play( "case", b.global_position, -16., .8 if long > .05 else 1.2, 4. ) )
	n.add_child( b ); b.global_position = p; b.linear_velocity = v + hv; b.angular_velocity = Vector3( randf_range( -20, 20 ), randf_range( -20, 20 ), randf_range( -20, 20 ) ); n.bodies.append( b )
# ---------------------------------------------------------------- thrown dagger
func throw() -> void:
	if daggers <= 0 or throw_t >= 0. or swim or roll >= 0. or k.hands_full(): return
	k.act( "throw", 1.7, true, .08, .25 ); throw_t = .34; daggers -= 1; k.yaw = lerp_angle( k.yaw, cy, .7 )
func _flying( dt: float ) -> void:
	if throw_t >= 0.:
		throw_t -= dt
		if throw_t < 0.: var a := k.global_position + Vector3( 0, 1.55, 0 ) + fwd() * .45 - k.global_basis.x * .2; var d := cam_dir(); var h := n.ray( cam.global_position + d * dist_now, cam.global_position + d * 60., 1 | 8 | 16 | 32 ); var to: Vector3 = h.pos if h else cam.global_position + d * 40.; var v := ( to - a ).normalized() * 19. + Vector3( 0, .13 * a.distance_to( to ) * 9.8 / 19. * .5 * 3.8, 0 ); var m: Node3D = DAGGER.instantiate(); Wardrobe.dress( m, "knight" ); add_child( m ); m.top_level = true; flying.append( { m = m, p = a, v = v, r = 0. } ); Sound.play( "swing", a, -10., 1.4 ); did.emit( "throw" )
	for i in range( flying.size() - 1, -1, -1 ):
		var f: Dictionary = flying[ i ]; f.v.y -= 9.8 * dt; var b: Vector3 = f.p + f.v * dt; f.r += dt * 15.; var h := n.ray( f.p, b, 1 | 8 | 16, [ k.get_rid() ] ); var d: Vector3 = f.v.normalized(); var m: Node3D = f.m
		if h.is_empty():
			f.p = b
			m.global_transform = Transform3D( Knight.T( Vector3.ZERO, d, Vector3.UP if absf( d.y ) < .9 else Vector3.RIGHT ).basis * Basis( Vector3.RIGHT, f.r ), b )
			if b.y < -30.: m.queue_free(); flying.remove_at( i ); daggers += 1
			
		else:
			flying.remove_at( i ); n.hit( h, d, { mat = "Steel", mass = .34, speed = f.v.length(), edge = .03, sharp = 1. } )
			if h.mat in [ "Wood", "Bark", "Soil", "Grass", "Sand", "Cloth", "Fur" ]:
				var X := Transform3D( Knight.T( Vector3.ZERO, d, Vector3.UP if absf( d.y ) < .9 else Vector3.RIGHT ).basis, h.pos - d * .13 ); m.global_transform = X; stuck.append( m ); Sound.play( "chop", h.pos, -6., 1.5 ); if h.has( "node" ) and h.node is RigidBody3D: m.top_level = false; m.reparent( h.node )
			else:
				var rb := RigidBody3D.new(); rb.collision_layer = 8; rb.collision_mask = 1; rb.mass = .34; rb.set_meta( "mat", "Steel" ); rb.set_meta( "vol", .34 / 7000. ); rb.set_meta( "h", .02 ); rb.set_meta( "dagger", true ); var c := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3( .07, .02, .30 ); c.shape = bx; rb.add_child( c ); n.add_child( rb ); rb.global_transform = m.global_transform.orthonormalized(); rb.global_position = h.pos - d * .16 if h.mat != "Water" else h.pos; m.top_level = false; m.reparent( rb ); m.transform = Transform3D(); rb.linear_velocity = d.bounce( h.normal ) * 4. if h.mat != "Water" else d * 3.; rb.angular_velocity = Vector3( randf_range( -9, 9 ), randf_range( -9, 9 ), 0 ); n.bodies.append( rb ); stuck.append( rb )
	for i in range( stuck.size() - 1, -1, -1 ):
		if not is_instance_valid( stuck[ i ] ): stuck.remove_at( i ); daggers += 1; continue
		if ( stuck[ i ] as Node3D ).global_position.distance_to( k.global_position + Vector3( 0, .8, 0 ) ) < 1.35 and k.now > 1.: var s: Node3D = stuck[ i ]; stuck.remove_at( i ); daggers += 1; ( n.bodies.erase( s ) if s is RigidBody3D else null ); s.queue_free(); Sound.play( "draw_gun", head(), -12., 1.4 )
# ---------------------------------------------------------------- torch, breath, hands
func _torch( dt: float ) -> void:
	var on := k.in_hand == "torch" and torch_lit; flame.want = 1. if on else 0.; if k.in_hand != "torch": flame.on = 0.
	flame.global_transform = Transform3D( Basis(), ( k.sk.global_transform * k.arms.torch.transform ) * Vector3( 0, .235, 0 ) ); flame.step( dt ); if not on: return
	var p := flame.global_position; if n.rain > .3 and n.sheltered( p ) < .5: torch_wet += dt * n.rain / 14.
	if torch_wet > 1. or n.in_water( p ) > 0.: torch_lit = false; Sound.play( "sizzle", p ); fx.puff( "mist", p, Vector3.UP, .8 )
	if k.blocking: n.ignite( p + fwd() * .15, .55, 5.2e4 * dt )
func _breath( dt: float ) -> void:
	breath_t -= dt * ( 1. + 2.6 * k.rig.effort ); if breath_t > 0. or swim: return
	breath_t = 3.4; var cold := n.skies.hour < 8. or n.skies.hour > 19. or n.storm > .5; if cold: fx.puff( "breath", head() + Vector3( sin( k.yaw ), 0, cos( k.yaw ) ) * .22, Vector3( sin( k.yaw ), .1, cos( k.yaw ) ), .8 )
	if k.rig.effort > .45: Sound.play( "breath", head(), -20. + 10. * k.rig.effort )
func _hints( dt: float ) -> void:
	hint_t -= dt; if hint_t > 0.: return
	hint_t = .2; hint = {}; var p := k.global_position; if frozen or k.dead or swim: return
	if Story.me: hint = Story.me.hint(); if hint: return
	for f: Dictionary in n.fires: if f.at.distance_to( p ) < 2. and f.tended: hint = { do = "douse", text = "Put the fire out", f = f } if f.node.want > 0. and k.in_hand != "torch" else { do = "torch", text = "Light the torch" } if f.node.want > 0. and not torch_lit else { do = "light", text = "Light the fire", f = f } if f.node.want <= 0. else {}; if hint: return
	if wife.global_position.distance_to( p ) < 2.4 and not held.get( "aim", false ) and not swinging and hv.length() < .6 and absf( fwd().signed_angle_to( ( wife.global_position - cam.global_position ) * Vector3( 1, 0, 1 ), Vector3.UP ) ) < .22: hint = { do = "talk", text = "Talk" }; return
	var w := Land.fresh( p.x + sin( k.yaw ) * .7, p.z + cos( k.yaw ) * .7 ); if w > p.y - .8 and k.health < 95.: hint = { do = "drink", text = "Drink" }; return
	for b_: Boat in boats:
		if b_.global_position.distance_to( p ) < ( 4.8 if b_.motor_ else 4.2 ) and ( b_ == boat or b_.global_position.distance_to( p ) < boat.global_position.distance_to( p ) ): hint = { do = "board", text = "Get in the launch" if b_.motor_ else "Get in", b = b_ }
	if hint: return
	if car: var c_ := car.near( p ); if c_: hint = { do = "car", text = "Drive", i = c_.i } if c_.alive else { do = "dead", text = "Try the engine" }; return
	for b in n.bodies: if is_instance_valid( b ) and b.has_meta( "tag" ) and b.global_position.distance_to( p ) < 1.6 and b.mass < 40.: hint = { do = "kick", text = "Kick it", b = b }; return
func use() -> void:
	if hint.is_empty(): return
	match hint.do:
		"talk": wife.talk()
		"story": Story.me.used_ = true
		"board": aboard( hint.b ); boat.board()
		"car": car.board( hint.i )
		"dead": Sound.play( "starter", k.global_position, -8., .8 ); Horde.me.hear( k.global_position, 14. ); hud.toast( "Nothing", "The battery is long gone. Try another" )
		"leave": ( car if car and car.on else boat ).leave()
		"cross": ( Game.me as Game ).travel( not "ome" in hint.text, true )
		"torch": torch_lit = true; torch_wet = 0.; Sound.play( "ignite", head() ); k.act( "interact", 2., true )
		"light": k.act( "gather", 1.6, false ); var f: Dictionary = hint.f; get_tree().create_timer( .8 ).timeout.connect( func() -> void: f.node.want = 1.; f.doused = 0.; Sound.play( "ignite", f.at ) ); did.emit( "campfire" )
		"douse": k.act( "gather", 1.8, false ); var f: Dictionary = hint.f; get_tree().create_timer( .7 ).timeout.connect( func() -> void: f.node.want = 0.; Sound.play( "sizzle", f.at ); fx.puff( "mist", f.at, Vector3.UP, 1.4 ) )
		"drink": k.act( "gather", 1.5, false ); k.health = minf( 100., k.health + 35. ); Sound.play( "plop", k.global_position ); var a := k.global_position + Vector3( sin( k.yaw ), 0, cos( k.yaw ) ) * .7; get_tree().create_timer( .6 ).timeout.connect( func() -> void: n.core.water_hit( a.x, a.z, .3, 1.2, .5 ) )
		"kick": var b: RigidBody3D = hint.b; k.act( "bash", 1.4, false ); get_tree().create_timer( .22 ).timeout.connect( func() -> void: if is_instance_valid( b ): b.sleeping = false; b.apply_impulse( ( fwd() + Vector3( 0, .45, 0 ) ) * minf( b.mass, 14. ) * 4.2, Vector3( 0, -.05, 0 ) ); Sound.play( "thump", b.global_position ) ); did.emit( "kick" )
	hint_t = .8; hint = {}
# ---------------------------------------------------------------- camera
func camera( dt: float ) -> void:
	if title or film: return
	var S: Dictionary = Settings.opt; var a := k.aim if k.mode in [ "shotgun", "revolver" ] else k.block * .35; var rgt := Vector3( -cos( cy ), 0, sin( cy ) ); var row := boat != null and boat.on; var dr := car != null and car.on; var h := 1.30 if row else 1.15 + car.bb.size.y * .35 if dr else 1.52 - .42 * ( 1. if crouch_on and ground else 0. ) + ( .1 if swim else 0. ); var base := k.global_position + Vector3( 0, h, 0 ); cam_at.x = lerpf( cam_at.x, base.x, 1. - exp( -26. * dt ) ); cam_at.z = lerpf( cam_at.z, base.z, 1. - exp( -26. * dt ) ); cam_at.y = lerpf( cam_at.y, base.y, 1. - exp( -11. * dt ) ); if cam_at.distance_to( base ) > 4.: cam_at = base
	var piv := cam_at + rgt * side * lerpf( .42 if not dr else 0., .56, a ) + Vector3( 0, .30 * a, 0 ); var d := Vector3( sin( cy + kick_y ) * cos( cp + kick_p ), sin( cp + kick_p ), cos( cy + kick_y ) * cos( cp + kick_p ) ).normalized(); var want := lerpf( dist * ( ( 1.5 if not boat.motor_ else 2.6 + absf( boat.v ) * .04 ) if row else 1. ) if not dr else car.bb.size.z * 1.12 + 1.6 + absf( car.v ) * .035, 1.42, a ) + smoothstep( 4., 7., hv.length() ) * .45; var sp := get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create( cam_at, piv + rgt * side * .15, 1, n.scatter.trunk_rids() ); var hit := sp.intersect_ray( q ); if hit: piv = cam_at + ( hit.position - cam_at ) * .6
	var free := want; var sh := SphereShape3D.new(); sh.radius = .17; var pq := PhysicsShapeQueryParameters3D.new(); pq.shape = sh; pq.transform = Transform3D( Basis(), piv ); pq.motion = -d * want; pq.collision_mask = 1; pq.exclude = n.scatter.trunk_rids(); var m := sp.cast_motion( pq ); if m.size() > 0: free = want * m[ 0 ]  # trunks are looked past, not bumped into
	pq.exclude = []; pq.motion = Vector3.ZERO; for i in 6:
		pq.transform.origin = piv - d * free
		if free < .7 or sp.intersect_shape( pq, 1 ).is_empty(): break
		free -= .3
	pass
	for i in 8: var t := want * ( i + 1 ) / 8.; var c := piv - d * t; var g := Land.height( c.x, c.z ) + .22; if c.y < g: free = minf( free, want * i / 8. + .05 ); break
	dist_now = minf( lerpf( dist_now, free, 1. - exp( -6. * dt ) ), free ) if free < dist_now else lerpf( dist_now, free, 1. - exp( -4.5 * dt ) ); var c := piv - d * maxf( dist_now, .12 ); var sk: float = n.shake * n.shake * S.shake; var t := n.time; var b := Basis.looking_at( d, Vector3.UP ); b = b * Basis.from_euler( Vector3( sin( t * 41. ) * .020, sin( t * 37. + 1. ) * .020, sin( t * 29. + 2. ) * .030 ) * sk )
	show_t -= dt; if hv.length() > .4 or moved or pressed( "aim" ) or swinging: show_t = 0.
	show_w = move_toward( show_w, 1. if show_t > 0. else 0., dt * ( 1.1 if show_t > 0. else 1.8 ) ); if show_w > 0.:
		var e := k.sk.global_transform * k.rig.g( "head" ).origin + Vector3( 0, .10, 0 ); var sw := smoothstep( 0., 1., show_w ); var back := c - e; var a0 := atan2( back.x, back.z ); var turn_ := wrapf( k.yaw + .42 - a0, -PI, PI ); var wv := wife.global_position - k.global_position; var wa := wrapf( atan2( wv.x, wv.z ) - a0, -PI, PI ); if wv.length() < 2.6 and wa * turn_ > 0. and absf( wa ) < absf( turn_ ) + .35: turn_ -= signf( turn_ ) * TAU  # the way round that does not run into her
		var a1 := a0 + turn_ * sw; var R_ := lerpf( Vector2( back.x, back.z ).length(), 1.05, sw ); var o := e + Vector3( sin( a1 ) * R_, lerpf( back.y, .03, sw ), cos( a1 ) * R_ ); var rq := PhysicsRayQueryParameters3D.create( e, o, 1 ); var rh := sp.intersect_ray( rq ); if rh: o = e + ( rh.position - e ) * .85
		b = b.orthonormalized().slerp( Basis.looking_at( ( e - o ).normalized(), Vector3.UP ), sw ); c = o
	moved = false; if swim or row: var wc := Land.water_level( c.x, c.z ); if wc > -100.: c.y = maxf( c.y, wc + .24 ) if not under else minf( c.y, wc - .22 )  # never half in, half out
	c.y = maxf( c.y, Land.height( c.x, c.z ) + .16 ); cam.global_transform = Transform3D( b, c ); fov_now = lerpf( fov_now, S.fov * lerpf( 1., .72, a ) + smoothstep( 4.8, 7., hv.length() ) * 5. + ( clampf( absf( car.v ) / 30., 0., 1. ) * 11. if dr else 0. ), 1. - exp( -8. * dt ) ); cam.fov = fov_now; var near := cam.global_position.distance_to( cam_at ) < .55; k.model.visible = not near and not ( dr and not car.hop.has( k ) )
