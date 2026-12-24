extends Control
# everything written over the picture: what the cameras print, the years, the title drawn by the line of light
var px := Vector2( 1920, 1080 ); var shot := ""; var t := 0.; var T := 0.; var F := {}; var k := 1.
func setup( p: Vector2 ):
	px = p; k = p.y / 1080.
	for n in [ "InterDisplay-Thin", "InterDisplay-Light", "Inter-Regular", "Inter-Medium", "Inter-SemiBold" ]: var f := FontFile.new(); f.load_dynamic_font( "res://type/%s.otf" % n ); F[ n.get_slice( "-", 1 ) ] = f
	var j := FontFile.new(); j.load_dynamic_font( "res://type/JetBrainsMono-Regular.ttf" ); F.Mono = j
func ss( a: float, b: float, x: float ) -> float: x = clampf( ( x - a ) / ( b - a ), 0., 1. ); return x * x * ( 3. - 2. * x )
func w_( s: String, f: String, z: float, tr := 0. ) -> float:
	var x := 0.
	for c in s: x += ( F[ f ] as Font ).get_string_size( c, HORIZONTAL_ALIGNMENT_LEFT, -1, int( z * k ) ).x + tr * k
	return x - tr * k
func say( p: Vector2, s: String, f: String, z: float, c: Color, tr := 0., side := 0. ):  # p in points of a 1920 x 1080 picture
	var x := p.x * k - w_( s, f, z, tr ) * side
	for q in s: draw_string( F[ f ], Vector2( x, p.y * k ), q, HORIZONTAL_ALIGNMENT_LEFT, -1, int( z * k ), c ); x += ( F[ f ] as Font ).get_string_size( q, HORIZONTAL_ALIGNMENT_LEFT, -1, int( z * k ) ).x + tr * k
func hold( a: float, b: float, i := .5, o := .5 ) -> float: return ss( a, a + i, t ) * ( 1. - ss( b - o, b, t ) )
func ln( a: Vector2, b: Vector2, c: Color, w := 1. ): draw_line( a * k, b * k, c, w * k, true )
func _draw():
	k = size.y / 1080.
	if has_method( "d_" + shot ): call( "d_" + shot )
func year( y: String, big: String, small: String, a: float ):
	if a <= 0.: return
	for i in 14: var s := 1. - i / 14.; draw_circle( Vector2( 420, 880 ) * k, ( 120. + 620. * s ) * k, Color( 0, 0, 0, .060 * a ) )
	var c := Color( .94, .93, .90, a ); say( Vector2( 150, 800 ), y, "Light", 30, Color( 1., .82, .56, a ), 9. ); ln( Vector2( 152, 822 ), Vector2( 152 + 300 * ss( 0., 1., a ), 822 ), Color( 1., .82, .56, a * .7 ), 1.2 ); say( Vector2( 146, 908 ), big, "Thin", 88, c, 1. ); say( Vector2( 152, 952 ), small, "Regular", 21, Color( .85, .87, .90, a * .72 ), 2.4 )
func d_orbit():
	year( "2027", "41 signatures", "ONE OWNER.  THE MARE IMBRIUM CHARTER", hold( 1.6, 5.0 ) )
	var n := int( 212. * ss( 5.4, 8.2, t ) ); if t < 9.2: year( "2028", "%d launches" % n, "VALE ORBITAL TO THE MOON", hold( 5.3, 9.2, .4, .3 ) )
	var m := int( 212. + 1692. * ss( 9.4, 13.2, t ) ); if t >= 9.2: year( "2029", ( "%d,%03d" % [ m / 1000, m % 1000 ] if m > 999 else str( m ) ) + " launches", "MORE THAN ALL NATIONS IN SEVENTY YEARS TOGETHER" if m > 1800 else "VALE ORBITAL TO THE MOON", hold( 9.2, 15.2, .1, .8 ) )
	year( "2030", "Lantern", "41° N  19° W   MARE IMBRIUM.   PURPOSE NOT DECLARED", hold( 17.6, 21.8 ) )

const WHITE := Color( .95, .96, .95 )
func clock( s0: float, f := false ) -> String: var s := s0 + t; var h := int( s / 3600. ); var m := int( s / 60. ) % 60; return "%02d:%02d:%02d" % [ h, m, int( s ) % 60 ] + ( ".%02d" % int( fmod( s, 1. ) * 100. ) if f else "" )
func found( n: String, s0: float ):  # the film's own note on where the picture was found
	var a := ss( .2, .7, t ) * .82; draw_rect( Rect2( Vector2( 64, 1000 ) * k, Vector2( 3, 34 ) * k ), Color( 1., .80, .52, a ) ); say( Vector2( 80, 1013 ), "RECOVERED FOOTAGE   " + n, "Mono", 15, Color( 1, 1, 1, a ), 1. ); say( Vector2( 80, 1034 ), "VARENHOLM   3 NOV 2030   " + clock( s0 ), "Mono", 15, Color( 1, 1, 1, a * .72 ), 1. )
func card( y: float, a: float, title: String, rows: Array ):  # a phone's own message laid over what it is filming
	var w := 760.; var h := 84. + 34. * rows.size(); var x := 960. - w / 2.; var b := StyleBoxFlat.new(); b.bg_color = Color( .955, .955, .965, .96 * a ); b.set_corner_radius_all( int( 30 * k ) ); b.shadow_color = Color( 0, 0, 0, .35 * a ); b.shadow_size = int( 26 * k ); b.anti_aliasing_size = 1.; draw_style_box( b, Rect2( Vector2( x, y ) * k, Vector2( w, h ) * k ) )
	var p := PackedVector2Array( [ Vector2( x + 54, y + 26 ) * k, Vector2( x + 80, y + 70 ) * k, Vector2( x + 28, y + 70 ) * k ] ); draw_colored_polygon( p, Color( .86, .12, .10, a ) ); say( Vector2( x + 54, y + 65 ), "!", "SemiBold", 30, Color( 1, 1, 1, a ), 0., .5 ); say( Vector2( x + 104, y + 46 ), title, "SemiBold", 25, Color( .05, .05, .07, a ), .4 ); say( Vector2( x + w - 30, y + 45 ), "now", "Regular", 19, Color( .4, .4, .45, a ), 0., 1. )
	for i in rows.size(): say( Vector2( x + 104, y + 82 + 32. * i ), rows[ i ], "Regular", 24, Color( .08, .08, .10, a ) )
func d_phone():
	found( "PHONE 007 / 212", 3 * 3600 + 19 * 60 + 8 ); var u := ss( 6.95, 7.25, t ) * ( 1. - ss( 11.6, 11.9, t ) )
	if u > 0.: card( -190. + 240. * u, clampf( u * 1.5, 0., 1. ), "EMERGENCY ALERT", [ "MISSILE INBOUND. SEEK SHELTER IMMEDIATELY.", "THIS IS NOT A DRILL." ] )
func d_cctv():
	var c := Color( .93, .97, .93, .92 ); say( Vector2( 60, 74 ), "CAM 04  CHARTER SQUARE", "Mono", 26, c, 1. ); say( Vector2( 1860, 74 ), "2030-11-03  " + clock( 3 * 3600 + 19 * 60 + 41 ), "Mono", 26, c, 1., 1. ); say( Vector2( 60, 1030 ), "VARENHOLM CITY TRAFFIC", "Mono", 20, Color( c, .7 ), 1. ); say( Vector2( 1860, 1030 ), "12 FPS", "Mono", 20, Color( c, .7 ), 1., 1. )
	if fmod( t, 1. ) < .55: draw_circle( Vector2( 1880 - 20, 104 ) * k, 7. * k, Color( .9, .12, .08, .9 ) )
func d_dash():
	var v := maxf( 0., 9. - .7 * t ) * 3.6; say( Vector2( 60, 1036 ), "2030/11/03 " + clock( 3 * 3600 + 20 * 60 + 12 ) + "    %02d KM/H    N59.4021 E005.2711" % int( v ), "Mono", 27, Color( 1., .97, .86, .95 ), 1. )
func d_run(): found( "PHONE 031 / 212", 3 * 3600 + 20 * 60 + 48 )
func d_thermal():
	var c := Color( .92, 1., .92, .9 ); var m := Vector2( 960, 540 ); for s in [ -1., 1. ]: ln( m + Vector2( 26 * s, 0 ), m + Vector2( 120 * s, 0 ), c, 2. ); ln( m + Vector2( 0, 26 * s ), m + Vector2( 0, 90 * s ), c, 2. )
	for s in [ Vector2( -1, -1 ), Vector2( 1, -1 ), Vector2( -1, 1 ), Vector2( 1, 1 ) ]: var q: Vector2 = m + s * Vector2( 300, 190 ); ln( q, q - Vector2( s.x * 44, 0 ), c, 2. ); ln( q, q - Vector2( 0, s.y * 44 ), c, 2. )
	say( Vector2( 70, 84 ), "HERON 2", "Mono", 26, c, 1. ); say( Vector2( 70, 116 ), "IR  WHT HOT   NAR" if t > 7. else "IR  WHT HOT   WIDE", "Mono", 20, c, 1. ); say( Vector2( 1850, 84 ), "03 NOV 2030  " + clock( 3 * 3600 + 21 * 60 + 5, true ), "Mono", 22, c, 1., 1. ); say( Vector2( 1850, 116 ), "N 59 24.077  E 005 16.402", "Mono", 20, c, 1., 1. )
	say( Vector2( 70, 1030 ), "SLR %04d M" % int( 1180. - t * 6. ), "Mono", 22, c, 1. ); say( Vector2( 960, 1030 ), "AZ %05.1f   EL -%04.1f" % [ 208.4 + t * 2., 43.1 + sin( t * .4 ) * .3 ], "Mono", 22, c, 1., .5 ); say( Vector2( 1850, 1030 ), "RADIATION  %s" % ( "----" if t < 4. else "%d mSv/h" % int( 18. + 260. * ss( 4., 16., t ) ) ), "Mono", 22, c if t < 9. else Color( 1., .75, .45 ), 1., 1. )
func d_title():
	# the line runs across the dark. Where it has passed, the letters stand in its light
	var h := ss( .3, 2.6, t ); var o := 1. - ss( 6.1, 7.0, t ); var x := lerpf( -100., 2020., h ); var y := 608.
	for i in 3: ln( Vector2( maxf( 0., x - 1500. ), y ), Vector2( x, y ), Color( 1., .85, .60, [ .85, .22, .08 ][ i ] * ( 1. - ss( 3.2, 6., t ) ) * o ), [ 1.3, 5., 16. ][ i ] )
	var s := "IRON VIGIL"; var z := 148.; var tr := 46. + 6. * ss( 1., 8., t ); var X := 960. - w_( s, "Light", z, tr ) / k * .5
	for q in s: var w := w_( q, "Light", z ) / k; var a := ss( X, X + 320., x ) * o; var hot := exp( -maxf( 0., x - X ) / 260. ) * ( 1. if x > X else 0. ); say( Vector2( X, 580 ), q, "Light", z, Color( 1. + hot * 1.5, .97 + hot * .9, .93 + hot * .3, a ) ); X += w + tr
	var e := hold( 8.0, 11.6, .5, .5 ); if e > 0.: say( Vector2( 960, 548 ), "41 MINUTES EARLIER", "Light", 34, Color( .93, .93, .92, e ), 14., .5 )
