shader_type spatial;
render_mode cull_disabled, depth_draw_never, diffuse_burley, specular_schlick_ggx;
// White water behind a hull: churned to milk behind the screw, two crests that run outward, all of it breaking up into lace and thinning. COLOR: r strength, g age in seconds / 16; UV.x -1..1 across, UV.y metres along
uniform sampler2D foam_tex : filter_linear_mipmap_anisotropic, repeat_enable; global uniform float wtime; global uniform sampler2D noise_map : filter_linear_mipmap_anisotropic, repeat_enable; varying vec3 wp;
void vertex() { wp = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; vec3 v = normalize( CAMERA_POSITION_WORLD - wp ); VERTEX += v * ( .05 + .004 * distance( CAMERA_POSITION_WORLD, wp ) ); }
void fragment() {
	float u = UV.x, a = COLOR.g, au = abs( u ), big = texture( noise_map, wp.xz * .11 ).b, w = ( texture( noise_map, wp.xz * .37 ).b - .5 ) * .34 + ( big - .5 ) * .22;
	float mid = smoothstep( mix( .46, .74, a ), .05, au + w ) * ( 1. - smoothstep( .45, 1., a ) ), arm = smoothstep( .24, .02, abs( au - .82 + w * .8 ) ) * ( 1. - smoothstep( .08, .55, a ) ) * smoothstep( .35, .62, big + .12 );
	float cover = clamp( ( mid * mix( .86, .34, smoothstep( 0., .45, a ) ) + arm * .46 ) * COLOR.r, 0., .84 );
	vec4 A = texture( foam_tex, wp.xz * .31 + wtime * .006 ), B = texture( foam_tex, wp.zx * vec2( .83, -.83 ) - wtime * .011 ), C = texture( foam_tex, wp.xz * 2.3 + .4 ); float v = ( A.r * .74 + A.g * .26 ) * .52 + ( B.r * .74 + B.g * .26 ) * .33 + C.r * .15, th = 1. - cover; float k = smoothstep( th - .03, th + .26, v * 1.05 + cover * .06 ), milk = smoothstep( .0, .7, mid ) * COLOR.r * ( 1. - smoothstep( .1, .6, a ) ) * .42; if ( k + milk < .01 ) discard;
	vec3 n = normalize( vec3( ( A.b - .5 ) + ( C.b - .5 ) * .7, 1.1, ( B.b - .5 ) + ( C.a - .5 ) * .7 ) ); NORMAL = normalize( ( VIEW_MATRIX * vec4( n, 0. ) ).xyz ); float al = max( k * .90, milk );
	ALBEDO = mix( vec3( .055, .165, .165 ), vec3( .60, .66, .66 ) * ( .72 + .28 * C.r ), k / max( k + milk * .6, .001 ) * smoothstep( 0., .6, k ) ); ROUGHNESS = mix( .25, .8, k ); SPECULAR = .3; ALPHA = al;
}
