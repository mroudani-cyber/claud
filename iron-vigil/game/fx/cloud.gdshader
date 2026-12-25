shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_front, depth_draw_never, shadows_disabled, fog_disabled;
// the cloud over the hall: a ring that rolls and climbs, a stem drawn up after it, dust along the ground. Marched through; units are 100 m from the foot
uniform sampler3D nz : filter_linear_mipmap, repeat_enable; uniform float age = 0.; uniform vec3 haze = vec3( 1.2 ); uniform float veil = .38;
varying vec3 P;
void vertex() { P = VERTEX; }
float up() { return .55 + 2.75 * ( 1. - exp( -age / 7. ) ); }
float body( vec3 p, out float hot ) {
	float h = up(), R = .30 + .62 * ( 1. - exp( -age / 8. ) ), r = .30 + .34 * ( 1. - exp( -age / 7. ) ), l = length( p.xz ); vec2 q = vec2( l - R, ( p.y - h ) * 1.15 ); float roll = atan( q.y, q.x ), a = atan( p.z, p.x );
	vec3 u = vec3( a * .48, ( roll + age * .32 ) * .16, length( q ) * .55 ); float n = texture( nz, p * .33 + vec3( 0., -age * .010, 0. ) ).r, m = texture( nz, p * .95 + vec3( 0., -age * .03, 0. ) ).g, f = texture( nz, u * 1.3 ).r;
	float cap = min( length( q ) - r, length( vec3( p.x, ( p.y - h - .10 ) * 1.35, p.z ) ) - ( R + r * .45 ) ), stem = max( l - ( .13 + .10 * exp( -p.y * 3. ) + .10 * smoothstep( h - .8, h, p.y ) ), p.y - h ), dust = max( length( vec3( p.x, p.y * 3.6, p.z ) ) - ( .35 + 1.15 * ( 1. - exp( -age / 5. ) ) ), -p.y );
	float d = min( cap, min( stem, dust ) ); d += ( n - .5 ) * .42 + ( m - .5 ) * .17 + ( f - .5 ) * .22; hot = exp( -age / 3.4 ) * smoothstep( .25, -.35, cap ) + .55 * exp( -age / 2.4 ) * smoothstep( .15, -.2, stem ); return clamp( -d * 9., 0., 1. ); }
void fragment() {
	vec3 ro = ( inverse( MODEL_MATRIX ) * vec4( CAMERA_POSITION_WORLD, 1. ) ).xyz, rd = normalize( P - ro ); vec3 iv = 1. / rd, a = ( vec3( -2.2, -2.5, -2.2 ) - ro ) * iv, b = ( vec3( 2.2, 2.5, 2.2 ) - ro ) * iv, lo = min( a, b ), hi = max( a, b ); float t0 = max( max( lo.x, lo.y ), max( lo.z, 0. ) ), t1 = min( hi.x, min( hi.y, hi.z ) );
	vec3 c = vec3( 0. ); float T = 1.; const int N = 44; float st = max( t1 - t0, 0. ) / float( N ), j = fract( 52.98 * fract( dot( FRAGCOORD.xy, vec2( .0671, .00584 ) ) ) );
	for( int i = 0; i < N; i++ ) { vec3 p = ro + rd * ( t0 + ( float( i ) + j ) * st ) + vec3( 0., 2.5, 0. ); float hot; float d = body( p, hot ); if( d < .01 ) continue; float h2, sh = body( p + vec3( .10, .22, .06 ), h2 ), k = 1. - exp( -d * st * 11. ); vec3 g = haze * mix( vec3( .56, .53, .50 ), vec3( .17, .155, .15 ), sh ) * mix( .75, 1.15, clamp( p.y / 3.5, 0., 1. ) ); g += vec3( 9., 3.1, .75 ) * hot * hot * ( .5 + d ); c += g * k * T; T *= 1. - k; if( T < .02 ) break; }
	float A = 1. - T; ALBEDO = mix( c, haze * A, veil ); ALPHA = A; }
