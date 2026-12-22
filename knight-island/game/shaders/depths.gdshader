shader_type spatial;
render_mode unshaded, depth_draw_never, depth_test_disabled, cull_disabled, blend_mix, shadows_disabled, fog_disabled;
#include "land.gdshaderinc"
// Under the surface: the farther, the less is left of a thing's colour; light comes down in moving shafts; grit hangs in the water.
uniform highp sampler2D depth_tex : hint_depth_texture, repeat_disable, filter_nearest;
uniform float level = 0.; uniform float fresh = 0.; uniform int marches = 10;
void vertex() { POSITION = vec4( VERTEX.xy * 2., 1., 1. ); }
float ph( float c, float g ) { return ( 1. - g * g ) / pow( 1. + g * g - 2. * g * c, 1.5 ); }
void fragment() {
	highp float dz = texture( depth_tex, SCREEN_UV ).r; vec4 v = INV_PROJECTION_MATRIX * vec4( SCREEN_UV * 2. - 1., max( dz, 1e-7 ), 1. ); vec3 q = v.xyz / v.w; vec3 dir = normalize( ( INV_VIEW_MATRIX * vec4( normalize( q ), 0. ) ).xyz ); highp vec3 eye = CAMERA_POSITION_WORLD; float d = length( q );
	if ( dir.y > .001 ) d = min( d, max( level - eye.y, .02 ) / dir.y ); d = min( d, 120. ); float under = max( level - eye.y, 0. ), sun = clamp( sun_color.a * max( sun_dir.y, 0. ) * 1.6, 0., 1.2 );
	float dens = mix( .085, .16, fresh ), a = 1. - exp( -d * dens ), mid = max( under - dir.y * min( d, 6. ) * .5, 0. );
	vec3 near_c = mix( vec3( .050, .235, .245 ), vec3( .085, .135, .055 ), fresh ), far_c = mix( vec3( .010, .085, .125 ), vec3( .022, .050, .026 ), fresh ); vec3 c = mix( near_c, far_c, clamp( 1. - exp( -d * .05 ) + mid * .035, 0., 1. ) ) * ( .22 * daylight + .85 * sun ) * mix( 1., 1.55, smoothstep( -.2, 1., dir.y ) ) * exp( -mid * mix( .045, .10, fresh ) );
	float shaft = 0.; if ( sun > .03 && marches > 0 ) {
		float L = min( d, 13. ), jit = fract( 52.9829 * fract( dot( FRAGCOORD.xy, vec2( .06711056, .00583715 ) ) ) ); vec3 s = normalize( vec3( sun_dir.x * .75, max( sun_dir.y, .35 ), sun_dir.z * .75 ) );
		for ( int i = 0; i < marches; i++ ) { float t = L * ( float( i ) + jit ) / float( marches ); highp vec3 p = eye + dir * t; float dep = level - p.y; if ( dep <= .02 ) continue; highp vec2 o = p.xz + s.xz / s.y * dep; float w = -textureLod( wave_b, vec3( tile_uv( o, 1 ), 1. ), .5 ).a * .9 - textureLod( wave_b, vec3( tile_uv( o, 2 ), 2. ), 1.6 ).a * 1.3, n = textureLod( noise_map, o * .045 + wtime * .006, 0. ).b; shaft += pow( smoothstep( .15, .95, w * .8 + n * .75 ), 2. ) * exp( -dep * .16 - t * .10 ); }
		shaft *= L / float( marches ) * ph( dot( dir, s ), .38 ) * .020 * sun; }
	float grit = 0.; for ( int k = 0; k < 3; k++ ) { float R = 1.1 + float( k ) * 1.3; if ( R > d ) break; highp vec3 p = eye + dir * R + vec3( wtime * .05, wtime * .02, 0. ); vec3 g = p * ( 7. - float( k ) * 1.5 ), id = floor( g ), f = fract( g ) - .5; vec2 h = hash2( id.xz + id.y * 7.3 ); float l = length( f - vec3( h - .5, h.x * h.y - .3 ) * .6 ); grit += smoothstep( .055, .0, l ) * step( .62, h.y ) * ( .5 - float( k ) * .12 ); }
	ALBEDO = ( c * a + sun_color.rgb * vec3( .55, .95, .90 ) * shaft + vec3( .5, .6, .55 ) * grit * ( .06 + .30 * sun ) ) / max( a + .001, .02 ); ALPHA = clamp( a + .001, .02, 1. );
}
