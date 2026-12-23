shader_type spatial;
render_mode cull_back;
#include "body.gdshaderinc"
// an eye: white with blood in it, a clear dome that bends the look down to the iris lying below it, a hollow iris that lights up opposite the sun
uniform vec3 iris = vec3( 1. ); instance uniform vec4 gaze = vec4( 0. ); // to his left, up (radians) ; how wide the pupil ; tears
uniform vec4 per_l = vec4( 17.9, -2.6, -2.4, -18.3 ); uniform vec4 per_r = vec4( 18., 2.4, 2.3, -18.4 ); // texture per metre: along x, along y
uniform sampler2D tc : source_color, filter_linear_mipmap_anisotropic;
const vec3 A = vec3( .705, .295, .114 ); const vec3 B = vec3( .293, .702, .114 );  // where the two irises lie in the picture, and how wide
varying vec3 bowl; varying float isl;
varying float skyl;
void vertex() { wp = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; }
void fragment() {
	bool isA = distance( UV, A.xy ) < distance( UV, B.xy ); vec3 k = isA ? A : B; vec4 per = isA ? per_r : per_l; vec2 mv = ( per.xy * sin( gaze.x ) + per.zw * sin( gaze.y ) ) * .0125; vec2 d = ( UV - mv - k.xy ) / k.z; float r = length( d ); vec3 N = normalize( NORMAL ), p1 = dFdx( VERTEX ), p2 = dFdy( VERTEX ), q1 = cross( p2, N ), q2 = cross( N, p1 ); vec2 a = dFdx( UV ), b = dFdy( UV ); float det = dot( p1, q1 ); det = abs( det ) < 1e-14 ? 1e-14 : det; vec3 gu = ( q1 * a.x + q2 * b.x ) / det, gv = ( q1 * a.y + q2 * b.y ) / det;
	vec3 tu = normalize( gu ), tv = normalize( gv ), out_ = r > .001 ? ( tu * d.x + tv * d.y ) / r : vec3( 0. ); float dome = clamp( 1. - r * r, 0., 1. ), rad = k.z / max( length( gu ), 1e-3 );  // the iris in metres
	vec3 C = normalize( N + out_ * r * .42 * smoothstep( 1.12, .92, r ) ), t = refract( -VIEW, C, 1. / 1.336 ); float fall = max( -dot( t, N ), .35 ); vec3 go = ( t + N * dot( -t, N ) ) / fall * rad * .52 * dome; vec2 uv = UV - mv + vec2( dot( gu, go ), dot( gv, go ) );
	{ vec2 q = uv - k.xy; float rr = length( q ) / k.z, pp = .30, np = clamp( pp * ( 1. + gaze.z ), .16, .55 ); if ( rr < 1. ) { float t = rr < np ? rr / np * pp : pp + ( rr - np ) / ( 1. - np ) * ( 1. - pp ); uv = k.xy + q * ( t / max( rr, 1e-3 ) ); } } vec3 c = texture( tc, uv ).rgb; float in_ = smoothstep( 1.06, .94, r ), edge = smoothstep( .74, 1., r ) * smoothstep( 1.18, 1.0, r ); c *= mix( vec3( 1. ), vec3( .34, .30, .30 ), edge * .8 ); c *= mix( vec3( 1. ), iris, in_ ); c = mix( c, c * vec3( 1.02, .90, .86 ), ( 1. - in_ ) * smoothstep( 1.2, 2.2, r ) );
	float up = ( INV_VIEW_MATRIX * vec4( N, 0. ) ).y, lid = smoothstep( .75, .05, up ); ALBEDO = c * mix( .56, .66, in_ ) * mix( .3, 1., lid ); bowl = normalize( N - out_ * r * .85 * in_ ); isl = in_;
	NORMAL = C; ROUGHNESS = mix( .045, .02, gaze.w ); SPECULAR = .5; AO = mix( .4, 1., lid ); AO_LIGHT_AFFECT = .5; skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); TOWN_AIR
}
void light() {
	float nl = clamp( ( dot( bowl, LIGHT ) + .18 * ( 1. - isl ) ) / ( 1. + .18 * ( 1. - isl ) ), 0., 1. ), glow = isl * pow( clamp( dot( bowl, LIGHT ), 0., 1. ), 3. ) * .7; DIFFUSE_LIGHT += ( LIGHT_COLOR * ( LIGHT_IS_DIRECTIONAL ? skyl : 1. ) ) * ATTENUATION * ( nl + glow ) / 3.14159;
	vec3 H = normalize( LIGHT + VIEW ); float nh = clamp( dot( NORMAL, H ), 0., 1. ), a2 = 1.6e-3, q = nh * nh * ( a2 - 1. ) + 1., f = .03 + .97 * pow( 1. - clamp( dot( LIGHT, H ), 0., 1. ), 5. ); SPECULAR_LIGHT += ( LIGHT_COLOR * ( LIGHT_IS_DIRECTIONAL ? skyl : 1. ) ) * ATTENUATION * SPECULAR_AMOUNT * min( a2 / ( 3.14159 * q * q ), 260. ) * f * clamp( dot( NORMAL, LIGHT ) * 4., 0., 1. ) * .25;
}
