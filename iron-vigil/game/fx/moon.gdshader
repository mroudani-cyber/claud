shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;
// the Moon from its measured heights ( LRO ), lit by the real law of its dust ( Lommel-Seeliger )
uniform sampler2D ta : filter_linear_mipmap_anisotropic, repeat_enable; uniform vec3 sun = vec3( 1., .1, .2 ); uniform float earthshine = .012; uniform vec3 site = vec3( 0., 0., 1. ); uniform float lit = 0.; uniform float fire = 0.; uniform float now_ = 0.; varying vec3 o;
void vertex() { o = VERTEX; }
float seg( vec2 p, float n, float r ) { float a = atan( p.x, p.y ), k = 6.2831853 / n; a = mod( a + k * .5, k ) - k * .5; return length( p ) * cos( a ) - r; }
void fragment() {
	vec3 n = normalize( o ); vec2 uv = vec2( atan( n.x, n.z ) / 6.2831853 + .5, .5 - asin( clamp( n.y, -1., 1. ) ) / 3.1415927 ); vec2 dx = dFdx( uv ), dy = dFdy( uv ); if( abs( dx.x ) > .5 ) dx.x -= sign( dx.x ); if( abs( dy.x ) > .5 ) dy.x -= sign( dy.x ); vec3 e = textureGrad( ta, uv, dx, dy ).rgb; vec3 ea = normalize( vec3( n.z, 0., -n.x ) ), U = cross( n, ea ); vec3 m = normalize( n - ea * ( e.r - .5 ) / .9 * 1.7 + U * ( e.g - .5 ) / .9 * 1.7 );
	vec3 s = normalize( sun ), V = normalize( ( inverse( MODEL_MATRIX ) * INV_VIEW_MATRIX * vec4( 0., 0., 0., 1. ) ).xyz - o ); float a = max( dot( m, s ), 0. ), b = max( dot( m, V ), .05 ); float alb = pow( e.b, 1.6 ); vec3 c = vec3( 1., .965, .91 ) * alb * ( 2.2 * a / ( a + b ) * smoothstep( -.04, .04, dot( n, s ) ) + earthshine * ( .4 + b ) );
	vec3 k = normalize( site ), X = normalize( cross( vec3( 0., 1., 0. ), k ) ), Y = cross( k, X ); vec2 q = vec2( dot( n, X ), dot( n, Y ) ) * 1000.; if( dot( n, k ) > .9 && lit > 0. ) {  // the works on Mare Imbrium: rings of mirrors, roads, lamps
		float w = fwidth( q.x ) + fwidth( q.y ); float g = 0.; for( int i = 0; i < 5; i++ ) { float R = 12. + float( i ) * 11.; float dd = abs( seg( q, 41., R ) ); float an = fract( atan( q.x, q.y ) / 6.2831853 * 41. * ( i > 2 ? 2. : 1. ) ); g += smoothstep( w * .8 + .35, 0., dd ) * ( .25 + .75 * step( .2, an ) * step( an, .8 ) ) * step( float( i ), lit * 5. ); } g += smoothstep( w * .7 + .3, 0., abs( seg( q, 41., 6. ) ) ); float ra = abs( fract( atan( q.x, q.y ) / 6.2831853 * 41. ) - .5 ) / 41. * 6.283 * length( q ); g += smoothstep( w * .6, 0., ra ) * smoothstep( 58., 50., length( q ) ) * .35 * lit;
		c += vec3( 1., .78, .50 ) * g * ( .16 * lit + fire * 3.4 ) + vec3( 1., .86, .62 ) * fire * ( 60. * exp( -dot( q, q ) / 9. ) + 2.2 * exp( -length( q ) / 26. ) ); }
	ALBEDO = c; }
