shader_type sky;
render_mode use_quarter_res_pass;
// two sky photographs, crossfaded; the sun and moon discs; lightning behind the cloud
uniform sampler2D a : filter_linear, repeat_enable, hint_default_black; uniform sampler2D b : filter_linear, repeat_enable, hint_default_black;
uniform float mixab = 0.; uniform float yaw = 0.; uniform float power_a = 1.; uniform float power_b = 1.; uniform vec3 sun = vec3( 0., 1., 0. ); uniform vec3 disc = vec3( 0. ); uniform float flash = 0.; uniform vec3 haze = vec3( .5, .6, .7 ); uniform float haze_amt = .2;
void sky() {
	vec3 d = EYEDIR; vec2 uv = vec2( atan( d.z, d.x ) / TAU + .5 + yaw, acos( clamp( d.y, -1., 1. ) ) / PI ); uv.x = fract( uv.x );
	vec3 c = mix( textureLod( a, uv, 0. ).rgb * power_a, textureLod( b, uv, 0. ).rgb * power_b, mixab );
	float s = dot( d, normalize( sun ) ); if ( ! AT_CUBEMAP_PASS ) c += disc * ( smoothstep( .99988, .99994, s ) * 60. + pow( max( s, 0. ), 900. ) * 1.6 + pow( max( s, 0. ), 60. ) * .05 ); else c += disc * pow( max( s, 0. ), 60. ) * .10;
	float hz = exp( -max( d.y, 0. ) * 9. ); c = mix( c, haze, hz * haze_amt ); if ( d.y < 0. ) c = mix( c, haze * .55, smoothstep( 0., -.08, d.y ) );
	float l = max( c.r, max( c.g, c.b ) ); if ( ! AT_CUBEMAP_PASS && l > .85 ) { float near_ = smoothstep( .955, .9995, s ); c = mix( c, vec3( l, l * .985, l * .95 ), near_ * .9 ) * ( .85 + mix( .75, 7., near_ * near_ ) * ( 1. - exp( -( l - .85 ) * mix( .55, .3, near_ ) ) ) ) / l; }  // the sky keeps its colour near the sun, as an eye sees it
	COLOR = c + flash * vec3( .8, .85, 1. ) * ( .3 + .7 * textureLod( a, uv, 0. ).b );
}
