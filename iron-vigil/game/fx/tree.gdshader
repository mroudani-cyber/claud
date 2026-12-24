shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
global uniform vec4 flash; global uniform float now;
uniform vec3 moon_dir = vec3( .25, .42, -.87 ); uniform vec3 moon_col = vec3( .0125, .0145, .0190 ); uniform vec3 far_ = vec3( .0030, .0031, .0036 );
varying vec3 W; varying vec3 C; varying float ins;
void vertex() { vec3 o = MODEL_MATRIX[ 3 ].xyz; float h = VERTEX.y; float g = .55 + .45 * sin( now * .43 - o.x * .02 ); VERTEX.x += sin( now * 1.3 + o.x * .7 + h * .25 ) * h * h * .00055 * ( .5 + g ) + sin( now * 4.1 + h * 3. + o.z ) * .012 * COLOR.a; VERTEX.z += sin( now * 1.05 + o.z * .6 ) * h * h * .0004 * g; W = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; NORMAL = normalize( ( MODEL_MATRIX * vec4( NORMAL, 0. ) ).xyz ); C = COLOR.rgb; ins = INSTANCE_CUSTOM.x; }
void fragment() {
	vec3 n = normalize( mat3( INV_VIEW_MATRIX ) * NORMAL ), L = normalize( moon_dir ); float d = length( W - CAMERA_POSITION_WORLD ); vec3 v = ( W - CAMERA_POSITION_WORLD ) / d; float th = pow( max( dot( v, L ), 0. ), 6. ) * .8;   // needles let some light through
	vec3 li = moon_col * 12. / 3.14159 * ( max( dot( n, L ), 0. ) * .8 + .10 + th ) + vec3( .0020 ) * ( .5 + .5 * n.y ) + vec3( .010 ) * max( flash.rgb - .7, vec3( 0. ) ); ALBEDO = .8 * mix( far_ * ( 1. + .12 * max( flash.r - .7, 0. ) ), C * mix( .7, 1.25, ins ) * li * 3., exp( -d * .00075 ) );
}
