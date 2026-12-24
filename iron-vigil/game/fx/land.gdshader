shader_type spatial;
render_mode unshaded, shadows_disabled, cull_disabled;
// land by night, seen from a window: moon, the glow of the sky, lightning; grass, woodland floor, road, river
global uniform vec4 flash; global uniform float now; global uniform float grid;
uniform vec3 moon_dir = vec3( .25, .42, -.87 ); uniform vec3 moon_col = vec3( .0125, .0145, .0190 ); uniform vec3 glow = vec3( .0022, .0021, .0021 ); uniform vec3 far_ = vec3( .0030, .0031, .0036 );
varying vec3 W; varying vec3 N0; varying vec4 K;   // K: wood, road, water, wet
float h2( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
float vn( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); return mix( mix( h2( i ), h2( i + vec2( 1., 0. ) ), f.x ), mix( h2( i + vec2( 0., 1. ) ), h2( i + vec2( 1. ) ), f.x ), f.y ); }
void vertex() { W = VERTEX; N0 = NORMAL; K = COLOR; }
void fragment() {
	vec3 v = normalize( W - CAMERA_POSITION_WORLD ); float dist = length( W - CAMERA_POSITION_WORLD ), fine = clamp( 60. / dist, 0., 1. ); vec3 L = normalize( moon_dir ), n = normalize( N0 ); vec2 p = W.xz;
	float a = vn( p * 9. ), b = vn( p * 2.3 ), c = vn( p * .21 ), d = vn( p * .045 ); vec2 g = vec2( vn( p * 9. + vec2( .35, 0. ) ) - a, vn( p * 9. + vec2( 0., .35 ) ) - a ) * fine * .9 + vec2( vn( p * 1.1 + vec2( .5, 0. ) ) - vn( p * 1.1 ), vn( p * 1.1 + vec2( 0., .5 ) ) - vn( p * 1.1 ) ) * .5; n = normalize( n - vec3( g.x, 0., g.y ) );
	vec3 grass = mix( vec3( .030, .052, .018 ), vec3( .075, .082, .030 ), c ) * ( .55 + .7 * mix( .5, a, fine ) ) * ( .7 + .5 * d ), soil = vec3( .045, .034, .024 ) * ( .6 + .7 * b ), tar = vec3( .035, .035, .037 ) * ( .8 + .3 * b ); vec3 al = mix( grass, soil, clamp( K.r * 1.1 + smoothstep( .62, .8, b ) * .35, 0., 1. ) ); al = mix( al, tar, smoothstep( .35, .65, K.g ) );
	vec3 li = moon_col * 12. * max( dot( n, L ), 0. ) / 3.14159 * mix( 1.7, .7, K.r ) + ( glow + vec3( .010 ) * max( flash.rgb - .7, vec3( 0. ) ) ) * ( .6 + .4 * n.y ); vec3 col = al * li * 3.;
	if( K.b > .5 ) { vec2 q = p * .55 + vec2( now * .5, now * .16 ); vec3 w = normalize( vec3( ( vn( q ) - vn( q + vec2( .3, 0. ) ) ) * .22 + ( vn( q * 3.7 ) - vn( q * 3.7 + vec2( .3, 0. ) ) ) * .10 * fine, 1., ( vn( q ) - vn( q + vec2( 0., .3 ) ) ) * .22 ) ); vec3 r = reflect( v, w ); float f = .02 + .98 * pow( 1. - max( dot( -v, w ), 0. ), 5. ); float s = max( dot( r, L ), 0. ); col = vec3( .0004, .0006, .0007 ) + f * ( far_ * 1.2 + vec3( 1., .95, .85 ) * ( pow( s, 900. ) * 1.4 + pow( s, 90. ) * .020 ) + vec3( .010 ) * max( flash.rgb - .7, vec3( 0. ) ) ); }
	ALBEDO = .8 * mix( far_ * ( 1. + .12 * max( flash.r - .7, 0. ) ), col, exp( -dist * .00075 ) );
}
