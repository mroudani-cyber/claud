shader_type sky;
render_mode use_quarter_res_pass;
#include "heaven.gdshaderinc"
// The whole sky: clear air, sun, moon and stars, and the clouds in front of them, moved on by the wind since they were drawn
uniform sampler2D dome_a : filter_linear, repeat_enable, hint_default_transparent; uniform sampler2D dome_b : filter_linear, repeat_enable, hint_default_transparent; uniform sampler3D fine : filter_linear_mipmap, repeat_enable; uniform sampler3D shape : filter_linear_mipmap, repeat_enable;
uniform vec3 disc = vec3( 0. ); uniform vec3 haze = vec3( .5, .6, .7 ); uniform float haze_amt = .2; uniform float stars = 0.; uniform float turned = 0.; uniform float base = 900.; uniform float broken = 0.;
global uniform highp vec4 sky_a; global uniform highp vec4 sky_b;  // how far the clouds have moved since each picture: x, height, z; sky_a.w how far from the older to the newer
global uniform vec4 bolt;    // where the lightning is, how bright
const float R = 2.4e6;
vec3 where( vec3 d ) { float dh = max( base + 220. - 20., 60. ), c = 2. * R * dh + dh * dh, s = max( d.y, 0. ); return d * min( c / ( R * s + sqrt( R * R * s * s + c ) ), 60000. ); }
vec4 look( sampler2D m, vec3 d ) { float e = pow( asin( clamp( d.y, 0., 1. ) ) / 1.5707963, .55 ); vec2 px = vec2( textureSize( m, 0 ) ); return textureLod( m, vec2( atan( d.z, d.x ) / TAU, clamp( e, 1.5 / px.y, 1. - .5 / px.y ) ), 0. ); }
vec4 clouds( vec3 d ) { if ( d.y < -.02 ) return vec4( 0. ); vec3 p = where( d ); return mix( look( dome_a, normalize( p - sky_a.xyz ) ), look( dome_b, normalize( p - sky_b.xyz ) ), sky_a.w ); }
float h31( vec3 p ) { p = fract( p * vec3( .1031, .1030, .0973 ) ); p += dot( p, p.yzx + 33.33 ); return fract( ( p.x + p.y ) * p.z ); }
vec3 night_sky( vec3 d ) {
	float a = turned * TAU, c = cos( a ), s = sin( a ); vec3 ax = normalize( vec3( 0., .55, -.83 ) ); d = d * c + cross( ax, d ) * s + ax * dot( ax, d ) * ( 1. - c ); vec3 o = vec3( 0. );
	for ( int k = 0; k < 3; k++ ) { float f = k == 0 ? 46. : k == 1 ? 92. : 170.; vec3 q = d * f, i = floor( q ); float h = h31( i + float( k ) * 17. ); if ( h > .82 ) { vec3 r = vec3( h31( i + 3.1 ), h31( i + 7.7 ), h31( i + 13.3 ) ), at = normalize( i + .2 + r * .6 ); float l = 1. - dot( d, at ), m = pow( fract( h * 91.7 ), k == 0 ? 7. : 4. ); vec3 t = mix( vec3( 1., .72, .48 ), vec3( .62, .78, 1.3 ), r.x ); o += mix( vec3( 1. ), t, .6 ) * m * exp( -l * ( k == 0 ? 2.6e6 : 4.2e6 ) ) * ( k == 0 ? 3.2 : k == 1 ? 1.5 : .8 ); } }
	vec3 g = normalize( vec3( .62, .38, .68 ) ); float b = dot( d, g ), band = exp( -b * b * 13. ), n = textureLod( shape, d * .42 + .2, 0. ).r, m = textureLod( fine, d * 1.3, 0. ).r, dark = smoothstep( .45, .8, textureLod( shape, d * .9 + .6, 0. ).r ) * exp( -b * b * 90. ); o += vec3( .055, .060, .082 ) * band * ( .25 + n * n * 1.5 ) * ( .6 + m * .8 ) * ( 1. - dark * .85 ); return o;
}
void sky() {
	vec3 d = EYEDIR;
	if ( AT_QUARTER_RES_PASS ) {  // shafts of light: how clear the way is between here and the sun
		float r = 1.; if ( broken > .02 && ! AT_CUBEMAP_PASS ) { r = 0.; for ( int i = 0; i < 12; i++ ) { vec3 q = normalize( mix( vec3( d.x, max( d.y, 0. ), d.z ), sol.xyz, ( float( i ) + .5 ) / 12. * .92 ) ); r += 1. - clouds( q ).a; } r /= 12.; } COLOR = vec3( r ); ALPHA = 1.;
	} else {
	vec3 u = vec3( d.x, max( d.y, 0. ), d.z ); vec3 c = heaven( normalize( u ) ); float s = dot( d, sol.xyz ), over = 1., m = dot( d, luna.xyz ); vec4 k = clouds( d ); vec3 low = haze * exp( -max( d.y, 0. ) * 14. ) * haze_amt; c = mix( c, haze, exp( -max( d.y, 0. ) * 14. ) * haze_amt );
	if ( stars > .01 && ! AT_CUBEMAP_PASS && d.y > -.01 ) { c += night_sky( d ) * stars * smoothstep( .0, .22, d.y ); if ( m > .9 ) { vec3 X = normalize( cross( luna.xyz, vec3( 0., 1., 0. ) ) ), Y = cross( X, luna.xyz ); vec2 q = vec2( dot( d, X ), dot( d, Y ) ) / .0125; float l = length( q ), face = smoothstep( 1., .965, l ); vec3 b = vec3( q, sqrt( max( 1. - l * l, 0. ) ) ); float sea_ = textureLod( shape, b * .21 + .3, 1. ).r, pit = textureLod( fine, b * .55, 0. ).r; c = mix( c, vec3( 2.1, 2.05, 1.95 ) * mix( .42, 1., smoothstep( .25, .7, sea_ ) ) * ( .72 + pit * .5 ) * mix( .7, 1., b.z ), face * stars ); c += vec3( .55, .65, .85 ) * stars * ( pow( max( m, 0. ), 2600. ) * .5 + pow( max( m, 0. ), 220. ) * .07 ); } }
	if ( ! AT_CUBEMAP_PASS ) c += disc * ( smoothstep( .99987, .99994, s ) * 70. + pow( max( s, 0. ), 1400. ) * 2.2 + pow( max( s, 0. ), 90. ) * .10 ); else c += disc * pow( max( s, 0. ), 60. ) * .08;
	if ( k.a > .001 ) {  // sharpen the edges: the dome holds the shape, this the last curl
		float a = k.a; if ( ! AT_CUBEMAP_PASS ) { vec3 p = where( d ) - sky_b.xyz; float l = length( p ), n = textureLod( fine, p / 330., max( log2( l * .0009 / 5. ), 0. ) ).r * .6 + textureLod( fine, p / 97., max( log2( l * .0009 / 1.5 ), 0. ) ).r * .4 - .5; a = clamp( a + n * 1.5 * a * ( 1. - a ) * exp( -l / 22000. ), 0., 1. ); } vec3 kc = k.rgb * a / k.a; float fl = 0.; if ( bolt.w > .001 ) { vec3 to = normalize( bolt.xyz ); fl = bolt.w * ( .10 + 1.6 * exp( -( 1. - dot( d, to ) ) * 26. ) ); kc += vec3( .72, .80, 1. ) * fl * a * ( .35 + dot( kc, vec3( .5 ) ) ); }
		c = c * ( 1. - a ) + kc;
	}
	if ( broken > .02 && ! AT_CUBEMAP_PASS ) { float r = QUARTER_RES_COLOR.r; c += disc * pow( max( s, 0. ), 5. ) * ( r * r - .25 ) * .16 * broken * smoothstep( -.05, .05, d.y ); }
	if ( d.y < 0. ) c = mix( c, haze * .62, smoothstep( 0., -.07, d.y ) );
	COLOR = max( c, vec3( 0. ) );
	}
}
