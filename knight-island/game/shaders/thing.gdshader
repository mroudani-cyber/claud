shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
#include "land.gdshaderinc"
// Cars, signs, crates, steel and stone of the streets, and what twenty years did to them: rust from the edges and hollows, chalked paint, dust and moss on what looks up, mud splashed from the road, leaves, blind and broken panes.
// colour's fourth channel: 0 paint that takes the car's own colour, .5 anything, 1 glass; the slopes' fourth: how open, above .5 bare metal. own: chance, broken, paint, age
uniform sampler2DArray tc : source_color, filter_linear_mipmap_anisotropic, repeat_disable; uniform sampler2DArray tn : filter_linear_mipmap_anisotropic, repeat_disable; uniform float layer; uniform float car; uniform float soft; uniform float tall = 1.; uniform float full = 1.; uniform float tarp = 0.;
instance uniform vec4 own = vec4( -1. ); varying flat vec4 ow; varying highp vec3 wp; varying vec3 op; varying vec3 on;
#include "sunlight.gdshaderinc"
void slopes( vec3 P, vec2 uv, vec3 N, out vec3 gu, out vec3 gv ) { vec3 p1 = dFdx( P ), p2 = dFdy( P ), q1 = cross( p2, N ), q2 = cross( N, p1 ); vec2 a = dFdx( uv ), b = dFdy( uv ); float d = dot( p1, q1 ); d = abs( d ) < 1e-12 ? 1e-12 : d; gu = ( q1 * a.x + q2 * b.x ) / d; gv = ( q1 * a.y + q2 * b.y ) / d; }
void vertex() { ow = own.x < 0. ? INSTANCE_CUSTOM : own; wp = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; op = VERTEX * length( MODEL_MATRIX[ 1 ].xyz ); on = NORMAL; }
vec3 coat( float h ) { int i = int( h * 11. ); return i == 0 ? vec3( .66, .65, .62 ) : i == 1 ? vec3( .40, .41, .42 ) : i == 2 ? vec3( .15, .155, .16 ) : i == 3 ? vec3( .020, .020, .022 ) : i == 4 ? vec3( .028, .055, .15 ) : i == 5 ? vec3( .27, .022, .018 ) : i == 6 ? vec3( .030, .085, .050 ) : i == 7 ? vec3( .42, .34, .23 ) : i == 8 ? vec3( .085, .25, .24 ) : i == 9 ? vec3( .11, .16, .26 ) : vec3( .11, .025, .028 ); }
vec3 sheet( float h ) { int i = int( h * 5. ); return i == 0 ? vec3( .34, .345, .34 ) : i == 1 ? vec3( .070, .150, .270 ) : i == 2 ? vec3( .30, .245, .165 ) : i == 3 ? vec3( .105, .125, .070 ) : vec3( .215, .225, .235 ); }
float folds( vec3 p, float side, float lowr, float s ) {  // cloth pulled over a car: gathered pleats that open toward the hem, slack creases on top
	float u = side > .5 ? p.z : p.x, w = texture( noise_map, vec2( u * .21 + s, p.y * .05 + s ) ).a - .5, v = u * 5.2 + w * 9.; float pl = pow( .5 + .5 * sin( v ), 2.2 ) + .45 * pow( .5 + .5 * sin( v * 2.3 + 1.7 ), 3. ); vec2 d = p.xz * mat2( vec2( .8, .6 ), vec2( -.6, .8 ) );
	float cr = abs( texture( noise_map, d * vec2( .34, .11 ) + s ).a - .5 ) + .6 * abs( texture( noise_map, d.yx * vec2( .55, .17 ) + s * 1.3 ).a - .5 ); return mix( ( .5 - cr ) * .030, pl * ( .010 + .030 * lowr ), step( 0., side ) );
}
#define FO( o ) mix( folds( op + ( o ), sd2, lr, sd ), folds( op + ( o ), -1., lr, sd ), flat_ )
vec4 cellular( vec2 p ) { vec2 i = floor( p ), f = fract( p ); float a = 9., b = 9.; vec2 id = i; for ( int y = -1; y <= 1; y++ ) for ( int x = -1; x <= 1; x++ ) { vec2 o = vec2( float( x ), float( y ) ), h = hash2( i + o ); float d = length( o + h - f ); if ( d < a ) { b = a; a = d; id = i + o; } else if ( d < b ) b = d; } return vec4( a, b, id ); }
void fragment() {
	vec4 t = texture( tc, vec3( UV, layer ) ), n = texture( tn, vec3( UV, layer ) ); vec3 G = normalize( NORMAL ), gu, gv; slopes( VERTEX, UV, G, gu, gv ); float dist = length( VERTEX ), age = ow.w, sd = ow.x * 61.;
	float glass = smoothstep( .72, .90, t.a ), paint = smoothstep( .28, .10, t.a ), metal = step( .5, n.a ), open = clamp( n.a > .5 ? ( n.a - .56 ) / .44 : n.a / .44, 0., 1. ), rough = n.b; vec3 c = t.rgb; vec2 b = n.xy * 2. - 1.;
	vec3 N = normalize( G * sqrt( max( 1. - dot( b, b ), .05 ) ) + normalize( gu + 1e-6 ) * b.x - normalize( gv + 1e-6 ) * b.y ), W = ( INV_VIEW_MATRIX * vec4( N, 0. ) ).xyz; if ( dot( N, VIEW ) < 0. ) N = normalize( N - VIEW * dot( N, VIEW ) * 1.02 );
	c = mix( c, coat( fract( ow.z * .999 ) ) * t.g / .265, paint );
	if ( tarp > .5 ) {
		vec3 e = abs( on ); float flat_ = smoothstep( .45, .85, e.y ), lr = 1. - clamp( op.y / max( tall, .3 ), 0., 1. ), sd2 = e.x > e.z ? 1. : 0.; 
		float h = FO( vec3( 0. ) ), ee = .006 + .0016 * dist; vec3 go_ = ( vec3( FO( vec3( ee, 0., 0. ) ), FO( vec3( 0., ee, 0. ) ), FO( vec3( 0., 0., ee ) ) ) - h ) / ee; go_ -= on * dot( go_, on ); vec3 gr = ( VIEW_MATRIX * vec4( mat3( MODEL_MATRIX ) * go_ / length( MODEL_MATRIX[ 1 ].xyz ), 0. ) ).xyz; gr *= min( 1., 1.3 / max( length( gr ), 1e-4 ) ); N = normalize( N - gr * smoothstep( 40., 14., dist ) ); W = ( INV_VIEW_MATRIX * vec4( N, 0. ) ).xyz;
		c = sheet( fract( ow.z * 7.13 ) ) * clamp( dot( t.rgb, vec3( .333 ) ) / .055, .55, 1.35 ) * ( .72 + 9. * h ); paint = 0.; metal = 0.; rough = .74; vec2 th = fract( ( e.y > .6 ? op.xz : vec2( e.x > e.z ? op.z : op.x, op.y ) ) * 260. ); c *= 1. - .10 * step( .5, abs( th.x - th.y ) ) * smoothstep( 1.4, .5, dist );
		float st = min( abs( op.z - .95 ), abs( op.z + .85 ) ), band = smoothstep( .027, .022, st ); c = mix( c, vec3( .035, .032, .026 ) * ( 1. + .5 * step( .5, fract( op.y * 90. + op.x * 90. ) ) ), band ); open *= mix( 1., .45, smoothstep( .06, .025, st ) * ( 1. - band ) );
	}
	vec3 a = abs( on ); vec2 q = a.y > a.x && a.y > a.z ? op.xz : a.x > a.z ? op.zy : op.xy; vec4 m1 = texture( noise_map, q * .13 + sd ), m2 = texture( noise_map, q * .9 + sd * 1.7 ), m3 = texture( noise_map, vec2( q.x * 1.9, q.y * .11 ) + sd ); float fine = m2.a * .6 + texture( noise_map, q * 4.1 + sd ).a * .4, up = W.y, low = clamp( op.y / max( tall, .3 ), 0., 1. ), iron = ( 1. - max( soft, tarp ) ) * mix( 1., max( smoothstep( .016, .034, dot( t.rgb, vec3( .333 ) ) ), max( paint, metal ) ), car );  // rubber does not rust
	// panes
	float shard = 1., crack = 0.; bool hole = false;
	if ( glass > .5 ) {
		float gone = hash1( floor( op.zy * vec2( .9, .55 ) + sd ) + floor( op.x * 1.4 ) * 7. ); bool hit = ow.y > .5 || gone < .55 * age * car; 
		if ( hit && full > .5 ) { vec4 k = cellular( q * 13. + sd ); hole = hash1( k.zw + sd ) < .72 && fine > .30; crack = smoothstep( .10, .02, k.y - k.x ) * smoothstep( 25., 8., dist ); }
		float film = clamp( .30 + .55 * age + ( fine - .5 ) * .7 + ( m3.a - .5 ) * .9 + max( up, 0. ) * .35, 0., .93 ); vec3 dirt = mix( vec3( .060, .054, .044 ), vec3( .125, .112, .092 ), m2.r );
		c = mix( vec3( .010, .012, .013 ), dirt, film ); c = mix( c, vec3( .30, .34, .33 ), crack * .7 ); rough = mix( .05, .62, film ); metal = 0.; if ( hole ) { c = vec3( .004 ); rough = .95; }
	} else {
		// paint goes chalky, then the iron comes through
		float l = dot( c, vec3( .2126, .7152, .0722 ) ); c = mix( c, vec3( l ) * 1.12 + .012, .34 * age * ( 1. - metal ) ); rough = mix( rough, max( rough, .55 + .25 * fine ), age * .85 * iron ); c *= .80 + .32 * m1.a;
		float rs = ( m1.b * .55 + fine * .55 + ( 1. - open ) * .30 + ( 1. - low ) * .12 + max( up, 0. ) * .06 + ( m3.a - .5 ) * .18 ) * iron, lim = 1.04 - .46 * age - .12 * metal, k = smoothstep( lim, lim + .05, rs ), rim = smoothstep( lim - .07, lim, rs ) * ( 1. - k );
		vec3 ru = mix( vec3( .150, .050, .018 ), vec3( .045, .019, .012 ), smoothstep( .3, .7, m2.b ) ); ru = mix( ru, vec3( .235, .095, .028 ), smoothstep( .62, .80, fine ) ); c = mix( c, ru, k ); c = mix( c, c * vec3( .75, .50, .36 ) + vec3( .030, .010, .002 ), rim * .8 ); rough = mix( rough, .90, k ); metal *= 1. - k; N = normalize( N + ( normalize( gu + 1e-6 ) * ( m2.r - .5 ) + normalize( gv + 1e-6 ) * ( fine - .5 ) ) * k * .45 );
		float run = smoothstep( .60, .74, m3.a ) * ( 1. - abs( up ) ) * age; c = mix( c, c * vec3( .52, .40, .31 ), run * .6 );  // what the rain washed down
	}
	if ( ! hole ) {
		float lie = smoothstep( .35, .95, up ), dust = clamp( lie * ( .35 + .75 * m1.r ) * ( .30 + .75 * age ) + ( 1. - open ) * .22 * age, 0., .92 ) * ( 1. - .5 * wet ); vec3 du = mix( vec3( .120, .104, .082 ), vec3( .070, .060, .046 ), m2.g ); c = mix( c, du, dust * ( .55 + .45 * fine ) ); rough = mix( rough, .93, dust ); metal *= 1. - dust;
		float mud = smoothstep( .62, .02, op.y + ( m2.b - .5 ) * .5 + ( fine - .5 ) * .25 ) * ( .35 + .5 * age ) * ( 1. - lie * .6 ) * mix( .45, 1., car ); c = mix( c, vec3( .056, .044, .031 ), mud ); rough = mix( rough, .88 - .45 * wet, mud ); metal *= 1. - mud;
		float mo = smoothstep( .54, .68, m1.g * .55 + fine * .35 + lie * .26 + ( 1. - open ) * .16 + ( age - .75 ) * .5 ) * smoothstep( -.1, .5, up ) * step( .30, age ); c = mix( c, mix( vec3( .022, .040, .010 ), vec3( .062, .088, .022 ), fine ), mo * .9 ); rough = mix( rough, .96, mo ); metal *= 1. - mo; N = normalize( N + ( normalize( gu + 1e-6 ) * ( fine - .5 ) + normalize( gv + 1e-6 ) * ( m2.a - .5 ) ) * mo * .8 );
		if ( full > .5 && lie > .1 && dist < 22. ) for ( int i = 0; i < 2; i++ ) {  // leaves that settled
			vec2 g = op.xz * ( 9. + 3. * float( i ) ) + sd + float( i ) * 3.7, id = floor( g ), h = hash2( id + sd ), f = fract( g ) - .5 - ( h - .5 ) * .5; float an = h.x * 6.28, cs = cos( an ), sn = sin( an ); f = vec2( cs * f.x - sn * f.y, sn * f.x + cs * f.y ); float r = abs( f.y ) / ( .16 * ( 1. - 4.6 * f.x * f.x ) + 1e-3 ), on_ = step( abs( f.x ), .46 ) * step( r, 1. ) * step( h.y, .16 + .55 * smoothstep( .45, .75, m1.a ) * age ) * lie;
			if ( on_ > .5 ) { c = mix( mix( vec3( .20, .085, .022 ), vec3( .085, .045, .020 ), hash1( id ) ), vec3( .24, .17, .035 ), step( .8, h.x ) ) * ( .7 + .5 * smoothstep( .0, .2, abs( f.y ) * 9. ) ); rough = .8; metal = 0.; N = normalize( mix( N, G, .7 ) + normalize( gu + 1e-6 ) * f.y * 1.5 ); }
		}
		c *= mix( 1., .62, wet * ( 1. - metal ) * ( 1. - glass ) ); rough = mix( rough, max( rough * .35, .08 ), wet * .75 );
	}
	ALBEDO = c * mix( 1., open, .35 ); METALLIC = metal; ROUGHNESS = clamp( rough, .04, 1. ); SPECULAR = hole ? .05 : soft > .5 ? .28 : .5; NORMAL = N; AO = open * mix( .55, 1., smoothstep( .0, .35, op.y + step( .5, soft ) ) ); AO_LIGHT_AFFECT = .3; spec_ = SPECULAR; skyl = sunlit( wp ); TOWN_AIR
}
