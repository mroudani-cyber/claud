shader_type spatial;
render_mode unshaded, shadows_disabled;
global uniform vec4 flash; global uniform float grid;
uniform vec3 moon_dir = vec3( .25, .42, -.87 ); uniform vec3 moon_col = vec3( .0125, .0145, .0190 ); uniform vec3 far_ = vec3( .0030, .0031, .0036 );
varying vec3 W; varying vec4 C; varying float ins;
float h2( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
void vertex() { W = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; NORMAL = normalize( ( MODEL_MATRIX * vec4( NORMAL, 0. ) ).xyz ); C = COLOR; ins = INSTANCE_CUSTOM.x; }
void fragment() {
	vec3 n = normalize( mat3( INV_VIEW_MATRIX ) * NORMAL ), L = normalize( moon_dir ); float d = length( W - CAMERA_POSITION_WORLD ); vec3 li = moon_col * 12. / 3.14159 * max( dot( n, L ), 0. ) + vec3( .0022 ) + vec3( .010 ) * max( flash.rgb - .7, vec3( 0. ) ); vec3 al = C.a > .5 ? mix( vec3( .32, .30, .26 ), vec3( .30, .16, .10 ), step( .6, ins ) ) : vec3( .09, .045, .035 ) * ( .7 + .5 * step( .5, fract( UV.y * 3. ) ) ); vec3 col = al * li * 3.;
	if( C.a > .5 ) { vec2 q = vec2( UV.x / 2.3, UV.y / 2.7 ), c = floor( q ), f = fract( q ); float w = step( .30, f.x ) * step( f.x, .70 ) * step( .34, f.y ) * step( f.y, .80 ); float bar = step( .025, abs( f.x - .5 ) ) * step( .02, abs( f.y - .60 ) ), on = step( .64, h2( c + ins * 91. ) ); vec3 warm = mix( vec3( 1., .62, .30 ), vec3( .75, .85, 1. ), step( .92, h2( c * 3. + ins * 7. ) ) ); col = mix( col, mix( vec3( .0010, .0012, .0016 ), warm * ( .035 + .06 * h2( c + 5. + ins ) ) * ( .7 + .5 * f.y ), on * grid ) * bar + col * ( 1. - bar ), w ); }
	ALBEDO = .8 * mix( far_, col, exp( -d * .00055 ) );
}
