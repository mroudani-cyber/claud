shader_type sky;
render_mode use_quarter_res_pass;
// two sky photographs, crossfaded; the sun and moon discs; lightning behind the cloud
uniform sampler2D a : filter_linear, repeat_enable, hint_default_black; uniform sampler2D b : filter_linear, repeat_enable, hint_default_black;
uniform float mixab = 0.; uniform float yaw = 0.; uniform float yaw_b = 0.; uniform vec3 lift = vec3( .3, .3, .3 );  // height of the sun in each photograph and in the game, as parts of a right angle
 uniform float power_a = 1.; uniform float power_b = 1.; uniform vec3 sun = vec3( 0., 1., 0. ); uniform vec3 disc = vec3( 0. ); uniform float flash = 0.; uniform float nightly = 0.; uniform vec3 haze = vec3( .5, .6, .7 ); uniform float haze_amt = .2;
float raise( float e, float p, float s ) { return e <= 0. ? e : e < s ? e * p / s : p + ( e - s ) * ( 1. - p ) / ( 1. - s ); }
void sky() {
	vec3 d = EYEDIR; float t_ = atan( d.z, d.x ) / TAU + .5, e = 1. - acos( clamp( d.y, -1., 1. ) ) / PI * 2.; vec2 uv = vec2( fract( t_ + yaw ), ( 1. - raise( e, lift.x, lift.z ) ) * .5 ), ub = vec2( fract( t_ + yaw_b ), ( 1. - raise( e, lift.y, lift.z ) ) * .5 );  // each picture bent so that its sun stands where the game's sun stands
	vec3 c = mix( textureLod( a, uv, 0. ).rgb * power_a, textureLod( b, ub, 0. ).rgb * power_b, mixab ); c = mix( c, dot( c, vec3( .30, .52, .18 ) ) * vec3( .62, .82, 1.30 ), nightly * .85 );  // no town lights near this island
	float s = dot( d, normalize( sun ) ); if ( ! AT_CUBEMAP_PASS ) c += disc * ( smoothstep( .99988, .99994, s ) * 60. + pow( max( s, 0. ), 900. ) * 1.6 + pow( max( s, 0. ), 60. ) * .05 ); else c += disc * pow( max( s, 0. ), 60. ) * .10;
	float hz = exp( -max( d.y, 0. ) * 9. ); c = mix( c, haze, hz * haze_amt ); if ( d.y < 0. ) c = mix( c, haze * .55, smoothstep( 0., -.08, d.y ) );
	float l = max( c.r, max( c.g, c.b ) ); if ( ! AT_CUBEMAP_PASS && l > .85 ) { float low = clamp( ( 1. - disc.b / max( disc.r, .001 ) - .13 ) / .5, 0., 1. ), near_ = smoothstep( mix( .955, .94, low ), .9995, s ); vec3 t = mix( vec3( 1., .985, .95 ), mix( vec3( 1., .62, .30 ), vec3( 1., .86, .60 ), near_ * near_ * near_ ), low ); c = mix( c, l * t, near_ * mix( .62, .82, low ) ) * ( .85 + ( mix( .62, mix( .95, 1.5, low ), near_ * near_ ) + 9. * smoothstep( .9978, .99992, s ) * step( .2, disc.r ) ) * ( 1. - exp( -( l - .85 ) * mix( .55, .3, near_ ) ) ) ) / l; }  // the sky keeps its colour near the sun, as an eye sees it
	COLOR = c + flash * vec3( .8, .85, 1. ) * ( .3 + .7 * textureLod( a, uv, 0. ).b );
}
