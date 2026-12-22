shader_type canvas_item;
global uniform float daylight; uniform sampler2D screen_tex : hint_screen_texture, repeat_disable, filter_linear_mipmap; uniform float under = 0.; uniform vec4 water_c : source_color = vec4( .02, .16, .20, 1. ); uniform float hurt = 0.; uniform float drops = 0.; uniform float vign = .28;
float h1( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
void fragment() {
	vec2 u = SCREEN_UV, o = vec2( 0. ); float asp = SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x; if ( under > .01 ) o += vec2( sin( u.y * 22. + TIME * 1.7 ), cos( u.x * 19. + TIME * 1.4 ) ) * .0035 * under;
	if ( drops > .01 ) for ( int k = 0; k < 2; k++ ) { vec2 g = vec2( u.x * asp, u.y ) * ( 7. + 6. * float( k ) ), c; float sl = floor( TIME * .35 + h1( floor( g ) ) * 5. ); c = floor( g ); vec2 r = vec2( h1( c + sl ), h1( c.yx + sl * 1.7 ) ); vec2 d = fract( g ) - .25 - r * .5; float l = length( d * vec2( 1., .8 ) ), s = .05 + .09 * h1( c * 3.1 ), f = fract( TIME * .35 + h1( c ) * 5. ); if ( h1( c * 7. + sl ) < drops * .30 && l < s ) o -= d / s * .035 * ( 1. - f ); }
	vec3 c = textureLod( screen_tex, u + o, under * 1.5 ).rgb; c = mix( c, c * water_c.rgb * 3. + water_c.rgb * .5 * daylight, under * .75 ); vec2 q = u - .5; float v = dot( q, q ); c *= 1. - vign * v * 1.6; c = mix( c, c * vec3( .75, .28, .24 ), hurt * smoothstep( .05, .42, v ) ); COLOR = vec4( c, 1. );
}
