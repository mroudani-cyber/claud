shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
#include "land.gdshaderinc"
// ivy leaves on walls, lily pads, lily petals: thousands of small shapes, each its own shade
uniform int kind = 0; varying float seed; varying vec3 lp;
void vertex() {
	seed = hash1( MODEL_MATRIX[ 3 ].xz * 7.3 + MODEL_MATRIX[ 3 ].y * 3.1 ); lp = VERTEX; highp vec3 root = MODEL_MATRIX[ 3 ].xyz; float d = distance( root, CAMERA_POSITION_WORLD );
	if ( d > 110. || ( d > 45. && fract( seed * 5.7 ) > 1.6 - d / 70. ) ) VERTEX = vec3( 0. ); else { highp vec3 w = ( MODEL_MATRIX * vec4( VERTEX * ( d > 45. ? 1. + ( d - 45. ) / 50. : 1. ), 1. ) ).xyz; float v = wind.z;
	if ( kind == 0 ) w += normalize( vec3( wind.x, .3, wind.y ) ) * sin( TIME * ( 5. + v * .5 ) + seed * 40. ) * min( .004 + v * .0022, .04 ) * ( .4 + gust( root.xz ) ) * length( VERTEX.xz ) * 2.;
	else { w.y += textureLod( wave_a, vec3( tile_uv( root.xz, 1 ), 1. ), 0. ).y * swell.x + textureLod( wave_a, vec3( tile_uv( w.xz, 2 ), 2. ), 3. ).y * swell.y; vec2 q = ( root.xz - ripple_rect.xy ) / ripple_rect.z; if ( all( greaterThan( q, vec2( 0. ) ) ) && all( lessThan( q, vec2( 1. ) ) ) ) { vec4 r = textureLod( ripple_map, q, 0. ); w.y += r.r + dot( w.xz - root.xz, r.yz ) * .5; } w.y += .012; }
	VERTEX = ( inverse( MODEL_MATRIX ) * vec4( w, 1. ) ).xyz; }
}
void fragment() {
	vec3 c; float r = .5, vein = 0.; if ( kind == 0 ) { c = mix( vec3( .022, .050, .012 ), vec3( .085, .135, .030 ), seed ); if ( seed > .93 ) c = vec3( .22, .13, .03 ); vein = smoothstep( .03, .0, abs( lp.x ) ) + smoothstep( .025, .0, abs( abs( lp.x ) - ( lp.z + .5 ) * .6 ) ) * .6; c = mix( c, c * 1.9, vein * .4 ); r = .38; }
	else if ( kind == 1 ) { float a = atan( lp.z, lp.x ), l = length( lp.xz ) * 2.; c = mix( vec3( .035, .085, .020 ), vec3( .10, .16, .035 ), seed ); c = mix( c, c * 1.5, smoothstep( .93, 1., abs( sin( a * 9. ) ) ) * ( 1. - l * .5 ) * .6 ); c = mix( c, vec3( .16, .09, .03 ), smoothstep( .86, 1.02, l ) * .5 + step( .92, seed ) * .5 ); r = .5; }
	else { float l = clamp( length( lp ) * 2.2, 0., 1. ); c = mix( vec3( .80, .55, .12 ), mix( vec3( .62, .60, .57 ), vec3( .62, .34, .43 ), step( .6, seed ) ), smoothstep( .10, .42, l ) ); r = .5; }
	if ( ! FRONT_FACING ) c = mix( c, c * 1.3 + .02, kind == 2 ? 0. : .5 ); ALBEDO = c * mix( 1., .75, wet * float( kind == 0 ) ); ROUGHNESS = mix( r, .15, wet ); SPECULAR = kind == 1 ? .18 : .45; BACKLIGHT = c * vec3( .8, .9, .3 ) * ( kind == 2 ? .35 : .5 );
}
