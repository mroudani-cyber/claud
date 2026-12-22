shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx, skip_vertex_transform;
#include "land.gdshaderinc"
// Real blades, rooted in the ground texture's own colour. UV2 = blade root in the tile, UV.y = along the blade, COLOR = random
uniform sampler2DArray colors : source_color, filter_linear_mipmap, repeat_enable;
uniform vec2 range = vec2( 0., 20. ); uniform float tall = .42; uniform float wide = .0065; uniform float edge = 2.;
varying vec3 tone; varying float along; varying vec3 up_; varying float lum;
void vertex() {
	highp vec2 root = MODEL_MATRIX[ 3 ].xz + UV2; vec4 rnd = vec4( hash2( root ), hash2( root.yx + 3.7 ) ); float d = distance( vec3( root.x, CAMERA_POSITION_WORLD.y, root.y ), CAMERA_POSITION_WORLD ) + ( rnd.w - .5 ) * edge; along = UV.y;
	vec2 luv = land_uv( root ); vec4 m = textureLod( mask_map, luv, 0. ), sh = textureLod( shape_map, luv, 0. ); vec3 gn = vec3( sh.r * 2. - 1., 0., sh.g * 2. - 1. ); gn.y = sqrt( max( .02, 1. - dot( gn.xz, gn.xz ) ) );
	float y = height_at( root ), wl = grid( water_map, root ), n1 = textureLod( noise_map, root * .021, 0. ).b, n2 = textureLod( noise_map, root * .0043 + .37, 0. ).a, clump = textureLod( noise_map, root * .17, 0. ).b;
	float grow = ( 1. - smoothstep( .10, .55, m.r + ( rnd.x - .5 ) * .3 ) * .93 ) * ( 1. - smoothstep( .12, .5, m.g + ( rnd.y - .5 ) * .25 ) ) * ( 1. - smoothstep( .05, .30, m.b + ( rnd.z - .5 ) * .25 ) ) * ( 1. - smoothstep( .04, .32, m.a + ( rnd.x - .5 ) * .3 ) ) * smoothstep( .52, .80, gn.y + rnd.y * .1 ) * smoothstep( .6, 1.4, y );
	if ( wl > -100. ) grow *= smoothstep( .02, .30, y - wl + rnd.z * .12 ); vec2 g_ = vec2( 0. ); vec4 mem = vec4( .5, 0., 0., 0. ); vec2 e = abs( root - hero.xz ); if ( max( e.x, e.y ) < GROUND * .5 - .3 ) mem = textureLod( ground_map, root / GROUND, 0. );
	if ( grow < rnd.w * .9 + .06 || d < range.x || d > range.y ) { VERTEX = vec3( 0., 0., 9. ); NORMAL = vec3( 0., 0., 1. ); } else {
		float H = tall * mix( .45, 1.25, rnd.x ) * mix( .55, 1.35, smoothstep( .25, .75, clump ) ) * mix( .65, 1., grow ) * mix( .7, 1.2, n2 ), a = rnd.y * 6.2832, t = UV.y; vec2 dir = vec2( cos( a ), sin( a ) ), side = vec2( -dir.y, dir.x );
		float gu = gust( root ), v = wind.z, lean = ( .22 + rnd.z * .5 ); vec2 bend = dir * lean + wind.xy * min( v * v * .0065, 1.3 ) * ( .25 + gu * 1.4 ) * ( .75 + .3 * sin( TIME * ( 3. + rnd.x * 3. ) + root.x * 1.7 + root.y * 1.3 ) ); bend += vec2( -wind.y, wind.x ) * sin( TIME * 2.3 + root.x + rnd.z * 6. ) * .05 * v * .2;
		float press = mem.g; bend *= 1. - press * .5; bend += dir * press * 1.6; H *= 1. - press * .35; H *= 1. - rain * .06; bend *= 1. + rain * .5 + wet * .25;
		for ( int k = 0; k < 2; k++ ) { highp vec3 h = k == 0 ? hero : mate; vec2 q = root - h.xz; float l = length( q ); if ( l < .42 && abs( y - h.y ) < .7 ) { float f = 1. - l / .42; bend += q / max( l, .03 ) * f * 2.2; H *= 1. - f * .35; } }
		float B = length( bend ); vec2 bd = bend / max( B, 1e-3 ); B = min( B, 2.6 ); float ang = B * t * .75; vec3 p = vec3( root.x, y, root.y ); p.y += H * ( B < .05 ? t : sin( ang ) / ( B * .75 ) ); p.xz += bd * H * ( B < .05 ? 0. : ( 1. - cos( ang ) ) / ( B * .75 ) );
		float W = wide * mix( .7, 1.35, rnd.z ) * pow( 1. - t, .62 ) * ( 1. + range.x * .045 ); vec3 view = p - CAMERA_POSITION_WORLD; vec2 s2 = normalize( vec2( -view.z, view.x ) ); side = normalize( mix( side, s2 * sign( dot( side, s2 ) + .001 ), .45 ) ); p.xz += side * UV.x * W;
		vec3 T = normalize( vec3( bd.x * sin( ang ), cos( ang ), bd.y * sin( ang ) ) ), N = normalize( cross( vec3( side.x, 0., side.y ), T ) ); if ( dot( N, view ) > 0. ) N = -N; N = normalize( mix( N + vec3( side.x, 0., side.y ) * UV.x * .55, gn, .52 + .3 * smoothstep( 8., 40., d ) ) );
		// the colour of the ground it grows from, so it never looks laid on
		vec3 base = mix( vec3( .060, .115, .022 ), mix( vec3( .105, .150, .034 ), vec3( .22, .17, .055 ), season ), smoothstep( .3, .7, n2 ) ) * ( .7 + dot( textureLod( colors, vec3( root / 2.6, 0. ), 6. ).rgb, vec3( 1.6 ) ) ); float dry = step( .93 - season * .25, rnd.w ); float far_ = smoothstep( 6., 38., d ); tone = mix( base * mix( mix( .8, 1.45, rnd.x ), 1.12, far_ * .85 ), vec3( .30, .235, .11 ), dry * mix( .7, .2, far_ ) ); lum = mix( mix( .38, 1.35, t ), .97, far_ * .8 ) * mix( 1., .8, press );  // far off, blades blend into a field
		up_ = ( VIEW_MATRIX * vec4( N, 0. ) ).xyz; NORMAL = up_; VERTEX = ( VIEW_MATRIX * vec4( p, 1. ) ).xyz;
	}
}
void fragment() {
	vec3 c = tone * lum * ( 1. - .12 * abs( UV.x ) ); ALBEDO = c * mix( 1., .72, wet ); ROUGHNESS = mix( .62, .30, wet ); SPECULAR = mix( .14, .5, wet ); NORMAL = normalize( up_ ); BACKLIGHT = c * vec3( .9, 1., .45 ) * ( .25 + along * .55 ); AO = mix( .32, 1., along ); AO_LIGHT_AFFECT = .3;
}
