extends Control
# touch.gd : the player's hands on a telephone. Left thumb goes ( pushed far: runs ), right thumb looks, the rest are buttons. Drawn, not pictured, so it is sharp on any screen
static func phone() -> bool: return OS.has_feature( "mobile" ) or OS.has_environment( "PHONE" )
const BONE := Color( .94, .95, .93 ); const LIT := Color( 1., .80, .48 )
const B := { fire = [ -250, -250, 104, "" ], aim = [ -470, -150, 74, "" ], reload = [ -96, -420, 56, "Reload" ], swap = [ -96, -600, 60, "" ], crouch = [ -650, -100, 56, "Crouch" ], kick = [ -452, -330, 56, "Kick" ], nvg = [ -96, -760, 52, "Night" ], left = [ 96, -640, 50, "" ], right = [ 236, -640, 50, "" ], fire2 = [ 110, -470, 62, "" ], use = [ -660, -300, 74, "" ], stop = [ 84, 78, 46, "" ], more = [ -640, -470, 52, "" ], gas = [ -230, -330, 122, "Gas" ], brake = [ -500, -190, 92, "Brake" ], hard = [ -230, -560, 62, "Boost" ], off = [ -500, -440, 62, "Get off" ] }
const RIDE := [ "gas", "brake", "hard", "off", "stop" ]
var main: Node; var f: Font; var stick := -1; var look := -1; var s0 := Vector2.ZERO; var s1 := Vector2.ZERO; var on := {}; var glow := {}; var go := Vector2.ZERO; var run := false; var fire := false; var aim := false; var crouch := false; var lean := 0.; var turned := Vector2.ZERO; var shotn := 0; var gas := false; var brake := false; var hard := false
func _ready(): set_anchors_and_offsets_preset( Control.PRESET_FULL_RECT ); mouse_filter = Control.MOUSE_FILTER_IGNORE; f = main.font( "Medium" )
func at( n: String ) -> Vector2: var q: Array = B[ n ]; return Vector2( q[ 0 ] if q[ 0 ] > 0 else size.x + q[ 0 ], q[ 1 ] if q[ 1 ] > 0 else size.y + q[ 1 ] )
func there( n: String ) -> bool:
	var m = main.w.me; if m.ride != null or n in RIDE and n != "stop": return m.ride != null and n in RIDE
	match n:
		"use": return not m.near_.is_empty()
		"more": return aim and m.me.gun != null and m.me.gun.name == "rifle"
	return true
func drop(): on.clear(); stick = -1; look = -1; go = Vector2.ZERO; run = false; fire = false; lean = 0.; turned = Vector2.ZERO; gas = false; brake = false; hard = false
func push( n: String, down: bool ):
	var m = main.w.me; if down: glow[ n ] = 1.
	match n:
		"fire", "fire2": fire = down
		"gas": gas = down
		"brake": brake = down
		"hard": hard = not hard if down else hard
		"left": lean = -1. if down else 0.
		"right": lean = 1. if down else 0.
		_ when not down: pass
		"aim": aim = not aim
		"crouch": crouch = not crouch
		"nvg": main.w.goggles()
		"more": if m.scope.want >= 6.: m.scope.want = 2.
		else: m.scope.change( 1 )
		"off": m.act.append( "use" ); gas = false; brake = false; hard = false
		"stop": drop(); main.stop()
		"swap": aim = false; m.act.append( "swap" )
		_: m.act.append( n )
func _input( e: InputEvent ):
	if main.state != "play": return
	if e is InputEventScreenTouch:
		if e.pressed:
			var best := ""; var bd := 1.22
			for n in B: if there( n ): var d: float = at( n ).distance_to( e.position ) / B[ n ][ 2 ]; if d < bd: bd = d; best = n
			if best != "": on[ e.index ] = best; push( best, true )
			elif e.position.x < size.x * .40 and stick < 0: stick = e.index; s0 = e.position; s1 = s0
			elif look < 0: look = e.index
		else:
			if on.has( e.index ): push( on[ e.index ], false ); on.erase( e.index )
			if e.index == stick: stick = -1; go = Vector2.ZERO; run = false
			if e.index == look: look = -1
	elif e is InputEventScreenDrag:
		if e.index == stick:
			s1 = e.position; var d := s1 - s0; if d.length() > 185.: s0 = s1 - d.normalized() * 185.
			var k := ( d / 105. ).limit_length( 1. ); go = Vector2( k.x, -k.y ) if d.length() > 12. else Vector2.ZERO; run = d.length() > 150. and k.y < -.5; if run: crouch = false
		elif e.index == look or on.get( e.index, "" ) in [ "fire", "aim" ]: turned += e.relative
func step( dt: float ) -> Dictionary:  # what the thumbs ask for
	var m = main.w.me; for n in glow: glow[ n ] = maxf( 0., glow[ n ] - dt * 4. )
	var k := 1.; if m.me.aim > .5: k = 1.5 / m.scope.zoom if m.me.gun and m.me.gun.name == "rifle" else .62
	var near := 1.; var c: Transform3D = m.cam.global_transform   # the look slows down over a man, as a thumb is not a mouse
	for o in main.w.foes: if is_instance_valid( o ) and not o.dead: var d: Vector3 = o.position + Vector3( 0, 1.15, 0 ) - c.origin; if d.length() < 40. and d.normalized().dot( -c.basis.z ) > cos( atan( .42 / d.length() ) ) and m.ray( c.origin, o.position + Vector3( 0, 1.3, 0 ), 1 ).is_empty(): near = .52
	var l := turned; turned = Vector2.ZERO; var fast := 1. + clampf( l.length() / maxf( dt, .004 ) / 2600., 0., 1. ) * .8   # a quick flick turns further than a slow one
	if m.shotn != shotn: shotn = m.shotn; Input.vibrate_handheld( 22, .55 )
	queue_redraw(); if m.ride != null: aim = false; crouch = false; return { go = Vector2( go.x, 1. if gas else -1. if brake else 0. ), run = hard, fire = false, aim = false, crouch = false, lean = 0., look = Vector2( -l.x, l.y ) * 1.55 }
	return { go = go, run = run, fire = fire, aim = aim, crouch = crouch, lean = lean, look = Vector2( -l.x, l.y ) * k * near * fast * 1.55 }
func say( p: Vector2, s: String, z: int, c: Color ): var w := f.get_string_size( s, HORIZONTAL_ALIGNMENT_LEFT, -1, z ).x; draw_string_outline( f, p - Vector2( w * .5, 0 ), s, HORIZONTAL_ALIGNMENT_LEFT, -1, z, 7, Color( 0, 0, 0, c.a * .5 ) ); draw_string( f, p - Vector2( w * .5, 0 ), s, HORIZONTAL_ALIGNMENT_LEFT, -1, z, c )
func _draw():
	if main.state != "play": return
	var m = main.w.me; var g = m.me.gun
	if stick >= 0: var d := ( s1 - s0 ).limit_length( 105. ); draw_circle( s0, 118., Color( 0, 0, 0, .14 ) ); draw_arc( s0, 118., 0, TAU, 64, Color( BONE, .30 ), 3., true ); draw_circle( s0 + d, 48., Color( BONE, .34 ) ); if run: draw_arc( s0, 130., -PI * .75, -PI * .25, 24, Color( LIT, .9 ), 5., true )
	else: var o := Vector2( 250, size.y - 230 ); draw_arc( o, 118., 0, TAU, 64, Color( BONE, .16 ), 3., true ); draw_circle( o, 48., Color( BONE, .10 ) )
	for n in B:
		if not there( n ): continue
		var o := at( n ); var r: float = B[ n ][ 2 ]; var k: float = glow.get( n, 0. ); var lit: bool = n == "aim" and aim or n == "crouch" and crouch or n == "nvg" and main.w.nvg or n == "hard" and hard; draw_circle( o, r, Color( .03, .035, .04, .30 + .12 * k ) ); draw_arc( o, r, 0, TAU, 56, Color( LIT if lit else BONE, .95 if lit else .34 + k * .5 ), 3., true ); var c := Color( LIT if lit else BONE, .88 )
		match n:
			"fire", "fire2": for i in 3: var x := ( i - 1 ) * r * .34; draw_rect( Rect2( o + Vector2( x - r * .09, -r * .10 ), Vector2( r * .18, r * .42 ) ), c ); draw_colored_polygon( [ o + Vector2( x - r * .09, -r * .13 ), o + Vector2( x + r * .09, -r * .13 ), o + Vector2( x, -r * .40 ) ], c )
			"aim": draw_arc( o, r * .42, 0, TAU, 32, c, 3., true ); for i in 4: var d := Vector2.RIGHT.rotated( i * PI * .5 ); draw_line( o + d * r * .26, o + d * r * .60, c, 3., true )
			"reload": draw_arc( o + Vector2( 0, -8 ), r * .34, PI * .1, PI * 1.6, 28, c, 4., true ); var e := o + Vector2( 0, -8 ) + Vector2.from_angle( PI * 1.6 ) * r * .34; draw_colored_polygon( [ e + Vector2( -3, -12 ), e + Vector2( 15, -2 ), e + Vector2( -3, 10 ) ], c )
			"swap": say( o + Vector2( 0, 8 ), "Pistol" if g and g.name == "rifle" else "Rifle", 23, c )
			"crouch": draw_polyline( [ o + Vector2( -r * .30, -r * .28 ), o + Vector2( 0, 0 ), o + Vector2( r * .30, -r * .28 ) ], c, 4., true )
			"kick": draw_polyline( [ o + Vector2( -r * .30, -r * .42 ), o + Vector2( -r * .10, -r * .02 ), o + Vector2( r * .36, -r * .02 ) ], c, 6., true )
			"nvg": for i in [ -1, 1 ]: draw_arc( o + Vector2( i * r * .24, -10 ), r * .20, 0, TAU, 24, c, 3.5, true )
			"left", "right": var i := -1. if n == "left" else 1.; draw_polyline( [ o + Vector2( -i * r * .16, -r * .32 ), o + Vector2( i * r * .20, 0 ), o + Vector2( -i * r * .16, r * .32 ) ], c, 4.5, true )
			"stop": for i in [ -1, 1 ]: draw_line( o + Vector2( i * 8, -14 ), o + Vector2( i * 8, 14 ), c, 5., true )
			"more": say( o + Vector2( 0, 10 ), "%dx" % roundi( m.scope.want ), 28, c )
			"gas", "brake", "hard": var i := 1. if n != "brake" else -1.; for j in ( 2 if n == "hard" else 1 ): var y := j * r * .24; draw_polyline( [ o + Vector2( -r * .30, i * r * .16 - r * .08 + y ), o + Vector2( 0, -i * r * .20 - r * .08 + y ), o + Vector2( r * .30, i * r * .16 - r * .08 + y ) ], c, 6., true )
			"off": say( o + Vector2( 0, 2 ), "%d" % roundi( absf( m.ride.u ) * 3.6 ) if absf( m.ride.u ) > .5 else "", 24, c )
			"use": draw_arc( o, r * .86, 0, TAU, 40, Color( LIT, .9 ), 3., true ); say( o + Vector2( 0, 9 ), m.near_.say, 27, BONE )
		if B[ n ][ 3 ] != "": say( o + Vector2( 0, r * .62 ), B[ n ][ 3 ], 21, Color( BONE, .75 ) )
	if g and m.ride == null: var o := at( "fire" ); say( Vector2( o.x, o.y - 128 ), "%d / %d" % [ g.rounds, g.spare ], 32, Color( BONE, .95 ) )
