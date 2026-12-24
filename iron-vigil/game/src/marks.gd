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
func _draw(): if has_method( "d_" + shot ): call( "d_" + shot )
func year( y: String, big: String, small: String, a: float ):
	if a <= 0.: return
	var c := Color( .94, .93, .90, a ); say( Vector2( 150, 800 ), y, "Light", 30, Color( 1., .82, .56, a ), 9. ); ln( Vector2( 152, 822 ), Vector2( 152 + 300 * ss( 0., 1., a ), 822 ), Color( 1., .82, .56, a * .7 ), 1.2 ); say( Vector2( 146, 908 ), big, "Thin", 88, c, 1. ); say( Vector2( 152, 952 ), small, "Regular", 21, Color( .85, .87, .90, a * .72 ), 2.4 )
func d_orbit():
	year( "2027", "41 signatures", "ONE OWNER.  THE MARE IMBRIUM CHARTER", hold( 1.6, 5.0 ) )
	var n := int( 212. * ss( 5.4, 8.2, t ) ); if t < 9.2: year( "2028", "%d launches" % n, "VALE ORBITAL TO THE MOON", hold( 5.3, 9.2, .4, .3 ) )
	var m := int( 212. + 1692. * ss( 9.4, 13.2, t ) ); if t >= 9.2: year( "2029", ( "%d,%03d" % [ m / 1000, m % 1000 ] if m > 999 else str( m ) ) + " launches", "MORE THAN ALL NATIONS IN SEVENTY YEARS TOGETHER" if m > 1800 else "VALE ORBITAL TO THE MOON", hold( 9.2, 15.2, .1, .8 ) )
	year( "2030", "Lantern", "41° N  19° W   MARE IMBRIUM.   PURPOSE NOT DECLARED", hold( 17.6, 21.8 ) )
