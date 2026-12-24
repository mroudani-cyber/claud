shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;
// the Earth at night as the crew of the station sees it: lamps under thin cloud, the last sun along the edge
uniform sampler2D ta : filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler3D nz : filter_linear_mipmap, repeat_enable; uniform vec3 sun = vec3( 0., 0., -1. ); uniform float lamps = 1.; uniform vec3 dead = vec3( 0., 1., 0. ); uniform float out_r = -1.; uniform float map = 0.; uniform float drift = 0.;
varying vec3 o; varying vec3 v;
void vertex() { o = VERTEX; v = ( MODELVIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz; }
float cloud( vec3 n ) { vec3 q = n * vec3( 1., 1.7, 1. ) + drift; float a = textureLod( nz, q * .33, 0. ).r * .6 + textureLod( nz, q * .95 + .3, 0. ).r * .3 + textureLod( nz, q * 3.1, 0. ).g * .16; return smoothstep( .54, .86, a + .10 * sin( n.y * 9. + 2. * sin( n.x * 4. ) ) ); }
void fragment() {
	vec3 n = normalize( o ); vec2 uv = vec2( atan( n.x, n.z ) / 6.2831853 + .5, .5 - asin( clamp( n.y, -1., 1. ) ) / 3.1415927 ); vec2 dx = dFdx( uv ), dy = dFdy( uv ); if( abs( dx.x ) > .5 ) dx.x -= sign( dx.x ); if( abs( dy.x ) > .5 ) dy.x -= sign( dy.x ); vec3 e = textureGrad( ta, uv, dx, dy ).rgb; vec3 nv = normalize( NORMAL ); float nd = clamp( dot( nv, VIEW ), 0., 1. );
	float land = clamp( e.g * 2., 0., 1. ), cl = cloud( n ), sn = dot( n, normalize( sun ) ); float day = smoothstep( -.05, .16, sn ); vec3 night = mix( vec3( .0016, .0030, .0062 ), vec3( .0060, .0064, .0060 ), land ) * ( .6 + .8 * nd ) + vec3( .010, .012, .016 ) * cl;
	float L = pow( e.r, 1.7 ); float off = out_r > 0. ? smoothstep( out_r, out_r * .94 - .002, acos( clamp( dot( n, normalize( dead ) ), -1., 1. ) ) ) : 0.; float rim_ = out_r > 0. ? exp( -abs( acos( clamp( dot( n, normalize( dead ) ), -1., 1. ) ) - out_r ) * 160. ) * L : 0.;
	vec3 c = night + ( mix( vec3( 1., .50, .20 ), vec3( 1., .83, .60 ), clamp( L * 1.3, 0., 1. ) ) * L * 2.6 * lamps * ( 1. - off ) * mix( 1., .22, cl ) + vec3( 1., .9, .7 ) * rim_ * 3. ) * ( 1. - day );
	vec3 dc = mix( vec3( .012, .035, .085 ), vec3( .10, .105, .055 ), land ); dc = mix( dc, vec3( .62 ), cl ) * max( sn, 0. ) * 1.7; vec3 dusk = vec3( 1., .42, .16 ) * exp( -pow( ( sn - .015 ) / .05, 2. ) ) * .20 * ( .3 + cl ); c = mix( c, dc, day ) + dusk;
	c += vec3( .20, .42, 1. ) * pow( 1. - nd, 3.2 ) * ( .010 + .85 * smoothstep( -.16, .22, sn ) ); c += vec3( .30, .75, .85 ) * e.b * map * .5; ALBEDO = c; }
