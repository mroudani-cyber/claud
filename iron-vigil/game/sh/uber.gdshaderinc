// uber.gdshaderinc : one shader for everything built. Switches: LM light map | VL light in the corners | PV light from the room's lattice ( moving things )
//  KIND_*: SOLID PRINT SCREEN GLOW LEAF LACE GLASS FROST WINDOW MIRROR
global uniform float grid;   // the city's electricity, 0 .. 1
global uniform vec4 flash;   // light from outside x this ( lightning )
uniform sampler2D ta : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D tb : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform float m = 1.;        // metres per sheet
uniform vec3 mul = vec3( 1. );
uniform vec3 mean = vec3( 1. );   // > 0: the sheet only gives its pattern, the colour is mul
uniform vec2 rg = vec2( 1., 0. );
uniform float rough = -1.;   // smooth stuff: roughness, tb is the sheet 'fine'
uniform float metal = 0.;
uniform float f0 = .04;
uniform float sheen = 0.;
uniform float thru = 0.;
uniform float bump = 1.;
instance uniform float own = 1.;   // the room's own lamps, 0 .. 1
#ifdef LM
uniform sampler2DArray lc : filter_linear, repeat_disable;
uniform sampler2DArray ld : filter_linear, repeat_disable;
#endif
#ifdef VL
varying vec4 v0; varying vec4 v1; varying vec4 v2; varying float v3;
#endif
#ifdef PV
uniform sampler3D p0 : filter_linear, repeat_disable; uniform sampler3D p1 : filter_linear, repeat_disable; uniform sampler3D p2 : filter_linear, repeat_disable; uniform vec3 plo; uniform vec3 phi; uniform vec3 pn;
#endif
varying vec3 wp;
float geo( vec3 r, vec3 N ) { float l = length( r ); vec3 d = l > 1e-4 ? r / l : vec3( 0., 1., 0. ); float q = .5 * ( 1. + dot( d, N ) ), p = 1. + 2. * l, a = ( 1. - l ) / ( 1. + l ); return a + ( 1. - a ) * ( p + 1. ) * pow( max( q, 1e-4 ), p ); }
vec3 lay( vec3 e, vec3 r, vec3 N, vec3 n ) { return e * clamp( geo( r, N ) / max( geo( r, n ), .06 ), 0., 4. ); }
float h31( vec3 p ) { p = fract( p * .1031 ); p += dot( p, p.zyx + 31.32 ); return fract( ( p.x + p.y ) * p.z ); }
float n3( vec3 p ) { vec3 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); return mix( mix( mix( h31( i ), h31( i + vec3( 1, 0, 0 ) ), f.x ), mix( h31( i + vec3( 0, 1, 0 ) ), h31( i + vec3( 1, 1, 0 ) ), f.x ), f.y ), mix( mix( h31( i + vec3( 0, 0, 1 ) ), h31( i + vec3( 1, 0, 1 ) ), f.x ), mix( h31( i + vec3( 0, 1, 1 ) ), h31( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }
void vertex() {
	wp = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz;
#ifdef VL
	v0 = CUSTOM0; v1 = CUSTOM1; v2 = CUSTOM2; v3 = CUSTOM3.x;
#endif
}
void fragment() {
	vec3 tint = COLOR.rgb * COLOR.rgb; vec3 n0 = normalize( NORMAL ); float sh = 1.;
	vec4 a = vec4( 1. ), b = vec4( .5, .5, .5, 1. ); vec3 alb = mul * tint; float ro = .5; vec3 nt = vec3( 0., 0., 1. );
#if defined( KIND_PRINT ) || defined( KIND_SCREEN )
	a = texture( ta, UV ); alb = a.rgb * mul * tint; ro = rough;
#elif defined( SMOOTH )
	b = texture( tb, UV / .4 ); ro = clamp( rough + ( b.b - .5 ) * .35 * ( .25 + rough ), .015, 1. ); nt.xy = ( b.rg * 2. - 1. ) * .6;
#else
	a = texture( ta, UV / m ); b = texture( tb, UV / m ); alb = a.rgb / mean * mul * tint; ro = clamp( b.b * rg.x + rg.y, .02, 1. ); nt.xy = ( b.rg * 2. - 1. ) * bump;
#endif
	nt.z = sqrt( max( 0., 1. - dot( nt.xy, nt.xy ) ) );
	vec3 N = normalize( TANGENT * nt.x + BINORMAL * nt.y + n0 * nt.z );
	mat3 iv = mat3( INV_VIEW_MATRIX ); vec3 wn = iv * N, wn0 = iv * n0; vec3 e = vec3( 0. ); float o1 = own * grid;
#ifdef LM
	vec4 d1 = texture( ld, vec3( UV2, 1. ) ); sh = texture( ld, vec3( UV2, 0. ) ).a;
	e = lay( texture( lc, vec3( UV2, 0. ) ).rgb * flash.rgb, texture( ld, vec3( UV2, 0. ) ).rgb * 2. - 1., wn, wn0 ) + lay( texture( lc, vec3( UV2, 1. ) ).rgb * o1, d1.rgb * 2. - 1., wn, wn0 ) + lay( texture( lc, vec3( UV2, 2. ) ).rgb * grid, texture( ld, vec3( UV2, 2. ) ).rgb * 2. - 1., wn, wn0 );
#endif
#ifdef VL
	vec3 r = vec3( v0.a, v1.a, v2.a ); sh = v3; e = lay( v0.rgb * flash.rgb + v1.rgb * o1 + v2.rgb * grid, r, wn, wn0 );
#endif
#ifdef PV
	vec3 q = clamp( ( wp + wn0 * .07 - plo ) / ( phi - plo ), 0., 1. ) * ( pn - 1. ) / pn + .5 / pn; vec4 a0 = texture( p0, q ), a1 = texture( p1, q ), a2 = texture( p2, q ); vec3 r = vec3( a0.a, a1.a, a2.a ); e = ( a0.rgb * flash.rgb + a1.rgb * o1 + a2.rgb * grid ) * geo( r, wn );
#endif
	float ndv = clamp( dot( N, VIEW ), 0., 1. );
#ifdef KIND_SOLID
	// dirt gathers where things meet
	float gr = smoothstep( .52, .12, sh ) * ( .35 + .65 * n3( wp * 9. ) ) * ( 1. - metal ); alb *= mix( vec3( 1. ), vec3( .66, .60, .52 ), gr * .55 ); ro = mix( ro, min( 1., ro + .15 ), gr );
#endif
	alb += sheen * ( 1. - alb ) * pow( 1. - ndv, 4. );
	float so = clamp( pow( ndv + sh, exp2( -16. * ro - 1. ) ) - 1. + sh, 0., 1. ); so = mix( 1., so, .85 );
	ALBEDO = alb; METALLIC = metal; ROUGHNESS = ro; SPECULAR = sqrt( f0 / .16 ) * so * mix( 1., b.a, .5 ); NORMAL = N; AO = b.a; AO_LIGHT_AFFECT = .25; IRRADIANCE = vec4( e, 1. );
#ifdef KIND_SCREEN
	ALBEDO = vec3( .015 ); EMISSION = a.rgb * 2.2 * o1;
#endif
#ifdef KIND_GLOW
	float g = COLOR.a; ALBEDO = mul; EMISSION = g < .004 ? vec3( 0. ) : tint * exp2( g * 16. - 4. ) * o1;
	EMISSION *= mix( .72, 1.08, ndv );
#endif
#ifdef KIND_LEAF
	BACKLIGHT = alb * thru * 2.; vec3 bk = vec3( 0. );
#endif
#ifdef KIND_LACE
	vec2 u = UV / .042; vec2 c = fract( u ) - .5; float ring = abs( length( c ) - .27 ); vec2 w = abs( fract( UV / .0021 ) - .5 ); float net = max( smoothstep( .30, .42, w.x ), smoothstep( .30, .42, w.y ) ); float fl = max( smoothstep( .10, .06, ring ), smoothstep( .12, .08, length( c ) ) ); float hem = step( fract( UV.y / 5. ), .0 ); float far = clamp( length( VERTEX ) * .25, 0., 1. ); ALPHA = max( mix( net, .42, far ), fl * .92 );
#endif
#ifdef KIND_GLASS
	float fr = f0 + ( 1. - f0 ) * pow( 1. - ndv, 5. ); ALPHA = clamp( fr + ( 1. - min( mul.r * tint.r, mul.g * tint.g ) ) * .8 + .03, 0., 1. ); ALBEDO = alb * .3;
#endif
}
