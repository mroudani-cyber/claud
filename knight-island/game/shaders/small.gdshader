shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
#include "land.gdshaderinc"
// ivy leaves on walls, lily pads, lily petals: thousands of small shapes, each its own shade
uniform int kind = 0; varying float seed; varying vec3 lp; varying vec3 vx; varying vec3 vz;
// an ivy leaf round the point where its stalk joins: five lobes, a vein down each, small ones branching off; x: inside > 0, y: height of the skin, z: vein
vec3 ivy( vec2 p, float s ) {
	vec2 q = vec2( p.x * ( 1. + ( s - .5 ) * .3 ), .24 - p.y ); float r = length( q ), t = atan( q.x, q.y ), a = abs( t ); float R = .27 + .60 * exp( - pow( a / .34, 2. ) ) + .36 * exp( - pow( ( a - 1.08 ) / .33, 2. ) ) + .13 * exp( - pow( ( a - 2.15 ) / .42, 2. ) ) - .13 * smoothstep( 2.7, 3.14, a );
	float c = a < .54 ? 0. : a < 1.62 ? 1.08 : 2.15, side = r * sin( a - c ), along = r * cos( a - c ), w = .016 * ( 1. - .7 * r / R ); float v = smoothstep( w * 1.6, w * .3, abs( side ) ), k = fract( ( along - abs( side ) * .9 ) * 9. + s * 3. ) - .5; v = max( v, smoothstep( .10, .02, abs( k ) ) * .55 * smoothstep( .02, .06, abs( side ) ) * smoothstep( R, R * .7, r ) );
	return vec3( R - r, clamp( abs( side ) * 5., 0., 1. ) * .5 - v * .42, v );
}
#include "sunlight.gdshaderinc"
void vertex() {
	seed = hash1( MODEL_MATRIX[ 3 ].xz * 7.3 + MODEL_MATRIX[ 3 ].y * 3.1 ); lp = VERTEX; vx = normalize( ( MODELVIEW_MATRIX * vec4( 1., 0., 0., 0. ) ).xyz ); vz = normalize( ( MODELVIEW_MATRIX * vec4( 0., 0., 1., 0. ) ).xyz ); highp vec3 root = MODEL_MATRIX[ 3 ].xyz; float d = distance( root, EYE );
	if ( d > 110. || ( d > 45. && fract( seed * 5.7 ) > 1.6 - d / 70. ) ) VERTEX = vec3( 0. ); else { highp vec3 w = ( MODEL_MATRIX * vec4( VERTEX * ( d > 45. ? 1. + ( d - 45. ) / 50. : 1. ), 1. ) ).xyz; float v = wind.z;
	if ( kind == 0 ) w += normalize( vec3( wind.x, .3, wind.y ) ) * sin( TIME * ( 5. + v * .5 ) + seed * 40. ) * min( .004 + v * .0022, .04 ) * ( .4 + gust( root.xz ) ) * length( VERTEX.xz ) * 2.;
	else { w.y += textureLod( wave_a, vec3( tile_uv( root.xz, 1 ), 1. ), 0. ).y * swell.x + textureLod( wave_a, vec3( tile_uv( w.xz, 2 ), 2. ), 3. ).y * swell.y; vec2 q = ( root.xz - ripple_rect.xy ) / ripple_rect.z; if ( all( greaterThan( q, vec2( 0. ) ) ) && all( lessThan( q, vec2( 1. ) ) ) ) { vec4 r = textureLod( ripple_map, q, 0. ); w.y += r.r + dot( w.xz - root.xz, r.yz ) * .5; } w.y += .012; }
	VERTEX = ( inverse( MODEL_MATRIX ) * vec4( w, 1. ) ).xyz; }
}
void fragment() {
	vec3 c; float r = .5, near = 1. - smoothstep( 4., 14., length( VERTEX ) ), thin = 1.; vec2 b = vec2( 0. ); float grime = texture( noise_map, lp.xz * .9 + seed * 7. ).b;
	if ( kind == 0 ) {
		vec3 l = ivy( lp.xz, seed ); float px = fwidth( l.x ); if ( l.x < -px * .5 ) discard; c = mix( vec3( .018, .044, .010 ), vec3( .070, .120, .026 ), clamp( seed * .8 + grime * .5 - .2, 0., 1. ) ); if ( seed > .95 ) c = mix( vec3( .20, .12, .03 ), vec3( .09, .11, .02 ), smoothstep( .0, .25, l.x ) );
		c = mix( c, mix( c * 2.1, vec3( .16, .20, .08 ), .5 ), l.z * .75 ); c *= mix( .72, 1., smoothstep( 0., .05, l.x ) ); thin = 1. - l.z * .75; r = .34 + grime * .22;
		if ( near > .01 ) { float e = .012; b = vec2( l.y - ivy( lp.xz + vec2( e, 0. ), seed ).y, l.y - ivy( lp.xz + vec2( 0., e ), seed ).y ) * 2.2 * near; }
	} else if ( kind == 1 ) {
		float a = atan( lp.z, lp.x ), l = length( lp.xz ) * 2., rib = pow( abs( sin( a * 9. + sin( l * 7. ) * .10 ) ), 14. ) * ( 1. - l * .45 ); c = mix( vec3( .035, .085, .020 ), vec3( .10, .16, .035 ), clamp( seed * .7 + grime * .5, 0., 1. ) ); c = mix( c, c * 1.7, rib * .6 ); c = mix( c, vec3( .16, .09, .03 ), smoothstep( .86, 1.02, l ) * .5 + step( .92, seed ) * .5 );
		vec2 o = normalize( lp.xz + 1e-5 ); b = vec2( -o.y, o.x ) * cos( a * 9. ) * sign( sin( a * 9. ) ) * pow( abs( sin( a * 9. ) ), 6. ) * .7 * near * smoothstep( .1, .3, l ) + ( vec2( texture( noise_map, lp.xz * 2.3 + seed ).r, texture( noise_map, lp.zx * 2.3 - seed ).r ) - .5 ) * .5 * near; r = .30 + grime * .25; thin = 1. - rib * .5;
	} else {
		float l = clamp( length( lp ) * 2.2, 0., 1. ), a = atan( lp.z, lp.x ), line = texture( noise_map, vec2( a * 5., l * .25 + seed ) ).b; c = mix( vec3( .80, .55, .12 ), mix( vec3( .62, .60, .57 ), vec3( .62, .34, .43 ), step( .6, seed ) ), smoothstep( .10, .42, l ) ); c *= mix( 1., .72 + line * .5, near ); vec2 o = normalize( lp.xz + 1e-5 ); b = vec2( -o.y, o.x ) * ( line - .5 ) * .9 * near; r = .5; thin = .7 + line * .5;
	}
	float f = FRONT_FACING ? 1. : -1.; if ( near > .01 ) { vec3 N = NORMAL + ( vx * b.x + vz * b.y ) * f; NORMAL = dot( N, N ) > .01 ? normalize( N ) : NORMAL; }
	if ( ! FRONT_FACING ) c = mix( c, c * 1.3 + .02, kind == 2 ? 0. : .5 ); ALBEDO = c * mix( 1., .75, wet * float( kind == 0 ) ); ROUGHNESS = mix( r, .15, wet ); SPECULAR = kind == 1 ? .30 : .45; BACKLIGHT = c * vec3( .8, .9, .3 ) * ( kind == 2 ? .45 : .6 ) * thin; skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); spec_ = SPECULAR; TOWN_AIR
}
