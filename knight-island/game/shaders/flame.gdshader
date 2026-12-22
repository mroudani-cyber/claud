shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded, shadows_disabled;
#include "land.gdshaderinc"
// a tongue of fire: noise rising through a pointed shape, white-yellow at the root, red at the tip
uniform float power = 1.; varying float seed;
void vertex() { highp vec3 o = MODEL_MATRIX[ 3 ].xyz; seed = hash1( o.xz * 3.1 + o.y ); float s = length( MODEL_MATRIX[ 1 ].xyz ); vec3 r = normalize( cross( vec3( 0., 1., 0. ), CAMERA_POSITION_WORLD - o ) ); vec2 q = VERTEX.xy; float b = q.y * q.y; highp vec3 w = o + ( r * q.x + vec3( 0., q.y, 0. ) + vec3( wind.x, 0., wind.y ) * b * min( wind.z * .06, .8 ) ) * s; VERTEX = ( inverse( MODEL_MATRIX ) * vec4( w, 1. ) ).xyz; }
void fragment() {
	vec2 q = vec2( UV.x * 2. - 1., 1. - UV.y ); float t = TIME * ( 1.35 + seed * .4 ), n = texture( noise_map, vec2( q.x * .16 + seed, q.y * .20 - t * .42 ) ).r * .6 + texture( noise_map, vec2( q.x * .37 - seed, q.y * .40 - t * .75 ) ).g * .4; q.x += ( n - .5 ) * .75 * q.y; float body = 1. - smoothstep( .15, .95, abs( q.x ) / ( 1.02 - q.y ) ), f = body * ( 1. - q.y ) * 1.55 * ( .35 + n * 1.15 ) * smoothstep( 0., .10, q.y + .03 );
	f = smoothstep( .28, 1.0, f ); vec3 c = mix( vec3( .9, .10, .01 ), vec3( 1., .42, .06 ), smoothstep( .05, .45, f ) ); c = mix( c, vec3( 1., .86, .45 ), smoothstep( .5, 1., f ) ); ALBEDO = c * f * 3.4 * power; ALPHA = 1.;
}
