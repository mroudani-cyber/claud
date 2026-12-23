shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
#include "land.gdshaderinc"
// The Ashen. kind 0 skin, 1 clothes, 2 shoes, 3 hair, 4 eyes, teeth and crust. The fever burns them from inside: skin goes to ash and splits, and where it splits it still glows.
// Col: how near the crust, height of the body, what they feed with (skin) or which part (kind 4). who: chance, heat of the fever 0..1, blood, how long dead
uniform int kind; uniform sampler2D tc : source_color, filter_linear_mipmap_anisotropic; uniform sampler2D tn : filter_linear_mipmap_anisotropic, hint_normal; uniform bool bumped; uniform sampler2D crack : filter_linear_mipmap_anisotropic, repeat_enable; uniform float lift = 1.; uniform float dye = 0.;
instance uniform vec4 who = vec4( .3, .4, .5, 0. );
varying highp vec3 wp; varying vec3 mo;
#include "sunlight.gdshaderinc"
void vertex() { wp = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; mo = VERTEX; }
void fragment() {
	vec3 col = COLOR.rgb, c, em = vec3( 0. ); float dist = length( VERTEX ), sd = who.x * 37., rough = .85, ao = 1., sp = .3; vec3 N = normalize( NORMAL ); if ( ! FRONT_FACING ) N = -N; vec3 T = TANGENT, B = BINORMAL; float beat = .72 + .28 * sin( TIME * ( 2.2 + who.y * 5. ) + sd ) * ( .6 + .4 * sin( TIME * 1.3 + sd * 2. ) ), glow = who.y * beat * ( 1. - who.w );
	vec4 n1 = texture( noise_map, UV * 2.1 + sd ), n2 = texture( noise_map, UV * 9. + sd * .7 );
	if ( kind == 0 ) {
		vec4 k = texture( crack, UV * 5.5 + sd ), k2 = texture( crack, UV * 17. + sd * .3 ); c = min( texture( tc, UV ).rgb * mix( 1., lift, .55 ), vec3( .8 ) ); float l = dot( c, vec3( .3, .5, .2 ) ), burn = smoothstep( .18, .75, col.r * 1.05 + ( n1.a - .5 ) * .9 + ( n2.a - .5 ) * .25 ), fe = col.b;
		c = mix( vec3( l ) * vec3( .92, .93, .90 ), c, .22 ) * vec3( .86, .88, .84 ) * .62 + .02;  // bloodless
		float vein = smoothstep( .10, .0, abs( n1.b - .5 ) ) * smoothstep( .35, .65, n1.r ); c = mix( c, vec3( .050, .040, .055 ), vein * .42 * ( 1. - burn ) ); c *= mix( 1., .55 + .6 * n2.a, .7 );
		vec3 ash = mix( vec3( .19, .185, .18 ), vec3( .055, .052, .050 ), smoothstep( .35, .75, k.a ) ) * ( .7 + .5 * k2.a ); c = mix( c, ash, burn ); float cut = k.b * smoothstep( .1, .5, burn + ( k2.a - .5 ) * .3 ), fine = k2.b * .5 * smoothstep( .05, .4, burn ); c = mix( c, vec3( .012, .008, .007 ), max( cut, fine ) * .92 );
		vec2 s = ( k.xy * 2. - 1. ) * mix( .25, 1.25, burn ) + ( k2.xy * 2. - 1. ) * mix( .22, .55, burn ); N = normalize( N + ( T * s.x - B * s.y ) * smoothstep( 26., 8., dist ) );
		em = mix( vec3( 1., .10, .012 ), vec3( 1., .42, .08 ), smoothstep( .6, 1., k.b ) ) * smoothstep( .45, 1., cut ) * smoothstep( .25, .9, burn ) * glow * 5.;
		float bl = smoothstep( .52, .72, fe * .74 + ( n2.a - .5 ) * .9 + ( n1.a - .5 ) * .6 + who.z * .20 ) ; c = mix( c, mix( vec3( .060, .006, .004 ), vec3( .020, .006, .004 ), n2.b ), bl * .92 ); rough = mix( mix( .62, .93, burn ), .34, bl * .8 ); ao = 1. - .5 * max( cut, fine ); sp = .35;
	} else if ( kind == 1 || kind == 2 ) {
		c = texture( tc, UV ).rgb * lift; c = c / ( 1. + c * .9 ) + .004;
		if ( dye > 0. ) {  // cloth that was photographed black: what these people wore, faded by months of rain and sun
			int q = int( who.x * 97. ) % 7; vec3 d = q == 0 ? vec3( .105, .108, .115 ) : q == 1 ? vec3( .060, .078, .115 ) : q == 2 ? vec3( .150, .118, .080 ) : q == 3 ? vec3( .095, .112, .078 ) : q == 4 ? vec3( .185, .172, .148 ) : q == 5 ? vec3( .140, .066, .056 ) : vec3( .070, .066, .064 ); float up = smoothstep( .52, .50, col.g ); vec3 legs = q % 3 == 0 ? vec3( .062, .074, .100 ) : q % 3 == 1 ? vec3( .105, .092, .072 ) : vec3( .070, .070, .072 );
			float weave = texture( crack, UV * 61. ).a; c = mix( c, mix( d, legs, up ) * ( .62 + .5 * weave + .35 * ( n2.a - .5 ) ), dye );
		} if ( bumped ) { vec2 b = texture( tn, UV ).xy * 2. - 1.; N = normalize( N * .9 + T * b.x - B * b.y ); } float th = texture( crack, UV * 23. ).a; c = pow( c, vec3( 1.08 ) ) * mix( vec3( 1. ), vec3( .62 + .5 * fract( who.x * 7.3 ), .62 + .5 * fract( who.x * 13.1 ), .62 + .5 * fract( who.x * 29.7 ) ), .55 );
		float l = dot( c, vec3( .33 ) ); c = mix( c, vec3( l ) * vec3( 1.04, 1., .93 ), .58 ) * ( .60 + .40 * n1.a ); float dirt = smoothstep( .30, .75, n1.r * .6 + n2.a * .4 + ( .45 - col.g ) * .5 ); c = mix( c, vec3( .052, .043, .032 ) * ( .7 + .6 * n2.g ), dirt * .72 );
		float tear = kind == 1 ? smoothstep( .60, .64, n1.g * .62 + n2.a * .30 + col.r * .30 + .10 * th * step( .4, n1.g ) ) : 0., rim = kind == 1 ? smoothstep( .54, .60, n1.g * .62 + n2.a * .30 + col.r * .30 ) * ( 1. - tear ) : 0.;  // rents: burnt skin lies behind them
		if ( tear > .01 ) { vec4 k = texture( crack, UV * 9. + sd ); vec3 a = mix( vec3( .15, .145, .14 ), vec3( .045 ), k.a ); a = mix( a, vec3( .012, .008, .007 ), k.b ); em = vec3( 1., .14, .02 ) * smoothstep( .5, 1., k.b ) * glow * 3.5 * tear; c = mix( c, a, tear ); N = normalize( N + ( T * ( k.x * 2. - 1. ) - B * ( k.y * 2. - 1. ) ) * tear ); ao = 1. - .45 * tear * ( 1. - smoothstep( .64, .72, n1.g * .62 + n2.a * .30 + col.r * .30 ) ); }
		c = mix( c, c * .28 + vec3( .008, .005, .003 ), rim ); float bl = smoothstep( .66, .80, n1.b * .6 + n2.r * .35 + who.z * .25 + ( .15 - abs( col.g - .72 ) ) * .9 ); c = mix( c, vec3( .034, .006, .004 ), bl * .88 * ( 1. - tear ) ); rough = mix( .93, .60, bl ); sp = .2;
	} else if ( kind == 3 ) {
		vec4 h = texture( tc, UV ); float thin = .45 + .5 * smoothstep( .3, .65, n1.a ); if ( h.a * thin < .34 ) discard; c = mix( vec3( dot( h.rgb, vec3( .33 ) ) ), h.rgb, .35 ) * .55 + vec3( .035, .034, .032 ) * n2.a; rough = .8; sp = .2;
	} else if ( col.b > .75 ) { c = mix( vec3( .32, .25, .13 ), vec3( .10, .035, .02 ), smoothstep( .3, .7, n2.a + col.r * .2 ) ); rough = .35; ao = .5; }
	else if ( col.b > .25 ) {  // eyes: boiled white, the fever behind them
		float a = col.r * 3.1416; c = mix( vec3( .52, .50, .45 ), vec3( .20, .035, .02 ), smoothstep( .45, 1.2, a + ( n2.a - .5 ) * .8 ) ); float pu = smoothstep( .30, .20, a ); c = mix( c, vec3( .62, .60, .55 ), smoothstep( .62, .50, a ) * .6 ); c = mix( c, vec3( .10, .02, .01 ), pu * .8 ); em = vec3( 1., .22, .03 ) * ( pu * 2.2 + smoothstep( .62, .3, a ) * .35 ) * glow; rough = .12; sp = .5;
	} else {  // crust: coal under ash
		float top = col.r, id = col.g; vec4 k = texture( crack, UV * 1.7 + id * 5. ); c = mix( vec3( .030, .027, .026 ), vec3( .24, .23, .22 ), smoothstep( .45, 1.05, top * .75 + k.a * .5 + ( n2.a - .5 ) * .3 ) ); c *= .65 + .6 * id; c = mix( c, vec3( .01 ), k.b * .7 ); N = normalize( N + ( T * ( k.x * 2. - 1. ) - B * ( k.y * 2. - 1. ) ) * .5 * smoothstep( 14., 4., dist ) );
		em = mix( vec3( 1., .08, .01 ), vec3( 1., .5, .12 ), smoothstep( .28, .02, top ) ) * smoothstep( .42, .05, top + ( id - .5 ) * .35 ) * glow * 4.; rough = .78; ao = mix( .35, 1., smoothstep( .0, .7, top ) ); sp = .4;
	}
	c = mix( c, c * vec3( .55, .50, .46 ), who.w * .5 ); c *= mix( 1., .60, wet ); rough = mix( rough, rough * .45, wet * .8 );
	ALBEDO = c * mix( 1., ao, .4 ); ROUGHNESS = clamp( rough, .08, 1. ); SPECULAR = sp; NORMAL = N; AO = ao; AO_LIGHT_AFFECT = .35; EMISSION = em; spec_ = SPECULAR; skyl = sunlit( wp ); TOWN_AIR
}
